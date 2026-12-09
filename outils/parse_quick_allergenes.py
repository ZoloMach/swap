# -*- coding: utf-8 -*-
"""Quick - le tableau des allergenes, un PDF ou les marques sont des pastilles.

Quick publie un document a part de sa brochure nutritionnelle : une grille de
quatorze colonnes, une par allergene a declaration obligatoire, et une ligne
par produit. Les cases ne portent pas de texte mais une pastille dessinee avec
une police de symboles. La legende du document dit laquelle est laquelle :

    pastille pleine = Presence        pastille creuse = Traces

On ne publie que la presence. Les traces disent le risque de la friteuse et du
fournisseur, pas la recette - Quick l'ecrit lui-meme en tete du document.

Lire ce tableau comme du texte ne marche pas : l'extraction rend les pastilles
d'une ligne collees les unes aux autres, sans dire dans quelle colonne chacune
tombe. On lit donc le flux de la page, on suit la matrice du texte, et on
calcule l'abscisse de chaque pastille. Chaque pastille doit alors tomber sur
une colonne de l'en-tete, sinon on ne sait pas lire la page et on s'arrete.

Une ligne du PDF couvre parfois plusieurs produits de notre carte
(<< Giant / Giant Max / Mega Giant >>) : ils partagent la meme recette de base
et la meme ligne. On les relie un par un, et un produit qu'on ne sait pas
relier reste sans allergenes.
"""
import collections, io, json, os, re, sys, unicodedata
from pypdf import PdfReader
from pypdf.generic import ContentStream

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
PDF = os.path.join(DEST, 'brut', 'quick-allergenes.pdf')
SORTIE = os.path.join(DEST, 'quick-allergenes.json')

# Les colonnes, dans l'ordre alphabetique francais ou Quick les range.
COLONNES = ['sulfites', 'arachide', 'celeri', 'crustaces', 'fruits-a-coque',
            'gluten', 'sesame', 'lait', 'lupin', 'mollusques', 'moutarde',
            'oeuf', 'poisson', 'soja']
# Les en-tetes sont ecrits en biais ; leur abscisse donne la colonne.
ENTETES = ['Anhydride Sulfureux', 'Arachides', 'Céleri', 'Crustacés',
           'Fruits à coque', 'Gluten', 'Graines de sésame', 'Lait de vache',
           'Lupin', 'Mollusques', 'Moutarde', 'Œuf', 'Poisson', 'Soja']

PRESENCE, TRACES = 31, 29      # les deux codes de la police de symboles
LARGEURS = {29: 834, 30: 250, 31: 834}
ECART_MAX = 8.0                # une pastille plus loin que ca de sa colonne


def glyphes(reader, page):
    """(x, y, code) de chaque pastille, en suivant la matrice du texte."""
    cs = ContentStream(page.get_contents(), reader)
    polices = page['/Resources']['/Font']
    ding = set(n for n, f in polices.items()
               if 'EuropeanPi' in str(f.get_object().get('/BaseFont', '')))
    tm = tlm = [1, 0, 0, 1, 0, 0]
    police, taille, tl = None, 0.0, 0.0
    out = []
    for ops, op in cs.operations:
        o = op.decode() if isinstance(op, bytes) else str(op)
        if o == 'BT':
            # tm et tlm doivent rester deux listes distinctes : la fin
            # d'un Tj avance tm, et si les deux noms designaient la meme
            # liste, toute la ligne suivante partirait de travers.
            tlm = [1, 0, 0, 1, 0, 0]
            tm = list(tlm)
        elif o == 'Tf':
            police, taille = str(ops[0]), float(ops[1])
        elif o == 'TL':
            tl = float(ops[0])
        elif o == 'Tm':
            tlm = [float(x) for x in ops]
            tm = list(tlm)
        elif o in ('Td', 'TD'):
            if o == 'TD':
                tl = -float(ops[1])
            tlm = [tlm[0], tlm[1], tlm[2], tlm[3],
                   tlm[4] + float(ops[0]) * tlm[0], tlm[5] + float(ops[1]) * tlm[3]]
            tm = list(tlm)
        elif o == 'T*':
            tlm = [tlm[0], tlm[1], tlm[2], tlm[3], tlm[4], tlm[5] - tl * tlm[3]]
            tm = list(tlm)
        elif o in ('Tj', 'TJ'):
            items = ops[0] if o == 'TJ' else [ops[0]]
            x = tm[4]
            for it in items:
                if isinstance(it, (int, float)):
                    x -= float(it) / 1000.0 * taille * tm[0]
                    continue
                crus = it.original_bytes if hasattr(it, 'original_bytes') else bytes(it)
                for c in crus:
                    if police in ding and c in (PRESENCE, TRACES):
                        out.append((x, round(tm[5], 1), c))
                    larg = LARGEURS.get(c, 500) if police in ding else 500
                    x += larg / 1000.0 * taille * tm[0]
            tm[4] = x
    return out


def textes(page):
    """(x, y, texte) de ce qui n'est pas une pastille."""
    out = []

    def v(t, cm, tm, font, size):
        bf = str(font.get('/BaseFont', '')) if isinstance(font, dict) else ''
        if t and t.strip() and 'EuropeanPi' not in bf:
            out.append((round(tm[4], 1), round(tm[5], 1), t.strip()))
    page.extract_text(visitor_text=v)
    return out


def colonnes_de(txt):
    """L'abscisse de chaque colonne, prise sur son en-tete en biais."""
    pos = {}
    for x, y, t in txt:
        t = re.sub(r'\s+', ' ', t)
        for e in ENTETES:
            if t.startswith(e) and e not in pos:
                pos[e] = x
    manquants = [e for e in ENTETES if e not in pos]
    if len(manquants) > 2:
        raise ValueError(u'en-tetes introuvables : %s' % ', '.join(manquants))
    # Les en-tetes sont regulierement espaces : on complete les manquants par
    # le pas de la grille plutot que de deviner.
    connus = sorted((ENTETES.index(e), x) for e, x in pos.items())
    pas = (connus[-1][1] - connus[0][1]) / float(connus[-1][0] - connus[0][0])
    base = connus[0][1] - connus[0][0] * pas
    return [base + k * pas for k in range(14)]


def lis_page(reader, page):
    txt = textes(page)
    col = colonnes_de(txt)
    gauche = col[0] - 20
    # Le nom d'un produit et ses pastilles ne sont pas poses exactement sur la
    # meme ligne de base : un ou deux points d'ecart. On regroupe donc avec une
    # tolerance, sinon la moitie des lignes perdrait son nom.
    # Les noms de produits tiennent dans une colonne etroite, a 44 points du
    # bord. Autour traine le cartouche de l'imprimeur (<< PANTONE WARM >>,
    # << A NOUS RETOURNER SIGNEE >>), qui volerait son nom a une ligne.
    noms = collections.defaultdict(list)
    for x, y, t in txt:
        if 40 <= x < 130:
            noms[round(y)].append((x, t))
    cases = collections.defaultdict(list)
    for x, y, c in glyphes(reader, page):
        if x < gauche:
            continue                      # la legende, en haut a gauche
        k = min(range(14), key=lambda i: abs(col[i] - 4.9 - x))
        ecart = abs(col[k] - 4.9 - x)
        if ecart > ECART_MAX:
            raise ValueError(u'pastille a %.1f pt de sa colonne : page illisible' % ecart)
        cases[round(y)].append((k, c))
    out = []
    pris = set()
    for y in sorted(cases, reverse=True):
        proches = sorted((abs(yn - y), yn) for yn in noms if yn not in pris)
        if not proches or proches[0][0] > 4:
            continue
        yn = proches[0][1]
        pris.add(yn)
        l = {'cases': cases[y], 'nom': noms[yn]}
        nom = re.sub(r'\s+', ' ', ' '.join(t for x, t in sorted(l['nom']))).strip()
        if len(nom) < 3:
            continue
        out.append(dict(
            nom=nom,
            presents=sorted(set(COLONNES[k] for k, c in l['cases'] if c == PRESENCE)),
            traces=sorted(set(COLONNES[k] for k, c in l['cases'] if c == TRACES))))
    return out


def norme(s):
    s = s.lower().replace(u'œ', 'oe')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    # On enleve les appels de note du PDF et la quantite de la boite, qui ne
    # changent pas la recette. Le reste des parentheses, lui, la decrit
    # (<< La Quick Box (Cheesy, Chicken Dips...) >>) : l'effacer ferait passer
    # quatre boites differentes pour la meme.
    s = re.sub(r'\(\s*\**\s*\)|\*', ' ', s)
    s = re.sub(r'\(\s*par\s+\d+\s*\)', ' ', s)
    s = s.replace('&', ' et ').replace('®', ' ').replace('™', ' ')
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


# Les noms du tableau et ceux de notre carte ne sont pas toujours ecrits
# pareil. Chaque ligne ci-dessous a ete verifiee a la main sur le PDF, et on
# ne relie que ce qui designe le meme produit :
#  - la meme recette a plusieurs tailles (une frite reste une frite) ;
#  - une orthographe ou un ordre de mots qui change ;
#  - une ligne qui nomme plusieurs produits d'un coup.
# On ne compose jamais une recette a partir de deux lignes (frites + sauce) :
# Quick ne l'a pas publiee comme ca.
PONTS = {
    u'Giant': [u'Giant Original'],
    u'Supreme Chicken Spicy': [u'Suprême Spicy Chicken'],
    u'Double Cheeseburger Bacon - Bacon de poulet': [u'Double Cheeseburger Bacon'],
    u'Remarquable Poulet raclette bacon': [u'Remarquable Poulet raclette bacon'],
    u'Frites': [u'Petite Frites', u'Moyenne Frites', u'Grande Frites'],
    u'Rustiques': [u'Petite Rustiques', u'Moyenne Rustiques', u'Grande Rustiques'],
    u'Cup Kiri': [u'Accompagnement cup kiri'],
    u'Cup Curry mango': [u'Sauce Cup Curry Mango'],
    u'Cup giant': [u'Sauce Cup GIANT'],
    u'Cup long bacon': [u'Sauce Cup Long Bacon'],
    u"Cup Quick'n toast": [u"Sauce Cup Quick'N Toast"],
    u'Cup supreme spicy': [u'Sauce Cup Suprême Spicy'],
    u'Cup tartare': [u'Sauce Cup Tartare'],
    u'Cup Sauce Facon Nacho Cheese XXL': [u'Sauce Cup XXL façon nacho cheese'],
    u'Sauce squeeze Giant': [u'Giant Lesieur SQUEEZE'],
    u"Sauce squeeze Quick N'TOAST": [u"Quick'n Toast Lesieur SQUEEZE"],
    u'Sauce squeeze Supreme spicy': [u'Suprême SQUEEZE'],
    u'Vinaigrette balsamique dosette': [u'Dosette sauce salade vinaigre balsamique'],
    u'Sauce fromage blanc ciboulette': [u'Dosette sauce salade Fromage blanc ciboulette'],
    u'Mini Yop fraise': [u'Mini yop Fraise 100 gr'],
    u'Milkshake Parfum Bubble gum': [u'Milshake Bubble Gum'],
    u'Frappe Caramel Espresso': [u'Frappé Caramel Expresso'],
    u'Latte': [u'Café latte'],
    u'Latte Pumpkin Spice': [u'Pumpkin spice latte'],
    u'Mocha, Chocolat, Cappuccino': [u'Mocha Lavazza', u'Chocolat Chaud', u'Cappuccino Lavazza'],
    u'Softy CARAMEL (Crème glacée + nappage caramel + noisettes camélisées)':
        [u'Softy CARAMEL'],
    u'Softy CHOCO (Crème glacée + nappage choco + noisettes camélisées) ACCORD DATE':
        [u'Softy CHOCO'],
    u'Softy Bubble Gum (Crème glacée + Sauce bubble gum avec inclusion de':
        [u'Softy Bubble Gum'],
    u'Grand Softy Gourmand CARAMEL (Nappage caramel + crème glacée + crème '
    u'fouettée + nappage caramel + noisettes caramélisées)':
        [u'Grand Softy Gourmand CARAMEL fouettée + nappage CARAMEL + noisettes'],
    u'Grand Softy Gourmand CHOCO (Nappage chocolat + crème glacée + crème '
    u'fouettée + nappage chocolat + noisettes caramélisées)':
        [u'Grand Softy Gourmand CHOCOLAT fouettée + nappageCHOCOLAT + noisettes'],
}


def main():
    if not os.path.exists(PDF):
        print('   fichier absent : %s' % PDF)
        return 1
    r = PdfReader(PDF)
    rangs = []
    for page in r.pages:
        rangs.extend(lis_page(r, page))
    print(u'   %d lignes lues dans le tableau' % len(rangs))

    nous = [p['nom'] for p in json.load(io.open(os.path.join(DEST, 'quick.json'),
                                                encoding='utf-8'))]
    # Un meme nom normalise peut couvrir plusieurs de nos produits : la boite
    # de quatre et celle de sept ont la meme recette, donc la meme ligne.
    par_nom = collections.defaultdict(list)
    for n in nous:
        par_nom[norme(n)].append(n)

    # Le pont est verifie dans les deux sens : une cible qui n'existe pas chez
    # nous est une erreur de recopie, et on s'arrete plutot que de publier.
    ponts = dict((norme(k), v) for k, v in PONTS.items())
    inconnus = sorted(set(n for v in PONTS.values() for n in v) - set(nous))
    if inconnus:
        print(u'   ARRET : le pont vise des produits absents de quick.json :')
        for n in inconnus:
            print(u'      %s' % n)
        return 1

    produits, bouts_vus = {}, set()
    for rang in rangs:
        # Une ligne couvre parfois plusieurs produits, separes par des barres.
        for bout in re.split(r'\s*/\s*', rang['nom']):
            cle = norme(bout)
            bouts_vus.add(cle)
            for notre in ponts.get(cle, par_nom.get(cle, [])):
                if notre not in produits:
                    produits[notre] = dict(allergenes=rang['presents'], ligne=rang['nom'])
    perdus = [k for k in ponts if k not in bouts_vus]
    if perdus:
        print(u'   ARRET : le pont part de lignes absentes du PDF :')
        for k in perdus:
            print(u'      %s' % k)
        return 1
    sans_ligne = [n for n in nous if n not in produits]

    with io.open(SORTIE, 'w', encoding='utf-8') as f:
        f.write(json.dumps(dict(
            source=u"PDF « Allergènes des produits Quick », valable à partir du "
                   u"10-11-2026, quick.fr",
            lecture=u"grille de pastilles lue par la géométrie : pastille pleine = "
                    u"présence, pastille creuse = traces. Seule la présence est "
                    u"publiée ; Quick écrit lui-même que les traces couvrent le "
                    u"risque de contamination croisée en cuisine.",
            produits=produits,
            sans_ligne_dans_le_pdf=sorted(sans_ligne)), ensure_ascii=False, indent=1))

    avec = len([v for v in produits.values() if v['allergenes']])
    print(u'   %d de nos produits relies, %d avec au moins un allergène'
          % (len(produits), avec))
    print(u'   %d produits sans ligne trouvée dans le PDF' % len(sans_ligne))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
