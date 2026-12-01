# -*- coding: utf-8 -*-
"""KFC France - la table nutritionnelle de leur carte.

Leur site sert sa table complete d'un coup, et c'est la source la mieux
fournie de la base : pour chaque produit, chaque valeur est donnee deux fois,
pour 100 g et pour la portion. Energie en kJ et en kcal, proteines, lipides,
dont AGS, glucides, dont sucres, sel, fibres.

Quatre controles, et il faut les quatre :

1. Le poids. La portion divisee par la valeur pour 100 g donne le poids du
   produit, et les calories, les proteines, les glucides et les lipides
   doivent tous les quatre tomber sur le meme. C'est serre, 8 %, parce que
   leurs chiffres sont au dixieme.
2. Le rapport kJ / kcal a 4,184, sur les deux colonnes.
3. Les macros contre l'energie, en 4-4-9.
4. Un poids de portion qui tienne debout : entre 15 g et 2 kg.

Le poids n'est pas un chiffre que KFC imprime, c'est le leur divise par le
leur. On le publie parce qu'il est surdetermine : quatre quotients
independants doivent tomber dessus avant qu'une ligne passe.
"""
import io, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
MOISSON = os.path.join(BRUT, 'kfc-nutrition.json')

TABLE = 'https://api.kfc.fr/menu/allergen-nutrition'
UA = {'User-Agent': 'swap/1.0 (lecteur de tables nutritionnelles)', 'Accept': 'application/json'}

TOL_POIDS = 0.08
TOL_ENERGIE = 0.03
TOL_MACROS = 0.20
KJ_PAR_KCAL = 4.184
POIDS_MIN, POIDS_MAX = 15.0, 2000.0

# Les quatorze allergenes a declaration obligatoire, tels que l'Union
# europeenne les nomme. On ne traduit pas, on ne regroupe pas : le libelle de
# l'enseigne doit tomber sur l'un d'eux, sinon il est signale et pas publie.
ALLERGENES = {
    'cereales contenant du gluten': 'gluten',
    'crustaces': 'crustaces',
    'oeuf': 'oeuf',
    'poisson': 'poisson',
    'arachide': 'arachide',
    'soja': 'soja',
    'lait': 'lait',
    'fruits a coques': 'fruits-a-coque',
    'fruits a coque': 'fruits-a-coque',
    'celeri': 'celeri',
    'moutarde': 'moutarde',
    'graine de sesame': 'sesame',
    'graines de sesame': 'sesame',
    'dioxyde de sulfure (so2) et sulfites': 'sulfites',
    'lupin': 'lupin',
    'mollusque': 'mollusques',
    'mollusques': 'mollusques',
}

CHAMPS = {'kcal': 'kcal', 'kJ': 'kj', 'Protéines': 'prot', 'Lipids': 'lip',
          'Glucides': 'gluc', 'Dont AGS': 'sat', 'Dont Sucres': 'sucres',
          'Sel': 'sel', 'Fibres': 'fibres'}


def moissonne():
    req = urllib.request.Request(TABLE, headers=UA)
    d = urllib.request.urlopen(req, timeout=120).read()
    with open(MOISSON, 'wb') as f:
        f.write(d)
    print('table KFC enregistree (%d octets)' % len(d))
    return json.loads(d.decode('utf-8'))


def nombre(x):
    if x is None:
        return None
    s = re.sub(r'[^\d.]', '', str(x).strip().replace(',', '.'))
    if not s or s.count('.') > 1:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def sans_accent(s):
    import unicodedata
    # La ligature oe ne se decompose pas en NFD : « OEuf » resterait inconnu,
    # et un allergene manquant est la pire erreur que cette app puisse faire.
    s = (s or '').replace(u'œ', 'oe').replace(u'Œ', 'OE')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', s).strip().lower()


INCONNUS = set()


def allergenes(p):
    """Les allergenes que KFC declare, traduits en cles stables."""
    sortie = []
    for a in (p.get('allergen') or []):
        libelle = a.get('name') if isinstance(a, dict) else a
        cle = ALLERGENES.get(sans_accent(libelle))
        if cle is None:
            INCONNUS.add(sans_accent(libelle))
            continue
        if cle not in sortie:
            sortie.append(cle)
    return sorted(sortie)


def colonnes(p):
    """Les deux colonnes du produit : pour 100 g, et pour la portion."""
    cent, portion = {}, {}
    for ligne in (p.get('nutrition') or []):
        champ = CHAMPS.get(ligne.get('name'))
        if not champ:
            continue
        for v in (ligne.get('value') or []):
            cible = cent if v.get('name') == '100g' else portion
            cible[champ] = nombre(v.get('value'))
    return cent, portion


def energie_tient(v, ou):
    if not v.get('kj') or not v.get('kcal'):
        return None
    attendu = v['kcal'] * KJ_PAR_KCAL
    e = abs(v['kj'] - attendu) / attendu
    if e > TOL_ENERGIE:
        return 'colonne %s : kJ/kcal a %.0f %% de 4,184' % (ou, e * 100)
    return None


def controle(cent, portion):
    """(poids, motif). Le poids sort des quatre quotients, et eux seuls."""
    for champ in ('kcal', 'prot', 'gluc', 'lip'):
        if portion.get(champ) is None or cent.get(champ) is None:
            return None, 'colonne incomplete : pas de %s' % champ
    if not portion['kcal'] or not cent['kcal']:
        return None, 'produit sans calories'

    for ou, v in (('100 g', cent), ('portion', portion)):
        souci = energie_tient(v, ou)
        if souci:
            return None, souci

    att = 4 * portion['prot'] + 4 * portion['gluc'] + 9 * portion['lip']
    if att > 0:
        m = abs(att - portion['kcal']) / portion['kcal']
        if m > TOL_MACROS:
            return None, 'energie et macros a %.0f %% d ecart (4-4-9)' % (m * 100)

    poids = {}
    for champ in ('kcal', 'prot', 'gluc', 'lip'):
        c = cent[champ]
        if not c or c <= 0:
            continue
        if champ != 'kcal' and c < 2:
            continue     # arrondi trop grossier pour servir de controle
        poids[champ] = portion[champ] / c * 100.0
    if 'kcal' not in poids:
        return None, 'pas de calories pour 100 g : les colonnes ne se controlent pas'
    ref = poids['kcal']
    for champ, v in poids.items():
        if champ == 'kcal':
            continue
        if abs(v - ref) / ref > TOL_POIDS:
            return None, ('les deux colonnes se contredisent : %.0f g par les calories, '
                          '%.0f g par les %s' % (ref, v, champ))
    if not (POIDS_MIN <= ref <= POIDS_MAX):
        return None, 'poids calcule invraisemblable : %.0f g' % ref
    return ref, None


# Beaucoup de produits KFC disent leur quantite dans leur nom : « 5 Tenders »,
# « Bucket 20 Tenders », « Country wings x14 », « 3 Pieces de poulet ». Quand
# deux tailles d'une meme chose existent, la grande doit peser plus que la
# petite. KFC recopie parfois la ligne du produit a l'unite dans celle du
# bucket, et on se retrouve avec 20 Tenders qui pesent autant que 5.
COMPTE = [re.compile(r'\bx\s*(\d{1,2})\b', re.I),
          re.compile(r'\b(\d{1,2})\s*(?:pi[eè]ces?|tenders?|wings?|hot[- ]wings?|cw|hw)\b', re.I),
          re.compile(r'^\s*(\d{1,2})\s')]


def quantite(nom):
    for r in COMPTE:
        m = r.search(nom)
        if m:
            n = int(m.group(1))
            if 1 <= n <= 30:
                return n, (nom[:m.start(1)] + nom[m.end(1):])
    return None, nom


def famille(reste):
    r = reste.lower().replace('bucket', '').replace('menu', '')
    r = re.sub(r'[^a-z]+', '', r)
    return r


def accord_des_quantites(retenus):
    """Ecarte les familles ou un grand format ne pese pas plus qu'un petit."""
    groupes = {}
    for r in retenus:
        n, reste = quantite(r['nom'])
        r['_n'] = n
        if n:
            groupes.setdefault(famille(reste), []).append(r)
    bons, jetes = list(retenus), []
    for fam, lignes in groupes.items():
        par_compte = {}
        for l in lignes:
            par_compte.setdefault(l['_n'], []).append(l)
        if len(par_compte) < 2:
            continue
        # On garde le plus petit format, puis chaque format plus grand
        # seulement s'il pese vraiment plus. Le petit produit est juste : c'est
        # la ligne du bucket que KFC a recopiee, donc c'est elle qui saute.
        ordre = sorted(par_compte)
        garde = max(x['poids'] for x in par_compte[ordre[0]])
        precedent = ordre[0]
        for n in ordre[1:]:
            p = max(x['poids'] for x in par_compte[n])
            if p <= garde:
                motif = ('%d pour %d g alors que %d en pese deja %d : la ligne du grand '
                         'format reprend celle du petit' % (n, p, precedent, garde))
                for l in par_compte[n]:
                    if l in bons:
                        bons.remove(l)
                    jetes.append((l['nom'], motif))
            else:
                garde, precedent = p, n
    for r in retenus:
        r.pop('_n', None)
    return bons, jetes


def nom_propre(n):
    n = re.sub(r'\s+', ' ', (n or '')).strip()
    # Leur table melange « LEGENDS CHEVRE » et « Crispy Burger Chicken Spicy ».
    lettres = [c for c in n if c.isalpha()]
    if lettres and all(c.isupper() for c in lettres):
        n = n.title()
    return n


def main():
    if '--rafraichir' in sys.argv or not os.path.exists(MOISSON):
        brut = moissonne()
    else:
        brut = json.load(io.open(MOISSON, encoding='utf-8'))

    retenus, ecartes, sans = [], [], 0
    vus = set()
    for p in brut:
        if not p.get('nutrition'):
            sans += 1
            continue
        nom = nom_propre(p.get('name'))
        if not nom:
            continue
        cent, portion = colonnes(p)
        poids, motif = controle(cent, portion)
        if motif:
            ecartes.append((nom, motif))
            continue
        if nom.lower() in vus:
            continue
        vus.add(nom.lower())
        retenus.append(dict(nom=nom, k100=cent['kcal'], kcal=round(portion['kcal'], 1),
                            prot=round(portion['prot'], 1), gluc=round(portion['gluc'], 1),
                            lip=round(portion['lip'], 1), poids=round(poids),
                            allergenes=allergenes(p),
                            nutriscore=p.get('nutritionGrade')
                            if p.get('nutritionGrade') in list('ABCDE') else None))

    retenus, jetes = accord_des_quantites(retenus)
    ecartes.extend(jetes)

    io.open(os.path.join(DEST, 'kfc.json'), 'w', encoding='utf-8').write(
        json.dumps(retenus, ensure_ascii=False, indent=1))

    avec = len([r for r in retenus if r['allergenes']])
    print('KFC : %d produits retenus, %d ecartes, %d sans table nutritionnelle'
          % (len(retenus), len(ecartes), sans))
    print('   %d produits avec leurs allergenes declares' % avec)
    if INCONNUS:
        print('   ! libelles d allergene non reconnus, non publies : %s'
              % ', '.join(sorted(INCONNUS)))
    for r in sorted(retenus, key=lambda r: -r['prot'] / max(r['kcal'], 1))[:20]:
        print('   %-44s %4d g %6.0f kcal %5.1f g prot'
              % (r['nom'][:44], r['poids'], r['kcal'], r['prot']))
    print('--- ecartes : %d' % len(ecartes))
    for n, m in ecartes[:40]:
        print('   ! %-40s %s' % (n[:40], m))
    return 0


if __name__ == '__main__':
    sys.exit(main())
