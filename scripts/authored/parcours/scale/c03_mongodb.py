"""Back-end à grande échelle · 3 : NoSQL et MongoDB."""
from sk import *

M = """
import { MongoClient } from "mongodb";
const client = await new MongoClient("mongodb://127.0.0.1:57017").connect();
const nom = "ex" + process.pid;
export const db = client.db(nom);
export const fin = async () => { await db.dropDatabase(); await client.close(); };
await db.collection("produits").insertMany([
  { _id: 1, nom: "Tapis berbère", prix: 1200, categorie: "tapis", artisan: { nom: "Amina", ville: "Fès" }, attributs: { matiere: "laine", largeur: 120 }, avis: [{ note: 5 }, { note: 4 }] },
  { _id: 2, nom: "Vase bleu", prix: 90, categorie: "poterie", artisan: { nom: "Driss", ville: "Safi" }, attributs: { hauteur: 30 }, avis: [{ note: 5 }] },
  { _id: 3, nom: "Bol zellige", prix: 35, categorie: "poterie", artisan: { nom: "Driss", ville: "Safi" }, attributs: { diametre: 14 }, avis: [] },
]);
"""


def mongo(src, name, size="sm"):
    return js(src, name, size=size, lang="js", files={"base.js": M}, run=f"await import('./{name}');\nconst {{ fin }} = await import('./base.js');\nawait fin();\nprocess.exit(0);")


S = Session("back-end-grande-echelle", "c03-nosql-et-mongodb", "NoSQL et MongoDB",
            "Documents, clés, graphes : quand quitter les tables, et à quel prix", part="Choisir où ranger")

S.section("Tout n’entre pas bien dans un tableau",
    lead("Un tapis a une largeur et une matière. Une lampe a une puissance. Un savon a une date limite. Une colonne par attribut donnerait cent colonnes presque vides.")
    + tbl(["Famille", "Exemples", "Bon pour"], [["relationnelle", "PostgreSQL, MySQL", "la majorité des applications"], ["documents", "MongoDB, Firestore", "objets variés, lus en entier"], ["clé et valeur", "Redis, DynamoDB", "accès par une clé, très rapide"], ["colonnes larges", "Cassandra, ScyllaDB", "énormément d’écritures, plusieurs régions"], ["graphe", "Neo4j", "liens entre personnes, trajets"], ["séries de temps", "TimescaleDB, InfluxDB", "capteurs, mesures"], ["vecteurs", "pgvector, Qdrant", "recherche par le sens"]])
    + goals(["modéliser en documents ;", "lire, modifier et agréger ;", "choisir entre inclure et référencer ;", "décider avec de bons arguments."]))

S.chapter("Les documents", "Lire et modifier")
S.section("Chercher dans un document", mongo("""
import { db } from "./base.js";
const produits = db.collection("produits");

console.log(await produits.find({ "artisan.ville": "Safi", prix: { $lt: 50 } }).project({ nom: 1 }).toArray());
console.log(await produits.find({ "attributs.matiere": "laine" }).project({ _id: 0, nom: 1, attributs: 1 }).toArray());

const r = await produits.updateOne(
  { _id: 2, prix: 90 },                                     // condition et identité ensemble
  { $set: { prix: 95 }, $push: { avis: { note: 4 } } });    // atomique sur un document
console.log(r.modifiedCount, (await produits.findOne({ _id: 2 })).avis);
""", "produits.js") + tbl(["MongoDB", "SQL"], [["collection, document", "table, ligne"], ["<code>{ prix: { $lt: 50 } }</code>", "<code>WHERE prix &lt; 50</code>"], ["<code>project</code>", "la liste après <code>SELECT</code>"], ["<code>$lookup</code>", "<code>LEFT JOIN</code>"], ["<code>createIndex({ prix: 1 })</code>", "<code>CREATE INDEX</code>"]]) + co("warn", "Injection, version NoSQL", "<code>findOne({ email, motDePasse: req.body.motDePasse })</code> avec <code>{ \"$ne\": null }</code> à la place du mot de passe trouve un compte. Validez que chaque valeur est bien un texte."))
S.section("Agréger par étapes", mongo("""
import { db } from "./base.js";

const r = await db.collection("produits").aggregate([
  { $match: { prix: { $gte: 30 } } },
  { $set: { note: { $avg: "$avis.note" } } },
  { $group: { _id: "$artisan.nom", produits: { $sum: 1 }, prixMoyen: { $avg: "$prix" }, note: { $avg: "$note" } } },
  { $sort: { prixMoyen: -1 } },
]).toArray();
console.log(r);
""", "resume.js") + co("key", "Un tuyau", "Chaque étape reçoit le résultat de la précédente. <code>$match</code> en premier : il peut utiliser un index et réduit le reste."))

S.chapter("Modéliser", "Inclure ou référencer")
S.section("Partir des écrans", tbl(["Inclure dans le document", "Garder à part, avec une référence"], [["lu toujours ensemble", "lu souvent seul"], ["peu d’éléments, nombre limité", "liste qui grandit sans fin"], ["appartient à un seul parent", "partagé par plusieurs parents"], ["exemple : lignes d’une commande", "exemple : tous les avis d’un produit célèbre"]]) + co("warn", "16 Mo par document", "Une liste qui grandit sans limite finit par casser. On garde les dix derniers avis dans le produit, et tous les avis dans leur collection.")
    + co("info", "Copier, et l’assumer", "La commande garde le nom et le prix du produit <b>au moment de l’achat</b>. Ici, la copie est voulue. Copier le nom de l’artisan dans mille produits l’est moins : il faudra tout mettre à jour."))
S.section("Un schéma, quand même", mongo("""
import { db } from "./base.js";

await db.createCollection("clients", { validator: { $jsonSchema: {
  bsonType: "object", required: ["nom", "email"],
  properties: { nom: { bsonType: "string", minLength: 2 }, email: { bsonType: "string", pattern: "@" } },
} } });
await db.collection("clients").createIndex({ email: 1 }, { unique: true });

const essai = (c) => db.collection("clients").insertOne(c).then(() => console.log("ajouté"), (e) => console.log(e.code, e.code === 11000 ? "email déjà pris" : "document refusé"));
await essai({ nom: "Sara", email: "sara@example.com" });
await essai({ nom: "Sara B.", email: "sara@example.com" });
await essai({ nom: "Ali", email: 42 });
""", "schema.js") + co("key", "« Sans schéma » veut dire : le schéma est dans votre code", "Autant l’écrire. Mongoose ou Zod le font aussi côté application."))
S.section("Et les transactions ?", tbl(["Besoin", "Réponse"], [["modifier un seul document", "toujours atomique"], ["modifier plusieurs documents", "transaction possible, sur un groupe de serveurs répliqués"], ["beaucoup de règles entre collections", "signe qu’une base relationnelle conviendrait mieux"]]))

S.chapter("Décider", "Sans suivre la mode")
S.section("PostgreSQL sait aussi ranger des documents", sql("""
CREATE TABLE fiches (produit_id int PRIMARY KEY REFERENCES produits(id), attributs jsonb NOT NULL);
INSERT INTO fiches VALUES (1, '{"matiere": "terre cuite", "diametre": 28}'), (2, '{"poids": 900}');
CREATE INDEX ON fiches USING gin (attributs);

SELECT p.nom, f.attributs ->> 'matiere' AS matiere
FROM fiches f JOIN produits p ON p.id = f.produit_id
WHERE f.attributs @> '{"matiere": "terre cuite"}';
""", "attributs.sql", size="sm") + co("key", "Le meilleur des deux", "Colonnes strictes pour ce qui est commun, <code>jsonb</code> pour ce qui varie, et une seule base à exploiter. C’est souvent la bonne réponse pour Souqly."))
S.section("Trois questions avant de choisir", corr(["Quelles lectures et écritures, combien par seconde, et quelles règles entre les données ?", "Que perd-on si une donnée est vieille d’une seconde ?", "Qui saura sauvegarder, réparer et surveiller cette base à 3 h du matin ?"]) + co("def", "Cohérence à terme", "Après une écriture, une copie peut encore répondre l’ancienne valeur pendant un court moment. Acceptable pour un nombre de vues, pas pour un solde."))

S.vote("Quelle base ?", "Comptes clients, commandes, paiements, stock, avec des règles strictes entre eux.", ["Un graphe", "Une base relationnelle", "Clé et valeur seulement", "Un fichier JSON"], "B", "Contraintes et transactions entre plusieurs tables : c’est son métier.")
S.exercise(1, "Inclure ou référencer ?", "<p>(a) adresse de livraison d’une commande, (b) messages d’une discussion, (c) catégories d’un produit, (d) photos d’un produit, huit au plus.</p>", corr(["(a) inclure : copie figée au moment de l’achat", "(b) référencer : la liste grandit sans fin", "(c) garder l’identifiant : une catégorie est partagée et peut changer de nom", "(d) inclure : peu nombreuses, toujours affichées ensemble"]), 6)
S.exercise(2, "Moyenne par ville", "<p>Écrivez l’agrégation : prix moyen et nombre de produits par ville.</p>", mongo("""
import { db } from "./base.js";
console.log(await db.collection("produits").aggregate([
  { $group: { _id: "$artisan.ville", n: { $sum: 1 }, moyenne: { $avg: "$prix" } } },
  { $sort: { _id: 1 } },
]).toArray());
""", "villes.js"), 8)
S.exercise(3, "Une demande de migration", "<p>Un collègue veut passer Souqly à MongoDB « parce que c’est plus rapide ». Que répondre ?</p>", corr(["Demander quelle page est lente, et la mesurer.", "Chercher un index manquant ou un N + 1 : souvent, tout est là.", "Compter ce que l’on perdrait : clés étrangères, contraintes, jointures.", "Proposer un essai sur le point précis qui pose problème, avec un objectif chiffré.", "Décider par écrit, et garder la raison."]), 8)
S.section("Projet Souqly · étape 3", project("Rangez des fiches variées.", ["Ajoutez des attributs libres aux produits, avec <code>jsonb</code>.", "Écrivez la même chose avec MongoDB.", "Écrivez un filtre « matière = laine » des deux côtés.", "Rédigez une page de décision : contexte, options, choix, conséquences."],
    "votre page convainc quelqu’un qui préférait l’autre option."), tag="Projet")
S.section("L’essentiel", ul(["Un document réunit ce qui se lit ensemble.", "Inclure le petit et le limité, référencer le partagé et le grand.", "Un schéma existe toujours ; mieux vaut l’écrire.", "PostgreSQL par défaut, une autre base pour une raison mesurée."]), tag="Résumé")

QUIZ = [
    ("Quand inclure des données dans un document ?", ["Quand elles grandissent sans limite", "Quand elles se lisent ensemble et restent peu nombreuses", "Quand elles sont partagées par tous", "Quand elles changent souvent et servent à beaucoup d’autres documents"], 1, "Sinon, on garde une référence."),
    ("Que garantit MongoDB pour un seul document ?", ["Rien", "Une modification atomique", "Un tri automatique", "Une copie par région"], 1, "Plusieurs champs changent ensemble ou pas du tout."),
    ("Pourquoi copier le prix dans la commande ?", ["Pour aller plus vite", "Pour garder le prix du jour de l’achat", "Par erreur", "Parce que $lookup est interdit"], 1, "Le prix du produit changera ; celui de la commande, non."),
    ("Que permet jsonb dans PostgreSQL ?", ["De stocker des vidéos", "De ranger des attributs variables et de les chercher", "De remplacer toutes les tables", "De lier plusieurs tables sans écrire de clé étrangère"], 1, "Un index GIN rend ces recherches rapides."),
    ("Qu’est-ce que la cohérence à terme ?", ["Une base qui ne se trompe jamais", "Une copie peut être en retard un moment", "Un contrat de maintenance", "Une sauvegarde chaque soir"], 1, "Elle convient à certaines données, pas à toutes."),
    ("Où placer $match dans une agrégation ?", ["À la fin", "Le plus tôt possible", "Après $group", "L’ordre est sans effet"], 1, "Il réduit le travail des étapes suivantes."),
]
