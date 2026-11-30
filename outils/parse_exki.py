import io, os, re, json

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, 'exki')

ROW = re.compile(
    r'(?:fw-bold|ms-4)">([^<]{3,40})</div>\s*'
    r'<div class="d-flex[^"]*">\s*'
    r'<div class="text-end"[^>]*>\s*([\d.,]+)\s*(Kcal|g|mg)\s*</div>\s*'
    r'<div class="text-end[^"]*"[^>]*>\s*([\d.,]+)\s*(Kcal|g|mg)\s*</div>',
    re.I | re.S)

WANT = {'calories': 'kcal', 'lipides': 'lip', 'glucides': 'gluc',
        'proteines': 'prot', 'protéines': 'prot', 'sel': 'sel', 'fibres': 'fibres'}


def f(x):
    return float(x.replace(',', '.'))


rows, skipped, incoh = [], [], []

for fn in sorted(os.listdir(DIR)):
    h = io.open(os.path.join(DIR, fn), encoding='utf-8', errors='replace').read()
    slug = fn[:-5]

    mp = re.search(r'Poids Net</h6>\s*<div>\s*([\d.,]+)\s*(g|ml|cl)\s*</div>', h, re.I)
    poids = f(mp.group(1)) if mp else None

    up = [re.sub(r'\s+', ' ', x).strip()
          for x in re.findall(r'text-uppercase">\s*([^<]{3,60})\s*<', h)]
    up = [x for x in up if x and 'macro-nutritionnelles' not in x.lower()]
    categorie = up[0] if up else None
    nom = up[1] if len(up) > 1 else slug
    nom = (nom.replace('&#39;', "'").replace('&amp;', '&')
              .replace('&eacute;', 'e').replace('&egrave;', 'e'))

    vals = {}
    for m in ROW.finditer(h):
        lab = m.group(1).strip().lower()
        key = WANT.get(lab)
        if not key or key in vals:
            continue
        vals[key] = (f(m.group(2)), f(m.group(4)))

    if 'kcal' not in vals or 'prot' not in vals or not poids:
        skipped.append((slug, 'kcal=%s prot=%s poids=%s' % ('kcal' in vals, 'prot' in vals, poids)))
        continue

    pbs = []
    for k, (v100, tot) in vals.items():
        att = v100 * poids / 100.0
        if abs(att - tot) > max(1.0, 0.08 * max(tot, 1)):
            pbs.append('%s 100g=%s total=%s attendu=%.1f' % (k, v100, tot, att))
    if pbs:
        incoh.append((slug, pbs))
        continue

    rows.append(dict(slug=slug, nom=nom, categorie=categorie, poids=poids,
                     kcal=vals['kcal'][1], prot=vals['prot'][1],
                     gluc=vals.get('gluc', (None, None))[1],
                     lip=vals.get('lip', (None, None))[1],
                     k100=vals['kcal'][0]))

io.open(os.path.join(HERE, 'exki.json'), 'w', encoding='utf-8').write(
    json.dumps(rows, ensure_ascii=False, indent=1))
o = io.open(os.path.join(HERE, 'exki-sample.txt'), 'w', encoding='utf-8')
for r in rows:
    o.write('%-44s %5sg %7s kcal %6sP %6sG %6sL\n' % (
        r['nom'][:42], r['poids'], r['kcal'], r['prot'], r['gluc'], r['lip']))
o.close()

print('exki retenus :', len(rows))
print('ecartes (pas de table) :', len(skipped))
for s, w in skipped:
    print('  -', s, w)
print('REJETES pour incoherence :', len(incoh))
for s, w in incoh:
    print('  !', s, w)
