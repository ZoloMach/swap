# -*- coding: utf-8 -*-
"""Les boutiques Brioche Doree, depuis leur propre annuaire.

Leur store finder lit une liste JSON publique : 228 boutiques en France, avec
le point exact et les horaires de chacune. C'est l'enseigne qui parle de ses
propres boutiques, donc c'est la meilleure source possible pour une adresse -
meilleure qu'OpenStreetMap, qu'on ne garde que la ou l'enseigne se tait.

On ne retient que l'Ile-de-France, parce que Swap ne couvre que Paris et sa
region. Le code postal vient de leur chaine d'adresse, ou il est colle a la
fin ; sans code postal lisible, la boutique n'est pas retenue, plutot que de
deviner ou elle se trouve.

Les horaires sont reecrits dans la notation d'OpenStreetMap (<< Mo-Sa
07:00-20:00 >>), celle que l'app sait deja lire. On ne fait que regrouper des
journees identiques : aucune heure n'est inventee ni arrondie.
"""
import io, json, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
ANNUAIRE = 'https://www.briochedoree.fr/api/stores'
COPIE = os.path.join(BRUT, 'briochedoree-boutiques.json')
UA = {'User-Agent': 'swap/1.0 (https://zolomach.github.io/swap/)'}

IDF = ('75', '77', '78', '91', '92', '93', '94', '95')
JOURS = ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su']


def horaires_osm(liste):
    """<< Mo-Fr 07:00-20:00; Sa 08:00-19:00 >>, ou '' si on ne sait pas."""
    if not liste:
        return ''
    jour = {}
    for h in liste:
        d = h.get('day')
        if not isinstance(d, int) or not (1 <= d <= 7):
            return ''
        if h.get('is_closed'):
            jour[d] = None
        elif h.get('open') and h.get('close'):
            jour[d] = '%s-%s' % (h['open'], h['close'])
        else:
            return ''
    if len(jour) != 7:
        return ''
    bouts, debut = [], 1
    for d in range(1, 8):
        suivant = jour.get(d + 1) if d < 7 else '\0'
        if jour[d] != suivant:
            if jour[d] is not None:
                etiquette = (JOURS[debut - 1] if debut == d
                             else '%s-%s' % (JOURS[debut - 1], JOURS[d - 1]))
                bouts.append('%s %s' % (etiquette, jour[d]))
            debut = d + 1
    return '; '.join(bouts)


def main():
    if os.path.exists(COPIE) and '--relire' not in sys.argv:
        brut = json.load(io.open(COPIE, encoding='utf-8'))
    else:
        req = urllib.request.Request(ANNUAIRE, headers=UA)
        brut = json.loads(urllib.request.urlopen(req, timeout=60)
                          .read().decode('utf-8', 'replace'))
        io.open(COPIE, 'w', encoding='utf-8').write(
            json.dumps(brut, ensure_ascii=False, indent=1))

    boutiques = brut.get('stores') or []
    gardees, sans_cp, hors = [], 0, 0
    for s in boutiques:
        adresse = (s.get('address') or '').strip()
        m = re.search(r'\b(\d{5})\b', adresse)
        if not m:
            sans_cp += 1
            continue
        cp = m.group(1)
        if cp[:2] not in IDF:
            hors += 1
            continue
        lat, lng = s.get('lat'), s.get('lng')
        if not isinstance(lat, (int, float)) or not isinstance(lng, (int, float)):
            continue
        rue = (adresse[:m.start()] + adresse[m.end():]).strip(' ,-')
        fiche = dict(nom='Brioche Dorée %s' % (s.get('name') or '').strip().title(),
                     adresse=re.sub(r'\s{2,}', ' ', rue), cp=cp, ville='',
                     lat=round(float(lat), 6), lng=round(float(lng), 6),
                     source='site officiel')
        h = horaires_osm(s.get('opening_hours'))
        if h:
            fiche['horaires'] = h
        gardees.append(fiche)

    vus = {}
    for a in gardees:
        vus.setdefault((round(a['lat'], 4), round(a['lng'], 4)), a)
    gardees = sorted(vus.values(), key=lambda a: (a['cp'], a['nom']))

    chemin = os.path.join(DEST, 'adresses.json')
    base = json.load(io.open(chemin, encoding='utf-8')) \
        if os.path.exists(chemin) else {}
    base['briochedoree'] = gardees
    io.open(chemin, 'w', encoding='utf-8').write(
        json.dumps(base, ensure_ascii=False, indent=1))

    avec = len([a for a in gardees if a.get('horaires')])
    print(u'Brioche Dorée : %d boutiques en Île-de-France sur %d en France '
          u'(%d avec horaires)' % (len(gardees), len(boutiques), avec))
    print(u'   %d hors Île-de-France, %d sans code postal lisible'
          % (hors, sans_cp))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
