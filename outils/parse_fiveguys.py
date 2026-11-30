# -*- coding: utf-8 -*-
"""Five Guys France - guide nutritionnel officiel (PDF du site).

Le PDF coupe des nombres en deux au milieu : « 777 18 7 » veut dire 777 kJ et
187 kcal, pas 777, 18 et 7. On ne devine pas ou recoller. On essaie tous les
recollages possibles et on ne garde que celui ou les deux controles tombent
juste en meme temps :

  - le rapport kJ / kcal doit valoir 4,184, la conversion reglementaire ;
  - l'energie doit se retrouver dans les macros (4-4-9).

Si aucun recollage ne passe les deux, la ligne est ecartee. Une ligne mal lue
vaut moins que pas de ligne du tout.
"""
import io, itertools, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')

KJ_PAR_KCAL = 4.184
TOL_ENERGIE = 0.03      # 3 % sur la conversion kJ / kcal, qui est une constante
TOL_MACROS = 0.18       # 18 % sur le recoupement 4-4-9, qui tolere les arrondis

# Les colonnes du tableau, dans l'ordre du PDF.
COLONNES = ['kj', 'kcal', 'lip', 'sat', 'gluc', 'sucres', 'fibres', 'prot', 'sel']

# Le PDF rend les noms avec des espaces au milieu des mots. On les supprime
# tous, puis on redonne le nom lisible. Les chiffres, eux, viennent du tableau.
NOMS = {
    'bacon': 'Bacon (1 tranche)',
    'steakdeboeuf': 'Steak de boeuf (1 galette)',
    'hotdog': 'Hot Dog (la saucisse)',
    'painahamburger': 'Pain a hamburger',
    'painahotdog': 'Pain a Hot Dog',
    'hamburger': 'Hamburger',
    'littlehamburger': 'Little Hamburger',
    'cheeseburger': 'Cheeseburger',
    'littlecheeseburger': 'Little Cheeseburger',
    'baconburger': 'Bacon Burger',
    'littlebaconburger': 'Little Bacon Burger',
    'baconcheeseburger': 'Bacon Cheeseburger',
    'littlebaconcheeseburger': 'Little Bacon Cheeseburger',
    'mini': 'Frites Mini',
    'petite': 'Frites Petite',
    'moyenne': 'Frites Moyenne',
    'grande': 'Frites Grande',
    'loadedfries': 'Loaded Fries',
    'loadedcajunfries': 'Loaded Cajun Fries',
    'arachidesenvracsanscoquille': 'Arachides en vrac',
    'allbeefhotdog': 'All Beef Hot Dog',
    'cheesedog': 'Cheese Dog',
    'bacondog': 'Bacon Dog',
    'baconcheesedog': 'Bacon Cheese Dog',
    'veggiesandwich': 'Veggie Sandwich',
    'grilledcheese': 'Grilled Cheese',
    'blt': 'BLT',
    'cheeseveggiesandwich': 'Cheese Veggie Sandwich',
    'oeufs': 'Oeuf',
    'fromagespasteurise': 'Fromage (1 tranche)',
    'basedumilkshakefiveguys': 'Base du Milkshake',
    'fiveguysmilkshakebaselittle': 'Base du Milkshake, Little',
}


def sansaccents(s):
    for a, b in (('à', 'a'), ('é', 'e'), ('è', 'e'), ('ê', 'e'),
                 ('î', 'i'), ('ô', 'o'), ('û', 'u'), ('ç', 'c')):
        s = s.replace(a, b)
    return s


def cle(nom_brut):
    return re.sub(r'[^a-z0-9]', '', sansaccents(nom_brut.lower()))


def groupements(jetons, combien):
    """Toutes les facons de recoller des jetons voisins pour obtenir `combien`
    valeurs, sans jamais changer leur ordre."""
    n = len(jetons)
    if n < combien:
        return
    for coupes in itertools.combinations(range(1, n), combien - 1):
        bornes = (0,) + coupes + (n,)
        bloc = []
        ok = True
        for i in range(combien):
            morceaux = jetons[bornes[i]:bornes[i + 1]]
            if len(morceaux) > 1 and any('.' in m for m in morceaux[:-1]):
                ok = False
                break
            bloc.append(''.join(morceaux))
        if ok:
            yield bloc


def essai(valeurs):
    """Renvoie un score d'erreur, ou None si le recollage est incoherent."""
    try:
        v = [float(x) for x in valeurs]
    except ValueError:
        return None
    d = dict(zip(COLONNES, v))
    if d['kcal'] <= 0 or d['kj'] <= 0:
        return None

    attendu_kj = d['kcal'] * KJ_PAR_KCAL
    err_e = abs(attendu_kj - d['kj']) / attendu_kj
    if err_e > TOL_ENERGIE:
        return None

    attendu_kcal = 4 * d['prot'] + 4 * d['gluc'] + 9 * d['lip']
    if attendu_kcal <= 0:
        return None
    err_m = abs(attendu_kcal - d['kcal']) / d['kcal']
    if err_m > TOL_MACROS:
        return None

    # les sous-totaux ne peuvent pas depasser leur total
    if d['sat'] > d['lip'] + 0.5 or d['sucres'] > d['gluc'] + 0.5:
        return None

    return err_e + err_m, d


def lis_ligne(ligne):
    nums = re.findall(r'\d+(?:[.,]\s?\d+)?', ligne)
    if len(nums) < len(COLONNES):
        return None, None
    debut = ligne.find(nums[0])
    nom = cle(ligne[:debut])
    jetons = [x.replace(' ', '').replace(',', '.') for x in nums]
    return nom, jetons


def main():
    chemin = os.path.join(BRUT, 'fiveguys-nutrition.pdf')
    if not os.path.exists(chemin):
        print('PDF introuvable :', chemin)
        return 1

    from pypdf import PdfReader
    reader = PdfReader(chemin)

    retenus, ecartes, inconnus = [], [], []
    vus = set()
    for page in reader.pages:
        texte = page.extract_text(extraction_mode='layout') or ''
        for ligne in texte.split('\n'):
            if not ligne.strip():
                continue
            nom, jetons = lis_ligne(ligne)
            if not nom or not jetons:
                continue
            if nom not in NOMS:
                if len(nom) > 3:
                    inconnus.append(nom)
                continue
            if nom in vus:
                continue

            # Chaque ligne porte deux tableaux cote a cote, par portion puis
            # pour 100 g. Seul le premier nous interesse : on ne lit donc que
            # le debut de la ligne, en allongeant jusqu a ce que ca tombe juste.
            meilleur = None
            for k in range(len(COLONNES), min(len(jetons), len(COLONNES) + 5) + 1):
                for bloc in groupements(jetons[:k], len(COLONNES)):
                    r = essai(bloc)
                    if r and (meilleur is None or r[0] < meilleur[0]):
                        meilleur = r
                if meilleur:
                    break
            if not meilleur:
                ecartes.append((NOMS[nom], ' '.join(jetons)))
                continue

            vus.add(nom)
            d = meilleur[1]
            retenus.append(dict(nom=NOMS[nom], kcal=round(d['kcal'], 1),
                                prot=round(d['prot'], 1), gluc=round(d['gluc'], 1),
                                lip=round(d['lip'], 1)))

    io.open(os.path.join(DEST, 'fiveguys.json'), 'w', encoding='utf-8').write(
        json.dumps(retenus, ensure_ascii=False, indent=1))

    print('Five Guys : %d produits retenus' % len(retenus))
    for p in retenus:
        print('   %-32s %5.0f kcal  %5.1f g prot' % (p['nom'], p['kcal'], p['prot']))
    print('--- ecartes, aucun recollage coherent : %d' % len(ecartes))
    for e in ecartes:
        print('   !', e[0], '|', e[1])
    if inconnus:
        print('--- lignes chiffrees sans nom connu : %d (a ajouter dans NOMS si utile)'
              % len(set(inconnus)))
        for n in sorted(set(inconnus))[:20]:
            print('   ?', n[:52])
    return 0


if __name__ == '__main__':
    sys.exit(main())
