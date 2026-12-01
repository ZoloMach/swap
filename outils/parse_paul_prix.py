# -*- coding: utf-8 -*-
"""Les prix publies par PAUL, ajoutes a la moisson deja faite.

Le tableau nutritionnel de chaque fiche est deja dans
sources/brut/paul-fiches.json. Il ne manquait que le prix, que PAUL affiche
lui-meme sur la meme page, dans la balise que lisent les moteurs de recherche :

    <meta property="product:price:amount" content="4.90"/>

Plutot que de refaire toute la moisson, ce script ne redemande que les pages
dont le prix manque, et n'en lit que cette balise. Il ecrit au fur et a
mesure : une interruption ne fait pas tout recommencer.

C'est le prix de vente en ligne de PAUL. On ne le recalcule pas, on ne
l'arrondit pas, et quand il manque, il manque.
"""
import io, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
MOISSON = os.path.join(HERE, 'sources', 'brut', 'paul-fiches.json')
UA = {'User-Agent': 'swap/1.0'}
PAUSE = 0.2
DELAI = 15
SAUVE_TOUS = 25

PRIX = re.compile(r"""product:price:amount["' ]+content=["']([\d.,]+)""")
DEVISE = re.compile(r"""product:price:currency["' ]+content=["']([A-Z]{3})""")


def lis(url):
    for essai in (0, 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            return urllib.request.urlopen(req, timeout=DELAI).read().decode('utf-8', 'replace')
        except Exception:
            if essai:
                return None
            time.sleep(1.0)
    return None


def prix_de(html):
    m = PRIX.search(html or '')
    if not m:
        return None
    d = DEVISE.search(html)
    if d and d.group(1) != 'EUR':
        return None
    try:
        v = float(m.group(1).replace(',', '.'))
    except ValueError:
        return None
    return round(v, 2) if 0.2 <= v <= 200.0 else None


def main():
    brut = json.load(io.open(MOISSON, encoding='utf-8'))
    fiches = brut['produits']
    a_faire = [f for f in fiches if f.get('prix') is None and f.get('url')]
    print('%d fiches, %d sans prix' % (len(fiches), len(a_faire)))

    trouves = muets = 0
    for i, f in enumerate(a_faire, 1):
        p = prix_de(lis(f['url']))
        if p is None:
            muets += 1
        else:
            f['prix'] = p
            trouves += 1
        time.sleep(PAUSE)
        if i % SAUVE_TOUS == 0 or i == len(a_faire):
            io.open(MOISSON, 'w', encoding='utf-8').write(
                json.dumps(brut, ensure_ascii=False, indent=1))
            print('   %d lues, %d prix, %d muettes' % (i, trouves, muets))

    print('%d prix ajoutes, %d fiches sans prix publie' % (trouves, muets))
    return 0


if __name__ == '__main__':
    sys.exit(main())
