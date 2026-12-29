"""Next.js · 8 : tests, erreurs, sécurité."""
from fk import *

S = Session("nextjs-vercel", "c08-tests-et-qualite", "Tester, surveiller et durcir",
            "La bonne sorte de test, les erreurs de production et les en-têtes de sécurité", part="Mettre en ligne")

S.section("Vendredi, 17 h 50",
    lead("Le paiement est cassé depuis la livraison de 14 h. Un test de vingt lignes l’aurait vu. Mais lequel ? On ne teste pas tout : on teste <b>ce qui ferait mal</b>, au niveau le moins cher.")
    + tbl(["Niveau", "Teste", "Durée", "Combien"], [["types et lint", "fautes de frappe, oublis", "secondes", "tout"], ["unitaire (Vitest)", "règles de calcul", "millisecondes", "beaucoup"], ["intégration", "action et base réelle", "dixièmes de seconde", "les écritures"], ["bout en bout (Playwright)", "un parcours dans un navigateur", "secondes", "5 à 15 parcours"]])
    + goals(["séparer les règles de Next.js pour les tester ;", "écrire un parcours Playwright solide ;", "retrouver une erreur de production ;", "poser une politique de sécurité."]))

S.chapter("Tester", "Du calcul au parcours")
S.section("Les règles, sans Next.js", js("""
import { test } from "node:test";
import assert from "node:assert/strict";

// lib/panier.js : aucune dépendance à Next.js
export function total(lignes, code) {
  const somme = lignes.reduce((s, l) => s + l.centimes * l.quantite, 0);
  const remise = code === "RAMADAN" && somme >= 20_000 ? Math.round(somme * 0.1) : 0;
  return somme - remise + (somme - remise >= 50_000 ? 0 : 3_000);        // livraison offerte dès 500 MAD
}

const vase = { centimes: 9_000, quantite: 1 };
const cas = [
  ["un vase, livraison comprise", [vase], undefined, 12_000],
  ["code sous le minimum : ignoré", [vase], "RAMADAN", 12_000],
  ["la remise fait repasser sous 500 MAD", [{ centimes: 51_000, quantite: 1 }], "RAMADAN", 48_900],
];
let ok = 0;
for (const [nom, lignes, code, attendu] of cas) { assert.equal(total(lignes, code), attendu, nom); console.log("✔", nom); ok++; }
console.log(ok, "tests réussis");
""", "panier.test.js", size="xs") + co("key", "Le troisième cas vaut les deux autres", "Il teste une rencontre entre deux règles. C’est là que se cachent les vrais défauts, et c’est une question à poser au métier : la livraison doit-elle rester offerte ?"))
S.section("Un parcours complet", fichier("""
import { expect, test } from "@playwright/test";

test("un visiteur achète un vase", async ({ page }) => {
  await page.goto("/produits");
  await page.getByRole("link", { name: "Vase bleu" }).click();
  await page.getByRole("button", { name: "Ajouter au panier" }).click();
  await expect(page.getByRole("status")).toHaveText(/ajouté/i);           // attend tout seul

  await page.getByRole("link", { name: /Panier/ }).click();
  await expect(page.getByText("90,00 MAD")).toBeVisible();
});
""", "e2e/achat.spec.ts", size="sm") + fichier("""
export default defineConfig({
  webServer: { command: "npm run build && npm start", url: "http://localhost:3000", reuseExistingServer: !process.env.CI },
  use: { baseURL: "http://localhost:3000", trace: "on-first-retry" },
  projects: [{ name: "ordinateur", use: devices["Desktop Chrome"] }, { name: "téléphone", use: devices["Pixel 7"] }],
});
""", "playwright.config.ts", size="xs") + tbl(["À éviter", "À faire"], [["<code>page.locator(\".btn-3\")</code>", "<code>getByRole(\"button\", { name })</code>"], ["<code>waitForTimeout(3000)</code>", "<code>await expect(…).toBeVisible()</code>"], ["un test qui dépend du précédent", "chaque test prépare ses données"]]) + caption("Playwright n’a pas été lancé pour ce cours. Tester la version construite, pas <code>next dev</code> : le cache y est différent."))
S.section("Une action avec une vraie base", tbl(["Quoi", "Comment"], [["la base", "PostgreSQL dans un conteneur, ou PGlite"], ["retour à zéro", "une transaction annulée à la fin de chaque test"], ["la session", "remplacer <code>exigerSession</code>, pas les cookies"], ["l’email", "un faux service qui garde les messages"]]) + co("info", "Composants serveur asynchrones", "Vitest les teste mal : préférez un parcours Playwright. Testez en unitaire les fonctions et les composants client."))

S.chapter("Surveiller", "Voir ce que vivent les clients")
S.section("Attraper les erreurs", nxt("""
import type { Instrumentation } from "next";

export const onRequestError: Instrumentation.onRequestError = async (erreur, demande, contexte) => {
  const e = erreur as Error & { digest?: string };
  console.log(JSON.stringify({ message: e.message, digest: Boolean(e.digest), adresse: demande.path, route: contexte.routePath, type: contexte.routeType }));
  // en vrai : Sentry.captureRequestError(erreur, demande, contexte)
};
""", "instrumentation.ts", ["/commandes/12"], files={"app/commandes/[id]/page.tsx": 'export default async function P({ params }: { params: Promise<{ id: string }> }) { await params; throw new Error("connexion refusée par la base"); }',
    "app/commandes/[id]/error.tsx": '"use client";\nexport default function E() { return <p>Les commandes ne s’affichent pas.</p>; }'}, max=120) + co("key", "Le visiteur ne voit pas le message", "La cause, « connexion refusée par la base », reste dans votre journal. Il reçoit un code, <code>digest</code>, qui relie les deux."))
S.section("Des en-têtes de sécurité", nxt("""
import { NextResponse, type NextRequest } from "next/server";

export function proxy(demande: NextRequest) {
  const jeton = Buffer.from(crypto.randomUUID()).toString("base64");       // nouveau à chaque page
  const csp = [
    "default-src 'self'", `script-src 'self' 'nonce-${jeton}' 'strict-dynamic'`, "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data: https://photos.souqly.example", "object-src 'none'", "base-uri 'self'", "form-action 'self'", "frame-ancestors 'none'",
  ].join("; ");
  const h = new Headers(demande.headers);
  h.set("content-security-policy", csp);                      // Next.js y lit le jeton pour ses scripts
  const r = NextResponse.next({ request: { headers: h } });
  r.headers.set("content-security-policy", csp);
  r.headers.set("referrer-policy", "strict-origin-when-cross-origin");
  return r;
}
""", "proxy.ts", [{"p": "/", "muet": 1}], files={"app/page.tsx": 'import { connection } from "next/server";\nexport default async function P() { await connection(); return <p>x</p>; }'}, entetes=["content-security-policy", "referrer-policy"]) + co("warn", "Commencez par observer", "Envoyez d’abord <code>Content-Security-Policy-Report-Only</code> : rien n’est bloqué, tout est signalé. Et ce jeton oblige à calculer chaque page à la demande : pour un site fixe, préférez des empreintes."))

S.chapter("Avant d’ouvrir", "La dernière relecture")
S.section("La liste", corr(["<code>tsc</code>, lint, tests et build passent dans la CI.", "Chaque page fixe l’est vraiment : relire le tableau.", "Le JavaScript envoyé est pesé, avec l’analyseur de Next.js (<i>Bundle Analyzer</i>).", "Pages 404 et 500 dessinées.", "Aucun secret dans une variable <code>NEXT_PUBLIC_</code>.", "Une erreur provoquée arrive bien dans l’outil de suivi.", "Le parcours d’achat marche sur un vrai téléphone modeste."]))

S.vote("Quel test ?", "« La livraison est offerte à partir de 500 MAD, après remise. »", ["Un parcours Playwright complet", "Un test unitaire de la fonction total", "Une capture d’écran", "Aucun"], "B", "C’est une règle de calcul : on en teste vingt cas en une fraction de seconde.")
S.exercise(1, "Le test fragile", "<p>Il échoue une fois sur dix. Pourquoi ?</p>" + fichier("""
await page.click(".btn-primary");
await page.waitForTimeout(1000);
expect(await page.textContent("#total")).toBe("90,00 MAD");
""", "total.spec.ts", size="sm"), corr(["Une seconde suffit… sauf quand le serveur est lent.", "<code>.btn-primary</code> peut désigner un autre bouton demain.", "Écrire <code>await expect(page.getByTestId(\"total\")).toHaveText(\"90,00 MAD\")</code>, qui réessaie jusqu’à la limite.", "Ne pas « corriger » en relançant : un test instable finit ignoré."]), 6)
S.exercise(2, "Choisir cinq parcours", "<p>Vous n’avez droit qu’à cinq tests de bout en bout. Lesquels, pour Souqly ?</p>", corr(["Acheter, du catalogue à la confirmation.", "S’inscrire, puis se connecter.", "Un artisan publie, le produit apparaît.", "Un paiement refusé laisse le panier intact.", "Un client ne peut pas ouvrir la commande d’un autre."]), 5)
S.exercise(3, "Secret public", "<p><code>NEXT_PUBLIC_STRIPE_SECRET=sk_live_…</code>. Que se passe-t-il, et que faire ?</p>", corr(["Tout ce qui commence par <code>NEXT_PUBLIC_</code> est copié dans le JavaScript, lisible par tous.", "Changer la clé <b>maintenant</b>, puis renommer la variable.", "Vérifier les opérations faites avec l’ancienne clé.", "Ajouter une recherche de secrets dans la CI."]), 5)
S.section("Projet Souqly · étape 8", project("Prouvez que Souqly tient.", ["Isolez et testez le calcul du total.", "Écrivez vos cinq parcours Playwright.", "Branchez un suivi d’erreurs et provoquez-en une.", "Ajoutez une politique de sécurité en mode observation."],
    "casser volontairement le bouton « Payer » fait échouer la CI avant la livraison."), tag="Projet")
S.section("L’essentiel", ul(["Le test le moins cher qui attrape le défaut.", "Des sélecteurs par rôle et nom, jamais d’attente fixe.", "Le client voit un code, l’équipe voit la cause.", "<code>NEXT_PUBLIC_</code> veut dire public."]), tag="Résumé")

QUIZ = [
    ("Que devient une variable NEXT_PUBLIC_ ?", ["Elle est chiffrée", "Elle est copiée dans le JavaScript du navigateur", "Elle reste sur le serveur", "Elle est lue par le serveur à chaque demande"], 1, "Aucun secret ne doit y figurer."),
    ("Comment choisir un bouton dans Playwright ?", ["Par sa classe CSS", "Par son rôle et son nom", "Par sa position", "Par sa couleur"], 1, "Le test survit aux changements de style et vérifie le nom accessible."),
    ("Que faire d’un test qui échoue une fois sur dix ?", ["Le relancer jusqu’au succès", "Trouver la cause, souvent une attente fixe", "L’ignorer, car neuf fois sur dix il passe", "Doubler la durée d’attente"], 1, "Un test ignoré ne protège plus."),
    ("À quoi sert le digest d’une erreur ?", ["À montrer au client la ligne du code en cause", "À relier l’écran du client au journal du serveur", "À la corriger", "À chiffrer la page"], 1, "Le message, lui, n’est pas montré."),
    ("Quel test pour une règle de remise ?", ["Bout en bout", "Unitaire", "De charge", "Visuel"], 1, "Rapide, et facile à multiplier."),
    ("Comment introduire une CSP sans casser le site ?", ["En production, un vendredi", "D’abord en mode Report-Only", "En la copiant d’un autre site", "En autorisant tout"], 1, "On corrige d’après les rapports, puis on bloque."),
]
