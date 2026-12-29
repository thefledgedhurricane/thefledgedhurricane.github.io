"""Plateformes d’API · 5 : webhooks."""
from pathlib import Path

from sk import *

S = Session("plateformes-api", "c05-webhooks", "Webhooks : être prévenu",
            "Recevoir, vérifier, traiter une seule fois, et envoyer les siens", part="Relier des services")

S.section("« C’est arrivé ? Et maintenant ? »",
    lead("Demander toutes les dix secondes si un colis est livré fait 8 640 questions par jour, pour une réponse utile. Avec un webhook, c’est le transporteur qui appelle Souqly.")
    + boxes([("Transporteur", "événement"), ("POST signé", "vers votre adresse"), ("Vérifier", "signature, date"), ("Enregistrer", "une seule fois"), ("200", "vite", GREEN)], label="Le trajet d’un webhook")
    + goals(["vérifier l’origine d’un message ;", "répondre vite et traiter après ;", "ignorer les doublons et le désordre ;", "envoyer vos propres webhooks."]))

S.chapter("Recevoir", "Une porte ouverte sur Internet")
S.section("Vérifier la signature", js("""
import { createHmac, timingSafeEqual } from "node:crypto";
const SECRET = "whsec_demo", TOLERANCE = 300;                                 // cinq minutes
const signer = (t, brut) => createHmac("sha256", SECRET).update(`${t}.${brut}`).digest("hex");

function verifier(brut, entete, maintenant) {
  const { t, v1 } = Object.fromEntries((entete ?? "").split(",").map((x) => x.split("=")));
  if (!t || !v1) return "refusé : signature absente";
  if (Math.abs(maintenant - Number(t)) > TOLERANCE) return "refusé : trop ancien";
  const attendu = Buffer.from(signer(t, brut)), recu = Buffer.from(v1);
  const bon = attendu.length === recu.length && timingSafeEqual(attendu, recu);  // durée constante
  return bon ? "accepté" : "refusé : signature fausse";
}

const brut = '{"id":"evt_1","type":"colis.livre"}', t = 1_800_000_000;
const entete = `t=${t},v1=${signer(t, brut)}`;
console.log(verifier(brut, entete, t + 2));
console.log(verifier(brut.replace("livre", "perdu"), entete, t + 2));
console.log(verifier(brut, entete, t + 4000));
console.log(verifier(brut, undefined, t));
""", "signature.js", size="xs") + co("warn", "Le texte brut, pas l’objet", "Express transforme le JSON avant votre code. Pour cette route, utilisez <code>express.raw({ type: \"application/json\" })</code>. Un espace de différence suffit à changer la signature."))
S.section("Répondre vite, traiter après", api("""
import express from "express";
import { db } from "./db.js";
export const app = express();

app.post("/webhooks/livraison", express.raw({ type: "application/json" }), async (req, res) => {
  // la signature est vérifiée ici, comme plus haut
  const e = JSON.parse(req.body);
  const { rowCount } = await db.query(
    "INSERT INTO evenements (id, type, contenu) VALUES ($1, $2, $3) ON CONFLICT (id) DO NOTHING",
    [e.id, e.type, e]);
  console.log(rowCount ? `${e.id} rangé, à traiter` : `${e.id} déjà reçu`);
  res.sendStatus(200);                                  // en quelques millisecondes
});
""", "webhooks.js", "[{ m: 'POST', p: '/webhooks/livraison', json: { id: 'evt_1', type: 'colis.livre' } }, { m: 'POST', p: '/webhooks/livraison', json: { id: 'evt_1', type: 'colis.livre' }, note: 'renvoyé' }]", files={"souqly.sql": (Path(__file__).resolve().parent.parent / "souqly.sql").read_text(encoding="utf-8"), "db.js": __import__("wk").DB + "\nawait base.exec('CREATE TABLE evenements (id text PRIMARY KEY, type text NOT NULL, contenu jsonb NOT NULL, traite_le timestamptz)');"}, size="xs") + co("key", "Deux temps", "Ranger l’événement et répondre 200. Un ouvrier le traite ensuite. Si vous répondez trop lentement, l’expéditeur croit à un échec et recommence."))
S.section("Doublons et désordre", js("""
const ORDRE = { "colis.cree": 1, "colis.parti": 2, "colis.livre": 3 };
const colis = { etat: "colis.cree", vus: new Set() };

function traiter({ id, type }) {
  if (colis.vus.has(id)) return `${id} doublon, ignoré`;
  colis.vus.add(id);
  if (ORDRE[type] <= ORDRE[colis.etat]) return `${id} en retard, état gardé : ${colis.etat}`;
  colis.etat = type;
  return `${id} état : ${type}`;
}
for (const e of [{ id: "e3", type: "colis.livre" }, { id: "e2", type: "colis.parti" }, { id: "e3", type: "colis.livre" }]) console.log(traiter(e));
""", "ordre.js", size="sm") + co("tip", "Le message comme une sonnette", "Beaucoup d’équipes ne lisent dans le webhook que l’identifiant, puis demandent l’état exact à l’API. Plus de question d’ordre, et un faux message ne peut rien inventer."))

S.chapter("Développer et exploiter", "En local, puis quand ça casse")
S.section("Recevoir sur votre ordinateur", fichier("""
stripe listen --forward-to localhost:3000/webhooks/stripe     # l'outil de Stripe
cloudflared tunnel --url http://localhost:3000                # une adresse publique temporaire
""", "terminal.sh", size="sm") + tbl(["Panne", "Prévention"], [["votre site est arrêté deux heures", "l’expéditeur réessaie ; vérifiez pendant combien de temps"], ["un événement n’est jamais arrivé", "chaque nuit, comparer vos commandes à la liste de l’API"], ["un bug a mal traité cent événements", "ils sont rangés dans une table : corriger, puis rejouer"], ["une adresse oubliée reçoit encore", "désactiver ce qui ne sert plus"]]))

S.chapter("Envoyer les vôtres", "À vos partenaires")
S.section("Un bon expéditeur", js("""
const ATTENTES = [0, 60, 300, 1800, 7200, 28800, 86400];                  // secondes

function plan(succesAuEssai) {
  let total = 0;
  for (const [i, a] of ATTENTES.entries()) {
    total += a;
    if (i + 1 === succesAuEssai) return `livré à l'essai ${i + 1}, après ${total / 60} min`;
  }
  return `abandonné après ${(total / 3600).toFixed(1)} h : on prévient le partenaire`;
}
console.log(plan(1)); console.log(plan(3)); console.log(plan(99));
""", "reprises.js", size="sm") + corr(["Un identifiant unique et une date dans chaque message.", "Une signature, avec un secret différent par partenaire.", "Des reprises espacées, puis un arrêt annoncé.", "Une page où le partenaire voit ses envois et peut en rejouer un."]) + co("warn", "L’adresse fournie par un partenaire", "Elle peut viser votre réseau interne, comme <code>http://169.254.169.254</code>. C’est une attaque SSRF. On refuse les adresses privées, après résolution du nom, et on n’accepte que HTTPS.") + co("info", "Standard Webhooks", "Cette spécification commune fixe les en-têtes et la signature. Svix et Hookdeck proposent l’envoi et le suivi en service."))

S.vote("Quelle réponse ?", "Un webhook valide arrive, mais votre traitement prendra 40 secondes. Que faire ?", ["Répondre après le traitement", "Ranger l’événement, répondre 200, puis traiter", "Répondre 500 pour qu’il revienne", "Fermer la connexion"], "B", "L’expéditeur attend quelques secondes au plus. Le travail long se fait à part.")
S.exercise(1, "Trois attaques", "<p>Pour chacune, quelle protection ? (a) un inconnu envoie « paiement reçu », (b) un attaquant renvoie un ancien message valide, (c) il mesure le temps de réponse pour deviner la signature.</p>", corr(["(a) signature HMAC avec un secret partagé", "(b) date signée avec le message, et identifiant déjà vu", "(c) comparaison à durée constante, <code>timingSafeEqual</code>"]), 5)
S.exercise(2, "Le webhook avant la réponse", "<p>Souqly crée un paiement. Le webhook « payé » arrive <b>avant</b> que la réponse de création soit enregistrée. Votre code ne trouve pas la commande. Que faire ?</p>", corr(["C’est normal : ce sont deux chemins indépendants.", "Créer la commande en base avant d’appeler la banque.", "Joindre votre numéro de commande au paiement, dans ses métadonnées.", "Si la commande reste introuvable, garder l’événement et réessayer, au lieu de le jeter."]), 8)
S.exercise(3, "Réconcilier", "<p>Écrivez l’idée d’une tâche de nuit qui trouve les paiements manqués.</p>", js("""
const chezNous = new Map([["c1", "payée"], ["c2", "en attente"], ["c3", "en attente"]]);
const banque = [{ commande: "c1", etat: "payé" }, { commande: "c2", etat: "payé" }, { commande: "c9", etat: "payé" }];

for (const p of banque) {
  const etat = chezNous.get(p.commande);
  if (!etat) console.log(p.commande, "inconnue chez nous : à examiner");
  else if (p.etat === "payé" && etat !== "payée") console.log(p.commande, "payée, webhook manqué : on corrige");
}
""", "reconcilier.js", size="sm"), 8)
S.section("Projet Souqly · étape 5", project("Recevez les nouvelles du transporteur.", ["Écrivez la route : signature, date, enregistrement, 200.", "Traitez les événements dans un travail séparé.", "Envoyez les événements deux fois et dans le désordre.", "Écrivez la vérification de nuit."],
    "un message rejoué, modifié ou en retard ne change jamais un état à tort."), tag="Projet")
S.section("L’essentiel", ul(["Un webhook se vérifie sur le texte brut, avec une date.", "On range, on répond, on traite ensuite.", "Doublons et désordre sont normaux.", "Une vérification régulière rattrape ce qui s’est perdu."]), tag="Résumé")

QUIZ = [
    ("Que prouve une signature HMAC valide ?", ["Que le message est récent", "Que l’expéditeur connaît le secret et que le texte est intact", "Que le message est chiffré", "Que l’expéditeur est connecté et que le message arrive en premier"], 1, "La fraîcheur se vérifie à part, avec la date."),
    ("Pourquoi répondre 200 avant le traitement ?", ["Pour que l’expéditeur envoie plus vite le suivant", "Pour éviter que l’expéditeur croie à un échec", "Pour cacher les erreurs", "Parce que HTTP l’impose"], 1, "L’événement est déjà rangé ; il ne peut plus se perdre."),
    ("Comment ignorer un doublon ?", ["Avec une mémoire des messages reçus dans la dernière minute", "Avec une clé unique sur l’identifiant de l’événement", "En refusant les adresses IP connues", "En attendant une heure"], 1, "La base refuse la seconde insertion."),
    ("« parti » arrive après « livré ». Que faire ?", ["Revenir à l’état parti", "Garder livré", "Effacer le colis", "Renvoyer une erreur 500"], 1, "On ne recule pas dans l’ordre des états."),
    ("À quoi sert timingSafeEqual ?", ["À mesurer la durée d’une requête", "À ne pas révéler la signature par le temps de réponse", "À refuser une signature envoyée après un temps trop long", "À accélérer le calcul"], 1, "Une comparaison ordinaire s’arrête à la première différence."),
    ("Quel danger présente une adresse de webhook donnée par un client ?", ["Elle peut être trop longue", "Elle peut viser votre réseau interne", "Elle peut être en français", "Elle peut changer de couleur"], 1, "C’est une attaque SSRF."),
]
