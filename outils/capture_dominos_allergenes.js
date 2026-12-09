// Domino's - relever les allergenes depuis l'API de commande.
//
// Leur page << guide nutritionnel >> ne publie que des lettres Nutri-Score.
// Les allergenes, eux, sont dans l'app de commande, comme les calories : ils
// arrivent par l'API GraphQL olo-graph.dominos.fr, requete << product >>.
//
// A executer dans la console de la page du menu, apres avoir choisi un
// magasin. Le script :
//   1. relit le catalogue que l'app range dans localStorage.menuItems,
//      compresse en lz-string (d'ou la fonction decomp ci-dessous) ;
//   2. demande les allergenes de chacun des produits, un par un ;
//   3. verifie deux choses avant de rendre la main : que le champ
//      levels[].value ne vaut que << Contains >> (pas de traces ni de
//      << peut contenir >> a ecarter), et que dimensionSets est vide partout
//      (la liste vaut alors pour toutes les tailles et toutes les pates) ;
//   4. recopie le resultat dans le presse-papier, a coller dans
//      sources/brut/dominos-allergenes.json.
//
// Le numero du magasin se lit dans n'importe quelle requete sendFosEvent de
// l'app (champ store.storeNumber). 31923 = Domino's Paris 2.

const MAGASIN = 31923;

function decomp(resetValue, getNextValue) {
  const dictionary = []; let enlargeIn = 4, dictSize = 4, numBits = 3, entry = '', result = [];
  let data = { val: getNextValue(0), position: resetValue, index: 1 };
  for (let i = 0; i < 3; i++) dictionary[i] = i;
  let bits = 0, maxpower = 4, power = 1;
  const lis = (n) => { let b = 0, mp = Math.pow(2, n), p = 1;
    while (p != mp) { const resb = data.val & data.position; data.position >>= 1;
      if (data.position == 0) { data.position = resetValue; data.val = getNextValue(data.index++); }
      b |= (resb > 0 ? 1 : 0) * p; p <<= 1; } return b; };
  bits = lis(2);
  let c;
  if (bits === 0) c = String.fromCharCode(lis(8));
  else if (bits === 1) c = String.fromCharCode(lis(16));
  else return '';
  dictionary[3] = c; let w = c; result.push(c);
  while (true) {
    let cc = lis(numBits);
    if (cc === 0) { dictionary[dictSize++] = String.fromCharCode(lis(8)); cc = dictSize - 1; enlargeIn--; }
    else if (cc === 1) { dictionary[dictSize++] = String.fromCharCode(lis(16)); cc = dictSize - 1; enlargeIn--; }
    else if (cc === 2) return result.join('');
    if (enlargeIn == 0) { enlargeIn = Math.pow(2, numBits); numBits++; }
    if (dictionary[cc]) entry = dictionary[cc];
    else if (cc === dictSize) entry = w + w.charAt(0);
    else return null;
    result.push(entry);
    dictionary[dictSize++] = w + entry.charAt(0); enlargeIn--; w = entry;
    if (enlargeIn == 0) { enlargeIn = Math.pow(2, numBits); numBits++; }
  }
}

const REQUETE = `query product($productCode: String!, $storeNo: Int!, $serviceMethod: ServiceMethodEnum!) {
  product(productCode: $productCode, storeNo: $storeNo, serviceMethod: $serviceMethod) {
    code
    allergens {
      code
      levels {
        value
        dimensionSets {
          ... on SizeBaseDimensionSet { size base type }
          ... on SizeDimensionSet { size type }
          ... on BaseDimensionSet { base type }
          ... on NonDimensional { type }
        }
      }
    }
  }
}`;

const ENTETES = { 'content-type': 'application/json', 'dpe-application': 'DesktopWeb',
  'dpe-application-version': '1.0', 'dpe-version': '1.0', 'dpe-language': 'fr',
  'dpe-country': 'FR', 'dpe-env': 'Green' };

async function allergenes(code) {
  const r = await fetch('https://olo-graph.dominos.fr/graphql', { method: 'POST',
    headers: ENTETES, body: JSON.stringify({ operationName: 'product',
      variables: { productCode: code, storeNo: MAGASIN, serviceMethod: 'Pickup' },
      query: REQUETE }) });
  const j = await r.json();
  return (j.data && j.data.product && j.data.product.allergens) || [];
}

(async () => {
  const menu = JSON.parse(decomp(16384, (i) => localStorage.getItem('menuItems').charCodeAt(i) - 32));
  const produits = {}; const niveaux = new Set(); let dimensionnes = 0;
  for (const code of Object.keys(menu)) {
    const a = await allergenes(code);
    for (const x of a) for (const l of (x.levels || [])) {
      niveaux.add(l.value);
      if (l.dimensionSets && l.dimensionSets.length) dimensionnes++;
    }
    produits[code] = { nom: (menu[code].media || {}).name || null,
                       allergenes: a.map(x => x.code).sort() };
  }
  const seulementContains = niveaux.size === 1 && niveaux.has('Contains');
  if (!seulementContains || dimensionnes) {
    console.error('ARRET : le catalogue ne ressemble plus a ce qu\'on sait de lui.',
                  { niveaux: [...niveaux], dimensionnes });
    console.error('Relire le parseur avant de publier : un niveau autre que '
                  + '<< Contains >> peut etre une trace, et une liste rattachee a '
                  + 'une taille ne vaut pas pour les autres.');
    return;
  }
  const doc = { source: "API de commande de Domino's, olo-graph.dominos.fr/graphql, "
                        + "requete product, magasin " + MAGASIN + ", a emporter",
                releve_le: new Date().toISOString().slice(0, 10),
                capture: 'capture_dominos_allergenes.js, a executer dans la page du menu',
                produits };
  copy(JSON.stringify(doc, null, 1));
  console.log(Object.keys(produits).length + ' produits releves, copies dans le presse-papier.');
})();
