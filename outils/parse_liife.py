# -*- coding: utf-8 -*-
"""La carte de Liife, lue sur liife.fr.

Liife est un restaurant parisien unique, rue des Petits Carreaux, dans le 2e.
C'est le seul endroit trouve a Paris qui publie, plat par plat, les calories,
les trois macros ET le prix, sur sa propre page. La carte ecrit ses chiffres
dans cet ordre :

    Kcal 479  G 25g  P 26g  L 32g  F 1g

G pour glucides, P pour proteines, L pour lipides, F pour fibres. L'ordre est
verifie par le recoupement 4-4-9 : la salade annoncee « hyper proteinee » a
bien ses 57 g sur la lettre P, et pas sur la lettre G.

La page range chaque plat dans ses propres balises : un bloc pour le nom et le
prix, un pour le regime, un pour la description, un pour les chiffres. On lit
donc bloc par bloc, et pas en aplatissant la page : c'est ce qui evite de
coller le titre de rubrique au nom du plat (« SANDWICHS GRILLED CHEESE »).

Comme Pokawa, Liife ne publie pas le poids de la portion. On ne l'invente pas.
Le seul controle possible est donc l'accord entre l'energie et les macros, et
il est applique strictement : un plat qui ne passe pas n'entre pas. Le GRANOLA
BOWL affiche « kcal 4319 » quand ses macros en donnent 316 : c'est une
coquille de leur cote. Swap ne la corrige pas et ne la publie pas non plus.
"""
import io, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, 'sources')
BRUT = os.path.join(DEST, 'brut')
PAGE = 'https://liife.fr/menu/'
COPIE = os.path.join(BRUT, 'liife-menu.html')
SORTIE = os.path.join(DEST, 'liife.json')
UA = {'User-Agent': 'Mozilla/5.0 (compatible; swap/1.0)'}

TOL_MACROS = 0.20
BALISE = chr(1)

# « Kcal 479 G 25g P 26g L 32g F 1g ». La page ecrit parfois « Kcal 603g » :
# le g est de trop, le nombre reste des calories. Et quand une ligne de carte
# sert deux variantes, chaque bloc de chiffres s'annonce par son mot :
# « SALMON Kcal 593 ... », « CHICKEN Kcal 543 ... ».
BLOC = re.compile(
    r"^(?:([A-ZÀ-ÜŒ]{3,20})\s+)?k?cal\s*(\d+)\s*g?\s*G\s*([\d.,]+)\s*g"
    r"\s*P\s*([\d.,]+)\s*g\s*L\s*([\d.,]+)\s*g(?:\s*F\s*([\d.,]+)\s*g)?$", re.I)

# « SCRAMBLED EGGS "MOUILLETTES" 10€ » : le nom et son prix, dans le meme bloc.
NOM_PRIX = re.compile(r'^(.{2,70}?)\s*(\d+(?:[,.]\d+)?)\s*€$')
# Un nom sans prix affiche : la page en laisse passer (« BADASS »).
CAPITALES = re.compile(r"^[A-ZÀ-ÜŒ][A-ZÀ-ÜŒ'’&0-9 .\-]{2,45}$")
REGIMES = re.compile(r'^(VEGGIE|VEGAN|SANS GLUTEN)(\s*/\s*(VEGGIE|VEGAN|SANS GLUTEN))?$', re.I)
SUPPLEMENT = re.compile(r'^\+')

ENTITES = [('&rsquo;', '’'), ('&#8217;', '’'), ('&amp;', '&'), ('&nbsp;', ' '),
           ('&eacute;', 'é'), ('&egrave;', 'è'), ('&agrave;', 'à'),
           ('&ccedil;', 'ç'), ('&ocirc;', 'ô'), ('&icirc;', 'î'),
           ('&#039;', '’'), ('&laquo;', '«'), ('&raquo;', '»'),
           ('&oelig;', 'œ'), ('&#8211;', '-')]

def nombre(x):
    return float(x.replace(',', '.'))


def charge(rafraichir):
    if not rafraichir and os.path.exists(COPIE):
        return io.open(COPIE, encoding='utf-8', errors='replace').read()
    req = urllib.request.Request(PAGE, headers=UA)
    h = urllib.request.urlopen(req, timeout=40).read().decode('utf-8', 'replace')
    if not os.path.isdir(BRUT):
        os.makedirs(BRUT)
    io.open(COPIE, 'w', encoding='utf-8').write(h)
    print('carte relevee le %s : %d octets' % (time.strftime('%Y-%m-%d'), len(h)))
    return h


def blocs(h):
    """La page, decoupee en blocs de texte, dans l'ordre ou elle les ecrit."""
    t = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', h)
    t = re.sub(r'<[^>]+>', BALISE, t)
    for a, b in ENTITES:
        t = t.replace(a, b)
    out = []
    for x in t.split(BALISE):
        x = re.sub(r'\s+', ' ', x).strip()
        if x:
            out.append(x)
    return out


def accorde(kcal, prot, lip, gluc):
    """L'energie annoncee doit s'accorder avec les macros (4-4-9)."""
    calcul = prot * 4 + gluc * 4 + lip * 9
    if calcul <= 0:
        return False, 'macros vides'
    ecart = abs(calcul - kcal) / float(kcal)
    return ecart <= TOL_MACROS, '%d kcal annonces, %d calcules (%.0f %%)' % (
        kcal, round(calcul), 100 * ecart)


def entete(bs, i):
    """Le nom, le prix et la description du plat dont les chiffres sont en i.

    On remonte les blocs jusqu'aux chiffres du plat precedent. Un bloc qui
    porte un prix donne le nom : c'est la forme normale, et elle gagne sur
    tout le reste, parce que la page glisse parfois des capitales entre le nom
    et la description (« IMAGINÉ AVEC », « STUDIO DE FITNESS PARISIEN. »).
    Faute de prix affiche, on se rabat sur le titre en capitales le plus
    proche, et le prix reste vide : on ne l'invente pas.
    """
    desc, capitales = '', None
    for j in range(i - 1, max(-1, i - 8), -1):
        b = bs[j]
        if BLOC.match(b) or SUPPLEMENT.match(b):
            break
        m = NOM_PRIX.match(b)
        if m:
            return m.group(1).strip(' .-'), nombre(m.group(2)), desc
        if REGIMES.match(b):
            continue
        if CAPITALES.match(b) and capitales is None:
            capitales = b.strip(' .')
        elif len(b) > 25 and not desc:
            desc = b
    return capitales, None, desc


def lis(h):
    bs = blocs(h)
    plats, rejets, vus = [], [], set()
    titre, prix_titre, desc_titre = '', None, ''
    for i, b in enumerate(bs):
        m = BLOC.match(b)
        if not m:
            continue
        nom, prix, desc = entete(bs, i)
        if nom:
            titre, prix_titre, desc_titre = nom, prix, desc
        elif m.group(1) and titre:
            # Deux blocs de chiffres a la suite sous un seul titre : la
            # deuxieme variante n'a plus rien devant elle, c'est son mot en
            # capitales qui dit de laquelle il s'agit.
            nom, prix, desc = titre, prix_titre, desc_titre
        if not nom:
            rejets.append(('?', 'pas de nom lisible avant les chiffres'))
            continue
        # « CHICKEN Kcal 543 » apres « SALMON WAFFLE / CHICKEN WAFFLE » :
        # ce bloc-la ne parle que d'une moitie du titre.
        variante = m.group(1)
        if variante and '/' in nom:
            for part in nom.split('/'):
                if variante in part:
                    nom = part.strip()
                    break
        kcal = nombre(m.group(2))
        gluc, prot, lip = nombre(m.group(3)), nombre(m.group(4)), nombre(m.group(5))
        ok, dit = accorde(kcal, prot, lip, gluc)
        if not ok:
            rejets.append((nom, dit))
            continue
        if nom in vus:
            rejets.append((nom, 'deja lu, doublon ecarte'))
            continue
        vus.add(nom)
        plats.append(dict(nom=nom, desc=desc[:300], kcal=kcal, prot=prot,
                          lip=lip, gluc=gluc, prix=prix))
    return plats, rejets


def main():
    h = charge('--local' not in sys.argv)
    plats, rejets = lis(h)
    io.open(SORTIE, 'w', encoding='utf-8').write(
        json.dumps(plats, ensure_ascii=False, indent=1))
    print('%d plats retenus, %d avec leur prix'
          % (len(plats), sum(1 for p in plats if p['prix'])))
    for nom, dit in rejets:
        print('  ecarte : %s (%s)' % (nom, dit))


if __name__ == '__main__':
    main()
