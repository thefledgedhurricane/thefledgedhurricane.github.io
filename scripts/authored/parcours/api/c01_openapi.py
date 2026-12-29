"""Plateformes d’API · 1 : contrat OpenAPI."""
from sk import *

SPEC = """
openapi: 3.1.0
info: { title: API Souqly, version: 1.4.0 }
paths:
  /produits/{id}:
    get:
      operationId: lireProduit
      parameters:
        - { name: id, in: path, required: true, schema: { type: integer, minimum: 1 } }
      responses:
        "200":
          description: Le produit
          content:
            application/json: { schema: { $ref: "#/components/schemas/Produit" } }
        "404":
          description: Produit introuvable
          content:
            application/problem+json: { schema: { $ref: "#/components/schemas/Probleme" } }
components:
  schemas:
    Produit:
      type: object
      required: [id, nom, prix]
      properties:
        id: { type: integer }
        nom: { type: string, maxLength: 80 }
        prix: { type: string, description: "Montant en MAD, deux décimales", examples: ["90.00"] }
        description: { type: [string, "null"] }
    Probleme:
      type: object
      required: [title, status]
      properties: { title: { type: string }, status: { type: integer }, detail: { type: string } }
"""
S = Session("plateformes-api", "c01-contrat-openapi", "Le contrat d’abord : OpenAPI",
            "Décrire une API une fois, puis en tirer documentation, types, tests et faux serveur", part="Concevoir et explorer")

S.section("Le document que personne ne tient à jour",
    lead("L’équipe mobile attend <code>prix</code> en texte. L’API rend un nombre depuis mardi. Le document partagé, lui, parle encore de <code>price</code>. Un contrat lisible par les machines évite ces trois vérités.")
    + boxes([("openapi.yaml", "une seule source"), ("Documentation", "pages lisibles"), ("Types", "client TypeScript"), ("Faux serveur", "avancer sans attendre"), ("CI", "refuse les ruptures", GREEN)], label="Un contrat, plusieurs usages")
    + goals(["lire et écrire une description OpenAPI ;", "produire des types et un client ;", "repérer une rupture de contrat ;", "choisir un style d’API."]))
S.section("Les familles d’API", tbl(["Style", "Idée", "Où"], [["REST", "des ressources, des méthodes HTTP", "API publiques, la majorité"], ["GraphQL", "le client choisit les champs", "applications avec beaucoup d’écrans"], ["gRPC", "appels de fonctions, format binaire", "entre services"], ["Webhook", "c’est le serveur qui vous appelle", "paiement, livraison"], ["SSE, WebSocket", "flux continu", "direct, discussion, réponses d’IA"], ["Asynchrone", "messages dans une file", "événements entre systèmes"]]))

S.chapter("Écrire le contrat", "Une route, ses entrées, ses réponses")
S.section("Une route complète", fichier(SPEC, "openapi.yaml") + co("key", "Les erreurs font partie du contrat", "Un client qui ne connaît que le 200 plante au premier 404. On décrit chaque réponse possible.") + co("info", "Le prix en texte", "Un nombre JSON devient un nombre à virgule flottante. Beaucoup d’API donnent les montants en texte ou en centimes entiers."))
S.section("Contrat d’abord, ou code d’abord ?", tbl(["", "Contrat d’abord", "Code d’abord"], [["On écrit", "<code>openapi.yaml</code>, puis le code", "le code, l’outil en tire le contrat"], ["Avantage", "front et back avancent ensemble", "le contrat suit toujours le code"], ["Risque", "le code s’en éloigne", "on publie des détails internes"], ["Outils", "Redocly, générateurs", "springdoc, FastAPI, zod-openapi, NestJS"]]) + co("tip", "Le choix compte moins que le contrôle", "Dans les deux cas, la CI vérifie que le serveur répond bien ce que dit le contrat."))

S.chapter("En tirer du travail", "Types, client, faux serveur")
S.section("Des types sans les écrire", shell("$HOME/.cache/parcours-next/node_modules/.bin/openapi-typescript openapi.yaml -o api.d.ts >/dev/null 2>&1; sed -n '/schemas: {/,/^    };/p' api.d.ts", "types.sh", files={"openapi.yaml": SPEC}, montre="npx openapi-typescript openapi.yaml -o api.d.ts\n# extrait du fichier produit :", size="xs") + fichier("""
import createClient from "openapi-fetch";
import type { paths } from "./api";

const api = createClient<paths>({ baseUrl: "https://api.souqly.example" });
const { data, error } = await api.GET("/produits/{id}", { params: { path: { id: 4 } } });
//      ^ Produit   ^ Probleme : les deux types viennent du contrat
""", "client.ts", size="sm"))
S.section("Avancer sans attendre le serveur", fichier("""
npx @stoplight/prism-cli mock openapi.yaml        # un serveur qui répond avec les exemples du contrat
npx @redocly/cli lint openapi.yaml                # erreurs et oublis du contrat
npx @redocly/cli build-docs openapi.yaml          # une page de documentation
""", "terminal.sh", size="sm") + co("tip", "L’équipe front commence le premier jour", "Elle travaille sur le faux serveur. Le jour où le vrai est prêt, seule l’adresse change."))
S.section("Un changement casse-t-il un client ?", js("""
const avant = { requis: ["nom"], reponse: { id: "integer", nom: "string", prix: "string" } };
const apres = { requis: ["nom", "ville"], reponse: { id: "integer", nom: "string", prix: "number", photo: "string" } };

function ruptures(a, b) {
  const r = [];
  for (const c of b.requis) if (!a.requis.includes(c)) r.push(`champ demandé en plus : ${c}`);
  for (const [c, t] of Object.entries(a.reponse)) {
    if (!(c in b.reponse)) r.push(`champ retiré de la réponse : ${c}`);
    else if (b.reponse[c] !== t) r.push(`type changé : ${c}, ${t} → ${b.reponse[c]}`);
  }
  return r;
}
console.log(ruptures(avant, apres));
""", "ruptures.js", size="sm") + tbl(["Sans danger", "Rupture"], [["ajouter un champ facultatif en entrée", "rendre un champ obligatoire"], ["ajouter un champ en sortie", "retirer ou renommer un champ"], ["ajouter une route", "changer un type ou un code de statut"]]) + co("info", "oasdiff", "Cet outil compare deux contrats et fait échouer la CI devant une rupture. Notre fonction montre seulement l’idée."))

S.vote("Rupture ou pas ?", "L’API ajoute un champ <code>photo</code> dans la réponse de <code>/produits/4</code>.", ["Rupture : il faut une version 2", "Sans danger pour un client qui ignore l’inconnu", "Interdit par OpenAPI", "Il faut prévenir six mois avant"], "B", "Un client bien écrit ignore ce qu’il ne connaît pas. C’est ce qui permet à une API d’évoluer.")
S.exercise(1, "Décrire une création", "<p>Écrivez la description de <code>POST /produits</code> : corps, réponse 201 et réponse 422.</p>", fichier("""
/produits:
  post:
    operationId: creerProduit
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            additionalProperties: false
            required: [nom, prix]
            properties:
              nom: { type: string, minLength: 2, maxLength: 80 }
              prix: { type: string, pattern: "^\\\\d+\\\\.\\\\d{2}$" }
    responses:
      "201":
        description: Créé
        headers: { Location: { schema: { type: string } } }
        content: { application/json: { schema: { $ref: "#/components/schemas/Produit" } } }
      "422": { description: Valeurs refusées }
""", "openapi.yaml", size="xs"), 10)
S.exercise(2, "Quel style ?", "<p>(a) API ouverte à des centaines de partenaires, (b) deux services internes qui échangent 5 000 messages par seconde, (c) la réponse d’un assistant qui s’affiche mot par mot, (d) prévenir la boutique qu’un colis est livré.</p>", corr(["(a) REST : simple, connu, facile à mettre en cache", "(b) gRPC, ou une file de messages", "(c) SSE : un flux dans un seul sens", "(d) webhook"]), 5)
S.exercise(3, "Changer sans casser", "<p>Le champ <code>nom</code> doit devenir <code>titre</code>. Donnez les étapes.</p>", corr(["Ajouter <code>titre</code>, garder <code>nom</code>, avec la même valeur.", "Marquer <code>nom</code> <code>deprecated: true</code> et l’annoncer avec une date.", "Mesurer qui lit encore <code>nom</code>, si possible par client.", "Prévenir ces clients.", "Retirer <code>nom</code> dans la version suivante de l’API."]), 6)
S.section("Projet Souqly · étape 1", project("Écrivez le contrat de Souqly.", ["Décrivez les routes des produits et des commandes, erreurs comprises.", "Vérifiez le fichier avec Redocly.", "Produisez les types et un faux serveur.", "Comparez l’ancien et le nouveau contrat dans la CI."],
    "retirer un champ du contrat fait échouer la pull request."), tag="Projet")
S.section("L’essentiel", ul(["Un contrat lisible par les machines, une seule source.", "Les erreurs y sont décrites comme les succès.", "Types, documentation et faux serveur en découlent.", "On ajoute librement, on retire avec un délai."]), tag="Résumé")

QUIZ = [
    ("Que décrit un fichier OpenAPI ?", ["Les commandes qui installent une API", "Les routes, entrées et réponses d’une API", "Le style des pages web", "Les règles du pare-feu"], 1, "C’est le contrat entre l’API et ses clients."),
    ("Quel changement casse un client ?", ["Rendre un champ d’entrée facultatif", "Rendre un champ d’entrée obligatoire", "Ajouter un champ en sortie", "Corriger une description"], 1, "Les anciennes requêtes, sans ce champ, sont maintenant refusées."),
    ("À quoi sert un faux serveur ?", ["À tromper les attaquants", "À développer le client avant la vraie API", "À remplacer la vraie API en cas de panne", "À sauvegarder les réponses"], 1, "Il répond selon le contrat."),
    ("Pourquoi donner un montant en texte ?", ["Pour cacher le prix", "Pour garder ses décimales exactes", "Parce que JSON interdit les nombres", "Pour le traduire"], 1, "Un nombre à virgule flottante peut perdre en précision."),
    ("Quel style convient au flux mot par mot d’un assistant ?", ["SSE", "SOAP", "Un fichier CSV", "Un webhook"], 0, "Server-Sent Events envoie un flux du serveur vers le client."),
    ("Que fait un bon client devant un champ inconnu ?", ["Il s’arrête avec une erreur", "Il l’ignore", "Il le renvoie au serveur", "Il efface sa mémoire"], 1, "C’est ce qui laisse l’API grandir."),
]
