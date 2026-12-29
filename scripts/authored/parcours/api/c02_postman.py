"""Plateformes d’API · 2 : explorer et tester avec Postman, Bruno, curl."""
from sk import *

APP = """
import express from "express";
export const app = express(); app.use(express.json());
const produits = new Map([[4, { id: 4, nom: "Vase bleu", prix: "90.00" }]]);
app.post("/connexion", (q, r) => q.body?.motDePasse === "demo" ? r.json({ jeton: "jeton-de-demo" }) : r.sendStatus(401));
app.get("/produits/:id", (q, r) => { const p = produits.get(Number(q.params.id)); p ? r.json(p) : r.status(404).json({ title: "Produit introuvable", status: 404 }); });
app.post("/produits", (q, r) => { if (q.get("authorization") !== "Bearer jeton-de-demo") return r.sendStatus(401); const p = { id: 5, ...q.body }; produits.set(5, p); r.status(201).location("/produits/5").json(p); });
app.delete("/produits/:id", (q, r) => { if (q.get("authorization") !== "Bearer jeton-de-demo") return r.sendStatus(401); r.sendStatus(produits.delete(Number(q.params.id)) ? 204 : 404); });
"""
LANCE = "import { app } from './app.mjs';\nconst s = app.listen(8080); await new Promise((r) => s.once('listening', r));\n"
S = Session("plateformes-api", "c02-explorer-et-tester", "Explorer et tester une API",
            "curl, Postman et Bruno : collections, environnements, tests et exécution dans la CI", part="Concevoir et explorer")

S.section("Parler à une API sans écrire d’application",
    lead("Une documentation dit ce que l’API devrait faire. Une requête montre ce qu’elle fait. Avant d’écrire une ligne de code, on l’essaie.")
    + tbl(["Outil", "Points forts", "À savoir"], [["<code>curl</code>", "partout, dans chaque documentation", "une ligne à la fois"], ["Postman", "très répandu en entreprise, partage, documentation, surveillance", "compte et synchronisation en ligne"], ["Bruno", "libre, fichiers texte dans votre dépôt Git", "moins de services autour"], ["Insomnia, Hoppscotch", "légers, REST et GraphQL", ""], ["fichiers <code>.http</code>", "dans VS Code ou IntelliJ, versionnés", "tests simples"]])
    + goals(["lire et écrire une commande curl ;", "organiser une collection ;", "enchaîner des requêtes avec des variables ;", "lancer ces tests dans la CI."]))

S.chapter("curl", "Le langage commun")
S.section("Lire une commande", shell("""
node -e '
const http = require("node:http");
http.createServer((q, r) => { let c = ""; q.on("data", (x) => c += x); q.on("end", () => { r.writeHead(201, { "content-type": "application/json", location: "/produits/5" }); r.end(JSON.stringify({ methode: q.method, chemin: q.url, type: q.headers["content-type"], recu: JSON.parse(c) })); }); }).listen(18088)' &
P=$!; sleep 0.6
curl -s -i -X POST "http://localhost:18088/produits?langue=fr" -H "Content-Type: application/json" -H "Authorization: Bearer jeton" -d '{"nom":"Bol","prix":"35.00"}' | tr -d '\\r' | grep -vE '^(Date|Connection|Keep|Transfer)'
kill $P
""", "curl.sh", montre="""
curl -i -X POST "http://localhost:18088/produits?langue=fr" \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer jeton" \\
  -d '{"nom":"Bol","prix":"35.00"}'
""", size="sm") + tbl(["Option", "Effet"], [["<code>-i</code>", "affiche aussi le statut et les en-têtes"], ["<code>-X</code>", "la méthode"], ["<code>-H</code>", "un en-tête"], ["<code>-d</code>", "le corps ; <code>-d @fichier.json</code> le lit dans un fichier"], ["<code>-v</code>", "tout l’échange, utile pour une erreur TLS"]]) + co("tip", "Depuis le navigateur", "Onglet Réseau, clic droit sur une requête, « Copier comme cURL ». Postman et Bruno savent l’importer. Attention : la commande contient votre cookie ou votre jeton."))

S.chapter("Une collection", "Ranger, varier, enchaîner")
S.section("Environnements et variables", cols(tbl(["Variable", "Local", "Production"], [["<code>base</code>", "<code>http://localhost:8080</code>", "<code>https://api.souqly.example</code>"], ["<code>email</code>", "compte d’essai", "compte d’essai dédié"], ["<code>jeton</code>", "rempli par la connexion", "rempli par la connexion"]]), fichier("""
GET {{base}}/produits/{{id}}
Authorization: Bearer {{jeton}}
""", "requete", size="sm", lang="text")) + co("warn", "Un secret dans une collection partagée", "Dans Postman, la valeur « initiale » ou partagée d’une variable est visible par l’équipe ; la valeur « courante » reste chez vous. Dans Bruno, les secrets vont dans un fichier exclu de Git.")
    + co("info", "Une bonne collection", "Un dossier par ressource, un exemple de réponse par cas, et une première requête « Connexion ». Un nouveau collègue la comprend en dix minutes."))
S.section("Écrire des tests", fichier("""
// Postman, onglet Scripts, après la réponse
pm.test("créé", () => pm.response.to.have.status(201));
pm.test("le nom est conservé", () => {
  pm.expect(pm.response.json().nom).to.eql("Bol");
});
pm.test("rapide", () => pm.expect(pm.response.responseTime).to.be.below(500));

pm.collectionVariables.set("id", pm.response.json().id);       // pour la requête suivante
""", "apres-reponse.js", size="sm") + fichier("""
meta { name: Lire un produit; type: http; seq: 2 }
get { url: {{base}}/produits/{{id}} }
assert {
  res.status: eq 200
  res.body.prix: isString
}
""", "lire-un-produit.bru", size="sm", lang="text"))
S.section("Le même parcours, en code", js("""
import { app } from "./app.mjs";
const s = app.listen(0); await new Promise((r) => s.once("listening", r));
const base = `http://localhost:${s.address().port}`;
const verifier = (nom, ok) => console.log(ok ? "✔" : "✘", nom);
const json = (corps, jeton) => ({ method: "POST", body: JSON.stringify(corps),
  headers: { "Content-Type": "application/json", ...(jeton && { Authorization: `Bearer ${jeton}` }) } });

const { jeton } = await (await fetch(`${base}/connexion`, json({ motDePasse: "demo" }))).json();
const cree = await fetch(`${base}/produits`, json({ nom: "Bol", prix: "35.00" }, jeton));
verifier("création : 201", cree.status === 201);

const adresse = base + cree.headers.get("location");
verifier("lecture : même nom", (await (await fetch(adresse)).json()).nom === "Bol");

verifier("sans jeton : 401", (await fetch(adresse, { method: "DELETE" })).status === 401);
verifier("suppression : 204", (await fetch(adresse, { method: "DELETE", headers: { Authorization: `Bearer ${jeton}` } })).status === 204);
verifier("ensuite : 404", (await fetch(adresse)).status === 404);
process.exit();
""", "parcours.mjs", files={"app.mjs": APP}, lang="js", size="xs") + co("key", "Créer, lire, supprimer, vérifier", "Le parcours nettoie derrière lui : on peut le relancer cent fois. Un test qui laisse des traces finit par échouer sans raison."))

S.chapter("Automatiser", "Dans la CI, puis en surveillance")
S.section("Lancer la collection sans écran", fichier("""
npx newman run souqly.postman_collection.json -e local.json          # Postman
npx @usebruno/cli run collections/souqly --env local                 # Bruno
""", "terminal.sh", size="sm") + fichier("""
jobs:
  api:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - run: docker compose up -d --wait
      - run: npx @usebruno/cli run collections/souqly --env ci
""", ".github/workflows/api.yml", size="sm") + co("info", "Quel test à quel endroit ?", "Les règles se testent dans le code. La collection vérifie le système assemblé : adresses, droits, configuration. Une vingtaine de requêtes bien choisies suffit."))
S.section("Trouver la cause d’un échec", tbl(["Réponse", "Première piste"], [["400", "JSON mal formé, <code>Content-Type</code> oublié"], ["401", "jeton absent, expiré, ou sans « Bearer »"], ["403", "bon jeton, mauvais droit"], ["404", "mauvais environnement ou mauvaise version"], ["415", "le serveur attend un autre format"], ["429", "trop de requêtes : lire <code>Retry-After</code>"], ["502, 504", "l’API elle-même est arrêtée ou trop lente"], ["erreur CORS", "n’existe que dans le navigateur : curl et Postman passent"]]))

S.vote("Ça marche dans Postman, pas dans le navigateur", "La même requête réussit dans Postman et échoue dans la page web. Quelle est la cause la plus probable ?", ["Le jeton a expiré", "CORS", "Le JSON est mal formé", "La base est arrêtée"], "B", "Seul le navigateur applique cette règle. C’est l’API qui doit autoriser le domaine de la page.")
S.exercise(1, "Traduire", "<p>Écrivez en <code>curl</code> : modifier le prix du produit 4 à 95.00, avec un jeton.</p>", fichier("""
curl -i -X PATCH "$BASE/produits/4" \\
  -H "Authorization: Bearer $JETON" \\
  -H "Content-Type: application/json" \\
  -d '{"prix":"95.00"}'
""", "modifier.sh", size="sm") + "<p>Les variables évitent d’écrire le jeton dans l’historique du terminal.</p>", 5)
S.exercise(2, "Dix requêtes fausses", "<p>Listez dix requêtes à essayer sur <code>POST /produits</code>, avec le statut attendu.</p>", corr(["Sans jeton : 401. Jeton d’un simple client : 403.", "Corps vide, JSON coupé : 400. Mauvais <code>Content-Type</code> : 415.", "Prix négatif, prix en lettres, nom vide, nom de 5 000 caractères : 422.", "Champ inconnu <code>role</code> : refusé ou ignoré, jamais enregistré.", "Deux envois identiques : le comportement doit être décidé, pas subi."]), 8)
S.exercise(3, "Un test instable", "<p>La collection échoue le lundi matin : « nom déjà utilisé ». Pourquoi ?</p>", corr(["Le test crée toujours « Bol » et ne le supprime pas quand une étape échoue.", "Donner un nom unique à chaque exécution : <code>Bol {{$randomUUID}}</code>.", "Nettoyer au début, pas seulement à la fin.", "Mieux : partir d’une base neuve à chaque exécution."]), 6)
S.section("Projet Souqly · étape 2", project("Construisez la collection de Souqly.", ["Importez votre contrat OpenAPI dans Postman ou Bruno.", "Créez deux environnements et une requête de connexion.", "Écrivez le parcours : créer, lire, modifier, supprimer.", "Lancez la collection dans la CI."],
    "un camarade clone le dépôt et lance le parcours sans vous poser de question."), tag="Projet")
S.section("L’essentiel", ul(["<code>curl</code> se lit partout, une collection se partage.", "Des variables pour l’environnement, jamais de secret dans Git.", "Un bon parcours nettoie derrière lui.", "Une erreur CORS vient du navigateur, pas de Postman."]), tag="Résumé")

QUIZ = [
    ("Pourquoi une erreur CORS n’apparaît-elle pas dans Postman ?", ["Postman désactive la sécurité du serveur", "Cette règle est appliquée par le navigateur", "Postman utilise un autre protocole", "CORS ne concerne que curl"], 1, "Hors d’un navigateur, aucun site ne peut abuser de vos cookies."),
    ("Que fait curl -i ?", ["Il ignore les erreurs", "Il affiche le statut et les en-têtes", "Il installe un certificat", "Il affiche seulement le corps de la réponse"], 1, "Le corps seul ne suffit pas pour comprendre une réponse."),
    ("À quoi sert un environnement dans une collection ?", ["À changer la langue des réponses", "À changer d’adresse et de compte sans modifier les requêtes", "À isoler les tests dans une machine créée pour chaque requête", "À stocker les réponses en base"], 1, "Les mêmes requêtes servent en local et en production."),
    ("Où garder un jeton dans Bruno ?", ["Dans le fichier .bru, avec la requête", "Dans un fichier de secrets exclu de Git", "Dans le nom de la collection", "Dans le README"], 1, "Les fichiers de la collection sont versionnés."),
    ("Que signifie 415 ?", ["Trop de requêtes", "Le format du corps n’est pas accepté", "La ressource a disparu", "Le serveur est en maintenance"], 1, "Le plus souvent, l’en-tête Content-Type manque."),
    ("Pourquoi supprimer ce que le parcours a créé ?", ["Pour cacher les erreurs", "Pour pouvoir le relancer sans échec", "Parce que Postman l’exige", "Pour que la base ne dépasse pas sa taille"], 1, "Des restes provoquent des conflits à l’exécution suivante."),
]
