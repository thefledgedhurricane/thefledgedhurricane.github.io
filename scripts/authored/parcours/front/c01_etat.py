"""Front-end avancé · 1 : gestion d’état."""
from fk import *

S = Session("front-end-avance", "c01-gestion-de-l-etat", "Où ranger l’état ?",
            "Zustand, Redux Toolkit, machines à états, et tout ce qui n’a pas besoin d’eux", part="Structurer")

S.section("Le grand magasin où tout est mélangé",
    lead("Un projet de deux ans garde tout dans un seul objet global : produits, menu ouvert, texte en cours de frappe, client connecté. Chaque lettre tapée redessine l’écran. Avant de choisir un outil, il faut trier.")
    + tbl(["Sorte d’état", "Exemple", "Sa place"], [["venu du serveur", "produits, commandes", "TanStack Query, ou composants serveur"], ["dans l’adresse", "recherche, tri, page", "l’URL"], ["d’un formulaire", "texte en cours", "le formulaire"], ["d’un composant", "menu ouvert", "<code>useState</code>"], ["partagé, du navigateur", "panier, thème, sélection", "contexte ou petit magasin"]])
    + co("key", "Une fois trié, il reste peu", "Dans la plupart des applications, l’état vraiment global tient en une vingtaine de lignes.")
    + goals(["trier l’état d’une application ;", "écrire un magasin Zustand ;", "lire et écrire du Redux Toolkit ;", "supprimer les états impossibles."]))

S.chapter("Un petit magasin", "Zustand")
S.section("Le panier", composant("""
import { create } from "zustand";

type Panier = { lignes: Record<string, number>; ajouter: (id: string) => void; vider: () => void };

export const usePanier = create<Panier>()((set) => ({
  lignes: {},
  ajouter: (id) => set((s) => ({ lignes: { ...s.lignes, [id]: (s.lignes[id] ?? 0) + 1 } })),
  vider: () => set({ lignes: {} }),
}));

export function Compteur() {
  const n = usePanier((s) => Object.values(s.lignes).reduce((a, b) => a + b, 0));    // seulement ce dont j'ai besoin
  console.log("Compteur se dessine :", n);
  return <output>{n}</output>;
}
export function Ajouter({ id }: { id: string }) {
  const ajouter = usePanier((s) => s.ajouter);
  console.log("Ajouter se dessine");
  return <button onClick={() => ajouter(id)}>Ajouter</button>;
}
""", "panier.tsx", """
render(<><Compteur /><Ajouter id="vase" /></>);
await user.click(screen.getByRole('button')); await user.click(screen.getByRole('button'));
""", size="xs") + co("key", "Le sélecteur décide", "Le bouton ne se redessine pas : il ne lit que la fonction. <code>usePanier()</code> sans sélecteur le redessinerait à chaque changement. Aucun <code>Provider</code> à placer."))
S.section("Garder entre deux visites", js("""
import { createStore } from "zustand/vanilla";
import { persist, createJSONStorage } from "zustand/middleware";

const disque = new Map([["panier", JSON.stringify({ state: { articles: ["vase"] }, version: 1 })]]);      // un ancien format
const stockage = createJSONStorage(() => ({ getItem: (c) => disque.get(c) ?? null, setItem: (c, v) => disque.set(c, v), removeItem: (c) => disque.delete(c) }));

const panier = createStore(persist(() => ({ lignes: {} }), {
  name: "panier", version: 2, storage: stockage,
  migrate: (ancien, version) => version === 1 ? { lignes: Object.fromEntries(ancien.articles.map((a) => [a, 1])) } : ancien,
}));
console.log(panier.getState());
""", "persister.js", size="xs") + co("warn", "Vos visiteurs ont l’ancien format", "Celui qui revient après trois mois a encore les données d’avant. Un numéro de version et une migration évitent un écran blanc. Et jamais de jeton dans <code>localStorage</code>."))

S.chapter("Un grand magasin", "Redux Toolkit")
S.section("Tranches et événements", js("""
import { configureStore, createSelector, createSlice } from "@reduxjs/toolkit";

const panier = createSlice({
  name: "panier",
  initialState: { lignes: [] },
  reducers: {
    ajoute(etat, { payload }) {                              // Immer : on écrit « comme si » on modifiait
      const l = etat.lignes.find((x) => x.id === payload.id);
      if (l) l.quantite++; else etat.lignes.push({ ...payload, quantite: 1 });
    },
    vide: (etat) => { etat.lignes = []; },
  },
});
const journal = () => (suivant) => (action) => { console.log(action.type); return suivant(action); };
const magasin = configureStore({ reducer: { panier: panier.reducer }, middleware: (m) => m().concat(journal) });

const total = createSelector([(s) => s.panier.lignes], (l) => { console.log("  calcul"); return l.reduce((t, x) => t + x.prix * x.quantite, 0); });
const avant = magasin.getState();
magasin.dispatch(panier.actions.ajoute({ id: "vase", prix: 90 }));
magasin.dispatch(panier.actions.ajoute({ id: "vase", prix: 90 }));
console.log(total(magasin.getState()), total(magasin.getState()), "| ancien état intact :", avant.panier.lignes.length === 0);
""", "magasin.js", size="xs") + tbl(["", "Zustand", "Redux Toolkit"], [["Écriture", "très courte", "plus de structure"], ["Histoire des actions", "possible", "au cœur, avec retour dans le temps"], ["Données du serveur", "à part", "RTK Query inclus"], ["Convient à", "la plupart des projets", "grande équipe, règles nombreuses, projets existants"]]) + co("info", "Vous le rencontrerez", "Beaucoup d’entreprises ont du Redux. L’ancien style, avec <code>switch</code> et trois fichiers par action, n’est plus recommandé : Redux Toolkit le remplace."))
S.section("Et les autres ?", tbl(["Outil", "Idée"], [["Jotai", "de petits atomes que l’on combine"], ["Valtio, MobX", "des objets observés, que l’on modifie directement"], ["XState", "machines à états, pour les parcours compliqués"], ["signaux (Preact, Solid, Angular, Vue)", "seule la valeur lue se met à jour, sans redessiner le composant"]]))

S.chapter("Les états impossibles", "Mieux que cinq booléens")
S.section("Une union plutôt que des drapeaux", js("""
const booleens = ["enCours", "erreur", "succes", "annule"];
console.log("avec 4 booléens :", 2 ** booleens.length, "combinaisons, dont « en cours et annulé »");

const transitions = {
  repos: { PAYER: "envoi" },
  envoi: { ACCEPTE: "paye", REFUSE: "refuse" },
  refuse: { PAYER: "envoi", ANNULER: "repos" },
  paye: {},
};
const suivant = (etat, evenement) => transitions[etat][evenement] ?? etat;
let etat = "repos";
for (const e of ["PAYER", "PAYER", "REFUSE", "PAYER", "ACCEPTE", "PAYER"]) { const avant = etat; etat = suivant(etat, e); console.log(`${avant} + ${e} → ${etat}`); }
""", "paiement.js", size="xs") + co("key", "Le double clic ne fait plus rien", "Pendant l’envoi, <code>PAYER</code> n’est pas prévu : il est ignoré. Le schéma se dessine au tableau avec quelqu’un du métier, et se teste sans interface."))

S.vote("Quel outil ?", "La liste des commandes, venue de l’API, affichée sur trois écrans.", ["Redux, avec un reducer « commandes »", "TanStack Query", "Un contexte", "localStorage"], "B", "C’est une copie de données du serveur : il faut de l’attente, des reprises et une durée de vie.")
S.exercise(1, "Trier", "<p>Où ranger : (a) onglet ouvert d’une fiche, (b) langue, (c) client connecté, (d) produits comparés, (e) numéro de page, (f) brouillon d’un avis ?</p>", corr(["(a) composant, ou adresse si l’on veut la partager", "(b) adresse et cookie", "(c) serveur, lu par une requête en cache", "(d) magasin, ou adresse : <code>?comparer=2,7</code>", "(e) adresse", "(f) formulaire, avec copie locale pour ne rien perdre"]), 6)
S.exercise(2, "Le rendu de trop", "<p><code>const { lignes, ajouter } = usePanier();</code> dans la page entière. Que se passe-t-il, et comment corriger ?</p>", corr(["La page se redessine à chaque changement du magasin, même sans rapport.", "Lire chaque valeur avec un sélecteur, dans le plus petit composant qui l’affiche.", "Pour plusieurs valeurs : <code>useShallow</code>, qui compare le contenu."]), 6)
S.exercise(3, "Une valeur calculée", "<p>Le magasin contient <code>lignes</code> et <code>total</code>. Un jour, ils ne concordent plus. Pourquoi, et que faire ?</p>", corr(["Une action a changé <code>lignes</code> en oubliant <code>total</code>.", "Ne garder que <code>lignes</code>.", "Calculer le total dans un sélecteur.", "Règle générale : ce qui se calcule ne se range pas."]), 5)
S.section("Projet Souqly · étape 1", project("Rangez l’état de Souqly.", ["Listez chaque état et sa place.", "Déplacez les données du serveur vers un cache.", "Écrivez le panier avec Zustand, gardé entre deux visites.", "Décrivez le paiement par une machine à états."],
    "taper dans la recherche ne redessine ni l’en-tête ni le panier."), tag="Projet")
S.section("L’essentiel", ul(["Trier avant d’outiller.", "Un sélecteur lit le strict nécessaire.", "Ce qui se calcule ne se range pas.", "Une machine à états interdit les situations absurdes."]), tag="Résumé")

QUIZ = [
    ("Où ranger une liste venue de l’API ?", ["Dans Redux, toujours", "Dans un cache de requêtes", "Dans localStorage", "Dans une variable globale"], 1, "Elle a une durée de vie et doit pouvoir se rafraîchir."),
    ("À quoi sert un sélecteur Zustand ?", ["À choisir un thème", "À ne redessiner que si la valeur lue change", "À empêcher un composant de changer la valeur", "À valider un champ"], 1, "Chaque composant lit son petit morceau."),
    ("Que permet Immer dans Redux Toolkit ?", ["De modifier directement l’ancien état, pour éviter les copies", "D’écrire une modification directe, sans toucher l’ancien état", "D’aller plus vite que React", "De supprimer les actions"], 1, "Il produit une copie avec les changements."),
    ("Faut-il ranger le total du panier ?", ["Oui, pour aller plus vite", "Non, il se calcule à partir des lignes", "Oui, dans deux magasins", "Oui, sinon il change à chaque affichage"], 1, "Deux sources finissent par se contredire."),
    ("Que gagne-t-on avec une machine à états ?", ["Un écran plus joli", "Les combinaisons absurdes n’existent plus", "Moins de tests", "Les états se créent seuls selon les données"], 1, "Chaque événement n’agit que là où il est prévu."),
    ("Pourquoi versionner un état persistant ?", ["Parce que le navigateur efface les anciens formats", "Parce que des visiteurs gardent l’ancien format", "Pour le référencement", "Pour le compresser"], 1, "Une migration le met à jour à leur retour."),
]
