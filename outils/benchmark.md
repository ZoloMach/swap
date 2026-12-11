# Ce qui marche ailleurs, et ce que Swap doit en prendre

Relevé le 11 décembre 2026. Toutes les sources sont listées à la fin.

**Avertissement honnête sur les sources.** La plupart des comparatifs « meilleures
apps 2026 » sont écrits par des éditeurs d'apps concurrentes. Les chiffres de
téléchargements, de précision et de satisfaction viennent presque tous des
éditeurs eux-mêmes. Quand un chiffre est invérifiable, je le dis au lieu de le
reprendre. Rien ici n'est estimé pour faire joli.

---

## 1. Il existe une catégorie entière qui fait exactement ça

Ce n'est pas une idée neuve, et c'est une bonne nouvelle : le besoin est prouvé,
le marché existe, et aucune de ces apps n'est française.

| App | Ce qu'elle fait | Prix |
|---|---|---|
| **MacroBite** | 3 212 plats, 206 enseignes. Chaque plat noté **0-100 contre ce qu'il te reste aujourd'hui**, la note bouge quand tu manges | 29,99 $/an, essai 3 jours |
| **PlateMate** | Note chaque plat du menu 0-100, « 1 tap du menu au meilleur plat » | gratuit + Pro |
| **CalorieCap** | Tu poses un objectif calorique **pour le prochain repas**, il classe les plats qui rentrent | 24,99 $/an |
| **MacroMate** | 120+ enseignes, **2 000 commandes pré-composées**, modes sèche / prise de masse | 44,99 $/an |
| **MenuFit** | IA sur les menus réels, marche dans n'importe quel resto | non publié |
| **MenuScout / Scan&Eat** | Tu photographies le menu, l'IA estime les valeurs | variable |

**Le point faible commun : la donnée.** MenuFit, MenuScout, Scan&Eat et MacroMenu
*estiment* par IA. MacroBite et MacroMate reprennent les chiffres officiels.
C'est exactement la ligne de fracture sur laquelle Swap est né.

---

## 2. Les sept choses qui marchent, et qu'il faut prendre

### 1. L'app ne demande jamais un nombre de calories. Elle le calcule.

MacroBite et PlateMate demandent l'objectif (sèche / maintien / prise), l'âge, la
taille, le poids, et sortent les cibles du jour avec **Mifflin-St Jeor**. Aucune
ne demande « tu as combien de calories ».

> Swap fait déjà exactement ça, avec la même formule. Il ne s'en sert jamais
> à l'écran d'arrivée.

### 2. La note est contre **ce qu'il te reste**, pas contre un idéal

C'est le cœur de MacroBite depuis sa v2 : chaque plat est noté sur 100 *contre
les macros qu'il te reste aujourd'hui*, et **la note change au fil de la
journée**. PlateMate affiche « 90 % de correspondance » et explique comment le
plat rentre dans *ton budget restant*.

> C'est précisément ce que Swap ne fait pas. Mes trois boutons Léger / Normal /
> Gros repas sont des formats génériques, déconnectés de ta journée.

### 3. On explique **pourquoi** ce plat

CalorieCap : « ouvre-en un pour voir *pourquoi* il te va ». PlateMate explique en
toutes lettres pourquoi un plat est recommandé. Une note sans phrase, personne
n'y croit.

### 4. Le point d'entrée, c'est **l'enseigne**, pas la position

MacroBite : choisis l'enseigne → plats classés → tu logues. Pas d'étape
géolocalisation obligatoire. CalorieCap a un « Near Me » avec des boutons de
rayon, mais ce n'est pas la première étape.

> Ta remarque : « ça se trouve il est déjà à McDo ». Elles ont toutes réglé ça
> en mettant l'enseigne en premier et la position en option.

### 5. Le constructeur de commande

PlateMate : change le pain, ajoute une protéine, enlève le fromage, sans
salade — **les macros bougent en direct**. CalorieCap a des constructeurs chez
Chipotle, Subway, Starbucks, CAVA, Jersey Mike's. CalorieCap propose aussi une
**demi-portion** en un geste.

### 6. Un geste pour enregistrer, et les cibles se mettent à jour

« One-tap logging that updates your remaining targets » (MacroBite). Avec des
anneaux de macros sur le tableau de bord du jour.

### 7. Les modes

Sèche, prise de masse, maintien. Plus des raccourcis : haute protéine, basses
calories, keto, GLP-1. Un mot, pas un réglage.

### Et deux détails qui comptent

- MacroBite met tes **enseignes favorites en haut** de la liste.
- MacroBite affiche, pour chaque plat, **le lien vers la source nutritionnelle
  de l'enseigne**. C'est la seule qui le fait, et c'est le terrain de Swap.
- CalorieCap laisse **voter pour les enseignes à ajouter**.

---

## 3. Ce qui tue ces apps

La recherche sur l'abandon est claire sur l'ordre des causes :

1. **Le temps et l'effort.** Première raison d'arrêt dans une revue systématique
   de 2021. Logguer un repas à la main prend 5 à 10 minutes.
2. **La qualité de la base.** Deuxième raison citée dans une étude JMIR mHealth.
   Les gens perdent confiance quand ils trouvent 47 entrées différentes pour
   « blanc de poulet » avec des calories qui ne se ressemblent pas.
3. **Le tout ou rien.** Une soirée ratée, et on arrête tout.

> Les points 1 et 2 sont les deux forces de Swap : rien à saisir parce que les
> plats sont déjà mesurés, et un seul chiffre par produit, celui de la marque,
> avec sa source. On ne les vend juste jamais.

Pour le point 3 : aucune des apps vues ne traite le « j'ai craqué hier ».

---

## 4. Le trou dans le marché

- **Aucune de ces apps n'est française.** Elles couvrent les chaînes
  américaines. En France, le réflexe décrit par les comparatifs c'est : Yuka
  pour *acheter* en magasin, plus un compteur de calories pour *manger*. Il n'y
  a **rien pour manger dehors**. Foodvisor est parisienne mais c'est un
  compteur, pas un conseiller de carte.
- **Aucune ne compose un plateau entier toute seule.** PlateMate laisse
  *bricoler* à la main. MacroMate vend des combos *figés*, écrits d'avance.
  Swap est le seul à **calculer** la composition à partir des chiffres publiés.

C'est là qu'est l'app ultime : la composition automatique, sur des chiffres
vérifiables, à Paris.

---

## 5. Pour les réseaux

La recherche est mince et honnête : je n'ai trouvé **aucun cas documenté** d'une
app de nutrition devenue virale grâce à une fonctionnalité précise. Ce qui
ressort quand même :

- Ce sont les **partages et les enregistrements** qui font sortir une vidéo, pas
  les vues. Un exemple cité : 9,6 M de vues, 73 000 partages, 70 000
  enregistrements, sur un compte qui en fait 791 d'habitude.
- Le format qui tourne chez les apps de fitness : **une slide d'accroche, une
  slide qui montre l'écran de l'app**. Volume élevé, montage nul.
- Les vues ne disent rien des téléchargements.

MacroBite a deux gimmicks de croissance à copier sans réfléchir : une **carte de
macros partageable**, et un **code de parrainage**.

---

## 6. Ce que ça veut dire pour Swap

### Le parcours

```
ARRIVÉE  →  « T'as mangé aujourd'hui ? »
            [ Rien encore ]  [ J'ai déjà mangé ]  [ Il me reste ___ ]
            (si ton profil est rempli, Swap propose déjà le chiffre)

PUIS     →  deux portes, côte à côte :
            [ Je suis déjà quelque part ]   →  tu choisis l'enseigne
            [ Montre-moi ce qu'il y a autour ] →  les enseignes à pied

ET       →  la meilleure composition pour CE qu'il te reste,
            avec la phrase qui dit pourquoi
```

### L'algorithme

Aujourd'hui il maximise « remplir le budget », avec un petit bonus protéines.
C'est faux pour quelqu'un qui s'entraîne. « Le plus optimal » a un sens précis :

> **Le maximum de protéines pour le minimum de calories que ça me coûte, sans
> dépasser ce qu'il me reste.**

Soit, avec `R` les calories qui restent et `P` les protéines qui restent :

```
  ça doit rentrer         kcal(plateau) ≤ R          (règle dure)
  ce que ça règle         prot(plateau) / P
  ce que ça coûte         kcal(plateau) / R
  note                    ce que ça règle − λ × ce que ça coûte
```

Plus deux garde-fous : ça doit être un vrai repas (pas trois sauces), et ça ne
doit jamais laisser un trou énorme dans la journée sans le dire.

Ce qui change concrètement : à 900 kcal restantes et 70 g de protéines à faire,
l'app ne propose plus « Royal Cheese + Deluxe Potatoes + thé + pomme, 798 kcal,
35 g ». Elle propose la composition qui sort le plus de protéines dans ces
900 kcal, et elle écrit pourquoi.

### Ce qu'on prend aux autres, dans l'ordre

1. La note contre **ce qu'il te reste** — pas contre un format générique
2. La **phrase qui explique** pourquoi ce plateau
3. L'entrée **« je suis déjà chez… »**
4. Le **constructeur** : enlève la sauce, prends la petite frite, les chiffres bougent
5. Les **modes** en un mot : haute protéine, léger, je me lâche
6. Les **favoris en haut**
7. La **carte partageable** et le **parrainage**

### Ce qu'on ne prend à personne, parce que c'est à nous

- Un chiffre, une source, jamais d'estimation
- La composition **calculée**, pas écrite d'avance
- Paris, à pied, avec l'adresse et les horaires

---

## Sources

- [12 Best Macro Tracking Apps 2026 — Eat This Much](https://blog.eatthismuch.com/best-macro-tracking-apps/)
- [Best Calorie Counter Apps 2026 — Clinical Nutrition Report](https://clinicalnutritionreport.com/rankings/best-calorie-counter-apps-2026/)
- [MacroBite: Macros Eating Out — App Store](https://apps.apple.com/us/app/macrobite-macros-eating-out/id6759697758)
- [CalorieCap: Fast Food Macros — App Store](https://apps.apple.com/us/app/caloriecap-fast-food-macros/id1110911044)
- [MacroMate — Best Fast Food Orders for Macros](https://macromatefastfoodhacks.com/)
- [Best App for Restaurant Macro Tracking 2026 — MacroMate](https://macromatefastfoodhacks.com/blog/best-app-for-restaurant-macro-tracking)
- [MenuFit](https://menufit.com/)
- [PlateMate](https://getplatemate.app/)
- [MenuScout — Healthiest Fast Food](https://menuscout.app/healthy-fast-food/)
- [Why people quit calorie tracking — Moveno](https://www.moveno.co/en/blog/why-people-quit-calorie-tracking)
- [Calorie Tracker Retention Rates — Nutrola](https://nutrola.app/en/blog/calorie-tracker-retention-rates-how-long-users-stick-with-each-app)
- [How Calorie Tracking Actually Works — The Sunrise Digest](https://thesunrisedigest.com/eat/how-calorie-tracking-actually-works/)
- [Best Calorie Tracker in France 2026 — Human Fuel Guide](https://humanfuelguide.com/en/articles/tools/best-calorie-tracker-france-2026)
- [Best 9 Nutrition Apps in France 2026 — Nutrola](https://nutrola.app/en/blog/best-10-nutrition-apps-in-france-2026)
- [Grow a Fitness App on TikTok: 3 Teardowns — Handler](https://gethandler.ai/blog/grow-fitness-app-tiktok-outlier-teardowns)
