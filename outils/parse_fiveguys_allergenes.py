# -*- coding: utf-8 -*-
"""Five Guys - le guide des allergenes, au dos de la fiche nutritionnelle.

Les deux premieres pages du document de Five Guys portent une grille de
quatorze colonnes. Sa legende distingue trois marques, et c'est elle qui
decide de ce qu'on publie :

    ..  Contient un allergene
    1   Ne convient pas aux personnes allergiques en raison des methodes
        de fabrication et de preparation
    2   En raison des methodes de cuisson utilisees, ne convient pas
        pendant les heures du petit dejeuner

Seule la premiere dit la recette. Les deux autres parlent de la cuisine et
de la friteuse, comme les traces ailleurs : elles ne sont pas publiees. On
n'a donc besoin de lire que les pastilles, ce qui evite d'avoir a deviner
ou s'arretent les suites de 1 collees par l'extraction.

Five Guys compose ses burgers a la commande. Sa grille liste les composants
(le pain, la galette, le bacon, les frites, la base du milkshake) et laisse
les lignes << Hamburger >>, << Cheeseburger >>, << Hot Dog >> entierement
vides : il ne declare rien pour elles. On ne recompose pas ces recettes a
partir des composants - ce serait notre liste, pas la sienne.
"""
import collections, io, json, os, re, sys, unicodedata
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
PDF = os.path.join(DEST, 'brut', 'fiveguys-nutrition.pdf')
SORTIE = os.path.join(DEST, 'fiveguys-allergenes.json')

# Les colonnes, dans l'ordre ou Five Guys les range.
COLONNES = ['fruits-a-coque', 'arachide', 'sesame', 'lait', 'oeuf', 'lupin',
            'soja', 'gluten', 'poisson', 'crustaces', 'celeri', 'mollusques',
            'sulfites', 'moutarde']
# Quatre reperes pris dans l'en-tete, ecrit en biais : si l'un d'eux n'est
# pas au-dessus de sa colonne, on ne lit pas la grille qu'on croit.
REPERES = {1: u'Cacahuè', 5: u'Lupin', 6: u'Soja', 12: u'Anhydride'}
LEGENDE = u'Contient un allerg'
PASTILLE = u'•'
GAUCHE = 140.0        # a gauche de cette abscisse, c'est le nom du produit
PAS = 30.6            # la largeur d'une colonne


def runs_de(page):
    out = []

    def v(t, cm, tm, font, size):
        if t and t.strip():
            out.append((round(tm[4], 2), round(tm[5], 2), t.strip(), tm[1]))
    page.extract_text(visitor_text=v)
    return out


def pastilles_de(runs):
    return [(x, y) for x, y, t, i in runs
            if x >= GAUCHE and not i and set(t) <= set(PASTILLE + ' ')]


def grille_du_document(reader, alertes):
    """Les pages de grille, et l'abscisse de leur premiere colonne.

    La deuxieme page ne coche jamais la premiere colonne : sa pastille la
    plus a gauche n'est donc pas la premiere colonne. On prend l'origine sur
    l'ensemble du document, apres avoir verifie que les deux pages portent
    le meme en-tete, aux memes abscisses - sinon ce ne serait pas la meme
    grille et on ne pourrait pas partager l'origine.
    """
    pages, reperes = [], None
    for page in reader.pages:
        runs = runs_de(page)
        if not any(LEGENDE in t for x, y, t, i in runs):
            continue
        if not pastilles_de(runs):
            continue
        ici = {}
        for k, mot in REPERES.items():
            ou = sorted(x for x, y, t, i in runs if i and mot in t)
            if not ou:
                alertes.append(u'en-tete incomplet (%s manque), page ignoree' % mot)
                ici = None
                break
            ici[k] = round(ou[0], 1)
        if ici is None:
            continue
        if reperes is None:
            reperes = ici
        elif ici != reperes:
            alertes.append(u"une page de grille n'a pas le meme en-tete que "
                           u'les autres, page ignoree')
            continue
        pages.append((page, runs))
    if not pages:
        return [], 0.0
    base = min(x for page, runs in pages for x, y in pastilles_de(runs))
    # Chaque repere doit tomber dans la colonne qu'on lui prete.
    for k, x in sorted(reperes.items()):
        if not (base + k * PAS - 1 <= x < base + (k + 1) * PAS):
            alertes.append(u'en-tete inattendu : %s hors de la colonne %d, '
                           u'grille abandonnee' % (REPERES[k], k))
            return [], 0.0
    return pages, base


def lis_page(page, runs, base, alertes):
    def colonne(x):
        k = int(round((x - base) / PAS))
        if abs(base + k * PAS - x) > 2.0 or not (0 <= k < len(COLONNES)):
            return None
        return k

    pastilles = pastilles_de(runs)
    for x, y in pastilles:
        if colonne(x) is None:
            alertes.append(u'une pastille hors des colonnes, page ignoree')
            return []

    # Une ligne = une hauteur. Le nom est a gauche, les pastilles a droite.
    lignes = collections.defaultdict(lambda: {'nom': [], 'cases': set()})
    for x, y, t, i in runs:
        if not i and x < GAUCHE:
            lignes[round(y)]['nom'].append((x, t))
    for x, y in pastilles:
        lignes[round(y)]['cases'].add(colonne(x))

    out = []
    for y in sorted(lignes, reverse=True):
        l = lignes[y]
        if not l['cases']:
            continue
        nom = re.sub(r'\s+', ' ', ' '.join(t for x, t in sorted(l['nom']))).strip()
        if len(nom) < 3:
            # Un nom trop long passe a la ligne : ses pastilles se rattachent
            # au nom juste au-dessus.
            proches = [z for z in sorted(lignes) if 0 < z - y <= 12
                       and lignes[z]['nom']]
            if not proches:
                continue
            nom = re.sub(r'\s+', ' ', ' '.join(
                t for x, t in sorted(lignes[proches[0]]['nom']))).strip()
        out.append(dict(nom=nom,
                        presents=sorted(set(COLONNES[k] for k in l['cases']))))
    return out

def norme(s):
    s = s.lower().replace(u'œ', 'oe')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


# Nos noms disent ce que la ligne designe, la sienne pas toujours : son
# << Hot Dog >> de la page des viandes est la saucisse seule, pas le hot dog
# monte. Chaque correspondance a ete verifiee a la main sur le document.
# Le bacon et la galette de boeuf ne portent aucune pastille : Five Guys ne
# declare aucun des quatorze dans ces deux lignes. Une case vide ne dit pas
# la meme chose qu'une liste, alors ils restent de cote, comme les burgers.
PONTS = {
    u'Hot Dog': [u'Hot Dog (la saucisse)'],
    u'Pain à hamburger': [u'Pain a hamburger'],
    u'Frites': [u'Frites Mini', u'Frites Grande'],
    u'Loaded fries': [u'Loaded Fries'],
    u'Loaded fries Assaisonnement cajun': [u'Loaded Cajun Fries'],
    u'Base du Milkshake Five Guys': [u'Base du Milkshake',
                                     u'Base du Milkshake, Little'],
    u'Cacahuètes en vrac': [u'Arachides en vrac'],
    u'Grilled Cheese': [u'Grilled Cheese'],
    u'BLT': [u'BLT'],
}


def main():
    if not os.path.exists(PDF):
        print('   fichier absent : %s' % PDF)
        return 1
    r = PdfReader(PDF)
    alertes, rangs = [], []
    pages, base = grille_du_document(r, alertes)
    for page, runs in pages:
        rangs.extend(lis_page(page, runs, base, alertes))
    print(u'   %d lignes marquées lues dans la grille' % len(rangs))
    for a in sorted(set(alertes)):
        print(u'   %s' % a)

    nous = [p['nom'] for p in json.load(io.open(os.path.join(DEST, 'fiveguys.json'),
                                                encoding='utf-8'))]
    inconnus = sorted(set(n for v in PONTS.values() for n in v) - set(nous))
    if inconnus:
        print(u'   ARRÊT : le pont vise des produits absents de fiveguys.json :')
        for n in inconnus:
            print(u'      %s' % n)
        return 1

    par_ligne = {}
    for rang in rangs:
        cle = norme(rang['nom'])
        if cle in par_ligne and par_ligne[cle] != rang['presents']:
            print(u'   ARRÊT : « %s » apparaît deux fois avec deux listes'
                  % rang['nom'])
            return 1
        par_ligne[cle] = rang['presents']

    produits, perdus = {}, []
    for ligne, cibles in PONTS.items():
        presents = par_ligne.get(norme(ligne))
        if presents is None:
            perdus.append(ligne)
            continue
        for n in cibles:
            produits[n] = dict(allergenes=presents, ligne=ligne)
    if perdus:
        print(u'   ARRÊT : le pont part de lignes absentes du document :')
        for n in perdus:
            print(u'      %s' % n)
        return 1

    with io.open(SORTIE, 'w', encoding='utf-8') as f:
        f.write(json.dumps(dict(
            source=u"PDF « Informations nutritionnelles et allergies », "
                   u"restaurants de France, fiveguys.fr",
            lecture=u"grille à quatorze colonnes. Seule la pastille « contient "
                    u"un allergène » est publiée ; les marques 1 et 2, qui "
                    u"parlent des méthodes de fabrication et de cuisson, ne le "
                    u"sont pas. Five Guys monte ses burgers à la commande et "
                    u"laisse leurs lignes vides : rien n'est recomposé à partir "
                    u"des composants.",
            produits=produits,
            sans_ligne_dans_le_document=sorted(n for n in nous
                                               if n not in produits)),
            ensure_ascii=False, indent=1))

    avec = len([v for v in produits.values() if v['allergenes']])
    print(u'   %d de nos produits reliés, %d avec au moins un allergène'
          % (len(produits), avec))
    print(u'   %d produits laissés sans allergènes' % (len(nous) - len(produits)))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
