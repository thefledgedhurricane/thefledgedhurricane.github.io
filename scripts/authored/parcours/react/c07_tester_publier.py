"""React et TypeScript · 7 : tester, optimiser, publier."""
from wk import *


def vitest(src, name, files=None, size="xs"):
    """Tests d’interface lancés par Vitest ; les durées sont retirées."""
    run = ("import { spawnSync } from 'node:child_process'; import { writeFileSync } from 'node:fs';\n"
           "writeFileSync('./vitest.config.mjs', \"export default { test: { environment: 'jsdom', globals: true, reporters: ['verbose'] } };\");\n"
           "const r = spawnSync('node', ['../node_modules/vitest/vitest.mjs', 'run', '--root', '.'], { encoding: 'utf8', env: { ...process.env, NO_COLOR: '1', CI: '1' } });\n"
           "const l = (r.stdout + '\\n' + r.stderr).split('\\n').filter((x) => /^\\s*(✓|×|→|Tests |AssertionError|TestingLibrary)/.test(x)).map((x) => x.replace(/ \\d+ms$/, '').trim()); if (!l.length) { console.error(r.stdout, r.stderr); process.exit(3); } console.log([...new Set(l)].join('\\n'));")
    return js(src, name, size=size, files=files, run=run, lang="tsx")


PANIER = """import { useState } from "react";
export function Panier({ prix, onCommander }: { prix: number; onCommander: (q: number) => Promise<void> }) {
  const [q, setQ] = useState(1); const [msg, setMsg] = useState("");
  return (
    <section aria-label="Panier">
      <label>Quantité <input type="number" value={q} onChange={(e) => setQ(Number(e.target.value))} /></label>
      <p>Total : {q * prix} DH</p>
      <button onClick={() => onCommander(q).then(() => setMsg("Commande envoyée"), (e) => setMsg(e.message))}>Commander</button>
      {msg && <p role="status">{msg}</p>}
    </section>
  );
}
"""

S = Session("react-typescript", "c07-tester-optimiser-publier", "Tester, optimiser et publier",
            "Tests d’interface, mesures de vitesse, chargement par morceaux et mise en ligne", part="Une application complète")

S.section("La dernière ligne droite",
    lead("Votre boutique marche. Reste à savoir si elle marchera encore après la prochaine modification, sur un téléphone moyen, avec un réseau lent.")
    + goals(["écrire des tests qui ressemblent à un visiteur ;", "trouver ce qui ralentit avant d’optimiser ;", "charger le code par morceaux ;", "publier le site et le relier à l’API."]))

S.chapter("Tester l’interface", "Comme un visiteur, pas comme un développeur")
S.section("Un test avec Testing Library", vitest("""
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test, vi } from "vitest";
import { Panier } from "./Panier.tsx";

test("le total suit la quantité", async () => {
  render(<Panier prix={60} onCommander={vi.fn()} />);
  const champ = screen.getByRole("spinbutton", { name: "Quantité" });
  await userEvent.clear(champ);
  await userEvent.type(champ, "3");
  expect(screen.getByText("Total : 180 DH")).toBeTruthy();
});

test("un stock épuisé est expliqué", async () => {
  const onCommander = vi.fn().mockRejectedValue(new Error("Stock insuffisant"));
  render(<Panier prix={60} onCommander={onCommander} />);
  await userEvent.click(screen.getByRole("button", { name: "Commander" }));
  expect((await screen.findByRole("status")).textContent).toBe("Stock insuffisant");
  expect(onCommander).toHaveBeenCalledWith(1);
});
""", "Panier.test.tsx", files={"Panier.tsx": PANIER}) + co("key", "Chercher par rôle et par nom", "<code>getByRole(\"button\", { name: \"Commander\" })</code> trouve ce que voit le visiteur. Si le test ne trouve pas le bouton, un lecteur d’écran ne le trouvera pas non plus."))
S.section("Ce que l’on teste, et avec quoi", tbl(["Niveau", "Outil", "Combien"], [["fonctions et réducteurs", "Vitest", "beaucoup"], ["composants, avec une fausse API", "Testing Library, MSW", "les écrans importants"], ["parcours complet dans un vrai navigateur", "Playwright", "trois à dix : acheter, se connecter, publier"]]) + tbl(["Requête", "Rend", "Usage"], [["<code>getBy…</code>", "l’élément, ou une erreur", "il doit être là"], ["<code>queryBy…</code>", "l’élément, ou <code>null</code>", "vérifier une absence"], ["<code>findBy…</code>", "une promesse", "il va apparaître"]]) + co("warn", "Ne testez pas l’état interne", "Un test qui regarde <code>useState</code> casse à chaque réécriture, sans qu’un visiteur voie la différence."))
S.section("Un parcours avec Playwright", code("""
import { expect, test } from "@playwright/test";

test("acheter un bol", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("searchbox").fill("bol");
  await page.getByRole("link", { name: "Bol bleu de Fès" }).click();
  await page.getByRole("button", { name: "Ajouter au panier" }).click();
  await page.getByRole("link", { name: /Panier/ }).click();
  await expect(page.getByText("60 DH")).toBeVisible();
});
""", "acheter.spec.ts", lang="ts") + caption("À lancer contre votre vrai site de test, avec npx playwright test. Cet exemple dépend de vos pages et n’a pas été exécuté ici."))

S.chapter("Aller plus vite", "Mesurer d’abord")
S.section("Ce que ressent le visiteur", tbl(["Mesure", "Question", "Bon"], [["LCP", "quand voit-on le contenu principal ?", "2,5 s ou moins"], ["INP", "la page réagit-elle vite au clic ?", "200 ms ou moins"], ["CLS", "le texte saute-t-il pendant le chargement ?", "0,1 ou moins"]]) + tbl(["Cause fréquente", "Remède"], [["une photo de 4 Mo", "AVIF ou WebP, à la bonne taille, <code>loading=\"lazy\"</code> sous l’écran"], ["une image sans dimensions", "<code>width</code> et <code>height</code>, toujours"], ["trop de JavaScript", "charger chaque page à la demande"], ["des requêtes en chaîne", "les lancer ensemble, ou une seule route d’API"]]) + co("key", "Les images d’abord", "Sur une boutique, elles pèsent souvent plus que tout le code. Mesurez avec Lighthouse, en simulant un téléphone et un réseau lent."))
S.section("Pourquoi ce composant se redessine-t-il ?", composant("""
import { memo, useState } from "react";
const compte = { liste: 0, memo: 0 };
export const bilan = () => `Liste : ${compte.liste} rendus, ListeMemo : ${compte.memo}`;

function Liste({ noms }: { noms: string[] }) { compte.liste++; return <p>{noms.length}</p>; }
const ListeMemo = memo(function ({ noms }: { noms: string[] }) { compte.memo++; return <p>{noms.length}</p>; });

const NOMS = ["Bol", "Sac"];
export function Page() {
  const [texte, setTexte] = useState("");
  return (
    <>
      <input aria-label="Note" value={texte} onChange={(e) => setTexte(e.target.value)} />
      <Liste noms={NOMS} />
      <ListeMemo noms={NOMS} />
    </>
  );
}
""", "rendus.tsx", "render(<Page />); await user.type(screen.getByLabelText('Note'), 'bonjour'); console.log(bilan());") + co("key", "Un rendu n’est pas un problème en soi", "Pour deux lignes, 8 rendus ne coûtent rien. <code>memo</code> devient utile pour une longue liste, et seulement si ses props gardent la même référence. Ouvrez le Profiler de React avant d’en ajouter.") + co("tip", "React Compiler", "Cet outil ajoute la mémorisation pendant la construction. Avec lui, <code>memo</code>, <code>useMemo</code> et <code>useCallback</code> écrits à la main deviennent rares, à condition de respecter les règles de React."))
S.section("Trois remèdes simples, avant memo", tbl(["Remède", "Exemple"], [["descendre l’état", "le texte de recherche vit dans <code>Recherche</code>, pas dans <code>App</code>"], ["passer par <code>children</code>", "le cadre se redessine, pas son contenu"], ["afficher moins", "20 produits par page, ou une liste virtuelle"]]))
S.section("Charger par morceaux", composant("""
import { lazy, Suspense, useState } from "react";

// l'espace artisan, avec ses graphiques, n'est téléchargé que si on l'ouvre
const EspaceArtisan = lazy(() => import("./EspaceArtisan.tsx"));

export function App() {
  const [ouvert, setOuvert] = useState(false);
  return ouvert
    ? <Suspense fallback={<p>Chargement de l’espace…</p>}><EspaceArtisan /></Suspense>
    : <button onClick={() => setOuvert(true)}>Espace artisan</button>;
}
""", "App.tsx", "render(<App />); console.log('avant   :', html()); act(() => { screen.getByRole('button').click(); }); console.log('pendant :', html()); await attendre(300); console.log('après   :', html());", files={"EspaceArtisan.tsx": "export default function EspaceArtisan() { return <h1>Mes ventes</h1>; }\n"}) + co("tip", "Couper par page", "C’est le découpage le plus rentable. React Router le fait avec la propriété <code>lazy</code> d’une route."))

S.chapter("Publier", "Un site et son API, à la même adresse")
S.section("Construire", code("""
npm run build        # tsc -b && vite build
npm run preview      # essayer la version finale

dist/
  index.html                    court, jamais gardé longtemps
  assets/index-B7kq2x.js        nom unique : gardé un an
  assets/index-D91mZa.css
""", "terminal", lang="bash") + tbl(["Fichier", "Cache-Control"], [["<code>index.html</code>", "<code>no-cache</code> : vérifié à chaque visite"], ["<code>assets/*</code>", "<code>public, max-age=31536000, immutable</code>"]]) + co("warn", "Rien de secret dans VITE_", "Une variable <code>VITE_CLE</code> est copiée dans le JavaScript public. L’adresse de l’API, oui. Une clé de paiement, jamais."))
S.section("Une seule adresse", boxes([("Navigateur", "souqly.ma"), ("Serveur web", "HTTPS", AMBER), ("dist/", "le site"), ("API", "/api"), ("PostgreSQL", "privée", GREEN)], label="Architecture en production") + code("""
souqly.ma {
	handle /api/* {
		reverse_proxy api:3000
	}
	handle {
		root * /srv/dist
		try_files {path} /index.html
		file_server
	}
}
""", "Caddyfile", lang="text") + tbl(["Choix", "Évite"], [["le site et l’API sur la même origine", "CORS et cookies refusés"], ["<code>try_files … /index.html</code>", "une page 404 quand on recharge <code>/produits/5</code>"], ["la base sans port public", "les attaques directes"]]) + caption("Caddy obtient et renouvelle seul le certificat HTTPS. nginx convient aussi, avec un peu plus de réglages."), tag="Animé")
S.section("Et Next.js ?", tbl(["Besoin", "React avec Vite", "Next.js ou React Router en mode framework"], [["une administration, un outil après connexion", "très bien", "possible"], ["des pages publiques à référencer", "le contenu arrive après le JavaScript", "la page arrive déjà remplie"], ["une API séparée, déjà écrite", "simple", "s’y ajoute"], ["l’hébergement", "des fichiers", "souvent un serveur Node.js"]]) + co("key", "Pour Souqly", "Une boutique vit des moteurs de recherche et des liens partagés : le rendu sur le serveur serait l’étape suivante. Tout ce que vous avez appris reste valable, car ces outils utilisent les mêmes composants."))

S.vote("Pourquoi cette 404 ?", "Le site marche depuis l’accueil. Recharger /produits/5 donne une 404 du serveur. Pourquoi ?", ["Le produit 5 n’existe pas", "Le serveur cherche un fichier /produits/5, qui n’existe pas", "L’API est arrêtée", "Le cache est plein"], "B", "Cette adresse n’existe que dans le routeur de React. Le serveur doit rendre index.html pour toute adresse inconnue.")
S.exercise(1, "Améliorer un test", "<p>Ce test est fragile. Réécrivez ses trois dernières lignes.</p>" + code("""
const { container } = render(<Panier prix={60} onCommander={f} />);
container.querySelector(".btn-primary > span")!.click();
await new Promise((r) => setTimeout(r, 500));
expect(container.querySelectorAll("p")[1].innerHTML).toBe("Commande envoyée");
""", "fragile.test.tsx", lang="tsx"), vitest("""
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test } from "vitest";
import { Panier } from "./Panier.tsx";

test("confirme la commande", async () => {
  render(<Panier prix={60} onCommander={async () => {}} />);
  await userEvent.click(screen.getByRole("button", { name: "Commander" }));
  expect((await screen.findByRole("status")).textContent).toBe("Commande envoyée");
});
""", "solide.test.tsx", files={"Panier.tsx": PANIER}) + co("key", "Trois progrès", "Le test ne dépend plus des classes CSS, attend l’apparition du message plutôt qu’un délai fixe, et ne compte plus les paragraphes."), 8)
S.exercise(2, "Diagnostiquer une page lente", "<p>Lighthouse mesure un LCP de 6,1 s sur la page d’accueil. L’image principale pèse 3,2 Mo, le JavaScript 180 Ko, et le réseau simulé est à 1,6 Mbit/s. Par quoi commencez-vous ?</p>", corr(["À 1,6 Mbit/s, soit 0,2 Mo/s, une image de 3,2 Mo demande environ 16 s à elle seule.", "Le JavaScript demande environ 0,9 s : ce n’est pas la priorité.", "Redimensionner l’image à sa taille d’affichage et l’enregistrer en AVIF ou WebP : souvent moins de 150 Ko, donc moins d’une seconde.", "Ne pas mettre <code>loading=\"lazy\"</code> sur cette image, mais <code>fetchPriority=\"high\"</code>.", "Remarque : le LCP mesuré est plus court que 16 s, il porte donc sans doute sur un autre élément, comme le titre. On le vérifie dans le rapport."], "l’image d’abord, puis une nouvelle mesure"), 8)
S.exercise(3, "La liste de mise en ligne", "<p>Écrivez les vérifications avant d’annoncer votre site, côté navigateur.</p>", corr(["<code>tsc -b</code>, les tests et la construction passent dans l’intégration continue.", "Recharger une page profonde fonctionne.", "Le parcours d’achat réussit au téléphone et au clavier.", "Une coupure du réseau donne un message, pas un écran blanc : <code>errorElement</code> est en place.", "Chaque page a un <code>&lt;title&gt;</code>, une description et une image de partage.", "Aucun secret dans <code>dist/</code> : cherchez-y vos clés.", "Les erreurs du navigateur sont envoyées à un service de suivi."], animate=False), 6)
S.section("Projet Souqly · dernière étape", project("Votre boutique est en ligne, de bout en bout.", ["Testez le panier, la connexion et l’achat.", "Mesurez trois pages avec Lighthouse, corrigez la plus lente.", "Publiez le site et l’API sous une même adresse, avec HTTPS.", "Écrivez un README : captures, schéma de la base, lien, choix expliqués."],
    "quelqu’un achète un tajine depuis son téléphone, et l’artisan voit la vente dans son espace."), tag="Projet")
S.section("L’essentiel", ul(["Tester ce que voit le visiteur, par rôle et par nom.", "Mesurer, corriger la plus grosse cause, mesurer encore.", "Une page, un morceau de code.", "Tout ce qui est dans <code>dist/</code> est public."]), tag="Résumé")

QUIZ = [
    ("Quelle requête préférer dans un test ?", ["querySelector(\"main > .panier button.btn\")", "getByRole(\"button\", { name: \"Commander\" })", "getElementsByTagName", "Le premier enfant du conteneur"], 1, "Elle décrit ce que voit le visiteur et vérifie l’accessibilité au passage."),
    ("Un message apparaît après une réponse du serveur. Quelle requête utiliser ?", ["getBy…", "queryBy…", "await findBy…", "setTimeout"], 2, "findBy attend que l’élément apparaisse, sans délai fixe."),
    ("Quand ajouter memo ?", ["Dès qu’un composant reçoit plus de deux props", "Après une mesure qui montre un rendu coûteux et répété", "Jamais", "Sur chaque bouton"], 1, "La mémorisation a un coût, et ne sert que si les props gardent la même référence."),
    ("Où va une variable VITE_CLE_SECRETE ?", ["Elle reste sur le serveur", "Dans le JavaScript public", "Dans un cookie", "Nulle part"], 1, "Tout visiteur peut la lire dans les fichiers du site."),
    ("Pourquoi garder assets/index-B7kq2x.js un an en cache ?", ["Le fichier ne change jamais de contenu : son nom change", "Le navigateur vérifie quand même à chaque visite", "Il est petit", "Il est secret"], 0, "Une nouvelle version a un nouveau nom, donné par index.html, qui n’est pas gardé."),
    ("Que mesure le LCP ?", ["Le poids de la page", "Le moment où le contenu principal est affiché", "Le moment où la page réagit au premier clic", "La vitesse du serveur seule"], 1, "Largest Contentful Paint : l’affichage du plus grand élément visible."),
]
