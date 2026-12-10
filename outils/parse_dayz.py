# -*- coding: utf-8 -*-
"""Dayz - la carte de leur site de commande, 43 rue La Fayette, Paris 9e.

Dayz ecrit les macros dans la description de chaque plat, sur son propre site
de commande : << 481 kcal | 32g proteins | 55g carbs | 17g fats | 8g fibers >>.
C'est leur chiffre, pas une estimation, et c'est pour la portion vendue.

La page est un widget Square Online, montee par un script : on ne peut pas la
lire avec un simple telechargement. Le releve de sources/brut/dayz-carte.txt
est donc le texte que le navigateur affiche, copie tel quel, en-tete en haut
avec la date et l'adresse. Pour le remettre a jour : ouvrir
https://order.dayzfood.com/, copier le texte de la carte, remplacer le corps
du fichier, relancer ce script.

Ce que le releve ne dit pas : le poids des portions. Il n'est publie nulle
part, donc l'app n'affiche pas de poids pour Dayz - elle n'en invente pas.

Ce qui reste dehors :

  - les boissons de marque (Coca-cola, MAD, Jomo) : Dayz les revend, leurs
    valeurs sont celles du fabricant et ne sont pas sur cette carte ;
  - le << Build-your-own >> : une assiette composee par le client n'a pas de
    chiffre a elle ;
  - les sauces a 0,50 EUR : pas de tableau non plus.

Un seul controle, le meme qu'ailleurs : energie et macros doivent s'accorder
en 4-4-9. Quand l'ecart depasse 20 %, la ligne saute.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
RELEVE = os.path.join(DEST, 'brut', 'dayz-carte.txt')
SORTIE = os.path.join(DEST, 'dayz.json')

# Les rayons de la carte -> la categorie de Swap. Un rayon absent d'ici n'est
# pas publie : c'est le cas des boissons revendues et des sacs.
RAYONS = {
    u'Signature Plates': 'plat',
    u'Sweets': 'dessert',
    u'Just Sides': 'accompagnement',
}

TOL_MACROS = 0.20
PETIT = 40.0               # en dessous, 4-4-9 ne veut plus dire grand-chose

# << 343kcal | 26g proteins | 19g carbs | 16g fats >>, avec toutes les
# variantes d'ecriture du releve : espace ou non, protein ou proteins,
# virgule ou point decimal.
NOMBRE = r'(\d+(?:[.,]\d+)?)'
MACROS = re.compile(
    NOMBRE + r'\s*kcal\s*\|\s*' +
    NOMBRE + r'\s*g\s*prot[eé]ins?\s*\|\s*' +
    NOMBRE + r'\s*g\s*carbs\s*\|\s*' +
    NOMBRE + r'\s*g\s*fats', re.I)

PRIX = re.compile(r'^\s*\d+[.,]\d{2}\s*€\s*$')
ETATS = (u'Rupture de stock', u'Stock faible', u'Disponible entre',
         u'Articles disponibles', u'Tous les articles')


def nombre(t):
    return float(t.replace(',', '.'))


def controle(kcal, prot, gluc, lip):
    """(motif du refus) ou None."""
    if kcal <= 0:
        return 'pas d energie'
    attendu = 4 * prot + 4 * gluc + 9 * lip
    if kcal >= PETIT and attendu > 0:
        ecart = abs(attendu - kcal) / kcal
        if ecart > TOL_MACROS:
            return 'energie et macros a %.0f %% d ecart (4-4-9)' % (ecart * 100)
    return None


def lis_releve():
    """Les lignes utiles du releve, en-tete du fichier enlevee."""
    lignes = io.open(RELEVE, encoding='utf-8').read().split('\n')
    depart = 0
    for i, l in enumerate(lignes):
        if l.strip() in RAYONS:
            depart = i
            break
    return [l.strip() for l in lignes[depart:]]


def main():
    if not os.path.exists(RELEVE):
        print('releve introuvable : %s' % RELEVE)
        return 1
    lignes = lis_releve()

    retenus, ecartes = [], []
    rayon = None
    dernier_nom = None          # le nom est la ligne pleine d'avant les macros
    en_attente = None           # le prix est la ligne qui suit les macros
    vus = set()
    for ligne in lignes:
        if not ligne:
            continue
        if PRIX.match(ligne):
            if en_attente is not None:
                en_attente['prix'] = nombre(ligne.replace(u'€', '').strip())
                en_attente = None
            continue
        if ligne in RAYONS or ligne in (u'Build-your-own Plate', u'Soft drinks',
                                        u'Homemade functional drinks',
                                        u'Coffee / tea', u'Sacs & couverts'):
            rayon = RAYONS.get(ligne)
            dernier_nom, en_attente = None, None
            continue
        if ligne.startswith(ETATS):
            continue

        m = MACROS.search(ligne)
        if not m:
            dernier_nom = ligne
            continue
        if rayon is None or not dernier_nom:
            continue

        kcal, prot, gluc, lip = [nombre(x) for x in m.groups()]
        motif = controle(kcal, prot, gluc, lip)
        if motif:
            ecartes.append((dernier_nom, motif))
            dernier_nom = None
            continue
        cle = dernier_nom.lower()
        if cle not in vus:
            vus.add(cle)
            produit = dict(nom=dernier_nom, cat=rayon, kcal=kcal,
                           prot=prot, gluc=gluc, lip=lip, prix=None)
            retenus.append(produit)
            en_attente = produit
        dernier_nom = None

    io.open(SORTIE, 'w', encoding='utf-8').write(
        json.dumps(retenus, ensure_ascii=False, indent=1))
    print('Dayz : %d produits retenus, %d ecartes' % (len(retenus), len(ecartes)))
    for cat in sorted(set(p['cat'] for p in retenus)):
        print('   %-16s %d' % (cat, sum(1 for p in retenus if p['cat'] == cat)))
    for nom, motif in ecartes:
        print('   ECARTE  %-40s %s' % (nom[:40], motif))
    return 0


if __name__ == '__main__':
    sys.exit(main())
