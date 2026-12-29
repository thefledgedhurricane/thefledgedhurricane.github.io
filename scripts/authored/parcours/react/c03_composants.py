"""React et TypeScript · 3 : composants et état."""
from wk import *

S = Session("react-typescript", "c03-composants-et-etat", "Composants et état typés",
            "Props, événements, état minimal et useReducer pour un panier", part="Construire l’interface")

S.section("Reprendre là où le cours de web s’est arrêté",
    lead("Vous savez écrire un composant, une liste et un <code>useState</code>. Ce chapitre ajoute les types, puis traite un état qui grandit.")
    + composant("""
type Props = { nom: string; prix: number; stock?: number };

export function CarteProduit({ nom, prix, stock = 0 }: Props) {
  return (
    <article>
      <h3>{nom}</h3>
      <p>{prix.toLocaleString("fr-MA")} DH</p>
      {stock === 0 && <p>Épuisé</p>}
    </article>
  );
}
""", "CarteProduit.tsx", "render(<><CarteProduit nom='Babouches' prix={150} /><CarteProduit nom='Bol bleu' prix={60} stock={40} /></>); console.log(html().replaceAll('</article>', '</article>\\n').trim());")
    + goals(["typer les props et les événements ;", "garder l’état au plus petit ;", "regrouper les changements avec useReducer ;", "reconnaître une mutation cachée."]))

S.chapter("Des composants bien typés", "Le contrat est écrit")
S.section("L’éditeur surveille l’appel", types("""
import type { ReactNode } from "react";

type BoutonProps = {
  children: ReactNode;                              // texte, éléments, liste…
  variante?: "principal" | "discret";
  onClick: () => void;
};
function Bouton({ children, variante = "principal", onClick }: BoutonProps) {
  return <button className={variante} onClick={onClick}>{children}</button>;
}

const a = <Bouton variante="rouge" onClick={() => {}}>Payer</Bouton>;
const b = <Bouton>Payer</Bouton>;
""", "Bouton.tsx") + co("tip", "Prolonger un élément HTML", "<code>type Props = ComponentProps&lt;\"button\"&gt; &amp; { variante?: … }</code> accepte aussi <code>disabled</code>, <code>type</code> et <code>aria-label</code>, sans les recopier."))
S.section("Les événements", composant("""
import { useState, type ChangeEvent, type SubmitEvent } from "react";

export function Recherche({ onChercher }: { onChercher: (texte: string) => void }) {
  const [texte, setTexte] = useState("");

  function changer(e: ChangeEvent<HTMLInputElement>) { setTexte(e.target.value); }
  function envoyer(e: SubmitEvent<HTMLFormElement>) {
    e.preventDefault();
    onChercher(texte.trim());
  }
  return (
    <form onSubmit={envoyer}>
      <label>Rechercher <input value={texte} onChange={changer} /></label>
      <button disabled={!texte.trim()}>Chercher</button>
    </form>
  );
}
""", "Recherche.tsx", "render(<Recherche onChercher={(t) => console.log('onChercher reçoit :', t)} />);\nconsole.log('bouton désactivé :', (screen.getByRole('button') as HTMLButtonElement).disabled);\nawait user.type(screen.getByLabelText('Rechercher'), ' tapis ');\nawait user.click(screen.getByRole('button'));")
    + co("tip", "Trouver le bon type", "Écrivez d’abord la fonction dans le JSX : <code>onChange={(e) =&gt; …}</code>. Le type est déduit ; la souris sur <code>e</code> vous donne son nom."))

S.chapter("Un état minimal", "Ce que l’on peut calculer ne se stocke pas")
S.section("Trop d’état", cols(code("""
const [produits, setProduits] = useState<Produit[]>([]);
const [texte, setTexte] = useState("");
const [visibles, setVisibles] = useState<Produit[]>([]);
const [nombre, setNombre] = useState(0);

useEffect(() => {
  const v = produits.filter((p) => p.nom.includes(texte));
  setVisibles(v);
  setNombre(v.length);
}, [produits, texte]);
""", "avant.tsx", lang="tsx", size="xs"), code("""
const [produits, setProduits] = useState<Produit[]>([]);
const [texte, setTexte] = useState("");

const visibles = produits.filter((p) => p.nom.includes(texte));
const nombre = visibles.length;
""", "apres.tsx", lang="tsx", size="xs")) + co("key", "Trois questions", "Cette valeur vient-elle des props ? Reste-t-elle la même ? Peut-elle se calculer depuis le reste ? Un seul « oui », et ce n’est pas un état. La version de gauche affiche en plus une liste périmée pendant un rendu."))
S.section("L’état est une photo", composant("""
import { useState } from "react";

export function Compteur() {
  const [n, setN] = useState(0);
  return (
    <>
      <output>{n}</output>
      <button onClick={() => { setN(n + 1); setN(n + 1); setN(n + 1); }}>valeur</button>
      <button onClick={() => { setN((x) => x + 1); setN((x) => x + 1); setN((x) => x + 1); }}>fonction</button>
    </>
  );
}
""", "Compteur.tsx", "render(<Compteur />); const lire = () => screen.getByRole('status').textContent;\nawait user.click(screen.getByText('valeur')); console.log('après « valeur »   :', lire());\nawait user.click(screen.getByText('fonction')); console.log('après « fonction » :', lire());") + co("key", "Pourquoi 1, puis 4 ?", "Pendant un clic, <code>n</code> garde sa valeur : trois fois « mets 0 + 1 ». La forme fonction reçoit la valeur la plus récente : elle ajoute vraiment 3."))
S.section("Ne jamais modifier sur place", composant("""
import { useState } from "react";
type Ligne = { id: number; nom: string; quantite: number };

export function Panier({ depart }: { depart: Ligne[] }) {
  const [lignes, setLignes] = useState(depart);
  const plusFaux = () => { lignes[0]!.quantite++; setLignes(lignes); };
  const plus = (id: number) =>
    setLignes((ls) => ls.map((l) => (l.id === id ? { ...l, quantite: l.quantite + 1 } : l)));
  return (
    <>
      <output>{lignes[0]?.quantite}</output>
      <button onClick={plusFaux}>faux</button><button onClick={() => plus(1)}>juste</button>
    </>
  );
}
""", "Panier.tsx", "render(<Panier depart={[{ id: 1, nom: 'Bol', quantite: 1 }]} />); const lire = () => screen.getByRole('status').textContent;\nawait user.click(screen.getByText('faux')); console.log('affiché après « faux »  :', lire());\nawait user.click(screen.getByText('juste')); console.log('affiché après « juste » :', lire());") + co("warn", "Le clic fantôme", "La mutation a bien changé la donnée, mais React compare les références : même tableau, pas de nouveau rendu. L’erreur ressort plus tard, avec un saut de 1 à 3."))

S.chapter("useReducer", "Un seul endroit pour toutes les règles")
S.section("Le panier comme une suite d’actions", js("""
export type Ligne = { id: number; nom: string; prix: number; quantite: number };
export type Action =
  | { type: "ajoute"; produit: { id: number; nom: string; prix: number } }
  | { type: "quantite"; id: number; quantite: number }
  | { type: "vide" };

export function panierReducer(lignes: Ligne[], a: Action): Ligne[] {
  switch (a.type) {
    case "ajoute": {
      const deja = lignes.some((l) => l.id === a.produit.id);
      return deja
        ? lignes.map((l) => (l.id === a.produit.id ? { ...l, quantite: Math.min(l.quantite + 1, 10) } : l))
        : [...lignes, { ...a.produit, quantite: 1 }];
    }
    case "quantite":
      return a.quantite <= 0 ? lignes.filter((l) => l.id !== a.id)
        : lignes.map((l) => (l.id === a.id ? { ...l, quantite: Math.min(a.quantite, 10) } : l));
    case "vide": return [];
  }
}

const bol = { id: 2, nom: "Bol", prix: 60 }, sac = { id: 3, nom: "Sac", prix: 450 };
const actions: Action[] = [{ type: "ajoute", produit: bol }, { type: "ajoute", produit: bol },
  { type: "ajoute", produit: sac }, { type: "quantite", id: 2, quantite: 0 }];
let etat: Ligne[] = [];
for (const a of actions) {
  etat = panierReducer(etat, a);
  console.log(a.type.padEnd(9), etat.map((l) => `${l.quantite} × ${l.nom}`).join(", "));
}
""", "panier.ts", size="xs") + co("key", "Une fonction pure", "Même état et même action donnent toujours le même résultat. Elle se teste sans React, sans page et sans clic."))
S.section("L’utiliser dans un composant", code("""
const [lignes, envoyer] = useReducer(panierReducer, []);
const total = lignes.reduce((s, l) => s + l.prix * l.quantite, 0);

<button onClick={() => envoyer({ type: "ajoute", produit })}>Ajouter</button>
<button onClick={() => envoyer({ type: "vide" })}>Vider le panier</button>
""", "extrait", lang="tsx") + tbl(["", "useState", "useReducer"], [["Convient à", "une valeur simple", "plusieurs changements liés"], ["Les règles sont", "dans chaque gestionnaire", "dans une seule fonction"], ["Se teste", "avec le composant", "seul"]]))
S.section("Où placer l’état ?", tbl(["L’état sert à…", "Il va dans…"], [["un seul composant", "ce composant"], ["deux voisins", "leur parent commun"], ["toute l’application (client connecté, langue)", "un contexte, au chapitre 4"], ["une page que l’on veut partager (filtres, page 3)", "<b>l’adresse</b>, au chapitre 5"], ["des données du serveur", "un cache de requêtes, au chapitre 5"]]))

S.vote("Faut-il un état ?", "Un composant reçoit lignes en props et affiche le total du panier. Où ranger le total ?", ["useState et useEffect", "Une constante calculée pendant le rendu", "localStorage", "Une variable globale"], "B", "Le total se déduit des lignes. Le stocker crée un risque de décalage, sans rien apporter.")
S.exercise(1, "Typer un composant", "<p>Écrivez <code>Etoiles</code> : elle reçoit une note de 1 à 5 et une fonction facultative <code>onNoter</code>. Sans cette fonction, les étoiles ne sont pas cliquables.</p>", composant("""
type Note = 1 | 2 | 3 | 4 | 5;
const NOTES: readonly Note[] = [1, 2, 3, 4, 5];
type Props = { note: Note; onNoter?: (n: Note) => void };

export function Etoiles({ note, onNoter }: Props) {
  if (!onNoter) return <span role="img" aria-label={`${note} sur 5`}>{"★".repeat(note)}{"☆".repeat(5 - note)}</span>;
  return (
    <div role="group" aria-label="Votre note">
      {NOTES.map((n) => (
        <button key={n} type="button" aria-label={`${n} sur 5`} aria-pressed={n === note} onClick={() => onNoter(n)}>
          {n <= note ? "★" : "☆"}
        </button>
      ))}
    </div>
  );
}
""", "Etoiles.tsx", "const r = render(<Etoiles note={4} />); console.log(html()); r.unmount();\nrender(<Etoiles note={2} onNoter={(n) => console.log('note choisie :', n)} />); await user.click(screen.getByLabelText('5 sur 5'));", size="xs"), 10)
S.exercise(2, "Trouver le bug", "<p>Le bouton « Trier » ne fait rien la première fois. Pourquoi ?</p>" + code("""
const [produits, setProduits] = useState(liste);
const trier = () => {
  produits.sort((a, b) => a.prix - b.prix);
  setProduits(produits);
};
""", "tri.tsx", lang="tsx"), corr(["<code>sort</code> modifie le tableau sur place.", "<code>setProduits</code> reçoit la même référence : React ne refait pas le rendu.", "Correction : <code>setProduits((ps) =&gt; ps.toSorted((a, b) =&gt; a.prix - b.prix))</code>.", "Mieux encore : garder seulement <code>tri: \"prix\" | \"nom\"</code> dans l’état et calculer la liste triée pendant le rendu."]), 6)
S.exercise(3, "Ajouter une réduction", "<p>Ajoutez au réducteur une action <code>reduction</code> avec un code. Le code « SOUK10 » donne 10 %, un autre code est ignoré. Quel type d’état faut-il maintenant ?</p>", js("""
type Ligne = { id: number; prix: number; quantite: number };
type Etat = { lignes: Ligne[]; taux: number };
type Action = { type: "reduction"; code: string } | { type: "vide" };
const CODES = new Map([["SOUK10", 0.1]]);

function reducteur(e: Etat, a: Action): Etat {
  switch (a.type) {
    case "reduction": return { ...e, taux: CODES.get(a.code.trim().toUpperCase()) ?? e.taux };
    case "vide": return { lignes: [], taux: 0 };
  }
}
const total = (e: Etat) => e.lignes.reduce((s, l) => s + l.prix * l.quantite, 0) * (1 - e.taux);

let e: Etat = { lignes: [{ id: 2, prix: 60, quantite: 5 }], taux: 0 };
console.log(total(e));
e = reducteur(e, { type: "reduction", code: " souk10" });
console.log(total(e));
console.log(total(reducteur(e, { type: "reduction", code: "GRATUIT" })));
""", "reduction.ts", size="xs") + co("warn", "Seulement pour l’affichage", "Les codes et les taux présents dans le navigateur sont visibles et modifiables. L’API recalcule toujours le total."), 12)
S.section("Projet Souqly · étape 3", project("Affichez votre catalogue et son panier.", ["Écrivez <code>CarteProduit</code>, <code>Recherche</code> et <code>Panier</code>, avec leurs props.", "Gérez le panier avec un réducteur dans son propre fichier.", "Limitez chaque ligne à 10 pièces et au stock disponible.", "Cherchez et retirez tout état que l’on peut calculer."],
    "le réducteur se teste seul, et aucune fonction ne modifie un tableau sur place."), tag="Projet")
S.section("L’essentiel", ul(["Les props sont un contrat vérifié à chaque appel.", "Ce qui se calcule ne se stocke pas.", "Forme fonction quand la nouvelle valeur dépend de l’ancienne.", "Toujours une nouvelle référence, jamais une mutation."]), tag="Résumé")

QUIZ = [
    ("Quel type accepte du texte, des éléments ou une liste dans children ?", ["string", "ReactNode", "HTMLElement", "any[]"], 1, "ReactNode couvre tout ce que React sait afficher."),
    ("n vaut 0. Un clic exécute setN(n + 1) trois fois. Que vaut n ensuite ?", ["3", "1", "0", "Cela dépend"], 1, "Les trois appels utilisent la même photo de n, donc 0 + 1."),
    ("Pourquoi lignes.push(x); setLignes(lignes) n’affiche-t-il rien ?", ["push est asynchrone", "La référence du tableau n’a pas changé", "Il manque une key sur chaque ligne", "Il faut un useEffect"], 1, "React compare les références ; il faut créer un nouveau tableau."),
    ("Quand préférer useReducer ?", ["Pour une case à cocher", "Quand plusieurs changements liés suivent des règles communes", "Quand l’état doit être partagé entre plusieurs pages", "Toujours"], 1, "Les règles sont réunies dans une fonction pure, facile à tester."),
    ("Où ranger une liste filtrée ?", ["Dans un état, mis à jour par useEffect", "Dans une constante calculée pendant le rendu", "Dans localStorage", "Dans une ref"], 1, "Elle se déduit de la liste et du filtre."),
    ("Que signifie variante?: \"principal\" | \"discret\" ?", ["variante est obligatoire", "variante est facultative et limitée à deux valeurs", "variante est obligatoire et vaut « principal » au départ", "variante est un booléen"], 1, "Une autre valeur est refusée par le compilateur, et l’éditeur propose les deux."),
]
