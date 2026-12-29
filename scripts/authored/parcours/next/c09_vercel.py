"""Next.js · 9 : Vercel et les autres hébergements."""
from fk import *

S = Session("nextjs-vercel", "c09-vercel", "Mettre en ligne avec Vercel",
            "Environnements, aperçus, cron, régions, coûts, et comment s’héberger ailleurs", part="Mettre en ligne")

S.section("git push, et c’est en ligne",
    lead("Vercel, créateur de Next.js, relie votre dépôt à un hébergement mondial. Chaque branche a son adresse, chaque livraison se défait d’un clic. C’est très confortable. Il faut aussi savoir ce que l’on paie, et comment partir.")
    + boxes([("Branche", "git push"), ("Build", "types, pages"), ("Aperçu", "une adresse par PR"), ("Production", "branche main"), ("Retour", "en un clic", GREEN)], label="Du commit à la production")
    + goals(["séparer les environnements ;", "utiliser les aperçus en équipe ;", "programmer une tâche ;", "surveiller la dépense, et connaître la sortie."]))

S.chapter("Livrer", "Environnements et aperçus")
S.section("Trois environnements", tbl(["Environnement", "Déclenché par", "Base de données"], [["Development", "<code>vercel dev</code>, <code>next dev</code>", "la vôtre"], ["Preview", "chaque branche, chaque pull request", "une base d’essai, ou une branche Neon ou Supabase"], ["Production", "la branche principale", "la vraie"]]) + fichier("""
npm i -g vercel
vercel link                         # relie ce dossier au projet
vercel env add DATABASE_URL preview
vercel env pull .env.local          # récupère les variables de développement
vercel --prod                       # livrer à la main ; d'habitude, un merge suffit
vercel rollback                     # revenir à la livraison précédente
""", "terminal.sh", size="sm") + co("warn", "La base de production dans un aperçu", "Une branche d’essai qui envoie de vrais emails à de vrais clients : l’accident classique. Donnez à chaque environnement ses propres variables, et protégez les aperçus par une connexion."))
S.section("Vérifier les variables au démarrage", nxt("""
import { z } from "zod";

const Env = z.object({
  DATABASE_URL: z.url({ protocol: /^postgres(ql)?$/ }),
  SECRET_SESSION: z.string().min(32),
  VERCEL_ENV: z.enum(["development", "preview", "production"]).default("development"),
});
const r = Env.safeParse(process.env);
if (!r.success) console.log("Variables à corriger :", r.error.issues.map((i) => i.path[0]).join(", "));   // jamais les valeurs
export const env = r.data;
export const emailsReels = env?.VERCEL_ENV === "production";
""", "lib/env.ts", ["/"], files={"app/page.tsx": 'import { emailsReels } from "@/lib/env";\nexport const dynamic = "force-dynamic";\nexport default function P() { return <p>Emails réels : {emailsReels ? "oui" : "non"}</p>; }'}, env={"DATABASE_URL": "postgres://u:p@hote/base", "SECRET_SESSION": "trop-court"}) + caption("Dans un vrai projet, on lève une erreur : une construction qui échoue vaut mieux qu’un site cassé.") )

S.chapter("Exécuter", "Fonctions, régions et tâches")
S.section("Où tourne quoi ?", tbl(["Partie", "Où", "Conséquence"], [["pages fixes, images, scripts", "CDN, partout dans le monde", "très rapide"], ["pages à la demande, routes, actions", "fonctions, dans <b>une région</b> par défaut", "la placer près de la base"], ["<code>proxy.ts</code>", "avant la page", "à garder court"]]) + js("""
const page = (visiteurFonction, fonctionBase, requetes) => visiteurFonction + requetes * fonctionBase;
// Casablanca ; base à Paris ; six requêtes SQL à la suite
console.log("fonction en Virginie :", page(100, 80, 6), "ms");
console.log("fonction à Paris     :", page(35, 1, 6), "ms");
""", "region.js") + co("key", "Près de la base, pas près du visiteur", "Le visiteur fait un aller-retour, la fonction en fait six. Dans <code>vercel.json</code> : <code>\"regions\": [\"cdg1\"]</code> pour Paris.") + caption("Durées supposées, en ordre de grandeur."))
S.section("Une tâche chaque nuit", nxt("""
export async function GET(demande: Request) {
  if (!process.env.CRON_SECRET || demande.headers.get("authorization") !== `Bearer ${process.env.CRON_SECRET}`)
    return new Response("Interdit", { status: 401 });

  const jour = new Date("2026-12-29T02:00:00Z").toISOString().slice(0, 10);
  console.log("paniers abandonnés : relance du", jour);          // clé : une seule relance par jour
  return Response.json({ jour, relances: 3 });
}
""", "app/api/cron/relances/route.ts", [{"p": "/api/cron/relances", "note": "inconnu"}, {"p": "/api/cron/relances", "h": {"authorization": "Bearer nuit-demo"}, "note": "Vercel"}], files={"app/page.tsx": "export default function P() { return <p>x</p>; }"}, env={"CRON_SECRET": "nuit-demo"}) + fichier("""
{ "regions": ["cdg1"], "crons": [{ "path": "/api/cron/relances", "schedule": "0 2 * * *" }] }
""", "vercel.json", size="sm") + tbl(["À savoir", ""], [["l’heure est en UTC", "2 h UTC n’est pas forcément 2 h chez vous"], ["la tâche peut manquer, ou passer deux fois", "la rendre idempotente"], ["le nombre et la précision dépendent de l’offre", "lire la page des limites"]]))
S.section("Ce que la plateforme ajoute", tbl(["Outil", "Pour"], [["Speed Insights, Web Analytics", "mesures chez les vrais visiteurs, audience"], ["Marketplace : Neon, Supabase, Upstash", "base et Redis en quelques clics, variables ajoutées"], ["Blob", "fichiers"], ["Edge Config", "réglages lus très vite, comme un drapeau"], ["Firewall", "règles, limite de débit, robots"], ["AI Gateway, Workflow", "modèles de langage, travaux longs"]]) + co("info", "Tout cela existe ailleurs", "Chaque brique propre à une plateforme rend le départ plus long. Rangez-la derrière une petite fonction à vous : <code>enregistrerFichier()</code>."))

S.chapter("Payer et partir", "Les yeux ouverts")
S.section("D’où vient la facture ?", js("""
const visites = 300_000, pages = 4, kioPage = 350, imagesParPage = 6;
const calcul = (partDynamique, ms) => visites * pages * partDynamique * ms / 1000 / 3600;
console.log("trafic          :", Math.round(visites * pages * kioPage / 1024 / 1024), "Gio");
console.log("appels, tout dynamique :", visites * pages, "| avec 10 % :", visites * pages * 0.1);
console.log("heures de calcul       :", calcul(1, 200).toFixed(0), "| avec 10 % :", calcul(0.1, 200).toFixed(0));
""", "quantites.js", size="xs") + corr(["Premier levier : rendre fixe ou mettre en cache.", "Puis alléger les images et bloquer les robots trop gourmands.", "Régler <b>Spend Management</b> : une alerte, et si besoin un arrêt.", "L’offre gratuite est réservée à un usage non commercial."]))
S.section("S’héberger ailleurs", fichier("""
# next.config.ts : export default { output: "standalone" }
FROM node:24-slim AS construction
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:24-slim
WORKDIR /app
ENV NODE_ENV=production HOSTNAME=0.0.0.0
COPY --from=construction /app/.next/standalone ./
COPY --from=construction /app/.next/static ./.next/static
COPY --from=construction /app/public ./public
USER node
CMD ["node", "server.js"]
""", "Dockerfile", size="xs") + tbl(["Où", "Particularité"], [["Cloud Run, Render, Railway, Fly.io", "cette image, telle quelle"], ["serveur loué, avec Coolify", "coût fixe, entretien pour vous"], ["Cloudflare, AWS avec OpenNext", "adaptateur ; vérifier les fonctions prises en charge"], ["<code>output: \"export\"</code>", "fichiers fixes : GitHub Pages, sans action ni cookie"]]) + co("warn", "Avec plusieurs instances", "Le cache est local à chacune. Il faut un cache partagé, par exemple Redis avec <code>cacheHandlers</code>, sinon deux visiteurs voient deux prix."))

S.vote("Où placer la fonction ?", "Clients au Maroc, base Supabase à Francfort, page qui fait cinq requêtes.", ["Virginie, par défaut", "Francfort", "Partout dans le monde", "Casablanca à tout prix"], "B", "Les cinq allers-retours vers la base pèsent plus que l’unique trajet du visiteur.")
S.exercise(1, "L’aperçu qui envoie des emails", "<p>Un testeur valide une commande sur un aperçu. Un vrai client reçoit un email. Donnez trois barrières.</p>", corr(["Une base d’essai pour Preview : aucun vrai client dedans.", "Une clé d’email de test dans cet environnement.", "Dans le code : hors production, tout part vers une seule boîte.", "Aperçus protégés par une connexion."]), 6)
S.exercise(2, "Revenir en arrière", "<p>La livraison de 15 h casse le paiement. Elle contenait aussi une migration qui ajoute une colonne. Un simple <code>vercel rollback</code> suffit-il ?</p>", corr(["Pour le code, oui : l’ancienne version revient aussitôt.", "La base ne revient pas. Une colonne en plus ne gêne pas l’ancien code.", "Une colonne <b>supprimée</b> l’aurait cassé : d’où la règle, ajouter d’abord, retirer plus tard.", "Après un retour, vérifier si les livraisons automatiques doivent être réactivées."]), 6)
S.exercise(3, "Choisir l’hébergement", "<p>(a) boutique d’une équipe de deux, (b) site d’un ministère, données au Maroc, (c) blog sans compte, (d) projet d’étudiant.</p>", corr(["(a) Vercel et Supabase : peu d’entretien, budget surveillé", "(b) image Docker sur un hébergeur situé au Maroc", "(c) export statique sur GitHub Pages ou Cloudflare Pages", "(d) l’offre gratuite de Vercel, si l’usage reste personnel"]), 6)
S.section("Projet Souqly · étape 9", project("Mettez Souqly en ligne.", ["Reliez le dépôt, et séparez les variables des trois environnements.", "Placez la région près de la base.", "Ajoutez la relance des paniers, protégée et idempotente.", "Réglez une alerte de dépense, puis essayez l’image Docker chez vous."],
    "la même version tourne sur Vercel et dans un conteneur, et vous savez combien coûteraient dix fois plus de visiteurs."), tag="Projet")
S.section("L’essentiel", ul(["Une adresse par branche, des données séparées.", "Les fonctions vivent près de la base.", "Un cron se protège et peut passer deux fois.", "On connaît sa facture et sa porte de sortie."]), tag="Résumé")

QUIZ = [
    ("Où placer les fonctions ?", ["Près du plus gros client", "Près de la base de données", "Sur tous les continents", "Au hasard"], 1, "Une page fait plusieurs allers-retours vers la base."),
    ("Que reçoit chaque pull request sur Vercel ?", ["Un nouveau dépôt", "Une adresse d’aperçu", "Une base de production", "Un certificat payant"], 1, "L’équipe essaie avant de fusionner."),
    ("Comment protéger une route de cron ?", ["En cachant son nom", "Avec un secret vérifié dans l’en-tête", "En la mettant dans robots.txt", "Avec un cookie"], 1, "Sinon, chacun peut la déclencher."),
    ("Que fait output: \"standalone\" ?", ["Il coupe Internet", "Il prépare un dossier minimal pour un serveur Node ou Docker", "Il produit des fichiers fixes", "Il réunit toutes les pages dans un seul fichier HTML à héberger"], 1, "L’image finale ne contient que l’utile."),
    ("Que ne défait pas un retour en arrière ?", ["Les composants clients", "Les migrations de la base", "Les pages fixes", "Les styles"], 1, "Elles doivent rester compatibles avec l’ancien code."),
    ("Quel est souvent le premier levier sur la facture ?", ["Changer de police", "Rendre fixe ou mettre en cache", "Supprimer les tests", "Réduire le nombre de branches"], 1, "Une page déjà prête ne coûte aucun calcul."),
]
