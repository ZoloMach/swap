# Audit de la base Swap

Audit du 11 décembre 2026 sur `data.js` (3 373 produits, 20 enseignes). Lecture seule : aucun fichier du projet n'a été modifié, sauf ce rapport. Les chiffres viennent de scripts jetables sur `PRODUITS`, plus une lecture de `outils/build-data.py` pour trouver la cause des erreurs de catégorie.

## Verdict

**Le propriétaire a raison : la base n'est pas bonne. Mais ce ne sont pas les chiffres recopiés qui sont faux, ce sont les produits, leur catégorie et leur unité.**
Sur 3 328 produits testables, 3 323 passent le contrôle 4-4-9 à 25 % près : calories et macros sont fidèles aux sources.
Ce qui casse les recommandations : environ 100 produits dans la mauvaise catégorie, environ 175 produits dont les kcal sont ceux d'un gâteau entier, d'un plateau ou d'un lot, 159 pizzas Domino's sans aucune part possible, et Subway sans protéines (43 produits).

## 1. Tableau par enseigne

Colonnes : nombre de produits, puis combien ont des protéines, des allergènes, un poids, un prix. « kcal=0 » : produits à zéro calorie (tous des boissons). « Cat. fausses » : cas relevés à la main (section 3). « Entiers/lots » : produits dont les kcal semblent couvrir un gâteau entier, un plateau, un lot ou un seau (section 6, comptage par mots-clés et seuils, donc approximatif). « Noms sales » : majuscules, entités HTML, caractères invisibles, doubles espaces, « (Large, pate fine) », astérisque.

| Enseigne | Produits | Protéines | Allergènes | Poids | Prix | kcal=0 | Cat. fausses | Entiers/lots | Noms sales | Gravité |
|---|---|---|---|---|---|---|---|---|---|---|
| Brioche Dorée | 157 | 157 | 91 | 157 | 0 | 3 | 2 | 6 | 0 | moyenne (boissons incohérentes) |
| Burger King | 102 | 102 | 85 | 102 | 0 | 0 | 2 | 0 | 2 | faible |
| class'croute | 263 | 263 | **0** | 263 | 0 | 0 | 3 | 14 | 4 | haute (14 desserts entiers, 0 allergène) |
| Cojean | 74 | 74 | 21 | 74 | 0 | 0 | 10 | 0 | 9 | haute (10 mal classés sur 74) |
| Dayz | 26 | 26 | **0** | **0** | 26 | 0 | 7 à vérifier | 0 | 0 | moyenne |
| Domino's | 177 | 177 | 169 | **0** | 0 | 0 | 0 | 159 pizzas entières | 148 | haute (unité) |
| EXKi | 68 | 68 | **0** | 68 | 0 | 0 | 1 | 0 | 4 | moyenne (0 allergène) |
| Five Guys | 25 | 25 | 11 | **0** | 0 | 0 | 5 composants | 2 | 0 | moyenne |
| KFC | 199 | 199 | 191 | 199 | 0 | 0 | 8 | 8 | 2 | haute (wrapper 981 kcal en boisson, seaux faux) |
| Liife | 22 | 22 | **0** | **0** | 21 | 0 | 13 (« autre ») | 0 | 22 | moyenne |
| McDonald's | 48 | 48 | 11 | 34 | 0 | 5 | 0 | 0 | 0 | moyenne (48 produits seulement, thé faux) |
| La Mie Câline | 137 | 137 | 137 | 137 | 0 | 0 | 5 (« autre ») | 23 | **137** | haute (cafés en poudre, 23 entiers, noms en capitales) |
| PAUL | 354 | 354 | 340 | 354 | 60 | 0 | 10 | 85 | 0 | haute (traiteur et parts mélangés) |
| Pokawa | 52 | 52 | 32 | **0** | 0 | 0 | 0 | 0 | 1 | faible |
| Pomme de Pain | 46 | 46 | **0** | 46 | 0 | 0 | 1 | 0 | 0 | moyenne (0 allergène) |
| Pret A Manger | 176 | 175 | 98 | **0** | 0 | 0 | 3 | 4 | 6 | moyenne |
| Quick | 157 | 157 | 92 | 153 | 0 | 0 | 18 | 24 | 3 | haute (15 milkshakes et glaces classés « burger ») |
| Starbucks | 177 | 177 | 55 | 78 | 0 | 0 | 1 | 0 | 0 | faible |
| Subway | 43 | **0** | **0** | **0** | 0 | 0 | 0 | 2 | 0 | critique |
| Supermarché | 1 070 | 1 070 | 753 | 1 070 | 0 | 0 | 17 | 4 | 1 | moyenne (paquets de tortillas, produits hors Paris) |
| **Total** | **3 373** | **3 329** | **2 086** | **2 735** | **107** | **8** | **~101** | **~176** | **339** | |

Lecture rapide :
- Protéines manquantes : 44 produits (43 Subway, 1 Pret : « Smoothie Ananas Coco »).
- Allergènes absents : 1 287 produits (38 %). Six enseignes sont à zéro : class'croute (263), EXKi (68), Pomme de Pain (46), Subway (43), Dayz (26), Liife (22). Pour l'application, « absent » veut dire « inconnu », pas « aucun allergène » : à ne jamais afficher comme sûr.
- Poids absents : 638 produits (19 %). Aucun poids pour Domino's, Five Guys, Liife, Dayz, Pokawa, Pret, Subway ; 14 sur 48 chez McDonald's ; 99 sur 177 chez Starbucks (les boissons).
- Prix : seulement 107 produits (PAUL 60, Dayz 26, Liife 21). Aucun prix ailleurs.

## 2. Chiffres invraisemblables

### 2.1 Règle 4-4-9
- 3 328 produits testés (les 44 sans protéines et 1 sans glucides sont exclus).
- Écart de plus de 25 % et de plus de 10 kcal : **5 produits** seulement.
- Écart de plus de 15 % : 15 produits (les 5 ci-dessous, plus 10 cas à 15-22 %, surtout des soupes, des salades et des petits plats).

| Enseigne | Produit | kcal | P / G / L | 4-4-9 donne | Écart |
|---|---|---|---|---|---|
| McDonald's | Le Thé 40 cl | 8 | 2 / 2 / 2 | 34 | +325 % |
| McDonald's | Le Thé 20 cl | 4 | 1 / 1 / 1 | 17 | +325 % |
| Burger King | Café allongé | 34 | 1,6 / 1,1 / 1,4 | 23 | -31 % |
| Burger King | Double expresso | 48 | 2,2 / 1,6 / 2 | 33 | -31 % |
| Supermarché | La salade composée (Franprix) | 50 | 4,3 / 2 / 0 | 25 | -50 % |

Le thé McDonald's est probablement faux : un thé nature n'a ni 2 g de lipides ni 2 g de protéines. C'est le seul vrai doute sur un jeu de macros.

Attention : passer 4-4-9 ne prouve pas que l'unité est la bonne. Les cafés Mie Câline (section 5) passent le contrôle avec des macros de poudre.

### 2.2 Autres tests
- **kcal = 0 sur de la vraie nourriture : aucun cas.** Les 8 produits à zéro sont des boissons (3 boissons Brioche Dorée : San Pellegrino, Seven Up, Vittel ; 5 boissons McDonald's). À vérifier : « Seven Up 50 cl » à 0 kcal n'est vrai que pour la version sans sucre.
- **Très petits kcal hors boisson** : « Petite Salade » KFC (12 kcal) et Quick (11 kcal), « Funny Carottes » Quick (15 kcal), « DONUT » Mie Câline (4,4 kcal pour 1 g : produit mal lu), « Bonbons Mermaid » Starbucks (13 kcal pour 4 g).
- **Protéines absurdes (plus de 60 g sur un sandwich) : aucune.** Le maximum d'un sandwich est 58,9 g, mais c'est un paquet de wraps de 320 g (voir 6.4). 57 g pour la « SALADE HYPER PROTÉINÉE » Liife (745 kcal, plausible), 51 g pour un bowl Pokawa. Les valeurs au-dessus de 60 g sont des pizzas entières Domino's, des seaux KFC ou des gâteaux entiers : erreurs d'unité (sections 5 et 6), pas de macros.
- **Doublons de même id : 0.** Mais voir 2.3.

### 2.3 Doublons et quasi-doublons
59 groupes (126 produits) d'une même enseigne partagent exactement les mêmes kcal et macros. Beaucoup sont légitimes (thé vs thé, glacé vs chaud). Les vrais doublons ou valeurs suspectes :

- **KFC, seaux** : « 8 Hot Wings », « Bucket 32 Hot Wings » et « Bucket 50 Hot Wings » ont tous les trois 1 295,4 kcal, 60,5 g de protéines, 352 g. Un seau de 50 ne pèse pas 352 g : les seaux ont reçu les chiffres d'une autre portion. Idem « Creamy Cheetos », « Creamy Cheetos Fries » et « Creamy Cheetos Fries Bacon » (524,2 kcal, 182 g les trois), « Kentucky Curly Fries » et « avec Bacon » (453,1 kcal : le bacon n'est pas compté).
- **KFC, même nom, deux fiches** : « Tower Original » (754 et 723 kcal), « Tower Raclette & Bacon » (749 et 795), « Crousti'Kream Twix » (357,8 les deux, `kfc-crousti-kream-twix` et `-2`), « Nutella Muffin » et « Muffin Nutella® » (414 kcal, 93 g).
- **Burger King** : « King Fusion Dubaï Style » et « Extra King Fusion Dubaï Style » (388 kcal, 201 g identiques), « Red Bull Mûre Givrée & Vanille » et « Red Bull Wings Cup » (115 kcal, 250 g).
- **Quick** : « Cannette Minute Maid Pomme » et « Nectar de Pomme » (149 kcal).
- **PAUL, produit à l'unité et son plateau** : « Le fromage blanc framboises » et « Le plateau de 8 fromages blancs framboises » (132,4 kcal, 174 g les deux), « Le benoîton au fromage » et « plateau de 8 » (185 kcal, 50 g), « La madeleine » et « plateau de 12 madeleines » (217,2 kcal), « Le muffin au chocolat noir » et « plateau de 12 muffins » (542,8 kcal, 118 g), « Le bircher » et « plateau de 14 birchers », « La briochette » et « plateau de 12 briochettes ». Ces 6 plateaux ont les chiffres d'une seule pièce.
- **PAUL, capsules** : « Capsules Décafeiné », « Espresso » et « Ristretto » : 188,7 kcal, 80 g, les trois.
- **PAUL, pains** : « Le pain court » et « Le pain platine » (1 083,9 kcal, 400 g).
- **Brioche Dorée** : « Café latte » et « Café latte noisette » ont les mêmes chiffres dans les 3 tailles (209, 158, 120 kcal) : le sirop noisette n'est pas compté.
- **Supermarché** : 25 groupes (51 produits) à chiffres identiques, souvent le même produit sous deux marques ou deux noms (« Salade riz et thon » Casino / Leader Price ; « Salade Caesar » Bistro Vite / Chef to go ; deux fiches « Sandwich club Duo Jambon Beurre x2 » Netto / Monique Ranou à 305 kcal). Plus 7 produits au même nom et aux chiffres différents (« Tarte chèvre épinard » Carrefour 864,5 / 833 ; « Taboulé à l'orientale » Tout Feu Tout Frais 772 / 716).
- **Quasi-doublons par nom** (même produit écrit autrement, kcal à 10 % près) : 11 paires en supermarché (« Onigiri au Saumon cuit teriyaki » / « Onigiri saumon cuit teriyaki », « Tarte chèvre & épinards » / « Tarte Chèvre et Épinards »), « Divin - Le bonbon acidulé sans sucre » / « Le bonbon sans sucre » (Cojean, 157 kcal), « El Tex-Mex Boxmaster Spicy » / « Spicy Guacamole » (KFC).

## 3. Catégories fausses

### 3.1 Cause
`outils/build-data.py` (lignes 293 à 345) classe par **expressions régulières appliquées dans l'ordre**, la première qui touche gagne. Trois règles font le plus de dégâts :
- la règle `boisson` contient `noisette`, `cafe|café`, `cacao`, `\d+\s*cl\b`, `capsules` : tout produit au café ou à la noisette tombe en boisson avant d'arriver à la règle `dessert` (« croissant choco-noisettes », « éclair au café », « Sundae Chocolat-Noisette », « Brownie noix noisette »).
- la règle `sauce` passe avant presque tout : « moutarde » ou « sauce » dans un nom de sandwich ou de plat suffit (« Sandwich poulet moutarde », « Kentucky Fries Sauce Creamy »).
- la règle `dessert` contient `yaourt`, `chocolat`, `galette`, `crêpe`, `flan`, `tarte` et passe avant `plat` et `sandwich` : « Taboulé au poulet curry doux & yaourt grec » devient un dessert.

Les enseignes avec des rayons propres (Quick, class'croute, Pret, Liife) ont leurs propres erreurs, venues du rayon du site source.

### 3.2 Boissons qui sont de la nourriture (26 cas)

| Enseigne | Produit | Catégorie actuelle | kcal | Devrait être |
|---|---|---|---|---|
| KFC | The Wrapper Orinal | boisson | 981 | sandwich |
| KFC | Muffin Choco Noisette | boisson | 438 | dessert |
| KFC | Sundae Chocolat-Noisette, Mini Sundae Chocolat noisette, Sundae Oasis Tropical, Mini Sundae Oasis | boisson | 276 / 138 / 211 / 136 | dessert |
| Cojean | Poulet, crème champignon, polenta & noisette | boisson | 620 | plat |
| Cojean | Lentille verte épinard 30cl | boisson | 154 | plat (soupe) |
| Cojean | Brownie noix noisette*, Cookie Noir noisette | boisson | 341 / 419 | dessert |
| Cojean | Dessert végétal chocolat 58% cacao | boisson | 175 | dessert |
| PAUL | Le millefeuille café individuel, Le sablé chocolat au lait et noisette, Le macaron café, L'éclair au café, La bûchette roulée au café | boisson | 447 / 445 / 384 / 279 / 292 | dessert |
| PAUL | Le croissant choco-noisettes | boisson | 394 | petit-déjeuner |
| PAUL | Capsules Décafeiné, Espresso, Ristretto PAUL | boisson | 189 chacune | à sortir (boîte de capsules à préparer) |
| Burger King | Donut Chocolat Noisette, Muffin Chocolat Noisette | boisson | 313 / 391 | dessert |
| Pomme de Pain | Beignet chocolat noisette | boisson | 518 | dessert |
| Starbucks | Yaourt saveur fraise | boisson | 60 | dessert |
| Brioche Dorée | Supplément chantilly, Sirop vanille | boisson | 102 / 68 | composant, pas un produit |

Une règle de contrôle simple aurait attrapé la plupart : une « boisson » à plus de 1,3 kcal par gramme est suspecte, et 24 produits en `boisson` dépassent 400 kcal.

### 3.3 Boissons ou desserts classés « burger » (Quick, 15 cas)
« Milkshake parfum Vanille / Fraise / Caramel salé / Chocolat / Mangue Fruit du Dragon » (5), « MilkShake Gourmand » (4), « Milshake Bubble Gum » : 10 boissons en catégorie `burger` (199 à 389 kcal). « MIX MANIA M&M's Cacahuète / KitKat / SKITTLES / M&M's Choco » : 4 glaces en `burger`. Un utilisateur qui cherche un burger verra des milkshakes.

### 3.4 Faux « sauces » (6 cas) : plats classés comme sauces
| Enseigne | Produit | kcal | Devrait être |
|---|---|---|---|
| EXKi | Sandwich poulet moutarde | 581 | sandwich |
| Cojean | Mini champignons grillés et sauce thaï à la cacahuète | 416 | plat ou accompagnement |
| KFC | Kentucky Fries Sauce Creamy | 501 | accompagnement (frites) |
| Quick | Quick'n Toast Lesieur SQUEEZE | 935 | hors périmètre (flacon de 220 g) |
| Quick | Suprême SQUEEZE | 944 | idem |
| Quick | Giant Lesieur SQUEEZE | 1 485 | idem |

À l'inverse, les sauces vraies sont presque toutes bien classées : McDonald's (9), Burger King (4), Domino's (5), KFC (3), Starbucks (4 : confitures, miel, sirop). Je n'ai trouvé aucune sauce restée en `plat`. En revanche « Sauce Caesar » Maille (supermarché, 602 kcal pour 200 g) et « Vinaigrette balsamique supplementaire » (class'croute, 135 kcal) sont classées `salade`.

### 3.5 Autres incohérences de rôle
- **Dessert ou autre mal rangé** : « Taboulé au poulet curry doux & yaourt grec » (Cojean, 684 kcal, classé dessert, devrait être plat ou salade), « Part de Cake » (class'croute, classé plat, devrait être dessert), « Box Mix Cookie » (Pret, 411 kcal, plat), « Boîte de pastel de Nata » (Pret, 1 050 kcal, plat), « Morning Box Viennoiseries (4 recettes) » (Pret, plat), « P'tite Pomme à Croquer » (KFC, sandwich).
- **Pizza en burger** : « La part de pizza royale » (PAUL, burger, 801 kcal).
- **Cojean, confiseries** : « Divin - Le bonbon acidulé sans sucre » et « Le bonbon sans sucre » (157 kcal pour 50 g) sont en `accompagnement`. « Cajou curry de Madras » est en `plat` à 246 kcal pour 40 g (une poignée de noix).
- **Quick, « salade » qui ne sont pas des salades** : « Doritos Loaded Nacho Cheese » (613 kcal), « Accompagnement cup kiri », 2 dosettes de sauce salade, « Funny Carottes », « Tomates cerises ».
- **Quick, « accompagnement »** : 4 « La Quick Box » (895 à 984 kcal avec wings et dips) sont des repas, pas des accompagnements.
- **Dayz (à vérifier)** : 7 produits en `accompagnement` ont de 19 à 39 g de protéines et 159 à 491 kcal : « Poulet tahini » (310 kcal, 37 g), « Poulet M&D » (273 kcal, 39 g), « Poulet cacahuètes », « Poulet miso sésame », « Julienne miso citron », « Mayak Tofu », « Halloumi grillé sumac menthe ». Si Dayz les vend comme garnitures d'un bowl, la catégorie est juste mais l'application doit le savoir. Sinon ce sont des plats.
- **Liife** : 13 produits sur 22 sont en `autre`, dont 5 boissons sans alcool (« ANTI-MOJITO », « R.EVE », « BASIC BEACH », « BLOODY BERRY », « VÉRITÉ SI JE MANGUE ») et 8 plats (« LOW CARB », « MUSCLE UP », « HUEVOS RANCHEROS », etc.). Le rôle `autre` n'a pas de sens dans un plateau.
- **Mie Câline** : 5 produits en `autre` (« BISCUIT APERITIF », « MINI PAIN CHOC », « MINI PISTOLLE », « MINI PAIN RAISIN », « MINI COOKIZ PEPITES »).
- **Five Guys, composants** : « Steak de boeuf (1 galette) » (195 kcal), « Bacon (1 tranche) », « Pain a hamburger », « Hot Dog (la saucisse) », « Base du Milkshake » sont marqués `composant`. S'ils sont proposés comme produits à manger seuls, c'est faux.
- **Supermarché** : 16 paquets de wraps ou de tortillas nus, de 320 à 380 g et de 886 à 1 206 kcal, classés `sandwich` (voir 6.4), et la « Sauce Caesar » Maille.
- **Pizzas PAUL** : « La pizza ... découpée, 48 parts » est à 60 à 75 kcal la part, alors que « La part de pizza 4 fromages » est à 1 025 kcal pour 295 g (c'est une pizza entière appelée « part »).

Je n'ai pas pu relire un par un les 1 070 produits du supermarché : le contrôle a été fait par mots-clés (sandwich, wrap, quiche, taboulé, sauce) et n'a trouvé que les cas ci-dessus.

## 4. Trous

### 4.1 Subway (confirmé)
43 produits, 0 protéine, 0 glucide, 0 lipide, 0 poids, 0 allergène. Les 43 portent `partiel: true`. Seules les kcal existent.
- 18 recettes existent en deux tailles : le SUB 30 cm vaut exactement 2 fois le SUB 15 cm sur les 18 paires. Ce n'est pas une donnée Subway mesurée, c'est la consigne de l'affiche, appliquée par calcul.

### 4.2 Autres trous
| Trou | Enseignes | Ampleur |
|---|---|---|
| Aucun allergène | class'croute, EXKi, Pomme de Pain, Subway, Dayz, Liife | 468 produits |
| Allergènes à moitié | Cojean (21/74), Starbucks (55/177), Brioche Dorée (91/157), Five Guys (11/25), McDonald's (11/48), Pret (98/176), Quick (92/157), Pokawa (32/52) | 455 produits sans |
| Aucun poids | Domino's, Five Guys, Liife, Dayz, Pokawa, Pret, Subway | 521 produits |
| Poids partiel | McDonald's (14 sans), Starbucks (99 sans, toutes les boissons), Quick (4 sans : Fanta, Tropico, Sprite, Café latte) | 117 produits |
| Aucun prix | toutes sauf PAUL (60), Dayz (26), Liife (21) | 3 266 produits |
| Protéines manquantes | Subway (43), Pret (1 : Smoothie Ananas Coco) | 44 produits |

Sans poids, impossible de vérifier l'unité (section 5) : c'est le cas de Domino's, Pret et Pokawa, trois enseignes à gros produits.

### 4.3 Couverture
- **McDonald's : 48 produits seulement** (la source dit 149 colonnes lues, 49 publiées). Absents de la base : McNuggets, Big Tasty, McWrap, salades, McFlurry. 11 plats principaux pour une enseigne qui en a une trentaine.
- **Pokawa** : un seul format (MED, base riz vinaigré avec mangue). Une autre taille ou une autre base change les chiffres.
- **Domino's** : une seule pizzeria (Paris 2), chiffres pour la pizza entière.
- **Dayz et Liife** : un seul point de vente chacun.
- **Supermarché** : 1 070 produits (32 % de la base), pas d'enseigne vendeuse identifiée, 291 marques. 32 produits viennent d'enseignes étrangères ou hors Paris (Marks & Spencer, Co-op, Sainsbury's, Trader Joe's, Aldi et Lidl Allemagne), 58 n'ont pas de marque dans le nom, plusieurs ont un nom anglais ou allemand (« Delikatess-Fleischsalat », « Chicken & Stuffing with Mayonnaise on Malted Bread »). Le supermarché pèse autant que 12 enseignes réunies dans les résultats.

## 5. Unités

### 5.1 Aucune enseigne n'est publiée « pour 100 g »
Test : kcal médianes des plats principaux par enseigne, kcal par gramme, produits à exactement 100 g. Aucune enseigne ne montre le motif « tous les plats entre 150 et 350 kcal ». La médiane des plats principaux va de 348 kcal (EXKi) à 720 kcal (Pokawa). Les produits à poids = 100 g exactement (une quarantaine) sont des desserts ou petits produits de 100 g réels (mousse au chocolat, Danonino, Softy). **Il n'y a donc pas d'enseigne entière passée pour 100 g par erreur.** Les parseurs recoupent déjà les colonnes « 100 g » et « portion ».

### 5.2 Mais il y a des unités mélangées dans une même enseigne

**Mie Câline, cafés en poudre (3 produits).** « CAFE LATTE » : 682 kcal, 45,6 g de protéines, pour 160 g. « CAPPUCCINO NOISETTE S » : 592 kcal pour 139 g. « CAFE NOISETTE » : 145 kcal pour 34 g. Les trois ont exactement 4,26 kcal par gramme : c'est le tableau pour 100 g d'une poudre multiplié par le poids de la boisson. Un café latte à 682 kcal est faux (ordre de grandeur : 150 kcal). Ils passent le contrôle 4-4-9 parce que les macros sont faussées de la même façon.

**Poids de poudre pris pour le poids de la boisson (Quick, Brioche Dorée).** Quick : « Cappuccino Lavazza » 9 kcal pour 22 g, « Mocha Lavazza » 80 kcal pour 34 g, « Chocolat Chaud » 113 kcal pour 33 g. Ces poids ne sont pas ceux d'un gobelet. Même motif à Brioche Dorée sur les cafés crème (« Café crème (simple) » 61 kcal pour 29 g).

**Boissons dont les kcal ne suivent pas le volume.**
- Brioche Dorée : « Oasis tropical 33 cl » = 33,1 kcal, mais « Oasis tropical 50 cl » = 165 kcal (rapport 5 pour un volume 1,5). « Tropicana pomme bio 25 cl » = 319 kcal et 78,5 g de glucides, contre « Jus de pomme 25 cl » = 151 kcal : un jus de pomme n'a pas 31 g de sucre aux 100 ml. « Tropicana bouteille 25 cl » : 239 kcal.
- Quick : « Fizz Fruit du Dragon 35 cl » = 71 kcal, « 50 cl » = 73 kcal (même chose pour le Thé Glacé Cerise : 37 et 38). « Coca Cola » = 84 kcal pour 200 g, mais « Fanta » = 4, « Sprite » = 2 et « Tropico » = 12 sans poids : ce sont sans doute des versions sans sucres dont le nom ne le dit pas. « Café latte » à 6 kcal, sans poids.
- McDonald's : « Le Thé 40 cl » = 8 kcal avec 2/2/2 de macros (voir 2.1).

**PAUL, produits à l'unité et produits de plateau mélangés (le gros cas).** Dans les mêmes 354 produits : « Le plateau de 12 madeleines » = 217 kcal (une madeleine), « Le plateau de 12 muffins au chocolat » = 543 kcal (un muffin), « Plateau de 16 mini tropéziennes » = 97 kcal (une seule), « La pizza provençale découpée, 48 parts » = 60 kcal (une part). Mais « Le plateau de 20 petits pains variés » = 3 446 kcal (le plateau entier, 1 kg), « Plateau de pains au chocolat » = 3 470 kcal (780 g), « Le lot de 40 chouquettes » = 1 668 kcal. La même formule « plateau de N » donne tantôt la pièce, tantôt le total : impossible de les utiliser sans les relire un par un.

**Class'croute, desserts à la part et entiers.** « Part de Tarte aux pommes Bio » = 178 kcal pour 69 g, mais « LA TARTE POMME BIO » = 2 150 kcal pour 825 g. « Tarte au Citron » = 342 kcal pour **776 g** (0,44 kcal/g, impossible pour une tarte : les kcal sont d'une part, le poids est celui de la tarte entière).

**KFC, seaux** : « Bucket 32 Hot Wings » et « Bucket 50 Hot Wings » = 352 g, comme « 8 Hot Wings » (voir 2.3).

### 5.3 Domino's : une pizza entière par produit
- 159 pizzas, dont **148 déclinées en Medium / Large / XL, puis en pâte fine / classique / pan** (la taille et la pâte sont dans le nom). Chaque produit est une pizza **entière**.
- 70 couples de taille testés (Large > Medium, XL > Large) : 0 incohérence. La Large fait de 1,20 à 1,39 fois la Medium.
- Une pizza Medium va de 1 008 kcal (Hawaïenne pâte fine) à 2 398 kcal (Ultimate Meat pâte pan). La plus grosse, Cheesy Crush XL, fait **3 503 kcal** (167 g de protéines, 269 g de glucides, 191 g de lipides). 100 des 159 pizzas dépassent 1 500 kcal ; la médiane de l'ensemble est d'environ 1 740 kcal.
- Pas de nombre de parts, pas de poids, pas de kcal par part. Les 10 « Slizza » (587 à 760 kcal) sont les seuls formats individuels. Les 3 « Box » (1 807 à 2 068 kcal) sont pour plusieurs personnes.
- Conséquence : pour un budget de 600 à 800 kcal par repas, aucune pizza Domino's (hors Slizza) ne peut être recommandée en entier, et l'application n'a aucun moyen de proposer une part (« 2 parts », « 1/4 de pizza »).

## 6. Produits entiers, plateaux, lots (kcal d'un produit pour plusieurs personnes)

Environ **176 produits** (hors Domino's) ne sont probablement pas des portions individuelles : 133 produits à plus de 1 000 kcal hors pizza, dont 49 à plus de 1 500 kcal, plus les plateaux nommés comme tels.

### 6.1 PAUL (85 produits traiteur ou à partager)
Plateaux, lots, « 20 pièces », « 40 pièces », « 8 parts », pains de 400 g. Exemples : « Plateau mixte » (3 321 kcal, 780 g, classé `accompagnement`), « Plateau de pains au chocolat » (3 470 kcal), « Le plateau de 30 petites douceurs » (3 046 kcal), « Le plateau charcuterie fromage » (2 425 kcal, 955 g), « La brioche feuilletée familiale » (2 858 kcal), « Le pain hérisson ail et fromage » (2 342 kcal), « Le plateau de 20 petits pains nature » (2 955 kcal), une douzaine de pains de 400 g à plus de 1 000 kcal (« Le pain de seigle aux noix » 1 385 kcal). Les tartes « 8 parts » sont à la part (350 à 590 kcal) mais leur nom ne les distingue pas des tartes entières.

### 6.2 La Mie Câline (23 produits)
« GALETTE FRANGIPANE 8P » (4 149 kcal), « BUCHE DIVINE CHOCOLAT PRALINE » (3 168), « FLAN CARAMEL AU BEURRE SALE 6P » (3 507), « TARTE CITRON MERINGUEE » (3 184), « GALETTE POMMES 6P » (2 402), « CHEESECAKE SPECULOOS 6/8 PARTS » (2 491), « FLAN VANILLE 6 PARTS » (2 325), « TARTE FEUILLETEE AUX POMMES » (1 949), « BRIOCHE 350 GR » (1 243), plusieurs autres galettes et 7 pains de 330 à 420 g (« PAIN NORDIQUE » 1 232 kcal). Les variantes « INDIVIDUELLE » existent (613, 543 et 663 kcal) : ce sont les bonnes.

### 6.3 class'croute (14 desserts)
« LES DOUCEURS D'ENFANCE - muffin & financier & cake & cookie » (4 456 kcal), « LES DOUCEURS SUCRÉES » (4 139), « La Maurice » (3 920), « LE MOELLEUX CHOCOLAT BIO » (3 710), « LES DOUCEURS D'ENFANCE - muffin & marbré » (3 680), « Box de crêpes à partager » (3 450), « Banana Bread Vegan » (2 980), « Desserts généreux - Finger Moka & Cheesecake » (2 859), « Tarte normande aux pommes et cassis » (2 840), « LA TARTE POMME RHUBARBE » (2 750), « LES GOURMANDISES SUCRÉES » (2 406), « LA TARTE POMME BIO » (2 150), « Box Cookie » (1 917), « LE FLAN » (1 710 kcal, 1 940 g), « Planche Hivernale Gourmande » (1 407). Plus « Indian Summer » (plat, 1 331 kcal pour 359 g).

### 6.4 Autres
- **Supermarché, paquets de tortillas nus (16)** classés `sandwich` : « Wraps de blé souples x6 370g » (1 206 kcal), « Wraps - 6 galettes » Casino (1 195), « Protein wraps » (886 kcal, 57,6 g de protéines), 13 autres. Plus 59 quiches et tartes de 380 g ou plus (jusqu'à 1 428 kcal, « Quiche Lorraine » Carrefour 1 192 kcal pour 440 g) et 31 produits avec « x2 » à « x9 » dans le nom (« HERTA Croque-Monsieur ... x4 400G » 1 064 kcal).
- **Brioche Dorée (6)** : « Lot 30 chouquettes » (1 481 kcal), « Lot 20 chouquettes », « Lot 6 crêpes » (1 115), « Lot 10 minis », « Brioche longue - sucre » (1 659 kcal, 555 g), baguettes entières (« Baguette blanche » 683 kcal).
- **Quick (24 « par N »)** : « Churros (par 10) » 697 kcal, « Chicken dips (par 20) » 889 kcal, « Cheesy snack balls (par 20) » 662 kcal, « Onion rings (par 9) », etc. Ces tailles existent à côté de « par 3 » ou « par 5 », donc l'utilisateur peut choisir, mais rien dans la fiche n'indique la quantité à manger.
- **KFC (8)** : 7 seaux (« Bucket 16 Tenders + 16 Hot Wings » 1 232 kcal), « Crousty Tenders Sweet XL » (1 605 kcal, 622 g), « Double Tacos » (1 265 kcal, 673 g).
- **Burger King** : « Krispper Tenders x10 » (1 101 kcal), « Kingbox 10 King Nuggets + 10 Chili Cheese » (1 024 kcal). Produits de partage, clairement nommés.
- **Five Guys** : « Frites Grande » = 1 509 kcal (réaliste, mais à partager) contre 350 en Mini.

## 7. Noms sales (339 produits, 10 %)

| Problème | Nombre | Exemples |
|---|---|---|
| Tout en MAJUSCULES | 165 | Mie Câline 131/137 : « SANDWICH MALIN CIABATTA JAMBON FROMAGE » ; Liife 22/22 : « CHICKEN WAFFLE », « LOW CARB » ; EXKi 4 (« ENERGY JUICE ») ; class'croute 4 (« LE FLAN ») ; Quick 3 |
| Entités HTML non décodées | 8 | Mie Câline (7) : « SALAD&rsquo; CHIC AVE CESAR », « SANDWICH P&rsquo;TIT MOELLEUX JAMBON EMMENTAL », « DONUT WHITE &#038; BERRY » ; supermarché (1) : « Protein wraps - Aldi, Trader Joe&amp;#039;s » |
| Sans accent (Mie Câline) | 137 | Aucun des 137 noms n'a une lettre accentuée : « CAFE LATTE », « ECLAIR CAFE », « TARTE CITRON MERINGUEE », « BUCHE DIVINE » |
| « (Large, pate fine) » | 148 | Domino's : « Campagnarde (Medium, pate fine) », « Hawaïenne (XL, pate classique) ». « pate » sans accent, taille et pâte dans le nom, soit 3 à 6 fiches par pizza |
| Accents manquants isolés | environ 15 | Starbucks : « Oeufs brouilles fromage », « Mini sandwich iberique », « Carre pistache », « Muffin pepites de chocolat », « Jus d orange 33 cl », « Confiture d abricot », « Sirop d erable » (apostrophe absente) ; class'croute : « Duo de crepes abricot », « Vinaigrette balsamique supplementaire » ; Brioche Dorée : « Crepe Nutella® » |
| Caractère invisible | 2 | KFC : « Tower® Raclette & Bacon » et « Kentucky Fries Bbq & Bacon » finissent par un caractère de largeur nulle (U+200B) |
| Doubles espaces | 3 | Burger King : « Kingbox  10 King Nuggets® + 10 Chili Cheese » (2) ; Mie Câline : « SANDWICH MALIN  ROSETTE » |
| Astérisque final | 18 | Cojean 9 (« Mousse au chocolat* », « Délice choco praliné* »), Pret 6, supermarché 3 |
| Fautes de frappe | quelques-unes | « The Wrapper Orinal » (KFC), « Capuccino signature » (Brioche Dorée), « Milshake Bubble Gum » et « Cheessy Donuts » (Quick), « Sandwhich » (Sainsbury's) |
| Noms trop longs | 60 | 57 noms de plus de 70 caractères en supermarché (marque, sous-marque et slogan collés) ; class'croute 2 (« LES GOURMANDISES SUCRÉES - verrine fromage blanc au brownie et sirop de macadamia & cookie & cake ») ; Pret 1 (« Smoothie Tropical Mint - Smoothie Tropical Mint Mangue, Ananas... », nom répété) |
| Abréviations | 3 | « BBK », « CBK » (Burger King), « BLT » (Five Guys) : sans explication |
| Format « Produit - Marque » | 1 012 | Les produits du supermarché ont « - Marque, Sous-marque » collé au nom (« La salade composée - Franprix », « Salade Caesar - Maille ») alors qu'un champ `marque` existe ; 58 n'ont pas de marque |
| Émoji | 1 | « Tarte Chèvre🐐 épinard » (supermarché) |

Aucun mojibake (Ã, �) et aucun code interne du type référence : les noms contiennent peu de bruit technique.

## 8. Corrections classées par impact

### Priorité 1 : ce qui casse les recommandations
1. **Subway : décider du statut.** 43 produits sans protéines, donc inutilisables pour un objectif protéines. Soit trouver les protéines à la source, soit sortir Subway des recommandations par objectif protéines et l'afficher à part. Les SUB 30 cm sont calculés (2 fois le 15 cm).
2. **Domino's : ajouter la part.** 159 produits à 1 000-3 500 kcal. Il faut un nombre de parts par taille et recommander « 2 parts » plutôt que la pizza ; sinon ne jamais recommander la pizza entière. Priorité forte : c'est l'enseigne où l'erreur d'unité est la plus grande.
3. **Séparer ce qui se partage de ce qui se mange seul.** Sortir ou marquer environ 176 produits : 85 PAUL traiteur (plateaux, lots, pains de 400 g), 23 Mie Câline, 14 class'croute, 16 paquets de tortillas du supermarché, 7 seaux KFC, 6 Brioche Dorée. À défaut de nouvelle donnée, une règle suffit : plus de 1 000 kcal hors pizza, ou « plateau », « lot », « 6P », « x6 » dans le nom.
4. **Corriger les 26 « boissons » qui sont de la nourriture** (croissant, éclair, sablé, macaron, wrapper de 981 kcal, sundaes, muffins, brownies, plat de poulet Cojean). Un wrapper à 981 kcal proposé comme boisson fausse un plateau entier. Cause : les mots `noisette`, `café`, `cacao`, `cl` de la règle boisson (`build-data.py`, lignes 296 à 301).
5. **Corriger les 15 milkshakes et glaces Quick classés « burger »** et les 6 faux « sauces » (Sandwich poulet moutarde EXKi, Kentucky Fries Sauce Creamy, 3 squeeze Quick, champignons Cojean).
6. **KFC, seaux.** « Bucket 32 » et « Bucket 50 Hot Wings » portent les chiffres d'une autre portion (1 295 kcal, 352 g) : corriger ou retirer. Supprimer aussi les faux doublons KFC (« Crousti'Kream Twix » deux fois, « Nutella Muffin » / « Muffin Nutella® », « Tower Original » deux fiches).
7. **Mie Câline, 3 cafés : retirer ou recalculer.** 682 kcal pour un café latte est faux.

### Priorité 2 : données erronées ou ambiguës
8. **Boissons à unité douteuse** : Brioche Dorée (« Oasis tropical 33 cl » 33 kcal, « Tropicana pomme bio 25 cl » 319 kcal, « Tropicana bouteille » 239), Quick (« Fizz » 35 et 50 cl presque identiques, « Fanta » 4, « Sprite » 2, « Tropico » 12, « Café latte » 6 sans poids ni mention « sans sucres »), McDonald's (« Le Thé » 8 et 4 kcal).
9. **PAUL, capsules** (3 fois 189 kcal pour 80 g) : produit de boutique, à sortir. « Le frappé macaron café 40cl » à 1 227 kcal pour 696 g est invraisemblable (à vérifier à la source).
10. **PAUL, plateaux à la pièce** (6 plateaux ont les kcal d'une pièce : fromages blancs, benoîtons, madeleines, muffins, birchers, briochettes) : décider si la fiche affiche la pièce ou le total, puis l'écrire dans le nom.
11. **class'croute, « Tarte au Citron »** (342 kcal pour 776 g).
12. **Dayz, 7 « accompagnements » riches en protéines** : confirmer le rôle. **Liife, 13 « autre »** : les ranger (5 boissons, 8 plats). **Mie Câline, 5 « autre »** : desserts ou viennoiseries.
13. **Supermarché** : retirer les 32 produits étrangers ou hors Paris, les 16 paquets de tortillas nus et « Sauce Caesar » Maille ; fusionner les doublons (25 groupes à chiffres identiques, 11 quasi-doublons par nom).
14. **Brioche Dorée, sirops et suppléments** (« Supplément chantilly », « Sirop vanille ») : composants, pas produits. « Café latte noisette » est identique au « Café latte » : le sirop n'est pas compté.
15. **Poids et allergènes** : fournir les poids de Domino's, Five Guys, Pret, Pokawa, Liife, Dayz ; afficher « allergènes non communiqués » pour class'croute, EXKi, Pomme de Pain, Subway, Dayz, Liife (468 produits) plutôt que rien.
16. **McDonald's : 48 produits seulement.** Nuggets, Big Tasty, McWrap, salades et McFlurry manquent, ce sont des produits très consommés. La source indique 149 colonnes lues pour 49 publiées : relire les colonnes écartées.

### Priorité 3 : cosmétique
17. Noms Mie Câline : décoder `&rsquo;` et `&#038;` (7), passer en casse normale et remettre les accents (137 noms). Idem Liife (22), EXKi (4), class'croute (4).
18. Domino's : sortir la taille et la pâte du nom (148 noms) vers des champs séparés, écrire « pâte » avec l'accent.
19. Retirer les 2 caractères invisibles KFC (U+200B), les 3 doubles espaces, les 18 astérisques de fin (Cojean, Pret, supermarché).
20. Accents et apostrophes Starbucks (« Oeufs brouilles », « Jus d orange », « Sirop d erable », « iberique », « pepites »), class'croute (« crepes », « supplementaire »), Brioche Dorée (« Crepe »). Fautes : « The Wrapper Orinal », « Capuccino », « Milshake ».
21. Supermarché : sortir la marque du nom (le champ `marque` existe déjà), raccourcir les 57 noms de plus de 70 caractères, retirer l'émoji.
22. Pret : « Smoothie Tropical Mint - Smoothie Tropical Mint Mangue... » (nom répété).

## 9. Limites de cet audit
- J'ai lu le contenu de `data.js` et la logique de classement de `build-data.py` ; je n'ai pas rouvert les PDF et pages sources, donc je ne peux pas dire si un chiffre est faux à la source ou mal lu par le parseur.
- Les catégories ont été relues à la main pour toutes les enseignes sauf le supermarché (1 070 produits, contrôlé par mots-clés). Il peut rester des erreurs de catégorie dans ce rayon.
- Les comptages « entiers/lots » (176) et « noms sales » (339) viennent de règles de mots-clés et de seuils (1 000 ou 1 500 kcal) : l'ordre de grandeur est fiable, la liste exacte est à confirmer.
- Je n'ai pas vérifié ce que l'application fait d'un allergène absent, d'une protéine absente ou de la catégorie `autre` (`app.js` n'a pas été lu).
