# -*- coding: utf-8 -*-
"""Les allergenes des produits de supermarche, repris d'Open Food Facts.

La loi oblige le fabricant a ecrire les quatorze allergenes en gras dans la
liste d'ingredients du paquet. Open Food Facts recopie cette liste, et en
deduit les allergenes. Entre le paquet et nous, il y a donc une saisie, comme
pour les chiffres nutritionnels de ces memes produits.

On ne publie donc une liste que quand deux lectures independantes disent la
meme chose :

  - les allergenes que la base a enregistres pour le produit ;
  - ceux qu'on retrouve nous-memes dans le texte de la liste d'ingredients,
    en cherchant les mots que la loi impose d'y faire figurer.

Si la base annonce un allergene qu'on ne retrouve pas dans le texte, ou si le
texte en nomme un que la base ignore, le produit n'est pas publie : la fiche
est trop incertaine pour qu'on fasse croire a quelqu'un qu'elle est complete.
Un produit sans liste d'ingredients recopiee n'est pas publie non plus.

Les traces eventuelles ne sont jamais publiees, ici comme ailleurs : elles
disent le risque de l'usine, pas la recette.

Ce que ca ne remplace pas : le paquet. La fiche produit de l'app le dit.
"""
import io, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
MOISSON = os.path.join(BRUT, 'openfoodfacts-allergenes.json')
SORTIE = os.path.join(DEST, 'supermarche-allergenes.json')

UA = {'User-Agent': 'swap/1.0 (https://zolomach.github.io/swap/)'}
FICHE = 'https://world.openfoodfacts.org/api/v2/product/%s.json?fields=%s'
CHAMPS = ('product_name,allergens_tags,traces_tags,states_tags,'
          'ingredients_text_fr,ingredients_text')
PAUSE = 0.35

# Les etiquettes de la base ramenees aux cles de l'app. Tout ce qui n'est pas
# la-dedans n'est pas un des quatorze allergenes a declaration obligatoire
# (la base marque aussi le son, les pignons de pin, etc.) et est ignore.
TAGS = {
    'en:gluten': 'gluten', 'en:milk': 'lait', 'en:eggs': 'oeuf',
    'en:soybeans': 'soja', 'en:peanuts': 'arachide', 'en:nuts': 'fruits-a-coque',
    'en:fish': 'poisson', 'en:crustaceans': 'crustaces', 'en:molluscs': 'mollusques',
    'en:celery': 'celeri', 'en:mustard': 'moutarde', 'en:sesame-seeds': 'sesame',
    'en:sulphur-dioxide-and-sulphites': 'sulfites', 'en:lupin': 'lupin',
    # La base laisse passer des etiquettes ecrites en francais sous le
    # prefixe anglais : ce sont les memes allergenes, nommes autrement.
    'en:blé': 'gluten', 'en:gluten de blé': 'gluten', 'en:orge': 'gluten',
    'en:seigle': 'gluten', 'en:avoine': 'gluten', 'en:froment': 'gluten',
    'en:œuf': 'oeuf', 'en:œufs': 'oeuf', "en:jaune d'œuf": 'oeuf',
    'en:lait': 'lait', 'en:yaourt': 'lait', 'en:beurre': 'lait',
    'en:moutarde': 'moutarde', 'en:thon': 'poisson', 'en:poisson': 'poisson',
    'en:soja': 'soja', 'en:céleri': 'celeri', 'en:sésame': 'sesame',
}

# Les mots que la liste d'ingredients doit porter quand l'allergene est dans
# la recette. On lit le texte sans ses accents et en minuscules.
MOTS = {
    'gluten': [r'bl[ée]s?\b', r'gluten', r'froment', r'seigle', r'orges?\b', r'avoine',
               r'[ée]peautre', r'kamut', r'semoule', r'chapelure', r'malt\b', r'pain\b', r'brioche', r'biscuit',
               r'crouton', r'panure', r'pita\b', r'naan\b', r'bagel'],
    'lait': [r'lait', r'beurre\b', r'cr[eè]me\b', r'fromage', r'yaourt', r'yogourt',
             r'lactos', r'lactiqu', r'petit-lait', r'lactoserum', r'caseinat',
             r'cas[ée]ine', r'emmental', r'mozzarella', r'cheddar', r'parmesan',
             r'ricotta', r'mascarpone', r'feta', r'ch[eè]vre\b', r'raclette',
             r'comt[ée]\b', r'gruy[eè]re', r'fromage bleu', r'bleu d', r'roquefort', r'camembert',
             r'brie\b', r'babeurre', r'kiri', r'boursin', r'saint-?moret',
             r'fourme', r'maroilles', r'reblochon', r'gouda', r'edam\b'],
    'oeuf': [r'oeufs?\b', r'ovoproduit', r'jaune d', r'blanc d[\'’ ]?oeuf',
             r'mayonnaise', r'lysozyme', r'albumine'],
    'soja': [r'soja', r'tofu', r'edamame', r'tempeh'],
    'arachide': [r'arachide', r'cacahu'],
    'fruits-a-coque': [r'amande', r'noisette', r'\bnoix\b', r'noix de cajou', r'cajou',
                       r'pistache', r'p[ée]can', r'macadamia', r'br[ée]sil', r'noyer'],
    'poisson': [r'poisson', r'saumon', r'thons?\b', r'anchois', r'cabillaud', r'colin\b',
                r'merlu', r'sardine', r'maquereau', r'truite', r'hareng', r'lieu noir',
                r'surimi', r'bar\b', r'dorade', r'nuoc'],
    'crustaces': [r'crustac', r'crevette', r'crabe', r'homard', r'langoustine',
                  r'[ée]crevisse', r'tourteau'],
    'mollusques': [r'mollusque', r'moules?\b', r'calmar', r'calamar', r'seiche',
                   r'poulpe', r'encornet', r'hu[iî]tre', r'bulot', r'coquille saint',
                   r'saint-jacques', r'escargot'],
    'celeri': [r'c[ée]leri'],
    'moutarde': [r'moutarde', r'sénev', r'senev'],
    'sesame': [r's[ée]same', r'tahin'],
    'sulfites': [r'sulfite', r'anhydride sulfureux', r'e22[0-8]\b', r'e 22[0-8]\b',
                 r'disulfite', r'm[ée]tabisulfite', r'bisulfite'],
    'lupin': [r'lupin'],
}

# Les pieges : des mots qui contiennent un mot d'allergene sans en etre un.
# On les efface du texte avant de chercher.
PIEGES = [
    r'lait de coco', r'lait de soja', r'lait d[\'’ ]?amande', r'lait de riz',
    r'lait de coco', r'beurre de cacao', r'beurre de karit[ée]',
    r'beurre d[\'’ ]?arachide', r'beurre de cacahu[eè]te',
    r'noix de coco', r'noix de muscade', r'muscade', r'lait vegetal',
    r'cr[eè]me de coco', r'cr[eè]me vegetale', r'fromage vegetal',
    r'pain sans gluten', r'sans gluten', r'sans lait', r'sans lactose',
]

# Chaque mot doit commencer un mot : sinon << semoule >> contient << moule >>
# et un sandwich au ble se retrouverait avec des mollusques.
MOTS_C = dict((k, [re.compile(r'(?<![a-z0-9])' + m) for m in v])
              for k, v in MOTS.items())
PIEGES_C = [re.compile(p) for p in PIEGES]


def lis(url, essais=3, delai=45):
    for i in range(essais):
        try:
            req = urllib.request.Request(url, headers=UA)
            return urllib.request.urlopen(req, timeout=delai).read().decode('utf-8', 'replace')
        except Exception:
            if i == essais - 1:
                return None
            time.sleep(2.0)
    return None


def sans_accent(s):
    # La base met les allergenes entre soulignes (<< _ble_ >>) : le souligne
    # est une lettre pour une expression reguliere, il collerait au mot et
    # empecherait de le reconnaitre. Et la ligature << oe >> ne se defait pas
    # toute seule, alors que la moitie des listes ecrit << oeuf >> ainsi.
    s = s.lower().replace(u'œ', 'oe').replace(u'æ', 'ae')
    s = re.sub(r'[_*]', ' ', s)
    s = unicodedata.normalize('NFD', s)
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


# Presque toutes les listes d'ingredients finissent par une phrase de traces
# eventuelles, qui nomme la moitie des quatorze allergenes. Ce n'est pas la
# recette : on retire cette phrase avant de lire, sinon n'importe quel produit
# emballe aurait l'air de contenir du soja, du poisson et des crustaces.
TRACES = re.compile(
    r'(traces?\b|peut\s+contenir|peuvent\s+contenir|presence\s+eventuelle'
    r'|susceptible\w*\s+de\s+contenir|fabriqu\w*\s+dans\s+un\s+(atelier|environnement))'
    r'[^.]*\.?')


def dans_le_texte(texte):
    """Les allergenes nommes dans une liste d'ingredients, traces exclues."""
    t = sans_accent(texte)
    t = TRACES.sub(' ', t)
    # Les pieges ensuite : « lait de coco » n'est pas du lait.
    for p in PIEGES_C:
        t = p.sub(' ', t)
    return set(k for k, mots in MOTS_C.items() if any(m.search(t) for m in mots))


def moissonne(codes):
    tout = {}
    for i, c in enumerate(codes, 1):
        t = lis(FICHE % (urllib.parse.quote(str(c)), CHAMPS))
        time.sleep(PAUSE)
        if not t:
            continue
        try:
            d = json.loads(t)
        except ValueError:
            continue
        if d.get('status') != 1:
            continue
        p = d.get('product') or {}
        tout[str(c)] = dict(
            nom=p.get('product_name'),
            tags=p.get('allergens_tags') or [],
            traces=p.get('traces_tags') or [],
            etats=p.get('states_tags') or [],
            texte=p.get('ingredients_text_fr') or p.get('ingredients_text') or '')
        if i % 50 == 0:
            print('   %d fiches lues' % i)
    io.open(MOISSON, 'w', encoding='utf-8').write(json.dumps(
        dict(source='Open Food Facts, fiche produit par code-barres',
             releve_le=time.strftime('%Y-%m-%d'), fiches=tout), ensure_ascii=False))
    print('   %d fiches enregistrees' % len(tout))
    return tout


def main():
    produits = json.load(io.open(os.path.join(DEST, 'supermarche.json'), encoding='utf-8'))
    codes = [p['code'] for p in produits]
    if '--rafraichir' in sys.argv or not os.path.exists(MOISSON):
        moissonne(codes)
    fiches = json.load(io.open(MOISSON, encoding='utf-8'))['fiches']

    sortie, refus = {}, []
    inconnus = set()
    for p in produits:
        f = fiches.get(p['code'])
        if not f:
            refus.append((p['nom'], 'pas de fiche'))
            continue
        if 'en:ingredients-completed' not in f['etats']:
            refus.append((p['nom'], 'liste d ingredients incomplete dans la base'))
            continue
        texte = (f['texte'] or '').strip()
        if len(texte) < 30:
            refus.append((p['nom'], 'pas de liste d ingredients recopiee'))
            continue
        base = set()
        for t in f['tags']:
            if t in TAGS:
                base.add(TAGS[t])
            elif t.startswith('en:'):
                inconnus.add(t)
        texte_dit = dans_le_texte(texte)
        # Les sulfites ne se comparent pas : ils ne sont un allergene a
        # declarer qu'au-dessus de 10 mg/kg, et la liste d'ingredients ne dit
        # pas la dose. Voir un conservateur au soufre dans le texte ne prouve
        # donc rien. On s'en remet a la base, qui ne les marque qu'au-dessus
        # du seuil, et on ne les compte pas dans le desaccord.
        comparable = base - {'sulfites'}, texte_dit - {'sulfites'}
        if comparable[0] != comparable[1]:
            manque = sorted(comparable[0] - comparable[1])
            en_trop = sorted(comparable[1] - comparable[0])
            refus.append((p['nom'], 'les deux lectures ne disent pas pareil%s%s' % (
                ' (base seule : %s)' % ', '.join(manque) if manque else '',
                ' (texte seul : %s)' % ', '.join(en_trop) if en_trop else '')))
            continue
        sortie[p['code']] = dict(nom=p['nom'], allergenes=sorted(base))

    with io.open(SORTIE, 'w', encoding='utf-8') as g:
        g.write(json.dumps(dict(
            source=u"Open Food Facts, liste d'ingrédients du paquet recopiée par la base",
            lecture=u"publié seulement quand les allergènes enregistrés par la base et "
                    u"ceux qu'on retrouve dans le texte de la liste d'ingrédients disent "
                    u"la même chose. Les traces éventuelles ne sont pas reprises. "
                    u"La liste imprimée sur le paquet reste la référence.",
            produits=sortie), ensure_ascii=False, indent=1))

    avec = len([v for v in sortie.values() if v['allergenes']])
    print(u'%d produits publiables, %d avec au moins un allergène, %d écartés'
          % (len(sortie), avec, len(refus)))
    motifs = {}
    for n, m in refus:
        motifs[m.split(' (')[0]] = motifs.get(m.split(' (')[0], 0) + 1
    for m, k in sorted(motifs.items(), key=lambda q: -q[1]):
        print('   %4d  %s' % (k, m))
    if inconnus:
        print(u'   étiquettes de la base ignorées : %s' % ', '.join(sorted(inconnus)))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
