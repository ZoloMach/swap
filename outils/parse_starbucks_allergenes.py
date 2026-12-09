# -*- coding: utf-8 -*-
"""Starbucks France : les allergenes, lus dans leurs deux PDF officiels.

Starbucks ne publie pas ses allergenes en texte. Ses deux documents
(<< Informations allergenes food >> et << boissons >>, lies depuis
starbucks.fr/nutrition) sont des grilles : une coche dessinee dans une case
dit que l'allergene est dans la recette, un T dit que ce ne sont que des
traces eventuelles, et les deux colonnes larges (cereales, fruits a coque)
nomment l'ingredient au lieu de cocher.

On ne peut donc pas lire ces pages comme du texte : on les lit comme une
grille, par la geometrie.

- Les filets horizontaux donnent les lignes, donc les produits.
- La ligne d'en-tete donne l'abscisse de chaque colonne. Une page peut porter
  deux tableaux cote a cote : chacun a ses colonnes et ses filets.
- Une coche est un chevron de trois points, large de 4 a 10 points. Sa
  couleur n'est pas fiable dans ces fichiers, sa forme et sa place le sont.
- Dans les deux colonnes larges, c'est la premiere ligne de la case qui
  tranche : ce qui est nomme avant le moindre T est dans la recette.

Ce qu'on publie : uniquement l'allergene declare present. Les traces ne sont
pas publiees, comme pour les autres enseignes : elles disent le risque de
l'atelier, pas la recette, et Starbucks ecrit lui-meme qu'il ne peut garantir
l'absence de contamination croisee.

Garde-fou : un produit dont la ligne ne porte ni coche ni nom d'ingredient
n'est publie que si sa ligne existe bien dans la grille (sinon on ne sait
pas lire la page, et on ne publie rien plutot que de publier un vide).
"""
import io, json, os, re, sys, collections
from pypdf import PdfReader
from pypdf.generic import ContentStream

HERE = os.path.dirname(os.path.abspath(__file__))
BRUT = os.path.join(HERE, 'sources', 'brut')
DEST = os.path.join(HERE, 'sources', 'starbucks-allergenes.json')

# Seul le document << food >> est lisible. Celui des boissons met ses deux
# tableaux cote a cote et leurs en-tetes en biais y sortent colles en un seul
# morceau de texte : on ne sait plus quelle colonne est quelle. Plutot que de
# deviner la colonne d'une coche, on ne publie rien pour les boissons.
FICHIERS = [
    ('food', os.path.join(BRUT, 'starbucks-allergenes-food.pdf')),
]

# Les colonnes etroites : une coche ou un T.
CLES = {
    'Soja': 'soja', 'Lait': 'lait', 'Arachides': 'arachide',
    'Graines de sésame': 'sesame', 'Œuf': 'oeuf', 'Céleri': 'celeri',
    'Mollusques': 'mollusques', 'Moutarde': 'moutarde', 'Poisson': 'poisson',
    'Crustacés': 'crustaces', 'Lupin': 'lupin',
}
# Les deux colonnes larges : l'ingredient y est nomme.
LARGES = {'Céréales contenant du Gluten': 'gluten', 'Fruits à coque': 'fruits-a-coque'}


def mul(a, b):
    return [a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3],
            a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3],
            a[4]*b[0]+a[5]*b[2]+b[4], a[4]*b[1]+a[5]*b[3]+b[5]]


def pt(x, y, m):
    return (x*m[0]+y*m[2]+m[4], x*m[1]+y*m[3]+m[5])


def geometrie(reader, page):
    """Les coches et les filets horizontaux, en coordonnees de page."""
    cs = ContentStream(page.get_contents(), reader)
    ctm = [1, 0, 0, 1, 0, 0]
    pile, chemin = [], []
    coches, filets = [], []
    for ops, op in cs.operations:
        o = op.decode() if isinstance(op, bytes) else str(op)
        if o == 'q':
            pile.append(list(ctm))
        elif o == 'Q':
            if pile:
                ctm = pile.pop()
        elif o == 'cm':
            ctm = mul([float(x) for x in ops], ctm)
        elif o == 'm':
            chemin = [pt(float(ops[0]), float(ops[1]), ctm)]
        elif o == 'l':
            chemin.append(pt(float(ops[0]), float(ops[1]), ctm))
        elif o in ('S', 's'):
            if chemin:
                xs = [q[0] for q in chemin]
                ys = [q[1] for q in chemin]
                x0, y0 = min(xs), min(ys)
                w, h = max(xs) - x0, max(ys) - y0
                if len(chemin) == 3 and 3 < w < 12 and 2 < h < 8:
                    coches.append((x0 + w / 2.0, y0 + h / 2.0))
                elif h < 0.8 and w > 100:
                    filets.append((round(y0, 1), x0, x0 + w))
            chemin = []
    return coches, filets


def textes(page):
    """(x, y, texte, gras) de chaque morceau de texte de la page."""
    out = []

    def v(t, cm, tm, font, size):
        if t and t.strip():
            bf = str(font.get('/BaseFont', '')) if isinstance(font, dict) else ''
            out.append((round(tm[4], 1), round(tm[5], 1), t.strip(), 'SemiBold' in bf))
    page.extract_text(visitor_text=v)
    return out


def tables_de(txt):
    """Les tableaux de la page : un dict colonne -> x pour chacun."""
    pos = collections.defaultdict(list)
    for x, y, t, g in txt:
        # Les en-tetes sont parfois ecrits avec des espaces en trop.
        t = re.sub(r'\s+', ' ', t)
        if t in CLES or t in LARGES:
            pos[t].append(x)
    if 'Moutarde' not in pos:
        return []
    out = []
    for ancre in sorted(pos['Moutarde']):
        out.append(dict((lab, sorted(xs, key=lambda x: abs(x - ancre))[0])
                        for lab, xs in pos.items()))
    return out


def bornes_de(table):
    """Les bornes [gauche, droite) de chaque colonne, et le pas de la grille."""
    etroites = sorted((table[l], l) for l in CLES if l in table)
    ecarts = sorted(etroites[i + 1][0] - etroites[i][0] for i in range(len(etroites) - 1))
    pas = ecarts[len(ecarts) // 2]
    b = dict((lab, (x - pas * 0.80, x + pas * 0.20)) for x, lab in etroites)
    xs = dict((lab, x) for x, lab in etroites)
    # Les deux colonnes larges n'ont pas la largeur du pas : leur etiquette,
    # ecrite en biais, se tient a droite de la case comme les autres. On en
    # deduit le bord gauche en reportant l'ecart jusqu'a la colonne suivante.
    gl, fc = 'Céréales contenant du Gluten', 'Fruits à coque'
    # Leur etiquette en biais se tient a droite de la case : on reporte l'ecart
    # jusqu'a la colonne suivante pour trouver le bord gauche. Quand l'etiquette
    # manque, la case des cereales part de la colonne des noms.
    g_gl = (table[gl] - (xs['Soja'] - table[gl])) if gl in table else xs['Soja'] - pas * 9
    b[gl] = (g_gl, xs['Soja'] - pas * 0.80)
    if fc not in table:
        raise ValueError(u'colonne des fruits a coque introuvable : page illisible')
    b[fc] = (max(table[fc] - (xs['Arachides'] - table[fc]), xs['Lait'] + pas * 0.20),
             xs['Arachides'] - pas * 0.80)
    return b, pas


def lignes_de(runs):
    """Groupe des morceaux en lignes de texte, chacune triee de gauche a droite."""
    par = collections.defaultdict(list)
    for r in runs:
        par[round(r[1])].append(r)
    return [sorted(par[k], key=lambda q: q[0]) for k in sorted(par, reverse=True)]


def lis_pdf(chemin):
    r = PdfReader(chemin)
    out = []
    for ip, page in enumerate(r.pages):
        coches, filets = geometrie(r, page)
        txt = textes(page)
        tables = tables_de(txt)
        for it, table in enumerate(tables):
            b, pas = bornes_de(table)
            gauche = b['Céréales contenant du Gluten'][0]
            droite = max(table.values()) + pas
            # La colonne des noms de ce tableau : apres le tableau precedent.
            bord = 0.0 if it == 0 else max(tables[it - 1].values()) + pas
            # Les filets de ce tableau : ceux qui traversent sa bande, colonne
            # des noms comprise (certaines pages ne tirent le filet que la).
            ys = sorted(set(y for y, x0, x1 in filets
                            if x1 > bord and x0 < droite), reverse=True)
            ymax = max([y for x, y, t, g in txt if t == 'Moutarde'] or [1e9])
            for i in range(len(ys) - 1):
                haut, bas = ys[i], ys[i + 1]
                if haut > ymax or haut - bas > 250:
                    continue
                dedans = [q for q in txt if bas < q[1] < haut]
                gras = [q for q in dedans if q[3] and bord <= q[0] < gauche]
                if not gras:
                    continue
                nom = ' '.join(' '.join(q[2] for q in lg) for lg in lignes_de(gras))
                nom = re.split(r'\s*[:(]', nom.strip(), 1)[0].strip()
                nom = re.sub(r'\s+', ' ', nom).strip(' *')
                if len(nom) < 2:
                    continue
                trouves = set()
                for lab, (g, d) in b.items():
                    cle = CLES.get(lab) or LARGES[lab]
                    if any(g <= cx < d and bas < cy < haut for cx, cy in coches):
                        trouves.add(cle)
                        continue
                    if lab not in LARGES:
                        continue
                    # Colonne large sans coche : c'est le texte qui dit tout.
                    cases = lignes_de([q for q in dedans if g <= q[0] < d])
                    if not cases:
                        continue
                    prem = ' '.join(q[2] for q in cases[0])
                    avant = re.split(r'(?:^|\s)[—–-]?\s*T(?:\s|$)', ' ' + prem, 1)[0]
                    if re.search(r'[A-Za-zÀ-ÿ]', avant):
                        trouves.add(cle)
                out.append(dict(nom=nom, allergenes=sorted(trouves),
                                page=ip + 1, tableau=it + 1))
    return out


def main():
    tout = {}
    for quoi, chemin in FICHIERS:
        if not os.path.exists(chemin):
            print('   %s : fichier absent, %s' % (quoi, chemin))
            continue
        lignes = lis_pdf(chemin)
        print('   %-9s %3d lignes lues' % (quoi, len(lignes)))
        for l in lignes:
            l['doc'] = quoi
            tout.setdefault(l['nom'], l)
    with io.open(DEST, 'w', encoding='utf-8') as f:
        f.write(json.dumps(dict(
            source=u"PDF « Informations allergènes » food et boissons de starbucks.fr/nutrition",
            lecture=u"grille lue par la geometrie : coche = present, T = traces (non publiees)",
            produits=tout), ensure_ascii=False, indent=1))
    avec = len([l for l in tout.values() if l['allergenes']])
    print('   %d produits, %d avec au moins un allergene declare' % (len(tout), avec))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
