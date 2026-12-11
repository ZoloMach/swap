/* ── Le contrôle qui tourne avant chaque mise en ligne ─────────────────────
   Écrit le 11 décembre 2026, après le bug Domino's.

   Ce bug-là était invisible : rien ne plantait, rien ne manquait dans le
   fichier, les 177 produits de Domino's étaient bien là avec leurs chiffres
   justes. Simplement, l'app ne proposait aucune pizza — parce que les cinq
   sauces étaient classées « plat » et passaient devant, et parce qu'on
   cherchait les plats les plus protéinés de toute la carte sans regarder le
   budget. Il a fallu que Michel teste à froid pour le voir.

   Ce contrôle rejoue la mécanique de composition, enseigne par enseigne,
   budget par budget, et refuse de laisser passer ce qui ne tient pas debout.

       node outils/controle.mjs

   Il sort 0 si tout va bien, 1 sinon. À lancer avant chaque déploiement,
   APRÈS build-data.py et AVANT de toucher à la version du service worker.
   ──────────────────────────────────────────────────────────────────────── */

import { PRODUITS, ENSEIGNES } from '../data.js';

/* Cette liste DOIT rester identique à celle de app.js (constante PLATS).
   Si tu ajoutes une catégorie là-bas, ajoute-la ici — et c'est justement le
   fait de devoir le faire aux deux endroits qui empêche une catégorie
   inconnue de devenir un plat principal sans que personne l'ait décidé. */
const PLATS = new Set(['sandwich', 'salade', 'bowl', 'burger', 'poulet', 'poisson',
                       'plat', 'pizza', 'petit-dejeuner', 'boulangerie']);
const CATEGORIES = new Set([...PLATS, 'boisson', 'dessert', 'accompagnement', 'sauce', 'autre']);

const BUDGETS = [500, 800, 1200, 2000];
const PLANCHER = (R) => Math.min(R * 0.35, 350);

const MANGER = /sandwich|wrap|burger|poulet|chicken|nugget|wings|salade|pizza|croissant|tarte|sundae|muffin|cookie|brownie|donut|bagel|panini|croque|quiche|lasagne|bowl|pok|frite|potatoes|steak|boeuf|jambon|pasta|risotto|soupe|gaufre|crepe|galette|brioche|baguette|oeuf|saumon|thon|crevette|kebab|tacos/i;
const BOIRE = /\d+\s*cl\b|coca|pepsi|fanta|sprite|orangina|oasis|lipton|vittel|perrier|badoit|evian|volvic|\bjus\b|smoothie|kombucha|shake\b|caf[eé]|latte|cappuccino|espresso|americano|\bth[eé]\b|infusion|boisson|tropicana|fuze|red bull|monster|\beau\b|limonade|frappuccino|\bsoda\b|nectar|mocha|moka|viennois|\((?:tall|grande|venti|grand)\)/i;
const SAUCE_DITE = /^\s*(la |le |les )?sauce\b|\bsauce cup\b|vinaigrette|\bketchup\b|\bmayonnaise\b|\bdip\b/i;

const graves = [];
const tiedes = [];
const grave = (quoi, ou) => graves.push(`${quoi}  —  ${ou}`);
const tiede = (quoi, ou) => tiedes.push(`${quoi}  —  ${ou}`);

/* ── 1. chaque produit est rangé dans une catégorie qui existe ─────────── */
for (const p of PRODUITS) {
  if (!CATEGORIES.has(p.categorie)) {
    grave(`catégorie inconnue « ${p.categorie} »`, `${p.enseigne} / ${p.nom}`);
  }
  if (p.categorie === 'sauce' && !SAUCE_DITE.test(p.nom)) {
    grave('rangé en sauce, mais son nom ne dit pas sauce', `${p.enseigne} / ${p.nom}`);
  }
  // Un nom peut porter les deux signaux (« Sundae Oasis Tropical ») : celui
  // qui ouvre le nom gagne, exactement comme dans build-data.py.
  const m = MANGER.exec(p.nom);
  const boit = BOIRE.test(p.nom);
  if (p.categorie === 'boisson' && m && (!boit || m.index <= 12)
      && !/shake|smoothie|frapp|latte|mocha/i.test(p.nom)) {
    grave('rangé en boisson, mais ça se mange', `${p.enseigne} / ${p.nom}`);
  }
  if (!p.lot && p.categorie !== 'pizza' && p.kcal >= 1500) {
    grave(`${p.kcal} kcal pour une portion, et pas marqué comme lot`, `${p.enseigne} / ${p.nom}`);
  }
}

/* ── 2. le bug Domino's : y a-t-il de quoi composer, enseigne par enseigne ?
   C'est LE contrôle. Pour chaque enseigne et chaque budget réaliste, on
   vérifie qu'il reste de vrais plats une fois le budget appliqué — et que
   les plats les plus protéinés qu'on va proposer en tête tiennent dedans. */
const enseignes = [...new Set(PRODUITS.map((p) => p.enseigne))];
const lignes = [];

for (const cle of enseignes) {
  const tout = PRODUITS.filter((p) => p.enseigne === cle && !p.lot && !p.composant);
  const principaux = tout.filter((p) => PLATS.has(p.categorie));
  const nom = (ENSEIGNES[cle] || {}).nom || cle;

  if (!principaux.length) {
    grave('aucun plat principal dans toute la carte', nom);
    continue;
  }
  const couverture = [];
  for (const R of BUDGETS) {
    const tiennent = principaux.filter((p) => p.kcal <= R && p.kcal >= PLANCHER(R));
    couverture.push(`${R}:${tiennent.length}`);
    // Le plus petit plat de la carte dépasse-t-il tous les budgets courants ?
    if (!tiennent.length && R >= 1200) {
      const mini = Math.min(...principaux.map((p) => p.kcal));
      grave(`aucun plat entre ${Math.round(PLANCHER(R))} et ${R} kcal`
            + ` (le plus léger fait ${mini} kcal)`, nom);
    }
    // Les plats qu'on met en tête sont les plus protéinés QUI TIENNENT.
    // Si cette liste est vide alors que des plats tiennent, c'est le bug.
    const forts = tiennent.filter((p) => p.prot != null);
    if (tiennent.length && !forts.length && R === 2000) {
      tiede(`aucun plat avec protéines publiées sous ${R} kcal`, nom);
    }
  }
  // Une carte où presque tout est hors budget n'est pas utilisable.
  const sous800 = principaux.filter((p) => p.kcal <= 800).length;
  if (sous800 === 0) {
    grave('rien à moins de 800 kcal : un déjeuner normal est impossible', nom);
  } else if (sous800 < 3 && principaux.length > 20) {
    tiede(`seulement ${sous800} plats sous 800 kcal sur ${principaux.length}`, nom);
  }
  lignes.push(`  ${nom.padEnd(16)} ${String(principaux.length).padStart(4)} plats   ${couverture.join('  ')}`);
}

/* ── 3. ce qu'on sait manquer, pour que ça reste sous les yeux ─────────── */
for (const cle of enseignes) {
  const tout = PRODUITS.filter((p) => p.enseigne === cle);
  const avecProt = tout.filter((p) => p.prot != null).length;
  if (avecProt === 0) {
    // L'app le dit honnêtement (« protéines non publiées ») et compose quand
    // même : c'est un trou de source, pas une recommandation fausse. Ça reste
    // écrit en gros à chaque contrôle, pour que ça ne s'oublie pas.
    tiede(`${tout.length} produits et pas une seule protéine publiée`,
          (ENSEIGNES[cle] || {}).nom || cle);
  }
}

/* ── le verdict ───────────────────────────────────────────────────────── */
console.log('\nplats principaux par enseigne, et combien tiennent par budget :');
console.log(lignes.sort().join('\n'));

if (tiedes.length) {
  console.log(`\n${tiedes.length} chose(s) à surveiller :`);
  tiedes.forEach((t) => console.log('  · ' + t));
}
if (graves.length) {
  console.log(`\n${graves.length} PROBLÈME(S) QUI CASSENT LES RECOMMANDATIONS :`);
  graves.forEach((g) => console.log('  ✗ ' + g));
  console.log('\nNe mets pas en ligne tant que ce n\'est pas réglé.\n');
  process.exit(1);
}
console.log('\nTout est bon. Les ' + enseignes.length + ' enseignes peuvent composer un repas.\n');
