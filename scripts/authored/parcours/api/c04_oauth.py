"""Plateformes d’API · 4 : OAuth 2.1 et OpenID Connect."""
from sk import *

S = Session("plateformes-api", "c04-oauth-et-openid-connect", "OAuth et OpenID Connect",
            "« Se connecter avec Google », PKCE, jetons, permissions et comptes de service", part="Relier des services")

S.section("Ne donnez jamais votre mot de passe à un autre site",
    lead("Une application veut lire votre agenda. Il y a quinze ans, elle demandait votre mot de passe. Avec OAuth, elle reçoit un jeton limité, que vous pouvez reprendre.")
    + tbl(["Rôle", "Dans notre exemple"], [["la personne", "Sara"], ["le client", "Souqly, qui demande un accès"], ["le serveur d’autorisation", "Google, qui vérifie Sara"], ["le serveur de ressources", "l’API de l’agenda"]])
    + cols(co("def", "OAuth 2", "Donne un <b>accès</b> : « Souqly peut lire cet agenda »."), co("def", "OpenID Connect", "Ajoute l’<b>identité</b> : « cette personne est Sara, compte 1042 »."))
    + goals(["suivre l’échange étape par étape ;", "comprendre <code>state</code> et PKCE ;", "vérifier un jeton d’identité ;", "choisir le bon mode."]))

S.chapter("L’échange", "Code, puis jeton")
S.section("Les étapes", corr(["Sara clique « Continuer avec Google ». Souqly prépare un secret aléatoire.", "Le navigateur part chez Google, avec l’empreinte de ce secret.", "Sara se connecte <b>chez Google</b> et accepte les permissions demandées.", "Google la renvoie vers Souqly avec un <b>code</b> à usage unique.", "Le serveur de Souqly échange le code et le secret contre des jetons.", "Souqly vérifie le jeton d’identité et ouvre sa propre session."]) + co("key", "Pourquoi un code ?", "L’adresse de retour passe par le navigateur, l’historique, parfois un journal. Un code volé ne sert à rien sans le secret resté chez Souqly."))
S.section("Préparer la demande : PKCE", js("""
import { createHash, randomBytes } from "node:crypto";
const aleatoire = () => randomBytes(32).toString("base64url");

const verifier = aleatoire();                                               // gardé dans la session
const challenge = createHash("sha256").update(verifier).digest("base64url"); // envoyé à Google
const state = aleatoire(), nonce = aleatoire();

const url = new URL("https://accounts.google.com/o/oauth2/v2/auth");
url.search = new URLSearchParams({
  client_id: "souqly.apps.example", redirect_uri: "https://souqly.example/auth/retour",
  response_type: "code", scope: "openid email profile",
  state, nonce, code_challenge: challenge, code_challenge_method: "S256",
}).toString();

console.log([...url.searchParams.keys()].join(", "));
console.log(verifier.length, challenge.length, challenge !== verifier);
""", "depart.js", size="sm") + tbl(["Valeur", "Protège contre"], [["<code>state</code>", "un retour que Sara n’a pas demandé (CSRF)"], ["PKCE (<code>code_verifier</code>)", "un code volé en route"], ["<code>nonce</code>", "un vieux jeton d’identité rejoué"]]))
S.section("Au retour", js("""
import { createHash } from "node:crypto";
// un faux serveur d'autorisation, pour voir les contrôles
const codes = new Map();
const google = {
  autoriser: (challenge) => { const c = "code-" + codes.size; codes.set(c, challenge); return c; },
  echanger(code, verifier) {
    const attendu = codes.get(code); codes.delete(code);                       // usage unique
    if (!attendu) return "refusé : code inconnu ou déjà utilisé";
    return createHash("sha256").update(verifier).digest("base64url") === attendu ? "jetons" : "refusé : mauvais secret";
  },
};
const secret = "le-secret-de-la-session-de-sara";
const defi = createHash("sha256").update(secret).digest("base64url");

const a = google.autoriser(defi);
console.log("voleur :", google.echanger(a, "au-hasard"));
const b = google.autoriser(defi);
console.log("Souqly :", google.echanger(b, secret));
console.log("rejoué :", google.echanger(b, secret));

const retour = (recu, attendu) => recu && recu === attendu ? "on continue" : "on arrête : state inconnu";
console.log(retour("abc", "abc"), "|", retour("xyz", "abc"));
""", "retour.js", size="sm"))

S.chapter("Les jetons", "Trois jetons, trois usages")
S.section("Vérifier l’identité", js("""
import { SignJWT, jwtVerify, generateKeyPair } from "jose";
const { privateKey, publicKey } = await generateKeyPair("RS256");           // chez Google : la clé privée
const jeton = (aud, nonce, exp = "5m") => new SignJWT({ email: "sara@example.com", email_verified: true, nonce })
  .setProtectedHeader({ alg: "RS256" }).setIssuer("https://accounts.google.com").setAudience(aud)
  .setSubject("1042").setIssuedAt().setExpirationTime(exp).sign(privateKey);

async function identite(jeton, nonceAttendu) {                              // chez Souqly : la clé publique
  const { payload } = await jwtVerify(jeton, publicKey, {
    issuer: "https://accounts.google.com", audience: "souqly.apps.example", algorithms: ["RS256"],
  });
  if (payload.nonce !== nonceAttendu) throw new Error("nonce inattendu");
  return { compte: `google:${payload.sub}`, email: payload.email };
}
const essai = (j) => identite(j, "n1").then(console.log, (e) => console.log("refusé :", e.message));

await essai(await jeton("souqly.apps.example", "n1"));
await essai(await jeton("autre-site.example", "n1"));
await essai(await jeton("souqly.apps.example", "n0"));
""", "identite.js", size="xs") + tbl(["Jeton", "Pour qui", "Contient"], [["d’identité (ID token)", "votre application", "qui est la personne"], ["d’accès", "l’API appelée", "ce qui est permis"], ["de renouvellement", "le serveur d’autorisation", "rien de lisible ; à protéger comme un mot de passe"]]) + co("warn", "Le compte, c’est sub, pas l’email", "Une adresse peut changer de propriétaire. On enregistre <code>sub</code>, et on ne relie deux comptes par email que si <code>email_verified</code> est vrai."))
S.section("Demander peu", tbl(["Permission", "Réaction de la personne"], [["<code>openid email profile</code>", "normal pour se connecter"], ["lire les contacts", "pourquoi une boutique ?"], ["envoyer des emails en mon nom", "beaucoup refusent, à raison"]]) + co("tip", "Au bon moment", "On demande l’accès à l’agenda le jour où la personne clique « Ajouter à mon agenda », pas à l’inscription."))

S.chapter("Choisir", "Bibliothèque, fournisseur, mode")
S.section("Quel mode pour quel besoin ?", tbl(["Situation", "Mode"], [["une personne, sur un site ou une application mobile", "code d’autorisation avec PKCE"], ["un service qui parle à un autre service", "<i>client credentials</i> : pas de personne"], ["une télévision, une borne", "code affiché, à saisir au téléphone (<i>device flow</i>)"], ["mot de passe envoyé à l’application, mode implicite", "abandonnés : OAuth 2.1 les retire"]]))
S.section("Ne pas l’écrire soi-même", tbl(["Outil", "Type"], [["Supabase Auth, Clerk, Auth0", "service géré, prêt en une heure"], ["Keycloak", "à héberger ; courant dans les entreprises et administrations"], ["Better Auth, Auth.js", "bibliothèques pour Next.js et Node.js"], ["Spring Security", "<code>oauth2Login()</code> et serveur de ressources"]]) + co("key", "Pourquoi ce chapitre alors ?", "Pour configurer sans deviner, lire une erreur <code>redirect_uri_mismatch</code>, et reconnaître un montage dangereux."))

S.vote("Que stocker ?", "Sara se connecte avec Google. Quelle valeur identifie son compte dans votre table ?", ["Son email", "Son nom", "La valeur sub, avec le nom du fournisseur", "Le jeton d’accès"], "C", "<code>sub</code> est stable et unique chez ce fournisseur. L’email et le nom peuvent changer.")
S.exercise(1, "Lire une erreur", "<p>Google affiche « redirect_uri_mismatch ». Que vérifier ?</p>", corr(["L’adresse envoyée est-elle déclarée chez Google, au caractère près ?", "<code>http</code> ou <code>https</code>, barre finale, sous-domaine, port ?", "Environnement : local, aperçu et production ont chacun leur adresse.", "Ne jamais accepter une adresse de retour choisie par la requête : ce serait offrir les codes à un attaquant."]), 5)
S.exercise(2, "Attaque par state absent", "<p>Souqly ne vérifie pas <code>state</code>. Un attaquant envoie à Sara un lien de retour avec <b>son</b> code à lui. Que se passe-t-il ?</p>", corr(["Le navigateur de Sara termine la connexion de l’attaquant.", "Sara est connectée, sans le savoir, au compte de l’attaquant.", "Elle y ajoute son adresse ou sa carte : l’attaquant les lit.", "<code>state</code>, lié à la session de Sara, bloque ce retour non demandé."]), 8)
S.exercise(3, "Deux services", "<p>Le service de facturation doit lire les commandes chaque nuit, sans personne devant l’écran. Quel mode, quelle permission, quel réglage ?</p>", corr(["<i>Client credentials</i> : le service a son identifiant et son secret.", "Une permission étroite : <code>commandes:lire</code>.", "Un jeton court, demandé au début du travail.", "Un secret par service, dans un coffre, changé régulièrement.", "Mieux encore : l’identité fournie par le cloud, sans secret à garder."]), 6)
S.section("Projet Souqly · étape 4", project("Ajoutez « Continuer avec Google ».", ["Déclarez Souqly chez Google, avec une adresse de retour par environnement.", "Branchez-le par votre outil d’authentification.", "Reliez le compte avec <code>sub</code>.", "Modifiez <code>state</code> à la main et vérifiez le refus."],
    "un retour non demandé n’ouvre aucune session."), tag="Projet")
S.section("L’essentiel", ul(["OAuth donne un accès, OpenID Connect une identité.", "Code d’autorisation et PKCE pour les personnes, <i>client credentials</i> pour les services.", "Un jeton se vérifie : signature, émetteur, destinataire, durée, nonce.", "On demande peu de permissions, au moment utile."]), tag="Résumé")

QUIZ = [
    ("Que prouve OpenID Connect en plus d’OAuth ?", ["La vitesse du serveur", "L’identité de la personne", "L’âge du compte bancaire", "La version de l’API"], 1, "Le jeton d’identité dit qui s’est connecté."),
    ("Contre quoi PKCE protège-t-il ?", ["Un mot de passe trop court", "Un code d’autorisation intercepté", "Une base trop lente", "Une panne de Google"], 1, "Sans le secret d’origine, le code est inutilisable."),
    ("Que faut-il vérifier dans aud ?", ["Que le jeton est destiné à votre application", "Que la personne est majeure", "Que le jeton est récent", "Que la personne a accepté de donner son email"], 0, "Un jeton fait pour un autre site doit être refusé."),
    ("Quel mode entre deux serveurs, sans personne ?", ["Le mode implicite", "Client credentials", "Le code d’autorisation", "Le device flow"], 1, "Le service s’identifie lui-même."),
    ("Pourquoi ne pas identifier un compte par l’email ?", ["Les emails sont trop longs", "L’adresse peut changer de main", "Google le cache toujours", "SQL ne sait pas les comparer"], 1, "sub ne change pas."),
    ("Où garder un jeton de renouvellement ?", ["Dans l’adresse de la page", "Côté serveur, protégé comme un mot de passe", "Dans un journal", "Dans localStorage, pour aller vite"], 1, "Il permet d’obtenir de nouveaux accès pendant longtemps."),
]
