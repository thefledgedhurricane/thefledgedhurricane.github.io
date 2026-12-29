"""Back-end · 2 : Express, routes et middlewares."""
from wk import *

S = Session("developpement-back-end-api", "c02-express", "Express : routes et middlewares",
            "Déclarer des routes, enchaîner des middlewares et ranger le code en couches", part="Construire une API")

S.section("Moins de tuyauterie",
    lead("Le serveur du chapitre 1 découpe l’adresse à la main. Express s’en charge et vous laisse écrire ce que fait chaque route.")
    + api("""
import express from "express";

export const app = express();
const produits = [{ id: 1, nom: "Tajine émaillé", prix: 180 },
                  { id: 2, nom: "Bol bleu de Fès", prix: 60 }];

app.get("/produits", (req, res) => {
  res.json(produits);
});

app.get("/produits/:id", (req, res) => {
  const p = produits.find((p) => p.id === Number(req.params.id));
  if (!p) return res.status(404).json({ erreur: "Produit introuvable" });
  res.json(p);
});
""", "app.js", "['/produits', '/produits/2', '/produits/7', '/panier']")
    + goals(["lire les paramètres, la requête et le corps ;", "écrire un middleware et choisir sa place ;", "séparer routes, règles et accès aux données ;", "séparer l’application de son démarrage."]))

S.chapter("Les routes", "Méthode + chemin = une fonction")
S.section("Trois endroits où lire une donnée", tbl(["Source", "Dans l’adresse", "Se lit", "Sert à"], [["chemin", "<code>/produits/42</code>", "<code>req.params.id</code>", "désigner une ressource"], ["requête", "<code>?ville=Fes&amp;page=2</code>", "<code>req.query.ville</code>", "filtrer, trier, paginer"], ["corps", "envoyé en JSON", "<code>req.body.nom</code>", "créer ou modifier"]])
    + api("""
import express from "express";
export const app = express();
app.use(express.json());

app.post("/essai/:id", (req, res) => {
  res.json({ params: req.params, query: req.query, body: req.body });
});
""", "sources.js", "[{ m: 'POST', p: '/essai/42?page=2', json: { nom: 'Vase', prix: 90 } }]")
    + co("warn", "Les adresses donnent du texte", "<code>req.params.id</code> vaut <code>\"42\"</code>, pas 42. Et <code>req.query</code> peut contenir un tableau si le visiteur écrit <code>?page=1&amp;page=2</code>. Le chapitre 4 valide tout cela."))
S.section("Répondre une seule fois", cols(code("""
app.get("/produits/:id", (req, res) => {
  const p = trouver(req.params.id);
  if (!p) {
    res.status(404).json({ erreur: "…" });
  }
  res.json(p);   // une 2e réponse !
});
""", "faux.js", lang="js"), code("""
app.get("/produits/:id", (req, res) => {
  const p = trouver(req.params.id);
  if (!p) {
    return res.status(404)
      .json({ erreur: "…" });
  }
  res.json(p);
});
""", "juste.js", lang="js")) + co("key", "ERR_HTTP_HEADERS_SENT", "Ce message veut dire que le code continue après une réponse. Le <code>return</code> arrête la fonction. À l’inverse, une route qui n’appelle ni <code>res</code> ni <code>next</code> laisse le navigateur attendre."))

S.chapter("Les middlewares", "Une chaîne de fonctions")
S.section("Le principe",
    boxes([("Journal", "note la requête"), ("express.json()", "lit le corps"), ("Identité", "qui est-ce ?", AMBER), ("Route", "répond", GREEN), ("Erreurs", "dernier recours", RED)], label="Chaîne de middlewares")
    + co("def", "Middleware", "Une fonction <code>(req, res, next)</code>. Elle peut lire ou compléter la requête, répondre, ou passer la main avec <code>next()</code>. Express les appelle dans l’ordre où vous les écrivez."), tag="Animé")
S.section("Un journal et un contrôle", api("""
import express from "express";
export const app = express();

app.use((req, res, next) => {                       // pour toutes les routes
  const debut = performance.now();
  res.on("finish", () => {
    const ms = performance.now() - debut;
    console.log(`[journal] ${req.method} ${req.originalUrl} ${res.statusCode} rapide=${ms < 200}`);
  });
  next();
});

function exigerCle(req, res, next) {                // pour certaines routes
  if (req.get("X-Cle") !== "souk-2025") return res.status(401).json({ erreur: "Clé absente ou fausse" });
  next();
}

app.get("/public", (req, res) => res.json({ ok: true }));
app.get("/prive", exigerCle, (req, res) => res.json({ secret: "marge de 30 %" }));
""", "middlewares.js", "['/public', '/prive', { p: '/prive', h: { 'X-Cle': 'souk-2025' }, note: 'avec la clé' }]", size="xs"))
S.section("L’ordre change le résultat", api("""
import express from "express";
export const app = express();

app.post("/avant", (req, res) => res.json({ recu: req.body ?? null }));
app.use(express.json());
app.post("/apres", (req, res) => res.json({ recu: req.body ?? null }));

app.use((req, res) => res.status(404).json({ erreur: "Adresse inconnue" }));
app.get("/trop-tard", (req, res) => res.json({ ok: true }));
""", "ordre.js", "[{ m: 'POST', p: '/avant', json: { a: 1 } }, { m: 'POST', p: '/apres', json: { a: 1 } }, '/trop-tard']") + co("key", "L’ordre habituel", "Journal, sécurité, lecture du corps, routes, page 404, puis gestionnaire d’erreurs en dernier."))

S.chapter("Ranger le code", "Un fichier, une responsabilité")
S.section("Des couches", tbl(["Couche", "Sait", "Ne sait pas"], [["<b>routes</b>", "HTTP : chemins, statuts, JSON", "ni SQL, ni règles du métier"], ["<b>services</b>", "les règles : stock, réductions, droits", "ni <code>req</code>, ni <code>res</code>"], ["<b>dépôts</b> (repository)", "SQL", "ni HTTP, ni règles"]])
    + code("""
src/
  serveur.js          démarre l'application
  app.js              construit l'application
  config.js           lit les variables d'environnement
  produits/
    produits.routes.js
    produits.service.js
    produits.depot.js
  commandes/ …
""", "arborescence", lang="text") + co("tip", "Ranger par sujet", "Un dossier <code>produits</code> plutôt qu’un dossier de toutes les routes : pour modifier un sujet, on ouvre un seul dossier."))
S.section("Un routeur par sujet", api("""
import express, { Router } from "express";

// produits/produits.service.js
const produits = [{ id: 1, nom: "Tajine émaillé", stock: 12 }, { id: 4, nom: "Babouches", stock: 0 }];
const service = {
  lister: ({ enStock }) => produits.filter((p) => !enStock || p.stock > 0),
};

// produits/produits.routes.js
const routes = Router();
routes.get("/", (req, res) => {
  res.json(service.lister({ enStock: req.query.en_stock === "oui" }));
});

// app.js
export const app = express();
app.use("/api/produits", routes);
""", "couches.js", "['/api/produits', '/api/produits?en_stock=oui']") + co("key", "Le test de la couche", "Pourriez-vous appeler le service depuis un script, sans HTTP ? Si oui, il est bien séparé, et facile à tester."))
S.section("Séparer app et serveur", cols(code("""
// app.js
import express from "express";
import { routesProduits } from "./produits/produits.routes.js";

export function creerApp() {
  const app = express();
  app.use(express.json());
  app.use("/api/produits", routesProduits);
  return app;
}
""", "app.js", lang="js"), code("""
// serveur.js
import { creerApp } from "./app.js";

const port = process.env.PORT ?? 3000;

creerApp().listen(port, () => {
  console.log(`API sur le port ${port}`);
});
""", "serveur.js", lang="js")) + co("tip", "Pour les tests", "Un test importe <code>creerApp</code> sans ouvrir le vrai port. Vous en profiterez au chapitre 7."))

S.vote("Une requête qui ne finit pas", "Le navigateur attend sans fin sur une route. Quelle est la cause la plus probable ?", ["Un statut 404", "Un middleware qui n’appelle ni next() ni res", "Un JSON trop court", "Un port déjà utilisé"], "B", "La chaîne s’est arrêtée sans réponse. Chaque middleware doit répondre ou passer la main.")
S.exercise(1, "Remettre dans l’ordre", "<p>Classez ces éléments : gestionnaire 404, <code>express.json()</code>, routes, gestionnaire d’erreurs, journal.</p>", corr(["Journal, pour noter aussi les requêtes refusées.", "<code>express.json()</code>, avant toute route qui lit un corps.", "Les routes.", "Le 404 : il ne reçoit que ce qu’aucune route n’a pris.", "Le gestionnaire d’erreurs, toujours en dernier."]), 4)
S.exercise(2, "Limiter les heures", "<p>Écrivez un middleware <code>ouvertDe(debut, fin)</code> qui répond 503 en dehors des heures données. L’heure est fournie par une fonction, pour pouvoir tester.</p>", api("""
import express from "express";

const ouvertDe = (debut, fin, heure = () => new Date().getHours()) => (req, res, next) => {
  const h = heure();
  if (h >= debut && h < fin) return next();
  res.status(503).set("Retry-After", "3600").json({ erreur: `Ouvert de ${debut} h à ${fin} h` });
};

export const app = express();
app.get("/jour", ouvertDe(9, 18, () => 10), (req, res) => res.json({ ouvert: true }));
app.get("/nuit", ouvertDe(9, 18, () => 23), (req, res) => res.json({ ouvert: true }));
""", "horaires.js", "['/jour', '/nuit']", entetes=["retry-after"]) + co("key", "Une fonction qui rend un middleware", "C’est la forme de <code>express.json({ limit })</code> : on règle d’abord, Express appelle ensuite."), 10)
S.exercise(3, "Trouver trois défauts", "<p>Que corriger dans cette route ?</p>" + code("""
app.get("/supprimer-produit", async (req, res) => {
  const id = req.query.id;
  await db.query("DELETE FROM produits WHERE id = " + id);
  res.send("ok");
});
""", "defauts.js", lang="js"), corr(["Une suppression avec GET : un robot qui suit les liens viderait la boutique. Il faut <code>DELETE /produits/:id</code>.", "<code>id</code> collé dans la requête : injection SQL. Il faut <code>$1</code> et un paramètre.", "Aucun contrôle : qui a le droit de supprimer, et l’identifiant est-il un nombre ?", "Toujours « ok », même si rien n’a été supprimé : 204 ou 404."]), 8)
S.section("Projet Souqly · étape 2", project("Passez votre API sur Express, avec une structure durable.", ["Créez <code>app.js</code>, <code>serveur.js</code> et un dossier <code>produits/</code> à trois couches.", "Ajoutez un journal des requêtes avec la durée.", "Rendez un 404 en JSON pour toute adresse inconnue.", "Ajoutez un routeur <code>artisans</code>."],
    "aucun fichier de service ne contient <code>req</code> ou <code>res</code>."), tag="Projet")
S.section("L’essentiel", ul(["Une route : une méthode, un chemin, une seule réponse.", "Un middleware répond ou appelle <code>next()</code>.", "L’ordre des lignes est l’ordre d’exécution.", "Routes, services, dépôts : chacun ignore le travail des autres."]), tag="Résumé")

QUIZ = [
    ("Où lit-on 42 dans GET /produits/42 ?", ["req.query.id", "req.params.id", "req.body.id", "req.id"], 1, "La partie variable du chemin, déclarée avec :id, est dans req.params."),
    ("req.body vaut undefined dans une route POST. Pourquoi ?", ["La route est trop longue", "express.json() manque ou est placé après la route", "POST n’a pas de corps", "Dans une route POST, il faut lire req.query à la place"], 1, "Le corps n’est lu que par un middleware placé avant la route."),
    ("Que doit faire un middleware qui ne répond pas ?", ["return false", "Appeler next()", "Appeler res.end()", "Rien"], 1, "Sans next() ni réponse, la requête reste en attente."),
    ("Quelle couche contient la règle « pas plus de 5 pièces par client » ?", ["Les routes", "Le service", "Le dépôt", "serveur.js"], 1, "C’est une règle du métier : elle ne dépend ni de HTTP, ni de SQL."),
    ("Pourquoi séparer app.js et serveur.js ?", ["Pour lancer deux serveurs sur le même port", "Pour tester l’application sans ouvrir le vrai port", "Express l’exige", "Pour éviter package.json"], 1, "Les tests construisent leur propre application, sans démarrer le serveur."),
    ("Que signifie l’erreur ERR_HTTP_HEADERS_SENT ?", ["Le port est occupé", "Le code répond deux fois", "Le JSON est faux", "Le client est parti"], 1, "Il manque souvent un return après la première réponse."),
]
