"""Next.js · 7 : routes HTTP et base de données."""
from fk import *

SCH = '''
import { integer, numeric, pgTable, serial, text } from "drizzle-orm/pg-core";

export const ateliers = pgTable("ateliers", { id: serial().primaryKey(), nom: text().notNull(), ville: text().notNull() });
export const produits = pgTable("produits", {
  id: serial().primaryKey(),
  nom: text().notNull(),
  prix: numeric({ precision: 10, scale: 2 }).notNull(),
  stock: integer().notNull().default(0),
  atelierId: integer("atelier_id").notNull().references(() => ateliers.id),
});
'''
BASE = '''import { PGlite } from "@electric-sql/pglite";
import { drizzle } from "drizzle-orm/pglite";
const client = new PGlite();
await client.exec(`CREATE TABLE ateliers (id serial primary key, nom text not null, ville text not null);
CREATE TABLE produits (id serial primary key, nom text not null, prix numeric(10,2) not null, stock int not null default 0 check (stock >= 0), atelier_id int not null references ateliers(id));
INSERT INTO ateliers (nom, ville) VALUES ('Amina', 'Azilal'), ('Driss', 'Safi');
INSERT INTO produits (nom, prix, stock, atelier_id) VALUES ('Tapis', 1200, 3, 1), ('Vase', 90, 12, 2), ('Bol', 35, 1, 2);`);
export const db = drizzle({ client });
'''
ACC = {"app/page.tsx": "export default function P() { return <p>x</p>; }"}
CFG = 'serverExternalPackages: ["@electric-sql/pglite"]'
S = Session("nextjs-vercel", "c07-routes-et-base-de-donnees", "Routes HTTP et base de données",
            "Route handlers, Drizzle, webhooks, travaux après la réponse, et un back-end séparé", part="Protéger et montrer")

S.section("Quand quelqu’un d’autre appelle",
    lead("Une action serveur suffit à vos formulaires. Mais la banque envoie des webhooks, l’application mobile veut du JSON, un partenaire importe le catalogue. Il faut alors de vraies adresses HTTP.")
    + goals(["écrire une route avec les bons statuts ;", "lire et écrire avec un ORM ;", "recevoir un webhook ;", "relier Next.js à une API Spring ou NestJS."]))

S.chapter("Une route", "route.ts")
S.section("Lire et créer", nxt("""
import { desc, eq, lte } from "drizzle-orm";
import { z } from "zod";
import { db } from "@/lib/base";
import { ateliers, produits } from "@/lib/schema";

export async function GET(demande: Request) {
  const max = z.coerce.number().positive().catch(1e6).parse(new URL(demande.url).searchParams.get("max") ?? undefined);
  const lignes = await db.select({ nom: produits.nom, prix: produits.prix, atelier: ateliers.nom })
    .from(produits).innerJoin(ateliers, eq(ateliers.id, produits.atelierId))
    .where(lte(produits.prix, String(max))).orderBy(desc(produits.prix)).limit(50);
  return Response.json(lignes);
}

const Nouveau = z.strictObject({ nom: z.string().min(2), prix: z.string().regex(/^\\d+(\\.\\d{1,2})?$/), atelierId: z.int() });

export async function POST(demande: Request) {
  const r = Nouveau.safeParse(await demande.json().catch(() => null));
  if (!r.success) return Response.json({ erreurs: r.error.issues.map((i) => `${i.path.join(".") || "corps"} : ${i.code}`) }, { status: 422 });
  const [cree] = await db.insert(produits).values(r.data).returning({ id: produits.id });
  return Response.json(cree, { status: 201, headers: { Location: `/api/produits/${cree.id}` } });
}
""", "app/api/produits/route.ts", ["/api/produits?max=100", {"m": "POST", "p": "/api/produits", "json": {"nom": "Plat", "prix": "150", "atelierId": 2}}, {"m": "POST", "p": "/api/produits", "corps": "pas du json"}, {"m": "DELETE", "p": "/api/produits"}],
    files={**ACC, "lib/base.ts": BASE, "lib/schema.ts": SCH}, config=CFG) + caption("Une méthode absente rend 405 toute seule. La base de cet exemple est un vrai PostgreSQL en mémoire (PGlite)."))
S.section("Le schéma", fichier(SCH, "lib/schema.ts", size="xs") + fichier("""
import { drizzle } from "drizzle-orm/node-postgres";
import { Pool } from "pg";

const g = globalThis as unknown as { pool?: Pool };
const pool = g.pool ?? new Pool({ connectionString: process.env.DATABASE_URL, max: 5 });
if (process.env.NODE_ENV !== "production") g.pool = pool;      // le rechargement à chaud n'ouvre pas 100 connexions
export const db = drizzle({ client: pool });
""", "lib/base.ts", size="xs") + co("warn", "Trop de connexions", "Cent instances × cinq connexions = 500, et PostgreSQL en accepte souvent cent. Sur une plateforme sans serveur, passez par un regroupeur : PgBouncer, le « pooler » de Supabase ou de Neon."))
S.section("Après la réponse", nxt("""
import { after } from "next/server";

export async function POST(demande: Request) {
  const { id } = await demande.json();
  after(async () => {                                        // le client n'attend pas
    await new Promise((r) => setTimeout(r, 60));
    console.log("statistiques enregistrées pour", id);
  });
  console.log("réponse envoyée");
  return Response.json({ recu: id }, { status: 202 });
}
""", "app/api/vues/route.ts", [{"m": "POST", "p": "/api/vues", "json": {"id": 2}, "attend": 0.5}], files=ACC) + tbl(["Travail", "Moyen"], [["petit, sans gravité s’il échoue", "<code>after()</code>"], ["important : email, facture", "une file, avec reprises : QStash, Inngest, Trigger.dev, SQS"], ["chaque nuit", "cron"]]))

S.chapter("Le monde extérieur", "Webhooks et API séparée")
S.section("Recevoir un webhook", nxt("""
import { createHmac, timingSafeEqual } from "node:crypto";
const vus = new Set<string>();                               // en vrai : une table, clé unique

export async function POST(demande: Request) {
  const brut = await demande.text();                         // le texte exact, avant tout JSON.parse
  const attendu = createHmac("sha256", process.env.SECRET_WEBHOOK!).update(brut).digest();
  const recu = Buffer.from(demande.headers.get("x-signature") ?? "", "hex");
  if (recu.length !== attendu.length || !timingSafeEqual(recu, attendu)) return new Response("signature refusée", { status: 401 });

  const e = JSON.parse(brut) as { id: string; type: string };
  if (vus.has(e.id)) return Response.json({ deja: true });
  vus.add(e.id);
  return Response.json({ traite: e.type });
}
""", "app/api/webhooks/banque/route.ts", [{"m": "POST", "p": "/api/webhooks/banque", "corps": '{"id":"e1","type":"paye"}', "h": {"x-signature": "00"}, "note": "faux"},
    {"m": "POST", "p": "/api/webhooks/banque", "corps": '{"id":"e1","type":"paye"}', "h": {"x-signature": __import__("hmac").new(b"secret-demo", b'{"id":"e1","type":"paye"}', "sha256").hexdigest()}, "note": "signé"},
    {"m": "POST", "p": "/api/webhooks/banque", "corps": '{"id":"e1","type":"paye"}', "h": {"x-signature": __import__("hmac").new(b"secret-demo", b'{"id":"e1","type":"paye"}', "sha256").hexdigest()}, "note": "renvoyé"}], files=ACC, env={"SECRET_WEBHOOK": "secret-demo"}))
S.section("Next.js devant une autre API", nxt("""
import "server-only";
import { z } from "zod";
const Produit = z.object({ id: z.number(), nom: z.string(), prix: z.number() });

export async function lireProduit(id: number) {
  const r = await fetch(`${process.env.API_URL}/produits/${id}`, {
    headers: { Authorization: `Bearer ${process.env.API_JETON}` },       // ne quitte pas le serveur
    signal: AbortSignal.timeout(2000),
  });
  if (r.status === 404) return null;
  if (!r.ok) throw new Error(`API : ${r.status}`);
  return Produit.parse(await r.json());                       // l'API peut changer sans prévenir
}
""", "lib/api.ts", ["/fiche/2", "/fiche/9"], files={
    "app/fiche/[id]/page.tsx": 'import { lireProduit } from "@/lib/api";\nexport default async function P({ params }: { params: Promise<{ id: string }> }) { const p = await lireProduit(Number((await params).id)); return p ? <p>{p.nom}, {p.prix} MAD</p> : <p>Produit introuvable</p>; }',
    "instrumentation.ts": 'export async function register() {\n  if (process.env.NEXT_RUNTIME !== "nodejs") return;\n  const http = await import("node:http");\n  http.createServer((q, r) => { const ok = q.url === "/produits/2" && q.headers.authorization === "Bearer interne"; r.writeHead(ok ? 200 : 404, { "content-type": "application/json" }); r.end(ok ? \'{"id":2,"nom":"Vase","prix":90}\' : "{}"); }).on("error", () => {}).listen(48917, "127.0.0.1");\n}\n'},
    env={"API_URL": "http://127.0.0.1:48917", "API_JETON": "interne"})
    + tbl(["Qui appelle l’API Spring ?", "On gagne", "On perd"], [["le serveur Next.js", "jetons cachés, pas de CORS, une seule adresse", "une étape de plus"], ["le navigateur", "une étape de moins", "CORS, jeton exposé"]]) + co("tip", "Des types depuis le contrat", "<code>openapi-typescript</code> transforme le contrat de Spring en types. Un champ renommé fait alors échouer la vérification, avant la production.") + caption("L’API appelée ici est un petit serveur d’essai, lancé à côté de l’application."))

S.chapter("Tout dans Next.js ?", "Une question d’équipe")
S.section("Jusqu’où aller", tbl(["Tout dans Next.js", "Back-end séparé"], [["une équipe, un seul client web", "web, mobile et partenaires"], ["opérations courtes", "travaux longs, connexions ouvertes"], ["TypeScript partout", "équipe Java, Python ou .NET en place"], ["on veut aller vite", "règles métier nombreuses, livrées à leur propre rythme"]]) + co("key", "La règle reste la même", "Mettez les règles métier dans des fonctions sans Next.js : ni <code>Request</code>, ni <code>cookies</code>. Elles se testent seules, et pourront déménager."))

S.vote("Action ou route ?", "L’application mobile de Souqly doit lire le catalogue.", ["Une action serveur", "Une route HTTP avec un contrat versionné", "Lire directement la base", "Lire le HTML de la page"], "B", "Une application installée ne se met pas à jour en même temps que le site : son contrat doit rester stable.")
S.exercise(1, "La dernière pièce", "<p>Il reste un bol. Deux clients achètent en même temps. Écrivez la mise à jour Drizzle qui n’en laisse passer qu’un.</p>", fichier("""
const [ok] = await db.update(produits)
  .set({ stock: sql`${produits.stock} - 1` })
  .where(and(eq(produits.id, id), gte(produits.stock, 1)))       // vérifier et retirer : une seule instruction
  .returning({ stock: produits.stock });
if (!ok) return { erreur: "Ce produit vient d’être vendu" };
""", "acheter.ts", size="sm") + "<p>Lire le stock, puis écrire, laisserait passer les deux.</p>", 8)
S.exercise(2, "Ma propre API", "<p>Un composant serveur fait <code>fetch(\"http://localhost:3000/api/produits\")</code>, sur le même site. Pourquoi est-ce une mauvaise idée ?</p>", corr(["Un aller-retour par le réseau pour appeler une fonction voisine.", "Pendant le build, ce serveur n’existe pas encore.", "Les cookies du visiteur ne suivent pas.", "Appeler <code>lireProduits()</code> directement ; la route appelle la même fonction."]), 5)
S.exercise(3, "Le piège des types", "<p><code>const p = await r.json() as Produit</code>. TypeScript est content, la page affiche « NaN MAD ». Expliquez.</p>", corr(["<code>as</code> ne vérifie rien : c’est une promesse faite au compilateur.", "L’API a renommé <code>prix</code> en <code>prixCentimes</code>.", "<code>Produit.parse()</code> aurait levé une erreur claire, à l’entrée."]), 5)
S.section("Projet Souqly · étape 7", project("Ouvrez Souqly aux autres.", ["Écrivez <code>/api/v1/produits</code>, avec validation et pages.", "Branchez une vraie base avec Drizzle et ses migrations.", "Recevez le webhook de votre prestataire de paiement.", "Appelez votre API Spring Boot depuis une page."],
    "un webhook envoyé trois fois ne crée qu’un paiement."), tag="Projet")
S.section("L’essentiel", ul(["Une route pour les autres programmes, une action pour vos formulaires.", "Un webhook : texte brut, signature, une seule fois.", "Peu de connexions, et un regroupeur.", "Le métier ne connaît pas Next.js."]), tag="Résumé")

QUIZ = [
    ("Pourquoi lire le corps d’un webhook avec text() ?", ["C’est plus rapide", "La signature porte sur le texte exact", "Le JSON est interdit", "Le corps peut être lu deux fois ainsi"], 1, "Un JSON relu puis réécrit peut différer d’un espace."),
    ("À quoi sert after() ?", ["À retarder la réponse jusqu’à la fin d’un petit travail", "À faire un petit travail une fois la réponse envoyée", "À planifier la nuit", "À annuler une demande"], 1, "Pour un travail important, préférer une file."),
    ("Un composant serveur a besoin des produits. Que faire ?", ["Appeler sa propre route avec fetch", "Appeler directement la fonction qui lit la base", "Créer une route interne et l’appeler avec un jeton", "Lire le cache du navigateur"], 1, "Le détour par le réseau n’apporte rien."),
    ("Pourquoi un regroupeur de connexions ?", ["Parce que chaque visiteur doit avoir sa propre connexion", "Parce que de nombreuses instances épuiseraient la base", "Pour traduire le SQL", "Pour sauvegarder"], 1, "PostgreSQL limite le nombre de connexions."),
    ("Que vérifie « as Produit » pendant l’exécution ?", ["Tous les champs", "Rien", "Les nombres seulement", "Les dates seulement"], 1, "Les types ont disparu à ce moment-là."),
    ("Quel avantage à appeler l’API Spring depuis le serveur Next.js ?", ["Elle devient gratuite", "Le jeton reste caché et CORS n’intervient pas", "Elle n’a plus besoin de base", "Le navigateur garde le jeton et appelle plus vite"], 1, "Le navigateur ne connaît que votre site."),
]
