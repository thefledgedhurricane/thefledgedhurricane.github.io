"""React et TypeScript · 2 : modéliser avec les types."""
from wk import *

S = Session("react-typescript", "c02-modeliser-avec-les-types", "Modéliser avec les types",
            "Unions discriminées, génériques et données vérifiées à l’entrée", part="TypeScript")

S.section("Rendre impossible ce qui n’a pas de sens",
    lead("Voici l’état d’une page qui charge des produits. Combien de combinaisons sont absurdes ?")
    + cols(code("""
type Etat = {
  chargement: boolean;
  erreur?: string;
  produits?: Produit[];
};
// chargement ET erreur ?
// ni chargement, ni erreur, ni produits ?
""", "avant.ts", lang="ts"), code("""
type Etat =
  | { etape: "chargement" }
  | { etape: "erreur"; message: string }
  | { etape: "pret"; produits: Produit[] };
// une seule situation à la fois
""", "apres.ts", lang="ts"))
    + goals(["écrire une union discriminée ;", "laisser TypeScript affiner un type ;", "écrire une fonction générique ;", "valider une réponse d’API et en tirer le type."]))

S.chapter("Les unions discriminées", "Un champ dit dans quel cas on est")
S.section("Affiner avec une condition", types("""
type Etat =
  | { etape: "chargement" }
  | { etape: "erreur"; message: string }
  | { etape: "pret"; produits: string[] };

function phrase(e: Etat): string {
  if (e.etape === "chargement") return "Un instant…";
  if (e.etape === "erreur") return `Problème : ${e.message}`;
  return `${e.produits.length} produits`;          // ici, forcément "pret"
}

const faux = (e: Etat) => e.produits.length;
""", "etat.ts") + co("def", "Discriminant", "Le champ commun, ici <code>etape</code>, a une valeur différente dans chaque cas. Après un test sur ce champ, TypeScript connaît les autres."))
S.section("N’oublier aucun cas", types("""
type Paiement =
  | { mode: "carte"; quatreDerniers: string }
  | { mode: "livraison" }
  | { mode: "virement"; reference: string };

function libelle(p: Paiement): string {
  switch (p.mode) {
    case "carte":     return `Carte •••• ${p.quatreDerniers}`;
    case "livraison": return "À la livraison";
    default: {
      const oubli: never = p;                     // un cas n'est pas traité
      return oubli;
    }
  }
}
""", "paiement.ts") + co("key", "Le compilateur tient la liste", "Quelqu’un ajoute « virement ». Le compilateur montre aussitôt chaque <code>switch</code> à compléter. Sans <code>never</code>, on l’aurait appris par un client."))
S.section("D’autres façons d’affiner", tbl(["Test", "Affine"], [["<code>typeof x === \"string\"</code>", "les types simples"], ["<code>x instanceof Error</code>", "les classes"], ["<code>\"message\" in x</code>", "un objet qui a cette propriété"], ["<code>Array.isArray(x)</code>", "les tableaux"], ["<code>x != null</code>", "retire <code>null</code> et <code>undefined</code>"]])
    + js("""
function messageDe(e: unknown): string {
  if (e instanceof Error) return e.message;
  if (typeof e === "string") return e;
  return "Erreur inconnue";
}
for (const e of [new Error("réseau"), "stock", 42]) console.log(messageDe(e));
""", "message_de.ts") + caption("Dans un catch, l’erreur est de type unknown : en JavaScript, on peut lancer n’importe quelle valeur."))

S.chapter("Les génériques", "Un type en paramètre")
S.section("Garder l’information", types("""
function premierAny(liste: any[]) { return liste[0]; }
function premier<T>(liste: readonly T[]): T | undefined { return liste[0]; }

const a = premierAny([{ nom: "Bol" }]);
a.prixx.oups;                                    // accepté : any ne protège plus

const b = premier([{ nom: "Bol", prix: 60 }]);
b?.prix.toFixed(2);                              // connu : number
b?.prixx;
""", "premier.ts") + co("def", "T", "Une place vide, remplie à chaque appel. <code>useState&lt;Produit[]&gt;</code>, <code>Promise&lt;Client&gt;</code> et <code>Array&lt;string&gt;</code> sont des génériques que vous utilisez déjà."))
S.section("Une contrainte sur T", types("""
function indexer<T extends { id: number }>(liste: readonly T[]): Map<number, T> {
  return new Map(liste.map((x) => [x.id, x]));
}
function trierPar<T, C extends keyof T>(liste: readonly T[], champ: C): T[] {
  return liste.toSorted((x, y) => (x[champ] < y[champ] ? -1 : x[champ] > y[champ] ? 1 : 0));
}

const produits = [{ id: 2, nom: "Bol", prix: 60 }, { id: 1, nom: "Vase", prix: 90 }];
indexer(produits).get(1)?.nom;
trierPar(produits, "prix");
trierPar(produits, "couleur");
indexer([{ nom: "sans id" }]);
""", "contraintes.ts") + co("tip", "Quand écrire un générique ?", "Quand le <b>même</b> type relie une entrée et une sortie. Si T n’apparaît qu’une fois, un type simple suffit."))

S.chapter("La frontière avec l’extérieur", "Un type ne prouve rien : on vérifie")
S.section("Le mensonge de as", js("""
type Produit = { id: number; nom: string; prix: number };

const recu = JSON.parse('{ "id": 1, "nom": "Bol", "prix": "60.00" }') as Produit;

console.log("prix :", recu.prix, "| type réel :", typeof recu.prix);
console.log("avec 10 dirhams de port :", recu.prix + 10);
""", "mensonge.ts") + co("warn", "60.0010 dirhams", "<code>as</code> demande au compilateur de se taire. Le serveur a envoyé un texte, comme le fait PostgreSQL pour <code>numeric</code>, et le calcul est faux sans aucune erreur."))
S.section("Un schéma, et le type en cadeau", js("""
import { z } from "zod";

const Produit = z.object({ id: z.number(), nom: z.string(), prix: z.coerce.number().positive() });
type Produit = z.infer<typeof Produit>;            // { id: number; nom: string; prix: number }

async function lire<T>(url: string, schema: z.ZodType<T>, f = fetch): Promise<T> {
  const r = await f(url);
  if (!r.ok) throw new Error(`Réponse ${r.status}`);
  const v = schema.safeParse(await r.json());
  if (!v.success) throw new Error(`Réponse inattendue : ${v.error.issues[0]?.path.join(".")}`);
  return v.data;
}

const faux = (corps: unknown) => (async () => Response.json(corps)) as typeof fetch;
const p: Produit = await lire("/api/produits/1", Produit, faux({ id: 1, nom: "Bol", prix: "60.00" }));
console.log(p.prix + 10);
console.log(await lire("/api/produits/1", Produit, faux({ id: 1, titre: "Bol", prix: 60 })).catch((e) => e.message));
""", "lire.ts", size="xs") + co("key", "Vérifier une fois, à l’entrée", "Le schéma contrôle la donnée réelle, et le type en est tiré : les deux ne peuvent plus se contredire. Au-delà de cette fonction, tout le code peut faire confiance aux types."))
S.section("Partager les types avec l’API", tbl(["Solution", "Principe", "Convient à"], [["OpenAPI", "<code>openapi-typescript</code> produit les types depuis le contrat", "une API publique, plusieurs langages"], ["un paquet commun", "les mêmes schémas Zod des deux côtés", "un dépôt qui contient l’API et le site"], ["tRPC", "le site connaît les types des fonctions du serveur", "une seule équipe, tout en TypeScript"]]))

S.vote("Quel modèle ?", "Un colis est soit « en préparation », soit « expédié » avec un numéro de suivi, soit « livré » avec une date. Quelle est la meilleure description ?", ["Un objet avec suivi?: string et date?: string", "Une union de trois objets avec un champ etat", "Trois booléens", "Un string"], "B", "Avec l’union, un colis expédié sans numéro de suivi ne peut pas exister dans le code.")
S.exercise(1, "Modéliser un résultat", "<p>Écrivez un type <code>Resultat&lt;T&gt;</code> pour une opération qui réussit avec une valeur ou échoue avec un message, puis une fonction qui l’utilise.</p>", js("""
type Resultat<T> = { ok: true; valeur: T } | { ok: false; message: string };

function lireQuantite(texte: string): Resultat<number> {
  const n = Number(texte);
  if (texte.trim() === "" || !Number.isInteger(n)) return { ok: false, message: "Un nombre entier est attendu" };
  if (n < 1 || n > 10) return { ok: false, message: "De 1 à 10 pièces" };
  return { ok: true, valeur: n };
}

for (const t of ["3", "", "2.5", "40"]) {
  const r = lireQuantite(t);
  console.log(JSON.stringify(t), "→", r.ok ? r.valeur : r.message);
}
""", "resultat.ts") + co("key", "Impossible d’oublier l’échec", "On ne peut lire <code>valeur</code> qu’après avoir testé <code>ok</code>."), 8)
S.exercise(2, "Rendre générique", "<p>Transformez cette fonction pour qu’elle groupe n’importe quelle liste, avec une clé texte.</p>" + code("""
function parVille(clients: Client[]) {
  const r: Record<string, Client[]> = {};
  for (const c of clients) (r[c.ville] ??= []).push(c);
  return r;
}
""", "par_ville.ts", lang="ts"), js("""
function grouper<T>(liste: readonly T[], cle: (x: T) => string): Map<string, T[]> {
  const r = new Map<string, T[]>();
  for (const x of liste) {
    const groupe = r.get(cle(x));
    if (groupe) groupe.push(x); else r.set(cle(x), [x]);
  }
  return r;
}

const artisans = [{ nom: "Amina", ville: "Fès" }, { nom: "Salma", ville: "Fès" }, { nom: "Brahim", ville: "Essaouira" }];
for (const [ville, a] of grouper(artisans, (x) => x.ville)) console.log(ville, ":", a.map((x) => x.nom).join(", "));
""", "grouper.ts") + co("tip", "Déjà dans la langue", "<code>Map.groupBy(artisans, (x) =&gt; x.ville)</code> fait la même chose dans les moteurs récents."), 10)
S.exercise(3, "Trouver la fausse sécurité", "<p>Ce code passe la vérification des types. Donnez trois données reçues qui le font échouer.</p>" + code("""
type Commande = { id: number; client: { nom: string }; lignes: { prix: number }[] };
const c = (await reponse.json()) as Commande;
titre.textContent = c.client.nom.toUpperCase();
total.textContent = c.lignes.reduce((s, l) => s + l.prix, 0).toFixed(2);
""", "commande.ts", lang="ts"), corr(["<code>{ \"title\": \"Connectez-vous\" }</code> : une réponse 401 en JSON, sans <code>client</code>.", "<code>client: null</code>, pour un compte supprimé.", "<code>prix: \"60.00\"</code> : la somme devient un texte, et <code>toFixed</code> n’existe pas.", "Correction : tester <code>reponse.ok</code>, puis valider avec un schéma."]), 6)
S.section("Projet Souqly · étape 2", project("Donnez au site une seule porte d’entrée pour les données.", ["Écrivez les schémas Zod des réponses de votre API.", "Écrivez <code>api.ts</code> avec une fonction <code>lire</code> qui valide.", "Décrivez l’état d’une page avec une union.", "Changez un nom de champ dans l’API et observez le message."],
    "une réponse inattendue donne un message clair, à un seul endroit du code."), tag="Projet")
S.section("L’essentiel", ul(["Une union discriminée rend les états absurdes impossibles.", "<code>never</code> signale le cas oublié.", "Un générique relie le type d’entrée et celui de sortie.", "<code>as</code> ne vérifie rien : on valide à la frontière."]), tag="Résumé")

QUIZ = [
    ("Qu’est-ce qui caractérise une union discriminée ?", ["Un champ commun à valeur différente dans chaque cas", "Des champs tous facultatifs, remplis selon le cas", "Une classe mère", "Un tableau de types"], 0, "Tester ce champ suffit à connaître les autres."),
    ("À quoi sert const oubli: never = x dans un default ?", ["À arrêter le programme si une valeur inconnue arrive du serveur", "À provoquer une erreur de compilation si un cas n’est pas traité", "À vider x", "À convertir x"], 1, "S’il reste un cas possible, x n’est pas de type never et le compilateur le signale."),
    ("Que fait donnees as Produit ?", ["Il vérifie la forme", "Il convertit chaque valeur vers le type annoncé", "Il demande au compilateur de croire que c’est un Produit", "Il crée une copie"], 2, "Aucune vérification n’a lieu à l’exécution."),
    ("Que donne z.infer<typeof Schema> ?", ["Une valeur par défaut", "Le type TypeScript qui correspond au schéma", "La liste des erreurs trouvées dans la donnée", "Un formulaire"], 1, "Le type et la vérification viennent de la même source."),
    ("Quand un générique est-il utile ?", ["Toujours", "Quand un même type relie l’entrée et la sortie", "Pour éviter les types", "Quand on ne connaît pas encore le type exact"], 1, "Il garde l’information que any ferait perdre."),
    ("Quel est le type de e dans catch (e) en mode strict ?", ["Error", "any", "unknown", "string"], 2, "On peut lancer n’importe quelle valeur : il faut affiner avant de lire message."),
]
