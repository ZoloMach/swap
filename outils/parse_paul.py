# -*- coding: utf-8 -*-
"""PAUL - les fiches produit de paul.fr.

Chaque fiche porte, sous « Informations produit », un tableau a deux colonnes :
pour 100 g et par portion. PAUL imprime ses chiffres a deux decimales, ce qui
est une chance : « 290.72 kcal » et « 610.51 kcal » donnent un poids de
portion au dixieme de gramme pres.

Comme chez Pomme de Pain, il n'y a pas de kilojoules : le rapport kJ / kcal,
qui sert ailleurs de deuxieme temoin, n'existe pas ici. Ce qui le remplace,
c'est l'accord des deux colonnes. Chaque chiffre est lu comme l'intervalle que
son arrondi autorise, chaque macro donne alors une fourchette de poids, et les
quatre fourchettes doivent avoir une intersection non vide.

Deux controles, et il faut les deux :

1. L'accord des quatre fourchettes de poids, et un poids entre 20 g et 1,5 kg.
2. Les macros contre l'energie, en 4-4-9, a 20 % - et seulement au-dessus de
   40 kcal, en dessous les arrondis avalent l'arithmetique.

On ne garde que les tableaux dont la premiere colonne est bien « pour 100 g ».
Les boissons affichees pour 100 ml sortent : un volume n'est pas un poids, et
Swap ne convertit pas ce que l'enseigne n'a pas publie.

Les allergenes sont ceux que PAUL declare presents dans le produit. Leur page
precise qu'ils ne garantissent pas l'absence de contamination croisee : cette
reserve voyage avec les donnees, elle est rappelee dans la fiche de l'app.
"""
import io, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
MOISSON = os.path.join(BRUT, 'paul-fiches.json')

PLAN = 'https://www.paul.fr/media/sitemap/sitemap.xml'
UA = {'User-Agent': 'swap/1.0'}
PAUSE = 0.25

# PAUL laisse exactement 1,00 EUR sur les fiches qu'il ne vend pas en ligne.
# Une boite de capsules, un cinnamon roll et une boisson de 40 cl ne coutent
# pas tous le meme euro rond : un chiffre identique sur des produits sans
# rapport est une valeur par defaut, pas un prix. On ne la publie pas.
PRIX_PAR_DEFAUT = 1.0

TOL_MACROS = 0.20
PETIT = 40.0
POIDS_MIN, POIDS_MAX = 20.0, 1500.0
LARGEUR_MAX = 0.15
MOT = 'colonnes'

LIGNES = [
    (r'valeurs? energetique|energie', ['kcal']),
    (r'matieres grasses', ['lip']),
    (r'acides gras satures', ['sat']),
    (r'^glucides', ['gluc']),
    (r'dont sucres', ['sucres']),
    (r'fibres', ['fibres']),
    (r'proteines', ['prot']),
    (r'^sel', ['sel']),
]

# Les quatorze allergenes a declaration obligatoire, tels que PAUL les nomme.
ALLERG = [
    ('gluten', r'gluten|ble|seigle|orge|avoine|epeautre'),
    ('crustaces', r'crustace'),
    ('oeuf', r'oeuf'),
    ('poisson', r'poisson'),
    ('arachide', r'arachide|cacahuete'),
    ('soja', r'soja'),
    ('lait', r'lait|lactose'),
    ('fruits-a-coque', r'fruits? a coque|amande|noisette|noix|pistache|cajou|pecan|macadamia'),
    ('celeri', r'celeri'),
    ('moutarde', r'moutarde'),
    ('sesame', r'sesame'),
    ('sulfites', r'sulfite|anhydride sulfureux'),
    ('lupin', r'lupin'),
    ('mollusques', r'mollusque'),
]


def sans_accent(s):
    import unicodedata
    s = (s or '').replace(u'œ', 'oe').replace(u'Œ', 'OE')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', s).strip()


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
    s = re.sub(r'<br\s*/?>', '\n', html or '')
    s = re.sub(r'<[^>]+>', ' ', s)
    for a, b in (('&nbsp;', ' '), ('&amp;', '&'), ('&#039;', "'"), ('&rsquo;', u'’'),
                 ('&eacute;', u'\xe9'), ('&egrave;', u'\xe8'), ('&quot;', '"'),
                 ('&agrave;', u'\xe0'), ('&ocirc;', u'\xf4')):
        s = s.replace(a, b)
    return re.sub(r'[ \t]+', ' ', s).strip()


def nombre(s):
    """(valeur, demi-pas d'arrondi), ou None. « 290.72 kcal » -> (290.72, 0.005)."""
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
    """(pour 100 g, par portion), chaque champ -> (valeur, arrondi)."""
    bloc = re.search(r'<div class="nutri_content">(.*?)</div>', html, re.S)
    if not bloc:
        return None, None
    b = bloc.group(1)
    entete = re.search(r'<th[^>]*>\s*Pour\s*</th>\s*<th[^>]*>(.*?)</th>', b, re.S)
    if not entete:
        return None, None
    base = texte(entete.group(1)).lower()
    # « 100.00 g » et rien d'autre : un volume n'est pas un poids.
    if not re.match(r'^100(?:[.,]0+)?\s*g$', base):
        return None, None
    cent, portion = {}, {}
    for tr in re.findall(r'<tr>(.*?)</tr>', b, re.S):
        cases = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)
        if len(cases) < 3:
            continue
        intitule = sans_accent(texte(cases[0])).lower()
        champs = None
        for motif, c in LIGNES:
            if re.search(motif, intitule):
                champs = c
                break
        if not champs:
            continue
        for cible, case in ((cent, cases[1]), (portion, cases[2])):
            v = nombre(texte(case))
            if v:
                cible[champs[0]] = v
    return cent, portion


def prix(html):
    """Le prix publie par PAUL sur sa propre fiche, en euros, ou None.

    C'est leur prix de vente en ligne, celui qu'ils affichent eux-memes dans
    la balise que lisent les moteurs de recherche. On ne le recalcule pas, on
    ne l'arrondit pas, et quand il manque, il manque.
    """
    m = re.search(r"""product:price:amount["' ]+content=["']([\d.,]+)""", html)
    if not m:
        return None
    try:
        v = float(m.group(1).replace(',', '.'))
    except ValueError:
        return None
    devise = re.search(r"""product:price:currency["' ]+content=["']([A-Z]{3})""", html)
    if devise and devise.group(1) != 'EUR':
        return None
    return round(v, 2) if 0.2 <= v <= 200.0 else None


def allergenes(html):
    """Ceux que PAUL declare presents, ou None s'il n'y a pas de bloc."""
    bloc = re.search(r'<div class="block-content allergenes"[^>]*>(.*?)</div>', html, re.S)
    if not bloc:
        return None
    trouves = []
    for p in re.findall(r'<p(?![^>]*cross_contamination)[^>]*>(.*?)</p>', bloc.group(1), re.S):
        t = sans_accent(texte(p)).lower()
        if not t or len(t) > 40:
            continue
        for cle, motif in ALLERG:
            if re.search(motif, t) and cle not in trouves:
                trouves.append(cle)
    return trouves


def poids_possible(portion, cent, champ):
    p, c = portion.get(champ), cent.get(champ)
    if p is None or c is None:
        return None
    pa, pb = borne(p)
    ca, cb = borne(c)
    if ca <= 0 or pb <= 0:
        return None
    return (max(pa, 0.0) / cb * 100.0, pb / ca * 100.0)


def controle(cent, portion):
    """(poids ou None, motif ou None)."""
    for champ in ('kcal', 'prot', 'gluc', 'lip'):
        if portion.get(champ) is None or cent.get(champ) is None:
            return None, 'tableau incomplet : pas de %s' % champ
    kcal = portion['kcal'][0]
    if kcal <= 0 or cent['kcal'][0] <= 0:
        return None, 'produit sans calories'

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
        return None, 'pas de calories pour 100 g : les colonnes ne se controlent pas'
    bas = max(f[0] for f in fourchettes.values())
    haut = min(f[1] for f in fourchettes.values())
    if bas > haut:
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
                      if re.search(r'-\d+\.html$', u)))
    print('%d fiches dans le plan de site' % len(urls))
    fiches = []
    for u in urls:
        html = lis(u)
        time.sleep(PAUSE)
        if not html:
            continue
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
        nom = texte(h1.group(1)) if h1 else ''
        cent, portion = tableau(html)
        fiches.append(dict(url=u, nom=nom, cent=cent, portion=portion,
                           allergenes=allergenes(html), prix=prix(html)))
        if len(fiches) % 50 == 0:
            print('   %d fiches lues' % len(fiches))
    io.open(MOISSON, 'w', encoding='utf-8').write(json.dumps(
        dict(source='fiches produit paul.fr', releve_le=time.strftime('%Y-%m-%d'),
             produits=fiches), ensure_ascii=False, indent=1))
    print('%d fiches enregistrees' % len(fiches))
    return fiches


def main():
    if '--rafraichir' in sys.argv or not os.path.exists(MOISSON):
        if moissonne() is None:
            return 1
    brut = json.load(io.open(MOISSON, encoding='utf-8'))['produits']

    retenus, ecartes, sans_table, sans_poids = [], [], 0, 0
    vus = set()
    for f in brut:
        nom = re.sub(r'\s+', ' ', f.get('nom') or '').strip()
        cent = dict((k, tuple(v)) for k, v in (f.get('cent') or {}).items())
        portion = dict((k, tuple(v)) for k, v in (f.get('portion') or {}).items())
        if not nom or nom.lower() in vus:
            continue
        if not cent or not portion:
            sans_table += 1
            continue
        poids, motif = controle(cent, portion)
        if motif:
            ecartes.append((nom, motif))
            continue
        vus.add(nom.lower())
        if poids is None:
            sans_poids += 1
        p = dict(nom=nom,
                 kcal=round(portion['kcal'][0], 1),
                 prot=round(portion['prot'][0], 1),
                 gluc=round(portion['gluc'][0], 1),
                 lip=round(portion['lip'][0], 1),
                 poids=round(poids, 1) if poids else None,
                 url=f.get('url'))
        if f.get('allergenes') is not None:
            p['allergenes'] = f['allergenes']
        if f.get('prix') is not None and f['prix'] != PRIX_PAR_DEFAUT:
            p['prix'] = f['prix']
        retenus.append(p)

    io.open(os.path.join(DEST, 'paul.json'), 'w', encoding='utf-8').write(
        json.dumps(retenus, ensure_ascii=False, indent=1))

    print('%d produits retenus (%d sans poids publiable), %d ecartes, '
          '%d fiches sans tableau lisible'
          % (len(retenus), sans_poids, len(ecartes), sans_table))
    with_al = sum(1 for p in retenus if p.get('allergenes') is not None)
    print('%d produits portent leurs allergenes' % with_al)
    with_p = sum(1 for p in retenus if p.get('prix') is not None)
    defaut = sum(1 for f in brut if f.get('prix') == PRIX_PAR_DEFAUT)
    print('%d produits portent leur prix publie (%d fiches a 1,00 EUR ecartees :'
          ' c est leur valeur par defaut, pas un prix)' % (with_p, defaut))
    for n, m in ecartes[:18]:
        print('   ECARTE  %-44s %s' % (n[:44], m))
    return 0


if __name__ == '__main__':
    sys.exit(main())
