"""Back-end à grande échelle · 6 : temps réel et recherche."""
from pathlib import Path

from sk import *

S = Session("back-end-grande-echelle", "c06-temps-reel-et-recherche", "Temps réel et recherche",
            "SSE, WebSocket, index inversé, pertinence et moteurs de recherche", part="Travailler à plusieurs")

S.section("Deux attentes modernes",
    lead("Voir la commande arriver sans recharger. Taper « tapi bleu » et trouver « Tapis berbère bleu ». Aucune des deux n’est magique : on peut en écrire le cœur en vingt lignes.")
    + tbl(["Technique", "Sens", "Pour"], [["interroger régulièrement", "client vers serveur", "un état qui change peu"], ["SSE", "serveur vers client", "notifications, réponse d’IA mot par mot"], ["WebSocket", "les deux", "discussion, édition à plusieurs, jeu"], ["WebRTC", "entre navigateurs", "voix, vidéo"]])
    + goals(["envoyer un flux avec SSE ;", "gérer une connexion WebSocket ;", "comprendre un index inversé ;", "choisir un moteur de recherche."]))

S.chapter("Le direct", "Du plus simple au plus complet")
S.section("SSE : du HTTP qui ne se termine pas", js("""
import express from "express";
const app = express();
const abonnes = new Set();

app.get("/flux", (req, res) => {
  res.set({ "Content-Type": "text/event-stream", "Cache-Control": "no-cache" }).flushHeaders();
  abonnes.add(res);
  req.on("close", () => abonnes.delete(res));                       // sinon, la mémoire fuit
});
const annoncer = (id, donnees) => { for (const r of abonnes) r.write(`id: ${id}\\nevent: commande\\ndata: ${JSON.stringify(donnees)}\\n\\n`); };

const s = app.listen(0); await new Promise((r) => s.once("listening", r));
const arret = new AbortController();
const r = await fetch(`http://localhost:${s.address().port}/flux`, { signal: arret.signal });
annoncer(1, { numero: 12, total: 90 });
console.log(new TextDecoder().decode((await r.body.getReader().read()).value));
arret.abort(); await new Promise((x) => setTimeout(x, 50));
console.log("abonnés restants :", abonnes.size);
process.exit();
""", "flux.js", size="xs") + fichier("""
const source = new EventSource("/flux");                 // se reconnecte tout seul
source.addEventListener("commande", (e) => afficher(JSON.parse(e.data)));
""", "navigateur.js", size="sm") + co("key", "Le numéro permet de rattraper", "À la reconnexion, le navigateur envoie <code>Last-Event-ID</code>. Le serveur renvoie ce qui a été manqué, s’il l’a gardé."))
S.section("WebSocket : dans les deux sens", js("""
import { WebSocketServer, WebSocket } from "ws";
const serveur = new WebSocketServer({ port: 0 });
const salons = new Map();

serveur.on("connection", (ws, req) => {
  const salon = new URL(req.url, "http://x").searchParams.get("salon");
  const membres = salons.get(salon) ?? salons.set(salon, new Set()).get(salon);
  membres.add(ws);
  ws.on("message", (brut) => {
    let m; try { m = JSON.parse(brut); } catch { return ws.close(1007, "JSON attendu"); }
    if (typeof m.texte !== "string" || m.texte.length > 500) return ws.send('{"erreur":"message refusé"}');
    for (const c of membres) if (c.readyState === WebSocket.OPEN) c.send(JSON.stringify({ texte: m.texte }));
  });
  ws.on("close", () => membres.delete(ws));
});
await new Promise((r) => serveur.once("listening", r));

const entrer = (nom, salon) => new Promise((ok) => { const w = new WebSocket(`ws://localhost:${serveur.address().port}/?salon=${salon}`);
  w.on("message", (m) => console.log(`${nom} reçoit`, m.toString())); w.on("open", () => ok(w)); });
const sara = await entrer("Sara", "atelier-2"), driss = await entrer("Driss", "atelier-2"), ali = await entrer("Ali", "atelier-3");
sara.send(JSON.stringify({ texte: "Le vase est-il disponible ?" }));
await new Promise((r) => setTimeout(r, 100)); process.exit();
""", "discussion.js", size="xs") + tbl(["À prévoir", "Pourquoi"], [["vérifier l’identité à la connexion, puis à chaque action", "la connexion peut durer des heures"], ["un battement toutes les 30 secondes", "repérer une connexion morte"], ["reconnexion avec attente et hasard", "après une livraison, tout le monde revient ensemble"], ["Redis entre les serveurs", "Sara et Driss peuvent être sur deux machines"]]))

S.chapter("La recherche", "Comment un moteur trouve")
S.section("L’index inversé", js("""
const fiches = { 1: "Tapis berbère en laine bleue", 2: "Vase bleu de Safi", 3: "Bol en zellige", 4: "Grand tapis de prière bleu" };
const VIDES = new Set(["en", "de", "le", "la", "un", "une"]);
const mots = (t) => t.toLowerCase().normalize("NFD").replace(/\\p{M}/gu, "").match(/[a-z]+/g)
  .filter((m) => !VIDES.has(m)).map((m) => m.replace(/(es|e|s)$/, ""));             // racine très simplifiée

const index = new Map();
for (const [id, t] of Object.entries(fiches)) for (const m of mots(t)) (index.get(m) ?? index.set(m, new Set()).get(m)).add(id);
console.log("bleu →", [...index.get("bleu")]);

function chercher(q) {
  const n = Object.keys(fiches).length, notes = new Map();
  for (const m of mots(q)) for (const id of index.get(m) ?? [])
    notes.set(id, (notes.get(id) ?? 0) + Math.log(1 + n / index.get(m).size) / Math.sqrt(mots(fiches[id]).length));   // un mot rare compte plus
  return [...notes].sort((a, b) => b[1] - a[1]).map(([id, s]) => `${fiches[id]} (${s.toFixed(2)})`);
}
console.log(chercher("Tapis bleus"));
""", "index.js", size="xs") + co("def", "Index inversé", "Au lieu de « texte → mots », on garde « mot → textes ». Chercher revient à lire quelques listes courtes. La note mêle rareté du mot et longueur du texte, comme la formule BM25 des vrais moteurs."))
S.section("Accepter une faute", supasql("""
CREATE EXTENSION IF NOT EXISTS pg_trgm;
SELECT nom, round(similarity(nom, 'tajin emaile')::numeric, 2) AS proche
FROM produits ORDER BY proche DESC, nom LIMIT 3;
""", "trigrammes.sql", size="sm", prep=(Path(__file__).resolve().parent.parent / "souqly.sql").read_text(encoding="utf-8")) + co("info", "Des morceaux de trois lettres", "« tajin » et « tajine » partagent presque tous leurs morceaux. Un index GIN rend la recherche rapide."))
S.section("Choisir un moteur", tbl(["Outil", "Pour"], [["PostgreSQL : texte et trigrammes", "commencer ; jusqu’à des centaines de milliers de fiches"], ["Meilisearch, Typesense", "recherche instantanée, tolérante, facile à installer"], ["Elasticsearch, OpenSearch", "gros volumes, journaux, analyses"], ["Algolia", "service géré, très rapide à mettre en place"]]) + co("warn", "Un index est une copie", "Il faut l’alimenter par événements, savoir le reconstruire, et accepter une seconde de retard. Et il ignore vos droits : ne lui donnez jamais une donnée privée sans filtre côté serveur."))
S.section("Une bonne page de recherche", corr(["Garder la demande et les filtres dans l’adresse.", "Attendre 200 ms après la dernière lettre, et annuler la requête précédente.", "Montrer le nombre de résultats par filtre.", "Zéro résultat : proposer une correction ou des produits proches.", "Noter les demandes sans résultat : c’est une liste de produits à ajouter."]))

S.vote("Quelle technique ?", "Afficher l’état d’une livraison, qui change trois fois par jour.", ["WebSocket", "WebRTC", "Recharger au retour sur la page, ou chaque minute", "Un message Kafka vers le navigateur"], "C", "Une connexion ouverte en permanence pour trois changements n’apporte rien.")
S.exercise(1, "Rattraper", "<p>Le client revient avec <code>Last-Event-ID: 2</code>. Écrivez la fonction qui rend les événements manqués, en gardant les cent derniers.</p>", js("""
const recents = [];
const garder = (e) => { recents.push(e); if (recents.length > 100) recents.shift(); };
function manques(dernier) {
  if (recents.length && dernier < recents[0].id - 1) return "trop ancien : recharger la page";
  return recents.filter((e) => e.id > dernier).map((e) => e.id);
}
for (let i = 1; i <= 5; i++) garder({ id: i });
console.log(manques(2));
for (let i = 6; i <= 200; i++) garder({ id: i });
console.log(manques(2));
""", "rattraper.js"), 8)
S.exercise(2, "Deux serveurs", "<p>Sara écrit, Driss ne reçoit rien. Ils sont sur deux serveurs différents. Expliquez et corrigez.</p>", corr(["Chaque serveur ne connaît que ses propres connexions.", "Publier le message dans Redis (Pub/Sub ou Streams).", "Chaque serveur est abonné et transmet à ses membres du salon.", "Enregistrer d’abord le message en base : Pub/Sub ne garde rien."]), 8)
S.exercise(3, "Les bons résultats", "<p>« bol » montre d’abord « Lot de 12 serviettes, bol offert ». Que régler ?</p>", corr(["Donner plus de poids au nom qu’à la description.", "Préférer les textes courts où le mot tient une grande place.", "Ajouter un signal du métier : ventes, stock disponible.", "Écrire vingt demandes avec les résultats attendus, et les vérifier à chaque réglage."]), 6)
S.section("Projet Souqly · étape 6", project("Ajoutez le direct et une vraie recherche.", ["Annoncez les commandes à l’artisan avec SSE.", "Gérez la coupure et le rattrapage.", "Écrivez la recherche en français, tolérante aux fautes.", "Préparez vingt demandes d’essai et leurs résultats attendus."],
    "couper le réseau une minute ne fait perdre aucune commande à l’écran."), tag="Projet")
S.section("L’essentiel", ul(["SSE suffit quand seul le serveur parle.", "Une connexion ouverte se vérifie, se nettoie et se reconnecte.", "Un index inversé va du mot vers les textes.", "La qualité d’une recherche se mesure avec des exemples."]), tag="Résumé")

QUIZ = [
    ("Que permet SSE ?", ["Au client d’envoyer un flux vidéo", "Au serveur d’envoyer des événements au client", "De relier deux navigateurs", "Au client et au serveur d’écrire à tout moment"], 1, "Le flux va dans un seul sens, sur HTTP."),
    ("Que contient un index inversé ?", ["Les textes écrits à l’envers", "Pour chaque mot, la liste des textes", "Pour chaque texte, sa date", "Les mots interdits"], 1, "C’est ce qui rend la recherche rapide."),
    ("Pourquoi un mot rare compte-t-il plus ?", ["Il est cherché plus souvent", "Il distingue mieux les textes", "Il est mieux écrit", "Il est plus récent"], 1, "« zellige » dit plus que « bleu »."),
    ("Que faire quand une connexion se ferme ?", ["Rien", "Retirer l’abonné de la liste", "Redémarrer le serveur", "Vider la base"], 1, "Sinon, la mémoire grandit et les envois échouent."),
    ("Pourquoi Redis entre plusieurs serveurs WebSocket ?", ["Pour stocker les photos", "Pour transmettre un message aux abonnés des autres serveurs", "Pour chiffrer la discussion", "Pour que chaque abonné reste toujours sur le même serveur"], 1, "Chaque serveur ne voit que ses connexions."),
    ("Qu’est-ce qu’un index de recherche externe ?", ["Une table de plus, mise à jour dans la transaction", "Une copie, à alimenter et à savoir reconstruire", "Une sauvegarde complète", "Un cache du navigateur"], 1, "La base reste la référence."),
]
