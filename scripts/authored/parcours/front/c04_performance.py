"""Front-end avancé · 4 : performance."""
from fk import *

S = Session("front-end-avance", "c04-performance", "Une interface qui répond",
            "Le fil principal, les longues tâches, les listes géantes, les workers et la mesure", part="Aller plus loin")

S.section("Votre ordinateur vous ment",
    lead("Sur votre machine, tout est instantané. Sur un téléphone à 1 200 dirhams, le même JavaScript s’exécute cinq à dix fois plus lentement, sur un réseau qui coupe dans l’ascenseur. C’est pourtant lui, le client.")
    + tbl(["Budget", "Pour"], [["16 ms", "une image, à 60 par seconde"], ["50 ms", "au-delà, une tâche est dite longue"], ["200 ms", "répondre à un geste (INP)"], ["2,5 s", "montrer l’essentiel (LCP)"]])
    + goals(["comprendre le fil principal ;", "découper un long calcul ;", "afficher dix mille lignes ;", "mesurer chez les visiteurs."]))

S.chapter("Le fil principal", "Un seul cuisinier")
S.section("Lire et écrire en alternance", navig("""
const boites = Array.from({ length: 1500 }, () => { const d = document.createElement("div"); d.style.cssText = "width:50%;height:4px"; document.body.append(d); return d; });
const mesurer = (f) => { const t = performance.now(); f(); return performance.now() - t; };

const alterne = mesurer(() => boites.forEach((b) => { const l = b.offsetWidth; b.style.width = l - 1 + "px"; }));      // lire, écrire, lire…
boites.forEach((b) => (b.style.width = "50%"));
const groupe = mesurer(() => { const l = boites.map((b) => b.offsetWidth); boites.forEach((b, i) => (b.style.width = l[i] - 1 + "px")); });

console.log("alterné est", alterne > groupe * 5 ? "plus de cinq fois plus lent" : "à peu près aussi rapide");
""", "disposition.js") + co("key", "Toutes les lectures, puis toutes les écritures", "Demander une taille après un changement oblige le navigateur à recalculer la page sur-le-champ. Dans une boucle, il recommence à chaque tour."))
S.section("Rendre la main", navig("""
const pause = () => scheduler.yield?.() ?? new Promise((r) => setTimeout(r));
function travailler(ms) { const f = performance.now() + ms; while (performance.now() < f); }

async function mesurer(decoupe) {
  const debut = performance.now(); let clic;
  scheduler.postTask(() => (clic = performance.now() - debut), { delay: 5, priority: "user-blocking" });      // comme un clic, après 5 ms
  for (let i = 0; i < 20; i++) { travailler(10); if (decoupe) await pause(); }
  while (!clic) await new Promise((r) => setTimeout(r));
  return clic;
}
console.log("d'un bloc :", (await mesurer(false)) > 150 ? "le clic attend la fin" : "le clic passe vite");
console.log("découpé   :", (await mesurer(true)) > 150 ? "le clic attend la fin" : "le clic passe vite");
""", "decouper.js") + tbl(["Outil", "Quand"], [["<code>scheduler.yield()</code>", "un calcul découpable ; il reprend avant les minuteries ordinaires, mais après les gestes"], ["<code>startTransition</code> (React)", "un rendu lourd, qui peut être interrompu"], ["<code>useDeferredValue</code>", "la liste suit la saisie avec un léger retard"], ["<code>requestIdleCallback</code>", "un travail sans urgence"], ["Web Worker", "un calcul qui ne se découpe pas"]]))
S.section("Un deuxième cuisinier", navig("""
const code = `onmessage = ({ data }) => { let s = 0; for (let i = 0; i < data; i++) s += Math.sqrt(i) % 7; postMessage(Math.round(s)); };`;
const ouvrier = new Worker(URL.createObjectURL(new Blob([code], { type: "text/javascript" })));

let battements = 0; const coeur = setInterval(() => battements++, 4);       // la page reste-t-elle vivante ?
const resultat = await new Promise((r) => { ouvrier.onmessage = (e) => r(e.data); ouvrier.postMessage(8e7); });
clearInterval(coeur); ouvrier.terminate();
console.log("résultat :", resultat > 0, "| la page a continué de vivre :", battements > 5);
""", "ouvrier.js") + co("info", "Un worker n’a pas de page", "Ni <code>document</code>, ni variables partagées : il reçoit et rend des messages. Bon usage : analyser un gros fichier CSV, réduire une photo, chercher dans un index."))

S.chapter("Rendre moins", "Listes et composants")
S.section("Dix mille lignes, vingt éléments", js("""
function fenetre({ defilement, hauteurVue, hauteurLigne, total, marge = 3 }) {
  const premier = Math.max(0, Math.floor(defilement / hauteurLigne) - marge);
  const dernier = Math.min(total, Math.ceil((defilement + hauteurVue) / hauteurLigne) + marge);
  return { premier, dernier, dessinees: dernier - premier, decalage: premier * hauteurLigne, hauteurTotale: total * hauteurLigne };
}
console.log(fenetre({ defilement: 120_000, hauteurVue: 600, hauteurLigne: 40, total: 10_000 }));
""", "fenetre.js") + tbl(["Solution", "On garde"], [["des pages", "adresse, recherche du navigateur, simplicité"], ["liste virtuelle (TanStack Virtual)", "le défilement ; attention au clavier et à Ctrl+F"], ["<code>content-visibility: auto</code>", "tout le HTML ; le navigateur saute ce qui est hors écran"]]))
S.section("React : le compilateur", tbl(["Avant", "Avec React Compiler"], [["<code>memo</code>, <code>useMemo</code>, <code>useCallback</code> à la main", "ajoutés pendant la construction"], ["une dépendance oubliée, un vieux résultat", "calculées par l’outil"], ["composants impurs tolérés", "signalés, puis laissés de côté"]]) + co("warn", "Il ne corrige pas tout", "Un état placé trop haut, une liste de dix mille lignes ou une requête en cascade restent lents. Commencez par React DevTools, onglet Profiler : « pourquoi ceci s’est-il redessiné ? »"))

S.chapter("Charger moins", "Et dans le bon ordre")
S.section("Ordre de priorité", fichier("""
<link rel="preconnect" href="https://photos.souqly.example">
<link rel="preload" as="image" href="/hero-800.avif" imagesrcset="…" fetchpriority="high">
<script type="speculationrules">{ "prerender": [{ "where": { "href_matches": "/produits/*" }, "eagerness": "moderate" }] }</script>
<script src="https://discussion.example/widget.js" defer></script>
""", "head.html", size="xs") + js("""
const allerRetour = 150, debit = 1.6e6 / 8;                             // réseau mobile moyen : ms, octets par seconde
const cascade = (fichiers) => fichiers.reduce((t, ko) => t + allerRetour + ko * 1024 / debit * 1000, 0);
const parallele = (fichiers) => allerRetour + fichiers.reduce((t, ko) => t + ko, 0) * 1024 / debit * 1000;
const f = [40, 170, 60];
console.log("chacun découvre le suivant :", Math.round(cascade(f)), "ms | annoncés ensemble :", Math.round(parallele(f)), "ms");
console.log("170 ko de moins            :", Math.round(parallele([40, 60])), "ms");
""", "reseau.js") + co("key", "Les scripts des autres", "Discussion, publicité, statistiques : souvent plus lourds que tout votre site. Pour chacun, demandez qui l’utilise, puis chargez-le après la première action du visiteur."))
S.section("Mesurer pour de vrai", navig("""
const vus = [];
new PerformanceObserver((l) => vus.push(...l.getEntries().map((e) => e.entryType))).observe({ type: "longtask", buffered: true });
performance.mark("filtre-debut");
const f = performance.now() + 120; while (performance.now() < f);          // un filtre trop lent
performance.mark("filtre-fin");
const m = performance.measure("filtre", "filtre-debut", "filtre-fin");
await new Promise((r) => setTimeout(r, 200));
console.log(m.name, m.duration >= 120 ? "dépasse 100 ms" : "ok", "| tâche longue vue :", vus.includes("longtask"));
""", "mesures.js") + tbl(["Source", "Dit"], [["Lighthouse, DevTools", "pourquoi c’est lent, sur votre machine"], ["paquet <code>web-vitals</code>, envoyé à vos mesures", "ce que vivent <b>vos</b> visiteurs"], ["CrUX, Search Console", "ce que Google a vu"]]))

S.vote("Que faire d’abord ?", "La recherche saccade : 5 000 produits filtrés et affichés à chaque lettre.", ["Passer à un autre cadre", "Afficher 50 résultats au plus", "Ajouter useMemo partout", "Un serveur plus puissant"], "B", "Personne ne lit 5 000 lignes. Dessiner moins règle l’essentiel ; on mesure ensuite ce qui reste.")
S.exercise(1, "Où passent les 480 ms ?", "<p>Un clic sur « Trier » : 20 ms d’attente, 60 ms de tri, 340 ms de rendu, 60 ms d’affichage. Où agir, et comment ?</p>", corr(["Le rendu pèse 70 % : c’est lui qu’il faut réduire.", "Virtualiser ou paginer, pour dessiner moins de lignes.", "Montrer tout de suite que le clic a compté, puis trier dans <code>startTransition</code>.", "Accélérer le tri ne gagnerait que 60 ms au mieux."]), 6)
S.exercise(2, "La fuite", "<p>Après une heure, l’onglet pèse 1,2 Go. Chaque fiche ouverte ajoute un écouteur sur <code>window</code>. Corrigez, puis dites comment vérifier.</p>", fichier("""
useEffect(() => {
  const arret = new AbortController();
  window.addEventListener("resize", calculer, { signal: arret.signal });
  return () => arret.abort();                       // retire tous les écouteurs liés
}, []);
""", "Fiche.tsx", size="sm") + "<p>DevTools, onglet Mémoire : une image avant, dix fiches ouvertes et fermées, une image après. Le nombre d’éléments détachés doit rester stable.</p>", 8)
S.exercise(3, "Écrire un budget", "<p>Proposez quatre limites pour la page produit, et l’endroit où chacune est vérifiée.</p>", corr(["JavaScript compressé : 130 ko, dans la CI.", "Image principale : 120 ko, à l’envoi de la photo.", "LCP au 75<sup>e</sup> centile : 2,5 s, dans les mesures réelles.", "Aucune tâche de plus de 200 ms au clic sur « Ajouter », dans un parcours Playwright ralenti."]), 6)
S.section("Projet Souqly · étape 4", project("Rendez Souqly agréable sur un petit téléphone.", ["Mesurez trois pages avec processeur ralenti six fois et réseau lent.", "Corrigez la plus grosse cause de chacune.", "Envoyez LCP, INP et CLS réels vers votre journal.", "Ajoutez un budget à la CI."],
    "taper dans la recherche reste fluide avec 5 000 produits et le processeur ralenti."), tag="Projet")
S.section("L’essentiel", ul(["Un seul fil dessine et répond : ne le bloquez pas.", "Dessiner moins bat dessiner plus vite.", "Lire tout, puis écrire tout.", "On mesure chez les visiteurs, avant et après."]), tag="Résumé")

QUIZ = [
    ("Quelle durée maximale vise-t-on pour répondre à un geste ?", ["16 ms", "200 ms", "1 seconde", "2,5 secondes"], 1, "C’est la limite d’un bon INP."),
    ("Pourquoi grouper les lectures de taille ?", ["Pour la lisibilité", "Pour éviter de recalculer la page à chaque tour", "Pour que le navigateur garde les tailles en mémoire", "Pour l’accessibilité"], 1, "Une lecture après une écriture force le calcul."),
    ("Que ne peut pas faire un Web Worker ?", ["Un calcul long", "Modifier la page", "Recevoir un message", "Lire un tableau"], 1, "Il n’a pas accès au document."),
    ("Que fait une liste virtuelle ?", ["Elle compresse les données", "Elle ne dessine que les lignes visibles", "Elle charge depuis un serveur virtuel", "Elle trie plus vite"], 1, "Dix mille lignes, une vingtaine d’éléments."),
    ("Que mesure Lighthouse sur votre ordinateur ?", ["L’expérience de tous vos clients", "Une visite simulée, utile pour chercher les causes", "Le trafic", "La moyenne des visites réelles du dernier mois"], 1, "Les mesures réelles complètent le tableau."),
    ("À quoi sert startTransition ?", ["À lancer un calcul dans un autre processus", "À marquer un rendu comme interrompable", "À charger une image", "À changer de route"], 1, "La saisie reste prioritaire."),
]
