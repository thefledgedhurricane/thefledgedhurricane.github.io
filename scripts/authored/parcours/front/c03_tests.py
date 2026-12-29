"""Front-end avancé · 3 : tests."""
from fk import *

SITE = {"serveur.mjs": '''import http from "node:http";
const page = `<!doctype html><html lang="fr"><title>Souqly</title><h1>Vase bleu</h1><button id="a">Ajouter au panier</button><p role="status"></p><a href="/panier">Panier (<span id="n">0</span>)</a>
<script>let n=+(localStorage.n??0);const v=()=>document.getElementById("n").textContent=n;v();a.onclick=()=>setTimeout(()=>{localStorage.n=++n;v();document.querySelector("[role=status]").textContent="Vase ajouté"},300)</script>`;
const panier = `<!doctype html><html lang="fr"><title>Panier</title><h1>Panier</h1><p id="t"></p><script>t.textContent="Total : "+(localStorage.n??0)*90+" MAD"</script>`;
http.createServer((q, r) => { r.setHeader("content-type", "text/html; charset=utf-8"); r.end(q.url === "/panier" ? panier : page); }).listen(48931, "127.0.0.1");
''', "playwright.config.mjs": 'export default { testDir: ".", testMatch: "*.spec.mjs", reporter: "list", workers: 1, use: { baseURL: "http://127.0.0.1:48931", channel: "chrome" } };\n'}
E2E = '''import { expect, test } from "@playwright/test";

test("ajouter un vase au panier", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Ajouter au panier" }).click();
  await expect(page.getByRole("status")).toHaveText("Vase ajouté");         // attend jusqu'à 5 s
  await page.getByRole("link", { name: "Panier (1)" }).click();
  await expect(page.getByText("Total : 90 MAD")).toBeVisible();
});

test("le panier reste après un rechargement", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Ajouter au panier" }).click();
  await expect(page.getByRole("status")).not.toBeEmpty();
  await page.reload();
  await expect(page.getByRole("link", { name: "Panier (1)" })).toBeVisible();
});
'''
S = Session("front-end-avance", "c03-tester-l-interface", "Tester l’interface, à tous les étages",
            "Fausse API avec MSW, parcours Playwright, Storybook et régression visuelle", part="Structurer")

S.section("Cent pour cent de couverture, et pourtant",
    lead("Tous les tests sont verts. Le bouton « Payer » est caché derrière la bannière de cookies. Aucun test ne regardait la page comme un client. Chaque étage voit des défauts différents.")
    + tbl(["Étage", "Voit", "Ne voit pas"], [["types", "une propriété oubliée", "une mauvaise règle"], ["fonction", "un mauvais calcul", "un mauvais branchement"], ["composant (Testing Library)", "ce que lit et fait l’utilisateur", "le style, le vrai navigateur"], ["parcours (Playwright)", "l’ensemble, dans un navigateur", "les cas rares, trop nombreux"], ["image (Chromatic, captures)", "un bouton caché, une couleur", "le sens"]])
    + goals(["simuler le réseau au bon endroit ;", "écrire des parcours qui ne clignotent pas ;", "documenter les états d’un composant ;", "choisir quoi ne pas tester."]))

S.chapter("Le réseau, en faux", "Mock Service Worker")
S.section("Trois réponses, un composant", vitest("""
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { delay, http, HttpResponse } from "msw";
import { setupServer } from "msw/node";
import { afterAll, afterEach, beforeAll, expect, test } from "vitest";
import { Stock } from "./Stock";

const serveur = setupServer(http.get("http://localhost/api/stock/2", () => HttpResponse.json({ stock: 12 })));
beforeAll(() => serveur.listen({ onUnhandledRequest: "error" }));        // une demande imprévue fait échouer
afterEach(() => { serveur.resetHandlers(); document.body.innerHTML = ""; });
afterAll(() => serveur.close());

test("affiche le stock", async () => {
  render(<Stock id={2} />);
  expect(await screen.findByText("12 en stock")).toBeDefined();
});
test("propose de réessayer après une panne", async () => {
  serveur.use(http.get("http://localhost/api/stock/2", () => new HttpResponse(null, { status: 503 }), { once: true }));
  render(<Stock id={2} />);
  await userEvent.click(await screen.findByRole("button", { name: "Réessayer" }));
  expect(await screen.findByText("12 en stock")).toBeDefined();
});
test("dit quand il n’y en a plus", async () => {
  serveur.use(http.get("http://localhost/api/stock/2", async () => { await delay(20); return HttpResponse.json({ stock: 0 }); }));
  render(<Stock id={2} />);
  expect(await screen.findByText("Épuisé")).toBeDefined();
});
""", "stock.test.tsx", files={"Stock.tsx": 'import * as React from "react";\nexport function Stock({ id }: { id: number }) {\n  const [e, setE] = React.useState<number | "erreur" | null>(null); const [n, setN] = React.useState(0);\n  React.useEffect(() => { let vif = true; setE(null); fetch(`http://localhost/api/stock/${id}`).then((r) => { if (!r.ok) throw 0; return r.json(); }).then((d) => vif && setE(d.stock), () => vif && setE("erreur")); return () => { vif = false; }; }, [id, n]);\n  if (e === null) return <p>…</p>;\n  if (e === "erreur") return <button onClick={() => setN(n + 1)}>Réessayer</button>;\n  return <p>{e ? `${e} en stock` : "Épuisé"}</p>;\n}\n'})
    + co("key", "Couper au réseau, pas dans votre code", "Remplacer <code>fetch</code> ou votre module <code>api.ts</code> ne teste plus ce module. MSW répond comme un serveur : tout votre code s’exécute. Les mêmes réponses servent aussi dans le navigateur et dans Storybook."))

S.chapter("Un vrai navigateur", "Playwright")
S.section("Deux parcours", fichier(E2E, "achat.spec.js", size="xs") + shell("""
node serveur.mjs & s=$!; sleep 1
timeout 40 playwright test 2>&1 </dev/null | grep -E '✓|✘|passed|failed' | sed -E 's/ ?\\([0-9.]+m?s\\)//; s/^ +//'
kill $s
""", "terminal.sh", files={**SITE, "achat.spec.mjs": E2E}, montre="npx playwright test"))
S.section("Pourquoi un test clignote", tbl(["Cause", "Remède"], [["attente fixe", "une assertion qui réessaie"], ["données partagées entre tests", "chaque test crée les siennes"], ["heure ou hasard", "<code>page.clock</code>, une graine fixée"], ["animation en cours", "mouvement réduit dans les tests"], ["service extérieur", "le simuler avec <code>page.route</code>"], ["ordre des tests", "aucun ne dépend d’un autre"]]) + co("tip", "La trace", "Avec <code>trace: \"on-first-retry\"</code>, un échec de la CI se rejoue image par image, réseau et console compris. Et <code>npx playwright codegen</code> écrit un premier jet pendant que vous cliquez."))
S.section("Se connecter une seule fois", fichier("""
// auth.setup.ts : joué avant les autres
setup("connexion", async ({ page }) => {
  await page.goto("/connexion");
  await page.getByLabel("Email").fill("test@souqly.example");
  await page.getByLabel("Mot de passe").fill(process.env.MOT_DE_PASSE_TEST!);
  await page.getByRole("button", { name: "Entrer" }).click();
  await page.waitForURL("/compte");
  await page.context().storageState({ path: ".auth/client.json" });       // hors de Git
});
""", "auth.setup.ts", size="xs"))

S.chapter("Montrer et comparer", "Storybook et images")
S.section("Une histoire par état", fichier("""
import type { Meta, StoryObj } from "@storybook/react-vite";
import { expect } from "storybook/test";
import { Bouton } from "./Bouton";

const meta = { component: Bouton, args: { children: "Payer" } } satisfies Meta<typeof Bouton>;
export default meta;
type Histoire = StoryObj<typeof meta>;

export const Principal: Histoire = {};
export const EnCours: Histoire = { args: { enCours: true }, play: async ({ canvas }) => expect(canvas.getByRole("button")).toBeDisabled() };
export const TexteTresLong: Histoire = { args: { children: "Confirmer la commande et payer à la livraison" } };
""", "Bouton.stories.tsx", size="xs") + tbl(["Une histoire sert à", ""], [["développer un état rare sans le provoquer", "erreur, liste vide, texte arabe"], ["documenter", "le designer voit le vrai composant"], ["tester", "<code>play</code>, règles d’accessibilité"], ["comparer des images", "Chromatic, ou <code>toHaveScreenshot()</code>"]]) + co("warn", "Des images fragiles", "Polices et lissage changent d’un système à l’autre. Prenez les images de référence dans le même conteneur que la CI. Une différence n’est pas une faute : quelqu’un doit regarder.") + caption("Storybook n’a pas été lancé pour ce cours. Les tests Vitest et Playwright l’ont été."))
S.section("Ce que l’on ne teste pas", corr(["Une bibliothèque : ses auteurs l’ont fait.", "Le détail interne : nom d’un état, nombre de rendus.", "Une copie du HTML entier (<i>snapshot</i>) : tout le monde accepte la différence sans lire.", "Un pourcentage de couverture comme but. Demandez plutôt : « si je casse cette ligne, qui le voit ? »"]))

S.vote("Le bon étage", "« Un code promo expiré affiche un message et ne change pas le total. »", ["Playwright", "Un test de composant avec une fausse API", "Une image", "Un test de charge"], "B", "L’état est rare et difficile à créer dans un vrai système, facile avec une réponse simulée.")
S.exercise(1, "Que cherche ce test ?", "<p><code>expect(wrapper.state(\"ouvert\")).toBe(true)</code>. Qu’est-ce qui ne va pas ? Réécrivez.</p>", fichier("""
await user.click(screen.getByRole("button", { name: "Menu" }));
expect(screen.getByRole("navigation", { name: "Principal" })).toBeVisible();
""", "menu.test.tsx", size="sm") + "<p>L’ancien test passe même si le menu ne s’affiche pas, et casse si l’on renomme l’état.</p>", 5)
S.exercise(2, "Le temps qui passe", "<p>« Il reste 2 heures pour profiter de l’offre. » Comment tester sans attendre ?</p>", js("""
import { mock } from "node:test";
const reste = (fin) => { const m = Math.max(0, Math.round((fin - Date.now()) / 60000)); return m ? `Il reste ${Math.floor(m / 60)} h ${m % 60} min` : "Offre terminée"; };

mock.timers.enable({ apis: ["Date"], now: new Date("2026-12-29T10:00:00Z") });
const fin = new Date("2026-12-29T12:00:00Z");
console.log(reste(fin)); mock.timers.setTime(new Date("2026-12-29T11:45:00Z").getTime());
console.log(reste(fin)); mock.timers.setTime(new Date("2026-12-29T13:00:00Z").getTime());
console.log(reste(fin));
""", "horloge.js") + "<p>Vitest a <code>vi.useFakeTimers()</code>, Playwright <code>page.clock</code>.</p>", 8)
S.exercise(3, "Trop lent", "<p>140 parcours Playwright, 38 minutes. Personne n’attend plus la CI. Que proposer ?</p>", corr(["Garder les parcours qui rapportent ou qui coûtent : achat, connexion, publication.", "Descendre les règles et les cas d’erreur en tests de composant.", "Lancer en parallèle sur plusieurs machines : <code>--shard=1/4</code>.", "À chaque pull request : dix parcours. La nuit : le reste."]), 6)
S.section("Projet Souqly · étape 3", project("Donnez-vous confiance.", ["Simulez votre API avec MSW : succès, vide, panne, lenteur.", "Écrivez cinq parcours Playwright.", "Racontez chaque état du bouton et de la carte dans Storybook.", "Cassez dix choses au hasard et comptez celles que les tests voient."],
    "au moins huit pannes sur dix sont vues, en moins de cinq minutes."), tag="Projet")
S.section("L’essentiel", ul(["Chaque étage voit des défauts différents.", "On simule le réseau, pas son propre code.", "Une assertion attend, une pause parie.", "On teste ce que le client voit, pas la mécanique."]), tag="Résumé")

QUIZ = [
    ("Où MSW intervient-il ?", ["Dans vos composants", "Au niveau du réseau", "Dans la base", "Dans le CSS"], 1, "Tout votre code d’appel s’exécute vraiment."),
    ("Quel remède à un test qui clignote ?", ["Une pause plus longue", "Une assertion qui réessaie jusqu’à une limite", "Le relancer trois fois", "Une assertion moins précise sur le texte affiché"], 1, "On attend l’état voulu, pas une durée."),
    ("Que vérifier dans un test de composant ?", ["Le nom des variables", "Ce que voit et peut faire l’utilisateur", "Le nombre de rendus", "L’état interne et les fonctions appelées"], 1, "Le test résiste alors aux réécritures."),
    ("Pourquoi créer des données dans chaque test ?", ["Pour remplir la base", "Pour que l’ordre des tests n’ait pas d’importance", "Pour aller plus lentement", "Pour que chaque test profite des données du précédent"], 1, "Des tests indépendants peuvent aussi tourner en parallèle."),
    ("À quoi sert une histoire Storybook « liste vide » ?", ["À mesurer combien de clients voient une liste vide", "À voir et vérifier un état rare sans le provoquer", "À remplacer l’API", "À publier le site"], 1, "Les états rares sont souvent oubliés."),
    ("Que prouve une couverture de 100 % ?", ["Que toutes les valeurs possibles sont testées", "Seulement que chaque ligne a été exécutée", "Que les clients sont contents", "Que le code est rapide"], 1, "Une ligne exécutée n’est pas une ligne vérifiée."),
]
