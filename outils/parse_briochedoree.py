# -*- coding: utf-8 -*-
"""Brioche Doree - << INFORMATIONS NUTRITIONNELLES >>, le PDF de leur site.

Celui-ci est genereux : pour chaque produit il donne le poids de la portion,
puis chaque valeur deux fois, pour 100 g et pour la portion. Trois controles
independants en decoulent, et aucun n'est de nous :

  1. la colonne portion doit valoir la colonne 100 g multipliee par le poids.
     Les deux sont imprimees, elles doivent se repondre ;
  2. le rapport kJ / kcal doit tomber sur 4,184, la constante de conversion ;
  3. energie et macros doivent s'accorder en 4-4-9.

Quand l'un des trois echoue, la ligne saute : c'est que le tableau se
contredit, et on ne choisit pas laquelle de ses deux colonnes a raison.

Deux details d'ecriture du document :

  - un nom peut contenir des chiffres (<< 1/2 Pain pochon >>). On prend donc
    les dix-neuf derniers nombres de la ligne, pas les dix-neuf premiers ;
  - leurs boissons vegetales n'ont pas de portion, juste des tirets. Sans
    poids on ne sait pas ce qu'on boit, alors elles restent dehors.
"""
import io, json, os, re, sys
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
PDF = os.path.join(DEST, 'brut', 'briochedoree-nutrition.pdf')
SORTIE = os.path.join(DEST, 'briochedoree.json')

# Les familles du document -> la categorie de Swap.
FAMILLES = {
    u'SANDWICHS': 'sandwich',
    u'SALÉS': 'plat',
    u'SALADES': 'salade',
    u'PAINS': 'boulangerie',
    u'DESSERTS': 'dessert',
    u'VIENNOISERIES': 'boulangerie',
    u'BOISSONS CHAUDES': 'boisson',
    u'BOISSONS FROIDES': 'boisson',
}

NOMBRES = 19               # portion + neuf valeurs donnees deux fois
TOL_PORTION = 0.08         # accord entre la colonne 100 g et la colonne portion
TOL_KJ = 0.03              # rapport kJ / kcal contre 4,184
TOL_MACROS = 0.20          # energie contre les macros en 4-4-9
POIDS_MIN, POIDS_MAX = 20.0, 700.0
PETIT = 40.0               # en dessous, un ecart relatif ne veut rien dire


def nb(s):
    return float(s.replace(',', '.'))


def proche(a, b, tol):
    if a is None or b is None:
        return False
    if max(abs(a), abs(b)) < 1.0:
        return True
    return abs(a - b) <= tol * max(abs(a), abs(b))


def controle(poids, cent, portion):
    """None si la ligne tient debout, sinon le motif du rejet."""
    if not (POIDS_MIN <= poids <= POIDS_MAX):
        return u'portion invraisemblable : %g g' % poids

    # 1. les deux colonnes imprimees doivent se repondre
    for nom, c, p in zip(('calories', 'matières grasses', 'glucides',
                          'protéines'),
                         (cent['kcal'], cent['lip'], cent['gluc'], cent['prot']),
                         (portion['kcal'], portion['lip'], portion['gluc'],
                          portion['prot'])):
        attendu = c * poids / 100.0
        if attendu < PETIT and abs(attendu - p) <= 2.0:
            continue
        if not proche(attendu, p, TOL_PORTION):
            return (u'les deux colonnes se contredisent sur les %s : %.1f pour '
                    u'100 g fait %.1f par portion, le tableau dit %.1f'
                    % (nom, c, attendu, p))

    # 2. le rapport kJ / kcal
    if cent['kcal'] > 0:
        rapport = cent['kj'] / cent['kcal']
        if not proche(rapport, 4.184, TOL_KJ):
            return u'rapport kJ/kcal a %.2f au lieu de 4,184' % rapport

    # 3. energie contre macros
    attendu = 4 * cent['prot'] + 4 * cent['gluc'] + 9 * cent['lip']
    if cent['kcal'] >= PETIT and not proche(attendu, cent['kcal'], TOL_MACROS):
        return (u'énergie et macros a %.0f %% d\'écart (4-4-9)'
                % (abs(attendu - cent['kcal']) / cent['kcal'] * 100))
    return None


def main():
    if not os.path.exists(PDF):
        print(u'   fichier absent : %s' % PDF)
        return 1
    r = PdfReader(PDF)
    lignes = []
    for p in r.pages:
        lignes.extend((p.extract_text() or '').split('\n'))

    famille, retenus, ecartes = None, [], []
    for ligne in lignes:
        ligne = ligne.strip()
        if not ligne:
            continue
        nue = ligne.strip().rstrip()
        for f in FAMILLES:
            if nue.upper().startswith(f) and len(nue) < len(f) + 25 \
                    and not re.search(r'\d', nue):
                famille = FAMILLES[f]
                break
        if u'100 G PORTION' in ligne.upper():
            continue
        ch = re.findall(r'-?\d+(?:[.,]\d+)?', ligne)
        if len(ch) < NOMBRES:
            continue
        derniers = ch[-NOMBRES:]
        # le nom est ce qui precede le premier de ces nombres
        coupe = ligne
        for valeur in derniers:
            i = coupe.rfind(valeur)
        debut = ligne
        reste = ligne
        for valeur in reversed(derniers):
            j = reste.rfind(valeur)
            reste = reste[:j]
        nom = re.sub(r'\s+', ' ', reste).strip(' -')
        if not nom or famille is None:
            continue

        v = [nb(x) for x in derniers]
        poids = v[0]
        cent = dict(kcal=v[1], kj=v[3], lip=v[5], ags=v[7], gluc=v[9],
                    sucres=v[11], prot=v[13], sel=v[15], fibres=v[17])
        portion = dict(kcal=v[2], kj=v[4], lip=v[6], ags=v[8], gluc=v[10],
                       sucres=v[12], prot=v[14], sel=v[16], fibres=v[18])
        motif = controle(poids, cent, portion)
        if motif:
            ecartes.append((nom, motif))
            continue
        retenus.append(dict(nom=nom, cat=famille, poids=poids,
                            kcal=portion['kcal'], prot=portion['prot'],
                            gluc=portion['gluc'], lip=portion['lip']))

    vus, propres = set(), []
    for g in retenus:
        if g['nom'].lower() in vus:
            continue
        vus.add(g['nom'].lower())
        propres.append(g)

    with io.open(SORTIE, 'w', encoding='utf-8') as f:
        f.write(json.dumps(propres, ensure_ascii=False, indent=1))

    print(u'Brioche Dorée : %d lignes retenues, %d écartées'
          % (len(propres), len(ecartes)))
    for nom, motif in ecartes:
        print(u'   écartée — %s : %s' % (nom, motif))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
