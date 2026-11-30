# -*- coding: utf-8 -*-
"""Domino's Pizza France - carte de l'app de commande.

Leur page « guide nutritionnel » ne contient aucun chiffre : elle ne publie que
des lettres Nutri-Score, dessinees dans un PDF. Les vraies valeurs sont dans
l'app de commande, une fois un magasin choisi, repliees sous « Infos
nutritionnelles & allergenes » de chaque produit. Elles y sont completes, et
surtout elles y sont deux fois : pour 100 g, et pour le produit entier.

C'est une chance, parce que les deux tableaux se controlent l'un l'autre. Le
produit entier divise par les valeurs pour 100 g donne le poids du produit, et
ce poids doit sortir le meme qu'on le calcule depuis les calories, depuis les
proteines, depuis les glucides ou depuis les lipides. Quand les quatre ne sont
pas d'accord, c'est qu'une des deux colonnes est fausse, et la ligne saute.

Trois autres choses sautent, et ce ne sont pas des details :

  - les lignes que Domino's fait servir a plusieurs tailles a la fois. Une
    Medium et une Large ne peuvent pas peser la meme chose ; on ne choisit pas
    a leur place laquelle des deux le chiffre decrit ;
  - les lignes ou la Large ne pese pas plus que la Medium. Leur tableau recopie
    parfois une taille sur l'autre ;
  - les boissons dont le volume est dans le nom mais ne tombe pas sur le poids
    calcule. Un « 1,25 L » a 330 g n'est pas un 1,25 L.

Le poids calcule ne sort pas d'ici : il sert de controle, il n'est pas publie.
Domino's ne publie pas le poids de ses pizzas, donc nous non plus.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')

TOL_POIDS = 0.20        # accord entre les poids calcules depuis chaque macro
TOL_MACROS = 0.20       # recoupement energie / macros (4-4-9)
TOL_VOLUME = 0.20       # volume annonce dans le nom contre poids calcule
POIDS_MIN, POIDS_MAX = 10.0, 1500.0   # 10 g, parce qu'un pot de sauce pese 25 g
CROISSANCE_MIN = 1.15   # une Large doit peser au moins 15 % de plus qu'une Medium

TAILLES = {'Pizza.Medium': ('Medium', 1), 'Pizza.Large': ('Large', 2),
           'Pizza.ExtraLarge': ('XL', 3)}

# Verifie dans l'app : en choisissant « Pate Fine » c'est la ligne Crust.T qui
# s'affiche, en choisissant « Pan » celle de Crust.P, en choisissant
# « Classique » celle que Domino's partage entre Crust.H et Crust.R.
PATES = {
    ('Crust.T',): 'pate fine',
    ('Crust.P',): 'pate pan',
    ('Crust.M',): 'pate cheesy',
    ('Crust.H', 'Crust.R'): 'pate classique',
}

RAYONS = [
    (r'^Class\.Pizza\.', 'pizza'),
    (r'^Class\.Slizza', 'pizza'),
    (r'^Class\.Side\.Chicken', 'poulet'),
    (r'^Class\.Side\.Sauce', 'sauce'),
    (r'^Class\.Side\.(Bread|Fries|Other)', 'accompagnement'),
    (r'^Class\.Drink\.', 'boisson'),
]

VOLUME = re.compile(r'(\d+(?:[.,]\d+)?)\s*(cl|l|ml)\b', re.I)


def categorie(classcode):
    for motif, cat in RAYONS:
        if re.search(motif, classcode or ''):
            return cat
    return ''


def volume_annonce(nom):
    """Grammes annonces par le nom, pour une boisson. None si rien d'annonce."""
    m = VOLUME.search(nom.replace(' ', ' '))
    if not m:
        return None
    n = float(m.group(1).replace(',', '.'))
    unite = m.group(2).lower()
    return n * (10 if unite == 'cl' else 1000 if unite == 'l' else 1)


def poids_implique(entier, cent):
    """Poids du produit deduit de chaque macro, et l'accord entre elles.

    entier = [kcal, prot, gluc, lip] ; cent = [kJ, kcal, prot, gluc, lip].
    """
    paires = [('calories', entier[0], cent[1]), ('proteines', entier[1], cent[2]),
              ('glucides', entier[2], cent[3]), ('lipides', entier[3], cent[4])]
    poids = {}
    for nom, tot, pour100 in paires:
        if pour100 is None or tot is None or pour100 <= 0:
            continue
        # en dessous de 2 g pour 100 g, l'arrondi de leur tableau rend le
        # calcul trop grossier pour servir de controle
        if nom != 'calories' and pour100 < 2:
            continue
        poids[nom] = tot / pour100 * 100.0
    if 'calories' not in poids:
        return None, None, 'pas de calories pour 100 g'
    ref = poids['calories']
    ecarts = {k: abs(v - ref) / ref for k, v in poids.items() if k != 'calories'}
    return ref, ecarts, None


def controle(nom, entier, cent):
    """(poids, motif de rejet). poids sert de controle, pas de publication."""
    if not entier or not cent:
        return None, 'un des deux tableaux manque'
    kcal, prot, gluc, lip = entier[:4]
    if not kcal or kcal <= 0:
        return None, 'produit entier sans calories'

    ref, ecarts, erreur = poids_implique(entier, cent)
    if erreur:
        return None, erreur
    pires = [(k, v) for k, v in ecarts.items() if v > TOL_POIDS]
    if pires:
        k, v = max(pires, key=lambda x: x[1])
        return None, ('les deux tableaux se contredisent : le poids sort a %.0f g '
                      'par les calories et a %.0f g par les %s (%.0f %% d ecart)'
                      % (ref, ref * (1 + v), k, v * 100))
    if not (POIDS_MIN <= ref <= POIDS_MAX):
        return None, 'poids calcule invraisemblable : %.0f g' % ref

    attendu = 4 * (prot or 0) + 4 * (gluc or 0) + 9 * (lip or 0)
    if attendu > 0 and abs(attendu - kcal) / kcal > TOL_MACROS:
        return None, ('energie et macros a %.0f %% d ecart (4-4-9)'
                      % (abs(attendu - kcal) / kcal * 100))

    vol = volume_annonce(nom)
    if vol and abs(ref - vol) / vol > TOL_VOLUME:
        return None, ('le nom annonce %.0f cl mais le poids calcule sort a %.0f g'
                      % (vol / 10, ref))
    return ref, None


def lis_dims(dims):
    """('Medium', 2, 'pate fine') ou un motif de rejet."""
    if not dims:
        return None, None
    paires = [d.split('/') for d in dims.split(',') if '/' in d]
    tailles = sorted(set(p[0] for p in paires))
    pates = tuple(sorted(set(p[1] for p in paires)))
    if len(tailles) != 1:
        noms = ', '.join(TAILLES.get(t, (t, 0))[0] for t in tailles)
        return None, ('une seule ligne pour plusieurs tailles (%s) : on ne choisit '
                      'pas laquelle elle decrit' % noms)
    if tailles[0] not in TAILLES:
        return None, 'taille inconnue : %s' % tailles[0]
    if pates not in PATES:
        return None, 'pate non identifiee : %s' % ', '.join(pates)
    libelle, rang = TAILLES[tailles[0]]
    return (libelle, rang, PATES[pates]), None


def main():
    chemin = os.path.join(BRUT, 'dominos-nutrition.json')
    if not os.path.exists(chemin):
        print('capture introuvable :', chemin)
        return 1
    brut = json.load(io.open(chemin, encoding='utf-8'))

    retenus, ecartes = [], []
    for code, nom, classcode, lignes in brut['produits']:
        cat = categorie(classcode)
        # un produit a une ligne par taille et par pate ; on les prend toutes,
        # puis on verifie entre elles que les tailles grandissent bien
        gardees = []
        for dims, entier, cent in lignes:
            if dims:
                lu, motif = lis_dims(dims)
                if motif:
                    ecartes.append((nom, motif))
                    continue
                taille, rang, pate = lu
                titre = '%s (%s, %s)' % (nom, taille, pate)
            else:
                taille, rang, pate, titre = None, 0, None, nom
            poids, motif = controle(nom, entier, cent)
            if motif:
                ecartes.append((titre, motif))
                continue
            gardees.append(dict(nom=titre, cat=cat, pate=pate, rang=rang,
                                poids_controle=round(poids),
                                kcal=entier[0], prot=entier[1],
                                gluc=entier[2], lip=entier[3]))

        # une Large qui ne pese pas plus qu'une Medium, c'est leur tableau qui
        # recopie une taille sur l'autre. On garde la plus petite, qui est la
        # seule dont on soit sur.
        for pate in set(g['pate'] for g in gardees if g['pate']):
            suite = sorted((g for g in gardees if g['pate'] == pate),
                           key=lambda g: g['rang'])
            for precedent, suivant in zip(suite, suite[1:]):
                if suivant['poids_controle'] < precedent['poids_controle'] * CROISSANCE_MIN:
                    ecartes.append((suivant['nom'],
                                    'ne pese pas plus que la taille en dessous '
                                    '(%d g contre %d g)'
                                    % (suivant['poids_controle'], precedent['poids_controle'])))
                    gardees.remove(suivant)
        retenus.extend(gardees)

    sortie = [dict(nom=g['nom'], cat=g['cat'], kcal=g['kcal'], prot=g['prot'],
                   gluc=g['gluc'], lip=g['lip']) for g in retenus]
    io.open(os.path.join(DEST, 'dominos.json'), 'w', encoding='utf-8').write(
        json.dumps(sortie, ensure_ascii=False, indent=1))

    print("Domino's : %d lignes retenues" % len(retenus))
    for g in sorted(retenus, key=lambda g: -g['prot'] / max(g['kcal'], 1)):
        print('   %-14s %-44s %5d kcal %5.1f g prot  (controle : %4d g)'
              % (g['cat'], g['nom'][:44], g['kcal'], g['prot'], g['poids_controle']))
    print('--- ecartes : %d' % len(ecartes))
    for n, m in ecartes:
        print('   ! %-44s %s' % (n[:44], m))
    return 0


if __name__ == '__main__':
    sys.exit(main())
