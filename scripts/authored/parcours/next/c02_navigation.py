"""Next.js · 2 : layouts, navigation, attente, erreurs."""
from fk import *

S = Session("nextjs-vercel", "c02-layouts-et-navigation", "Layouts, navigation, attente et erreurs",
            "Les fichiers spéciaux qui donnent à l’application son confort", part="Construire")

S.section("Le menu ne doit pas clignoter",
    lead("On passe du catalogue à une fiche. L’en-tête reste, la musique continue, le défilement se souvient. Pendant l’attente, on voit déjà la forme de la page. Si une partie casse, le reste tient. Cinq fichiers suffisent.")
    + tbl(["Fichier", "Rôle"], [["<code>layout.tsx</code>", "cadre commun, gardé pendant la navigation"], ["<code>page.tsx</code>", "contenu de l’adresse"], ["<code>loading.tsx</code>", "affiché en attendant la page"], ["<code>error.tsx</code>", "affiché si la page échoue"], ["<code>not-found.tsx</code>", "affiché quand rien ne correspond"]])
    + goals(["emboîter des layouts ;", "naviguer et garder les filtres dans l’adresse ;", "montrer une attente utile ;", "contenir une erreur."]))

S.chapter("Le cadre", "Layouts et navigation")
S.section("Des cadres emboîtés", nxt("""
import Link from "next/link";

export default function CadreCompte({ children }: { children: React.ReactNode }) {
  return (
    <div>
      <nav aria-label="Compte"><Link href="/compte/commandes">Commandes</Link> <Link href="/compte/adresses">Adresses</Link></nav>
      <section>{children}</section>
    </div>
  );
}
""", "app/compte/layout.tsx", ["/compte/commandes", "/compte/adresses"], files={
    "app/layout.tsx": 'export default function L({ children }: { children: React.ReactNode }) { return <html lang="fr"><body><header>Souqly</header>{children}</body></html>; }',
    "app/compte/commandes/page.tsx": "export default function P() { return <h1>Mes commandes</h1>; }", "app/compte/adresses/page.tsx": "export default function P() { return <h1>Mes adresses</h1>; }"})
    + co("key", "Un layout ne se recalcule pas à chaque page", "Il garde son état. N’y mettez donc pas le contrôle des droits : vérifiez-les dans chaque page et chaque action, au plus près des données."))
S.section("Se déplacer", tbl(["Outil", "Quand"], [["<code>&lt;Link href&gt;</code>", "toujours, pour un lien ; il charge la suite d’avance"], ["<code>useRouter().push()</code>", "après une action, côté navigateur"], ["<code>redirect()</code>", "côté serveur : page, action"], ["<code>usePathname()</code>", "marquer le lien actif, avec <code>aria-current=\"page\"</code>"]]) + co("warn", "Un bouton qui navigue", "<code>&lt;button onClick={() =&gt; router.push(…)}&gt;</code> : pas d’ouverture dans un nouvel onglet, pas de lien à copier, rien sans JavaScript. Utilisez <code>Link</code>."))
S.section("L’état dans l’adresse", nxt("""
import Form from "next/form";
import Link from "next/link";
const produits = [["Bol", 35], ["Vase", 90], ["Bol émaillé", 60], ["Tapis", 1200], ["Bol bleu", 45]] as const;

export default async function Recherche({ searchParams }: { searchParams: Promise<{ q?: string; page?: string }> }) {
  const { q = "", page = "1" } = await searchParams;
  const n = Math.max(1, Number(page) || 1);                    // « ?page=abc » ne casse rien
  const trouves = produits.filter(([nom]) => nom.toLowerCase().includes(q.toLowerCase()));
  const suite = new URLSearchParams({ q, page: String(n + 1) });
  return (
    <main>
      <Form action="/recherche"><input name="q" defaultValue={q} aria-label="Chercher" /><button>Chercher</button></Form>
      <p>{trouves.length} résultat(s)</p>
      <ul>{trouves.slice(n * 2 - 2, n * 2).map(([nom, prix]) => <li key={nom}>{nom}, {prix} MAD</li>)}</ul>
      {trouves.length > n * 2 && <Link href={`?${suite}`}>Suite</Link>}
    </main>
  );
}
""", "app/recherche/page.tsx", ["/recherche?q=bol", "/recherche?q=bol&page=2", "/recherche?q=bol&page=abc"]) + co("key", "Partageable, rechargeable", "Un filtre gardé dans <code>useState</code> disparaît au rechargement. Dans l’adresse, il se partage, se met en favori et marche avec le bouton Retour."))

S.chapter("Attendre et échouer", "Deux états à dessiner")
S.section("Montrer la page par morceaux", nxt("""
import { Suspense } from "react";
import { connection } from "next/server";

async function Avis() {
  await connection();                                       // calculé à la demande
  await new Promise((r) => setTimeout(r, 400));
  return <p>32 avis, 4,7 sur 5</p>;
}

export default function Fiche() {
  return (
    <main>
      <h1>Vase bleu</h1><p>90 MAD</p>
      <Suspense fallback={<p>Avis en cours…</p>}><Avis /></Suspense>
    </main>
  );
}
""", "app/page.tsx", demandes=["/"]) + js("""
// ce que mesure le visiteur, avec trois sources de 80, 400 et 900 ms
const [produit, avis, conseils] = [80, 400, 900];
console.log("l'une après l'autre      : tout à", produit + avis + conseils, "ms");
console.log("ensemble (Promise.all)   : tout à", Math.max(produit, avis, conseils), "ms");
console.log("ensemble, par morceaux   : titre et prix à", produit, "ms, avis à", avis, "ms, conseils à", conseils, "ms");
""", "attente.js") + tbl(["Moyen", "Portée"], [["<code>loading.tsx</code>", "toute la page"], ["<code>&lt;Suspense&gt;</code>", "le morceau choisi"]]) + co("tip", "Un squelette de la bonne taille", "Il réserve la place : la page ne saute pas quand le contenu arrive. Une roue au milieu de l’écran ne dit rien."))
S.section("Contenir une erreur", fichier("""
"use client";                                                   // obligatoire : il faut un bouton
export default function Erreur({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <div role="alert">
      <h2>Les commandes ne s’affichent pas.</h2>
      <p>Vos achats ne sont pas perdus. Code à donner au support : {error.digest}</p>
      <button onClick={reset}>Réessayer</button>
    </div>
  );
}
""", "app/compte/commandes/error.tsx", size="xs") + tbl(["Fichier", "Attrape"], [["<code>error.tsx</code>", "les erreurs de la page et de ses enfants, pas du layout du même dossier"], ["<code>global-error.tsx</code>", "celles du layout racine ; il contient <code>&lt;html&gt;</code> et <code>&lt;body&gt;</code>"], ["<code>not-found.tsx</code>", "<code>notFound()</code>"]]) + co("info", "digest", "En production, le message d’une erreur du serveur est caché au visiteur. Ce code permet de la retrouver dans vos journaux."))

S.chapter("Aller plus loin", "Deux routes sur un écran")
S.section("Emplacements et interceptions", fichier("""
app/
  layout.tsx                     reçoit { children, fenetre }
  @fenetre/
    default.tsx                  rien par défaut
    (.)produits/[id]/page.tsx    depuis le catalogue : fiche dans une fenêtre
  produits/
    page.tsx                     catalogue
    [id]/page.tsx                adresse ouverte directement : page complète
""", "arborescence.txt", size="sm", lang="text") + co("key", "Une adresse, deux présentations", "Un clic ouvre la fiche au-dessus du catalogue. L’adresse change, on peut l’envoyer : la personne qui la reçoit voit la page complète. Retour ferme la fenêtre."))

S.vote("Quel fichier ?", "Le service des avis tombe. On veut garder la fiche et le bouton « Acheter ».", ["global-error.tsx", "Un Suspense seul", "Une limite d’erreur autour des avis", "notFound()"], "C", "La limite se place au plus près de la partie fragile : le reste de la page continue.")
S.exercise(1, "Trois demandes en chaîne", "<p>Une page attend le client (100 ms), puis ses commandes (200 ms), puis les conseils (300 ms). Les conseils ne dépendent de rien. Réorganisez.</p>", js("""
const lire = (ms, v) => new Promise((r) => setTimeout(r, ms, v));
const debut = performance.now();
const conseils = lire(300, "conseils");                       // lancé tout de suite, sans await
const client = await lire(100, "Sara");
const commandes = await lire(200, `commandes de ${client}`);
console.log(commandes, "|", await conseils);
console.log(Math.round((performance.now() - debut) / 100) * 100, "ms au lieu de 600");
""", "ensemble.js"), 8)
S.exercise(2, "Le lien actif", "<p>Écrivez le menu qui marque la page en cours pour l’œil et pour les lecteurs d’écran.</p>", fichier("""
"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

export function Lien({ href, children }: { href: string; children: React.ReactNode }) {
  const actif = usePathname().startsWith(href);
  return <Link href={href} aria-current={actif ? "page" : undefined}>{children}</Link>;
}
/* CSS : [aria-current="page"] { font-weight: 700; } */
""", "Lien.tsx", size="sm"), 6)
S.exercise(3, "Un squelette honnête", "<p>Votre <code>loading.tsx</code> montre trois cartes grises. La page affiche ensuite un message « aucun produit ». Quel est le problème, et que faire ?</p>", corr(["Le squelette promettait un contenu qui n’existe pas.", "Dessiner ce qui est certain : titre, filtres.", "Pour la zone incertaine, une forme neutre.", "Et une page vide utile : pourquoi c’est vide, et quoi faire."]), 5)
S.section("Projet Souqly · étape 2", project("Donnez du confort à la navigation.", ["Écrivez le cadre du site et celui du compte.", "Mettez recherche, tri et page dans l’adresse.", "Chargez les avis à part, avec un squelette.", "Provoquez une erreur dans les avis et vérifiez la fiche."],
    "copier l’adresse d’une recherche filtrée donne exactement la même page à quelqu’un d’autre."), tag="Projet")
S.section("L’essentiel", ul(["Un layout reste en place, une page change.", "Les filtres vivent dans l’adresse.", "Suspense montre d’abord ce qui est prêt.", "Une erreur se contient au plus près."]), tag="Résumé")

QUIZ = [
    ("Que devient un layout quand on change de page ?", ["Il est recréé", "Il reste en place et garde son état", "Il disparaît", "Il est rechargé depuis la base"], 1, "D’où l’absence de clignotement."),
    ("Où garder un filtre de recherche ?", ["Dans useState", "Dans l’adresse", "Dans un cookie", "Dans le layout"], 1, "Il se partage, et Retour fonctionne."),
    ("À quoi sert Suspense autour des avis ?", ["À les charger seulement après un clic", "À afficher le reste sans attendre", "À les mettre en cache", "À gérer les clics"], 1, "Le morceau lent arrive ensuite."),
    ("Pourquoi error.tsx est-il un composant client ?", ["Pour lire la base", "Pour offrir un bouton « Réessayer »", "Pour aller plus vite", "Pour envoyer l’erreur au journal du serveur"], 1, "Il réagit à un clic et se réaffiche."),
    ("Pourquoi préférer Link à router.push sur un bouton ?", ["Il charge toujours la page entière, donc sans ancienne donnée", "Il reste un vrai lien : nouvel onglet, copie, clavier", "Il cache l’adresse", "Il évite le serveur"], 1, "Il charge aussi la page suivante d’avance."),
    ("Trois demandes indépendantes de 100, 200 et 300 ms, lancées ensemble : durée ?", ["600 ms", "300 ms", "100 ms", "200 ms"], 1, "La plus lente fixe la durée."),
]
