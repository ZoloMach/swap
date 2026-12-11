/* Service worker de Swap.

   Le but : que l'app s'ouvre et serve à quelque chose sans réseau du tout.
   Les macros, les 110 adresses, les distances et le moteur de swap sont déjà
   dans le téléphone une fois la page visitée — rien de tout ça n'a besoin
   d'internet. Le GPS non plus : il parle aux satellites, pas au réseau.

   La seule chose qui a vraiment besoin d'une connexion, c'est le fond de carte,
   parce que les tuiles viennent d'OpenStreetMap. On garde les dernières vues,
   donc le quartier où tu étais hier s'affiche encore hors ligne, mais un
   quartier jamais ouvert restera gris. On ne prétend pas le contraire.

   Pour publier une mise à jour : changer VERSION, sinon les anciens fichiers
   resteront servis depuis le cache.
*/

const VERSION = 'swap-2026-12-11-4';
const COQUILLE = `${VERSION}-coquille`;
const TUILES = `${VERSION}-tuiles`;
const MAX_TUILES = 400;

// Tout ce qu'il faut pour que l'app démarre sans réseau.
const FICHIERS = [
  './',
  './index.html',
  './app.css',
  './app.js',
  './data.js',
  './polices.css',
  './manifest.json',
  './vendor/leaflet.js',
  './vendor/leaflet.css',
  './polices/plus-jakarta-sans-latin.woff2',
  './polices/plus-jakarta-sans-latin-ext.woff2',
  './polices/sora-latin.woff2',
  './polices/sora-latin-ext.woff2',
  './icones/icone-180.png',
  './icones/icone-192.png',
  './icones/icone-512.png',
  // Les logos des enseignes : sans eux, une liste hors ligne n'a plus de visages.
  './logos/briochedoree.ico',
  './logos/burgerking.ico',
  './logos/classcroute.ico',
  './logos/cojean.ico',
  './logos/dayz.png',
  './logos/dominos.svg',
  './logos/exki.ico',
  './logos/fiveguys.svg',
  './logos/kfc.ico',
  './logos/liife.png',
  './logos/mcdonalds.png',
  './logos/miecaline.png',
  './logos/paul.ico',
  './logos/pokawa.webp',
  './logos/pommedepain.svg',
  './logos/pret.svg',
  './logos/quick.webp',
  './logos/starbucks.svg',
  './logos/subway.png',
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(COQUILLE)
      // addAll échoue en bloc si un seul fichier manque : on les prend un par un
      // pour qu'un oubli ne prive pas l'app de tout le reste.
      // cache: 'reload' : on veut les fichiers du serveur, pas la copie que le
      // navigateur garde de la version précédente — sinon une nouvelle version
      // peut s'installer avec les anciennes données.
      .then((c) => Promise.all(FICHIERS.map(
        (f) => c.add(new Request(f, { cache: 'reload' })).catch(() => null),
      )))
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((cles) => Promise.all(
        cles.filter((k) => !k.startsWith(VERSION)).map((k) => caches.delete(k)),
      ))
      .then(() => self.clients.claim()),
  );
});

// Le cache des tuiles ne doit pas grossir indéfiniment sur le téléphone.
async function tailler(nom, maxi) {
  const c = await caches.open(nom);
  const cles = await c.keys();
  if (cles.length <= maxi) return;
  await Promise.all(cles.slice(0, cles.length - maxi).map((k) => c.delete(k)));
}

async function tuile(requete) {
  const c = await caches.open(TUILES);
  const gardee = await c.match(requete);
  if (gardee) return gardee;
  try {
    const reponse = await fetch(requete);
    if (reponse && (reponse.ok || reponse.type === 'opaque')) {
      c.put(requete, reponse.clone());
      tailler(TUILES, MAX_TUILES);
    }
    return reponse;
  } catch (err) {
    // Hors ligne et jamais vue : Leaflet affichera un trou, c'est honnête.
    return new Response('', { status: 504, statusText: 'tuile indisponible' });
  }
}

// Pour nos propres fichiers : on sert le cache tout de suite, et on rafraîchit
// derrière. L'app s'ouvre instantanément, et la version suivante sera à jour.
async function coquille(requete) {
  const c = await caches.open(COQUILLE);
  const gardee = await c.match(requete, { ignoreSearch: true });
  const reseau = fetch(requete)
    .then((reponse) => {
      if (reponse && reponse.ok) c.put(requete, reponse.clone());
      return reponse;
    })
    .catch(() => null);
  if (gardee) return gardee;
  const frais = await reseau;
  if (frais) return frais;
  // Une navigation sans réseau et sans cache exact retombe sur la page d'accueil.
  if (requete.mode === 'navigate') {
    const accueil = await c.match('./index.html');
    if (accueil) return accueil;
  }
  return new Response('Hors ligne', { status: 503 });
}

self.addEventListener('fetch', (e) => {
  const { request } = e;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);

  if (url.hostname.endsWith('openstreetmap.org')) {
    e.respondWith(tuile(request));
    return;
  }
  if (url.origin === self.location.origin) {
    e.respondWith(coquille(request));
  }
});
