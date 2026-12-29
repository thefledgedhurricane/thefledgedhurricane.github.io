"""Back-end à grande échelle · 5 : files et événements."""
from sk import *

B = """
import { Queue, Worker } from "bullmq";
export const connection = { host: "127.0.0.1", port: 56379, db: 9, maxRetriesPerRequest: null };
const nom = "ex" + process.pid;
export const file = new Queue(nom, { connection });
export const ouvrier = (travail, o = {}) => new Worker(nom, travail, { connection, ...o });
export const pause = (ms) => new Promise((r) => setTimeout(r, ms));
export const fin = async () => { await file.obliterate({ force: true }); process.exit(0); };
"""


def bull(src, name, size="sm"):
    return js(src, name, size=size, lang="js", files={"file.js": B}, run=f"await import('./{name}');\nconst {{ fin }} = await import('./file.js');\nawait fin();")


S = Session("back-end-grande-echelle", "c05-files-et-evenements", "Files de travaux et événements",
            "BullMQ, RabbitMQ et Kafka : faire plus tard, ailleurs, et sans rien perdre", part="Travailler à plusieurs")

S.section("Le client n’a pas à attendre l’imprimante",
    lead("À la commande, Souqly crée une facture, prévient l’artisan, met à jour les statistiques et écrit au transporteur. Tout faire pendant le clic prend six secondes. Et si le transporteur est en panne, la commande échoue.")
    + boxes([("Commande", "enregistrée"), ("File", "travaux en attente"), ("Ouvriers", "autant qu’il faut"), ("Résultat", "facture, email…", GREEN)], label="Du clic au travail en arrière-plan")
    + tbl(["", "File de travaux", "Journal d’événements"], [["Idée", "« fais ceci »", "« ceci est arrivé »"], ["Lu par", "un seul ouvrier", "tous les intéressés"], ["Après lecture", "effacé", "gardé"], ["Outils", "BullMQ, RabbitMQ, SQS", "Kafka, Redpanda"]])
    + goals(["mettre un travail en file ;", "gérer reprises et échecs ;", "écrire un ouvrier idempotent ;", "choisir l’outil."]))

S.chapter("Une file avec BullMQ", "Redis et Node.js")
S.section("Déposer, traiter", bull("""
import { file, ouvrier, pause } from "./file.js";

const w = ouvrier(async (travail) => {                          // d'habitude, dans un autre programme
  console.log(`${travail.name} pour la commande ${travail.data.commande}`);
  return `facture-${travail.data.commande}.pdf`;
});
w.on("completed", (t, r) => console.log("terminé :", r));

await file.add("facture", { commande: 12 }, { jobId: "facture-12" });
await file.add("facture", { commande: 12 }, { jobId: "facture-12" });     // même identifiant : ignoré
console.log("réponse au client : 202");
await pause(300);
""", "factures.js") + co("key", "Des identifiants, pas des objets", "On met <code>commande: 12</code> dans la file, pas la commande entière. L’ouvrier relit la base : il travaille sur l’état actuel."))
S.section("Réessayer, puis mettre de côté", bull("""
import { file, ouvrier, pause } from "./file.js";

const w = ouvrier(async (t) => {
  if (t.data.ville === "inconnue") throw new Error("ville refusée");
  if (t.attemptsMade < 2) throw new Error("transporteur indisponible");
  return "bon créé";
});
w.on("failed", (t, e) => console.log(`${t.id} essai ${t.attemptsMade} : ${e.message}`));
w.on("completed", (t, r) => console.log(`${t.id} ${r}`));

const options = { attempts: 3, backoff: { type: "exponential", delay: 50 } };
await file.add("bon", { ville: "Fès" }, { ...options, jobId: "bon-12" });
await pause(500);
await file.add("bon", { ville: "inconnue" }, { ...options, jobId: "bon-13" });
await pause(500);
console.log("mis de côté :", (await file.getFailed()).map((t) => t.id));
""", "reprises.js") + co("def", "File des échecs", "Après le dernier essai, le travail reste visible. Une personne regarde, corrige, puis relance. Sans elle, l’échec est silencieux.") + co("tip", "Une erreur définitive ne se réessaie pas", "Une ville inconnue le restera. BullMQ propose <code>UnrecoverableError</code> pour échouer tout de suite."))
S.section("Au moins une fois", js("""
const envois = new Set(); let emails = 0;
async function confirmer({ commande }, planter) {
  const cle = `confirmation-${commande}`;
  if (envois.has(cle)) return "déjà fait";                 // en vrai : une ligne en base, clé unique
  emails++; envois.add(cle);
  if (planter) throw new Error("arrêt juste après l'envoi");
  return "envoyé";
}
await confirmer({ commande: 12 }, true).catch((e) => console.log(e.message));
console.log(await confirmer({ commande: 12 }), "| emails :", emails);
""", "idempotent.js") + co("warn", "« Exactement une fois » n’existe pas de bout en bout", "Un ouvrier peut s’arrêter entre l’action et l’accusé de réception. Le travail revient. Il doit donc supporter d’être fait deux fois."))

S.chapter("RabbitMQ et Kafka", "Entre plusieurs services")
S.section("Deux modèles", tbl(["", "RabbitMQ", "Kafka"], [["Modèle", "échangeurs, files, accusés", "un journal découpé en partitions"], ["Message lu", "supprimé", "gardé selon la durée réglée"], ["Relire le passé", "non, sauf flux dédiés", "oui, en reculant la position"], ["Ordre", "par file, avec un seul lecteur", "dans une partition"], ["Convient à", "travaux, routage fin", "beaucoup d’événements, plusieurs lecteurs, historique"]]))
S.section("Le journal, en vingt lignes", js("""
class Journal {
  constructor(n) { this.partitions = Array.from({ length: n }, () => []); this.positions = new Map(); }
  partition(cle) { return [...cle].reduce((h, c) => h * 31 + c.charCodeAt(0) >>> 0, 7) % this.partitions.length; }
  publier(cle, valeur) { const p = this.partition(cle); this.partitions[p].push({ cle, valeur }); }
  lire(groupe) {                                                  // chaque groupe a sa propre position
    const pos = this.positions.get(groupe) ?? this.partitions.map(() => 0);
    const lus = this.partitions.flatMap((p, i) => p.slice(pos[i]));
    this.positions.set(groupe, this.partitions.map((p) => p.length));
    return lus.map((e) => `${e.cle}:${e.valeur}`);
  }
}
const j = new Journal(2);
for (const [c, v] of [["c12", "créée"], ["c13", "créée"], ["c12", "payée"], ["c12", "expédiée"]]) j.publier(c, v);
console.log("facturation  :", j.lire("facturation"));
console.log("facturation  :", j.lire("facturation"));
console.log("statistiques :", j.lire("statistiques"));
""", "journal.js", size="xs") + co("key", "La clé garde l’ordre", "Tous les événements de la commande 12 vont dans la même partition, donc dans l’ordre. Entre deux commandes, l’ordre n’est pas garanti, et cela suffit."))
S.section("Un producteur Kafka", fichier("""
import { Kafka } from "kafkajs";
const kafka = new Kafka({ clientId: "commandes", brokers: ["kafka:9092"] });

const p = kafka.producer({ idempotent: true });
await p.connect();
await p.send({ topic: "commandes.v1", messages: [{ key: "12", value: JSON.stringify({ type: "payee", id: 12 }) }] });

const c = kafka.consumer({ groupId: "facturation" });
await c.connect();
await c.subscribe({ topic: "commandes.v1", fromBeginning: true });
await c.run({ eachMessage: async ({ message }) => traiter(JSON.parse(message.value.toString())) });
""", "kafka.ts", size="sm") + caption("Exemple non exécuté : il demande un serveur Kafka."))

S.chapter("En production", "Voir la file grandir")
S.section("Quatre mesures", tbl(["Mesure", "Ce qu’elle dit"], [["travaux en attente", "les ouvriers suivent-ils ?"], ["âge du plus ancien", "le retard vécu par les clients"], ["travaux mis de côté", "un bug, ou un partenaire en panne"], ["durée d’un travail", "faut-il plus d’ouvriers, ou un meilleur code ?"]]) + js("""
const minutes = (enAttente, arriveeParS, dureeS, ouvriers) => {
  const net = ouvriers / dureeS - arriveeParS;
  return net <= 0 ? "la file ne se videra jamais" : `${(enAttente / net / 60).toFixed(1)} min`;
};
console.log("4 ouvriers  :", minutes(6000, 3, 2, 4));
console.log("20 ouvriers :", minutes(6000, 3, 2, 20));
""", "vider.js") + co("info", "Faut-il une file ?", "Pour commencer, une table <code>travaux</code> dans PostgreSQL et <code>SELECT … FOR UPDATE SKIP LOCKED</code> suffisent, dans la même transaction que la commande. pg-boss et Graphile Worker font cela."))

S.vote("Quel outil ?", "Une boutique envoie 200 emails par jour et a déjà PostgreSQL.", ["Un groupe de trois serveurs Kafka", "Une table de travaux dans PostgreSQL", "Un service par email", "Rien : envoyer pendant le clic"], "B", "Un outil de moins à surveiller, et la même transaction que la commande.")
S.exercise(1, "Travail ou événement ?", "<p>(a) « produire la facture 12 », (b) « commande 12 payée », (c) « redimensionner cette photo », (d) « client inscrit ».</p>", corr(["(a) travail", "(b) événement : facturation, stock et statistiques s’y intéressent", "(c) travail", "(d) événement", "Un travail se nomme avec un verbe à faire, un événement au passé."]), 5)
S.exercise(2, "L’ordre perdu", "<p>« Prix = 95 » puis « prix = 80 » arrivent dans l’ordre inverse chez un lecteur. Comment garder 80 ?</p>", js("""
const produit = { prix: 90, version: 1 };
const appliquer = (e) => e.version > produit.version ? Object.assign(produit, { prix: e.prix, version: e.version }) && "appliqué" : "ignoré, plus ancien";
console.log(appliquer({ prix: 80, version: 3 }));
console.log(appliquer({ prix: 95, version: 2 }));
console.log(produit);
""", "versions.js") + "<p>Autre solution : la même clé de partition pour un même produit.</p>", 8)
S.exercise(3, "Le travail qui dure", "<p>Un travail exporte 100 000 commandes en vingt minutes. À chaque livraison, l’ouvrier redémarre et tout recommence. Que faire ?</p>", corr(["Découper en lots de 1 000, un travail par lot.", "Garder la position atteinte après chaque lot.", "À l’arrêt : finir le lot en cours, puis s’arrêter.", "Écrire chaque lot dans son fichier : refaire un lot remplace le même fichier."]), 8)
S.section("Projet Souqly · étape 5", project("Sortez le travail du clic.", ["Mettez facture et email dans une file.", "Ajoutez reprises, attente croissante et mise de côté.", "Rendez chaque ouvrier idempotent.", "Arrêtez un ouvrier en plein travail et observez."],
    "aucun email perdu, aucun email en double, et une réponse au client en moins de 300 ms."), tag="Projet")
S.section("L’essentiel", ul(["Une file reporte un travail, un journal raconte ce qui est arrivé.", "Au moins une fois : l’ouvrier doit être idempotent.", "Un échec définitif reste visible.", "L’outil le plus simple d’abord."]), tag="Résumé")

QUIZ = [
    ("Que mettre dans un travail en file ?", ["L’objet complet avec ses relations", "L’identifiant de l’objet", "Le mot de passe de la base", "La page HTML"], 1, "L’ouvrier relit l’état actuel."),
    ("Pourquoi un ouvrier doit-il être idempotent ?", ["Il est plus rapide ainsi", "Un même travail peut arriver deux fois", "La file l’exige pour démarrer", "Pour éviter les accents"], 1, "La livraison est garantie au moins une fois."),
    ("Que garantit la clé d’un message Kafka ?", ["Une seule livraison de chaque message", "L’ordre entre messages de même clé", "Un seul lecteur au total", "Une durée de vie"], 1, "Même clé, même partition."),
    ("À quoi sert la file des échecs ?", ["À supprimer les erreurs", "À garder les travaux à examiner", "À accélérer les reprises", "À compter les clients"], 1, "Un échec visible peut être corrigé puis relancé."),
    ("6 travaux arrivent par seconde, chacun dure 2 s. Combien d’ouvriers au minimum ?", ["3", "Plus de 12", "6", "2"], 1, "Douze suffisent tout juste à suivre, sans jamais rattraper un retard."),
    ("Quel énoncé est un événement ?", ["Envoyer la facture", "Commande payée", "Redimensionner la photo", "Vider le cache"], 1, "Il décrit un fait passé, sans dire quoi faire."),
]
