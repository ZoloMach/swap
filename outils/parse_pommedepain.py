# -*- coding: utf-8 -*-
"""Pomme de Pain - les fiches produit de pommedepain.fr.

Leur fiche porte un tableau a deux colonnes, pour 100 g et par produit, avec
l'energie, les lipides et leurs AGS, les glucides et leurs sucres, les fibres,
les proteines et le sel. Pas de kJ : le rapport kJ / kcal, qui sert ailleurs
de deuxieme temoin, n'existe pas ici.

Ce qui le remplace, c'est l'accord des deux colonnes. Comme chez Quick, on lit
chaque chiffre comme l'intervalle que son arrondi autorise - « 20 g » veut
dire 19,5 a 20,5 - et chaque macro donne alors une fourchette de poids. Les
quatre fourchettes doivent avoir une intersection non vide, et c'est son
milieu qu'on publie. Chez Pomme de Pain elles tombent souvent au gramme :
le beignet au citron fait 130 g par ses calories, 130 par ses lipides, 130 par
ses glucides et 130 par ses proteines.

Deux controles, et il faut les deux :

1. L'accord des quatre fourchettes de poids, et un poids entre 20 g et 1,5 kg.
2. Les macros contre l'energie, en 4-4-9, a 20 % - et seulement au-dessus de
   40 kcal, en dessous les arrondis avalent l'arithmetique.
"""
import io, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
MOISSON = os.path.join(BRUT, 'pommedepain-fiches.json')

PLAN = 'https://www.pommedepain.fr/pdp-product-sitemap1.xml'
UA = {'User-Agent': 'swap/1.0'}
PAUSE = 0.25

TOL_MACROS = 0.20
PETIT = 40.0
POIDS_MIN, POIDS_MAX = 20.0, 1500.0
LARGEUR_MAX = 0.15
MOT = 'colonnes'

# Les intitules de leur tableau, et ce qu'on en garde. Une cellule peut porter
# deux valeurs sur deux lignes (« Matieres grasses / dont AGS »).
LIGNES = [
    (r'valeur energetique|energie', ['kcal']),
    (r'matieres grasses', ['lip', 'sat']),
    (r'glucides', ['gluc', 'sucres']),
    (r'fibres', ['fibres']),
    (r'proteines', ['prot']),
    (r'^sel', ['sel']),
]


def sans_accent(s):
    for a, b in ((u'\xe9', 'e'), (u'\xe8', 'e'), (u'\xea', 'e'), (u'\xe0', 'a'),
                 (u'\xee', 'i'), (u'\xef', 'i'), (u'\xf4', 'o'), (u'\xfb', 'u'),
                 (u'\xe7', 'c'), (u'œ', 'oe'), (u'\xe2', 'a')):
        s = s.replace(a, b)
    return s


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


def texte(html):
    s = re.sub(r'<br\s*/?>', '\n', html)
    s = re.sub(r'<[^>]+>', '', s)
    for a, b in (('&nbsp;', ' '), ('&amp;', '&'), ('&#039;', "'"), ('&rsquo;', "'"),
                 ('&eacute;', u'\xe9'), ('&egrave;', u'\xe8'), ('&quot;', '"')):
        s = s.replace(a, b)
    return s.strip()


def nombre(s):
    """(valeur, demi-pas d'arrondi), ou None."""
    s = (s or '').strip().replace(u'\xa0', ' ')
    m = re.match(r'^(\d+(?:[.,]\d+)?)\s*(?:g|mg|kcal|kj)?$', s, re.I)
    if not m:
        return None
    t = m.group(1).replace(',', '.')
    dec = len(t.split('.')[1]) if '.' in t else 0
    return (float(t), 0.5 * (10.0 ** -dec))


def borne(c):
    if c is None:
        return None
    v, d = c
    return (v - d, v + d)


def tableau(html):
    """(pour 100 g, par produit), chacun champ -> (valeur, arrondi)."""
    f = re.search(r'nutrition-table.*?</table>', html, re.S)
    if not f:
        return None, None
    bloc = f.group(0)
    cent, produit = {}, {}
    for tr in re.findall(r'<tr>(.*?)</tr>', bloc, re.S):
        cases = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)
        if len(cases) < 3:
            continue
        intitule = sans_accent(texte(cases[0]).lower())
        champs = None
        for motif, c in LIGNES:
            if re.search(motif, intitule):
                champs = c
                break
        if not champs:
            continue
        for cible, case in ((cent, cases[1]), (produit, cases[2])):
            vals = [v for v in (nombre(x) for x in texte(case).split('\n')) if v]
            for champ, v in zip(champs, vals):
                cible[champ] = v
    return cent, produit


def poids_possible(produit, cent, champ):
    p, c = produit.get(champ), cent.get(champ)
    if p is None or c is None:
        return None
    pa, pb = borne(p)
    ca, cb = borne(c)
    if ca <= 0 or pb <= 0:
        return None
    return (max(pa, 0.0) / cb * 100.0, pb / ca * 100.0)


def controle(cent, produit):
    """(poids ou None, motif ou None)."""
    for champ in ('kcal', 'prot', 'gluc', 'lip'):
        if produit.get(champ) is None or cent.get(champ) is None:
            return None, 'tableau incomplet : pas de %s' % champ
    kcal = produit['kcal'][0]
    if kcal <= 0 or cent['kcal'][0] <= 0:
        return None, 'produit sans calories'

    if kcal >= PETIT:
        att = sum(k * produit[c][0] for k, c in ((4, 'prot'), (4, 'gluc'), (9, 'lip')))
        if att > 0:
            m = abs(att - kcal) / kcal
            if m > TOL_MACROS:
                return None, 'energie et macros a %.0f %% d ecart (4-4-9)' % (m * 100)

    fourchettes = {}
    for champ in ('kcal', 'prot', 'gluc', 'lip'):
        f = poids_possible(produit, cent, champ)
        if f:
            fourchettes[champ] = f
    if 'kcal' not in fourchettes:
        return None, 'pas de calories pour 100 g : les colonnes ne se controlent pas'
    bas = max(f[0] for f in fourchettes.values())
    haut = min(f[1] for f in fourchettes.values())
    if bas > haut:
        # Le coupable, c'est la macro la plus loin de la fourchette des
        # calories : celle dont l'intervalle s'en ecarte le plus.
        ref = fourchettes['kcal']

        def ecart(f):
            return max(ref[0] - f[1], f[0] - ref[1], 0.0)

        coupable = max(((k, v) for k, v in fourchettes.items() if k != 'kcal'),
                       key=lambda kv: ecart(kv[1]), default=None)
        if coupable is None:
            return None, 'les deux %s se contredisent sans qu on sache ou' % MOT
        return None, ('les deux %s se contredisent : %.0f a %.0f g par les '
                      'calories, %.0f a %.0f g par les %s'
                      % (MOT, ref[0], ref[1], coupable[1][0], coupable[1][1],
                         coupable[0]))
    milieu = (bas + haut) / 2.0
    if not (POIDS_MIN <= milieu <= POIDS_MAX):
        return None, 'poids calcule invraisemblable : %.0f g' % milieu
    if (haut - bas) / milieu > LARGEUR_MAX:
        return None, None
    return milieu, None


def moissonne():
    xml = lis(PLAN)
    if not xml:
        print('plan de site illisible')
        return None
    urls = sorted(set(u for u in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', xml)
                      if re.search(r'/produit/[^/]+/?$', u)))
    print('%d fiches dans le plan de site' % len(urls))
    fiches = []
    for u in urls:
        html = lis(u)
        time.sleep(PAUSE)
        if not html:
            continue
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
        nom = texte(h1.group(1)) if h1 else ''
        cent, produit = tableau(html)
        fiches.append(dict(url=u, nom=nom, cent=cent, produit=produit))
        if len(fiches) % 25 == 0:
            print('   %d fiches lues' % len(fiches))
    io.open(MOISSON, 'w', encoding='utf-8').write(json.dumps(
        dict(source='fiches produit pommedepain.fr', releve_le=time.strftime('%Y-%m-%d'),
             produits=fiches), ensure_ascii=False, indent=1))
    print('%d fiches enregistrees' % len(fiches))
    return fiches


def main():
    if '--rafraichir' in sys.argv or not os.path.exists(MOISSON):
        if moissonne() is None:
            return 1
    brut = json.load(io.open(MOISSON, encoding='utf-8'))['produits']

    retenus, ecartes, sans_table = [], [], 0
    vus = set()
    sans_poids = 0
    for f in brut:
        nom = re.sub(r'\s+', ' ', f.get('nom') or '').strip()
        cent = dict((k, tuple(v)) for k, v in (f.get('cent') or {}).items())
        produit = dict((k, tuple(v)) for k, v in (f.get('produit') or {}).items())
        if not nom:
            continue
        if not cent or not produit:
            sans_table += 1
            continue
        poids, motif = controle(cent, produit)
        if motif:
            ecartes.append((nom, motif))
            continue
        if nom.lower() in vus:
            continue
        vus.add(nom.lower())
        if poids is None:
            sans_poids += 1
        retenus.append(dict(nom=nom, kcal=round(produit['kcal'][0]),
                            prot=round(produit['prot'][0], 1),
                            gluc=round(produit['gluc'][0], 1),
                            lip=round(produit['lip'][0], 1),
                            poids=round(poids) if poids else None))

    io.open(os.path.join(DEST, 'pommedepain.json'), 'w', encoding='utf-8').write(
        json.dumps(retenus, ensure_ascii=False, indent=1))

    print('Pomme de Pain : %d produits retenus (%d sans poids publiable), '
          '%d ecartes, %d sans tableau'
          % (len(retenus), sans_poids, len(ecartes), sans_table))
    for r in sorted(retenus, key=lambda r: -r['prot'] / max(r['kcal'], 1))[:15]:
        print('   %-44s %6s %5d kcal %5.1f g prot'
              % (r['nom'][:44], ('%d g' % r['poids']) if r['poids'] else '-',
                 r['kcal'], r['prot']))
    print('--- ecartes : %d' % len(ecartes))
    for n, m in ecartes[:30]:
        print('   ! %-40s %s' % (n[:40], m))
    return 0


if __name__ == '__main__':
    sys.exit(main())
