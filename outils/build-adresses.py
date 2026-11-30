# -*- coding: utf-8 -*-
"""Rassemble les adresses des enseignes, en Ile-de-France, depuis leurs propres
sites. Chaque fiche doit porter un nom, une rue et des coordonnees : sans ca,
elle est ecartee."""
import io, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
# les pages brutes relevees sur les sites des enseignes, gardees dans le
# projet pour que le script puisse etre relance sans tout re-telecharger
BRUT = os.path.join(DEST, 'brut')

IDF = re.compile(r'^(75|77|78|91|92|93|94|95)')


def propre(s):
    s = re.sub(r'\s+', ' ', (s or '')).strip()
    # quelques fiches sont en MAJUSCULES : on remet une casse lisible
    if s and s == s.upper() and len(s) > 4:
        s = s.title()
        for p in ("D'", "L'", "-"):
            s = re.sub(r'(%s)([a-z])' % re.escape(p), lambda m: m.group(1) + m.group(2).upper(), s)
    return s


# Un magasin comme « EXKi CDPF 012401 » porte un code interne, pas un nom.
# Dans ce cas la rue est le seul reperage utilisable : c'est de l'affichage, on
# ne reconstitue aucune donnee, on choisit juste ce qu'on montre.
CODE_INTERNE = re.compile(r'^[A-Z]{2,6}\s*\d{3,}$')


def nommer(enseigne, reste, rue):
    reste = (reste or '').strip()
    if not reste or CODE_INTERNE.match(reste):
        return '%s %s' % (enseigne, propre(rue))
    return '%s %s' % (enseigne, propre(reste))


def ligne(nom, rue, cp, ville, lat, lng):
    if not nom or not rue or lat is None or lng is None:
        return None
    if rue.lower() in ('false', 'none', ''):
        return None
    if cp and not IDF.match(str(cp)):
        return None
    return dict(nom=propre(nom), adresse=propre(rue), cp=str(cp or ''),
                ville=propre(ville), lat=round(float(lat), 6), lng=round(float(lng), 6))


out = {}

# ── Burger King ───────────────────────────────────────────────────────────
bk = []
for raw in io.open(os.path.join(BRUT, 'bk-restos.ndjson'), encoding='utf-8', errors='replace'):
    raw = raw.strip()
    if not raw:
        continue
    nom = re.search(r'"name":"(.*?)"', raw)
    rue = re.search(r'"streetAddress":"(.*?)"', raw)
    cp = re.search(r'"postalCode":"(.*?)"', raw)
    vil = re.search(r'"addressLocality":"(.*?)"', raw)
    geo = re.search(r'"latitude":([\d.\-]+),"longitude":([\d.\-]+)', raw)
    if not (nom and rue and geo):
        continue
    n = nom.group(1)
    n = re.sub(r'^BURGER KING\s+', '', n, flags=re.I)
    l = ligne('Burger King ' + propre(n), rue.group(1), cp.group(1) if cp else '',
              vil.group(1) if vil else '', geo.group(1), geo.group(2))
    if l:
        bk.append(l)
out['burgerking'] = bk

# ── Pokawa ────────────────────────────────────────────────────────────────
pk = []
for raw in io.open(os.path.join(BRUT, 'pokawa-restos.ndjson'), encoding='utf-8', errors='replace'):
    raw = raw.strip()
    if not raw:
        continue
    nom = re.search(r'"name":"(.*?)"', raw)
    rue = re.search(r'"streetAddress":"(.*?)"', raw)
    cp = re.search(r'"postalCode":"(.*?)"', raw)
    vil = re.search(r'"addressLocality":"(.*?)"', raw)
    geo = re.search(r'"latitude":([\d.\-]+),"longitude":([\d.\-]+)', raw)
    if not (nom and rue and geo):
        continue
    l = ligne(nom.group(1), rue.group(1), cp.group(1) if cp else '',
              vil.group(1) if vil else '', geo.group(1), geo.group(2))
    if l:
        pk.append(l)
out['pokawa'] = pk

# ── EXKi ──────────────────────────────────────────────────────────────────
ex = []
for r in json.load(io.open(os.path.join(BRUT, 'exki-adresses-brut.json'), encoding='utf-8')):
    nom = r['nom'].encode('utf-8').decode('unicode_escape') if '\\u' in r['nom'] else r['nom']
    rue = r['adresse'].encode('utf-8').decode('unicode_escape') if '\\u' in r['adresse'] else r['adresse']
    nom = re.sub(r'^EXKi\s+', '', nom).strip()
    nom = re.sub(r'^\d{3}\s+', '', nom)
    l = ligne(nommer('EXKi', nom, rue), rue, r['zip'], r['ville'], r['lat'], r['lng'])
    if l:
        ex.append(l)
out['exki'] = ex

# ── Cojean (deja extrait, sans code postal fiable) ────────────────────────
co = []
for a in json.load(io.open(os.path.join(DEST, 'cojean-adresses.json'), encoding='utf-8')):
    if not a.get('nom'):
        continue
    co.append(dict(nom=propre(a['nom']), adresse=propre(a['adresse']), cp='',
                   ville='', lat=round(a['lat'], 6), lng=round(a['lng'], 6)))
out['cojean'] = co

# dedoublonnage par coordonnees
for k in out:
    vus = {}
    for a in out[k]:
        vus.setdefault((round(a['lat'], 4), round(a['lng'], 4)), a)
    out[k] = sorted(vus.values(), key=lambda a: (a['cp'], a['nom']))

io.open(os.path.join(DEST, 'adresses.json'), 'w', encoding='utf-8').write(
    json.dumps(out, ensure_ascii=False, indent=1))

rapport = io.open(os.path.join(BRUT, 'adresses-rapport.txt'), 'w', encoding='utf-8')
total = 0
for k, v in out.items():
    total += len(v)
    rapport.write('=== %s : %d\n' % (k, len(v)))
    for a in v:
        rapport.write('  %-34s %-44s %-6s %s\n' % (a['nom'][:32], a['adresse'][:42], a['cp'], a['ville'][:18]))
rapport.close()
print('adresses retenues :', total)
for k, v in out.items():
    print('   %-12s %3d' % (k, len(v)))
