"""Front-end avancé · 2 : outillage."""
from fk import *

VF = {"index.html": '<!doctype html><title>x</title><div id="app"></div><script type="module" src="/main.js"></script>',
      "outils.js": 'export const prix = (n) => n.toFixed(2) + " MAD";\nexport const jamaisUtilise = () => "TEXTE-INUTILE ".repeat(400);\n',
      "carte.js": 'export const carte = () => "une carte " + "géographique ".repeat(3);\n'}
S = Session("front-end-avance", "c02-outillage-et-monorepo", "L’outillage : construire, vérifier, partager",
            "Vite, modules, lint, formatage, monorepo et publication d’un paquet", part="Structurer")

S.section("« Chez moi, ça marche »",
    lead("Deux développeurs, deux versions de Node, deux styles de code, une construction de quatre minutes. L’outillage n’est pas un détail : c’est ce que l’équipe vit cent fois par jour.")
    + tbl(["Étape", "Outils actuels", "On croise encore"], [["servir et construire", "Vite, Turbopack, Rspack", "webpack, Create React App (abandonné)"], ["transformer", "Oxc, SWC, esbuild", "Babel"], ["vérifier les types", "TypeScript 7", "TypeScript 5, 6"], ["règles", "ESLint, Biome, Oxlint", "TSLint"], ["mise en forme", "Prettier, Biome, Oxfmt", ""], ["paquets", "pnpm, npm, Bun", "Yarn 1"]])
    + goals(["comprendre ce que fait un empaqueteur ;", "faire respecter des règles sans débat ;", "organiser un monorepo ;", "publier un paquet propre."]))

S.chapter("Construire", "De cent fichiers à trois")
S.section("Ce que Vite produit", shell("""
vite build --logLevel warn
for f in dist/assets/*.js; do echo "$(basename $f | sed -E 's/-[^.]{8}/-xxxxxxxx/')  $(grep -c TEXTE-INUTILE $f) mention(s) du code inutile"; done
echo "extrait : $(grep -oE 'document.querySelector\\(.#app.\\).textContent=[^,]*' dist/assets/index-*.js)"
""", "vite-build.sh", files={**VF, "main.js": 'import { prix } from "./outils.js";\ndocument.querySelector("#app").textContent = prix(90);\ndocument.addEventListener("click", async () => alert((await import("./carte.js")).carte()));\n'}, size="xs", montre="""
# main.js
#   import { prix } from "./outils.js";                       outils.js exporte aussi une fonction jamais utilisée
#   document.querySelector("#app").textContent = prix(90);
#   document.addEventListener("click", async () => alert((await import("./carte.js")).carte()));
npx vite build
""") + tbl(["Opération", "Effet"], [["secouer l’arbre", "le code jamais importé disparaît"], ["découper", "<code>import()</code> crée un fichier chargé à la demande"], ["empreinte dans le nom", "un cache d’un an sans risque : nouveau contenu, nouveau nom"], ["réduire", "noms courts, espaces retirés"]]) + co("info", "En développement", "Vite sert vos fichiers presque tels quels, et ne remplace que le module modifié, en gardant l’état de la page."))
S.section("Pourquoi mon fichier pèse 900 ko ?", tbl(["Cause", "Remède"], [["bibliothèque de dates ou d’icônes entière", "importer le morceau utile"], ["fichier « baril » qui réexporte tout", "importer depuis le fichier précis"], ["paquet au vieux format CommonJS", "chercher une version ESM"], ["éditeur ou carte chargés sur chaque page", "<code>import()</code> au moment utile"], ["deux versions du même paquet", "<code>pnpm why</code>, puis aligner"]]) + co("tip", "Un budget dans la CI", "« La page d’accueil ne dépasse pas 150 ko compressés. » <code>size-limit</code> refuse la pull request au-delà. Sans limite, chaque ajout paraît petit."))

S.chapter("Vérifier", "Des règles, pas des débats")
S.section("Une règle qui trouve un bug", shell("""
eslint panier.js | sed -E 's#/.*/##' | grep -v '^$'
""", "eslint.sh", files={"eslint.config.mjs": 'export default [{ rules: { eqeqeq: "error", "no-unused-vars": "error", "require-await": "error" } }];\n', "panier.js": 'export async function total(lignes, remise) {\n  const quantite = lignes.length;\n  if (lignes == "vide") return 0;\n  const inutile = remise;\n  return lignes.reduce((s, l) => s + l.prix, 0) * quantite;\n}\n'}, size="sm", montre="""
# 1  export async function total(lignes, remise) {
# 2    const quantite = lignes.length;
# 3    if (lignes == "vide") return 0;
# 4    const inutile = remise;
# 5    return lignes.reduce((s, l) => s + l.prix, 0) * quantite;
# 6  }
npx eslint panier.js
""") + co("key", "Peu de règles, toutes en erreur", "Un avertissement que l’on ignore est du bruit. Et la mise en forme ne se discute pas : un outil la fait, à l’enregistrement."))
S.section("Trois filets", tbl(["Moment", "Vérification", "Durée visée"], [["en écrivant", "types et lint dans l’éditeur", "immédiat"], ["au commit (lefthook, husky)", "format et lint des fichiers modifiés", "2 secondes"], ["dans la CI", "tout, sur une machine neuve", "5 minutes"]]) + fichier("""
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "verbatimModuleSyntax": true,
    "module": "esnext", "moduleResolution": "bundler", "target": "es2024",
    "jsx": "react-jsx", "noEmit": true, "skipLibCheck": true
  }
}
""", "tsconfig.json", size="sm") + caption("<code>noUncheckedIndexedAccess</code> : <code>liste[0]</code> peut être absent, et TypeScript vous le rappelle."))

S.chapter("Partager", "Plusieurs applications, un dépôt")
S.section("Un monorepo", fichier("""
souqly/
  apps/       site (Next.js)   admin (Vite)   mobile (Expo)   api (NestJS)
  packages/   ui               contrats (schémas Zod)         config (tsconfig, lint)
  pnpm-workspace.yaml          packages: ["apps/*", "packages/*"]
  turbo.json
""", "arborescence.txt", size="sm", lang="text") + js("""
const besoins = { site: ["ui", "contrats"], admin: ["ui", "contrats"], api: ["contrats"], ui: [], contrats: [] };
const touches = (p) => { const t = new Set([p]); let n; do { n = t.size; for (const [a, d] of Object.entries(besoins)) if (d.some((x) => t.has(x))) t.add(a); } while (t.size > n); return [...t]; };
for (const p of ["ui", "contrats", "admin"]) console.log(p.padEnd(9), "→ à refaire :", touches(p).join(", "));
""", "graphe.js") + tbl(["On gagne", "On paie"], [["un changement de contrat et ses usages dans une même pull request", "un dépôt plus gros"], ["un seul réglage pour tous", "des outils à apprendre : Turborepo, Nx"], ["un cache : ce qui n’a pas changé n’est pas refait", "des droits plus difficiles à séparer"]]) + co("tip", "Quand commencer ?", "À la deuxième application qui copie du code de la première. Pas avant."))
S.section("Publier un paquet", fichier("""
{
  "name": "@souqly/ui", "version": "2.1.0", "type": "module",
  "exports": { ".": { "types": "./dist/index.d.ts", "import": "./dist/index.js" }, "./styles.css": "./dist/styles.css" },
  "files": ["dist"], "sideEffects": ["**/*.css"],
  "peerDependencies": { "react": ">=19" }
}
""", "package.json", size="sm") + tbl(["Changement", "Version"], [["correction", "2.1.0 → 2.1.1"], ["ajout compatible", "2.1.0 → 2.2.0"], ["quelque chose cesse de marcher", "2.1.0 → 3.0.0"]]) + co("info", "peerDependencies", "Le paquet utilise le React de l’application. En dépendance ordinaire, deux React se rencontrent, et les hooks échouent. Pour écrire les versions et le journal : Changesets."))

S.vote("Où est l’erreur ?", "Après une livraison, des visiteurs voient « Failed to fetch dynamically imported module ».", ["Leur navigateur est trop vieux", "Leur page ouverte demande d’anciens morceaux, déjà supprimés", "Vite est en panne", "Il manque un point-virgule"], "B", "Garder les anciens fichiers quelques jours, et proposer de recharger quand un morceau manque.")
S.exercise(1, "L’import coûteux", "<p><code>import _ from \"lodash\"</code>, pour un seul <code>_.groupBy</code>. Trois solutions, de la meilleure à la moins bonne ?</p>", js("""
const produits = [{ ville: "Safi", nom: "Vase" }, { ville: "Fès", nom: "Bol" }, { ville: "Safi", nom: "Plat" }];
for (const [ville, l] of Object.entries(Object.groupBy(produits, (p) => p.ville))) console.log(ville, l.map((p) => p.nom));
""", "grouper.js") + "<p>1. Le langage sait le faire. 2. Un petit paquet moderne, comme <code>es-toolkit</code>. 3. <code>import groupBy from \"lodash/groupBy\"</code>.</p>", 6)
S.exercise(2, "Quelle version ?", "<p>Donnez le nouveau numéro après 1.4.2 : (a) couleur du bouton corrigée, (b) nouvelle propriété facultative, (c) <code>onClick</code> renommé, (d) Node 22 désormais obligatoire.</p>", corr(["(a) 1.4.3", "(b) 1.5.0", "(c) 2.0.0", "(d) 2.0.0 : des projets cessent de s’installer."]), 5)
S.exercise(3, "Même machine pour tous", "<p>Comment garantir la même version de Node et des paquets sur chaque ordinateur et dans la CI ?</p>", corr(["Un fichier <code>.node-version</code>, lu par fnm, mise ou la CI.", "<code>\"packageManager\": \"pnpm@…\"</code> dans <code>package.json</code>.", "Le fichier de verrouillage dans Git, et une installation gelée dans la CI.", "Pour aller plus loin : un conteneur de développement."]), 5)
S.section("Projet Souqly · étape 2", project("Installez un atelier solide.", ["Réglez types stricts, lint et format.", "Ajoutez une vérification au commit et une dans la CI.", "Sortez interface et contrats dans deux paquets.", "Fixez un budget de poids pour l’accueil."],
    "une personne nouvelle clone, installe et lance le projet avec trois commandes."), tag="Projet")
S.section("L’essentiel", ul(["Un empaqueteur retire, découpe, nomme et réduit.", "Une règle est une erreur, ou n’existe pas.", "Un monorepo sert quand on partage vraiment.", "Le numéro de version est une promesse."]), tag="Résumé")

QUIZ = [
    ("Pourquoi une empreinte dans le nom des fichiers ?", ["Pour les cacher", "Pour les garder longtemps en cache sans servir un ancien contenu", "Pour les compresser", "Pour vérifier qu’aucun attaquant n’a modifié le fichier pendant l’envoi"], 1, "Tout changement donne un nouveau nom."),
    ("Que fait import(\"./carte.js\") ?", ["Il copie le fichier", "Il crée un morceau chargé à la demande", "Il charge le module avant tous les autres", "Il supprime le code inutile"], 1, "La carte ne pèse rien pour ceux qui ne l’ouvrent pas."),
    ("Pourquoi React est-il une peerDependency d’un paquet d’interface ?", ["Il est trop lourd", "Pour n’avoir qu’un seul React dans l’application", "Pour changer sa version chaque jour", "Pour l’installer deux fois, une par paquet"], 1, "Deux copies de React font échouer les hooks."),
    ("Renommer une propriété publique demande quelle version ?", ["Corrective", "Majeure", "Mineure", "Aucune"], 1, "Le code des utilisateurs cesse de fonctionner."),
    ("Que faire d’un avertissement de lint toujours ignoré ?", ["Écrire un commentaire qui le désactive", "En faire une erreur, ou le retirer", "Le traduire", "Le cacher dans la CI"], 1, "Le bruit fait manquer les vrais signaux."),
    ("Quand passer à un monorepo ?", ["Dès le premier jour", "Quand plusieurs applications partagent du code", "Au-delà de cent fichiers", "Quand une application dépasse deux développeurs"], 1, "Avant cela, il ajoute surtout des outils."),
]
