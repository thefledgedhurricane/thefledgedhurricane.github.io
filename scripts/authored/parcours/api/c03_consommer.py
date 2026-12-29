"""Plateformes d’API · 3 : consommer une API fragile."""
from sk import *

FRAGILE = """
import http from "node:http";
export let appels = 0;
export function serveur(plan) {                     // plan : liste de [statut, délai, en-têtes]
  let i = 0;
  const s = http.createServer((q, r) => { appels++; const [st, d = 0, h = {}] = plan[Math.min(i++, plan.length - 1)];
    setTimeout(() => { r.writeHead(st, { "content-type": "application/json", ...h }); r.end(JSON.stringify(st === 200 ? { ok: true } : { title: "Indisponible" })); }, d); });
  return new Promise((ok) => s.listen(0, () => ok(`http://localhost:${s.address().port}`)));
}
"""
S = Session("plateformes-api", "c03-consommer-une-api", "Consommer une API sans tomber avec elle",
            "Délais, reprises, limites, idempotence et disjoncteur", part="Relier des services")

S.section("La panne des autres devient la vôtre",
    lead("Le service de livraison met soudain 30 secondes à répondre. Souqly l’attend à chaque commande. Les requêtes s’empilent, et tout le site s’arrête, même le catalogue.")
    + tbl(["Protection", "Question"], [["délai maximal", "combien de temps j’accepte d’attendre ?"], ["reprise", "vaut-il la peine de réessayer ?"], ["idempotence", "deux envois, deux effets ?"], ["disjoncteur", "faut-il arrêter d’appeler ?"], ["réponse de secours", "que montrer sans ce service ?"]])
    + goals(["fixer un délai ;", "réessayer sans aggraver la panne ;", "rendre un envoi idempotent ;", "respecter les limites d’une API."]))

S.chapter("Attendre et réessayer", "Mais pas trop")
S.section("Toujours un délai", js("""
import { serveur } from "./fragile.mjs";
const lent = await serveur([[200, 3000]]);

const t = performance.now();
try {
  await fetch(lent, { signal: AbortSignal.timeout(300) });
} catch (e) {
  console.log(e.name, performance.now() - t < 1000 ? "en moins d'une seconde" : "trop tard");
}
process.exit();
""", "delai.mjs", files={"fragile.mjs": FRAGILE}, lang="js", size="sm") + co("warn", "fetch attend très longtemps par défaut", "Sans <code>signal</code>, c’est l’autre service qui décide de votre durée de réponse."))
S.section("Réessayer avec patience", js("""
import { serveur } from "./fragile.mjs";
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
const REPRENABLE = new Set([408, 429, 500, 502, 503, 504]);

async function appeler(url, options = {}, { essais = 4, base = 50 } = {}) {
  for (let n = 1; ; n++) {
    let r, erreur;
    try { r = await fetch(url, { ...options, signal: AbortSignal.timeout(2000) }); } catch (e) { erreur = e; }
    if (r && !REPRENABLE.has(r.status)) return r;                     // succès, ou erreur définitive
    if (n === essais) { if (r) return r; throw erreur; }

    const demande = Number(r?.headers.get("retry-after")) * 1000;     // le serveur dit quand revenir
    const attente = demande || base * 2 ** (n - 1) * (0.5 + Math.random() / 2);
    console.log(`essai ${n} : ${r?.status ?? erreur.name}, on attend`, demande ? `${demande} ms` : "un peu plus");
    await pause(attente);
  }
}

const url = await serveur([[503], [429, 0, { "retry-after": "1" }], [200]]);
console.log("fin :", (await appeler(url)).status);
console.log("404 :", (await appeler(await serveur([[404]]))).status, "sans réessayer");
process.exit();
""", "reprise.mjs", files={"fragile.mjs": FRAGILE}, lang="js", size="xs") + cols(co("key", "Attente doublée, et un peu de hasard", "Sans hasard, mille clients reviennent à la même seconde et font retomber le service."), co("warn", "Réessayer un 400 est inutile", "La même demande fausse donnera la même erreur.")))

S.chapter("Ne pas payer deux fois", "L’idempotence")
S.section("Le délai ne dit pas si c’est fait", boxes([("Client", "paie 90 MAD"), ("Banque", "débite"), ("Réseau", "réponse perdue", RED), ("Client", "réessaie ?")], label="Une réponse perdue après un paiement réussi") + js("""
const deja = new Map();                                 // en vrai : une table, clé unique
let debits = 0;

function payer({ cle, montant }) {
  const vu = deja.get(cle);
  if (vu) return vu.montant === montant ? { ...vu.reponse, rejoue: true } : { statut: 422, erreur: "clé réutilisée pour autre chose" };
  debits++;
  const reponse = { statut: 201, paiement: `p${debits}`, montant };
  deja.set(cle, { montant, reponse });
  return reponse;
}

const cle = "commande-12-essai-1";                      // créée avant le premier envoi, gardée pour les reprises
console.log(payer({ cle, montant: 90 }));
console.log(payer({ cle, montant: 90 }));
console.log(payer({ cle, montant: 900 }));
console.log("débits :", debits);
""", "idempotence.js", size="sm") + co("def", "Idempotency-Key", "Un en-tête avec un identifiant unique de l’intention, pas de l’envoi. Stripe et d’autres l’acceptent. GET, PUT et DELETE sont idempotents par nature ; POST ne l’est pas."))
S.section("Couper avant de se noyer", js("""
function disjoncteur(appel, { seuil = 3, repos = 100 } = {}) {
  let echecs = 0, ouvertJusqua = 0;
  return async (...a) => {
    if (Date.now() < ouvertJusqua) throw new Error("circuit ouvert");
    try { const r = await appel(...a); echecs = 0; return r; }
    catch (e) { if (++echecs >= seuil) ouvertJusqua = Date.now() + repos; throw e; }
  };
}

let vrais = 0, panne = true;
const livraison = disjoncteur(async () => { vrais++; if (panne) throw new Error("panne"); return "24 h"; });
const delai = () => livraison().catch((e) => `2 à 5 jours (secours : ${e.message})`);

for (let i = 0; i < 5; i++) console.log(await delai());
panne = false; await new Promise((r) => setTimeout(r, 120));
console.log(await delai(), "| appels réels :", vrais);
""", "disjoncteur.js", size="xs") + co("key", "Une réponse de secours, décidée à l’avance", "« 2 à 5 jours » vaut mieux qu’une page d’erreur. Pour un paiement, il n’y a pas de secours : on le dit clairement."))
S.section("Des reprises au bon étage", co("warn", "3 × 3 × 3 = 27", "Le navigateur réessaie trois fois, votre API trois fois, sa bibliothèque trois fois : un clic devient 27 appels vers un service déjà à terre. On réessaie à un seul étage.") + tbl(["Langage", "Outils"], [["JavaScript", "<code>p-retry</code>, <code>cockatiel</code>, TanStack Query côté écran"], ["Java", "<code>@Retryable</code> de Spring, Resilience4j"], ["Python", "<code>tenacity</code>, <code>httpx</code>"]]))

S.chapter("Vivre avec des limites", "Quotas, pages, cache")
S.section("Rester sous la limite", js("""
async function parLots(taches, simultanees) {
  const resultats = []; let suivante = 0, enCours = 0, max = 0;
  const ouvrier = async () => {
    while (suivante < taches.length) {
      const i = suivante++;
      max = Math.max(max, ++enCours);
      resultats[i] = await taches[i]();
      enCours--;
    }
  };
  await Promise.all(Array.from({ length: simultanees }, ouvrier));
  return { total: resultats.length, max };
}
const tache = () => new Promise((r) => setTimeout(r, 5));
console.log(await parLots(Array(50).fill(tache), 5));
""", "lots.js", size="sm") + tbl(["Pour appeler moins", "Comment"], [["garder la réponse", "respecter <code>Cache-Control</code>"], ["demander « du nouveau ? »", "<code>If-None-Match</code> : 304 sans corps"], ["grouper", "une route qui accepte plusieurs identifiants"], ["être prévenu", "un webhook à la place d’une question toutes les minutes"]]) + co("tip", "Votre propre objet au milieu", "Un fichier <code>livraison.ts</code> parle à l’API externe et rend <b>vos</b> types. Changer de transporteur ne touche alors qu’un fichier."))

S.vote("Réessayer ?", "Un paiement échoue après un délai dépassé. Il n’y a pas de clé d’idempotence. Que faire ?", ["Réessayer trois fois", "Afficher « échec, recommencez »", "Demander l’état du paiement avant toute reprise", "Considérer qu’il est payé"], "C", "On ne sait pas si l’argent a été pris. On interroge la banque avec la référence de la commande.")
S.exercise(1, "Combien de temps ?", "<p>Délai de 2 s par essai, 4 essais, attentes de 200, 400 et 800 ms. Quelle est la pire durée ? Est-ce acceptable pendant un clic ?</p>", corr(["Essais : 4 × 2 = 8 s", "Attentes : 0,2 + 0,4 + 0,8 = 1,4 s", "Total : 9,4 s, trop long pour un clic.", "Pendant un clic : 2 essais au plus. Au-delà, répondre 202 et continuer en arrière-plan."]), 6)
S.exercise(2, "Corriger", "<p>Que manque-t-il ?</p>" + code("""
async function taux() {
  const r = await fetch("https://taux.example/v1/MAD?key=" + CLE);
  return (await r.json()).eur;
}
""", "taux.js", lang="js"), corr(["Un délai maximal.", "Un contrôle de <code>r.ok</code> : une page d’erreur en HTML ferait échouer <code>json()</code>.", "Une vérification du contenu, avec Zod par exemple.", "Un cache : un taux change peu dans l’heure.", "La clé dans un en-tête : une adresse finit dans les journaux."]), 6)
S.exercise(3, "Le transporteur est en panne", "<p>L’API du transporteur est arrêtée pendant une heure. Que doit-il se passer pour (a) le catalogue, (b) le panier, (c) la commande, (d) la création du bon de transport ?</p>", corr(["(a) rien : il n’en dépend pas", "(b) un délai approximatif, annoncé comme tel", "(c) la commande passe : elle est enregistrée et payée", "(d) le bon attend dans une file et sera créé au retour du service", "Une alerte prévient l’équipe si la file grossit."]), 8)
S.section("Projet Souqly · étape 3", project("Rendez Souqly solide.", ["Listez chaque appel externe, son délai et son secours.", "Écrivez un client unique avec délai et reprises.", "Ajoutez une clé d’idempotence à la création de commande.", "Simulez une panne avec un faux serveur lent."],
    "avec le transporteur arrêté, le catalogue s’affiche aussi vite qu’avant."), tag="Projet")
S.section("L’essentiel", ul(["Pas d’appel sans délai maximal.", "On réessaie les pannes passagères, avec attente croissante et hasard.", "Une clé d’idempotence rend la reprise sûre.", "Le secours se décide avant la panne."]), tag="Résumé")

QUIZ = [
    ("Quelle réponse mérite une reprise ?", ["400", "401", "404", "503"], 3, "503 annonce une indisponibilité passagère."),
    ("Pourquoi ajouter du hasard à l’attente ?", ["Pour que chaque client attende plus longtemps que le précédent", "Pour éviter que tous les clients reviennent ensemble", "Pour raccourcir l’attente", "Parce que l’API l’exige"], 1, "Un retour groupé ferait retomber le service."),
    ("Quand crée-t-on la clé d’idempotence ?", ["Après un échec, pour marquer la reprise", "Avant le premier envoi, puis on la garde", "Après la réponse", "Une fois par jour"], 1, "Elle désigne l’intention ; les reprises portent la même clé."),
    ("Que fait un disjoncteur ouvert ?", ["Il double les appels", "Il refuse tout de suite, sans appeler", "Il augmente le délai", "Il laisse passer une demande sur deux"], 1, "Le service en panne peut respirer, et vous répondez vite."),
    ("Que contient Retry-After ?", ["Le nombre d’essais restants", "Quand revenir", "L’adresse d’un autre serveur", "Le motif de l’erreur"], 1, "Une durée en secondes ou une date."),
    ("Pourquoi réessayer à un seul étage ?", ["Pour simplifier les journaux", "Parce que les reprises se multiplient entre elles", "Parce que HTTP limite les reprises", "Parce que le premier étage ne voit jamais l’erreur"], 1, "Trois étages de trois essais font 27 appels."),
]
