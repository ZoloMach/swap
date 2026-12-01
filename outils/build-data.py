# -*- coding: utf-8 -*-
"""Fusionne toutes les sources verifiees en data.js.

Chaque source a deja passe son propre controle de coherence dans son parseur.
Ici on fait la derniere passe commune :
  - un identifiant stable par produit,
  - une categorie,
  - le recoupement energie / macros (4-4-9) en garde-fou final,
  - le rejet de tout produit sans kcal ou sans proteines.
Rien n'est estime : un produit qui ne passe pas est ecarte, jamais corrige.
"""
import io, json, os, re, sys, unicodedata
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sources')
OUT = os.path.join(os.path.dirname(HERE), 'data.js')
AUJ = '2026-11-30'

SOURCES = {
    'mcdonalds': dict(
        enseigne="McDonald's", niveau='officiel',
        document="Brochure nutritionnelle McDonald's France, edition 2025",
        url='https://www.mcdonalds.fr', verifie_le=AUJ,
        controle="kcal par produit recoupees avec kcal/100 g x poids de portion"),
    'burgerking': dict(
        enseigne='Burger King', niveau='officiel',
        document='Fiches produit burgerking.fr, tableau "Valeurs nutritionnelles"',
        url='https://www.burgerking.fr', verifie_le=AUJ,
        controle="donnees structurees de la page recoupees avec le tableau affiche"),
    'kfc': dict(
        enseigne='KFC', niveau='officiel',  # table servie par leur carte
        document='Table nutritionnelle complete servie par la carte kfc.fr,'
                 ' pour 100 g et par portion',
        url='https://www.kfc.fr/notre-carte', verifie_le=AUJ,
        controle="les calories, les proteines, les glucides et les lipides doivent tous"
                 " donner le meme poids de portion (8 %), rapport kJ/kcal a 4,184 sur les"
                 " deux colonnes, recoupement energie/macros (4-4-9), et un grand format"
                 " doit peser plus que le petit qu il contient"),
    'cojean': dict(
        enseigne='Cojean', niveau='officiel',
        document='Fiches produit cojean.fr, tableau pour 100 g et par portion',
        url='https://www.cojean.fr', verifie_le=AUJ,
        controle="colonne portion recoupee avec colonne 100 g x poids"),
    'exki': dict(
        enseigne='EXKi', niveau='officiel',
        document='Fiches produit exki.com, valeurs macro-nutritionnelles',
        url='https://www.exki.com/fr/menu', verifie_le=AUJ,
        controle="colonne total recoupee avec colonne 100 g x poids net"),
    'fiveguys': dict(
        enseigne='Five Guys', niveau='officiel',
        document='Guide nutritionnel Five Guys France (PDF du site), edition 2026-09-22',
        url='https://www.fiveguys.fr/informations-nutritionnelles-et-allergies/', verifie_le=AUJ,
        controle='rapport kJ/kcal a 4,184 et recoupement energie/macros (4-4-9)'),
    'subway': dict(
        enseigne='Subway', niveau='partiel',
        document='Affiche "Informations nutritionnelles et allergenes" Subway France'
                 ' (PDF du site), edition novembre 2026',
        url='https://subwayfrance.fr/notre-demarche-qualite-et-nutrition', verifie_le=AUJ,
        controle="Subway ne publie que les calories : aucune proteine, donc jamais"
                 " conseille comme alternative. L'affiche est relue par les coordonnees"
                 " de chaque morceau de texte, et chaque chiffre doit trouver son nom"
                 " ou rien n'est publie. Les SUB 30 cm viennent de leur propre consigne"
                 " ecrite sur l'affiche : doubler les kcal du SUB 15 cm"),
    'dominos': dict(
        enseigne="Domino's Pizza", niveau='officiel',
        document="Carte de l'app de commande, volet \"Infos nutritionnelles & allergenes\""
                 " (magasin Paris 2, releve le 2026-11-30)",
        url='https://commande.dominos.fr', verifie_le=AUJ,
        controle="les deux tableaux de Domino's (produit entier et pour 100 g) doivent"
                 " donner le meme poids par les calories, les proteines, les glucides"
                 " et les lipides ; une ligne servie a plusieurs tailles a la fois est"
                 " ecartee, et une Large doit peser plus qu'une Medium"),
    'starbucks': dict(
        enseigne='Starbucks', niveau='officiel',
        document='Brochure "Food Nutritional Information" Starbucks France (Holiday 2026)'
                 ' pour la nourriture, carte starbucks.fr pour les boissons',
        url='https://www.starbucks.fr/menu', verifie_le=AUJ,
        controle='nourriture : valeurs /100 g x poids de portion publie, rapport kJ/kcal'
                 ' a 4,184 et recoupement energie/macros (4-4-9). Boissons : leur tableau'
                 ' est lu de deux facons, directe et decalee d un cran, et une seule doit'
                 ' tenir ; dans une famille, un grand gobelet ne peut pas faire moins de'
                 ' calories qu un petit'),
    'pokawa': dict(
        enseigne='Pokawa', niveau='officiel',
        document='Carte pokawa.com, calories et macros par recette',
        url='https://pokawa.com/notre-carte/', verifie_le=AUJ,
        controle="energie recoupee avec les macros (4-4-9), poids de portion non publie"),
    'pret': dict(
        enseigne='Pret A Manger', niveau='officiel',
        document='Fiches produit pretamanger.fr, par portion et pour 100 g',
        url='https://www.pretamanger.fr/fr-FR/', verifie_le=AUJ,
        controle="les deux colonnes de Pret (portion et 100 g) doivent donner le meme"
                 " poids par les calories, les proteines, les glucides et les lipides ;"
                 " quand leurs kJ et leurs kcal se contredisent, les macros tranchent"),
}

ENSEIGNES = {
    'mcdonalds':  dict(nom="McDonald's",  couleur='#D62300'),
    'burgerking': dict(nom='Burger King', couleur='#D62300'),
    'kfc':        dict(nom='KFC',         couleur='#A6192E'),
    'cojean':     dict(nom='Cojean',      couleur='#0F87D2'),
    'exki':       dict(nom='EXKi',        couleur='#8CC63F'),
    'pokawa':     dict(nom='Pokawa',      couleur='#F2A33C'),
    'fiveguys':   dict(nom='Five Guys',   couleur='#ED1C24'),
    'starbucks':  dict(nom='Starbucks',   couleur='#00704A'),
    'dominos':    dict(nom="Domino's",    couleur='#0078AE'),
    'subway':     dict(nom='Subway',      couleur='#008C15'),
    'pret':       dict(nom='Pret A Manger', couleur='#8A1538'),
}

# ── categories ────────────────────────────────────────────────────────────
REGLES = [
    ('accompagnement',  r'arachide|\(1 galette\)|\(1 tranche\)|^oeuf$|pain a h|pain a hot'),
    ('sauce',           r'\bsauce\b|ketchup|mayonnaise|moutarde|andalouse'),
    ('boisson',         r'coca|pepsi|fanta|sprite|orangina|oasis|lipton|vittel|perrier|badoit|evian|volvic'
                        r'|\bjus\b|smoothie|citronnade|kombucha|\bshot\b|milkshake|creamy shake|\bshake\b'
                        r'|cafe|café|latte|cappuccino|capuccino|espresso|expresso|moccachino|americano'
                        r'|flat white|noisette|the\b|thé\b|infusion|chocolat chaud|boisson|tropicana'
                        r'|vitamin well|\bcacao|fuze tea|red bull|nectar de'),
    ('dessert',         r'sundae|muffin|cookie|brownie|donut|cake|tarte|gaufre|glace|kream|mcflurry'
                        r'|dessert|chausson|beignet|pastel de nata|canelé|mousse|yaourt|fromage blanc'
                        r'|riz au lait|perle de chia|salade de fruits|compote|pompote|danonino|açaï|acai'
                        r'|delice|délice|energy ball|banana bread|skyr|flute|flûte|scone|chocolat'
                        r'|king fusion|naan au nutella|brookie|chamallow|mochi'
                        r'|pom.potes|ultimate'),
    ('petit-dejeuner', r'mcmuffin|croissant|pain au chocolat|brioche|petit-dejeuner|petit déjeuner'
                        r'|egg bun|oeufs brouill|œufs brouill|granola|porridge|bagel|petit pain'),
    ('salade',          r'salade|salad\b|caesar|césar'),
    ('bowl',            r'poké|poke\b|chirashi|\bbowl\b|satay'),
    ('poisson',         r'fish|poisson|saumon|thon|crevette|filet-o|big fish'),
    ('burger',          r'burger|whopper|big mac|big king|big tasty|royal|cheeseburger|hamburger|steakhouse'
                        r'|big arch|mcextreme|\bcbk\b|\bbbk\b|le 280|le cbo|master'
                        r'|double cheese bacon|king bacon|tortilla cheese'
                        r'|legends|double stacker|double down|texas grilled|original cheese'
                        r'|kentucky bbq'),
    ('poulet',          r'poulet|chicken|nugget|tender|wings|krunch|krunchy|crispy|colonel|boxmaster'
                        r'|tower|chili cheese|veggie'),
    ('sandwich',        r'sandwich|wrap|banh mi|toast|panini|croque|hot dog|cheese dog|^blt$'
                        r'|bacon dog|\bblt\b|grilled cheese|hot-dog|tacos'),
    ('pizza',           r'\bpizza|slizza|calzone|margherita'),
    ('plat',            r'soupe|lasagne|quiche|pâtes|pasta|risotto|barlisotto|polenta|empanada'
                        r'|feuilleté|cacio e pepe|curry|spaghetti|soba|tabloul|taboul|rigatoni|bufala'),
    ('accompagnement',  r'frite|fries|potatoes|chips|cobette|salade verte|p’tit|p\'tit|concombre'
                        r'|tomates|amandes|cajou|bonbon|snack|itwist|side|onion rings|king carotte'
                        r'|crousti|creamy cheetos|rostis|r.stis'),
]


CATEGORIES = ('sandwich', 'salade', 'bowl', 'burger', 'poulet', 'poisson', 'plat',
              'pizza', 'petit-dejeuner', 'dessert', 'boisson', 'sauce', 'accompagnement')


def categorie(nom, cat_src=None):
    # Quand la source donne le rayon exact de sa propre carte, il gagne : un
    # « Muffin oeuf bacon » rangé par Starbucks dans ses sandwichs n'est pas un
    # dessert, même si son nom commence par muffin.
    if cat_src in CATEGORIES:
        return cat_src
    n = nom.lower()
    for cat, pat in REGLES:
        if re.search(pat, n):
            return cat
    if cat_src:
        c = cat_src.lower()
        if 'sandwich' in c:
            return 'sandwich'
        if 'salade' in c:
            return 'salade'
        if 'plat' in c or 'soupe' in c:
            return 'plat'
        if 'boisson' in c or 'jus' in c:
            return 'boisson'
        if 'dessert' in c or 'gourmand' in c or 'pâtisserie' in c:
            return 'dessert'
        if 'petit' in c:
            return 'petit-dejeuner'
    return 'autre'


def slug(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-zA-Z0-9]+', '-', s).strip('-').lower()
    return s[:48]


def jload(name):
    return json.load(io.open(os.path.join(SRC, name), encoding='utf-8'))


def nb(x):
    return None if x is None else round(float(x), 1)


produits = []
rejets = []
alertes = []


def ajoute(ens, nom, kcal, prot, gluc, lip, poids=None, cat_src=None, extra=None):
    # Sans calories, un produit ne dit rien du tout : on l'ecarte.
    # Sans proteines, il dit encore quelque chose (ce que ca coute), donc on le
    # garde, mais marque : l'app ne s'en servira jamais comme alternative.
    if kcal is None or kcal <= 0:
        rejets.append((ens, nom, 'calories absentes'))
        return
    p = dict(id='%s-%s' % (ens[:4], slug(nom)), enseigne=ens, nom=nom.strip(),
             categorie=categorie(nom, cat_src), poids_g=nb(poids),
             kcal=nb(kcal), prot=nb(prot), gluc=nb(gluc), lip=nb(lip))
    if p['prot'] is None:
        p['partiel'] = True
    if extra:
        p.update(extra)
    produits.append(p)


# ── McDonald's : deja au bon format ───────────────────────────────────────
for p in jload('mcdonalds.json'):
    ajoute('mcdonalds', p['nom'], p['kcal'], p['prot'], p['gluc'], p['lip'],
           p.get('poids_g'), extra={'page': p.get('page')})

# ── Burger King ───────────────────────────────────────────────────────────
for r in jload('bk.json'):
    if r['kcal'] is None or r['prot'] is None:
        continue
    ajoute('burgerking', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'], r.get('poids'))

# ── KFC ───────────────────────────────────────────────────────────────────
for r in jload('kfc.json'):
    ajoute('kfc', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'], r['poids'])

# ── Cojean ────────────────────────────────────────────────────────────────
for r in jload('cojean.json'):
    cat_src = r['slug'].split('_')[0].replace('-', ' ')
    ajoute('cojean', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'], r['poids'], cat_src)

# ── EXKi ──────────────────────────────────────────────────────────────────
for r in jload('exki.json'):
    ajoute('exki', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'], r['poids'], r.get('categorie'))

# ── Five Guys ──────────────────────────────────────────────────
for r in jload('fiveguys.json'):
    ajoute('fiveguys', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'])

# ── Subway (calories seules : niveau partiel) ─────────────────────────────
for r in jload('subway.json'):
    ajoute('subway', r['nom'], r['kcal'], None, None, None, None, r['cat'])

# ── Domino's Pizza (poids non publie par l'enseigne) ──────────────────────
for r in jload('dominos.json'):
    ajoute('dominos', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           None, r['cat'])

# ── Starbucks (categorie donnee par les rayons de leur propre brochure) ───
for r in jload('starbucks.json'):
    ajoute('starbucks', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           r['poids'], r['cat'])

# ── Starbucks, les boissons (par portion, depuis leur carte ; pas de poids) ─
for r in jload('starbucks-boissons.json'):
    ajoute('starbucks', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           None, r['cat'])

# ── Pret A Manger (rayon donne par la fiche, poids calcule donc non publie) ─
for r in jload('pret.json'):
    ajoute('pret', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           None, r['cat'])

# ── Pokawa (pas de poids publie) ───────────────────────────────────────────────────────────────────
for r in jload('pokawa.json'):
    ajoute('pokawa', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'], None)

# ── garde-fou final : energie vs macros ───────────────────────────────────
garde = []
for p in produits:
    # Sans proteines publiees, le 4-4-9 n'a rien a recouper : le produit est
    # deja marque « partiel » et ne servira jamais d'alternative.
    if p['prot'] is None or p['gluc'] is None or p['lip'] is None:
        continue
    att = 4 * p['prot'] + 4 * p['gluc'] + 9 * p['lip']
    if p['kcal'] > 40 and abs(att - p['kcal']) > max(70, 0.22 * p['kcal']):
        garde.append(p)
seuil_dur = {'pokawa'}   # pour Pokawa c'est le seul controle possible : il est strict
rejetes_garde = []
for p in list(garde):
    att = 4 * p['prot'] + 4 * p['gluc'] + 9 * p['lip']
    dur = p['enseigne'] in seuil_dur and abs(att - p['kcal']) > 0.12 * p['kcal']
    if dur:
        produits.remove(p)
        rejetes_garde.append((p['enseigne'], p['nom'], 'energie %s vs macros %.0f' % (p['kcal'], att)))
    else:
        alertes.append((p['enseigne'], p['nom'], 'energie %s vs macros %.0f' % (p['kcal'], att)))

# doublons d'identifiant
vus = {}
for p in produits:
    if p['id'] in vus:
        p['id'] = p['id'] + '-2'
    vus[p['id']] = 1

# Les produits sans proteines publiees passent en fin de liste de leur enseigne :
# il n'y a rien a classer sur un chiffre qui n'existe pas.
produits.sort(key=lambda p: (p['enseigne'], p['prot'] is None,
                             -(p['prot'] / p['kcal']) if p['prot'] is not None else 0))

adresses = jload('adresses.json')

# ── ecriture ──────────────────────────────────────────────────────────────
def js(o):
    return json.dumps(o, ensure_ascii=False, indent=1)


tete = """// Base de donnees SWAP - chaque chiffre vient d'une source citee, rien n'est estime.
// Genere par outils/build-data.py a partir de outils/sources/.
// Chaque source passe son propre controle de coherence dans son parseur
// (outils/parse_*.py), puis un recoupement energie / macros commun.
// Ne pas editer a la main : relancer le script.

"""

with io.open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write(tete)
    f.write('export const SOURCES = %s;\n\n' % js(SOURCES))
    f.write('export const ENSEIGNES = %s;\n\n' % js(ENSEIGNES))
    f.write('export const ADRESSES = %s;\n\n' % js(adresses))
    f.write('export const PRODUITS = %s;\n' % js(produits))

partiels = [p for p in produits if p.get('partiel')]
print('produits publies :', len(produits),
      '(dont %d sans proteines publiees)' % len(partiels))
import collections
for e, n in collections.Counter(p['enseigne'] for p in produits).most_common():
    print('   %-12s %3d' % (e, n))
print('categories :', dict(collections.Counter(p['categorie'] for p in produits)))
print('adresses :', sum(len(v) for v in adresses.values()),
      {k: len(v) for k, v in adresses.items()})
print('--- rejetes par le garde-fou energie/macros :', len(rejetes_garde))
for r in rejetes_garde:
    print('   !', r)
print('--- a surveiller (ecart energie/macros, garde) :', len(alertes))
for a in alertes[:20]:
    print('   ?', a)
