"""Plateformes d’API · 7 : GraphQL, tRPC, gRPC."""
from sk import *

G = """
import { buildSchema, graphql, validate, parse } from "graphql";
"""
S = Session("plateformes-api", "c07-graphql-trpc-grpc", "GraphQL, tRPC et gRPC",
            "Trois autres façons de parler à un serveur, et quand les choisir", part="Aller plus loin")

S.section("Un écran, cinq requêtes",
    lead("L’écran d’accueil du téléphone montre un artisan, ses trois derniers produits et sa note. En REST, trois appels, et des champs inutiles. Avec GraphQL, le téléphone demande exactement cet écran.")
    + tbl(["", "REST", "GraphQL", "tRPC", "gRPC"], [["Contrat", "OpenAPI", "schéma", "types TypeScript", "fichier <code>.proto</code>"], ["Format", "JSON", "JSON", "JSON", "binaire"], ["Cache HTTP", "naturel", "difficile", "partiel", "non"], ["Pour", "API publique", "écrans variés", "une équipe TypeScript", "entre services"]])
    + goals(["écrire un schéma et des résolveurs ;", "éviter le N + 1 avec un chargeur ;", "limiter une requête trop lourde ;", "choisir entre ces outils."]))

S.chapter("GraphQL", "Le client écrit sa question")
S.section("Schéma, résolveurs, requête", js("""
import { buildSchema, graphql } from "graphql";

const schema = buildSchema(`
  type Artisan { id: ID!, nom: String!, ville: String!, produits(premiers: Int = 3): [Produit!]! }
  type Produit { id: ID!, nom: String!, prix: String! }
  type Query { artisan(id: ID!): Artisan }
`);
const produits = [{ id: 2, nom: "Vase bleu", prix: "90.00", artisan: 2 }, { id: 3, nom: "Bol zellige", prix: "35.00", artisan: 2 }];

const rootValue = {
  artisan: ({ id }) => id === "2" && {
    id, nom: "Driss", ville: "Safi",
    produits: ({ premiers }) => produits.filter((p) => p.artisan === 2).slice(0, premiers),
  },
};
const demander = async (source) => console.log(JSON.stringify(await graphql({ schema, rootValue, source })));

await demander(`{ artisan(id: 2) { nom produits(premiers: 1) { nom prix } } }`);
await demander(`{ artisan(id: 2) { nom telephone } }`);
""", "schema.js", size="xs") + co("key", "Le client choisit, le schéma limite", "Un champ absent du schéma est refusé avant toute exécution. Remarquez la forme de l’erreur : beaucoup de serveurs répondent 200 avec une liste <code>errors</code>. Il faut donc la lire."))
S.section("Le N + 1, encore", js("""
let requetes = 0;
const base = { 1: "Amina", 2: "Driss" };
const lire = async (ids) => { requetes++; return ids.map((i) => base[i]); };      // SELECT … WHERE id IN (…)

function chargeur(lireTout) {                         // l'idée de DataLoader
  let attente = null; const cache = new Map();
  return (id) => {
    if (cache.has(id)) return cache.get(id);
    if (!attente) { attente = []; queueMicrotask(async () => { const l = attente; attente = null; const r = await lireTout(l.map((x) => x.id)); l.forEach((x, i) => x.ok(r[i])); }); }
    const p = new Promise((ok) => attente.push({ id, ok }));
    cache.set(id, p); return p;
  };
}
const produits = [1, 2, 2, 1, 2];                     // l'artisan de chaque produit
for (const a of produits) await lire([a]);
console.log("sans chargeur :", requetes); requetes = 0;
const artisan = chargeur(lire);
console.log(await Promise.all(produits.map(artisan)));
console.log("avec chargeur :", requetes);
""", "chargeur.js", size="xs") + co("warn", "Un chargeur par requête", "Gardé globalement, son cache servirait à un client les données d’un autre."))
S.section("Une question trop gourmande", js("""
import { parse } from "graphql";
const profondeur = (n) => n.selectionSet ? 1 + Math.max(...n.selectionSet.selections.map(profondeur)) : 0;
const MAX = 5;
const juger = (q) => { const p = Math.max(...parse(q).definitions.map(profondeur)); return `profondeur ${p} : ${p > MAX ? "refusée" : "acceptée"}`; };

console.log(juger("{ artisan(id: 2) { nom produits { nom } } }"));
console.log(juger("{ artisan(id: 2) { produits { artisan { produits { artisan { produits { nom } } } } } } }"));
""", "profondeur.js", size="sm") + tbl(["Protection", "Effet"], [["profondeur et coût maximaux", "pas de question sans fin"], ["pagination obligatoire", "pas de liste entière"], ["requêtes enregistrées", "seules vos applications posent leurs questions connues"], ["droits dans la couche métier", "chaque chemin vers une donnée est contrôlé"]]))

S.chapter("tRPC", "Des fonctions, d’un bout à l’autre")
S.section("Le type du serveur arrive chez le client", js("""
import { initTRPC, TRPCError } from "@trpc/server";
import { z } from "zod";

const t = initTRPC.context<{ client?: string }>().create();
const connecte = t.procedure.use(({ ctx, next }) => {
  if (!ctx.client) throw new TRPCError({ code: "UNAUTHORIZED" });
  return next({ ctx: { client: ctx.client } });
});

export const routeur = t.router({
  produit: t.procedure.input(z.object({ id: z.number().int().positive() }))
    .query(({ input }) => ({ id: input.id, nom: "Vase bleu", prix: 90 })),
  commander: connecte.input(z.object({ produit: z.number(), quantite: z.number().min(1).max(10) }))
    .mutation(({ input, ctx }) => `${ctx.client} commande ${input.quantite} × ${input.produit}`),
});
export type Routeur = typeof routeur;                  // le client importe ce type, et rien d'autre

const appel = t.createCallerFactory(routeur);
console.log((await appel({}).produit({ id: 4 })).nom);
console.log(await appel({ client: "Sara" }).commander({ produit: 4, quantite: 2 }));
await appel({}).commander({ produit: 4, quantite: 2 }).catch((e) => console.log(e.code));
await appel({ client: "Sara" }).commander({ produit: 4, quantite: 99 }).catch((e) => console.log(e.code));
""", "routeur.ts", size="xs") + cols(co("key", "Aucun fichier généré", "Renommer un champ sur le serveur souligne aussitôt l’erreur dans l’écran."), co("warn", "TypeScript des deux côtés", "Une application mobile en Swift ou un partenaire ne peut pas s’en servir. Avec Next.js, les Server Actions couvrent souvent ce besoin.")))

S.chapter("gRPC", "Entre services")
S.section("Un contrat binaire", fichier("""
syntax = "proto3";
package souqly.stock.v1;

service Stock {
  rpc Reserver (ReserverRequest) returns (ReserverResponse);
  rpc Suivre (SuivreRequest) returns (stream Mouvement);      // un flux continu
}
message ReserverRequest  { int64 produit_id = 1; int32 quantite = 2; string cle = 3; }
message ReserverResponse { bool reserve = 1; int32 reste = 2; }
message SuivreRequest    { repeated int64 produit_ids = 1; }
message Mouvement        { int64 produit_id = 1; int32 variation = 2; }
""", "stock.proto", size="sm") + js("""
// ce que protobuf enverrait pour { produit_id: 4, quantite: 2 }
const varint = (n) => { const o = []; while (n > 127) { o.push((n & 127) | 128); n >>= 7; } o.push(n); return o; };
const champ = (numero, valeur) => [(numero << 3) | 0, ...varint(valeur)];
const binaire = Uint8Array.from([...champ(1, 4), ...champ(2, 2)]);
const json = JSON.stringify({ produit_id: 4, quantite: 2 });
console.log(binaire, "→", binaire.length, "octets");
console.log(json, "→", json.length, "octets");
""", "taille.js", size="sm") + co("key", "Le numéro compte, pas le nom", "Le message transporte <code>1</code> et <code>2</code>, jamais <code>produit_id</code>. On peut renommer un champ, mais on ne réutilise jamais un numéro.") + co("info", "Pas directement depuis le navigateur", "Il faut une passerelle, ou Connect, une variante qui parle aussi HTTP et JSON."))

S.vote("Quel outil ?", "Une équipe de trois personnes écrit un site Next.js et son API, tout en TypeScript, sans partenaire externe.", ["gRPC", "tRPC ou les Server Actions", "GraphQL avec fédération", "SOAP"], "B", "Un seul langage, un seul client : autant partager directement les types.")
S.exercise(1, "Écrire la requête", "<p>L’écran montre le nom de l’artisan 2 et ses deux premiers produits avec leur prix. Écrivez la requête, avec une variable pour l’identifiant.</p>", fichier("""
query FicheArtisan($id: ID!) {
  artisan(id: $id) {
    nom
    produits(premiers: 2) { nom prix }
  }
}
""", "fiche.graphql", size="sm") + "<p>Une variable évite de coller du texte dans la requête, et permet de la reconnaître et de l’enregistrer.</p>", 6)
S.exercise(2, "Le champ qui fuit", "<p>Le type <code>Client</code> a un champ <code>commandes</code>. <code>Query.client(id)</code> est protégé, mais <code>Avis.auteur</code> rend aussi un <code>Client</code>. Quel est le risque ?</p>", corr(["En passant par un avis public, on atteint <code>auteur</code> puis <code>commandes</code>.", "Protéger l’entrée ne suffit pas : un graphe a plusieurs chemins.", "Le contrôle doit être sur le champ <code>commandes</code>, ou dans le service qui les lit.", "Mieux : un type <code>Auteur</code> qui n’a que le nom."]), 8)
S.exercise(3, "Choisir et justifier", "<p>(a) API d’une ville ouverte aux citoyens, (b) même produit sur web, iOS, Android et télévision, (c) service de prix appelé 20 000 fois par seconde, (d) outil interne en TypeScript.</p>", corr(["(a) REST et OpenAPI : accessible à tous, cache simple", "(b) GraphQL : quatre écrans différents, un seul serveur", "(c) gRPC : petit, rapide, contrat strict", "(d) tRPC : presque rien à écrire en plus"]), 6)
S.section("Projet Souqly · étape 7", project("Essayez un second style.", ["Écrivez un schéma GraphQL pour l’écran d’un artisan.", "Comptez les requêtes SQL, puis ajoutez un chargeur.", "Limitez la profondeur.", "Comparez avec votre version REST : poids, nombre d’appels, code."],
    "vous savez défendre votre choix en trois phrases, chiffres à l’appui."), tag="Projet")
S.section("L’essentiel", ul(["GraphQL : le client choisit les champs, le serveur fixe les limites.", "Un chargeur par requête supprime le N + 1.", "tRPC partage les types, dans une équipe TypeScript.", "gRPC relie des services, avec un contrat compact."]), tag="Résumé")

QUIZ = [
    ("Qui choisit les champs rendus par GraphQL ?", ["Le serveur seul", "Le client, dans les limites du schéma", "La base", "Le navigateur, selon l’écran"], 1, "C’est l’idée centrale de GraphQL."),
    ("À quoi sert DataLoader ?", ["À garder les réponses entre deux requêtes", "À regrouper des lectures d’une même requête", "À chiffrer les réponses", "À dessiner le schéma"], 1, "Cinq lectures deviennent une seule."),
    ("Pourquoi limiter la profondeur ?", ["Pour simplifier la documentation", "Pour refuser une question qui épuise le serveur", "Parce que JSON a une limite", "Pour que toutes les réponses aient la même taille"], 1, "Un graphe peut tourner en rond."),
    ("Quelle est la condition pour utiliser tRPC ?", ["Un serveur en Java", "TypeScript côté client et serveur", "Une base PostgreSQL", "Un schéma GraphQL partagé en ligne"], 1, "Le client importe le type du serveur."),
    ("Que ne faut-il jamais faire dans un fichier .proto ?", ["Donner un nouveau numéro à un nouveau champ", "Réutiliser le numéro d’un ancien champ", "Écrire un commentaire", "Ajouter un service"], 1, "Un ancien message serait lu de travers."),
    ("Un serveur GraphQL répond 200. L’opération a-t-elle réussi ?", ["Oui, toujours", "Pas forcément : il faut lire errors", "Non, jamais", "Seulement avec une mutation"], 1, "Des erreurs peuvent accompagner des données partielles."),
]
