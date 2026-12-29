"""Back-end · 1 : Node.js et le protocole HTTP."""
from wk import *

S = Session("developpement-back-end-api", "c01-node-et-http", "Node.js et le serveur HTTP",
            "Ce que fait un serveur, la boucle d’événements et un premier serveur sans bibliothèque", part="Construire une API")

S.section("Ce que le navigateur ne peut pas faire",
    lead("Le code du navigateur est lisible et modifiable par le visiteur. Un prix vérifié seulement là peut devenir un prix de 1 dirham.")
    + tbl(["Travail", "Navigateur", "Serveur"], [["Afficher, réagir au clic", "oui", "non"], ["Vérifier un prix ou un droit", "pour aider le visiteur", "<b>toujours</b>, c’est la vérification qui compte"], ["Garder un mot de passe de base", "jamais", "oui, dans une variable d’environnement"], ["Écrire dans la base commune", "jamais directement", "oui"]])
    + goals(["décrire une requête et une réponse HTTP ;", "expliquer comment Node.js sert beaucoup de clients avec un seul fil ;", "écrire un serveur avec le module <code>http</code> ;", "savoir ce qui bloque un serveur."]))

S.chapter("Une requête, une réponse", "Le contrat entre deux programmes")
S.section("Le trajet d’une requête",
    boxes([("Navigateur", "GET /produits"), ("Serveur", "Node.js"), ("Base", "PostgreSQL"), ("Serveur", "met en JSON"), ("Navigateur", "affiche", GREEN)], label="Trajet d’une requête")
    + cols(code("""
GET /produits?ville=Fes HTTP/1.1
Host: souqly.ma
Accept: application/json
""", "requête", lang="text"), code("""
HTTP/1.1 200 OK
Content-Type: application/json

[{ "id": 1, "nom": "Tajine émaillé" }]
""", "réponse", lang="text"))
    + tbl(["Partie", "Contient"], [["méthode et chemin", "l’action et la ressource"], ["en-têtes", "les informations sur l’échange : format, langue, cookie"], ["corps", "les données, s’il y en a"], ["code de statut", "le résultat, en trois chiffres"]]), tag="Animé")
S.section("HTTP n’a pas de mémoire",
    co("def", "Sans état", "Le serveur ne se souvient pas de la requête précédente. Chaque requête porte tout ce qu’il faut pour être comprise, y compris la preuve d’identité.")
    + co("key", "Conséquence", "On peut placer plusieurs serveurs identiques derrière la même adresse : n’importe lequel peut répondre. Ne gardez donc ni panier ni session dans une variable du programme : elle disparaît au redémarrage, et l’autre serveur ne la voit pas."))

S.chapter("Comment Node.js travaille", "Un seul fil, beaucoup de clients")
S.section("Le serveur du restaurant",
    qbox("Un serveur de restaurant prend une commande, la donne en cuisine, puis passe à la table suivante. Il n’attend pas devant le four.")
    + cols(co("def", "Attendre", "La base, le disque, le réseau : Node.js confie le travail et continue. C’est l’essentiel du temps d’une API."), co("warn", "Calculer", "Un calcul long occupe le seul serveur du restaurant : toutes les tables attendent.")))
S.section("L’ordre d’exécution", js("""
console.log("1. début");

setTimeout(() => console.log("5. minuterie"), 0);
Promise.resolve().then(() => console.log("4. promesse"));

async function commander() {
  console.log("2. dans commander, avant await");
  await null;
  console.log("4 bis. après await");
}
commander();

console.log("3. fin du programme principal");
""", "ordre.js") + co("key", "La règle", "D’abord tout le code en cours. Puis les suites de promesses (<code>then</code>, <code>await</code>). Puis les minuteries et les réponses du réseau."))
S.section("Bloquer le serveur, la preuve", js("""
import { createServer } from "node:http";

const serveur = createServer((req, res) => {
  if (req.url === "/lourd") {
    const fin = Date.now() + 500;
    while (Date.now() < fin) {}          // un calcul de 500 ms
  }
  res.end("ok");
});
serveur.listen(0);

const url = `http://localhost:${serveur.address().port}`;
await fetch(url + "/leger");             // première connexion, non mesurée
const debut = Date.now();
const lourd = fetch(url + "/lourd");
const leger = fetch(url + "/leger").then(() => Date.now() - debut);
await lourd;
console.log("la page légère a attendu plus de 400 ms :", (await leger) > 400);
serveur.close();
""", "bloquer.js", size="xs") + co("warn", "À confier ailleurs", "Redimensionner une image, produire un gros PDF, trier un million de lignes : un <code>worker_thread</code>, une file de tâches, ou la base de données.") + co("tip", "Attendre en parallèle", "Deux lectures indépendantes se lancent ensemble : <code>await Promise.all([lireProduits(), lireArtisans()])</code>."))

S.chapter("Un serveur sans bibliothèque", "Pour voir ce qu’Express fera à votre place")
S.section("Le programme", js("""
import { createServer } from "node:http";

const produits = [{ id: 1, nom: "Tajine émaillé", prix: 180 },
                  { id: 2, nom: "Bol bleu de Fès", prix: 60 }];

function envoyer(res, statut, corps) {
  res.writeHead(statut, { "Content-Type": "application/json; charset=utf-8" });
  res.end(JSON.stringify(corps));
}

export const serveur = createServer((req, res) => {
  const url = new URL(req.url, "http://localhost");
  const id = url.pathname.match(/^\\/produits\\/(\\d+)$/)?.[1];

  if (req.method === "GET" && url.pathname === "/produits") {
    const max = Number(url.searchParams.get("max") ?? Infinity);
    return envoyer(res, 200, produits.filter((p) => p.prix <= max));
  }
  if (req.method === "GET" && id) {
    const p = produits.find((p) => p.id === Number(id));
    return p ? envoyer(res, 200, p) : envoyer(res, 404, { erreur: "Produit introuvable" });
  }
  envoyer(res, 404, { erreur: "Adresse inconnue" });
});
""", "serveur.js", size="xs", files={"_visite.mjs": VISITE}, run="import { serveur } from './serveur.js'; import { visite } from './_visite.mjs';\nawait visite(serveur, ['/produits?max=100', '/produits/1', '/produits/9', '/panier']); process.exit(0);")
    + co("tip", "Le lancer", "Ajoutez <code>serveur.listen(3000)</code>, puis <code>node --watch serveur.js</code> : le programme redémarre à chaque enregistrement."))
S.section("Lire le corps d’une requête", js("""
import { createServer } from "node:http";

export const serveur = createServer(async (req, res) => {
  let texte = "";
  for await (const morceau of req) {
    texte += morceau;
    if (texte.length > 10_000) { res.writeHead(413).end("Trop long"); return; }
  }
  try {
    const { nom } = JSON.parse(texte);
    res.writeHead(201).end(`Reçu : ${nom}`);
  } catch {
    res.writeHead(400).end("JSON illisible");
  }
});
""", "corps.js", files={"_visite.mjs": VISITE}, run="import { serveur } from './corps.js'; import { visite } from './_visite.mjs';\nawait visite(serveur, [{ m: 'POST', p: '/', json: { nom: 'Vase' } }, { m: 'POST', p: '/', corps: '{ nom: Vase', note: 'JSON incorrect' }]); process.exit(0);")
    + co("key", "Trois précautions", "Le corps arrive par morceaux. Il peut être trop long. Il peut être faux. Express s’occupera des deux premières ; la troisième reste votre travail."))
S.section("Un projet Node.js", code("""
mkdir souqly-api && cd souqly-api
npm init -y
npm pkg set type=module
npm pkg set scripts.dev="node --watch --env-file=.env src/serveur.js"
npm install express
""", "terminal", lang="bash") + tbl(["Fichier", "Rôle", "Dans Git ?"], [["<code>package.json</code>", "nom, scripts, dépendances", "oui"], ["<code>package-lock.json</code>", "versions exactes installées", "oui"], ["<code>node_modules/</code>", "le code installé", "non"], ["<code>.env</code>", "mots de passe, adresses", "<b>jamais</b>"], ["<code>.env.exemple</code>", "les noms des variables, sans valeur", "oui"]]))

S.vote("Qui bloque ?", "Quelle opération empêche Node.js de répondre aux autres clients ?", ["await db.query(…) qui dure 2 secondes", "Une boucle de calcul de 2 secondes", "Un fetch vers un service lent", "Un setTimeout de 2 secondes"], "B", "Les trois autres attendent sans occuper le fil. Seul le calcul empêche la boucle d’événements d’avancer.")
S.exercise(1, "Prévoir l’ordre", "<p>Qu’affiche ce programme ?</p>" + code("""
setTimeout(() => console.log("A"), 0);
console.log("B");
(async () => { console.log("C"); await null; console.log("D"); })();
Promise.resolve().then(() => console.log("E"));
console.log("F");
""", "ordre2.js", lang="js"), js("""
setTimeout(() => console.log("A"), 0);
console.log("B");
(async () => { console.log("C"); await null; console.log("D"); })();
Promise.resolve().then(() => console.log("E"));
console.log("F");
""", "ordre2.js") + corr(["Code en cours : B, C (le début d’une fonction async est immédiat), F.", "Suites de promesses, dans leur ordre d’arrivée : D, E.", "Minuterie : A."], animate=False), 5)
S.exercise(2, "Deux attentes", "<p>Lire les produits prend 300 ms et lire les artisans 200 ms. Combien de temps prend chaque version ?</p>" + code("""
const a = await lireProduits();               // version 1
const b = await lireArtisans();

const [c, d] = await Promise.all([            // version 2
  lireProduits(), lireArtisans(),
]);
""", "deux.js", lang="js"), corr(["Version 1 : l’une après l’autre, 300 + 200 = 500 ms.", "Version 2 : ensemble, le plus long des deux, 300 ms.", "La version 1 est nécessaire si la seconde lecture a besoin du résultat de la première."], "500 ms et 300 ms"), 5)
S.exercise(3, "Ajouter une route", "<p>Ajoutez au serveur sans bibliothèque <code>GET /sante</code>, qui rend <code>{\"etat\": \"ok\"}</code>, et répondez 405 quand la méthode n’est pas GET.</p>", js("""
import { createServer } from "node:http";

const envoyer = (res, statut, corps, entetes = {}) => {
  res.writeHead(statut, { "Content-Type": "application/json", ...entetes });
  res.end(JSON.stringify(corps));
};

export const serveur = createServer((req, res) => {
  if (req.method !== "GET") {
    return envoyer(res, 405, { erreur: "Méthode refusée" }, { Allow: "GET" });
  }
  if (req.url === "/sante") return envoyer(res, 200, { etat: "ok" });
  envoyer(res, 404, { erreur: "Adresse inconnue" });
});
""", "sante.js", files={"_visite.mjs": VISITE}, run="import { serveur } from './sante.js'; import { visite } from './_visite.mjs';\nawait visite(serveur, ['/sante', { m: 'DELETE', p: '/sante' }], { entetes: ['allow'] }); process.exit(0);"), 10)
S.section("Projet Souqly · étape 1", project("Vous commencez l’API de votre boutique.", ["Créez le dépôt <code>souqly-api</code>, avec <code>.gitignore</code> et <code>.env.exemple</code>.", "Écrivez un serveur <code>node:http</code> avec <code>/sante</code> et <code>/produits</code>.", "Lisez le port dans <code>process.env.PORT</code>, avec 3000 par défaut.", "Testez les réponses 200, 404 et 405 avec <code>curl -i</code>."],
    "une personne qui clone le dépôt lance l’API en suivant seulement le README."), tag="Projet")
S.section("L’essentiel", ul(["Le serveur vérifie tout ce qui vient du navigateur.", "HTTP n’a pas de mémoire : rien d’important dans une variable du programme.", "Attendre ne bloque pas Node.js ; calculer, si.", "Code en cours, puis promesses, puis minuteries."]), tag="Résumé")

QUIZ = [
    ("Pourquoi vérifier un prix côté serveur ?", ["Le serveur est plus rapide", "Le visiteur peut modifier ce que le navigateur envoie", "Le navigateur arrondit les nombres à virgule reçus", "C’est plus court à écrire"], 1, "Toute vérification faite dans le navigateur peut être contournée avec un simple outil comme curl."),
    ("Que veut dire « HTTP est sans état » ?", ["Il n’a pas de code de statut", "Chaque requête est comprise seule", "Il ne transporte pas de données", "Il ne fonctionne qu’une fois"], 1, "Le serveur ne relie pas une requête à la précédente sans une information envoyée à chaque fois, comme un cookie."),
    ("Dans quel ordre s’exécutent : A) setTimeout 0, B) le code en cours, C) un then déjà prêt ?", ["A, B, C", "B, A, C", "B, C, A", "C, B, A"], 2, "Le code en cours finit, puis les suites de promesses, puis les minuteries."),
    ("Que fait Promise.all([a(), b()]) si a dure 300 ms et b 200 ms ?", ["Il attend 500 ms", "Il attend environ 300 ms", "Il attend 200 ms", "Il n’attend pas"], 1, "Les deux attentes se superposent : la durée est celle de la plus longue."),
    ("Quel fichier ne doit jamais aller dans Git ?", ["package.json", "package-lock.json", ".env", ".env.exemple"], 2, ".env contient les secrets. Un secret publié doit être changé, même si le fichier est ensuite retiré."),
    ("Où garder le panier d’un visiteur connecté ?", ["Dans une variable du serveur", "Dans la base de données", "Dans package.json", "Dans le journal"], 1, "Une variable disparaît au redémarrage et n’est pas partagée entre plusieurs serveurs."),
]
