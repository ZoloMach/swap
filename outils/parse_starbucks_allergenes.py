# -*- coding: utf-8 -*-
"""Starbucks France : les allergenes, lus dans leurs deux PDF officiels.

Starbucks ne publie pas ses allergenes en texte. Ses deux documents
(<< Informations allergenes food >> et << boissons >>, lies depuis
starbucks.fr/nutrition) sont des grilles : une coche dessinee dans une case
dit que l'allergene est dans la recette, un T dit que ce ne sont que des
traces eventuelles, et les deux colonnes larges (cereales, fruits a coque)
nomment l'ingredient au lieu de cocher.

On ne peut donc pas lire ces pages comme du texte : on les lit comme une
grille, par la geometrie.

- Les filets horizontaux donnent les lignes, donc les produits.
- La ligne d'en-tete donne l'abscisse de chaque colonne. Une page peut porter
  deux tableaux cote a cote : chacun a ses colonnes et ses filets.
- Une coche est un chevron de trois points, large de 4 a 10 points. Sa
  couleur n'est pas fiable dans ces fichiers, sa forme et sa place le sont.
- Dans les deux colonnes larges, c'est la premiere ligne de la case qui
  tranche : ce qui est nomme avant le moindre T est dans la recette.

Ce qu'on publie : uniquement l'allergene declare present. Les traces ne sont
pas publiees, comme pour les autres enseignes : elles disent le risque de
l'atelier, pas la recette, et Starbucks ecrit lui-meme qu'il ne peut garantir
l'absence de contamination croisee.

Garde-fou : un produit dont la ligne ne porte ni coche ni nom d'ingredient
n'est publie que si sa ligne existe bien dans la grille (sinon on ne sait
pas lire la page, et on ne publie rien plutot que de publier un vide).
"""
import io, json, os, re, sys, collections
from pypdf import PdfReader
from pypdf.generic import ContentStream

HERE = os.path.dirname(os.path.abspath(__file__))
BRUT = os.path.join(HERE, 'sources', 'brut')
DEST = os.path.join(HERE, 'sources', 'starbucks-allergenes.json')

# Seul le document << food >> est lisible. Celui des boissons met ses deux
# tableaux cote a cote et leurs en-tetes en biais y sortent colles en un seul
# morceau de texte : on ne sait plus quelle colonne est quelle. Plutot que de
# deviner la colonne d'une coche, on ne publie rien pour les boissons.
FICHIERS = [
    ('food', os.path.join(BRUT, 'starbucks-allergenes-food.pdf')),
]

# Les colonnes etroites : une coche ou un T.
CLES = {
    'Soja': 'soja', 'Lait': 'lait', 'Arachides': 'arachide',
    'Graines de sésame': 'sesame', 'Œuf': 'oeuf', 'Céleri': 'celeri',
    'Mollusques': 'mollusques', 'Moutarde': 'moutarde', 'Poisson': 'poisson',
    'Crustacés': 'crustaces', 'Lupin': 'lupin',
}
# Les deux colonnes larges : l'ingredient y est nomme.
LARGES = {'Céréales contenant du Gluten': 'gluten', 'Fruits à coque': 'fruits-a-coque'}

# La premiere colonne cochee du tableau ne dit pas un allergene : elle dit que
# le produit arrive congele. Elle touche la colonne des cereales, et sans elle
# sa coche tomberait dans la case du gluten.
DECONGELE = 'Produit décongelé'

# La derniere colonne, les sulfites, a un en-tete coupe en trois morceaux
# (<< SO >>, << 2 >>, << /Sulfites >10ppm >>) : on la repere par le premier.
SULFITES = 'SO'


# Le PDF des allergenes et la brochure nutritionnelle sont deux documents
# differents, et Starbucks n'y ecrit pas les produits pareil : ici
# << Tomato & Mozzarella Sandwich >>, la-bas << TOMATO & MOZZARELLA >>, et dans
# l'app << Panini tomate mozzarella >>. Il faut donc dire, une fois, quelle
# ligne du PDF est quel produit de chez nous.
#
# A gauche, le nom exact de la ligne du PDF, sa parenthese comprise. A droite,
# le nom du produit dans sources/starbucks.json. Une ligne dont le produit
# n'est pas a notre carte n'est pas listee : on la laisse de cote.
#
# Trois regles qu'on s'est tenues en l'ecrivant :
#   - un seul produit possible, sinon rien. << Bagel >> va au bagel nature ;
#     le bagel a la confiture et celui au beurre de cacahuete ont une garniture
#     que cette ligne ne couvre pas, ils restent sans allergenes ;
#   - deux lignes pour un meme produit avec des allergenes differents (le
#     cookie cuit sur place et le precuit), on ne tranche pas : le code les
#     ecarte tout seul ;
#   - un produit de la carte sans ligne dans le PDF reste sans allergenes.
NOTRE_NOM = {
    u'Croissant (cuit sur place / baked in store )': u'Croissant',
    u'Pain au Chocolat (cuit sur place / baked in store )': u'Pain au chocolat',
    u'Cinnamon Roll (précuit / precooked )': u'Cinnamon roll',
    u'3 Pancakes': u'Pancakes',
    u'Bagel': u'Bagel nature',
    u'Banana Bread': u'Cake banane',
    u'Brownie au Chocolat': u'Brownie',
    u'Hazelnut Pyramid': u'Pyramide noisette',
    u'Pistachio Pyramid': u'Pyramide pistache',
    u'Pistachio Square': u'Carre pistache',
    u'Hello Dollie': u'Carre Hello Dollie',
    u'Caramel Butter Vanilla Cake': u'Cake caramel vanille',
    u'Carrot Cake': u'Cake carotte',
    u'Cake Citron': u'Cake citron',
    u'Cookie Pépites de Chocolat (cuit sur place / baked in store )': u'Cookie pepites de chocolat',
    u'Cookie Pépites de Chocolat (précuit / precooked )': u'Cookie pepites de chocolat',
    u'Cookie Chocolat Blanc (cuit sur place / baked in store )': u'Cookie chocolat blanc',
    u'Cookie Toffee Nut (cuit sur place / baked in store )': u'Cookie toffee nut',
    u'Cheesecake Framboise': u'Cheesecake framboise',
    u'Cheesecake Banane Caramélisée': u'Cheesecake banane caramelisee',
    u'Cheesecake Nature': u'Cheesecake nature',
    u'Donut Blanc': u'Donut blanc',
    u'Donut Sucre Cristal': u'Donut sucre Cristal',
    u'Bearista Donut': u'Donut Bearista',
    u'Muffin Hot Chocolate': u'Muffin chocolat chaud',
    u'Muffin Red Velvet': u'Muffin red velvet',
    u'Muffin Matcha': u'Muffin matcha cerise',
    u'Muffin Myrtille': u'Muffin myrtille',
    u'Muffin Double Chocolat': u'Muffin double chocolat',
    u'Birthday Cakepop': u'Cakepop anniversaire',
    u'Cookie and Cream Cakepop': u'Cakepop cookies et creme',
    u'Cakepop Brown Bear': u'Cakepop ours',
    u'Ham & Cheese Croissant Brioche': u'Croissant brioche jambon fromage',
    u'Mini Salmon': u'Mini sandwich saumon',
    u'Mini Turkey and Cheese': u'Mini sandwich dinde',
    u'FruitCRUSH': u'Fruit crush',
    u'Tiramisu': u'Tiramisu',
    u'Creamy Protéine Stracciatella': u'Yaourt proteine stracciatella',
    u'Creamy Protéine Pistachio': u'Yaourt proteine pistache',
    u'Egg & Avocado Muffin': u'Muffin oeuf avocat',
    u'Egg & Bacon Muffin': u'Muffin oeuf bacon',
    u'Œufs Brouillés Fromage': u'Oeufs brouilles fromage',
    u'Œufs Brouillés Fromage & Bacon': u'Oeufs brouilles bacon',
    u'Grilled Chicken Cajun Toastie': u'Toastie poulet cajun',
    u'Grilled Turkey & Cheese Toastie': u'Toastie dinde',
    u'Ham & Cheese Toastie': u'Toastie jambon fromage',
    u'Five Cheese Toastie': u'Toastie cinq fromages',
    u'Primi Focaccia': u'Focaccia Primi dinde',
    u'Veggie Focaccia': u'Focaccia veggie',
    u'Croque-Monsieur Chat P': u'Croque monsieur',
    u'Chicken & Cheddar Sandwich': u'Panini poulet cheddar',
    u'Tomato & Mozzarella Sandwich': u'Panini tomate mozzarella',
    u'Holiday Treat': u'Holiday treat',
    u'Gold Coin': u'Piece chocolat Gold Coin',
    u'Caramel Waffles': u'Gaufres caramel',
    u'Hazelnut Bar': u'Barre noisette',
    u'Pistachio Bar': u'Barre pistache',
    u'Mermaid Candy': u'Bonbons Mermaid',
    u'Meteorites': u'Bonbons Meteorites',
    u'Apple Juice 33cl': u'Jus de pomme 33 cl',
    u'Orange Juice 33cl': u'Jus d orange 33 cl',
    u'Cookie Straw': u'Paille cookie',
}


def mul(a, b):
    return [a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3],
            a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3],
            a[4]*b[0]+a[5]*b[2]+b[4], a[4]*b[1]+a[5]*b[3]+b[5]]


def pt(x, y, m):
    return (x*m[0]+y*m[2]+m[4], x*m[1]+y*m[3]+m[5])


def geometrie(reader, page):
    """Les coches et les filets horizontaux, en coordonnees de page."""
    cs = ContentStream(page.get_contents(), reader)
    ctm = [1, 0, 0, 1, 0, 0]
    pile, chemin = [], []
    coches, filets = [], []
    for ops, op in cs.operations:
        o = op.decode() if isinstance(op, bytes) else str(op)
        if o == 'q':
            pile.append(list(ctm))
        elif o == 'Q':
            if pile:
                ctm = pile.pop()
        elif o == 'cm':
            ctm = mul([float(x) for x in ops], ctm)
        elif o == 'm':
            chemin = [pt(float(ops[0]), float(ops[1]), ctm)]
        elif o == 'l':
            chemin.append(pt(float(ops[0]), float(ops[1]), ctm))
        elif o in ('S', 's'):
            if chemin:
                xs = [q[0] for q in chemin]
                ys = [q[1] for q in chemin]
                x0, y0 = min(xs), min(ys)
                w, h = max(xs) - x0, max(ys) - y0
                if len(chemin) == 3 and 3 < w < 12 and 2 < h < 8:
                    coches.append((x0 + w / 2.0, y0 + h / 2.0))
                elif h < 0.8 and w > 100:
                    filets.append((round(y0, 1), x0, x0 + w))
            chemin = []
    return coches, filets


def textes(page):
    """(x, y, texte, gras) de chaque morceau de texte de la page."""
    out = []

    def v(t, cm, tm, font, size):
        if t and t.strip():
            bf = str(font.get('/BaseFont', '')) if isinstance(font, dict) else ''
            out.append((round(tm[4], 1), round(tm[5], 1), t.strip(), 'SemiBold' in bf))
    page.extract_text(visitor_text=v)
    return out


def tables_de(txt):
    """Les tableaux de la page : un dict colonne -> x pour chacun."""
    pos = collections.defaultdict(list)
    for x, y, t, g in txt:
        # Les en-tetes sont parfois ecrits avec des espaces en trop.
        t = re.sub(r'\s+', ' ', t)
        if t in CLES or t in LARGES or t in (DECONGELE, SULFITES):
            pos[t].append(x)
    if 'Moutarde' not in pos:
        return []
    out = []
    for ancre in sorted(pos['Moutarde']):
        out.append(dict((lab, sorted(xs, key=lambda x: abs(x - ancre))[0])
                        for lab, xs in pos.items()))
    return out


def bornes_de(table):
    """Les bornes [gauche, droite) de chaque colonne, et le pas de la grille."""
    etroites = sorted((table[l], l) for l in CLES if l in table)
    ecarts = sorted(etroites[i + 1][0] - etroites[i][0] for i in range(len(etroites) - 1))
    pas = ecarts[len(ecarts) // 2]
    b = dict((lab, (x - pas * 0.80, x + pas * 0.20)) for x, lab in etroites)
    xs = dict((lab, x) for x, lab in etroites)
    # Les deux colonnes larges n'ont pas la largeur du pas : leur etiquette,
    # ecrite en biais, se tient a droite de la case comme les autres. On en
    # deduit le bord gauche en reportant l'ecart jusqu'a la colonne suivante.
    gl, fc = 'Céréales contenant du Gluten', 'Fruits à coque'
    # Leur etiquette en biais se tient a droite de la case : on reporte l'ecart
    # jusqu'a la colonne suivante pour trouver le bord gauche. Quand l'etiquette
    # manque, la case des cereales part de la colonne des noms.
    # Le bord gauche de la case des cereales, c'est le bord droit de la colonne
    # << produit decongele >>. Sans ce reperage, la coche du decongele tombe
    # dans la case des cereales et fait dire gluten a un produit qui n'en a pas.
    if DECONGELE in table:
        g_gl = table[DECONGELE] + pas * 0.20
    elif gl in table:
        g_gl = table[gl] - (xs['Soja'] - table[gl])
    else:
        g_gl = xs['Soja'] - pas * 9
    b[gl] = (g_gl, xs['Soja'] - pas * 0.80)
    # Les sulfites : la colonne qui suit le lupin, au pas de la grille. On ne
    # la prend que si son en-tete est bien la, a sa place.
    x_su = xs['Lupin'] + pas
    if SULFITES in table and abs(table[SULFITES] - x_su) < pas:
        b['SO2'] = (x_su - pas * 0.80, x_su + pas * 0.20)
    if fc not in table:
        raise ValueError(u'colonne des fruits a coque introuvable : page illisible')
    b[fc] = (max(table[fc] - (xs['Arachides'] - table[fc]), xs['Lait'] + pas * 0.20),
             xs['Arachides'] - pas * 0.80)
    return b, pas


def lignes_de(runs):
    """Groupe des morceaux en lignes de texte, chacune triee de gauche a droite."""
    par = collections.defaultdict(list)
    for r in runs:
        par[round(r[1])].append(r)
    return [sorted(par[k], key=lambda q: q[0]) for k in sorted(par, reverse=True)]


def lis_pdf(chemin):
    r = PdfReader(chemin)
    out = []
    for ip, page in enumerate(r.pages):
        coches, filets = geometrie(r, page)
        txt = textes(page)
        tables = tables_de(txt)
        for it, table in enumerate(tables):
            b, pas = bornes_de(table)
            gauche = b['Céréales contenant du Gluten'][0]
            droite = max(table.values()) + pas
            # La colonne des noms de ce tableau : apres le tableau precedent.
            bord = 0.0 if it == 0 else max(tables[it - 1].values()) + pas
            # Les filets de ce tableau : ceux qui traversent sa bande, colonne
            # des noms comprise (certaines pages ne tirent le filet que la).
            ys = sorted(set(y for y, x0, x1 in filets
                            if x1 > bord and x0 < droite), reverse=True)
            ymax = max([y for x, y, t, g in txt if t == 'Moutarde'] or [1e9])
            for i in range(len(ys) - 1):
                haut, bas = ys[i], ys[i + 1]
                if haut > ymax or haut - bas > 250:
                    continue
                dedans = [q for q in txt if bas < q[1] < haut]
                gras = [q for q in dedans if q[3] and bord <= q[0] < gauche]
                if not gras:
                    continue
                nom = ' '.join(' '.join(q[2] for q in lg) for lg in lignes_de(gras))
                # Le nom va jusqu'aux deux points : apres, c'est la recette.
                # On garde la parenthese (<< cuit sur place >>, << precuit >>) :
                # deux lignes portent parfois le meme nom sans elle, et ce ne
                # sont pas les memes produits ni les memes allergenes.
                nom = re.split(r'\s*:', nom.strip(), 1)[0].strip()
                nom = re.sub(r'\s+', ' ', nom).strip(' *')
                base = re.split(r'\s*\(', nom, 1)[0].strip()
                if len(base) < 2:
                    continue
                trouves = set()
                for lab, (g, d) in b.items():
                    cle = CLES.get(lab) or LARGES.get(lab) or 'sulfites'
                    if any(g <= cx < d and bas < cy < haut for cx, cy in coches):
                        trouves.add(cle)
                        continue
                    if lab not in LARGES:
                        continue
                    # Colonne large sans coche : c'est le texte qui dit tout.
                    cases = lignes_de([q for q in dedans if g <= q[0] < d])
                    if not cases:
                        continue
                    prem = ' '.join(q[2] for q in cases[0])
                    avant = re.split(r'(?:^|\s)[—–-]?\s*T(?:\s|$)', ' ' + prem, 1)[0]
                    if re.search(r'[A-Za-zÀ-ÿ]', avant):
                        trouves.add(cle)
                out.append(dict(nom=nom, base=base, allergenes=sorted(trouves),
                                page=ip + 1, tableau=it + 1))
    return out


def main():
    lues = {}
    for quoi, chemin in FICHIERS:
        if not os.path.exists(chemin):
            print('   %s : fichier absent, %s' % (quoi, chemin))
            return 1
        lignes = lis_pdf(chemin)
        print('   %-9s %3d lignes lues' % (quoi, len(lignes)))
        for l in lignes:
            l['doc'] = quoi
            lues[l['nom']] = l

    # Une ligne du pont qui ne correspond a rien dans le PDF, c'est une faute
    # de frappe ou un document qui a change : on s'arrete plutot que de
    # publier une carte trouee sans le dire.
    perdues = [k for k in NOTRE_NOM if k not in lues]
    if perdues:
        print(u'   ARRET : %d noms du pont sont introuvables dans le PDF' % len(perdues))
        for k in perdues:
            print(u'      %s' % k)
        return 1

    # Deux lignes pour un meme produit de chez nous, avec des allergenes
    # differents (le cookie cuit sur place et le precuit) : notre carte ne dit
    # pas lequel est servi, on n'en publie aucun.
    par_produit = collections.defaultdict(list)
    for nom_pdf, l in lues.items():
        if nom_pdf in NOTRE_NOM:
            par_produit[NOTRE_NOM[nom_pdf]].append(l)

    # Trois produits du PDF ont bien une ligne chez Starbucks mais pas chez
    # nous : leur ligne de la brochure nutritionnelle n'avait pas passe les
    # controles, ils ne sont pas dans l'app. On le dit au lieu de le taire.
    carte = set(x['nom'] for x in json.load(
        io.open(os.path.join(HERE, 'sources', 'starbucks.json'), encoding='utf-8')))

    produits, ecartes, absents = {}, [], []
    for notre, l in sorted(par_produit.items()):
        if notre not in carte:
            absents.append(notre)
            continue
        if len(set(tuple(x['allergenes']) for x in l)) > 1:
            ecartes.append(notre)
            continue
        produits[notre] = dict(allergenes=l[0]['allergenes'],
                               ligne=l[0]['nom'], page=l[0]['page'])

    hors = sorted(k for k in lues if k not in NOTRE_NOM)
    with io.open(DEST, 'w', encoding='utf-8') as f:
        f.write(json.dumps(dict(
            source=u"PDF « Informations allergènes food » de starbucks.fr, "
                   u"valable du 5 novembre 2026 au 6 janvier 2027",
            lecture=u"grille lue par la geometrie : la coche dit que l'allergene est "
                    u"dans la recette, le T ne dit que des traces eventuelles et n'est "
                    u"pas publie. Les boissons preparees au comptoir ont leur propre "
                    u"document, illisible : elles restent sans allergenes.",
            ecartes_car_deux_recettes=sorted(ecartes),
            pas_dans_l_app=sorted(absents),
            lignes_sans_produit_chez_nous=hors,
            produits=produits), ensure_ascii=False, indent=1))

    avec = len([v for v in produits.values() if v['allergenes']])
    print(u'   %d lignes du PDF, %d de nos produits servis, %d avec un allergene'
          % (len(lues), len(produits), avec))
    if ecartes:
        print(u'   ecartes (deux recettes, on ne tranche pas) : %s' % ', '.join(ecartes))
    if absents:
        print(u'   pas dans l app (leur ligne nutritionnelle avait ete ecartee) : %s'
              % ', '.join(absents))
    print(u'   %d lignes du PDF ne sont pas a notre carte' % len(hors))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
