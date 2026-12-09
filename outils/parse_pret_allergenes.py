# -*- coding: utf-8 -*-
"""Pret A Manger - le guide des allergenes, une grille de cases a cocher.

Pret publie un PDF a part de ses fiches produit : vingt-six colonnes, une par
allergene, et une ligne par produit. Son introduction dit la regle :
<< Si un produit contient un allergene, vous trouverez une croix dans la case
correspondante. >> Les deux premieres colonnes, elles, ne parlent pas
d'allergenes mais de regime (Vegetariens, Vegan) et portent un Y ; on les
laisse de cote.

Pret detaille plus que la loi : il ne dit pas << fruits a coque >> mais
<< noix de cajou >>, pas << gluten >> mais << blé >> ou << orge >>. On ramene
ces colonnes fines aux quatorze cles de l'app, en gardant la regle que Pret
enonce lui-meme : une cereale contenant du gluten vaut gluten, un fruit a
coque vaut fruits-a-coque.

La grille ne se laisse pas lire comme du texte : les croix d'une ligne
arrivent collees, et les en-tetes, ecrits en biais, sortent en un seul bloc.
On lit donc le flux de la page. Les colonnes viennent des traits du tableau,
qui sont dessines, et chaque croix de sa position calculee au fil du texte.
Une croix qui ne tombe dans aucune colonne arrete la lecture de la page.
"""
import collections, io, json, os, re, sys, unicodedata
from pypdf import PdfReader
from pypdf.generic import ContentStream

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
PDF = os.path.join(DEST, 'brut', 'pret-allergenes.pdf')
SORTIE = os.path.join(DEST, 'pret-allergenes.json')

# Les colonnes, dans l'ordre ou Pret les range. Les deux premieres ne sont pas
# des allergenes : ce sont les regimes, marques d'un Y et non d'une croix.
REGIMES = ['vegetariens', 'vegan']
COLONNES = [
    'arachide', 'fruits-a-coque', 'fruits-a-coque', 'fruits-a-coque',
    'fruits-a-coque', 'fruits-a-coque', 'fruits-a-coque', 'fruits-a-coque',
    'fruits-a-coque',                                    # amande -> noix
    'sesame',
    'gluten', 'gluten', 'gluten', 'gluten', 'gluten', 'gluten',  # orge -> ble
    'crustaces', 'celeri', 'oeuf', 'poisson', 'lait', 'lupin', 'mollusques',
    'moutarde', 'soja', 'sulfites']
# Les memes, telles que Pret les ecrit, pour verifier qu'on lit bien la bonne
# grille : l'en-tete anglais sort en un seul bloc, qu'on compare mot pour mot.
# L'en-tete anglais ne sort pas d'un seul bloc selon les pages : on le
# verifie en deux morceaux, recolles dans le texte de la page. Les deux
# ensemble fixent l'ordre des vingt-six colonnes sans ambiguite.
ENTETE = (u'Peanut Almond Brazil Nuts Cashews Hazelnut Macadamia Pecan '
          u'Pistachio Walnut Sesame Barley Kamut (Wheat) Oats Rye '
          u'Spelt (Wheat) Wheat',
          u'Crustacean Celery and celeriac Egg Fish Milk '
          u'Lupin Molluscs Mustard Soya Sulphites')

CROIX = u'a'       # la croix, telle que la police la rend en texte
REGIME = u'Y'      # le Y des colonnes de regime


def largeurs(police):
    """CID -> largeur, pour une police composite (Identity-H)."""
    desc = police.get('/DescendantFonts')
    if not desc:
        return {}, 1000.0
    d = desc[0].get_object()
    par_defaut = float(d.get('/DW', 1000))
    w, out = d.get('/W'), {}
    if w:
        w = [x.get_object() if hasattr(x, 'get_object') else x for x in w]
        i = 0
        while i < len(w):
            if i + 1 < len(w) and isinstance(w[i + 1], list):
                debut = int(w[i])
                for k, val in enumerate(w[i + 1]):
                    out[debut + k] = float(val)
                i += 2
            elif i + 2 < len(w):
                for c in range(int(w[i]), int(w[i + 1]) + 1):
                    out[c] = float(w[i + 2])
                i += 3
            else:
                break
    return out, par_defaut


def mul(a, b):
    return [a[0]*b[0] + a[1]*b[2], a[0]*b[1] + a[1]*b[3],
            a[2]*b[0] + a[3]*b[2], a[2]*b[1] + a[3]*b[3],
            a[4]*b[0] + a[5]*b[2] + b[4], a[4]*b[1] + a[5]*b[3] + b[5]]


def marques(reader, page):
    """(x, y, signe) de chaque croix et de chaque Y, position calculee."""
    polices = page['/Resources']['/Font']
    infos = {}
    for nom, ref in polices.items():
        f = ref.get_object()
        w, dw = largeurs(f)
        uni = {}
        to = f.get('/ToUnicode')
        if to is not None:
            flux = to.get_object().get_data().decode('latin-1', 'replace')
            for a, b in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', flux):
                if len(a) == 4 and len(b) >= 4:
                    try:
                        uni[int(a, 16)] = unichr_(int(b[:4], 16))
                    except ValueError:
                        pass
        infos[str(nom)] = (w, dw, uni)

    cs = ContentStream(page.get_contents(), reader)
    tm = tlm = [1, 0, 0, 1, 0, 0]
    police, taille, tl = None, 0.0, 0.0
    out = []
    for args, op in cs.operations:
        o = op.decode() if isinstance(op, bytes) else str(op)
        if o == 'BT':
            # tm et tlm doivent rester deux listes distinctes : la fin
            # d'un Tj avance tm, et si les deux noms designaient la meme
            # liste, toute la ligne suivante partirait de travers.
            tlm = [1, 0, 0, 1, 0, 0]
            tm = list(tlm)
        elif o == 'Tf':
            police, taille = str(args[0]), float(args[1])
        elif o == 'TL':
            tl = float(args[0])
        elif o == 'Tm':
            tlm = [float(x) for x in args]
            tm = list(tlm)
        elif o in ('Td', 'TD'):
            if o == 'TD':
                tl = -float(args[1])
            tlm = mul([1, 0, 0, 1, float(args[0]), float(args[1])], tlm)
            tm = list(tlm)
        elif o == 'T*':
            tlm = mul([1, 0, 0, 1, 0, -tl], tlm)
            tm = list(tlm)
        elif o in ('Tj', 'TJ'):
            w, dw, uni = infos.get(police, ({}, 1000.0, {}))
            items = args[0] if o == 'TJ' else [args[0]]
            # Une croix est seule dans sa case : le bloc de texte qui la
            # dessine ne contient qu'elle (parfois deux ou trois, ecartees
            # par un decalage). Un nom de produit, lui, fait une phrase.
            # On ne peut pas se fier a la police : le document dessine la
            # meme croix tantot avec une police a elle, tantot avec celle
            # du texte courant.
            codes = []
            for it in items:
                if isinstance(it, (int, float)):
                    continue
                crus = it.original_bytes if hasattr(it, 'original_bytes') else bytes(it)
                for k in range(0, len(crus) - 1, 2):
                    codes.append(crus[k] * 256 + crus[k + 1])
            seule = bool(codes) and all(uni.get(c) == CROIX for c in codes)
            x = tm[4]
            for it in items:
                if isinstance(it, (int, float)):
                    x -= float(it) / 1000.0 * taille * tm[0]
                    continue
                crus = it.original_bytes if hasattr(it, 'original_bytes') else bytes(it)
                for k in range(0, len(crus) - 1, 2):
                    cid = crus[k] * 256 + crus[k + 1]
                    if seule:
                        out.append((x, round(tm[5], 1), CROIX))
                    x += w.get(cid, dw) / 1000.0 * taille * tm[0]
            tm[4] = x
    return out


def unichr_(n):
    return chr(n)


def chemins_de(reader, page):
    """Les traces dessines de la page, ramenes aux coordonnees de la page."""
    cs = ContentStream(page.get_contents(), reader)
    ctm = [1, 0, 0, 1, 0, 0]
    pile, pts, chemins = [], [], []
    for args, op in cs.operations:
        o = op.decode() if isinstance(op, bytes) else str(op)
        if o == 'q':
            pile.append(list(ctm))
        elif o == 'Q' and pile:
            ctm = pile.pop()
        elif o == 'cm':
            ctm = mul([float(x) for x in args], ctm)
        elif o in ('m', 'l'):
            x, y = float(args[0]), float(args[1])
            pts.append((x*ctm[0] + y*ctm[2] + ctm[4], x*ctm[1] + y*ctm[3] + ctm[5]))
            if o == 'm' and len(pts) > 1:
                chemins.append(pts[:-1])
                pts = pts[-1:]
        elif o in ('h', 'f', 'f*', 'n', 'S', 'B'):
            if pts:
                chemins.append(pts)
                pts = []
    return chemins


def colonnes(reader, page):
    """Les bornes des colonnes, prises sur les traits dessines du tableau."""
    traits = set()
    for c in chemins_de(reader, page):
        xs = [p[0] for p in c]
        ys = [p[1] for p in c]
        if max(ys) - min(ys) > 40 and max(xs) - min(xs) < 3:
            traits.add(round((min(xs) + max(xs)) / 2, 1))
    return sorted(traits)


def lignes_h(reader, page):
    """Les traits horizontaux du tableau : ils decoupent les lignes."""
    out = set()
    for c in chemins_de(reader, page):
        xs = [p[0] for p in c]
        ys = [p[1] for p in c]
        if max(xs) - min(xs) > 300 and max(ys) - min(ys) < 3:
            out.add(round((min(ys) + max(ys)) / 2, 1))
    return sorted(out, reverse=True)


def textes(page):
    out = []

    def v(t, cm, tm, font, size):
        if t and t.strip():
            out.append((round(tm[4], 1), round(tm[5], 1), t.strip()))
    page.extract_text(visitor_text=v)
    return out


def lis_page(reader, page, alertes):
    bornes = colonnes(reader, page)
    if len(bornes) != 30:
        return []                      # pas une page de grille
    txt = textes(page)
    entier = re.sub(r'\s+', ' ', ' '.join(t for x, y, t in txt))
    if not all(bout in entier for bout in ENTETE):
        alertes.append(u"une page a la forme d'une grille mais pas le meme en-tete")
        return []
    traits = lignes_h(reader, page)
    if len(traits) < 4:
        alertes.append(u'une page de grille sans lignes horizontales')
        return []

    # Chaque croix tombe dans une colonne, sinon la page n'est pas lisible.
    croix = []
    for x, y, signe in marques(reader, page):
        k = None
        for i in range(len(bornes) - 1):
            if bornes[i] - 1.0 <= x < bornes[i + 1]:
                k = i
                break
        if k is None:
            alertes.append(u'une croix hors du tableau, page ignoree')
            return []
        if k > len(REGIMES):   # 0 = le nom, 1 et 2 = les regimes
            croix.append((y, k - 1 - len(REGIMES)))

    # Les traits horizontaux decoupent les lignes : tout ce qui tombe entre
    # deux traits appartient au meme produit, nom et croix comprises. C'est
    # le tableau lui-meme qui le dit, on ne le devine pas.
    out = []
    for i in range(len(traits) - 1):
        haut, bas = traits[i], traits[i + 1]
        if haut - bas < 6:
            continue
        dedans = [(x, t) for x, y, t in txt
                  if bornes[0] <= x < bornes[1] and bas < y + 2 < haut]
        dans_la_bande = [k for y, k in croix if bas < y + 2 < haut]
        if len(dans_la_bande) != len(set(dans_la_bande)):
            # Deux croix dans la meme case : le document place ce bloc-la
            # d'une facon qu'on ne sait pas rejouer. On prefere ne rien dire
            # sur ce produit plutot qu'une liste a trous.
            alertes.append(u'une ligne illisible (deux croix dans la meme case)')
            continue
        marqué = sorted(set(dans_la_bande))
        if not dedans:
            continue
        nom = re.sub(r'\s+', ' ', ' '.join(t for x, t in dedans)).strip()
        if len(nom) < 3:
            continue
        out.append(dict(nom=nom, haut=haut,
                        presents=sorted(set(COLONNES[k] for k in marqué
                                            if k < len(COLONNES)))))
    return out

def norme(s):
    s = s.lower().replace(u'œ', 'oe')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


# Le guide et notre carte n'ecrivent pas toujours le nom pareil : une faute de
# frappe, un mot en plus, l'ordre de deux parfums. Chaque ligne ci-dessous a
# ete verifiee a la main sur le PDF ; on ne relie que ce qui designe le meme
# produit, et on laisse sans allergenes tout ce dont on n'est pas sur (une
# recette vegan n'est pas la meme qu'une recette normale, un Super Bowl Satay
# n'est pas un Super Bowl Green & Red).
PONTS = {
    u'Chocolat au lait 36% cacao et caramel Valrhona':
        u'Chocolat au lait 36% & Caramel Valrhona',
    u'Chocolat au lait 40% cacao Valrhona': u'Chocolat au lait 40% Valrhona',
    u'Chocolat noir 70% cacao Valrhona': u'Chocolat noir 70% Valrhona',
    u'Cookie Caramel beurre salé & Noix de Pécan':
        u'Cookie Caramel beurre salé & Pécan',
    u'Eau aromatisée Mangue & Passion':
        u'Eau aromatisée Mangue & Fruit de la Passion',
    u'Eau aromatisée Pêche & Thé Vert': u'Eau aromatisée Thé Vert & Pêche',
    u'Hot Wrap Falafels, Cheddar & Poivrons rouges':
        u'Hot Wrap Falafels, Cheddar & Poivrons',
    u'Omelette Fritattata Tomats séchées, Feta & Bacon':
        u'Omelette Frittata Tomates séchées, Feta & Bacon',
    u'Omelette Frittata Champignos rôtis, Tomates séchées & Feta':
        u'Omelette Frittata Champignons rôtis, Tomates séchées & Feta',
    u'Pain Brioché Toastie Champignon Sweet & Spicy':
        u'Pain brioché Toastie Champignons Sweet & Spicy',
    u'Pain Pita Avocat & Falafel': u'Pain Pita Avocat & Falafels',
    u'Petit pain rond au blé, orge maltée, seigle & beurre':
        u'Petit pain au blé, orge maltée, seigle & beurre',
    u'Sandwich Pret Super Club': u'Sandwich Super Club',
    u'Sandwich Toastie Jambon, Fromage & Moutarde':
        u'Toastie Jambon, Fromage & Moutarde',
    u'Sandwish Spicy Tuna': u'Sandwich Spicy Tuna',
    u'Soupe vegan Carotte & Coriandr e': u'Soupe vegan Carotte & Coriandre',
    u'Wrap Avocat & Pignons de pin': u'Wrap Avocat & Pignons Toastés',
    u'Barre Muesli "Love"': u'Love Bar*',
    u'Barre Fruitée Pret': u'Pret Bar*',
    u'Barre au Chocolat': u'Choc Bar*',
}


def main():
    if not os.path.exists(PDF):
        print('   fichier absent : %s' % PDF)
        return 1
    r = PdfReader(PDF)
    alertes, rangs = [], []
    for page in r.pages:
        rangs.extend(lis_page(r, page, alertes))
    print(u'   %d lignes lues dans la grille' % len(rangs))
    for a in sorted(set(alertes)):
        print(u'   %s' % a)

    nous = [p['nom'] for p in json.load(io.open(os.path.join(DEST, 'pret.json'),
                                                encoding='utf-8'))]
    par_nom = collections.defaultdict(list)
    for n in nous:
        par_nom[norme(n)].append(n)

    ponts = dict((norme(k), v) for k, v in PONTS.items())
    inconnus = sorted(set(PONTS.values()) - set(nous))
    if inconnus:
        print(u'   ARRET : le pont vise des produits absents de pret.json :')
        for x in inconnus:
            print(u'      %s' % x)
        return 1

    produits, sans_suite, bouts = {}, [], set()
    for rang in rangs:
        # Pret ecrit chaque nom en francais puis en anglais, separes par une
        # barre : seul le francais nous concerne.
        fr = rang['nom'].split('/')[0]
        bouts.add(norme(fr))
        trouve = par_nom.get(norme(fr), [])
        if not trouve and norme(fr) in ponts:
            trouve = [ponts[norme(fr)]]
        if not trouve:
            sans_suite.append(rang['nom'])
            continue
        for notre in trouve:
            if notre not in produits:
                produits[notre] = dict(allergenes=rang['presents'],
                                       ligne=rang['nom'])

    perdus = [k for k in ponts if k not in bouts]
    if perdus:
        print(u'   ARRET : le pont part de lignes absentes du PDF :')
        for k in perdus:
            print(u'      %s' % k)
        return 1

    with io.open(SORTIE, 'w', encoding='utf-8') as f:
        f.write(json.dumps(dict(
            source=u"PDF « Guide des allergènes », France, 18 novembre 2026, "
                   u"pretamanger.fr",
            lecture=u"grille de croix lue par la géométrie : une croix dans la "
                    u"case veut dire que le produit contient l'allergène, "
                    u"comme l'explique l'introduction du guide. Les colonnes "
                    u"fines de Pret (noix de cajou, orge…) sont ramenées aux "
                    u"quatorze clés ; les colonnes de régime sont ignorées.",
            produits=produits,
            lignes_sans_produit_chez_nous=sorted(set(sans_suite)),
            sans_ligne_dans_le_pdf=sorted(n for n in nous if n not in produits)),
            ensure_ascii=False, indent=1))

    avec = len([v for v in produits.values() if v['allergenes']])
    print(u'   %d de nos produits reliés, %d avec au moins un allergène' %
          (len(produits), avec))
    print(u'   %d lignes du PDF sans produit chez nous' % len(set(sans_suite)))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
