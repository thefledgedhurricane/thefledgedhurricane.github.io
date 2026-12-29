"""Plateformes d’API · 6 : paiement et messages."""
from sk import *

S = Session("plateformes-api", "c06-paiement-et-messages", "Paiement, emails et SMS",
            "Encaisser avec Stripe ou une passerelle marocaine, et envoyer des messages qui arrivent", part="Relier des services")

S.section("L’argent ne pardonne pas l’à-peu-près",
    lead("Un bouton en double, une page fermée trop tôt, un prix calculé dans le navigateur : en paiement, chaque petit défaut coûte de l’argent ou de la confiance.")
    + co("warn", "Ne touchez jamais un numéro de carte", "Le client le saisit sur la page ou dans le cadre du prestataire. Vous échappez ainsi à la plus grande partie des obligations de la norme PCI DSS.")
    + goals(["suivre un paiement du clic à la livraison ;", "choisir un prestataire au Maroc ;", "traiter remboursements et litiges ;", "envoyer des emails qui arrivent."]))

S.chapter("Encaisser", "Le parcours complet")
S.section("Le parcours", boxes([("Commande", "créée, en attente"), ("Session", "montant côté serveur"), ("Page du prestataire", "carte, 3-D Secure"), ("Webhook", "payé"), ("Commande", "payée", GREEN)], label="Du panier à la commande payée") + co("key", "La page de retour ne prouve rien", "« Merci pour votre achat » s’affiche dans le navigateur : on peut l’ouvrir sans payer, ou fermer l’onglet avant. Seul le webhook, ou une question à l’API, confirme.")
    + tbl(["Règle", "Pourquoi"], [["le montant est recalculé sur le serveur", "celui du navigateur est modifiable"], ["en centimes entiers", "pas d’arrondi surprise"], ["une clé d’idempotence", "un double clic ne paie qu’une fois"], ["le numéro de commande dans les métadonnées", "relier le paiement à la commande"]]))
S.section("Avec Stripe", fichier("""
import Stripe from "stripe";
const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!);

export async function creerSession(commande: Commande) {
  const session = await stripe.checkout.sessions.create({
    mode: "payment",
    line_items: commande.lignes.map((l) => ({
      quantity: l.quantite,
      price_data: { currency: "eur", unit_amount: l.prixCentimes, product_data: { name: l.nom } },   // prix lu en base
    })),
    metadata: { commande: String(commande.id) },
    success_url: `${SITE}/commandes/${commande.id}?retour=1`,
    cancel_url: `${SITE}/panier`,
  }, { idempotencyKey: `commande-${commande.id}` });
  return session.url!;                                      // on y envoie le client
}
""", "paiement.ts", size="xs") + caption("Modèle non exécuté : il demande un compte Stripe et une connexion à leurs serveurs. Le mode test fournit la carte <code>4242 4242 4242 4242</code>."))
S.section("Vérifier l’événement", js("""
import Stripe from "stripe";
const stripe = new Stripe("sk_test_demo");                                   // aucune connexion n'est faite ici
const SECRET = "whsec_demo";

const brut = JSON.stringify({ id: "evt_1", object: "event", type: "checkout.session.completed",
  data: { object: { payment_status: "paid", amount_total: 9000, metadata: { commande: "12" } } } });
const signature = stripe.webhooks.generateTestHeaderString({ payload: brut, secret: SECRET });

function recevoir(texte, entete) {
  let e;
  try { e = stripe.webhooks.constructEvent(texte, entete, SECRET); }
  catch { return "400 signature refusée"; }
  const s = e.data.object;
  if (e.type === "checkout.session.completed" && s.payment_status === "paid")
    return `200 commande ${s.metadata.commande} payée : ${s.amount_total / 100}`;
  return "200 ignoré";
}
console.log(recevoir(brut, signature));
console.log(recevoir(brut.replace("9000", "1"), signature));
""", "stripe-webhook.js", size="xs") + co("info", "La bibliothèque fait le calcul du chapitre précédent", "Vérification de la signature et de la date en un appel. À vous d’ajouter la protection contre les doublons."))
S.section("Et au Maroc ?", tbl(["Solution", "À savoir"], [["paiement à la livraison", "encore très courant ; prévoir les refus et le retour de l’argent par le transporteur"], ["passerelle locale (CMI, Payzone, YouCan Pay…)", "contrat avec une banque ou un prestataire local ; cartes marocaines et dirhams"], ["Stripe, PayPal", "ouverture de compte selon le pays de l’entreprise : vérifiez la liste officielle"], ["virement, portefeuille mobile", "confirmation parfois manuelle"]]) + co("key", "Une interface à vous", "Écrivez <code>creerPaiement</code>, <code>lireEtat</code>, <code>rembourser</code>, puis une version par prestataire. Certaines passerelles fonctionnent par formulaire signé et appel de retour : la logique reste celle de ce chapitre. Vérifiez conditions et tarifs avant de vous engager."))

S.chapter("Après le paiement", "Les cas dont personne ne parle")
S.section("La vie d’une commande", js("""
const PASSAGES = {
  "en attente": ["payée", "expirée"],
  "payée": ["expédiée", "remboursée"],
  "expédiée": ["livrée", "remboursée"],
  "livrée": ["remboursée"],
  "expirée": [], "remboursée": [],
};
function passer(commande, vers) {
  if (!PASSAGES[commande.etat].includes(vers)) return `interdit : ${commande.etat} → ${vers}`;
  commande.etat = vers;
  return `ok : ${vers}`;
}
const c = { etat: "en attente" };
for (const e of ["expédiée", "payée", "payée", "expédiée", "livrée"]) console.log(passer(c, e));
""", "etats.js", size="sm") + tbl(["Cas", "Réponse"], [["paiement reçu après l’expiration du panier", "rembourser, ou honorer si le stock le permet"], ["remboursement partiel", "garder chaque mouvement dans une table, pas un seul total"], ["contestation de la carte", "réunir preuve de livraison et échanges, dans le délai imposé"], ["montant reçu différent", "ne pas livrer, alerter une personne"]]))

S.chapter("Écrire aux clients", "Email, SMS, WhatsApp")
S.section("Envoyer un email", fichier("""
import { Resend } from "resend";
const resend = new Resend(process.env.RESEND_API_KEY);

const { error } = await resend.emails.send({
  from: "Souqly <commandes@souqly.example>",
  to: client.email,
  subject: `Commande ${commande.id} confirmée`,
  react: <CommandeConfirmee commande={commande} />,        // un composant React Email
  text: texteSimple(commande),                             // toujours une version texte
}, { idempotencyKey: `confirmation-${commande.id}` });
""", "email.tsx", size="sm") + tbl(["Réglage DNS", "Dit"], [["SPF", "quels serveurs ont le droit d’envoyer pour votre domaine"], ["DKIM", "le message est signé par votre domaine"], ["DMARC", "que faire d’un message qui échoue, et où envoyer un rapport"]]) + co("warn", "Sans ces trois lignes", "Vos confirmations finissent dans les indésirables. Séparez aussi les emails de commande et la publicité, sur deux sous-domaines."))
S.section("Choisir le canal", tbl(["Canal", "Pour", "Attention"], [["email", "confirmation, facture", "gratuit ou presque ; lu plus tard"], ["SMS", "code, colis arrivé", "payant à l’unité, 160 caractères"], ["WhatsApp", "suivi, questions", "modèles validés, accord du client"], ["notification", "application installée", "vite coupée si on en abuse"]]) + js("""
// caractères de base du SMS ; un seul autre caractère fait passer le message en Unicode
const GSM = /^[\\x20-\\x7e\\n£¥èéùìòÇØøÅåÆæßÉÄÖÑÜäöñüà§¿¡€]*$/;
const parts = (t) => { const [un, plus] = GSM.test(t) ? [160, 153] : [70, 67]; return t.length <= un ? 1 : Math.ceil(t.length / plus); };
console.log(parts("Votre colis est arrivé. Code de retrait : 4821. Souqly, 12 rue des Potiers, Fès. Ouvert de 9 h a 19 h."));
console.log(parts("Votre colis est prêt. Code de retrait : 4821. Souqly, 12 rue des Potiers, Fès. Ouvert de 9 h a 19 h."));
""", "sms.js", size="sm") + co("info", "Un « ê » double le prix", "L’alphabet de base du SMS contient é, è et à, mais ni ê, ni ç minuscule, ni l’arabe. Le message passe alors à 70 caractères par partie."))

S.vote("Quand livrer ?", "Quel signal permet de préparer le colis ?", ["Le client voit la page de remerciement", "Le webhook signé dit « payé », pour le bon montant", "Le bouton « Payer » a été cliqué", "Un email du client"], "B", "C’est le seul signal qui vient du prestataire et que le client ne peut pas fabriquer.")
S.exercise(1, "Le prix modifié", "<p>Le navigateur envoie <code>{ produit: 1, prix: 1 }</code> pour un tapis à 1 200 MAD. Que doit faire le serveur ?</p>", corr(["Ignorer complètement <code>prix</code> : le schéma ne l’accepte même pas.", "Lire le prix en base et recalculer le total, livraison et réduction comprises.", "Garder ce prix dans la ligne de commande : il ne changera plus.", "Au webhook, comparer le montant payé au montant attendu."]), 5)
S.exercise(2, "Paiement à la livraison", "<p>12 % des colis sont refusés à la porte. Que proposez-vous, dans le code et hors du code ?</p>", corr(["Confirmer la commande par SMS ou WhatsApp avant l’envoi.", "Limiter ce mode : montant maximal, une commande en cours par client.", "Suivre le taux de refus par ville et par produit.", "Proposer un avantage au paiement par carte.", "Remettre le stock à la réception du retour, pas au refus."]), 8)
S.exercise(3, "Mille emails", "<p>Une panne a bloqué 1 000 confirmations. Au redémarrage, comment les envoyer sans doublon et sans être bloqué ?</p>", corr(["Une table des messages à envoyer, avec un état par message.", "Une clé d’idempotence par message : <code>confirmation-12</code>.", "Un rythme limité, selon le quota du fournisseur.", "Vérifier l’utilité : une confirmation d’il y a trois jours doit peut-être être réécrite.", "Arrêt automatique si le taux d’échec monte."]), 8)
S.section("Projet Souqly · étape 6", project("Encaissez et confirmez.", ["Écrivez l’interface <code>Paiement</code> et une version en mode test.", "Confirmez la commande par webhook, jamais par la page de retour.", "Écrivez la table des états et refusez les passages interdits.", "Envoyez l’email de confirmation depuis votre domaine."],
    "fermer l’onglet juste après le paiement n’empêche pas la commande d’être confirmée."), tag="Projet")
S.section("L’essentiel", ul(["Le serveur calcule le montant, le prestataire voit la carte.", "Le webhook confirme, la page de retour informe.", "Une commande suit des états autorisés, rien d’autre.", "SPF, DKIM et DMARC font arriver les emails."]), tag="Résumé")

QUIZ = [
    ("Où calculer le total à payer ?", ["Dans le navigateur, pour aller vite", "Sur le serveur, à partir de la base", "Dans l’email de confirmation", "Dans l’adresse de retour"], 1, "Tout ce qui vient du navigateur est modifiable."),
    ("Que prouve la page « Merci » ?", ["Que le paiement est encaissé", "Rien de sûr", "Que le colis est parti", "Que la carte est valide"], 1, "On peut l’ouvrir sans payer."),
    ("Pourquoi compter en centimes entiers ?", ["Les prestataires n’aiment pas les virgules", "Pour éviter les erreurs d’arrondi", "Pour cacher les prix", "Pour convertir en euros"], 1, "0,1 + 0,2 ne fait pas exactement 0,3 en virgule flottante."),
    ("Qui doit voir le numéro de carte ?", ["Votre serveur, chiffré", "Le prestataire de paiement seulement", "Votre base, pour la prochaine fois", "L’équipe de support"], 1, "Vous ne gardez qu’une référence."),
    ("Que fait DKIM ?", ["Il chiffre le contenu de l’email", "Il signe l’email au nom de votre domaine", "Il traduit l’email", "Il compte les ouvertures"], 1, "Le destinataire vérifie la signature avec votre DNS."),
    ("Un SMS de 100 caractères contient un « ê ». Combien de parties ?", ["Une", "Deux", "Trois", "Aucune, il est refusé"], 1, "En Unicode, une partie contient 70 caractères au plus, 67 quand il y en a plusieurs."),
]
