# -*- coding: utf-8 -*-
"""La brochure nutritionnelle de McDonald's France, lue table par table.

Le document : sources/brut/mcdo-nutrition.pdf, « EDITION 2026 », celui que
mcdonalds.fr met en lien depuis son espace professionnels de sante. Il pese
39 Mo, donc il n'est pas garde dans le depot ; pour le reprendre :

  curl -L -o sources/brut/mcdo-nutrition.pdf \\
    'https://eu-assets.contentstack.com/v3/assets/blt5004e64d3579c43f/\\
blt484efbd0c4277050/6adf87c361f8611e2ca71dbe/\\
McDo_Brochure-Nut-2025_Digitale-180x297mm_ACCESSIBLE_2026-10-26.pdf'

Le nom du fichier dit 2025, sa premiere page dit 2026, et sa date de mise en
ligne est le 26 octobre 2026 : c'est l'edition en cours. Chaque
page porte un ou plusieurs blocs : une colonne d'etiquettes (ENERGIE,
MATIERES GRASSES, GLUCIDES, PROTEINES...) et, a sa droite, une colonne de
chiffres par produit, avec son titre et son poids au-dessus.

Le piege de ce document, c'est l'appariement : plusieurs produits partagent
la meme colonne d'etiquettes, et une ligne du tableau contient alors les
triplets des trois produits a la suite. Se tromper d'une colonne, c'est
publier les calories des grandes frites sous le nom des petites.

Donc rien n'est publie sans preuve. Pour chaque produit, trois controles :

  - le poids colle : kcal pour 100 g x poids / 100 doit retomber sur les
    kcal par produit. C'est ce controle qui PROUVE que le titre lu au-dessus
    de la colonne est bien celui de ces chiffres-la.
  - l'energie colle : kJ / kcal doit valoir 4,184.
  - les macros collent : 4 x proteines + 4 x glucides + 9 x lipides doit
    retomber sur les kcal.

Ce qui echoue n'est pas corrige, il est ecarte et liste en fin de course.
"""
import io, json, os, re, sys, unicodedata
from pypdf import PdfReader

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PDF = os.path.join('sources', 'brut', 'mcdo-nutrition.pdf')
SORTIE = os.path.join('sources', 'mcdonalds.json')

TOL_POIDS = 0.07      # le produit pese ce que son titre annonce
TOL_ENERGIE = 0.04    # kJ / kcal
TOL_MACROS = 0.20     # 4-4-9

NOMBRE = r'(\d+(?:[.,]\d+)?)'
POIDS = re.compile(r'^\(\s*' + NOMBRE + r'\s*(g|cl|ml)\s*\)$', re.I)
LIGNES = {
    'lip':  re.compile(r'^MATI[EÈ]RES GRASSES\b'),
    'gluc': re.compile(r'^GLUCIDES\b'),
    'prot': re.compile(r'^PROT[EÉ]INES\b'),
}
# Les pages « exemples de menus » donnent le total d'un menu compose, pas un
# produit qu'on commande seul : leur en-tete dit PAR MENU. On les laisse.
PAR_MENU = re.compile(r'PAR\s*MENU', re.I)

# Le document ecrit tout en capitales. On redescend en minuscules et on
# rend a McDonald's l'orthographe de ses propres marques.
MARQUES = [
    ('mcnuggets', 'McNuggets'), ('mcflurry', 'McFlurry'), ('mcfish', 'McFish'),
    ('mcchicken', 'McChicken'), ('mcwrap', 'McWrap'), ('mcextreme', 'McExtreme'),
    ('mcmuffin', 'McMuffin'), ('mccafe', 'McCafé'), ('mcplant', 'McPlant'),
    ('mcflavor', 'McFlavor'), ('mcveggie', 'McVeggie'), ('mcdo', 'McDo'),
    ('mcdonald', 'McDonald'), ('mccroissant', 'McCroissant'), ('mcbaguette', 'McBaguette'),
    ('mcsmart', 'McSmart'), ('mcrib', 'McRib'), ('mccrispy', 'McCrispy'),
    ('big mac', 'Big Mac'), ('big tasty', 'Big Tasty'), ('big arch', 'Big Arch'),
    ('happy meal', 'Happy Meal'), ('filet-o-fish', 'Filet-O-Fish'),
    ('coca-cola', 'Coca-Cola'), ('fanta', 'Fanta'), ('sprite', 'Sprite'),
    ('oasis', 'Oasis'), ('evian', 'Evian'), ('vittel', 'Vittel'), ('badoit', 'Badoit'),
    ('capri-sun', 'Capri-Sun'), ('tropicana', 'Tropicana'), ('danonino', 'Danonino'),
    ('kinder', 'Kinder'), ('daim', 'Daim'), ('oreo', 'Oreo'), ('kitkat', 'KitKat'),
    ('m&m', 'M&M'), ('milka', 'Milka'), ('nutella', 'Nutella'), ('lipton', 'Lipton'),
    ('new york', 'New York'), ('ranch', 'Ranch'), ('caesar', 'Caesar'),
    ('deluxe', 'Deluxe'), ('cbo', 'CBO'), ('bio', 'Bio'),
]


def sans_accent(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s)
                   if unicodedata.category(c) != 'Mn').lower()


def joli(nom):
    """CHICKEN McNUGGETS 4 NUGGETS -> Chicken McNuggets 4 nuggets."""
    n = ' '.join(nom.split())
    n = n.replace('™', '').replace('®', '').replace('*', '')
    n = ' '.join(n.split())
    bas = n.lower()
    for cle, vrai in MARQUES:
        i = 0
        while True:
            i = bas.find(cle, i)
            if i < 0:
                break
            n = n[:i] + vrai + n[i + len(cle):]
            bas = bas[:i] + vrai.lower() + bas[i + len(cle):]
            i += len(vrai)
    # Ce qui reste en capitales redescend, sauf ce qu'on vient de retablir.
    mots = []
    for mot in n.split(' '):
        mots.append(mot if any(c.islower() for c in mot) else mot.capitalize())
    n = ' '.join(mots)
    return (n[:1].upper() + n[1:]).strip(' -–')


def nombres(texte):
    return [float(x.replace(',', '.')) for x in re.findall(NOMBRE, texte)]


def morceaux(page):
    out = []

    def v(texte, cm, tm, police, taille):
        t = (texte or '').strip()
        if t:
            out.append({'y': round(tm[5], 1), 'x': round(tm[4], 1), 't': t})
    page.extract_text(visitor_text=v)
    return out


def par_lignes(ch):
    """Les morceaux ranges par ligne : le PDF coupe le meme tableau tantot
    en un seul morceau, tantot en dix. On recolle par la geometrie."""
    paquets = []
    for c in sorted(ch, key=lambda c: (-c['y'], c['x'])):
        for p in paquets:
            if abs(p['y'] - c['y']) <= 3:
                p['bouts'].append(c)
                break
        else:
            paquets.append({'y': c['y'], 'bouts': [c]})
    for p in paquets:
        p['bouts'].sort(key=lambda c: c['x'])
    return paquets


def texte(ligne, gauche, droite):
    return ' '.join(c['t'] for c in ligne['bouts']
                    if gauche - 3 <= c['x'] < droite)


def les_poids(lignes):
    """« (160 g) » arrive tantot en un morceau, tantot en trois. On
    recolle jusqu'a trois morceaux voisins sur une meme ligne."""
    out = []
    for l in lignes:
        b = l['bouts']
        for i in range(len(b)):
            for k in (1, 2, 3):
                if i + k > len(b):
                    break
                ensemble = ''.join(x['t'] for x in b[i:i + k]).replace(' ', '')
                m = POIDS.match(ensemble)
                if m:
                    q = float(m.group(1).replace(',', '.'))
                    u = m.group(2).lower()
                    # Un soda se mesure en centilitres et se compare au
                    # « pour 100 ml » du tableau : 25 cL, ce sont 250 ml.
                    out.append({'x': b[i]['x'], 'y': b[i]['y'], 't': ensemble,
                                'q': q, 'u': u,
                                'cent': q * 10 if u == 'cl' else q})
                    break
    return out


def lire_page(page, numero, rejets):
    ch = morceaux(page)
    if not any('kcal' in c['t'] for c in ch):
        return []
    lignes = par_lignes(ch)
    poids = les_poids(lignes)

    # Les blocs de la page, de gauche a droite. Le bloc suivant marque la
    # fin du precedent : sans cette borne, deux tableaux cote a cote se
    # melangent et on publie les chiffres de l'un sous le nom de l'autre.
    etiquettes = sorted([c for c in ch if c['t'].startswith('\u00c9NERGIE')],
                        key=lambda c: (c['x'], -c['y']))
    bornes = sorted(set(round(c['x']) for c in etiquettes))

    produits = []
    for etiquette in etiquettes:
        bx, by = etiquette['x'], etiquette['y']
        suivants = [b for b in bornes if b > bx + 30]
        droite = suivants[0] - 5 if suivants else 10000

        def ligne_sous(motif, fenetre=150):
            for l in lignes:
                if abs(l['y'] - by) > fenetre:
                    continue
                t = texte(l, bx, droite)
                if motif.match(t):
                    return t
            return None

        def ligne_avec(mot, fenetre=16):
            for l in sorted(lignes, key=lambda l: abs(l['y'] - by)):
                if abs(l['y'] - by) > fenetre:
                    continue
                t = texte(l, bx, droite)
                if mot in t:
                    return t
            return None

        # Les pages « exemples de menus » totalisent un menu compose : pas
        # de colonne pour 100 g, donc une ligne kcal impaire. On les ecarte
        # avant de lire, sinon elles ressortent comme des erreurs.
        haut = ' '.join(texte(l, bx, droite) for l in lignes
                        if 0 < l['y'] - by < 60)
        if PAR_MENU.search(haut):
            continue

        t_kcal = ligne_avec('kcal')
        if t_kcal is None:
            continue
        v_kcal = nombres(t_kcal)
        if len(v_kcal) < 2 or len(v_kcal) % 2:
            rejets.append((numero, 'ligne kcal impaire', t_kcal[:80]))
            continue
        n = len(v_kcal) // 2

        macros, manque = {}, None
        for cle, motif in LIGNES.items():
            t = ligne_sous(motif)
            if t is None:
                manque = cle + ' absente'
                break
            v = nombres(t)
            if len(v) == 2 * n:        # certains tableaux n'ont pas la
                v = [x for i in range(n)  # colonne des apports de reference
                     for x in (v[2 * i], v[2 * i + 1], 0)]
            if len(v) != 3 * n:
                manque = '%s donne %d chiffres pour %d produits' % (cle, len(v), n)
                break
            macros[cle] = v
        if manque:
            rejets.append((numero, manque, t_kcal[:60]))
            continue

        t_kj = ligne_avec('kJ')
        v_kj = nombres(t_kj) if t_kj else []

        # Ou se trouve chaque colonne du bloc : sous son en-tete POUR. Sans
        # cette position, on apparie un produit au premier poids venu qui
        # tombe juste, et trois McMuffin differents heritent du meme poids.
        entetes = sorted([c['x'] for c in ch if c['t'] == 'POUR'
                          and 0 < c['y'] - by < 60 and bx - 5 <= c['x'] < droite])
        colonnes = entetes if len(entetes) == n else None

        dispo = sorted([p for p in poids if p['y'] > by], key=lambda p: p['x'])
        pris = set()

        for i in range(n):
            kcal100, kcal = v_kcal[2 * i], v_kcal[2 * i + 1]
            lip = macros['lip'][3 * i + 1]
            gluc = macros['gluc'][3 * i + 1]
            prot = macros['prot'][3 * i + 1]

            # Une eau ou un soda sans sucres affiche zero pour 100 ml : la
            # regle de trois ne prouve plus rien, mais il n'y a rien a
            # prouver non plus. On accepte alors le format le plus proche
            # de la colonne, et seulement si le produit est bien a zero.
            vide = (kcal100 == 0 and kcal <= 5)
            bons = [(j, p) for j, p in enumerate(dispo) if j not in pris
                    and (vide or (kcal100 and abs(kcal100 * p['cent'] / 100.0 - kcal)
                                  <= TOL_POIDS * max(kcal, 1)))]
            if colonnes is not None:
                cx = colonnes[i]
                bons.sort(key=lambda jp: abs(jp[1]['x'] - cx))
                # Un poids affiche a trois colonnes de la n'est pas le sien.
                bons = [jp for jp in bons if abs(jp[1]['x'] - cx) < 230]
            if not bons:
                rejets.append((numero, 'aucun poids ne retombe sur %g kcal' % kcal,
                               'pour 100 : %g ; poids libres : %s' % (
                                   kcal100, ' '.join(p['t'] for j, p in enumerate(dispo)
                                                     if j not in pris))))
                continue
            j, p = bons[0]
            quantite, unite = p['q'], p['u']
            pris.add(j)

            # Sous 25 kcal, l'arrondi du document suffit a faire bouger le
            # rapport : on ne tire pas de conclusion d'un chiffre a un
            # chiffre.
            if len(v_kj) == 2 * n and kcal >= 25:
                kj = v_kj[2 * i + 1]
                if abs(kj / kcal - 4.184) > TOL_ENERGIE * 4.184:
                    rejets.append((numero, 'kJ et kcal ne vont pas ensemble',
                                   '%g kJ / %g kcal' % (kj, kcal)))
                    continue
            # Meme remarque que pour les kJ : sous 25 kcal, l'arrondi du
            # document pese plus lourd que le calcul.
            calcul = 4 * prot + 4 * gluc + 9 * lip
            if kcal >= 25 and abs(calcul - kcal) > TOL_MACROS * kcal:
                rejets.append((numero, 'les macros ne font pas les calories',
                               '%g calcule contre %g annonce' % (calcul, kcal)))
                continue

            voisins = [v for v in poids if abs(v['y'] - p['y']) < 40]
            nom = titre(ch, p, voisins)
            if not nom:
                rejets.append((numero, 'colonne sans titre lisible', '%g kcal' % kcal))
                continue
            produits.append({
                'nom': joli(nom), 'kcal100': kcal100,
                'poids_g': quantite if unite == 'g' else None,
                'volume_cl': quantite if unite in ('cl', 'ml') else None,
                'kcal': kcal, 'prot': prot, 'gluc': gluc, 'lip': lip,
                'page': numero,
            })
    return produits


BRUIT = re.compile(r'^(POUR|PAR|APPORT|100 G|100 ML|PRODUIT|R[EÉ]F[EÉ]RENCE|'
                   r'L[\u2019\']OFFRE|LES |Retrouvez|www\.|\*|\(|[\d\s,.%-]+$)', re.I)


# Le document ecrit ses titres en capitales et ses explications en
# minuscules. Seuls ces mots-la, qui disent la taille, ont le droit d'etre
# en minuscules dans un nom de produit.
TAILLES = {'nuggets', 'pieces', 'pi\u00e8ces', 'morceaux', 'portion', 'portions',
           'nature', 'mini', 'maxi', 'grande', 'moyenne', 'petite', 'parts'}


def titrable(t):
    if BRUIT.match(t):
        return False
    if sans_accent(t) in TAILLES:
        return True
    hauts = sum(1 for c in t if c.isupper())
    bas = sum(1 for c in t if c.islower())
    return bool(hauts) and hauts >= bas


def titre(ch, poids, voisins):
    """Le nom ecrit au-dessus d'une colonne.

    Trois colonnes cote a cote ont leurs trois titres sur la meme ligne :
    une fenetre en x les melange forcement. On attribue donc chaque bout de
    texte au poids dont il est le plus proche - le poids est centre sous
    son titre - et on ne garde que ceux qui reviennent a celui-ci.
    """
    bouts = []
    for c in ch:
        if not titrable(c['t']):
            continue
        meme_ligne = abs(c['y'] - poids['y']) <= 3 and 0 <= poids['x'] - c['x'] < 260
        au_dessus = 0 < c['y'] - poids['y'] < 34
        if not (meme_ligne or au_dessus):
            continue
        plus_proche = min(voisins, key=lambda v: abs(v['x'] - c['x']))
        if plus_proche is not poids:
            continue
        bouts.append(c)
    bouts.sort(key=lambda c: (-c['y'], c['x']))
    vus, mots = set(), []
    for b in bouts:
        if b['t'] in vus:
            continue
        vus.add(b['t'])
        mots.append(b['t'])
    return ' '.join(mots).strip()


# ── nommer et ranger ──────────────────────────────────────────────────────
# La brochure donne les chiffres mais ecrit ses titres en capitales, sur
# trois colonnes cote a cote, et le texte extrait les melange. Le site, lui,
# donne le nom exact de chaque produit et le rayon ou McDonald's le range.
# On garde donc les chiffres de la brochure et les noms du site, et on
# n'ecrit un produit que si les deux se reconnaissent sans hesitation.

CARTE = os.path.join('sources', 'brut', 'mcdo-carte-site.json')
VIDES = {'le', 'la', 'les', 'l', 'de', 'du', 'des', 'd', 'a', 'au', 'aux',
         'et', 'en', 'un', 'une', 'notre', 'nos', 'by'}

RAYONS = {
    'nos-burgers': 'burger', 'nos-salades-du-jour': 'salade',
    'petite-faim': 'accompagnement', 'nos-boissons': 'boisson',
    'nos-desserts': 'dessert', 'nos-frites-et-sauces': 'accompagnement',
    'offre-mccafe': 'boisson', 'petit-dejeuner': 'petit-dejeuner',
}
# Le rayon du site est un rayon de vente, pas une categorie de repas : on
# affine sur le nom, comme pour les autres enseignes.
PAR_NOM = [
    ('sauce', 'sauce'), ('ketchup', 'sauce'), ('vinaigrette', 'sauce'),
    ('salade', 'salade'),
    ('nugget', 'poulet'), ('chicken', 'poulet'), ('mcchicken', 'poulet'),
    ('fish', 'poisson'), ('filet-o-fish', 'poisson'),
    ('wrap', 'sandwich'), ('croque', 'sandwich'), ('mcmuffin', 'sandwich'),
    ('burger', 'burger'), ('cheese', 'burger'), ('big mac', 'burger'),
    ('big tasty', 'burger'), ('mcextreme', 'burger'), ('royal', 'burger'),
    ('280', 'burger'), ('cbo', 'burger'),
    ('frite', 'accompagnement'), ('potatoes', 'accompagnement'),
    ('tomates', 'accompagnement'), ('pomme', 'dessert'), ('ananas', 'dessert'),
    ('sundae', 'dessert'), ('mcflurry', 'dessert'), ('milkshake', 'boisson'),
    ('cookie', 'dessert'), ('donut', 'dessert'), ('macaron', 'dessert'),
    ('muffin', 'dessert'), ('cheesecake', 'dessert'), ('mcpops', 'dessert'),
    ('apple pie', 'dessert'), ('cinnamon', 'dessert'), ('danonino', 'dessert'),
    ('croissant', 'boulangerie'), ('pain au chocolat', 'boulangerie'),
    ('cafe', 'boisson'), ('espresso', 'boisson'), ('ristretto', 'boisson'),
    ('cappuccino', 'boisson'), ('chocolat chaud', 'boisson'), ('the', 'boisson'),
    ('eau', 'boisson'), ('coca', 'boisson'), ('sprite', 'boisson'),
    ('fanta', 'boisson'), ('oasis', 'boisson'), ('tea', 'boisson'),
    ('smoothie', 'boisson'), ('nectar', 'boisson'), ('tropicana', 'boisson'),
    ('capri-sun', 'boisson'), ('heineken', 'boisson'), ('bio a boire', 'boisson'),
    ('berlingo', 'boisson'), ('delifrapp', 'boisson'), ('glace', 'dessert'),
]


def mots(s):
    t = sans_accent(s)
    t = re.sub(r'[^a-z0-9]+', ' ', t)
    out = set()
    for m in t.split():
        if m in VIDES:
            continue
        m = m.rstrip('0123456789')          # « cheese1 » renvoie a la note 1
        if len(m) > 3 and m.endswith('s'):   # frites / frite
            m = m[:-1]
        if m:
            out.add(m)
    return out


def categorie(nom, rayon):
    bas = sans_accent(nom)
    for cle, cat in PAR_NOM:
        if cle in bas:
            return cat
    return RAYONS.get(rayon, 'plat')


def charger_carte():
    d = json.load(io.open(CARTE, encoding='utf-8'))
    out = []
    for rayon, produits in d['rayons'].items():
        for page, nom in produits.items():
            out.append({'nom': nom, 'rayon': rayon, 'page_site': page,
                        'mots': mots(nom)})
    return out


def reconnait(titre_lu, carte):
    """Le titre lu dans la brochure designe-t-il UN produit du site, et un
    seul ? Sinon on ne publie pas : mieux vaut un trou qu'un Big Mac affiche
    avec les calories du Big Tasty."""
    lus = mots(titre_lu)
    notes = []
    for p in carte:
        if not p['mots']:
            continue
        notes.append((len(p['mots'] & lus) / float(len(p['mots'])), p))
    notes.sort(key=lambda n: -n[0])
    if not notes or notes[0][0] < 0.75:
        return None, 'aucun produit du site ne correspond'
    if len(notes) > 1 and notes[1][0] >= notes[0][0] - 0.2:
        return None, ('deux produits du site se valent : %s / %s'
                      % (notes[0][1]['nom'], notes[1][1]['nom']))
    return notes[0][1], None


TAILLE_DITE = re.compile(r'\b(\d+)\s*(nuggets?|pi[e\u00e8]ces?|morceaux)\b', re.I)


def taille_dite(titre_lu, nom_site):
    """Le site vend « les Chicken McNuggets » ; la brochure en mesure
    quatre tailles. Sans le nombre, les quatre se marchent dessus et on
    n'en publie aucune."""
    m = TAILLE_DITE.search(titre_lu)
    if not m:
        return ''
    if m.group(1) in sans_accent(nom_site):
        return ''
    return ' %ss' % (m.group(1) + ' ' + sans_accent(m.group(2)).rstrip('s'))


# Un soda sucre ne fait pas zero calorie, et un sans-sucres n'en fait pas
# quarante. Quand la brochure perd les mots « sans sucres » du titre, le
# Coca zero se fait passer pour un Coca : ce controle-la le rattrape.
SODAS = ('coca', 'fanta', 'sprite', 'oasis', 'fuze', 'tropicana', 'capri',
         'nectar', 'smoothie', 'berlingo', 'jus', 'limonade')


def soda_credible(nom_site, kcal100):
    bas = sans_accent(nom_site)
    if not any(m in bas for m in SODAS):
        return None
    allege = any(m in bas for m in ('sans sucre', 'sans-sucre', 'zero', 'light'))
    if allege and kcal100 > 8:
        return 'annonce sans sucres mais pese %g kcal pour 100 ml' % kcal100
    if not allege and kcal100 <= 5:
        return 'un soda sucre ne fait pas %g kcal pour 100 ml' % kcal100
    return None


def main():
    lecteur = PdfReader(PDF)
    rejets, tous = [], []
    for i, page in enumerate(lecteur.pages, 1):
        tous.extend(lire_page(page, i, rejets))

    carte = charger_carte()
    nommes, sans_nom = [], []
    for p in tous:
        site, pourquoi = reconnait(p['nom'], carte)
        if site is None:
            sans_nom.append((p['page'], p['nom'][:60], pourquoi))
            continue
        souci = soda_credible(site['nom'], p.get('kcal100', 0))
        if souci:
            sans_nom.append((p['page'], site['nom'], souci))
            continue
        q = dict(p)
        q['titre_brochure'] = p['nom']
        # Un Coca de 25 cL et un Coca de 40 cL sont deux produits : le
        # site les vend sous le meme nom, la brochure les mesure a part.
        taille = taille_dite(p['nom'], site['nom'])
        if not taille and p.get('volume_cl'):
            taille = ' %g cl' % p['volume_cl']
        q['nom'] = site['nom'] + taille
        q['categorie'] = categorie(site['nom'], site['rayon'])
        q['page_site'] = site['page_site']
        nommes.append(q)

    # Deux lectures du meme produit : on garde celle dont le titre lu dans
    # la brochure etait le plus propre, et on verifie qu'elles s'accordent.
    par_nom, desaccords = {}, []
    for p in nommes:
        a = par_nom.get(p['nom'])
        if a is None:
            par_nom[p['nom']] = p
            continue
        if abs(a['kcal'] - p['kcal']) > max(5, 0.05 * a['kcal']):
            desaccords.append((p['nom'], a['kcal'], p['kcal'], a['page'], p['page']))
            par_nom[p['nom']] = None
        elif len(p['titre_brochure']) < len(a['titre_brochure']):
            par_nom[p['nom']] = p
    retenus = [p for p in par_nom.values() if p]

    for nom, k1, k2, p1, p2 in desaccords:
        print('ECARTE  %-40s %g kcal page %d contre %g kcal page %d'
              % (nom, k1, p1, k2, p2))

    for p in retenus:
        p['id'] = 'mcdo-' + re.sub(r'[^a-z0-9]+', '-', sans_accent(p['nom'])).strip('-')
        p['enseigne'] = 'mcdonalds'
        p.pop('titre_brochure', None)
        p.pop('kcal100', None)

    retenus.sort(key=lambda p: (p['categorie'], -p['kcal']))
    json.dump(retenus, io.open(SORTIE, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    print()
    print('%d colonnes lues dans la brochure' % len(tous))
    print('%d ecartees faute de chiffres surs' % len(rejets))
    print('%d sans nom sur : %s' % (len(sans_nom), SORTIE))
    print('%d produits ecrits' % len(retenus))
    print()
    cats = {}
    for p in retenus:
        cats[p['categorie']] = cats.get(p['categorie'], 0) + 1
    print('  ', ' '.join('%s:%d' % kv for kv in sorted(cats.items())))
    print()
    for p in sorted(retenus, key=lambda p: -p['kcal']):
        print('  %5.0f kcal %5.1f g  %-15s %s'
              % (p['kcal'], p['prot'], p['categorie'], p['nom']))
    print()
    print('--- titres de la brochure qu\'aucun produit du site ne reclame ---')
    for page, titre_lu, pourquoi in sans_nom:
        print('   page %-3d %-55s %s' % (page, titre_lu, pourquoi))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
