"""Back-end · 4 : valider les entrées, traiter les erreurs."""
from wk import *

ERR = """
export class ErreurApi extends Error {
  constructor(statut, message, details) { super(message); this.statut = statut; this.details = details; }
}
"""

S = Session("developpement-back-end-api", "c04-valider-et-traiter-les-erreurs", "Valider et traiter les erreurs",
            "Contrôler chaque entrée avec Zod et répondre proprement quand quelque chose échoue", part="Construire une API")

S.section("Tout ce qui entre est suspect",
    lead("Voici ce que peut recevoir une route qui attend un produit.")
    + tbl(["Corps reçu", "Sans contrôle"], [["<code>{ \"nom\": \"Vase\", \"prix\": \"90\" }</code>", "<code>\"90\" + 10</code> donne <code>\"9010\"</code>"], ["<code>{ \"nom\": \"\", \"prix\": -5 }</code>", "un produit sans nom, qui rapporte de l’argent au client"], ["<code>{ \"nom\": \"Vase\", \"prix\": 90, \"artisan_id\": 7 }</code>", "un produit ajouté chez un autre artisan"], ["<code>null</code>", "<code>Cannot read properties of null</code>, puis 500"]])
    + goals(["décrire une entrée valide avec un schéma ;", "rendre des messages utiles, champ par champ ;", "centraliser les erreurs ;", "distinguer erreur prévue et bug."]))

S.chapter("Valider", "Décrire ce qui est accepté, refuser le reste")
S.section("Un schéma avec Zod", js("""
import { z } from "zod";

export const nouveauProduit = z.strictObject({
  nom: z.string().trim().min(2, "Au moins 2 caractères").max(80),
  prix: z.number("Un nombre est attendu").positive("Le prix doit être positif").multipleOf(0.01),
  stock: z.int().min(0).default(0),
  description: z.string().max(2000).optional(),
});

const bon = nouveauProduit.safeParse({ nom: "  Vase bleu ", prix: 90 });
console.log(bon.success, bon.data);

const faux = nouveauProduit.safeParse({ nom: "V", prix: "90", artisan_id: 7 });
for (const e of faux.error.issues) console.log(e.path.join(".") || "(objet)", ":", e.message);
""", "schema.js") + cols(co("key", "Analyser, pas seulement vérifier", "La sortie est une nouvelle donnée, propre : espaces retirés, stock par défaut. On utilise <code>data</code>, plus jamais <code>req.body</code>."), co("tip", "strictObject", "Refuse les champs inconnus, comme <code>artisan_id</code> ici.")))
S.section("Un middleware de validation", api("""
import express from "express";
import { z } from "zod";

const valider = (schema, source = "body") => (req, res, next) => {
  const r = schema.safeParse(req[source]);
  if (!r.success) {
    const erreurs = r.error.issues.map((e) => ({ champ: e.path.join("."), message: e.message }));
    return res.status(422).json({ title: "Valeurs refusées", status: 422, erreurs });
  }
  req.valide = { ...req.valide, [source]: r.data };
  next();
};

const Id = z.object({ id: z.coerce.number("Un nombre est attendu").int().positive() });
const Prix = z.strictObject({ prix: z.number().positive("Le prix doit être positif") });

export const app = express();
app.use(express.json());
app.patch("/produits/:id", valider(Id, "params"), valider(Prix), (req, res) => {
  res.json({ id: req.valide.params.id, ...req.valide.body });
});
""", "valider.js", "[{ m: 'PATCH', p: '/produits/4', json: { prix: 95 } }, { m: 'PATCH', p: '/produits/4', json: { prix: -1 } }, { m: 'PATCH', p: '/produits/abc', json: { prix: 95 } }]", size="xs") + co("def", "z.coerce", "Convertit avant de vérifier. Utile pour l’adresse, où tout est du texte. À éviter dans un corps JSON, qui sait déjà distinguer 90 de \"90\"."))
S.section("Trois niveaux de contrôle", tbl(["Niveau", "Exemple", "Où"], [["la forme", "le prix est un nombre positif", "schéma, à l’entrée"], ["la règle du métier", "une réduction ne dépasse pas 50 %", "service"], ["l’intégrité", "l’artisan existe, l’email est unique", "contrainte de la base"]])
    + co("key", "Les trois sont utiles", "Le schéma donne de bons messages. La base garantit même quand deux requêtes arrivent ensemble. Vérifier « l’email est libre » avant l’INSERT ne suffit pas : un autre client peut le prendre entre les deux."))

S.chapter("Les erreurs", "Prévues ou non")
S.section("Deux familles", cols(co("def", "Erreur prévue", "Produit introuvable, stock épuisé, droit refusé. Elle fait partie du contrat : un code 4xx et un message clair."), co("warn", "Bug ou panne", "Une variable <code>undefined</code>, la base arrêtée. Le client reçoit un 500 neutre. Le détail va dans le journal, pas dans la réponse."))
    + js(ERR.strip() + """

function retirerDuStock(produit, quantite) {
  if (!produit) throw new ErreurApi(404, "Produit introuvable");
  if (produit.stock < quantite) {
    throw new ErreurApi(409, "Stock insuffisant", { disponible: produit.stock });
  }
  return { ...produit, stock: produit.stock - quantite };
}

try { retirerDuStock({ nom: "Sac en cuir", stock: 2 }, 3); }
catch (e) { console.log(e.statut, e.message, e.details); }
""", "erreurs.js") + caption("Le service lance une erreur. Il ne connaît pas <code>res</code> : la réponse se décide plus loin."))
S.section("Un seul endroit pour répondre", api("""
import express from "express";
import { ErreurApi } from "./erreurs.js";

export const app = express();
app.use(express.json());

app.get("/produits/:id", async (req) => {
  if (req.params.id === "9") throw new ErreurApi(404, "Produit introuvable");
  const produit = undefined;
  return produit.nom;                          // un bug
});

app.use((err, req, res, next) => {             // quatre paramètres : gestionnaire d'erreurs
  if (res.headersSent) return next(err);
  if (err instanceof ErreurApi) {
    return res.status(err.statut).json({ title: err.message, status: err.statut, ...err.details });
  }
  if (err.type === "entity.parse.failed") return res.status(400).json({ title: "JSON illisible", status: 400 });
  console.log("[journal]", err.message);       // le détail reste chez nous
  res.status(500).json({ title: "Erreur interne", status: 500 });
});
""", "gestionnaire.js", "['/produits/9', '/produits/1', { m: 'POST', p: '/produits', corps: '{oups', h: { 'content-type': 'application/json' }, note: 'JSON coupé' }]", files={"erreurs.js": ERR}, size="xs") + co("tip", "Avec Express 5", "Une erreur dans une fonction <code>async</code> arrive seule au gestionnaire. Avec Express 4, encore fréquent, il faut un <code>try / catch</code> et <code>next(err)</code>."))
S.section("Traduire les erreurs de la base", api("""
import express from "express";
import { db } from "./db.js";
export const app = express();
app.use(express.json());

const TRADUCTION = {
  "23505": [409, "Cette valeur existe déjà"],          // unique_violation
  "23503": [409, "La ressource liée n'existe pas"],    // foreign_key_violation
  "23514": [422, "Une valeur est hors limites"],       // check_violation
};

app.post("/clients", async (req, res) => {
  const { nom, email, ville } = req.body;
  const { rows } = await db.query(
    "INSERT INTO clients (nom, email, ville) VALUES ($1, $2, $3) RETURNING id, nom", [nom, email, ville]);
  res.status(201).json(rows[0]);
});

app.use((err, req, res, next) => {
  const [statut, title] = TRADUCTION[err.code] ?? [500, "Erreur interne"];
  res.status(statut).json({ title, status: statut });
});
""", "traduire.js", "[{ m: 'POST', p: '/clients', json: { nom: 'Sara', email: 'sara@example.com', ville: 'Fès' } }, { m: 'POST', p: '/clients', json: { nom: 'Sara', email: 'sara@example.com', ville: 'Fès' }, note: 'une seconde fois' }]", db=True, size="xs") + co("key", "Laisser la base décider", "On insère, et on traduit le refus. C’est plus simple et plus sûr que de vérifier avant."))
S.section("Ce qu’un message ne doit pas dire", tbl(["À éviter", "Pourquoi", "Mieux"], [["<code>relation \"clients\" does not exist</code>", "décrit votre base à un attaquant", "Erreur interne"], ["la pile d’appels complète", "montre vos dossiers et vos versions", "un identifiant d’erreur à donner au support"], ["« Aucun compte avec cet email »", "permet de savoir qui est inscrit", "« Email ou mot de passe incorrect »"], ["« Entrée invalide »", "n’aide personne", "le champ et la règle"]]))

S.vote("Où vérifier ?", "« Un email n’est utilisé que par un seul compte. » Quel contrôle est indispensable ?", ["Un test dans le navigateur", "Un SELECT avant l’INSERT", "Une contrainte UNIQUE dans la base", "Un commentaire dans le code"], "C", "Deux inscriptions simultanées passent toutes les deux le SELECT. Seule la contrainte refuse la seconde à coup sûr.")
S.exercise(1, "Écrire un schéma", "<p>Une commande contient de 1 à 20 lignes. Chaque ligne a un <code>produit_id</code> entier positif et une quantité de 1 à 10. Un même produit ne doit pas apparaître deux fois.</p>", js("""
import { z } from "zod";

const Commande = z.strictObject({
  lignes: z.array(z.strictObject({
    produit_id: z.int().positive(),
    quantite: z.int().min(1).max(10),
  })).min(1, "Le panier est vide").max(20)
    .refine((l) => new Set(l.map((x) => x.produit_id)).size === l.length, "Un produit apparaît deux fois"),
});

const essai = (d) => {
  const r = Commande.safeParse(d);
  console.log(r.success ? "accepté" : r.error.issues.map((e) => e.path.join(".") + " : " + e.message).join(" | "));
};
essai({ lignes: [{ produit_id: 3, quantite: 1 }] });
essai({ lignes: [] });
essai({ lignes: [{ produit_id: 3, quantite: 1 }, { produit_id: 3, quantite: 2 }] });
""", "commande.js", size="xs"), 10)
S.exercise(2, "Prévue ou non ?", "<p>Classez, et donnez le statut : (a) code de réduction expiré, (b) <code>TypeError</code> dans le service, (c) base arrêtée, (d) JSON coupé, (e) produit d’un autre artisan.</p>", corr(["(a) prévue : 422 ou 409", "(b) bug : 500, journal, correction du code", "(c) panne : 503 avec <code>Retry-After</code>, et une alerte", "(d) prévue : 400", "(e) prévue : 403 ou 404"]), 5)
S.exercise(3, "Trouver le danger", "<p>Un client envoie <code>{ \"nom\": \"Ali\", \"role\": \"admin\" }</code> à cette route. Que se passe-t-il ?</p>" + code("""
app.patch("/moi", async (req, res) => {
  const champs = Object.keys(req.body);
  const sql = champs.map((c, i) => `${c} = $${i + 1}`).join(", ");
  await db.query(`UPDATE clients SET ${sql} WHERE id = ${req.client.id}`, Object.values(req.body));
  res.sendStatus(204);
});
""", "moi.js", lang="js"), corr(["Le visiteur choisit les colonnes : il devient administrateur. C’est l’affectation de masse.", "Les noms de colonnes sont collés dans la requête : c’est aussi une injection SQL.", "Correction : un schéma strict <code>{ nom, ville }</code>, puis une requête aux colonnes écrites par vous : <code>UPDATE clients SET nom = $1, ville = $2 WHERE id = $3</code>."]), 8)
S.section("Projet Souqly · étape 4", project("Votre API refuse proprement.", ["Écrivez un schéma pour chaque route qui reçoit des données.", "Créez <code>ErreurApi</code> et un gestionnaire unique.", "Traduisez les erreurs 23505, 23503 et 23514.", "Envoyez dix requêtes fausses et notez les réponses."],
    "aucune de vos dix requêtes ne provoque un 500."), tag="Projet")
S.section("L’essentiel", ul(["Décrire ce qui est accepté, refuser le reste.", "Après validation, on utilise la donnée validée, plus <code>req.body</code>.", "Le service lance, le gestionnaire répond.", "Le détail va au journal, un message neutre au client."]), tag="Résumé")

QUIZ = [
    ("Que fait strictObject avec un champ inconnu ?", ["Il le garde", "Il le refuse", "Il le convertit en texte", "Il le met à null"], 1, "Un champ non prévu est signalé comme une erreur, ce qui évite l’affectation de masse."),
    ("À quoi Express reconnaît-il un gestionnaire d’erreurs ?", ["À son nom", "À ses quatre paramètres", "À sa place au début", "À un code de statut"], 1, "La signature (err, req, res, next) le distingue ; il se place en dernier."),
    ("Que répondre au client lors d’un bug ?", ["La pile d’appels", "Le message SQL", "500 et un message neutre", "200 et un texte vide"], 2, "Le détail aide l’attaquant autant que le développeur : il va dans le journal."),
    ("Pourquoi un SELECT avant l’INSERT ne garantit-il pas l’unicité ?", ["SELECT ignore les lignes ajoutées ce jour-là", "Une autre requête peut insérer entre les deux", "SELECT ne lit pas les emails", "Il la garantit"], 1, "Seule la contrainte UNIQUE règle le cas de deux requêtes simultanées."),
    ("Quel statut pour un prix négatif dans un JSON bien formé ?", ["200", "404", "422", "500"], 2, "La requête est lisible, mais la valeur est refusée. Certaines équipes choisissent 400, de façon constante."),
    ("Où placer la règle « réduction maximale de 50 % » ?", ["Dans le service", "Dans le navigateur seulement", "Dans le journal", "Dans package.json"], 0, "C’est une règle du métier ; le navigateur peut l’afficher, mais il ne la garantit pas."),
]
