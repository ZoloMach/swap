/* Swap - l'app.
   Quatre onglets, une idee chacun :
     Autour    : j'ai faim, je suis la, qu'est-ce qui me va maintenant
     Remplacer : j'allais prendre ca, donne-moi mieux
     Produits  : tout le catalogue, filtre comme je veux
     Moi       : mes objectifs, mes gouts, mes allergies, ma journee
   Aucun appel reseau n'est necessaire pour s'en servir : les donnees sont
   dans data.js, les polices et la carte sont dans le projet. */

import { PRODUITS, ENSEIGNES, SOURCES, ADRESSES } from './data.js';

const LS_PROFIL = 'swap.profil';
const LS_JOUR   = 'swap.jour';
const LS_GOUTS  = 'swap.gouts';

const PROT_PAR_KG = { perte: 1.6, maintien: 1.6, masse: 2.0 };
const ECART_KCAL  = { perte: -400, maintien: 0, masse: 400 };

/* ── les moments de la journee ────────────────────────────────────────── */

// Chaque moment a ses rayons, sa fourchette de calories et son plancher. Le
// plancher compte autant que le reste : sans lui, le meilleur rapport
// proteines par calorie est toujours un cafe a 9 kcal, qui n'a jamais nourri
// personne. Un repas doit peser quelque chose pour etre une reponse a
// « je mange quoi ».
const REPAS = ['sandwich', 'salade', 'bowl', 'burger', 'poulet', 'poisson', 'plat', 'pizza'];
// Le sale du matin et du gouter, chez un boulanger, c'est un pain garni.
const SUCRE = ['dessert', 'petit-dejeuner'];

// Quand on a faim, la premiere chose qu'on sait, c'est l'envie : un burger,
// un sandwich, quelque chose de sucre. Les calories viennent apres. Chaque
// envie dit quelles categories du catalogue elle couvre, donc aucune envie
// n'est affichee sans produits derriere.
const ENVIES = [
  { cle: 'burger',   nom: 'Burger',       emo: '🍔', cats: ['burger'] },
  { cle: 'sandwich', nom: 'Sandwich',     emo: '🥪', cats: ['sandwich'] },
  { cle: 'salade',   nom: 'Salade, bowl', emo: '🥗', cats: ['salade', 'bowl'] },
  { cle: 'pizza',    nom: 'Pizza',        emo: '🍕', cats: ['pizza'] },
  { cle: 'poulet',   nom: 'Poulet',       emo: '🍗', cats: ['poulet'] },
  { cle: 'plat',     nom: 'Un vrai plat', emo: '🍲', cats: ['plat', 'poisson'] },
  { cle: 'sucre',    nom: 'Sucré',        emo: '🍩', cats: ['dessert', 'boulangerie'] },
  { cle: 'matin',    nom: 'Petit-déj',    emo: '🥐', cats: ['petit-dejeuner', 'boulangerie'] },
  { cle: 'tout',     nom: 'Peu importe',  emo: '🍽️', cats: null },
];
const E = (cle) => ENVIES.find((x) => x.cle === cle) || null;

const MOMENTS = [
  { cle: 'petit-dejeuner', nom: 'Petit-déj', de: 5,  a: 11, plancher: 120,
    bandes: [250, 450], cats: ['petit-dejeuner', 'dessert', 'sandwich', 'boulangerie'] },
  { cle: 'dejeuner', nom: 'Déjeuner', de: 11, a: 15, plancher: 250,
    bandes: [400, 700], cats: REPAS },
  { cle: 'gouter', nom: 'Goûter', de: 15, a: 18, plancher: 80,
    bandes: [150, 300], cats: ['dessert', 'petit-dejeuner', 'accompagnement'] },
  { cle: 'diner', nom: 'Dîner', de: 18, a: 24, plancher: 250,
    bandes: [400, 700], cats: REPAS },
];
const M = (cle) => MOMENTS.find((m) => m.cle === cle) || MOMENTS[1];

function momentDuJour() {
  const h = new Date().getHours();
  const m = MOMENTS.find((x) => h >= x.de && h < x.a);
  return (m || MOMENTS[3]).cle;
}

/* ── etat ─────────────────────────────────────────────────────────────── */

let profil = charger(LS_PROFIL, null);
let jour   = charger(LS_JOUR, { date: aujourdhui(), kcal: 0, prot: 0, repas: [] });
let gouts  = charger(LS_GOUTS, { cats: [], ens: [], allerg: [] });

let vue      = 'autour';
let moment   = momentDuJour();
let momentFige = false;
let budget   = 'auto';          // auto | leger | normal | copieux | reste
let envie    = charger('swap.envie', null);   // la cle d'une ENVIE, ou rien
// Les trois nombres de la phrase d'accueil. Tant qu'ils valent null,
// Swap en propose un : la part du repas si « Moi » est rempli, la
// fourchette du moment sinon. Des que Michel ecrit un chiffre, c'est le
// sien qui mene, et l'app ne le change plus dans son dos.
let kcalMax  = charger('swap.kcalmax', null);
let protMin  = charger('swap.protmin', null);
let minutesMax = charger('swap.minutes', 15);
let montres  = 40;             // propositions affichees, « voir plus » augmente
let forme    = charger('swap.forme', 'plat');   // plat | menu
let montresProduits = 60;
let choisi   = null;            // le produit qu'on remplace
let filtre   = 'tout';
// L'onglet s'ouvre toujours sur la vitrine des enseignes : avoir touche
// « Dayz » une fois la semaine derniere ne doit pas condamner Michel a
// rouvrir l'app sur la carte de Dayz.
let ou       = 'toutes';
let qProduits = '';

let position = null;
let geoEtat  = 'repos';         // repos | cherche | ok | refuse | echec | absent
let precision = null;
let veille   = null;
let carte = null, coucheLieux = null, marqueurMoi = null, cercleMoi = null;
let trace = null;               // l'itineraire a pied dessine sur la carte
let carteCentree = false;

if (jour.date !== aujourdhui()) jour = { date: aujourdhui(), kcal: 0, prot: 0, repas: [] };
if (!Array.isArray(jour.repas)) jour.repas = [];

/* ── petits outils ────────────────────────────────────────────────────── */

const $ = (id) => document.getElementById(id);
function charger(cle, defaut) {
  try { const v = JSON.parse(localStorage.getItem(cle)); return v === null ? defaut : v; }
  catch { return defaut; }
}
function sauver(cle, val) { try { localStorage.setItem(cle, JSON.stringify(val)); } catch {} }
function aujourdhui() { return new Date().toISOString().slice(0, 10); }

const sansAccent = (s) => (s || '').normalize('NFD').replace(/[̀-ͯ]/g, '')
  .replace(/œ/g, 'oe').toLowerCase();
const fmt = (n) => (n === null || n === undefined ? '—'
  : Math.round(n).toLocaleString('fr-FR'));
const fmt1 = (n) => (n === null || n === undefined ? '—'
  : n.toLocaleString('fr-FR', { maximumFractionDigits: 1 }));
const echappe = (s) => String(s).replace(/[&<>"]/g, (c) =>
  ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// g de proteines pour 100 kcal. Une eau ou un cafe noir pese zero calorie :
// c'est un vrai chiffre publie, mais on ne divise pas par lui.
const densite = (p) => (p.kcal > 0 ? (p.prot / p.kcal) * 100 : 0);
const complet = (p) => p.prot !== null && p.prot !== undefined;

/* ── objectifs et journee ─────────────────────────────────────────────── */

function objectifs(p) {
  if (!p) return null;
  const base = p.sexe === 'f'
    ? 10 * p.poids + 6.25 * p.taille - 5 * p.age - 161
    : 10 * p.poids + 6.25 * p.taille - 5 * p.age + 5;
  const kcal = Math.round((base * p.activite + ECART_KCAL[p.objectif]) / 10) * 10;
  const prot = Math.round(p.poids * PROT_PAR_KG[p.objectif]);
  return { kcal, prot };
}

function reste() {
  const o = objectifs(profil);
  if (!o) return null;
  return { kcal: o.kcal - jour.kcal, prot: o.prot - jour.prot, objectif: o };
}

// Ce qu'on peut mettre dans CE repas. Avec un profil, c'est ce qui reste de la
// journee, partage selon le moment. Sans profil, c'est la bande du moment, qui
// ne vient d'aucun calcul personnel et qu'on presente comme telle.
const PART_DU_JOUR = { 'petit-dejeuner': 0.25, dejeuner: 0.38, gouter: 0.12, diner: 0.35 };

function budgetKcal() {
  const m = M(moment);
  const [bas, haut] = m.bandes;
  const r = reste();
  if (budget === 'leger')   return { max: bas, dit: `moins de ${fmt(bas)} kcal` };
  if (budget === 'normal')  return { max: haut, dit: `moins de ${fmt(haut)} kcal` };
  if (budget === 'copieux') return { max: Math.round(haut * 1.6), dit: `jusqu'à ${fmt(haut * 1.6)} kcal` };
  if (budget === 'reste') {
    if (!r) return { max: haut, dit: `moins de ${fmt(haut)} kcal` };
    return { max: Math.max(120, r.kcal), dit: `tout ce qu'il te reste, ${fmt(Math.max(0, r.kcal))} kcal` };
  }
  if (r) {
    const part = Math.round(r.kcal * PART_DU_JOUR[moment]);
    const max = Math.min(Math.max(part, bas), Math.round(haut * 1.6));
    return { max, dit: `environ ${fmt(max)} kcal, ta part du ${M(moment).nom.toLowerCase()}` };
  }
  return { max: haut, dit: `moins de ${fmt(haut)} kcal` };
}

// Le chiffre qui mene : celui qu'il a ecrit, sinon celui qu'on propose.
function cibleKcal() { return kcalMax || budgetKcal().max; }

function protConseillee() {
  const r = reste();
  if (r && r.objectif) {
    return Math.max(10, Math.round(r.objectif.prot * PART_DU_JOUR[moment] / 5) * 5);
  }
  return ['dejeuner', 'diner'].includes(moment) ? 25 : 10;
}
function cibleProt() { return protMin === null ? protConseillee() : protMin; }

// Le prix n'est la que quand l'enseigne le publie elle-meme. Aujourd'hui une
// seule le fait : PAUL, sur sa propre fiche produit. Les autres fixent leurs
// prix restaurant par restaurant - un Big Mac n'a pas le meme prix gare du
// Nord et dans le 19e - et un prix invente serait pire que pas de prix.
const aUnPrix = (p) => typeof p.prix === 'number';
const NB_AVEC_PRIX = PRODUITS.filter(aUnPrix).length;
const ENSEIGNES_AVEC_PRIX = [...new Set(PRODUITS.filter(aUnPrix).map((p) => p.enseigne))];
// Les prix : 107 produits sur 3 373 en portent un, trois enseignes sur vingt.
// Un filtre « jusqu'a 8 € » ecartait donc 97 % du catalogue sans le dire, et
// une app qui promet un budget sans pouvoir le tenir ment. Le prix reste
// affiche sur la fiche d'un produit quand la marque le publie : c'est une
// information. Il ne trie plus rien.
// viderait l'ecran sans rien expliquer : on l'oublie.

function euro(v) {
  return v.toFixed(2).replace('.', ',') + ' €';
}

// Le prix maxi ne cache plus rien. Sur 3 353 produits, 107 portent un prix
// publie : en faire un filtre, c'etait eteindre 97 % du catalogue sans le
// dire, et c'est exactement ce que Michel a vu quand il n'a plus eu que
// PAUL et Dayz. Maintenant il fait seulement redescendre ce dont le prix
// publie depasse le budget. Ce dont on ignore le prix n'est pas touche :
// « je ne sais pas » n'est pas « trop cher ».

/* ── les reperes : leger / moyen / copieux, et le rapport proteines ───── */

function lourdeur(p) {
  const [bas, haut] = M(moment).bandes;
  if (p.kcal < bas)  return { cle: 'leger',   mot: 'Léger' };
  if (p.kcal <= haut) return { cle: 'moyen',  mot: 'Moyen' };
  return { cle: 'copieux', mot: 'Copieux' };
}

// Le rapport que Michel veut voir en clair : 1 000 kcal pour 40 g de proteines,
// ce n'est pas la meme chose que 500 kcal pour 40 g, et il faut le dire en
// francais, pas seulement en chiffres.
function rapport(p) {
  if (!complet(p)) return null;
  const d = densite(p);
  if (d >= 10) return { cle: 'excellent', mot: 'excellent rapport', ton: 'bon' };
  if (d >= 7)  return { cle: 'bon',       mot: 'bon rapport',       ton: 'bon' };
  if (d >= 4.5) return { cle: 'correct',  mot: 'correct',           ton: 'neutre' };
  return { cle: 'faible', mot: 'peu de protéines pour ce que ça coûte', ton: 'alerte' };
}

// Les badges seuls : sur la carte et dans la fiche, les chiffres sont
// juste a cote, en gros. Les repeter dans la phrase, c'est du bruit.
function verdictCourt(p) {
  const l = lourdeur(p);
  const b = `<span class="badge badge-${l.cle}">${l.mot}</span>`;
  if (!complet(p)) return b + ' <span class="badge badge-alerte">protéines non publiées</span>';
  const r = rapport(p);
  const t = r.ton === 'bon' ? 'badge-bon' : r.ton === 'alerte' ? 'badge-alerte' : '';
  return b + ` <span class="badge ${t}">${r.mot}</span>`;
}

function phraseVerdict(p) {
  const l = lourdeur(p);
  if (!complet(p)) {
    return `<span class="badge badge-${l.cle}">${l.mot}</span> <b>${fmt(p.kcal)} kcal</b> · protéines non publiées`;
  }
  const r = rapport(p);
  const t = r.ton === 'bon' ? 'badge-bon' : r.ton === 'alerte' ? 'badge-alerte' : '';
  return `<span class="badge badge-${l.cle}">${l.mot}</span> `
    + `<b>${fmt(p.kcal)} kcal</b> pour <b>${fmt1(p.prot)} g</b> de protéines `
    + `<span class="badge ${t}">${r.mot}</span>`;
}

/* ── gouts, allergies ─────────────────────────────────────────────────── */

const CATEGORIES = [
  { cle: 'burger', nom: 'Burgers' }, { cle: 'sandwich', nom: 'Sandwichs' },
  { cle: 'salade', nom: 'Salades' }, { cle: 'bowl', nom: 'Bowls' },
  { cle: 'poulet', nom: 'Poulet' }, { cle: 'poisson', nom: 'Poisson' },
  { cle: 'pizza', nom: 'Pizzas' }, { cle: 'plat', nom: 'Plats' },
  { cle: 'petit-dejeuner', nom: 'Petit-déj' }, { cle: 'dessert', nom: 'Desserts' },
  { cle: 'boulangerie', nom: 'Boulangerie' },
  { cle: 'boisson', nom: 'Boissons' }, { cle: 'accompagnement', nom: 'À côté' },
];

const ALLERGENES = [
  { cle: 'gluten', nom: 'Gluten' }, { cle: 'lait', nom: 'Lait' },
  { cle: 'oeuf', nom: 'Œuf' }, { cle: 'soja', nom: 'Soja' },
  { cle: 'arachide', nom: 'Arachide' }, { cle: 'fruits-a-coque', nom: 'Fruits à coque' },
  { cle: 'poisson', nom: 'Poisson' }, { cle: 'crustaces', nom: 'Crustacés' },
  { cle: 'mollusques', nom: 'Mollusques' }, { cle: 'celeri', nom: 'Céleri' },
  { cle: 'moutarde', nom: 'Moutarde' }, { cle: 'sesame', nom: 'Sésame' },
  { cle: 'sulfites', nom: 'Sulfites' }, { cle: 'lupin', nom: 'Lupin' },
];
const NOM_ALLERG = Object.fromEntries(ALLERGENES.map((a) => [a.cle, a.nom]));

// Trois reponses possibles, et la troisieme compte autant que les deux autres.
//   'ok'      : l'enseigne publie ses allergenes, et celui-la n'y est pas
//   'dedans'  : il y est
//   'inconnu' : l'enseigne ne les publie pas, donc on ne sait pas, et on ne
//               fera jamais passer « on ne sait pas » pour « il n'y en a pas »
function etatAllergenes(p) {
  if (!gouts.allerg.length) return 'ok';
  if (!p.allergenes) return 'inconnu';
  const dedans = gouts.allerg.filter((a) => p.allergenes.includes(a));
  return dedans.length ? 'dedans' : 'ok';
}

const EXCLU_TOUJOURS = new Set(['sauce']);
const mangeable = (p) => !EXCLU_TOUJOURS.has(p.categorie) && p.kcal > 0;
// Une galette de steak ou un pain a hamburger tout seul sont de vrais chiffres,
// et ils restent dans le catalogue. Mais on ne les propose pas a manger : ce
// n'est pas ce qu'on commande au comptoir.
// Une boulangerie vend aussi ce qu'on rapporte chez soi : une baguette de
// 250 g, un gateau entier, un plateau de 20 pieces, une boite de capsules.
// Leurs chiffres sont vrais, ils restent au catalogue, mais ce n'est pas un
// repas qu'on prend debout au comptoir.
const commandable = (p) => !p.composant && !p.maison;

function aimé(p) {
  return !gouts.cats.includes(p.categorie) && !gouts.ens.includes(p.enseigne);
}

/* ── horaires ─────────────────────────────────────────────────────────── */

const JOURS = ['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa'];

// Une adresse dont les horaires ne sont pas publies n'est ni ouverte ni
// fermee : elle est inconnue, et l'app le dit plutot que de deviner.
function ouvertMaintenant(ad, quand = new Date()) {
  if (!ad || !ad.h) return null;
  const j = JOURS[quand.getDay()];
  const jHier = JOURS[(quand.getDay() + 6) % 7];
  const min = quand.getHours() * 60 + quand.getMinutes();
  const dans = (plages, decalage) => (plages || []).some(
    ([d, f]) => min + decalage >= d && min + decalage < f);
  // Une plage qui finit apres minuit appartient encore a la veille.
  return dans(ad.h[j], 0) || dans(ad.h[jHier], 1440);
}

function ferme_a(ad, quand = new Date()) {
  if (!ad || !ad.h) return null;
  const j = JOURS[quand.getDay()];
  const min = quand.getHours() * 60 + quand.getMinutes();
  const p = (ad.h[j] || []).find(([d, f]) => min >= d && min < f);
  if (!p) return null;
  const f = p[1] % 1440;
  return `${String(Math.floor(f / 60)).padStart(2, '0')}h${String(f % 60).padStart(2, '0')}`;
}

/* ── distances ────────────────────────────────────────────────────────── */

function distanceM(a, b) {
  const R = 6371000, r = Math.PI / 180;
  const dLat = (b.lat - a.lat) * r, dLng = (b.lng - a.lng) * r;
  const h = Math.sin(dLat / 2) ** 2
    + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}

const MARCHE_M_MIN = 75;   // 4,5 km/h, l'allure de quelqu'un qui marche en ville

function minutesAPied(m) { return Math.max(1, Math.round(m / MARCHE_M_MIN)); }

function distanceCourte(m) {
  return m < 1000 ? `${Math.round(m / 10) * 10} m` : `${(m / 1000).toFixed(1).replace('.', ',')} km`;
}

function lieuxProches(cle) {
  if (!position) return [];
  return (ADRESSES[cle] || [])
    .map((ad) => ({ ad, m: distanceM(position, ad) }))
    .sort((a, b) => a.m - b.m);
}

function plusProche(cle) { return lieuxProches(cle)[0] || null; }

/* ── le logo d'une enseigne ───────────────────────────────────────────── */

function logo(cle, taille) {
  const e = ENSEIGNES[cle] || {};
  const style = taille ? ` style="width:${taille}px;height:${taille}px"` : '';
  if (e.logo) {
    return `<span class="logo"${style}><img src="${e.logo}" alt="${echappe(e.nom || cle)}" loading="lazy"></span>`;
  }
  const lettre = (e.nom || cle).trim()[0].toUpperCase();
  return `<span class="logo"${style} style="background:${e.couleur || '#888'};border-color:transparent">`
    + `<span class="logo-lettre">${lettre}</span></span>`;
}

/* ── d'ou vient le chiffre d'un produit ─────────────────────
   Une enseigne publie un document : le chiffre vient d'elle, point. Open
   Food Facts, non. Le chiffre de depart est l'etiquette que le fabricant est
   oblige d'imprimer sur son paquet - c'est une declaration officielle - mais
   entre le paquet et l'app, il y a eu une saisie. Chaque produit dit laquelle
   des deux, en clair, plutot que de se faire passer pour l'autre.         */

const PROVENANCE = {
  fabricant: 'Le fabricant a déposé lui-même ce tableau dans Open Food Facts :'
    + ' c’est sa déclaration, la même que sur le paquet.',
  etiquette: 'Quelqu’un a recopié l’étiquette du paquet dans Open Food Facts.'
    + ' Le chiffre de départ est une déclaration obligatoire du fabricant, mais'
    + ' entre le paquet et toi il y a eu une saisie : jette un œil à l’emballage.',
};

// Un supermarche a un rayon a emporter : ca, on le sait. Qu'il ait ce
// sandwich-la aujourd'hui, non, et Swap ne va pas le laisser croire.
const EN_RAYON = (p) => p.enseigne === 'supermarche';

/* ── la carte produit, partout la meme ────────────────────────────────── */

function carteProduit(p, { lieu = null, metres = null, note = null } = {}) {
  const e = ENSEIGNES[p.enseigne] || {};
  const enseigne = p.enseigne === 'supermarche' && lieu && lieu.marque
    ? lieu.marque                       // « Franprix », pas « Supermarche »
    : (e.nom || p.enseigne);
  const bouts = [];
  // Un « 94 % » ne dit rien a celui qui le lit. Ce qu'il veut savoir en
  // premier, c'est chez qui c'est, ou, et combien de temps pour y aller.
  bouts.push(`<span class="prod-ens">${echappe(enseigne)}</span>`);
  if (metres !== null) {
    bouts.push('<span class="pt">·</span>');
    bouts.push(`<span class="prod-marche">${minutesAPied(metres)} min à pied</span>`);
    bouts.push(`<span class="prod-dist">(${distanceCourte(metres)})</span>`);
  }
  // Les badges descendent sous l'adresse : « chez qui, a quelle distance, ou »
  // doit se lire d'un trait, sans un « horaires non publies » au milieu.
  const marques = [];
  if (lieu) {
    const o = ouvertMaintenant(lieu);
    if (o === true) {
      const f = ferme_a(lieu);
      marques.push(`<span class="badge badge-ouvert">ouvert${f ? ` jusqu'à ${f}` : ''}</span>`);
    } else if (o === false) {
      marques.push('<span class="badge badge-ferme">fermé</span>');
    } else {
      marques.push('<span class="badge">horaires non publiés</span>');
    }
  }
  if (EN_RAYON(p)) marques.push('<span class="badge">si c’est en rayon</span>');
  const al = etatAllergenes(p);
  if (al === 'dedans') {
    const quels = gouts.allerg.filter((a) => (p.allergenes || []).includes(a))
      .map((a) => NOM_ALLERG[a]).join(', ');
    marques.push(`<span class="badge badge-alerte">contient ${echappe(quels.toLowerCase())}</span>`);
  } else if (al === 'inconnu') {
    marques.push('<span class="badge badge-alerte">allergènes non publiés</span>');
  }

  return `<button class="prod" data-id="${p.id}" type="button">
    ${logo(p.enseigne)}
    <span class="prod-corps">
      <span class="prod-nom">${echappe(p.nom)}</span>
      <span class="prod-meta">${bouts.join('')}</span>
      ${lieu && lieu.adresse
        ? `<span class="prod-adresse">${echappe(lieu.adresse)}</span>` : ''}
      <span class="prod-verdict">${verdictCourt(p)}${marques.join('')}</span>
    </span>
    <span class="ajout" data-ajout="${p.id}" role="button" tabindex="0" aria-label="J'ai mangé ça">+</span>
    <span class="prod-pied">
      <span class="prod-chiffres">
        <b class="n-kcal">${fmt(p.kcal)}</b> kcal
        ${complet(p)
          ? `<b class="n-prot">${fmt1(p.prot)} g</b> prot.`
          : '<span class="n-vide">prot. non publiées</span>'}
      </span>
      <span class="prod-fiche">Fiche →</span>
    </span>
  </button>`;
}

/* ── le bandeau « il te reste » ───────────────────────────────────────── */

function rendreReste() {
  const o = objectifs(profil);
  if (!o) {
    $('reste-kcal').textContent = fmt(jour.kcal);
    $('reste-prot').textContent = fmt1(jour.prot);
    document.querySelectorAll('.jauge-lab')[0].textContent = 'Aujourd’hui';
    document.querySelectorAll('.jauge-lab')[1].textContent = 'Protéines';
    $('bar-kcal').style.width = '0%';
    $('bar-prot').style.width = '0%';
    $('reste-pied').innerHTML = jour.repas.length
      ? `<b>${jour.repas.length}</b> ${jour.repas.length > 1 ? 'choses' : 'chose'} notée${jour.repas.length > 1 ? 's' : ''} aujourd’hui. Dis-moi ce que tu vises pour que je calcule ce qu'il te reste →`
      : 'Dis-moi ce que tu vises, et je te dirai ce qu’il te reste →';
    return;
  }
  const r = reste();
  $('reste-kcal').textContent = fmt(r.kcal);
  $('reste-prot').textContent = fmt1(Math.max(0, r.prot));
  document.querySelectorAll('.jauge-lab')[0].textContent = 'Il te reste';
  document.querySelectorAll('.jauge-lab')[1].textContent = 'Protéines';
  const pk = Math.min(100, (jour.kcal / o.kcal) * 100);
  const pp = Math.min(100, (jour.prot / o.prot) * 100);
  $('bar-kcal').style.width = `${pk}%`;
  $('bar-prot').style.width = `${pp}%`;
  $('bar-kcal').classList.toggle('depasse', jour.kcal > o.kcal);
  $('reste-pied').innerHTML = `Mangé : <b>${fmt(jour.kcal)}</b> kcal et <b>${fmt1(jour.prot)}</b> g `
    + `sur <b>${fmt(o.kcal)}</b> et <b>${fmt(o.prot)}</b>.`;
}

/* ── ajouter un produit a la journee ──────────────────────────────────── */

function jAiMange(p, depuis) {
  jour.kcal += p.kcal;
  jour.prot += complet(p) ? p.prot : 0;
  jour.repas.push({ id: p.id, nom: p.nom, enseigne: p.enseigne,
                    kcal: p.kcal, prot: complet(p) ? p.prot : null,
                    h: new Date().toTimeString().slice(0, 5) });
  sauver(LS_JOUR, jour);
  envol(`+${fmt(p.kcal)} kcal`, depuis);
  rendreReste();
  if (vue === 'moi') rendreJournal();
  if (vue === 'autour') rendreAutour();
}

function envol(texte, depuis) {
  const el = $('envol');
  const r = depuis && depuis.getBoundingClientRect
    ? depuis.getBoundingClientRect() : { left: window.innerWidth / 2, top: window.innerHeight / 2, width: 0 };
  el.textContent = texte;
  el.hidden = false;
  el.style.left = `${Math.min(window.innerWidth - 120, Math.max(12, r.left - 30))}px`;
  el.style.top = `${r.top - 6}px`;
  el.style.animation = 'none';
  void el.offsetWidth;
  el.style.animation = '';
  clearTimeout(envol.t);
  envol.t = setTimeout(() => { el.hidden = true; }, 950);
}

function retirer(i) {
  const r = jour.repas[i];
  if (!r) return;
  jour.kcal = Math.max(0, jour.kcal - r.kcal);
  jour.prot = Math.max(0, jour.prot - (r.prot || 0));
  jour.repas.splice(i, 1);
  sauver(LS_JOUR, jour);
  rendreReste(); rendreJournal();
}

/* ══════════════ ONGLET 1 : AUTOUR ══════════════ */

function rendreMoments() {
  $('moments').innerHTML = MOMENTS.map((m) =>
    `<button class="chip ${m.cle === moment ? 'actif' : ''}" data-moment="${m.cle}" type="button">${m.nom}</button>`
  ).join('');
}

function rendreEnvies() {
  const base = PRODUITS.filter(mangeable).filter(commandable).filter(aimé);
  $('envies').innerHTML = ENVIES.map((e) => {
    const n = e.cats ? base.filter((p) => e.cats.includes(p.categorie)).length
                     : base.length;
    return `<button class="envie ${e.cle === envie ? 'actif' : ''}"`
      + ` data-envie="${e.cle}" type="button">`
      + `<span class="envie-emo">${e.emo}</span>`
      + `<span class="envie-nom">${e.nom}</span>`
      + `<span class="envie-n">${fmt(n)}</span></button>`;
  }).join('');
}

// Ce qu'on propose ici, c'est un repas pour CE moment de la journee. Une sauce
// n'en est jamais un ; un dessert en est un au gouter, pas au dejeuner.
// Le plancher de calories evite de proposer un yaourt comme diner. Mais une
// barquette de 250 g qui porte 19 g de proteines est un vrai repas, meme a
// 183 kcal : c'est un repas leger, pas un gouter, et pour quelqu'un qui seche
// c'est exactement ce qu'il cherche. Le poids et les proteines le disent mieux
// que les calories seules, alors on la laisse passer sous le plancher.
const vraiRepas = (p) => (p.poids_g || 0) >= 150 && (p.prot || 0) >= 15;

function candidatsDuMoment() {
  const base = PRODUITS.filter(mangeable).filter(commandable).filter(aimé);
  const e = E(envie);
  // Une envie dite a voix haute passe avant l'heure qu'il est : si tu demandes
  // un burger a 10 h du matin, tu veux un burger, pas une viennoiserie.
  if (e && e.cats) return base.filter((p) => e.cats.includes(p.categorie));
  const m = M(moment);
  return base.filter((p) => m.cats.includes(p.categorie))
    .filter((p) => p.kcal >= m.plancher || vraiRepas(p));
}

// Une meme recette vendue en trois tailles ne doit pas manger trois lignes.
function famille(nom) {
  return sansAccent(nom)
    .replace(/\s*\([^)]*\)\s*$/, '')
    .replace(/\s*x\s*\d+\s*$/, '')
    .replace(/\s+\d+\s*(pieces?|morceaux?|parts?)\s*$/, '')
    .trim();
}

/* ── la correspondance : une note sur 100, jamais un couperet ─────── */

// Avant, un seul critere decidait - les proteines par calorie - et le meilleur
// McDo de la liste arrivait 107e : il n'etait pas exclu, il etait enterre.
// Maintenant chaque produit recoit une note qui dit a quel point il repond a
// CE QU'ON A DEMANDE, sur trois criteres : les calories ecrites, les proteines
// ecrites, la distance a pied. Rien ne disparait, tout se classe.
function noteCorrespondance(p, lieu, metres) {
  const kc = cibleKcal();
  const pr = cibleProt();

  // Les calories. Ce qui rentre vaut plein tarif ; ce qui est trop petit pour
  // etre un repas redescend ; ce qui depasse tombe vite.
  let nK;
  if (p.kcal <= kc) nK = 100 * Math.max(0.4, Math.min(1, p.kcal / (kc * 0.55)));
  else nK = Math.max(0, 100 - ((p.kcal - kc) / kc) * 200);

  // Les proteines. Non publiees, on ne punit pas : on ne sait pas.
  let nP;
  if (!complet(p)) nP = 45;
  else if (pr <= 0) nP = Math.min(100, densite(p) * 10);
  else nP = p.prot >= pr ? 100 : Math.max(0, 100 * Math.pow(p.prot / pr, 1.4));

  // La distance. Sans position, tout le monde est a egalite. Avec, elle
  // compte en continu : avant, tout ce qui tombait dans le rayon marquait
  // 100, et un McDo a 2 minutes se retrouvait derriere un Quick a 3.
  const situe = (metres !== null && metres !== undefined);
  let nD = 65;
  if (situe) {
    const mn = minutesAPied(metres);
    nD = mn <= minutesMax
      ? 100 - 40 * (mn / minutesMax)
      : Math.max(0, 60 - (mn - minutesMax) * 8);
  }

  // Et a demande egale, ce qui en donne le plus pour le prix calorique passe
  // devant : sans ca, tout ce qui rentre dans la demande afficherait la meme
  // note, et la liste ne departagerait plus rien.
  const nQ = complet(p) ? Math.min(100, densite(p) * 9) : 40;

  // Quand on sait ou tu es, « c'est a deux pas » pese autant que « ca rentre
  // dans tes calories » : c'est ce qui fait la difference entre une liste et
  // un conseil. Sans position, ce poids-la retourne aux chiffres.
  let n = situe
    ? 0.29 * nK + 0.24 * nP + 0.32 * nD + 0.15 * nQ
    : 0.36 * nK + 0.30 * nP + 0.18 * nD + 0.16 * nQ;
  if (lieu && ouvertMaintenant(lieu) === false) n -= 12;
  if (etatAllergenes(p) === 'inconnu') n -= 3;
  return Math.max(0, Math.min(100, Math.round(n)));
}

function propositions() {
  const lieux = {};
  if (position) {
    Object.keys(ADRESSES).forEach((cle) => { lieux[cle] = plusProche(cle); });
  }

  const tous = [];
  candidatsDuMoment().forEach((p) => {
    const pr = lieux[p.enseigne];
    if (position && !pr) return;          // enseigne sans adresse connue
    if (etatAllergenes(p) === 'dedans') return;   // il a dit qu'il ne peut pas
    const lieu = pr ? pr.ad : null;
    const m = pr ? pr.m : null;
    tous.push({ p, lieu, m, note: noteCorrespondance(p, lieu, m) });
  });
  tous.sort((a, b) => b.note - a.note || a.p.kcal - b.p.kcal);

  // Une meme recette vendue en trois tailles ne prend pas trois lignes.
  const vus = new Set();
  const propres = tous.filter((x) => {
    const f = `${x.p.enseigne}|${famille(x.p.nom)}`;
    if (vus.has(f)) return false;
    vus.add(f);
    return true;
  });

  // Douze fois le meme comptoir, ce n'est pas « autour de moi ». On ne coupe
  // plus personne a trois produits : chaque produit suivant d'une enseigne
  // deja servie redescend un peu, et jamais de plus de quinze points. Un tres
  // bon deuxieme choix chez la meme enseigne reste donc devant un mauvais
  // premier choix d'ailleurs.
  const compte = {};
  const classees = propres.map((x) => {
    const n = compte[x.p.enseigne] || 0;
    compte[x.p.enseigne] = n + 1;
    return Object.assign({}, x, { rang: x.note - Math.min(12, n * 4) });
  });
  classees.sort((a, b) => b.rang - a.rang || a.p.kcal - b.p.kcal);
  return classees;
}

/* ── composer un menu ────────────────────────────────── */

// Michel : « il faut aussi avoir un systeme intelligent, le mec va prendre un
// menu ». Personne ne commande un burger tout seul au comptoir : il y a ce
// qu'on mange, ce qu'on prend a cote, ce qu'on boit. Swap ne proposait que des
// articles isoles, donc il ne repondait pas a la vraie question.
// Ici on assemble, chez UNE enseigne, jusqu'a quatre articles - un plat, un
// accompagnement, une boisson, un dessert - et on note le total exactement
// comme on note un article seul. Aucun chiffre n'est invente : on additionne
// des chiffres publies, et chaque ligne du menu reste lisible separement.
// Pas de prix total : un menu au comptoir coute rarement la somme des articles
// a la carte, et un prix calcule serait un prix faux.

function roleDe(p) {
  if (p.categorie === 'boisson') return 'boire';
  if (p.categorie === 'accompagnement') return 'cote';
  if (p.categorie === 'dessert') return 'finir';
  return 'principal';
}

function menus() {
  // Si tu as demande un burger, le plat du menu est un burger. Sinon Swap
  // te composait « Country wings + Danonino » en reponse a « Burger ».
  const env = E(envie);
  const cats = (env && env.cats) ? env.cats : M(moment).cats;
  const lieux = {};
  if (position) Object.keys(ADRESSES).forEach((c) => { lieux[c] = plusProche(c); });

  const parEnseigne = {};
  PRODUITS.filter(mangeable).filter(commandable).filter(aimé).forEach((p) => {
    if (etatAllergenes(p) === 'dedans') return;
    if (position && !lieux[p.enseigne]) return;
    const e = (parEnseigne[p.enseigne] = parEnseigne[p.enseigne]
      || { principal: [], cote: [], boire: [], finir: [] });
    e[roleDe(p)].push(p);
  });

  // On ne teste pas tout : les quinze plats qui collent le mieux seuls, et
  // pour le reste ce qui pese le moins plus le plus proteine du rayon - c'est
  // la que se jouent les menus qui tiennent dans un budget.
  const garde = (liste, combien) => {
    const legers = [...liste].sort((a, b) => a.kcal - b.kcal).slice(0, combien);
    const proteines = liste.filter(complet)
      .sort((a, b) => densite(b) - densite(a)).slice(0, 2);
    return [...new Set([...legers, ...proteines])];
  };

  const sortis = [];
  Object.keys(parEnseigne).forEach((cle) => {
    const e = parEnseigne[cle];
    const pr = lieux[cle];
    const lieu = pr ? pr.ad : null;
    const metres = pr ? pr.m : null;

    const plats = (env && env.cats
        ? e.principal.filter((p) => env.cats.includes(p.categorie))
        : e.principal)
      .map((p) => ({ p, n: noteCorrespondance(p, lieu, metres) }))
      .sort((a, b) => b.n - a.n).slice(0, 15).map((x) => x.p);
    if (!plats.length) return;
    const cotes  = [null, ...garde(e.cote, 8)];
    const boires = [null, ...garde(e.boire, 6)];
    const finirs = [null, ...garde(e.finir, 6)];

    const vus = new Set();
    const duLieu = [];
    plats.forEach((plat) => {
      cotes.forEach((cote) => boires.forEach((boire) => finirs.forEach((finir) => {
        const articles = [plat, cote, boire, finir].filter(Boolean);
        if (articles.length < 2) return;
        // Un menu doit contenir quelque chose qui se mange a ce moment-la :
        // des frites et un soda ne sont pas un diner.
        if (!articles.some((a) => cats.includes(a.categorie))) return;

        const kcal = articles.reduce((t, a) => t + a.kcal, 0);
        const tout = articles.every(complet);
        const prot = tout ? articles.reduce((t, a) => t + a.prot, 0) : null;
        // Les allergenes du menu ne sont connus que si CHAQUE article les
        // publie : un seul silence et le total est un « on ne sait pas ».
        const tousAl = articles.every((a) => a.allergenes);
        const faux = {
          enseigne: cle, kcal, prot, categorie: plat.categorie,
          allergenes: tousAl ? [...new Set(articles.flatMap((a) => a.allergenes))] : null,
        };
        const note = noteCorrespondance(faux, lieu, metres);
        if (note < 45) return;

        const signature = articles.map((a) => famille(a.nom)).sort().join('|');
        if (vus.has(signature)) return;
        vus.add(signature);
        duLieu.push({ enseigne: cle, articles, kcal, prot, lieu, m: metres, note,
                      allergenes: faux.allergenes });
      })));
    });
    // Un menu a deux articles note presque toujours mieux qu'un menu a
    // quatre : chaque article en plus coute des calories. Si on gardait les
    // six meilleurs, on ne montrerait jamais le menu entier, qui est pourtant
    // ce qu'on prend vraiment au comptoir. On garde donc les deux meilleurs
    // de CHAQUE taille, et la liste repond aux deux questions a la fois.
    duLieu.sort((a, b) => b.note - a.note || a.kcal - b.kcal);
    [2, 3, 4].forEach((taille) => {
      // Deux menus qui ne different que par la taille du the, ce sont deux
      // lignes pour une seule idee : un plat ne revient pas deux fois.
      const platsVus = new Set();
      const propres = duLieu.filter((x) => {
        if (x.articles.length !== taille) return false;
        const f = famille(x.articles[0].nom);
        if (platsVus.has(f)) return false;
        platsVus.add(f);
        return true;
      });
      sortis.push(...propres.slice(0, 2));
    });
  });

  sortis.sort((a, b) => b.note - a.note || a.kcal - b.kcal);
  const compte = {};
  const classes = sortis.map((x) => {
    const n = compte[x.enseigne] || 0;
    compte[x.enseigne] = n + 1;
    return Object.assign({}, x, { rang: x.note - Math.min(12, n * 6) });
  });
  classes.sort((a, b) => b.rang - a.rang || a.kcal - b.kcal);
  return classes;
}

// « 3 articles » ne dit rien. « Plat + a cote + boisson », si : c'est la
// forme du menu, et c'est ce qu'on va poser sur le plateau.
const MOT_ROLE = { principal: 'Plat', cote: '\u00e0 c\u00f4t\u00e9', boire: 'boisson',
                   finir: 'dessert' };

function carteMenu(x) {
  const e = ENSEIGNES[x.enseigne] || {};
  const nom = x.lieu && x.lieu.marque ? x.lieu.marque : (e.nom || x.enseigne);
  const bouts = [`<span class="prod-ens">${echappe(nom)}</span>`];
  if (x.m !== null && x.m !== undefined) {
    bouts.push('<span class="pt">·</span>');
    bouts.push(`<span class="prod-marche">${minutesAPied(x.m)} min à pied</span>`);
    bouts.push(`<span class="prod-dist">(${distanceCourte(x.m)})</span>`);
  }
  const marques = [];
  if (x.lieu) {
    const o = ouvertMaintenant(x.lieu);
    if (o === true) {
      const f = ferme_a(x.lieu);
      marques.push(`<span class="badge badge-ouvert">ouvert${f ? ` jusqu'à ${f}` : ''}</span>`);
    } else if (o === false) marques.push('<span class="badge badge-ferme">fermé</span>');
  }
  if (gouts.allerg.length && !x.allergenes) {
    marques.push('<span class="badge badge-alerte">allergènes non publiés</span>');
  }

  const lignes = x.articles.map((a) => `<button class="menu-ligne" data-id="${a.id}" type="button">
      <span class="menu-ligne-nom">${echappe(a.nom)}</span>
      <span class="menu-ligne-n"><b>${fmt(a.kcal)}</b> kcal${
        complet(a) ? ` · <b class="n-prot">${fmt1(a.prot)} g</b>` : ''}</span>
    </button>`).join('');

  return `<div class="prod prod-menu">
    ${logo(x.enseigne)}
    <span class="prod-corps">
      <span class="prod-nom">${x.articles.map((a) => MOT_ROLE[roleDe(a)]).join(' + ')}
        chez ${echappe(nom)}</span>
      <span class="prod-meta">${bouts.join('')}</span>
      ${x.lieu && x.lieu.adresse
        ? `<span class="prod-adresse">${echappe(x.lieu.adresse)}</span>` : ''}
      ${marques.length ? `<span class="prod-verdict">${marques.join('')}</span>` : ''}
    </span>
    <span class="ajout" data-menu="${x.articles.map((a) => a.id).join(',')}"
          role="button" tabindex="0" aria-label="J'ai pris ce menu">+</span>
    <div class="menu-lignes">${lignes}</div>
    <span class="prod-pied">
      <span class="prod-chiffres">
        <b class="n-kcal">${fmt(x.kcal)}</b> kcal
        ${x.prot !== null
          ? `<b class="n-prot">${fmt1(x.prot)} g</b> prot.`
          : '<span class="n-vide">prot. non publiées pour tout</span>'}
      </span>
      <span class="prod-fiche">en tout</span>
    </span>
  </div>`;
}

function rendreMenus() {
  const liste = menus();
  if (!liste.length) {
    $('autour-sous').textContent = 'Aucune enseigne autour ne publie de quoi'
      + ' composer un menu entier à ces chiffres. Monte les calories, ou reviens'
      + ' à un plat seul.';
    $('autour').innerHTML = '';
    $('autour-plus').innerHTML = '';
    rendreCarte([]);
    return;
  }
  const vus = liste.slice(0, montres);
  $('autour-sous').innerHTML = `<b>${fmt(liste.length)}</b> façons de composer`
    + ` un menu entier qui tient dans ce que tu demandes. Chaque ligne est un`
    + ` article publié par l'enseigne ; le total est leur somme, rien de plus.`;
  $('autour').innerHTML = vus.map(carteMenu).join('');
  const restent = liste.length - vus.length;
  $('autour-plus').innerHTML = restent > 0
    ? `<button class="plus-btn" id="btn-plus" type="button">Voir plus`
      + ` <span>${fmt(restent)} restent</span></button>`
    : '';
  rendreCarte(vus.map((x) => ({ p: x.articles[0], lieu: x.lieu })));
}

// Prendre un menu, c'est une seule action : on inscrit les articles d'un coup
// et on ne redessine qu'une fois.
function jAiPrisLeMenu(ids, depuis) {
  let kcal = 0;
  ids.forEach((id) => {
    const p = parId(id);
    if (!p) return;
    kcal += p.kcal;
    jour.kcal += p.kcal;
    jour.prot += complet(p) ? p.prot : 0;
    jour.repas.push({ id: p.id, nom: p.nom, enseigne: p.enseigne,
                      kcal: p.kcal, prot: complet(p) ? p.prot : null,
                      h: new Date().toTimeString().slice(0, 5) });
  });
  sauver(LS_JOUR, jour);
  envol(`+${fmt(kcal)} kcal`, depuis);
  rendreReste();
  if (vue === 'autour') rendreAutour();
}

function rendreBascule() {
  const b = $('bascule');
  if (!b) return;
  b.innerHTML = [['plat', 'Un plat'], ['menu', 'Un menu entier']].map(([c, n]) =>
    `<button class="bascule-b ${forme === c ? 'actif' : ''}" data-forme="${c}"`
    + ` type="button">${n}</button>`).join('');
}

function rendreDemande() {
  const k = $('in-kcal'), p = $('in-prot'), m = $('in-min');
  if (document.activeElement !== k) k.value = cibleKcal();
  if (document.activeElement !== p) p.value = cibleProt();
  if (document.activeElement !== m) m.value = minutesMax;

  const r = reste();
  let aide;
  if (kcalMax === null && r) {
    aide = `Pré-rempli avec ta part du ${M(moment).nom.toLowerCase()} :`
      + ` il te reste <b>${fmt(Math.max(0, r.kcal))} kcal</b> aujourd'hui.`
      + ` Écris tes chiffres, ils prennent le dessus.`;
  } else if (kcalMax === null) {
    aide = `Chiffres proposés pour un ${M(moment).nom.toLowerCase()}.`
      + ` Écris les tiens, ou remplis tes objectifs dans « Moi »`
      + ` et ils viendront de ta journée.`;
  } else {
    aide = 'Tes chiffres.';
  }
  if (!position) aide += ' Autorise ta position pour que la distance compte.';
  $('demande-aide').innerHTML = aide;
  $('btn-raz').hidden = (kcalMax === null && protMin === null);
}

function rendreAutour() {
  rendreMoments();
  rendreEnvies();
  // Tant que l'envie n'est pas dite, il n'y a rien a montrer : une liste de
  // 1 737 choses posee avant la question ne repond a personne.
  const dite = envie !== null;
  $('bloc-demande').hidden = !dite;
  $('bloc-geo').hidden = !dite;
  $('bloc-resultats').hidden = !dite;
  $('bloc-carte').hidden = !dite;
  if (!dite) { $('autour').innerHTML = ''; $('autour-plus').innerHTML = ''; return; }
  rendreDemande();
  rendreBascule();
  blocGeo();
  $('bloc-geo').hidden = !$('geo').innerHTML && $('horsligne').hidden;
  if (forme === 'menu') { rendreMenus(); return; }
  const liste = propositions();

  if (!liste.length) {
    $('autour-sous').textContent = 'Rien ne correspond. Monte les calories, ou'
      + ' remets des catégories et des enseignes dans « Moi ».';
    $('autour').innerHTML = '';
    $('autour-plus').innerHTML = '';
    rendreCarte([]);
    return;
  }

  const vus = liste.slice(0, montres);
  // Sans position, « a cote de toi » serait un mensonge : c'est tout Paris.
  $('autour-titre').textContent = position
    ? 'À côté de toi' : 'Ce que tu peux manger';
  $('autour-sous').innerHTML = position
    ? `<b>${fmt(liste.length)}</b> choses autour de toi, les plus près`
      + ` et les plus proches de ta demande en premier.`
    : `<b>${fmt(liste.length)}</b> choses dans le catalogue, les plus proches`
      + ` de ta demande en premier. <b>Je ne sais pas encore ce qui est près`
      + ` de toi</b> : autorise ta position et la liste se range par distance.`;
  $('autour').innerHTML = vus.map((x) =>
    carteProduit(x.p, { lieu: x.lieu, metres: x.m })).join('');
  const reste_ = liste.length - vus.length;
  $('autour-plus').innerHTML = reste_ > 0
    ? `<button class="plus-btn" id="btn-plus" type="button">Voir plus`
      + ` <span>${fmt(reste_)} restent</span></button>`
    : '';
  rendreCarte(vus);
}

/* ── carte et geolocalisation ─────────────────────────────────────────── */

function blocGeo() {
  const el = $('geo');
  if (geoEtat === 'ok') {
    el.innerHTML = '';
    return;
  }
  const textes = {
    // Dire la verite complete : la position sert a calculer les distances dans
    // le telephone, et elle ne part ailleurs que si on demande un itineraire.
    repos: ['Pour savoir ce qui est à deux pas, j’ai besoin de ta position. Elle reste dans ton téléphone : elle ne part que si tu demandes un itinéraire, et seulement au calculateur de trajets d’OpenStreetMap.', 'Me localiser'],
    cherche: ['Je cherche où tu es…', null],
    refuse: ['Tu as refusé la position. Tu peux la réautoriser dans les réglages de ton navigateur.', 'Réessayer'],
    echec: ['Je n’ai pas réussi à te localiser.', 'Réessayer'],
    absent: ['Ce navigateur ne sait pas donner ta position.', null],
  };
  const [txt, btn] = textes[geoEtat] || textes.repos;
  el.innerHTML = `<div class="geo-bloc"><p class="geo-txt">${txt}</p>`
    + (btn ? `<button class="geo-btn" id="btn-geo" type="button">${btn}</button>` : '')
    + '</div>';
  const b = $('btn-geo');
  if (b) b.addEventListener('click', suivre);
}

function creerCarte() {
  if (carte || !window.L) return;
  carte = L.map('carte', { zoomControl: false, attributionControl: true })
    .setView([48.8566, 2.3522], 13);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19, attribution: '© OpenStreetMap',
  }).addTo(carte);
  coucheLieux = L.layerGroup().addTo(carte);
  carte.on('dragstart', () => { carteCentree = true; });
}

function rendreCarte(liste) {
  creerCarte();
  if (!carte) return;
  setTimeout(() => carte.invalidateSize(), 60);
  coucheLieux.clearLayers();

  const vus = new Set();
  const points = [];
  liste.forEach((x) => {
    if (!x.lieu) return;
    const k = `${x.lieu.lat},${x.lieu.lng}`;
    if (vus.has(k)) return;
    vus.add(k);
    const e = ENSEIGNES[x.p.enseigne] || {};
    const o = ouvertMaintenant(x.lieu);
    const m = L.circleMarker([x.lieu.lat, x.lieu.lng], {
      radius: 8, weight: 2, color: '#fff',
      fillColor: o === false ? '#9AA0AC' : (e.couleur || '#5B6CFF'), fillOpacity: 1,
    }).addTo(coucheLieux);
    m.bindPopup(`<b>${echappe(e.nom || x.p.enseigne)}</b><br>${echappe(x.lieu.adresse || '')}`
      + `<br>${echappe(x.p.nom)} · ${fmt(x.p.kcal)} kcal`
      + (o === false ? '<br><i>fermé maintenant</i>' : ''));
    m.on('click', () => itineraire(x.lieu));
    points.push([x.lieu.lat, x.lieu.lng]);
  });

  if (position) {
    if (marqueurMoi) carte.removeLayer(marqueurMoi);
    if (cercleMoi) carte.removeLayer(cercleMoi);
    marqueurMoi = L.circleMarker([position.lat, position.lng], {
      radius: 7, weight: 3, color: '#fff', fillColor: '#5B6CFF', fillOpacity: 1,
    }).addTo(carte);
    if (precision) {
      cercleMoi = L.circle([position.lat, position.lng], {
        radius: precision, weight: 0, fillColor: '#5B6CFF', fillOpacity: 0.1,
      }).addTo(carte);
    }
    if (!carteCentree) {
      const tout = [[position.lat, position.lng], ...points.slice(0, 6)];
      carte.fitBounds(L.latLngBounds(tout).pad(0.25), { maxZoom: 16 });
    }
  }
}

// Le trace polyligne de Valhalla, en precision 1e-6.
function decodePolyline6(str) {
  const pts = [];
  let i = 0, lat = 0, lng = 0;
  while (i < str.length) {
    let r = 0, sh = 0, b;
    do { b = str.charCodeAt(i++) - 63; r |= (b & 0x1f) << sh; sh += 5; } while (b >= 0x20);
    lat += (r & 1) ? ~(r >> 1) : (r >> 1);
    r = 0; sh = 0;
    do { b = str.charCodeAt(i++) - 63; r |= (b & 0x1f) << sh; sh += 5; } while (b >= 0x20);
    lng += (r & 1) ? ~(r >> 1) : (r >> 1);
    pts.push([lat / 1e6, lng / 1e6]);
  }
  return pts;
}

// L'itineraire a pied. On interroge le routeur pieton d'OpenStreetMap
// (Valhalla, cout « pedestrian ») : il passe par les rues pietonnes et les
// passages, et il marche a 4 km/h. Le demonstrateur OSRM, lui, repond au
// profil voiture meme quand on lui demande « foot » - 1,3 km en 4 minutes,
// c'est une voiture, pas un marcheur, et Swap ne raconte pas ca.
//
// Quand le reseau ne repond pas, il reste une ligne droite, dite comme telle :
// « a vol d'oiseau ». On ne fait jamais passer l'une pour l'autre.
async function itineraire(lieu) {
  if (!position || !carte) return;
  if (trace) { carte.removeLayer(trace); trace = null; }
  const vers = echappe(lieu.adresse || lieu.nom || '');
  const droite = [[position.lat, position.lng], [lieu.lat, lieu.lng]];
  const m = distanceM(position, lieu);
  trace = L.polyline(droite, { color: '#5B6CFF', weight: 4, opacity: 0.55, dashArray: '6 7' }).addTo(carte);
  const note = $('carte-note');
  note.hidden = false;
  note.innerHTML = `Vers <b>${vers}</b> : ${distanceCourte(m)} à vol d’oiseau, `
    + `environ ${minutesAPied(m)} min à pied.`;

  try {
    const q = {
      locations: [
        { lat: position.lat, lon: position.lng },
        { lat: lieu.lat, lon: lieu.lng },
      ],
      costing: 'pedestrian',
      directions_options: { units: 'kilometers' },
    };
    const rep = await fetch('https://valhalla1.openstreetmap.de/route?json='
      + encodeURIComponent(JSON.stringify(q)), { signal: AbortSignal.timeout(7000) });
    const d = await rep.json();
    const t = d.trip;
    const jambe = t && t.legs && t.legs[0];
    if (!jambe || !jambe.shape) return;
    const pts = decodePolyline6(jambe.shape);
    if (pts.length < 2) return;
    if (trace) carte.removeLayer(trace);
    trace = L.polyline(pts, { color: '#5B6CFF', weight: 5, opacity: 0.9 }).addTo(carte);
    carte.fitBounds(trace.getBounds().pad(0.2));
    note.innerHTML = `Vers <b>${vers}</b> : ${distanceCourte(t.summary.length * 1000)} à pied, `
      + `<b>${Math.max(1, Math.round(t.summary.time / 60))} min</b> de marche.`;
  } catch {
    /* pas de reseau : la ligne droite reste, et elle est annoncee comme telle */
  }
}

function surPosition(pos) {
  position = { lat: pos.coords.latitude, lng: pos.coords.longitude };
  precision = pos.coords.accuracy;
  geoEtat = 'ok';
  if (vue === 'autour') rendreAutour();
  if (vue === 'remplacer') rendreSwap();
}

function surErreurGeo(err) {
  if (position && err.code === 3) return;
  arreterSuivi();
  geoEtat = err.code === 1 ? 'refuse' : 'echec';
  if (vue === 'autour') rendreAutour();
}

function suivre() {
  if (!navigator.geolocation) { geoEtat = 'absent'; rendreAutour(); return; }
  if (veille !== null) return;
  if (geoEtat !== 'ok') geoEtat = 'cherche';
  blocGeo();
  veille = -1;
  veille = navigator.geolocation.watchPosition(surPosition, surErreurGeo, {
    enableHighAccuracy: true, timeout: 15000, maximumAge: 0,
  });
}

function arreterSuivi() {
  if (veille === null) return;
  if (veille !== -1) navigator.geolocation.clearWatch(veille);
  veille = null;
}

document.addEventListener('visibilitychange', () => {
  if (document.hidden) arreterSuivi();
  else if (geoEtat === 'ok' || geoEtat === 'cherche') suivre();
});

window.addEventListener('online', majReseau);
window.addEventListener('offline', majReseau);
function majReseau() {
  const el = $('horsligne');
  el.hidden = navigator.onLine;
  el.textContent = 'Tu es hors ligne. Les produits et les adresses marchent quand même, seule la carte ne se chargera pas.';
}

/* ══════════════ ONGLET 2 : REMPLACER ══════════════ */

const KCAL_PAR_G_PROT = 20;

// Ce qui fait un bon echange : des proteines en plus, des calories en moins.
// Un gramme de proteines vaut 20 kcal dans ce calcul, ce qui revient a dire
// qu'on accepte de payer 20 kcal pour gagner un gramme.
function scoreSwap(depart, cible) {
  if (!complet(cible)) return -Infinity;
  const dProt = cible.prot - (complet(depart) ? depart.prot : 0);
  const dKcal = cible.kcal - depart.kcal;
  return dProt * KCAL_PAR_G_PROT - dKcal;
}

function alternatives(p, { memeEnseigne, combien = 3 }) {
  return PRODUITS
    .filter(mangeable).filter(commandable).filter(complet).filter(aimé)
    .filter((x) => x.id !== p.id)
    .filter((x) => (memeEnseigne ? x.enseigne === p.enseigne : x.enseigne !== p.enseigne))
    .filter((x) => etatAllergenes(x) !== 'dedans')
    .filter((x) => x.categorie === p.categorie || densite(x) >= densite(p) * 1.15)
    .filter((x) => x.kcal <= Math.max(p.kcal, cibleKcal()))
    .sort((a, c) => scoreSwap(p, c) - scoreSwap(p, a))
    .filter((x, i, arr) => arr.findIndex((y) =>
      `${y.enseigne}|${famille(y.nom)}` === `${x.enseigne}|${famille(x.nom)}`) === i)
    .slice(0, combien);
}

function pourquoi(depart, cible) {
  const dK = Math.round(cible.kcal - depart.kcal);
  const dP = complet(depart) ? Math.round((cible.prot - depart.prot) * 10) / 10 : null;
  const bouts = [];
  if (dK <= -20) bouts.push(`<b>${fmt(-dK)} kcal de moins</b>`);
  else if (dK >= 20) bouts.push(`${fmt(dK)} kcal de plus`);
  else bouts.push('à peu près les mêmes calories');
  if (dP !== null) {
    if (dP >= 1) bouts.push(`<b>${fmt1(dP)} g de protéines en plus</b>`);
    else if (dP <= -1) bouts.push(`${fmt1(-dP)} g de protéines en moins`);
    else bouts.push('autant de protéines');
  }
  const meme = cible.enseigne === depart.enseigne;
  const ou2 = meme ? 'Au même comptoir' : `Chez ${(ENSEIGNES[cible.enseigne] || {}).nom || cible.enseigne}`;
  return `${ou2} : ${bouts.join(', ')}.`;
}

function rendreSwap() {
  const el = $('swap');
  if (!choisi) {
    el.innerHTML = `<p class="vide">Choisis un produit au-dessus. Je te dirai quoi prendre à la place,
      d'abord au même comptoir, puis ailleurs si ça vaut vraiment le détour.</p>`;
    return;
  }
  const p = choisi;
  const ici = alternatives(p, { memeEnseigne: true, combien: 4 });
  const ailleurs = alternatives(p, { memeEnseigne: false, combien: 4 });

  const lieuDe = (x) => {
    const pr = plusProche(x.enseigne);
    return pr ? { lieu: pr.ad, metres: pr.m } : {};
  };

  // La reponse principale est celle du comptoir ou il est deja : c'est la
  // seule qu'il peut suivre sans bouger. Changer d'enseigne est une deuxieme
  // reponse, et seulement quand le detour rapporte vraiment.
  // « Mieux » doit vouloir dire quelque chose. Gagner 1 g de proteines et
  // perdre 59 kcal sur 551, ce n'est pas un echange, c'est du bruit : on ne
  // derange pas quelqu'un pour ca. Il faut soit un dixieme des calories en
  // moins, soit cinq grammes de proteines de plus.
  // Et surtout : on ne troque pas des proteines contre des calories en moins.
  // Remplacer un burger de 551 kcal et 29 g par un McMuffin de 263 kcal et
  // 16 g, c'est manger un demi-repas, pas mieux manger. La reponse doit garder
  // au moins 85 % des proteines du depart.
  const gardeLesProteines = (x) => !complet(p) || x.prot >= p.prot * 0.85;
  const vautLaPeine = (x) => scoreSwap(p, x) > 0
    && gardeLesProteines(x)
    && (p.kcal - x.kcal >= Math.max(60, p.kcal * 0.10)
        || (complet(p) ? x.prot - p.prot : x.prot) >= 5);
  const bonIci = ici.find(vautLaPeine) || null;
  const bonAilleurs = ailleurs.find(vautLaPeine) || null;
  const vautLeDetour = bonAilleurs && (!bonIci
    || scoreSwap(p, bonAilleurs) > scoreSwap(p, bonIci) + 120);

  const tete = bonIci || (vautLeDetour ? bonAilleurs : null);

  let html = `<div class="depart">
      <div class="depart-lab">Tu allais prendre</div>
      <div class="depart-nom">${echappe(p.nom)}</div>
      <div class="depart-chiffres">${phraseVerdict(p)}</div>
    </div>`;

  if (!tete) {
    html += `<div class="reponse">
        <div class="reponse-lab">Ne change rien</div>
        <div class="reponse-pourquoi">Au comptoir où tu es, je n'ai rien de nettement mieux à te
          proposer, et rien ailleurs qui vaille le déplacement. <b>Prends-le.</b>
          Tu peux quand même regarder les autres pistes en dessous.</div>
      </div>`;
  } else {
    html += carteReponse(p, tete, lieuDe(tete),
      tete.enseigne === p.enseigne ? 'Prends plutôt, au même comptoir' : 'Prends plutôt');
  }

  if (tete && bonAilleurs && bonAilleurs !== tete && vautLeDetour) {
    const l = lieuDe(bonAilleurs);
    const e = ENSEIGNES[bonAilleurs.enseigne] || {};
    const marche = l.metres !== undefined
      ? `${minutesAPied(l.metres)} min à pied` : 'un peu plus loin';
    html += `<div class="groupe-titre">Et si tu peux marcher ${marche}</div>
      <div class="liste">${carteProduit(bonAilleurs, l)}</div>
      <p class="note">${echappe(e.nom || bonAilleurs.enseigne)} fait nettement mieux :
        ${pourquoi(p, bonAilleurs).replace(/^[^:]+:\s*/, '')}</p>`;
  }

  const autresIci = ici.filter((x) => x !== tete).slice(0, 3);
  if (!tete && !autresIci.length && !ailleurs.length) {
    el.innerHTML = html;
    return;
  }
  const autresAilleurs = ailleurs.filter((x) => x !== tete && x !== bonAilleurs).slice(0, 3);
  if (autresIci.length) {
    html += `<div class="groupe-titre">Sinon, au même comptoir</div><div class="liste">`
      + autresIci.map((x) => carteProduit(x, lieuDe(x))).join('') + '</div>';
  }
  if (autresAilleurs.length) {
    html += `<div class="groupe-titre">Ou à côté</div><div class="liste">`
      + autresAilleurs.map((x) => carteProduit(x, lieuDe(x))).join('') + '</div>';
  }
  el.innerHTML = html;
}

function carteReponse(depart, cible, l, titre) {
  const e = ENSEIGNES[cible.enseigne] || {};
  return `<div class="reponse">
      <div class="reponse-lab">${titre}</div>
      <div class="reponse-ligne">
        ${logo(cible.enseigne)}
        <span>
          <div class="reponse-nom">${echappe(cible.nom)}</div>
          <div class="reponse-ou">${echappe(e.nom || cible.enseigne)}${
            l.metres !== undefined ? ` · ${distanceCourte(l.metres)}, ${minutesAPied(l.metres)} min à pied` : ''}</div>
        </span>
      </div>
      <div class="reponse-pourquoi">${pourquoi(depart, cible)}
        Soit <b>${fmt(cible.kcal)} kcal</b> pour <b>${fmt1(cible.prot)} g</b> de protéines.</div>
      <div class="reponse-actions">
        <button class="btn-blanc" data-ajout="${cible.id}" type="button">J'ai pris ça</button>
        <button class="btn-blanc creux" data-id="${cible.id}" type="button">Voir la fiche</button>
      </div>
    </div>`;
}

const SUGGESTIONS = ['Big Mac', 'Whopper', 'Colonel Original', 'Giant', 'Poké Saumon', 'Caesar'];

function rendreChips() {
  $('chips').innerHTML = SUGGESTIONS.map((s) =>
    `<button class="chip" data-suggestion="${echappe(s)}" type="button">${echappe(s)}</button>`).join('');
}

function chercher(q, combien = 8) {
  const t = sansAccent(q).trim();
  if (t.length < 2) return [];
  return PRODUITS.filter(mangeable)
    .filter((p) => sansAccent(p.nom).includes(t)
      || sansAccent((ENSEIGNES[p.enseigne] || {}).nom || '').includes(t))
    .sort((a, b) => sansAccent(a.nom).indexOf(t) - sansAccent(b.nom).indexOf(t)
      || b.kcal - a.kcal)
    .slice(0, combien);
}

function rendreTrouves() {
  const q = $('recherche').value;
  const liste = chercher(q);
  const el = $('trouves');
  if (!liste.length) { el.hidden = true; el.innerHTML = ''; return; }
  el.hidden = false;
  el.innerHTML = liste.map((p) => `<button class="trouve" data-id="${p.id}" type="button">
      ${logo(p.enseigne, 30)}
      <span><span class="trouve-nom">${echappe(p.nom)}</span>
      <span class="trouve-sous">${echappe((ENSEIGNES[p.enseigne] || {}).nom || '')} · ${fmt(p.kcal)} kcal`
    + (complet(p) ? ` · ${fmt1(p.prot)} g de protéines` : ' · protéines non publiées')
    + `</span></span></button>`).join('');
}

function choisir(p) {
  choisi = p;
  $('recherche').value = p.nom;
  $('trouves').hidden = true;
  allerA('remplacer');
  rendreSwap();
  $('swap').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/* ══════════════ ONGLET 3 : PRODUITS ══════════════ */

function rendreEnseignes() {
  const compte = {};
  PRODUITS.forEach((p) => { compte[p.enseigne] = (compte[p.enseigne] || 0) + 1; });
  const cles = Object.keys(ENSEIGNES).sort((a, b) => (compte[b] || 0) - (compte[a] || 0));

  // Une enseigne choisie : on montre les chips pour en changer d'un doigt.
  // Aucune enseigne choisie : on montre la vitrine, parce que « je veux voir
  // la carte de McDo » est une question en soi, pas un filtre.
  const grille = $('enseignes-grille');
  const chips = $('enseignes');
  const vitrine = (ou === 'toutes' && qProduits.length < 2);
  grille.hidden = !vitrine;
  chips.hidden = vitrine;

  grille.innerHTML = !vitrine ? '' : cles.map((c) => `<button class="tuile-ens"
      data-ens="${c}" type="button">
      ${logo(c, 30)}
      <span class="tuile-nom">${echappe(ENSEIGNES[c].nom)}</span>
      <span class="tuile-n">${fmt(compte[c] || 0)} produits</span>
    </button>`).join('');

  chips.innerHTML = vitrine ? '' :
    `<button class="chip" data-ens="toutes" type="button">← Toutes</button>`
    + cles.map((c) => `<button class="chip ${ou === c ? 'actif' : ''}" data-ens="${c}" type="button">`
      + (ENSEIGNES[c].logo ? `<img class="chip-logo" src="${ENSEIGNES[c].logo}" alt="" loading="lazy">` : '')
      + `${echappe(ENSEIGNES[c].nom)}</button>`).join('');
}

function rendreFiltres() {
  const cats = [{ cle: 'tout', nom: 'Tout' }, ...CATEGORIES];
  $('filtres').innerHTML = cats.map((c) =>
    `<button class="chip ${filtre === c.cle ? 'actif' : ''}" data-filtre="${c.cle}" type="button">${c.nom}</button>`).join('');
}

function rendreClassement() {
  let liste = PRODUITS.filter(mangeable);
  if (ou !== 'toutes') liste = liste.filter((p) => p.enseigne === ou);
  if (filtre !== 'tout') liste = liste.filter((p) => p.categorie === filtre);
  if (qProduits.length >= 2) {
    const t = sansAccent(qProduits);
    liste = liste.filter((p) => sansAccent(p.nom).includes(t));
  }
  const avec = liste.filter(complet).sort((a, b) => densite(b) - densite(a));
  const sans = liste.filter((p) => !complet(p)).sort((a, b) => a.kcal - b.kcal);
  const tout = [...avec, ...sans];
  const vus = tout.slice(0, montresProduits);

  const e = ENSEIGNES[ou];
  $('produits-titre').textContent = e ? `La carte de ${e.nom}` : 'Les enseignes';
  $('produits-sous').innerHTML = e
    ? `<b>${fmt(liste.length)}</b> produits publiés par ${echappe(e.nom)}, `
      + `du meilleur rapport protéines au moins bon.`
    : (qProduits.length >= 2 || filtre !== 'tout'
      ? `<b>${fmt(liste.length)}</b> produits trouvés sur ${fmt(PRODUITS.length)}.`
      : `<b>${fmt(PRODUITS.length)}</b> produits, <b>${Object.keys(ENSEIGNES).length}</b> enseignes. `
        + `Touche une enseigne pour voir sa carte entière.`);

  $('classement').innerHTML = vus.length
    ? vus.map((p) => carteProduit(p, position ? (plusProche(p.enseigne)
      ? { lieu: plusProche(p.enseigne).ad, metres: plusProche(p.enseigne).m } : {}) : {})).join('')
    : '<p class="vide">Rien ne correspond. Enlève un filtre.</p>';

  const reste_ = tout.length - vus.length;
  $('classement-plus').innerHTML = reste_ > 0
    ? `<button class="plus-btn" id="btn-plus-produits" type="button">Voir plus`
      + ` <span>${fmt(reste_)} restent</span></button>`
    : '';
}

/* ══════════════ ONGLET 4 : MOI ══════════════ */

function rendreJournal() {
  const el = $('journal');
  if (!jour.repas.length) {
    el.innerHTML = `<p class="vide">Tu n'as rien noté aujourd'hui. Touche le <b>+</b> sur un produit
      et il se range ici, et dans ce qu'il te reste.</p>`;
    return;
  }
  el.innerHTML = jour.repas.map((r, i) => `<div class="repas">
      <span class="repas-nom">${echappe(r.nom)}</span>
      <span class="repas-chiffres">${fmt(r.kcal)} kcal${r.prot !== null ? ` · ${fmt1(r.prot)} g` : ''}</span>
      <button class="repas-sup" data-retirer="${i}" type="button" aria-label="Retirer">✕</button>
    </div>`).join('');
}

function rendreGouts() {
  $('gouts-cat').innerHTML = CATEGORIES.map((c) =>
    `<button class="chip ${gouts.cats.includes(c.cle) ? 'eteint' : 'actif'}" data-gout-cat="${c.cle}" type="button">${c.nom}</button>`).join('');
  $('gouts-ens').innerHTML = Object.keys(ENSEIGNES).map((c) =>
    `<button class="chip ${gouts.ens.includes(c) ? 'eteint' : 'actif'}" data-gout-ens="${c}" type="button">`
    + (ENSEIGNES[c].logo ? `<img class="chip-logo" src="${ENSEIGNES[c].logo}" alt="" loading="lazy">` : '')
    + `${echappe(ENSEIGNES[c].nom)}</button>`).join('');
  $('gouts-allerg').innerHTML = ALLERGENES.map((a) =>
    `<button class="chip ${gouts.allerg.includes(a.cle) ? 'actif' : ''}" data-gout-allerg="${a.cle}" type="button">${a.nom}</button>`).join('');

  const avec = PRODUITS.filter((p) => p.allergenes).length;
  const ens = [...new Set(PRODUITS.filter((p) => p.allergenes).map((p) => (ENSEIGNES[p.enseigne] || {}).nom))];
  $('allerg-couverture').innerHTML = `Aujourd'hui, <b>${fmt(avec)}</b> produits sur ${fmt(PRODUITS.length)} `
    + `portent leurs allergènes, ${ens.length ? `chez ${ens.map(echappe).join(', ')}` : 'nulle part'}. `
    + `Pour tous les autres, Swap écrit « allergènes non publiés » et ne prétend pas savoir.`;
}

// Le mot qu'on met sur un niveau de source, en francais et sans jargon.
const NIVEAUX = {
  officiel: 'document de l’enseigne',
  affiche: 'affiché en magasin',
  partiel: 'calories seules',
  etiquette: 'étiquette du paquet',
  estime: 'estimé',
};

function rendreSources() {
  $('sources').innerHTML = Object.entries(SOURCES).map(([cle, s]) => `<div class="source">
      <div class="source-tete">${logo(cle, 30)}<span class="source-nom">${echappe(s.enseigne)}</span>
        <span class="badge ${s.niveau === 'officiel' ? 'badge-bon' : ''}">${
          NIVEAUX[s.niveau] || s.niveau}</span></div>
      <div class="source-doc">${echappe(s.document)}<br>
        Vérifié le ${echappe(s.verifie_le)} · <a href="${echappe(s.url)}" target="_blank" rel="noopener">le site</a><br>
        <i>${echappe(s.controle)}</i></div>
    </div>`).join('');
}

function lireFormulaire() {
  return {
    sexe: $('p-sexe').value,
    age: +$('p-age').value || 30,
    poids: +$('p-poids').value || 75,
    taille: +$('p-taille').value || 175,
    activite: +$('p-activite').value,
    objectif: $('p-objectif').value,
  };
}

function apercu() {
  const o = objectifs(lireFormulaire());
  $('apercu').innerHTML = `Avec ça, je vise <b>${fmt(o.kcal)} kcal</b> et `
    + `<b>${fmt(o.prot)} g de protéines</b> par jour.`;
}

function remplirFormulaire() {
  if (!profil) { apercu(); return; }
  $('p-sexe').value = profil.sexe;
  $('p-age').value = profil.age;
  $('p-poids').value = profil.poids;
  $('p-taille').value = profil.taille;
  $('p-activite').value = profil.activite;
  $('p-objectif').value = profil.objectif;
  apercu();
}

/* ══════════════ la fiche d'un produit ══════════════ */

function ouvrirFiche(p) {
  const e = ENSEIGNES[p.enseigne] || {};
  const s = SOURCES[p.enseigne] || {};
  const lieux = lieuxProches(p.enseigne).slice(0, 3);
  const al = p.allergenes;

  $('feuille').innerHTML = `
    <div class="feuille-tete">
      ${logo(p.enseigne, 46)}
      <div style="flex:1">
        <div class="feuille-nom">${echappe(p.nom)}</div>
        <div class="feuille-sous">${echappe(e.nom || p.enseigne)}${p.poids_g ? ` · ${fmt(p.poids_g)} g` : ''}${
          aUnPrix(p) ? ` · <b class="prix">${euro(p.prix)}</b>` : ''}</div>
      </div>
      <button class="icon-btn" data-fermer="1" type="button" aria-label="Fermer">✕</button>
    </div>

    <div class="macro-grille">
      <div class="macro"><div class="macro-n">${fmt(p.kcal)}</div><div class="macro-l">kcal</div></div>
      <div class="macro"><div class="macro-n">${complet(p) ? fmt1(p.prot) : '—'}</div><div class="macro-l">protéines</div></div>
      <div class="macro"><div class="macro-n">${p.gluc !== null && p.gluc !== undefined ? fmt1(p.gluc) : '—'}</div><div class="macro-l">glucides</div></div>
      <div class="macro"><div class="macro-n">${p.lip !== null && p.lip !== undefined ? fmt1(p.lip) : '—'}</div><div class="macro-l">lipides</div></div>
    </div>

    <p class="prod-verdict" style="margin-top:14px">${verdictCourt(p)}</p>

    <h3>Allergènes</h3>
    ${al && al.length
      ? `<div class="allerg-liste">${al.map((a) => `<span class="badge ${gouts.allerg.includes(a) ? 'badge-alerte' : ''}">${NOM_ALLERG[a] || a}</span>`).join('')}</div>
          ${EN_RAYON(p) ? `<p class="note">Lus dans la liste d’ingrédients du paquet, recopiée
            par une base ouverte. Deux lectures de cette liste ont dû dire la même chose pour
            que Swap l’affiche. C’est quand même le paquet qui fait foi : retourne la barquette.</p>` : ''}`
      : al
        ? '<p class="note">Aucun des quatorze allergènes à déclaration obligatoire, d’après l’enseigne.</p>'
        : EN_RAYON(p)
        ? `<p class="note">Ils sont écrits sur le paquet, en gras dans la liste d’ingrédients :
            c’est la loi. Pour ce produit-là, la liste recopiée dans la base ouverte manque ou
            ne concorde pas avec les allergènes qu’elle y a enregistrés, alors Swap n’affiche rien
            plutôt qu’une liste à trous. Retourne la barquette.</p>`
        : `<p class="note">${echappe(e.nom || p.enseigne)} ne publie pas les allergènes de ce produit.
            Swap préfère te le dire que de te laisser croire qu’il n’y en a pas.</p>`}

    ${lieux.length ? `<h3>Où</h3>${lieux.map(({ ad, m }) => {
      const o = ouvertMaintenant(ad);
      const ou = EN_RAYON(p) && ad.marque
        ? `${ad.marque}, ${ad.adresse || ''}`.replace(/,\s*$/, '')
        : (ad.adresse || ad.nom);
      return `<div class="repas"><span class="repas-nom">${echappe(ou)}</span>
        <span class="repas-chiffres">${distanceCourte(m)} · ${minutesAPied(m)} min</span>
        <span class="badge ${o === true ? 'badge-ouvert' : o === false ? 'badge-ferme' : ''}">${
          o === true ? 'ouvert' : o === false ? 'fermé' : '?'}</span>
        <button class="btn-mini" type="button" data-aller-lat="${ad.lat}" data-aller-lng="${ad.lng}"
          data-aller-nom="${echappe(ou)}">M'y emmener</button></div>`;
    }).join('')}${EN_RAYON(p) ? `<p class="note">Swap sait que ces supermarchés ont un rayon à
      emporter. Il ne sait pas si celui-là a ce produit en rayon aujourd’hui : ça, c’est
      le rayon qui te le dira.</p>` : ''}` : ''}

    <div class="provenance">
      <div class="provenance-tete">
        <h3>D'où vient ce chiffre</h3>
        <span class="badge ${s.niveau === 'officiel' ? 'badge-bon' : ''}">${
          NIVEAUX[s.niveau] || s.niveau || ''}</span>
      </div>
      ${p.niveau ? `<p class="note"><b>${p.niveau === 'fabricant'
        ? 'Déposé par le fabricant' : 'Relevé sur l’étiquette'}</b> ·
        ${PROVENANCE[p.niveau] || ''}</p>` : ''}
      <p class="note">${echappe(s.document || '')}<br><i>${echappe(s.controle || '')}</i></p>
    </div>

    <button class="btn-primaire" data-ajout="${p.id}" type="button">J'ai mangé ça</button>
    <button class="btn-fantome" data-remplacer="${p.id}" type="button">Trouve-moi mieux</button>
  `;
  $('feuille-fond').hidden = false;
}

function fermerFiche() { $('feuille-fond').hidden = true; }

/* ══════════════ navigation ══════════════ */

function allerA(nom) {
  vue = nom;
  ['autour', 'remplacer', 'produits', 'moi'].forEach((v) => {
    $(`vue-${v}`).hidden = v !== nom;
  });
  document.querySelectorAll('.onglet').forEach((b) => {
    b.classList.toggle('actif', b.dataset.vue === nom);
  });
  if (nom === 'autour') rendreAutour();
  if (nom === 'remplacer') rendreSwap();
  if (nom === 'produits') { rendreEnseignes(); rendreFiltres(); rendreClassement(); }
  if (nom === 'moi') { rendreJournal(); rendreGouts(); rendreSources(); remplirFormulaire(); }
  window.scrollTo({ top: 0 });
}

/* ══════════════ branchements ══════════════ */

const parId = (id) => PRODUITS.find((p) => p.id === id);

// Le « + » des cartes est un span : au clavier, Entree et Espace doivent
// faire exactement ce que fait le doigt.
document.addEventListener('keydown', (ev) => {
  if (ev.key !== 'Enter' && ev.key !== ' ') return;
  const b = ev.target.closest && ev.target.closest('span[role="button"][data-ajout]');
  if (!b) return;
  ev.preventDefault();
  b.click();
});

document.addEventListener('click', (ev) => {
  const t = ev.target;

  const onglet = t.closest('.onglet');
  if (onglet) { allerA(onglet.dataset.vue); return; }

  const menu = t.closest('[data-menu]');
  if (menu) {
    ev.stopPropagation();
    jAiPrisLeMenu(menu.dataset.menu.split(','), menu);
    return;
  }

  const ajout = t.closest('[data-ajout]');
  if (ajout) {
    ev.stopPropagation();
    const p = parId(ajout.dataset.ajout);
    if (p) jAiMange(p, ajout);
    if (!ajout.closest('.prod')) fermerFiche();
    return;
  }

  // « M'y emmener » : on ferme la fiche, on revient a la carte, et on trace
  // le chemin a pied. C'est la reponse a « a 5 min a pied de chez toi ».
  const aller = t.closest('[data-aller-lat]');
  if (aller) {
    const lieu = {
      lat: parseFloat(aller.dataset.allerLat),
      lng: parseFloat(aller.dataset.allerLng),
      adresse: aller.dataset.allerNom,
    };
    fermerFiche();
    allerA('autour');
    setTimeout(() => {
      itineraire(lieu);
      const c = $('carte');
      if (c) window.scrollTo({ top: c.offsetTop - 80, behavior: 'smooth' });
    }, 60);
    return;
  }

  const rempl = t.closest('[data-remplacer]');
  if (rempl) { const p = parId(rempl.dataset.remplacer); fermerFiche(); if (p) choisir(p); return; }

  if (t.closest('[data-fermer]') || t === $('feuille-fond')) { fermerFiche(); return; }

  const trouve = t.closest('.trouve');
  if (trouve) { const p = parId(trouve.dataset.id); if (p) choisir(p); return; }

  const prod = t.closest('[data-id]');
  if (prod) { const p = parId(prod.dataset.id); if (p) ouvrirFiche(p); return; }

  const sug = t.closest('[data-suggestion]');
  if (sug) { $('recherche').value = sug.dataset.suggestion; rendreTrouves(); return; }

  const mo = t.closest('[data-moment]');
  if (mo) { moment = mo.dataset.moment; momentFige = true; rendreAutour(); return; }

  const nv = t.closest('[data-envie]');
  if (nv) {
    const neuve = nv.dataset.envie;
    envie = (envie === neuve) ? null : neuve;   // retaper dessus, c'est revenir
    sauver('swap.envie', envie);
    montres = 40;
    rendreAutour();
    if (envie) {
      // Le bandeau du jour est colle en haut : sans cette marge, le defilement
      // depose la phrase a moitie dessous et on atterrit sur « min a pied ».
      const cible = $('bloc-demande');
      if (cible) window.scrollTo({ top: Math.max(0, cible.offsetTop - 132),
                                   behavior: 'smooth' });
    }
    return;
  }

  const en = t.closest('[data-ens]');
  if (en) {
    ou = en.dataset.ens; montresProduits = 60;
    rendreEnseignes(); rendreClassement();
    window.scrollTo({ top: 0, behavior: 'smooth' });
    return;
  }

  const fi = t.closest('[data-filtre]');
  if (fi) {
    filtre = fi.dataset.filtre; montresProduits = 60;
    rendreFiltres(); rendreEnseignes(); rendreClassement();
    return;
  }

  const fo = t.closest('[data-forme]');
  if (fo) {
    forme = fo.dataset.forme; sauver('swap.forme', forme);
    montres = 40; rendreAutour();
    return;
  }

  if (t.closest('#btn-plus')) { montres += 40; rendreAutour(); return; }
  if (t.closest('#btn-plus-produits')) { montresProduits += 60; rendreClassement(); return; }

  const gc = t.closest('[data-gout-cat]');
  if (gc) { bascule(gouts.cats, gc.dataset.goutCat); return; }
  const ge = t.closest('[data-gout-ens]');
  if (ge) { bascule(gouts.ens, ge.dataset.goutEns); return; }
  const ga = t.closest('[data-gout-allerg]');
  if (ga) { bascule(gouts.allerg, ga.dataset.goutAllerg); return; }

  const ret = t.closest('[data-retirer]');
  if (ret) { retirer(+ret.dataset.retirer); return; }

  if (t.closest('#reste')) { allerA('moi'); return; }
});

function bascule(liste, cle) {
  const i = liste.indexOf(cle);
  if (i === -1) liste.push(cle); else liste.splice(i, 1);
  sauver(LS_GOUTS, gouts);
  rendreGouts();
}

/* ── les trois nombres de la phrase d'accueil ─────────────────── */

// Un champ vide ne vaut pas zero : il veut dire « reprends ton chiffre ».
function litChamp(el, mini, maxi) {
  const v = el.value.trim();
  if (v === '') return null;
  const n = Number(v);
  if (!isFinite(n)) return null;
  return Math.max(mini, Math.min(maxi, Math.round(n)));
}

// Composer les menus de vingt enseignes prend deux dixiemes de seconde : on
// ne le refait pas a chaque touche tapee, on attend qu'il ait fini d'ecrire.
let minuteur = null;
function repondre() {
  montres = 40;
  clearTimeout(minuteur);
  minuteur = setTimeout(rendreAutour, 160);
}

$('in-kcal').addEventListener('input', (e) => {
  kcalMax = litChamp(e.target, 50, 2500);
  sauver('swap.kcalmax', kcalMax); repondre();
});
$('in-prot').addEventListener('input', (e) => {
  protMin = litChamp(e.target, 0, 150);
  sauver('swap.protmin', protMin); repondre();
});
$('in-min').addEventListener('input', (e) => {
  minutesMax = litChamp(e.target, 1, 90) || 15;
  sauver('swap.minutes', minutesMax); repondre();
});
$('btn-raz').addEventListener('click', () => {
  kcalMax = null; protMin = null;
  sauver('swap.kcalmax', null); sauver('swap.protmin', null);
  montres = 40; rendreAutour();
});

$('recherche').addEventListener('input', rendreTrouves);
$('recherche').addEventListener('focus', rendreTrouves);
$('recherche-produits').addEventListener('input', (e) => {
  qProduits = e.target.value; montresProduits = 60;
  rendreEnseignes(); rendreClassement();
});
document.addEventListener('click', (ev) => {
  if (!ev.target.closest('.recherche-enveloppe')) $('trouves').hidden = true;
}, true);

['p-sexe', 'p-age', 'p-poids', 'p-taille', 'p-activite', 'p-objectif']
  .forEach((id) => $(id).addEventListener('input', apercu));

$('save-profil').addEventListener('click', () => {
  profil = lireFormulaire();
  sauver(LS_PROFIL, profil);
  rendreReste();
  envol('Objectifs enregistrés', $('save-profil'));
});

$('reset-jour').addEventListener('click', () => {
  jour = { date: aujourdhui(), kcal: 0, prot: 0, repas: [] };
  sauver(LS_JOUR, jour);
  rendreReste(); rendreJournal();
});

$('theme-toggle').addEventListener('click', () => {
  const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  document.documentElement.dataset.theme = t;
  sauver('swap.theme', t);
});

// Le moment de la journee suit l'horloge tant qu'il ne l'a pas change lui-meme.
setInterval(() => {
  if (momentFige) return;
  const m = momentDuJour();
  if (m !== moment) { moment = m; if (vue === 'autour') rendreAutour(); }
}, 60000);

/* ══════════════ depart ══════════════ */

const theme = charger('swap.theme', null)
  || (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
document.documentElement.dataset.theme = theme;

rendreReste();
rendreChips();
majReseau();
allerA('autour');

if (navigator.geolocation && navigator.permissions && navigator.permissions.query) {
  navigator.permissions.query({ name: 'geolocation' })
    .then((p) => { if (p.state === 'granted') suivre(); })
    .catch(() => {});
}

if ('serviceWorker' in navigator) {
  // Michel a ouvert l'app apres une mise en ligne et a vu l'ancienne version.
  // Deux caches se cumulaient : le navigateur gardait sw.js lui-meme pendant
  // des heures, et meme une fois le nouveau service worker installe, la page
  // deja ouverte continuait d'afficher les fichiers de l'ancien.
  // Donc : on redemande sw.js au reseau a chaque ouverture, et quand un
  // nouveau prend la main sur une page qui en avait deja un, on recharge.
  // Une seule fois - les deux drapeaux empechent la boucle.
  const avaitDejaUn = !!navigator.serviceWorker.controller;
  let rechargeFaite = false;
  navigator.serviceWorker.addEventListener('controllerchange', () => {
    if (!avaitDejaUn || rechargeFaite) return;
    rechargeFaite = true;
    window.location.reload();
  });
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' })
      .then((r) => r.update())
      .catch(() => {});
  });
}
