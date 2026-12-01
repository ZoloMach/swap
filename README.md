# Swap

> Tu es où ? Voilà où manger à côté, et quoi y prendre.

**En ligne : https://zolomach.github.io/swap/**
Ajoute-la à ton écran d'accueil, elle s'ouvre en plein écran comme une app.

Application pour les gens qui s'entraînent et qui doivent manger dehors sans
casser leurs macros. L'app te localise, te sort les comptoirs autour de toi dont
les macros sont connues, et te dit quoi y prendre selon ce qu'il te reste
aujourd'hui.

## La règle qui ne se négocie pas

**Chaque chiffre vient d'un document officiel de l'enseigne. Rien n'est estimé.**

Trois niveaux de fiabilité :

| Niveau | Source | Dans l'app |
|---|---|---|
| `officiel` | table nutritionnelle publiée par l'enseigne | oui |
| `affiche` | macros affichées par le restaurant sur sa carte | oui, avec badge |
| `partiel` | l'enseigne ne publie que les calories | oui, marqué, jamais conseillé |
| `estime` | reconstitué, photo, base communautaire | **non, jamais** |

Le niveau `partiel` est arrivé parce que beaucoup d'enseignes publient les
calories sans les protéines. Ces produits entrent dans la base : ils disent
encore ce que ça coûte. Mais ils ne sont **jamais** proposés comme alternative,
ne comptent pas dans le classement protéines et portent toujours la mention
« ne publie que les calories ». Promettre un gain de protéines qu'on n'a pas
mesuré, ce serait exactement ce qu'on refuse.

Un produit dont les macros ne sont pas publiées n'entre pas dans l'app. C'est
la seule chose qui nous distingue des bases communautaires où un tiers des
entrées sont fausses, et c'est non négociable : le public visé pèse sa
nourriture, une erreur et la confiance est perdue.

La même règle vaut pour les distances. L'app affiche une **distance à vol
d'oiseau**, dite comme telle, parce qu'on ne calcule pas d'itinéraire : annoncer
« 7 min à pied » quand la Seine est entre les deux serait une estimation. Le lien
ouvre le vrai itinéraire dans Maps.

## L'écran principal : « Tu es où ? »

1. L'app demande la position, puis **la suit en direct** tant qu'elle est à
   l'écran. Quand tu marches, l'ordre des comptoirs change tout seul.
2. Une carte montre les 110 comptoirs, chacun à la couleur de son enseigne, et
   toi dessus avec le cercle de ce que le GPS sait vraiment.
3. La liste se classe du plus proche au plus loin, avec la distance et le temps
   de marche (4,5 km/h).
4. On touche un comptoir : l'app donne **quoi y prendre** — des repas, classés
   par ce qui rentre dans les calories restantes puis par rendement protéique.
5. On touche un plat : il part dans le moteur de swap.

Si la position est refusée, la liste part de Paris et tout le reste fonctionne
pareil.

### Comment savoir que le suivi tourne vraiment

C'est écrit en haut de l'écran, en permanence :

> ● **Position en direct** · précision 22 m · relèvement il y a 3 s · 5 relèvements depuis l'ouverture

Le point vert bat, le « il y a X s » vieillit sous tes yeux et le compteur de
relèvements monte à chaque correction du GPS. Si ça se fige, le suivi s'est
arrêté, et le bandeau le dit : **Suivi en pause**. Le bouton coupe et relance le
suivi à la main.

Ce qui se passe tout seul :

| Situation | Ce que fait l'app |
|---|---|
| Tu passes dans une autre app | le suivi s'arrête, le GPS est rendu au téléphone |
| Tu reviens sur Swap | le suivi repart, sans rien redemander |
| Tu fais glisser la carte | elle arrête de te suivre, un bouton **Recentrer** apparaît |
| Le GPS met trop longtemps | la dernière position connue est gardée, pas effacée |
| Autorisation déjà donnée | le suivi démarre à l'ouverture, sans question |

**Attention, le point qui va te bloquer :** aucun navigateur ne donne la position
sur une page qui n'est pas en HTTPS, sauf sur `localhost`. Donc ça marche sur ton
ordinateur en local, mais **ouvrir l'app depuis ton téléphone sur l'adresse IP du
PC ne marchera pas**. Il faut la mettre en ligne (GitHub Pages, Cloudflare Pages,
les deux sont en HTTPS et gratuits). L'app affiche elle-même l'avertissement
quand elle n'est pas en contexte sécurisé.

Ce que « quoi y prendre » refuse de proposer : une boisson, un dessert, une
sauce, une barquette de frites, ou un plat à moins de 250 kcal. Ce n'est pas une
réponse à « je mange quoi ». Et quand une carte vend le même plat en trois
tailles (Tenders x2, x5, x10), une seule version remonte.

Le moteur de swap garde sa place en dessous, pour quand on a déjà une idée en
tête, et il profite maintenant de la position : une alternative chez une autre
enseigne annonce le comptoir le plus proche, sinon « va chez Pokawa » ne veut
rien dire.

## Ce qu'il y a dedans aujourd'hui

**1 125 produits, 11 enseignes.** Niveau `officiel` partout, sauf Subway, qui ne
publie que ses calories, et un smoothie de Pret dont les protéines manquent :
44 lignes en `partiel`.

| Enseigne | Produits | Source | Contrôle passé |
|---|---:|---|---|
| KFC | 200 | table nutritionnelle de la carte kfc.fr, pour 100 g et par portion | quatre quotients doivent donner le même poids, kJ/kcal à 4,184 sur les deux colonnes, 4-4-9, et un grand format doit peser plus que le petit |
| Domino's Pizza | 177 | carte de l'app de commande | les deux tableaux doivent donner le même poids par chaque macro |
| Starbucks | 177 | brochure « Food Nutritional Information » (PDF) pour la nourriture, carte starbucks.fr pour les boissons | nourriture : /100 g x poids de portion. Boissons : deux lectures possibles de leur tableau, une seule doit tenir |
| Pret A Manger | 176 | fiches produit pretamanger.fr | les deux colonnes (portion et 100 g) doivent donner le même poids par chaque macro ; si leurs kJ et leurs kcal se contredisent, les macros tranchent |
| Burger King | 102 | fiches produit burgerking.fr | données structurées de la page recoupées avec le tableau affiché |
| Cojean | 74 | fiches produit cojean.fr | colonne portion = colonne 100 g x poids |
| EXKi | 68 | fiches produit exki.com | colonne total = colonne 100 g x poids net |
| Pokawa | 52 | carte pokawa.com | énergie recoupée avec les macros (4-4-9) |
| Subway | 43 | affiche nutritionnelle novembre 2026 (PDF) | **calories seules** : chaque chiffre de l'affiche doit retrouver son nom, sinon rien n'est publié |
| McDonald's | 31 | brochure nutritionnelle 2025 (PDF) | kcal produit = kcal/100 g x poids |
| Five Guys | 25 | guide nutritionnel Five Guys France (PDF) | rapport kJ/kcal à 4,184 et recoupement 4-4-9 |

**345 adresses**, avec leurs coordonnées.

| Enseigne | Adresses | Relevées depuis |
|---|---:|---|
| Cojean | 35 | liste des boutiques cojean.fr |
| Pokawa | 32 | fiches restaurant pokawa.com (données structurées) |
| Burger King | 29 | fiches restaurant burgerking.fr (données structurées) |
| EXKi | 14 | liste des magasins exki.com |
| McDonald's | 75 | OpenStreetMap + Base Adresse Nationale |
| Starbucks | 54 | OpenStreetMap + Base Adresse Nationale |
| KFC | 19 | OpenStreetMap + Base Adresse Nationale |
| Domino's Pizza | 17 | OpenStreetMap + Base Adresse Nationale |
| Subway | 40 | OpenStreetMap + Base Adresse Nationale |
| Pret A Manger | 19 | OpenStreetMap + Base Adresse Nationale |
| Five Guys | 11 | OpenStreetMap + Base Adresse Nationale |

Le filtre par enseigne agit sur les deux listes en même temps : choisir Pokawa
affiche ses 52 produits et ses 32 adresses, et rien d'autre.

Et aussi :

- Objectifs personnels (Mifflin-St Jeor x activité, écart de 400 kcal selon
  l'objectif, 1,6 ou 2 g de protéines par kilo).
- Le moteur de swap, en deux temps : **au même comptoir**, puis **en changeant
  d'enseigne**, avec la distance jusqu'à l'autre enseigne.
- Filtre par enseigne et par catégorie, recherche sur les 1 103 produits mangeables, classement au rendement
  protéique sur les 1 059 dont les protéines sont publiées.
- Le classement par rendement protéique.
- Carte Leaflet servie depuis le projet, pas depuis un CDN : l'app ne dépend de
  personne pour s'ouvrir. En mode sombre les tuiles sont inversées plutôt que de
  balancer un écran blanc dans la figure.
- Thème clair et sombre, PWA installable, et elle marche sans réseau.

**Ce que la position devient.** Elle ne part sur aucun serveur à nous : les
distances sont calculées dans la page, il n'y a pas de serveur. Seule nuance
depuis la carte : les tuiles viennent d'`openstreetmap.org`, qui voit donc quel
bout de carte tu regardes, et par conséquent à peu près où tu es. C'est le prix
d'une carte sans clé d'API ni compte. Si un jour ça gêne, la liste seule suffit
et la carte peut se couper.

## Ce que le contrôle a écarté

Le but n'est pas d'avoir beaucoup de produits, c'est de n'en avoir aucun de faux.

- **McDonald's** : 5 lignes rejetées, dont deux vraies erreurs de colonne où un
  burger récupérait les calories des frites.
- **KFC** : tous les buckets écartés. Leur site publie la même valeur par portion
  pour le Bucket 10 Tenders, le Bucket 20 Tenders et les 5 Tenders (730,3 kcal),
  et la même pour 8, 16, 32 et 50 Hot Wings. Les 2 Tenders (292,1) et les
  5 Tenders (730,3) donnent eux exactement 146 kcal par tender : ce sont les
  pages bucket qui sont fausses, pas les autres. Rien n'a été corrigé, tout a
  été écarté. Le reste de la carte KFC manque parce que leur site coupe les
  requêtes au bout de quelques pages.
- **EXKi** : 7 produits rejetés pour incohérence (valeurs à zéro, ou un total
  à 480 kcal là où 100 g x poids donne 410).
- **Partout** : un produit sans protéines publiées, ou à zéro calorie, n'entre
  pas dans le classement.

### L'enseigne dont le tableau est décalé d'une case

**Starbucks** donne ses boissons par portion sur sa carte en ligne. Leur
brochure PDF, elle, ne les donne que pour 100 g, avec la taille des gobelets
en millilitres : passer des millilitres aux grammes, ce serait supposer une
densité, et pour un cappuccino dont la moitié du gobelet est de la mousse, ce
serait faux de beaucoup. On ne publie donc rien depuis ce PDF.

Sur la carte, chaque fiche sert dix valeurs : énergie en kJ, énergie en kcal,
matières grasses, dont saturées, glucides, dont sucres, fibres, protéines,
sel, caféine. Pour une bonne partie des boissons, Starbucks n'en publie que
neuf, et les étiquettes ne glissent pas avec. Leur propre site annonce alors
**77,70 g de sel dans un matcha glacé** (c'est la caféine, en milligrammes) et
**4 kcal pour un cappuccino Grande** (c'est le chiffre des kJ qui manque
devant).

On ne devine pas, on lit de deux façons et on exige qu'une seule tienne :

- **lecture directe**, les dix valeurs sont là : il faut alors que le rapport
  kJ / kcal fasse 4,184 et que les macros retrouvent l'énergie en 4-4-9 ;
- **lecture décalée**, il n'y en a que neuf : l'énergie en kcal est dans la
  case des kJ et tout le reste suit d'un cran. Sans kJ il ne reste qu'un seul
  contrôle, le 4-4-9, donc il est serré à 12 %.

Si les deux lectures tiennent, ou aucune, la ligne saute. 99 boissons sont
passées, dont 69 relues décalées.

Trois choses confirment cette relecture sans qu'on ait rien à supposer : la
case du sel y devient la caféine, et elle vaut zéro pour les Frappuccino sans
café et pas zéro pour ceux au café ; cette caféine grandit avec la taille du
gobelet dans le même rapport que les doses d'espresso ; et les calories d'une
même boisson se remettent à grandir du Short au Venti.

Ce dernier point est devenu un contrôle à part entière. Il a écarté les
Caramel Butter Vanilla Hot et Iced Chocolate, dont les chiffres **baissent**
quand le gobelet grandit : 127 kcal en Short, 96 en Venti.

### Le grand format qui reprend la ligne du petit

**KFC** sert sa table nutritionnelle complète d'un coup, et c'est la source la
mieux fournie de la base : chaque valeur deux fois, pour 100 g et par portion.
On est passé de 9 produits relevés à la main à 200.

Le poids de la portion n'est pas un chiffre que KFC imprime, c'est le leur
divisé par le leur. On le publie quand même, parce qu'il est surdéterminé :
les calories, les protéines, les glucides et les lipides doivent **tous les
quatre** tomber sur le même poids à 8 % près avant qu'une ligne passe. Les
9 produits relevés à la main l'an dernier ressortent au chiffre près.

Et puis il y a ce que la table dit de travers. KFC recopie parfois la ligne du
produit à l'unité dans celle du bucket : leur Bucket 20 Tenders® pèse 265 g et
fait 730 kcal, exactement comme 5 Tenders®. Un grand format qui ne pèse pas
plus que le petit qu'il contient ne peut pas être juste, donc la ligne du
bucket saute et celle du produit à l'unité reste, parce que c'est elle qui est
corroborée. Cinq buckets écartés comme ça.

### Quand leurs deux chiffres d'énergie se contredisent

**Pret A Manger** publie tout, et deux fois : par portion et pour 100 g, avec
l'énergie en kJ et en kcal. Trois lectures du même produit, donc trois
contrôles — le poids, que chaque macro doit retrouver pareil d'une colonne à
l'autre ; l'énergie contre les macros en 4-4-9 ; et le rapport kJ / kcal à
4,184.

Ce qui est nouveau, c'est ce qu'on fait quand les deux derniers ne sont pas
d'accord entre eux. Ça veut dire que c'est **leur** colonne kJ et **leur**
colonne kcal qui se contredisent. On ne devine pas laquelle est bonne : on
fait trancher les macros, qui sont un troisième témoin.

- **Coco & Myrtille Bowl** : 354 kcal annoncés, mais leurs kJ en disent 340.
  Les macros, elles, calculent 355. Les macros confirment les kcal, donc c'est
  leur colonne kJ qui est fautive — et on ne publie pas de kJ. Le produit entre.
- **Falafel Mezze box** : 2 168 kcal annoncés, 1 974 d'après leurs kJ,
  1 926 d'après leurs macros. Cette fois ce sont les deux autres témoins qui
  s'accordent contre le chiffre qu'on allait publier. La ligne saute.
- **Boisson pétillante Ginger Beer** : 129 kcal annoncés, 119 des deux autres
  côtés. Même verdict, la ligne saute.

En dessous de 40 kcal la portion, les arrondis de leur tableau avalent toute
l'arithmétique : 5 kcal arrondis, c'est déjà 10 % d'incertitude. Pour ces
produits-là (un macchiato, un thé) il ne reste que l'accord des deux colonnes
sur le poids, et le script le dit.

Le rayon de chaque produit vient de leur propre carte, pas de son nom : les
176 lignes sont classées par Pret, pas par nous.

### L'enseigne qui ne publie que ses calories

**Subway** ne publie ni protéines, ni glucides, ni lipides : une affiche avec
des kcal et une lettre Nutri-Score, et c'est tout. Ses 43 lignes entrent donc
en `partiel`. Concrètement, dans l'app :

- elles apparaissent sur la carte et au comptoir, avec leurs calories et la
  mention **« protéines non publiées »** sur chaque ligne ;
- elles ne sont **jamais** proposées comme alternative dans un swap ;
- elles ne sont pas dans le classement au rendement protéique, et quand on
  filtre sur Subway l'app écrit pourquoi au lieu d'afficher une liste vide ;
- au comptoir, faute de protéines à classer, les plats sont triés du moins
  cher au plus cher en calories.

Leur affiche est une affiche, pas un tableau : les noms, les valeurs et les
listes d'ingrédients sont posés à des endroits qui n'ont rien à voir avec
l'ordre de lecture, et le texte extrait sort mélangé. On lit donc les
coordonnées de chaque morceau et on recolle par la géométrie. La garantie est
là : le script compte d'abord tous les « NNN Kcal » de l'affiche, puis
vérifie qu'il a su donner un nom à chacun. S'il en reste un seul sans nom, ou
si deux produits se retrouvent avec le même, il s'arrête au lieu de publier un
chiffre rangé en face du mauvais produit. 25 chiffres relus sur 25.

Les SUB 30 cm viennent de leur propre consigne, écrite sur l'affiche :
« Doubler les valeurs Kcal pour une portion SUB 30cm ». Ce n'est pas une
estimation de notre part, c'est la règle que Subway donne.

### Les chiffres qui n'étaient pas où on les cherchait

Deux enseignes ont une page « nutrition » qui ne contient aucun chiffre.

**Starbucks** renvoie vers deux PDF. Celui de la nourriture ne donne pas la
valeur de la portion : il donne les valeurs pour 100 g et, à côté, le poids de
la portion. La portion se calcule donc exactement, ce n'est pas une estimation.
Restaient trois pièges dans leur tableau : des cellules vides qui décalent les
colonnes, l'espace des milliers qui fait lire « 1 839,0 » comme deux nombres,
et un poids de portion à 400 g qui donnerait un produit à 1 648 kcal. Pour les
colonnes décalées, on essaie toutes les façons de replacer les trous et on ne
garde la ligne que si **une seule** lecture est cohérente ; deux lectures
possibles, on écarte. Quatre lignes écartées sur 82.

**Domino's** ne publie publiquement que des lettres Nutri-Score, dessinées dans
un PDF. Les vraies valeurs sont dans l'app de commande, une fois un magasin
choisi, repliées sous « Infos nutritionnelles & allergènes » de chaque
produit. Elles y sont complètes, et surtout elles y sont **deux fois** : pour
100 g, et pour le produit entier. Les deux tableaux se contrôlent donc l'un
l'autre — le produit entier divisé par les valeurs pour 100 g donne le poids,
et ce poids doit sortir le même qu'on le calcule depuis les calories, les
protéines, les glucides ou les lipides.

Ce contrôle a trouvé trois choses dans leur table, et aucune n'est un détail :

- des lignes servies à plusieurs tailles à la fois. Une Medium et une Large ne
  peuvent pas peser la même chose, et on ne choisit pas à leur place laquelle
  des deux le chiffre décrit : 26 lignes écartées, dont toute la pâte cheesy ;
- des Large qui ne pèsent pas plus que la Medium, leur table recopiant une
  taille sur l'autre. Une Pizza Crousty Large y est donnée à 152 kcal, soit
  60 g de pizza. 8 lignes écartées ;
- un Sprite « 1,25 L » dont les chiffres décrivent 33 cl.

Le poids calculé ne sort pas du contrôle : il ne va pas dans l'app. Domino's ne
publie pas le poids de ses pizzas, donc nous non plus.

### Les adresses qu'on ne pouvait pas lire, et comment on les a eues

`restaurants.mcdonalds.fr` est protégé par DataDome et bloque autant les
requêtes directes que le navigateur. Le site de KFC ne rend que son menu de
navigation sous protection anti-robot. Leurs listes de restaurants sont donc
inaccessibles.

On est passé par deux sources publiques, pour la géographie seulement :

1. **OpenStreetMap**, via l'API Overpass, donne les enseignes de Paris avec
   leurs coordonnées. C'est une carte ouverte tenue par des contributeurs, pas
   la liste officielle de l'enseigne. Pour des macros, on n'en voudrait pas.
   Pour un point sur une carte, c'est vérifiable, c'est déjà le fond de carte
   de l'app, et une adresse fausse se voit tout de suite sur le terrain.
2. **La Base Adresse Nationale** (`api-adresse.data.gouv.fr`), le fichier
   officiel des adresses françaises, complète la rue quand OpenStreetMap n'a
   que des coordonnées. Seuls 19 McDonald's sur 82 avaient une rue ; la BAN en
   a rendu 75. Au-delà de 40 m entre le point et l'adresse trouvée, on écarte
   plutôt que de trancher : 4 McDonald's sont tombés là-dedans.

Quand on a la liste officielle de l'enseigne (Burger King, Pokawa, EXKi,
Cojean), elle gagne toujours. OpenStreetMap ne sert que là où on n'a rien.

## Coût de fonctionnement

Zéro. Aucun appel à un modèle d'IA quand quelqu'un ouvre l'app : tout est
précalculé dans `data.js`, et les distances se calculent dans le téléphone.
Les tuiles de carte viennent d'OpenStreetMap, sans clé ni compte. L'hébergement
tient sur GitHub Pages ou Cloudflare Pages gratuitement. Le coût ne suit pas le
nombre de visiteurs, il suit le nombre de produits.

La géolocalisation exige HTTPS. En local, `localhost` suffit ; en ligne, GitHub
Pages et Cloudflare Pages sont en HTTPS par défaut, donc rien à faire.

## Comment ajouter des données

```powershell
python outils/build-adresses.py
```

```powershell
python outils/build-data.py
```

`outils/parse_*.py` lit chaque source et écrit son JSON dans `outils/sources/`.
`outils/build-adresses.py` rassemble les adresses des enseignes, garde
l'Île-de-France, remet une casse lisible sur les fiches en MAJUSCULES et
dédoublonne par coordonnées, dans `outils/sources/adresses.json`. Une fiche sans
nom, sans rue ou sans coordonnées est écartée : sans coordonnées, pas de
distance, donc pas de place dans l'écran principal.
`outils/build-data.py` fusionne tous ces JSON en `data.js` : identifiants,
catégories, dernier recoupement énergie / macros. `data.js` ne s'édite jamais
à la main.

### Une enseigne qui publie une brochure PDF

```powershell
python outils/parse-mcdo.py
```

Le script lit le PDF en mode `layout` (indispensable : les tables sont sur
deux colonnes), extrait énergie, protéines, glucides et lipides, puis
**rejette toute ligne incohérente** en recalculant les kcal par produit à
partir des kcal pour 100 g multipliées par le poids. Au-delà de 8 % d'écart,
la ligne est écartée plutôt que publiée. C'est ce contrôle qui rend la base
digne de confiance.

### Un restaurant qui affiche ses macros sur sa carte

À faire sur le terrain, et c'est le vrai actif du projet : une liste d'adresses
vérifiées ne se scrape pas. Avec l'écran « Tu es où ? », chaque adresse ajoutée
vaut davantage que dix produits de plus chez une enseigne déjà couverte.

1. Photographier la carte avec les valeurs visibles.
2. Relever l'adresse **et les coordonnées** (un clic droit sur Google Maps les
   donne) : sans coordonnées, l'adresse ne peut pas être classée par distance.
3. Ajouter l'entrée avec `niveau: "affiche"` et la date de relevé.
4. Garder la photo comme preuve.

Un mail au restaurant marche souvent mieux qu'on croit : un établissement qui
affiche ses macros le fait pour attirer exactement cette clientèle, donc il
envoie son tableau volontiers.

## Hors ligne

L'app est faite pour servir sans réseau, parce qu'un sous-sol de centre
commercial n'a pas de 4G et c'est exactement là qu'on cherche quoi manger.

| Sans connexion | Ça marche ? |
|---|---|
| Ouvrir l'app | oui, tout est dans le téléphone |
| Les 336 produits et leurs macros | oui, `data.js` est en cache |
| Les 110 adresses et les distances | oui |
| Le GPS et le suivi en direct | oui — le GPS parle aux satellites, pas au réseau |
| Le moteur de swap, les objectifs | oui |
| Le fond de carte | seulement les quartiers déjà ouverts |

Un service worker (`sw.js`) met l'app, les données, Leaflet et les polices dans
le téléphone à la première visite. Les tuiles de carte déjà vues sont gardées
aussi, 400 au maximum, les plus anciennes sont jetées. Un quartier jamais ouvert
restera gris : on ne télécharge pas la carte de Paris en douce, et l'app le dit
à l'écran au lieu de laisser croire à une panne.

Les polices sont dans `polices/`, pas chez Google : une app ouverte sans réseau
qui perd sa typographie, c'est la moitié de son identité en moins.

**En publiant une mise à jour, change `VERSION` en haut de `sw.js`.** Sinon les
téléphones continueront de servir les anciens fichiers depuis leur cache.

## Mise en ligne

GitHub Pages, branche `main`, racine du dépôt, HTTPS forcé. Un `git push` suffit,
le site se reconstruit tout seul en une minute.

```powershell
git add -A; git commit -m "ce que j ai change"; git push
```

L'icône de l'écran d'accueil est dans `icones/`, générée par un script sans
bibliothèque d'images. Sans elle, iOS colle une capture de la page à la place.

## Structure

```
index.html                 écrans
app.css                    tokens de design (repris d'Assietto)
app.js                     position, carte, comptoirs autour, objectifs, swap
data.js                    la base, générée puis vérifiée - ne pas éditer
manifest.json              PWA
sw.js                      le cache hors ligne - changer VERSION a chaque mise a jour
polices/                   Plus Jakarta Sans et Sora, servies depuis le projet
polices.css                les @font-face qui vont avec
icones/                    l icone de l ecran d accueil, 180 / 192 / 512
vendor/leaflet.js          Leaflet 1.9.4, servi depuis le projet
vendor/leaflet.css         idem
outils/build-data.py       fusionne les sources en data.js
outils/build-adresses.py   fusionne les adresses, filtre l'Île-de-France
outils/build-adresses-osm.py  McDonald's, KFC, Starbucks, Domino's, Five Guys, via OpenStreetMap + BAN
outils/parse-mcdo.py       McDonald's, depuis la brochure PDF officielle
outils/parse_bk.py         Burger King, depuis les fiches produit
outils/parse_cojean.py     Cojean
outils/parse_exki.py       EXKi
outils/parse_pokawa.py     Pokawa
outils/parse_fiveguys.py   Five Guys, depuis leur PDF
outils/parse_starbucks.py  Starbucks, depuis leur PDF
outils/parse_dominos.py    Domino's, depuis la capture de leur app de commande
outils/parse_subway.py     Subway, depuis les coordonnées de leur affiche PDF
outils/parse_pret.py       Pret A Manger, depuis les fiches de pretamanger.fr
outils/parse_kfc.py        KFC, depuis la table nutritionnelle de leur carte
outils/parse_starbucks_menu.py  Starbucks, les boissons de leur carte en ligne
outils/sources/            les JSON vérifiés, un par enseigne + adresses.json
outils/sources/brut/       les pages relevées sur les sites, pour pouvoir relancer
```

## Design

Repris d'Assietto pour ne pas avoir l'air d'un template généré : Sora pour les
titres et les chiffres, Plus Jakarta Sans pour le corps, accent indigo
`#5B6CFF` sur une palette neutre froide, rayons 6/10/16/24, ombres très
douces, mode sombre écrit dès le départ.

## Ce qui reste à faire

- [ ] **La grande base** : OpenStreetMap recense 14 845 lieux de restauration
      à Paris, dont 735 appartenant à 154 enseignes identifiées. C'est la
      feuille de route : voir lesquelles publient leurs macros, dans l'ordre
      de leur présence réelle dans la rue
- [ ] Les plats dont seul le poids de viande est annoncé (Hippopotamus et
      compagnie) : calculer les protéines depuis la table Ciqual de l'ANSES,
      publier la viande seule et jamais un total de plat sous-estimé
- [ ] Le reste de la carte KFC : leur site coupe les requêtes, il faut y
      retourner lentement
- [ ] Starbucks France : les valeurs existent sur starbucks.fr mais ne sont
      chargées qu'après coup, il faut passer par un navigateur
- [ ] Les petits restaurants indépendants qui affichent leurs macros
      (travail de terrain, c'est le vrai actif)
- [ ] Le vrai temps de marche, si on trouve une source d'itinéraires gratuite
- [ ] Bouton « envoie la photo du menu » pour les signalements, validés à la
      main avant publication
