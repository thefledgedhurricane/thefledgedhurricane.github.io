"""DevOps · 7 : observabilité."""
from sk import *

S = Session("devops-cloud", "c07-observabilite", "Observer : journaux, mesures, traces",
            "Savoir avant les clients, comprendre vite, et ne réveiller que pour une bonne raison", part="Exploiter")

S.section("C’est un client qui vous a prévenu",
    lead("Le paiement échouait depuis deux heures. Tous les voyants étaient verts : processeur, mémoire, disque. Personne ne mesurait la seule chose importante : <b>les clients arrivent-ils à payer ?</b>")
    + tbl(["Signal", "Répond à", "Outils"], [["mesures", "combien ? depuis quand ?", "Prometheus, Grafana"], ["journaux", "que s’est-il passé pour cette commande ?", "Loki, Elasticsearch, Axiom"], ["traces", "où est passé le temps ?", "Tempo, Jaeger"], ["erreurs", "quelle ligne, quel navigateur ?", "Sentry"], ["mesures chez le client", "la page est-elle rapide pour de vrai ?", "Vercel, Grafana Faro"]])
    + goals(["écrire un journal utile ;", "choisir quatre mesures ;", "suivre une requête entre services ;", "écrire une alerte et un objectif."]))

S.chapter("Les signaux", "Trois angles sur le même problème")
S.section("Un journal que l’on peut interroger", js("""
import { AsyncLocalStorage } from "node:async_hooks";
const contexte = new AsyncLocalStorage();
const MASQUES = new Set(["motDePasse", "jeton", "carte"]);

function journal(niveau, message, champs = {}) {
  const propres = Object.fromEntries(Object.entries(champs).map(([c, v]) => [c, MASQUES.has(c) ? "[masqué]" : v]));
  console.log(JSON.stringify({ niveau, message, ...contexte.getStore(), ...propres }));
}

async function payer(commande) {
  journal("info", "paiement demandé", { commande, total: 90, jeton: "tok_123" });
  await null;
  journal("error", "paiement refusé", { commande, code: "solde" });
}
await contexte.run({ requete: "r-81f2", client: 7 }, () => payer(12));   // en vrai : randomUUID()
""", "journal.js", size="xs") + co("key", "Un identifiant par requête", "Toutes les lignes d’une même demande portent le même numéro, sans le passer de fonction en fonction. On le rend aussi au client : « erreur r-81f2 » suffit alors au support."))
S.section("Quatre mesures d’abord", tbl(["Mesure", "Pour une API"], [["trafic", "requêtes par seconde"], ["erreurs", "part de réponses 5xx"], ["durée", "50<sup>e</sup>, 95<sup>e</sup> et 99<sup>e</sup> centiles"], ["saturation", "connexions, files, mémoire"]]) + js("""
const durees = [...Array(96).fill(50), 1200, 1500, 2000, 9000];
const centile = (l, p) => l.toSorted((a, b) => a - b)[Math.ceil(l.length * p / 100) - 1];
console.log("moyenne :", durees.reduce((a, b) => a + b) / durees.length, "ms");
console.log("p50 :", centile(durees, 50), "| p95 :", centile(durees, 95), "| p99 :", centile(durees, 99));
// une page fait 20 appels : quelle chance de croiser un des 4 % lents ?
console.log("pages touchées :", Math.round((1 - 0.96 ** 20) * 100), "%");
""", "centiles.js") + co("warn", "La moyenne ne décrit personne", "Aucun client n’a attendu 185 ms. Et une lenteur « rare » touche plus de la moitié des pages qui font vingt appels."))
S.section("Une trace", js("""
const spans = [
  { nom: "POST /commandes", debut: 0, duree: 820 }, { nom: "lire le panier", debut: 5, duree: 25, dans: 1 },
  { nom: "SQL × 24 produits", debut: 32, duree: 410, dans: 1 }, { nom: "banque", debut: 450, duree: 350, dans: 1 }];
for (const s of spans) console.log((" ".repeat((s.dans ?? 0) * 2) + s.nom).padEnd(22), " ".repeat(s.debut / 25) + "█".repeat(Math.max(1, s.duree / 25)), s.duree + " ms");
""", "trace.js") + co("def", "OpenTelemetry", "La norme commune pour produire traces, mesures et journaux, puis les envoyer à l’outil de votre choix. L’en-tête <code>traceparent</code> relie les morceaux d’un service à l’autre. Node.js et Spring Boot ont une instrumentation automatique.") + caption("Ici, la trace montre tout de suite un N + 1 : 24 requêtes SQL prennent la moitié du temps."))

S.chapter("Alerter", "Peu, et bien")
S.section("Un objectif, une marge d’erreur", js("""
const minutes = (objectif, jours = 30) => ((1 - objectif) * jours * 24 * 60).toFixed(0);
for (const o of [0.99, 0.999, 0.9999]) console.log(`${(o * 100).toFixed(2)} % → ${minutes(o)} min d'échec permises par mois`);

const consommation = (tauxErreur, objectif) => tauxErreur / (1 - objectif);
console.log("1,5 % d'erreurs avec un objectif de 99,9 % : marge brûlée", consommation(0.015, 0.999).toFixed(0), "fois trop vite");
""", "objectif.js") + tbl(["Terme", "Exemple"], [["SLI, la mesure", "part des paiements réussis en moins de 3 s"], ["SLO, l’objectif", "99,5 % sur 30 jours"], ["marge d’erreur", "les 0,5 % : tant qu’il en reste, on livre ; épuisée, on répare"]]))
S.section("Une bonne alerte", fichier("""
groups:
  - name: souqly
    rules:
      - alert: PaiementsEnEchec
        expr: |
          sum(rate(paiements_total{resultat="echec"}[10m]))
            / sum(rate(paiements_total[10m])) > 0.05
        for: 5m
        labels: { gravite: reveil }
        annotations:
          resume: "Plus de 5 % des paiements échouent depuis 5 minutes"
          guide: "https://wiki.souqly.example/guides/paiements"
""", "alertes.yml", size="sm") + tbl(["Réveiller quelqu’un", "Noter pour demain"], [["les clients ne peuvent plus payer", "disque à 70 %"], ["la marge d’erreur fond en une heure", "un travail de nuit a échoué une fois"]]) + co("warn", "Une alerte sans action se supprime", "Dix fausses alertes par nuit, et la onzième, la vraie, est ignorée."))

S.chapter("Pendant et après", "La panne")
S.section("Une heure de panne", corr(["<b>Une</b> personne dirige, une autre cherche, une troisième informe.", "Rétablir d’abord : revenir en arrière, couper un drapeau, ajouter une instance.", "Noter l’heure de chaque action.", "Informer les clients à heure fixe, même sans nouveauté.", "Dans les trois jours, écrire le compte rendu."]) + fichier("""
# Panne du 14 décembre : paiements refusés pendant 48 minutes
Effet      : 212 clients n'ont pas pu payer, environ 38 000 MAD de commandes retardées.
Chronologie: 10 h 02 livraison 1.8 · 10 h 05 premières erreurs · 10 h 31 premier appel d'un client · 10 h 50 retour à 1.7
Causes     : une variable absente en production ; aucun contrôle au démarrage ; aucune alerte sur les paiements.
Bien passé : le retour en arrière a pris deux minutes.
Actions    : valider les réglages au démarrage (Lina, 18/12) · alerte sur les paiements (Omar, 16/12)
""", "compte-rendu.md", size="sm", lang="text") + co("key", "« Pourquoi le système l’a-t-il permis ? »", "Pas « qui ? ». Si une personne peut casser la production avec une faute de frappe, c’est le système qu’il faut améliorer."))

S.vote("Que mesurer en premier ?", "Vous avez le temps d’ajouter une seule alerte à la boutique.", ["Processeur au-dessus de 80 %", "Part des paiements qui échouent", "Nombre de visiteurs", "Taille des journaux"], "B", "Elle attrape toutes les causes : base, banque, réseau, code. Les autres n’en voient qu’une.")
S.exercise(1, "Où est passé le temps ?", "<p>p50 = 80 ms, p99 = 6 s. Le processeur est calme. Quelles pistes, avec quel signal ?</p>", corr(["Ouvrir la trace d’une requête lente : c’est le chemin le plus court.", "Chercher ce qu’elles ont en commun : un client avec 10 000 commandes, un pays, un produit ?", "Attente d’une connexion ou d’un verrou en base.", "Un appel externe sans délai maximal.", "Le premier appel après un démarrage."]), 6)
S.exercise(2, "Alléger les journaux", "<p>40 Go par jour, surtout « requête reçue ». Que garder ?</p>", corr(["Une seule ligne par requête, à la fin, avec statut, durée et identifiant.", "Toutes les erreurs ; une partie seulement des succès.", "Le détail (<code>debug</code>) coupé, activable pour un temps.", "Les comptages dans les mesures, pas dans les journaux.", "Une durée de conservation par type, et aucune donnée personnelle inutile."]), 6)
S.exercise(3, "Écrire un guide", "<p>Écrivez le guide lié à l’alerte « paiements en échec », pour quelqu’un réveillé à 3 h qui ne connaît pas ce code.</p>", corr(["Vérifier l’effet : ouvrir le tableau, noter la part d’échecs et le début.", "Regarder la dernière livraison. Moins d’une heure ? Revenir en arrière, commande fournie.", "Regarder la page d’état de la banque. En panne ? Activer le bandeau et le paiement à la livraison.", "Sinon : ouvrir une trace en échec, relever le code d’erreur.", "Après 20 minutes sans résultat : appeler la personne suivante, numéro fourni."]), 8)
S.section("Projet Souqly · étape 7", project("Donnez des yeux à Souqly.", ["Un journal structuré, avec un identifiant par requête.", "Un tableau : trafic, erreurs, durée, saturation, paiements.", "Une trace qui traverse le site, l’API et la base.", "Deux alertes au plus, chacune avec son guide."],
    "un camarade provoque une panne en secret, et vous en trouvez la cause en moins de dix minutes."), tag="Projet")
S.section("L’essentiel", ul(["Mesurer ce que vit le client, avant la machine.", "Les centiles montrent ce que la moyenne cache.", "Une trace dit où est passé le temps.", "Chaque alerte appelle une action, décrite dans un guide."]), tag="Résumé")

QUIZ = [
    ("Que dit un p99 de 2 secondes ?", ["99 requêtes par seconde", "Une requête sur cent dépasse 2 secondes", "99 % des requêtes durent 2 secondes", "Une panne de 2 secondes"], 1, "Les plus lentes, souvent celles des meilleurs clients."),
    ("Quel signal montre où est passé le temps ?", ["Le journal du système", "La trace", "Le nombre de visiteurs", "La sauvegarde"], 1, "Elle découpe la requête en étapes mesurées."),
    ("À quoi sert l’identifiant de requête ?", ["À reconnaître le client", "À réunir toutes les lignes d’une même demande", "À compter les demandes de chaque client", "À chiffrer le journal"], 1, "Même à travers plusieurs services."),
    ("99,9 % sur 30 jours : combien de temps d’échec permis ?", ["4 minutes", "Environ 43 minutes", "7 heures", "Aucun"], 1, "0,1 % de 43 200 minutes."),
    ("Que faire d’une alerte qui ne demande aucune action ?", ["La garder par sécurité", "La supprimer ou la passer en simple information", "Augmenter son niveau pour qu’elle soit enfin remarquée", "L’envoyer à toute l’équipe"], 1, "Le bruit cache les vraies pannes."),
    ("Que cherche un bon compte rendu de panne ?", ["La dernière personne qui a modifié le code", "Ce qui, dans le système, a permis l’erreur", "Un fournisseur à changer", "Une excuse pour les clients"], 1, "On obtient ainsi des faits et des corrections utiles."),
]
