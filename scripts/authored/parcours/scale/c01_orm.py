"""Back-end à grande échelle · 1 : ORM TypeScript."""
from pathlib import Path

from sk import *

SQL = (Path(__file__).resolve().parent.parent / "souqly.sql").read_text(encoding="utf-8")
BASE = {"souqly.sql": SQL, "base.ts": """
import { PGlite } from "@electric-sql/pglite"; import { drizzle } from "drizzle-orm/pglite"; import { readFileSync } from "node:fs";
const pg = await PGlite.create(); await pg.exec(readFileSync(new URL("./souqly.sql", import.meta.url), "utf8"));
export let requetes = 0;
export const creer = (o: any = {}) => drizzle({ client: pg, ...o, logger: { logQuery: (q: string, p: unknown[]) => { console.log("SQL", q.replaceAll('"', ""), JSON.stringify(p)); } } });
""", "schema.ts": """
import { integer, numeric, pgTable, text } from "drizzle-orm/pg-core"; import { relations } from "drizzle-orm";
export const artisans = pgTable("artisans", { id: integer().primaryKey().generatedAlwaysAsIdentity(), nom: text().notNull(), ville: text().notNull() });
export const produits = pgTable("produits", { id: integer().primaryKey().generatedAlwaysAsIdentity(), nom: text().notNull(), prix: numeric({ precision: 10, scale: 2 }).notNull(), stock: integer().notNull().default(0), artisanId: integer("artisan_id").notNull().references(() => artisans.id) });
export const relProduits = relations(produits, ({ one }) => ({ artisan: one(artisans, { fields: [produits.artisanId], references: [artisans.id] }) }));
export const relArtisans = relations(artisans, ({ many }) => ({ produits: many(produits) }));
"""}
S = Session("back-end-grande-echelle", "c01-orm-prisma-drizzle", "ORM en TypeScript : Drizzle et Prisma",
            "Des requêtes typées, des migrations, et le SQL toujours visible", part="Mieux outiller")

S.section("Écrire du SQL à la main, partout ?",
    lead("Votre API Express contient quarante requêtes écrites en texte. Une colonne change de nom : TypeScript ne dit rien, et la panne arrive chez le client.")
    + tbl(["Outil", "Ce que l’on écrit", "Pour"], [["pilote <code>pg</code>", "du SQL en texte", "contrôle total, aucun filet"], ["Kysely", "du SQL, avec des types", "qui aime le SQL"], ["Drizzle", "du SQL et des relations, schéma en TypeScript", "léger, proche de la base"], ["Prisma", "un schéma à part, un client généré", "équipe mixte, prise en main rapide"], ["TypeORM, MikroORM", "des classes, comme JPA", "habitués de Java ou C#"]])
    + goals(["déclarer un schéma en TypeScript ;", "écrire des requêtes typées ;", "gérer les migrations ;", "garder un œil sur le SQL."]))

S.chapter("Drizzle", "Le SQL avec des types")
S.section("Le schéma est du code", fichier("""
export const artisans = pgTable("artisans", {
  id: integer().primaryKey().generatedAlwaysAsIdentity(),
  nom: text().notNull(),
  ville: text().notNull(),
});
export const produits = pgTable("produits", {
  id: integer().primaryKey().generatedAlwaysAsIdentity(),
  nom: text().notNull(),
  prix: numeric({ precision: 10, scale: 2 }).notNull(),       // rendu en texte : pas d'arrondi
  stock: integer().notNull().default(0),
  artisanId: integer("artisan_id").notNull().references(() => artisans.id),
});
export type Produit = typeof produits.$inferSelect;           // le type vient du schéma
export type NouveauProduit = typeof produits.$inferInsert;
""", "schema.ts", size="sm") + js("""
import { and, eq, gt, lt } from "drizzle-orm";
import { creer } from "./base.ts";
import { artisans, produits } from "./schema.ts";
const db = creer();

const lignes = await db
  .select({ nom: produits.nom, prix: produits.prix, ville: artisans.ville })
  .from(produits)
  .innerJoin(artisans, eq(artisans.id, produits.artisanId))
  .where(and(gt(produits.stock, 0), lt(produits.prix, "100")))
  .orderBy(produits.prix)
  .limit(3);
console.log(lignes);
""", "catalogue.ts", files=BASE, size="sm") + co("key", "Si vous savez le SQL, vous savez lire ceci", "Chaque ligne correspond à une clause. Les valeurs partent en paramètres : pas d’injection."))
S.section("Suivre les relations", js("""
import { creer } from "./base.ts";
import * as schema from "./schema.ts";
const db = creer({ schema });

const r = await db.query.artisans.findMany({
  columns: { nom: true },
  with: { produits: { columns: { nom: true }, limit: 1 } },
  limit: 2,
});
console.log(JSON.stringify(r));
""", "relations.ts", files=BASE, size="sm") + co("info", "Une seule requête", "Drizzle construit le résultat imbriqué dans la base, en JSON. Le N + 1 n’a pas lieu."))
S.section("Une transaction", js("""
import { and, eq, gte, sql } from "drizzle-orm";
import { creer } from "./base.ts";
import { produits } from "./schema.ts";
const db = creer();

async function vendre(panier: { id: number; q: number }[]) {
  return db.transaction(async (tx) => {
    for (const { id, q } of panier) {
      const touche = await tx.update(produits).set({ stock: sql`${produits.stock} - ${q}` })
        .where(and(eq(produits.id, id), gte(produits.stock, q))).returning({ reste: produits.stock });
      if (!touche.length) throw new Error(`stock insuffisant pour ${id}`);   // tout est annulé
    }
    return "vendu";
  });
}
console.log(await vendre([{ id: 1, q: 1 }]));
console.log(await vendre([{ id: 1, q: 1 }, { id: 2, q: 9999 }]).catch((e) => e.message));
""", "vendre.ts", files=BASE, size="xs"))

S.chapter("Prisma", "Un schéma, un client généré")
S.section("Le même catalogue", cols(fichier("""
model Artisan {
  id       Int       @id @default(autoincrement())
  nom      String
  ville    String
  produits Produit[]
}
model Produit {
  id        Int     @id @default(autoincrement())
  nom       String
  prix      Decimal @db.Decimal(10, 2)
  stock     Int     @default(0)
  artisanId Int
  artisan   Artisan @relation(fields: [artisanId],
                              references: [id])
  @@index([artisanId])
}
""", "schema.prisma", lang="js"), fichier("""
const lignes = await prisma.produit.findMany({
  where: {
    stock: { gt: 0 },
    prix: { lt: 100 },
  },
  select: {
    nom: true, prix: true,
    artisan: { select: { ville: true } },
  },
  orderBy: { prix: "asc" },
  take: 3,
});

await prisma.$transaction(async (tx) => {
  /* plusieurs écritures */
});
""", "catalogue.ts")) + caption("Les exemples Prisma sont donnés pour comparer ; ils n’ont pas été exécutés pour ce cours.") + tbl(["", "Drizzle", "Prisma"], [["Schéma", "TypeScript", "langage à part, très lisible"], ["Client", "rien à générer", "généré à chaque changement"], ["Style", "proche du SQL", "objets imbriqués"], ["Outils", "Drizzle Studio", "Prisma Studio, vaste documentation"]]))

S.chapter("Migrations et bon usage", "Relire ce que l’outil écrit")
S.section("Produire, relire, appliquer", fichier("""
npx drizzle-kit generate          # compare le schéma et écrit un fichier SQL
npx drizzle-kit migrate           # applique les fichiers nouveaux

npx prisma migrate dev --name ajouter_photo     # en développement
npx prisma migrate deploy                       # en production, dans la CI
""", "terminal.sh", size="sm") + co("warn", "Relisez toujours le SQL produit", "Renommer <code>nom</code> en <code>titre</code> peut devenir : supprimer <code>nom</code>, créer <code>titre</code>. Toutes les données seraient perdues. L’outil ne connaît pas votre intention.")
    + co("warn", "<code>db push</code> reste au développement", "Cette commande modifie la base sans garder de fichier. En production, seules les migrations relues s’appliquent."))
S.section("Quand revenir au SQL", js("""
import { sql } from "drizzle-orm";
import { creer } from "./base.ts";
const db = creer();

const { rows } = await db.execute(sql`
  SELECT a.ville, sum(l.quantite * l.prix_unitaire) AS total,
         rank() OVER (ORDER BY sum(l.quantite * l.prix_unitaire) DESC) AS rang
  FROM lignes_commande l JOIN produits p ON p.id = l.produit_id JOIN artisans a ON a.id = p.artisan_id
  GROUP BY a.ville LIMIT ${2}`);
console.log(rows);
""", "rapport.ts", files=BASE, size="sm") + co("tip", "Pas de honte", "Un rapport avec fenêtres se lit mieux en SQL. Les deux outils l’acceptent, avec des paramètres protégés."))

S.vote("La migration suspecte", "L’outil propose <code>ALTER TABLE clients DROP COLUMN tel; ALTER TABLE clients ADD COLUMN telephone text;</code> après un simple changement de nom. Que faire ?", ["Accepter, l’outil sait", "Remplacer par RENAME COLUMN", "Vider la table avant", "Attendre la nuit"], "B", "Les deux instructions proposées effacent les numéros. <code>RENAME COLUMN</code> les garde.")
S.exercise(1, "Compter par artisan", "<p>Avec Drizzle, rendez chaque artisan et son nombre de produits, du plus grand au plus petit, artisans sans produit compris.</p>", js("""
import { count, desc, eq } from "drizzle-orm";
import { creer } from "./base.ts";
import { artisans, produits } from "./schema.ts";
const db = creer();

const n = count(produits.id);
console.log((await db.select({ nom: artisans.nom, n }).from(artisans)
  .leftJoin(produits, eq(produits.artisanId, artisans.id))
  .groupBy(artisans.id, artisans.nom).orderBy(desc(n), artisans.nom)).slice(0, 3));
""", "compte.ts", files=BASE, size="sm") + "<p><code>count(produits.id)</code> compte zéro pour un artisan sans produit ; <code>count(*)</code> compterait un.</p>", 10)
S.exercise(2, "Le filtre facultatif", "<p>Écrivez une recherche dont chaque critère est facultatif.</p>", js("""
import { and, ilike, lte } from "drizzle-orm";
import { creer } from "./base.ts";
import { produits } from "./schema.ts";
const db = creer();

const chercher = (f: { texte?: string; max?: string }) => db.select({ nom: produits.nom }).from(produits)
  .where(and(f.texte ? ilike(produits.nom, `%${f.texte}%`) : undefined, f.max ? lte(produits.prix, f.max) : undefined))
  .orderBy(produits.nom).limit(2);
await chercher({}); await chercher({ texte: "vase", max: "200" });
""", "chercher.ts", files=BASE, size="sm") + "<p><code>and</code> ignore les critères <code>undefined</code>. Regardez la clause <code>where</code> disparaître, puis revenir.</p>", 8)
S.exercise(3, "Choisir", "<p>Une équipe de cinq débute avec TypeScript et connaît peu le SQL. Une autre, de deux personnes, l’écrit depuis dix ans et vise des fonctions très courtes. Que conseiller ?</p>", corr(["Première équipe : Prisma, pour son schéma lisible et sa documentation. Prévoir quand même une formation SQL.", "Seconde équipe : Drizzle ou Kysely, légers et sans surprise.", "Dans les deux cas : journal du SQL en développement et migrations relues."]), 5)
S.section("Projet Souqly · étape 1", project("Donnez des types à votre base.", ["Décrivez vos tables avec Drizzle ou Prisma.", "Remplacez les requêtes du catalogue.", "Écrivez une migration et relisez son SQL.", "Affichez le SQL de chaque page."],
    "renommer une colonne dans le schéma souligne en rouge tous les endroits à corriger."), tag="Projet")
S.section("L’essentiel", ul(["Un ORM donne des types ; il ne dispense pas de connaître le SQL.", "Drizzle suit le SQL, Prisma suit les objets.", "Une migration produite se relit.", "Le SQL brut reste disponible pour les rapports."]), tag="Résumé")

QUIZ = [
    ("Quel est le premier avantage d’un ORM typé ?", ["Il rend la base plus rapide", "Une colonne renommée signale les erreurs dès l’éditeur", "Les requêtes n’ont plus besoin d’être relues ni testées", "Il remplace les transactions"], 1, "Les types suivent le schéma."),
    ("Pourquoi relire une migration produite ?", ["Pour corriger l’orthographe", "Elle peut supprimer une colonne au lieu de la renommer", "Elle s’exécute toujours deux fois, en local puis en production", "L’outil n’écrit pas de SQL"], 1, "L’outil compare deux états sans connaître l’intention."),
    ("Que garder hors de la production ?", ["Les fichiers de migration", "La commande db push", "Les index", "Les transactions"], 1, "Elle modifie la base sans trace."),
    ("Comment Drizzle évite-t-il l’injection SQL ?", ["En interdisant les apostrophes", "En envoyant les valeurs comme paramètres", "En chiffrant la requête", "En limitant la longueur"], 1, "La base reçoit séparément la requête et les valeurs."),
    ("Qu’est-ce qui distingue Prisma ?", ["Un client généré à partir d’un schéma à part", "Des requêtes écrites en SQL dans des fichiers à part", "L’obligation d’utiliser MongoDB", "Des requêtes sans types"], 0, "Le schéma vit dans son propre fichier."),
    ("Quand écrire du SQL brut ?", ["Pour toute écriture qui touche plusieurs tables", "Pour un rapport complexe, avec des paramètres", "À chaque lecture simple", "Quand la table est vide"], 1, "On garde la protection des paramètres."),
]
