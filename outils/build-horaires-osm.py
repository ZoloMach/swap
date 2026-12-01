# -*- coding: utf-8 -*-
"""Horaires d'ouverture, depuis OpenStreetMap.

Savoir qu'un restaurant est a 300 m ne sert a rien s'il est ferme. Les
enseignes publient leurs horaires sur leurs propres pages magasin, une page
par magasin, et presque jamais dans un format lisible ; OpenStreetMap, lui,
les porte dans un champ normalise (« opening_hours ») pour une bonne partie
des points.

On ne devine pas et on ne recopie pas un horaire d'un magasin sur un autre.
Chaque adresse de la base est rapprochee du point OpenStreetMap de la meme
enseigne le plus proche, et seulement s'il est a moins de 80 m - a Paris, deux
restaurants de la meme enseigne ne sont jamais aussi pres l'un de l'autre, et
80 m est la distance entre l'entree relevee par un contributeur et le point
adresse officiel. Au-dela, on ne tranche pas : l'adresse reste sans horaire, et
l'app dit « horaires non publies » plutot que d'inventer.

Un horaire mal lu ferait rater un repas, donc la chaine de caracteres
d'OpenStreetMap est aussi relue : elle doit s'analyser entierement en jours et
en plages. Si une partie resiste, on garde le texte brut pour l'afficher mais
on ne s'en sert pas pour decider si c'est ouvert.
"""
import io, json, math, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
ADRESSES = os.path.join(DEST, 'adresses.json')
OSM = os.path.join(BRUT, 'osm-paris.json')

RAYON_M = 80.0

# cle d'enseigne -> ce qu'OpenStreetMap ecrit comme marque ou comme nom
NOMS_OSM = {
    'mcdonalds': ("mcdonald's", 'mcdonalds', "mc donald's"),
    'burgerking': ('burger king',),
    'kfc': ('kfc', 'kentucky fried chicken'),
    'cojean': ('cojean',),
    'exki': ('exki',),
    'pokawa': ('pokawa',),
    'fiveguys': ('five guys',),
    'starbucks': ('starbucks', 'starbucks coffee'),
    'dominos': ("domino's", "domino's pizza", 'dominos pizza'),
    'subway': ('subway',),
    'pret': ('pret a manger',),
    'quick': ('quick',),
    'classcroute': ("class'croute", 'classcroute'),
    'pommedepain': ('pomme de pain',),
    'paul': ('paul', 'boulangerie paul'),
}

JOURS = ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su']
RANG = {j: i for i, j in enumerate(JOURS)}


def sans_accent(s):
    s = unicodedata.normalize('NFD', s or '')
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', s).strip().lower()


def metres(a, b):
    """Distance a plat, suffisante a l'echelle d'une ville."""
    dlat = (a[0] - b[0]) * 111320.0
    dlng = (a[1] - b[1]) * 111320.0 * math.cos(math.radians((a[0] + b[0]) / 2.0))
    return math.hypot(dlat, dlng)


def minutes(h):
    hh, mm = h.split(':')
    return int(hh) * 60 + int(mm)


def analyse(s):
    """La chaine OpenStreetMap -> {jour: [(debut, fin), ...]}, ou None.

    On n'accepte que ce qu'on sait lire entierement. « Mo-Fr 08:00-19:00;
    Sa 09:00-18:00 » passe ; une chaine avec une regle de vacances, un
    « sunrise », une semaine paire, ne passe pas, et l'horaire reste du texte.
    """
    s = (s or '').strip()
    if not s or s == 'closed':
        return None
    if s == '24/7':
        return dict((j, [(0, 1440)]) for j in JOURS)
    sortie = {}
    for bloc in s.split(';'):
        bloc = bloc.strip()
        if not bloc:
            continue
        m = re.match(r'^((?:[A-Z][a-z]\s*(?:-\s*[A-Z][a-z])?\s*,?\s*)+)\s+(.+)$', bloc)
        if not m:
            return None
        jours, plages = m.group(1), m.group(2).strip()
        cibles = []
        for part in re.split(r'\s*,\s*', jours.strip().rstrip(',')):
            part = part.strip()
            if not part:
                continue
            if '-' in part:
                a, b = [x.strip() for x in part.split('-', 1)]
                if a not in RANG or b not in RANG:
                    return None
                i, k = RANG[a], RANG[b]
                cibles.extend(JOURS[i:k + 1] if i <= k else JOURS[i:] + JOURS[:k + 1])
            else:
                if part not in RANG:
                    return None
                cibles.append(part)
        if plages in ('off', 'closed'):
            for j in cibles:
                sortie[j] = []
            continue
        intervalles = []
        for p in re.split(r'\s*,\s*', plages):
            m2 = re.match(r'^(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})$', p.strip())
            if not m2:
                return None
            d, f = minutes(m2.group(1)), minutes(m2.group(2))
            if f <= d:
                f += 1440          # ferme apres minuit
            intervalles.append((d, f))
        for j in cibles:
            sortie.setdefault(j, []).extend(intervalles)
    return sortie or None


def points_osm():
    els = json.load(io.open(OSM, encoding='utf-8'))['elements']
    par_enseigne = {}
    for e in els:
        t = e.get('tags') or {}
        h = re.sub(r'\s+', ' ', (t.get('opening_hours') or '')).strip()
        if not h:
            continue
        nom = sans_accent(t.get('brand') or t.get('name'))
        if not nom:
            continue
        lat = e.get('lat') or (e.get('center') or {}).get('lat')
        lng = e.get('lon') or (e.get('center') or {}).get('lon')
        if lat is None or lng is None:
            continue
        for cle, noms in NOMS_OSM.items():
            if nom in noms:
                par_enseigne.setdefault(cle, []).append(
                    (float(lat), float(lng), h))
                break
    return par_enseigne


def main():
    if not os.path.exists(OSM):
        print('fichier OpenStreetMap introuvable :', OSM)
        return 1
    adresses = json.load(io.open(ADRESSES, encoding='utf-8'))
    osm = points_osm()
    print('points OpenStreetMap avec horaires : %d, sur %d enseignes'
          % (sum(len(v) for v in osm.values()), len(osm)))

    trouves = illisibles = 0
    total = 0
    detail = {}
    for cle, liste in adresses.items():
        pts = osm.get(cle) or []
        n = 0
        for a in liste:
            total += 1
            if a.get('horaires') and analyse(a['horaires']):
                n += 1
                trouves += 1
                continue
            ici = (a['lat'], a['lng'])
            proche, d_min = None, RAYON_M
            for lat, lng, h in pts:
                d = metres(ici, (lat, lng))
                if d < d_min:
                    proche, d_min = h, d
            if not proche:
                continue
            a['horaires'] = proche
            a['horaires_m'] = round(d_min)
            if analyse(proche):
                n += 1
                trouves += 1
            else:
                illisibles += 1
        detail[cle] = (n, len(liste))

    io.open(ADRESSES, 'w', encoding='utf-8').write(
        json.dumps(adresses, ensure_ascii=False, indent=1))

    for cle in sorted(detail, key=lambda k: -detail[k][0]):
        n, t = detail[cle]
        print('   %-12s %3d horaires sur %3d adresses' % (cle, n, t))
    print('%d adresses sur %d ont un horaire exploitable, %d en texte illisible'
          % (trouves, total, illisibles))
    return 0


if __name__ == '__main__':
    sys.exit(main())
