"""Back-end · 8 : sécurité, performance et mise en service."""
from wk import *

S = Session("developpement-back-end-api", "c08-securiser-et-mettre-en-service", "Sécuriser et mettre en service",
            "CORS, limites, cache, journaux, conteneur, déploiement et surveillance", part="Mettre en service")

S.section("Entre « ça marche » et « c’est en ligne »",
    tbl(["Sur votre ordinateur", "En ligne"], [["un seul utilisateur, honnête", "des robots essaient des mots de passe dès le premier jour"], ["un redémarrage à la main", "une panne à 3 heures du matin"], ["les messages dans le terminal", "des journaux qu’il faut pouvoir chercher"], ["la base est vide", "100 000 lignes, et des données personnelles"]])
    + goals(["régler CORS et les en-têtes de sécurité ;", "limiter les abus ;", "mettre une réponse en cache ;", "emballer, déployer et surveiller l’API."]))

S.chapter("Protéger", "Les réglages que l’on oublie")
S.section("CORS : qui peut lire mes réponses ?", api("""
import express from "express";
export const app = express();
const ORIGINES = new Set(["https://souqly.ma", "http://localhost:5173"]);

app.use((req, res, next) => {
  const origine = req.get("Origin");
  res.vary("Origin");
  if (ORIGINES.has(origine)) {
    res.set("Access-Control-Allow-Origin", origine);
    res.set("Access-Control-Allow-Credentials", "true");          // autorise le cookie
  }
  if (req.method === "OPTIONS") {                                  // demande préalable du navigateur
    res.set("Access-Control-Allow-Methods", "GET,POST,PATCH,DELETE");
    res.set("Access-Control-Allow-Headers", "Content-Type");
    return res.sendStatus(204);
  }
  next();
});
app.get("/produits", (req, res) => res.json([]));
""", "cors.js", "[{ p: '/produits', h: { Origin: 'https://souqly.ma' }, note: 'depuis souqly.ma' }, { p: '/produits', h: { Origin: 'https://pirate.example' }, note: 'depuis un autre site' }]", entetes=["access-control-allow-origin"], size="xs") + co("key", "Ce que CORS fait vraiment", "Le serveur a répondu 200 dans les deux cas. Sans l’en-tête, c’est le <b>navigateur</b> qui refuse de donner la réponse à la page. CORS ne remplace donc aucun contrôle d’accès : curl l’ignore. En pratique, on utilise le paquet <code>cors</code>."))
S.section("Limiter les abus", api("""
import express from "express";
export const app = express();
app.use(express.json({ limit: "20kb" }));

function limiter({ max, fenetreMs, cle = (req) => req.ip }) {
  const compteurs = new Map();                       // plusieurs serveurs : Redis
  return (req, res, next) => {
    const k = cle(req), maintenant = Date.now();
    let c = compteurs.get(k);
    if (!c || c.fin <= maintenant) compteurs.set(k, (c = { n: 0, fin: maintenant + fenetreMs }));
    if (++c.n > max) {
      return res.status(429).set("Retry-After", String(Math.ceil((c.fin - maintenant) / 1000)))
        .json({ title: "Trop d'essais, attendez un peu" });
    }
    next();
  };
}

app.post("/connexion", limiter({ max: 3, fenetreMs: 60_000 }), (req, res) => res.sendStatus(401));
""", "limiter.js", "[1, 2, 3, 4].map((n) => ({ m: 'POST', p: '/connexion', json: {}, note: 'essai ' + n }))", size="xs") + co("tip", "Deux compteurs pour la connexion", "Un par adresse IP, un par compte. Un attaquant change facilement d’adresse ; il vise toujours le même compte."))
S.section("Les autres réglages", tbl(["Réglage", "Protège de"], [["<code>helmet()</code>", "ajoute une dizaine d’en-têtes de sécurité"], ["<code>express.json({ limit: \"20kb\" })</code>", "un corps énorme qui remplit la mémoire"], ["<code>app.disable(\"x-powered-by\")</code>", "l’annonce de votre technologie (fait aussi par helmet)"], ["<code>trust proxy</code>, réglé avec précision", "de fausses adresses IP derrière un proxy"], ["<code>npm audit</code>, Dependabot", "une dépendance avec une faille connue"], ["des secrets différents par environnement", "un test qui touche la production"]]))

S.chapter("Aller plus vite", "Ne pas refaire un travail déjà fait")
S.section("Le cache HTTP", api("""
import express from "express";
export const app = express();

app.get("/categories", (req, res) => {
  res.set("Cache-Control", "public, max-age=300");       // 5 minutes, partageable
  res.json(["Poterie", "Cuir", "Tapis"]);                // Express calcule un ETag
});
app.get("/mes-commandes", (req, res) => {
  res.set("Cache-Control", "private, no-store");         // jamais gardé
  res.json([]);
});
""", "cache.js", "['/categories', { p: '/categories', h: { 'Cache-Control': 'max-age=0', 'If-None-Match': 'W/\"1a-bgSzVoecYbEzmA2C1wTfFZ8m99U\"' }, note: 'copie déjà gardée' }, '/mes-commandes']", entetes=["cache-control", "etag"]) + tbl(["Réponse", "Réglage"], [["images et fichiers au nom unique", "<code>max-age=31536000, immutable</code>"], ["catalogue public", "quelques minutes"], ["données d’un client", "<code>private, no-store</code>"]]) + co("def", "ETag", "Une empreinte de la réponse. Le navigateur la renvoie ; si rien n’a changé, le serveur répond <code>304</code> sans corps : le navigateur réutilise sa copie."))
S.section("Le travail long part en arrière-plan", boxes([("API", "répond 202"), ("File", "garde la tâche", AMBER), ("Ouvrier", "fait le travail"), ("Base", "note le résultat", GREEN)], label="File de tâches") + tbl(["À faire en arrière-plan", "Pourquoi"], [["envoyer un email", "le service peut être lent ou en panne"], ["créer une facture en PDF", "un calcul bloque Node.js"], ["redimensionner une photo", "idem"]]) + co("key", "Prévoir l’échec", "Une tâche peut être exécutée deux fois. Elle doit donc pouvoir se répéter sans dommage, comme l’annulation de commande du cours de bases de données."), tag="Animé")

S.chapter("Mettre en ligne", "Le même programme, partout")
S.section("La configuration, vérifiée au démarrage", js("""
import { z } from "zod";

const Config = z.object({
  NODE_ENV: z.enum(["development", "test", "production"]).default("development"),
  PORT: z.coerce.number().int().default(3000),
  DATABASE_URL: z.url("Adresse de la base absente ou fausse"),
});

export function lireConfig(env) {
  const r = Config.safeParse(env);
  if (r.success) return r.data;
  for (const e of r.error.issues) console.log("Configuration :", e.path[0], "-", e.message);
  throw new Error("arrêt");
}

console.log(lireConfig({ DATABASE_URL: "postgres://localhost/souqly", PORT: "8080" }).PORT);
try { lireConfig({ PORT: "8080" }); } catch (e) { console.log(e.message); }
""", "config.js") + co("key", "Échouer tôt", "Mieux vaut un déploiement refusé avec un message clair qu’une API qui démarre et tombe à la première commande."))
S.section("L’image Docker", code("""
FROM node:24-slim AS deps
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev

FROM node:24-slim
WORKDIR /app
ENV NODE_ENV=production
COPY --from=deps /app/node_modules ./node_modules
COPY package.json ./
COPY src ./src
USER node
EXPOSE 3000
CMD ["node", "src/serveur.js"]
""", "Dockerfile", lang="bash") + tbl(["Ligne", "Pourquoi"], [["<code>npm ci --omit=dev</code>", "versions exactes, sans les outils de test"], ["<code>package*.json</code> copié d’abord", "les dépendances restent en cache si seul le code change"], ["<code>USER node</code>", "le programme n’est pas administrateur du conteneur"], ["<code>.dockerignore</code>", "ni <code>.env</code>, ni <code>node_modules</code>, ni <code>.git</code> dans l’image"]]))
S.section("S’arrêter proprement", js("""
import { createServer } from "node:http";

const serveur = createServer((req, res) => setTimeout(() => res.end("commande enregistrée"), 300));

function arreter(signal) {
  console.log(signal, "reçu : plus de nouvelle connexion");
  serveur.close(() => {
    console.log("requêtes finies, on ferme la base");      // await pool.end()
  });                                                      // plus rien à faire : Node.js s'arrête
  setTimeout(() => process.exit(1), 10_000).unref();         // au pire, dix secondes
}
process.on("SIGTERM", () => arreter("SIGTERM"));

serveur.listen(0, () => {
  fetch(`http://localhost:${serveur.address().port}`, { headers: { connection: "close" } })
    .then((r) => r.text()).then((t) => console.log("client :", t));
  setTimeout(() => process.kill(process.pid, "SIGTERM"), 100);    // simule un déploiement
});
""", "arret.js", size="xs") + co("key", "Aucune commande coupée", "À chaque déploiement, l’hébergeur envoie SIGTERM à l’ancienne version. Elle finit les requêtes en cours, puis s’arrête."))
S.section("Savoir ce qui se passe", code("""
{"niveau":"info","id":"r-8f2a","methode":"POST","chemin":"/commandes","statut":201,"ms":38,"client":1}
{"niveau":"erreur","id":"r-8f2b","chemin":"/commandes","statut":500,"message":"connect ECONNREFUSED"}
""", "journal (une ligne JSON par requête)", lang="json") + tbl(["Signal", "Question", "Alerte"], [["taux d’erreurs 5xx", "l’API marche-t-elle ?", "plus de 1 % pendant 5 minutes"], ["temps de réponse, 95ᵉ centile", "est-elle lente pour certains ?", "plus d’une seconde"], ["<code>GET /sante</code>", "répond-elle, base comprise ?", "deux échecs de suite"], ["connexions du pool", "va-t-elle saturer ?", "plus de 80 %"]]) + co("warn", "Jamais dans un journal", "Mot de passe, jeton, cookie, numéro de carte. Et les données personnelles, seulement si elles sont nécessaires : la loi 09-08 s’applique aussi aux journaux."))
S.section("Où déployer ?", tbl(["Solution", "Vous gérez", "Convient à"], [["plateforme (Render, Railway, Fly.io…)", "le code et la configuration", "un projet étudiant, une jeune entreprise"], ["un serveur (VPS) et Docker Compose", "le système, les mises à jour, HTTPS", "apprendre, garder la main sur les coûts"], ["Kubernetes", "beaucoup de choses", "une équipe avec de nombreux services"]]) + co("tip", "La base", "Prenez une base gérée, avec sauvegardes automatiques. Vérifiez la région : elle fixe le temps de réponse et le pays où sont les données. Les offres et les prix changent, comparez-les au moment de choisir."))

S.vote("CORS protège-t-il ?", "Une API n’autorise que https://souqly.ma dans CORS. Un attaquant l’appelle avec un script Python. Que se passe-t-il ?", ["La requête est refusée par CORS", "Elle passe : CORS ne concerne que les navigateurs", "Le script s’arrête", "Le serveur renvoie 403"], "B", "CORS est appliqué par le navigateur pour protéger ses utilisateurs. L’API doit vérifier elle-même l’identité et les droits.")
S.exercise(1, "La liste avant ouverture", "<p>Votre API sera publique demain. Donnez huit vérifications, de la plus grave à la moins grave.</p>", corr(["Les droits sont testés, route par route.", "Aucun secret dans Git ; ceux de production sont nouveaux.", "Toutes les requêtes SQL sont paramétrées.", "HTTPS partout, cookies <code>Secure</code> et <code>HttpOnly</code>.", "Une sauvegarde automatique, déjà restaurée une fois.", "Une limite d’essais sur la connexion.", "Les erreurs 500 ne montrent aucun détail.", "Une alerte arrive sur votre téléphone quand <code>/sante</code> échoue."], animate=False), 8)
S.exercise(2, "Choisir le cache", "<p>Quel <code>Cache-Control</code> pour : (a) <code>/assets/logo.8f3a.svg</code>, (b) la liste des produits, (c) le profil du client, (d) la réponse d’un POST ?</p>", corr(["(a) <code>public, max-age=31536000, immutable</code> : le nom change avec le contenu", "(b) <code>public, max-age=60</code> : une minute de retard est acceptable", "(c) <code>private, no-store</code>", "(d) rien à mettre en cache : <code>no-store</code>"]), 5)
S.exercise(3, "Trois heures du matin", "<p>Alerte : 40 % de réponses 500 depuis dix minutes. Le journal répète « timeout exceeded when trying to connect ». Un déploiement a eu lieu il y a douze minutes. Que faites-vous ?</p>", corr(["Arrêter les dégâts : revenir à la version précédente, tout de suite.", "Vérifier que le taux d’erreurs redescend.", "Chercher la cause : le message vient du pool, qui n’a plus de connexion libre.", "Lire la différence entre les deux versions : un <code>pool.connect()</code> sans <code>release()</code>, ou une requête devenue lente ?", "Écrire un test qui reproduit le défaut, corriger, redéployer, puis rédiger un court compte rendu sans blâme."]), 8)
S.section("Projet Souqly · étape 8", project("Mettez votre API en ligne.", ["Vérifiez la configuration au démarrage et l’arrêt propre.", "Construisez l’image Docker et lancez-la avec la base dans Docker Compose.", "Déployez avec les migrations, puis testez depuis un téléphone.", "Branchez une surveillance de <code>/sante</code>."],
    "vous arrêtez la base : <code>/sante</code> échoue, l’alerte arrive, puis tout repart sans toucher à l’API."), tag="Projet")
S.section("L’essentiel", ul(["CORS protège les visiteurs, pas l’API.", "Limiter les essais, la taille et la durée.", "Configuration vérifiée au démarrage, arrêt propre à la fin.", "Un journal sans secret, une alerte utile, un retour arrière facile."]), tag="Résumé")

QUIZ = [
    ("Qui applique la règle CORS ?", ["Le serveur", "Le navigateur", "La base", "Le système"], 1, "Le serveur donne ses règles ; c’est le navigateur qui bloque la lecture de la réponse."),
    ("Quel code renvoyer après trop d’essais de connexion ?", ["401", "403", "429", "503"], 2, "429 Too Many Requests, avec l’en-tête Retry-After."),
    ("Quel réglage pour la page « mes commandes » ?", ["public, max-age=300", "immutable", "private, no-store", "Aucun"], 2, "Une donnée personnelle ne doit rester dans aucun cache partagé."),
    ("Pourquoi vérifier la configuration au démarrage ?", ["Pour démarrer plus vite", "Pour qu’un oubli bloque le déploiement et non un client", "Parce que Docker l’exige", "Pour que les secrets ne soient pas lisibles dans l’image"], 1, "L’erreur est vue tout de suite, avec le nom de la variable manquante."),
    ("Que fait une API bien écrite quand elle reçoit SIGTERM ?", ["Elle s’arrête tout de suite", "Elle finit les requêtes en cours, puis s’arrête", "Elle l’ignore", "Elle coupe les requêtes, puis redémarre"], 1, "Aucune commande n’est coupée pendant un déploiement."),
    ("Que ne faut-il jamais écrire dans un journal ?", ["Le code de statut", "La durée", "Un jeton de session", "Le chemin"], 2, "Celui qui lit le journal pourrait se connecter à la place du client."),
]
