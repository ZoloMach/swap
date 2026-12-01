# -*- coding: utf-8 -*-
"""class'croute - la carte du site, rayon par rayon.

Chaque page de leur carte porte dans son code la fiche complete de ses
produits : le nom, la composition, le poids net declare (« netWeightTag », en
kilos) et le tableau nutritionnel par produit. Les valeurs sont par produit,
pas pour 100 g, et chaque ligne du tableau porte un drapeau « displayWeb » qui
dit si class'croute l'affiche ou non. On ne lit que ce qu'ils affichent.

Deux controles independants :

1. Le rapport kJ / kcal a 4,184. Quand ils cachent leur colonne kJ, ce
   controle disparait, et le 4-4-9 se resserre a 12 % pour le remplacer.
2. Les macros contre l'energie, en 4-4-9, a 20 % quand les kJ sont la.

Plus deux gardes de vraisemblance, parce qu'ici le poids est declare et non
calcule : il doit etre entre 20 g et 2 kg, et la densite energetique qui en
decoule entre 20 et 900 kcal pour 100 g. Un chiffre qui sort de ces bornes
n'est pas un repas.

Le rayon vient de leur propre carte (« Sandwichs », « Salades & bowls »,
« Plats chauds »...), pas du nom du produit.
"""
import io, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
MOISSON = os.path.join(BRUT, 'classcroute-carte.json')

PLAN = 'https://www.classcroute.com/sitemap.xml'
# Leur serveur sert une page vide a tout agent qui porte un commentaire
# entre parentheses. On se nomme donc court, et toujours honnetement.
UA = {'User-Agent': 'swap/1.0'}
PAUSE = 0.3

KJ_PAR_KCAL = 4.184
TOL_ENERGIE = 0.03
TOL_MACROS = 0.20
TOL_MACROS_DUR = 0.12     # sans leur colonne kJ, le 4-4-9 est seul
POIDS_MIN, POIDS_MAX = 20.0, 2000.0
DENSITE_MIN, DENSITE_MAX = 20.0, 900.0

CHAMPS = {'energie_kj': 'kj', 'energie_kcal': 'kcal', 'matieres grasses': 'lip',
          'dont acides gras satures': 'sat', 'glucides': 'gluc',
          'dont sucres': 'sucres', 'fibres': 'fibres', 'proteines': 'prot',
          'sel': 'sel'}

RAYONS = [
    (r'sandwich|wrap|pain de mie', 'sandwich'),
    (r'salade|bowl', 'salade'),
    (r'plats? chauds|bocaux|box a partager|box pasta|menus|formules'
     r'|coffrets? repas|p.tes|pates|soupes|tartes? sal', 'plat'),
    (r'sushi|asie', 'plat'),
    (r'dessert|gourmandise|sucr', 'dessert'),
    (r'boisson', 'boisson'),
    (r'snacking|petits extras|extra|cocktail|buffet|impulsion|les plus',
     'accompagnement'),
    (r'petit.dejeuner|croissanterie', 'petit-dejeuner'),
]


def sans_accent(s):
    for a, b in ((u'\xe9', 'e'), (u'\xe8', 'e'), (u'\xea', 'e'), (u'\xe0', 'a'),
                 (u'\xee', 'i'), (u'\xef', 'i'), (u'\xf4', 'o'), (u'\xfb', 'u'),
                 (u'\xe7', 'c'), (u'œ', 'oe'), (u'\xe2', 'a')):
        s = s.replace(a, b)
    return s


def rayon(nom):
    t = sans_accent((nom or '').lower())
    for motif, cat in RAYONS:
        if re.search(motif, t):
            return cat
    return None


def lis(url, essais=3):
    for i in range(essais):
        try:
            req = urllib.request.Request(url, headers=UA)
            return urllib.request.urlopen(req, timeout=45).read().decode('utf-8', 'replace')
        except Exception:
            if i == essais - 1:
                return None
            time.sleep(2)
    return None


def pages_carte():
    xml = lis(PLAN)
    if not xml:
        return []
    urls = re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', xml)
    return [u for u in urls if re.search(r'/carte/[a-z-]+/[a-z-]+$', u)]


def produits_de_la_page(html):
    """Les fiches produit que la page porte dans son code."""
    s = html.replace('&q;', '"').replace('&s;', "'").replace('&a;', '&')
    dec = json.JSONDecoder()
    sortie = []
    for m in re.finditer(r'"products-\d+"\s*:\s*', s):
        try:
            bloc, _ = dec.raw_decode(s, m.end())
        except ValueError:
            continue
        if isinstance(bloc, list):
            sortie.extend(bloc)
    return sortie


def moissonne():
    pages = pages_carte()
    print('%d pages de carte dans le plan de site' % len(pages))
    fiches = {}
    for u in pages:
        html = lis(u)
        time.sleep(PAUSE)
        if not html:
            print('   ! illisible : %s' % u)
            continue
        n = 0
        for e in produits_de_la_page(html):
            p = e.get('product') if isinstance(e, dict) else None
            if not isinstance(p, dict):
                continue
            code = str(p.get('code') or p.get('id') or '')
            if not code or code in fiches:
                continue
            fiches[code] = p
            n += 1
        print('   %-62s %3d nouvelles' % (u.split('.com')[-1], n))
    io.open(MOISSON, 'w', encoding='utf-8').write(json.dumps(
        dict(source='carte classcroute.com, fiches produit de leurs pages de rayon',
             releve_le=time.strftime('%Y-%m-%d'), produits=list(fiches.values())),
        ensure_ascii=False, indent=1))
    print('%d fiches enregistrees' % len(fiches))
    return list(fiches.values())


def tableau(p):
    """(valeurs, desavouee). On ne lit que ce que class'croute assume.

    Leur fiche marque elle-meme ses lignes douteuses d'un « disabled ». On les
    croit : 413 produits sur 857 portent ce drapeau, et un tiers d'entre eux
    echoue en plus a nos propres controles - un coffret a 8 080 kcal, des
    petits sables qui annoncent 152 kJ et 636 kcal. Le drapeau veut donc bien
    dire ce qu'il dit, et les 279 autres lignes qui passeraient nos controles
    restent dehors avec : on ne publie pas ce que la source desavoue.
    """
    v = {}
    desavouee = False
    for ligne in (p.get('nutritionalValues') or []):
        if (ligne.get('unit') or '').strip().lower() == 'kcal' and ligne.get('disabled'):
            desavouee = True
        if ligne.get('disabled') or not ligne.get('displayWeb'):
            continue
        nom = sans_accent((ligne.get('name') or '').strip().lower())
        unite = (ligne.get('unit') or '').strip().lower()
        cle = CHAMPS.get('energie_%s' % unite if nom.startswith('energie') else nom)
        if not cle:
            continue
        try:
            v[cle] = float(ligne.get('value'))
        except (TypeError, ValueError):
            continue
    return v, desavouee


def controle(v, poids, desavouee=False):
    if desavouee:
        return "class'croute desavoue sa propre ligne (disabled)"
    for champ in ('kcal', 'prot', 'gluc', 'lip'):
        if v.get(champ) is None:
            return 'tableau incomplet : pas de %s' % champ
    kcal = v['kcal']
    if kcal <= 0:
        return 'produit sans calories'

    dur = True
    if v.get('kj'):
        attendu = kcal * KJ_PAR_KCAL
        e = abs(v['kj'] - attendu) / attendu
        if e > TOL_ENERGIE:
            return ('leurs kJ et leurs kcal se contredisent : %.0f kJ annonces, '
                    '%.0f d apres les kcal' % (v['kj'], attendu))
        dur = False

    att = 4 * v['prot'] + 4 * v['gluc'] + 9 * v['lip']
    if att > 0:
        m = abs(att - kcal) / kcal
        tol = TOL_MACROS_DUR if dur else TOL_MACROS
        if m > tol:
            return ('energie et macros a %.0f %% d ecart (4-4-9%s)'
                    % (m * 100, ', sans colonne kJ pour recouper' if dur else ''))

    if poids is None:
        return 'poids net non declare'
    if not (POIDS_MIN <= poids <= POIDS_MAX):
        return 'poids net declare invraisemblable : %.0f g' % poids
    d = kcal / poids * 100.0
    if not (DENSITE_MIN <= d <= DENSITE_MAX):
        return ('%.0f kcal pour %.0f g, soit %.0f kcal/100 g : ce n est pas un repas'
                % (kcal, poids, d))
    return None


def main():
    if '--rafraichir' in sys.argv or not os.path.exists(MOISSON):
        if moissonne() is None:
            return 1
    brut = json.load(io.open(MOISSON, encoding='utf-8'))['produits']

    retenus, ecartes = [], []
    vus = set()
    for p in brut:
        nom = re.sub(r'\s+', ' ', (p.get('name') or '')).strip()
        if not nom or nom.lower() in vus:
            continue
        r = (p.get('range') or {})
        cat = rayon(r.get('name')) or rayon(((r.get('type') or {}).get('name')))
        v, desavouee = tableau(p)
        poids = p.get('netWeightTag')
        poids = round(float(poids) * 1000.0, 1) if poids else None
        motif = controle(v, poids, desavouee)
        if motif:
            ecartes.append((nom, motif))
            continue
        vus.add(nom.lower())
        retenus.append(dict(nom=nom, cat=cat, kcal=round(v['kcal']),
                            prot=round(v['prot'], 1), gluc=round(v['gluc'], 1),
                            lip=round(v['lip'], 1), poids=round(poids)))

    io.open(os.path.join(DEST, 'classcroute.json'), 'w', encoding='utf-8').write(
        json.dumps(retenus, ensure_ascii=False, indent=1))

    print("class'croute : %d produits retenus, %d ecartes" % (len(retenus), len(ecartes)))
    sans = [r['nom'] for r in retenus if not r['cat']]
    if sans:
        print('   sans rayon : %s' % ', '.join(sans[:10]))
    for r in sorted(retenus, key=lambda r: -r['prot'] / max(r['kcal'], 1))[:15]:
        print('   %-44s %4d g %5d kcal %5.1f g prot  %s'
              % (r['nom'][:44], r['poids'], r['kcal'], r['prot'], r['cat']))
    print('--- ecartes : %d' % len(ecartes))
    for n, m in ecartes[:40]:
        print('   ! %-40s %s' % (n[:40], m))
    return 0


if __name__ == '__main__':
    sys.exit(main())
