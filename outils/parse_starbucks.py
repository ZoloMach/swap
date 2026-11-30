# -*- coding: utf-8 -*-
"""Starbucks France - brochure nutritionnelle officielle (PDF du site).

Starbucks ne publie pas la valeur de la portion : il publie les valeurs pour
100 g, et le poids de la portion a cote. La portion se calcule donc exactement,
ce n'est pas une estimation : 280 kcal/100 g sur un panini de 180 g font
504 kcal, point.

Trois pieges dans leur tableau, et aucun ne se devine :

  - des cellules vides (les fibres, souvent) qui decalent les colonnes. On
    essaie toutes les facons de replacer les trous, et on ne garde la ligne
    que si une seule lecture est coherente. Deux lectures possibles, on ecarte ;
  - « 1 839,0 », avec l'espace des milliers, qui se lirait sinon comme deux
    nombres ;
  - des poids de portion qui donneraient un produit a plus de 1 200 kcal.

Et les deux memes controles que pour Five Guys :

  - le rapport kJ / kcal doit valoir 4,184, la conversion reglementaire ;
  - l'energie doit se retrouver dans les macros (4-4-9).

Une ligne qui echoue est ecartee, pas corrigee.
"""
import io, itertools, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')

KJ_PAR_KCAL = 4.184
TOL_ENERGIE = 0.03
TOL_MACROS = 0.20          # leurs valeurs /100 g sont souvent arrondies a l'entier
KCAL_PORTION_MAX = 1200

COLONNES = ['kj', 'kcal', 'lip', 'sat', 'gluc', 'sucres', 'fibres', 'prot', 'sel']
# Les seules colonnes qu'ils laissent vides. Jamais l'energie ni les proteines :
# une ligne qui en manque est inexploitable, pas a completer.
VIDABLES = ['sat', 'sucres', 'fibres', 'sel']

OUINON = re.compile(r'(?:Yes|No)\s*/\s*(?:Ja|Niet)\s*/\s*(?:Oui|Non)')
VALEUR = re.compile(r'^<?\s*\d[\d  ]*(?:[.,]\s?\d+)?$')

# Les rayons du PDF, qui donnent aussi la categorie dans l'app.
RAYONS = {
    'SANDWICHS': 'sandwich', 'DONUTS': 'dessert', 'MUFFINS': 'dessert',
    'LOAF CAKES': 'dessert', 'CAKEPOPS': 'dessert', 'SQUARE CAKES': 'dessert',
    'CHEESECAKES': 'dessert', 'SWEET BUNS & BREADS': 'petit-dejeuner',
    'BAKED IN STORE': 'petit-dejeuner', 'NO BAKED IN STORE - PRECOOKED': 'dessert',
    'SALAD BOWL': 'bowl', 'YOGURT': 'dessert', 'IMPULSE': 'dessert',
    'READY TO DRINK': 'boisson', 'SIDES': 'sauce',
}

# Leur tableau est en anglais, et plusieurs noms sont tronques par la mise en
# page (« Tomato & Mozzarella », le « Panini » etant passe a la ligne). On
# redonne le nom lisible. Les chiffres, eux, viennent tous du tableau.
NOMS = {
    'tomato & mozzarella': 'Panini tomate mozzarella',
    'chicken & cheddar panini': 'Panini poulet cheddar',
    'focaccia primi': 'Focaccia Primi dinde',
    'focaccia veggie': 'Focaccia veggie',
    'ham & cheese toastie': 'Toastie jambon fromage',
    'five cheese toastie': 'Toastie cinq fromages',
    'turkey toastie': 'Toastie dinde',
    'chicken cajun toastie': 'Toastie poulet cajun',
    'egg & bacon muffin': 'Muffin oeuf bacon',
    'egg & avocado muffin': 'Muffin oeuf avocat',
    'scrambled egg cheese': 'Oeufs brouilles fromage',
    'scrambled eggs bacon': 'Oeufs brouilles bacon',
    'mini tuna': 'Mini sandwich thon',
    'mini turkey': 'Mini sandwich dinde',
    'mini iberian': 'Mini sandwich iberique',
    'mini salmon': 'Mini sandwich saumon',
    'croque monsieur': 'Croque monsieur',
    'ham & cheese croissant': 'Croissant brioche jambon fromage',
    'cristal donut': 'Donut sucre Cristal',
    'white donut': 'Donut blanc',
    'donut bearista': 'Donut Bearista',
    'muffin myrtille fourre': 'Muffin myrtille',
    'hot choco': 'Muffin chocolat chaud',
    'matcha cherry': 'Muffin matcha cerise',
    'star red velvet': 'Muffin red velvet',
    'banane lc': 'Cake banane',
    'carrot lc': 'Cake carotte',
    'lemon lc': 'Cake citron',
    'caramel butter vanilla': 'Cake caramel vanille',
    'birthday cakepop': 'Cakepop anniversaire',
    'cookie and cream': 'Cakepop cookies et creme',
    'bear cakepop': 'Cakepop ours',
    'brownie fr': 'Brownie',
    'pistachio square': 'Carre pistache',
    'hello dollie': 'Carre Hello Dollie',
    'caramelised banana': 'Cheesecake banane caramelisee',
    'raspberry': 'Cheesecake framboise',
    'nature': 'Cheesecake nature',
    'pistachio pyramid': 'Pyramide pistache',
    'hazelnut pyramid': 'Pyramide noisette',
    'bagel nature': 'Bagel nature',
    'bagel confiture fraise': 'Bagel confiture de fraise',
    'bagel peanut butter': 'Bagel beurre de cacahuete',
    'pain au chocolate': 'Pain au chocolat',
    'chocolate chunk': 'Cookie pepites de chocolat',
    'all chocolate': 'Cookie tout chocolat',
    'white chocolate cookie': 'Cookie chocolat blanc',
    'cookie toffee nut': 'Cookie toffee nut',
    'cinnamon roll fr': 'Cinnamon roll',
    'buddhha bowl': 'Buddha Bowl vegetarien',
    'poke bowl': 'Poke Bowl',
    'creamy protein': 'Yaourt proteine stracciatella',
    'creamy protein pistache': 'Yaourt proteine pistache',
    'tiramisu': 'Tiramisu',
    'gold coin': 'Piece chocolat Gold Coin',
    'caramel waffles': 'Gaufres caramel',
    'cookie straw': 'Paille cookie',
    'meteorites candy': 'Bonbons Meteorites',
    'mermaid candy': 'Bonbons Mermaid',
    'hazelnut bar': 'Barre noisette',
    'pistachio bar': 'Barre pistache',
    'fruit crush': 'Fruit crush',
    'white peach ice tea': 'The glace peche blanche',
    'lemon mint ice tea': 'The glace citron menthe',
    'apple juice 33cl': 'Jus de pomme 33 cl',
    'lemon citrus 33cl': 'Citronnade 33 cl',
    'mixed berries smoothie': 'Smoothie fruits rouges 33 cl',
    'apple kiwi smoothie 33': 'Smoothie pomme kiwi 33 cl',
    'exotic juice 33cl': 'Jus exotique 33 cl',
    'tropical smoothie 33 cl': 'Smoothie tropical 33 cl',
    'orange juice 33cl': 'Jus d orange 33 cl',
    'yaourt saveur fraise': 'Yaourt saveur fraise',
    'caramel sauce': 'Sauce caramel',
    'strawberry jam /': 'Confiture de fraise',
    'apricot jam / confiture': 'Confiture d abricot',
    'honey / miel': 'Miel',
    'maple syrup / sirop': 'Sirop d erable',
    'pancakes': 'Pancakes',
    'croissant': 'Croissant',
    'holiday treat': 'Holiday treat',
    'muffin double chocolat': 'Muffin double chocolat',
    'muffin pepite de chocolat': 'Muffin pepites de chocolat',
}


def sansaccent(s):
    for a, b in (('à', 'a'), ('â', 'a'), ('é', 'e'), ('è', 'e'),
                 ('ê', 'e'), ('ë', 'e'), ('î', 'i'), ('ï', 'i'),
                 ('ô', 'o'), ('û', 'u'), ('ù', 'u'), ('ç', 'c')):
        s = s.replace(a, b).replace(a.upper(), b.upper())
    return s


def nombre(jeton):
    if jeton is None:
        return None
    j = jeton.strip()
    if not j or set(j) <= set('-– '):
        return None
    j = j.lstrip('<').replace(' ', '').replace(' ', '').replace(',', '.')
    try:
        return float(j)
    except ValueError:
        return None


def propre(s):
    return re.sub(r'\s+', ' ', s).strip(' *•')


def lectures(jetons):
    """Toutes les facons de replacer les cellules vides, sans bouger l'ordre."""
    manque = len(COLONNES) - len(jetons)
    if manque == 0:
        yield dict(zip(COLONNES, jetons))
        return
    if manque < 0 or manque > 2:
        return
    places = [COLONNES.index(c) for c in VIDABLES]
    for combo in itertools.combinations(places, manque):
        v = list(jetons)
        for i in sorted(combo):
            v.insert(i, None)
        yield dict(zip(COLONNES, v))


def controle(j):
    """(ok, motif) : on ne garde que ce qui tombe juste deux fois."""
    v = {k: nombre(x) for k, x in j.items()}
    if not v['kcal'] or not v['kj']:
        return False, 'energie manquante'
    attendu_kj = v['kcal'] * KJ_PAR_KCAL
    e = abs(attendu_kj - v['kj']) / attendu_kj
    if e > TOL_ENERGIE:
        return False, 'rapport kJ/kcal a %.0f %% de 4,184' % (e * 100)
    if None in (v['prot'], v['gluc'], v['lip']):
        return False, 'macros manquantes'
    attendu = 4 * v['prot'] + 4 * v['gluc'] + 9 * v['lip']
    if attendu <= 0:
        return False, 'macros nulles'
    m = abs(attendu - v['kcal']) / v['kcal']
    if m > TOL_MACROS:
        return False, 'energie et macros a %.0f %% d ecart (4-4-9)' % (m * 100)
    return True, v


def lis_ligne(ligne):
    """Renvoie (nom, portion_g, [jetons de droite]) ou None."""
    bornes = list(OUINON.finditer(ligne))
    if len(bornes) < 2:
        return None
    gauche, droite = ligne[:bornes[0].start()], ligne[bornes[-1].end():]

    # Les colonnes sont separees par plusieurs espaces ; l'espace des milliers
    # est seul. C'est ce qui distingue « 1 839,0 » de deux colonnes voisines.
    g = [x for x in re.split(r'\s{2,}', gauche.strip()) if x]
    if len(g) < 2 or not VALEUR.match(g[-1]):
        return None
    portion = nombre(g[-1])
    if not portion or portion <= 0:
        return None
    nom = propre(' '.join(g[:-1]))
    if not nom:
        return None
    d = [x for x in re.split(r'\s{2,}', droite.strip()) if x]
    if not all(VALEUR.match(x) or set(x) <= set('-–') for x in d):
        return None
    return nom, portion, d


def nomme(nom):
    cle = sansaccent(nom.lower()).strip(' *')
    return NOMS.get(cle, nom)


# Deux rayons melangent le sucre et le sale : « BAKED IN STORE » tient le
# croissant et quatre cookies, « SWEET BUNS & BREADS » les bagels et des
# viennoiseries. Un cookie de 592 kcal n'est pas un petit-dejeuner, et l'app
# ne doit jamais pouvoir le proposer comme un repas.
SUCRE = re.compile(r'cookie|pyramide|holiday')


def affine(cat, nom):
    if cat == 'petit-dejeuner' and SUCRE.search(sansaccent(nom.lower())):
        return 'dessert'
    return cat


def main():
    chemin = os.path.join(BRUT, 'starbucks-food.pdf')
    if not os.path.exists(chemin):
        print('PDF introuvable :', chemin)
        return 1

    from pypdf import PdfReader
    reader = PdfReader(chemin)

    retenus, ecartes, anomalies, sans_nom = [], [], [], []
    vus = set()
    rayon = ''
    for page in reader.pages:
        for ligne in (page.extract_text(extraction_mode='layout') or '').split('\n'):
            nu = propre(ligne)
            if nu.upper() in RAYONS:
                rayon = nu.upper()
                continue
            lu = lis_ligne(ligne)
            if not lu:
                continue
            nom, portion, jetons = lu

            # une seule lecture coherente, sinon on n'invente pas
            bonnes, motif = [], 'colonnes illisibles'
            for j in lectures(jetons):
                ok, r = controle(j)
                if ok:
                    bonnes.append((j, r))
                else:
                    motif = r
            distinctes = set((round(r['kcal'], 1), round(r['prot'], 1)) for _, r in bonnes)
            if not bonnes:
                ecartes.append((nom, motif))
                continue
            if len(distinctes) > 1:
                ecartes.append((nom, 'plusieurs lectures coherentes, on ne tranche pas'))
                continue
            j, v = bonnes[0]

            kcal = v['kcal'] * portion / 100.0
            if kcal > KCAL_PORTION_MAX:
                ecartes.append((nom, 'portion de %g g -> %.0f kcal, poids douteux'
                                % (portion, kcal)))
                continue
            if v['sat'] is not None and v['sat'] > v['lip'] + 0.5:
                anomalies.append((nom, 'AG satures (%g) > matieres grasses (%g)'
                                  % (v['sat'], v['lip'])))

            propose = nomme(nom)
            if propose == nom and sansaccent(nom.lower()).strip(' *') not in NOMS:
                sans_nom.append(nom)
            if propose.lower() in vus:
                continue
            vus.add(propose.lower())
            # un « < » devant les proteines ne promet rien : on n'en promet pas
            sure = not (j['prot'] or '').strip().startswith('<')
            retenus.append(dict(
                nom=propose, rayon=rayon,
                cat=affine(RAYONS.get(rayon, ''), propose),
                poids=portion, kcal=round(kcal),
                prot=round(v['prot'] * portion / 100.0, 1) if sure else 0.0,
                gluc=round(v['gluc'] * portion / 100.0, 1),
                lip=round(v['lip'] * portion / 100.0, 1)))

    io.open(os.path.join(DEST, 'starbucks.json'), 'w', encoding='utf-8').write(
        json.dumps(retenus, ensure_ascii=False, indent=1))

    print('Starbucks : %d produits retenus' % len(retenus))
    for p in sorted(retenus, key=lambda p: -p['prot'] / max(p['kcal'], 1)):
        print('   %-14s %-33s %4.0f g %5d kcal %5.1f g prot' % (
            p['cat'], p['nom'][:33], p['poids'], p['kcal'], p['prot']))
    print('--- ecartes : %d' % len(ecartes))
    for n, m in ecartes:
        print('   ! %-33s %s' % (n[:33], m))
    if anomalies:
        print('--- coquilles de leur tableau, hors colonnes publiees : %d' % len(anomalies))
        for n, m in anomalies:
            print('   ? %-33s %s' % (n[:33], m))
    if sans_nom:
        print('--- noms laisses tels quels : %d' % len(set(sans_nom)))
        for n in sorted(set(sans_nom)):
            print('   .', n[:48])
    return 0


if __name__ == '__main__':
    sys.exit(main())
