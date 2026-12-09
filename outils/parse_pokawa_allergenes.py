# -*- coding: utf-8 -*-
"""Pokawa - le tableau des allergenes, en lien dans le pied de leur carte.

Un PDF de six pages, une ligne par recette, seize colonnes : les quatorze
allergenes, puis << Vegetarien >> et << Vegan >>, qui ne sont pas des
allergenes et qu'on laisse de cote.

Les colonnes n'ont pas toutes la meme largeur et le document ne trace aucun
filet : leurs abscisses se lisent dans l'en-tete, qui est ecrit en deux
longs blocs ou les mots sont separes par du cretage et non par des espaces.
On avance donc glyphe par glyphe dans le flux, et un creux de plus de 300
millemes ouvre un nouveau mot. << Fruits a coques** >>, trop long, est
ecrit a part sur deux lignes : sans lui, ses croix tomberaient dans la
colonne des mollusques, ce qui serait un contresens grave.

La premiere page porte une phrase de traces valable pour tout le document :
<< Traces de possibles d'oeufs, du poisson... dans nos produits >>. Comme
partout ailleurs, les traces ne sont pas publiees - seules les croix le
sont.
"""
import collections, io, json, os, re, sys, unicodedata
from pypdf import PdfReader
from pypdf.generic import ArrayObject

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
PDF = os.path.join(DEST, 'brut', 'pokawa-allergenes.pdf')
SORTIE = os.path.join(DEST, 'pokawa-allergenes.json')

# Les seize colonnes, dans leur ordre, et ce qu'on en retient. None = une
# colonne lue mais pas publiee : ce n'est pas un allergene.
COLONNES = [
    (u'Oeuf', 'oeuf'), (u'Poisson', 'poisson'), (u'Gluten*', 'gluten'),
    (u'Crustac\u00e9s', 'crustaces'), (u'Lait', 'lait'), (u'Soja', 'soja'),
    (u'C\u00e9leri', 'celeri'), (u'Moutarde', 'moutarde'), (u'S\u00e9same', 'sesame'),
    (u'Lupin', 'lupin'), (u'Mollusques', 'mollusques'),
    (u'Fruits \u00e0 coques**', 'fruits-a-coque'), (u'Arachides', 'arachide'),
    (u'Sulfites', 'sulfites'), (u'V\u00e9g\u00e9tarien', None), (u'Vegan', None),
]
GAUCHE = 240.0          # a gauche, c'est le nom de la recette
CRETAGE_MOT = -300.0    # un creux plus profond que ca separe deux mots


def table_police(police):
    """(largeur par defaut, largeurs, table unicode) d'une police CID."""
    d = police['/DescendantFonts'][0].get_object()
    dw = float(d.get('/DW', 1000))
    W = d.get('/W')
    W = W.get_object() if hasattr(W, 'get_object') else W
    larg, i = {}, 0
    while W and i < len(W):
        def val(k):
            v = W[k]
            return v.get_object() if hasattr(v, 'get_object') else v
        a, s = val(i), val(i + 1)
        if isinstance(s, (list, ArrayObject)):
            for k, w in enumerate(s):
                larg[int(a) + k] = float(w)
            i += 2
        else:
            w = float(val(i + 2))
            for c in range(int(a), int(s) + 1):
                larg[c] = w
            i += 3
    uni = {}
    tu = police.get('/ToUnicode')
    if tu is not None:
        flux = tu.get_object().get_data().decode('latin-1')
        for a, b in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', flux):
            if len(a) == 4:
                uni[int(a, 16)] = ''.join(chr(int(b[k:k + 4], 16))
                                          for k in range(0, len(b), 4))
    return dw, larg, uni


def mots_du_bloc(contenu, depart, taille, dw, larg, uni):
    """Les (abscisse, mot) du bloc TJ pose a cette abscisse.

    On cherche le Tm du flux dont l'abscisse colle a celle que le lecteur
    nous a rendue : les deux ne s'ecrivent pas pareil (247.52 contre
    247.520004), alors on compare des nombres et pas des chaines.
    """
    i = None
    for m in re.finditer(r'([-\d.]+)\s+([-\d.]+)\s+Tm', contenu):
        if abs(float(m.group(1)) - depart) < 0.05:
            i = m.end()
            break
    if i is None:
        return None
    j = contenu.index('[', i)
    k = contenu.index('] TJ', j)
    x, mot, debut, sortie = depart, '', depart, []
    for brut, nombre in re.findall(r'<([0-9A-Fa-f]+)>|([-\d.]+)', contenu[j + 1:k]):
        if brut:
            for q in range(0, len(brut), 4):
                c = int(brut[q:q + 4], 16)
                if not mot:
                    debut = x
                mot += uni.get(c, u'?')
                x += larg.get(c, dw) / 1000.0 * taille
        elif nombre:
            v = float(nombre)
            if v < CRETAGE_MOT and mot:
                sortie.append((debut, mot))
                mot = ''
            x -= v / 1000.0 * taille
    if mot:
        sortie.append((debut, mot))
    return sortie


def runs_de(page):
    out = []

    def v(t, cm, tm, police, taille):
        if t and t.strip():
            out.append((round(tm[4], 2), round(tm[5], 2), t.strip(), taille,
                        police))
    page.extract_text(visitor_text=v)
    return out


def entete(page, runs, alertes):
    """Les abscisses de depart des seize colonnes, ou None."""
    contenu = page.get_contents().get_data().decode('latin-1')
    trouves = []
    for x, y, t, taille, police in runs:
        if t.startswith(u'Oeuf Poisson') or t.startswith(u'Arachides Sulfites'):
            # La police du bloc nous est donnee par le lecteur. La deviner
            # reviendrait a lire l'en-tete avec la table d'une autre, et
            # c'est ainsi qu'on finit par prendre un S pour un point
            # d'interrogation.
            dw, larg, uni = table_police(police)
            mots = mots_du_bloc(contenu, x, taille, dw, larg, uni)
            if not mots:
                alertes.append(u"un bloc d'en-t\u00eate illisible, page ignor\u00e9e")
                return None
            trouves.extend(mots)
        elif t == u'Fruits \u00e0':
            trouves.append((x, u'Fruits \u00e0 coques**'))
    trouves.sort()
    lus = [m for x, m in trouves]
    attendus = [nom for nom, cle in COLONNES]
    if lus != attendus:
        alertes.append(u"l'en-t\u00eate ne dit plus la m\u00eame chose : %s"
                       % u' / '.join(lus))
        return None
    bornes = [x for x, m in trouves]
    if any(b >= a for b, a in zip(bornes, bornes[1:])):
        alertes.append(u'les colonnes ne se suivent plus, page ignor\u00e9e')
        return None
    return bornes


def croix_du_flux(page):
    """Les (abscisse, hauteur) de chaque croix, lues dans le flux.

    Le lecteur, lui, recolle parfois deux croix voisines en un seul bloc
    << x x >> et ne rend que l'abscisse de la premiere : la seconde serait
    perdue, et avec elle un allergene. On avance donc glyphe par glyphe.
    """
    contenu = page.get_contents().get_data().decode('latin-1')
    polices = {}
    for nom in page['/Resources']['/Font']:
        p = polices[nom] = {}
        p['dw'], p['larg'], p['uni'] = table_police(
            page['/Resources']['/Font'][nom].get_object())

    jetons = re.findall(
        r'/(\w+)\s+([\d.]+)\s+Tf|([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+'
        r'([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+Tm|\[(.*?)\]\s*TJ|'
        r'<([0-9A-Fa-f]+)>\s*Tj', contenu, re.S)
    police, taille, x, y = None, 0.0, 0.0, 0.0
    sortie = []

    def glyphes(bloc):
        nonlocal x
        morceaux = re.findall(r'<([0-9A-Fa-f]+)>|([-\d.]+)', bloc)
        # Une croix est seule dans son bloc. Sans cette condition, le x de
        # << Exotic >> ou de << Mix gyozas >> passerait pour une case cochee.
        lettres = [int(b[q:q + 4], 16) for b, n in morceaux if b
                   for q in range(0, len(b), 4)]
        seules = police is not None and bool(lettres) and all(
            police['uni'].get(c) == 'x' for c in lettres)
        for brut, nombre in morceaux:
            if brut:
                for q in range(0, len(brut), 4):
                    c = int(brut[q:q + 4], 16)
                    if seules:
                        sortie.append((x, y))
                    x += police['larg'].get(c, police['dw']) / 1000.0 * taille
            elif nombre:
                if police:
                    x -= float(nombre) / 1000.0 * taille

    for j in jetons:
        if j[0]:
            police, taille = polices.get('/' + j[0]), float(j[1])
        elif j[2]:
            x, y = float(j[6]), float(j[7])
        elif j[8]:
            glyphes(j[8])
        elif j[9]:
            glyphes('<%s>' % j[9])
    return sortie


def lis_page(page, alertes):
    runs = runs_de(page)
    bornes = entete(page, runs, alertes)
    if bornes is None:
        return []

    def colonne(x):
        for k in range(len(bornes) - 1, -1, -1):
            if bornes[k] <= x:
                return k if (k + 1 == len(bornes) or x < bornes[k + 1]) else None
        return None

    # Contre-epreuve : autant de croix dans le flux que dans le texte rendu
    # par le lecteur. Les deux comptent autrement, et c'est l'interet.
    lues = croix_du_flux(page)
    attendues = len(re.findall(r'(?<=\s)x(?=\s|$)', page.extract_text()))
    if len(lues) != attendues:
        alertes.append(u'%d croix lues dans le flux contre %d dans le texte, '
                       u'page ignorée' % (len(lues), attendues))
        return []

    croix = []
    for x, y in lues:
        if x < GAUCHE:
            continue
        k = colonne(x)
        if k is None:
            alertes.append(u'une croix hors des colonnes, page ignor\u00e9e')
            return []
        croix.append((y, k))

    noms = {}
    for x, y, t, taille, police in runs:
        if x < GAUCHE and len(t) > 2 and not t.startswith(u'Version du'):
            noms.setdefault(y, []).append((x, t))

    # Les croix d'une meme ligne ne sont pas toutes posees exactement a la
    # meme hauteur : un demi-point separe parfois deux cases voisines. On les
    # regroupe en bandes avant de chercher leur nom, sinon une ligne se
    # dedouble et la seconde moitie se retrouve sans recette en face.
    cases = collections.defaultdict(set)
    bande = None
    for y, k in sorted(croix, reverse=True):
        if bande is None or bande - y > 2:
            bande = y
        cases[bande].add(k)

    out, pris = [], set()
    for y in sorted(cases, reverse=True):
        proches = sorted((abs(yn - y), yn) for yn in noms if yn not in pris)
        if not proches or proches[0][0] > 4:
            alertes.append(u'des croix sans nom de recette en face, page ignor\u00e9e')
            return []
        yn = proches[0][1]
        pris.add(yn)
        nom = re.sub(r'\s+', ' ', ' '.join(t for x, t in sorted(noms[yn]))).strip()
        out.append(dict(nom=nom, presents=sorted(set(
            COLONNES[k][1] for k in cases[y] if COLONNES[k][1]))))
    return out


# Nos noms viennent de leur carte en ligne, les leurs du tableau : les deux
# ecrivent les memes plats autrement. Chaque correspondance a ete verifiee a
# la main, ligne par ligne.
#
# Ce qui reste de cote, et pourquoi :
#   - Chirashi Avocat, Chirashi Hawaien, Green Chirashi : leur tableau les
#     decline par poisson (saumon / thon), notre carte non. On ne choisit
#     pas a leur place lequel des deux notre ligne decrit ;
#   - toute la famille Exotic Hot Satay : leur tableau n'en donne qu'une
#     ligne, sans proteine. La poser sur la version crevettes effacerait
#     les crustaces ;
#   - Hot Poke Curry Massaman, sauf le poulet katsu : meme raison, une
#     seule ligne pour sept variantes ;
#   - Veggie Poke, Smart Poke Tropical Veggie, Spicy Chirashi Super
#     Proteine, Poke Hyper Proteine Poulet Thon : aucune ligne ne leur
#     correspond sans deviner.
PONTS = {
    u'LE POK\u00e9 DE DIEGO Saumon': u'Pok\u00e9 De Diego Saumon',
    u'LE POK\u00e9 DE DIEGO POULET TERIYAKI': u'Pok\u00e9 De Diego Poulet Teriyaki',
    u'LE POK\u00e9 DE DIEGO CREVETTES': u'Pok\u00e9 De Diego Crevettes',
    u'LE POK\u00e9 DE DIEGO THON': u'Pok\u00e9 De Diego Thon',
    u'LE POK\u00e9 DE DIEGO Falafels': u'Pok\u00e9 De Diego Falafels',
    u'LE Pok\u00e9 de diego Poulet Katsu': u'Pok\u00e9 De Diego Poulet katsu',
    u'Le Pok\u00e9 de diego Aiguillettes V\u00e9g\u00e9tales':
        u'Pok\u00e9 De Diego Aiguillettes v\u00e9g\u00e9tales',
    u'Pok\u00e9 Saumon': u'Pok\u00e9 signature Saumon',
    u'Pok\u00e9 Poulet Teriyaki': u'Pok\u00e9 signature Poulet Teriyaki',
    u'Pok\u00e9 Poulet Katsu': u'Pok\u00e9 signature Poulet Katsu',
    # leur ligne couvre le thon et le superprot, elle le dit elle-meme
    u'Pok\u00e9 Thon': u'Pok\u00e9 signature Thon ou superprot',
    u'Pok\u00e9 Super Prot\u00e9ine': u'Pok\u00e9 signature Thon ou superprot',
    u'Pok\u00e9 Crevettes': u'Pok\u00e9 signature Crevettes',
    u'Pok\u00e9 Falafels': u'Pok\u00e9 signature Falafels',
    u'Pok\u00e9 Aiguillettes V\u00e9g\u00e9tales':
        u'Pok\u00e9 signature Aiguillettes v\u00e9g\u00e9tales',
    u'Spicy Chirashi Saumon': u'Spicy Chirashi Saumon',
    u'Spicy Chirashi Poulet Teriyaki': u'Spicy Chirashi Poulet',
    u'Spicy Chirashi Poulet Katsu': u'Spicy Chirashi Katsu',
    u'Spicy Chirashi tHON': u'Spicy Chirashi Thon',
    u'Spicy Chirashi Crevettes': u'Spicy Chirashi Crevettes',
    u'Spicy Chirashi Aiguillettes V\u00e9g\u00e9tales':
        u'Spicy Chirashi Aiguillettes v\u00e9g\u00e9tales',
    u'Smart Pok\u00e9 Poulet Teriyaki': u'Smart pok\u00e9 Poulet',
    u'Smart Pok\u00e9 Gyozas Poulet': u'Smart pok\u00e9 Gyozas au poulet',
    u'Smart Pok\u00e9 Gyozas L\u00e9gumes': u'Smart pok\u00e9 Gyozas aux l\u00e9gumes',
    u'Smart Pok\u00e9 Falafels': u'Smart pok\u00e9 Falafels',
    u'POK\u00c9 HYPER PROT\u00c9IN\u00c9 SAUMON': u'Pok\u00e9 Hyper Prot\u00e9ine Saumon',
    u'Pok\u00e9 Hyper Prot\u00e9in\u00e9 Poulet Teriyaki':
        u'Pok\u00e9 Hyper Prot\u00e9ine Poulet Teriyaki',
    u'Pok\u00e9 Hyper Prot\u00e9in\u00e9 Crevettes': u'Pok\u00e9 Hyper Prot\u00e9ine Crevettes',
    u'Pok\u00e9 Hyper Prot\u00e9in\u00e9 Falafels': u'Pok\u00e9 Hyper Prot\u00e9ine Falafels',
    u'Pok\u00e9 Hyper Prot\u00e9in\u00e9 Poulet Katsu':
        u'Pok\u00e9 Hyper Prot\u00e9ine Poulet Katsu',
    u'Pok\u00e9 Hyper Prot\u00e9in\u00e9 Aiguillettes V\u00e9g\u00e9tales':
        u'Pok\u00e9 Hyper Prot\u00e9ine Aiguillettes v\u00e9g\u00e9tales',
    u'Hot Pok\u00e9 Curry Massaman Poulet Katsu': u'Massaman Poulet katsu',
}


def norme(s):
    s = s.lower().replace(u'\u0153', 'oe')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def main():
    if not os.path.exists(PDF):
        print(u'   fichier absent : %s' % PDF)
        return 1
    r = PdfReader(PDF)
    alertes, rangs = [], []
    for page in r.pages:
        rangs.extend(lis_page(page, alertes))
    print(u'   %d lignes lues dans le tableau' % len(rangs))
    for a in sorted(set(alertes)):
        print(u'   %s' % a)

    par_ligne = {}
    for rang in rangs:
        cle = norme(rang['nom'])
        if cle in par_ligne and par_ligne[cle] != rang['presents']:
            print(u'   ARR\u00caT : \u00ab %s \u00bb appara\u00eet deux fois avec deux listes'
                  % rang['nom'])
            return 1
        par_ligne[cle] = rang['presents']

    nous = [r['nom'] for r in json.load(
        io.open(os.path.join(DEST, 'pokawa.json'), encoding='utf-8'))]
    absents = sorted(n for n in PONTS if n not in nous)
    perdus = sorted(set(v for v in PONTS.values() if norme(v) not in par_ligne))
    if absents or perdus:
        print(u'   ARR\u00caT : le pont ne tient plus.')
        for n in absents:
            print(u'      \u00ab %s \u00bb ne fait plus partie de nos produits' % n)
        for n in perdus:
            print(u'      \u00ab %s \u00bb a disparu du tableau' % n)
        return 1

    produits = {}
    for n in nous:
        if n in PONTS:
            liste = par_ligne[norme(PONTS[n])]
            if liste:
                produits[n] = dict(allergenes=liste, ligne=PONTS[n])

    with io.open(SORTIE, 'w', encoding='utf-8') as f:
        f.write(json.dumps(dict(
            source=u"Tableau des allerg\u00e8nes France de Pokawa (PDF en lien dans "
                   u"le pied de leur carte), version du 26/08/2026",
            lecture=u"seules les croix sont publi\u00e9es. La phrase de traces en "
                    u"t\u00eate du document vaut pour tout le menu et n'est pas une "
                    u"d\u00e9claration de pr\u00e9sence. Les colonnes V\u00e9g\u00e9tarien et Vegan "
                    u"sont lues pour tenir le compte des seize colonnes, mais ne "
                    u"sont pas des allerg\u00e8nes.",
            produits=produits,
            sans_ligne_utilisable=sorted(n for n in nous if n not in produits)),
            ensure_ascii=False, indent=1))

    print(u'   %d de nos produits reli\u00e9s, %d laiss\u00e9s sans allerg\u00e8nes'
          % (len(produits), len(nous) - len(produits)))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
