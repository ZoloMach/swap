import io, os, re, json

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, 'cj')

ROW = re.compile(
    r'<p class="font-bold"[^>]*>([^<]+)</p>.*?'      # label FR
    r'<td class="pl-4 py-1"[^>]*>\s*([\d.,]+)\s*(kJ|kcal|g|mg)\s*</td>\s*'
    r'<td class="pl-4 py-1"[^>]*>\s*([\d.,]+)\s*(kJ|kcal|g|mg)\s*</td>',
    re.S)

WANT = {'Energie': 'energie', 'Protéines': 'prot', 'Glucides': 'gluc',
        'Lipides': 'lip', 'Matières grasses': 'lip', 'Sel': 'sel',
        'Fibres': 'fibres', 'Fibres alimentaires': 'fibres'}


def f(x):
    return float(x.replace(',', '.'))


rows = []
skipped = []

for fn in sorted(os.listdir(DIR)):
    h = io.open(os.path.join(DIR, fn), encoding='utf-8', errors='replace').read()
    slug = fn[:-5]

    m = re.search(r'Portion\s*\((\d+(?:[.,]\d+)?)\s*([GM]L?|g|ml|cl|CL)\)', h)
    poids, unite = (None, None)
    if m:
        poids, unite = f(m.group(1)), m.group(2).lower()

    nom = None
    mn = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    if mn:
        nom = re.sub(r'<[^>]+>', '', mn.group(1))
    if not nom:
        mt = re.search(r'<title>(.*?)</title>', h, re.S)
        if mt:
            nom = mt.group(1).split('|')[0]
    nom = re.sub(r'\s+', ' ', (nom or '')).strip()
    nom = nom.replace('&amp;', '&').replace('&#39;', "'").replace('&eacute;', 'é')

    vals = {}   # key -> (per100, perportion)
    for mm in ROW.finditer(h):
        lab = re.sub(r'\s+', ' ', mm.group(1)).strip()
        key = WANT.get(lab)
        if not key:
            continue
        u1, u2 = mm.group(3), mm.group(5)
        if key == 'energie':
            if u1 != 'kcal':
                continue   # ignore la ligne kJ, on garde la ligne kcal
            key = 'kcal'
        if u1 != u2:
            continue
        vals.setdefault(key, (f(mm.group(2)), f(mm.group(4))))

    if 'kcal' not in vals or 'prot' not in vals or poids is None:
        skipped.append((slug, 'kcal=%s prot=%s poids=%s' % ('kcal' in vals, 'prot' in vals, poids)))
        continue

    # --- controle de coherence : colonne portion == colonne 100 g * poids/100
    coh = []
    for k, (v100, vport) in vals.items():
        attendu = v100 * poids / 100.0
        if abs(attendu - vport) > max(0.6, 0.05 * max(vport, 1)):
            coh.append('%s: 100g=%s portion=%s attendu=%.1f' % (k, v100, vport, attendu))

    rows.append(dict(slug=slug, nom=nom, poids=poids, unite=unite,
                     kcal=vals['kcal'][1], prot=vals['prot'][1],
                     gluc=vals.get('gluc', (None, None))[1],
                     lip=vals.get('lip', (None, None))[1],
                     k100=vals['kcal'][0], p100=vals['prot'][0],
                     incoherences=coh))

io.open(os.path.join(HERE, 'cojean.json'), 'w', encoding='utf-8').write(
    json.dumps(rows, ensure_ascii=False, indent=1))

print('produits avec table complete :', len(rows))
print('ecartes (pas de table) :', len(skipped))
for s, w in skipped[:40]:
    print('  -', s, w)
inc = [r for r in rows if r['incoherences']]
print('--- incoherences portion/100g :', len(inc))
for r in inc:
    print('  !', r['slug'], r['incoherences'])
