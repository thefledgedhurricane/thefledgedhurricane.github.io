"""Next.js · 5 : connexion et sessions."""
from fk import *

S = Session("nextjs-vercel", "c05-connexion-et-sessions", "Connexion, sessions et droits",
            "Cookie signé, couche d’accès aux données, proxy, et bibliothèques toutes prêtes", part="Protéger et montrer")

S.section("Trois questions, trois endroits",
    lead("Qui êtes-vous ? Est-ce encore vous ? Avez-vous le droit ? On confond souvent ces questions, et l’on ne vérifie que la première.")
    + tbl(["Question", "Nom", "Où, dans Next.js"], [["qui êtes-vous ?", "authentification", "action de connexion, ou fournisseur"], ["est-ce encore vous ?", "session", "cookie, lu à chaque demande"], ["avez-vous le droit ?", "autorisation", "au plus près des données"]])
    + goals(["créer une session dans un cookie ;", "écrire une couche d’accès aux données ;", "connaître la vraie place du proxy ;", "choisir une bibliothèque."]))

S.chapter("Une session", "Du mot de passe au cookie")
SESSION = '''
import "server-only";
import { SignJWT, jwtVerify } from "jose";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { cache } from "react";

const cle = new TextEncoder().encode(process.env.SECRET_SESSION);

export async function ouvrirSession(client: number) {
  const jeton = await new SignJWT({ client }).setProtectedHeader({ alg: "HS256" }).setExpirationTime("7d").sign(cle);
  (await cookies()).set("session", jeton, { httpOnly: true, secure: true, sameSite: "lax", path: "/", maxAge: 604800 });
}

export const lireSession = cache(async () => {                 // une vérification par demande, au plus
  const jeton = (await cookies()).get("session")?.value;
  if (!jeton) return null;
  try { return (await jwtVerify(jeton, cle, { algorithms: ["HS256"] })).payload as { client: number }; }
  catch { return null; }                                       // expiré, ou modifié
});

export async function exigerSession() {
  return (await lireSession()) ?? redirect("/connexion");
}
'''
F = {"stub/server-only.ts": "", "lib/clients.ts": 'import { scryptSync, timingSafeEqual } from "node:crypto";\nconst hacher = (m: string, sel: string) => scryptSync(m, sel, 32);\nconst clients = [{ id: 7, email: "sara@example.com", sel: "a1", hache: hacher("tapis-bleu-42", "a1") }];\nconst leurre = hacher("x", "b2");\nexport async function verifier(email: string, mot: string) {\n  const c = clients.find((x) => x.email === email);\n  const ok = timingSafeEqual(hacher(mot, c?.sel ?? "b2"), c?.hache ?? leurre);\n  return c && ok ? c : null;\n}\n',
     "app/connexion/actions.ts": '"use server";\nimport { redirect } from "next/navigation";\nimport { ouvrirSession } from "@/lib/session";\nimport { verifier } from "@/lib/clients";\nexport async function connecter(_: { erreur?: string }, d: FormData) {\n  const c = await verifier(String(d.get("email")), String(d.get("mot")));\n  if (!c) return { erreur: "Email ou mot de passe incorrect" };\n  await ouvrirSession(c.id);\n  redirect("/compte");\n}\n',
     "app/connexion/page.tsx": '"use client";\nimport { useActionState } from "react";\nimport { connecter } from "./actions";\nexport default function P() { const [e, a] = useActionState(connecter, {} as { erreur?: string }); return <form action={a}><h1>Connexion</h1><input name="email" /><input name="mot" type="password" />{e.erreur && <p role="alert">{e.erreur}</p>}<button>Entrer</button></form>; }\n',
     "app/compte/page.tsx": 'import { exigerSession } from "@/lib/session";\nexport default async function P() { const s = await exigerSession(); return <p>Espace du client {s.client}</p>; }\n'}
S.section("Écrire et lire le cookie", nxt(SESSION, "lib/session.ts", ["/compte", {"p": "/connexion", "form": {"email": "sara@example.com", "mot": "123456"}, "note": "mauvais mot de passe"}, {"p": "/connexion", "form": {"email": "sara@example.com", "mot": "tapis-bleu-42"}, "note": "bon", "cookie": 1}, {"p": "/compte", "h": {"cookie": "{cookie}"}, "note": "avec le cookie"}, {"p": "/compte", "h": {"cookie": "{cookie}x"}, "note": "cookie modifié"}],
    files=F, env={"SECRET_SESSION": "une-phrase-longue-et-secrete-de-demonstration"})
    + tbl(["Réglage du cookie", "Protège de"], [["<code>httpOnly</code>", "un script qui le lirait"], ["<code>secure</code>", "un envoi sans HTTPS"], ["<code>sameSite: \"lax\"</code>", "un autre site qui poste à votre place"], ["<code>maxAge</code>", "une session oubliée sur un ordinateur public"]]))
S.section("Session signée, ou session en base ?", tbl(["", "Jeton signé dans le cookie", "Identifiant, session en base"], [["Lecture", "sans la base", "une lecture par demande"], ["Déconnecter à distance", "impossible avant la fin, ou liste noire", "supprimer la ligne"], ["Changer un rôle", "vu au prochain jeton", "vu tout de suite"], ["Convient à", "sessions courtes", "la plupart des boutiques"]]) + co("key", "Notre conseil", "Session en base, avec Redis ou PostgreSQL. « Déconnecter tous mes appareils » devient une ligne à supprimer."))

S.chapter("Les droits", "Au plus près des données")
S.section("Une seule porte vers les données", fichier("""
import "server-only";
export async function lireCommande(id: number) {
  const s = await exigerSession();
  const c = await db.query.commandes.findFirst({ where: and(eq(commandes.id, id), eq(commandes.clientId, s.client)) });
  if (!c) notFound();                                   // même réponse si elle existe chez un autre
  return { numero: c.id, total: c.total, etat: c.etat };    // seulement les champs utiles
}
""", "lib/donnees/commandes.ts", size="xs") + co("def", "Couche d’accès aux données", "Pages, actions et routes passent toutes par ces fonctions. Le contrôle est écrit une fois. Oublier le contrôle devient difficile, parce qu’il n’y a pas d’autre chemin vers la base."))
S.section("Le proxy : un portier, pas un coffre", nxt("""
import { NextResponse, type NextRequest } from "next/server";

export function proxy(demande: NextRequest) {
  if (demande.cookies.has("session")) return NextResponse.next();     // présent, pas vérifié
  const vers = new URL("/connexion", demande.url);
  vers.searchParams.set("suite", demande.nextUrl.pathname);
  return NextResponse.redirect(vers);
}
export const config = { matcher: ["/compte/:path*"] };
""", "proxy.ts", ["/compte/commandes", {"p": "/compte/commandes", "h": {"cookie": "session=nimporte-quoi"}, "note": "faux cookie"}], files={
    "app/page.tsx": "export default function P() { return <p>Accueil</p>; }", "app/compte/commandes/page.tsx": "export default function P() { return <p>Toutes les commandes !</p>; }"})
    + co("warn", "Un faux cookie suffit à passer", "Ici, la page ne vérifie rien : le proxy a laissé entrer. Il sert au confort, pour renvoyer tôt vers la connexion. En 2025, une faille permettait même de le contourner. La vérification reste dans la couche de données.")
    + caption("Avant Next.js 16, ce fichier s’appelait <code>middleware.ts</code>."))

S.chapter("Ne pas tout écrire", "Les bibliothèques")
S.section("Que choisir ?", tbl(["Solution", "Pour"], [["Better Auth", "comptes dans votre base, TypeScript, nombreux modules"], ["Auth.js", "projets existants, connexion par Google ou GitHub"], ["Supabase Auth", "votre base est chez Supabase ; droits par RLS"], ["Clerk, Auth0, WorkOS", "service géré, entreprises, écrans prêts"], ["Keycloak", "hébergé par vous, grandes organisations"]]) + fichier("""
import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";

export const auth = betterAuth({
  database: drizzleAdapter(db, { provider: "pg" }),
  emailAndPassword: { enabled: true, requireEmailVerification: true },
  socialProviders: { google: { clientId: process.env.GOOGLE_ID!, clientSecret: process.env.GOOGLE_SECRET! } },
});
""", "lib/auth.ts", size="xs") + caption("Exemple non exécuté. Vérifiez les noms dans la documentation de la version installée.") + co("tip", "Pourquoi avoir écrit la nôtre ?", "Pour comprendre ce qu’elles font. En production, une bibliothèque suivie corrige des failles que vous ne connaissez pas encore."))
S.section("Ce qu’une vraie connexion demande", corr(["Vérifier l’email, permettre de retrouver son accès.", "Limiter les essais, par compte et par adresse.", "Le même message, que l’email existe ou non.", "Changer l’identifiant de session à la connexion.", "Clés d’accès (<i>passkeys</i>) et second facteur, au moins pour les artisans qui reçoivent de l’argent.", "Redemander le mot de passe avant de changer l’email ou le compte bancaire."]))

S.vote("Où vérifier ?", "La page « facture » doit appartenir au client connecté.", ["Dans proxy.ts", "Dans le layout du compte", "Dans la fonction qui lit la facture", "Dans le bouton"], "C", "Page, action et route passent toutes par cette fonction. Un layout ne se recalcule pas à chaque navigation.")
S.exercise(1, "La redirection ouverte", "<p>Après la connexion : <code>redirect(searchParams.suite)</code>. Un email piégé contient <code>/connexion?suite=https://souq1y.example</code>. Que se passe-t-il ? Corrigez.</p>", js("""
function suiteSure(s) {
  if (!s) return "/compte";
  const u = new URL(s, "https://souqly.example");
  return u.origin === "https://souqly.example" ? u.pathname + u.search : "/compte";
}
for (const s of ["/panier?x=1", "https://souq1y.example", "//souq1y.example", "/\\\\souq1y.example", null]) console.log(String(s).padEnd(24), "→", suiteSure(s));
""", "suite.js") + "<p>La personne se connecte sur le vrai site, puis arrive sur une copie qui redemande le mot de passe.</p>", 8)
S.exercise(2, "404 ou 403 ?", "<p>Sara demande la commande d’Omar. Faut-il répondre « interdit » ou « introuvable » ?</p>", corr(["« Introuvable » : « interdit » confirmerait que cette commande existe.", "« Interdit » convient quand l’existence est connue : un membre d’équipe sans le bon rôle.", "Dans les deux cas, noter la tentative dans le journal."]), 5)
S.exercise(3, "Trois rôles", "<p>Client, artisan, équipe. Écrivez la règle « modifier un produit », sans éparpiller des <code>if (role === …)</code>.</p>", js("""
const peut = {
  "produit:modifier": (qui, p) => qui.role === "equipe" || (qui.role === "artisan" && p.artisan === qui.id),
  "commande:lire": (qui, c) => qui.role === "equipe" || c.client === qui.id,
};
const exiger = (action, qui, objet) => { if (!peut[action]?.(qui, objet)) throw new Error(`refusé : ${action}`); return "permis"; };
const vase = { artisan: 1 };
console.log(exiger("produit:modifier", { id: 1, role: "artisan" }, vase));
for (const [a, q] of [["produit:modifier", { id: 2, role: "artisan" }], ["produit:oublié", { id: 1, role: "equipe" }]])
  try { exiger(a, q, vase); } catch (e) { console.log(e.message); }
""", "droits.js") + "<p>Une règle absente refuse : on se trompe du bon côté.</p>", 8)
S.section("Projet Souqly · étape 5", project("Fermez les bonnes portes.", ["Installez une bibliothèque de connexion.", "Écrivez la couche d’accès aux données.", "Ajoutez trois rôles et leurs règles.", "Avec deux comptes, essayez de lire et de modifier chez l’autre."],
    "supprimer <code>proxy.ts</code> ne permet à personne de voir une donnée de plus."), tag="Projet")
S.section("L’essentiel", ul(["Un cookie <code>httpOnly</code>, une session que l’on peut couper.", "Les droits se vérifient là où l’on lit les données.", "Le proxy améliore le confort, pas la sécurité.", "Une bibliothèque suivie plutôt qu’un système maison."]), tag="Résumé")

QUIZ = [
    ("Où placer le contrôle des droits ?", ["Dans le menu", "Dans les fonctions qui lisent ou écrivent les données", "Dans proxy.ts seulement", "Dans la page, en masquant les boutons aux autres"], 1, "Tous les chemins y passent."),
    ("Que protège httpOnly ?", ["Le cookie contre l’envoi à un autre site", "Le cookie contre la lecture par un script", "La page contre la copie", "Le serveur contre la surcharge"], 1, "Une injection de script ne peut plus voler la session."),
    ("Quel avantage a une session gardée en base ?", ["Elle est plus courte", "On peut la supprimer à distance", "Elle n’a pas besoin de cookie", "Elle évite HTTPS"], 1, "Un jeton signé reste valable jusqu’à sa fin."),
    ("Pourquoi vérifier le paramètre « suite » ?", ["Pour le traduire", "Pour ne pas envoyer la personne vers un autre site", "Pour raccourcir l’adresse", "Pour savoir quelle page la personne visite le plus"], 1, "La redirection ouverte aide à l’hameçonnage."),
    ("Que répondre pour la commande d’un autre client ?", ["200, avec un message", "404, comme si elle n’existait pas", "302 vers l’accueil", "403, avec le nom du propriétaire"], 1, "On ne confirme pas son existence."),
    ("Quel est le rôle correct du proxy ?", ["Vérifier dans la base le propriétaire de chaque commande demandée", "Renvoyer tôt vers la connexion quand aucun cookie n’est présent", "Hacher les mots de passe", "Remplacer les contrôles"], 1, "Il ne vérifie qu’une apparence."),
]
