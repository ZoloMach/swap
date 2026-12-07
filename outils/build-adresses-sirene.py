# -*- coding: utf-8 -*-
"""Les adresses des enseignes qui n'ont qu'un comptoir a Paris.

Liife et La Mie Caline n'ont chacune qu'une adresse dans Paris. Leur site ne
publie pas de liste exploitable (une carte en javascript), et OpenStreetMap
n'a pas les coordonnees de celle de la gare de Lyon. On prend donc l'adresse
la ou elle est officielle : le repertoire des entreprises de l'Etat, interroge
par le numero SIRET de l'etablissement, qui rend la rue, le code postal et le
point exact.

Ce n'est pas une estimation : c'est l'adresse declaree de l'etablissement.

Les horaires, eux, ne sont pas dans ce repertoire. Chacun porte donc ici la
source dont il vient, et rien n'est devine : pour Liife, sa propre page ;
pour La Mie Caline, la fiche OpenStreetMap de la boutique, reliee a la meme
entreprise par son SIRET.
"""
import io, json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
ADRESSES = os.path.join(DEST, 'adresses.json')
API = 'https://recherche-entreprises.api.gouv.fr/search?q=%s'
UA = {'User-Agent': 'swap/1.0'}

COMPTOIRS = {
    'liife': dict(
        siret='81760793000028', nom='Liife Montorgueil',
        horaires='Mo-Fr 08:00-15:00; Sa,Su 10:00-16:00',
        dit=u'horaires affiches sur liife.fr/restaurant'),
    'miecaline': dict(
        siret='81501718100026', nom=u'La Mie Câline Gare de Lyon',
        horaires='Mo-Sa 06:30-20:30; Su 07:30-20:00',
        dit=u'horaires de la fiche OpenStreetMap de la boutique'
            u' (meme SIRET), relevee le 2026-09-04'),
}


def etablissement(siret, essais=5):
    # Le repertoire limite le nombre d'appels par minute : on attend et on
    # recommence plutot que d'abandonner une adresse.
    for n in range(essais):
        try:
            req = urllib.request.Request(API % siret, headers=UA)
            d = json.load(urllib.request.urlopen(req, timeout=30))
            break
        except Exception as e:
            if n == essais - 1:
                print('  %s : %s' % (siret, e))
                return None
            time.sleep(4 * (n + 1))
    for r in d.get('results') or []:
        for e in r.get('matching_etablissements') or []:
            if e.get('siret') == siret or siret in json.dumps(e):
                return e
    return None


def main():
    adresses = json.load(io.open(ADRESSES, encoding='utf-8'))
    for cle, c in COMPTOIRS.items():
        e = etablissement(c['siret'])
        if not e:
            print('%s : etablissement introuvable, rien ajoute' % cle)
            continue
        lat, lng = e.get('latitude'), e.get('longitude')
        rue = (e.get('adresse') or '').strip()
        if lat is None or lng is None or not rue:
            print('%s : adresse incomplete, rien ajoute' % cle)
            continue
        # « 33 RUE DES PETITS CARREAUX 75002 PARIS » : on enleve la fin,
        # le code postal et la ville ont leur propre champ.
        cp = str(e.get('code_postal') or '')
        ville = (e.get('libelle_commune') or '').title()
        rue_courte = rue
        for bout in (cp, ville.upper(), (e.get('libelle_commune') or '').upper()):
            if bout:
                rue_courte = rue_courte.replace(bout, '')
        rue_courte = ' '.join(rue_courte.split()).title()
        adresses[cle] = [dict(nom=c['nom'], adresse=rue_courte, cp=cp, ville=ville,
                              lat=round(float(lat), 6), lng=round(float(lng), 6),
                              horaires=c['horaires'])]
        print('%-10s %s, %s %s  (%s)' % (cle, rue_courte, cp, ville, c['dit']))
        time.sleep(1)
    io.open(ADRESSES, 'w', encoding='utf-8').write(
        json.dumps(adresses, ensure_ascii=False, indent=1))
    print('adresses : %d enseignes, %d points'
          % (len(adresses), sum(len(v) for v in adresses.values())))


if __name__ == '__main__':
    main()
