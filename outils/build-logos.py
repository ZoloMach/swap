# -*- coding: utf-8 -*-
"""Les logos des enseignes, pris sur leurs propres sites.

Une liste de produits sans logos se lit mal : on ne sait pas d'un coup d'oeil
chez qui on est. Chaque enseigne sert deja son logo en icone de site - c'est
exactement ce qu'elle publie pour qu'on l'identifie. On prend la plus grande
icone declaree par la page (apple-touch-icon, puis les <link rel="icon">, puis
/favicon.ico), on la range dans logos/<cle>.png, et l'app la sert depuis le
projet : elle doit s'ouvrir sans reseau.

Les logos restent la propriete de leurs enseignes. Ils ne servent ici qu'a
dire de quel restaurant vient un produit.
"""
import io, json, os, re, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(os.path.dirname(HERE), 'logos')
UA = {'User-Agent': 'swap/1.0'}

SITES = {
    'mcdonalds': 'https://www.mcdonalds.fr/',
    'burgerking': 'https://www.burgerking.fr/',
    'kfc': 'https://www.kfc.fr/',
    'cojean': 'https://www.cojean.fr/',
    'briochedoree': 'https://www.briochedoree.fr/',
    'dayz': 'https://www.dayzfood.com/',
    'exki': 'https://www.exki.com/fr',
    'pokawa': 'https://pokawa.com/',
    'fiveguys': 'https://www.fiveguys.fr/',
    'starbucks': 'https://www.starbucks.fr/',
    'dominos': 'https://www.dominos.fr/',
    'subway': 'https://subwayfrance.fr/',
    'pret': 'https://www.pretamanger.fr/fr-FR/',
    'quick': 'https://www.quick.fr/',
    'classcroute': 'https://www.classcroute.com/',
    'pommedepain': 'https://www.pommedepain.fr/',
    'paul': 'https://www.paul.fr/',
    'liife': 'https://liife.fr/',
    'miecaline': 'https://www.lamiecaline.com/',
}


# Quelques sites construisent leur page en JavaScript : l'icone declaree dans
# le HTML y est minuscule (16 ou 32 px), illisible dans un rond de 40 px sur
# un ecran retina. Pour ceux-la, on nomme directement l'asset que le site sert
# deja, verifie a la main une fois. Toujours leur propre fichier, jamais une
# image reconstruite.
DIRECTS = {
    'dominos': 'https://www.dominos.fr/Content/Images/svg/dpe-logo.svg',
    'subway': 'https://subwayfrance.fr/apple-touch-icon.png',
    'mcdonalds': 'https://www.mcdonalds.fr/android-chrome-192x192.png',
}


def lis(url, binaire=False, essais=2):
    for i in range(essais):
        try:
            req = urllib.request.Request(url, headers=UA)
            d = urllib.request.urlopen(req, timeout=30).read()
            return d if binaire else d.decode('utf-8', 'replace')
        except Exception as e:
            if i == essais - 1:
                return None
    return None


def taille(balise):
    m = re.search(r'sizes=["\']?(\d+)x(\d+)', balise, re.I)
    return int(m.group(1)) if m else 0


def icones(html, base):
    """Les icones declarees par la page, de la plus grande a la plus petite."""
    sortie = []
    for balise in re.findall(r'<link[^>]+>', html, re.I):
        if not re.search(r'rel=["\']?[^"\'>]*\bicon\b', balise, re.I):
            continue
        m = re.search(r'href=["\']([^"\']+)', balise, re.I)
        if not m:
            continue
        url = urllib.parse.urljoin(base, m.group(1))
        poids = taille(balise)
        if re.search(r'apple-touch', balise, re.I):
            poids = max(poids, 180)
        if url.lower().endswith('.svg'):
            poids = max(poids, 512)      # un SVG est net a toutes les tailles
        sortie.append((poids, url))
    sortie.sort(reverse=True)
    vus, propres = set(), []
    for poids, url in sortie:
        if url in vus:
            continue
        vus.add(url)
        propres.append((poids, url))
    return propres


def extension(url, octets):
    if octets[:4] == b'\x89PNG':
        return '.png'
    if octets[:3] == b'\xff\xd8\xff':
        return '.jpg'
    if octets[:4] == b'RIFF' and octets[8:12] == b'WEBP':
        return '.webp'
    if octets[:5].lower().startswith(b'<?xml') or b'<svg' in octets[:400].lower():
        return '.svg'
    if octets[:4] == b'\x00\x00\x01\x00':
        return '.ico'
    return None


def main():
    if not os.path.isdir(DEST):
        os.makedirs(DEST)
    carte = {}
    for cle, site in sorted(SITES.items()):
        html = lis(site)
        pistes = [(999, DIRECTS[cle])] if cle in DIRECTS else []
        pistes += icones(html, site) if html else []
        pistes.append((0, urllib.parse.urljoin(site, '/favicon.ico')))
        gagnant = None
        for poids, url in pistes:
            d = lis(url, binaire=True)
            if not d or len(d) < 120:
                continue
            ext = extension(url, d)
            if not ext:
                continue
            chemin = os.path.join(DEST, cle + ext)
            with open(chemin, 'wb') as f:
                f.write(d)
            gagnant = (cle + ext, poids, len(d), url)
            break
        if gagnant:
            carte[cle] = gagnant[0]
            print('   %-12s %-18s %4s px  %6d o' % (cle, gagnant[0], gagnant[1] or '?',
                                                    gagnant[2]))
        else:
            print('   %-12s AUCUNE ICONE LISIBLE' % cle)
    io.open(os.path.join(DEST, 'logos.json'), 'w', encoding='utf-8').write(
        json.dumps(carte, ensure_ascii=False, indent=1))
    print('%d logos sur %d' % (len(carte), len(SITES)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
