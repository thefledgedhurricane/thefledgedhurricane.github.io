"""Next.js · 3 : données et cache."""
from fk import *

S = Session("nextjs-vercel", "c03-donnees-et-cache", "Données et cache : rapide et juste",
            "use cache, durée de vie, étiquettes, mise à jour, et ce qui reste à la demande", part="Construire")

S.section("Le prix d’hier",
    lead("Un artisan baisse son prix. Le site montre l’ancien pendant une heure. À l’inverse, sans cache, cent mille visites relisent cent mille fois le même catalogue. Avec les <i>Cache Components</i>, <b>vous écrivez</b> ce qui est gardé, combien de temps, et quand l’oublier.")
    + tbl(["Contenu", "Choix"], [["titre, menu, pied", "fixe : rien à écrire"], ["catalogue, fiche", "<code>\"use cache\"</code>, avec durée et étiquette"], ["panier, compte", "à la demande, dans <code>&lt;Suspense&gt;</code>"], ["stock au moment de payer", "toujours relu en base"]])
    + goals(["activer et lire les Cache Components ;", "choisir une durée ;", "oublier au bon moment ;", "éviter de servir la page d’un autre."]))

S.chapter("Garder", "use cache")
CFG = "cacheComponents: true"
S.section("Une page en trois parties", nxt("""
import { Suspense } from "react";
import { cookies } from "next/headers";
import { cacheLife, cacheTag } from "next/cache";

async function Catalogue() {
  "use cache";
  cacheLife("hours");                                       // combien de temps
  cacheTag("produits");                                     // sous quel nom l'oublier
  console.log("lecture de la base");
  return <ul><li>Vase bleu, 90 MAD</li><li>Bol, 35 MAD</li></ul>;
}

async function Bonjour() {
  const nom = (await cookies()).get("nom")?.value;          // dépend du visiteur : jamais en cache
  return <p>Bonjour {nom ?? "visiteur"}</p>;
}

export default function Page() {
  return <main><h1>Souqly</h1><Suspense fallback={<p>…</p>}><Bonjour /></Suspense><Catalogue /></main>;
}
""", "app/page.tsx", [{"p": "/", "h": {"cookie": "nom=Sara"}}, {"p": "/", "h": {"cookie": "nom=Omar"}}], config=CFG, build=True)
    + co("key", "◐ : une partie fixe, une partie à la demande", "Titre et catalogue partent aussitôt, prêts depuis le build. Le salut arrive ensuite, dans la même réponse. La base n’est lue ni pour Sara, ni pour Omar.")
    + fichier("""
export default { cacheComponents: true };
""", "next.config.ts", size="sm"))
S.section("Si vous oubliez de choisir", tbl(["Ce que fait un composant", "Ce que demande Next.js"], [["lit <code>cookies()</code>, <code>headers()</code>, <code>searchParams</code>", "l’entourer de <code>&lt;Suspense&gt;</code>"], ["attend une donnée sans cache", "<code>\"use cache\"</code> ou <code>&lt;Suspense&gt;</code>"], ["aucun des deux", "le build échoue et nomme la route"]]) + co("info", "Sans cacheComponents", "Le modèle précédent reste disponible : une page devient ƒ dès qu’elle lit un cookie, et l’on règle la page entière avec <code>export const revalidate = 3600</code>. Beaucoup de projets l’utilisent encore. Les autres chapitres de ce cours marchent avec les deux."))
S.section("Combien de temps ?", tbl(["Profil", "Exemple"], [["<code>seconds</code>", "enchère en cours"], ["<code>minutes</code>", "nombre d’avis"], ["<code>hours</code>", "catalogue"], ["<code>days</code>, <code>weeks</code>", "article, page d’aide"], ["<code>max</code>", "conditions générales"]]) + js("""
// trois durées : stale (navigateur), revalidate (refaire en arrière-plan), expire (ne plus servir)
function servir(age, { revalidate, expire }) {
  if (age < revalidate) return "copie";
  if (age < expire) return "copie, et nouvelle version préparée";
  return "attendre une nouvelle version";
}
const profil = { revalidate: 3600, expire: 86400 };
for (const h of [0.5, 5, 30]) console.log(h + " h :", servir(h * 3600, profil));
""", "duree.js"))

S.chapter("Oublier", "Au bon moment")
S.section("Changer le prix", nxt("""
"use server";
import { updateTag } from "next/cache";
import { ecrirePrix } from "@/lib/base";

export async function changerPrix(donnees: FormData) {
  await ecrirePrix(Number(donnees.get("prix")));
  updateTag("produit-2");                                   // la page suivante attend la nouvelle valeur
}
""", "app/actions.ts", ["/", {"p": "/", "form": {"prix": "75"}, "note": "formulaire"}, "/", "/"], files={
    "lib/base.ts": 'import { readFile, writeFile } from "node:fs/promises";\nconst f = "prix.txt";\nexport async function lirePrix() { console.log("lecture de la base"); return Number(await readFile(f, "utf8")); }\nexport async function ecrirePrix(p: number) { await writeFile(f, String(p)); }\n',
    "prix.txt": "90",
    "app/page.tsx": 'import { cacheLife, cacheTag } from "next/cache";\nimport { lirePrix } from "@/lib/base";\nimport { changerPrix } from "./actions";\nasync function Prix() { "use cache"; cacheLife("days"); cacheTag("produits", "produit-2"); return <p>Vase bleu : {await lirePrix()} MAD</p>; }\nexport default function Page() { return <main><Prix /><form action={changerPrix}><input name="prix" aria-label="Prix" /><button>Changer</button></form></main>; }\n'}, config=CFG)
    + tbl(["Fonction", "Où", "Effet"], [["<code>updateTag(t)</code>", "actions serveur seulement", "oublier tout de suite : l’auteur voit son changement"], ["<code>revalidateTag(t, \"max\")</code>", "actions et routes", "servir encore l’ancien, refaire en arrière-plan"], ["<code>revalidatePath(p)</code>", "actions et routes", "par adresse ; moins précis"], ["<code>refresh()</code>", "actions serveur", "relire ce qui n’est pas en cache"]]))
S.section("Des étiquettes bien choisies", js("""
const etiquettes = { "/": ["produits"], "/produits/2": ["produits", "produit-2"], "/produits/3": ["produits", "produit-3"], "/ateliers/amina": ["atelier-1", "produit-2"] };
const oublier = (t) => Object.entries(etiquettes).filter(([, l]) => l.includes(t)).map(([p]) => p);
console.log("produit-2 →", oublier("produit-2"));
console.log("produits  →", oublier("produits"));
""", "etiquettes.js") + co("warn", "L’accueil affiche aussi le vase", "Changer <code>produit-2</code> n’oublie pas la liste. Après un changement de prix, il faut les deux étiquettes, ou poser sur la liste celle de chaque produit affiché."))

S.chapter("Les pièges", "Ce que le cache peut casser")
S.section("La clé, ce sont les arguments", js("""
const memoire = new Map();
const enCache = (f) => async (...args) => { const cle = JSON.stringify([f.name, args]); if (!memoire.has(cle)) memoire.set(cle, await f(...args)); return memoire.get(cle); };

let session = "Sara";
const mauvais = enCache(async function panier() { return `panier de ${session}`; });      // lit l'extérieur
const bon = enCache(async function panierDe(client) { return `panier de ${client}`; });
console.log(await mauvais(), "|", await bon(session));
session = "Omar";
console.log(await mauvais(), "|", await bon(session));
""", "cle.js") + co("warn", "Le panier de Sara chez Omar", "Next.js vous protège en partie : lire <code>cookies()</code> dans <code>\"use cache\"</code> est une erreur. Mais une variable globale passe inaperçue. Passez toujours l’identité en argument, ou ne mettez pas en cache."))
S.section("Une même lecture, une seule fois", nxt("""
import { cache } from "react";

const lireClient = cache(async (id: number) => {               // mémoire d'une seule demande
  console.log("SQL : client", id);
  return { nom: "Sara" };
});

async function EnTete() { return <header>{(await lireClient(7)).nom}</header>; }
async function Corps() { return <p>Commandes de {(await lireClient(7)).nom}</p>; }

export const dynamic = "force-dynamic";
export default function Page() { return <><EnTete /><Corps /></>; }
""", "app/page.tsx", ["/"]) + tbl(["Outil", "Durée"], [["<code>cache()</code> de React", "une demande : évite de passer la donnée partout"], ["<code>\"use cache\"</code>", "entre demandes et entre visiteurs"], ["CDN", "toute la réponse, près du client"]]))

S.vote("Quel choix ?", "Le nombre de pièces en stock, sur la fiche. L’achat le vérifie à nouveau en base.", ["Aucun cache possible", "Un cache de quelques secondes ou minutes", "Un cache d’un mois", "Le stocker dans l’adresse"], "B", "Une valeur un peu ancienne est acceptable à l’écran, puisque l’achat contrôle la vraie.")
S.exercise(1, "Le bon outil", "<p>(a) un artisan change sa photo et la voit aussitôt, (b) un webhook signale une nouvelle liste de prix, (c) la page « À propos », (d) les notifications d’un client.</p>", corr(["(a) <code>updateTag(\"atelier-1\")</code> dans l’action", "(b) <code>revalidateTag(\"produits\", \"max\")</code> dans la route", "(c) fixe : rien à faire", "(d) à la demande, dans <code>&lt;Suspense&gt;</code>"]), 6)
S.exercise(2, "Le cache qui ne sert à rien", "<p><code>async function lire(maintenant: Date) { \"use cache\"; … }</code>, appelée avec <code>new Date()</code>. Pourquoi la base est-elle toujours lue ?</p>", corr(["L’argument fait partie de la clé.", "Il change à chaque appel, donc aucune copie ne sert.", "Et la mémoire se remplit de copies inutiles.", "Arrondir au jour, ou calculer la date dans la fonction en cache."]), 5)
S.exercise(3, "Dessiner la page", "<p>Page produit : photo et description, prix, « dans votre panier », avis, produits proches. Marquez chaque partie : fixe, en cache (combien ?) ou à la demande.</p>", corr(["Photo et description : cache de quelques jours, étiquette du produit.", "Prix : même entrée, oubliée à chaque changement.", "« Dans votre panier » : à la demande, dans <code>Suspense</code>.", "Avis : cache de quelques minutes.", "Produits proches : cache d’un jour."]), 8)
S.section("Projet Souqly · étape 3", project("Rendez Souqly rapide sans mentir.", ["Activez <code>cacheComponents</code> et corrigez ce que le build signale.", "Mettez catalogue et fiches en cache, avec étiquettes.", "Oubliez-les quand un artisan enregistre.", "Mesurez le nombre de lectures SQL pour cent visites."],
    "cent visites du catalogue ne lisent la base qu’une fois, et un nouveau prix est visible au clic suivant."), tag="Projet")
S.section("L’essentiel", ul(["Fixe, en cache, à la demande : on choisit par composant.", "Une durée et une étiquette pour chaque cache.", "Les arguments font la clé : l’identité en fait partie.", "Le paiement relit toujours la base."]), tag="Résumé")

QUIZ = [
    ("Que fait updateTag ?", ["Il renouvelle les données de cette étiquette à minuit", "Il oublie tout de suite les données de cette étiquette", "Il vide tout le cache", "Il ajoute une balise HTML"], 1, "La demande suivante attend la nouvelle valeur."),
    ("Que signifie ◐ dans le tableau du build ?", ["Page à moitié en erreur", "Partie fixe, puis partie à la demande", "Page en brouillon", "Partie serveur, puis partie en erreur"], 1, "Le cadre part tout de suite, le reste suit."),
    ("Peut-on lire cookies() dans une fonction \"use cache\" ?", ["Oui, sans condition", "Non : on lit avant, puis on passe la valeur en argument", "Oui, si elle est courte", "Oui : la fonction garde alors une copie par visiteur connecté"], 1, "L’argument entre alors dans la clé."),
    ("Que garde la fonction cache() de React ?", ["Une valeur pendant un mois", "Une lecture, le temps d’une seule demande", "Une lecture, partagée par tous les visiteurs", "Les mots de passe"], 1, "Deux composants peuvent demander le même client sans double requête."),
    ("Que faire du stock au moment de payer ?", ["Le lire dans le cache", "Le relire en base, dans la transaction", "Le demander au navigateur", "Le lire dans le panier envoyé par le navigateur"], 1, "Un cache n’est jamais une garantie."),
    ("Après un changement de prix, l’accueil reste ancien. Pourquoi ?", ["Le prix est encore dans une transaction", "Sa liste porte une autre étiquette", "React est en panne", "Il manque un layout"], 1, "Il faut oublier la liste aussi."),
]
