# -*- coding: utf-8 -*-
"""Subway France - « Informations nutritionnelles et allergenes » (PDF du site).

Subway ne publie que les calories. Pas de proteines, pas de glucides, pas de
lipides : rien que des kcal et une lettre Nutri-Score. Ses produits entrent
donc dans la base au niveau « partiel » : ils disent ce que ca coute, l'app les
affiche avec la mention « ne publie que les calories », et elle ne les propose
jamais comme alternative. Promettre un gain de proteines qu'on n'a pas mesure,
ce serait exactement ce qu'on refuse.

Leur PDF est une affiche, pas un tableau : les noms, les valeurs et les listes
d'ingredients sont poses a des endroits qui n'ont rien a voir avec l'ordre de
lecture. On ne lit donc pas le texte extrait, on lit les coordonnees de chaque
morceau et on recolle par la geometrie.

La garantie est la : le script compte d'abord tous les « NNN Kcal » de
l'affiche, puis verifie qu'il a su donner un nom a chacun. S'il en reste un
seul sans nom, ou si deux produits se retrouvent avec le meme nom, le script
s'arrete au lieu de publier un chiffre range en face du mauvais produit.

Les SUB 30 cm viennent de leur propre consigne, ecrite sur l'affiche :
« Doubler les valeurs Kcal pour une portion SUB 30cm ». Ce n'est pas une
estimation de notre part, c'est la regle que Subway donne.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')

KCAL = re.compile(r'(\d{2,4})\s*Kcal', re.I)
COL_NOM = (70.0, 140.0)       # la colonne des noms du tableau du bas
COL_VALEUR = 1000.0           # la colonne des kcal du tableau du bas
HAUT = 1090.0                 # au-dessus : les deux blocs illustres

# Les noms tels que l'affiche les pose, et le nom lisible qu'on publie.
# Les chiffres, eux, viennent tous de l'affiche.
NOMS = {
    'Chicken Bella Mozza': 'Chicken Bella Mozza',
    'Texan Steakhouse': 'Texan Steakhouse',
    'Supreme Steak & Cheese': 'Supreme Steak & Cheese',
    'Deli Pastrami': 'Deli Pastrami',
    'Gauf’fries 100g': "Gauf'fries 100 g",
    'Röstis x4': 'Röstis x4',
    'Crousti Chicken x4': 'Crousti Chicken x4',
    'Donut sucre': 'Donut sucre',
    'Donut choco': 'Donut chocolat',
    'Brownie': 'Brownie',
    'Cookie': 'Cookie',
    'Poulet(1) Teriyaki': 'Poulet Teriyaki',
    'Galette de légumes végan': 'Galette de légumes végan',
    'Dinde(2)': 'Dinde',
    'Veggie Quinoa Kale': 'Veggie Quinoa Kale',
    'Veggie Delite®': 'Veggie Delite',
    'Jambon(3)': 'Jambon',
    'Bœuf Pastrami': 'Bœuf Pastrami',
    'Poulet(1) Tikka': 'Poulet Tikka',
    'Subway Steak & Cheese®': 'Subway Steak & Cheese',
    'Deli Melt': 'Deli Melt',
    'Poulet(1) nature': 'Poulet nature',
    'Thon': 'Thon',
    'Steakhouse Melt™': 'Steakhouse Melt',
    'Deli B.M.T': 'Deli B.M.T.',
}

# Ce que chaque chiffre decrit, d'apres la mention posee juste dessous sur
# l'affiche (« /SUB 15cm* », « /portion* », « /produit* »).
SANDWICHS = set(['Chicken Bella Mozza', 'Texan Steakhouse', 'Supreme Steak & Cheese',
                 'Deli Pastrami', 'Poulet Teriyaki', 'Galette de légumes végan',
                 'Dinde', 'Veggie Quinoa Kale', 'Veggie Delite', 'Jambon',
                 'Bœuf Pastrami', 'Poulet Tikka', 'Subway Steak & Cheese',
                 'Deli Melt', 'Poulet nature', 'Thon', 'Steakhouse Melt',
                 'Deli B.M.T.'])
CATEGORIES = {
    "Gauf'fries 100 g": 'accompagnement', 'Röstis x4': 'accompagnement',
    'Crousti Chicken x4': 'poulet', 'Donut sucre': 'dessert',
    'Donut chocolat': 'dessert', 'Brownie': 'dessert', 'Cookie': 'dessert',
}


def fragments(chemin):
    from pypdf import PdfReader
    trouves = []

    def visite(texte, cm, tm, police, taille):
        t = (texte or '').strip()
        if t:
            trouves.append((round(tm[5], 1), round(tm[4], 1), t))

    PdfReader(chemin).pages[0].extract_text(visitor_text=visite)
    return trouves


def en_lignes(frags, tolerance=2.5):
    frags = sorted(frags, key=lambda f: (-f[0], f[1]))
    lignes = []
    for y, x, t in frags:
        if lignes and abs(lignes[-1][0] - y) <= tolerance:
            lignes[-1][1].append((x, t))
        else:
            lignes.append([y, [(x, t)]])
    for l in lignes:
        l[1].sort()
    return lignes


def nom_connu(t):
    return t in NOMS


def main():
    chemin = os.path.join(BRUT, 'subway-nutrition.pdf')
    if not os.path.exists(chemin):
        print('PDF introuvable :', chemin)
        return 1
    lignes = en_lignes(fragments(chemin))

    # 1. tous les chiffres de l'affiche, avec l'endroit ou ils sont poses
    chiffres = []
    for y, items in lignes:
        for x, t in items:
            for m in KCAL.finditer(t):
                chiffres.append(dict(y=y, x=x, kcal=int(m.group(1)),
                                     avant=t[:m.start()].strip(), nom=None))
    attendus = len(chiffres)

    # 2. les morceaux de noms, recolles quand l'affiche les coupe en deux
    morceaux = []
    for y, items in lignes:
        for x, t in items:
            sans = KCAL.sub('', t).strip()
            if sans:
                morceaux.append(dict(y=y, x=x, t=sans))
    noms = []
    for i, m in enumerate(morceaux):
        if nom_connu(m['t']):
            noms.append(dict(y=m['y'], x=m['x'], nom=m['t']))
            continue
        # « Galette de » + « legumes vegan », « Veggie » + « Quinoa Kale »...
        for autre in morceaux:
            if autre is m or abs(autre['y'] - m['y']) > 22 or abs(autre['x'] - m['x']) > 40:
                continue
            haut, bas = (m, autre) if m['y'] > autre['y'] else (autre, m)
            colle = '%s %s' % (haut['t'], bas['t'])
            if nom_connu(colle):
                noms.append(dict(y=bas['y'], x=bas['x'], nom=colle))

    # 3. chaque chiffre recoit un nom, et on ne devine jamais
    for c in chiffres:
        if c['avant'] and nom_connu(c['avant']):
            c['nom'] = c['avant']
            continue
        if c['x'] >= COL_VALEUR or c['y'] > HAUT:
            # tableau du bas, colonne de droite : meme ligne, a 12 points pres
            # blocs illustres : le nom est pose au-dessus, on prend le plus proche
            fenetre = 140 if c['y'] > HAUT else 12
            cands = [n for n in noms if 0 <= n['y'] - c['y'] <= fenetre
                     or abs(n['y'] - c['y']) <= 12]
            if cands:
                c['nom'] = min(cands, key=lambda n: abs(n['x'] - c['x']))['nom']
            continue
        if COL_NOM[0] <= c['x'] <= COL_NOM[1]:
            cands = [n for n in noms if abs(n['y'] - c['y']) <= 12]
            if cands:
                c['nom'] = min(cands, key=lambda n: abs(n['x'] - c['x']))['nom']

    sans_nom = [c for c in chiffres if not c['nom']]
    vus = {}
    doublons = []
    for c in chiffres:
        if c['nom']:
            if c['nom'] in vus and vus[c['nom']] != c['kcal']:
                doublons.append(c['nom'])
            vus[c['nom']] = c['kcal']

    if sans_nom or doublons:
        print("Subway : l'affiche n'a pas pu etre relue sans ambiguite, rien n'est publie.")
        print('   %d chiffres sur %d sans nom :' % (len(sans_nom), attendus))
        for c in sans_nom:
            print('      %d Kcal pose en x=%.0f y=%.0f' % (c['kcal'], c['x'], c['y']))
        for n in set(doublons):
            print('      deux chiffres differents pour', n)
        return 1

    sortie = []
    for nom_brut, kcal in sorted(vus.items(), key=lambda kv: kv[0]):
        nom = NOMS[nom_brut]
        if nom in SANDWICHS:
            # l'affiche donne le SUB 15 cm ; le 30 cm est leur propre consigne
            sortie.append(dict(nom='%s (SUB 15 cm)' % nom, cat='sandwich', kcal=kcal))
            sortie.append(dict(nom='%s (SUB 30 cm)' % nom, cat='sandwich', kcal=kcal * 2))
        else:
            sortie.append(dict(nom=nom, cat=CATEGORIES.get(nom, ''), kcal=kcal))

    io.open(os.path.join(DEST, 'subway.json'), 'w', encoding='utf-8').write(
        json.dumps(sortie, ensure_ascii=False, indent=1))

    print('Subway : %d chiffres relus sur %d, %d lignes publiees'
          % (len(vus), attendus, len(sortie)))
    print('   (calories seules : aucune proteine publiee par Subway)')
    for p in sortie:
        print('   %-14s %-34s %5d kcal' % (p['cat'], p['nom'][:34], p['kcal']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
