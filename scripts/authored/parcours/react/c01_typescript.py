"""React et TypeScript · 1 : les types essentiels."""
from wk import *

S = Session("react-typescript", "c01-typescript-essentiel", "TypeScript : l’essentiel",
            "Décrire les données, laisser l’éditeur trouver les erreurs, lire ses messages", part="TypeScript")

S.section("Une erreur trouvée avant le client",
    lead("Le même code, en JavaScript puis en TypeScript. L’API rend <code>artisan</code>, mais on a écrit <code>artisant</code>.")
    + js("""
const produit = { nom: "Bol bleu", artisan: { nom: "Amina" } };

try { console.log(produit.artisant.nom); }
catch (e) { console.log(e.message); }            // vu par le client, un soir
""", "fiche.js") + types("""
const produit = { nom: "Bol bleu", artisan: { nom: "Amina" } };

console.log(produit.artisant.nom);
""", "fiche.ts") + goals(["écrire les types d’objets, de tableaux et de fonctions ;", "traiter une valeur qui peut manquer ;", "lire un message du compilateur ;", "savoir ce que TypeScript ne vérifie pas."]))

S.chapter("Les types de base", "Du JavaScript, avec des étiquettes")
S.section("TypeScript, en une image", boxes([("produits.ts", "avec des types"), ("Vérification", "tsc", AMBER), ("produits.js", "sans les types"), ("Navigateur", "exécute", GREEN)], label="De TypeScript à JavaScript")
    + co("key", "Les types disparaissent", "Le navigateur ne reçoit que du JavaScript. Les types servent avant : à l’éditeur, au compilateur, à la personne qui lit. Ils ne vérifient donc rien pendant l’exécution."), tag="Animé")
S.section("Écrire moins, déduire plus", types("""
const nom = "Tajine émaillé";              // déduit : "Tajine émaillé"
let stock = 12;                            // déduit : number
const villes = ["Fès", "Rabat"];           // déduit : string[]

function prixTtc(prix: number, taux = 0.2): number {
  return prix * (1 + taux);
}

stock = "douze";
prixTtc("180");
villes.push(3);
""", "bases.ts") + co("tip", "Où mettre des types ?", "Aux frontières : paramètres des fonctions, réponses d’API, props. À l’intérieur, TypeScript déduit seul. Passez la souris sur un nom pour voir son type."))
S.section("Décrire un objet", types("""
type Artisan = { id: number; nom: string; ville: string };

type Produit = {
  readonly id: number;
  nom: string;
  prix: number;
  artisan: Artisan;
  description?: string;                    // peut manquer
};

const p: Produit = { id: 1, nom: "Bol", prix: 60, artisan: { id: 1, nom: "Amina", ville: "Fès" } };
p.id = 2;
const q: Produit = { id: 2, nom: "Vase", prix: 90 };
const r: Produit = { ...p, id: 3, pirx: 95 };
""", "objets.ts") + co("def", "type ou interface ?", "Pour un objet, les deux conviennent. Ce cours utilise <code>type</code>, qui sait aussi décrire des unions."))

S.chapter("Les valeurs incertaines", "Là où naissent la plupart des bugs")
S.section("Une valeur qui peut manquer", types("""
type Produit = { nom: string; description?: string };

function resume(p: Produit) {
  return p.description.slice(0, 20);
}

function resumeSur(p: Produit) {
  return p.description?.slice(0, 20) ?? "Pas encore de description";
}

const produits: Produit[] = [];
console.log(produits[0].nom);
""", "absent.ts") + tbl(["Écriture", "Effet"], [["<code>a?.b</code>", "rend <code>undefined</code> si a manque"], ["<code>a ?? b</code>", "b si a est <code>null</code> ou <code>undefined</code>, mais garde 0 et le texte vide"], ["<code>if (!a) return</code>", "après cette ligne, a est présent"], ["<code>a!</code>", "« crois-moi » : aucune vérification, <b>à éviter</b>"]]) + caption("La dernière erreur vient de l’option noUncheckedIndexedAccess, à activer dans vos projets."))
S.section("Une liste fermée de valeurs", types("""
type Statut = "en attente" | "payée" | "livrée" | "annulée";

const LIBELLES: Record<Statut, string> = {
  "en attente": "En préparation",
  "payée": "Payée",
  "livrée": "Livrée",
};

function peutAnnuler(s: Statut) {
  return s === "en attente" || s === "payee";
}
""", "statut.ts") + co("key", "Deux erreurs réelles", "Un libellé oublié et une faute d’accent. Avec un simple <code>string</code>, aucune n’aurait été vue. C’est plus léger qu’un <code>enum</code>, et cela convient aux données JSON."))
S.section("any, unknown, never", tbl(["Type", "Signifie", "Usage"], [["<code>any</code>", "ne vérifie plus rien", "à éviter : il se propage"], ["<code>unknown</code>", "je ne sais pas encore", "une donnée venue de l’extérieur"], ["<code>never</code>", "impossible", "un cas qui ne doit pas arriver"]])
    + types("""
function longueur(x: unknown) {
  return x.length;
}
function longueurSure(x: unknown): number {
  if (typeof x === "string" || Array.isArray(x)) return x.length;
  return 0;
}
""", "inconnu.ts"))

S.chapter("Les fonctions et le projet", "Mettre tout cela en place")
S.section("Typer une fonction", types("""
type Ligne = { prix: number; quantite: number };
type Tri<T> = (a: T, b: T) => number;

const total = (lignes: readonly Ligne[]): number =>
  lignes.reduce((s, l) => s + l.prix * l.quantite, 0);

const parPrix: Tri<Ligne> = (a, b) => a.prix - b.prix;

async function charger(id: number): Promise<Ligne> {
  const r = await fetch(`/api/lignes/${id}`);
  return r.json();                       // accepté sans preuve !
}

const l = charger(1);
console.log(l.prix);
""", "fonctions.ts") + co("warn", "await oublié", "Le message dit que <code>prix</code> n’existe pas sur <code>Promise&lt;Ligne&gt;</code> : il manque <code>await</code>. Et <code>r.json()</code> rend <code>any</code> : le chapitre 2 montre comment vérifier vraiment."))
S.section("Lire un message long", types("""
type Produit = { nom: string; artisan: { nom: string; ville: string } };
const afficher = (liste: Produit[]) => liste.map((p) => p.nom);

const recus = [{ nom: "Bol", artisan: { nom: "Amina", ville: 30000 } }];
afficher(recus);
""", "message.ts") + corr(["Trouvez le fichier et la ligne.", "Lisez la <b>dernière</b> ligne du message : c’est la plus précise.", "« Type X is not assignable to type Y » : vous donnez X, on attend Y.", "Remontez : où cette valeur est-elle née ? L’erreur est souvent là, pas à la ligne signalée."], animate=False))
S.section("Créer le projet", code("""
npm create vite@latest souqly-web -- --template react-ts
cd souqly-web && npm install
npm run dev
npx tsc -b          # vérifier les types : Vite, lui, ne le fait pas
""", "terminal", lang="bash") + tbl(["Dans tsconfig", "Effet"], [["<code>strict: true</code>", "le mode sérieux ; déjà actif dans ce modèle"], ["<code>noUncheckedIndexedAccess</code>", "<code>liste[0]</code> peut être <code>undefined</code>"], ["<code>noEmit</code>", "vérifie sans produire de fichier"]]) + co("tip", "Un projet JavaScript existant", "Renommez un fichier à la fois en <code>.ts</code>, en commençant par ceux qui ne dépendent d’aucun autre."))

S.vote("Que vérifie TypeScript ?", "Une API rend { prix: \"180\" } alors que votre type annonce prix: number. Que se passe-t-il à l’exécution ?", ["Une erreur de TypeScript", "La valeur est convertie", "Rien : prix est un texte, et l’erreur viendra plus tard", "La page ne s’affiche pas"], "C", "Les types ont disparu. Il faut valider la réponse à l’entrée, avec Zod par exemple.")
S.exercise(1, "Écrire les types", "<p>Décrivez un panier : des lignes (produit, quantité), un code de réduction facultatif, et un mode de livraison parmi « domicile », « relais » et « retrait ».</p>", types("""
type Livraison = "domicile" | "relais" | "retrait";
type Produit = { id: number; nom: string; prix: number };
type LignePanier = { produit: Produit; quantite: number };
type Panier = { lignes: LignePanier[]; livraison: Livraison; codeReduction?: string };

const panier: Panier = { lignes: [{ produit: { id: 2, nom: "Bol", prix: 60 }, quantite: 4 }], livraison: "relais" };
""", "panier.ts"), 6)
S.exercise(2, "Corriger sans tricher", "<p>Faites accepter ce code sans <code>any</code>, sans <code>as</code> et sans <code>!</code>.</p>" + types("""
type Client = { nom: string; ville: string | null };
const clients: Client[] = [{ nom: "Nadia", ville: "Rabat" }, { nom: "Omar", ville: null }];

const villes: string[] = clients.map((c) => c.ville);
const nadia = clients.find((c) => c.nom === "Nadia");
console.log(nadia.ville.toUpperCase());
""", "a_corriger.ts"), types("""
type Client = { nom: string; ville: string | null };
const clients: Client[] = [{ nom: "Nadia", ville: "Rabat" }, { nom: "Omar", ville: null }];

const villes: string[] = clients.map((c) => c.ville).filter((v) => v !== null);
const nadia = clients.find((c) => c.nom === "Nadia");
console.log(nadia?.ville?.toUpperCase() ?? "ville inconnue");
""", "corrige.ts") + co("tip", "filter comprend", "Depuis TypeScript 5.5, <code>filter((v) =&gt; v !== null)</code> retire aussi <code>null</code> du type."), 8)
S.exercise(3, "Dériver au lieu de recopier", "<p>À partir de <code>Produit</code>, obtenez le type d’un formulaire de création (sans <code>id</code>) et celui d’une modification partielle.</p>", types("""
type Produit = { id: number; nom: string; prix: number; stock: number };

type NouveauProduit = Omit<Produit, "id">;
type Modification = Partial<NouveauProduit>;
type Apercu = Pick<Produit, "id" | "nom">;

const m: Modification = { prix: 95 };
const n: NouveauProduit = { nom: "Vase", prix: 90 };
""", "deriver.ts") + co("key", "Une seule source", "Quand <code>Produit</code> gagne un champ, les autres types suivent, et le compilateur montre chaque endroit à compléter."), 8)
S.section("Projet Souqly · étape 1", project("Vous commencez le site de votre boutique.", ["Créez <code>souqly-web</code> avec le modèle <code>react-ts</code>.", "Écrivez <code>types.ts</code> : Produit, Artisan, Commande, Statut.", "Écrivez trois fonctions : total du panier, produits disponibles, libellé d’un statut.", "Ajoutez <code>tsc -b</code> à l’intégration continue."],
    "<code>tsc -b</code> passe, sans aucun <code>any</code> dans <code>src/</code>."), tag="Projet")
S.section("L’essentiel", ul(["Typer les frontières, laisser déduire le reste.", "Une union de textes vaut mieux qu’un <code>string</code>.", "<code>?.</code> et <code>??</code> pour une valeur qui peut manquer.", "Les types ne vérifient pas les données reçues à l’exécution."]), tag="Résumé")

QUIZ = [
    ("Que devient un type TypeScript dans le navigateur ?", ["Il est vérifié à chaque appel", "Il disparaît", "Il devient une classe", "Il est envoyé en JSON"], 1, "Seul du JavaScript est exécuté. Les types servent avant l’exécution."),
    ("Que rend 0 ?? 10 ?", ["10", "0", "undefined", "Une erreur"], 1, "?? ne remplace que null et undefined. Avec ||, on aurait obtenu 10."),
    ("Quel type pour une donnée dont on ne connaît pas encore la forme ?", ["any", "unknown", "never", "object[]"], 1, "unknown oblige à vérifier avant d’utiliser ; any désactive le contrôle."),
    ("Que signifie prix?: number ?", ["prix est un nombre ou une erreur", "prix peut être absent", "prix est toujours 0", "prix est en lecture seule"], 1, "À la lecture, son type est number | undefined."),
    ("Que produit Omit<Produit, \"id\"> ?", ["Un produit sans la propriété id", "Seulement id", "Toutes les propriétés facultatives", "Une erreur"], 0, "Omit retire des propriétés, Pick en garde, Partial les rend facultatives."),
    ("Dans un long message d’erreur, que lire d’abord ?", ["La première ligne, qui contient toujours la cause", "Le fichier, la ligne, puis la dernière phrase", "Le code TS", "Rien, il faut écrire as any"], 1, "La dernière phrase décrit la différence la plus précise entre ce qui est donné et ce qui est attendu."),
]
