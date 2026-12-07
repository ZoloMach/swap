# -*- coding: utf-8 -*-
"""La carte Pokawa, lue sur pokawa.com.

L'ancienne version lisait un fichier HTML que quelqu'un avait enregistre a la
main : personne ne pouvait la rejouer, et la carte vieillissait sans qu'on le
sache. Celle-ci va chercher la page elle-meme et garde une copie datee dans
sources/brut, pour qu'on puisse toujours montrer d'ou vient un chiffre.

Pokawa publie quatre chiffres par recette, dans cet ordre : calories,
proteines, lipides, glucides. Il ne publie pas le poids de la portion, mais il
dit sur quoi les chiffres sont calcules : la taille MED, base riz vinaigre
avec mangue. C'est ecrit dans la source de l'app, parce qu'un meme poke en
taille L n'aura pas ces chiffres-la.

Les garde-fous sont ceux de partout : l'energie doit s'accorder avec les
macros en 4-4-9. Chez Pokawa c'est le seul controle possible, faute de poids,
alors il est applique strictement.
"""
import io, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
PAGE = 'https://pokawa.com/notre-carte/'
COPIE = os.path.join(BRUT, 'pokawa-carte.html')
UA = {'User-Agent': 'Mozilla/5.0 (compatible; swap/1.0)'}

TOL_MACROS = 0.20
LONGUEUR_NOM = 70        # au-dela, ce n'est plus un nom de recette

# Un bloc de chiffres, dans l'ordre ou la page les ecrit.
# Entre deux textes, la page empile balises, tabulations et retours a la
# ligne : pour la lecture, tout cela n'est qu'un seul separateur.
BALISE = chr(1)          # la marque qu'on met a la place des balises
SEP = r'[\s' + BALISE + ']+'
NOMBRES = re.compile(
    r'(\d+)' + SEP + r'CALORIES' + SEP + r'([\d.,]+)\s*g' + SEP + r'PROT[EÉ]INES'
    + SEP + r'([\d.,]+)\s*g' + SEP + r'LIPIDES'
    + SEP + r'([\d.,]+)\s*g' + SEP + r'GLUCIDES',
    re.I)

ENTITES = [('&amp;', '&'), ('&#8217;', "'"), ('&rsquo;', "'"), ('&nbsp;', ' '),
           ('&eacute;', 'é'), ('&egrave;', 'è'), ('&agrave;', 'à'),
           ('&ocirc;', 'ô'), ('&ccedil;', 'ç'), ('&icirc;', 'î'), ('&#039;', "'")]

def nombre(x):
    return float(x.replace(',', '.'))


def charge(rafraichir):
    if not rafraichir and os.path.exists(COPIE):
        return io.open(COPIE, encoding='utf-8', errors='replace').read()
    req = urllib.request.Request(PAGE, headers=UA)
    h = urllib.request.urlopen(req, timeout=40).read().decode('utf-8', 'replace')
    io.open(COPIE, 'w', encoding='utf-8').write(h)
    print('carte relevee le %s : %d octets' % (time.strftime('%Y-%m-%d'), len(h)))
    return h


def accorde(kcal, prot, lip, gluc):
    """Le 4-4-9 : (ecart relatif) ou None si un chiffre manque."""
    if None in (kcal, prot, lip, gluc) or not kcal:
        return None
    return abs((4 * prot + 4 * gluc + 9 * lip) - kcal) / kcal


def main():
    h = charge('--rafraichir' in sys.argv or not os.path.exists(COPIE))
    plat = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', h, flags=re.S | re.I)
    plat = re.sub(r'<[^>]+>', '\x01', plat)
    for a, b in ENTITES:
        plat = plat.replace(a, b)

    retenus, ecartes = [], []
    vus = set()
    for m in NOMBRES.finditer(plat):
        kcal, prot, lip, gluc = (nombre(m.group(i)) for i in (1, 2, 3, 4))

        # La page ecrit toujours la meme chose dans le meme ordre : le nom de
        # la recette, sa composition, puis les quatre chiffres. On prend donc
        # les deux textes qui precedent, sans chercher plus loin - une recette
        # dont le nom ressemble a un intitule de rubrique (SMART POKE FALAFELS
        # sous la rubrique SMART POKES) reste une recette.
        avant = [re.sub(r'\s+', ' ', t).strip() for t in plat[:m.start()].split(BALISE)]
        avant = [t for t in avant if len(t) > 2 and '{' not in t and '//' not in t]
        deux = avant[-2:]
        if len(deux) == 2 and len(deux[0]) <= LONGUEUR_NOM:
            nom, desc = deux[0], deux[1]
        elif deux:
            nom, desc = deux[-1], None
        else:
            nom = desc = None
        if not nom or len(nom) > LONGUEUR_NOM:
            ecartes.append((nom or '(sans nom)', 'pas de nom lisible avant les chiffres'))
            continue

        e = accorde(kcal, prot, lip, gluc)
        if e is not None and e > TOL_MACROS:
            ecartes.append((nom, 'energie et macros a %.0f %% d ecart (4-4-9)' % (e * 100)))
            continue
        cle = (nom.lower(), kcal, prot)
        if cle in vus:          # la page repete la carte en version mobile
            continue
        vus.add(cle)
        retenus.append(dict(nom=nom, desc=desc, kcal=kcal, prot=prot,
                            lip=lip, gluc=gluc))

    io.open(os.path.join(DEST, 'pokawa.json'), 'w', encoding='utf-8').write(
        json.dumps(retenus, ensure_ascii=False, indent=1))
    print('%d recettes retenues, %d ecartees' % (len(retenus), len(ecartes)))
    for n, motif in ecartes[:10]:
        print('   ECARTE  %-44s %s' % (n[:44], motif))
    return 0


if __name__ == '__main__':
    sys.exit(main())
