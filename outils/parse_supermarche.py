# -*- coding: utf-8 -*-
"""Le rayon « a manger tout de suite » des supermarches, via Open Food Facts.

Jusqu'ici, chaque chiffre de Swap venait du document d'une enseigne. Ici, non,
et il faut le dire franchement : Open Food Facts est une base ouverte, remplie
par des contributeurs qui photographient les emballages. Le chiffre d'origine
est celui que le fabricant est oblige d'imprimer sur son paquet - c'est une
declaration officielle - mais entre le paquet et nous, il y a eu une saisie.
Chaque produit garde donc son niveau :

  fabricant : le fabricant lui-meme a depose ses donnees dans la base
  etiquette : un contributeur a recopie l'etiquette du paquet

L'app affiche ce niveau et invite a verifier l'emballage. Elle ne melange pas
ces produits avec ceux des enseignes sans le dire.

On ne prend que ce qui se mange sur le pouce, en une fois : un sandwich, un
wrap, une salade en barquette, entre 80 et 450 g. Pas de plaquette de jambon,
pas de paquet de riz. Swap ne veut pas devenir un compteur de calories ou l'on
pese 200 g de poulet : il repond a « je suis a cote d'un supermarche, qu'est-ce
que je prends ».

Les garde-fous sont les memes que partout ailleurs, parce qu'une base ouverte
contient fatalement des erreurs de saisie :

  - energie et macros doivent s'accorder en 4-4-9, a 20 % pres ;
  - proteines + glucides + lipides ne peuvent pas peser plus que le paquet ;
  - pas plus de 30 g de proteines aux 100 g, pas plus de 400 kcal aux 100 g
    pour un produit frais de ce rayon ;
  - un poids de paquet publie, sinon on ne sait pas ce qu'on mange.
"""
import io, json, os, re, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
MOISSON = os.path.join(BRUT, 'openfoodfacts-grabandgo.json')

# Open Food Facts demande qu'on se nomme. On se nomme, et honnetement.
UA = {'User-Agent': 'swap/1.0 (https://zolomach.github.io/swap/)'}
RECHERCHE = 'https://search.openfoodfacts.org/search'
FICHE = 'https://world.openfoodfacts.org/api/v2/product/%s.json'
PAUSE = 0.35

# categorie Open Food Facts -> (categorie Swap, combien on en garde)
RAYONS = [
    ('en:sandwiches', 'sandwich', 150),
    ('en:prepared-salads', 'salade', 90),
    ('en:wraps', 'sandwich', 40),
]

POIDS_MIN, POIDS_MAX = 80.0, 450.0
TOL_MACROS = 0.20
PETIT = 40.0
PROT_MAX_100 = 30.0
KCAL_MAX_100 = 400.0
KCAL_MIN_100 = 20.0

CHAMPS = ('code,product_name,brands,quantity,product_quantity,serving_quantity,'
          'states_tags,data_sources,unique_scans_n,completeness')


def lis(url, essais=3, delai=45):
    for i in range(essais):
        try:
            req = urllib.request.Request(url, headers=UA)
            return urllib.request.urlopen(req, timeout=delai).read().decode('utf-8', 'replace')
        except Exception:
            if i == essais - 1:
                return None
            time.sleep(2.0)
    return None


def cherche(categorie, pages=4, taille=100):
    """Les fiches d'un rayon, vendues en France, avec un tableau rempli."""
    q = ('categories:"%s" AND countries:"en:france"' % categorie)
    sortie = []
    for page in range(1, pages + 1):
        u = RECHERCHE + '?' + urllib.parse.urlencode(
            {'q': q, 'page_size': str(taille), 'page': str(page),
             'fields': CHAMPS, 'langs': 'fr'})
        t = lis(u)
        if not t:
            break
        try:
            d = json.loads(t)
        except ValueError:
            break
        hits = d.get('hits') or []
        if not hits:
            break
        sortie.extend(hits)
        time.sleep(PAUSE)
    return sortie


def nom_marque(p):
    m = p.get('brands') or []
    if isinstance(m, str):
        m = [m]
    propres = []
    for x in m:
        x = re.sub(r'^[a-z]{2}:', '', str(x)).strip()
        if x and x.lower() not in [y.lower() for y in propres]:
            propres.append(x)
    return ', '.join(propres[:2])


def niveau_de(p):
    s = (p.get('data_sources') or '')
    if isinstance(s, list):
        s = ', '.join(s)
    return 'fabricant' if re.search(r'producers?\b|producer -', s, re.I) else 'etiquette'


def retenable(p):
    """Un paquet d'une portion, avec un tableau declare rempli."""
    q = p.get('product_quantity')
    if not isinstance(q, (int, float)):
        return False
    if not (POIDS_MIN <= float(q) <= POIDS_MAX):
        return False
    etats = p.get('states_tags') or []
    if 'en:nutrition-facts-completed' not in etats:
        return False
    return bool(p.get('product_name'))


def nutriments(code):
    t = lis(FICHE % urllib.parse.quote(str(code))
            + '?fields=product_name,brands,quantity,product_quantity,nutriments,nutrition_data_per')
    if not t:
        return None
    try:
        d = json.loads(t)
    except ValueError:
        return None
    if d.get('status') != 1:
        return None
    return d.get('product') or None


def controle(kcal100, prot100, gluc100, lip100, poids):
    """(motif du refus) ou None."""
    for v in (kcal100, prot100, gluc100, lip100):
        if v is None:
            return 'tableau incomplet'
    if not (KCAL_MIN_100 <= kcal100 <= KCAL_MAX_100):
        return 'densite energetique invraisemblable : %.0f kcal aux 100 g' % kcal100
    if prot100 > PROT_MAX_100:
        return '%.1f g de proteines aux 100 g' % prot100
    matiere = prot100 + gluc100 + lip100
    if matiere > 100.0:
        return '%.0f g de macros dans 100 g' % matiere
    att = 4 * prot100 + 4 * gluc100 + 9 * lip100
    if kcal100 >= PETIT and att > 0:
        e = abs(att - kcal100) / kcal100
        if e > TOL_MACROS:
            return 'energie et macros a %.0f %% d ecart (4-4-9)' % (e * 100)
    if not (POIDS_MIN <= poids <= POIDS_MAX):
        return 'poids du paquet hors du rayon a emporter : %.0f g' % poids
    return None


def moissonne():
    tout = []
    for categorie, _, _ in RAYONS:
        hits = cherche(categorie)
        gardes = [h for h in hits if retenable(h)]
        print('   %-22s %4d fiches lues, %3d a emporter' % (categorie, len(hits), len(gardes)))
        for h in gardes:
            h['_rayon'] = categorie
        tout.extend(gardes)
    io.open(MOISSON, 'w', encoding='utf-8').write(json.dumps(
        dict(source='Open Food Facts, recherche par rayon',
             releve_le=time.strftime('%Y-%m-%d'), produits=tout), ensure_ascii=False))
    print('%d fiches retenues en tout' % len(tout))
    return tout


def main():
    if '--rafraichir' in sys.argv or not os.path.exists(MOISSON):
        if moissonne() is None:
            return 1
    brut = json.load(io.open(MOISSON, encoding='utf-8'))['produits']

    # Les plus scannes d'abord : ce sont ceux qu'on trouve vraiment en rayon.
    par_rayon = {}
    for h in brut:
        par_rayon.setdefault(h.get('_rayon'), []).append(h)
    choisis = []
    for categorie, cat_swap, combien in RAYONS:
        liste = par_rayon.get(categorie) or []
        liste.sort(key=lambda h: (-(h.get('unique_scans_n') or 0),
                                  -(h.get('completeness') or 0)))
        for h in liste[:combien]:
            h['_cat'] = cat_swap
            choisis.append(h)
    print('%d fiches a verifier' % len(choisis))

    retenus, ecartes = [], []
    vus = set()
    for i, h in enumerate(choisis, 1):
        p = nutriments(h['code'])
        time.sleep(PAUSE)
        if not p:
            ecartes.append((h.get('product_name'), 'fiche illisible'))
            continue
        n = p.get('nutriments') or {}
        poids = h.get('product_quantity') or p.get('product_quantity')
        motif = None
        try:
            poids = float(poids)
        except (TypeError, ValueError):
            motif = 'pas de poids de paquet'
        if motif is None:
            motif = controle(n.get('energy-kcal_100g'), n.get('proteins_100g'),
                             n.get('carbohydrates_100g'), n.get('fat_100g'), poids)
        nom = re.sub(r'\s+', ' ', (h.get('product_name') or '')).strip()
        if motif:
            ecartes.append((nom, motif))
            continue
        marque = nom_marque(h) or nom_marque(p)
        cle = (nom.lower(), marque.lower())
        if cle in vus:
            continue
        vus.add(cle)
        f = poids / 100.0
        retenus.append(dict(
            nom=nom, marque=marque, categorie=h.get('_cat'),
            kcal=round(n['energy-kcal_100g'] * f, 1),
            prot=round(n['proteins_100g'] * f, 1),
            gluc=round(n['carbohydrates_100g'] * f, 1),
            lip=round(n['fat_100g'] * f, 1),
            poids=round(poids, 1),
            niveau=niveau_de(h),
            code=str(h['code'])))
        if i % 50 == 0:
            print('   %d verifiees, %d retenues' % (i, len(retenus)))

    io.open(os.path.join(DEST, 'supermarche.json'), 'w', encoding='utf-8').write(
        json.dumps(retenus, ensure_ascii=False, indent=1))
    fab = sum(1 for p in retenus if p['niveau'] == 'fabricant')
    print('%d produits retenus (%d deposes par le fabricant, %d recopies de '
          'l etiquette), %d ecartes' % (len(retenus), fab, len(retenus) - fab, len(ecartes)))
    for n, m in ecartes[:15]:
        print('   ECARTE  %-40s %s' % (str(n)[:40], m))
    return 0


if __name__ == '__main__':
    sys.exit(main())
