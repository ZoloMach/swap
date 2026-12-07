# -*- coding: utf-8 -*-
"""La carte de La Mie Caline, lue sur lamiecaline.com.

Une seule boutique a Paris, dans la gare de Lyon, mais une source de premier
ordre : chaque fiche produit publie le tableau nutritionnel pour 100 g, le
poids net de la portion, et la liste des allergenes. Avec les deux, on calcule
ce que vaut la portion sans rien estimer : c'est une multiplication, pas une
hypothese.

Les allergenes viennent de l'index du site (son propre classement), pas d'une
lecture de la liste d'ingredients. Une fiche sans aucun allergene est rendue
telle quelle : le site les declare produit par produit, donc « aucun des
quatorze » est une information, pas un silence.

Deux controles avant de garder un produit :
  - l'energie pour 100 g doit s'accorder avec les macros (4-4-9) ;
  - la somme des macros de la portion ne peut pas depasser son poids.
Le second attrape les coquilles de poids autant que les coquilles de table.

Les pages pesent plus d'un megaoctet chacune. On ne garde donc pas de copie
brute de la page entiere, seulement le morceau qui porte les chiffres, pour
qu'on puisse toujours montrer d'ou vient une valeur.
"""
import io, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
SORTIE = os.path.join(DEST, 'miecaline.json')
COPIE = os.path.join(BRUT, 'miecaline-fiches.json')
SITE = 'https://www.lamiecaline.com'
API = SITE + '/wp-json/wp/v2/'
UA = {'User-Agent': 'Mozilla/5.0 (compatible; swap/1.0)'}

TOL_MACROS = 0.20

# leur mot -> la cle d'allergene de l'app
ALLERGENES = {
    'arachide': 'arachide', 'celeri': 'celeri', 'crustaces': 'crustaces',
    'fruits-a-coques': 'fruits-a-coque', 'gluten': 'gluten', 'lait': 'lait',
    'lupin': 'lupin', 'mollusques': 'mollusques', 'moutarde': 'moutarde',
    'oeufs': 'oeuf', 'poissons': 'poisson', 'sesame': 'sesame',
    'soja': 'soja', 'sulfites': 'sulfites',
}

POIDS = re.compile(r'Poids\s*net\s*:?\s*([\d.,]+)\s*g', re.I)
TABLE = re.compile(
    r'Valeurs\s+nutritionnelles\s*\(\s*pour\s*100\s*g\s*\)(.{0,700}?)Sel', re.I | re.S)
LIGNE = {
    'kcal': re.compile(r'Énergie\s*\(kcal\)\s*([\d.,]+)\s*kcal', re.I),
    'lip': re.compile(r'Mati[èe]re[s]?\s+grasses\s*([\d.,]+)\s*g', re.I),
    'gluc': re.compile(r'Glucides\s*([\d.,]+)\s*g', re.I),
    'prot': re.compile(r'Prot[ée]ines\s*([\d.,]+)\s*g', re.I),
}


def nombre(x):
    return float(x.replace(',', '.'))


def lire(url, essais=3):
    for n in range(essais):
        try:
            req = urllib.request.Request(url, headers=UA)
            return urllib.request.urlopen(req, timeout=40).read().decode('utf-8', 'replace')
        except Exception as e:
            if n == essais - 1:
                raise
            time.sleep(2)


def catalogue():
    """La liste des produits, avec leurs allergenes, telle que le site la tient."""
    cles = {}
    for a in json.loads(lire(API + 'allergenes?per_page=100&_fields=id,slug')):
        cles[a['id']] = ALLERGENES.get(a['slug'])
    cats = {}
    for c in json.loads(lire(API + 'categorie-de-produits?per_page=100&_fields=id,name')):
        cats[c['id']] = c['name']
    out, page = [], 1
    while True:
        d = json.loads(lire(API + 'produits?per_page=100&page=%d'
                            '&_fields=slug,link,title,allergenes,categorie-de-produits' % page))
        if not isinstance(d, list) or not d:
            break
        out += d
        if len(d) < 100:
            break
        page += 1
    for p in out:
        p['_allerg'] = sorted({cles[i] for i in p.get('allergenes', []) if cles.get(i)})
        p['_cat'] = ' '.join(cats.get(i, '') for i in p.get('categorie-de-produits', []))
    return out


def texte(h):
    t = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', h)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = (t.replace('&rsquo;', '’').replace('&#8217;', '’').replace('&amp;', '&')
         .replace('&nbsp;', ' ').replace('&#8211;', '-'))
    return re.sub(r'\s+', ' ', t)


def accorde(kcal, prot, lip, gluc):
    calcul = prot * 4 + gluc * 4 + lip * 9
    if calcul <= 0 or kcal <= 0:
        return False, 'table vide'
    ecart = abs(calcul - kcal) / float(kcal)
    return ecart <= TOL_MACROS, 'pour 100 g : %d kcal annonces, %d calcules (%.0f %%)' % (
        round(kcal), round(calcul), 100 * ecart)


def fiche(p):
    t = texte(lire(p['link']))
    mp = POIDS.search(t)
    mt = TABLE.search(t)
    if not mt:
        return None, 'pas de tableau nutritionnel'
    if not mp:
        return None, 'poids net non publie'
    bloc = mt.group(1)
    cent = {}
    for cle, rx in LIGNE.items():
        m = rx.search(bloc)
        if not m:
            return None, 'ligne %s absente du tableau' % cle
        cent[cle] = nombre(m.group(1))
    ok, dit = accorde(cent['kcal'], cent['prot'], cent['lip'], cent['gluc'])
    if not ok:
        return None, dit
    poids = nombre(mp.group(1))
    if poids <= 0 or poids > 2000:
        return None, 'poids net invraisemblable (%s g)' % poids
    f = poids / 100.0
    macros = (cent['prot'] + cent['gluc'] + cent['lip']) * f
    if macros > poids:
        return None, 'les macros pesent plus que la portion'
    return dict(nom=p['title']['rendered'].strip(), poids_g=poids,
                kcal=round(cent['kcal'] * f, 1), prot=round(cent['prot'] * f, 1),
                gluc=round(cent['gluc'] * f, 1), lip=round(cent['lip'] * f, 1),
                allergenes=p['_allerg'], cat=p['_cat'],
                cent=cent, url=p['link']), None


def main():
    prods = catalogue()
    print('%d produits au catalogue' % len(prods))
    gardes, rejets = [], []
    for n, p in enumerate(prods, 1):
        try:
            f, pourquoi = fiche(p)
        except Exception as e:
            f, pourquoi = None, 'page illisible (%s)' % e
        if f:
            gardes.append(f)
        else:
            rejets.append((p['title']['rendered'], pourquoi))
        if n % 25 == 0:
            print('  %d/%d lus' % (n, len(prods)))
            sys.stdout.flush()
    if not os.path.isdir(BRUT):
        os.makedirs(BRUT)
    io.open(COPIE, 'w', encoding='utf-8').write(json.dumps(
        [{'nom': g['nom'], 'url': g['url'], 'poids_g': g['poids_g'], 'pour_100g': g['cent']}
         for g in gardes], ensure_ascii=False, indent=1))
    for g in gardes:
        g.pop('cent', None)
    io.open(SORTIE, 'w', encoding='utf-8').write(
        json.dumps(gardes, ensure_ascii=False, indent=1))
    print('%d produits retenus, %d ecartes' % (len(gardes), len(rejets)))
    for nom, pourquoi in rejets[:40]:
        print('  ecarte : %s (%s)' % (nom, pourquoi))


if __name__ == '__main__':
    main()
