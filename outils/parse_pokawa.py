import io, os, re, json

HERE = os.path.dirname(os.path.abspath(__file__))
h = io.open(os.path.join(HERE, 'pokawa-carte.html'), encoding='utf-8', errors='replace').read()

# On aplatit les balises pour lire les blocs dans l'ordre du DOM.
flat = re.sub(r'<[^>]+>', '\x01', h)
flat = flat.replace('&amp;', '&').replace('&#8217;', "'").replace('&rsquo;', "'")
flat = flat.replace('&nbsp;', ' ').replace('&eacute;', 'é').replace('&egrave;', 'è')

# Un bloc = ... NOM ... (description) ... <n> CALORIES ... <n>g PROTEINES ... <n>g lipides
BLOC = re.compile(
    r'([\d]+)\s*\x01+\s*CALORIES\s*\x01+\s*([\d.,]+)\s*g\s*\x01+\s*PROT[EÉ]INES\s*\x01+\s*([\d.,]+)\s*g\s*\x01+\s*lipides',
    re.I)

rows = []
pos = 0
for m in BLOC.finditer(flat):
    # le nom est le dernier texte "titre" avant le bloc de chiffres
    avant = flat[max(0, m.start() - 1400):m.start()]
    morceaux = [re.sub(r'\s+', ' ', t).strip() for t in avant.split('\x01')]
    morceaux = [t for t in morceaux if len(t) > 2 and not t.startswith('//') and '{' not in t]
    nom, desc = None, None
    if morceaux:
        desc = morceaux[-1]
        for t in reversed(morceaux[:-1]):
            if len(t) < 60:
                nom = t
                break
    rows.append(dict(nom=nom, desc=desc, kcal=float(m.group(1)),
                     prot=float(m.group(2).replace(',', '.')),
                     lip=float(m.group(3).replace(',', '.'))))

# doublons (la page repete la carte en mobile/desktop)
vus = {}
for r in rows:
    cle = (r['nom'], r['kcal'], r['prot'])
    vus.setdefault(cle, r)
rows = list(vus.values())

io.open(os.path.join(HERE, 'pokawa.json'), 'w', encoding='utf-8').write(
    json.dumps(rows, ensure_ascii=False, indent=1))
out = io.open(os.path.join(HERE, 'pokawa-sample.txt'), 'w', encoding='utf-8')
for r in rows:
    out.write('%-42s %6s kcal  %5s P  %5s L  | %s\n' % (
        (r['nom'] or '?')[:40], r['kcal'], r['prot'], r['lip'], (r['desc'] or '')[:70]))
out.close()
print('blocs pokawa :', len(rows))
