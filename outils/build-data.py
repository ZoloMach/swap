# -*- coding: utf-8 -*-
"""Fusionne toutes les sources verifiees en data.js.

Chaque source a deja passe son propre controle de coherence dans son parseur.
Ici on fait la derniere passe commune :
  - un identifiant stable par produit,
  - une categorie,
  - le recoupement energie / macros (4-4-9) en garde-fou final,
  - le rejet de tout produit sans kcal ou sans proteines.
Rien n'est estime : un produit qui ne passe pas est ecarte, jamais corrige.
"""
import html, io, json, os, re, sys, unicodedata
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sources')
OUT = os.path.join(os.path.dirname(HERE), 'data.js')
AUJ = '2026-12-01'

SOURCES = {
    'mcdonalds': dict(
        enseigne="McDonald's", niveau='officiel',
        document=u"Brochure nutritionnelle McDonald's France, édition 2026,"
                 u" celle que mcdonalds.fr met en lien ; les noms et les rayons"
                 u" viennent des pages produits du même site",
        url='https://www.mcdonalds.fr', verifie_le='2026-12-10',
        controle=u"Trois contrôles avant publication : les kcal pour 100 g fois"
                 u" le poids de la portion doivent retomber sur les kcal par"
                 u" produit, les kJ doivent valoir 4,184 fois les kcal, et"
                 u" 4-4-9 sur les macros doit refaire les calories. Dans ces"
                 u" tableaux trois produits partagent la même colonne"
                 u" d'étiquettes : c'est le contrôle du poids qui prouve quel"
                 u" chiffre va à quel produit. Les titres, eux, sont écrits en"
                 u" capitales sur trois colonnes que l'extraction mélange, donc"
                 u" le nom vient du site et un produit n'est publié que si les"
                 u" deux documents se reconnaissent sans hésitation. 149"
                 u" colonnes lues, 49 produits publiés : le reste est écarté"
                 u" plutôt que deviné"),
    'burgerking': dict(
        enseigne='Burger King', niveau='officiel',
        document=u'Fiches produit burgerking.fr, tableau "Valeurs nutritionnelles"'
                 u' et bloc "Allergènes" de la même page',
        url='https://www.burgerking.fr', verifie_le=AUJ,
        controle=u"données structurées de la page recoupées avec le tableau affiché."
                 u" Les allergènes sont ceux que Burger King déclare dans la recette ;"
                 u" sa liste séparée de traces éventuelles n'est pas reprise, elle dit"
                 u" le risque de la cuisine, pas le produit"),
    'kfc': dict(
        enseigne='KFC', niveau='officiel',  # table servie par leur carte
        document='Table nutritionnelle complete servie par la carte kfc.fr,'
                 ' pour 100 g et par portion',
        url='https://www.kfc.fr/notre-carte', verifie_le=AUJ,
        controle="les calories, les proteines, les glucides et les lipides doivent tous"
                 " donner le meme poids de portion (8 %), rapport kJ/kcal a 4,184 sur les"
                 " deux colonnes, recoupement energie/macros (4-4-9), et un grand format"
                 " doit peser plus que le petit qu il contient"),
    'briochedoree': dict(
        enseigne='Brioche Dorée', niveau='officiel',
        document='PDF "INFORMATIONS NUTRITIONNELLES" de briochedoree.fr'
                 ' (edition octobre 2026) ; allergenes tires de leur "Guide des'
                 ' allergenes" gamme automne-hiver 2026, mis a jour le'
                 ' 16/09/2026',
        url='https://www.briochedoree.fr/nos-sandwichs',
        verifie_le='2026-12-09',
        controle="leur tableau imprime chaque valeur deux fois, pour 100 g et"
                 " par portion : les deux colonnes doivent se repondre (8 %)."
                 " S y ajoutent le rapport kJ/kcal a 4,184 et le recoupement"
                 " energie/macros (4-4-9). Cote allergenes, la grille est lue"
                 " a la position de chaque croix, pas au comptage des espaces,"
                 " et une croix qui ne tombe pas sur une colonne arrete la"
                 " lecture. Le guide ne marque que les ingredients"
                 " volontairement incorpores : aucune trace n est publiee"),
    'cojean': dict(
        enseigne='Cojean', niveau='officiel',
        document='Fiches produit cojean.fr, tableau pour 100 g et par portion ;'
                 ' allergenes tires de leur PDF "ALLERGENES & VALEURS'
                 ' NUTRITIONNELLES - Produits", edition hiver 2026',
        url='https://www.cojean.fr', verifie_le=AUJ,
        controle="colonne portion recoupee avec colonne 100 g x poids. Cote"
                 " allergenes, cojean les ecrit en toutes lettres : un mot hors"
                 " du vocabulaire connu arrete la lecture plutot que de laisser"
                 " passer un allergene"),
    'exki': dict(
        enseigne='EXKi', niveau='officiel',
        document='Fiches produit exki.com, valeurs macro-nutritionnelles',
        url='https://www.exki.com/fr/menu', verifie_le=AUJ,
        controle="colonne total recoupee avec colonne 100 g x poids net"),
    'fiveguys': dict(
        enseigne='Five Guys', niveau='officiel',
        document='Guide nutritionnel Five Guys France (PDF du site), edition'
                 ' 2026-09-22 ; allergenes tires de la grille du meme document',
        url='https://www.fiveguys.fr/informations-nutritionnelles-et-allergies/', verifie_le=AUJ,
        controle="rapport kJ/kcal a 4,184 et recoupement energie/macros (4-4-9)."
                 " Cote allergenes, la grille distingue trois marques : seule"
                 " << contient un allergene >> est publiee, pas celles qui"
                 " parlent des methodes de fabrication et de cuisson. Five Guys"
                 " monte ses burgers a la commande et laisse leurs lignes vides :"
                 " rien n'est recompose a partir des composants"),
    'subway': dict(
        enseigne='Subway', niveau='partiel',
        document='Affiche "Informations nutritionnelles et allergenes" Subway France'
                 ' (PDF du site), edition novembre 2026',
        url='https://subwayfrance.fr/notre-demarche-qualite-et-nutrition', verifie_le=AUJ,
        controle="Subway ne publie que les calories : aucune proteine, donc jamais"
                 " conseille comme alternative. L'affiche est relue par les coordonnees"
                 " de chaque morceau de texte, et chaque chiffre doit trouver son nom"
                 " ou rien n'est publie. Les SUB 30 cm viennent de leur propre consigne"
                 " ecrite sur l'affiche : doubler les kcal du SUB 15 cm"),
    'dominos': dict(
        enseigne="Domino's Pizza", niveau='officiel',
        document="Carte de l'app de commande, volet \"Infos nutritionnelles & allergenes\""
                 " (magasin Paris 2, valeurs relevees le 2026-11-30, allergenes le"
                 " 2026-12-09)",
        url='https://commande.dominos.fr', verifie_le=AUJ,
        controle="les deux tableaux de Domino's (produit entier et pour 100 g) doivent"
                 " donner le meme poids par les calories, les proteines, les glucides"
                 " et les lipides ; une ligne servie a plusieurs tailles a la fois est"
                 " ecartee, et une Large doit peser plus qu'une Medium."
                 " Cote allergenes, l'API ne declare qu'un niveau, \"Contains\" :"
                 " la capture s'arrete si un autre apparait, et une liste vide"
                 " n'est pas publiee comme \"aucun allergene\", parce que c'est"
                 " une absence de reponse et pas une declaration"),
    'starbucks': dict(
        enseigne='Starbucks', niveau='officiel',
        document=u'Brochure « Food Nutritional Information » Starbucks France'
                 u' (Holiday 2026) pour la nourriture, carte starbucks.fr pour les'
                 u' boissons, et le document « Informations allergènes food » pour les'
                 u' allergènes',
        url='https://www.starbucks.fr/menu', verifie_le=AUJ,
        controle=u'nourriture : valeurs /100 g x poids de portion publié, rapport kJ/kcal'
                 u' à 4,184 et recoupement énergie/macros (4-4-9). Boissons : leur tableau'
                 u' est lu de deux façons, directe et décalée d’un cran, et une seule doit'
                 u' tenir ; dans une famille, un grand gobelet ne peut pas faire moins de'
                 u' calories qu’un petit. Les allergènes ne sont pas écrits en toutes'
                 u' lettres : leur document est une grille dessinée, lue case par case,'
                 u' où une coche dit que l’allergène est dans la recette. Les traces'
                 u' éventuelles ne sont pas reprises. Les boissons préparées au comptoir'
                 u' ont leur propre grille, dont les en-têtes sortent illisibles : elles'
                 u' restent sans allergènes plutôt qu’avec une colonne devinée'),
    'pokawa': dict(
        enseigne='Pokawa', niveau='officiel',
        document=u'Carte pokawa.com, calories et macros par recette'
                 u' (relevée sur la page, pas recopiée à la main) ; allergènes'
                 u' tirés de leur « Tableau des allergènes France », version du'
                 u' 26/08/2026',
        url='https://pokawa.com/notre-carte/', verifie_le=AUJ,
        controle=u"énergie recoupée avec les macros (4-4-9). Pokawa ne publie pas le"
                 u" poids de la portion, mais il dit sur quoi il calcule : taille MED, base"
                 u" riz vinaigré avec mangue. Une autre base, une autre taille, et ces"
                 u" chiffres-là ne sont plus les bons. Côté allergènes, seules les croix"
                 u" du tableau sont publiées : la phrase de traces en tête du document"
                 u" vaut pour tout le menu et ne dit pas ce que contient une recette"),
    'dayz': dict(
        enseigne='Dayz', niveau='officiel',
        document=u'Carte du site de commande order.dayzfood.com : kcal,'
                 u' protéines, glucides, lipides et fibres écrits par Dayz dans'
                 u' la description de chaque plat',
        url='https://order.dayzfood.com/', verifie_le='2026-12-10',
        controle=u"les macros sont celles de la portion vendue, recoupées en"
                 u" 4-4-9 ; un plat qui n'y passe pas n'entre pas. Dayz ne"
                 u" publie pas le poids des portions, donc Swap n'en affiche"
                 u" pas. Les boissons de marque qu'ils revendent et l'assiette"
                 u" composée par le client restent dehors : leurs chiffres ne"
                 u" sont pas sur cette carte. Un seul comptoir, rue La Fayette ;"
                 u" son adresse et ses horaires viennent d'OpenStreetMap, pas"
                 u" de Dayz"),
    'liife': dict(
        enseigne='Liife', niveau='officiel',
        document=u'Carte liife.fr/menu, calories et macros plat par plat,'
                 u' avec le prix',
        url='https://liife.fr/menu/', verifie_le=AUJ,
        controle=u"la carte écrit Kcal, G, P, L, F : l'ordre est vérifié par le"
                 u" recoupement 4-4-9, et un plat qui n'y passe pas n'entre pas."
                 u" Liife ne publie pas le poids de la portion. Un seul comptoir,"
                 u" rue des Petits Carreaux"),
    'miecaline': dict(
        enseigne=u'La Mie Câline', niveau='officiel',
        document=u'Fiches produit lamiecaline.com : tableau pour 100 g, poids net'
                 u' et allergènes déclarés par le site',
        url='https://www.lamiecaline.com/produits/', verifie_le=AUJ,
        controle=u"la portion est le tableau pour 100 g multiplié par le poids net"
                 u" publié, rien d'autre ; l'énergie doit s'accorder avec les macros"
                 u" (4-4-9) et la somme des macros ne peut pas peser plus que la"
                 u" portion. Une seule boutique à Paris, dans la gare de Lyon"),
    'pret': dict(
        enseigne='Pret A Manger', niveau='officiel',
        document='Fiches produit pretamanger.fr, par portion et pour 100 g ;'
                 ' allergenes tires du << Guide des allergenes >> France du'
                 ' 18 novembre 2026, publie sur le meme site',
        url='https://www.pretamanger.fr/fr-FR/', verifie_le=AUJ,
        controle="les deux colonnes de Pret (portion et 100 g) doivent donner le meme"
                 " poids par les calories, les proteines, les glucides et les lipides ;"
                 " quand leurs kJ et leurs kcal se contredisent, les macros tranchent."
                 " Cote allergenes, le guide met une croix dans la case quand le"
                 " produit contient l'allergene, et c'est tout ce qu'on publie ;"
                 " chaque croix doit tomber dans une colonne de l'en-tete et dans"
                 " une ligne du tableau, deux croix dans la meme case font ecarter"
                 " le produit"),
    'quick': dict(
        enseigne='Quick', niveau='officiel',
        document='Declaration nutritionnelle des produits Quick (PDF du site),'
                 ' valable a partir du 10 novembre 2026 ; allergenes tires du'
                 ' tableau << Allergenes des produits Quick >> du meme site,'
                 ' valable a partir du 10 novembre 2026',
        url='https://www.quick.fr/produits', verifie_le=AUJ,
        controle="chaque chiffre est lu comme l'intervalle que son arrondi autorise ;"
                 " les calories, les proteines, les glucides et les lipides doivent alors"
                 " donner quatre fourchettes de poids qui se recoupent, sinon les deux"
                 " blocs se contredisent vraiment. Plus le rapport kJ/kcal a 4,184 sur"
                 " les deux blocs et le recoupement energie/macros (4-4-9). Cote"
                 " allergenes, le tableau marque chaque case d'une pastille pleine"
                 " (presence) ou creuse (traces) : seule la presence est publiee, et"
                 " chaque pastille doit tomber sur une colonne de l'en-tete, sinon la"
                 " page est jugee illisible"),
    'classcroute': dict(
        enseigne="class'croute", niveau='officiel',
        document="Carte classcroute.com, fiches produit de leurs pages de rayon"
                 " (par produit, avec le poids net declare)",
        url='https://www.classcroute.com/carte/pause-dejeuner', verifie_le=AUJ,
        controle="rapport kJ/kcal a 4,184, recoupement energie/macros (4-4-9) et"
                 " densite energetique vraisemblable. class'croute marque elle-meme"
                 " ses lignes douteuses d'un drapeau : on la croit et on les ecarte"
                 " toutes, meme celles qui passeraient nos controles"),
    'pommedepain': dict(
        enseigne='Pomme de Pain', niveau='officiel',
        document='Fiches produit pommedepain.fr, tableau pour 100 g et par produit',
        url='https://www.pommedepain.fr/produits/', verifie_le=AUJ,
        controle="pas de kJ chez eux : l'accord des deux colonnes le remplace. Chaque"
                 " chiffre est lu comme l'intervalle que son arrondi autorise, et les"
                 " quatre fourchettes de poids doivent se recouper. Plus le recoupement"
                 " energie/macros (4-4-9)"),
    'paul': dict(
        enseigne='PAUL', niveau='officiel',
        document='Fiches produit paul.fr, tableau pour 100 g et par portion,'
                 ' et le prix affiche par PAUL sur la meme fiche (boutique en'
                 ' ligne : en boutique, le prix peut differer)',
        url='https://www.paul.fr/', verifie_le=AUJ,
        controle="pas de kJ chez eux non plus : l'accord des deux colonnes le"
                 " remplace, chaque chiffre lu comme l'intervalle que son arrondi"
                 " autorise. Plus le recoupement energie/macros (4-4-9). Les tableaux"
                 " donnes pour 100 ml sont ecartes : un volume n'est pas un poids."
                 " Allergenes declares par PAUL comme presents dans le produit ;"
                 " ils ne garantissent pas l'absence de contamination croisee"),
    'supermarche': dict(
        enseigne=u'Supermarché', niveau='etiquette',
        document=u'Open Food Facts : étiquettes des paquets vendus en France,'
                 u' rayon à emporter (sandwichs, club-sandwichs, wraps, paninis,'
                 u' salades en barquette, salades de pâtes et de riz, taboulés,'
                 u' quiches, onigiri, nems)',
        url='https://fr.openfoodfacts.org/', verifie_le='2026-12-10',
        controle=u"base ouverte, pas un document d'enseigne : le chiffre d'origine"
                 u" est l'étiquette que le fabricant doit imprimer, mais quelqu'un"
                 u" l'a recopiée. Chaque produit dit lequel des deux. Mêmes"
                 u" garde-fous qu'ailleurs : 4-4-9, macros qui tiennent dans le"
                 u" paquet, densité énergétique et teneur en protéines"
                 u" vraisemblables, poids publié. Un paquet doit se manger tel"
                 u" quel, en une fois : les lots de deux ou quatre, dont les"
                 u" chiffres sont ceux du paquet entier, et les plats à cuire ou à"
                 u" réchauffer sont écartés. Les allergènes sont lus dans la"
                 u" liste d'ingrédients du paquet, recopiée elle aussi, et ne sont"
                 u" publiés que là où deux lectures de cette liste disent la même"
                 u" chose : les allergènes enregistrés par la base, et ceux qu'on"
                 u" retrouve dans le texte. Les traces éventuelles ne sont pas"
                 u" reprises. La liste imprimée sur le paquet reste la référence."
                 u" Swap sait qu'un supermarché a un rayon à emporter ; il ne sait"
                 u" pas si celui d'à côté a ce produit-là aujourd'hui"),
}

ENSEIGNES = {
    'mcdonalds':  dict(nom="McDonald's",  couleur='#D62300'),
    'burgerking': dict(nom='Burger King', couleur='#D62300'),
    'kfc':        dict(nom='KFC',         couleur='#A6192E'),
    'cojean':     dict(nom='Cojean',      couleur='#0F87D2'),
    'briochedoree': dict(nom='Brioche Dorée', couleur='#C8102E'),
    'exki':       dict(nom='EXKi',        couleur='#8CC63F'),
    'pokawa':     dict(nom='Pokawa',      couleur='#F2A33C'),
    'fiveguys':   dict(nom='Five Guys',   couleur='#ED1C24'),
    'starbucks':  dict(nom='Starbucks',   couleur='#00704A'),
    'dominos':    dict(nom="Domino's",    couleur='#0078AE'),
    'subway':     dict(nom='Subway',      couleur='#008C15'),
    'pret':       dict(nom='Pret A Manger', couleur='#8A1538'),
    'quick':      dict(nom='Quick',       couleur='#E2001A'),
    'classcroute': dict(nom="class'croute", couleur='#F28C00'),
    'pommedepain': dict(nom='Pomme de Pain', couleur='#B3122B'),
    'paul':       dict(nom='PAUL',         couleur='#1B3668'),
    'liife':      dict(nom='Liife',        couleur='#1F8A70'),
    'dayz':       dict(nom='Dayz',         couleur='#7A8450'),
    'miecaline':  dict(nom=u'La Mie Câline', couleur='#E2001A'),
    'supermarche': dict(nom='Supermarché', couleur='#5B6CFF'),
}

# ── categories ────────────────────────────────────────────────────────────
REGLES = [
    ('accompagnement',  r'arachide|\(1 galette\)|\(1 tranche\)|^oeuf$|pain a h|pain a hot'),
    ('sauce',           r'\bsauce\b|ketchup|mayonnaise|moutarde|andalouse'),
    ('boisson',         r'coca|pepsi|fanta|sprite|orangina|oasis|lipton|vittel|perrier|badoit|evian|volvic'
                        r'|\bjus\b|smoothie|citronnade|kombucha|\bshot\b|milkshake|creamy shake|\bshake\b'
                        r'|cafe|café|latte|cappuccino|capuccino|espresso|expresso|moccachino|americano'
                        r'|flat white|noisette|the\b|thé\b|infusion|chocolat chaud|boisson|tropicana'
                        r'|vitamin well|\bcacao|fuze tea|red bull|nectar de|capsules|glac. fruit.|\d+\s*cl\b'),
    ('dessert',         r'sundae|muffin|cookie|brownie|donut|cake|tarte|gaufre|glace|kream|mcflurry'
                        r'|madeleine|flan|moelleux|torsade'
                        r'|dessert|chausson|beignet|pastel de nata|canelé|mousse|yaourt|fromage blanc'
                        r'|riz au lait|perle de chia|salade de fruits|compote|pompote|danonino|açaï|acai'
                        r'|delice|délice|energy ball|banana bread|skyr|flute|flûte|scone|chocolat'
                        r'|king fusion|naan au nutella|brookie|chamallow|mochi'
                        r'|pom.potes|ultimate'
                        r'|eclair|.clair|macaron|millefeuille|amandine|trop.zienne'
                        r'|charlotte|fraisier|^l.op.ra|palmier|galette|cr.pe|cramique'
                        r'|chouquette|bugne|gourmandise|paul roll|craquant|grill. aux pommes'
                        r'|coupelle|mignardise|petites douceurs|sabl.s|mini choux'
                        r'|^la fleur de lys|sucette|^le lot de 2 mini|^lot de 2 mini|^l.anglaise|fromages blancs'),
    # PAUL est une boulangerie : le pain, les pains garnis et les plateaux
    # d'aperitif ont leur vocabulaire a eux, que les regles des fast-foods ne
    # connaissent pas.
    ('boulangerie',     r'^la baguette|^le pain |^le pain$|^le petit pain|^la fougasse'
                        r'|bretzel|beno.ton|paulisson|malicette|^le petit paul|petit pain'
                        r'|pain surprise|petits pains|^le fromage aux|^la demi baguette'),
    ('petit-dejeuner', r'mcmuffin|croissant|pain au chocolat|pain aux raisins|tartine'
                        r'|brioche|petit-dejeuner|petit déjeuner'
                        r'|egg bun|oeufs brouill|œufs brouill|granola|porridge|bagel'
                        r'|escargot aux raisins|^le mini escargot|oranais|cinnamon roll'
                        r'|viennoiserie|bircher|^la bri|^le lot de 10 chouquettes'),
    ('salade',          r'salade|salad\b|caesar|césar'),
    ('bowl',            r'poké|poke\b|chirashi|\bbowl\b|satay'),
    ('poisson',         r'fish|poisson|saumon|thon|crevette|filet-o|big fish'),
    ('burger',          r'burger|whopper|big mac|big king|big tasty|royal|cheeseburger|hamburger|steakhouse'
                        r'|big arch|mcextreme|\bcbk\b|\bbbk\b|le 280|le cbo|master'
                        r'|double cheese bacon|king bacon|tortilla cheese'
                        r'|legends|double stacker|double down|texas grilled|original cheese'
                        r'|kentucky bbq'),
    ('poulet',          r'poulet|chicken|nugget|tender|wings|krunch|krunchy|crispy|colonel|boxmaster'
                        r'|tower|chili cheese|veggie'),
    ('accompagnement',  r'goug.re|canap.s|navette|bernardin|plateau charcuterie'
                        r'|plateau mixte|wr.ap.ros|petits fours'),
    ('sandwich',        r'sandwich|wrap|banh mi|toast|panini|croque|hot dog|cheese dog|^blt$'
                        r'|^le bagnat|^le nordique|^la bagueline'
                        r'|bacon dog|\bblt\b|grilled cheese|hot-dog|tacos'),
    ('pizza',           r'\bpizza|slizza|calzone|margherita'),
    ('plat',            r'soupe|lasagne|quiche|pâtes|pasta|risotto|barlisotto|polenta|empanada'
                        r'|feuilleté|cacio e pepe|curry|spaghetti|soba|tabloul|taboul|rigatoni|bufala'),
    ('accompagnement',  r'frite|fries|potatoes|chips|cobette|salade verte|p’tit|p\'tit|concombre'
                        r'|tomates|amandes|cajou|bonbon|snack|itwist|side|onion rings|king carotte'
                        r'|crousti|creamy cheetos|rostis|r.stis'),
]


CATEGORIES = ('sandwich', 'salade', 'bowl', 'burger', 'poulet', 'poisson', 'plat',
              'pizza', 'petit-dejeuner', 'dessert', 'boulangerie', 'boisson', 'sauce',
              'accompagnement')


# ── les noms tels qu'on les lit ───────────────────────────────────────────
# Deux saletes qui viennent des sources et qui se voient a l'ecran :
# « SANDWICH P&rsquo;TIT MOELLEUX JAMBON EMMENTAL » — une apostrophe restee
# encodee, et 161 noms hurles en capitales (129 chez La Mie Caline). On
# corrige la typographie, jamais un chiffre, et jamais l'identifiant du
# produit : il est calcule sur le nom d'origine pour que le journal de
# quelqu'un ne perde pas ce qu'il y a note.

# Ce qui reste en capitales meme dans un nom remis en bas de casse.
GARDE_CAPS = {'xl', 'xxl', 'bbq', 'blt', 'cbo', 'cbk', 'bbk', 'pb', 'bio'}

# La source de La Mie Caline est ecrite sans aucun accent. On ne devine pas
# le francais a sa place : on ne repare que des mots dont l'orthographe ne
# fait aucun doute, et seulement quand ils sont le mot entier.
ACCENTS = [(r'\bcafe\b', 'café'), (r'\bcreme\b', 'crème'),
           (r'\bcremeux\b', 'crémeux'), (r'\bproteine(s?)\b', 'protéine\\1'),
           (r'\bproteine(e?s?)\b', 'protéiné\\1'), (r'\bcesar\b', 'césar'),
           (r'\bpate (fine|pan|classique)\b', 'pâte \\1'),
           (r'\bthe (vert|noir)\b', 'thé \\1'), (r'\bgalette(s?) bretonne', 'galette\\1 bretonne'),
           (r'\bpoulet roti\b', 'poulet rôti'), (r'\broti\b', 'rôti'),
           (r'\bdejeuner\b', 'déjeuner'), (r'\bbuche\b', 'bûche'),
           (r'\bete\b', 'été'), (r'\bsale(e?s?)\b', 'salé\\1')]

def joli(nom):
    t = html.unescape(html.unescape(nom)).strip()
    lettres = [c for c in t if c.isalpha()]
    if lettres and all(c.isupper() for c in lettres):
        mots = []
        for m in t.lower().split(' '):
            n = m.strip('.,()')
            if n in GARDE_CAPS:
                mots.append(m.replace(n, n.upper()))
            elif len(n) == 1 and n in 'smlx':
                mots.append(m.upper())   # une taille en fin de nom
            else:
                mots.append(m)
        t = ' '.join(mots)
        t = t[:1].upper() + t[1:]
        # on ne retouche les accents que sur les noms qu'on vient de remettre
        # en bas de casse : ailleurs, la source les ecrit deja correctement
        for motif, par in ACCENTS:
            t = re.sub(motif, par, t, flags=re.I)
        t = t[:1].upper() + t[1:]
    return t


# ── le garde-fou des categories ───────────────────────────────────────────
# Une categorie fausse ne se voit pas dans le fichier : elle se voit dans
# l'app. Les regles ci-dessus s'appliquent dans l'ordre et la premiere qui
# touche gagne — « Croissant aux noisettes » devenait donc une boisson par le
# mot « noisette », et « Sandwich poulet moutarde » une sauce par le mot
# « moutarde ». Un Wrapper de 981 kcal servi comme boisson a cote du plat, un
# sandwich classe sauce et donc absent des plateaux : les deux sont invisibles
# a la lecture, et faux a l'usage. Cette passe repasse derriere et refuse
# l'invraisemblable, pour toutes les enseignes, celles d'apres comprises.

MANGER = re.compile(
    r'sandwich|wrap|burger|poulet|chicken|nugget|wings|salade|pizza|croissant'
    r'|tarte|sundae|muffin|cookie|brownie|donut|bagel|panini|croque|quiche'
    r'|lasagne|bowl|pok|frite|potatoes|steak|boeuf|jambon|fromage|pasta|risotto'
    r'|soupe|gaufre|crepe|cr\u00eape|galette|brioche|baguette|viennoiserie'
    r'|oeuf|\u0153uf|saumon|thon|crevette|kebab|tacos|hot.?dog|pastel|flan'
    r'|moelleux|mcflurry|wafer|wrapper|box\b|menu\b|tenders?\b|salad\b', re.I)

BOIRE = re.compile(
    r'\d+\s*cl\b|coca|pepsi|fanta|sprite|orangina|oasis|lipton|vittel|perrier'
    r'|badoit|evian|volvic|\bjus\b|smoothie|citronnade|kombucha|milk\s?shake'
    r'|\bshake\b|caf[e\u00e9]|latte|cappuccino|capuccino|espresso|expresso'
    r'|americano|moccachino|flat white|\bth[e\u00e9]\b|infusion|chocolat chaud'
    r'|boisson|tropicana|fuze|red bull|monster|\beau\b|limonade|frappuccino'
    r'|\bsoda\b|nectar|vitamin well|\bshot\b|cacao|mocha|moka|viennois'
    # chez Starbucks, la taille entre parentheses est la marque d'un verre
    r'|\((?:tall|grande|venti|court|grand)\)|\bsignature \(', re.I)

# Une barquette de sauce ne depasse pas ca ; un verre non plus, sauf s'il est
# a base de lait ou de glace, et la l'enseigne l'ecrit dans le nom.
PLAFOND_SAUCE = 150
PLAFOND_BOISSON = 400
LIQUIDE_RICHE = re.compile(r'milk\s?shake|\bshake\b|frappuccino|smoothie|latte'
                           r'|chocolat chaud|mcflurry|kream|freeze|frapp[e\u00e9]', re.I)

vetos = []
doutes = []

# Un produit dont le nom DIT qu'il est une sauce en est une, meme a 170 kcal
# (une vinaigrette a l'huile, ca monte vite). Le piege, c'etait l'inverse :
# « Sandwich poulet moutarde » devenu sauce par le mot « moutarde ».
SAUCE_DITE = re.compile(r'^\s*(la |le |les )?sauce\b|\bsauce cup\b|vinaigrette'
                        r'|\bketchup\b|\bmayonnaise\b|\bdip\b', re.I)

def _sans(nom, interdite):
    """Rejoue les regles en sautant la categorie qui vient d'etre refusee."""
    n = nom.lower()
    for cat, pat in REGLES:
        if cat == interdite:
            continue
        if re.search(pat, n):
            return cat
    return None

def verifier_categorie(ens, nom, cat, kcal):
    """Refuse une categorie que le nom contredit.

    Le principe : on ne juge QUE sur le nom, jamais sur les calories seules.
    Des calories invraisemblables sont un probleme de chiffre, pas de rayon —
    elles partent dans `doutes`, et la categorie, elle, ne bouge pas.
    """
    k = kcal or 0
    boit = bool(BOIRE.search(nom))
    m = MANGER.search(nom)
    mange = bool(m)
    # « Sundae Oasis Tropical » porte les deux signaux : un dessert, et une
    # marque de soda. Celui qui ouvre le nom gagne — on achete un sundae
    # parfum Oasis, pas un Oasis en forme de sundae.
    mange_dabord = bool(m) and m.start() <= 12
    pourquoi = None

    if cat == 'sauce' and not SAUCE_DITE.search(nom):
        # son nom ne dit nulle part que c'est une sauce
        pourquoi = 'ne dit pas sauce'
    elif cat == 'boisson' and mange and not boit:
        pourquoi = 'ca se mange'
    elif cat == 'boisson' and mange_dabord and boit:
        pourquoi = 'le nom commence par ce qui se mange'
    elif cat == 'boisson' and not boit and k > PLAFOND_BOISSON:
        pourquoi = 'boisson de %d kcal dont le nom ne boit pas' % k
    elif cat in ('burger', 'sandwich', 'plat') and LIQUIDE_RICHE.search(nom) and not mange:
        pourquoi = 'ca se boit'

    if not pourquoi:
        # la categorie tient ; on note quand meme ce qui etonne
        if cat == 'sauce' and k > PLAFOND_SAUCE:
            doutes.append((ens, nom, cat, '%d kcal pour une sauce' % k))
        elif cat == 'boisson' and k > PLAFOND_BOISSON and not LIQUIDE_RICHE.search(nom):
            doutes.append((ens, nom, cat, '%d kcal pour une boisson' % k))
        return cat

    if pourquoi == 'ca se boit':
        neuve = 'boisson'
    else:
        neuve = _sans(nom, cat) or ('plat' if mange else 'accompagnement')
        if neuve == cat:
            neuve = 'plat'
    vetos.append((ens, nom, cat, neuve, pourquoi))
    return neuve

# ── lots, plateaux et produits entiers ────────────────────────────────────
# « Plateau de pains au chocolat », 3 470 kcal, n'est pas une portion : c'est
# vingt portions. Propose tel quel dans un plateau, il mange la journee
# entiere de quelqu'un. On ne le jette pas — il reste au catalogue, avec ses
# chiffres — mais l'app ne le compose plus jamais dans un repas.
LOT = re.compile(
    r'plateau|^lot de|\blot de \d|assortiment|coffret|douzaine|\bbucket\b'
    r'|\bparty\b|[a\u00e0] partager|\b\d{1,2}\s*(pi[e\u00e8]ces?|parts?|personnes)\b'
    r'|\b\d{1,2}\s*P\b|\bx\s?\d{2}\b|^les \d{2}|\bfamily\b|\bsharing\b'
    r'|\bmaxi box\b|\b(?:box|bucket)\s*\d{2}', re.I)
# Au-dela de ce seuil, une portion individuelle n'existe pas — sauf une pizza
# entiere, que Domino's publie ainsi et que l'app nomme par sa taille.
PLAFOND_PORTION = 1500

def est_un_lot(nom, cat, kcal):
    if LOT.search(nom):
        return True
    return (kcal or 0) >= PLAFOND_PORTION and cat != 'pizza'


def categorie(nom, cat_src=None):
    # Quand la source donne le rayon exact de sa propre carte, il gagne : un
    # « Muffin oeuf bacon » rangé par Starbucks dans ses sandwichs n'est pas un
    # dessert, même si son nom commence par muffin.
    if cat_src in CATEGORIES:
        return cat_src
    n = nom.lower()
    for cat, pat in REGLES:
        if re.search(pat, n):
            return cat
    if cat_src:
        c = cat_src.lower()
        if 'sandwich' in c:
            return 'sandwich'
        if 'salade' in c:
            return 'salade'
        if 'plat' in c or 'soupe' in c:
            return 'plat'
        if 'boisson' in c or 'jus' in c:
            return 'boisson'
        if 'dessert' in c or 'gourmand' in c or 'pâtisserie' in c:
            return 'dessert'
        if 'petit' in c:
            return 'petit-dejeuner'
    return 'autre'


# Certaines enseignes publient les morceaux de leurs produits en plus des
# produits : une galette de steak, une tranche de fromage, un pain a hamburger,
# la base d'un milkshake. Ce sont des chiffres vrais et utiles pour comprendre
# une carte, donc ils restent dans le catalogue. Mais ce ne sont pas des choses
# qu'on commande, donc l'app ne les proposera jamais comme repas.
COMPOSANT = re.compile(r"\(1 (galette|tranche)\)|\(la saucisse\)|^pain a h|^pain a hot"
                       r"|^base du|^oeuf$|^fromage \(|^bacon \(|dosette|^coupelle"
                       r"|^sucre sachet|^supplement |^suppl.ment |^sucre churros", re.I)


def slug(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-zA-Z0-9]+', '-', s).strip('-').lower()
    return s[:48]


# Les quatorze allergenes a declaration obligatoire, tels que les enseignes
# les ecrivent sur leurs fiches, ramenes aux cles stables de l'app. Un libelle
# inconnu n'est jamais devine : il est signale et laisse de cote.
LIB_ALLERG = {
    u'gluten': 'gluten', u'céréales contenant du gluten': 'gluten',
    u'lait': 'lait', u'oeufs': 'oeuf', u'œufs': 'oeuf', u'oeuf': 'oeuf',
    u'œuf': 'oeuf', u'soja': 'soja', u'arachides': 'arachide',
    u'arachide': 'arachide', u'fruits à coques': 'fruits-a-coque',
    u'fruits à coque': 'fruits-a-coque', u'graines de sésame': 'sesame',
    u'sésame': 'sesame', u'céleri': 'celeri', u'moutarde': 'moutarde',
    u'poissons': 'poisson', u'poisson': 'poisson', u'crustacés': 'crustaces',
    u'mollusques': 'mollusques', u'lupin': 'lupin', u'sulfites': 'sulfites',
    u'anhydride sulfureux et sulfites': 'sulfites',
}


def allerg(libelles, ens):
    """Traduit les libelles d'une enseigne, et signale ce qu'on ne connait pas."""
    out = []
    for l in (libelles or []):
        cle = LIB_ALLERG.get(' '.join(l.lower().split()))
        if cle:
            out.append(cle)
        else:
            alertes.append((ens, l, u"libellé d'allergène inconnu, non publié"))
    return out


def jload(name):
    return json.load(io.open(os.path.join(SRC, name), encoding='utf-8'))


def nb(x):
    return None if x is None else round(float(x), 1)


produits = []
rejets = []
alertes = []


def ajoute(ens, nom, kcal, prot, gluc, lip, poids=None, cat_src=None, extra=None,
           allergenes=None):
    # Sans calories, un produit ne dit rien du tout : on l'ecarte.
    # Sans proteines, il dit encore quelque chose (ce que ca coute), donc on le
    # garde, mais marque : l'app ne s'en servira jamais comme alternative.
    # Zero calorie, c'est une absence pour un plat et une vraie valeur pour
    # une eau ou un cafe noir : l'enseigne l'ecrit noir sur blanc, et sans
    # les boissons a zero on ne peut pas composer un menu entier.
    if kcal is None or kcal < 0 or (kcal == 0 and cat_src != 'boisson'):
        rejets.append((ens, nom, 'calories absentes'))
        return
    cat = verifier_categorie(ens, nom, categorie(nom, cat_src), nb(kcal))
    p = dict(id='%s-%s' % (ens[:4], slug(nom)), enseigne=ens, nom=joli(nom),
             categorie=cat, poids_g=nb(poids),   # nom joli, id sur l'original
             kcal=nb(kcal), prot=nb(prot), gluc=nb(gluc), lip=nb(lip))
    # Un plateau de vingt pains au chocolat reste au catalogue avec ses
    # chiffres, mais l'app ne le compose plus jamais dans un repas.
    if est_un_lot(nom, cat, nb(kcal)):
        p['lot'] = True
    # Les allergenes ne sont publies que la ou l'enseigne les declare dans un
    # format lisible. Ailleurs, le champ est absent, et l'app dit « non
    # publies » plutot que « aucun » : la difference peut compter beaucoup.
    if allergenes:
        p['allergenes'] = sorted(allergenes)
    if p['prot'] is None:
        p['partiel'] = True
    if COMPOSANT.search(slug(nom).replace('-', ' ')) or COMPOSANT.search(nom):
        p['composant'] = True
    if extra:
        p.update(extra)
    produits.append(p)


# ── McDonald's : deja au bon format ───────────────────────────────────────
# Les allergenes viennent des fiches du site, releves a part : la brochure
# nutritionnelle, elle, ne les donne pas.
ALLERG_MCDO = jload('mcdonalds-allergenes.json')['produits']


def _cle_mcdo(nom):
    """« Frite petite portion » et « La petite Portion de Frites » sont le
    meme produit : le releve des allergenes est plus ancien que la brochure
    et ne nomme pas les choses pareil."""
    t = ''.join(c for c in unicodedata.normalize('NFD', nom)
                if unicodedata.category(c) != 'Mn').lower()
    t = re.sub(r'[^a-z0-9]+', ' ', t)
    mots = []
    for m in t.split():
        if m in ('le', 'la', 'les', 'l', 'de', 'du', 'des', 'd', 'a', 'au', 'et'):
            continue
        if len(m) > 3 and m.endswith('s'):
            m = m[:-1]
        mots.append(m)
    return ' '.join(sorted(mots))


_ALLERG_PAR_CLE = {_cle_mcdo(n): v for n, v in ALLERG_MCDO.items()}
for p in jload('mcdonalds.json'):
    a = _ALLERG_PAR_CLE.get(_cle_mcdo(p['nom']))
    ajoute('mcdonalds', p['nom'], p['kcal'], p['prot'], p['gluc'], p['lip'],
           p.get('poids_g'), p.get('categorie'),
           extra={'page': p.get('page')},
           allergenes=(a or {}).get('allergenes'))

# ── Burger King ───────────────────────────────────────────────────────────
# Chaque fiche du site porte, sous le tableau, la liste des allergenes de la
# recette. On ne reprend pas leur liste de traces eventuelles.
ALLERG_BK = jload(os.path.join('brut', 'bk-allergenes.json'))['produits']
for r in jload('bk.json'):
    if r['kcal'] is None or r['prot'] is None:
        continue
    a = ALLERG_BK.get(r['slug'])
    ajoute('burgerking', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'], r.get('poids'),
           allergenes=allerg((a or {}).get('presents'), 'burgerking'))

# ── KFC ───────────────────────────────────────────────────────────────────
for r in jload('kfc.json'):
    ajoute('kfc', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'], r['poids'],
           allergenes=r.get('allergenes'))

# ── Cojean ────────────────────────────────────────────────────────────────
# Les allergenes viennent de leur PDF << ALLERGENES & VALEURS
# NUTRITIONNELLES >>, ou cojean les ecrit en toutes lettres. Seuls les
# produits qui portent le meme nom des deux cotes sont relies : leurs
# boissons et leurs snacks de marque n'y figurent pas.
ALLERG_COJ = jload('cojean-allergenes.json')['produits']
for r in jload('cojean.json'):
    cat_src = r['slug'].split('_')[0].replace('-', ' ')
    a = ALLERG_COJ.get(r['nom'])
    ajoute('cojean', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           r['poids'], cat_src, allergenes=(a or {}).get('allergenes'))

# ── Brioche Doree ─────────────────────────────────────────────────────────
# Deux documents de leur site : le tableau nutritionnel et le guide des
# allergenes. Ils ne nomment pas les produits pareil, et le rapprochement est
# fait par regles mecaniques (une barre oblique separe deux produits, une
# liste de tailles se deplie). Ce qui ne tombe pas exactement ne recoit aucun
# allergene : l app dira << non publies >>.
ALLERG_BD = jload('briochedoree-allergenes.json')['produits']
for r in jload('briochedoree.json'):
    a = ALLERG_BD.get(r['nom'])
    ajoute('briochedoree', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           r['poids'], r['cat'], allergenes=(a or {}).get('allergenes'))

# ── EXKi ──────────────────────────────────────────────────────────────────
for r in jload('exki.json'):
    ajoute('exki', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'], r['poids'], r.get('categorie'))

# ── Five Guys ──────────────────────────────────────────────────
# Les allergenes viennent de la grille au dos du meme document, lue par
# parse_fiveguys_allergenes.py. Five Guys monte ses burgers a la commande :
# il declare ses composants, pas les burgers, dont les lignes sont vides.
ALLERG_FG = jload('fiveguys-allergenes.json')['produits']
for r in jload('fiveguys.json'):
    a = ALLERG_FG.get(r['nom'])
    ajoute('fiveguys', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           allergenes=(a or {}).get('allergenes'))

# ── Subway (calories seules : niveau partiel) ─────────────────────────────
for r in jload('subway.json'):
    ajoute('subway', r['nom'], r['kcal'], None, None, None, None, r['cat'])

# ── Domino's Pizza (poids non publie par l'enseigne) ──────────────────────
# Les allergenes viennent du meme endroit que les calories : l'API de l'app
# de commande, relevee par capture_dominos_allergenes.js et reliee a nos noms
# par parse_dominos_allergenes.py. Domino's ne declare qu'un niveau,
# << Contains >> : pas de traces a ecarter.
ALLERG_DOM = jload('dominos-allergenes.json')['produits']
for r in jload('dominos.json'):
    a = ALLERG_DOM.get(r['nom'])
    ajoute('dominos', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           None, r['cat'], allergenes=(a or {}).get('allergenes'))

# ── Starbucks (categorie donnee par les rayons de leur propre brochure) ───
# Les allergenes viennent d'un autre document que la brochure nutritionnelle :
# une grille dessinee, lue par parse_starbucks_allergenes.py, dont les noms
# anglais ont ete relies aux notres un par un.
ALLERG_SB = jload('starbucks-allergenes.json')['produits']
for r in jload('starbucks.json'):
    a = ALLERG_SB.get(r['nom'])
    ajoute('starbucks', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           r['poids'], r['cat'], allergenes=(a or {}).get('allergenes'))

# ── Starbucks, les boissons (par portion, depuis leur carte ; pas de poids) ─
for r in jload('starbucks-boissons.json'):
    ajoute('starbucks', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           None, r['cat'])

# ── Pret A Manger (rayon donne par la fiche, poids calcule donc non publie) ─
# Les allergenes viennent du guide des allergenes, un PDF a part : une grille
# de croix lue par parse_pret_allergenes.py. Les boissons chaudes n'y sont
# publiees que par type de lait (demi-ecreme, soja, avoine...), alors que
# notre carte n'a qu'un latte : on ne choisit pas a la place de Pret, ces
# boissons restent sans allergenes.
ALLERG_PRET = jload('pret-allergenes.json')['produits']
for r in jload('pret.json'):
    a = ALLERG_PRET.get(r['nom'])
    ajoute('pret', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           None, r['cat'], allergenes=(a or {}).get('allergenes'))

# ── Quick (rayon donne par les intertitres de leur PDF) ───────────────────
# Les allergenes viennent d'un second PDF, une grille de pastilles pleines
# (presence) et creuses (traces), lue par parse_quick_allergenes.py. Seules
# les pleines arrivent ici.
ALLERG_QUICK = jload('quick-allergenes.json')['produits']
for r in jload('quick.json'):
    a = ALLERG_QUICK.get(r['nom'])
    ajoute('quick', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           r.get('poids'), r.get('cat'),
           allergenes=(a or {}).get('allergenes'))

# ── class'croute (rayon donne par leur carte, poids net declare) ──────────
for r in jload('classcroute.json'):
    ajoute('classcroute', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           r.get('poids'), r.get('cat'))

# ── Pomme de Pain ─────────────────────────────────────────────────────────
# Ils ne publient pas de rayon. Leurs sandwichs portent des noms de lieux
# (« Parisien », « Villageois », « London ») ou de garniture (« Comte »), que
# les regles de nom ne peuvent pas devenir : on les nomme ici, une fois.
PDP_SANDWICH = re.compile(r"grilladin|parisien|villageois|comt|london|bucolique"
                          r"|ruban bleu|g.n.reux|crudit|croque|d.wich", re.I)
for r in jload('pommedepain.json'):
    cs = None
    if PDP_SANDWICH.search(r['nom']) and not re.search(r'croissant', r['nom'], re.I):
        cs = 'sandwich'
    ajoute('pommedepain', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           r.get('poids'), cs)

# ── PAUL ───────────────────────────────────────────────────────────────
# Une boulangerie vend aussi ce qu'on rapporte chez soi : une baguette de
# 250 g, une brioche familiale de 680 g, une boite de capsules de cafe, un
# gateau entier. Ce sont de vrais produits avec de vrais chiffres, donc ils
# restent au catalogue, mais Swap ne les propose jamais comme un repas : on ne
# mange pas une baguette entiere debout au comptoir.
PAUL_MAISON = re.compile(
    r"^la baguette|^le pain |^le petit pain |^la miche|^le batard|^la boule"
    r"|^la couronne|^la ficelle|^la fougasse|familiale|capsules|^le lot de"
    r"|^le plateau|^l'assortiment|,\s*\d+\s*(?:parts|pieces|pi.ces)"
    r"|\b\d{3}\s*g\b|^le sachet|^la boite|^la bo.te", re.I)
# Leurs noms de sandwichs et de salades ne disent pas toujours ce qu'ils sont.
PAUL_SANDWICH = re.compile(r"^le sandwich|^le club|^la bagueline|^le mixte"
                           r"|^le croque|^la tartine|^le wrap|^le hot dog", re.I)
PAUL_SALADE = re.compile(r"^la salade", re.I)
for r in jload('paul.json'):
    cs = None
    if PAUL_SANDWICH.search(r['nom']):
        cs = 'sandwich'
    elif PAUL_SALADE.search(r['nom']):
        cs = 'salade'
    extra = {}
    if PAUL_MAISON.search(r['nom']):
        extra['maison'] = True
    # PAUL affiche son prix sur sa propre fiche. C'est la seule enseigne de
    # l'app a le publier : les autres fixent leurs prix restaurant par
    # restaurant, et un prix invente serait pire que pas de prix du tout.
    if r.get('prix') is not None:
        extra['prix'] = r['prix']
    ajoute('paul', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           r.get('poids'), cs, extra=extra or None, allergenes=r.get('allergenes'))

# ── Pokawa (pas de poids publie) ───────────────────────────────────────────────────────────────────
# Les allergenes viennent de leur tableau PDF, en lien dans le pied de leur
# carte, lu par parse_pokawa_allergenes.py. Beaucoup de nos lignes restent
# sans : leur tableau decline souvent par proteine la ou notre carte ne le
# fait pas, et on ne choisit pas a leur place.
ALLERG_POK = jload('pokawa-allergenes.json')['produits']
for r in jload('pokawa.json'):
    a = ALLERG_POK.get(r['nom'])
    ajoute('pokawa', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'], None,
           allergenes=(a or {}).get('allergenes'))

# ── Liife (pas de poids publie, mais le prix l'est) ───────────────────────
for r in jload('liife.json'):
    extra = {'prix': r['prix']} if r.get('prix') is not None else None
    ajoute('liife', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'], None,
           extra=extra)

# ── Dayz (pas de poids publie non plus, le prix l'est) ───────────────
for r in jload('dayz.json'):
    extra = {'prix': r['prix']} if r.get('prix') is not None else None
    ajoute('dayz', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'], None,
           r['cat'], extra=extra)

# ── La Mie Câline (portion calculee du tableau 100 g et du poids net) ─────
# Le rayon de leur propre carte tranche avant les regles de nom : sans ca, un
# « MASTER COOKIZ » tombe dans la regle des burgers de Burger King, ou le mot
# « master » designe un sandwich.
RAYONS_MIECALINE = {
    'nos douceurs': 'dessert', 'nos sandwichs': 'sandwich',
    'nos pains': 'boulangerie', 'nos plats chauds': 'plat',
    'nos boissons': 'boisson', 'nos salades': 'salade',
}
for r in jload('miecaline.json'):
    rayon = (r.get('cat') or '').replace('&amp;', '&').strip().lower()
    ajoute('miecaline', r['nom'], r['kcal'], r['prot'], r['gluc'], r['lip'],
           r.get('poids_g'), RAYONS_MIECALINE.get(rayon), allergenes=r.get('allergenes'))

# ── garde-fou final : energie vs macros ───────────────────────────────────
garde = []
for p in produits:
    # Sans proteines publiees, le 4-4-9 n'a rien a recouper : le produit est
    # deja marque « partiel » et ne servira jamais d'alternative.
    if p['prot'] is None or p['gluc'] is None or p['lip'] is None:
        continue
    att = 4 * p['prot'] + 4 * p['gluc'] + 9 * p['lip']
    if p['kcal'] > 40 and abs(att - p['kcal']) > max(70, 0.22 * p['kcal']):
        garde.append(p)
seuil_dur = {'pokawa'}   # pour Pokawa c'est le seul controle possible : il est strict
rejetes_garde = []
for p in list(garde):
    att = 4 * p['prot'] + 4 * p['gluc'] + 9 * p['lip']
    dur = p['enseigne'] in seuil_dur and abs(att - p['kcal']) > 0.12 * p['kcal']
    if dur:
        produits.remove(p)
        rejetes_garde.append((p['enseigne'], p['nom'], 'energie %s vs macros %.0f' % (p['kcal'], att)))
    else:
        alertes.append((p['enseigne'], p['nom'], 'energie %s vs macros %.0f' % (p['kcal'], att)))

# ── Supermarche (Open Food Facts) ─────────────────────────────────
# Une base ouverte ecrit les marques comme elle peut : « auchan », « u »,
# « marque-repere ». On remet une majuscule, sans rien inventer d'autre.
# Et on refuse les produits dont la marque est une enseigne deja dans l'app :
# une salade Caesar signee KFC n'est pas un article de supermarche, c'est une
# fiche mal rangee, et elle entrerait en concurrence avec nos propres chiffres.
MARQUES_ENSEIGNES = re.compile(
    r"^(kfc|mcdonald|burger king|starbucks|subway|domino|quick|five guys|exki"
    r"|cojean|pokawa|paul|pret a manger|class.croute|pomme de pain|brioche doree|brioche dor"
    r"|dayz)\b", re.I)


def marque_propre(m):
    m = re.sub(r'\s*,\s*', ', ', (m or '').strip())
    bouts = []
    for x in m.split(', '):
        x = x.strip()
        if not x:
            continue
        # tout en minuscules ou tout en majuscules : on titre. Sinon on laisse
        # la marque ecrite comme elle s'ecrit (« Monop'Daily », « Mix buffet »).
        if x == x.lower() or x == x.upper():
            x = re.sub(r"(^|[\s'-])(\w)", lambda g: g.group(1) + g.group(2).upper(), x.lower())
        bouts.append(x)
    return ', '.join(bouts[:2])


def nom_propre(n):
    n = re.sub(r'\s+', ' ', (n or '')).strip()
    if n and n == n.upper():
        n = re.sub(r"(^|[\s'-])(\w)", lambda g: g.group(1) + g.group(2).upper(), n.lower())
    return n


supermarche_refuses = 0
# Les allergenes de ces produits viennent de la liste d'ingredients du paquet,
# recopiee dans Open Food Facts. On ne les publie que la ou deux lectures de
# cette liste disent la meme chose (voir parse_supermarche_allergenes.py) : la
# fiche de l'app rappelle que c'est le paquet qui fait foi.
ALLERG_SUP = jload('supermarche-allergenes.json')['produits']
for r in jload('supermarche.json'):
    marque = marque_propre(r.get('marque'))
    if MARQUES_ENSEIGNES.search(marque):
        supermarche_refuses += 1
        continue
    nom = nom_propre(r['nom'])
    if marque and marque.lower() not in nom.lower():
        nom = '%s — %s' % (nom, marque)
    a = ALLERG_SUP.get(r.get('code'))
    ajoute('supermarche', nom, r['kcal'], r['prot'], r['gluc'], r['lip'],
           r.get('poids'), r.get('categorie'),
           extra={'niveau': r.get('niveau'), 'marque': marque, 'code': r.get('code')},
           allergenes=(a or {}).get('allergenes'))

# ── garde-fou physique : la matiere doit tenir dans la portion ────────────
# Le 4-4-9 ne voit pas tout : quand une enseigne imprime ses kilojoules dans
# la colonne des kilocalories, l'energie et les macros restent d'accord entre
# elles, et c'est faux quand meme. Deux impossibilites tranchent sans deviner :
#   - proteines + glucides + lipides ne peuvent pas peser plus que la portion ;
#   - un plat vendu au comptoir ne depasse pas 30 g de proteines aux 100 g
#     (un blanc de poulet nature plafonne a 31, et ce n'est pas un plat).
# Quand une fiche dit l'impossible, on ne choisit pas lequel de ses chiffres
# est faux : le produit sort du catalogue.
CUISINE = {'salade', 'bowl', 'burger', 'poulet', 'poisson', 'plat', 'pizza', 'sandwich'}

# Ce qui est fait avec du pain ne peut pas etre leger au kilo : la farine
# cuite tourne autour de 260 kcal aux 100 g, et il y en a toujours une bonne
# part dans un sandwich. Sur les 287 produits a base de pain de l'app, le
# cinquieme le plus leger est encore a 192 kcal aux 100 g. En dessous de 130,
# ce n'est plus un sandwich leger : c'est un tableau recopie pour autre chose
# que la portion - l'ingredient seul, ou une piece du plateau.
PAIN = re.compile(r'sandwich|wrap|burger|pizza|baguette|panini|\bcroque\b|croque-m'
                  r'|bagel|foc+acia|hot.?dog|kebab|tacos|bruschetta'
                  r'|\bclub\b|pain de mie|pain polaire|su[eé]dois'
                  r'|tramezzini|\bpita\b|\bbun\b|pochon', re.I)
PAIN_MINI_KCAL_100G = 130.0
# Le pain, c'est de la farine : autour de 50 g de glucides aux 100 g, et il y
# en a toujours une bonne part dans la portion. Sur les 550 produits au pain
# de l'app, le vingtieme le plus pauvre en glucides est encore a 18 g aux
# 100 g. En dessous de 12, le tableau ne parle pas de ce qu'on mange : il lui
# manque le pain - une colonne recopiee de travers, ou la garniture seule.
PAIN_MINI_GLUC_100G = 12.0
impossibles = []
for p in list(produits):
    w = p.get('poids_g')
    if not w or p['prot'] is None:
        continue
    matiere = p['prot'] + (p['gluc'] or 0) + (p['lip'] or 0)
    trop_dense = p['prot'] / w * 100.0 > 30.0
    # Un plat cuisine est surtout de l'eau : pates, bowl, salade, sandwich.
    # Au-dela de 72 % de matiere seche dans la portion, la fiche se contredit,
    # meme quand ses kilojoules et son 4-4-9 tombent juste - c'est le cas d'un
    # tableau recopie pour une autre quantite. Les petits formats secs (moins
    # de 80 g : noix de cajou, chips, mini-sandwich) ne sont pas concernes.
    sec = (p['categorie'] in CUISINE and w >= 80.0 and matiere > 0.72 * w)
    creux = PAIN.search(p['nom']) and p['kcal'] / w * 100.0 < PAIN_MINI_KCAL_100G
    sans_pain = (PAIN.search(p['nom']) and p['gluc'] is not None
                 and p['gluc'] / w * 100.0 < PAIN_MINI_GLUC_100G)
    if matiere > w or trop_dense or sec or creux or sans_pain:
        produits.remove(p)
        impossibles.append((p['enseigne'], p['nom'],
                            '%.0f g de macros pour %.0f g de portion' % (matiere, w)
                            if matiere > w else
                            '%.1f g de proteines aux 100 g' % (p['prot'] / w * 100.0)
                            if trop_dense else
                            '%.0f %% de matiere seche dans un plat cuisine'
                            % (matiere / w * 100.0) if sec else
                            '%.0f kcal aux 100 g pour quelque chose au pain'
                            % (p['kcal'] / w * 100.0) if creux else
                            '%.1f g de glucides aux 100 g pour quelque chose'
                            ' au pain' % (p['gluc'] / w * 100.0)))

# doublons d'identifiant
vus = {}
for p in produits:
    if p['id'] in vus:
        p['id'] = p['id'] + '-2'
    vus[p['id']] = 1

# Les produits sans proteines publiees passent en fin de liste de leur enseigne :
# il n'y a rien a classer sur un chiffre qui n'existe pas.
produits.sort(key=lambda p: (p['enseigne'], p['prot'] is None,
                             -(p['prot'] / p['kcal']) if p['prot'] is not None and p['kcal'] else 0))

adresses = jload('adresses.json')

# ── horaires : on les analyse ici, pas dans le navigateur ─────────────────
# L'app doit pouvoir dire « ouvert » ou « ferme » sans refaire le travail a
# chaque affichage, et surtout sans se tromper. La chaine d'OpenStreetMap est
# donc relue ici une fois pour toutes, et seule la version analysee part dans
# data.js. Celle qui resiste a l'analyse part en texte, et l'app l'affiche
# telle quelle sans pretendre savoir si c'est ouvert.
# Le fichier s'appelle build-horaires-osm.py, avec des tirets comme ses
# voisins : on le charge donc par son chemin, plutot que d'en garder une copie
# a nom d'import a cote, qui finirait par diverger de l'original.
def _charge(nom):
    import importlib.util
    chemin = os.path.join(HERE, nom)
    if not os.path.exists(chemin):
        return None
    spec = importlib.util.spec_from_file_location('horaires_osm', chemin)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_h = _charge('build-horaires-osm.py')

lisibles = 0
for cle, liste in adresses.items():
    for a in liste:
        brut = a.get('horaires')
        a.pop('horaires_m', None)
        if not brut:
            continue
        lu = _h.analyse(brut) if _h else None
        if lu:
            a['h'] = dict((j, [[d, f] for d, f in v]) for j, v in lu.items())
            lisibles += 1
        a['h_txt'] = brut

# ── logos : le fichier que build-logos.py a rapporte du site de l'enseigne ─
logos = {}
_lg = os.path.join(os.path.dirname(HERE), 'logos', 'logos.json')
if os.path.exists(_lg):
    logos = json.load(io.open(_lg, encoding='utf-8'))
for cle, e in ENSEIGNES.items():
    if logos.get(cle):
        e['logo'] = 'logos/' + logos[cle]

# ── ecriture ──────────────────────────────────────────────────────────────
def js(o):
    return json.dumps(o, ensure_ascii=False, indent=1)


tete = """// Base de donnees SWAP - chaque chiffre vient d'une source citee, rien n'est estime.
// Genere par outils/build-data.py a partir de outils/sources/.
// Chaque source passe son propre controle de coherence dans son parseur
// (outils/parse_*.py), puis un recoupement energie / macros commun.
// Ne pas editer a la main : relancer le script.

"""

with io.open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write(tete)
    f.write('export const SOURCES = %s;\n\n' % js(SOURCES))
    f.write('export const ENSEIGNES = %s;\n\n' % js(ENSEIGNES))
    f.write('export const ADRESSES = %s;\n\n' % js(adresses))
    f.write('export const PRODUITS = %s;\n' % js(produits))

partiels = [p for p in produits if p.get('partiel')]
print('produits publies :', len(produits),
      '(dont %d sans proteines publiees)' % len(partiels))
import collections
for e, n in collections.Counter(p['enseigne'] for p in produits).most_common():
    print('   %-12s %3d' % (e, n))
print('categories :', dict(collections.Counter(p['categorie'] for p in produits)))
print('lots ecartes des plateaux :', sum(1 for p in produits if p.get('lot')))
print('categories refusees par le garde-fou :', len(vetos))
for ens, nom, avant, apres, pourquoi in sorted(vetos)[:40]:
    print('   %-12s %-46s %s -> %s  (%s)' % (ens, nom[:46], avant, apres, pourquoi))
if len(vetos) > 40:
    print('   ... et %d autres' % (len(vetos) - 40))
print('chiffres qui etonnent (categorie gardee) :', len(doutes))
for ens, nom, cat, pourquoi in sorted(doutes)[:15]:
    print('   %-12s %-46s %s' % (ens, nom[:46], pourquoi))
print('composants (jamais proposes comme repas) :',
      len([p for p in produits if p.get('composant')]))
print('adresses :', sum(len(v) for v in adresses.values()),
      {k: len(v) for k, v in adresses.items()})
print('horaires exploitables :', lisibles,
      '/ logos :', len([e for e in ENSEIGNES.values() if e.get('logo')]))
print('--- supermarche : %d fiches refusees (marque d une enseigne deja dans l app)'
      % supermarche_refuses)
print('--- rejetes, fiche physiquement impossible :', len(impossibles))
for x in impossibles:
    print('      %-12s %-46s %s' % x)
print('--- rejetes par le garde-fou energie/macros :', len(rejetes_garde))
for r in rejetes_garde:
    print('   !', r)
print('--- a surveiller (ecart energie/macros, garde) :', len(alertes))
for a in alertes[:20]:
    print('   ?', a)
