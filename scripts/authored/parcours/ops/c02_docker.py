"""DevOps · 2 : images Docker."""
from sk import *

S = Session("devops-cloud", "c02-images-docker", "Des images Docker petites et sûres",
            "Couches, cache, étapes, utilisateur, signaux et analyse", part="Les fondations")

S.section("1,4 Go pour une API de 200 lignes",
    lead("Vous savez écrire un Dockerfile simple. Celui de Souqly met cinq minutes à se construire, pèse 1,4 Go, tourne en <code>root</code> et contient le fichier <code>.env</code>. Quatre défauts, quatre corrections.")
    + cols(co("def", "Image", "Un modèle figé : fichiers et commande de départ, en couches."), co("def", "Conteneur", "Une image en marche : un processus Linux isolé, pas une machine complète."))
    + goals(["ordonner les étapes pour le cache ;", "séparer construction et exécution ;", "faire tourner sans droits inutiles ;", "s’arrêter proprement."]))

S.chapter("Construire", "Vite et petit")
S.section("L’ordre des lignes compte", js("""
// Docker réutilise une couche tant que tout ce qui la précède est identique
function construire(etapes, change) {
  let casse = false, total = 0;
  for (const [nom, secondes, depend] of etapes) { casse ||= depend === change; total += casse ? secondes : 0; }
  return total;
}
const naif = [["COPY . .", 1, "code"], ["npm ci", 60, "paquets"], ["npm run build", 20, "code"]];
const bon = [["COPY package*.json", 1, "paquets"], ["npm ci", 60, "paquets"], ["COPY . .", 1, "code"], ["npm run build", 20, "code"]];
console.log("un changement de code :", construire(naif, "code"), "s, puis", construire(bon, "code"), "s");
""", "couches.js") + co("key", "Du plus stable au plus changeant", "Les dépendances changent une fois par semaine, le code vingt fois par jour."))
S.section("Une API Node.js", fichier("""
# syntax=docker/dockerfile:1
FROM node:24-slim AS construction
WORKDIR /app
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci
COPY . .
RUN npm run build && npm prune --omit=dev

FROM node:24-slim
ENV NODE_ENV=production
WORKDIR /app
COPY --from=construction --chown=node:node /app/node_modules ./node_modules
COPY --from=construction --chown=node:node /app/dist ./dist
COPY --chown=node:node package.json ./
USER node
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD ["node", "-e", "fetch('http://localhost:8080/health').then(r=>process.exit(r.ok?0:1),()=>process.exit(1))"]
CMD ["node", "dist/serveur.js"]
""", "Dockerfile") + tbl(["Base", "Taille, en ordre de grandeur", "Remarque"], [["<code>node:24</code>", "1 Go", "tous les outils de compilation"], ["<code>node:24-slim</code>", "250 Mo", "bon choix par défaut"], ["<code>node:24-alpine</code>", "180 Mo", "autre bibliothèque C : quelques paquets natifs posent problème"], ["distroless", "150 Mo", "sans terminal : moins de prise pour un attaquant, débogage plus difficile"]]))
S.section("Ce qui ne doit pas entrer", fichier("""
node_modules
.git
.env*
*.pem
coverage
""", ".dockerignore", size="sm", lang="text") + co("warn", "Supprimer un secret dans une couche suivante ne l’efface pas", "Les couches précédentes restent lisibles par qui possède l’image. Pour un jeton nécessaire à la construction : <code>RUN --mount=type=secret,id=npm …</code>, qui ne laisse aucune trace."))

S.chapter("Exécuter", "Un bon processus")
S.section("Recevoir l’ordre d’arrêt", js("""
import http from "node:http";
const s = http.createServer((q, r) => setTimeout(() => r.end("fini"), 150));
await new Promise((r) => s.listen(0, r));

process.once("SIGTERM", () => {
  console.log("arrêt demandé : plus de nouveaux clients");
  s.close(() => { console.log("requêtes finies, au revoir"); process.exit(0); });
  setTimeout(() => process.exit(1), 10_000).unref();             // filet de sécurité
});

const enCours = fetch(`http://localhost:${s.address().port}`).then((r) => r.text()).then((t) => console.log("client :", t));
setTimeout(() => process.kill(process.pid, "SIGTERM"), 50);
await enCours;
""", "arret.js") + tbl(["Écriture", "Processus numéro 1", "SIGTERM"], [["<code>CMD [\"node\", \"serveur.js\"]</code>", "node", "reçu"], ["<code>CMD node serveur.js</code>", "un terminal", "peut se perdre"], ["<code>CMD [\"npm\", \"start\"]</code>", "npm", "transmis selon les versions, à éviter"]]) + co("info", "Dix secondes", "Docker envoie SIGTERM, attend dix secondes, puis tue. Une livraison qui dure toujours exactement dix secondes révèle un signal ignoré."))
S.section("Limiter les dégâts", fichier("""
docker run --read-only --tmpfs /tmp \\
  --cap-drop ALL --security-opt no-new-privileges \\
  --memory 512m --cpus 1 \\
  souqly/api:1.8.0
""", "terminal.sh", size="sm") + tbl(["Protection", "Si l’API est attaquée"], [["utilisateur ordinaire", "l’attaquant n’est pas root"], ["système en lecture seule", "il n’installe rien"], ["mémoire limitée", "le reste de la machine survit"], ["pas de <code>/var/run/docker.sock</code> monté", "il ne prend pas le serveur entier"]]))

S.chapter("Publier", "Nommer, analyser, tracer")
S.section("Une étiquette qui dit quelque chose", tbl(["Étiquette", "Verdict"], [["<code>latest</code>", "que contient-elle aujourd’hui ? Impossible à savoir"], ["<code>1.8.0</code>", "lisible par une personne"], ["<code>sha-3f9c2a1</code>", "relie l’image au commit exact"], ["<code>@sha256:…</code>", "l’image exacte, qui ne peut pas changer"]]) + fichier("""
docker buildx build --platform linux/amd64,linux/arm64 \\
  --sbom=true --provenance=true \\
  -t ghcr.io/souqly/api:1.8.0 -t ghcr.io/souqly/api:sha-3f9c2a1 --push .

docker run --rm aquasec/trivy image ghcr.io/souqly/api:1.8.0 --severity HIGH,CRITICAL --exit-code 1
""", "terminal.sh", size="sm") + co("def", "SBOM", "La liste de tout ce que contient l’image. Le jour où une faille touche une bibliothèque, on sait en une minute quelles applications sont concernées.") + caption("Ces commandes n’ont pas été exécutées pour ce cours."))

S.vote("Construction lente", "Chaque changement d’une ligne de code relance <code>npm ci</code>. Pourquoi ?", ["npm est lent", "COPY . . se trouve avant npm ci", "L’image est trop petite", "Il manque EXPOSE"], "B", "La copie du code change la couche, et toutes les suivantes sont refaites.")
S.exercise(1, "Réparer", "<p>Trouvez cinq défauts.</p>" + fichier("""
FROM node
COPY . /app
WORKDIR /app
RUN npm install
ENV JWT_SECRET=souqly123
CMD npm start
""", "Dockerfile", size="sm"), corr(["Version absente : l’image change sans prévenir.", "Tout le code copié avant l’installation : cache inutile. Et <code>npm ci</code> suit exactement le fichier de verrouillage.", "Secret écrit dans l’image.", "Aucun <code>USER</code> : le programme tourne en root.", "Commande par terminal et npm : l’arrêt propre est incertain."]), 8)
S.exercise(2, "Python", "<p>Écrivez l’image d’une API FastAPI, en deux étapes.</p>", fichier("""
FROM python:3.14-slim AS construction
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM python:3.14-slim
WORKDIR /app
RUN useradd --system souqly
COPY --from=construction /app/.venv .venv
COPY src src
USER souqly
CMD [".venv/bin/uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8080"]
""", "Dockerfile", size="sm") + "<p>Même idée : dépendances d’abord, seul l’utile à la fin. En production, fixez aussi la version de <code>uv</code>.</p>", 10)
S.exercise(3, "Le conteneur disparaît", "<p>L’API redémarre toutes les dix minutes, avec le code 137. Que s’est-il passé ?</p>", corr(["137 = 128 + 9 : le processus a été tué par SIGKILL.", "Le plus souvent : limite de mémoire dépassée. <code>docker inspect</code> montre <code>OOMKilled: true</code>.", "Chercher une fuite, ou un traitement qui charge tout en mémoire.", "Augmenter la limite peut donner du temps, mais ne corrige pas une fuite."]), 6)
S.section("Projet Souqly · étape 2", project("Construisez de bonnes images.", ["Écrivez les images de l’API et du site.", "Mesurez taille et durée, avant et après.", "Vérifiez l’arrêt propre avec <code>docker stop</code>.", "Analysez-les avec Trivy."],
    "un changement de code se construit en moins de 30 secondes, et <code>docker stop</code> rend la main en moins de deux."), tag="Projet")
S.section("L’essentiel", ul(["Dépendances d’abord, code ensuite.", "Une étape pour construire, une autre pour exécuter.", "Ni secret, ni root, ni <code>latest</code>.", "Le programme reçoit SIGTERM et finit son travail."]), tag="Résumé")

QUIZ = [
    ("Pourquoi copier package.json avant le reste ?", ["Il est plus petit", "Pour garder l’installation en cache quand le code change", "Pour que les paquets soient mis à jour à chaque construction", "Pour le cacher"], 1, "La couche d’installation ne dépend plus du code."),
    ("Un secret supprimé dans une couche suivante est-il effacé ?", ["Oui, la dernière couche remplace les autres", "Non, il reste dans la couche précédente", "Oui, après un jour", "Seulement avec Alpine"], 1, "Chaque couche reste dans l’image."),
    ("Que signifie le code de sortie 137 ?", ["Une erreur de syntaxe", "Un arrêt forcé, souvent par manque de mémoire", "Un port occupé", "Un arrêt normal, demandé par le programme"], 1, "128 + 9, le numéro de SIGKILL."),
    ("Quelle forme de CMD reçoit bien les signaux ?", ["CMD node serveur.js", "CMD [\"node\", \"serveur.js\"]", "CMD npm start", "Aucune"], 1, "Le programme est alors le processus numéro 1."),
    ("À quoi sert une SBOM ?", ["À accélérer le démarrage", "À savoir ce que contient l’image", "À chiffrer les couches", "À choisir le port"], 1, "Elle permet de réagir vite à une faille."),
    ("Quelle étiquette relie une image à un commit ?", ["latest", "sha-3f9c2a1", "stable", "prod"], 1, "On retrouve le code exact."),
]
