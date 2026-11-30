// Base de donnees SWAP - chaque chiffre vient d'une source citee, rien n'est estime.
// Genere par outils/build-data.py a partir de outils/sources/.
// Chaque source passe son propre controle de coherence dans son parseur
// (outils/parse_*.py), puis un recoupement energie / macros commun.
// Ne pas editer a la main : relancer le script.

export const SOURCES = {
 "mcdonalds": {
  "enseigne": "McDonald's",
  "niveau": "officiel",
  "document": "Brochure nutritionnelle McDonald's France, edition 2025",
  "url": "https://www.mcdonalds.fr",
  "verifie_le": "2026-11-30",
  "controle": "kcal par produit recoupees avec kcal/100 g x poids de portion"
 },
 "burgerking": {
  "enseigne": "Burger King",
  "niveau": "officiel",
  "document": "Fiches produit burgerking.fr, tableau \"Valeurs nutritionnelles\"",
  "url": "https://www.burgerking.fr",
  "verifie_le": "2026-11-30",
  "controle": "donnees structurees de la page recoupees avec le tableau affiche"
 },
 "kfc": {
  "enseigne": "KFC",
  "niveau": "officiel",
  "document": "Fiches produit kfc.fr, tableau \"Valeurs nutritionnelles\"",
  "url": "https://www.kfc.fr",
  "verifie_le": "2026-11-30",
  "controle": "chaque ligne du tableau doit donner le meme poids de portion"
 },
 "cojean": {
  "enseigne": "Cojean",
  "niveau": "officiel",
  "document": "Fiches produit cojean.fr, tableau pour 100 g et par portion",
  "url": "https://www.cojean.fr",
  "verifie_le": "2026-11-30",
  "controle": "colonne portion recoupee avec colonne 100 g x poids"
 },
 "exki": {
  "enseigne": "EXKi",
  "niveau": "officiel",
  "document": "Fiches produit exki.com, valeurs macro-nutritionnelles",
  "url": "https://www.exki.com/fr/menu",
  "verifie_le": "2026-11-30",
  "controle": "colonne total recoupee avec colonne 100 g x poids net"
 },
 "fiveguys": {
  "enseigne": "Five Guys",
  "niveau": "officiel",
  "document": "Guide nutritionnel Five Guys France (PDF du site), edition 2026-09-22",
  "url": "https://www.fiveguys.fr/informations-nutritionnelles-et-allergies/",
  "verifie_le": "2026-11-30",
  "controle": "rapport kJ/kcal a 4,184 et recoupement energie/macros (4-4-9)"
 },
 "starbucks": {
  "enseigne": "Starbucks",
  "niveau": "officiel",
  "document": "Brochure \"Food Nutritional Information\" Starbucks France, edition Holiday 2026",
  "url": "https://www.starbucks.fr/nutrition",
  "verifie_le": "2026-11-30",
  "controle": "valeurs /100 g x poids de portion publie, rapport kJ/kcal a 4,184 et recoupement energie/macros (4-4-9)"
 },
 "pokawa": {
  "enseigne": "Pokawa",
  "niveau": "officiel",
  "document": "Carte pokawa.com, calories et macros par recette",
  "url": "https://pokawa.com/notre-carte/",
  "verifie_le": "2026-11-30",
  "controle": "energie recoupee avec les macros (4-4-9), poids de portion non publie"
 }
};

export const ENSEIGNES = {
 "mcdonalds": {
  "nom": "McDonald's",
  "couleur": "#D62300"
 },
 "burgerking": {
  "nom": "Burger King",
  "couleur": "#D62300"
 },
 "kfc": {
  "nom": "KFC",
  "couleur": "#A6192E"
 },
 "cojean": {
  "nom": "Cojean",
  "couleur": "#0F87D2"
 },
 "exki": {
  "nom": "EXKi",
  "couleur": "#8CC63F"
 },
 "pokawa": {
  "nom": "Pokawa",
  "couleur": "#F2A33C"
 },
 "fiveguys": {
  "nom": "Five Guys",
  "couleur": "#ED1C24"
 },
 "starbucks": {
  "nom": "Starbucks",
  "couleur": "#00704A"
 }
};

export const ADRESSES = {
 "burgerking": [
  {
   "nom": "Burger King Paris Lescot",
   "adresse": "2 Rue Pierre Lescot",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.861348,
   "lng": 2.347816
  },
  {
   "nom": "Burger King Paris République",
   "adresse": "23 Place de la République et 1 Bld Saint Martin",
   "cp": "75003",
   "ville": "Paris",
   "lat": 48.86774,
   "lng": 2.362089
  },
  {
   "nom": "Burger King Paris Soufflot",
   "adresse": "63 Boulevard Saint-Michel",
   "cp": "75005",
   "ville": "Paris",
   "lat": 48.847392,
   "lng": 2.341238
  },
  {
   "nom": "Burger King Paris La Boétie",
   "adresse": "124 Rue La Boetie",
   "cp": "75008",
   "ville": "Paris",
   "lat": 48.871106,
   "lng": 2.306379
  },
  {
   "nom": "Burger King Paris Opéra Italiens",
   "adresse": "36 Boulevard Des Italiens",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.871288,
   "lng": 2.33488
  },
  {
   "nom": "Burger King Paris Parvis Saint-Lazare",
   "adresse": "2 rue d'Amsterdam",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.875814,
   "lng": 2.327051
  },
  {
   "nom": "Burger King Paris Place De Clichy",
   "adresse": "8 Place De Clichy",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.883496,
   "lng": 2.328177
  },
  {
   "nom": "Burger King Paris Gare De L'Est",
   "adresse": "93 Boulevard De Strasbourg",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.876108,
   "lng": 2.35749
  },
  {
   "nom": "Burger King Paris Gare Du Nord",
   "adresse": "9 Bld de Denain et 25 Rue de Dunkerque",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.879832,
   "lng": 2.354102
  },
  {
   "nom": "Burger King Paris Bastille",
   "adresse": "20 Rue De La Roquette",
   "cp": "75011",
   "ville": "Paris",
   "lat": 48.853866,
   "lng": 2.371021
  },
  {
   "nom": "Burger King Paris Nation",
   "adresse": "4-6 Avenue Du Trône",
   "cp": "75012",
   "ville": "Paris",
   "lat": 48.847794,
   "lng": 2.397914
  },
  {
   "nom": "Burger King Paris Porte Dorée",
   "adresse": "279 Avenue Daumesnil",
   "cp": "75012",
   "ville": "Paris",
   "lat": 48.835853,
   "lng": 2.406543
  },
  {
   "nom": "Burger King Paris Bnf",
   "adresse": "1 Rue Balanchine",
   "cp": "75013",
   "ville": "Paris",
   "lat": 48.836507,
   "lng": 2.374274
  },
  {
   "nom": "Burger King Paris Alésia",
   "adresse": "78/80 Avenue Du General Leclerc",
   "cp": "75014",
   "ville": "Paris",
   "lat": 48.829064,
   "lng": 2.32759
  },
  {
   "nom": "Burger King Paris Montparnasse",
   "adresse": "84 Boulevard Du Montparnasse",
   "cp": "75014",
   "ville": "Paris",
   "lat": 48.842785,
   "lng": 2.326336
  },
  {
   "nom": "Burger King Paris Beaugrenelle Panoramic",
   "adresse": "Centre Commercial Beaugrenelle, Immeuble Panoramic, 7 Rue Linois",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.848257,
   "lng": 2.282399
  },
  {
   "nom": "Burger King Paris Vaugirard",
   "adresse": "286-288 Rue De Vaugirard",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.838749,
   "lng": 2.298781
  },
  {
   "nom": "Burger King Paris Kennedy",
   "adresse": "18 avenue Kennedy",
   "cp": "75016",
   "ville": "Paris",
   "lat": 48.856725,
   "lng": 2.286163
  },
  {
   "nom": "Burger King Paris Porte De Clichy",
   "adresse": "187 Avenue De Clichy",
   "cp": "75017",
   "ville": "Paris",
   "lat": 48.894132,
   "lng": 2.313716
  },
  {
   "nom": "Burger King Paris Wagram",
   "adresse": "7 Avenue de Wagram Angle 16 Rue de Tilsitt",
   "cp": "75017",
   "ville": "Paris",
   "lat": 48.875271,
   "lng": 2.295817
  },
  {
   "nom": "Burger King Paris Barbès",
   "adresse": "3 Boulevard De Barbès",
   "cp": "75018",
   "ville": "Paris",
   "lat": 48.884188,
   "lng": 2.349231
  },
  {
   "nom": "Burger King Paris La Défense",
   "adresse": "Centre Commercial Les 4 Temps, 15 Parvis De La Defense",
   "cp": "92092",
   "ville": "Puteaux La Defense",
   "lat": 48.890767,
   "lng": 2.237363
  },
  {
   "nom": "Burger King Boulogne Billancourt Traversière",
   "adresse": "1 Rue Traversiere - 3 Rue Yves Kermen",
   "cp": "92100",
   "ville": "Boulogne",
   "lat": 48.825369,
   "lng": 2.247288
  },
  {
   "nom": "Burger King Nanterre Cgr",
   "adresse": "180 Allee De Corse",
   "cp": "92200",
   "ville": "Nanterre",
   "lat": 48.900153,
   "lng": 2.213605
  },
  {
   "nom": "Burger King Neuilly-Sur-Seine",
   "adresse": "107 Avenue Charles De Gaulle",
   "cp": "92200",
   "ville": "Neuilly-Sur-Seine",
   "lat": 48.881104,
   "lng": 2.270839
  },
  {
   "nom": "Burger King Aubervilliers Millénaire",
   "adresse": "Zac Canal - Porte D'Aubervilliers, Rue Madeleine Vionnet",
   "cp": "93300",
   "ville": "Aubervilliers",
   "lat": 48.902859,
   "lng": 2.376453
  },
  {
   "nom": "Burger King Neuilly-Sur-Marne",
   "adresse": "2 Boulevard Du Maréchal Foch",
   "cp": "93300",
   "ville": "Neuilly-Sur-Marne",
   "lat": 48.853778,
   "lng": 2.520467
  },
  {
   "nom": "Burger King Clichy Sous Bois",
   "adresse": "10 Allee De La Fosse Maussoin",
   "cp": "93390",
   "ville": "Cliichy Sous Bois",
   "lat": 48.905898,
   "lng": 2.531175
  },
  {
   "nom": "Burger King St-Ouen",
   "adresse": "45 boulevard Jean Jaurès",
   "cp": "93400",
   "ville": "Saint-Ouen Sur Seine",
   "lat": 48.912393,
   "lng": 2.334662
  }
 ],
 "pokawa": [
  {
   "nom": "Pokawa Paris 09 - Chateaudun",
   "adresse": "31 Rue de Châteaudun",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.875961,
   "lng": 2.336909
  },
  {
   "nom": "Pokawa Paris 11 - Oberkampf",
   "adresse": "56 bis Rue Oberkampf",
   "cp": "75011",
   "ville": "Paris",
   "lat": 48.864753,
   "lng": 2.37366
  },
  {
   "nom": "Pokawa Paris 13 - BFM",
   "adresse": "101 Av. de France",
   "cp": "75013",
   "ville": "Paris",
   "lat": 48.829585,
   "lng": 2.377248
  },
  {
   "nom": "Pokawa Gare Montparnasse",
   "adresse": "11 Bd de Vaugirard",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.841237,
   "lng": 2.319027
  },
  {
   "nom": "Pokawa Paris 15 - Commerce",
   "adresse": "97 Rue des Entrepreneurs",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.843815,
   "lng": 2.292845
  },
  {
   "nom": "Pokawa Paris 17 - Lebon",
   "adresse": "4 Rue de Tocqueville",
   "cp": "75017",
   "ville": "Paris",
   "lat": 48.88194,
   "lng": 2.314716
  },
  {
   "nom": "Pokawa Paris 18 - Custine",
   "adresse": "48 Rue Custine",
   "cp": "75018",
   "ville": "Paris",
   "lat": 48.889319,
   "lng": 2.345151
  },
  {
   "nom": "Pokawa Portes des Lilas",
   "adresse": "13 Av. de la Prte des Lilas",
   "cp": "75019",
   "ville": "Paris",
   "lat": 48.878433,
   "lng": 2.409709
  },
  {
   "nom": "Pokawa Cesson",
   "adresse": "D306",
   "cp": "77240",
   "ville": "Cesson",
   "lat": 48.584164,
   "lng": 2.605136
  },
  {
   "nom": "Pokawa Carré Sénart",
   "adresse": "3 Allée du Préambule",
   "cp": "77566",
   "ville": "Lieusaint",
   "lat": 48.614989,
   "lng": 2.543471
  },
  {
   "nom": "Pokawa Val d'Europe",
   "adresse": "14 Cr du Danube",
   "cp": "77700",
   "ville": "Serris",
   "lat": 48.855112,
   "lng": 2.778053
  },
  {
   "nom": "Pokawa Saint-Germain-en-Laye",
   "adresse": "20 Rue du Vieux Marché",
   "cp": "78100",
   "ville": "Saint-Germain-en-Laye",
   "lat": 48.896627,
   "lng": 2.091513
  },
  {
   "nom": "Pokawa Velizy 2",
   "adresse": "2 Av. de l'Europe",
   "cp": "78140",
   "ville": "Vélizy-Villacoublay",
   "lat": 48.78235,
   "lng": 2.22021
  },
  {
   "nom": "Pokawa Saint Quentin en Yveline",
   "adresse": "5 Rue Colbert",
   "cp": "78180",
   "ville": "Montigny-le-Bretonneux",
   "lat": 48.782543,
   "lng": 2.043526
  },
  {
   "nom": "Pokawa Montesson",
   "adresse": "280 Avenue Gabriel Péri",
   "cp": "78360",
   "ville": "Montesson",
   "lat": 48.929253,
   "lng": 2.146024
  },
  {
   "nom": "Pokawa Valvert",
   "adresse": "4 Rue Marie Laurencin",
   "cp": "91220",
   "ville": "Le Plessis-Pâté",
   "lat": 48.616765,
   "lng": 2.348411
  },
  {
   "nom": "Pokawa Boulogne-Billancourt",
   "adresse": "199 Bd Jean Jaurès",
   "cp": "92100",
   "ville": "Boulogne-Billancourt",
   "lat": 48.833281,
   "lng": 2.243901
  },
  {
   "nom": "Pokawa Issy les Moulineaux",
   "adresse": "33 Rue Ernest Renan",
   "cp": "92130",
   "ville": "Issy-les-Moulineaux",
   "lat": 48.827196,
   "lng": 2.280123
  },
  {
   "nom": "Pokawa Antony",
   "adresse": "8 Rue Velpeau",
   "cp": "92160",
   "ville": "Antony",
   "lat": 48.754675,
   "lng": 2.301346
  },
  {
   "nom": "Pokawa Meudon",
   "adresse": "32 Rue de la République",
   "cp": "92190",
   "ville": "Meudon",
   "lat": 48.807907,
   "lng": 2.235926
  },
  {
   "nom": "Pokawa Qwartz",
   "adresse": "4 Bd Gallieni",
   "cp": "92390",
   "ville": "Villeneuve-la-Garenne",
   "lat": 48.924816,
   "lng": 2.328617
  },
  {
   "nom": "Pokawa Courbevoie",
   "adresse": "59 Rue de Bezons",
   "cp": "92400",
   "ville": "Courbevoie",
   "lat": 48.896529,
   "lng": 2.24822
  },
  {
   "nom": "Pokawa Rueil-Malmaison",
   "adresse": "6 Pl. Jean Jaurès",
   "cp": "92500",
   "ville": "Rueil-Malmaison",
   "lat": 48.877853,
   "lng": 2.178375
  },
  {
   "nom": "Pokawa Colombes",
   "adresse": "14 Av. Henri Barbusse",
   "cp": "92700",
   "ville": "Colombes",
   "lat": 48.921616,
   "lng": 2.252421
  },
  {
   "nom": "Pokawa La Défense",
   "adresse": "41 Pass. de l'Arche",
   "cp": "92800",
   "ville": "Puteaux",
   "lat": 48.89209,
   "lng": 2.23517
  },
  {
   "nom": "Pokawa Le CNIT",
   "adresse": "2 Pl. de la Défense",
   "cp": "92800",
   "ville": "Puteaux",
   "lat": 48.892613,
   "lng": 2.239614
  },
  {
   "nom": "Pokawa Saint-Maur-des-Fossés",
   "adresse": "14 Pl. de la Louvière",
   "cp": "94100",
   "ville": "Saint-Maur-des-Fossés",
   "lat": 48.805318,
   "lng": 2.487097
  },
  {
   "nom": "Pokawa Arcueil",
   "adresse": "Place de la Vache Noire",
   "cp": "94110",
   "ville": "Arcueil",
   "lat": 48.810802,
   "lng": 2.328629
  },
  {
   "nom": "Pokawa Nogent sur Marne",
   "adresse": "3 Rue Eugène Galbrun",
   "cp": "94130",
   "ville": "Nogent-sur-Marne",
   "lat": 48.838216,
   "lng": 2.488358
  },
  {
   "nom": "Pokawa Vincennes",
   "adresse": "14 Av. de Paris",
   "cp": "94300",
   "ville": "Vincennes",
   "lat": 48.844963,
   "lng": 2.437118
  },
  {
   "nom": "Pokawa Cergy",
   "adresse": "3 Rue de la Croix des Maheux",
   "cp": "95000",
   "ville": "Cergy",
   "lat": 49.038434,
   "lng": 2.081773
  },
  {
   "nom": "Pokawa Aéroville",
   "adresse": "30 Rue des Buissons",
   "cp": "95700",
   "ville": "Roissy-en-France",
   "lat": 48.991742,
   "lng": 2.521867
  }
 ],
 "exki": [
  {
   "nom": "EXKi Rambuteau",
   "adresse": "38 Rue du Rambuteau",
   "cp": "75003",
   "ville": "Paris",
   "lat": 48.861488,
   "lng": 2.353073
  },
  {
   "nom": "EXKi Gare du Nord",
   "adresse": "18 Rue de Dunkerque",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.881824,
   "lng": 2.35453
  },
  {
   "nom": "EXKi rue du 8 mai 1945",
   "adresse": "rue du 8 mai 1945",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.877438,
   "lng": 2.358551
  },
  {
   "nom": "EXKi Bercy",
   "adresse": "193 Rue de Bercy",
   "cp": "75012",
   "ville": "Paris",
   "lat": 48.843978,
   "lng": 2.372615
  },
  {
   "nom": "EXKi Avenue de France",
   "adresse": "116 Avenue de France",
   "cp": "75013",
   "ville": "Paris",
   "lat": 48.830758,
   "lng": 2.376669
  },
  {
   "nom": "EXKi Gare de Montparnasse",
   "adresse": "Avenue du Maine 44",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.841135,
   "lng": 2.320913
  },
  {
   "nom": "EXKi Tour Ariane",
   "adresse": "5 Place de la Pyramide",
   "cp": "92800",
   "ville": "Puteaux",
   "lat": 48.889325,
   "lng": 2.243746
  },
  {
   "nom": "EXKi Orly Aérogare",
   "adresse": "Orly international",
   "cp": "94542",
   "ville": "Orly Sud",
   "lat": 48.729229,
   "lng": 2.374589
  },
  {
   "nom": "EXKi Orly Aérogare",
   "adresse": "Orly OUEST H1",
   "cp": "94546",
   "ville": "Orly Ouest",
   "lat": 48.730731,
   "lng": 2.360059
  },
  {
   "nom": "EXKi Orly Ouest Aérogare",
   "adresse": "Orly Ouest",
   "cp": "94546",
   "ville": "Orly Ouest",
   "lat": 48.72915,
   "lng": 2.357369
  },
  {
   "nom": "EXKi Orly RPDI Orly",
   "adresse": "Orly 4 RPDI Orly",
   "cp": "94546",
   "ville": "Orly",
   "lat": 48.728222,
   "lng": 2.371237
  },
  {
   "nom": "EXKi Roissy",
   "adresse": "Roissy CDG 2F",
   "cp": "95716",
   "ville": "Roissy",
   "lat": 49.003294,
   "lng": 2.576158
  },
  {
   "nom": "EXKi Roissy",
   "adresse": "Roissy 2F 1",
   "cp": "95716",
   "ville": "Roissy",
   "lat": 49.005328,
   "lng": 2.577011
  },
  {
   "nom": "EXKi Roissy CDG",
   "adresse": "Cdg Terminal 2",
   "cp": "95716",
   "ville": "Roissy",
   "lat": 49.005008,
   "lng": 2.589689
  }
 ],
 "cojean": [
  {
   "nom": "Cojean Amsterdam",
   "adresse": "54 rue d'Amsterdam",
   "cp": "",
   "ville": "",
   "lat": 48.879514,
   "lng": 2.327198
  },
  {
   "nom": "Cojean Bac",
   "adresse": "28 Rue du Bac, 75007 Paris",
   "cp": "",
   "ville": "",
   "lat": 48.857649,
   "lng": 2.327809
  },
  {
   "nom": "Cojean Beaugrenelle",
   "adresse": "7 Rue Linois",
   "cp": "",
   "ville": "",
   "lat": 48.848691,
   "lng": 2.282919
  },
  {
   "nom": "Cojean Belvédère",
   "adresse": "1-7 Cours Valmy",
   "cp": "",
   "ville": "",
   "lat": 48.892071,
   "lng": 2.234403
  },
  {
   "nom": "Cojean Bienfaisance",
   "adresse": "31, rue de la Bienfaisance",
   "cp": "",
   "ville": "",
   "lat": 48.876458,
   "lng": 2.315787
  },
  {
   "nom": "Cojean Bourse",
   "adresse": "121 rue Réaumur",
   "cp": "",
   "ville": "",
   "lat": 48.868286,
   "lng": 2.342008
  },
  {
   "nom": "Cojean CNIT",
   "adresse": "2, place de La Défense",
   "cp": "",
   "ville": "",
   "lat": 48.892769,
   "lng": 2.238373
  },
  {
   "nom": "Cojean Carré Michelet",
   "adresse": "12, Cours Michelet",
   "cp": "",
   "ville": "",
   "lat": 48.887923,
   "lng": 2.246849
  },
  {
   "nom": "Cojean Choiseul",
   "adresse": "6 rue de Choiseul",
   "cp": "",
   "ville": "",
   "lat": 48.869352,
   "lng": 2.336038
  },
  {
   "nom": "Cojean Gaîté",
   "adresse": "80 avenue du Maine",
   "cp": "",
   "ville": "",
   "lat": 48.839618,
   "lng": 2.321532
  },
  {
   "nom": "Cojean Grands Boulevards",
   "adresse": "18, boulevard Poissonnière",
   "cp": "",
   "ville": "",
   "lat": 48.871285,
   "lng": 2.345597
  },
  {
   "nom": "Cojean Haussmann",
   "adresse": "17, boulevard Haussmann",
   "cp": "",
   "ville": "",
   "lat": 48.872492,
   "lng": 2.334965
  },
  {
   "nom": "Cojean Hoche",
   "adresse": "27, avenue Hoche",
   "cp": "",
   "ville": "",
   "lat": 48.876387,
   "lng": 2.301738
  },
  {
   "nom": "Cojean Kléber",
   "adresse": "78 avenue Kléber",
   "cp": "",
   "ville": "",
   "lat": 48.867164,
   "lng": 2.289914
  },
  {
   "nom": "Cojean Laffitte",
   "adresse": "27, rue Laffitte",
   "cp": "",
   "ville": "",
   "lat": 48.873882,
   "lng": 2.337894
  },
  {
   "nom": "Cojean Madeleine",
   "adresse": "6, rue de Sèze",
   "cp": "",
   "ville": "",
   "lat": 48.870431,
   "lng": 2.327326
  },
  {
   "nom": "Cojean Marbeuf",
   "adresse": "19, rue Clément Marot",
   "cp": "",
   "ville": "",
   "lat": 48.868109,
   "lng": 2.302467
  },
  {
   "nom": "Cojean Mathurins",
   "adresse": "64, rue des Mathurins",
   "cp": "",
   "ville": "",
   "lat": 48.873579,
   "lng": 2.321307
  },
  {
   "nom": "Cojean Mendès France",
   "adresse": "31, avenue Pierre Mendès France",
   "cp": "",
   "ville": "",
   "lat": 48.838883,
   "lng": 2.369834
  },
  {
   "nom": "Cojean Miromesnil",
   "adresse": "11, avenue Delcassé",
   "cp": "",
   "ville": "",
   "lat": 48.873318,
   "lng": 2.314398
  },
  {
   "nom": "Cojean Opéra",
   "adresse": "26, avenue de l'Opéra",
   "cp": "",
   "ville": "",
   "lat": 48.866853,
   "lng": 2.33423
  },
  {
   "nom": "Cojean Parvis La Défense",
   "adresse": "4, place de la Défense",
   "cp": "",
   "ville": "",
   "lat": 48.891506,
   "lng": 2.24083
  },
  {
   "nom": "Cojean Poincaré",
   "adresse": "28, avenue Raymond Poincaré",
   "cp": "",
   "ville": "",
   "lat": 48.86547,
   "lng": 2.286599
  },
  {
   "nom": "Cojean Poncelet-Wagram",
   "adresse": "1, rue Rennequin",
   "cp": "",
   "ville": "",
   "lat": 48.880501,
   "lng": 2.299517
  },
  {
   "nom": "Cojean Printemps",
   "adresse": "64, boulevard Haussmann",
   "cp": "",
   "ville": "",
   "lat": 48.873861,
   "lng": 2.327422
  },
  {
   "nom": "Cojean Prony",
   "adresse": "87 rue Jouffroy d'Abbans",
   "cp": "",
   "ville": "",
   "lat": 48.882864,
   "lng": 2.303379
  },
  {
   "nom": "Cojean Provence",
   "adresse": "66, rue de Provence",
   "cp": "",
   "ville": "",
   "lat": 48.874376,
   "lng": 2.333168
  },
  {
   "nom": "Cojean Pyramides",
   "adresse": "10, rue des Pyramides",
   "cp": "",
   "ville": "",
   "lat": 48.86475,
   "lng": 2.332991
  },
  {
   "nom": "Cojean Raspail",
   "adresse": "42, boulevard Raspail",
   "cp": "",
   "ville": "",
   "lat": 48.852327,
   "lng": 2.326393
  },
  {
   "nom": "Cojean Roosevelt",
   "adresse": "55, avenue Franklin Delano Roosevelt",
   "cp": "",
   "ville": "",
   "lat": 48.871165,
   "lng": 2.309892
  },
  {
   "nom": "Cojean Saint-Ouen",
   "adresse": "1, rue Dora Maar",
   "cp": "",
   "ville": "",
   "lat": 48.904935,
   "lng": 2.321956
  },
  {
   "nom": "Cojean Surène",
   "adresse": "11, rue de Surène",
   "cp": "",
   "ville": "",
   "lat": 48.870791,
   "lng": 2.321039
  },
  {
   "nom": "Cojean Trinité",
   "adresse": "55, rue de Châteaudun",
   "cp": "",
   "ville": "",
   "lat": 48.876204,
   "lng": 2.333012
  },
  {
   "nom": "Cojean Victor Hugo",
   "adresse": "102 Avenue Victor Hugo",
   "cp": "",
   "ville": "",
   "lat": 48.868982,
   "lng": 2.282825
  },
  {
   "nom": "Cojean Washington",
   "adresse": "25, rue Washington",
   "cp": "",
   "ville": "",
   "lat": 48.873596,
   "lng": 2.303653
  }
 ],
 "mcdonalds": [
  {
   "nom": "McDonald's 10 Place de Clichy",
   "adresse": "10 Place de Clichy",
   "cp": "",
   "ville": "",
   "lat": 48.88353,
   "lng": 2.32828,
   "source": "osm"
  },
  {
   "nom": "McDonald's 234 Avenue de Versailles",
   "adresse": "234 Avenue de Versailles",
   "cp": "",
   "ville": "",
   "lat": 48.838315,
   "lng": 2.257823,
   "source": "osm"
  },
  {
   "nom": "McDonald's 65 Boulevard Saint-Michel",
   "adresse": "65 Boulevard Saint-Michel",
   "cp": "",
   "ville": "",
   "lat": 48.84711,
   "lng": 2.341005,
   "source": "osm"
  },
  {
   "nom": "McDonald's Rue du Renard",
   "adresse": "Rue du Renard",
   "cp": "",
   "ville": "Paris",
   "lat": 48.857933,
   "lng": 2.351487,
   "source": "osm"
  },
  {
   "nom": "McDonald's 1 Rue de l'Échelle",
   "adresse": "1 Rue de l'Échelle",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.863425,
   "lng": 2.333698,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 11 Place du Carrousel",
   "adresse": "11 Place du Carrousel",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.862451,
   "lng": 2.334758,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 116 Rue de Rivoli",
   "adresse": "116 Rue de Rivoli",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.859345,
   "lng": 2.346111,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 14 Rue Berger",
   "adresse": "14 Rue Berger",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.861012,
   "lng": 2.348219,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 17 Rue de l'Arc en Ciel",
   "adresse": "17 Rue de l'Arc en Ciel",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.861955,
   "lng": 2.345887,
   "source": "osm"
  },
  {
   "nom": "McDonald's 2 Allée Blaise Cendrars",
   "adresse": "2 Allée Blaise Cendrars",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.862302,
   "lng": 2.343892,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 7 Boulevard de la Madeleine",
   "adresse": "7 Boulevard de la Madeleine",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.869559,
   "lng": 2.326985,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 141 Boulevard de Sébastopol",
   "adresse": "141 Boulevard de Sébastopol",
   "cp": "75002",
   "ville": "Paris",
   "lat": 48.869153,
   "lng": 2.353897,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 23 Rue des Petits Carreaux",
   "adresse": "23 Rue des Petits Carreaux",
   "cp": "75002",
   "ville": "Paris",
   "lat": 48.867268,
   "lng": 2.347157,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 19 Place de la République",
   "adresse": "19 Place de la République",
   "cp": "75003",
   "ville": "Paris",
   "lat": 48.867606,
   "lng": 2.362361,
   "source": "osm"
  },
  {
   "nom": "McDonald's 2 Boulevard de l'Hôpital",
   "adresse": "2 Boulevard de l'Hôpital",
   "cp": "75005",
   "ville": "Paris",
   "lat": 48.843065,
   "lng": 2.363704,
   "source": "osm"
  },
  {
   "nom": "McDonald's 55 Rue de la Harpe",
   "adresse": "55 Rue de la Harpe",
   "cp": "75005",
   "ville": "Paris",
   "lat": 48.85142,
   "lng": 2.343755,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 167 Rue de Rennes",
   "adresse": "167 Rue de Rennes",
   "cp": "75006",
   "ville": "Paris",
   "lat": 48.844502,
   "lng": 2.324733,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 119 Rue Saint-Lazare",
   "adresse": "119 Rue Saint-Lazare",
   "cp": "75008",
   "ville": "Paris",
   "lat": 48.875276,
   "lng": 2.325579,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 140 Avenue des Champs Élysées",
   "adresse": "140 Avenue des Champs Élysées",
   "cp": "75008",
   "ville": "Paris",
   "lat": 48.87292,
   "lng": 2.299097,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 2 Cour du Havre",
   "adresse": "2 Cour du Havre",
   "cp": "75008",
   "ville": "Paris",
   "lat": 48.876219,
   "lng": 2.326464,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 82 Avenue des Champs Élysées",
   "adresse": "82 Avenue des Champs Élysées",
   "cp": "75008",
   "ville": "Paris",
   "lat": 48.871452,
   "lng": 2.304102,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 1 Rue du Faubourg Poissonnière",
   "adresse": "1 Rue du Faubourg Poissonnière",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.870959,
   "lng": 2.347719,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 20 Boulevard Montmartre",
   "adresse": "20 Boulevard Montmartre",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.872138,
   "lng": 2.340269,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 34 Boulevard des Italiens",
   "adresse": "34 Boulevard des Italiens",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.871313,
   "lng": 2.335084,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 38 Rue Cadet",
   "adresse": "38 Rue Cadet",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.876156,
   "lng": 2.344161,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 73 Rue de Caumartin",
   "adresse": "73 Rue de Caumartin",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.875456,
   "lng": 2.32838,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 92 Rue de Provence",
   "adresse": "92 Rue de Provence",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.874296,
   "lng": 2.330016,
   "source": "osm+ban"
  },
  {
   "nom": "M Originals",
   "adresse": "145 Rue du Faubourg Saint-Martin",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.876671,
   "lng": 2.360307,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 29 Rue du Faubourg du Temple",
   "adresse": "29 Rue du Faubourg du Temple",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.868959,
   "lng": 2.367679,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 4 Rue de Compiègne",
   "adresse": "4 Rue de Compiègne",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.879979,
   "lng": 2.353805,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 84 Boulevard de Magenta",
   "adresse": "84 Boulevard de Magenta",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.876305,
   "lng": 2.356371,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 1 Boulevard de Belleville",
   "adresse": "1 Boulevard de Belleville",
   "cp": "75011",
   "ville": "Paris",
   "lat": 48.867044,
   "lng": 2.382423,
   "source": "osm"
  },
  {
   "nom": "McDonald's 134 Rue de la Roquette",
   "adresse": "134 Rue de la Roquette",
   "cp": "75011",
   "ville": "Paris",
   "lat": 48.857481,
   "lng": 2.380283,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 4 Boulevard Richard Lenoir",
   "adresse": "4 Boulevard Richard Lenoir",
   "cp": "75011",
   "ville": "Paris",
   "lat": 48.854048,
   "lng": 2.369996,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 88B Avenue Parmentier",
   "adresse": "88B Avenue Parmentier",
   "cp": "75011",
   "ville": "Paris",
   "lat": 48.86548,
   "lng": 2.374746,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 116 Boulevard Diderot",
   "adresse": "116 Boulevard Diderot",
   "cp": "75012",
   "ville": "Paris",
   "lat": 48.847179,
   "lng": 2.386684,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 282 Avenue Daumesnil",
   "adresse": "282 Avenue Daumesnil",
   "cp": "75012",
   "ville": "Paris",
   "lat": 48.835478,
   "lng": 2.40608,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 80 Rue Traversière",
   "adresse": "80 Rue Traversière",
   "cp": "75012",
   "ville": "Paris",
   "lat": 48.851121,
   "lng": 2.376231,
   "source": "osm"
  },
  {
   "nom": "McDonald's Originals",
   "adresse": "19 Rue de Châlon",
   "cp": "75012",
   "ville": "Paris",
   "lat": 48.84451,
   "lng": 2.376039,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 11 Avenue de Choisy",
   "adresse": "11 Avenue de Choisy",
   "cp": "75013",
   "ville": "Paris",
   "lat": 48.82069,
   "lng": 2.363939,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 2 Boulevard Arago",
   "adresse": "2 Boulevard Arago",
   "cp": "75013",
   "ville": "Paris",
   "lat": 48.836666,
   "lng": 2.350696,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 211-213 Boulevard Vincent Auriol",
   "adresse": "211-213 Boulevard Vincent Auriol",
   "cp": "75013",
   "ville": "",
   "lat": 48.830722,
   "lng": 2.356688,
   "source": "osm"
  },
  {
   "nom": "McDonald's 82 Avenue d'Italie",
   "adresse": "82 Avenue d'Italie",
   "cp": "75013",
   "ville": "Paris",
   "lat": 48.825995,
   "lng": 2.357014,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 91 Rue de Tolbiac",
   "adresse": "91 Rue de Tolbiac",
   "cp": "75013",
   "ville": "Paris",
   "lat": 48.826927,
   "lng": 2.366661,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 27 Rue du Départ",
   "adresse": "27 Rue du Départ",
   "cp": "75014",
   "ville": "Paris",
   "lat": 48.841578,
   "lng": 2.322454,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 5 Avenue du Général Leclerc",
   "adresse": "5 Avenue du Général Leclerc",
   "cp": "75014",
   "ville": "Paris",
   "lat": 48.833201,
   "lng": 2.331804,
   "source": "osm"
  },
  {
   "nom": "McDonald's 71 Avenue du Général Leclerc",
   "adresse": "71 Avenue du Général Leclerc",
   "cp": "75014",
   "ville": "Paris",
   "lat": 48.828399,
   "lng": 2.327685,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 1 Rue du Commerce",
   "adresse": "1 Rue du Commerce",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.84884,
   "lng": 2.297779,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 192 Rue de la Convention",
   "adresse": "192 Rue de la Convention",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.837467,
   "lng": 2.295601,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 21 Boulevard de Vaugirard",
   "adresse": "21 Boulevard de Vaugirard",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.841306,
   "lng": 2.318898,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 79 Rue Lecourbe",
   "adresse": "79 Rue Lecourbe",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.843167,
   "lng": 2.304949,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's Rue Linois",
   "adresse": "Rue Linois",
   "cp": "75015",
   "ville": "",
   "lat": 48.846906,
   "lng": 2.285017,
   "source": "osm"
  },
  {
   "nom": "McDonald's 45 Rue de l'Annonciation",
   "adresse": "45 Rue de l'Annonciation",
   "cp": "75016",
   "ville": "Paris",
   "lat": 48.857612,
   "lng": 2.277682,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 145 Avenue de Villiers",
   "adresse": "145 Avenue de Villiers",
   "cp": "75017",
   "ville": "Paris",
   "lat": 48.885445,
   "lng": 2.292082,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 2 Rue Troyon",
   "adresse": "2 Rue Troyon",
   "cp": "75017",
   "ville": "Paris",
   "lat": 48.875599,
   "lng": 2.296062,
   "source": "osm"
  },
  {
   "nom": "McDonald's 277 Boulevard Pereire",
   "adresse": "277 Boulevard Pereire",
   "cp": "75017",
   "ville": "Paris",
   "lat": 48.877682,
   "lng": 2.284676,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 61 Avenue de Clichy",
   "adresse": "61 Avenue de Clichy",
   "cp": "75017",
   "ville": "Paris",
   "lat": 48.887523,
   "lng": 2.325214,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 2 Rue d'Orsel",
   "adresse": "2 Rue d'Orsel",
   "cp": "75018",
   "ville": "Paris",
   "lat": 48.883963,
   "lng": 2.346716,
   "source": "osm"
  },
  {
   "nom": "McDonald's 20 Boulevard de Clichy",
   "adresse": "20 Boulevard de Clichy",
   "cp": "75018",
   "ville": "Paris",
   "lat": 48.88256,
   "lng": 2.337756,
   "source": "osm"
  },
  {
   "nom": "McDonald's 4 Place Albert Kahn",
   "adresse": "4 Place Albert Kahn",
   "cp": "75018",
   "ville": "Paris",
   "lat": 48.895943,
   "lng": 2.346573,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 6 Rue de la Chapelle",
   "adresse": "6 Rue de la Chapelle",
   "cp": "75018",
   "ville": "Paris",
   "lat": 48.890612,
   "lng": 2.360236,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 77 Boulevard Ornano",
   "adresse": "77 Boulevard Ornano",
   "cp": "75018",
   "ville": "Paris",
   "lat": 48.897258,
   "lng": 2.344596,
   "source": "osm"
  },
  {
   "nom": "McDonald's 1 Avenue Simón Bolívar",
   "adresse": "1 Avenue Simón Bolívar",
   "cp": "75019",
   "ville": "Paris",
   "lat": 48.873835,
   "lng": 2.384842,
   "source": "osm"
  },
  {
   "nom": "McDonald's 1 Boulevard Sérurier",
   "adresse": "1 Boulevard Sérurier",
   "cp": "75019",
   "ville": "Paris",
   "lat": 48.877229,
   "lng": 2.406267,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 2 Avenue Secrétan",
   "adresse": "2 Avenue Secrétan",
   "cp": "75019",
   "ville": "Paris",
   "lat": 48.882231,
   "lng": 2.370637,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 208 Avenue Jean Jaurès",
   "adresse": "208 Avenue Jean Jaurès",
   "cp": "75019",
   "ville": "Paris",
   "lat": 48.888521,
   "lng": 2.392791,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 3 Allée Darius Milhaud",
   "adresse": "3 Allée Darius Milhaud",
   "cp": "75019",
   "ville": "Paris",
   "lat": 48.883318,
   "lng": 2.385442,
   "source": "osm"
  },
  {
   "nom": "McDonald's 4 Terrasse du Parc",
   "adresse": "4 Terrasse du Parc",
   "cp": "75019",
   "ville": "Paris",
   "lat": 48.896621,
   "lng": 2.387119,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 93 Avenue de Flandre",
   "adresse": "93 Avenue de Flandre",
   "cp": "75019",
   "ville": "Paris",
   "lat": 48.889835,
   "lng": 2.375218,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 111 Cours de Vincennes",
   "adresse": "111 Cours de Vincennes",
   "cp": "75020",
   "ville": "Paris",
   "lat": 48.847475,
   "lng": 2.410792,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 150 Rue d'Avron",
   "adresse": "150 Rue d'Avron",
   "cp": "75020",
   "ville": "Paris",
   "lat": 48.853343,
   "lng": 2.410345,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 5 Place de la Porte de Bagnolet",
   "adresse": "5 Place de la Porte de Bagnolet",
   "cp": "75020",
   "ville": "Paris",
   "lat": 48.864649,
   "lng": 2.408344,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 7 Place Gambetta",
   "adresse": "7 Place Gambetta",
   "cp": "75020",
   "ville": "Paris",
   "lat": 48.864759,
   "lng": 2.397913,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 1 Place Jean Monnet",
   "adresse": "1 Place Jean Monnet",
   "cp": "75116",
   "ville": "Paris",
   "lat": 48.867843,
   "lng": 2.281356,
   "source": "osm+ban"
  },
  {
   "nom": "McDonald's 3825 Lamar Avenue",
   "adresse": "3825 Lamar Avenue",
   "cp": "75462",
   "ville": "Paris",
   "lat": 33.662289,
   "lng": -95.50632,
   "source": "osm"
  }
 ],
 "kfc": [
  {
   "nom": "KFC 10 Place de Clichy",
   "adresse": "10 Place de Clichy",
   "cp": "",
   "ville": "",
   "lat": 48.883594,
   "lng": 2.328396,
   "source": "osm"
  },
  {
   "nom": "KFC 1 Allée Jules Supervielle",
   "adresse": "1 Allée Jules Supervielle",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.862278,
   "lng": 2.34448,
   "source": "osm+ban"
  },
  {
   "nom": "KFC 31-35 Boulevard de Sébastopol",
   "adresse": "31-35 Boulevard de Sébastopol",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.860757,
   "lng": 2.349172,
   "source": "osm"
  },
  {
   "nom": "KFC 21 Place de la République",
   "adresse": "21 Place de la République",
   "cp": "75003",
   "ville": "Paris",
   "lat": 48.867695,
   "lng": 2.362218,
   "source": "osm+ban"
  },
  {
   "nom": "KFC 5 Boulevard Beaumarchais",
   "adresse": "5 Boulevard Beaumarchais",
   "cp": "75004",
   "ville": "Paris",
   "lat": 48.854242,
   "lng": 2.368554,
   "source": "osm"
  },
  {
   "nom": "KFC 35 Boulevard Saint-Michel",
   "adresse": "35 Boulevard Saint-Michel",
   "cp": "75005",
   "ville": "Paris",
   "lat": 48.849694,
   "lng": 2.34256,
   "source": "osm+ban"
  },
  {
   "nom": "KFC 117 Rue Saint-Lazare",
   "adresse": "117 Rue Saint-Lazare",
   "cp": "75008",
   "ville": "Paris",
   "lat": 48.875296,
   "lng": 2.325758,
   "source": "osm+ban"
  },
  {
   "nom": "KFC 20 Boulevard Montmartre",
   "adresse": "20 Boulevard Montmartre",
   "cp": "75009",
   "ville": "",
   "lat": 48.872078,
   "lng": 2.340523,
   "source": "osm"
  },
  {
   "nom": "KFC 1 Rue d'Alsace",
   "adresse": "1 Rue d'Alsace",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.876523,
   "lng": 2.35741,
   "source": "osm+ban"
  },
  {
   "nom": "KFC 15 Rue de Dunkerque",
   "adresse": "15 Rue de Dunkerque",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.879552,
   "lng": 2.356325,
   "source": "osm+ban"
  },
  {
   "nom": "KFC Boulevard Saint-Denis",
   "adresse": "Boulevard Saint-Denis",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.869569,
   "lng": 2.354069,
   "source": "osm+ban"
  },
  {
   "nom": "KFC 211-213 Boulevard Vincent Auriol",
   "adresse": "211-213 Boulevard Vincent Auriol",
   "cp": "75013",
   "ville": "",
   "lat": 48.830771,
   "lng": 2.356794,
   "source": "osm"
  },
  {
   "nom": "KFC 76 Avenue d'Italie",
   "adresse": "76 Avenue d'Italie",
   "cp": "75013",
   "ville": "Paris",
   "lat": 48.826285,
   "lng": 2.356969,
   "source": "osm+ban"
  },
  {
   "nom": "KFC 4 Avenue Jean Moulin",
   "adresse": "4 Avenue Jean Moulin",
   "cp": "75014",
   "ville": "Paris",
   "lat": 48.827741,
   "lng": 2.326174,
   "source": "osm+ban"
  },
  {
   "nom": "KFC 349 Rue de Vaugirard",
   "adresse": "349 Rue de Vaugirard",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.837025,
   "lng": 2.296272,
   "source": "osm+ban"
  },
  {
   "nom": "KFC 16 Boulevard de Clichy",
   "adresse": "16 Boulevard de Clichy",
   "cp": "75018",
   "ville": "Paris",
   "lat": 48.882505,
   "lng": 2.338093,
   "source": "osm"
  },
  {
   "nom": "KFC 35 Boulevard Ney",
   "adresse": "35 Boulevard Ney",
   "cp": "75018",
   "ville": "Paris",
   "lat": 48.89774,
   "lng": 2.344114,
   "source": "osm+ban"
  },
  {
   "nom": "KFC 46 Place du Château Rouge",
   "adresse": "46 Place du Château Rouge",
   "cp": "75018",
   "ville": "Paris",
   "lat": 48.887223,
   "lng": 2.349889,
   "source": "osm+ban"
  },
  {
   "nom": "KFC 152 Boulevard de Ménilmontant",
   "adresse": "152 Boulevard de Ménilmontant",
   "cp": "75020",
   "ville": "Paris",
   "lat": 48.867061,
   "lng": 2.383616,
   "source": "osm+ban"
  }
 ],
 "fiveguys": [
  {
   "nom": "Five Guys",
   "adresse": "42 Cour Saint-Émilion",
   "cp": "",
   "ville": "",
   "lat": 48.833258,
   "lng": 2.3869,
   "source": "osm"
  },
  {
   "nom": "Five Guys",
   "adresse": "2 Boulevard Haussmann",
   "cp": "",
   "ville": "",
   "lat": 48.872222,
   "lng": 2.339722,
   "source": "osm"
  },
  {
   "nom": "Five Guys",
   "adresse": "81 Boulevard de Clichy",
   "cp": "",
   "ville": "",
   "lat": 48.883678,
   "lng": 2.328501,
   "source": "osm"
  },
  {
   "nom": "Five Guys Opéra",
   "adresse": "17 Boulevard des Capucines",
   "cp": "",
   "ville": "",
   "lat": 48.870349,
   "lng": 2.331704,
   "source": "osm"
  },
  {
   "nom": "Five Guys",
   "adresse": "24 Rue Berger",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.860948,
   "lng": 2.347379,
   "source": "osm+ban"
  },
  {
   "nom": "Five Guys",
   "adresse": "184 Rue du Temple",
   "cp": "75003",
   "ville": "Paris",
   "lat": 48.867037,
   "lng": 2.363297,
   "source": "osm+ban"
  },
  {
   "nom": "Five Guys",
   "adresse": "49 Avenue des Champs Élysées",
   "cp": "75008",
   "ville": "Paris",
   "lat": 48.870032,
   "lng": 2.305585,
   "source": "osm+ban"
  },
  {
   "nom": "Five Guys",
   "adresse": "3 Place Blanche",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.883444,
   "lng": 2.332514,
   "source": "osm"
  },
  {
   "nom": "Five Guys",
   "adresse": "46 Rue de la Chaussée d'Antin",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.873756,
   "lng": 2.333102,
   "source": "osm+ban"
  },
  {
   "nom": "Five Guys",
   "adresse": "6 Place Napoléon III",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.880113,
   "lng": 2.355144,
   "source": "osm+ban"
  },
  {
   "nom": "Five Guys",
   "adresse": "5 Rue du Faubourg Saint-Antoine",
   "cp": "75011",
   "ville": "Paris",
   "lat": 48.853106,
   "lng": 2.37083,
   "source": "osm"
  }
 ],
 "starbucks": [
  {
   "nom": "Starbucks 1-7 Rue Pierre Lescot",
   "adresse": "1-7 Rue Pierre Lescot",
   "cp": "",
   "ville": "",
   "lat": 48.861565,
   "lng": 2.347216,
   "source": "osm"
  },
  {
   "nom": "Starbucks 11 Boulevard de Sébastopol",
   "adresse": "11 Boulevard de Sébastopol",
   "cp": "",
   "ville": "",
   "lat": 48.858958,
   "lng": 2.348178,
   "source": "osm"
  },
  {
   "nom": "Starbucks 162 Rue du Faubourg Saint-Honoré",
   "adresse": "162 Rue du Faubourg Saint-Honoré",
   "cp": "",
   "ville": "",
   "lat": 48.873401,
   "lng": 2.309807,
   "source": "osm"
  },
  {
   "nom": "Starbucks 28 Avenue de l'Opéra",
   "adresse": "28 Avenue de l'Opéra",
   "cp": "",
   "ville": "Paris",
   "lat": 48.867317,
   "lng": 2.334015,
   "source": "osm"
  },
  {
   "nom": "Starbucks Avenue de Wagram",
   "adresse": "Avenue de Wagram",
   "cp": "",
   "ville": "",
   "lat": 48.876163,
   "lng": 2.296464,
   "source": "osm"
  },
  {
   "nom": "Starbucks Boulevard Saint-Michel",
   "adresse": "Boulevard Saint-Michel",
   "cp": "",
   "ville": "",
   "lat": 48.851942,
   "lng": 2.34369,
   "source": "osm"
  },
  {
   "nom": "Starbucks 1 Place de la Rotonde",
   "adresse": "1 Place de la Rotonde",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.862427,
   "lng": 2.344171,
   "source": "osm"
  },
  {
   "nom": "Starbucks 12S1 Place du Carrousel",
   "adresse": "12S1 Place du Carrousel",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.86188,
   "lng": 2.334472,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 2 Rue de l'Échelle",
   "adresse": "2 Rue de l'Échelle",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.863396,
   "lng": 2.334135,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 32 Rue Berger",
   "adresse": "32 Rue Berger",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.861583,
   "lng": 2.346431,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 77 Rue Rambuteau",
   "adresse": "77 Rue Rambuteau",
   "cp": "75001",
   "ville": "Paris",
   "lat": 48.862034,
   "lng": 2.349544,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks Passage de la Canopée",
   "adresse": "Passage de la Canopée",
   "cp": "75001",
   "ville": "Paris 1er Arrondissement",
   "lat": 48.86149,
   "lng": 2.346218,
   "source": "osm"
  },
  {
   "nom": "Starbucks 21 Rue des Petits Carreaux",
   "adresse": "21 Rue des Petits Carreaux",
   "cp": "75002",
   "ville": "Paris",
   "lat": 48.867175,
   "lng": 2.347154,
   "source": "osm"
  },
  {
   "nom": "Starbucks 3 Boulevard des Capucines",
   "adresse": "3 Boulevard des Capucines",
   "cp": "75002",
   "ville": "Paris",
   "lat": 48.87069,
   "lng": 2.333564,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 7 Boulevard Poissonnière",
   "adresse": "7 Boulevard Poissonnière",
   "cp": "75002",
   "ville": "Paris",
   "lat": 48.870652,
   "lng": 2.346893,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 10 Rue de Rivoli",
   "adresse": "10 Rue de Rivoli",
   "cp": "75004",
   "ville": "Paris",
   "lat": 48.85549,
   "lng": 2.360529,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 32 Rue Quincampoix",
   "adresse": "32 Rue Quincampoix",
   "cp": "75004",
   "ville": "Paris",
   "lat": 48.860442,
   "lng": 2.350354,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 4 Rue du Renard",
   "adresse": "4 Rue du Renard",
   "cp": "75004",
   "ville": "Paris",
   "lat": 48.85785,
   "lng": 2.351837,
   "source": "osm"
  },
  {
   "nom": "Starbucks 118 Rue Monge",
   "adresse": "118 Rue Monge",
   "cp": "75005",
   "ville": "",
   "lat": 48.838941,
   "lng": 2.35063,
   "source": "osm"
  },
  {
   "nom": "Starbucks 24 Boulevard Saint-Michel",
   "adresse": "24 Boulevard Saint-Michel",
   "cp": "75006",
   "ville": "Paris",
   "lat": 48.851002,
   "lng": 2.342682,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 91 Boulevard Saint-Germain",
   "adresse": "91 Boulevard Saint-Germain",
   "cp": "75006",
   "ville": "Paris",
   "lat": 48.851965,
   "lng": 2.339466,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 88B Rue Saint-Dominique",
   "adresse": "88B Rue Saint-Dominique",
   "cp": "75007",
   "ville": "Paris",
   "lat": 48.859481,
   "lng": 2.305981,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 43 Rue Pasquier",
   "adresse": "43 Rue Pasquier",
   "cp": "75008",
   "ville": "Paris",
   "lat": 48.875376,
   "lng": 2.323651,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 78 Avenue des Champs Élysées",
   "adresse": "78 Avenue des Champs Élysées",
   "cp": "75008",
   "ville": "Paris",
   "lat": 48.871463,
   "lng": 2.304426,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 9 Rue d'Amsterdam",
   "adresse": "9 Rue d'Amsterdam",
   "cp": "75008",
   "ville": "Paris",
   "lat": 48.876425,
   "lng": 2.326741,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 18 Boulevard Montmartre",
   "adresse": "18 Boulevard Montmartre",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.87205,
   "lng": 2.340708,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 32 Boulevard Haussmann",
   "adresse": "32 Boulevard Haussmann",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.872926,
   "lng": 2.334658,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 4 Rue de Sèze",
   "adresse": "4 Rue de Sèze",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.870221,
   "lng": 2.327432,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 47 Passage du Havre",
   "adresse": "47 Passage du Havre",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.87512,
   "lng": 2.327194,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 5 Place Blanche",
   "adresse": "5 Place Blanche",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.883542,
   "lng": 2.332095,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 67 Rue la Fayette",
   "adresse": "67 Rue la Fayette",
   "cp": "75009",
   "ville": "Paris",
   "lat": 48.876179,
   "lng": 2.344528,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 10 Place Napoléon III",
   "adresse": "10 Place Napoléon III",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.880288,
   "lng": 2.354299,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 189 Rue du Faubourg Saint-Denis",
   "adresse": "189 Rue du Faubourg Saint-Denis",
   "cp": "75010",
   "ville": "Paris",
   "lat": 48.881685,
   "lng": 2.3579,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 2 Place de la République",
   "adresse": "2 Place de la République",
   "cp": "75011",
   "ville": "Paris",
   "lat": 48.866329,
   "lng": 2.365122,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 29 Rue du Faubourg Saint-Antoine",
   "adresse": "29 Rue du Faubourg Saint-Antoine",
   "cp": "75011",
   "ville": "Paris",
   "lat": 48.852629,
   "lng": 2.371713,
   "source": "osm"
  },
  {
   "nom": "Starbucks 211 Rue de Bercy",
   "adresse": "211 Rue de Bercy",
   "cp": "75012",
   "ville": "Paris",
   "lat": 48.845174,
   "lng": 2.371122,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 28 Rue de Châlon",
   "adresse": "28 Rue de Châlon",
   "cp": "75012",
   "ville": "Paris",
   "lat": 48.844306,
   "lng": 2.37646,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 38P4 Rue de Châlon",
   "adresse": "38P4 Rue de Châlon",
   "cp": "75012",
   "ville": "Paris",
   "lat": 48.844907,
   "lng": 2.376079,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 4 Place Félix Éboué",
   "adresse": "4 Place Félix Éboué",
   "cp": "75012",
   "ville": "",
   "lat": 48.839263,
   "lng": 2.39517,
   "source": "osm"
  },
  {
   "nom": "Starbucks 5 Rue de l'Ambroisie",
   "adresse": "5 Rue de l'Ambroisie",
   "cp": "75012",
   "ville": "Paris",
   "lat": 48.833869,
   "lng": 2.386087,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 6 Place Louis Armand",
   "adresse": "6 Place Louis Armand",
   "cp": "75012",
   "ville": "Paris",
   "lat": 48.84472,
   "lng": 2.373654,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 107 Avenue de France",
   "adresse": "107 Avenue de France",
   "cp": "75013",
   "ville": "Paris",
   "lat": 48.829903,
   "lng": 2.376943,
   "source": "osm"
  },
  {
   "nom": "Starbucks 30 Avenue d'Italie",
   "adresse": "30 Avenue d'Italie",
   "cp": "75013",
   "ville": "Paris",
   "lat": 48.829505,
   "lng": 2.354978,
   "source": "osm"
  },
  {
   "nom": "Starbucks 70 Boulevard du Montparnasse",
   "adresse": "70 Boulevard du Montparnasse",
   "cp": "75014",
   "ville": "Paris",
   "lat": 48.843341,
   "lng": 2.324867,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 22 Place Raoul Dautry",
   "adresse": "22 Place Raoul Dautry",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.841071,
   "lng": 2.320505,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 297 Rue de Vaugirard",
   "adresse": "297 Rue de Vaugirard",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.839089,
   "lng": 2.300297,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 43 Avenue Félix Faure",
   "adresse": "43 Avenue Félix Faure",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.840891,
   "lng": 2.287724,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks 85 Rue Saint-Charles",
   "adresse": "85 Rue Saint-Charles",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.847009,
   "lng": 2.286073,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks Avenue de la Motte-Picquet",
   "adresse": "Avenue de la Motte-Picquet",
   "cp": "75015",
   "ville": "Paris",
   "lat": 48.849459,
   "lng": 2.298112,
   "source": "osm"
  },
  {
   "nom": "Starbucks 2T Place de la Porte Maillot",
   "adresse": "2T Place de la Porte Maillot",
   "cp": "75017",
   "ville": "Paris",
   "lat": 48.878599,
   "lng": 2.283367,
   "source": "osm+ban"
  },
  {
   "nom": "Starbucks Rue Norvins",
   "adresse": "Rue Norvins",
   "cp": "75018",
   "ville": "Paris",
   "lat": 48.88681,
   "lng": 2.340625,
   "source": "osm"
  },
  {
   "nom": "Starbucks 90 Avenue Victor Hugo",
   "adresse": "90 Avenue Victor Hugo",
   "cp": "75116",
   "ville": "Paris",
   "lat": 48.869218,
   "lng": 2.283986,
   "source": "osm"
  },
  {
   "nom": "Starbucks 2610 North Main Street",
   "adresse": "2610 North Main Street",
   "cp": "75460",
   "ville": "Paris",
   "lat": 33.688262,
   "lng": -95.553661,
   "source": "osm"
  },
  {
   "nom": "Starbucks 3855 Northeast Loop 286",
   "adresse": "3855 Northeast Loop 286",
   "cp": "75460",
   "ville": "Paris",
   "lat": 33.662802,
   "lng": -95.509322,
   "source": "osm"
  }
 ]
};

export const PRODUITS = [
 {
  "id": "burg-petite-salade",
  "enseigne": "burgerking",
  "nom": "Petite salade",
  "categorie": "salade",
  "poids_g": 70.0,
  "kcal": 51.0,
  "prot": 4.0,
  "gluc": 1.5,
  "lip": 3.0
 },
 {
  "id": "burg-krispper-tenders-x10",
  "enseigne": "burgerking",
  "nom": "Krispper Tenders x10",
  "categorie": "poulet",
  "poids_g": 412.0,
  "kcal": 1101.0,
  "prot": 81.0,
  "gluc": 71.0,
  "lip": 56.0
 },
 {
  "id": "burg-krispper-tenders-x2",
  "enseigne": "burgerking",
  "nom": "Krispper Tenders x2",
  "categorie": "poulet",
  "poids_g": 82.0,
  "kcal": 220.0,
  "prot": 16.0,
  "gluc": 14.0,
  "lip": 11.0
 },
 {
  "id": "burg-krispper-tenders-x5",
  "enseigne": "burgerking",
  "nom": "Krispper Tenders x5",
  "categorie": "poulet",
  "poids_g": 206.0,
  "kcal": 551.0,
  "prot": 40.0,
  "gluc": 35.0,
  "lip": 28.0
 },
 {
  "id": "burg-cappuccino",
  "enseigne": "burgerking",
  "nom": "Cappuccino",
  "categorie": "boisson",
  "poids_g": 167.0,
  "kcal": 87.0,
  "prot": 5.4,
  "gluc": 6.9,
  "lip": 3.1
 },
 {
  "id": "burg-cafe-latte",
  "enseigne": "burgerking",
  "nom": "Café Latté",
  "categorie": "boisson",
  "poids_g": 206.0,
  "kcal": 105.0,
  "prot": 6.5,
  "gluc": 8.7,
  "lip": 3.7
 },
 {
  "id": "burg-king-nuggets-10",
  "enseigne": "burgerking",
  "nom": "King Nuggets® (10)",
  "categorie": "poulet",
  "poids_g": 153.0,
  "kcal": 393.0,
  "prot": 24.0,
  "gluc": 33.0,
  "lip": 19.0
 },
 {
  "id": "burg-double-cheese-bacon",
  "enseigne": "burgerking",
  "nom": "Double Cheese Bacon",
  "categorie": "burger",
  "poids_g": 172.0,
  "kcal": 482.0,
  "prot": 29.0,
  "gluc": 33.0,
  "lip": 25.0
 },
 {
  "id": "burg-big-king-xxl",
  "enseigne": "burgerking",
  "nom": "Big King XXL®",
  "categorie": "burger",
  "poids_g": 361.0,
  "kcal": 964.0,
  "prot": 56.0,
  "gluc": 49.0,
  "lip": 59.0
 },
 {
  "id": "burg-king-nuggets-7",
  "enseigne": "burgerking",
  "nom": "King Nuggets® (7)",
  "categorie": "poulet",
  "poids_g": 120.0,
  "kcal": 260.0,
  "prot": 15.0,
  "gluc": 25.0,
  "lip": 11.0
 },
 {
  "id": "burg-king-nuggets-4",
  "enseigne": "burgerking",
  "nom": "King Nuggets® (4)",
  "categorie": "poulet",
  "poids_g": 80.0,
  "kcal": 174.0,
  "prot": 10.0,
  "gluc": 17.0,
  "lip": 7.2
 },
 {
  "id": "burg-big-king",
  "enseigne": "burgerking",
  "nom": "Big King®",
  "categorie": "burger",
  "poids_g": 179.0,
  "kcal": 482.0,
  "prot": 27.0,
  "gluc": 30.0,
  "lip": 28.0
 },
 {
  "id": "burg-double-bbk",
  "enseigne": "burgerking",
  "nom": "Double BBK",
  "categorie": "burger",
  "poids_g": 357.0,
  "kcal": 1095.0,
  "prot": 61.0,
  "gluc": 53.0,
  "lip": 70.0
 },
 {
  "id": "burg-double-whopper-cheese",
  "enseigne": "burgerking",
  "nom": "Double Whopper® Cheese",
  "categorie": "burger",
  "poids_g": 380.0,
  "kcal": 934.0,
  "prot": 52.0,
  "gluc": 49.0,
  "lip": 58.0
 },
 {
  "id": "burg-kingbox-20-king-nuggets",
  "enseigne": "burgerking",
  "nom": "Kingbox 20 King Nuggets®",
  "categorie": "poulet",
  "poids_g": 400.0,
  "kcal": 868.0,
  "prot": 48.0,
  "gluc": 85.0,
  "lip": 36.0
 },
 {
  "id": "burg-double-steakhouse",
  "enseigne": "burgerking",
  "nom": "Double Steakhouse",
  "categorie": "burger",
  "poids_g": 384.0,
  "kcal": 1134.0,
  "prot": 61.0,
  "gluc": 55.0,
  "lip": 74.0
 },
 {
  "id": "burg-hamburger",
  "enseigne": "burgerking",
  "nom": "Hamburger",
  "categorie": "burger",
  "poids_g": 106.0,
  "kcal": 266.0,
  "prot": 14.0,
  "gluc": 29.0,
  "lip": 10.0
 },
 {
  "id": "burg-cheeseburger",
  "enseigne": "burgerking",
  "nom": "Cheeseburger",
  "categorie": "burger",
  "poids_g": 118.0,
  "kcal": 305.0,
  "prot": 16.0,
  "gluc": 29.0,
  "lip": 13.0
 },
 {
  "id": "burg-master-raclette-fumee",
  "enseigne": "burgerking",
  "nom": "Master Raclette Fumée",
  "categorie": "burger",
  "poids_g": 304.0,
  "kcal": 841.0,
  "prot": 43.0,
  "gluc": 50.0,
  "lip": 53.0
 },
 {
  "id": "burg-boisson-cacaotee",
  "enseigne": "burgerking",
  "nom": "Boisson Cacaotée",
  "categorie": "boisson",
  "poids_g": 183.0,
  "kcal": 108.0,
  "prot": 5.4,
  "gluc": 18.0,
  "lip": 1.6
 },
 {
  "id": "burg-expresso",
  "enseigne": "burgerking",
  "nom": "Expresso",
  "categorie": "boisson",
  "poids_g": 44.0,
  "kcal": 27.0,
  "prot": 1.3,
  "gluc": 0.9,
  "lip": 1.1
 },
 {
  "id": "burg-master-poulet-raclette-fumee",
  "enseigne": "burgerking",
  "nom": "Master Poulet Raclette Fumée",
  "categorie": "burger",
  "poids_g": 320.0,
  "kcal": 838.0,
  "prot": 40.0,
  "gluc": 69.0,
  "lip": 44.0
 },
 {
  "id": "burg-caesar-chicken-bowl",
  "enseigne": "burgerking",
  "nom": "Caesar Chicken Bowl",
  "categorie": "salade",
  "poids_g": 296.0,
  "kcal": 529.0,
  "prot": 25.0,
  "gluc": 32.0,
  "lip": 33.0
 },
 {
  "id": "burg-cafe-allonge",
  "enseigne": "burgerking",
  "nom": "Café allongé",
  "categorie": "boisson",
  "poids_g": 162.0,
  "kcal": 34.0,
  "prot": 1.6,
  "gluc": 1.1,
  "lip": 1.4
 },
 {
  "id": "burg-bbk",
  "enseigne": "burgerking",
  "nom": "BBK",
  "categorie": "burger",
  "poids_g": 254.0,
  "kcal": 788.0,
  "prot": 37.0,
  "gluc": 52.0,
  "lip": 47.0
 },
 {
  "id": "burg-double-expresso",
  "enseigne": "burgerking",
  "nom": "Double expresso",
  "categorie": "boisson",
  "poids_g": 91.0,
  "kcal": 48.0,
  "prot": 2.2,
  "gluc": 1.6,
  "lip": 2.0
 },
 {
  "id": "burg-king-yaourt",
  "enseigne": "burgerking",
  "nom": "King Yaourt",
  "categorie": "dessert",
  "poids_g": 100.0,
  "kcal": 66.0,
  "prot": 3.0,
  "gluc": 11.0,
  "lip": 1.1
 },
 {
  "id": "burg-veggie-whopper",
  "enseigne": "burgerking",
  "nom": "Veggie Whopper",
  "categorie": "burger",
  "poids_g": 289.0,
  "kcal": 595.0,
  "prot": 27.0,
  "gluc": 57.0,
  "lip": 29.0
 },
 {
  "id": "burg-chicken-louisiane-steakhouse",
  "enseigne": "burgerking",
  "nom": "Chicken Louisiane Steakhouse",
  "categorie": "burger",
  "poids_g": 317.0,
  "kcal": 846.0,
  "prot": 38.0,
  "gluc": 68.0,
  "lip": 46.0
 },
 {
  "id": "burg-steakhouse",
  "enseigne": "burgerking",
  "nom": "Steakhouse",
  "categorie": "burger",
  "poids_g": 282.0,
  "kcal": 829.0,
  "prot": 37.0,
  "gluc": 54.0,
  "lip": 51.0
 },
 {
  "id": "burg-king-bacon",
  "enseigne": "burgerking",
  "nom": "King Bacon",
  "categorie": "burger",
  "poids_g": 126.0,
  "kcal": 403.4,
  "prot": 18.0,
  "gluc": 31.0,
  "lip": 23.0
 },
 {
  "id": "burg-whopper",
  "enseigne": "burgerking",
  "nom": "Whopper®",
  "categorie": "burger",
  "poids_g": 278.0,
  "kcal": 629.0,
  "prot": 28.0,
  "gluc": 49.0,
  "lip": 35.0
 },
 {
  "id": "burg-king-fish",
  "enseigne": "burgerking",
  "nom": "King Fish",
  "categorie": "poisson",
  "poids_g": 151.0,
  "kcal": 397.9,
  "prot": 17.0,
  "gluc": 38.0,
  "lip": 19.0
 },
 {
  "id": "burg-veggie-steakhouse",
  "enseigne": "burgerking",
  "nom": "Veggie Steakhouse",
  "categorie": "burger",
  "poids_g": 292.0,
  "kcal": 788.0,
  "prot": 33.0,
  "gluc": 64.0,
  "lip": 44.0
 },
 {
  "id": "burg-double-cbk",
  "enseigne": "burgerking",
  "nom": "Double CBK",
  "categorie": "burger",
  "poids_g": 350.0,
  "kcal": 1110.0,
  "prot": 46.0,
  "gluc": 74.0,
  "lip": 68.0
 },
 {
  "id": "burg-big-fish",
  "enseigne": "burgerking",
  "nom": "Big Fish",
  "categorie": "poisson",
  "poids_g": 194.0,
  "kcal": 484.0,
  "prot": 20.0,
  "gluc": 41.0,
  "lip": 26.0
 },
 {
  "id": "burg-master-brie",
  "enseigne": "burgerking",
  "nom": "Master Brie",
  "categorie": "burger",
  "poids_g": 278.0,
  "kcal": 900.0,
  "prot": 37.0,
  "gluc": 57.0,
  "lip": 58.0
 },
 {
  "id": "burg-kingbox-10-king-nuggets-10-chili-cheese",
  "enseigne": "burgerking",
  "nom": "Kingbox  10 King Nuggets® + 10 Chili Cheese",
  "categorie": "poulet",
  "poids_g": 400.0,
  "kcal": 1024.0,
  "prot": 42.0,
  "gluc": 93.0,
  "lip": 54.0
 },
 {
  "id": "burg-master-poulet-brie-bacon",
  "enseigne": "burgerking",
  "nom": "Master Poulet Brie Bacon",
  "categorie": "burger",
  "poids_g": 295.0,
  "kcal": 917.0,
  "prot": 37.0,
  "gluc": 74.0,
  "lip": 53.0
 },
 {
  "id": "burg-cbk",
  "enseigne": "burgerking",
  "nom": "CBK",
  "categorie": "burger",
  "poids_g": 251.0,
  "kcal": 795.0,
  "prot": 30.0,
  "gluc": 62.0,
  "lip": 46.0
 },
 {
  "id": "burg-kingbox-10-onion-rings-10-king-nuggets",
  "enseigne": "burgerking",
  "nom": "Kingbox 10 Onion Rings + 10 King Nuggets®",
  "categorie": "poulet",
  "poids_g": 350.0,
  "kcal": 853.0,
  "prot": 31.0,
  "gluc": 100.0,
  "lip": 37.0
 },
 {
  "id": "burg-sauce-cheddar-xxl",
  "enseigne": "burgerking",
  "nom": "Sauce Cheddar XXL",
  "categorie": "sauce",
  "poids_g": 60.0,
  "kcal": 163.0,
  "prot": 5.9,
  "gluc": 5.9,
  "lip": 13.0
 },
 {
  "id": "burg-master-brie-rosti",
  "enseigne": "burgerking",
  "nom": "Master Brie Rösti",
  "categorie": "burger",
  "poids_g": 378.0,
  "kcal": 1157.0,
  "prot": 41.0,
  "gluc": 78.0,
  "lip": 76.0
 },
 {
  "id": "burg-king-chicken-bacon",
  "enseigne": "burgerking",
  "nom": "King Chicken Bacon",
  "categorie": "poulet",
  "poids_g": 139.0,
  "kcal": 419.5,
  "prot": 14.0,
  "gluc": 41.0,
  "lip": 21.0
 },
 {
  "id": "burg-tortilla-cheese-bacon",
  "enseigne": "burgerking",
  "nom": "Tortilla Cheese & Bacon",
  "categorie": "burger",
  "poids_g": 234.0,
  "kcal": 755.7,
  "prot": 25.0,
  "gluc": 51.0,
  "lip": 49.0
 },
 {
  "id": "burg-ice-burger-de-noel",
  "enseigne": "burgerking",
  "nom": "Ice Burger de Noël",
  "categorie": "burger",
  "poids_g": 128.0,
  "kcal": 338.0,
  "prot": 11.0,
  "gluc": 54.0,
  "lip": 8.4
 },
 {
  "id": "burg-smoky-chicken",
  "enseigne": "burgerking",
  "nom": "Smoky Chicken",
  "categorie": "poulet",
  "poids_g": 194.0,
  "kcal": 585.0,
  "prot": 19.0,
  "gluc": 42.0,
  "lip": 37.0
 },
 {
  "id": "burg-wrap-chicken-louisiane",
  "enseigne": "burgerking",
  "nom": "Wrap Chicken Louisiane",
  "categorie": "poulet",
  "poids_g": 251.0,
  "kcal": 726.0,
  "prot": 23.0,
  "gluc": 53.0,
  "lip": 44.0
 },
 {
  "id": "burg-petit-shake-vanille",
  "enseigne": "burgerking",
  "nom": "Petit Shake Vanille",
  "categorie": "boisson",
  "poids_g": 160.0,
  "kcal": 160.0,
  "prot": 5.0,
  "gluc": 26.0,
  "lip": 4.0
 },
 {
  "id": "burg-chili-cheese-6",
  "enseigne": "burgerking",
  "nom": "Chili Cheese (6)",
  "categorie": "poulet",
  "poids_g": 120.0,
  "kcal": 354.0,
  "prot": 11.0,
  "gluc": 31.0,
  "lip": 21.0
 },
 {
  "id": "burg-veggie-chicken-louisiane-steakhouse",
  "enseigne": "burgerking",
  "nom": "Veggie Chicken Louisiane Steakhouse",
  "categorie": "burger",
  "poids_g": 279.0,
  "kcal": 783.0,
  "prot": 24.0,
  "gluc": 61.0,
  "lip": 45.0
 },
 {
  "id": "burg-chili-cheese-9",
  "enseigne": "burgerking",
  "nom": "Chili Cheese (9)",
  "categorie": "poulet",
  "poids_g": 180.0,
  "kcal": 531.0,
  "prot": 16.0,
  "gluc": 46.0,
  "lip": 32.0
 },
 {
  "id": "burg-tortilla-veggie-cheese-bacon",
  "enseigne": "burgerking",
  "nom": "Tortilla Veggie Cheese & Bacon",
  "categorie": "poulet",
  "poids_g": 248.0,
  "kcal": 732.9,
  "prot": 22.0,
  "gluc": 54.0,
  "lip": 45.0
 },
 {
  "id": "burg-chili-cheese-4",
  "enseigne": "burgerking",
  "nom": "Chili Cheese (4)",
  "categorie": "poulet",
  "poids_g": 80.0,
  "kcal": 236.0,
  "prot": 7.0,
  "gluc": 20.0,
  "lip": 14.0
 },
 {
  "id": "burg-cappuccino-gourmand-caramel",
  "enseigne": "burgerking",
  "nom": "Cappuccino Gourmand Caramel",
  "categorie": "boisson",
  "poids_g": 202.0,
  "kcal": 196.0,
  "prot": 5.8,
  "gluc": 23.0,
  "lip": 7.6
 },
 {
  "id": "burg-wrap-veggie-chicken-louisiane",
  "enseigne": "burgerking",
  "nom": "Wrap Veggie Chicken Louisiane",
  "categorie": "poulet",
  "poids_g": 266.0,
  "kcal": 710.0,
  "prot": 20.0,
  "gluc": 58.0,
  "lip": 41.0
 },
 {
  "id": "burg-ice-burger-au-nutella",
  "enseigne": "burgerking",
  "nom": "Ice Burger au Nutella®",
  "categorie": "burger",
  "poids_g": 140.0,
  "kcal": 418.0,
  "prot": 11.0,
  "gluc": 56.0,
  "lip": 16.0
 },
 {
  "id": "burg-cafe-latte-gourmand-caramel",
  "enseigne": "burgerking",
  "nom": "Café Latte Gourmand Caramel",
  "categorie": "boisson",
  "poids_g": 166.0,
  "kcal": 179.0,
  "prot": 4.7,
  "gluc": 21.0,
  "lip": 7.0
 },
 {
  "id": "burg-kingbox-10-onion-rings-10-chili-cheese",
  "enseigne": "burgerking",
  "nom": "Kingbox  10 Onion Rings + 10 Chili Cheese",
  "categorie": "poulet",
  "poids_g": 350.0,
  "kcal": 1009.0,
  "prot": 25.0,
  "gluc": 109.0,
  "lip": 55.0
 },
 {
  "id": "burg-king-sundae-caramel",
  "enseigne": "burgerking",
  "nom": "King Sundae Caramel",
  "categorie": "dessert",
  "poids_g": 130.0,
  "kcal": 177.0,
  "prot": 4.0,
  "gluc": 30.0,
  "lip": 4.6
 },
 {
  "id": "burg-boisson-de-noel-au-cacao",
  "enseigne": "burgerking",
  "nom": "Boisson de Noël au Cacao",
  "categorie": "boisson",
  "poids_g": 209.0,
  "kcal": 196.0,
  "prot": 4.4,
  "gluc": 29.0,
  "lip": 6.4
 },
 {
  "id": "burg-king-fries-cheddar-bacon",
  "enseigne": "burgerking",
  "nom": "King Fries Cheddar & Bacon",
  "categorie": "accompagnement",
  "poids_g": 199.0,
  "kcal": 538.0,
  "prot": 12.0,
  "gluc": 66.0,
  "lip": 26.0
 },
 {
  "id": "burg-king-sundae-vanille",
  "enseigne": "burgerking",
  "nom": "King Sundae Vanille",
  "categorie": "dessert",
  "poids_g": 130.0,
  "kcal": 172.0,
  "prot": 3.8,
  "gluc": 29.0,
  "lip": 4.6
 },
 {
  "id": "burg-mini-king-sundae-caramel",
  "enseigne": "burgerking",
  "nom": "Mini King Sundae Caramel",
  "categorie": "dessert",
  "poids_g": 57.0,
  "kcal": 82.0,
  "prot": 1.8,
  "gluc": 14.2,
  "lip": 1.8
 },
 {
  "id": "burg-mini-king-sundae-vanille",
  "enseigne": "burgerking",
  "nom": "Mini King Sundae Vanille",
  "categorie": "dessert",
  "poids_g": 50.0,
  "kcal": 66.0,
  "prot": 1.4,
  "gluc": 11.0,
  "lip": 1.8
 },
 {
  "id": "burg-creamy-shake-chocolate",
  "enseigne": "burgerking",
  "nom": "Creamy Shake Chocolate",
  "categorie": "boisson",
  "poids_g": 209.0,
  "kcal": 324.0,
  "prot": 6.8,
  "gluc": 39.0,
  "lip": 15.0
 },
 {
  "id": "burg-creamy-shake-salted-caramel",
  "enseigne": "burgerking",
  "nom": "Creamy Shake Salted Caramel",
  "categorie": "boisson",
  "poids_g": 209.0,
  "kcal": 324.0,
  "prot": 6.6,
  "gluc": 41.0,
  "lip": 14.0
 },
 {
  "id": "burg-king-fusion-snickers",
  "enseigne": "burgerking",
  "nom": "King Fusion Snickers®",
  "categorie": "dessert",
  "poids_g": 211.0,
  "kcal": 422.0,
  "prot": 8.5,
  "gluc": 64.0,
  "lip": 13.0
 },
 {
  "id": "burg-king-sundae-chocolat",
  "enseigne": "burgerking",
  "nom": "King Sundae Chocolat",
  "categorie": "dessert",
  "poids_g": 132.0,
  "kcal": 196.0,
  "prot": 3.8,
  "gluc": 33.0,
  "lip": 4.5
 },
 {
  "id": "burg-extra-king-fusion-de-noel",
  "enseigne": "burgerking",
  "nom": "Extra King Fusion de Noël",
  "categorie": "dessert",
  "poids_g": 226.0,
  "kcal": 495.0,
  "prot": 9.5,
  "gluc": 78.0,
  "lip": 15.0
 },
 {
  "id": "burg-mini-king-sundae-chocolat",
  "enseigne": "burgerking",
  "nom": "Mini King Sundae Chocolat",
  "categorie": "dessert",
  "poids_g": 57.0,
  "kcal": 83.4,
  "prot": 1.6,
  "gluc": 14.0,
  "lip": 2.0
 },
 {
  "id": "burg-king-fries-double-cheddar",
  "enseigne": "burgerking",
  "nom": "King Fries Double Cheddar",
  "categorie": "accompagnement",
  "poids_g": 219.0,
  "kcal": 563.0,
  "prot": 10.0,
  "gluc": 63.0,
  "lip": 29.0
 },
 {
  "id": "burg-onion-rings-4",
  "enseigne": "burgerking",
  "nom": "Onion Rings (4)",
  "categorie": "accompagnement",
  "poids_g": 60.0,
  "kcal": 167.0,
  "prot": 2.9,
  "gluc": 23.0,
  "lip": 7.6
 },
 {
  "id": "burg-onion-rings-9",
  "enseigne": "burgerking",
  "nom": "Onion Rings (9)",
  "categorie": "accompagnement",
  "poids_g": 135.0,
  "kcal": 377.0,
  "prot": 6.5,
  "gluc": 52.0,
  "lip": 17.0
 },
 {
  "id": "burg-onion-rings-6",
  "enseigne": "burgerking",
  "nom": "Onion Rings (6)",
  "categorie": "accompagnement",
  "poids_g": 90.0,
  "kcal": 251.0,
  "prot": 4.3,
  "gluc": 35.0,
  "lip": 11.0
 },
 {
  "id": "burg-extra-king-fusion-dubai-style",
  "enseigne": "burgerking",
  "nom": "Extra King Fusion Dubaï Style",
  "categorie": "dessert",
  "poids_g": 201.0,
  "kcal": 388.0,
  "prot": 6.6,
  "gluc": 56.0,
  "lip": 15.0
 },
 {
  "id": "burg-king-fusion-dubai-style",
  "enseigne": "burgerking",
  "nom": "King Fusion Dubaï Style",
  "categorie": "dessert",
  "poids_g": 201.0,
  "kcal": 388.0,
  "prot": 6.6,
  "gluc": 56.0,
  "lip": 15.0
 },
 {
  "id": "burg-king-fusion-au-nutella",
  "enseigne": "burgerking",
  "nom": "King Fusion Au Nutella®",
  "categorie": "dessert",
  "poids_g": 177.0,
  "kcal": 417.0,
  "prot": 6.8,
  "gluc": 57.0,
  "lip": 17.0
 },
 {
  "id": "burg-king-fries-cheddar-crispy-onions",
  "enseigne": "burgerking",
  "nom": "King Fries Cheddar & Crispy Onions",
  "categorie": "poulet",
  "poids_g": 200.0,
  "kcal": 561.0,
  "prot": 8.8,
  "gluc": 71.0,
  "lip": 28.0
 },
 {
  "id": "burg-donut-chocolat-noisette",
  "enseigne": "burgerking",
  "nom": "Donut Chocolat Noisette",
  "categorie": "boisson",
  "poids_g": 72.0,
  "kcal": 313.0,
  "prot": 4.8,
  "gluc": 27.0,
  "lip": 20.0
 },
 {
  "id": "burg-donut-speculoos-lotus-biscoff",
  "enseigne": "burgerking",
  "nom": "Donut Spéculoos Lotus Biscoff®",
  "categorie": "dessert",
  "poids_g": 72.0,
  "kcal": 313.0,
  "prot": 4.8,
  "gluc": 27.0,
  "lip": 20.0
 },
 {
  "id": "burg-cookie-duo-chocolat",
  "enseigne": "burgerking",
  "nom": "Cookie Duo Chocolat",
  "categorie": "dessert",
  "poids_g": 85.0,
  "kcal": 400.0,
  "prot": 5.2,
  "gluc": 51.0,
  "lip": 19.0
 },
 {
  "id": "burg-petites-frites",
  "enseigne": "burgerking",
  "nom": "Petites frites",
  "categorie": "accompagnement",
  "poids_g": 90.0,
  "kcal": 239.0,
  "prot": 3.0,
  "gluc": 36.0,
  "lip": 10.0
 },
 {
  "id": "burg-grandes-frites",
  "enseigne": "burgerking",
  "nom": "Grandes frites",
  "categorie": "accompagnement",
  "poids_g": 159.0,
  "kcal": 423.0,
  "prot": 5.3,
  "gluc": 63.0,
  "lip": 18.0
 },
 {
  "id": "burg-grande-gaufrette-fries",
  "enseigne": "burgerking",
  "nom": "Grande Gaufrette Fries",
  "categorie": "dessert",
  "poids_g": 123.0,
  "kcal": 349.0,
  "prot": 4.3,
  "gluc": 37.0,
  "lip": 20.0
 },
 {
  "id": "burg-moyennes-frites",
  "enseigne": "burgerking",
  "nom": "Moyennes frites",
  "categorie": "accompagnement",
  "poids_g": 116.0,
  "kcal": 309.0,
  "prot": 3.8,
  "gluc": 46.0,
  "lip": 13.0
 },
 {
  "id": "burg-moyenne-gaufrette-fries",
  "enseigne": "burgerking",
  "nom": "Moyenne Gaufrette Fries",
  "categorie": "dessert",
  "poids_g": 87.0,
  "kcal": 247.0,
  "prot": 2.4,
  "gluc": 21.0,
  "lip": 11.0
 },
 {
  "id": "burg-muffin-chocolat-noisette",
  "enseigne": "burgerking",
  "nom": "Muffin Chocolat Noisette",
  "categorie": "boisson",
  "poids_g": 85.0,
  "kcal": 391.0,
  "prot": 3.7,
  "gluc": 44.0,
  "lip": 22.0
 },
 {
  "id": "burg-sauce-smoky-bacon-flavor",
  "enseigne": "burgerking",
  "nom": "Sauce Smoky Bacon Flavor",
  "categorie": "sauce",
  "poids_g": 25.0,
  "kcal": 160.8,
  "prot": 0.5,
  "gluc": 1.4,
  "lip": 17.0
 },
 {
  "id": "burg-sauce-caesar",
  "enseigne": "burgerking",
  "nom": "Sauce Caesar",
  "categorie": "sauce",
  "poids_g": 40.0,
  "kcal": 167.0,
  "prot": 0.5,
  "gluc": 4.4,
  "lip": 17.0
 },
 {
  "id": "burg-nectar-de-pommes-c-est-qui-le-patron-20cl",
  "enseigne": "burgerking",
  "nom": "Nectar de pommes C'est qui le Patron ?! (20CL)",
  "categorie": "boisson",
  "poids_g": 200.0,
  "kcal": 90.0,
  "prot": 0.2,
  "gluc": 21.0,
  "lip": null
 },
 {
  "id": "burg-spicy-andalouse",
  "enseigne": "burgerking",
  "nom": "Spicy Andalouse",
  "categorie": "sauce",
  "poids_g": 25.0,
  "kcal": 157.0,
  "prot": 0.3,
  "gluc": 1.6,
  "lip": 17.0
 },
 {
  "id": "burg-coca-cola-zero-sucres-saveur-vanille-et-creme-33",
  "enseigne": "burgerking",
  "nom": "Coca-Cola® Zéro Sucres saveur Vanille et Crème 33cl",
  "categorie": "boisson",
  "poids_g": 400.0,
  "kcal": 76.0,
  "prot": 0.0,
  "gluc": 18.0,
  "lip": 0.0
 },
 {
  "id": "burg-fuze-tea-peche-hibiscus-40cl",
  "enseigne": "burgerking",
  "nom": "Fuze Tea Pêche Hibiscus (40cl)",
  "categorie": "boisson",
  "poids_g": 400.0,
  "kcal": 68.0,
  "prot": 0.0,
  "gluc": 16.0,
  "lip": 0.0
 },
 {
  "id": "burg-fuze-tea-peche-hibiscus-50cl",
  "enseigne": "burgerking",
  "nom": "Fuze Tea Pêche Hibiscus (50cl)",
  "categorie": "boisson",
  "poids_g": 500.0,
  "kcal": 85.0,
  "prot": 0.0,
  "gluc": 20.0,
  "lip": 0.0
 },
 {
  "id": "burg-fuze-tea-peche-hibiscus-25cl",
  "enseigne": "burgerking",
  "nom": "Fuze Tea Pêche Hibiscus (25cl)",
  "categorie": "boisson",
  "poids_g": 253.0,
  "kcal": 43.0,
  "prot": 0.0,
  "gluc": 9.8,
  "lip": 0.0
 },
 {
  "id": "burg-king-carotte",
  "enseigne": "burgerking",
  "nom": "King Carotte",
  "categorie": "accompagnement",
  "poids_g": 61.0,
  "kcal": 22.0,
  "prot": 0.0,
  "gluc": 3.8,
  "lip": 0.3
 },
 {
  "id": "burg-oasis-tropical-25cl",
  "enseigne": "burgerking",
  "nom": "Oasis Tropical (25cl)",
  "categorie": "boisson",
  "poids_g": 267.0,
  "kcal": 16.0,
  "prot": 0.0,
  "gluc": 2.9,
  "lip": 0.0
 },
 {
  "id": "burg-oasis-tropical-40cl",
  "enseigne": "burgerking",
  "nom": "Oasis Tropical (40cl)",
  "categorie": "boisson",
  "poids_g": 433.0,
  "kcal": 26.0,
  "prot": 0.0,
  "gluc": 4.6,
  "lip": 0.0
 },
 {
  "id": "burg-oasis-tropical-50cl",
  "enseigne": "burgerking",
  "nom": "Oasis Tropical (50cl)",
  "categorie": "boisson",
  "poids_g": 533.0,
  "kcal": 32.0,
  "prot": 0.0,
  "gluc": 5.8,
  "lip": 0.0
 },
 {
  "id": "burg-red-bull-mure-givree-vanille-25cl",
  "enseigne": "burgerking",
  "nom": "Red Bull Mûre Givrée & Vanille (25cl)",
  "categorie": "boisson",
  "poids_g": 250.0,
  "kcal": 115.0,
  "prot": 0.0,
  "gluc": 28.0,
  "lip": 0.0
 },
 {
  "id": "burg-red-bull-wings-cup-25cl",
  "enseigne": "burgerking",
  "nom": "Red Bull Wings Cup (25cl)",
  "categorie": "boisson",
  "poids_g": 250.0,
  "kcal": 115.0,
  "prot": 0.0,
  "gluc": 28.0,
  "lip": 0.0
 },
 {
  "id": "coje-fromage-blanc-framboise",
  "enseigne": "cojean",
  "nom": "Fromage blanc framboise",
  "categorie": "dessert",
  "poids_g": 220.0,
  "kcal": 151.8,
  "prot": 13.0,
  "gluc": 24.2,
  "lip": 0.0
 },
 {
  "id": "coje-whey-to-go",
  "enseigne": "cojean",
  "nom": "Whey to go",
  "categorie": "boisson",
  "poids_g": 325.0,
  "kcal": 315.2,
  "prot": 21.1,
  "gluc": 42.2,
  "lip": 5.8
 },
 {
  "id": "coje-ufs-brouilles-saumon-fines-herbes",
  "enseigne": "cojean",
  "nom": "Œufs brouillés saumon & fines herbes",
  "categorie": "petit-dejeuner",
  "poids_g": 195.0,
  "kcal": 286.6,
  "prot": 18.9,
  "gluc": 8.4,
  "lip": 19.5
 },
 {
  "id": "coje-yaourt-cojean-vanille",
  "enseigne": "cojean",
  "nom": "Yaourt cojean - vanille",
  "categorie": "dessert",
  "poids_g": 180.0,
  "kcal": 122.4,
  "prot": 7.6,
  "gluc": 19.8,
  "lip": 1.4
 },
 {
  "id": "coje-yaourt-cojean-myrtille",
  "enseigne": "cojean",
  "nom": "Yaourt cojean - myrtille",
  "categorie": "dessert",
  "poids_g": 180.0,
  "kcal": 127.8,
  "prot": 7.0,
  "gluc": 21.6,
  "lip": 1.4
 },
 {
  "id": "coje-lentille-verte-epinard-30cl",
  "enseigne": "cojean",
  "nom": "Lentille verte épinard 30cl",
  "categorie": "plat",
  "poids_g": 280.0,
  "kcal": 154.0,
  "prot": 7.8,
  "gluc": 14.8,
  "lip": 5.6
 },
 {
  "id": "coje-cacio-e-pepe-au-broccolini-bacon",
  "enseigne": "cojean",
  "nom": "Cacio e pepe au broccolini & bacon",
  "categorie": "plat",
  "poids_g": 360.0,
  "kcal": 486.0,
  "prot": 24.5,
  "gluc": 54.0,
  "lip": 17.6
 },
 {
  "id": "coje-caesar",
  "enseigne": "cojean",
  "nom": "Caesar",
  "categorie": "salade",
  "poids_g": 270.0,
  "kcal": 639.9,
  "prot": 29.7,
  "gluc": 7.3,
  "lip": 54.0
 },
 {
  "id": "coje-shot-d-omega-3",
  "enseigne": "cojean",
  "nom": "Shot d'oméga 3",
  "categorie": "boisson",
  "poids_g": 155.0,
  "kcal": 215.4,
  "prot": 9.9,
  "gluc": 6.7,
  "lip": 15.5
 },
 {
  "id": "coje-mini-dinde",
  "enseigne": "cojean",
  "nom": "Mini dinde",
  "categorie": "sandwich",
  "poids_g": 150.0,
  "kcal": 397.5,
  "prot": 18.0,
  "gluc": 31.5,
  "lip": 22.5
 },
 {
  "id": "coje-poulet-creme-champignon-polenta-noisette",
  "enseigne": "cojean",
  "nom": "Poulet, crème champignon, polenta & noisette",
  "categorie": "boisson",
  "poids_g": 500.0,
  "kcal": 620.0,
  "prot": 28.0,
  "gluc": 38.5,
  "lip": 38.0
 },
 {
  "id": "coje-carotte-rotie-creme-de-feta",
  "enseigne": "cojean",
  "nom": "Carotte rôtie & crème de feta",
  "categorie": "salade",
  "poids_g": 130.0,
  "kcal": 133.9,
  "prot": 6.0,
  "gluc": 6.5,
  "lip": 8.8
 },
 {
  "id": "coje-egg-bun-provolone-bacon",
  "enseigne": "cojean",
  "nom": "Egg bun provolone & bacon",
  "categorie": "petit-dejeuner",
  "poids_g": 185.0,
  "kcal": 471.8,
  "prot": 20.4,
  "gluc": 31.4,
  "lip": 29.6
 },
 {
  "id": "coje-mini-thon",
  "enseigne": "cojean",
  "nom": "Mini thon",
  "categorie": "poisson",
  "poids_g": 125.0,
  "kcal": 266.2,
  "prot": 11.4,
  "gluc": 28.8,
  "lip": 11.5
 },
 {
  "id": "coje-barlisotto-aux-champignons",
  "enseigne": "cojean",
  "nom": "Barlisotto aux champignons",
  "categorie": "plat",
  "poids_g": 430.0,
  "kcal": 481.6,
  "prot": 20.6,
  "gluc": 41.3,
  "lip": 19.4
 },
 {
  "id": "coje-saumon-creme-citron-brocolis-puree-de-pomme-de-t",
  "enseigne": "cojean",
  "nom": "Saumon crème citron, brocolis & purée de pomme de terre",
  "categorie": "poisson",
  "poids_g": 385.0,
  "kcal": 573.6,
  "prot": 23.9,
  "gluc": 28.1,
  "lip": 38.5
 },
 {
  "id": "coje-crevettes-spaghetti-a-l-encre-de-seiche-a-l-arra",
  "enseigne": "cojean",
  "nom": "Crevettes, spaghetti à l'encre de seiche à l'arrabiata",
  "categorie": "poisson",
  "poids_g": 355.0,
  "kcal": 575.1,
  "prot": 23.8,
  "gluc": 63.9,
  "lip": 24.1
 },
 {
  "id": "coje-egg-bun-provolone",
  "enseigne": "cojean",
  "nom": "Egg bun provolone",
  "categorie": "petit-dejeuner",
  "poids_g": 175.0,
  "kcal": 432.2,
  "prot": 17.5,
  "gluc": 31.5,
  "lip": 26.2
 },
 {
  "id": "coje-lentille-beluga-courge-rotie-chou-rouge-feta-gre",
  "enseigne": "cojean",
  "nom": "Lentille beluga, courge rôtie, chou rouge, feta, grenade",
  "categorie": "salade",
  "poids_g": 365.0,
  "kcal": 587.6,
  "prot": 23.0,
  "gluc": 34.7,
  "lip": 36.1
 },
 {
  "id": "coje-taboule-au-poulet-curry-doux-yaourt-grec-citronn",
  "enseigne": "cojean",
  "nom": "Taboulé au poulet curry doux & yaourt grec citronné",
  "categorie": "dessert",
  "poids_g": 475.0,
  "kcal": 684.0,
  "prot": 25.2,
  "gluc": 52.2,
  "lip": 39.0
 },
 {
  "id": "coje-soba-pasta-salad",
  "enseigne": "cojean",
  "nom": "Soba pasta salad",
  "categorie": "salade",
  "poids_g": 380.0,
  "kcal": 532.0,
  "prot": 19.0,
  "gluc": 49.4,
  "lip": 25.1
 },
 {
  "id": "coje-petit-pain-complet-multi-cereales",
  "enseigne": "cojean",
  "nom": "Petit pain complet multi-céréales",
  "categorie": "petit-dejeuner",
  "poids_g": 70.0,
  "kcal": 198.8,
  "prot": 7.0,
  "gluc": 36.4,
  "lip": 2.2
 },
 {
  "id": "coje-cajou-curry-de-madras",
  "enseigne": "cojean",
  "nom": "Cajou curry de Madras",
  "categorie": "plat",
  "poids_g": 40.0,
  "kcal": 246.0,
  "prot": 8.4,
  "gluc": 8.4,
  "lip": 19.6
 },
 {
  "id": "coje-bufala-pasta-verde",
  "enseigne": "cojean",
  "nom": "Bufala pasta verde",
  "categorie": "plat",
  "poids_g": 550.0,
  "kcal": 786.5,
  "prot": 25.1,
  "gluc": 69.4,
  "lip": 43.0
 },
 {
  "id": "coje-dessert-vegetal-chocolat-58-cacao-bio-cojean",
  "enseigne": "cojean",
  "nom": "Dessert végétal chocolat 58% cacao bio cojean",
  "categorie": "boisson",
  "poids_g": 120.0,
  "kcal": 175.2,
  "prot": 5.4,
  "gluc": 16.8,
  "lip": 8.8
 },
 {
  "id": "coje-red-superfood-salad",
  "enseigne": "cojean",
  "nom": "Red superfood salad",
  "categorie": "salade",
  "poids_g": 375.0,
  "kcal": 573.8,
  "prot": 17.6,
  "gluc": 67.5,
  "lip": 22.9
 },
 {
  "id": "coje-amandes-au-chocolat",
  "enseigne": "cojean",
  "nom": "Amandes au chocolat",
  "categorie": "dessert",
  "poids_g": 35.0,
  "kcal": 193.6,
  "prot": 5.6,
  "gluc": 5.6,
  "lip": 15.1
 },
 {
  "id": "coje-mini-banh-mi-au-poulet",
  "enseigne": "cojean",
  "nom": "Mini banh mi au poulet",
  "categorie": "poulet",
  "poids_g": 145.0,
  "kcal": 416.1,
  "prot": 11.7,
  "gluc": 33.4,
  "lip": 24.6
 },
 {
  "id": "coje-flute-bio-aux-fruits-secs-graines",
  "enseigne": "cojean",
  "nom": "Flûte bio aux fruits secs & graines",
  "categorie": "dessert",
  "poids_g": 70.0,
  "kcal": 206.5,
  "prot": 5.8,
  "gluc": 33.6,
  "lip": 4.8
 },
 {
  "id": "coje-cojean-cold-pressed-juice-bio-green-love-24cl",
  "enseigne": "cojean",
  "nom": "Cojean cold-pressed juice bio GREEN LOVE 24cl",
  "categorie": "boisson",
  "poids_g": 240.0,
  "kcal": 84.0,
  "prot": 2.2,
  "gluc": 15.8,
  "lip": 0.0
 },
 {
  "id": "coje-scone-cheddar-ciboulette",
  "enseigne": "cojean",
  "nom": "Scone cheddar ciboulette",
  "categorie": "dessert",
  "poids_g": 80.0,
  "kcal": 296.8,
  "prot": 6.8,
  "gluc": 29.6,
  "lip": 16.8
 },
 {
  "id": "coje-brioche-feuilletee-cannelle",
  "enseigne": "cojean",
  "nom": "Brioche feuilletée cannelle",
  "categorie": "petit-dejeuner",
  "poids_g": 110.0,
  "kcal": 422.4,
  "prot": 9.6,
  "gluc": 45.1,
  "lip": 22.0
 },
 {
  "id": "coje-perle-de-chia-matcha-mangue-passion",
  "enseigne": "cojean",
  "nom": "Perle de chia matcha mangue passion",
  "categorie": "dessert",
  "poids_g": 195.0,
  "kcal": 136.5,
  "prot": 3.1,
  "gluc": 13.8,
  "lip": 6.4
 },
 {
  "id": "coje-mousse-au-chocolat",
  "enseigne": "cojean",
  "nom": "Mousse au chocolat*",
  "categorie": "dessert",
  "poids_g": 100.0,
  "kcal": 313.0,
  "prot": 6.9,
  "gluc": 24.1,
  "lip": 20.4
 },
 {
  "id": "coje-badoit-bulles-de-fruits-citron-33cl",
  "enseigne": "cojean",
  "nom": "Badoit bulles de fruits - citron 33cl",
  "categorie": "boisson",
  "poids_g": 330.0,
  "kcal": 75.9,
  "prot": 1.6,
  "gluc": 13.5,
  "lip": 1.6
 },
 {
  "id": "coje-croissant",
  "enseigne": "cojean",
  "nom": "Croissant",
  "categorie": "petit-dejeuner",
  "poids_g": 80.0,
  "kcal": 296.8,
  "prot": 6.1,
  "gluc": 31.2,
  "lip": 16.0
 },
 {
  "id": "coje-cojean-cold-pressed-juice-bio-power-up-24cl",
  "enseigne": "cojean",
  "nom": "Cojean cold-pressed juice bio POWER UP 24cl",
  "categorie": "boisson",
  "poids_g": 240.0,
  "kcal": 117.6,
  "prot": 2.4,
  "gluc": 24.0,
  "lip": 0.0
 },
 {
  "id": "coje-pain-au-chocolat",
  "enseigne": "cojean",
  "nom": "Pain au chocolat",
  "categorie": "dessert",
  "poids_g": 80.0,
  "kcal": 304.0,
  "prot": 6.2,
  "gluc": 32.8,
  "lip": 16.0
 },
 {
  "id": "coje-cojean-cold-pressed-juice-bio-purple-magic-24cl",
  "enseigne": "cojean",
  "nom": "Cojean cold-pressed juice bio PURPLE MAGIC 24cl",
  "categorie": "boisson",
  "poids_g": 240.0,
  "kcal": 108.0,
  "prot": 2.2,
  "gluc": 22.1,
  "lip": 0.0
 },
 {
  "id": "coje-acai-bowl",
  "enseigne": "cojean",
  "nom": "Açaï bowl",
  "categorie": "dessert",
  "poids_g": 390.0,
  "kcal": 393.9,
  "prot": 7.8,
  "gluc": 58.5,
  "lip": 11.7
 },
 {
  "id": "coje-pastel-de-nata",
  "enseigne": "cojean",
  "nom": "Pastel de nata",
  "categorie": "dessert",
  "poids_g": 60.0,
  "kcal": 150.6,
  "prot": 2.8,
  "gluc": 19.8,
  "lip": 6.6
 },
 {
  "id": "coje-mini-champignons-grilles-et-sauce-thai-a-la-caca",
  "enseigne": "cojean",
  "nom": "Mini champignons grillés et sauce thaï à la cacahuète",
  "categorie": "sauce",
  "poids_g": 125.0,
  "kcal": 416.2,
  "prot": 7.5,
  "gluc": 31.2,
  "lip": 28.8
 },
 {
  "id": "coje-energy-ball-bio-datte-peanut-butter",
  "enseigne": "cojean",
  "nom": "ENERGY BALL BIO Datte peanut butter",
  "categorie": "dessert",
  "poids_g": 33.0,
  "kcal": 130.3,
  "prot": 2.3,
  "gluc": 17.5,
  "lip": 5.3
 },
 {
  "id": "coje-delice-choco-praline",
  "enseigne": "cojean",
  "nom": "Délice choco praliné*",
  "categorie": "dessert",
  "poids_g": 85.0,
  "kcal": 305.1,
  "prot": 5.0,
  "gluc": 28.1,
  "lip": 18.7
 },
 {
  "id": "coje-cojean-cold-pressed-juice-bio-vitamin-lift-24cl",
  "enseigne": "cojean",
  "nom": "Cojean cold-pressed juice bio VITAMIN LIFT 24cl",
  "categorie": "boisson",
  "poids_g": 240.0,
  "kcal": 108.0,
  "prot": 1.7,
  "gluc": 22.6,
  "lip": 0.0
 },
 {
  "id": "coje-chips-artisanales-cojean-100-francaises-zaatar",
  "enseigne": "cojean",
  "nom": "Chips artisanales cojean 100% françaises - zaatar",
  "categorie": "accompagnement",
  "poids_g": 35.0,
  "kcal": 171.2,
  "prot": 2.6,
  "gluc": 19.2,
  "lip": 8.8
 },
 {
  "id": "coje-chips-cojean-100-francaises-finement-salees",
  "enseigne": "cojean",
  "nom": "Chips Cojean 100 % françaises, finement salées",
  "categorie": "accompagnement",
  "poids_g": 35.0,
  "kcal": 171.5,
  "prot": 2.6,
  "gluc": 19.2,
  "lip": 8.8
 },
 {
  "id": "coje-paf-cold-pressed-shot-bio-elixir-6cl",
  "enseigne": "cojean",
  "nom": "PAF cold-pressed shot bio - ELIXIR 6cl",
  "categorie": "boisson",
  "poids_g": 60.0,
  "kcal": 34.2,
  "prot": 0.5,
  "gluc": 7.2,
  "lip": 0.0
 },
 {
  "id": "coje-delice-abricot-peche-romarin",
  "enseigne": "cojean",
  "nom": "Délice abricot pêche romarin*",
  "categorie": "dessert",
  "poids_g": 85.0,
  "kcal": 179.3,
  "prot": 2.5,
  "gluc": 22.9,
  "lip": 8.5
 },
 {
  "id": "coje-brownie-noix-noisette",
  "enseigne": "cojean",
  "nom": "Brownie noix noisette*",
  "categorie": "boisson",
  "poids_g": 75.0,
  "kcal": 340.5,
  "prot": 4.6,
  "gluc": 33.8,
  "lip": 20.2
 },
 {
  "id": "coje-cake-marbre",
  "enseigne": "cojean",
  "nom": "Cake marbré*",
  "categorie": "dessert",
  "poids_g": 90.0,
  "kcal": 369.9,
  "prot": 4.9,
  "gluc": 45.0,
  "lip": 18.9
 },
 {
  "id": "coje-cookie-noir-noisette",
  "enseigne": "cojean",
  "nom": "Cookie Noir noisette",
  "categorie": "boisson",
  "poids_g": 90.0,
  "kcal": 419.4,
  "prot": 5.5,
  "gluc": 42.6,
  "lip": 24.5
 },
 {
  "id": "coje-banana-bread",
  "enseigne": "cojean",
  "nom": "Banana bread*",
  "categorie": "dessert",
  "poids_g": 90.0,
  "kcal": 328.5,
  "prot": 4.3,
  "gluc": 41.4,
  "lip": 16.2
 },
 {
  "id": "coje-salade-de-fruits-de-saison",
  "enseigne": "cojean",
  "nom": "Salade de fruits de saison",
  "categorie": "dessert",
  "poids_g": 150.0,
  "kcal": 94.5,
  "prot": 1.2,
  "gluc": 18.1,
  "lip": 0.6
 },
 {
  "id": "coje-cake-citron-pavot",
  "enseigne": "cojean",
  "nom": "Cake citron-pavot*",
  "categorie": "dessert",
  "poids_g": 90.0,
  "kcal": 350.1,
  "prot": 4.4,
  "gluc": 40.5,
  "lip": 18.9
 },
 {
  "id": "coje-le-petit-canele",
  "enseigne": "cojean",
  "nom": "Le petit canelé*",
  "categorie": "dessert",
  "poids_g": 60.0,
  "kcal": 171.0,
  "prot": 2.1,
  "gluc": 36.6,
  "lip": 1.8
 },
 {
  "id": "coje-delice-praline-facon-paris-brest",
  "enseigne": "cojean",
  "nom": "Délice praliné façon Paris-Brest*",
  "categorie": "dessert",
  "poids_g": 80.0,
  "kcal": 282.4,
  "prot": 3.3,
  "gluc": 25.6,
  "lip": 18.4
 },
 {
  "id": "coje-mangue",
  "enseigne": "cojean",
  "nom": "Mangue",
  "categorie": "dessert",
  "poids_g": 155.0,
  "kcal": 100.8,
  "prot": 0.9,
  "gluc": 22.2,
  "lip": 0.3
 },
 {
  "id": "coje-riz-au-lait-de-coco-bio",
  "enseigne": "cojean",
  "nom": "Riz au lait de coco bio",
  "categorie": "dessert",
  "poids_g": 120.0,
  "kcal": 174.0,
  "prot": 1.4,
  "gluc": 16.8,
  "lip": 10.4
 },
 {
  "id": "coje-coca-cola-33cl",
  "enseigne": "cojean",
  "nom": "Coca cola 33cl",
  "categorie": "boisson",
  "poids_g": 330.0,
  "kcal": 138.6,
  "prot": 0.0,
  "gluc": 36.3,
  "lip": 0.0
 },
 {
  "id": "coje-cojean-cold-pressed-citronnade-30cl",
  "enseigne": "cojean",
  "nom": "Cojean cold-pressed citronnade 30cl",
  "categorie": "boisson",
  "poids_g": 300.0,
  "kcal": 84.0,
  "prot": 0.0,
  "gluc": 21.3,
  "lip": 0.0
 },
 {
  "id": "coje-cojean-cold-pressed-citronnade-bleue-30cl",
  "enseigne": "cojean",
  "nom": "Cojean cold-pressed citronnade bleue 30cl",
  "categorie": "boisson",
  "poids_g": 300.0,
  "kcal": 63.0,
  "prot": 0.0,
  "gluc": 15.6,
  "lip": 0.0
 },
 {
  "id": "coje-cojean-cold-pressed-citronnade-rose-30cl",
  "enseigne": "cojean",
  "nom": "Cojean cold-pressed citronnade rose 30cl",
  "categorie": "boisson",
  "poids_g": 300.0,
  "kcal": 54.0,
  "prot": 0.0,
  "gluc": 13.5,
  "lip": 0.0
 },
 {
  "id": "coje-cojean-cold-pressed-juice-bio-new-passion-24cl",
  "enseigne": "cojean",
  "nom": "Cojean cold-pressed juice bio NEW PASSION 24cl",
  "categorie": "boisson",
  "poids_g": 240.0,
  "kcal": 132.0,
  "prot": 0.0,
  "gluc": 28.8,
  "lip": 0.0
 },
 {
  "id": "coje-cojean-cold-pressed-juice-bio-sweet-tonic-24cl",
  "enseigne": "cojean",
  "nom": "Cojean cold-pressed juice bio SWEET TONIC 24cl",
  "categorie": "boisson",
  "poids_g": 240.0,
  "kcal": 96.0,
  "prot": 0.0,
  "gluc": 19.9,
  "lip": 0.0
 },
 {
  "id": "coje-kombucha-bio-cojean-sencha-citron-gingembre-30cl",
  "enseigne": "cojean",
  "nom": "Kombucha bio cojean Sencha citron gingembre 30cl",
  "categorie": "boisson",
  "poids_g": 300.0,
  "kcal": 45.0,
  "prot": 0.0,
  "gluc": 11.4,
  "lip": 0.0
 },
 {
  "id": "coje-paf-cold-pressed-shot-bio-attraction-6cl",
  "enseigne": "cojean",
  "nom": "PAF cold-pressed shot BIO - ATTRACTION 6cl",
  "categorie": "boisson",
  "poids_g": 60.0,
  "kcal": 30.6,
  "prot": 0.0,
  "gluc": 7.2,
  "lip": 0.0
 },
 {
  "id": "coje-paf-cold-pressed-shot-bio-elevation-6cl",
  "enseigne": "cojean",
  "nom": "PAF cold-pressed shot BIO - ÉLÉVATION 6cl",
  "categorie": "boisson",
  "poids_g": 60.0,
  "kcal": 25.2,
  "prot": 0.0,
  "gluc": 5.8,
  "lip": 0.0
 },
 {
  "id": "coje-shot-gingembre-vinaigre-de-cidre-bio-6cl",
  "enseigne": "cojean",
  "nom": "Shot gingembre & vinaigre de cidre bio 6cl",
  "categorie": "boisson",
  "poids_g": 60.0,
  "kcal": 22.8,
  "prot": 0.0,
  "gluc": 4.9,
  "lip": 0.3
 },
 {
  "id": "coje-vitamin-well-antioxidant-50cl",
  "enseigne": "cojean",
  "nom": "Vitamin well - antioxidant 50cl",
  "categorie": "boisson",
  "poids_g": 500.0,
  "kcal": 85.0,
  "prot": 0.0,
  "gluc": 21.0,
  "lip": 0.0
 },
 {
  "id": "coje-vitamin-well-boost",
  "enseigne": "cojean",
  "nom": "Vitamin well boost",
  "categorie": "boisson",
  "poids_g": 500.0,
  "kcal": 80.0,
  "prot": 0.0,
  "gluc": 19.5,
  "lip": 0.0
 },
 {
  "id": "coje-vitamin-well-reload-50cl",
  "enseigne": "cojean",
  "nom": "Vitamin well - reload 50cl",
  "categorie": "boisson",
  "poids_g": 500.0,
  "kcal": 85.0,
  "prot": 0.0,
  "gluc": 21.0,
  "lip": 0.0
 },
 {
  "id": "coje-divin-le-bonbon-acidule-sans-sucre",
  "enseigne": "cojean",
  "nom": "Divin - Le bonbon acidulé sans sucre",
  "categorie": "accompagnement",
  "poids_g": 50.0,
  "kcal": 157.0,
  "prot": 0.0,
  "gluc": 39.0,
  "lip": 0.1
 },
 {
  "id": "coje-divin-le-bonbon-sans-sucre",
  "enseigne": "cojean",
  "nom": "Divin - Le bonbon sans sucre",
  "categorie": "accompagnement",
  "poids_g": 50.0,
  "kcal": 157.0,
  "prot": 0.0,
  "gluc": 39.0,
  "lip": 0.0
 },
 {
  "id": "exki-salade-poulet-roti",
  "enseigne": "exki",
  "nom": "Salade poulet rôti",
  "categorie": "salade",
  "poids_g": 250.0,
  "kcal": 175.0,
  "prot": 21.0,
  "gluc": 6.5,
  "lip": 6.2
 },
 {
  "id": "exki-salade-poulet-et-lentilles",
  "enseigne": "exki",
  "nom": "Salade poulet et lentilles",
  "categorie": "salade",
  "poids_g": 250.0,
  "kcal": 222.0,
  "prot": 25.8,
  "gluc": 11.2,
  "lip": 6.2
 },
 {
  "id": "exki-brouillade-d-oeufs",
  "enseigne": "exki",
  "nom": "Brouillade d'oeufs",
  "categorie": "salade",
  "poids_g": 151.0,
  "kcal": 214.0,
  "prot": 17.4,
  "gluc": 6.0,
  "lip": 13.3
 },
 {
  "id": "exki-skyr-fruits-rouges",
  "enseigne": "exki",
  "nom": "Skyr Fruits Rouges",
  "categorie": "dessert",
  "poids_g": 150.0,
  "kcal": 127.0,
  "prot": 10.3,
  "gluc": 17.2,
  "lip": 1.8
 },
 {
  "id": "exki-poulet-curry",
  "enseigne": "exki",
  "nom": "Poulet curry",
  "categorie": "poulet",
  "poids_g": 320.0,
  "kcal": 329.0,
  "prot": 21.8,
  "gluc": 32.0,
  "lip": 10.2
 },
 {
  "id": "exki-yaourt-nature",
  "enseigne": "exki",
  "nom": "Yaourt nature",
  "categorie": "dessert",
  "poids_g": 150.0,
  "kcal": 88.5,
  "prot": 5.1,
  "gluc": 7.0,
  "lip": 4.5
 },
 {
  "id": "exki-soupe-poireau-et-pois-casse",
  "enseigne": "exki",
  "nom": "Soupe poireau et pois cassé",
  "categorie": "plat",
  "poids_g": 250.0,
  "kcal": 52.5,
  "prot": 3.0,
  "gluc": 7.0,
  "lip": 0.2
 },
 {
  "id": "exki-petite-salade-lentille",
  "enseigne": "exki",
  "nom": "Petite Salade Lentille",
  "categorie": "salade",
  "poids_g": 180.0,
  "kcal": 170.0,
  "prot": 9.2,
  "gluc": 14.0,
  "lip": 6.1
 },
 {
  "id": "exki-pastilla-poulet",
  "enseigne": "exki",
  "nom": "Pastilla poulet",
  "categorie": "poulet",
  "poids_g": 180.0,
  "kcal": 493.0,
  "prot": 25.4,
  "gluc": 27.0,
  "lip": 24.3
 },
 {
  "id": "exki-bagel-saumon",
  "enseigne": "exki",
  "nom": "Bagel saumon",
  "categorie": "petit-dejeuner",
  "poids_g": 250.0,
  "kcal": 580.0,
  "prot": 28.5,
  "gluc": 38.5,
  "lip": 33.8
 },
 {
  "id": "exki-lasagne-de-legumes",
  "enseigne": "exki",
  "nom": "Lasagne de légumes",
  "categorie": "plat",
  "poids_g": 330.0,
  "kcal": 265.0,
  "prot": 12.9,
  "gluc": 22.8,
  "lip": 12.5
 },
 {
  "id": "exki-sandwich-poulet",
  "enseigne": "exki",
  "nom": "Sandwich poulet",
  "categorie": "poulet",
  "poids_g": 190.0,
  "kcal": 393.0,
  "prot": 19.0,
  "gluc": 34.0,
  "lip": 15.0
 },
 {
  "id": "exki-quiche-lorraine",
  "enseigne": "exki",
  "nom": "Quiche Lorraine",
  "categorie": "plat",
  "poids_g": 175.0,
  "kcal": 341.0,
  "prot": 16.4,
  "gluc": 21.7,
  "lip": 21.0
 },
 {
  "id": "exki-quiche-saumon-brocoli",
  "enseigne": "exki",
  "nom": "Quiche saumon brocoli",
  "categorie": "poisson",
  "poids_g": 200.0,
  "kcal": 297.4,
  "prot": 14.0,
  "gluc": 19.8,
  "lip": 17.4
 },
 {
  "id": "exki-salade-de-chevre",
  "enseigne": "exki",
  "nom": "Salade de chèvre",
  "categorie": "salade",
  "poids_g": 207.0,
  "kcal": 292.0,
  "prot": 13.7,
  "gluc": 12.8,
  "lip": 19.7
 },
 {
  "id": "exki-sandwich-poulet-moutarde",
  "enseigne": "exki",
  "nom": "Sandwich poulet moutarde",
  "categorie": "sauce",
  "poids_g": 286.0,
  "kcal": 581.0,
  "prot": 27.2,
  "gluc": 68.9,
  "lip": 20.9
 },
 {
  "id": "exki-sandwich-brie",
  "enseigne": "exki",
  "nom": "Sandwich Brie",
  "categorie": "sandwich",
  "poids_g": 180.0,
  "kcal": 540.0,
  "prot": 23.6,
  "gluc": 64.8,
  "lip": 20.0
 },
 {
  "id": "exki-sandwich-jambon-mozzarella",
  "enseigne": "exki",
  "nom": "Sandwich Jambon Mozzarella",
  "categorie": "sandwich",
  "poids_g": 265.0,
  "kcal": 680.0,
  "prot": 28.6,
  "gluc": 64.1,
  "lip": 33.4
 },
 {
  "id": "exki-quiche-brie-epinard",
  "enseigne": "exki",
  "nom": "Quiche Brie Epinard",
  "categorie": "plat",
  "poids_g": 200.0,
  "kcal": 348.6,
  "prot": 14.4,
  "gluc": 23.2,
  "lip": 21.8
 },
 {
  "id": "exki-salade-linguini-jambon",
  "enseigne": "exki",
  "nom": "Salade linguini jambon",
  "categorie": "salade",
  "poids_g": 285.0,
  "kcal": 501.0,
  "prot": 20.5,
  "gluc": 46.5,
  "lip": 26.2
 },
 {
  "id": "exki-sandwich-americain",
  "enseigne": "exki",
  "nom": "Sandwich américain",
  "categorie": "sandwich",
  "poids_g": 246.0,
  "kcal": 559.0,
  "prot": 22.4,
  "gluc": 63.7,
  "lip": 22.4
 },
 {
  "id": "exki-croissant-jambon-fromage",
  "enseigne": "exki",
  "nom": "Croissant Jambon fromage",
  "categorie": "petit-dejeuner",
  "poids_g": 100.0,
  "kcal": 372.0,
  "prot": 14.9,
  "gluc": 30.4,
  "lip": 21.6
 },
 {
  "id": "exki-sandwich-jambon",
  "enseigne": "exki",
  "nom": "Sandwich jambon",
  "categorie": "sandwich",
  "poids_g": 170.0,
  "kcal": 442.0,
  "prot": 17.5,
  "gluc": 31.4,
  "lip": 22.1
 },
 {
  "id": "exki-chicken-bowl",
  "enseigne": "exki",
  "nom": "Chicken Bowl",
  "categorie": "bowl",
  "poids_g": 397.0,
  "kcal": 524.0,
  "prot": 20.6,
  "gluc": 59.1,
  "lip": 21.8
 },
 {
  "id": "exki-soupe-au-cerfeuil",
  "enseigne": "exki",
  "nom": "Soupe au cerfeuil",
  "categorie": "plat",
  "poids_g": 250.0,
  "kcal": 90.0,
  "prot": 3.5,
  "gluc": 9.5,
  "lip": 3.5
 },
 {
  "id": "exki-feuillete-thon",
  "enseigne": "exki",
  "nom": "Feuilleté thon",
  "categorie": "poisson",
  "poids_g": 140.0,
  "kcal": 215.7,
  "prot": 8.3,
  "gluc": 23.0,
  "lip": 9.9
 },
 {
  "id": "exki-sandwich-mozzarella-tomates-sechees",
  "enseigne": "exki",
  "nom": "Sandwich mozzarella-tomates séchées",
  "categorie": "sandwich",
  "poids_g": 265.0,
  "kcal": 613.0,
  "prot": 23.3,
  "gluc": 69.2,
  "lip": 28.1
 },
 {
  "id": "exki-yaourt-myrtille",
  "enseigne": "exki",
  "nom": "Yaourt Myrtille",
  "categorie": "dessert",
  "poids_g": 150.0,
  "kcal": 139.0,
  "prot": 5.1,
  "gluc": 19.5,
  "lip": 4.5
 },
 {
  "id": "exki-yaourt-fraise",
  "enseigne": "exki",
  "nom": "Yaourt Fraise",
  "categorie": "dessert",
  "poids_g": 150.0,
  "kcal": 139.5,
  "prot": 5.1,
  "gluc": 19.5,
  "lip": 4.5
 },
 {
  "id": "exki-yaourt-abricot",
  "enseigne": "exki",
  "nom": "Yaourt Abricot",
  "categorie": "dessert",
  "poids_g": 150.0,
  "kcal": 139.5,
  "prot": 5.1,
  "gluc": 19.5,
  "lip": 4.5
 },
 {
  "id": "exki-sandwich-poulet-roquette",
  "enseigne": "exki",
  "nom": "Sandwich poulet roquette",
  "categorie": "poulet",
  "poids_g": 130.0,
  "kcal": 364.0,
  "prot": 13.3,
  "gluc": 26.0,
  "lip": 22.8
 },
 {
  "id": "exki-petit-taboule-saumon",
  "enseigne": "exki",
  "nom": "Petit taboulé saumon",
  "categorie": "poisson",
  "poids_g": 180.0,
  "kcal": 262.0,
  "prot": 9.5,
  "gluc": 31.7,
  "lip": 10.6
 },
 {
  "id": "exki-tortellini-citron",
  "enseigne": "exki",
  "nom": "Tortellini citron",
  "categorie": "plat",
  "poids_g": 360.0,
  "kcal": 772.0,
  "prot": 27.4,
  "gluc": 75.2,
  "lip": 38.2
 },
 {
  "id": "exki-sandwich-mozzarella",
  "enseigne": "exki",
  "nom": "Sandwich mozzarella",
  "categorie": "sandwich",
  "poids_g": 196.0,
  "kcal": 452.0,
  "prot": 15.5,
  "gluc": 35.5,
  "lip": 22.3
 },
 {
  "id": "exki-empanadas-boeuf",
  "enseigne": "exki",
  "nom": "Empanadas boeuf",
  "categorie": "plat",
  "poids_g": 150.0,
  "kcal": 391.5,
  "prot": 13.3,
  "gluc": 40.2,
  "lip": 22.4
 },
 {
  "id": "exki-feuillete-jambon-oeuf",
  "enseigne": "exki",
  "nom": "Feuilleté jambon-oeuf",
  "categorie": "plat",
  "poids_g": 140.0,
  "kcal": 425.6,
  "prot": 14.0,
  "gluc": 41.3,
  "lip": 25.2
 },
 {
  "id": "exki-mousse-au-chocolat",
  "enseigne": "exki",
  "nom": "Mousse au chocolat",
  "categorie": "dessert",
  "poids_g": 120.0,
  "kcal": 372.0,
  "prot": 12.2,
  "gluc": 17.4,
  "lip": 27.1
 },
 {
  "id": "exki-soupe-butternut",
  "enseigne": "exki",
  "nom": "Soupe butternut",
  "categorie": "plat",
  "poids_g": 250.0,
  "kcal": 47.5,
  "prot": 1.5,
  "gluc": 8.5,
  "lip": 0.2
 },
 {
  "id": "exki-sandwich-oeuf-mimosa",
  "enseigne": "exki",
  "nom": "Sandwich Oeuf Mimosa",
  "categorie": "sandwich",
  "poids_g": 120.0,
  "kcal": 327.0,
  "prot": 9.4,
  "gluc": 26.3,
  "lip": 20.2
 },
 {
  "id": "exki-orange-pamplemousse",
  "enseigne": "exki",
  "nom": "Orange-pamplemousse",
  "categorie": "dessert",
  "poids_g": 150.0,
  "kcal": 58.0,
  "prot": 1.6,
  "gluc": 11.2,
  "lip": 0.0
 },
 {
  "id": "exki-skyr-poire-speculoos",
  "enseigne": "exki",
  "nom": "Skyr poire speculoos",
  "categorie": "dessert",
  "poids_g": 125.0,
  "kcal": 229.0,
  "prot": 6.2,
  "gluc": 26.8,
  "lip": 10.5
 },
 {
  "id": "exki-petite-salade-quinoa-et-butternut",
  "enseigne": "exki",
  "nom": "Petite salade quinoa et butternut",
  "categorie": "salade",
  "poids_g": 150.0,
  "kcal": 132.0,
  "prot": 3.5,
  "gluc": 17.4,
  "lip": 5.2
 },
 {
  "id": "exki-black-sesame-energy",
  "enseigne": "exki",
  "nom": "Black Sesame Energy",
  "categorie": "salade",
  "poids_g": 290.0,
  "kcal": 429.0,
  "prot": 10.4,
  "gluc": 42.3,
  "lip": 20.9
 },
 {
  "id": "exki-gold-energy",
  "enseigne": "exki",
  "nom": "Gold energy",
  "categorie": "salade",
  "poids_g": 293.0,
  "kcal": 536.0,
  "prot": 12.9,
  "gluc": 41.6,
  "lip": 32.8
 },
 {
  "id": "exki-rigatoni-bowl",
  "enseigne": "exki",
  "nom": "Rigatoni Bowl",
  "categorie": "bowl",
  "poids_g": 343.0,
  "kcal": 489.0,
  "prot": 10.6,
  "gluc": 47.7,
  "lip": 27.4
 },
 {
  "id": "exki-croissant",
  "enseigne": "exki",
  "nom": "Croissant",
  "categorie": "petit-dejeuner",
  "poids_g": 70.0,
  "kcal": 257.0,
  "prot": 5.5,
  "gluc": 26.6,
  "lip": 14.0
 },
 {
  "id": "exki-soupe-tomate-mascarpone",
  "enseigne": "exki",
  "nom": "Soupe tomate mascarpone",
  "categorie": "plat",
  "poids_g": 250.0,
  "kcal": 134.0,
  "prot": 2.8,
  "gluc": 7.8,
  "lip": 9.5
 },
 {
  "id": "exki-cheesecake-speculoos",
  "enseigne": "exki",
  "nom": "Cheesecake spéculoos",
  "categorie": "dessert",
  "poids_g": 138.0,
  "kcal": 321.0,
  "prot": 6.6,
  "gluc": 39.2,
  "lip": 15.3
 },
 {
  "id": "exki-pain-au-chocolat",
  "enseigne": "exki",
  "nom": "Pain au chocolat",
  "categorie": "dessert",
  "poids_g": 75.0,
  "kcal": 277.0,
  "prot": 5.5,
  "gluc": 30.0,
  "lip": 15.0
 },
 {
  "id": "exki-white-energy",
  "enseigne": "exki",
  "nom": "White Energy",
  "categorie": "salade",
  "poids_g": 293.0,
  "kcal": 585.0,
  "prot": 11.4,
  "gluc": 45.1,
  "lip": 37.8
 },
 {
  "id": "exki-croissant-vegan",
  "enseigne": "exki",
  "nom": "Croissant vegan",
  "categorie": "petit-dejeuner",
  "poids_g": 60.0,
  "kcal": 210.6,
  "prot": 4.0,
  "gluc": 28.2,
  "lip": 9.0
 },
 {
  "id": "exki-energy-juice",
  "enseigne": "exki",
  "nom": "ENERGY JUICE",
  "categorie": "boisson",
  "poids_g": 250.0,
  "kcal": 79.2,
  "prot": 1.5,
  "gluc": 16.8,
  "lip": 0.0
 },
 {
  "id": "exki-banana-bread",
  "enseigne": "exki",
  "nom": "Banana Bread",
  "categorie": "dessert",
  "poids_g": 89.0,
  "kcal": 309.0,
  "prot": 5.8,
  "gluc": 36.6,
  "lip": 14.3
 },
 {
  "id": "exki-cake-marbre",
  "enseigne": "exki",
  "nom": "Cake Marbré",
  "categorie": "dessert",
  "poids_g": 80.0,
  "kcal": 322.0,
  "prot": 5.7,
  "gluc": 35.2,
  "lip": 16.8
 },
 {
  "id": "exki-scone",
  "enseigne": "exki",
  "nom": "Scone",
  "categorie": "dessert",
  "poids_g": 80.0,
  "kcal": 442.4,
  "prot": 7.4,
  "gluc": 46.4,
  "lip": 24.0
 },
 {
  "id": "exki-tarte-prune",
  "enseigne": "exki",
  "nom": "Tarte prune",
  "categorie": "dessert",
  "poids_g": 143.0,
  "kcal": 227.2,
  "prot": 3.7,
  "gluc": 36.8,
  "lip": 6.7
 },
 {
  "id": "exki-tarte-tiramisu-speculoos",
  "enseigne": "exki",
  "nom": "Tarte tiramisu speculoos",
  "categorie": "dessert",
  "poids_g": 169.0,
  "kcal": 588.0,
  "prot": 9.3,
  "gluc": 49.7,
  "lip": 39.5
 },
 {
  "id": "exki-muffin-myrtille",
  "enseigne": "exki",
  "nom": "Muffin myrtille",
  "categorie": "dessert",
  "poids_g": 90.0,
  "kcal": 420.3,
  "prot": 6.0,
  "gluc": 44.1,
  "lip": 23.4
 },
 {
  "id": "exki-moelleux-au-chocolat",
  "enseigne": "exki",
  "nom": "Moelleux au chocolat",
  "categorie": "dessert",
  "poids_g": 138.0,
  "kcal": 605.0,
  "prot": 8.4,
  "gluc": 49.9,
  "lip": 39.6
 },
 {
  "id": "exki-brownie",
  "enseigne": "exki",
  "nom": "Brownie",
  "categorie": "dessert",
  "poids_g": 80.0,
  "kcal": 454.4,
  "prot": 6.1,
  "gluc": 37.6,
  "lip": 30.4
 },
 {
  "id": "exki-cookie",
  "enseigne": "exki",
  "nom": "Cookie",
  "categorie": "dessert",
  "poids_g": 60.0,
  "kcal": 285.5,
  "prot": 3.8,
  "gluc": 29.1,
  "lip": 16.7
 },
 {
  "id": "exki-banane-bresilienne",
  "enseigne": "exki",
  "nom": "Banane brésilienne",
  "categorie": "dessert",
  "poids_g": 150.0,
  "kcal": 425.0,
  "prot": 5.1,
  "gluc": 45.8,
  "lip": 24.4
 },
 {
  "id": "exki-soupe-tom-kha-epicee",
  "enseigne": "exki",
  "nom": "Soupe Tom Kha épicée",
  "categorie": "plat",
  "poids_g": 250.0,
  "kcal": 227.5,
  "prot": 2.5,
  "gluc": 5.2,
  "lip": 21.5
 },
 {
  "id": "exki-compote-pomme",
  "enseigne": "exki",
  "nom": "Compote Pomme",
  "categorie": "dessert",
  "poids_g": 150.0,
  "kcal": 74.0,
  "prot": 0.8,
  "gluc": 16.5,
  "lip": 0.5
 },
 {
  "id": "exki-coco-granola",
  "enseigne": "exki",
  "nom": "Coco Granola",
  "categorie": "petit-dejeuner",
  "poids_g": 150.0,
  "kcal": 225.0,
  "prot": 2.2,
  "gluc": 24.9,
  "lip": 12.8
 },
 {
  "id": "exki-vitamin-juice",
  "enseigne": "exki",
  "nom": "VITAMIN JUICE",
  "categorie": "boisson",
  "poids_g": 250.0,
  "kcal": 86.8,
  "prot": 0.8,
  "gluc": 19.2,
  "lip": 0.0
 },
 {
  "id": "exki-sunny-juice",
  "enseigne": "exki",
  "nom": "SUNNY JUICE",
  "categorie": "boisson",
  "poids_g": 250.0,
  "kcal": 137.5,
  "prot": 1.0,
  "gluc": 31.2,
  "lip": 0.8
 },
 {
  "id": "exki-lovely-juice",
  "enseigne": "exki",
  "nom": "LOVELY JUICE",
  "categorie": "boisson",
  "poids_g": 250.0,
  "kcal": 92.5,
  "prot": 0.5,
  "gluc": 21.8,
  "lip": 0.0
 },
 {
  "id": "five-steak-de-boeuf-1-galette",
  "enseigne": "fiveguys",
  "nom": "Steak de boeuf (1 galette)",
  "categorie": "accompagnement",
  "poids_g": null,
  "kcal": 195.0,
  "prot": 18.0,
  "gluc": 0.0,
  "lip": 14.0
 },
 {
  "id": "five-bacon-1-tranche",
  "enseigne": "fiveguys",
  "nom": "Bacon (1 tranche)",
  "categorie": "accompagnement",
  "poids_g": null,
  "kcal": 78.0,
  "prot": 6.0,
  "gluc": 2.0,
  "lip": 5.5
 },
 {
  "id": "five-bacon-burger",
  "enseigne": "fiveguys",
  "nom": "Bacon Burger",
  "categorie": "burger",
  "poids_g": null,
  "kcal": 734.0,
  "prot": 49.0,
  "gluc": 36.0,
  "lip": 43.0
 },
 {
  "id": "five-bacon-cheeseburger",
  "enseigne": "fiveguys",
  "nom": "Bacon Cheeseburger",
  "categorie": "burger",
  "poids_g": null,
  "kcal": 870.0,
  "prot": 56.0,
  "gluc": 37.0,
  "lip": 55.0
 },
 {
  "id": "five-hamburger",
  "enseigne": "fiveguys",
  "nom": "Hamburger",
  "categorie": "burger",
  "poids_g": null,
  "kcal": 666.0,
  "prot": 42.0,
  "gluc": 35.0,
  "lip": 39.0
 },
 {
  "id": "five-cheeseburger",
  "enseigne": "fiveguys",
  "nom": "Cheeseburger",
  "categorie": "burger",
  "poids_g": null,
  "kcal": 801.0,
  "prot": 50.0,
  "gluc": 39.0,
  "lip": 49.0
 },
 {
  "id": "five-hot-dog-la-saucisse",
  "enseigne": "fiveguys",
  "nom": "Hot Dog (la saucisse)",
  "categorie": "sandwich",
  "poids_g": null,
  "kcal": 192.0,
  "prot": 11.0,
  "gluc": 4.0,
  "lip": 15.0
 },
 {
  "id": "five-little-bacon-cheeseburger",
  "enseigne": "fiveguys",
  "nom": "Little Bacon Cheeseburger",
  "categorie": "burger",
  "poids_g": null,
  "kcal": 566.0,
  "prot": 32.0,
  "gluc": 36.0,
  "lip": 32.0
 },
 {
  "id": "five-little-bacon-burger",
  "enseigne": "fiveguys",
  "nom": "Little Bacon Burger",
  "categorie": "burger",
  "poids_g": null,
  "kcal": 510.0,
  "prot": 28.0,
  "gluc": 36.0,
  "lip": 27.0
 },
 {
  "id": "five-little-cheeseburger",
  "enseigne": "fiveguys",
  "nom": "Little Cheeseburger",
  "categorie": "burger",
  "poids_g": null,
  "kcal": 506.0,
  "prot": 27.0,
  "gluc": 39.0,
  "lip": 27.0
 },
 {
  "id": "five-little-hamburger",
  "enseigne": "fiveguys",
  "nom": "Little Hamburger",
  "categorie": "burger",
  "poids_g": null,
  "kcal": 457.0,
  "prot": 24.0,
  "gluc": 35.0,
  "lip": 24.0
 },
 {
  "id": "five-bacon-cheese-dog",
  "enseigne": "fiveguys",
  "nom": "Bacon Cheese Dog",
  "categorie": "sandwich",
  "poids_g": null,
  "kcal": 603.0,
  "prot": 28.0,
  "gluc": 36.0,
  "lip": 38.0
 },
 {
  "id": "five-arachides-en-vrac",
  "enseigne": "fiveguys",
  "nom": "Arachides en vrac",
  "categorie": "accompagnement",
  "poids_g": null,
  "kcal": 594.0,
  "prot": 25.0,
  "gluc": 25.0,
  "lip": 43.0
 },
 {
  "id": "five-bacon-dog",
  "enseigne": "fiveguys",
  "nom": "Bacon Dog",
  "categorie": "sandwich",
  "poids_g": null,
  "kcal": 559.0,
  "prot": 23.0,
  "gluc": 38.0,
  "lip": 35.0
 },
 {
  "id": "five-cheese-dog",
  "enseigne": "fiveguys",
  "nom": "Cheese Dog",
  "categorie": "sandwich",
  "poids_g": null,
  "kcal": 549.0,
  "prot": 22.0,
  "gluc": 39.0,
  "lip": 34.0
 },
 {
  "id": "five-all-beef-hot-dog",
  "enseigne": "fiveguys",
  "nom": "All Beef Hot Dog",
  "categorie": "sandwich",
  "poids_g": null,
  "kcal": 477.0,
  "prot": 18.0,
  "gluc": 35.0,
  "lip": 29.0
 },
 {
  "id": "five-blt",
  "enseigne": "fiveguys",
  "nom": "BLT",
  "categorie": "autre",
  "poids_g": null,
  "kcal": 652.0,
  "prot": 22.0,
  "gluc": 45.0,
  "lip": 41.0
 },
 {
  "id": "five-loaded-cajun-fries",
  "enseigne": "fiveguys",
  "nom": "Loaded Cajun Fries",
  "categorie": "accompagnement",
  "poids_g": null,
  "kcal": 771.0,
  "prot": 15.0,
  "gluc": 79.0,
  "lip": 42.0
 },
 {
  "id": "five-loaded-fries",
  "enseigne": "fiveguys",
  "nom": "Loaded Fries",
  "categorie": "accompagnement",
  "poids_g": null,
  "kcal": 751.0,
  "prot": 14.0,
  "gluc": 77.0,
  "lip": 41.0
 },
 {
  "id": "five-base-du-milkshake",
  "enseigne": "fiveguys",
  "nom": "Base du Milkshake",
  "categorie": "boisson",
  "poids_g": null,
  "kcal": 625.0,
  "prot": 7.8,
  "gluc": 75.0,
  "lip": 33.0
 },
 {
  "id": "five-base-du-milkshake-little",
  "enseigne": "fiveguys",
  "nom": "Base du Milkshake, Little",
  "categorie": "boisson",
  "poids_g": null,
  "kcal": 313.0,
  "prot": 3.9,
  "gluc": 37.0,
  "lip": 17.0
 },
 {
  "id": "five-frites-mini",
  "enseigne": "fiveguys",
  "nom": "Frites Mini",
  "categorie": "accompagnement",
  "poids_g": null,
  "kcal": 350.0,
  "prot": 4.0,
  "gluc": 37.0,
  "lip": 21.0
 },
 {
  "id": "five-frites-grande",
  "enseigne": "fiveguys",
  "nom": "Frites Grande",
  "categorie": "accompagnement",
  "poids_g": null,
  "kcal": 1509.0,
  "prot": 14.0,
  "gluc": 162.0,
  "lip": 89.0
 },
 {
  "id": "five-grilled-cheese",
  "enseigne": "fiveguys",
  "nom": "Grilled Cheese",
  "categorie": "sandwich",
  "poids_g": null,
  "kcal": 434.0,
  "prot": 2.0,
  "gluc": 42.0,
  "lip": 24.0
 },
 {
  "id": "five-pain-a-hamburger",
  "enseigne": "fiveguys",
  "nom": "Pain a hamburger",
  "categorie": "accompagnement",
  "poids_g": null,
  "kcal": 238.0,
  "prot": 1.0,
  "gluc": 38.0,
  "lip": 7.5
 },
 {
  "id": "kfc-5-tenders",
  "enseigne": "kfc",
  "nom": "5 Tenders®",
  "categorie": "poulet",
  "poids_g": 265.0,
  "kcal": 730.3,
  "prot": 50.6,
  "gluc": 35.0,
  "lip": 42.4
 },
 {
  "id": "kfc-2-tenders",
  "enseigne": "kfc",
  "nom": "2 Tenders®",
  "categorie": "poulet",
  "poids_g": 106.0,
  "kcal": 292.1,
  "prot": 20.2,
  "gluc": 14.0,
  "lip": 17.0
 },
 {
  "id": "kfc-colonel-original",
  "enseigne": "kfc",
  "nom": "Colonel Original®",
  "categorie": "poulet",
  "poids_g": 240.0,
  "kcal": 607.2,
  "prot": 29.5,
  "gluc": 56.4,
  "lip": 30.0
 },
 {
  "id": "kfc-colonel-original-bacon",
  "enseigne": "kfc",
  "nom": "Colonel Original® Bacon",
  "categorie": "poulet",
  "poids_g": 247.0,
  "kcal": 698.3,
  "prot": 33.6,
  "gluc": 77.1,
  "lip": 27.4
 },
 {
  "id": "kfc-3-hot-wings",
  "enseigne": "kfc",
  "nom": "3 Hot Wings®",
  "categorie": "poulet",
  "poids_g": 132.0,
  "kcal": 485.8,
  "prot": 22.7,
  "gluc": 17.4,
  "lip": 36.2
 },
 {
  "id": "kfc-8-hot-wings",
  "enseigne": "kfc",
  "nom": "8 Hot Wings®",
  "categorie": "poulet",
  "poids_g": 352.0,
  "kcal": 1295.4,
  "prot": 60.5,
  "gluc": 46.5,
  "lip": 96.4
 },
 {
  "id": "kfc-salade-caesar-parmigiano-tenders",
  "enseigne": "kfc",
  "nom": "Salade Caesar Parmigiano Tenders®",
  "categorie": "salade",
  "poids_g": 223.0,
  "kcal": 416.1,
  "prot": 18.7,
  "gluc": 32.5,
  "lip": 22.7
 },
 {
  "id": "kfc-boxmaster-original",
  "enseigne": "kfc",
  "nom": "Boxmaster® Original",
  "categorie": "burger",
  "poids_g": 293.0,
  "kcal": 685.6,
  "prot": 30.1,
  "gluc": 59.2,
  "lip": 35.7
 },
 {
  "id": "kfc-boxmaster-spicy",
  "enseigne": "kfc",
  "nom": "Boxmaster® Spicy",
  "categorie": "burger",
  "poids_g": 293.0,
  "kcal": 710.8,
  "prot": 30.8,
  "gluc": 69.7,
  "lip": 32.8
 },
 {
  "id": "mcdo-big-tasty-2-steaks-haches",
  "enseigne": "mcdonalds",
  "nom": "Big Tasty 2 steaks hachés",
  "categorie": "burger",
  "poids_g": 366.0,
  "kcal": 940.0,
  "prot": 59.0,
  "gluc": 44.0,
  "lip": 58.0,
  "page": 22
 },
 {
  "id": "mcdo-salade-caesar-poulet-sans-sauce",
  "enseigne": "mcdonalds",
  "nom": "Salade Caesar poulet (sans sauce)",
  "categorie": "sauce",
  "poids_g": 213.0,
  "kcal": 402.0,
  "prot": 25.0,
  "gluc": 27.0,
  "lip": 21.0,
  "page": 34
 },
 {
  "id": "mcdo-royal-bacon",
  "enseigne": "mcdonalds",
  "nom": "Royal Bacon",
  "categorie": "burger",
  "poids_g": 197.0,
  "kcal": 492.0,
  "prot": 30.0,
  "gluc": 38.0,
  "lip": 24.0,
  "page": 30
 },
 {
  "id": "mcdo-mcmuffin",
  "enseigne": "mcdonalds",
  "nom": "McMuffin",
  "categorie": "dessert",
  "poids_g": 131.0,
  "kcal": 263.0,
  "prot": 16.0,
  "gluc": 27.0,
  "lip": 10.0,
  "page": 45
 },
 {
  "id": "mcdo-mcextreme-2-steaks-haches",
  "enseigne": "mcdonalds",
  "nom": "McExtreme 2 steaks hachés",
  "categorie": "burger",
  "poids_g": 388.0,
  "kcal": 1186.0,
  "prot": 72.0,
  "gluc": 41.0,
  "lip": 81.0,
  "page": 28
 },
 {
  "id": "mcdo-royal-cheese",
  "enseigne": "mcdonalds",
  "nom": "Royal Cheese",
  "categorie": "burger",
  "poids_g": 208.0,
  "kcal": 525.0,
  "prot": 31.0,
  "gluc": 39.0,
  "lip": 27.0,
  "page": 30
 },
 {
  "id": "mcdo-chicken-mcnuggets-x4",
  "enseigne": "mcdonalds",
  "nom": "Chicken McNuggets x4",
  "categorie": "poulet",
  "poids_g": 71.0,
  "kcal": 174.0,
  "prot": 10.0,
  "gluc": 13.0,
  "lip": 9.0,
  "page": 14
 },
 {
  "id": "mcdo-le-280-original",
  "enseigne": "mcdonalds",
  "nom": "Le 280 Original",
  "categorie": "burger",
  "poids_g": 313.0,
  "kcal": 772.0,
  "prot": 44.0,
  "gluc": 55.0,
  "lip": 41.0,
  "page": 23
 },
 {
  "id": "mcdo-big-arch",
  "enseigne": "mcdonalds",
  "nom": "Big Arch",
  "categorie": "burger",
  "poids_g": 403.0,
  "kcal": 1076.0,
  "prot": 59.0,
  "gluc": 55.0,
  "lip": 68.0,
  "page": 29
 },
 {
  "id": "mcdo-big-tasty-1-steak-hache",
  "enseigne": "mcdonalds",
  "nom": "Big Tasty 1 steak haché",
  "categorie": "burger",
  "poids_g": 281.0,
  "kcal": 690.0,
  "prot": 37.0,
  "gluc": 44.0,
  "lip": 40.0,
  "page": 22
 },
 {
  "id": "mcdo-cheeseburger",
  "enseigne": "mcdonalds",
  "nom": "Cheeseburger",
  "categorie": "burger",
  "poids_g": 119.0,
  "kcal": 300.0,
  "prot": 16.0,
  "gluc": 30.0,
  "lip": 13.0,
  "page": 13
 },
 {
  "id": "mcdo-royal-deluxe",
  "enseigne": "mcdonalds",
  "nom": "Royal Deluxe",
  "categorie": "burger",
  "poids_g": 234.0,
  "kcal": 545.0,
  "prot": 29.0,
  "gluc": 36.0,
  "lip": 32.0,
  "page": 29
 },
 {
  "id": "mcdo-mcextreme-1-steak-hache",
  "enseigne": "mcdonalds",
  "nom": "McExtreme 1 steak haché",
  "categorie": "burger",
  "poids_g": 272.0,
  "kcal": 853.0,
  "prot": 45.0,
  "gluc": 41.0,
  "lip": 56.0,
  "page": 28
 },
 {
  "id": "mcdo-big-mac-bacon",
  "enseigne": "mcdonalds",
  "nom": "Big Mac Bacon",
  "categorie": "burger",
  "poids_g": 236.0,
  "kcal": 551.0,
  "prot": 29.0,
  "gluc": 42.0,
  "lip": 29.0,
  "page": 21
 },
 {
  "id": "mcdo-hamburger",
  "enseigne": "mcdonalds",
  "nom": "Hamburger",
  "categorie": "burger",
  "poids_g": 105.0,
  "kcal": 253.0,
  "prot": 13.0,
  "gluc": 29.0,
  "lip": 8.9,
  "page": 13
 },
 {
  "id": "mcdo-croque-mcdo",
  "enseigne": "mcdonalds",
  "nom": "Croque McDo",
  "categorie": "sandwich",
  "poids_g": 93.0,
  "kcal": 255.0,
  "prot": 13.0,
  "gluc": 28.0,
  "lip": 9.7,
  "page": 15
 },
 {
  "id": "mcdo-big-mac",
  "enseigne": "mcdonalds",
  "nom": "Big Mac",
  "categorie": "burger",
  "poids_g": 232.0,
  "kcal": 530.0,
  "prot": 27.0,
  "gluc": 42.0,
  "lip": 27.0,
  "page": 21
 },
 {
  "id": "mcdo-double-filet-o-fish",
  "enseigne": "mcdonalds",
  "nom": "Double Filet-O-Fish",
  "categorie": "poisson",
  "poids_g": 193.0,
  "kcal": 474.0,
  "prot": 24.0,
  "gluc": 44.0,
  "lip": 22.0,
  "page": 26
 },
 {
  "id": "mcdo-mcfish",
  "enseigne": "mcdonalds",
  "nom": "McFish",
  "categorie": "poisson",
  "poids_g": 121.0,
  "kcal": 283.0,
  "prot": 14.0,
  "gluc": 38.0,
  "lip": 7.9,
  "page": 15
 },
 {
  "id": "mcdo-veggie-mcplant-nuggets-x4",
  "enseigne": "mcdonalds",
  "nom": "Veggie McPlant Nuggets x4",
  "categorie": "poulet",
  "poids_g": 66.0,
  "kcal": 189.0,
  "prot": 8.8,
  "gluc": 14.0,
  "lip": 10.0,
  "page": 14
 },
 {
  "id": "mcdo-filet-o-fish",
  "enseigne": "mcdonalds",
  "nom": "Filet-O-Fish",
  "categorie": "poisson",
  "poids_g": 131.0,
  "kcal": 329.0,
  "prot": 15.0,
  "gluc": 36.0,
  "lip": 14.0,
  "page": 25
 },
 {
  "id": "mcdo-p-tites-tomates",
  "enseigne": "mcdonalds",
  "nom": "P’tites tomates",
  "categorie": "accompagnement",
  "poids_g": 60.0,
  "kcal": 18.0,
  "prot": 0.8,
  "gluc": 2.5,
  "lip": 0.3,
  "page": 16
 },
 {
  "id": "mcdo-filet-o-fish-deluxe",
  "enseigne": "mcdonalds",
  "nom": "Filet-O-Fish Deluxe",
  "categorie": "poisson",
  "poids_g": 170.0,
  "kcal": 361.0,
  "prot": 16.0,
  "gluc": 37.0,
  "lip": 16.0,
  "page": 26
 },
 {
  "id": "mcdo-mcchicken",
  "enseigne": "mcdonalds",
  "nom": "McChicken",
  "categorie": "poulet",
  "poids_g": 190.0,
  "kcal": 434.0,
  "prot": 19.0,
  "gluc": 45.0,
  "lip": 19.0,
  "page": 24
 },
 {
  "id": "mcdo-mcveggie",
  "enseigne": "mcdonalds",
  "nom": "McVeggie",
  "categorie": "poulet",
  "poids_g": 197.0,
  "kcal": 409.0,
  "prot": 17.0,
  "gluc": 46.0,
  "lip": 16.0,
  "page": 25
 },
 {
  "id": "mcdo-le-cbo",
  "enseigne": "mcdonalds",
  "nom": "Le CBO",
  "categorie": "burger",
  "poids_g": 243.0,
  "kcal": 659.0,
  "prot": 27.0,
  "gluc": 57.0,
  "lip": 35.0,
  "page": 23
 },
 {
  "id": "mcdo-p-tit-concombre",
  "enseigne": "mcdonalds",
  "nom": "P’tit concombre",
  "categorie": "accompagnement",
  "poids_g": 60.0,
  "kcal": 10.0,
  "prot": 0.4,
  "gluc": 1.9,
  "lip": 0.3,
  "page": 16
 },
 {
  "id": "mcdo-mcwrap-veggie",
  "enseigne": "mcdonalds",
  "nom": "McWrap Veggie",
  "categorie": "poulet",
  "poids_g": 242.0,
  "kcal": 552.0,
  "prot": 22.0,
  "gluc": 56.0,
  "lip": 26.0,
  "page": 27
 },
 {
  "id": "mcdo-salade-caesar-veggie-sans-sauce",
  "enseigne": "mcdonalds",
  "nom": "Salade Caesar veggie (sans sauce)",
  "categorie": "sauce",
  "poids_g": 252.0,
  "kcal": 390.0,
  "prot": 15.0,
  "gluc": 35.0,
  "lip": 20.0,
  "page": 34
 },
 {
  "id": "mcdo-frite-petite-portion",
  "enseigne": "mcdonalds",
  "nom": "Frite petite portion",
  "categorie": "accompagnement",
  "poids_g": 80.0,
  "kcal": 231.0,
  "prot": 2.7,
  "gluc": 29.0,
  "lip": 11.0,
  "page": 16
 },
 {
  "id": "mcdo-sauce-vinaigrette-huile-de-noisette",
  "enseigne": "mcdonalds",
  "nom": "Sauce vinaigrette huile de noisette",
  "categorie": "sauce",
  "poids_g": 24.0,
  "kcal": 170.0,
  "prot": 0.0,
  "gluc": 0.7,
  "lip": 18.0,
  "page": 41
 },
 {
  "id": "poka-poke-hyper-proteine-poulet-teriyaki",
  "enseigne": "pokawa",
  "nom": "Poké Hyper Protéiné Poulet Teriyaki",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 643.0,
  "prot": 48.0,
  "gluc": 55.0,
  "lip": 23.0
 },
 {
  "id": "poka-poke-hyper-proteine-aiguillettes-vegetales",
  "enseigne": "pokawa",
  "nom": "Poké Hyper Protéiné Aiguillettes Végétales",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 693.0,
  "prot": 51.0,
  "gluc": 50.0,
  "lip": 28.0
 },
 {
  "id": "poka-poke-hyper-proteine-poulet-thon",
  "enseigne": "pokawa",
  "nom": "Poké Hyper Protéiné Poulet THON",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 672.0,
  "prot": 47.0,
  "gluc": 52.0,
  "lip": 27.0
 },
 {
  "id": "poka-poke-hyper-proteine-crevettes",
  "enseigne": "pokawa",
  "nom": "Poké Hyper Protéiné Crevettes",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 632.0,
  "prot": 43.0,
  "gluc": 50.0,
  "lip": 26.0
 },
 {
  "id": "poka-poke-hyper-proteine-saumon",
  "enseigne": "pokawa",
  "nom": "POKÉ HYPER PROTÉINÉ SAUMON",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 718.0,
  "prot": 44.0,
  "gluc": 50.0,
  "lip": 35.0
 },
 {
  "id": "poka-poke-hyper-proteine-poulet-katsu",
  "enseigne": "pokawa",
  "nom": "Poké Hyper Protéiné Poulet Katsu",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 767.0,
  "prot": 45.0,
  "gluc": 70.0,
  "lip": 31.0
 },
 {
  "id": "poka-poke-poulet-teriyaki",
  "enseigne": "pokawa",
  "nom": "Poké Poulet Teriyaki",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 610.0,
  "prot": 34.0,
  "gluc": 91.0,
  "lip": 12.0
 },
 {
  "id": "poka-poke-aiguillettes-vegetales",
  "enseigne": "pokawa",
  "nom": "Poké Aiguillettes Végétales",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 669.0,
  "prot": 36.0,
  "gluc": 89.0,
  "lip": 17.0
 },
 {
  "id": "poka-spicy-chirashi-poulet-teriyaki",
  "enseigne": "pokawa",
  "nom": "Spicy Chirashi Poulet Teriyaki",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 649.0,
  "prot": 33.0,
  "gluc": 100.0,
  "lip": 11.0
 },
 {
  "id": "poka-le-poke-de-diego-thon",
  "enseigne": "pokawa",
  "nom": "LE POKé DE DIEGO THON",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 573.0,
  "prot": 28.0,
  "gluc": 75.0,
  "lip": 16.0
 },
 {
  "id": "poka-poke-hyper-proteine-falafels",
  "enseigne": "pokawa",
  "nom": "Poké Hyper Protéiné Falafels",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 721.0,
  "prot": 35.0,
  "gluc": 62.0,
  "lip": 32.0
 },
 {
  "id": "poka-le-poke-de-diego-poulet-teriyaki",
  "enseigne": "pokawa",
  "nom": "LE POKé DE DIEGO POULET TERIYAKI",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 645.0,
  "prot": 31.0,
  "gluc": 101.0,
  "lip": 12.0
 },
 {
  "id": "poka-le-poke-de-diego-aiguillettes-vegetales",
  "enseigne": "pokawa",
  "nom": "Le Poké de diego Aiguillettes Végétales",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 696.0,
  "prot": 33.0,
  "gluc": 97.0,
  "lip": 17.0
 },
 {
  "id": "poka-poke-thon",
  "enseigne": "pokawa",
  "nom": "Poké Thon",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 617.0,
  "prot": 29.0,
  "gluc": 90.0,
  "lip": 15.0
 },
 {
  "id": "poka-spicy-chirashi-aiguillettes-vegetales",
  "enseigne": "pokawa",
  "nom": "Spicy Chirashi Aiguillettes Végétales",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 676.0,
  "prot": 31.0,
  "gluc": 98.0,
  "lip": 15.0
 },
 {
  "id": "poka-green-chirashi",
  "enseigne": "pokawa",
  "nom": "Green Chirashi",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 709.0,
  "prot": 32.0,
  "gluc": 81.0,
  "lip": 28.0
 },
 {
  "id": "poka-spicy-chirashi-super-proteine",
  "enseigne": "pokawa",
  "nom": "Spicy Chirashi Super Protéiné",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 758.0,
  "prot": 34.0,
  "gluc": 99.0,
  "lip": 23.0
 },
 {
  "id": "poka-smart-poke-poulet-teriyaki",
  "enseigne": "pokawa",
  "nom": "Smart Poké Poulet Teriyaki",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 870.0,
  "prot": 39.0,
  "gluc": 162.0,
  "lip": 6.0
 },
 {
  "id": "poka-chirashi-avocat",
  "enseigne": "pokawa",
  "nom": "Chirashi Avocat",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 795.0,
  "prot": 35.0,
  "gluc": 83.0,
  "lip": 36.0
 },
 {
  "id": "poka-exotic-hot-satay-poulet-teriyaki",
  "enseigne": "pokawa",
  "nom": "Exotic Hot Satay Poulet teriyaki",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 735.0,
  "prot": 32.0,
  "gluc": 105.0,
  "lip": 19.0
 },
 {
  "id": "poka-exotic-satay-aiguillettes-vegetales",
  "enseigne": "pokawa",
  "nom": "Exotic Satay Aiguillettes Végétales",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 785.0,
  "prot": 34.0,
  "gluc": 102.0,
  "lip": 24.0
 },
 {
  "id": "poka-hot-poke-curry-massaman-poulet-teriyaki",
  "enseigne": "pokawa",
  "nom": "Hot Poké Curry Massaman Poulet Teriyaki",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 811.0,
  "prot": 35.0,
  "gluc": 98.0,
  "lip": 30.0
 },
 {
  "id": "poka-poke-super-proteine",
  "enseigne": "pokawa",
  "nom": "Poké Super Protéine",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 639.0,
  "prot": 27.0,
  "gluc": 89.0,
  "lip": 19.0
 },
 {
  "id": "poka-poke-crevettes",
  "enseigne": "pokawa",
  "nom": "Poké Crevettes",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 577.0,
  "prot": 24.0,
  "gluc": 88.0,
  "lip": 14.0
 },
 {
  "id": "poka-chirashi-hawaien",
  "enseigne": "pokawa",
  "nom": "Chirashi Hawaien",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 699.0,
  "prot": 29.0,
  "gluc": 85.0,
  "lip": 26.0
 },
 {
  "id": "poka-spicy-chirashi-thon",
  "enseigne": "pokawa",
  "nom": "Spicy Chirashi tHON",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 655.0,
  "prot": 27.0,
  "gluc": 100.0,
  "lip": 15.0
 },
 {
  "id": "poka-le-poke-de-diego-crevettes",
  "enseigne": "pokawa",
  "nom": "LE POKé DE DIEGO CREVETTES",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 635.0,
  "prot": 25.0,
  "gluc": 96.0,
  "lip": 15.0
 },
 {
  "id": "poka-hot-poke-curry-massaman-aiguillettes-vegetales",
  "enseigne": "pokawa",
  "nom": "Hot Poké Curry Massaman Aiguillettes Végétales",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 839.0,
  "prot": 33.0,
  "gluc": 96.0,
  "lip": 34.0
 },
 {
  "id": "poka-veggie-poke",
  "enseigne": "pokawa",
  "nom": "Veggie Poké",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 750.0,
  "prot": 29.0,
  "gluc": 98.0,
  "lip": 17.0
 },
 {
  "id": "poka-poke-saumon",
  "enseigne": "pokawa",
  "nom": "Poké Saumon",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 662.0,
  "prot": 25.0,
  "gluc": 88.0,
  "lip": 22.0
 },
 {
  "id": "poka-le-poke-de-diego-saumon",
  "enseigne": "pokawa",
  "nom": "LE POKé DE DIEGO Saumon",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 720.0,
  "prot": 27.0,
  "gluc": 96.0,
  "lip": 24.0
 },
 {
  "id": "poka-spicy-chirashi-crevettes",
  "enseigne": "pokawa",
  "nom": "Spicy Chirashi Crevettes",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 615.0,
  "prot": 23.0,
  "gluc": 98.0,
  "lip": 14.0
 },
 {
  "id": "poka-poke-poulet-katsu",
  "enseigne": "pokawa",
  "nom": "Poké Poulet Katsu",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 712.0,
  "prot": 26.0,
  "gluc": 108.0,
  "lip": 19.0
 },
 {
  "id": "poka-exotic-hot-satay-crevettes",
  "enseigne": "pokawa",
  "nom": "Exotic Hot Satay crevettes",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 725.0,
  "prot": 26.0,
  "gluc": 101.0,
  "lip": 22.0
 },
 {
  "id": "poka-le-poke-de-diego-poulet-katsu",
  "enseigne": "pokawa",
  "nom": "LE Poké de diego Poulet Katsu",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 770.0,
  "prot": 27.0,
  "gluc": 115.0,
  "lip": 21.0
 },
 {
  "id": "poka-spicy-chirashi-saumon",
  "enseigne": "pokawa",
  "nom": "Spicy Chirashi Saumon",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 701.0,
  "prot": 24.0,
  "gluc": 97.0,
  "lip": 22.0
 },
 {
  "id": "poka-exotic-satay-poulet-katsu",
  "enseigne": "pokawa",
  "nom": "Exotic Satay Poulet Katsu",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 859.0,
  "prot": 29.0,
  "gluc": 120.0,
  "lip": 27.0
 },
 {
  "id": "poka-hot-poke-curry-massaman-crevettes",
  "enseigne": "pokawa",
  "nom": "Hot Poké Curry Massaman Crevettes",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 777.0,
  "prot": 25.0,
  "gluc": 95.0,
  "lip": 32.0
 },
 {
  "id": "poka-hot-poke-curry-massaman-poulet-katsu",
  "enseigne": "pokawa",
  "nom": "Hot Poké Curry Massaman Poulet Katsu",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 913.0,
  "prot": 27.0,
  "gluc": 115.0,
  "lip": 38.0
 },
 {
  "id": "poka-spicy-chirashi-poulet-katsu",
  "enseigne": "pokawa",
  "nom": "Spicy Chirashi Poulet Katsu",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 665.0,
  "prot": 18.0,
  "gluc": 108.0,
  "lip": 16.0
 },
 {
  "id": "poka-smart-poke-gyozas-poulet",
  "enseigne": "pokawa",
  "nom": "Smart Poké Gyozas Poulet",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 900.0,
  "prot": 23.0,
  "gluc": 173.0,
  "lip": 12.0
 },
 {
  "id": "poka-exotic-satay-gyozas-poulet",
  "enseigne": "pokawa",
  "nom": "Exotic Satay Gyozas Poulet",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 787.0,
  "prot": 20.0,
  "gluc": 115.0,
  "lip": 25.0
 },
 {
  "id": "poka-poke-falafels",
  "enseigne": "pokawa",
  "nom": "Poké Falafels",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 639.0,
  "prot": 16.0,
  "gluc": 98.0,
  "lip": 18.0
 },
 {
  "id": "poka-le-poke-de-diego-falafels",
  "enseigne": "pokawa",
  "nom": "LE POKé DE DIEGO Falafels",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 723.0,
  "prot": 18.0,
  "gluc": 108.0,
  "lip": 21.0
 },
 {
  "id": "poka-smart-poke-gyozas-legumes",
  "enseigne": "pokawa",
  "nom": "Smart Poké Gyozas Légumes",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 861.0,
  "prot": 21.0,
  "gluc": 175.0,
  "lip": 7.0
 },
 {
  "id": "poka-exotic-satay-gyozas-legumes",
  "enseigne": "pokawa",
  "nom": "Exotic Satay Gyozas Légumes",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 761.0,
  "prot": 18.0,
  "gluc": 118.0,
  "lip": 22.0
 },
 {
  "id": "poka-smart-poke-falafels",
  "enseigne": "pokawa",
  "nom": "Smart Poké Falafels",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 900.0,
  "prot": 21.0,
  "gluc": 169.0,
  "lip": 13.0
 },
 {
  "id": "poka-smart-poke-tropical-veggie",
  "enseigne": "pokawa",
  "nom": "Smart Poké Tropical Veggie",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 429.0,
  "prot": 10.0,
  "gluc": 86.0,
  "lip": 4.0
 },
 {
  "id": "poka-exotic-satay-falafels",
  "enseigne": "pokawa",
  "nom": "Exotic Satay Falafels",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 787.0,
  "prot": 18.0,
  "gluc": 111.0,
  "lip": 27.0
 },
 {
  "id": "poka-hot-poke-curry-massaman-gyozas-legumes",
  "enseigne": "pokawa",
  "nom": "Hot Poké Curry Massaman Gyozas Légumes",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 814.0,
  "prot": 17.0,
  "gluc": 112.0,
  "lip": 32.0
 },
 {
  "id": "poka-hot-poke-curry-massaman-falafels",
  "enseigne": "pokawa",
  "nom": "Hot Poké Curry Massaman Falafels",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 866.0,
  "prot": 18.0,
  "gluc": 107.0,
  "lip": 39.0
 },
 {
  "id": "poka-hot-poke-curry-massaman-gyozas-poulet",
  "enseigne": "pokawa",
  "nom": "Hot Poké Curry Massaman Gyozas Poulet",
  "categorie": "bowl",
  "poids_g": null,
  "kcal": 840.0,
  "prot": 17.0,
  "gluc": 112.0,
  "lip": 32.0
 },
 {
  "id": "star-yaourt-proteine-stracciatella",
  "enseigne": "starbucks",
  "nom": "Yaourt proteine stracciatella",
  "categorie": "dessert",
  "poids_g": 170.0,
  "kcal": 138.0,
  "prot": 13.6,
  "gluc": 18.7,
  "lip": 1.7
 },
 {
  "id": "star-mini-sandwich-thon",
  "enseigne": "starbucks",
  "nom": "Mini sandwich thon",
  "categorie": "sandwich",
  "poids_g": 50.0,
  "kcal": 102.0,
  "prot": 7.8,
  "gluc": 12.1,
  "lip": 2.5
 },
 {
  "id": "star-yaourt-proteine-pistache",
  "enseigne": "starbucks",
  "nom": "Yaourt proteine pistache",
  "categorie": "dessert",
  "poids_g": 170.0,
  "kcal": 187.0,
  "prot": 13.6,
  "gluc": 23.8,
  "lip": 3.4
 },
 {
  "id": "star-mini-sandwich-iberique",
  "enseigne": "starbucks",
  "nom": "Mini sandwich iberique",
  "categorie": "sandwich",
  "poids_g": 45.0,
  "kcal": 170.0,
  "prot": 12.2,
  "gluc": 10.1,
  "lip": 9.0
 },
 {
  "id": "star-toastie-dinde",
  "enseigne": "starbucks",
  "nom": "Toastie dinde",
  "categorie": "sandwich",
  "poids_g": 200.0,
  "kcal": 456.0,
  "prot": 30.0,
  "gluc": 38.0,
  "lip": 19.6
 },
 {
  "id": "star-mini-sandwich-dinde",
  "enseigne": "starbucks",
  "nom": "Mini sandwich dinde",
  "categorie": "sandwich",
  "poids_g": 70.0,
  "kcal": 156.0,
  "prot": 10.2,
  "gluc": 13.9,
  "lip": 6.3
 },
 {
  "id": "star-toastie-jambon-fromage",
  "enseigne": "starbucks",
  "nom": "Toastie jambon fromage",
  "categorie": "sandwich",
  "poids_g": 185.0,
  "kcal": 401.0,
  "prot": 23.7,
  "gluc": 25.9,
  "lip": 16.6
 },
 {
  "id": "star-toastie-poulet-cajun",
  "enseigne": "starbucks",
  "nom": "Toastie poulet cajun",
  "categorie": "sandwich",
  "poids_g": 165.0,
  "kcal": 363.0,
  "prot": 19.8,
  "gluc": 39.6,
  "lip": 12.5
 },
 {
  "id": "star-focaccia-primi-dinde",
  "enseigne": "starbucks",
  "nom": "Focaccia Primi dinde",
  "categorie": "sandwich",
  "poids_g": 175.0,
  "kcal": 411.0,
  "prot": 19.8,
  "gluc": 31.5,
  "lip": 22.8
 },
 {
  "id": "star-muffin-oeuf-bacon",
  "enseigne": "starbucks",
  "nom": "Muffin oeuf bacon",
  "categorie": "sandwich",
  "poids_g": 130.0,
  "kcal": 351.0,
  "prot": 16.9,
  "gluc": 26.0,
  "lip": 19.5
 },
 {
  "id": "star-mini-sandwich-saumon",
  "enseigne": "starbucks",
  "nom": "Mini sandwich saumon",
  "categorie": "sandwich",
  "poids_g": 50.0,
  "kcal": 138.0,
  "prot": 6.6,
  "gluc": 13.0,
  "lip": 6.7
 },
 {
  "id": "star-panini-poulet-cheddar",
  "enseigne": "starbucks",
  "nom": "Panini poulet cheddar",
  "categorie": "sandwich",
  "poids_g": 195.0,
  "kcal": 464.0,
  "prot": 22.0,
  "gluc": 50.7,
  "lip": 17.6
 },
 {
  "id": "star-toastie-cinq-fromages",
  "enseigne": "starbucks",
  "nom": "Toastie cinq fromages",
  "categorie": "sandwich",
  "poids_g": 155.0,
  "kcal": 375.0,
  "prot": 17.7,
  "gluc": 24.8,
  "lip": 15.5
 },
 {
  "id": "star-yaourt-saveur-fraise",
  "enseigne": "starbucks",
  "nom": "Yaourt saveur fraise",
  "categorie": "boisson",
  "poids_g": 100.0,
  "kcal": 60.0,
  "prot": 2.8,
  "gluc": 10.0,
  "lip": 0.8
 },
 {
  "id": "star-muffin-oeuf-avocat",
  "enseigne": "starbucks",
  "nom": "Muffin oeuf avocat",
  "categorie": "sandwich",
  "poids_g": 125.0,
  "kcal": 292.0,
  "prot": 12.4,
  "gluc": 27.1,
  "lip": 15.0
 },
 {
  "id": "star-panini-tomate-mozzarella",
  "enseigne": "starbucks",
  "nom": "Panini tomate mozzarella",
  "categorie": "sandwich",
  "poids_g": 180.0,
  "kcal": 504.0,
  "prot": 20.2,
  "gluc": 57.6,
  "lip": 21.6
 },
 {
  "id": "star-croque-monsieur",
  "enseigne": "starbucks",
  "nom": "Croque monsieur",
  "categorie": "sandwich",
  "poids_g": 145.0,
  "kcal": 510.0,
  "prot": 20.3,
  "gluc": 24.6,
  "lip": 36.2
 },
 {
  "id": "star-croissant-brioche-jambon-fromage",
  "enseigne": "starbucks",
  "nom": "Croissant brioche jambon fromage",
  "categorie": "sandwich",
  "poids_g": 120.0,
  "kcal": 349.0,
  "prot": 13.6,
  "gluc": 50.3,
  "lip": 10.1
 },
 {
  "id": "star-oeufs-brouilles-fromage",
  "enseigne": "starbucks",
  "nom": "Oeufs brouilles fromage",
  "categorie": "sandwich",
  "poids_g": 170.0,
  "kcal": 532.0,
  "prot": 18.7,
  "gluc": 3.2,
  "lip": 49.3
 },
 {
  "id": "star-oeufs-brouilles-bacon",
  "enseigne": "starbucks",
  "nom": "Oeufs brouilles bacon",
  "categorie": "sandwich",
  "poids_g": 170.0,
  "kcal": 510.0,
  "prot": 17.0,
  "gluc": 3.2,
  "lip": 47.6
 },
 {
  "id": "star-bagel-beurre-de-cacahuete",
  "enseigne": "starbucks",
  "nom": "Bagel beurre de cacahuete",
  "categorie": "petit-dejeuner",
  "poids_g": 85.0,
  "kcal": 335.0,
  "prot": 11.0,
  "gluc": 42.5,
  "lip": 12.8
 },
 {
  "id": "star-bagel-nature",
  "enseigne": "starbucks",
  "nom": "Bagel nature",
  "categorie": "petit-dejeuner",
  "poids_g": 70.0,
  "kcal": 238.0,
  "prot": 7.7,
  "gluc": 39.2,
  "lip": 4.9
 },
 {
  "id": "star-focaccia-veggie",
  "enseigne": "starbucks",
  "nom": "Focaccia veggie",
  "categorie": "sandwich",
  "poids_g": 135.0,
  "kcal": 325.0,
  "prot": 10.4,
  "gluc": 37.8,
  "lip": 14.8
 },
 {
  "id": "star-poke-bowl",
  "enseigne": "starbucks",
  "nom": "Poke Bowl",
  "categorie": "bowl",
  "poids_g": 340.0,
  "kcal": 551.0,
  "prot": 16.7,
  "gluc": 74.8,
  "lip": 19.0
 },
 {
  "id": "star-buddha-bowl-vegetarien",
  "enseigne": "starbucks",
  "nom": "Buddha Bowl vegetarien",
  "categorie": "bowl",
  "poids_g": 340.0,
  "kcal": 670.0,
  "prot": 19.0,
  "gluc": 44.2,
  "lip": 44.2
 },
 {
  "id": "star-bagel-confiture-de-fraise",
  "enseigne": "starbucks",
  "nom": "Bagel confiture de fraise",
  "categorie": "petit-dejeuner",
  "poids_g": 85.0,
  "kcal": 275.0,
  "prot": 7.7,
  "gluc": 48.5,
  "lip": 5.1
 },
 {
  "id": "star-barre-pistache",
  "enseigne": "starbucks",
  "nom": "Barre pistache",
  "categorie": "dessert",
  "poids_g": 40.0,
  "kcal": 216.0,
  "prot": 5.5,
  "gluc": 17.4,
  "lip": 12.4
 },
 {
  "id": "star-pancakes",
  "enseigne": "starbucks",
  "nom": "Pancakes",
  "categorie": "petit-dejeuner",
  "poids_g": 120.0,
  "kcal": 358.0,
  "prot": 8.0,
  "gluc": 43.2,
  "lip": 16.8
 },
 {
  "id": "star-cinnamon-roll",
  "enseigne": "starbucks",
  "nom": "Cinnamon roll",
  "categorie": "dessert",
  "poids_g": 110.0,
  "kcal": 382.0,
  "prot": 8.1,
  "gluc": 58.3,
  "lip": 12.1
 },
 {
  "id": "star-pain-au-chocolat",
  "enseigne": "starbucks",
  "nom": "Pain au chocolat",
  "categorie": "petit-dejeuner",
  "poids_g": 90.0,
  "kcal": 364.0,
  "prot": 7.5,
  "gluc": 38.7,
  "lip": 19.8
 },
 {
  "id": "star-carre-pistache",
  "enseigne": "starbucks",
  "nom": "Carre pistache",
  "categorie": "dessert",
  "poids_g": 90.0,
  "kcal": 343.0,
  "prot": 6.9,
  "gluc": 36.9,
  "lip": 18.0
 },
 {
  "id": "star-croissant",
  "enseigne": "starbucks",
  "nom": "Croissant",
  "categorie": "petit-dejeuner",
  "poids_g": 70.0,
  "kcal": 279.0,
  "prot": 5.6,
  "gluc": 28.0,
  "lip": 15.4
 },
 {
  "id": "star-tiramisu",
  "enseigne": "starbucks",
  "nom": "Tiramisu",
  "categorie": "dessert",
  "poids_g": 90.0,
  "kcal": 228.0,
  "prot": 4.5,
  "gluc": 18.0,
  "lip": 15.3
 },
 {
  "id": "star-cake-banane",
  "enseigne": "starbucks",
  "nom": "Cake banane",
  "categorie": "dessert",
  "poids_g": 90.0,
  "kcal": 347.0,
  "prot": 6.4,
  "gluc": 36.0,
  "lip": 19.8
 },
 {
  "id": "star-donut-bearista",
  "enseigne": "starbucks",
  "nom": "Donut Bearista",
  "categorie": "dessert",
  "poids_g": 53.0,
  "kcal": 228.0,
  "prot": 4.2,
  "gluc": 19.1,
  "lip": 14.8
 },
 {
  "id": "star-pyramide-pistache",
  "enseigne": "starbucks",
  "nom": "Pyramide pistache",
  "categorie": "dessert",
  "poids_g": 85.0,
  "kcal": 353.0,
  "prot": 6.5,
  "gluc": 33.1,
  "lip": 21.2
 },
 {
  "id": "star-muffin-myrtille",
  "enseigne": "starbucks",
  "nom": "Muffin myrtille",
  "categorie": "dessert",
  "poids_g": 130.0,
  "kcal": 434.0,
  "prot": 7.8,
  "gluc": 58.5,
  "lip": 18.2
 },
 {
  "id": "star-cake-citron",
  "enseigne": "starbucks",
  "nom": "Cake citron",
  "categorie": "dessert",
  "poids_g": 115.0,
  "kcal": 394.0,
  "prot": 6.9,
  "gluc": 52.9,
  "lip": 17.2
 },
 {
  "id": "star-barre-noisette",
  "enseigne": "starbucks",
  "nom": "Barre noisette",
  "categorie": "dessert",
  "poids_g": 40.0,
  "kcal": 232.0,
  "prot": 4.0,
  "gluc": 15.2,
  "lip": 16.8
 },
 {
  "id": "star-jus-d-orange-33-cl",
  "enseigne": "starbucks",
  "nom": "Jus d orange 33 cl",
  "categorie": "boisson",
  "poids_g": 300.0,
  "kcal": 105.0,
  "prot": 1.8,
  "gluc": 24.0,
  "lip": 0.0
 },
 {
  "id": "star-muffin-double-chocolat",
  "enseigne": "starbucks",
  "nom": "Muffin double chocolat",
  "categorie": "dessert",
  "poids_g": 130.0,
  "kcal": 490.0,
  "prot": 7.9,
  "gluc": 63.7,
  "lip": 22.1
 },
 {
  "id": "star-muffin-pepites-de-chocolat",
  "enseigne": "starbucks",
  "nom": "Muffin pepites de chocolat",
  "categorie": "dessert",
  "poids_g": 130.0,
  "kcal": 490.0,
  "prot": 7.7,
  "gluc": 65.0,
  "lip": 22.1
 },
 {
  "id": "star-paille-cookie",
  "enseigne": "starbucks",
  "nom": "Paille cookie",
  "categorie": "dessert",
  "poids_g": 20.0,
  "kcal": 90.0,
  "prot": 1.4,
  "gluc": 15.2,
  "lip": 2.6
 },
 {
  "id": "star-pyramide-noisette",
  "enseigne": "starbucks",
  "nom": "Pyramide noisette",
  "categorie": "dessert",
  "poids_g": 85.0,
  "kcal": 337.0,
  "prot": 5.1,
  "gluc": 38.2,
  "lip": 17.9
 },
 {
  "id": "star-smoothie-fruits-rouges-33-cl",
  "enseigne": "starbucks",
  "nom": "Smoothie fruits rouges 33 cl",
  "categorie": "boisson",
  "poids_g": 300.0,
  "kcal": 159.0,
  "prot": 2.4,
  "gluc": 36.0,
  "lip": 1.5
 },
 {
  "id": "star-cheesecake-nature",
  "enseigne": "starbucks",
  "nom": "Cheesecake nature",
  "categorie": "dessert",
  "poids_g": 95.0,
  "kcal": 322.0,
  "prot": 4.8,
  "gluc": 31.4,
  "lip": 19.0
 },
 {
  "id": "star-cake-caramel-vanille",
  "enseigne": "starbucks",
  "nom": "Cake caramel vanille",
  "categorie": "dessert",
  "poids_g": 100.0,
  "kcal": 411.0,
  "prot": 6.1,
  "gluc": 44.0,
  "lip": 23.0
 },
 {
  "id": "star-cookie-tout-chocolat",
  "enseigne": "starbucks",
  "nom": "Cookie tout chocolat",
  "categorie": "dessert",
  "poids_g": 130.0,
  "kcal": 584.0,
  "prot": 8.6,
  "gluc": 74.1,
  "lip": 27.3
 },
 {
  "id": "star-brownie",
  "enseigne": "starbucks",
  "nom": "Brownie",
  "categorie": "dessert",
  "poids_g": 90.0,
  "kcal": 366.0,
  "prot": 5.2,
  "gluc": 43.9,
  "lip": 18.1
 },
 {
  "id": "star-cheesecake-banane-caramelisee",
  "enseigne": "starbucks",
  "nom": "Cheesecake banane caramelisee",
  "categorie": "dessert",
  "poids_g": 95.0,
  "kcal": 338.0,
  "prot": 4.8,
  "gluc": 35.1,
  "lip": 19.0
 },
 {
  "id": "star-cheesecake-framboise",
  "enseigne": "starbucks",
  "nom": "Cheesecake framboise",
  "categorie": "dessert",
  "poids_g": 95.0,
  "kcal": 346.0,
  "prot": 4.8,
  "gluc": 37.0,
  "lip": 19.0
 },
 {
  "id": "star-cookie-pepites-de-chocolat",
  "enseigne": "starbucks",
  "nom": "Cookie pepites de chocolat",
  "categorie": "dessert",
  "poids_g": 130.0,
  "kcal": 592.0,
  "prot": 8.2,
  "gluc": 78.0,
  "lip": 27.0
 },
 {
  "id": "star-donut-sucre-cristal",
  "enseigne": "starbucks",
  "nom": "Donut sucre Cristal",
  "categorie": "dessert",
  "poids_g": 65.0,
  "kcal": 292.0,
  "prot": 4.0,
  "gluc": 29.2,
  "lip": 16.9
 },
 {
  "id": "star-cookie-chocolat-blanc",
  "enseigne": "starbucks",
  "nom": "Cookie chocolat blanc",
  "categorie": "dessert",
  "poids_g": 130.0,
  "kcal": 604.0,
  "prot": 7.9,
  "gluc": 74.4,
  "lip": 30.3
 },
 {
  "id": "star-cake-carotte",
  "enseigne": "starbucks",
  "nom": "Cake carotte",
  "categorie": "dessert",
  "poids_g": 100.0,
  "kcal": 409.0,
  "prot": 5.3,
  "gluc": 50.0,
  "lip": 21.0
 },
 {
  "id": "star-muffin-red-velvet",
  "enseigne": "starbucks",
  "nom": "Muffin red velvet",
  "categorie": "dessert",
  "poids_g": 130.0,
  "kcal": 502.0,
  "prot": 6.1,
  "gluc": 58.5,
  "lip": 27.3
 },
 {
  "id": "star-fruit-crush",
  "enseigne": "starbucks",
  "nom": "Fruit crush",
  "categorie": "dessert",
  "poids_g": 130.0,
  "kcal": 476.0,
  "prot": 5.7,
  "gluc": 48.1,
  "lip": 27.3
 },
 {
  "id": "star-piece-chocolat-gold-coin",
  "enseigne": "starbucks",
  "nom": "Piece chocolat Gold Coin",
  "categorie": "dessert",
  "poids_g": 23.0,
  "kcal": 120.0,
  "prot": 1.4,
  "gluc": 13.8,
  "lip": 6.4
 },
 {
  "id": "star-muffin-chocolat-chaud",
  "enseigne": "starbucks",
  "nom": "Muffin chocolat chaud",
  "categorie": "dessert",
  "poids_g": 150.0,
  "kcal": 608.0,
  "prot": 7.0,
  "gluc": 68.3,
  "lip": 33.1
 },
 {
  "id": "star-donut-blanc",
  "enseigne": "starbucks",
  "nom": "Donut blanc",
  "categorie": "dessert",
  "poids_g": 75.0,
  "kcal": 340.0,
  "prot": 3.8,
  "gluc": 33.8,
  "lip": 21.0
 },
 {
  "id": "star-madeleine",
  "enseigne": "starbucks",
  "nom": "Madeleine",
  "categorie": "dessert",
  "poids_g": 50.0,
  "kcal": 225.0,
  "prot": 2.5,
  "gluc": 25.5,
  "lip": 13.0
 },
 {
  "id": "star-smoothie-tropical-33-cl",
  "enseigne": "starbucks",
  "nom": "Smoothie tropical 33 cl",
  "categorie": "boisson",
  "poids_g": 300.0,
  "kcal": 168.0,
  "prot": 1.8,
  "gluc": 39.0,
  "lip": 1.5
 },
 {
  "id": "star-muffin-matcha-cerise",
  "enseigne": "starbucks",
  "nom": "Muffin matcha cerise",
  "categorie": "dessert",
  "poids_g": 130.0,
  "kcal": 495.0,
  "prot": 5.3,
  "gluc": 65.0,
  "lip": 23.4
 },
 {
  "id": "star-cakepop-anniversaire",
  "enseigne": "starbucks",
  "nom": "Cakepop anniversaire",
  "categorie": "dessert",
  "poids_g": 34.0,
  "kcal": 170.0,
  "prot": 1.7,
  "gluc": 18.7,
  "lip": 9.9
 },
 {
  "id": "star-cakepop-cookies-et-creme",
  "enseigne": "starbucks",
  "nom": "Cakepop cookies et creme",
  "categorie": "dessert",
  "poids_g": 34.0,
  "kcal": 167.0,
  "prot": 1.5,
  "gluc": 18.7,
  "lip": 9.5
 },
 {
  "id": "star-cakepop-ours",
  "enseigne": "starbucks",
  "nom": "Cakepop ours",
  "categorie": "dessert",
  "poids_g": 35.0,
  "kcal": 173.0,
  "prot": 1.4,
  "gluc": 20.3,
  "lip": 9.1
 },
 {
  "id": "star-gaufres-caramel",
  "enseigne": "starbucks",
  "nom": "Gaufres caramel",
  "categorie": "dessert",
  "poids_g": 78.0,
  "kcal": 353.0,
  "prot": 2.3,
  "gluc": 48.4,
  "lip": 16.4
 },
 {
  "id": "star-confiture-de-fraise",
  "enseigne": "starbucks",
  "nom": "Confiture de fraise",
  "categorie": "sauce",
  "poids_g": 15.0,
  "kcal": 39.0,
  "prot": 0.1,
  "gluc": 9.6,
  "lip": 0.0
 },
 {
  "id": "star-confiture-d-abricot",
  "enseigne": "starbucks",
  "nom": "Confiture d abricot",
  "categorie": "sauce",
  "poids_g": 15.0,
  "kcal": 39.0,
  "prot": 0.1,
  "gluc": 9.6,
  "lip": 0.0
 },
 {
  "id": "star-jus-de-pomme-33-cl",
  "enseigne": "starbucks",
  "nom": "Jus de pomme 33 cl",
  "categorie": "boisson",
  "poids_g": 300.0,
  "kcal": 120.0,
  "prot": 0.3,
  "gluc": 30.0,
  "lip": 0.0
 },
 {
  "id": "star-miel",
  "enseigne": "starbucks",
  "nom": "Miel",
  "categorie": "sauce",
  "poids_g": 15.0,
  "kcal": 48.0,
  "prot": 0.1,
  "gluc": 12.0,
  "lip": 0.0
 },
 {
  "id": "star-bonbons-meteorites",
  "enseigne": "starbucks",
  "nom": "Bonbons Meteorites",
  "categorie": "dessert",
  "poids_g": 100.0,
  "kcal": 356.0,
  "prot": 0.0,
  "gluc": 89.0,
  "lip": 0.5
 },
 {
  "id": "star-bonbons-mermaid",
  "enseigne": "starbucks",
  "nom": "Bonbons Mermaid",
  "categorie": "dessert",
  "poids_g": 4.0,
  "kcal": 13.0,
  "prot": 0.0,
  "gluc": 3.3,
  "lip": 0.0
 },
 {
  "id": "star-the-glace-peche-blanche",
  "enseigne": "starbucks",
  "nom": "The glace peche blanche",
  "categorie": "boisson",
  "poids_g": 300.0,
  "kcal": 99.0,
  "prot": 0.0,
  "gluc": 24.0,
  "lip": 0.0
 },
 {
  "id": "star-citronnade-33-cl",
  "enseigne": "starbucks",
  "nom": "Citronnade 33 cl",
  "categorie": "boisson",
  "poids_g": 300.0,
  "kcal": 132.0,
  "prot": 0.0,
  "gluc": 33.0,
  "lip": 0.0
 },
 {
  "id": "star-smoothie-pomme-kiwi-33-cl",
  "enseigne": "starbucks",
  "nom": "Smoothie pomme kiwi 33 cl",
  "categorie": "boisson",
  "poids_g": 300.0,
  "kcal": 123.0,
  "prot": 0.0,
  "gluc": 30.0,
  "lip": 1.5
 },
 {
  "id": "star-jus-exotique-33-cl",
  "enseigne": "starbucks",
  "nom": "Jus exotique 33 cl",
  "categorie": "boisson",
  "poids_g": 300.0,
  "kcal": 117.0,
  "prot": 0.0,
  "gluc": 30.0,
  "lip": 0.0
 },
 {
  "id": "star-sirop-d-erable",
  "enseigne": "starbucks",
  "nom": "Sirop d erable",
  "categorie": "sauce",
  "poids_g": 20.0,
  "kcal": 53.0,
  "prot": 0.0,
  "gluc": 13.2,
  "lip": 0.1
 }
];
