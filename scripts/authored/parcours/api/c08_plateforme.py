"""Plateformes d’API · 8 : publier une API comme un produit."""
from sk import *

S = Session("plateformes-api", "c08-publier-une-plateforme", "Publier une API comme un produit",
            "Clés, quotas, passerelle, versions, portail et mesures", part="Aller plus loin")

S.section("Des inconnus vont utiliser votre API",
    lead("Tant que vous êtes le seul client, un message suffit pour changer une route. Avec cinquante partenaires, il faut des clés, des limites, des versions et une documentation que l’on comprend seul.")
    + boxes([("Partenaire", "sa clé"), ("Passerelle", "clé, quota, journal"), ("Services", "votre métier"), ("Mesures", "qui fait quoi", GREEN)], label="La passerelle devant les services")
    + goals(["émettre et ranger une clé d’API ;", "limiter les appels ;", "choisir une passerelle ;", "faire vivre des versions."]))

S.chapter("Contrôler l’accès", "Clés et quotas")
S.section("Une clé bien faite", js("""
import { createHash, randomBytes } from "node:crypto";
const empreinte = (c) => createHash("sha256").update(c).digest("hex");
const cles = new Map();                                      // en vrai : une table

function creer(partenaire, droits) {
  const cle = "sq_live_" + randomBytes(24).toString("base64url");
  cles.set(empreinte(cle), { partenaire, droits, debut: cle.slice(0, 12) });
  return cle;                                                // montrée une seule fois
}
function lire(cle, droit) {
  const c = cles.get(empreinte(cle));
  if (!c) return "401 clé inconnue";
  return c.droits.includes(droit) ? `200 ${c.partenaire}` : `403 il manque ${droit}`;
}
const k = creer("Riad Atlas", ["produits:lire"]);
console.log(lire(k, "produits:lire")); console.log(lire(k, "commandes:creer")); console.log(lire("sq_live_devinee", "produits:lire"));
console.log("en base :", [...cles.keys()][0].length, "caractères d'empreinte, jamais la clé");
""", "cles.js", size="xs") + tbl(["Choix", "Raison"], [["préfixe <code>sq_live_</code>", "reconnaissable par les outils qui cherchent les secrets publiés"], ["empreinte SHA-256 en base", "une fuite de la base ne donne pas les clés ; la clé est trop longue pour être devinée, inutile d’utiliser bcrypt"], ["deux clés actives à la fois", "changer de clé sans coupure"]]))
S.section("Un seau de jetons", js("""
function seau({ capacite, parSeconde }) {
  const s = new Map();
  return (cle, t) => {                                               // t : l'heure, en secondes
    const e = s.get(cle) ?? { jetons: capacite, t };
    e.jetons = Math.min(capacite, e.jetons + (t - e.t) * parSeconde); e.t = t;
    const ok = e.jetons >= 1; if (ok) e.jetons--;
    s.set(cle, e);
    return ok ? `200 reste ${Math.floor(e.jetons)}` : `429 revenir dans ${Math.ceil((1 - e.jetons) / parSeconde)} s`;
  };
}
const appel = seau({ capacite: 3, parSeconde: 0.5 });
for (const t of [0, 0, 0, 0, 2, 2]) console.log(`t=${t}`, appel("riad", t));
""", "seau.js", size="sm") + co("key", "Une petite rafale est permise", "Le seau se vide vite et se remplit lentement. On répond 429 avec <code>Retry-After</code> et le nombre d’appels restants.") + co("info", "Plusieurs serveurs", "Le compteur doit être partagé, dans Redis par exemple. Sinon, trois serveurs donnent trois fois la limite."))

S.chapter("La passerelle", "Une porte pour plusieurs services")
S.section("Ce qu’elle fait, ce qu’elle ne fait pas", tbl(["À la passerelle", "Dans vos services"], [["TLS, clés, quotas", "droits fins : « cette commande est-elle à lui ? »"], ["choix du service selon l’adresse", "règles du métier"], ["journaux et mesures communs", "validation du contenu"], ["cache des réponses publiques", "transactions"]]) + tbl(["Outil", "Type"], [["Kong, Apache APISIX, Tyk", "libres, à héberger"], ["AWS API Gateway, Azure API Management, Apigee", "gérés par un cloud"], ["Cloudflare, Zuplo, Unkey", "en périphérie, vite installés"], ["Spring Cloud Gateway", "écrit en Java, proche de vos services"], ["Nginx, Traefik, Caddy", "simples, suffisants pour commencer"]]) + co("warn", "Une porte peut se contourner", "Si les services répondent aussi en direct, la passerelle ne protège rien. Fermez leur accès public."))
S.section("Une règle, en exemple", fichier("""
_format_version: "3.0"
services:
  - name: catalogue
    url: http://catalogue:8080
    routes:
      - { name: produits-v1, paths: [/v1/produits], strip_path: false }
    plugins:
      - { name: key-auth, config: { key_names: [x-api-key] } }
      - { name: rate-limiting, config: { minute: 60, policy: redis, redis: { host: redis } } }
      - { name: prometheus }
""", "kong.yml", size="sm") + caption("Configuration donnée en exemple, non exécutée pour ce cours."))

S.chapter("Faire vivre l’API", "Versions, portail, mesures")
S.section("Versionner", tbl(["Où", "Exemple", "Remarque"], [["dans l’adresse", "<code>/v1/produits</code>", "le plus clair, le plus répandu"], ["dans un en-tête", "<code>Souqly-Version: 2026-01-15</code>", "par date, comme Stripe ; chaque client garde la sienne"], ["dans le format", "<code>Accept: application/vnd.souqly.v2+json</code>", "élégant, peu pratique à essayer"]]) + api("""
import express from "express";
export const app = express();

const FIN = new Date("2027-06-30T00:00:00Z");
app.use("/v1", (req, res, next) => {
  res.set("Deprecation", `@${Date.UTC(2026, 11, 1) / 1000}`);          // RFC 9745 : dépréciée depuis…
  res.set("Sunset", FIN.toUTCString());                                // RFC 8594 : arrêt prévu
  res.set("Link", '<https://api.souqly.example/docs/v2>; rel="successor-version"');
  next();
});
app.get("/v1/produits/:id", (req, res) => res.json({ id: 4, nom: "Vase bleu" }));
app.get("/v2/produits/:id", (req, res) => res.json({ id: 4, titre: "Vase bleu" }));
""", "versions.js", "['/v1/produits/4', '/v2/produits/4']", entetes=("Deprecation", "Sunset"), size="sm"))
S.section("Un portail que l’on aime", corr(["Un premier appel réussi en moins de cinq minutes, à copier.", "Une clé d’essai et des données d’essai, sans parler à personne.", "Une page par tâche (« suivre un colis »), pas seulement la liste des routes.", "Chaque erreur expliquée, avec sa solution.", "Un journal des changements, avec des dates.", "Une page d’état : l’API marche-t-elle en ce moment ?"]) + co("tip", "Regardez quelqu’un essayer", "Dix minutes à observer un développeur qui découvre votre documentation valent dix pages de plus."))
S.section("Mesurer un produit", js("""
const appels = [["riad", 200, 40], ["riad", 200, 55], ["riad", 429, 2], ["hotel", 200, 60], ["hotel", 500, 900], ["hotel", 200, 70], ["riad", 200, 45]];
const par = Object.groupBy(appels, ([p]) => p);
for (const [p, l] of Object.entries(par)) {
  const d = l.map((x) => x[2]).sort((a, b) => a - b);
  console.log(p.padEnd(6), "appels", l.length, "| erreurs 5xx", l.filter((x) => x[1] >= 500).length, "| refus 429", l.filter((x) => x[1] === 429).length, "| médiane", d[Math.floor(d.length / 2)], "ms");
}
""", "mesures.js", size="sm") + tbl(["Mesure", "Ce qu’elle dit"], [["temps jusqu’au premier appel réussi", "la qualité de la documentation"], ["partenaires actifs chaque semaine", "l’utilité"], ["part des appels sur la v1", "peut-on l’arrêter ?"], ["erreurs 4xx par partenaire", "qui a besoin d’aide"]]))

S.vote("Arrêter la v1", "Deux partenaires sur cinquante utilisent encore la v1, la veille de l’arrêt annoncé. Que faire ?", ["Couper, c’était annoncé", "Les appeler, et décider d’un court délai", "Garder la v1 pour toujours", "Renvoyer la v2 à la place de la v1"], "B", "Vos mesures vous disent qui appeler. Une courte coupure d’essai, prévenue, réveille aussi les retardataires.")
S.exercise(1, "Limiter juste", "<p>Une école lance 300 requêtes en une minute le lundi à 9 h, puis presque rien. Un robot fait 60 requêtes par minute, toute la semaine. Que donne une limite de 100 par minute ? Que proposer ?</p>", corr(["L’école est bloquée, le robot passe : l’inverse du but.", "Un seau avec une grande réserve (300) et un remplissage lent (30 par minute).", "Ajouter un quota par jour ou par mois.", "Limiter par clé, pas par adresse IP : une école partage une seule adresse."]), 8)
S.exercise(2, "La clé sur GitHub", "<p>Un partenaire a publié sa clé. Que doit permettre votre plateforme ?</p>", corr(["Repérer la clé, grâce à son préfixe, et prévenir.", "Créer une seconde clé, puis désactiver la première, sans vous écrire.", "Voir les appels faits avec cette clé.", "Limiter les dégâts : droits étroits et quota."]), 6)
S.exercise(3, "Passerelle ou pas ?", "<p>Une seule API Spring Boot, quatre partenaires, une équipe de deux. Faut-il Kong ?</p>", corr(["Probablement pas : un service de plus à mettre à jour et à surveiller.", "Un filtre dans l’application gère clés et quotas.", "Un Caddy ou un Nginx devant s’occupe de TLS.", "On y reviendra avec plusieurs services, ou des dizaines de partenaires."]), 6)
S.section("Projet Souqly · étape 8", project("Ouvrez Souqly à des partenaires.", ["Créez des clés avec droits, gardées sous forme d’empreinte.", "Ajoutez un seau de jetons et la réponse 429.", "Publiez une documentation avec un exemple par tâche.", "Préparez une v2 et les en-têtes d’arrêt de la v1."],
    "un camarade réussit son premier appel en cinq minutes, avec votre page pour seule aide."), tag="Projet")
S.section("L’essentiel", ul(["Une clé a un préfixe, des droits, et n’est gardée qu’en empreinte.", "Un seau de jetons accepte la rafale, pas l’abus.", "La passerelle contrôle l’entrée ; le métier reste dans les services.", "Une version s’arrête avec une date, des mesures et des appels."]), tag="Résumé")

QUIZ = [
    ("Que garder en base pour une clé d’API ?", ["La clé complète, en clair", "Son empreinte et ses droits", "La clé chiffrée en base64", "Seulement le nom du partenaire"], 1, "Une fuite de la base ne donne alors aucune clé."),
    ("À quoi sert un préfixe comme sq_live_ ?", ["À rendre la clé plus solide", "À la reconnaître si elle est publiée", "À choisir le serveur", "À la raccourcir"], 1, "Des outils automatiques surveillent ces motifs."),
    ("Que permet un seau de jetons ?", ["Une rafale limitée, puis un rythme régulier", "Un nombre d’appels illimité", "Un chiffrement des requêtes", "Un rythme fixe, sans aucune rafale possible"], 0, "La réserve absorbe un pic, le remplissage fixe le rythme."),
    ("Quel contrôle doit rester dans le service ?", ["« Ce partenaire a-t-il dépassé son nombre d’appels ? »", "« Cette commande appartient-elle à ce partenaire ? »", "Le nombre d’appels par minute", "La présence d’une clé"], 1, "La passerelle ne connaît pas vos données."),
    ("Que dit l’en-tête Sunset ?", ["L’heure du serveur", "La date d’arrêt prévue", "La durée du cache", "La version du navigateur"], 1, "Les outils du client peuvent l’afficher à l’avance."),
    ("Pourquoi partager le compteur dans Redis ?", ["Redis refuse lui-même les appels en trop", "Plusieurs serveurs doivent compter ensemble", "Pour garder les clés en clair", "Pour éviter les erreurs 500"], 1, "Sinon, chaque serveur applique sa propre limite."),
]
