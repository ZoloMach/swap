# -*- coding: utf-8 -*-
"""Starbucks France - les boissons, depuis la carte de starbucks.fr.

La brochure PDF de Starbucks donne les boissons pour 100 g, et la taille des
gobelets seulement en millilitres. Passer des millilitres aux grammes, ce
serait supposer une densite, et pour un cappuccino, dont la moitie du gobelet
est de la mousse, ce serait faux de beaucoup. On ne publie donc rien depuis ce
PDF : les boissons viennent de leur carte en ligne, qui les donne par portion.

Chaque fiche de la carte sert un tableau de dix valeurs, dans cet ordre :
energie en kJ, energie en kcal, matieres grasses, dont saturees, glucides,
dont sucres, fibres, proteines, sel, cafeine.

Pour une bonne partie des boissons, Starbucks n'en publie que neuf, et les
etiquettes ne glissent pas avec : chaque valeur se retrouve affichee en face
de l'etiquette de la precedente. Leur propre site annonce alors 77,70 g de sel
dans un matcha glace (c'est la cafeine, en milligrammes) et 4 kcal pour un
cappuccino Grande (c'est le chiffre des kJ qui manque devant).

On ne devine pas, on lit de deux facons et on exige qu'une seule tienne :

- lecture directe : les dix valeurs sont la. Il faut alors que le rapport
  kJ / kcal fasse 4,184 et que les macros retrouvent l'energie en 4-4-9.
- lecture decalee : il n'y en a que neuf, la premiere manquante etant celle
  des kJ. L'energie en kcal est donc dans la case des kJ, et tout le reste
  suit d'un cran. Sans kJ il ne reste qu'un controle, le 4-4-9, donc il est
  serre : 12 %, comme pour Pokawa.

Si les deux lectures tiennent, ou aucune, la ligne saute.

Trois choses confirment la lecture decalee sans qu'on ait rien a supposer :
la case du sel y devient la cafeine, et elle vaut zero pour les Frappuccino
sans cafe et pas zero pour ceux au cafe ; cette cafeine grandit avec la taille
du gobelet dans le meme rapport que les doses d'espresso ; et les calories
d'une meme boisson se remettent a grandir du Short au Venti.

Ce dernier point est d'ailleurs un controle a part entiere : dans une famille,
un grand gobelet ne peut pas peser moins de calories qu'un petit. Quand c'est
le cas, toute la famille saute.
"""
import io, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
MOISSON = os.path.join(BRUT, 'starbucks-menu.json')

SITEMAP = 'https://www.starbucks.fr/sitemap.xml'
FICHE = 'https://www.starbucks.fr/api/v2/products/%s/'
UA = {'User-Agent': 'swap/1.0 (lecteur de tables nutritionnelles)'}
PAUSE = 0.15

KJ_PAR_KCAL = 4.184
TOL_ENERGIE = 0.03
TOL_MACROS = 0.20      # lecture directe : le kJ/kcal controle deja l'energie
TOL_MACROS_DUR = 0.12  # lecture decalee : le 4-4-9 est le seul controle restant
KCAL_MAX = 1200

# Les dix valeurs du tableau, dans l'ordre ou Starbucks les affiche.
ORDRE = ['kj', 'kcal', 'lip', 'sat', 'gluc', 'sucres', 'fibres', 'prot', 'sel', 'cafeine']
# Les cles de leur interface, dans ce meme ordre.
CLES = ['energy1', 'energy2', 'fat', 'saturatedFat', 'carbohydrates', 'sugar',
        'fiber', 'protein', 'salt', 'caffeine']

TAILLES = ['Short', 'Tall', 'Grande', 'Venti', 'Mini']
RANG = {t: i for i, t in enumerate(['Short', 'Mini', 'Tall', 'Grande', 'Venti'])}
# Leur nom interne porte la taille quand la fiche ne la dit pas : « FRA VT ... MOP ».
CODES = {'SH': 'Short', 'TL': 'Tall', 'TA': 'Tall', 'GR': 'Grande',
         'VT': 'Venti', 'MN': 'Mini'}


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
        print('plan de site illisible')
        return None
    ids = sorted(set(re.findall(r'/menu/product/(\d+)', xml)))
    print('%d fiches dans le plan de site' % len(ids))

    faits, a_faire, vus = {}, list(ids), set(ids)
    while a_faire:
        pid = a_faire.pop(0)
        page = lis(FICHE % pid)
        time.sleep(PAUSE)
        if not page:
            continue
        try:
            a = json.loads(page)['data']['attributes']
        except (ValueError, KeyError):
            continue
        n = a.get('nutritionalData') or {}
        plat = dict((k, (v or {}).get('wholeAmount')) for k, v in n.items()
                    if isinstance(v, dict))
        faits[pid] = dict(id=pid, titre=a.get('title') or '', interne=a.get('name') or '',
                          nutrition=plat)
        # Les autres tailles sont des fiches a part : on les suit.
        for s in (a.get('sizes') or []):
            v = s.get('value')
            if v and v not in vus:
                vus.add(v)
                a_faire.append(v)
        if len(faits) % 50 == 0:
            print('   %d fiches lues, %d en attente' % (len(faits), len(a_faire)))

    io.open(MOISSON, 'w', encoding='utf-8').write(json.dumps(
        dict(source='carte starbucks.fr, fiches produit de leur interface de commande',
             releve_le=time.strftime('%Y-%m-%d'), produits=list(faits.values())),
        ensure_ascii=False, indent=1))
    print('%d fiches enregistrees' % len(faits))
    return list(faits.values())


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


def taille(p):
    t = (p['nutrition'].get('servingSize') or '').strip()
    if t in TAILLES:
        return t
    for mot in (p['interne'] or '').split():
        if mot in CODES:
            return CODES[mot]
    return ''


def nom_propre(p):
    n = re.sub(r'<[^>]+>', '', p['titre'] or '').strip()
    n = n.replace('TeavanaTM', 'Teavana').replace('Teavana™', 'Teavana')
    n = re.sub(r'\s*-\s*', ' ', n)
    n = re.sub(r'\s+', ' ', n).strip()
    if not n or re.match(r'^FRA\b', n):
        # fiche restee en nom interne : « FRA VT CARML MACCHIATO FRS MOP »
        return ''
    return n


def atwater(v):
    return 4 * (v.get('prot') or 0) + 4 * (v.get('gluc') or 0) + 9 * (v.get('lip') or 0)


def lectures(p):
    """Les deux facons de lire la ligne, directe puis decalee d'un cran."""
    brut = [nombre(p['nutrition'].get(c)) for c in CLES]
    presentes = [x for x in brut if x is not None]

    directe = dict(zip(ORDRE, brut))

    # Decalee : la valeur des kJ manque, donc chaque valeur presente porte
    # l'etiquette de la precedente. On relit la suite telle qu'affichee.
    affichees = [nombre(p['nutrition'].get(c)) for c in CLES[:-1]]
    decalee = None
    if all(x is not None for x in affichees):
        decalee = dict(zip(ORDRE[1:], affichees))
        decalee['kj'] = None
    return directe, decalee, len(presentes)


def tient(v, dur):
    """(oui, motif). Une lecture tient si ses chiffres se recoupent."""
    if v is None:
        return False, 'absente'
    kcal = v.get('kcal')
    if kcal is None:
        return False, 'pas de calories'
    for champ in ('lip', 'gluc', 'prot'):
        if v.get(champ) is None:
            return False, 'pas de %s' % champ
    if kcal <= 0:
        return False, 'zero calorie'
    if kcal > KCAL_MAX:
        return False, '%.0f kcal, invraisemblable pour une boisson' % kcal
    if v.get('kj'):
        e = abs(v['kj'] - kcal * KJ_PAR_KCAL) / (kcal * KJ_PAR_KCAL)
        if e > TOL_ENERGIE:
            return False, 'kJ/kcal a %.0f %% de 4,184' % (e * 100)
    att = atwater(v)
    tol = TOL_MACROS_DUR if dur else TOL_MACROS
    if att > 0:
        m = abs(att - kcal) / kcal
        if m > tol:
            return False, '4-4-9 a %.0f %% d ecart' % (m * 100)
    elif kcal > 20:
        return False, 'macros toutes nulles pour %.0f kcal' % kcal
    return True, None


def main():
    if '--rafraichir' in sys.argv or not os.path.exists(MOISSON):
        if moissonne() is None:
            return 1
    brut = json.load(io.open(MOISSON, encoding='utf-8'))['produits']

    retenus, ecartes = [], []
    for p in brut:
        nom = nom_propre(p)
        t = taille(p)
        if not nom or not t:
            continue        # pas une boisson de la carte : la nourriture vient du PDF
        directe, decalee, n = lectures(p)
        ok_d, pourquoi_d = tient(directe, False)
        ok_x, pourquoi_x = tient(decalee, True)
        if ok_d and ok_x:
            ecartes.append((nom, t, 'les deux lectures tiennent, on ne tranche pas'))
            continue
        if not ok_d and not ok_x:
            ecartes.append((nom, t, 'directe : %s / decalee : %s' % (pourquoi_d, pourquoi_x)))
            continue
        v = directe if ok_d else decalee
        retenus.append(dict(nom='%s (%s)' % (nom, t), famille=nom, taille=t,
                            rang=RANG.get(t, 9), cat='boisson',
                            kcal=round(v['kcal']), prot=round(v['prot'], 1),
                            gluc=round(v['gluc'], 1), lip=round(v['lip'], 1),
                            lecture='directe' if ok_d else 'decalee',
                            cafeine=v.get('cafeine')))

    # Controle de famille : un grand gobelet ne peut pas faire moins de calories
    # qu'un petit. Si une famille se contredit, elle saute en entier.
    familles = {}
    for r in retenus:
        familles.setdefault(r['famille'], []).append(r)
    bonnes = []
    for fam, lignes in familles.items():
        lignes.sort(key=lambda r: r['rang'])
        souci = None
        for a, b in zip(lignes, lignes[1:]):
            if b['kcal'] < a['kcal']:
                souci = ('%s (%s) %d kcal puis %s %d kcal : le grand gobelet pese moins'
                         % (fam, a['taille'], a['kcal'], b['taille'], b['kcal']))
                break
        if souci:
            for l in lignes:
                ecartes.append((l['nom'], l['taille'], souci))
        else:
            bonnes.extend(lignes)

    sortie = [dict(nom=r['nom'], cat=r['cat'], kcal=r['kcal'], prot=r['prot'],
                   gluc=r['gluc'], lip=r['lip']) for r in bonnes]
    io.open(os.path.join(DEST, 'starbucks-boissons.json'), 'w', encoding='utf-8').write(
        json.dumps(sortie, ensure_ascii=False, indent=1))

    directes = len([r for r in bonnes if r['lecture'] == 'directe'])
    print('Starbucks boissons : %d retenues (%d lues directement, %d relues decalees)'
          % (len(bonnes), directes, len(bonnes) - directes))
    for r in sorted(bonnes, key=lambda r: -r['prot'] / max(r['kcal'], 1))[:20]:
        print('   %-42s %5d kcal %5.1f g prot  (%s)'
              % (r['nom'][:42], r['kcal'], r['prot'], r['lecture']))
    print('--- ecartees : %d' % len(ecartes))
    vus = set()
    for n, t, m in ecartes:
        if m not in vus or len(vus) < 40:
            vus.add(m)
            print('   ! %-34s %s' % (n[:34], m))
    return 0


if __name__ == '__main__':
    sys.exit(main())
