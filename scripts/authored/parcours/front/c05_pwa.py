"""Front-end avancé · 5 : hors ligne."""
from fk import *

S = Session("front-end-avance", "c05-applications-hors-ligne", "Marcher sans réseau : les PWA",
            "Manifeste, service worker, IndexedDB, synchronisation et notifications", part="Aller plus loin")

S.section("L’atelier n’a pas de 4G",
    lead("Driss photographie ses poteries dans un village où le réseau passe une heure par jour. Il perd sa saisie à chaque coupure. Une PWA (<i>Progressive Web App</i>) s’installe, s’ouvre sans réseau, et envoie le travail plus tard.")
    + boxes([("Page", "votre application"), ("Service worker", "intercepte"), ("Cache", "fichiers"), ("IndexedDB", "données"), ("Réseau", "quand il est là", GREEN)], label="Entre la page et le réseau")
    + goals(["rendre un site installable ;", "choisir une stratégie de cache ;", "garder des données dans le navigateur ;", "envoyer plus tard, sans doublon."]))

S.chapter("S’installer et s’ouvrir", "Manifeste et service worker")
S.section("Le manifeste", fichier("""
{
  "name": "Souqly Atelier", "short_name": "Atelier", "lang": "fr", "dir": "auto",
  "id": "/atelier", "start_url": "/atelier?source=pwa", "display": "standalone",
  "background_color": "#ffffff", "theme_color": "#1a4f8b",
  "icons": [
    { "src": "/icone-192.png", "sizes": "192x192", "type": "image/png" },
    { "src": "/icone-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable" }
  ]
}
""", "manifest.webmanifest", size="sm") + tbl(["Système", "Installer"], [["Android, Windows, ChromeOS", "le navigateur le propose"], ["iPhone, iPad", "Partager, puis « Sur l’écran d’accueil » : à expliquer vous-même"], ["macOS", "Safari ou Chrome"]]))
SW = '''
const VERSION = "atelier-v2";

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(["/hors-ligne.txt"])));
  self.skipWaiting();                                       // pour cet exemple ; voir plus bas
});
self.addEventListener("activate", (e) => {                  // jeter les anciens caches
  e.waitUntil(caches.keys().then((l) => Promise.all(l.filter((n) => n !== VERSION).map((n) => caches.delete(n)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET" || !e.request.url.includes("/donnees/")) return;      // le reste passe normalement
  e.respondWith(
    fetch(e.request)
      .then((r) => { const copie = r.clone(); e.waitUntil(caches.open(VERSION).then((c) => c.put(e.request, copie))); return r; })
      .catch(async () => (await caches.match(e.request)) ?? caches.match("/hors-ligne.txt")),
  );
});
'''
S.section("Le service worker", fichier(SW, "sw.js", size="xs") + navig("""
await caches.open("atelier-v1");                                         // reste d'une ancienne version
await navigator.serviceWorker.register("/sw.js");
if (!navigator.serviceWorker.controller) await new Promise((r) => navigator.serviceWorker.addEventListener("controllerchange", r, { once: true }));

const lire = async (p) => (await (await fetch(p)).text()).trim();
console.log("avec réseau :", await lire("/donnees/stock.txt"));
await new Promise((r) => setTimeout(r, 100));
console.log("caches      :", (await caches.keys()).join(", "));
console.log("copie gardée :", Boolean(await caches.match("/donnees/stock.txt")));
""", "page.js", files={"sw.js": SW, "hors-ligne.txt": "Vous êtes hors ligne", "donnees/stock.txt": "Vase : 12"}))
S.section("Choisir une stratégie", tbl(["Stratégie", "Pour"], [["cache d’abord", "fichiers dont le nom contient une empreinte"], ["réseau d’abord, cache en secours", "pages, stock"], ["cache, puis mise à jour en arrière-plan", "photos, avis"], ["réseau seulement", "paiement, connexion"]]) + co("warn", "La version fantôme", "Un service worker mal réglé sert l’ancien site pendant des semaines, même après votre correction. Donnez une version au cache, affichez « Nouvelle version, recharger », et gardez un moyen de tout retirer : un <code>sw.js</code> qui se désinscrit.") + co("tip", "Workbox", "Cette bibliothèque écrit ces stratégies et la liste des fichiers. Avec Vite : <code>vite-plugin-pwa</code>. Avec Next.js : Serwist."))

S.chapter("Garder et envoyer", "IndexedDB et la file d’attente")
S.section("Une base dans le navigateur", navig("""
const promesse = (r) => new Promise((ok, non) => { r.onsuccess = () => ok(r.result); r.onerror = () => non(r.error); });
const ouverture = indexedDB.open("atelier", 1);
ouverture.onupgradeneeded = () => {                                        // la « migration »
  const t = ouverture.result.createObjectStore("fiches", { keyPath: "id" });
  t.createIndex("etat", "etat");
};
const db = await promesse(ouverture);

const ecrire = db.transaction("fiches", "readwrite").objectStore("fiches");
for (const f of [{ id: "a1", nom: "Vase", etat: "à envoyer" }, { id: "a2", nom: "Plat", etat: "envoyée" }, { id: "a3", nom: "Bol", etat: "à envoyer" }]) ecrire.put(f);

const attente = await promesse(db.transaction("fiches").objectStore("fiches").index("etat").getAll("à envoyer"));
console.log("à envoyer :", attente.map((f) => f.nom).join(", "));
console.log("conservation garantie :", typeof (await navigator.storage.persist()));
""", "fiches.js") + tbl(["", "localStorage", "IndexedDB"], [["Taille", "environ 5 Mo", "bien plus, selon l’espace libre"], ["Contenu", "textes", "objets, fichiers, photos"], ["Bloque la page", "oui", "non"], ["Service worker", "inaccessible", "accessible"]]) + co("info", "Le navigateur peut effacer", "Quand le disque est plein, ou après quelques semaines sans visite sur Safari. Envoyez vers le serveur dès que possible. En pratique, on utilise <code>idb</code> ou Dexie, plus agréables."))
S.section("Envoyer plus tard, une seule fois", js("""
const serveur = { recues: new Map(), enLigne: false, recevoir(id, f) { if (!this.enLigne) throw new Error("réseau"); const deja = this.recues.has(id); this.recues.set(id, f); if (this.perdreReponse) { this.perdreReponse = false; throw new Error("réponse perdue"); } return deja ? "déjà reçue" : "créée"; } };

const file = [];
const enregistrer = (f) => file.push({ id: "op-" + (file.length + 1), f });       // identifiant créé sur l'appareil : crypto.randomUUID()
function vider() {
  while (file.length) {
    try { console.log(file[0].id, serveur.recevoir(file[0].id, file[0].f)); file.shift(); }
    catch (e) { console.log(file[0].id, "→", e.message, "| en attente :", file.length); return; }
  }
}
enregistrer({ nom: "Vase" }); enregistrer({ nom: "Bol" });
vider();
serveur.enLigne = true; serveur.perdreReponse = true; vider(); vider();
console.log("fiches sur le serveur :", serveur.recues.size);
""", "synchroniser.js", size="xs") + co("key", "L’identifiant naît sur l’appareil", "Le serveur avait bien reçu la première fiche, mais la réponse s’est perdue. Le second envoi porte le même identifiant : rien n’est créé deux fois."))
S.section("Deux modifications, une fiche", tbl(["Règle", "Risque"], [["la dernière écriture gagne", "un travail disparaît en silence"], ["comparer les versions, demander en cas de conflit", "une question à l’utilisateur"], ["fusionner champ par champ", "règles à écrire"], ["types fusionnables : Yjs, Automerge", "plus complexe ; idéal pour un texte à plusieurs"]]) + caption("Pour toute une application pensée « local d’abord » : ElectricSQL, PowerSync, Replicache, Triplit."))

S.chapter("Prévenir", "Notifications")
S.section("Avec tact", corr(["Ne pas demander au premier écran : presque tout le monde refuse, et c’est définitif.", "Demander après une action : « Vous prévenir quand la commande part ? ».", "Le navigateur donne une adresse, votre serveur y envoie un message chiffré (Web Push, clés VAPID).", "Sur iPhone, l’application doit d’abord être installée.", "Une vraie nouvelle seulement, et un réglage pour arrêter."]))

S.vote("Quelle stratégie ?", "La page « Mes commandes », ouverte dans le train.", ["Cache d’abord, sans fin", "Réseau d’abord, dernière copie avec sa date en secours", "Réseau seulement", "Aucune"], "B", "On montre la vérité si elle est joignable, sinon une copie, en disant « vu à 9 h 12 ».")
S.exercise(1, "En ligne, vraiment ?", "<p><code>navigator.onLine</code> vaut <code>true</code>, et rien ne passe. Pourquoi ? Que faire ?</p>", corr(["Il dit seulement qu’un réseau existe : un Wi-Fi d’hôtel sans accès compte aussi.", "Essayer une vraie demande, avec un délai maximal.", "Laisser la file réessayer, avec une attente croissante.", "Afficher l’état de chaque fiche : « enregistrée ici », « envoyée »."]), 5)
S.exercise(2, "Se débarrasser d’un service worker", "<p>Votre ancien service worker sert une version cassée. Écrivez celui qui le remplace et disparaît.</p>", fichier("""
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil((async () => {
  for (const n of await caches.keys()) await caches.delete(n);
  await self.registration.unregister();
  for (const c of await self.clients.matchAll({ type: "window" })) c.navigate(c.url);
})()));
""", "sw.js", size="sm") + "<p>Même adresse que l’ancien, et jamais de cache HTTP long sur <code>sw.js</code>.</p>", 8)
S.exercise(3, "Que ne pas garder ?", "<p>L’ordinateur de l’atelier est partagé. Que ne faut-il pas mettre dans le cache ?</p>", corr(["Jetons, mots de passe, données bancaires.", "Pages personnelles d’un client, dans un cache commun à tous.", "Effacer caches et bases à la déconnexion.", "Garder par client, et seulement l’utile."]), 5)
S.section("Projet Souqly · étape 5", project("Donnez l’application « Atelier » aux artisans.", ["Rendez-la installable.", "Gardez une page de secours et les dernières fiches.", "Enregistrez fiches et photos sans réseau, puis synchronisez.", "Affichez l’état de chaque envoi."],
    "en mode avion, on crée trois fiches avec photo ; au retour du réseau, trois fiches exactement arrivent."), tag="Projet")
S.section("L’essentiel", ul(["Une stratégie de cache par type de contenu.", "IndexedDB pour les données, jamais pour les secrets.", "Un identifiant né sur l’appareil évite les doublons.", "Prévoir le retrait du service worker avant de l’installer."]), tag="Résumé")

QUIZ = [
    ("Que fait un service worker ?", ["Il accélère le processeur", "Il se place entre la page et le réseau", "Il remplace le serveur", "Il garde une page ouverte en arrière-plan"], 1, "Il peut répondre avec une copie quand le réseau manque."),
    ("Quelle stratégie pour un paiement ?", ["Cache d’abord", "Réseau seulement", "Cache puis mise à jour", "Page de secours"], 1, "Une réponse ancienne serait dangereuse."),
    ("Comment éviter qu’une fiche soit créée deux fois ?", ["Désactiver le réseau", "Créer l’identifiant sur l’appareil", "Attendre une minute", "Bloquer le bouton après le premier clic"], 1, "Le serveur reconnaît un envoi répété."),
    ("Que dit navigator.onLine ?", ["Que votre serveur répond", "Qu’un réseau existe, sans plus", "Que la 5G est active", "Que le cache est plein"], 1, "Seule une vraie demande prouve la connexion."),
    ("Pourquoi une version dans le nom du cache ?", ["Pour le chiffrer", "Pour jeter l’ancien contenu à la mise à jour", "Pour le partager", "Pour gagner de la place tout de suite"], 1, "Sinon, l’ancien site continue d’être servi."),
    ("Quand demander l’accord pour les notifications ?", ["Au premier affichage", "Après une action qui lui donne un sens", "À chaque page", "Dès l’installation, avant toute utilisation"], 1, "Un refus est difficile à défaire."),
]
