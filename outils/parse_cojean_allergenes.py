# -*- coding: utf-8 -*-
"""cojean - << ALLERGENES & VALEURS NUTRITIONNELLES >>, le PDF de leur site.

Celui-ci ne coche pas des cases : il ecrit les allergenes en toutes lettres,
dans une colonne << ALLERGENES MAJEURS >>, et il ecrit << aucun >> quand il
n'y en a pas. C'est une declaration, pas une liste d'ingredients a
interpreter.

Deux choses demandent de la precaution :

  - un nom de produit ou une liste d'allergenes peut tenir sur deux ou trois
    lignes. On ne peut donc pas prendre une ligne de texte pour une ligne du
    tableau. Heureusement le document dessine ses rangees : chaque rangee est
    un rectangle large, et ce sont ces rectangles qui decoupent le tableau ;
  - le vocabulaire est libre. Chaque mot rencontre doit figurer dans MOTS,
    sinon on s'arrete : un mot inconnu serait un allergene passe a la trappe.
"""
import collections, io, json, os, re, sys, unicodedata
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
PDF = os.path.join(DEST, 'brut', 'cojean-allergenes.pdf')
SORTIE = os.path.join(DEST, 'cojean-allergenes.json')

NOM = (60.0, 160.0)        # la colonne APPELLATION
ALLERG = (160.0, 205.0)    # la colonne ALLERGENES MAJEURS
HAUT = 500.0               # au-dessus, c'est l'en-tete

MOTS = {
    u'aucun': None,
    u'gluten': 'gluten', u'lait': 'lait', u'oeufs': 'oeuf', u'oeuf': 'oeuf',
    u'soja': 'soja', u'sulfites': 'sulfites', u'moutarde': 'moutarde',
    u'sesame': 'sesame', u'poisson': 'poisson', u'celeri': 'celeri',
    u'arachide': 'arachide', u'arachides': 'arachide',
    u'crustaces': 'crustaces', u'mollusques': 'mollusques', u'lupin': 'lupin',
    u'fruits a coque': 'fruits-a-coque', u'fruits a coques': 'fruits-a-coque',
}


def sans_accent(s):
    s = s.lower().replace(u'\u0153', 'oe')
    s = unicodedata.normalize('NFD', s)
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def norme(s):
    return re.sub(r'[^a-z0-9]+', ' ', sans_accent(s)).strip()


HAUTEUR = (8.0, 45.0)      # une rangee fait entre 8 et 45 points de haut


def rangees(page):
    """Les (bas, haut) des rangees dessinees par le document.

    Le document pose aussi de grands rectangles qui couvrent le tableau
    entier. Les prendre pour des rangees reviendrait a lire tous les
    produits de la page comme un seul, d'ou la borne de hauteur.
    """
    flux = page.get_contents().get_data().decode('latin-1')
    out = set()
    for x, y, w, h in re.findall(
            r'([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+re', flux):
        x, y, w, h = float(x), float(y), float(w), float(h)
        if w > 700 and HAUTEUR[0] < h < HAUTEUR[1] and y < HAUT:
            out.add((round(y, 1), round(y + h, 1)))
    rangs = sorted(out)
    # Deux rangees ne se chevauchent pas : si elles le font, le decoupage
    # n'est pas celui qu'on croit et on prefere ne rien lire.
    for (b1, h1), (b2, h2) in zip(rangs, rangs[1:]):
        if h1 > b2 + 0.5:
            return []
    return rangs


def lis_page(page, alertes):
    runs = []

    def v(t, cm, tm, police, taille):
        if t and t.strip():
            runs.append((round(tm[4], 1), round(tm[5], 1), t.strip()))
    page.extract_text(visitor_text=v)

    out = []
    for bas, haut in rangees(page):
        dedans = [(x, y, t) for x, y, t in runs if bas < y < haut]
        nom = [(y, t) for x, y, t in dedans if NOM[0] <= x < NOM[1]]
        cell = [(y, t) for x, y, t in dedans if ALLERG[0] <= x < ALLERG[1]]
        if not nom:
            continue
        titre = re.sub(r'\s+', ' ', ' '.join(
            t for y, t in sorted(nom, reverse=True))).strip(' ,')
        dit = re.sub(r'\s+', ' ', ' '.join(
            t for y, t in sorted(cell, reverse=True))).strip()
        if not titre or not dit:
            continue
        if norme(dit) == u'allergenes majeurs':
            continue        # la rangee d'en-tete, qui se dessine comme les autres

        presents, inconnus = [], []
        for mot in re.split(r'[,;]', dit):
            mot = norme(mot)
            if not mot:
                continue
            if mot not in MOTS:
                inconnus.append(mot)
            elif MOTS[mot]:
                presents.append(MOTS[mot])
        if inconnus:
            alertes.append(u'mot inconnu dans la colonne des allerg\u00e8nes : %s'
                           % u', '.join(sorted(set(inconnus))))
            continue
        out.append(dict(nom=titre, dit=dit, presents=sorted(set(presents))))
    return out


def main():
    if not os.path.exists(PDF):
        print(u'   fichier absent : %s' % PDF)
        return 1
    r = PdfReader(PDF)
    alertes, rangs = [], []
    for page in r.pages:
        rangs.extend(lis_page(page, alertes))
    print(u'   %d lignes lues' % len(rangs))
    for a in sorted(set(alertes)):
        print(u'   %s' % a)
    if alertes:
        return 1

    par_nom = {}
    for rang in rangs:
        cle = norme(rang['nom'])
        if cle in par_nom and par_nom[cle] != rang['presents']:
            print(u'   ARRÊT : « %s » apparaît deux fois avec deux listes'
                  % rang['nom'])
            return 1
        par_nom[cle] = rang['presents']

    nous = [r['nom'] for r in json.load(
        io.open(os.path.join(DEST, 'cojean.json'), encoding='utf-8'))]
    produits, sans = {}, []
    for n in nous:
        liste = par_nom.get(norme(n))
        if liste:
            produits[n] = dict(allergenes=liste)
        else:
            sans.append(n)

    with io.open(SORTIE, 'w', encoding='utf-8') as f:
        f.write(json.dumps(dict(
            source=u"PDF « ALLERGÈNES & VALEURS NUTRITIONNELLES - Produits » "
                   u"de cojean.fr, édition hiver 2026",
            lecture=u"cojean écrit ses allergènes en toutes lettres dans une "
                    u"colonne dédiée, et « aucun » quand il n'y en a pas. Les "
                    u"rangées du tableau sont découpées par les rectangles que "
                    u"le document dessine, parce qu'un nom ou une liste peut "
                    u"tenir sur plusieurs lignes. Un mot hors du vocabulaire "
                    u"connu arrête la lecture.",
            produits=produits,
            sans_ligne_dans_le_document=sorted(sans)), ensure_ascii=False,
            indent=1))

    print(u'   %d de nos produits reliés, %d laissés sans allergènes'
          % (len(produits), len(sans)))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
