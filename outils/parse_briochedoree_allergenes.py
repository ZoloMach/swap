# -*- coding: utf-8 -*-
"""Brioche Doree - << Guide des allergenes >>, le second PDF de leur site.

Le document pose lui-meme sa regle, en toutes lettres : << La presence de
l'allergene est identifiee par le signe suivant : X >>. Et juste au-dessus, il
dit que ses X ne couvrent que les ingredients volontairement incorpores, et
qu'une presence accidentelle n'est jamais exclue. Donc un X est une presence
declaree, le reste n'est pas une absence declaree - c'est exactement ce que
Swap publie, et rien de plus.

Le texte extrait ne suffit pas : sur certaines lignes les espaces tiennent les
colonnes (<< X  X    X        >>), sur d'autres elles s'effondrent
(<< X X X X X >>). On lit donc la position de chaque X, pas son rang dans une
chaine de caracteres.

La grille n'est pas devinee, elle est mesuree :

  - les quatorze en-tetes portent leur propre nom, et doivent se presenter
    dans l'ordre attendu, sinon on s'arrete ;
  - le pas des colonnes vient de ces en-tetes, pas d'une constante ecrite ici ;
  - les X ne tombent pas sur l'en-tete mais un peu a sa gauche. Ce decalage est
    mesure sur l'ensemble du document, et chaque X doit ensuite tomber a moins
    de deux points de sa colonne. Un seul X qui flotte arrete la lecture.
"""
import io, json, os, re, sys, unicodedata
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
PDF = os.path.join(DEST, 'brut', 'briochedoree-allergenes.pdf')
NUTRITION = os.path.join(DEST, 'briochedoree.json')
SORTIE = os.path.join(DEST, 'briochedoree-allergenes.json')

# L'ordre du document, et la cle de Swap en face.
COLONNES = [
    (u'Gluten', 'gluten'),
    (u'Crustacés', 'crustaces'),
    (u'Oeufs', 'oeuf'),
    (u'Poissons', 'poisson'),
    (u'Arachide', 'arachide'),
    (u'Soja', 'soja'),
    (u'Lait', 'lait'),
    (u'Fruits à coque', 'fruits-a-coque'),
    (u'Céleri', 'celeri'),
    (u'Moutarde', 'moutarde'),
    (u'Sésame', 'sesame'),
    (u'Sulfites', 'sulfites'),
    (u'Lupin', 'lupin'),
    (u'Mollusques', 'mollusques'),
]

GAUCHE = 300.0      # a gauche de cette abscisse, c'est le nom du produit
BANDE = 2.5         # deux fragments a moins de ca sont sur la meme ligne
TOLERANCE = 2.0     # ecart maximal entre un X et le centre de sa colonne


# --- le pont entre les deux documents ---------------------------------------
#
# Les deux PDF de Brioche Doree ne nomment pas les produits de la meme facon.
# Le guide des allergenes ecrit << Quiche Lorraine a la part >> la ou le tableau
# nutritionnel ecrit << Quiche Lorraine >>, et il range les trois tailles d'un
# cafe sur une seule ligne : << Cafe latte petit / moyen / grand >>.
#
# On rapproche les deux par des regles mecaniques, pas par ressemblance :
# une barre oblique separe deux produits, une liste de tailles se deplie en
# autant de produits, les mots vides et les pluriels tombent des deux cotes.
# Et surtout, aucune approximation : si apres ces regles un nom du guide ne
# tombe pas exactement sur un nom du tableau, le produit n'a simplement pas
# d'allergenes publies. L'app dira << non publies >>, ce qui est vrai.
# Un allergene manquant se repare ; un allergene faux, non.
#
# Le garde-fou est ailleurs : si deux produits differents se reduisent au meme
# nom, la lecture s'arrete, parce qu'on ne saurait plus lequel recoit quoi.

VIDES = ('au', 'aux', 'a', 'la', 'le', 'les', 'de', 'du', 'des', 'en', 'et',
         'the')
TAILLES = (u'petit', u'moyen', u'grand', u'simple', u'double')


def norme(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = s.replace(u'œ', 'oe').replace(u'®', ' ')
    s = re.sub(r'\bdemi\b', '1 2', s)
    s = re.sub(r'[^a-z0-9]+', ' ', s).strip()
    mots = []
    for m in s.split():
        if m in VIDES:
            continue
        if len(m) > 3 and m.endswith('s'):
            m = m[:-1]
        mots.append(m)
    # << Cake chocolat - part >>, << Flan nature la part >>, << Quiche Lorraine
    # a la part >> : les deux documents decoupent la meme part, chacun a sa
    # facon. Le mot final tombe des deux cotes.
    if len(mots) > 1 and mots[-1] == 'part':
        mots.pop()
    return ' '.join(mots)


def variantes(nom):
    """Les noms du tableau nutritionnel que cette ligne du guide peut viser."""
    base = re.sub(r'\s*®', '', nom).strip()
    base = re.sub(r'(?i)\s*(?:a la part|la part)\s*$', '', base).strip()

    # << ... petit / moyen / grand >> : une ligne pour plusieurs tailles
    m = re.search(r'(?i)\s+((?:%s)(?:\s*/\s*(?:%s))+)\s*$'
                  % ('|'.join(TAILLES), '|'.join(TAILLES)), base)
    if m:
        tete = base[:m.start()].strip()
        return ['%s (%s)' % (tete, t.strip())
                for t in m.group(1).split('/')] + [tete]

    # << A / B >> : deux produits sur une ligne
    if '/' in base:
        bouts = [b.strip() for b in base.split('/') if b.strip()]
        if len(bouts) > 1 and all(len(b) > 3 for b in bouts):
            return bouts + [base]
    return [base]


def pont(produits, alertes):
    """Les allergenes ranges sous les noms du tableau nutritionnel."""
    nut = json.load(io.open(NUTRITION, encoding='utf-8'))
    index = {}
    for r in nut:
        c = norme(r['nom'])
        if c in index:
            print(u'   ARRET : deux produits portent le meme nom reduit '
                  u'(%s et %s)' % (index[c], r['nom']))
            return None
        index[c] = r['nom']

    sortie, orphelins = {}, []
    for nom, allerg in produits.items():
        touche = False
        for v in variantes(nom):
            cible = index.get(norme(v))
            if cible and cible not in sortie:
                sortie[cible] = {'nom': cible, 'allergenes': allerg}
                touche = True
        if not touche:
            orphelins.append(nom)
    return sortie, orphelins


def runs_de(page):
    sortie = []

    def v(texte, cm, tm, police, taille):
        t = (texte or '').strip()
        if t:
            sortie.append((round(tm[4], 1), round(tm[5], 1), t))

    page.extract_text(visitor_text=v)
    return sortie


def entetes(runs, alertes):
    """Les quatorze colonnes, dans l'ordre, ou None."""
    trouves = []
    for libelle, cle in COLONNES:
        vus = [(x, y) for x, y, t in runs
               if t.rstrip('*').strip().lower() == libelle.lower()]
        if len(vus) != 1:
            return None
        trouves.append(vus[0][0])
    if trouves != sorted(trouves):
        alertes.append(u'les en-têtes ne sont pas dans l\'ordre attendu')
        return None
    return trouves


def main():
    if not os.path.exists(PDF):
        print(u'   fichier absent : %s' % PDF)
        return 1
    r = PdfReader(PDF)
    alertes = []

    pages = []
    for page in r.pages:
        runs = runs_de(page)
        tetes = entetes(runs, alertes)
        if tetes:
            pages.append((runs, tetes))
    if not pages:
        print(u'   ARRÊT : aucune page ne porte la grille des quatorze colonnes')
        return 1

    # Le pas vient du document : la distance moyenne entre deux en-tetes.
    pas = []
    for runs, tetes in pages:
        pas.append((tetes[-1] - tetes[0]) / float(len(tetes) - 1))
    if max(pas) - min(pas) > 0.2:
        print(u'   ARRÊT : les pages n\'ont pas le même pas de colonne (%s)'
              % ', '.join('%.2f' % p for p in pas))
        return 1
    pas = sum(pas) / len(pas)

    # Le decalage entre un X et son en-tete, mesure sur tout le document.
    croix = []
    for runs, tetes in pages:
        for x, y, t in runs:
            if t.upper() == 'X' and x > GAUCHE:
                croix.append((x - tetes[0] + pas / 2.0) % pas - pas / 2.0)
    if not croix:
        print(u'   ARRÊT : aucune croix lue')
        return 1
    croix.sort()
    decalage = croix[len(croix) // 2]
    flottantes = [c for c in croix if abs(c - decalage) > TOLERANCE]
    if flottantes:
        print(u'   ARRÊT : %d croix sur %d ne tombent sur aucune colonne'
              % (len(flottantes), len(croix)))
        return 1

    produits, lignes = {}, 0
    for runs, tetes in pages:
        base = tetes[0] + decalage
        bandes = {}
        for x, y, t in sorted(runs, key=lambda u: (-u[1], u[0])):
            pose = None
            for b in bandes:
                if abs(b - y) <= BANDE:
                    pose = b
                    break
            bandes.setdefault(pose if pose is not None else y, []).append((x, t))
        for y in sorted(bandes, reverse=True):
            cellules = bandes[y]
            nom = ' '.join(t for x, t in sorted(cellules) if x < GAUCHE).strip()
            marques = [x for x, t in cellules if x > GAUCHE and t.upper() == 'X']
            if not nom or not marques:
                continue
            if nom.lower().startswith(u'la présence'):
                continue
            cles = []
            for x in marques:
                k = int(round((x - base) / pas))
                if not (0 <= k < len(COLONNES)) \
                        or abs(x - (base + k * pas)) > TOLERANCE:
                    print(u'   ARRÊT : une croix de « %s » tombe à côté (x=%.1f)'
                          % (nom, x))
                    return 1
                cle = COLONNES[k][1]
                if cle not in cles:
                    cles.append(cle)
            lignes += 1
            produits.setdefault(nom, [])
            for c in cles:
                if c not in produits[nom]:
                    produits[nom].append(c)

    resultat = pont(produits, alertes)
    if resultat is None:
        return 1
    ranges, orphelins = resultat

    with io.open(SORTIE, 'w', encoding='utf-8') as f:
        f.write(json.dumps({'produits': ranges}, ensure_ascii=False, indent=1))

    print(u'Brioche Dorée allergènes : %d lignes lues, %d produits du guide, '
          u'%d rapprochés du tableau nutritionnel'
          % (lignes, len(produits), len(ranges)))
    for a in alertes:
        print(u'   note — %s' % a)
    if orphelins:
        print(u'   %d lignes du guide sans produit nutritionnel en face :'
              % len(orphelins))
        for o in sorted(orphelins):
            print(u'      %s' % o)
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
