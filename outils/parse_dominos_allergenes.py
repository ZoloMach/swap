# -*- coding: utf-8 -*-
"""Domino's - les allergenes de l'app de commande.

Ils viennent du meme endroit que les calories : l'API de l'app, pas la page
<< guide nutritionnel >>, qui ne publie que des lettres Nutri-Score. La
capture est faite par capture_dominos_allergenes.js, qui verifie deux choses
avant de rendre la main et qui s'arrete sinon :

  - le champ levels[].value ne vaut que << Contains >> dans tout le
    catalogue. Il n'y a donc ni traces ni << peut contenir >> a ecarter ;
  - dimensionSets est vide partout, donc la liste d'un produit vaut pour
    toutes ses tailles et toutes ses pates. C'est ce qui nous autorise a
    poser la meme liste sur nos cinq lignes d'une meme pizza.

Une liste vide n'est pas une absence d'allergene : c'est un produit pour
lequel l'API ne renvoie rien. Leur Oceana, une pizza, en est le contre-exemple
parlant. Ces produits-la restent sans allergenes publies.

Nos noms de pizzas portent la taille et la pate entre parentheses, parce que
ce sont nos lignes a nous ; le nom de Domino's est devant. On le retrouve en
coupant a la parenthese, et chaque nom doit se retrouver des deux cotes.
"""
import collections, io, json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
CAPTURE = os.path.join(DEST, 'brut', 'dominos-allergenes.json')
SORTIE = os.path.join(DEST, 'dominos-allergenes.json')

# Les dix codes que Domino's emploie, et rien d'autre : un code inconnu
# arrete le script plutot que de passer a la trappe.
CODES = {
    'Celery': 'celeri', 'Egg': 'oeuf', 'Fish': 'poisson', 'Gluten': 'gluten',
    'Milk': 'lait', 'Mustard': 'moutarde', 'Peanut': 'arachide', 'Soy': 'soja',
    'Sulphite': 'sulfites', 'TreeNut': 'fruits-a-coque',
    'Crustacean': 'crustaces', 'Lupin': 'lupin', 'Mollusc': 'mollusques',
    'Sesame': 'sesame',
}


# Huit de nos lignes portent le nom de la gamme, que la carte laisse de cote :
# ses << Veggie >>, << Crousty >>, << Raclette >> sont les parts Slizza. On les
# relie par le code du produit et pas par le nom, parce que sa << Speciale Bolo
# >> existe deux fois, en pizza entiere et en part.
PONTS = {
    u'Slizza 3 fromages': 'ESLFR',
    u'Slizza Cheesy Garlic': 'ESLCG',
    u'Slizza Crousty': 'ESLCR',
    u'Slizza Jambon': 'ESLJA',
    u'Slizza Pepperoni': 'ESLPP',
    u'Slizza Raclette': 'ESLRA',
    u'Slizza Spéciale Bolo': 'ESLBL',
    u'Slizza Veggie': 'ESLVG',
}


def norme(s):
    s = s.lower().replace(u'\u2019', "'").replace(u'\u0153', 'oe')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def nom_de_marque(notre_nom):
    """<< Chevre-Miel (Medium, pate fine) >> -> << Chevre-Miel >>."""
    return re.sub(r'\s*\((?:Medium|Large|XL)[^)]*\)\s*$', '', notre_nom)


def main():
    if not os.path.exists(CAPTURE):
        print(u'   capture introuvable : %s' % CAPTURE)
        print(u'   la refaire avec capture_dominos_allergenes.js')
        return 1
    brut = json.load(io.open(CAPTURE, encoding='utf-8'))

    inconnus = sorted(set(c for p in brut['produits'].values()
                          for c in p['allergenes'] if c not in CODES))
    if inconnus:
        print(u'   ARRÊT : code allergène inconnu dans la capture : %s'
              % ', '.join(inconnus))
        return 1

    # Domino's sert deux produits sous le même nom (sa pizza Spéciale Bolo et
    # la part de sa Box). Tant qu'ils déclarent la même chose, le nom suffit à
    # les relier ; s'ils divergent un jour, on s'arrête.
    par_nom = {}
    for code, p in brut['produits'].items():
        if not p['allergenes']:
            continue
        cle = norme(p['nom'])
        liste = sorted(CODES[c] for c in p['allergenes'])
        if cle in par_nom and par_nom[cle] != liste:
            print(u'   ARRÊT : « %s » est servi avec deux listes différentes'
                  % p['nom'])
            return 1
        par_nom[cle] = liste

    nous = [r['nom'] for r in
            json.load(io.open(os.path.join(DEST, 'dominos.json'), encoding='utf-8'))]
    manquants = sorted(c for c in PONTS.values() if c not in brut['produits'])
    hors_carte = sorted(n for n in PONTS if n not in nous)
    if manquants or hors_carte:
        print(u'   ARRÊT : le pont ne tient plus.')
        for c in manquants:
            print(u'      le code %s a disparu de la capture' % c)
        for n in hors_carte:
            print(u'      « %s » ne fait plus partie de nos produits' % n)
        return 1

    produits, sans = {}, []
    for n in nous:
        if n in PONTS:
            codes = brut['produits'][PONTS[n]]['allergenes']
            liste = sorted(CODES[c] for c in codes) if codes else None
        else:
            liste = par_nom.get(norme(nom_de_marque(n)))
        if liste:
            produits[n] = dict(allergenes=liste)
        else:
            sans.append(n)

    # Le sens qui compte : chacune de nos pizzas doit retrouver sa ligne dans
    # la capture. Si l'une se perd, c'est que les deux relevés ne s'écrivent
    # pas pareil, et on s'arrête plutôt que de la publier sans allergènes.
    pizzas = set(nom_de_marque(r['nom']) for r in json.load(
        io.open(os.path.join(DEST, 'dominos.json'), encoding='utf-8'))
        if r['cat'] == 'pizza')
    pizzas |= set(PONTS)
    perdues = sorted(n for n in pizzas
                     if n not in PONTS and norme(n) not in par_nom)
    if perdues:
        print(u'   ARRÊT : des pizzas de chez nous ne retrouvent pas leur ligne '
              u'dans la capture :')
        for n in perdues:
            print(u'      %s' % n)
        return 1

    # L'inverse est normal : la carte bouge entre deux relevés, et une pizza
    # arrivée depuis n'a pas de valeurs nutritionnelles chez nous.
    nouvelles = sorted(p['nom'] for c, p in brut['produits'].items()
                       if c.startswith('P') and p['allergenes']
                       and norme(p['nom']) not in set(norme(x) for x in pizzas))
    for n in nouvelles:
        print(u'   « %s » est à la carte mais pas dans notre relevé nutritionnel'
              % n)

    with io.open(SORTIE, 'w', encoding='utf-8') as f:
        f.write(json.dumps(dict(
            source=brut['source'],
            lecture=u"seul le niveau « Contains » de l'API est publié ; la "
                    u"capture s'arrête si un autre niveau apparaît. Une liste "
                    u"vide renvoyée par l'API n'est pas publiée comme « aucun "
                    u"allergène » : c'est une absence de réponse, pas une "
                    u"déclaration.",
            produits=produits,
            sans_reponse_de_l_api=sorted(sans)), ensure_ascii=False, indent=1))

    print(u'   %d de nos lignes reliées, %d laissées sans allergènes'
          % (len(produits), len(sans)))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
