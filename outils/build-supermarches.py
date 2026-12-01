# -*- coding: utf-8 -*-
"""Les supermarches de Paris, depuis OpenStreetMap.

Pour les restaurants, une adresse veut dire « ce produit se vend ici ». Pour
un supermarche, non : on sait qu'il y a un rayon a emporter, on ne sait pas si
ce sandwich-la y est aujourd'hui. L'app le dit en toutes lettres.

Ce que ces adresses servent a dire est plus modeste et reste vrai : « il y a
un Monoprix a 300 m, il est ouvert jusqu'a 21 h ». C'est de la geographie, et
l'horaire vient du meme champ normalise que pour les enseignes.

Une fiche sans rue passe par la Base Adresse Nationale, comme ailleurs : le
point reste, l'adresse devient lisible. Au-dela de 40 m, on ecarte.
"""
import io, json, os, re, sys, time, unicodedata, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
SOURCE = os.path.join(BRUT, 'osm-supermarches.json')
ADRESSES = os.path.join(DEST, 'adresses.json')

BAN = 'https://api-adresse.data.gouv.fr/reverse/?lon=%s&lat=%s&limit=1'
RAYON_MAX_M = 40
CLE = 'supermarche'

# Les supermarches de quartier ont un rayon frais a emporter. Les cavistes,
# les primeurs et les magasins surgeles n'en ont pas : ils ne sont pas dans
# shop=supermarket, et on ne va pas les chercher.
IDF = re.compile(r'^(75|92|93|94)')


def propre(s):
    return re.sub(r'\s+', ' ', (s or '')).strip()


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
                ville=propre(p.get('city')))


def rue(t):
    num = propre(t.get('addr:housenumber'))
    voie = propre(t.get('addr:street'))
    return ('%s %s' % (num, voie)).strip() if voie else ''


def main():
    if not os.path.exists(SOURCE):
        print('fichier OpenStreetMap introuvable :', SOURCE)
        return 1
    els = json.load(io.open(SOURCE, encoding='utf-8'))['elements']
    sortie, sans_rue, sans_nom = [], 0, 0
    for e in els:
        t = e.get('tags') or {}
        nom = propre(t.get('brand') or t.get('name'))
        if not nom:
            sans_nom += 1
            continue
        cp = propre(t.get('addr:postcode'))
        if cp and not IDF.match(cp):
            continue
        lat = e.get('lat') or (e.get('center') or {}).get('lat')
        lng = e.get('lon') or (e.get('center') or {}).get('lon')
        if lat is None or lng is None:
            continue
        r = rue(t)
        source = 'osm'
        if not r:
            c = adresse_officielle(lat, lng)
            time.sleep(0.12)      # on ne tape pas sur un service public
            if not c or not c['adresse']:
                sans_rue += 1
                continue
            r, cp, source = c['adresse'], cp or c['cp'], 'osm+ban'
        sortie.append(dict(
            nom='%s %s' % (nom, r), marque=nom, adresse=r, cp=cp,
            horaires=propre(t.get('opening_hours')) or None,
            ville=propre(t.get('addr:city')),
            lat=round(float(lat), 6), lng=round(float(lng), 6), source=source))

    vus = {}
    for a in sortie:
        vus.setdefault((round(a['lat'], 4), round(a['lng'], 4)), a)
    sortie = sorted(vus.values(), key=lambda a: (a['cp'], a['nom']))

    base = json.load(io.open(ADRESSES, encoding='utf-8')) if os.path.exists(ADRESSES) else {}
    base[CLE] = sortie
    io.open(ADRESSES, 'w', encoding='utf-8').write(
        json.dumps(base, ensure_ascii=False, indent=1))
    avec_h = sum(1 for a in sortie if a['horaires'])
    print('%d supermarches retenus, %d avec horaires (%d sans rue, %d sans nom)'
          % (len(sortie), avec_h, sans_rue, sans_nom))
    return 0


if __name__ == '__main__':
    sys.exit(main())
