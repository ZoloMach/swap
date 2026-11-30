import { PRODUITS, SOURCES, ENSEIGNES, ADRESSES } from './data.js';

/* ── Etat ─────────────────────────────────────────────────────────────── */

const LS_PROFIL = 'swap.profil';
const LS_JOUR   = 'swap.jour';

const PROT_PAR_KG = { perte: 1.6, maintien: 1.6, masse: 2.0 };
const ECART_KCAL  = { perte: -400, maintien: 0, masse: 400 };

let profil = charger(LS_PROFIL, null);
let jour   = charger(LS_JOUR, { date: aujourdhui(), kcal: 0, prot: 0 });
let choisi = null;
let filtre = 'tout';
let ou     = charger('swap.ou', 'toutes');   // enseigne filtrée
let position = null;         // { lat, lng } quand il accepte la géolocalisation
let geoEtat  = 'repos';      // repos | cherche | ok | refuse | echec | absent
let combienAutour = 8;
let precision = null;        // rayon d'incertitude en metres, donne par le GPS
let corrections = 0;         // nombre de releves recus depuis l'ouverture
let derniereMaj = null;      // horodatage du dernier releve
let veille = null;           // identifiant du watchPosition en cours
let carte = null;
let coucheComptoirs = null;
let marqueurMoi = null;
let cercleMoi = null;
let carteCentree = false;
let suitAuto = true;       // la carte suit le point tant qu il ne l a pas deplacee

if (jour.date !== aujourdhui()) jour = { date: aujourdhui(), kcal: 0, prot: 0 };

function charger(cle, defaut) {
  try { const v = localStorage.getItem(cle); return v ? JSON.parse(v) : defaut; }
  catch { return defaut; }
}
function sauver(cle, val) {
  try { localStorage.setItem(cle, JSON.stringify(val)); } catch { /* mode privé */ }
}
function aujourdhui() { return new Date().toISOString().slice(0, 10); }

/* ── Calcul des objectifs ─────────────────────────────────────────────── */

function objectifs(p) {
  if (!p) return null;
  const base = p.sexe === 'f'
    ? 10 * p.poids + 6.25 * p.taille - 5 * p.age - 161
    : 10 * p.poids + 6.25 * p.taille - 5 * p.age + 5;
  const kcal = Math.round((base * p.activite + ECART_KCAL[p.objectif]) / 10) * 10;
  const prot = Math.round(p.poids * PROT_PAR_KG[p.objectif]);
  return { kcal, prot };
}

/* ── Utilitaires produits ─────────────────────────────────────────────── */

const densite = (p) => (p.prot / p.kcal) * 100;          // g de proteines pour 100 kcal

// Un produit « partiel » n'a que ses calories de publiees. Il reste utile pour
// dire ce qu'on allait manger, mais il ne peut jamais etre propose comme
// meilleur choix : on ne promet pas un gain de proteines qu'on n'a pas mesure.
const complet = (p) => p.prot !== null && p.prot !== undefined;
const sansAccent = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const fmt = (n) => (n === null || n === undefined ? '—'
  : Number.isInteger(n) ? n : n.toFixed(1).replace('.', ','));

const CATEGORIES = [
  ['tout', 'Tout'],
  ['burger', 'Burgers'],
  ['pizza', 'Pizzas'],
  ['poulet', 'Poulet'],
  ['bowl', 'Bowls'],
  ['salade', 'Salades'],
  ['sandwich', 'Sandwichs'],
  ['plat', 'Plats chauds'],
  ['poisson', 'Poisson'],
  ['accompagnement', 'À côté'],
  ['petit-dejeuner', 'Petit déj'],
  ['dessert', 'Desserts'],
  ['boisson', 'Boissons'],
];

// Ce qui n'a pas sa place dans un echange de repas.
const EXCLU = new Set(['sauce']);
const mangeable = (p) => !EXCLU.has(p.categorie) && p.kcal > 0;

/* ── Rendu : budget ───────────────────────────────────────────────────── */

const $ = (id) => document.getElementById(id);

function rendreBudget() {
  const obj = objectifs(profil);
  const resteKcal = obj ? obj.kcal - jour.kcal : null;
  const resteProt = obj ? obj.prot - jour.prot : null;

  $('reste-kcal').textContent = resteKcal === null ? '—' : Math.max(0, resteKcal);
  $('reste-prot').textContent = resteProt === null ? '—' : Math.max(0, resteProt);

  if (obj) {
    $('bar-kcal').style.width = Math.min(100, (jour.kcal / obj.kcal) * 100) + '%';
    $('bar-prot').style.width = Math.min(100, (jour.prot / obj.prot) * 100) + '%';
    $('sub-kcal').textContent = `${jour.kcal} / ${obj.kcal} kcal mangées`;
    $('sub-prot').textContent = `${jour.prot} / ${obj.prot} g mangés`;
  } else {
    $('bar-kcal').style.width = '0%';
    $('bar-prot').style.width = '0%';
    $('sub-kcal').textContent = 'objectif non défini';
    $('sub-prot').textContent = 'objectif non défini';
  }
  $('in-kcal').value = jour.kcal || '';
  $('in-prot').value = jour.prot || '';
}

function reste() {
  const obj = objectifs(profil);
  if (!obj) return null;
  return { kcal: obj.kcal - jour.kcal, prot: obj.prot - jour.prot };
}

/* ── Le moteur de swap ────────────────────────────────────────────────── */

// Combien de calories il faut vraiment manger pour aller chercher 1 g de
// proteine dans la vraie vie, une fois le gras et les glucides comptes.
// Sert a arbitrer entre « j'economise des calories » et « je perds du muscle ».
const KCAL_PAR_G_PROT = 20;

function scoreSwap(depart, cible) {
  const kcalEconomisees = depart.kcal - cible.kcal;
  // Depart sans proteines publiees : on ne peut comparer que les calories, et
  // on prefere quand meme ce qui en apporte le plus pour le meme prix.
  if (!complet(depart)) return kcalEconomisees + cible.prot * KCAL_PAR_G_PROT * 0.5;
  const protPerdues = Math.max(0, depart.prot - cible.prot);
  return kcalEconomisees - protPerdues * KCAL_PAR_G_PROT;
}

function alternatives(p, { memeEnseigne, combien = 3 }) {
  const r = reste();
  return PRODUITS
    .filter(mangeable)
    .filter(complet)
    .filter((x) => x.id !== p.id)
    .filter((x) => (memeEnseigne ? x.enseigne === p.enseigne : x.enseigne !== p.enseigne))
    .filter((x) => x.kcal < p.kcal - 20)
    .map((x) => ({ produit: x, score: scoreSwap(p, x), rentre: r ? x.kcal <= r.kcal : null }))
    // Ce qui rentre dans la journee passe devant, puis le meilleur arbitrage.
    .sort((a, b) => (b.rentre === true) - (a.rentre === true) || b.score - a.score)
    .slice(0, combien);
}

/* ── Rendu : le swap ──────────────────────────────────────────────────── */

function ligneMacros(p) {
  if (!complet(p)) {
    return `<div class="macros">
      <span class="macro"><b>${Math.round(p.kcal)}</b> kcal</span>
      ${p.poids_g ? `<span class="macro">${Math.round(p.poids_g)} g</span>` : ''}
      <span class="macro partiel">${ENSEIGNES[p.enseigne].nom} ne publie que les calories</span>
    </div>`;
  }
  return `<div class="macros">
    <span class="macro"><b>${Math.round(p.kcal)}</b> kcal</span>
    <span class="macro"><b>${fmt(p.prot)}</b> g protéines</span>
    <span class="macro"><b>${fmt(p.gluc)}</b> g glucides</span>
    <span class="macro"><b>${fmt(p.lip)}</b> g lipides</span>
    ${p.poids_g ? `<span class="macro">${Math.round(p.poids_g)} g</span>` : ''}
  </div>`;
}

function pastille(cle) {
  const e = ENSEIGNES[cle];
  return `<span class="ens" style="--ens:${e.couleur}">${e.nom}</span>`;
}

function blocAlt(a, { depart, meilleur }) {
  const dk = Math.round(a.produit.kcal - depart.kcal);
  // Si le depart n'a pas de proteines publiees, on ne peut pas annoncer d'ecart.
  const dp = complet(depart) ? +(a.produit.prot - depart.prot).toFixed(1) : null;
  const classDp = dp === null ? 'flat' : dp > 0 ? 'good' : dp < 0 ? 'bad' : 'flat';
  const r = reste();
  // Quand on sait où il est, une alternative d'une autre enseigne annonce le
  // comptoir le plus proche : sinon « va chez Pokawa » ne veut rien dire.
  const pp = a.produit.enseigne !== depart.enseigne ? plusProche(a.produit.enseigne) : null;
  const loin = pp
    ? `<div class="fit loin">${pp.adresse.nom}, à ${distanceLisible(pp.metres)} d'ici</div>`
    : '';
  let fit = '';
  if (r) {
    fit = a.rentre
      ? `<div class="fit ok">✓ Ça rentre dans tes ${Math.max(0, Math.round(r.kcal))} kcal restantes</div>`
      : `<div class="fit no">✕ ${Math.round(a.produit.kcal - r.kcal)} kcal de trop pour aujourd'hui</div>`;
  }
  return `<div class="alt ${meilleur ? 'best' : ''}">
    <div class="alt-top">
      <div class="alt-nom">${a.produit.nom} ${pastille(a.produit.enseigne)}</div>
      <span class="alt-rang">${meilleur ? 'Le bon échange'
        : `${fmt(+densite(a.produit).toFixed(1))} g / 100 kcal`}</span>
    </div>
    <div class="deltas">
      <span class="delta good">${dk} kcal</span>
      <span class="delta ${classDp}">${dp === null
        ? `${fmt(a.produit.prot)} g protéines`
        : `${dp > 0 ? '+' : ''}${fmt(dp)} g protéines`}</span>
    </div>
    ${ligneMacros(a.produit)}
    ${fit}
    ${loin}
  </div>`;
}

function rendreSwap() {
  const box = $('resultats');
  if (!choisi) {
    box.innerHTML = `<div class="vide">
      Tape le nom d'un produit, ou touche une des suggestions au-dessus.
      Je compare avec les ${PRODUITS.filter(mangeable).length} produits de la base et je te
      sors ce qui te coûte le moins de calories pour le plus de protéines : d'abord
      au même comptoir, puis en changeant d'enseigne.
    </div>`;
    return;
  }

  const d = densite(choisi);
  let html = `<div class="depart">
    <span class="depart-lab">Tu allais prendre</span>
    <div class="depart-nom">${choisi.nom} ${pastille(choisi.enseigne)}</div>
    ${ligneMacros(choisi)}
    ${complet(choisi) ? `<div class="macros" style="margin-top:6px">
      <span class="macro">Rendement : <b>${d.toFixed(1).replace('.', ',')}</b> g de protéines pour 100 kcal</span>
    </div>` : ''}
  </div>`;

  const ici = alternatives(choisi, { memeEnseigne: true });
  const ailleurs = alternatives(choisi, { memeEnseigne: false });

  if (ici.length) {
    const gagne = ici[0].score > 0;
    html += `<span class="arrivee-lab">${gagne
      ? 'Au même comptoir, prends plutôt'
      : 'Au même comptoir, rien ne fait mieux sur le rendement. Mais pour manger plus léger'}</span>`;
    ici.forEach((a, i) => { html += blocAlt(a, { depart: choisi, meilleur: i === 0 && gagne }); });
  } else {
    html += `<span class="arrivee-lab">Au même comptoir</span>
      <div class="vide">Rien de plus léger chez ${ENSEIGNES[choisi.enseigne].nom}.
      Pour ce que tu voulais, c'est déjà le meilleur choix de la carte.</div>`;
  }

  if (ailleurs.length) {
    html += `<span class="arrivee-lab">En changeant d'enseigne</span>`;
    ailleurs.forEach((a, i) => {
      const mieuxQuIci = !ici.length || a.score > ici[0].score;
      html += blocAlt(a, { depart: choisi, meilleur: i === 0 && a.score > 0 && mieuxQuIci });
    });
  }

  box.innerHTML = html;
}

/* ── Rendu : classement ───────────────────────────────────────────────── */

function selectionEnseigne() {
  return PRODUITS.filter(mangeable).filter((p) => ou === 'toutes' || p.enseigne === ou);
}

function rendreClassement() {
  const r = reste();
  const liste = selectionEnseigne()
    .filter(complet)
    .filter((p) => filtre === 'tout' || p.categorie === filtre)
    .sort((a, b) => densite(b) - densite(a));

  $('nb-produits').textContent = liste.length;
  if (!liste.length && selectionEnseigne().length) {
    // Le classement se fait au rendement protéique. Une enseigne qui ne publie
    // que ses calories n'a rien à y faire, et le dire vaut mieux qu'une liste
    // vide sans explication.
    const nom = ou === 'toutes' ? 'Ces produits' : ENSEIGNES[ou].nom;
    $('classement').innerHTML = `<div class="vide">${nom} ne publie
      ${ou === 'toutes' ? 'pas' : 'que ses calories, pas'} ses protéines :
      il n'y a rien à classer au rendement protéique. Ses produits restent
      visibles sur la carte, avec leurs calories.</div>`;
    return;
  }
  $('classement').innerHTML = liste.map((p) => {
    const hors = r && p.kcal > r.kcal;
    return `<div class="ligne ${hors ? 'hors' : ''}" data-id="${p.id}">
      <div class="score">${densite(p).toFixed(1).replace('.', ',')}<small>g/100kcal</small></div>
      <div class="ligne-nom">${p.nom} ${pastille(p.enseigne)}</div>
      <div class="ligne-macros">${Math.round(p.kcal)} kcal · ${fmt(p.prot)} g P</div>
    </div>`;
  }).join('');

  $('classement').querySelectorAll('.ligne').forEach((el) => {
    el.addEventListener('click', () => {
      choisir(PRODUITS.find((p) => p.id === el.dataset.id));
      $('resultats').scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  });
}

function rendreFiltres() {
  const dispo = new Set(selectionEnseigne().map((p) => p.categorie));
  $('filtres').innerHTML = CATEGORIES
    .filter(([c]) => c === 'tout' || dispo.has(c))
    .map(([c, lab]) => `<button class="chip ${filtre === c ? 'on' : ''}" data-cat="${c}" type="button">${lab}</button>`)
    .join('');
  $('filtres').querySelectorAll('.chip').forEach((el) => {
    el.addEventListener('click', () => { filtre = el.dataset.cat; rendreFiltres(); rendreClassement(); });
  });
}

function rendreEnseignes() {
  const compte = {};
  PRODUITS.filter(mangeable).forEach((p) => { compte[p.enseigne] = (compte[p.enseigne] || 0) + 1; });
  const items = [['toutes', 'Toutes', null]]
    .concat(Object.keys(ENSEIGNES).map((k) => [k, ENSEIGNES[k].nom, ENSEIGNES[k].couleur]));
  $('enseignes').innerHTML = items.map(([k, nom, couleur]) => `
    <button class="chip ens-chip ${ou === k ? 'on' : ''}" data-ens="${k}" type="button"
      ${couleur ? `style="--ens:${couleur}"` : ''}>${nom}${k === 'toutes' ? '' : ` <small>${compte[k] || 0}</small>`}</button>`).join('');
  $('enseignes').querySelectorAll('.chip').forEach((el) => {
    el.addEventListener('click', () => {
      ou = el.dataset.ens;
      sauver('swap.ou', ou);
      if (filtre !== 'tout' && !selectionEnseigne().some((p) => p.categorie === filtre)) filtre = 'tout';
      rendreEnseignes(); rendreFiltres(); rendreClassement(); rendreTrouves(); rendreAutour();
    });
  });
}

/* ── Recherche ────────────────────────────────────────────────────────── */

const SUGGESTIONS = ['Big Mac', 'Whopper®', 'Colonel Original®', 'Poké Saumon', 'Caesar', 'Chicken Bowl'];

function rendreChips() {
  $('chips').innerHTML = SUGGESTIONS
    .filter((n) => PRODUITS.some((p) => p.nom === n))
    .map((n) => `<button class="chip ${choisi && choisi.nom === n ? 'on' : ''}" data-nom="${n}" type="button">${n}</button>`)
    .join('');
  $('chips').querySelectorAll('.chip').forEach((el) => {
    el.addEventListener('click', () => {
      $('recherche').value = '';
      rendreTrouves();
      choisir(PRODUITS.find((p) => p.nom === el.dataset.nom));
    });
  });
}

function rendreTrouves() {
  const q = sansAccent($('recherche').value.trim());
  const box = $('trouves');
  if (q.length < 2) { box.innerHTML = ''; box.hidden = true; return; }
  // Le nom exact d'abord, puis ce qui commence par la recherche, puis le
  // reste : taper « big mac » ne doit pas remonter le Big Mac Bacon en tete.
  const rang = (p) => {
    const n = sansAccent(p.nom);
    return n === q ? 0 : n.startsWith(q) ? 1 : 2;
  };
  const res = selectionEnseigne()
    .filter((p) => sansAccent(p.nom).includes(q))
    .sort((a, b) => rang(a) - rang(b) || densite(b) - densite(a))
    .slice(0, 8);
  box.hidden = false;
  box.innerHTML = res.length
    ? res.map((p) => `<button class="trouve" data-id="${p.id}" type="button">
         <span>${p.nom} ${pastille(p.enseigne)}</span>
         <small>${Math.round(p.kcal)} kcal${complet(p) ? ` · ${fmt(p.prot)} g P` : ' · protéines non publiées'}</small>
       </button>`).join('')
    : `<div class="vide">Rien sous ce nom. Un produit dont les macros ne sont pas
       publiées n'entre pas dans l'app : c'est la règle.</div>`;
  box.querySelectorAll('.trouve').forEach((el) => {
    el.addEventListener('click', () => {
      choisir(PRODUITS.find((p) => p.id === el.dataset.id));
      box.hidden = true;
    });
  });
}

function choisir(p) {
  if (!p) return;
  choisi = p;
  rendreChips();
  rendreSwap();
}

$('recherche').addEventListener('input', rendreTrouves);

/* ── Deja mange ───────────────────────────────────────────────────────── */

function majJour() {
  jour.kcal = Math.max(0, parseInt($('in-kcal').value || '0', 10));
  jour.prot = Math.max(0, parseInt($('in-prot').value || '0', 10));
  jour.date = aujourdhui();
  sauver(LS_JOUR, jour);
  rendreBudget();
  rendreSwap();
  rendreClassement();
}
$('in-kcal').addEventListener('change', majJour);
$('in-prot').addEventListener('change', majJour);
$('reset-jour').addEventListener('click', () => {
  jour = { date: aujourdhui(), kcal: 0, prot: 0 };
  sauver(LS_JOUR, jour);
  rendreBudget(); rendreSwap(); rendreClassement(); rendreAutour();
});

/* ── Feuille profil ───────────────────────────────────────────────────── */

function ouvrirProfil() {
  const p = profil || { sexe: 'h', age: 25, poids: 75, taille: 178, activite: 1.55, objectif: 'masse' };
  $('p-sexe').value = p.sexe;
  $('p-age').value = p.age;
  $('p-poids').value = p.poids;
  $('p-taille').value = p.taille;
  $('p-activite').value = p.activite;
  $('p-objectif').value = p.objectif;
  apercu();
  $('sheet-backdrop').hidden = false;
}

function lireFormulaire() {
  return {
    sexe: $('p-sexe').value,
    age: +$('p-age').value,
    poids: +$('p-poids').value,
    taille: +$('p-taille').value,
    activite: +$('p-activite').value,
    objectif: $('p-objectif').value,
  };
}

function apercu() {
  const o = objectifs(lireFormulaire());
  $('calc-preview').innerHTML = o
    ? `Ton objectif : <b>${o.kcal} kcal</b> et <b>${o.prot} g de protéines</b> par jour.`
    : 'Remplis les champs pour voir ton objectif.';
}

['p-sexe', 'p-age', 'p-poids', 'p-taille', 'p-activite', 'p-objectif']
  .forEach((id) => $(id).addEventListener('input', apercu));

$('open-profil').addEventListener('click', ouvrirProfil);
$('close-profil').addEventListener('click', () => { $('sheet-backdrop').hidden = true; });
$('sheet-backdrop').addEventListener('click', (e) => {
  if (e.target === $('sheet-backdrop')) $('sheet-backdrop').hidden = true;
});
$('save-profil').addEventListener('click', () => {
  profil = lireFormulaire();
  sauver(LS_PROFIL, profil);
  $('sheet-backdrop').hidden = true;
  rendreBudget(); rendreSwap(); rendreClassement(); rendreAutour();
});

/* ── Theme ────────────────────────────────────────────────────────────── */

const themeInit = charger('swap.theme', null)
  || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
document.documentElement.dataset.theme = themeInit;
$('theme-toggle').addEventListener('click', () => {
  const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  document.documentElement.dataset.theme = t;
  sauver('swap.theme', t);
});

/* ── Autour de toi ────────────────────────────────────── */

// Distance à vol d'oiseau. On n'annonce pas un temps de trajet calculé : dire
// « 7 min à pied » quand la Seine est entre les deux, ce serait une estimation,
// et ce projet n'en fait pas. Le chiffre est une distance directe, dite comme
// telle, et le lien ouvre le vrai itinéraire dans Maps.
function distanceM(a, b) {
  const R = 6371000;
  const r = Math.PI / 180;
  const dLat = (b.lat - a.lat) * r;
  const dLng = (b.lng - a.lng) * r;
  const h = Math.sin(dLat / 2) ** 2
    + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}

const MARCHE_M_MIN = 75;   // 4,5 km/h, l'allure de quelqu'un qui marche en ville

function distanceLisible(m) {
  const min = Math.max(1, Math.round(m / MARCHE_M_MIN));
  return m < 1000
    ? `${Math.round(m / 10) * 10} m, ${min} min à pied`
    : `${(m / 1000).toFixed(1).replace('.', ',')} km, ${min} min à pied`;
}

function plusProche(cle) {
  if (!position) return null;
  let best = null;
  (ADRESSES[cle] || []).forEach((ad) => {
    const metres = distanceM(position, ad);
    if (!best || metres < best.metres) best = { adresse: ad, metres };
  });
  return best;
}

// Ce qu'on propose ici, c'est un repas. Une boisson, un dessert, une sauce ou
// une barquette de frites ne sont pas une réponse à « je mange quoi ».
const PAS_UN_REPAS = new Set(['boisson', 'dessert', 'sauce', 'accompagnement']);
const KCAL_REPAS_MIN = 250;

// Beaucoup de cartes vendent le même plat en plusieurs tailles (Tenders x2, x5,
// x10). Les trois se ressemblent au classement et mangent toute la place : on
// ne garde que la meilleure version de chaque famille.
function famille(nom) {
  return sansAccent(nom)
    // « Reine (Medium, pâte fine) » et « Reine (Large, pâte fine) » sont la même
    // pizza en deux tailles : on n'en propose qu'une, celle qui tient dans ce
    // qui reste. La liste complète reste dans le classement.
    .replace(/\s*\([^)]*\)\s*$/, '')
    .replace(/\s*x\s*\d+\s*$/, '')
    .replace(/\s+\d+\s*(pieces?|morceaux?|parts?)\s*$/, '')
    .trim();
}

// D'abord ce qui rentre dans la journée, puis le meilleur rendement protéique.
function quoiPrendreIci(cle, combien) {
  const r = reste();
  const classe = (liste, parDensite) => liste
    .map((p) => ({ p, rentre: r ? p.kcal <= r.kcal : null }))
    .sort((x, y) => (y.rentre === true) - (x.rentre === true)
      || (parDensite ? densite(y.p) - densite(x.p) : x.p.kcal - y.p.kcal));

  const toute = PRODUITS.filter(mangeable).filter((p) => p.enseigne === cle);
  const avecProt = toute.filter(complet);
  // Une enseigne qui ne publie que ses calories ne peut pas être classée au
  // rendement protéique : il n'y a rien à classer. On montre alors sa carte du
  // moins cher au plus cher en calories, et chaque ligne dit que les protéines
  // manquent. Mieux vaut ça qu'un comptoir vide sur la carte.
  const carte = avecProt.length ? avecProt : toute;
  const repas = carte.filter((p) => !PAS_UN_REPAS.has(p.categorie) && p.kcal >= KCAL_REPAS_MIN);
  // Si l'enseigne ne vend rien d'assez consistant, on ne bloque pas : on reprend
  // sa carte telle qu'elle est, sans rien inventer.
  const retenus = classe(repas.length ? repas : carte, avecProt.length > 0);

  const vus = new Set();
  const sortie = [];
  retenus.forEach((item) => {
    const f = famille(item.p.nom);
    if (vus.has(f)) return;
    vus.add(f);
    sortie.push(item);
  });
  return sortie.slice(0, combien);
}

/* ── Géolocalisation en direct ─────────────────────────────── */

// On suit la position en continu tant que l'app est à l'écran : quand il marche,
// l'ordre des comptoirs change tout seul. Dès que l'app passe en arrière-plan on
// coupe le suivi, parce qu'un GPS laissé ouvert vide une batterie.

function surPosition(pos) {
  position = { lat: pos.coords.latitude, lng: pos.coords.longitude };
  precision = pos.coords.accuracy;
  corrections += 1;
  derniereMaj = Date.now();
  geoEtat = 'ok';
  rendreAutour();
  rendreSwap();
}

function surErreurGeo(err) {
  // Un timeout en cours de suivi n'efface pas la position déjà connue : on garde
  // le dernier relèvement et on le dit, plutôt que de vider l'écran.
  if (position && err.code === 3) return;
  arreterSuivi();
  geoEtat = err.code === 1 ? 'refuse' : 'echec';
  rendreAutour();
}

function suivre() {
  if (!navigator.geolocation) { geoEtat = 'absent'; rendreAutour(); return; }
  if (veille !== null) return;
  if (geoEtat !== 'ok') geoEtat = 'cherche';
  rendreAutour();
  // Marque le suivi comme lance avant l'appel : certains navigateurs delivrent
  // le premier relevement sans attendre, et le bandeau afficherait « en pause »
  // alors que le GPS tourne deja.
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

function demarrerGeo() {
  if (!navigator.geolocation) { geoEtat = 'absent'; rendreAutour(); return; }
  // Si l'autorisation est déjà donnée, on se met à suivre sans rien redemander.
  if (navigator.permissions && navigator.permissions.query) {
    navigator.permissions.query({ name: 'geolocation' })
      .then((p) => { if (p.state === 'granted') suivre(); })
      .catch(() => {});
  }
  rendreAutour();
}

// L'app n'est plus à l'écran : on rend le GPS. Elle revient : on le reprend.
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    arreterSuivi();
    majBandeau();
  } else if (geoEtat === 'ok' || geoEtat === 'cherche') {
    suivre();
  }
});

/* ── La preuve que ça tourne ────────────────────────────────── */

function texteDirect() {
  const age = derniereMaj === null ? null : Math.round((Date.now() - derniereMaj) / 1000);
  const bouts = [`<b>${veille !== null ? 'Position en direct' : 'Suivi en pause'}</b>`];
  if (precision !== null) bouts.push(`précision ${Math.round(precision)} m`);
  if (age !== null) {
    bouts.push(age < 2 ? "à l'instant"
      : age < 90 ? `relèvement il y a ${age} s`
        : `relèvement il y a ${Math.round(age / 60)} min`);
  }
  bouts.push(`${corrections} relèvement${corrections > 1 ? 's' : ''} depuis l'ouverture`);
  return bouts.join(' · ');
}

function majBandeau() {
  const el = document.querySelector('.geo-live-txt');
  if (el) el.innerHTML = texteDirect();
  const pt = document.querySelector('.geo-live .pulse');
  if (pt) pt.classList.toggle('off', veille === null);
  const bt = document.querySelector('[data-geo-stop]');
  if (bt) bt.textContent = veille !== null ? 'Arrêter' : 'Reprendre';
  // Le bouton « Recentrer » n'existe que quand la carte ne suit plus.
  const zone = document.querySelector('.geo-live');
  const dejaLa = document.querySelector('[data-geo-suivre]');
  if (zone && !suitAuto && !dejaLa) rendreAutour();
}

// Le « il y a X s » doit vieillir sous ses yeux : c'est ça qui prouve que le
// suivi tourne encore, et qui se fige tout de suite s'il s'arrête.
setInterval(() => { if (geoEtat === 'ok') majBandeau(); }, 1000);

/* ── La carte ─────────────────────────────────────────── */

function creerCarte() {
  if (carte || typeof L === 'undefined') return;
  carte = L.map('carte', { zoomControl: true }).setView([48.8566, 2.3522], 12);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
  }).addTo(carte);
  coucheComptoirs = L.layerGroup().addTo(carte);
  // Des qu il fait glisser la carte lui-meme, elle arrete de le suivre : c est
  // lui qui regarde ou il veut. Un bouton lui rend le suivi quand il le decide.
  carte.on('dragstart', () => { suitAuto = false; majBandeau(); });
  setTimeout(() => carte.invalidateSize(), 60);
}

function bulleComptoir(ad) {
  const picks = quoiPrendreIci(ad.enseigne, 3);
  return `<div class="bulle">
    <strong>${ad.nom}</strong>
    <small>${ad.adresse}${ad.metres === null ? '' : ` · ${distanceLisible(ad.metres)}`}</small>
    ${picks.map(({ p }) => `<span class="bulle-plat">${p.nom}
      <em>${Math.round(p.kcal)} kcal · ${fmt(p.prot)} g P</em></span>`).join('')}
    <a target="_blank" rel="noopener"
       href="https://www.google.com/maps/search/?api=1&query=${ad.lat},${ad.lng}">Itinéraire</a>
  </div>`;
}

function rendreCarte(lignes) {
  creerCarte();
  if (!carte) return;

  coucheComptoirs.clearLayers();
  lignes.forEach((ad) => {
    L.marker([ad.lat, ad.lng], {
      icon: L.divIcon({
        className: 'pin',
        html: `<i style="--ens:${ENSEIGNES[ad.enseigne].couleur}"></i>`,
        iconSize: [14, 14], iconAnchor: [7, 7],
      }),
      title: ad.nom,
    }).bindPopup(bulleComptoir(ad)).addTo(coucheComptoirs);
  });

  if (!position) return;

  // Le point bleu, et le cercle qui dit honnêtement ce que le GPS sait : avec une
  // précision de 300 m, prétendre qu'on est sur le trottoir serait faux.
  const ici = [position.lat, position.lng];
  if (marqueurMoi) {
    marqueurMoi.setLatLng(ici);
    cercleMoi.setLatLng(ici).setRadius(precision || 0);
  } else {
    marqueurMoi = L.marker(ici, {
      icon: L.divIcon({ className: 'moi', html: '<i></i>', iconSize: [18, 18], iconAnchor: [9, 9] }),
      zIndexOffset: 1000,
    }).addTo(carte);
    cercleMoi = L.circle(ici, {
      radius: precision || 0, color: '#5B6CFF', weight: 1,
      fillColor: '#5B6CFF', fillOpacity: 0.12,
    }).addTo(carte);
  }

  // Tant qu'il n'a pas pris la carte en main, elle le suit : quand il marche, le
  // point doit rester à l'écran, sinon la carte ne sert plus à rien.
  if (suitAuto) {
    carte.setView(ici, carteCentree ? carte.getZoom() : 15);
    carteCentree = true;
  }
}

/* ── Rendu : les comptoirs autour ───────────────────────────── */

function carteResto(ad) {
  const picks = quoiPrendreIci(ad.enseigne, 4);
  const r = reste();
  const rentre = picks.length && picks[0].rentre;
  const cle = `${ad.enseigne}|${ad.lat}|${ad.lng}`;
  return `<details class="resto" data-cle="${cle}">
    <summary class="resto-top">
      <span class="resto-nom">${ad.nom} ${pastille(ad.enseigne)}</span>
      <span class="resto-dist">${ad.metres === null
        ? `${ad.cp || ''} ${ad.ville || ''}`.trim() || 'Paris'
        : distanceLisible(ad.metres)}</span>
    </summary>
    <div class="resto-corps">
      <small class="resto-adr">${ad.adresse}${ad.cp ? `, ${ad.cp} ${ad.ville || ''}` : ''}</small>
      <div class="resto-plats">${picks.map(({ p, rentre: ok }) => `
        <div class="plat ${ok === false ? 'hors' : ''}" data-id="${p.id}">
          <span class="plat-nom">${p.nom}</span>
          <span class="plat-mac">${Math.round(p.kcal)} kcal · ${complet(p)
            ? `${fmt(p.prot)} g P` : 'protéines non publiées'}</span>
        </div>`).join('')}</div>
      ${r ? `<div class="fit ${rentre ? 'ok' : 'no'}">${rentre
        ? `Le meilleur d'ici rentre dans tes ${Math.max(0, Math.round(r.kcal))} kcal restantes`
        : `Rien ici ne rentre dans tes ${Math.max(0, Math.round(r.kcal))} kcal restantes`}</div>` : ''}
      <a class="resto-go" target="_blank" rel="noopener"
         href="https://www.google.com/maps/search/?api=1&query=${ad.lat},${ad.lng}">Ouvrir l'itinéraire</a>
    </div>
  </details>`;
}

function avertissementHttps() {
  // Sans HTTPS, aucun navigateur ne donne la position, sauf sur localhost. Mieux
  // vaut le dire ici que le laisser chercher pourquoi ça ne marche pas.
  if (window.isSecureContext) return '';
  return `<div class="geo-note alerte">Cette page n'est pas en HTTPS. Le navigateur
    refusera la position partout sauf en localhost : pour l'essayer sur ton
    téléphone, il faut d'abord la mettre en ligne.</div>`;
}

function blocGeo(lignes) {
  if (geoEtat === 'ok') {
    const proche = lignes[0];
    const loin = proche && proche.metres > 5000
      ? `<div class="geo-note">Le comptoir le plus proche est à
         ${distanceLisible(proche.metres)}. Swap ne connaît que l'Île-de-France pour
         l'instant : la liste reste classée du plus proche au plus loin.</div>`
      : '';
    return `<div class="geo-live">
        <span class="pulse ${veille === null ? 'off' : ''}"></span>
        <span class="geo-live-txt">${texteDirect()}</span>
        ${suitAuto ? '' : '<button class="chip" data-geo-suivre type="button">Recentrer</button>'}
        <button class="chip" data-geo-stop type="button">${
          veille !== null ? 'Arrêter' : 'Reprendre'}</button>
      </div>${loin}`;
  }
  if (geoEtat === 'cherche') {
    return '<div class="geo-note">Je cherche où tu es… laisse-lui quelques secondes,'
      + ' le premier relèvement est toujours le plus long.</div>' + avertissementHttps();
  }
  const msg = {
    refuse: 'Tu as refusé la position. La liste ci-dessous part de Paris. Pour revenir'
      + ' dessus, il faut réautoriser le site dans les réglages du navigateur.',
    echec: "Je n'arrive pas à avoir ta position. La liste ci-dessous part de Paris.",
    absent: 'Ton navigateur ne donne pas la position. La liste ci-dessous part de Paris.',
    repos: '',
  }[geoEtat] || '';
  return `<div class="geo-ask">
    <button class="btn-primary geo-btn" data-geo type="button">Me localiser</button>
    ${msg ? `<span class="geo-note">${msg}</span>` : ''}
  </div>${avertissementHttps()}`;
}

function manquantes() {
  const sans = Object.keys(ENSEIGNES)
    .filter((k) => !(ADRESSES[k] || []).length)
    .filter((k) => ou === 'toutes' || k === ou)
    .map((k) => ENSEIGNES[k].nom);
  if (!sans.length) return '';
  return `<div class="vide">Pas d'adresses pour ${sans.join(' ni ')} : leur site
    bloque la lecture automatique de la liste des restaurants. Leurs macros, elles,
    sont bien dans l'app.</div>`;
}

function rendreAutour() {
  const lignes = [];
  Object.keys(ADRESSES).forEach((cle) => {
    if (ou !== 'toutes' && cle !== ou) return;
    (ADRESSES[cle] || []).forEach((ad) => lignes.push(Object.assign({}, ad, {
      enseigne: cle,
      metres: position ? distanceM(position, ad) : null,
    })));
  });

  if (position) {
    lignes.sort((x, y) => x.metres - y.metres);
  } else {
    // Sans position : Paris intra-muros d'abord. Quand le code postal n'est pas
    // publié (Cojean), on se rabat sur les coordonnées ; c'est de la géographie,
    // pas une estimation de donnée nutritionnelle.
    const dedans = (x) => ((x.cp || '').startsWith('75')
      || (!x.cp && x.lat > 48.8155 && x.lat < 48.9022 && x.lng > 2.224 && x.lng < 2.47));
    lignes.sort((x, y) => (dedans(y) - dedans(x))
      || (x.cp || '').localeCompare(y.cp || '')
      || x.nom.localeCompare(y.nom, 'fr'));
  }

  $('autour-sub').textContent = position
    ? `${lignes.length} comptoirs où les macros sont connues, du plus proche au plus loin. Touche-en un pour voir quoi y prendre.`
    : `${lignes.length} comptoirs en Île-de-France où les macros sont connues. Donne-moi ta position et je les classe par distance.`;

  $('geo').innerHTML = blocGeo(lignes);
  const btn = $('geo').querySelector('[data-geo]');
  if (btn) btn.addEventListener('click', suivre);
  const rec = $('geo').querySelector('[data-geo-suivre]');
  if (rec) rec.addEventListener('click', () => {
    suitAuto = true;
    if (position) carte.setView([position.lat, position.lng], Math.max(15, carte.getZoom()));
    rendreAutour();
  });
  const stop = $('geo').querySelector('[data-geo-stop]');
  if (stop) stop.addEventListener('click', () => {
    if (veille !== null) { arreterSuivi(); majBandeau(); } else { suivre(); }
  });

  // Le suivi redessine la liste à chaque relèvement : les fiches dépliées
  // doivent rester dépliées, sinon ça se referme sous les doigts.
  const ouvertes = new Set([...$('autour').querySelectorAll('.resto[open]')]
    .map((el) => el.dataset.cle));

  const montres = lignes.slice(0, combienAutour);
  const encore = lignes.length - montres.length;
  $('autour').innerHTML = montres.map(carteResto).join('')
    + (encore > 0
      ? `<button class="chip plus" id="plus-autour" type="button">Voir ${Math.min(8, encore)} de plus, sur ${lignes.length}</button>`
      : '')
    + manquantes();

  $('autour').querySelectorAll('.resto').forEach((el) => {
    if (ouvertes.has(el.dataset.cle)) el.open = true;
  });

  const plus = $('plus-autour');
  if (plus) plus.addEventListener('click', () => { combienAutour += 8; rendreAutour(); });

  rendreCarte(lignes);

  $('autour').querySelectorAll('.plat').forEach((el) => {
    el.addEventListener('click', () => {
      choisir(PRODUITS.find((p) => p.id === el.dataset.id));
      $('resultats').scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  });
}

/* ── Sans reseau ─────────────────────────────────────────── */

// Le GPS n a pas besoin d internet, il parle aux satellites. Les macros et les
// adresses sont deja dans le telephone. Seul le fond de carte vient du reseau :
// on le dit, plutot que de laisser croire a une panne.
function rendreReseau() {
  const el = $('horsligne');
  if (!el) return;
  el.hidden = navigator.onLine;
  el.innerHTML = navigator.onLine ? '' : `Pas de connexion. Les macros, les adresses,
    les distances et le GPS marchent quand même : tout est déjà dans le téléphone.
    Seul le fond de carte manquera là où tu n'es jamais allé.`;
}

addEventListener('online', rendreReseau);
addEventListener('offline', rendreReseau);

// Le service worker garde l app et ses donnees dans le telephone.
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('sw.js').catch(() => {});
}

/* ── Pied : sources ───────────────────────────────────────────────────── */

$('footer-src').innerHTML = Object.keys(SOURCES).map((k) => {
  const s = SOURCES[k];
  const n = PRODUITS.filter((p) => p.enseigne === k).length;
  return `<div class="src">
    <strong>${s.enseigne}</strong> · ${n} produits · niveau <em>${s.niveau}</em><br />
    ${s.document}. Contrôle : ${s.controle}. Relevé le ${s.verifie_le}.
  </div>`;
}).join('');

/* ── Demarrage ────────────────────────────────────────────────────────── */

rendreBudget();
rendreEnseignes();
rendreChips();
rendreSwap();
rendreFiltres();
rendreClassement();
rendreAutour();
rendreReseau();
demarrerGeo();
if (!profil) ouvrirProfil();
