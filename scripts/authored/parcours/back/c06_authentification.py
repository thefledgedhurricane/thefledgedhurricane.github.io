"""Back-end · 6 : comptes, sessions et droits."""
from wk import *

MDP = """import { randomBytes, scrypt as scryptCb, timingSafeEqual } from "node:crypto";
import { promisify } from "node:util";
const scrypt = promisify(scryptCb);
const R = { N: 2 ** 17, r: 8, p: 1, maxmem: 256 * 1024 * 1024 };
export async function hacher(m) { const s = randomBytes(16); return s.toString("base64") + ":" + (await scrypt(m, s, 32, R)).toString("base64"); }
export async function verifier(m, h) { const [s, c] = h.split(":").map((x) => Buffer.from(x, "base64")); return timingSafeEqual(c, await scrypt(m, s, 32, R)); }
"""
SCENARIO = """import { app } from "./sessions.js";
const s = app.listen(0); await new Promise((r) => s.once("listening", r));
const url = "http://127.0.0.1:" + s.address().port;
let cookie = "";
const va = async (m, p, json, note = "") => {
  const r = await fetch(url + p, { method: m, headers: { "content-type": "application/json", cookie }, body: json && JSON.stringify(json) });
  const c = r.headers.get("set-cookie");
  console.log(m, p + (note && "  (" + note + ")"), " →  " + r.status, await r.text());
  if (c) { console.log("  set-cookie: " + c.replace(/sid=[^;]{12,}/, (x) => x.slice(0, 10) + "…").replace(/Expires=[^;]+; ?/, "")); if (r.status === 200) cookie = c.split(";")[0]; }
};
const bon = { email: "nadia@example.com", motDePasse: "tajine-bleu-42" };
await va("GET", "/moi");
await va("POST", "/connexion", { ...bon, motDePasse: "123456" }, "mauvais mot de passe");
await va("POST", "/connexion", bon);
await va("GET", "/moi", undefined, "avec le cookie");
await va("POST", "/deconnexion");
await va("GET", "/moi", undefined, "avec l'ancien cookie");
process.exit(0);
"""

S = Session("developpement-back-end-api", "c06-authentification-et-droits", "Authentification et droits",
            "Mots de passe hachés, sessions, jetons et contrôle d’accès", part="Données et sécurité")

S.section("Deux questions différentes",
    cols(co("def", "Authentification", "<b>Qui êtes-vous ?</b> Un email et un mot de passe, un code reçu par téléphone, une clé d’accès. En cas d’échec : 401."), co("def", "Autorisation", "<b>Avez-vous le droit ?</b> Amina modifie ses produits, pas ceux de Youssef. En cas d’échec : 403 ou 404."))
    + qbox("À l’aéroport, le passeport dit qui vous êtes. La carte d’embarquement dit dans quel avion vous pouvez monter.")
    + goals(["enregistrer un mot de passe sans le connaître ;", "ouvrir, vérifier et fermer une session ;", "comparer sessions et jetons ;", "vérifier les droits sur chaque ressource."]))

S.chapter("Les mots de passe", "Le serveur ne doit pas pouvoir les lire")
S.section("Hacher, avec un sel", js("""
import { randomBytes, scrypt as scryptCb, timingSafeEqual } from "node:crypto";
import { promisify } from "node:util";
const scrypt = promisify(scryptCb);
const REGLAGE = { N: 2 ** 17, r: 8, p: 1, maxmem: 256 * 1024 * 1024 };

export async function hacher(motDePasse) {
  const sel = randomBytes(16);
  const cle = await scrypt(motDePasse, sel, 32, REGLAGE);
  return `${sel.toString("base64")}:${cle.toString("base64")}`;
}

export async function verifier(motDePasse, stocke) {
  const [sel, cle] = stocke.split(":").map((x) => Buffer.from(x, "base64"));
  return timingSafeEqual(cle, await scrypt(motDePasse, sel, 32, REGLAGE));
}

const a = await hacher("tajine-bleu-42"), b = await hacher("tajine-bleu-42");
console.log("même mot de passe, même résultat ?", a === b);
console.log("bon mot de passe :", await verifier("tajine-bleu-42", a));
console.log("mauvais           :", await verifier("tajine-bleu-43", a));
""", "motdepasse.js", size="xs") + tbl(["Élément", "Rôle"], [["hachage", "ne se calcule que dans un sens"], ["sel, différent pour chacun", "deux personnes au même mot de passe ont deux résultats"], ["calcul volontairement lent", "tester des milliards de mots coûte trop cher"]]))
S.section("Ce qui ne convient pas", tbl(["Méthode", "Problème"], [["en clair", "une fuite donne tout, y compris l’accès à d’autres sites"], ["chiffré", "la clé est sur le même serveur"], ["SHA-256 seul", "trop rapide : des milliards d’essais par seconde"], ["Argon2id, scrypt, bcrypt", "conçus pour cela : <b>à utiliser</b>"]]) + co("tip", "Règles pour l’utilisateur", "Une longueur minimale de 12 caractères, et le refus des mots de passe déjà volés, valent mieux qu’une majuscule et un symbole obligatoires. Autorisez le collage : il aide les gestionnaires de mots de passe."))

S.chapter("Rester connecté", "HTTP n’a pas de mémoire, le cookie en donne une")
S.section("Le trajet d’une session", boxes([("Connexion", "email, mot de passe"), ("Serveur", "crée la session"), ("Cookie", "identifiant au hasard", AMBER), ("Requête", "renvoie le cookie"), ("Serveur", "retrouve le client", GREEN)], label="Trajet d’une session")
    + tbl(["Réglage du cookie", "Protège de"], [["<code>HttpOnly</code>", "un script injecté (XSS) ne peut pas le lire"], ["<code>Secure</code>", "il ne part qu’en HTTPS"], ["<code>SameSite=Lax</code>", "un autre site ne l’envoie pas avec ses formulaires (CSRF)"], ["<code>Max-Age</code>", "une session oubliée sur un ordinateur partagé"]]), tag="Animé")
S.section("Connexion, profil, déconnexion", js("""
import express from "express";
import { createHash, randomBytes } from "node:crypto";
import { hacher, verifier } from "./motdepasse.js";

const clients = [{ id: 1, nom: "Nadia", email: "nadia@example.com", hache: await hacher("tajine-bleu-42") }];
const FAUX = await hacher("personne");                          // pour un temps de réponse semblable
const sessions = new Map();                                     // en vrai : une table
const empreinte = (jeton) => createHash("sha256").update(jeton).digest("hex");
const jetonDe = (req) => /(?:^|; )sid=([^;]+)/.exec(req.get("Cookie") ?? "")?.[1] ?? "";
const COOKIE = { httpOnly: true, secure: true, sameSite: "lax", maxAge: 7 * 24 * 3600 * 1000, path: "/" };

export const app = express();
app.use(express.json());

app.post("/connexion", async (req, res) => {
  const { email = "", motDePasse = "" } = req.body;
  const client = clients.find((c) => c.email === String(email).toLowerCase());
  const bon = await verifier(String(motDePasse), client?.hache ?? FAUX);
  if (!client || !bon) return res.status(401).json({ title: "Email ou mot de passe incorrect" });

  const jeton = randomBytes(32).toString("base64url");
  sessions.set(empreinte(jeton), { clientId: client.id, fin: Date.now() + COOKIE.maxAge });
  res.cookie("sid", jeton, COOKIE).json({ nom: client.nom });
});

export function exigerConnexion(req, res, next) {
  const s = sessions.get(empreinte(jetonDe(req)));
  if (!s || s.fin < Date.now()) return res.status(401).json({ title: "Connectez-vous" });
  req.client = clients.find((c) => c.id === s.clientId);
  next();
}

app.get("/moi", exigerConnexion, (req, res) => res.json({ id: req.client.id, nom: req.client.nom }));
app.post("/deconnexion", (req, res) => {
  sessions.delete(empreinte(jetonDe(req)));
  res.clearCookie("sid", { ...COOKIE, maxAge: undefined }).sendStatus(204);
});
""", "sessions.js", size="xs", files={"motdepasse.js": MDP}, run=SCENARIO))
S.section("Ce qu’il faut remarquer", tbl(["Dans le code", "Pourquoi"], [["le même message pour un email inconnu et un mot de passe faux", "on ne révèle pas qui est inscrit"], ["un hachage calculé même sans compte", "le temps de réponse ne révèle rien non plus"], ["un jeton de 32 octets au hasard", "impossible à deviner"], ["on garde l’empreinte du jeton, pas le jeton", "une copie volée de la table ne permet pas de se connecter"], ["un nouveau jeton à chaque connexion", "un ancien jeton ne peut pas être imposé à la victime"]]))

S.chapter("Les jetons signés", "JWT : l’autre solution")
S.section("Un JWT, c’est quoi ?", js("""
import { SignJWT, jwtVerify } from "jose";

const cle = new TextEncoder().encode("une-cle-de-demonstration-de-32-octets");   // en vrai : au hasard, dans .env

const jwt = await new SignJWT({ role: "artisan" })
  .setProtectedHeader({ alg: "HS256" }).setSubject("2").setIssuer("souqly")
  .setExpirationTime("15m").sign(cle);

console.log("parties :", jwt.split(".").length);
console.log("lisible par tous :", JSON.parse(atob(jwt.split(".")[1])).role);

const { payload } = await jwtVerify(jwt, cle, { issuer: "souqly", algorithms: ["HS256"] });
console.log("vérifié, client", payload.sub);

const [t, , s] = jwt.split(".");
const triche = [t, btoa(JSON.stringify({ ...payload, role: "admin" })).replace(/=+$/, ""), s].join(".");
console.log(await jwtVerify(triche, cle).catch((e) => "refusé : " + e.code));
""", "jwt.js", size="xs") + co("warn", "Signé ne veut pas dire secret", "Tout le monde peut lire le contenu d’un JWT. La signature empêche seulement de le modifier. N’y mettez ni mot de passe, ni donnée personnelle."))
S.section("Session ou JWT ?", tbl(["", "Session en base", "JWT"], [["À chaque requête", "une lecture dans la base", "un calcul, sans base"], ["Déconnexion immédiate", "on supprime la ligne", "difficile avant l’expiration"], ["Changement de rôle", "immédiat", "au prochain jeton"], ["Bon usage", "un site et son API", "des services qui se font confiance, durée courte"]]) + co("key", "Notre choix : la session", "Souqly a un site et une API. Une lecture indexée prend moins d’une milliseconde, et on peut fermer toutes les sessions d’un compte volé.") + co("warn", "Pas dans localStorage", "Un jeton rangé là est lisible par n’importe quel script de la page. Un cookie <code>HttpOnly</code> ne l’est pas."))

S.chapter("Les droits", "La faille la plus fréquente des API")
S.section("Vérifier la ressource, pas seulement la connexion", api("""
import express from "express";
import { db } from "./db.js";
export const app = express();
app.use(express.json());
app.use((req, res, next) => { req.artisan = Number(req.get("X-Artisan")); next(); });   // simplifié

app.patch("/v1/produits/:id", async (req, res) => {                 // oublie de vérifier
  const { rowCount } = await db.query("UPDATE produits SET prix = $1 WHERE id = $2", [req.body.prix, req.params.id]);
  res.sendStatus(rowCount ? 204 : 404);
});

app.patch("/v2/produits/:id", async (req, res) => {                 // le droit est dans la requête
  const { rowCount } = await db.query(
    "UPDATE produits SET prix = $1 WHERE id = $2 AND artisan_id = $3", [req.body.prix, req.params.id, req.artisan]);
  res.sendStatus(rowCount ? 204 : 404);
});
""", "droits.js", "[{ m: 'PATCH', p: '/v1/produits/1', json: { prix: 1 }, h: { 'X-Artisan': '2' }, note: 'Youssef, produit d’Amina' }, { m: 'PATCH', p: '/v2/produits/1', json: { prix: 1 }, h: { 'X-Artisan': '2' }, note: 'Youssef, produit d’Amina' }, { m: 'PATCH', p: '/v2/produits/3', json: { prix: 430 }, h: { 'X-Artisan': '2' }, note: 'son produit' }]", db=True, size="xs") + co("warn", "Changer un chiffre dans l’adresse", "Sur la première route, Youssef a mis le tajine d’Amina à 1 dirham. Cette faille s’appelle BOLA, ou IDOR ; elle est en tête du classement OWASP des API."))
S.section("Rôles et règles", tbl(["Action", "Visiteur", "Client", "Artisan", "Administration"], [["voir les produits", "oui", "oui", "oui", "oui"], ["commander", "non", "oui", "oui", "non"], ["modifier un produit", "non", "non", "<b>les siens</b>", "oui"], ["voir une commande", "non", "<b>les siennes</b>", "celles de ses produits", "oui"], ["bloquer un compte", "non", "non", "non", "oui"]]) + co("key", "Refuser par défaut", "Écrivez ce tableau avant le code. Une route sans règle écrite doit être fermée, pas ouverte. Et chaque case « non » mérite un test."))

S.vote("Quelle faille ?", "GET /factures/881 affiche ma facture. J’essaie /factures/882 et je vois celle d’un autre client. Que manque-t-il ?", ["L’authentification", "Le contrôle d’accès sur la ressource", "HTTPS", "Un mot de passe plus long"], "B", "Je suis bien connecté. Le serveur n’a pas vérifié que la facture m’appartient. Un identifiant impossible à deviner gênerait l’attaque, sans la corriger.")
S.exercise(1, "Relire une connexion", "<p>Trouvez au moins quatre problèmes.</p>" + code("""
app.get("/login", async (req, res) => {
  const { email, mdp } = req.query;
  const { rows } = await db.query(`SELECT * FROM clients WHERE email='${email}'`);
  if (!rows[0]) return res.send("Email inconnu");
  if (sha256(mdp) !== rows[0].mdp) return res.send("Mot de passe faux");
  res.cookie("client_id", rows[0].id);
  res.json(rows[0]);
});
""", "login.js", lang="js"), corr(["GET : le mot de passe reste dans l’historique et dans les journaux. Il faut POST.", "Injection SQL sur l’email.", "Deux messages différents : on peut savoir qui est inscrit. Et le statut est 200.", "SHA-256 est trop rapide, et il n’y a pas de sel.", "Le cookie est l’identifiant du client : je le change en 2 et je deviens quelqu’un d’autre.", "<code>res.json(rows[0])</code> envoie aussi le mot de passe haché."]), 10)
S.exercise(2, "Mot de passe oublié", "<p>Décrivez les étapes, côté serveur, pour réinitialiser un mot de passe sans affaiblir le compte.</p>", corr(["Répondre toujours « si un compte existe, un email est parti ».", "Créer un jeton au hasard de 32 octets, garder son empreinte, avec une fin dans 30 minutes.", "Envoyer un lien en HTTPS qui contient le jeton.", "À l’utilisation : vérifier l’empreinte et la date, changer le mot de passe, supprimer le jeton.", "Fermer toutes les sessions du compte et prévenir par email."]), 8)
S.exercise(3, "Écrire la règle", "<p>Un artisan peut lire une commande seulement si elle contient un de ses produits, et il ne voit que ses propres lignes. Écrivez la requête.</p>", sql("""
-- $1 : commande demandée, $2 : artisan connecté ; ici, la commande 3 pour Brahim (4)
SELECT c.id, c.statut, p.nom, l.quantite
FROM commandes c
JOIN lignes_commande l ON l.commande_id = c.id
JOIN produits p        ON p.id = l.produit_id
WHERE c.id = 3 AND p.artisan_id = 4;
""", "commande_artisan.sql") + co("key", "Zéro ligne donne 404", "Le droit est dans la requête. La route ne peut pas oublier de le vérifier, et le tapis de Khadija, dans la même commande, n’apparaît pas."), 8)
S.section("Projet Souqly · étape 6", project("Ouvrez des comptes, et fermez les portes.", ["Créez <code>POST /inscription</code>, <code>/connexion</code> et <code>/deconnexion</code>.", "Rangez les sessions dans une table, avec leur date de fin.", "Écrivez le tableau des droits de toutes vos routes.", "Essayez de lire et de modifier les données d’un autre compte."],
    "toutes vos attaques reçoivent 401, 403 ou 404, et aucune réponse ne contient un mot de passe haché."), tag="Projet")
S.section("L’essentiel", ul(["Un mot de passe se hache avec Argon2id, scrypt ou bcrypt.", "Cookie <code>HttpOnly</code>, <code>Secure</code>, <code>SameSite</code>, et jeton au hasard.", "Un JWT est signé, pas secret.", "Être connecté ne suffit pas : vérifier le droit sur chaque ressource."]), tag="Résumé")

QUIZ = [
    ("À quoi sert le sel d’un mot de passe ?", ["À pouvoir retrouver le mot de passe avec une clé", "À rendre différents deux hachages du même mot de passe", "À l’allonger pour l’utilisateur", "À le retrouver plus tard"], 1, "L’attaquant ne peut plus préparer une table de résultats valable pour tous."),
    ("Pourquoi SHA-256 seul ne convient-il pas ?", ["On peut l’inverser avec une clé", "Il est trop rapide à calculer", "Il est trop long", "Il est interdit"], 1, "Une carte graphique peut essayer des milliards de mots par seconde."),
    ("Que fait l’option HttpOnly d’un cookie ?", ["Elle le limite aux connexions HTTPS", "Elle empêche JavaScript de le lire", "Elle limite sa durée", "Elle le chiffre"], 1, "Un script injecté ne peut pas voler le cookie de session."),
    ("Le contenu d’un JWT signé est…", ["chiffré, et lisible seulement avec la clé du serveur", "lisible par tous, mais non modifiable sans la clé", "modifiable par tous", "effacé après lecture"], 1, "La signature protège l’intégrité, pas la confidentialité."),
    ("Un artisan connecté modifie le produit d’un autre en changeant l’identifiant. Quel contrôle manque ?", ["La connexion de l’artisan", "Le droit sur cette ressource", "Le format JSON", "Le cache"], 1, "Il faut vérifier que le produit appartient à l’artisan, par exemple dans le WHERE."),
    ("Quel est un avantage d’une session en base sur un JWT ?", ["Elle ne demande aucune lecture", "On peut la fermer tout de suite", "Elle fonctionne sans cookie", "Elle ne peut pas être volée"], 1, "Supprimer la ligne suffit ; un JWT reste valable jusqu’à son expiration."),
]
