"""Back-end à grande échelle · 7 : architecture et résilience."""
from sk import *

S = Session("back-end-grande-echelle", "c07-architecture-et-resilience", "Monolithe, services et résilience",
            "Découper au bon moment, tenir la charge et survivre aux pannes", part="Voir plus large")

S.section("« Netflix le fait »",
    lead("Trois développeurs découpent une boutique en onze services. Six mois plus tard, ajouter un champ demande quatre livraisons coordonnées. Netflix a des milliers d’ingénieurs ; ils n’étaient que trois.")
    + tbl(["Architecture", "Convient quand"], [["monolithe", "on commence, l’équipe est petite"], ["monolithe découpé en modules", "le code grandit ; <b>le bon choix le plus souvent</b>"], ["quelques services", "une partie a une charge, un rythme ou une équipe à part"], ["microservices", "nombreuses équipes, plateforme et astreinte en place"], ["sans serveur (<i>serverless</i>)", "charge irrégulière, travaux courts"]])
    + goals(["repérer une vraie frontière ;", "calculer une capacité ;", "contenir une panne ;", "écrire une décision d’architecture."]))

S.chapter("Découper", "Où passe la frontière ?")
S.section("Un appel n’est plus un appel", tbl(["", "Dans un même programme", "Par le réseau"], [["Durée", "nanosecondes", "millisecondes"], ["Échec", "presque jamais", "certain, un jour"], ["Transaction", "une seule", "plus de transaction commune"], ["Renommer une fonction", "l’éditeur le fait", "deux versions à faire vivre"], ["Débogage", "une pile d’appels", "une trace entre machines"]]) + js("""
const dispo = (n, p) => (100 * p ** n).toFixed(2);
for (const n of [1, 3, 10]) console.log(`${n} service(s) à 99,9 % appelés en chaîne : ${dispo(n, 0.999)} %, soit ${((1 - 0.999 ** n) * 30 * 24 * 60).toFixed(0)} min de panne par mois`);
""", "disponibilite.js"))
S.section("Une saga : annuler ce qui est fait", js("""
async function saga(etapes) {
  const faites = [];
  for (const e of etapes) {
    try { console.log("→", await e.faire()); faites.push(e); }
    catch (err) {
      console.log("✘", err.message);
      for (const f of faites.reverse()) console.log("↩", await f.annuler());
      return "commande annulée";
    }
  }
  return "commande confirmée";
}
console.log(await saga([
  { faire: async () => "stock réservé", annuler: async () => "stock libéré" },
  { faire: async () => "90 MAD débités", annuler: async () => "90 MAD remboursés" },
  { faire: async () => { throw new Error("transporteur : zone non desservie"); }, annuler: async () => "" },
]));
""", "saga.js") + co("key", "Compenser, pas effacer", "Entre services, pas de <code>ROLLBACK</code>. On fait l’action inverse, et chaque annulation doit pouvoir être répétée. Autre choix ici : demander la zone au transporteur <b>avant</b> de débiter."))
S.section("Sortir un service, sans tout réécrire", corr(["Isoler le domaine dans le monolithe, avec une seule porte.", "Lui donner ses propres tables, que personne d’autre ne lit.", "Mettre une passerelle devant, qui envoie encore tout au monolithe.", "Écrire le service, lui envoyer une petite part du trafic, comparer.", "Augmenter, puis supprimer l’ancien code."]) + co("def", "Le figuier étrangleur", "Le nouveau pousse autour de l’ancien, jusqu’à le remplacer. À chaque étape, on peut s’arrêter."))

S.chapter("Tenir la charge", "Compter avant d’ajouter")
S.section("Combien faut-il de serveurs ?", js("""
// loi de Little : requêtes en cours = arrivées par seconde × durée
const enCours = (parSeconde, ms) => parSeconde * ms / 1000;
const visites = 200_000, pages = 6, pointe = 5;                         // la pointe : 5 fois la moyenne
const moyenne = visites * pages / 86_400, max = moyenne * pointe;
console.log(`${moyenne.toFixed(0)} req/s en moyenne, ${max.toFixed(0)} en pointe`);
console.log("en cours à 100 ms :", enCours(max, 100).toFixed(1), "| à 2 s :", enCours(max, 2000).toFixed(0));
""", "capacite.js") + co("key", "Une réponse lente occupe la place", "Même trafic, vingt fois plus de requêtes en cours. Accélérer une requête SQL vaut souvent mieux qu’ajouter des serveurs.") + tbl(["Étage", "Pour grandir"], [["pages et images", "CDN"], ["API", "plusieurs instances <b>sans état</b> derrière un répartiteur"], ["lectures en base", "index, cache, puis copies en lecture"], ["écritures en base", "machine plus grande, partitions ; le découpage en dernier"]]))
S.section("Vérifier avec une vraie charge", fichier("""
import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  stages: [{ duration: "2m", target: 100 }, { duration: "5m", target: 100 }, { duration: "1m", target: 0 }],
  thresholds: { http_req_duration: ["p(95)<400"], http_req_failed: ["rate<0.01"] },   // sinon, la CI échoue
};
export default function () {
  const r = http.get("https://recette.souqly.example/api/produits?page=1");
  check(r, { "statut 200": (x) => x.status === 200 });
  sleep(1);
}
""", "charge.js", size="sm") + co("warn", "Seulement sur vos propres serveurs", "Jamais sur le site d’un autre, ni sur votre production sans prévenir. Votre hébergeur peut aussi avoir des règles. Exemple non exécuté pour ce cours."))

S.chapter("Survivre", "Une panne aura lieu")
S.section("Contenir", tbl(["Technique", "Image", "Exemple"], [["cloisons", "les compartiments d’un navire", "un pool de connexions à part pour les rapports"], ["délestage", "refuser quelques clients pour servir les autres", "503 au-delà de 200 requêtes en cours"], ["mode dégradé", "rouler sans la radio", "catalogue sans avis"], ["délai transmis", "« il me reste 300 ms »", "ne pas travailler pour un client déjà parti"]]) + js("""
function limiter(max, travail) {
  let n = 0;
  return async () => { if (n >= max) return 503; n++; try { await travail(); return 200; } finally { n--; } };
}
const route = limiter(3, () => new Promise((r) => setTimeout(r, 30)));
console.log(await Promise.all(Array.from({ length: 5 }, route)));
""", "delestage.js"))
S.section("Écrire la décision", fichier("""
# ADR 7 : garder un monolithe modulaire

Date : 29 décembre 2026. État : accepté.

## Contexte
Trois développeurs, 200 000 visites par jour, une livraison par jour. Les images occupent 70 % du processeur.

## Décision
Garder un seul programme en modules. Sortir seulement le traitement des images, dans un ouvrier relié par une file.

## Conséquences
+ une seule livraison, des transactions simples
- une fuite de mémoire touche tout le site : on surveille et on garde deux instances

## À revoir si
une deuxième équipe arrive, ou si deux modules demandent des rythmes de livraison différents.
""", "docs/adr/0007-monolithe.md", size="sm", lang="text") + co("tip", "« À revoir si »", "Cette ligne évite de rejouer le débat chaque mois. On le rouvre quand la condition arrive."))

S.vote("Découper ?", "Une équipe de quatre veut des microservices parce que « le code est mélangé ».", ["Oui, cela obligera à ranger", "Non : ranger d’abord en modules, dans le même programme", "Oui, un service par table", "Non : réécrire dans un autre langage"], "B", "Le réseau ne range rien. Des modules mélangés deviennent des services mélangés, plus lents et plus fragiles.")
S.exercise(1, "Où couper ?", "<p>Souqly a catalogue, commandes, paiement, images, notifications. Si un seul devait sortir, lequel et pourquoi ?</p>", corr(["Les images : beaucoup de calcul, aucune transaction avec le reste, une file suffit.", "Notifications : bon candidat aussi, pour les mêmes raisons.", "Commandes et stock ensemble : une transaction les unit, les séparer coûterait une saga.", "Paiement : déjà chez un prestataire."]), 8)
S.exercise(2, "Le calcul", "<p>50 requêtes par seconde de 300 ms, instances de 20 requêtes simultanées. Combien d’instances, avec une de secours et 50 % de marge ?</p>", js("""
const enCours = 50 * 0.3, avecMarge = enCours * 1.5;
console.log(enCours, "en cours,", avecMarge, "avec marge →", Math.ceil(avecMarge / 20) + 1, "instances");
""", "instances.js"), 6)
S.exercise(3, "La panne en cascade", "<p>Le service des avis ralentit. Dix minutes plus tard, on ne peut plus payer. Reconstituez l’histoire et proposez trois remparts.</p>", corr(["La page produit attend les avis, sans délai maximal.", "Les requêtes s’empilent et occupent toutes les connexions.", "Le paiement, servi par le même programme, n’en trouve plus.", "Remparts : délai de 300 ms avec page sans avis ; disjoncteur ; cloison entre paiement et reste.", "Et une alerte sur le nombre de requêtes en cours, avant que les clients n’appellent."]), 10)
S.section("Projet Souqly · étape 7", project("Prenez une vraie décision d’architecture.", ["Dessinez Souqly : pièces, liens, données de chacune.", "Calculez la charge de pointe pour cent fois plus de visiteurs.", "Provoquez trois pannes en recette et notez ce que voit le client.", "Écrivez deux ADR."],
    "aucune de vos trois pannes n’empêche de payer une commande."), tag="Projet")
S.section("L’essentiel", ul(["Des modules d’abord, des services pour une raison précise.", "Entre services, on compense au lieu d’annuler.", "La durée des réponses décide de la capacité.", "Une décision écrite dit quand la revoir."]), tag="Résumé")

QUIZ = [
    ("Que faire d’un code mélangé, à quatre développeurs ?", ["Un service séparé pour chaque table de la base", "Des modules clairs dans un même programme", "Un service par développeur", "Une réécriture complète"], 1, "Les frontières se mettent au point plus facilement dans un seul programme."),
    ("Que devient la disponibilité de dix services à 99,9 % en chaîne ?", ["99,9 %", "Environ 99 %", "100 %", "90 %"], 1, "Les pannes s’additionnent presque."),
    ("Qu’est-ce qu’une saga ?", ["Une transaction unique ouverte sur plusieurs bases", "Une suite d’étapes avec des actions d’annulation", "Une base répartie", "Un test de charge"], 1, "Elle remplace la transaction commune entre services."),
    ("100 requêtes par seconde durent 200 ms. Combien en même temps ?", ["2", "20", "200", "500"], 1, "100 × 0,2 = 20, selon la loi de Little."),
    ("Qu’est-ce que le délestage ?", ["Supprimer des données", "Refuser une partie des demandes pour servir le reste", "Répartir toutes les demandes sur des serveurs voisins", "Compresser les images"], 1, "Mieux vaut servir 80 % des clients que personne."),
    ("À quoi sert un ADR ?", ["À mesurer la vitesse", "À garder le contexte et la raison d’une décision", "À lister les bugs", "À décrire pas à pas l’installation du projet"], 1, "Six mois plus tard, on comprend encore le choix."),
]
