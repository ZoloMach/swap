# -*- coding: utf-8 -*-
"""Pret A Manger France - fiches produit de pretamanger.fr.

C'est la source la plus propre rencontree jusqu'ici : chaque fiche produit
porte, dans les donnees de la page, un tableau complet avec deux colonnes,
par portion et pour 100 g. Energie, matieres grasses, glucides, proteines,
sel : tout y est, et deux fois. Le rayon de la carte y est aussi, donc le
classement vient de Pret et pas de nous.

Trois lectures independantes de chaque produit, donc trois controles :

1. Le poids. La portion divisee par les valeurs pour 100 g donne le poids du
   produit, et ce poids doit sortir le meme qu'on le calcule depuis les
   calories, depuis les proteines, depuis les glucides ou depuis les lipides.
   C'est le controle qui marche toujours, et c'est le plus severe.
2. Energie contre macros, en 4-4-9.
3. kJ contre kcal, a 4,184.

Quand 2 et 3 ne sont pas d'accord entre eux, il y a un cas interessant : leur
colonne kJ et leur colonne kcal se contredisent. On ne devine pas, on fait
trancher les macros. Si les macros confirment les kcal, c'est leur colonne kJ
qui est fautive, et on publie : on ne publie pas de kJ. Si les macros
desavouent les kcal, c'est le chiffre qu'on allait publier qui est faux, et la
ligne saute.

En dessous de 40 kcal la portion, les arrondis de leur tableau dominent
l'arithmetique (5 kcal arrondis, c'est deja 10 % d'incertitude) : le
recoupement energie / macros ne veut plus rien dire, et il ne reste que
l'accord des deux colonnes sur le poids.

Quand Pret ne publie pas les proteines d'un produit, il entre en « partiel »
comme Subway : ses calories sont affichees, et l'app ne le proposera jamais
comme alternative.

Le script garde la moisson brute dans sources/brut/pret-nutrition.json pour
qu'on puisse relancer les controles sans retelecharger 200 pages. Passer
--rafraichir pour aller rechercher les pages.
"""
import io, json, os, re, sys, time, unicodedata, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
MOISSON = os.path.join(BRUT, 'pret-nutrition.json')

SITEMAP = 'https://www.pret.com/fr-FR/sitemap.xml'
UA = {'User-Agent': 'swap/1.0 (lecteur de tables nutritionnelles)'}
PAUSE = 0.4

TOL_POIDS = 0.12        # les deux colonnes de Pret sont au dixieme : on peut etre strict
TOL_POIDS_PETIT = 0.25  # sauf sur les tout petits produits, ou tout est arrondi
TOL_ENERGIE = 0.03      # rapport kJ / kcal
TOL_MACROS = 0.20       # recoupement 4-4-9
KJ_PAR_KCAL = 4.184
POIDS_MIN, POIDS_MAX = 20.0, 1500.0
PETIT = 40.0            # en dessous, les arrondis mangent les controles

# Les rayons de la carte de Pret, dans l'ordre ou on les essaie : les plus
# precis d'abord, pour qu'un « Pots Desserts & Entremets » ne soit pas lu
# comme un petit pot de lentilles.
RAYONS = [
    (r'desserts|entremets|cookies|patisseries|snacks sucres|fruits', 'dessert'),
    (r'petit-dejeuner|viennoiseries|pains brioches|^pains$', 'petit-dejeuner'),
    (r'baguettes|sandwich|wraps|pita|pinsa|toasties', 'sandwich'),
    (r'salades', 'salade'),
    (r'soupes|plats chauds|recettes chaudes|box a partager|petits pots', 'plat'),
    (r'snacks sales', 'accompagnement'),
    (r'boissons|cafes|thes|jus|smoothies|eau|softs|coffee', 'boisson'),
]


def sansaccent(s):
    s = unicodedata.normalize('NFD', s or '')
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', s.replace('​', '')).strip().lower()


def categorie(rayons):
    """Le rayon vient de la fiche, donc du classement de Pret lui-meme."""
    propres = [sansaccent(r) for r in rayons]
    for motif, cat in RAYONS:
        for r in propres:
            if re.search(motif, r):
                return cat
    return ''


def lis(url, essais=3):
    for i in range(essais):
        try:
            req = urllib.request.Request(url, headers=UA)
            return urllib.request.urlopen(req, timeout=40).read().decode('utf-8', 'replace')
        except Exception:
            if i == essais - 1:
                return None
            time.sleep(1.5)
    return None


def moissonne():
    xml = lis(SITEMAP)
    if not xml:
        print('sitemap illisible')
        return None
    urls = sorted(set(re.findall(
        r'https://www\.pretamanger\.fr/fr-FR/products/FR\d+/[^<\s]+', xml)))
    print('%d fiches produit dans le plan de site' % len(urls))

    produits = []
    for i, u in enumerate(urls, 1):
        page = lis(u)
        time.sleep(PAUSE)
        if not page:
            print('   ! page illisible :', u.rsplit('/', 1)[-1])
            continue
        m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S)
        if not m:
            continue
        try:
            d = json.loads(m.group(1))
        except ValueError:
            continue
        p = (d.get('props', {}).get('pageProps', {}) or {}).get('product') or {}
        table = p.get('nutritionalData') or []
        if isinstance(table, list) and table:
            table = table[0]
        if not table:
            continue
        produits.append(dict(
            code=u.split('/products/')[1].split('/')[0],
            nom=p.get('name') or p.get('title') or '',
            url=u, rayons=[c.get('slug') or c.get('name') or ''
                           for c in (p.get('categories') or []) if isinstance(c, dict)],
            table=table))
        if i % 25 == 0:
            print('   %d/%d' % (i, len(urls)))

    io.open(MOISSON, 'w', encoding='utf-8').write(json.dumps(
        dict(source='fiches produit pretamanger.fr, donnees __NEXT_DATA__',
             releve_le=time.strftime('%Y-%m-%d'), produits=produits),
        ensure_ascii=False, indent=1))
    print('%d fiches avec un tableau nutritionnel' % len(produits))
    return produits


def nombre(x):
    if x is None:
        return None
    s = re.sub(r'[^\d.]', '', str(x).strip().replace(',', '.'))
    try:
        return float(s)
    except ValueError:
        return None


def valeurs(table):
    """Deux dictionnaires : par portion et pour 100 g."""
    cles = {'Energy (KJ)': 'kj', 'Energy (KCal)': 'kcal', 'Fat': 'lip',
            'Carbohydrates': 'gluc', 'Protein': 'prot'}
    portion, cent = {}, {}
    for cle, court in cles.items():
        v = table.get(cle)
        if isinstance(v, dict):
            portion[court] = nombre(v.get('perServing'))
            cent[court] = nombre(v.get('per100g'))
    return portion, cent


def poids_implique(portion, cent):
    """Le poids du produit, lu depuis chaque macro. Controle, jamais publie."""
    poids = {}
    for champ in ('kcal', 'prot', 'gluc', 'lip'):
        c, p = cent.get(champ), portion.get(champ)
        if not c or c <= 0 or p is None:
            continue
        if champ != 'kcal' and c < 2:
            continue      # arrondi trop grossier pour servir de controle
        poids[champ] = p / c * 100.0
    return poids


def controle(portion, cent):
    """(poids, alerte, motif de rejet). Le poids sert de controle, pas de donnee."""
    kcal = portion.get('kcal')
    if kcal is None or kcal <= 0:
        return None, None, 'portion sans calories'
    gluc, lip, prot = portion.get('gluc'), portion.get('lip'), portion.get('prot')
    if gluc is None or lip is None:
        return None, None, 'ni glucides ni lipides par portion'
    petit = kcal < PETIT
    alerte = None

    # 1. les deux colonnes doivent tomber d'accord sur le poids du produit
    poids = poids_implique(portion, cent)
    if 'kcal' not in poids:
        return None, None, 'pas de calories pour 100 g : les deux colonnes ne se controlent pas'
    ref = poids['kcal']
    tol = TOL_POIDS_PETIT if petit else TOL_POIDS
    for champ, v in poids.items():
        if champ != 'kcal' and abs(v - ref) / ref > tol:
            return None, None, ('les deux colonnes se contredisent : le poids sort a %.0f g '
                                'par les calories et a %.0f g par les %s' % (ref, v, champ))
    if not (POIDS_MIN <= ref <= POIDS_MAX):
        return None, None, 'poids calcule invraisemblable : %.0f g' % ref
    if petit:
        return ref, 'moins de 40 kcal : seul l accord des deux colonnes est exploitable', None

    # 2. energie contre macros
    att = 4 * (prot or 0) + 4 * gluc + 9 * lip
    if prot is not None and att > 0:
        m = abs(att - kcal) / kcal
        if m > TOL_MACROS:
            return None, None, 'energie et macros a %.0f %% d ecart (4-4-9)' % (m * 100)

    # 3. kJ contre kcal, et quand les deux se contredisent, les macros tranchent
    if portion.get('kj'):
        attendu = kcal * KJ_PAR_KCAL
        e = abs(attendu - portion['kj']) / attendu
        if e > TOL_ENERGIE:
            par_kj = portion['kj'] / KJ_PAR_KCAL
            if prot is None or att <= 0:
                return None, None, ('leurs kJ et leurs kcal se contredisent de %.0f %% '
                                    'et rien ne permet de trancher' % (e * 100))
            if abs(par_kj - att) < abs(kcal - att):
                return None, None, (
                    'leurs kJ et leurs kcal se contredisent, et ce sont les kcal que les '
                    'macros desavouent : %d kcal annonces, %.0f d apres les macros, '
                    '%.0f d apres les kJ' % (kcal, att, par_kj))
            alerte = ('leur colonne kJ est a %.0f %% des kcal publies ; les macros '
                      'confirment les kcal' % (e * 100))
    return ref, alerte, None


def main():
    if '--rafraichir' in sys.argv or not os.path.exists(MOISSON):
        if moissonne() is None:
            return 1
    brut = json.load(io.open(MOISSON, encoding='utf-8'))

    retenus, ecartes, alertes = [], [], []
    vus = set()
    for p in brut['produits']:
        nom = re.sub(r'\s+', ' ', (p['nom'] or '')).strip()
        if not nom:
            nom = p['url'].rsplit('/', 1)[-1].replace('-', ' ').strip()
        portion, cent = valeurs(p['table'])
        poids, alerte, motif = controle(portion, cent)
        if motif:
            ecartes.append((nom, motif))
            continue
        if nom.lower() in vus:
            continue
        vus.add(nom.lower())
        if alerte:
            alertes.append((nom, alerte))
        retenus.append(dict(
            nom=nom, cat=categorie(p['rayons']),
            kcal=round(portion['kcal']),
            prot=None if portion.get('prot') is None else round(portion['prot'], 1),
            gluc=round(portion['gluc'], 1), lip=round(portion['lip'], 1),
            poids=round(poids)))

    io.open(os.path.join(DEST, 'pret.json'), 'w', encoding='utf-8').write(
        json.dumps(retenus, ensure_ascii=False, indent=1))

    sans_prot = [p for p in retenus if p['prot'] is None]
    sans_cat = [p for p in retenus if not p['cat']]
    print('Pret A Manger : %d produits retenus, %d ecartes' % (len(retenus), len(ecartes)))
    print('   %d sans proteines publiees (niveau partiel), %d sans rayon'
          % (len(sans_prot), len(sans_cat)))
    for p in sorted(retenus, key=lambda p: -(p['prot'] or 0) / max(p['kcal'], 1))[:25]:
        print('   %-14s %-40s %4d g %5d kcal %5s g prot'
              % (p['cat'], p['nom'][:40], p['poids'], p['kcal'], p['prot']))
    for n, a in alertes:
        print('   ~ %-40s %s' % (n[:40], a))
    for n, p in [(p['nom'], p) for p in sans_cat]:
        print('   ? sans rayon : %s' % n[:60])
    print('--- ecartes : %d' % len(ecartes))
    for n, m in ecartes:
        print('   ! %-38s %s' % (n[:38], m))
    return 0


if __name__ == '__main__':
    sys.exit(main())
