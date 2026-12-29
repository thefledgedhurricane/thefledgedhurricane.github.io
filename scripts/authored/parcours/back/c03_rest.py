"""Back-end · 3 : concevoir une API REST."""
from wk import *

S = Session("developpement-back-end-api", "c03-concevoir-une-api-rest", "Concevoir une API REST",
            "Ressources, méthodes, codes de statut, pagination, versions et documentation", part="Construire une API")

S.section("Une API est un contrat",
    lead("Deux équipes appellent votre API : le site et l’application mobile. Si vous renommez un champ, l’application déjà installée sur des téléphones cesse de fonctionner.")
    + cols(co("warn", "Difficile à deviner", "<code>POST /getProduit</code><br><code>GET /supprimer?id=4</code><br><code>POST /maj_stock2</code>"), co("ex", "Prévisible", "<code>GET /produits/4</code><br><code>DELETE /produits/4</code><br><code>PATCH /produits/4</code>"))
    + goals(["nommer des ressources ;", "choisir la méthode et le code de statut ;", "paginer, filtrer et trier une liste ;", "faire évoluer une API sans casser ses clients."]))

S.chapter("Ressources et méthodes", "Des noms dans l’adresse, l’action dans la méthode")
S.section("Le tableau de base", tbl(["Requête", "Effet", "Succès"], [["<code>GET /produits</code>", "la liste", "200"], ["<code>GET /produits/4</code>", "un produit", "200, ou 404"], ["<code>POST /produits</code>", "crée", "201 et l’adresse du nouveau produit"], ["<code>PATCH /produits/4</code>", "modifie quelques champs", "200"], ["<code>PUT /produits/4</code>", "remplace en entier", "200"], ["<code>DELETE /produits/4</code>", "supprime", "204, sans corps"]])
    + co("tip", "Nommer", "Au pluriel, en minuscules, avec des tirets : <code>/lignes-commande</code>. Une ressource liée se place dessous : <code>/artisans/2/produits</code>. Au-delà de deux niveaux, revenez à la racine."))
S.section("Sûre, idempotente", tbl(["Méthode", "Ne change rien (sûre)", "Même effet si répétée (idempotente)"], [["GET", "oui", "oui"], ["PUT", "non", "oui"], ["DELETE", "non", "oui"], ["PATCH", "non", "pas toujours"], ["POST", "non", "<b>non</b>"]])
    + co("key", "Pourquoi c’est utile", "Le réseau coupe après l’envoi. Le téléphone ne sait pas si la requête est arrivée. Il peut refaire un GET ou un DELETE sans risque. Refaire un POST peut créer deux commandes."))
S.section("Une commande, une seule fois", api("""
import express from "express";
export const app = express();
app.use(express.json());

const commandes = [];
const dejaVues = new Map();                       // en vrai : une table de la base

app.post("/commandes", (req, res) => {
  const cle = req.get("Idempotency-Key");
  if (!cle) return res.status(400).json({ erreur: "En-tête Idempotency-Key attendu" });
  if (dejaVues.has(cle)) return res.status(200).json(dejaVues.get(cle));

  const commande = { id: commandes.length + 1, ...req.body };
  commandes.push(commande);
  dejaVues.set(cle, commande);
  res.status(201).location(`/commandes/${commande.id}`).json(commande);
});
app.get("/commandes", (req, res) => res.json({ total: commandes.length }));
""", "idempotence.js", "[{ m: 'POST', p: '/commandes', json: { produit: 3 }, h: { 'Idempotency-Key': 'a1b2' } }, { m: 'POST', p: '/commandes', json: { produit: 3 }, h: { 'Idempotency-Key': 'a1b2' }, note: 'nouvel essai' }, '/commandes']", entetes=["location"], size="xs") + co("def", "Clé d’idempotence", "Le client crée un identifiant au hasard pour chaque achat et le renvoie à chaque essai. Les services de paiement fonctionnent ainsi."))

S.chapter("Dire ce qui s’est passé", "Les codes de statut")
S.section("Les codes utiles", tbl(["Code", "Sens", "Exemple"], [["200, 201, 204", "réussi, créé, réussi sans contenu", "lecture, création, suppression"], ["400", "requête mal formée", "JSON illisible"], ["401", "je ne sais pas qui vous êtes", "pas connecté"], ["403", "je sais, mais vous n’avez pas le droit", "le produit d’un autre artisan"], ["404", "n’existe pas", "produit 999"], ["409", "conflit avec l’état actuel", "email déjà pris, stock épuisé"], ["422", "bien formée, mais valeurs refusées", "prix négatif"], ["429", "trop de requêtes", "20 essais de mot de passe"], ["500", "erreur du serveur", "un bug : ce n’est pas la faute du client"]])
    + co("warn", "Jamais 200 pour une erreur", "<code>200 { \"succes\": false }</code> trompe les caches, les outils de surveillance et <code>response.ok</code> dans le navigateur."))
S.section("Des erreurs au même format", code("""
HTTP/1.1 422 Unprocessable Content
Content-Type: application/problem+json

{
  "type": "https://souqly.ma/erreurs/validation",
  "title": "Certaines valeurs sont refusées",
  "status": 422,
  "erreurs": [
    { "champ": "prix", "message": "Le prix doit être positif" }
  ]
}
""", "réponse", lang="text") + co("key", "Un seul format", "Le site écrit son affichage d’erreurs une seule fois. Ce format suit la norme RFC 9457 ; le champ <code>erreurs</code> est un ajout qu’elle autorise."))

S.chapter("Les listes", "Filtrer, trier, paginer")
S.section("Une liste complète", api("""
import express from "express";
import { db } from "./db.js";
export const app = express();

const TRIS = new Map([["prix", "prix"], ["-prix", "prix DESC"], ["nom", "nom"]]);   // les seuls tris acceptés

app.get("/produits", async (req, res) => {
  const limite = Math.min(Math.max(Number(req.query.limite) || 20, 1), 100);
  const page = Math.max(Number(req.query.page) || 1, 1);
  const tri = TRIS.get(req.query.tri) ?? "id";
  const recherche = `%${req.query.q ?? ""}%`;

  const { rows } = await db.query(
    `SELECT id, nom, prix::float AS prix, count(*) OVER ()::int AS total
     FROM produits WHERE nom ILIKE $1 ORDER BY ${tri}, id LIMIT $2 OFFSET $3`,
    [recherche, limite, (page - 1) * limite]);

  const total = rows[0]?.total ?? 0;
  res.json({ donnees: rows.map(({ total, ...p }) => p), page, limite, total });
});
""", "liste.js", "['/produits?tri=-prix&limite=2', '/produits?q=tis', '/produits?tri=prix;DROP TABLE produits&limite=1']", db=True, size="xs")
    + co("key", "Trois protections", "La limite a un maximum. Le texte passe par un paramètre. Le tri, qui ne peut pas être un paramètre SQL, est choisi dans une liste fermée : la dernière requête est simplement triée par <code>id</code>.")
    + co("tip", "Une limite de cet exemple", "Après la dernière page, il n’y a aucune ligne, donc <code>total</code> vaut 0. Si l’interface en a besoin, comptez dans une seconde requête."))
S.section("Ne rendre que l’utile", tbl(["Besoin", "Forme"], [["choisir des champs", "<code>?champs=id,nom,prix</code>"], ["inclure une ressource liée", "<code>?inclure=artisan</code>"], ["une action qui n’est pas CRUD", "une sous-ressource : <code>POST /commandes/5/annulation</code>"]])
    + co("warn", "Jamais la ligne brute de la base", "<code>res.json(client)</code> peut envoyer <code>mot_de_passe_hache</code> ou un téléphone. Construisez toujours l’objet de réponse, champ par champ."))

S.chapter("Durer", "Versions et documentation")
S.section("Ce qui casse un client", tbl(["Changement", "Sans danger ?"], [["ajouter un champ à une réponse", "oui"], ["ajouter un paramètre facultatif", "oui"], ["renommer ou retirer un champ", "<b>non</b>"], ["changer un type : <code>\"180\"</code> devient <code>180</code>", "<b>non</b>"], ["rendre obligatoire un champ facultatif", "<b>non</b>"]])
    + co("key", "Quand il faut casser", "Une nouvelle version, <code>/v2/produits</code>, vit à côté de l’ancienne. On annonce une date de fin, on mesure qui utilise encore <code>/v1</code>, puis on l’arrête."))
S.section("Décrire avec OpenAPI", code("""
openapi: 3.1.0
info: { title: API Souqly, version: 1.0.0 }
paths:
  /produits/{id}:
    get:
      summary: Lire un produit
      parameters:
        - { name: id, in: path, required: true, schema: { type: integer } }
      responses:
        "200":
          description: Le produit
          content:
            application/json:
              schema: { $ref: "#/components/schemas/Produit" }
        "404": { description: Produit introuvable }
components:
  schemas:
    Produit:
      type: object
      required: [id, nom, prix]
      properties:
        id: { type: integer }
        nom: { type: string }
        prix: { type: number, exclusiveMinimum: 0 }
""", "openapi.yaml", lang="text", size="xs") + co("tip", "Un fichier, plusieurs usages", "Une documentation que l’on peut essayer (Swagger UI), des types TypeScript générés pour le site, et des tests qui comparent l’API à sa description."))

S.vote("Quel code ?", "Un client connecté veut lire la commande d’un autre client. Que répondre ?", ["200 avec un message", "401", "403, ou 404 pour ne pas révéler qu’elle existe", "500"], "C", "On sait qui il est, donc pas 401. Beaucoup d’API préfèrent 404 : la réponse ne dit alors même pas que la commande existe.")
S.exercise(1, "Réparer des adresses", "<p>Proposez une meilleure forme : (a) <code>GET /ajouterProduit?nom=Vase</code>, (b) <code>POST /produits/4/delete</code>, (c) <code>GET /listeProduitsArtisan/2</code>, (d) <code>POST /changerStatutCommande</code>.</p>", corr(["(a) <code>POST /produits</code>, avec le nom dans le corps", "(b) <code>DELETE /produits/4</code>", "(c) <code>GET /artisans/2/produits</code> ou <code>GET /produits?artisan=2</code>", "(d) <code>PATCH /commandes/5</code> avec <code>{ \"statut\": \"livrée\" }</code>, ou <code>POST /commandes/5/annulation</code> si l’action a ses propres règles"]), 6)
S.exercise(2, "Choisir le statut", "<p>Donnez le code : (a) email déjà utilisé à l’inscription, (b) produit supprimé, (c) corps JSON coupé, (d) mot de passe faux, (e) prix à −5, (f) la base ne répond plus.</p>", corr(["(a) 409", "(b) 204", "(c) 400", "(d) 401", "(e) 422 (certaines équipes utilisent 400 : l’important est de choisir une règle)", "(f) 503, ou 500"]), 5)
S.exercise(3, "Concevoir les avis", "<p>Un client peut noter un produit une seule fois, modifier sa note et la retirer. Donnez les requêtes, avec leurs réponses de succès et d’erreur.</p>", tbl(["Requête", "Succès", "Erreurs"], [["<code>GET /produits/4/avis?page=1</code>", "200", "404 si le produit n’existe pas"], ["<code>PUT /produits/4/mon-avis</code> <code>{note: 5}</code>", "201 la première fois, 200 ensuite", "401, 404, 422"], ["<code>DELETE /produits/4/mon-avis</code>", "204", "401"]]) + co("key", "Pourquoi PUT ?", "Il y a un seul avis par client et par produit : on le crée ou on le remplace à une adresse connue. Répéter la requête ne crée jamais de doublon."), 10)
S.section("Projet Souqly · étape 3", project("Écrivez le contrat avant le code.", ["Listez les ressources de votre boutique et leurs adresses.", "Pour chaque route : succès, erreurs possibles, droits.", "Écrivez <code>openapi.yaml</code> pour les produits et les commandes.", "Programmez la liste des produits, avec recherche, tri et pagination."],
    "une personne de votre groupe écrit un appel correct en lisant seulement le contrat."), tag="Projet")
S.section("L’essentiel", ul(["Des noms dans l’adresse, l’action dans la méthode.", "Un POST répété crée deux fois, sauf avec une clé d’idempotence.", "401 : qui êtes-vous ? 403 : pas le droit.", "Ajouter est sans danger ; renommer demande une version."]), tag="Résumé")

QUIZ = [
    ("Quelle requête crée un produit ?", ["GET /produits/nouveau", "POST /produits", "PUT /creerProduit", "PATCH /produits"], 1, "On ajoute un élément à la collection /produits ; la réponse est 201."),
    ("Quelle méthode n’est pas idempotente ?", ["GET", "PUT", "DELETE", "POST"], 3, "Deux POST identiques créent en général deux ressources."),
    ("Un visiteur non connecté demande une page privée. Quel code ?", ["400", "401", "403", "404"], 1, "401 signifie que l’identité manque ou n’est pas reconnue."),
    ("Quel changement casse les clients existants ?", ["Ajouter un champ à la réponse", "Ajouter un filtre facultatif", "Renommer prix en montant", "Ajouter une nouvelle route"], 2, "Les clients qui lisent prix ne trouvent plus rien."),
    ("Pourquoi choisir le tri dans une liste fermée ?", ["Parce que PostgreSQL ne trie que les colonnes avec un index", "Parce qu’un nom de colonne ne peut pas être un paramètre SQL", "Pour traduire les noms", "Parce que ORDER BY est interdit"], 1, "Coller le texte du visiteur dans ORDER BY ouvrirait une injection SQL."),
    ("Que mettre dans la réponse d’une création ?", ["200 et « ok »", "201 et l’adresse de la ressource créée", "204", "200 et la liste de toutes les ressources"], 1, "201 Created, avec l’en-tête Location et souvent la ressource elle-même."),
]
