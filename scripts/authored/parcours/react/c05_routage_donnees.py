"""React et TypeScript · 5 : routage et données du serveur."""
from wk import *

FAUX = """const faux = (globalThis as any).fetch = async (u: any, o: any = {}) => { const url = String(u); console.log('réseau :', o.method ?? 'GET', url); return repondre(url, o); };
"""

S = Session("react-typescript", "c05-routage-et-donnees", "Routage et données du serveur",
            "Des pages avec une adresse, un cache de requêtes et des mises à jour fiables", part="Une application complète")

S.section("Deux états qui ne sont pas à vous",
    lead("Un visiteur filtre les tapis, copie l’adresse et l’envoie à une amie. Elle voit tout le catalogue. Le filtre était dans un <code>useState</code>.")
    + cols(co("def", "L’adresse", "La page, les filtres, le numéro de page. Le visiteur peut la partager, l’enregistrer, revenir en arrière."), co("def", "Les données du serveur", "Vous n’en avez qu’une copie. Elle vieillit : il faut la recharger, la partager entre composants, gérer l’attente et l’échec."))
    + goals(["déclarer des pages et une mise en page commune ;", "garder les filtres dans l’adresse ;", "charger des données avec TanStack Query ;", "envoyer une modification et rafraîchir l’écran."]))

S.chapter("Le routage", "Une adresse pour chaque écran")
S.section("Déclarer les pages", composant("""
import { createMemoryRouter, isRouteErrorResponse, Link, Outlet, RouterProvider, useParams, useRouteError } from "react-router";

function Cadre() {
  return <><nav><Link to="/">Accueil</Link></nav><main><Outlet /></main></>;
}
function Fiche() {
  const { id } = useParams();                           // toujours du texte, ou undefined
  return <h1>Produit {id}</h1>;
}
function Erreur() {
  const e = useRouteError();
  return <p role="alert">{isRouteErrorResponse(e) && e.status === 404 ? "Page introuvable" : "Un problème est survenu"}</p>;
}

export const routes = [{
  path: "/", element: <Cadre />, errorElement: <Erreur />,
  children: [
    { index: true, element: <h1>Catalogue</h1> },
    { path: "produits/:id", element: <Fiche /> },
  ],
}];
export const essai = (adresse: string) =>
  <RouterProvider router={createMemoryRouter(routes, { initialEntries: [adresse] })} />;
""", "routes.tsx", "const w = console.warn, er = console.error; console.warn = console.error = () => {};\nfor (const a of ['/', '/produits/5', '/oups']) { const r = render(essai(a)); await attendre(20); console.log(a.padEnd(12), html(r.container)); r.unmount(); }", size="xs") + caption("Dans le navigateur, on remplace createMemoryRouter par createBrowserRouter. La version « memory » sert aux tests, et à cet exemple."))
S.section("Link, pas &lt;a&gt;", tbl(["", "<code>&lt;Link to&gt;</code>", "<code>&lt;a href&gt;</code>"], [["Clic", "change l’écran sans recharger", "recharge toute l’application"], ["État (panier, saisie)", "gardé", "perdu"], ["Vers un autre site", "non", "oui"]]) + co("tip", "Au bouton, une action ; au lien, une adresse", "Un <code>&lt;button onClick={() =&gt; navigate(\"/panier\")}&gt;</code> ne s’ouvre pas dans un nouvel onglet et n’est pas annoncé comme un lien. Réservez <code>useNavigate</code> à la suite d’une action, par exemple après un paiement."))
S.section("Les filtres dans l’adresse", composant("""
import { createMemoryRouter, RouterProvider, useLocation, useSearchParams } from "react-router";

function Catalogue() {
  const [params, setParams] = useSearchParams();
  const q = params.get("q") ?? "";
  const page = Math.max(1, Number(params.get("page")) || 1);      // l'adresse peut contenir n'importe quoi

  function changer(champ: string, valeur: string) {
    setParams((p) => {
      if (valeur) p.set(champ, valeur); else p.delete(champ);
      if (champ !== "page") p.delete("page");                     // nouveau filtre : page 1
      return p;
    }, { replace: champ === "q" });                               // pas une étape d'historique par lettre
  }
  return (
    <>
      <input aria-label="Recherche" value={q} onChange={(e) => changer("q", e.target.value)} />
      <button onClick={() => changer("page", String(page + 1))}>Page suivante</button>
      <output>{useLocation().search} → q={q || "(vide)"}, page={page}</output>
    </>
  );
}
export const App = () =>
  <RouterProvider router={createMemoryRouter([{ path: "/", element: <Catalogue /> }], { initialEntries: ["/?page=abc"] })} />;
""", "Catalogue.tsx", "render(<App />); await attendre(20); const lire = () => console.log(screen.getByRole('status').textContent);\nlire(); await user.click(screen.getByRole('button')); lire(); await user.type(screen.getByLabelText('Recherche'), 'sac'); lire();", size="xs"))

S.chapter("Les données du serveur", "Un cache, pas un useEffect")
S.section("Ce que l’effet ne fait pas", tbl(["Besoin", "useEffect + useState", "TanStack Query"], [["attente et erreur", "à écrire à chaque fois", "fourni"], ["réponse en retard", "à écrire", "géré"], ["deux composants, même donnée", "deux requêtes", "une seule"], ["retour sur la page", "tout recharger", "la copie d’abord, puis la mise à jour"], ["nouvel essai après une coupure", "à écrire", "trois essais"]]))
S.section("Une requête, deux lecteurs", composant("""
import { QueryClient, QueryClientProvider, queryOptions, useQuery } from "@tanstack/react-query";

type Produit = { id: number; nom: string; prix: number };
const produitsOptions = (q: string) => queryOptions({
  queryKey: ["produits", { q }],                         // l'identité de la donnée
  queryFn: async ({ signal }): Promise<Produit[]> => {
    const r = await fetch(`/api/produits?q=${encodeURIComponent(q)}`, { signal });
    if (!r.ok) throw new Error(`Réponse ${r.status}`);   // fetch n'échoue pas sur un 500
    return r.json();
  },
  staleTime: 30_000,                                     // fraîche pendant 30 secondes
});

function Compteur() { return <p>{useQuery(produitsOptions("tapis")).data?.length ?? "…"} résultat(s)</p>; }
function Liste() {
  const { data, error, isPending } = useQuery(produitsOptions("tapis"));
  if (isPending) return <p>Chargement…</p>;
  if (error) return <p role="alert">{error.message}</p>;
  if (data.length === 0) return <p>Aucun produit</p>;
  return <ul>{data.map((p) => <li key={p.id}>{p.nom}</li>)}</ul>;
}
const client = new QueryClient();
export const App = () => <QueryClientProvider client={client}><Compteur /><Liste /></QueryClientProvider>;
""", "Liste.tsx", FAUX + "const repondre = async () => { await new Promise((r) => setTimeout(r, 30)); return Response.json([{ id: 5, nom: 'Tapis berbère', prix: 2400 }]); };\nrender(<App />); console.log(html()); await attendre(80); console.log(html());", size="xs") + co("key", "Quatre écrans, pas un", "Chargement, erreur, liste vide, liste. Écrivez-les tous dès le début : la liste vide et l’erreur sont les deux que l’on oublie."))
S.section("Modifier, puis rafraîchir", composant("""
import { QueryClient, QueryClientProvider, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

const lire = () => fetch("/api/produits/6").then((r) => r.json() as Promise<{ nom: string; stock: number }>);

function Fiche() {
  const cache = useQueryClient();
  const { data } = useQuery({ queryKey: ["produit", 6], queryFn: lire });
  const commander = useMutation({
    mutationFn: async () => {
      const r = await fetch("/api/commandes", { method: "POST" });
      if (!r.ok) throw new Error((await r.json()).title);
    },
    onSuccess: () => cache.invalidateQueries({ queryKey: ["produit", 6] }),
  });
  return (
    <>
      <p>{data ? `${data.nom} : ${data.stock} en stock` : "…"}</p>
      <button disabled={commander.isPending} onClick={() => commander.mutate()}>Commander</button>
      {commander.error && <p role="alert">{commander.error.message}</p>}
    </>
  );
}
const client = new QueryClient();
export const App = () => <QueryClientProvider client={client}><Fiche /></QueryClientProvider>;
""", "Commander.tsx", FAUX + "let stock = 1; const repondre = async (u: string, o: any) => o.method === 'POST' ? (stock > 0 ? (stock--, new Response(null, { status: 201 })) : Response.json({ title: 'Stock insuffisant' }, { status: 409 })) : Response.json({ nom: 'Coussin tissé', stock });\nrender(<App />); await attendre(30); console.log(html().replace(/<button.*?button>/, '')); for (const _ of [1, 2]) { await user.click(screen.getByRole('button')); await attendre(30); console.log(html().replace(/<button.*?button>/, '')); }", size="xs") + co("def", "Invalider", "« Cette copie est périmée. » Tous les composants qui l’affichent la rechargent. On ne recopie pas le nouveau stock à la main : le serveur est la seule source de vérité."))
S.section("Répondre avant le serveur", lead("Un clic sur « favori » doit réagir tout de suite. On affiche le résultat attendu, et on revient en arrière si le serveur refuse.") + composant("""
import { startTransition, useOptimistic, useState } from "react";

export function Favori({ enregistrer }: { enregistrer: (v: boolean) => Promise<boolean> }) {
  const [favori, setFavori] = useState(false);
  const [affiche, afficher] = useOptimistic(favori);

  function basculer() {
    startTransition(async () => {
      afficher(!favori);                                   // tout de suite
      const confirme = await enregistrer(!favori).catch(() => favori);
      startTransition(() => setFavori(confirme));          // la vraie valeur
    });
  }
  return <button aria-pressed={affiche} onClick={basculer}>{affiche ? "♥" : "♡"}</button>;
}
""", "Favori.tsx", "const lire = () => screen.getByRole('button').textContent; for (const [nom, f] of [['serveur d\\'accord', async (v: boolean) => { await new Promise((r) => setTimeout(r, 60)); return v; }], ['serveur en panne ', async () => { await new Promise((r) => setTimeout(r, 60)); throw new Error(); }]] as const) { const r = render(<Favori enregistrer={f as any} />); const avant = lire(); act(() => { screen.getByRole('button').click(); }); await attendre(15); const pendant = lire(); await attendre(120); console.log(nom, ':', avant, '→', pendant, '→', lire()); r.unmount(); }", size="xs") + co("warn", "Pas pour un paiement", "L’affichage optimiste convient à une action presque toujours acceptée et facile à défaire. Pour une commande, on attend la réponse."))

S.vote("Où ranger la page courante ?", "Le numéro de page d’une liste doit survivre au bouton « Retour » et se partager. Où le garder ?", ["useState", "Dans l’adresse, ?page=3", "Un contexte", "localStorage"], "B", "L’adresse se partage, s’enregistre et suit l’historique du navigateur.")
S.exercise(1, "Choisir les clés", "<p>Donnez une <code>queryKey</code> pour : la liste des produits avec recherche et page, un produit, les commandes du client connecté. Que faut-il invalider après une commande ?</p>", corr(["<code>[\"produits\", { q, page }]</code>", "<code>[\"produit\", id]</code>, ou <code>[\"produits\", \"detail\", id]</code>", "<code>[\"commandes\"]</code>, et on vide tout le cache à la déconnexion", "Après une commande : <code>[\"commandes\"]</code>, et les produits, car leur stock a changé. <code>[\"produits\"]</code> invalide toutes les clés qui commencent ainsi."]), 6)
S.exercise(2, "Réécrire un effet", "<p>Remplacez cet effet par une requête et citez trois défauts qui disparaissent.</p>" + code("""
const [produit, setProduit] = useState<Produit>();
useEffect(() => {
  fetch(`/api/produits/${id}`).then((r) => r.json()).then(setProduit);
}, [id]);
return <h1>{produit?.nom}</h1>;
""", "avant.tsx", lang="tsx"), code("""
const { data, error, isPending } = useQuery({
  queryKey: ["produit", id],
  queryFn: ({ signal }) => lire(`/api/produits/${id}`, Produit, signal),
});
if (isPending) return <p>Chargement…</p>;
if (error) return <p role="alert">{error.message}</p>;
return <h1>{data.nom}</h1>;
""", "apres.tsx", lang="tsx") + corr(["L’ancien produit ne reste plus affiché pendant le chargement du nouveau.", "Une réponse en retard ne remplace plus la bonne.", "Une erreur 404 ou 500 est enfin visible, au lieu d’un titre vide."], animate=False), 8)
S.exercise(3, "Dessiner les routes", "<p>Donnez les routes de Souqly : catalogue, fiche, panier, connexion, mes commandes, et l’espace artisan avec ses produits et ses ventes. Lesquelles sont protégées ?</p>", code("""
/                         catalogue (?q=&categorie=&page=)
/produits/:id             fiche
/panier
/connexion                (?retour=/mes-commandes)
/mes-commandes            protégée : client
/mes-commandes/:id        protégée : client
/artisan                  protégée : artisan, mise en page propre
  /artisan/produits
  /artisan/produits/:id
  /artisan/ventes
*                         page introuvable
""", "routes", lang="text") + co("warn", "Une route protégée n’est pas une sécurité", "Elle évite d’afficher un écran inutile. Tout le code du site est déjà dans le navigateur : la vraie protection est dans l’API."), 8)
S.section("Projet Souqly · étape 5", project("Reliez votre site à votre API.", ["Déclarez les routes, avec une mise en page commune et une page d’erreur.", "Placez recherche, tri et page dans l’adresse.", "Chargez produits et fiches avec TanStack Query et votre fonction <code>lire</code>.", "Traitez les quatre écrans : attente, erreur, vide, contenu."],
    "vous coupez l’API : chaque page affiche un message clair, puis repart toute seule."), tag="Projet")
S.section("L’essentiel", ul(["Ce que l’on partage va dans l’adresse.", "Une donnée du serveur est une copie : on la met en cache, on l’invalide.", "Attente, erreur, vide, contenu : quatre écrans.", "Protéger une route améliore l’écran, pas la sécurité."]), tag="Résumé")

QUIZ = [
    ("Quel est le type de id dans useParams() ?", ["number ou undefined", "string ou undefined", "any", "Produit"], 1, "L’adresse est du texte ; il faut vérifier et convertir."),
    ("À quoi sert la queryKey ?", ["À chiffrer la requête", "À identifier la donnée dans le cache", "À donner l’ordre des requêtes à lancer", "À authentifier"], 1, "Deux composants avec la même clé partagent la même donnée et la même requête."),
    ("Après une commande réussie, comment afficher le nouveau stock ?", ["Recharger toute la page", "Invalider la requête du produit", "Retirer 1 à la main partout", "Attendre 30 secondes"], 1, "L’invalidation recharge la donnée depuis le serveur, seule source de vérité."),
    ("fetch reçoit une réponse 500. Que se passe-t-il ?", ["La promesse est rejetée avec le code 500", "La promesse réussit, avec r.ok à false", "Le navigateur réessaie", "La page est rechargée"], 1, "fetch ne rejette que les échecs du réseau : il faut tester r.ok."),
    ("Pourquoi utiliser Link plutôt que a pour une page du site ?", ["Pour la couleur", "Pour ne pas recharger l’application ni perdre son état", "Parce que a est obsolète", "Pour que le lien puisse s’ouvrir dans un nouvel onglet"], 1, "Link change l’adresse et l’écran sans recharger la page."),
    ("Une route protégée côté React suffit-elle à protéger des données ?", ["Oui", "Non, l’API doit vérifier les droits", "Oui, si le contexte connaît le client", "Seulement en HTTPS"], 1, "Le visiteur peut appeler l’API directement."),
]
