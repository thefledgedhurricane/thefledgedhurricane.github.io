"""Front-end avancé · 7 : sécurité du navigateur."""
from fk import *

S = Session("front-end-avance", "c07-securite-du-navigateur", "La sécurité côté navigateur",
            "XSS, contenu riche, CORS, cookies, cadres et scripts des autres", part="Aller plus loin")

S.section("Un avis cinq étoiles, et un script",
    lead("« Très beau vase &lt;img src=x onerror=…&gt; ». Si votre page insère ce texte tel quel, chaque visiteur exécute le code de l’attaquant, <b>avec sa propre session</b>. C’est la faille la plus courante des interfaces.")
    + tbl(["Origine", "Le navigateur sépare les sites par"], [["<code>https://souqly.example</code>", "protocole, nom et port : les trois"], ["<code>https://api.souqly.example</code>", "une <b>autre</b> origine, mais le même <i>site</i>"]])
    + goals(["repérer une injection ;", "afficher du contenu riche ;", "expliquer CORS à un collègue ;", "limiter les scripts extérieurs."]))

S.chapter("L’injection de script", "XSS")
S.section("Texte ou code ?", navig("""
const avis = 'Très beau <img src=x onerror="window.pirate = true"> <b>vase</b>';
const boite = document.body.appendChild(document.createElement("div"));

boite.textContent = avis;                                    // du texte : React fait cela
await new Promise((r) => setTimeout(r, 200));
console.log("textContent → code exécuté :", Boolean(window.pirate), "| éléments :", boite.children.length);

boite.innerHTML = avis;                                      // du code : dangerouslySetInnerHTML
await new Promise((r) => setTimeout(r, 200));
console.log("innerHTML   → code exécuté :", Boolean(window.pirate), "| éléments :", boite.children.length);
""", "avis.js") + tbl(["React protège", "React ne protège pas"], [["<code>{avis}</code>", "<code>dangerouslySetInnerHTML</code>"], ["les attributs ordinaires", "<code>href</code> choisi par un client ; React bloque <code>javascript:</code>, pas une adresse trompeuse"], ["", "<code>ref.current.innerHTML</code>, bibliothèques extérieures"]]))
S.section("Accepter un peu de mise en forme", js("""
import createDOMPurify from "dompurify";
import { JSDOM } from "jsdom";
const purifier = createDOMPurify(new JSDOM("").window);
const regles = { ALLOWED_TAGS: ["p", "b", "i", "ul", "li", "a"], ALLOWED_ATTR: ["href"], ALLOWED_URI_REGEXP: /^https:/ };

for (const h of ['<p>Fait <b>main</b></p><script>voler()</script>', '<a href="javascript:voler()" onclick="voler()">lien</a>', '<a href="https://safi.example">atelier</a>', '<style>body{display:none}</style><i>ok</i>'])
  console.log(purifier.sanitize(h, regles));
""", "nettoyer.js", size="xs") + co("key", "Une liste de ce qui est permis", "Interdire <code>&lt;script&gt;</code> ne suffit pas : il existe des dizaines d’autres chemins. Permettez cinq balises, refusez le reste, et nettoyez <b>au moment d’afficher</b>. Mieux encore : Markdown, sans HTML."))
CORPS = """<p id="etat">Script de l’attaquant : bloqué</p>
<script>etat.textContent = "Script de l’attaquant : EXÉCUTÉ"; etat.className = "mal"</script>
<p id="bon">Notre script : bloqué</p>
<script nonce="abc">bon.textContent = "Notre script : exécuté"</script>"""
META = """<meta http-equiv="Content-Security-Policy" content="script-src 'nonce-abc'">"""
S.section("Une deuxième barrière", rendu("<!-- dans <head> -->\n" + META + "\n\n<!-- dans la page -->\n" + CORPS, "page.html", CORPS, cadres=[(340, 76, "avec la règle dans <head>")], tete=META, css="p{margin:8px 14px}.mal{color:#b3261e}", alt="Le script de l’attaquant est bloqué, le nôtre s’exécute") + co("warn", "Au bon endroit", "La même balise placée dans <code>&lt;body&gt;</code> est ignorée, sans rien dire. L’en-tête HTTP reste le meilleur choix : il vaut pour toute la page, et le jeton change à chaque visite.") + co("def", "CSP", "La page déclare quels scripts elle attend. Un script injecté n’a pas le jeton : le navigateur le refuse. Elle ne remplace pas l’échappement, elle rattrape un oubli.") + co("tip", "Trusted Types", "<code>require-trusted-types-for 'script'</code> interdit de donner un simple texte à <code>innerHTML</code>. Tout doit passer par votre nettoyeur."))

S.chapter("D’un site à l’autre", "CORS, cookies, cadres")
S.section("CORS, expliqué une fois", js("""
import http from "node:http";
const api = http.createServer((q, r) => {
  const permis = q.headers.origin === "https://souqly.example";
  if (permis) r.setHeader("Access-Control-Allow-Origin", q.headers.origin).setHeader("Vary", "Origin");
  if (q.method === "OPTIONS") { if (permis) r.setHeader("Access-Control-Allow-Methods", "GET, PUT").setHeader("Access-Control-Allow-Headers", "content-type"); return r.writeHead(204).end(); }
  r.end('{"solde":90}');
});
await new Promise((r) => api.listen(0, r));
for (const origine of ["https://souqly.example", "https://pirate.example"]) {
  const r = await fetch(`http://localhost:${api.address().port}`, { headers: { origin: origine } });
  console.log(origine.padEnd(24), "| le serveur a répondu :", await r.text(), "| le navigateur laisse lire :", r.headers.get("access-control-allow-origin") === origine);
}
process.exit();
""", "cors.js", size="xs") + tbl(["On croit", "En fait"], [["CORS protège mon serveur", "il répond quand même ; <code>curl</code> ignore CORS"], ["CORS bloque l’envoi", "il empêche surtout de <b>lire</b> la réponse ; les demandes délicates sont précédées d’une question (OPTIONS)"], ["<code>*</code> règle le problème", "avec des cookies, il est refusé, et renvoyer n’importe quelle origine ouvre tout"]]))
S.section("Le cookie voyage tout seul", tbl(["<code>SameSite</code>", "Depuis un autre site"], [["<code>Strict</code>", "jamais envoyé, même en suivant un lien"], ["<code>Lax</code>", "envoyé quand on suit un lien, pas pour un formulaire POST caché"], ["<code>None; Secure</code>", "toujours envoyé : il faut alors un jeton contre la falsification (CSRF)"]]) + co("warn", "Une action ne se fait pas en GET", "<code>&lt;img src=\"https://souqly.example/compte/supprimer\"&gt;</code> : avec <code>Lax</code>, une simple navigation suffit à déclencher un GET. Modifier demande POST, PUT ou DELETE.") + co("info", "Et localStorage pour le jeton ?", "Tout script de la page peut le lire, y compris celui d’un paquet piégé. Un cookie <code>HttpOnly</code> ne se lit pas."))
S.section("Cadres et messages", js("""
const ORIGINES = new Set(["https://banque.example"]);
function recevoir({ origin, data }) {
  if (!ORIGINES.has(origin)) return "ignoré : " + origin;
  if (data?.type !== "paiement" || typeof data.reference !== "string") return "message inconnu";
  return "vérifier la référence " + data.reference + " auprès du serveur";      // ne jamais croire « payé »
}
console.log(recevoir({ origin: "https://banque.example.pirate.example", data: { type: "paiement", reference: "x" } }));
console.log(recevoir({ origin: "https://banque.example", data: { type: "paiement", reference: "cmd-12" } }));
""", "message.js") + tbl(["Danger", "Protection"], [["votre page dans un cadre invisible, on fait cliquer dessus", "<code>frame-ancestors 'none'</code>"], ["un cadre extérieur trop libre", "<code>&lt;iframe sandbox=\"allow-scripts\"&gt;</code>"], ["une page ouverte qui change la vôtre", "<code>rel=\"noopener\"</code>, par défaut avec <code>target=\"_blank\"</code>"]]))

S.chapter("Les scripts des autres", "Ils ont tous vos droits")
S.section("Limiter", corr(["Moins de scripts : chacun peut lire la page, saisies comprises.", "Jamais sur les pages de connexion et de paiement.", "Fichier fixé par son empreinte : <code>integrity=\"sha384-…\" crossorigin</code>.", "Carte bancaire dans le cadre du prestataire : le numéro ne touche pas votre page.", "Statistiques et publicité : après l’accord du visiteur."]) + shell("""
printf 'console.log("outil v1")' > outil.js
echo "sha384-$(openssl dgst -sha384 -binary outil.js | openssl base64 -A)"
""", "empreinte.sh"))

S.vote("Quelle protection ?", "La description d’un produit, écrite par l’artisan, avec gras et listes.", ["dangerouslySetInnerHTML, car l’artisan est connu", "Nettoyage avec une liste permise, au moment d’afficher", "Interdire le mot « script »", "Un mot de passe plus long"], "B", "Un compte d’artisan peut être volé, et le mot « script » n’est qu’un chemin parmi d’autres.")
S.exercise(1, "Trouver la faille", "<p><code>&lt;a href={artisan.site}&gt;Son site&lt;/a&gt;</code>. Que peut mettre un artisan malveillant ? Écrivez la protection.</p>", js("""
function lienSur(s) {
  try { const u = new URL(s); return u.protocol === "https:" ? u.href : null; } catch { return null; }
}
for (const s of ["https://amina.example", "javascript:voler()", "data:text/html,x", "amina.example"]) console.log(s.padEnd(24), lienSur(s));
""", "lien.js") + "<p>Ajoutez <code>rel=\"nofollow ugc noopener\"</code>, et montrez le nom du site avant de partir.</p>", 6)
S.exercise(2, "Débloquer un collègue", "<p>« CORS bloque mon appel, j’ai installé une extension qui le désactive, ça marche. » Que répondre ?</p>", corr(["Chez les clients, l’extension n’existe pas.", "L’erreur vient du serveur : c’est lui qui doit nommer l’origine permise.", "Encore mieux : appeler l’API à travers le même site, et CORS disparaît.", "Retirer l’extension : elle affaiblit aussi sa banque en ligne."]), 5)
S.exercise(3, "L’extension trop curieuse", "<p>Un script de discussion est installé sur tout le site. Listez ce qu’il peut faire, puis trois limites.</p>", corr(["Lire toute la page, chaque saisie, les jetons de <code>localStorage</code>, envoyer des demandes avec la session.", "Ne pas le charger sur connexion et paiement.", "Le mettre dans un cadre d’une autre origine.", "Une CSP qui limite les adresses vers lesquelles la page peut envoyer (<code>connect-src</code>)."]), 6)
S.section("Projet Souqly · étape 7", project("Attaquez votre propre interface.", ["Mettez du code dans chaque champ et regardez où il ressort.", "Nettoyez les descriptions riches.", "Écrivez une CSP, d’abord en observation.", "Listez les scripts extérieurs et retirez-en la moitié."],
    "aucun texte saisi par un utilisateur ne s’exécute, et la CSP bloque un script ajouté à la main."), tag="Projet")
S.section("L’essentiel", ul(["Un texte reste un texte : <code>innerHTML</code> est l’exception.", "On permet une courte liste, on ne chasse pas les mauvais mots.", "CORS règle qui peut lire, pas qui peut appeler.", "Un script extérieur a tous les droits de la page."]), tag="Résumé")

QUIZ = [
    ("Que fait React avec {avis} ?", ["Il exécute le HTML", "Il l’affiche comme du texte", "Il le supprime", "Il le traduit"], 1, "Les balises deviennent de simples caractères."),
    ("Que protège CORS ?", ["Le serveur contre toute demande", "La lecture d’une réponse par une autre origine", "Les mots de passe en base", "L’envoi d’une demande depuis n’importe quel programme"], 1, "Le serveur doit garder ses propres contrôles."),
    ("Comment nettoyer un contenu riche ?", ["En retirant le mot script", "En ne gardant que des balises permises", "En le mettant en majuscules", "En retirant toutes les balises script du texte"], 1, "Une liste d’interdits est toujours incomplète."),
    ("Pourquoi éviter localStorage pour un jeton ?", ["Il est trop petit", "Tout script de la page peut le lire", "Il s’efface la nuit", "Il est envoyé avec chaque demande au serveur"], 1, "Un cookie HttpOnly reste hors de portée."),
    ("À quoi sert l’attribut integrity ?", ["À accélérer le script", "À refuser un fichier qui a changé", "À chiffrer un fichier pendant le trajet", "À le charger plus tard"], 1, "L’empreinte doit correspondre."),
    ("Que vérifier en recevant un message d’un cadre ?", ["Sa longueur", "Son origine exacte, puis son contenu", "Sa couleur", "Que le cadre est visible à l’écran du visiteur"], 1, "N’importe quelle page peut envoyer un message."),
]
