# -*- coding: utf-8 -*-
"""L'extrait OpenStreetMap de Paris et de sa petite couronne.

Les adresses des enseignes viennent de la carte ouverte. Jusqu'ici la requete
etait tapee a la main dans Overpass et le resultat depose dans sources/brut :
personne ne pouvait la rejouer. Elle est ecrite ici.

On interroge les restaurants, la restauration rapide et les cafes, et aussi
les boulangeries, les patisseries et les traiteurs - PAUL, La Croissanterie ou
Pomme de Pain n'y sont pas ranges comme un fast-food, et sans eux il manquait
la moitie des comptoirs ou on mange le matin.

Le fichier existant n'est jamais ecrase en silence : les nouveaux points sont
fusionnes avec lui par identifiant, pour ne pas perdre ce qui a deja servi a
batir les adresses.
"""
import io, json, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BRUT = os.path.join(HERE, 'sources', 'brut')
FICHIER = os.path.join(BRUT, 'osm-paris.json')

SERVEURS = [
    'https://overpass-api.de/api/interpreter',
    'https://overpass.kumi.systems/api/interpreter',
]
UA = {'User-Agent': 'swap/1.0'}

# Paris intra-muros et la premiere couronne.
BOITE = '48.80,2.22,48.91,2.47'

MANGER = 'restaurant|fast_food|cafe'
BOUTIQUES = 'bakery|pastry|deli|sandwich|convenience'


def requete(filtres):
    return ('[out:json][timeout:180];(%s);out center tags;'
            % ''.join('nwr[%s](%s);' % (f, BOITE) for f in filtres))


def interroge(q):
    corps = urllib.parse.urlencode({'data': q}).encode('utf-8')
    for serveur in SERVEURS:
        try:
            req = urllib.request.Request(serveur, data=corps, headers=UA)
            d = json.load(urllib.request.urlopen(req, timeout=240))
            if d.get('elements'):
                return d['elements']
        except Exception as e:
            print('   %s : %s' % (serveur.split('/')[2], e))
            time.sleep(2)
    return None


def main():
    quoi = sys.argv[1] if len(sys.argv) > 1 else 'boutiques'
    filtres = {
        'boutiques': ['"shop"~"^(%s)$"' % BOUTIQUES],
        'manger': ['"amenity"~"^(%s)$"' % MANGER],
        'tout': ['"amenity"~"^(%s)$"' % MANGER, '"shop"~"^(%s)$"' % BOUTIQUES],
    }.get(quoi)
    if not filtres:
        print('usage : build-osm-paris.py [boutiques|manger|tout]')
        return 2

    print('requete Overpass : %s' % quoi)
    els = interroge(requete(filtres))
    if not els:
        print('aucun serveur Overpass n a repondu')
        return 1
    print('%d points recus' % len(els))

    anciens = []
    if os.path.exists(FICHIER):
        anciens = json.load(io.open(FICHIER, encoding='utf-8')).get('elements') or []
    par_id = dict(((e.get('type'), e.get('id')), e) for e in anciens)
    neufs = 0
    for e in els:
        cle = (e.get('type'), e.get('id'))
        if cle not in par_id:
            neufs += 1
        par_id[cle] = e
    tout = list(par_id.values())

    io.open(FICHIER, 'w', encoding='utf-8').write(json.dumps(
        dict(releve_le=time.strftime('%Y-%m-%d'), elements=tout),
        ensure_ascii=False))
    print('%d points au total, dont %d nouveaux' % (len(tout), neufs))
    return 0


if __name__ == '__main__':
    sys.exit(main())
