import io, os, re, json, sys, unicodedata

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bk')

def clean_tags(s):
    s = re.sub(r'<[^>]+>', '\x01', s)
    s = s.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&eacute;', 'e')
    return s

def num(x):
    x = x.replace(',', '.').strip()
    try:
        return float(x)
    except ValueError:
        return None

LABELS = {
    'Valeurs energetiques': 'kcal',
    'Matieres grasses': 'lip',
    'Glucides': 'gluc',
    'Proteines': 'prot',
}

def deacc(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

rows_out = []
problems = []

for fn in sorted(os.listdir(DIR)):
    path = os.path.join(DIR, fn)
    h = io.open(path, encoding='utf-8', errors='replace').read()
    slug = fn[:-5]

    # --- JSON-LD -----------------------------------------------------------
    nutri = None
    name = None
    desc = None
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.S):
        try:
            d = json.loads(m.group(1).strip())
        except Exception:
            continue
        if isinstance(d, dict) and d.get('@type') == 'Product':
            name = d.get('name')
            desc = d.get('description')
            nutri = d.get('nutrition')
            break
    if not nutri:
        problems.append((slug, 'pas de JSON-LD nutrition'))
        continue

    def g(k):
        v = nutri.get(k)
        if not v:
            return None
        mm = re.match(r'([\d.,]+)', str(v))
        return num(mm.group(1)) if mm else None

    kcal = g('calories')
    prot = g('proteinContent')
    gluc = g('carbohydrateContent')
    lip = g('fatContent')

    # --- table HTML : colonne portion + colonne 100 g ----------------------
    per100 = {}
    perport = {}
    body = clean_tags(h)
    for lab_src, key in LABELS.items():
        pat = deacc(lab_src)
        idx = deacc(body).find(pat)
        if idx < 0:
            continue
        seg = body[idx:idx + 400]
        vals = re.findall(r'\x01\s*([\d]+(?:[.,][\d]+)?)\s*\x01+\s*(kcal|g)\b', seg)
        if len(vals) >= 2:
            perport[key] = num(vals[0][0])
            per100[key] = num(vals[1][0])
        elif len(vals) == 1:
            perport[key] = num(vals[0][0])

    k100 = per100.get('kcal')
    poids = None
    if k100 and kcal and k100 > 0:
        poids = round(kcal / k100 * 100)

    rows_out.append(dict(slug=slug, nom=name, kcal=kcal, prot=prot, gluc=gluc, lip=lip,
                         k100=k100, p100=per100.get('prot'), g100=per100.get('gluc'),
                         l100=per100.get('lip'), poids=poids,
                         tab_kcal=perport.get('kcal'), tab_prot=perport.get('prot'),
                         desc=desc))

out = io.open(os.path.join(os.path.dirname(DIR), 'bk.json'), 'w', encoding='utf-8')
json.dump(rows_out, out, ensure_ascii=False, indent=1)
out.close()

print('produits lus :', len(rows_out), '/ problemes :', len(problems))
for s, w in problems:
    print('  !', s, w)

# controles
bad = []
for r in rows_out:
    if r['kcal'] is None or r['prot'] is None:
        bad.append((r['slug'], 'macros manquantes'))
        continue
    if r['tab_kcal'] is not None and abs(r['tab_kcal'] - r['kcal']) > 1:
        bad.append((r['slug'], 'JSON-LD %s != tableau %s' % (r['kcal'], r['tab_kcal'])))
    if r['tab_prot'] is not None and abs(r['tab_prot'] - r['prot']) > 0.6:
        bad.append((r['slug'], 'prot JSON-LD %s != tableau %s' % (r['prot'], r['tab_prot'])))
print('--- desaccords JSON-LD / tableau :', len(bad))
for s, w in bad:
    print('  !', s, w)
