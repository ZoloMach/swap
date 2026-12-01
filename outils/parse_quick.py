# -*- coding: utf-8 -*-
"""Quick France - la declaration nutritionnelle officielle (PDF du site).

Un tableau a deux blocs, par portion a gauche et pour 100 g a droite, les deux
avec les memes neuf colonnes : energie en kJ, energie en kcal, lipides, dont
AGS, glucides, dont sucres, proteines, sel, fibres.

Quick n'imprime pas le poids des produits. Comme chez KFC, il sort des deux
blocs : la portion divisee par la valeur pour 100 g. Mais la, les macros pour
100 g sont imprimees en nombres entiers, et un « 3 » peut valoir 2,5 comme
3,5. Un controle a tolerance fixe rejetterait alors des lignes justes : les
Grande Frites donnent 151 g par les calories et 167 g par les proteines, et
l'ecart n'est que l'arrondi de leur tableau.

On ne devine pas, et on ne desserre pas la tolerance au hasard : on lit chaque
chiffre comme l'intervalle que son arrondi autorise. « 404 » veut dire
403,5 a 404,5 ; « 4,7 » veut dire 4,65 a 4,75. Chaque macro donne alors non
pas un poids mais une fourchette de poids, et le controle devient exact :

  les quatre fourchettes doivent avoir une intersection non vide.

Si elles n'en ont pas, les deux blocs se contredisent vraiment, au-dela de ce
que leurs arrondis peuvent expliquer, et la ligne saute. Si elles en ont une,
cette intersection est plus serree que chaque fourchette prise a part, et
c'est son milieu qu'on publie - mais seulement quand elle est assez etroite
pour qu'on puisse dire qu'on connait le poids.

Meme principe pour les deux autres controles :

  - le rapport kJ / kcal a 4,184 : l'intervalle des kJ imprimes doit croiser
    4,184 fois celui des kcal. Sur un Fanta a 4 kcal, l'arrondi vaut a lui
    seul 12 %, et c'est leur tableau qui le dit, pas nous ;
  - les macros contre l'energie en 4-4-9, a 20 %, et seulement au-dessus de
    40 kcal : en dessous, les arrondis avalent l'arithmetique.

Le rayon de chaque produit vient des intertitres du PDF (« Nos BURGERS »,
« Nos Wraps », « Nos frites & Rustiques »...), pas de son nom : c'est Quick
qui classe ses produits, pas nous.
"""
import collections, io, json, os, re, sys

from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
PDF = os.path.join(BRUT, 'quick-nutrition.pdf')

KJ_PAR_KCAL = 4.184
TOL_ENERGIE = 0.03
TOL_MACROS = 0.20
PETIT = 40.0              # en dessous, les arrondis avalent le 4-4-9
POIDS_MIN, POIDS_MAX = 15.0, 2000.0
LARGEUR_MAX = 0.15
MOT = 'blocs'        # au-dela, on n'ose pas dire qu'on connait le poids

# Les neuf colonnes, dans l'ordre du PDF, et l'abscisse de chacune : le bloc
# « par portion » a gauche, le bloc « pour 100 g » a droite.
COLONNES = ['kj', 'kcal', 'lip', 'sat', 'gluc', 'sucres', 'prot', 'sel', 'fibres']
X_PORTION = [202, 222, 243, 261, 280, 298, 319, 336, 357]
X_CENT = [376, 396, 416, 437, 459, 477, 498, 515, 539]
X_TOL = 9.0               # au-dela, on ne sait pas de quelle colonne il s'agit
X_NOM = 60.0              # un nom de produit commence a gauche de cette abscisse
X_TEXTE = 190.0           # a droite, c'est le tableau

RAYONS = [
    (r'wrap', 'sandwich'),
    (r'burger', 'burger'),
    (r'salade', 'salade'),
    (r'frite|rustique|finger', 'accompagnement'),
    (r'sauce', 'sauce'),
    (r'soft|boisson', 'boisson'),
    (r'dessert|patisserie|p.tisserie|glac', 'dessert'),
]


def sans_accent(s):
    for a, b in ((u'\xe9', 'e'), (u'\xe8', 'e'), (u'\xea', 'e'), (u'\xe0', 'a'),
                 (u'\xee', 'i'), (u'\xef', 'i'), (u'\xf4', 'o'), (u'\xfb', 'u'),
                 (u'\xe7', 'c'), (u'œ', 'oe')):
        s = s.replace(a, b)
    return s


def rayon(titre):
    t = sans_accent((titre or '').lower())
    for motif, cat in RAYONS:
        if re.search(motif, t):
            return cat
    return None


def nombre(s):
    """(valeur, demi-pas d'arrondi). « 404 » -> (404.0, 0.5), « 4,7 » -> (4.7, 0.05)."""
    s = (s or '').strip().replace(u'\xa0', ' ')
    if s in ('-', u'–', ''):
        return None
    s = s.replace(' ', '').replace(',', '.')
    moins_que = s.startswith('<')
    if moins_que:
        s = s[1:]
    if not re.match(r'^\d+(\.\d+)?$', s):
        return None
    v = float(s)
    dec = len(s.split('.')[1]) if '.' in s else 0
    demi = 0.5 * (10.0 ** -dec)
    if moins_que:
        # « <0,5 » : Quick dit « moins que », pas un chiffre. La valeur est
        # quelque part entre zero et le seuil, et on le dit comme ca.
        return (v / 2.0, v / 2.0)
    return (v, demi)


def borne(c):
    """L'intervalle qu'un chiffre imprime autorise."""
    if c is None:
        return None
    v, d = c
    return (v - d, v + d)


def mots_par_ligne(page):
    mots = []

    def vis(text, cm, tm, font, size):
        t = (text or '').strip()
        if t:
            mots.append((round(tm[5], 1), tm[4], t))

    page.extract_text(visitor_text=vis)
    lignes = collections.OrderedDict()
    for y, x, t in mots:
        lignes.setdefault(round(y), []).append((x, t))
    return [(y, sorted(lignes[y])) for y in sorted(lignes, reverse=True)]


def cellules(row):
    """Les 18 cases du tableau, chacune avec son arrondi."""
    portion, cent = {}, {}
    for x, t in row:
        if x < X_TEXTE:
            continue
        for cible, xs in ((portion, X_PORTION), (cent, X_CENT)):
            for i, xc in enumerate(xs):
                if abs(x - xc) <= X_TOL:
                    c = nombre(t)
                    if c is not None:
                        cible[COLONNES[i]] = c
    return portion, cent


def energie_tient(v, ou):
    """L'intervalle des kJ doit croiser 4,184 fois celui des kcal.

    Les deux chiffres ne sont pas l'un la division de l'autre : Quick les
    calcule chacun de son cote et arrondit les deux, et ces arrondis d'amont
    deplacent les kJ d'une unite ou deux de plus que leur affichage. On laisse
    donc passer soit l'intersection des intervalles, soit un ecart relatif
    sous 3 % - 3 590 kJ au lieu de 3 594, c'est un dixieme de pour cent.
    """
    if not v.get('kj') or not v.get('kcal'):
        return None
    a, b = borne(v['kj'])
    c, d = borne(v['kcal'])
    c, d = c * KJ_PAR_KCAL, d * KJ_PAR_KCAL
    if b >= c and a <= d:
        return None
    attendu = v['kcal'][0] * KJ_PAR_KCAL
    e = abs(v['kj'][0] - attendu) / attendu
    if e <= TOL_ENERGIE:
        return None
    return ('bloc %s : %d kJ annonces, %.0f d apres leurs kcal, %.0f %% d ecart'
            % (ou, v['kj'][0], attendu, e * 100))


def poids_possible(portion, cent, champ):
    """La fourchette de poids qu'une macro autorise, ou None."""
    p, c = portion.get(champ), cent.get(champ)
    if p is None or c is None:
        return None
    pa, pb = borne(p)
    ca, cb = borne(c)
    if ca <= 0 or pb <= 0:
        return None
    return (max(pa, 0.0) / cb * 100.0, pb / ca * 100.0)


def controle(portion, cent):
    """(poids ou None, motif ou None)."""
    for champ in ('kcal', 'prot', 'gluc', 'lip'):
        if portion.get(champ) is None or cent.get(champ) is None:
            return None, 'colonne incomplete : pas de %s' % champ
    kcal = portion['kcal'][0]
    if kcal <= 0 or cent['kcal'][0] <= 0:
        return None, 'produit sans calories'

    for ou, v in (('portion', portion), ('100 g', cent)):
        souci = energie_tient(v, ou)
        if souci:
            return None, souci

    if kcal >= PETIT:
        att = sum(k * portion[c][0] for k, c in ((4, 'prot'), (4, 'gluc'), (9, 'lip')))
        if att > 0:
            m = abs(att - kcal) / kcal
            if m > TOL_MACROS:
                return None, 'energie et macros a %.0f %% d ecart (4-4-9)' % (m * 100)

    fourchettes = {}
    for champ in ('kcal', 'prot', 'gluc', 'lip'):
        f = poids_possible(portion, cent, champ)
        if f:
            fourchettes[champ] = f
    if 'kcal' not in fourchettes:
        return None, 'pas de calories pour 100 g : les blocs ne se controlent pas'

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
        # Les blocs s'accordent, mais pas assez finement pour qu'on publie un
        # poids. Le produit entre, sans son poids.
        return None, None
    return milieu, None


def nom_propre(frags):
    n = ' '.join(frags)
    n = n.replace(u'\xae', '').replace(u'™', '')
    n = re.sub(r'\(\*+\)', '', n)
    n = re.sub(r'\*+', '', n)
    n = re.sub(r'\s+', ' ', n).strip(' -')
    return n


def lis_pdf():
    """Les lignes du tableau : (rayon, nom, portion, cent)."""
    sorties = []
    pdf = PdfReader(PDF)
    rayon_courant = None
    attente = None          # un nom lu, dont les chiffres sont sur la ligne d'apres
    for page in pdf.pages:
        for y, row in mots_par_ligne(page):
            portion, cent = cellules(row)
            frags = [t for x, t in row if x < X_TEXTE]
            gauche = [t for x, t in row if x < X_NOM]
            titre = ' '.join(frags)

            if frags and re.match(r'^(Nos|NOS)\b', frags[0]):
                r = rayon(titre)
                if r:
                    rayon_courant = r
                attente = None
                continue
            if not portion and not cent:
                if gauche:
                    nom = nom_propre(frags)
                    attente = nom if len(nom) > 2 else None
                continue
            nom = nom_propre(frags) if gauche else (attente or '')
            attente = None
            if len(nom) <= 2:
                continue
            sorties.append((rayon_courant, nom, portion, cent))
    return sorties


def main():
    lignes = lis_pdf()
    retenus, ecartes = [], []
    vus = set()
    sans_poids = 0
    for cat, nom, portion, cent in lignes:
        poids, motif = controle(portion, cent)
        if motif:
            ecartes.append((nom, motif))
            continue
        cle = nom.lower()
        if cle in vus:
            continue
        vus.add(cle)
        if poids is None:
            sans_poids += 1
        retenus.append(dict(nom=nom, cat=cat, kcal=round(portion['kcal'][0]),
                            prot=round(portion['prot'][0], 1),
                            gluc=round(portion['gluc'][0], 1),
                            lip=round(portion['lip'][0], 1),
                            poids=round(poids) if poids else None))

    io.open(os.path.join(DEST, 'quick.json'), 'w', encoding='utf-8').write(
        json.dumps(retenus, ensure_ascii=False, indent=1))

    print('Quick : %d produits retenus (%d sans poids publiable), %d ecartes, '
          '%d lignes lues' % (len(retenus), sans_poids, len(ecartes), len(lignes)))
    sans = [r['nom'] for r in retenus if not r['cat']]
    if sans:
        print('   sans rayon : %s' % ', '.join(sans[:8]))
    for r in sorted(retenus, key=lambda r: -r['prot'] / max(r['kcal'], 1))[:15]:
        print('   %-42s %6s %5d kcal %5.1f g prot  %s'
              % (r['nom'][:42], ('%d g' % r['poids']) if r['poids'] else '-',
                 r['kcal'], r['prot'], r['cat']))
    print('--- ecartes : %d' % len(ecartes))
    for n, m in ecartes[:40]:
        print('   ! %-38s %s' % (n[:38], m))
    return 0


if __name__ == '__main__':
    sys.exit(main())
