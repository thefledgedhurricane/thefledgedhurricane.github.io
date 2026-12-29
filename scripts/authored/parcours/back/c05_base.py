"""Back-end · 5 : relier l’API à PostgreSQL."""
from wk import *

S = Session("developpement-back-end-api", "c05-relier-la-base-de-donnees", "Relier la base de données",
            "Pool de connexions, requêtes paramétrées, dépôts et transactions", part="Données et sécurité")

S.section("Du tableau en mémoire à la vraie base",
    lead("Jusqu’ici, vos produits vivent dans un tableau : un redémarrage les efface. Vous allez relier l’API à la base du cours précédent.")
    + boxes([("Route", "HTTP"), ("Service", "règles"), ("Dépôt", "SQL", AMBER), ("Pool", "connexions"), ("PostgreSQL", "données", GREEN)], label="De la route à la base")
    + goals(["ouvrir un pool et le régler ;", "écrire des requêtes paramétrées ;", "isoler le SQL dans un dépôt ;", "passer une commande dans une transaction."]), tag="Animé")

S.chapter("Se connecter", "Une réserve de connexions prêtes")
S.section("Le pool", code("""
// src/db.js
import pg from "pg";

const pool = new pg.Pool({
  connectionString: process.env.DATABASE_URL,
  max: 10,                          // connexions ouvertes au plus
  connectionTimeoutMillis: 5_000,   // n'attend pas une connexion sans fin
  statement_timeout: 10_000,        // arrête une requête trop longue
});

export const db = {
  query: (texte, valeurs) => pool.query(texte, valeurs),
};

export async function transaction(travail) {
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    const resultat = await travail(client);
    await client.query("COMMIT");
    return resultat;
  } catch (erreur) {
    await client.query("ROLLBACK");
    throw erreur;
  } finally {
    client.release();               // toujours rendre la connexion
  }
}
""", "src/db.js", lang="js", size="xs") + co("def", "Pool", "Ouvrir une connexion est lent. Le pool en garde quelques-unes ouvertes et les prête, le temps d’une requête.")
    + caption("Dans ce chapitre, les exemples sont exécutés avec un fichier db.js qui a la même interface, sur une base PostgreSQL en mémoire."))
S.section("Combien de connexions ?", tbl(["Situation", "Effet"], [["pool trop petit", "les requêtes font la queue"], ["pool trop grand", "la base refuse des connexions, ou ralentit pour tous"], ["4 serveurs × 10 connexions", "40 connexions ouvertes sur la base"], ["une connexion jamais rendue", "le pool se vide, puis l’API ne répond plus"]]) + co("warn", "Le symptôme", "L’API marche une heure, puis toutes les routes attendent. Cherchez un <code>pool.connect()</code> sans <code>release()</code> dans un <code>finally</code>."))

S.chapter("Interroger sans danger", "Le texte de la requête et les valeurs voyagent séparément")
S.section("L’injection SQL, en vrai", js("""
import { db } from "./db.js";

const saisie = "x' OR '1'='1";                 // tapé dans le champ de recherche

const colle = await db.query(`SELECT nom, email FROM clients WHERE nom = '${saisie}'`);
console.log("texte collé   :", colle.rows.length, "clients exposés");

const sur = await db.query("SELECT nom, email FROM clients WHERE nom = $1", [saisie]);
console.log("avec paramètre :", sur.rows.length, "client");
""", "injection.js", files={"db.js": DB, "souqly.sql": (HERE / "souqly.sql").read_text(encoding="utf-8")}) + co("key", "La règle, sans exception", "Une valeur va toujours dans le tableau des paramètres. La base reçoit d’abord la requête, puis les valeurs : une valeur ne peut plus devenir du code. Échapper les apostrophes soi-même ne suffit pas."))
S.section("Une liste de valeurs", js("""
import { db } from "./db.js";

const ids = [1, 3, 5];
const { rows } = await db.query(
  "SELECT id, nom, prix FROM produits WHERE id = ANY($1::int[]) ORDER BY id", [ids]);
console.log(rows);
""", "liste.js", files={"db.js": DB, "souqly.sql": (HERE / "souqly.sql").read_text(encoding="utf-8")}) + co("warn", "Le prix est un texte", "Le pilote rend <code>numeric</code> en texte, car un nombre JavaScript ne peut pas tout représenter exactement. Laissez la base faire les calculs d’argent, ou comptez en centimes. Pour un simple affichage, <code>Number(prix)</code> convient."))

S.chapter("Le dépôt", "Tout le SQL d’un sujet au même endroit")
S.section("Un dépôt et son service", js("""
import { db } from "./db.js";

// produits.depot.js : du SQL, rien d'autre
const depot = {
  async lire(id) {
    const { rows } = await db.query(
      `SELECT p.id, p.nom, p.prix, p.stock, a.nom AS artisan
       FROM produits p JOIN artisans a ON a.id = p.artisan_id WHERE p.id = $1`, [id]);
    return rows[0] ?? null;
  },
  async changerPrix(id, prix) {
    const { rowCount } = await db.query("UPDATE produits SET prix = $2 WHERE id = $1", [id, prix]);
    return rowCount === 1;
  },
};

// produits.service.js : la règle du métier
async function baisserPrix(id, pourcent) {
  if (pourcent > 50) throw new Error("Réduction limitée à 50 %");
  const p = await depot.lire(id);
  if (!p) throw new Error("Produit introuvable");
  await depot.changerPrix(id, (Number(p.prix) * (1 - pourcent / 100)).toFixed(2));
  return depot.lire(id);
}

console.log(await baisserPrix(5, 10));
console.log(await baisserPrix(5, 80).catch((e) => e.message));
""", "depot.js", files={"db.js": DB, "souqly.sql": (HERE / "souqly.sql").read_text(encoding="utf-8")}, size="xs") + co("tip", "Le gain", "Le jour où la table change, un seul fichier est à modifier. Et la règle des 50 % se teste avec un faux dépôt, sans base."))
S.section("SQL direct ou ORM ?", tbl(["", "SQL et pilote", "Constructeur de requêtes", "ORM"], [["Exemple", "pg", "Kysely, Knex", "Prisma, Drizzle, TypeORM"], ["On écrit", "du SQL", "du SQL en JavaScript", "des objets et des méthodes"], ["Force", "tout est possible", "types vérifiés, requêtes composables", "rapide pour le CRUD, migrations fournies"], ["Limite", "plus de code répété", "une syntaxe de plus", "requêtes parfois inattendues, N + 1 caché"]]) + co("key", "Dans ce cours : SQL", "Un ORM écrit du SQL à votre place. Il faut savoir le lire pour comprendre pourquoi une page est lente."))

S.chapter("Passer une commande", "Plusieurs écritures, une transaction")
S.section("Le service de commande", api("""
import express from "express";
import { db, transaction } from "./db.js";

async function commander(clientId, lignes) {
  return transaction(async (tx) => {
    const { rows: [c] } = await tx.query(
      `INSERT INTO commandes (client_id, passee_le, statut)
       VALUES ($1, current_date, 'en attente') RETURNING id`, [clientId]);

    for (const l of [...lignes].sort((a, b) => a.produit_id - b.produit_id)) {
      const { rows: [p] } = await tx.query(
        `UPDATE produits SET stock = stock - $2 WHERE id = $1 AND stock >= $2
         RETURNING prix`, [l.produit_id, l.quantite]);
      if (!p) throw Object.assign(new Error(`Stock insuffisant : produit ${l.produit_id}`), { statut: 409 });
      await tx.query("INSERT INTO lignes_commande VALUES ($1, $2, $3, $4)",
        [c.id, l.produit_id, l.quantite, p.prix]);
    }
    const { rows: [t] } = await tx.query(
      "SELECT sum(quantite * prix_unitaire) AS total FROM lignes_commande WHERE commande_id = $1", [c.id]);
    return { id: c.id, total: t.total };
  });
}

export const app = express();
app.use(express.json());
app.post("/commandes", async (req, res) => res.status(201).json(await commander(1, req.body.lignes)));
app.get("/etat", async (req, res) => {
  const { rows } = await db.query("SELECT (SELECT count(*)::int FROM commandes) AS commandes, stock FROM produits WHERE id = 1");
  res.json(rows[0]);
});
app.use((e, req, res, next) => res.status(e.statut ?? 500).json({ title: e.message }));
""", "commander.js", "[{ m: 'POST', p: '/commandes', json: { lignes: [{ produit_id: 1, quantite: 2 }, { produit_id: 3, quantite: 1 }] } }, '/etat', { m: 'POST', p: '/commandes', json: { lignes: [{ produit_id: 1, quantite: 2 }, { produit_id: 4, quantite: 1 }] }, note: 'babouches épuisées' }, '/etat']", db=True, size="xs"))
S.section("Ce qu’il faut remarquer", tbl(["Dans le code", "Pourquoi"], [["<code>stock &gt;= $2</code> dans l’UPDATE", "deux clients ne vendent pas la même pièce"], ["<code>RETURNING prix</code>", "le prix vient de la base, <b>jamais</b> du navigateur"], ["tri par <code>produit_id</code>", "même ordre de verrouillage pour tous : pas d’interblocage"], ["<code>throw</code> dans la transaction", "déclenche le ROLLBACK : la seconde commande n’a rien laissé, le stock est resté à 10"], ["<code>tx.query</code>, pas <code>db.query</code>", "<code>db</code> utiliserait une autre connexion, hors de la transaction"]]))

S.vote("Où est le bug ?", "Dans une transaction, une des écritures utilise db.query au lieu de tx.query. Que se passe-t-il en cas d’erreur ?", ["Tout est annulé", "Cette écriture reste, les autres sont annulées", "Rien n’est annulé", "Le serveur s’arrête"], "B", "Elle est partie sur une autre connexion du pool, en dehors de la transaction. Elle est validée aussitôt.")
S.exercise(1, "Rendre sûre une recherche", "<p>Corrigez cette fonction. Le tri vient du visiteur.</p>" + code("""
const chercher = (texte, tri) => db.query(
  "SELECT * FROM produits WHERE nom ILIKE '%" + texte + "%' ORDER BY " + tri);
""", "recherche.js", lang="js"), js("""
import { db } from "./db.js";

const TRIS = new Map([["prix", "prix"], ["nom", "nom"]]);

const chercher = (texte, tri) => db.query(
  `SELECT id, nom, prix FROM produits WHERE nom ILIKE $1 ORDER BY ${TRIS.get(tri) ?? "id"}, id`,
  [`%${texte}%`]);

console.log((await chercher("cuir", "prix; DROP TABLE produits")).rows);
""", "recherche.js", files={"db.js": DB, "souqly.sql": (HERE / "souqly.sql").read_text(encoding="utf-8")}) + co("tip", "Un détail", "Le visiteur peut encore taper <code>%</code>, qui veut dire « n’importe quoi ». Ce n’est pas une faille ici, seulement une recherche plus large."), 8)
S.exercise(2, "Éviter le N + 1", "<p>Vous avez une liste de commandes. Chargez leurs lignes en une seule requête, puis rangez-les dans chaque commande.</p>", js("""
import { db } from "./db.js";

const { rows: commandes } = await db.query("SELECT id, statut FROM commandes WHERE client_id = $1 ORDER BY id", [1]);
const { rows: lignes } = await db.query(
  `SELECT l.commande_id, p.nom, l.quantite FROM lignes_commande l JOIN produits p ON p.id = l.produit_id
   WHERE l.commande_id = ANY($1::int[]) ORDER BY p.nom`, [commandes.map((c) => c.id)]);

const parCommande = Map.groupBy(lignes, (l) => l.commande_id);
for (const c of commandes) c.lignes = (parCommande.get(c.id) ?? []).map((l) => `${l.quantite} × ${l.nom}`);
console.log(commandes);
""", "grouper.js", files={"db.js": DB, "souqly.sql": (HERE / "souqly.sql").read_text(encoding="utf-8")}) + co("key", "Deux requêtes, quel que soit le nombre de commandes", "C’est aussi ce que font les ORM quand on leur demande d’inclure une relation."), 10)
S.exercise(3, "La connexion perdue", "<p>Pourquoi cette route bloque-t-elle l’API après dix erreurs ?</p>" + code("""
app.post("/transfert", async (req, res) => {
  const client = await pool.connect();
  await client.query("BEGIN");
  await client.query("UPDATE comptes SET solde = solde - $1 WHERE id = $2", [req.body.montant, 1]);
  await client.query("COMMIT");
  client.release();
  res.sendStatus(204);
});
""", "transfert.js", lang="js"), corr(["Si l’UPDATE échoue, la fonction s’arrête : ni ROLLBACK, ni <code>release()</code>.", "La connexion n’est jamais rendue. Au bout de dix erreurs, le pool de dix est vide.", "Correction : utiliser la fonction <code>transaction()</code> du chapitre, qui rend toujours la connexion dans <code>finally</code>."]), 6)
S.section("Projet Souqly · étape 5", project("Votre API utilise votre base.", ["Écrivez <code>db.js</code>, avec le compte limité <code>souqly_api</code>.", "Créez un dépôt par sujet et remplacez les tableaux en mémoire.", "Programmez <code>POST /commandes</code> dans une transaction.", "Ajoutez <code>GET /mes-commandes</code> en deux requêtes au plus."],
    "une commande refusée ne laisse aucune trace, ni dans les commandes, ni dans le stock."), tag="Projet")
S.section("L’essentiel", ul(["Un pool pour toute l’application, une connexion toujours rendue.", "Les valeurs dans les paramètres, les noms de colonnes dans une liste fermée.", "Le SQL dans le dépôt, la règle dans le service.", "Le prix vient de la base, jamais du navigateur."]), tag="Résumé")

QUIZ = [
    ("Pourquoi un paramètre $1 empêche-t-il l’injection SQL ?", ["Il chiffre la valeur", "La valeur est envoyée à part et n’est jamais lue comme du SQL", "Les apostrophes et les mots SQL sont retirés de la valeur", "Il limite la longueur"], 1, "La base analyse la requête sans la valeur ; celle-ci ne peut plus en changer le sens."),
    ("À quoi sert client.release() ?", ["À fermer la base", "À rendre la connexion au pool", "À valider la transaction", "À vider la table"], 1, "Sans lui, le pool finit par ne plus avoir de connexion libre."),
    ("D’où doit venir le prix d’une ligne de commande ?", ["Du corps de la requête", "De la base, au moment de l’achat", "Du navigateur, s’il est connecté", "D’un cookie"], 1, "Le client peut modifier tout ce qu’il envoie."),
    ("Pourquoi numeric arrive-t-il en texte dans JavaScript ?", ["C’est un bug", "Un nombre JavaScript ne peut pas tout représenter exactement", "Pour aller plus vite", "JSON ne sait pas transporter les nombres à virgule"], 1, "Le pilote évite de perdre de la précision en silence."),
    ("Que contient un dépôt ?", ["Les codes de statut", "Le SQL d’un sujet", "Les règles de réduction", "Le journal"], 1, "Il traduit les demandes du service en requêtes, sans connaître HTTP."),
    ("Dans transaction(async (tx) => …), que faut-il utiliser pour écrire ?", ["db.query", "tx.query", "pool.query", "fetch"], 1, "Seul tx utilise la connexion sur laquelle BEGIN a été exécuté."),
]
