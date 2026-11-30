import re, sys, json
from pypdf import PdfReader
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

NUM = r'(\d+(?:[,.]\d+)?)'
def f(s): return float(s.replace(',', '.'))

reader = PdfReader('mcdo.pdf')
rows, warns = [], []

name_re = re.compile(r'([A-ZÉÈÊÀÂÎÔÛÇŒ][A-Za-zÉÈÊÀÂÎÔÛÇŒéèêàâîôûç0-9™®\'’\.\-\s&]{1,45}?)\s*\((\d+(?:,\d+)?)\s*g\)')

for pi, page in enumerate(reader.pages, 1):
    t = page.extract_text(extraction_mode='layout') or ''
    head = t.split('EXEMPLES DE MENUS')[0]
    if 'POUR' not in head or 'kcal' not in head:
        continue
    names = []
    for line in head.split('\n'):
        if 'POUR' in line or 'kcal' in line:
            break
        for m in name_re.finditer(line):
            nm = ' '.join(m.group(1).split())
            if nm in ('POUR', 'PAR PRODUIT') or len(nm) < 3:
                continue
            names.append((nm, f(m.group(2))))
    def grab(label, unit):
        for line in head.split('\n'):
            if label in line:
                return [f(x) for x in re.findall(NUM + r'\s*' + unit, line)]
        return []
    kcal = grab('kcal', 'kcal')
    # protein / carbs / fat lines: values are "X g" pairs, ignore percentages
    def grab_g(label):
        out = []
        for line in head.split('\n'):
            if label in line:
                out = [f(x) for x in re.findall(NUM + r'\s*g(?!\))', line)]
                break
        return out
    prot = grab_g('PROTÉINES')
    gluc = grab_g('GLUCIDES')
    lip  = grab_g('MATIÈRES GRASSES')
    n = len(names)
    if n == 0:
        continue
    # expect 2 values per product (per 100g, per product)
    def pick(arr):
        return [arr[i*2+1] for i in range(n)] if len(arr) >= n*2 else None
    def pick100(arr):
        return [arr[i*2] for i in range(n)] if len(arr) >= n*2 else None
    K, P, G, L = pick(kcal), pick(prot), pick(gluc), pick(lip)
    K100 = pick100(kcal)
    if not all([K, P, G, L, K100]):
        warns.append(f'p{pi}: colonnes incompletes names={names} kcal={kcal}')
        continue
    for i, (nm, w) in enumerate(names):
        attendu = K100[i] * w / 100
        ok = abs(attendu - K[i]) <= max(12, 0.08 * K[i])
        if ok:
            rows.append(dict(page=pi, nom=nm, poids_g=w, kcal=K[i], prot=P[i], gluc=G[i], lip=L[i]))
        else:
            warns.append(f'p{pi} REJETE: {nm} kcal/produit={K[i]} mais 100g*{w}/100={attendu:.0f}')

print('--- produits extraits:', len(rows))
for r in rows:
    print(f"{r['nom']} ({r['poids_g']:.0f} g) | {r['kcal']:.0f} kcal | {r['prot']:.1f} P | {r['gluc']:.1f} G | {r['lip']:.1f} L")
print('\n--- alertes:', len(warns))
for w in warns[:25]: print(' ', w)
json.dump(rows, open('mcdo_raw.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
