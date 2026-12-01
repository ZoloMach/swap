# -*- coding: utf-8 -*-
"""Adresses tirees d'OpenStreetMap, pour les enseignes dont le site bloque la
lecture de la liste des restaurants (McDonald's, KFC).

C'est une source differente des autres : OpenStreetMap est une carte ouverte,
tenue par des contributeurs, pas la liste officielle de l'enseigne. Pour des
macros, on n'en voudrait pas. Pour une adresse et des coordonnees, c'est de la
geographie verifiable, c'est deja le fond de carte de l'app, et une adresse
fausse se voit tout de suite sur le terrain. Chaque fiche porte donc son
niveau, et l'app le dit.

Une fiche sans rue n'est pas retenue : un point sur une carte sans adresse ne
sert a rien quand on cherche ou aller.
"""
import io, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')

# marque OpenStreetMap -> cle d'enseigne dans l'app
MARQUES = {
    "McDonald's": 'mcdonalds',
    'KFC': 'kfc',
    'Five Guys': 'fiveguys',
    'Starbucks': 'starbucks',
    'Starbucks Coffee': 'starbucks',
    "Domino's Pizza": 'dominos',
    "Domino's": 'dominos',
    'Subway': 'subway',
    'Pret A Manger': 'pret',
    'Pret a Manger': 'pret',
    'PRET A MANGER': 'pret',
    'Quick': 'quick',
    "Class'croute": 'classcroute',
    "Class'Croute": 'classcroute',
    "class'croute": 'classcroute',
    'Pomme de Pain': 'pommedepain',
    'Pomme De Pain': 'pommedepain',
    'Paul': 'paul',
    'PAUL': 'paul',
    'Boulangerie Paul': 'paul',
}

IDF = re.compile(r'^(75|77|78|91|92|93|94|95)')

# Beaucoup de points OpenStreetMap n'ont que des coordonnees. La Base Adresse
# Nationale, le fichier officiel des adresses francaises, redonne la rue exacte
# a partir du point. Ce n'est pas une estimation : c'est l'adresse qui existe a
# cet endroit. Au-dela de ce rayon on ne tranche pas, on ecarte.
BAN = 'https://api-adresse.data.gouv.fr/reverse/?lon=%s&lat=%s&limit=1'
RAYON_MAX_M = 40


def adresse_officielle(lat, lng):
    try:
        req = urllib.request.Request(BAN % (lng, lat), headers={'User-Agent': 'swap/1.0'})
        d = json.load(urllib.request.urlopen(req, timeout=20))
    except Exception:
        return None
    f = d.get('features') or []
    if not f:
        return None
    p = f[0]['properties']
    if p.get('distance') is not None and p['distance'] > RAYON_MAX_M:
        return None
    return dict(adresse=propre(p.get('name')), cp=propre(p.get('postcode')),
                ville=propre(p.get('city')), metres=round(p.get('distance', 0)))


def propre(s):
    return re.sub(r'\s+', ' ', (s or '')).strip()


def sans_accent(s):
    # OpenStreetMap ecrit « Pret A Manger », « Pret a Manger » et « Pret à
    # Manger » : on compare les noms sur une seule forme.
    s = unicodedata.normalize('NFD', s or '')
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()


def charge(chemin):
    return json.load(io.open(chemin, encoding='utf-8'))['elements']


def rue(t):
    num = propre(t.get('addr:housenumber'))
    voie = propre(t.get('addr:street'))
    if not voie:
        return ''
    return ('%s %s' % (num, voie)).strip()


def extrait(elements):
    sortie = {}
    sans_rue = {}
    for e in elements:
        t = e.get('tags', {})
        cle = MARQUES.get(propre(t.get('brand')) or propre(t.get('name')))
        if not cle:
            continue
        r = rue(t)
        cp = propre(t.get('addr:postcode'))
        if cp and not IDF.match(cp):
            continue
        lat = e.get('lat') or (e.get('center') or {}).get('lat')
        lng = e.get('lon') or (e.get('center') or {}).get('lon')
        if lat is None or lng is None:
            continue
        complement = None
        if not r:
            complement = adresse_officielle(lat, lng)
            time.sleep(0.12)   # on ne tape pas sur un service public
            if not complement or not complement['adresse']:
                sans_rue[cle] = sans_rue.get(cle, 0) + 1
                continue
            r = complement['adresse']
            cp = cp or complement['cp']
        nom = propre(t.get('name')) or propre(t.get('brand'))
        # « McDonald's » tout seul ne distingue pas 82 restaurants : on ajoute
        # la rue, qui est ce qu'on cherche de toute facon.
        if sans_accent(nom) in ("mcdonald's", 'mcdonalds', 'kfc', 'starbucks',
                                "domino's", "domino's pizza", 'subway',
                                'starbucks coffee', 'five guys', 'pret a manger',
                                'quick', "class'croute", 'pomme de pain', 'paul'):
            nom = '%s %s' % (nom, r)
        sortie.setdefault(cle, []).append(dict(
            nom=nom, adresse=r, cp=cp, horaires=propre(t.get('opening_hours')) or None,
            ville=propre(t.get('addr:city')) or (complement or {}).get('ville', ''),
            lat=round(float(lat), 6), lng=round(float(lng), 6),
            source='osm+ban' if complement else 'osm'))
    return sortie, sans_rue


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BRUT, 'osm-paris.json')
    if not os.path.exists(src):
        print("fichier OpenStreetMap introuvable :", src)
        print("relancer la requete Overpass et le deposer la.")
        return 1

    trouve, sans_rue = extrait(charge(src))

    # dedoublonnage par coordonnees arrondies
    for k in trouve:
        vus = {}
        for a in trouve[k]:
            vus.setdefault((round(a['lat'], 4), round(a['lng'], 4)), a)
        trouve[k] = sorted(vus.values(), key=lambda a: (a['cp'], a['nom']))

    chemin = os.path.join(DEST, 'adresses.json')
    base = json.load(io.open(chemin, encoding='utf-8')) if os.path.exists(chemin) else {}
    for k, v in trouve.items():
        # on n'ecrase jamais une liste venue du site de l'enseigne : elle est
        # plus fiable. OpenStreetMap ne sert que la ou on n'a rien.
        if base.get(k):
            print('   %-12s deja %d adresses officielles, OSM ignore' % (k, len(base[k])))
            continue
        base[k] = v
        print('   %-12s %3d adresses depuis OpenStreetMap' % (k, len(v)))

    io.open(chemin, 'w', encoding='utf-8').write(
        json.dumps(base, ensure_ascii=False, indent=1))

    for k, n in sans_rue.items():
        print('   %-12s %d points ecartes : ni rue OSM, ni adresse officielle a moins de %d m'
              % (k, n, RAYON_MAX_M))
    print('total adresses :', sum(len(v) for v in base.values()))
    return 0


if __name__ == '__main__':
    sys.exit(main())
