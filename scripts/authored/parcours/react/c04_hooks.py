"""React et TypeScript · 4 : effets, refs, hooks personnalisés, contexte."""
from wk import *

S = Session("react-typescript", "c04-effets-et-hooks", "Effets, hooks et contexte",
            "Synchroniser avec l’extérieur, nettoyer, réutiliser une logique et partager un état", part="Construire l’interface")

S.section("Un effet n’est pas « quand ça change »",
    lead("<code>useEffect</code> relie un composant à quelque chose qui n’est pas React : le réseau, une minuterie, <code>localStorage</code>, une carte.")
    + tbl(["Besoin", "Outil"], [["calculer à partir des props ou de l’état", "une constante"], ["réagir à un clic", "le gestionnaire du clic"], ["remettre un formulaire à zéro pour un autre produit", "<code>key={produit.id}</code>"], ["charger des données", "un cache de requêtes (chapitre 5)"], ["se brancher sur un système extérieur", "<b>useEffect</b>"]])
    + goals(["écrire un effet et son nettoyage ;", "éviter la course entre deux réponses ;", "extraire un hook personnalisé ;", "partager un état avec un contexte."]))

S.chapter("Les effets", "Se brancher, puis se débrancher")
S.section("La vie d’un effet", composant("""
import { useEffect } from "react";

export function Suivi({ commande }: { commande: number }) {
  useEffect(() => {
    console.log("branché sur la commande", commande);
    return () => console.log("débranché de la commande", commande);
  }, [commande]);
  return <p>Commande {commande}</p>;
}
""", "Suivi.tsx", "const r = render(<Suivi commande={5} />); console.log('— même commande —'); r.rerender(<Suivi commande={5} />); console.log('— autre commande —'); r.rerender(<Suivi commande={6} />); console.log('— on quitte la page —'); r.unmount();")
    + co("key", "Le nettoyage", "React débranche l’ancien effet avant de brancher le nouveau, et quand le composant disparaît. En développement, <code>StrictMode</code> branche, débranche et rebranche, pour révéler un nettoyage oublié."))
S.section("La course entre deux réponses", composant("""
import { useEffect, useState } from "react";
const chercher = (q: string) => new Promise<string>((r) => setTimeout(() => r(`résultats de « ${q} »`), q === "ta" ? 80 : 20));

export function SansGarde({ q }: { q: string }) {
  const [r, setR] = useState("");
  useEffect(() => { chercher(q).then(setR); }, [q]);
  return <p>{r}</p>;
}
export function AvecGarde({ q }: { q: string }) {
  const [r, setR] = useState("");
  useEffect(() => {
    let actif = true;
    chercher(q).then((x) => { if (actif) setR(x); });
    return () => { actif = false; };                     // cette réponse n'intéresse plus
  }, [q]);
  return <p>{r}</p>;
}
""", "course.tsx", "for (const [nom, C] of [['sans garde', SansGarde], ['avec garde', AvecGarde]] as const) { const r = render(<C q='ta' />); r.rerender(<C q='tapis' />); await attendre(150); console.log(nom, ':', r.container.textContent); r.unmount(); }", size="xs")
    + co("warn", "Le visiteur a tapé « tapis »", "La réponse à « ta » était plus lente. Arrivée en dernier, elle a remplacé la bonne. Ce bug n’apparaît presque jamais sur votre ordinateur, où le réseau est rapide. Avec <code>fetch</code>, on annule aussi la requête par un <code>AbortController</code>."))
S.section("Les dépendances", tbl(["Écriture", "L’effet se relance"], [["aucun tableau", "après chaque rendu"], ["<code>[]</code>", "une fois, au montage"], ["<code>[id]</code>", "quand <code>id</code> change"], ["<code>[{ id }]</code> ou <code>[() =&gt; …]</code>", "à chaque rendu : une nouvelle référence à chaque fois"]]) + co("key", "Ne pas mentir", "Toute valeur du composant lue dans l’effet doit être dans le tableau. La règle ESLint <code>react-hooks/exhaustive-deps</code> le vérifie. Si la liste vous gêne, changez l’effet, pas la liste."))
S.section("useRef : se souvenir sans afficher", composant("""
import { useRef } from "react";

export function Ajout() {
  const champ = useRef<HTMLInputElement>(null);
  const essais = useRef(0);
  return (
    <>
      <input ref={champ} aria-label="Nom" />
      <button onClick={() => { essais.current++; champ.current?.focus(); console.log("essais :", essais.current); }}>Ajouter</button>
    </>
  );
}
""", "Ajout.tsx", "render(<Ajout />); await user.click(screen.getByText('Ajouter')); console.log('champ actif :', document.activeElement === screen.getByLabelText('Nom'));") + co("def", "Une ref", "Une boîte qui garde une valeur entre les rendus. La modifier ne redessine pas la page. Usages : atteindre un élément du DOM, garder un identifiant de minuterie."))

S.chapter("Les hooks personnalisés", "Réutiliser une logique, pas un affichage")
S.section("useStockage", composant("""
import { useEffect, useState } from "react";

export function useStockage<T>(cle: string, defaut: T, lire: (x: unknown) => T) {
  const [valeur, setValeur] = useState<T>(() => {
    try {
      const brut = localStorage.getItem(cle);
      return brut === null ? defaut : lire(JSON.parse(brut));
    } catch { return defaut; }                          // donnée abîmée ou accès refusé
  });
  useEffect(() => {
    try { localStorage.setItem(cle, JSON.stringify(valeur)); } catch { /* espace plein */ }
  }, [cle, valeur]);
  return [valeur, setValeur] as const;
}

const nombre = (x: unknown) => { if (typeof x !== "number") throw new Error(); return x; };
export function Favoris() {
  const [n, setN] = useStockage("favoris", 0, nombre);
  return <button onClick={() => setN((x) => x + 1)}>{n} favoris</button>;
}
""", "useStockage.tsx", "let r = render(<Favoris />); await user.click(screen.getByRole('button')); r.unmount();\nr = render(<Favoris />); console.log('page rechargée :', r.container.textContent); r.unmount();\nlocalStorage.setItem('favoris', '{abîmé'); r = render(<Favoris />); console.log('donnée abîmée  :', r.container.textContent);", size="xs") + tbl(["Règle des hooks", "Pourquoi"], [["un nom qui commence par <code>use</code>", "les outils le reconnaissent"], ["appelé en haut du composant, jamais dans un <code>if</code>", "React les retrouve par leur ordre"], ["chaque appel a son propre état", "un hook partage la logique, pas les données"]]))
S.section("Attendre la fin de la frappe", composant("""
import { useEffect, useState } from "react";

export function useRetarde<T>(valeur: T, ms: number): T {
  const [v, setV] = useState(valeur);
  useEffect(() => {
    const t = setTimeout(() => setV(valeur), ms);
    return () => clearTimeout(t);
  }, [valeur, ms]);
  return v;
}

export function Recherche() {
  const [texte, setTexte] = useState("");
  const q = useRetarde(texte, 60);
  useEffect(() => { if (q) console.log("requête pour :", q); }, [q]);
  return <input aria-label="Recherche" value={texte} onChange={(e) => setTexte(e.target.value)} />;
}
""", "useRetarde.tsx", "render(<Recherche />); await user.type(screen.getByLabelText('Recherche'), 'tapis'); await attendre(150);") + co("key", "Cinq lettres, une requête", "Chaque frappe annule la minuterie précédente. En vrai, on attend environ 300 ms."))

S.chapter("Le contexte", "Donner une valeur à tout un arbre")
S.section("Un panier partagé", composant("""
import { createContext, use, useMemo, useState, type ReactNode } from "react";

type Panier = { articles: string[]; ajouter: (nom: string) => void };
const PanierContexte = createContext<Panier | null>(null);

export function PanierProvider({ children }: { children: ReactNode }) {
  const [articles, setArticles] = useState<string[]>([]);
  const valeur = useMemo(() => ({
    articles, ajouter: (nom: string) => setArticles((a) => [...a, nom]),
  }), [articles]);
  return <PanierContexte value={valeur}>{children}</PanierContexte>;
}
export function usePanier() {
  const p = use(PanierContexte);
  if (!p) throw new Error("usePanier s'utilise dans PanierProvider");
  return p;
}

export function EnTete() { return <header>Panier ({usePanier().articles.length})</header>; }
export function Fiche() { const { ajouter } = usePanier(); return <button onClick={() => ajouter("Bol")}>Ajouter</button>; }
""", "panier.tsx", "render(<PanierProvider><EnTete /><main><Fiche /></main></PanierProvider>); await user.click(screen.getByRole('button')); console.log(html());\nconst muet = console.error; console.error = () => {}; try { render(<EnTete />); } catch (e) { console.log((e as Error).message); }", size="xs") + co("tip", "Avant React 19", "On écrivait <code>&lt;PanierContexte.Provider value={…}&gt;</code> et <code>useContext</code>. Les deux formes fonctionnent encore, et vous les verrez souvent."))
S.section("Quand l’utiliser ?", tbl(["Situation", "Choix"], [["une prop traverse deux niveaux", "la passer, c’est clair"], ["un cadre qui contient d’autres composants", "<code>children</code>"], ["client connecté, langue, thème, panier", "un contexte"], ["une valeur qui change dix fois par seconde", "pas un contexte : tous ses lecteurs se redessinent"], ["les produits venus de l’API", "un cache de requêtes, au chapitre suivant"]]) + co("tip", "Et Redux, Zustand, Jotai ?", "Utiles quand un grand état du navigateur change souvent, lu par beaucoup de composants. Commencez sans : une fois les données du serveur dans un cache, il reste peu d’état global."))

S.vote("Faut-il un effet ?", "À l’ajout au panier, on veut afficher « Ajouté ! ». Où l’écrire ?", ["Dans un useEffect qui surveille le panier", "Dans le gestionnaire du clic", "Dans un contexte", "Dans une ref"], "B", "C’est la réponse à une action. Avec un effet, le message apparaîtrait aussi au chargement d’un panier enregistré.")
S.exercise(1, "Réparer un effet", "<p>Trouvez deux problèmes.</p>" + code("""
function Horloge({ fuseau }: { fuseau: string }) {
  const [heure, setHeure] = useState("");
  useEffect(() => {
    setInterval(() => {
      setHeure(new Date().toLocaleTimeString("fr-MA", { timeZone: fuseau }));
    }, 1000);
  }, []);
  return <time>{heure}</time>;
}
""", "Horloge.tsx", lang="tsx"), corr(["Pas de nettoyage : chaque passage sur la page ajoute une minuterie qui ne s’arrête jamais.", "<code>fuseau</code> manque dans les dépendances : l’heure garde l’ancien fuseau.", "Correction : <code>const t = setInterval(…); return () =&gt; clearInterval(t);</code> avec <code>[fuseau]</code>."]), 6)
S.exercise(2, "Écrire useEnLigne", "<p>Ce hook rend <code>true</code> si le navigateur est connecté, et se met à jour avec les événements <code>online</code> et <code>offline</code>.</p>", composant("""
import { useSyncExternalStore } from "react";

function abonner(prevenir: () => void) {
  window.addEventListener("online", prevenir);
  window.addEventListener("offline", prevenir);
  return () => {
    window.removeEventListener("online", prevenir);
    window.removeEventListener("offline", prevenir);
  };
}
export const useEnLigne = () => useSyncExternalStore(abonner, () => navigator.onLine);

export function Bandeau() {
  return useEnLigne() ? <p>En ligne</p> : <p role="alert">Hors ligne : votre panier est gardé</p>;
}
""", "useEnLigne.tsx", "render(<Bandeau />); console.log(html());\nObject.defineProperty(navigator, 'onLine', { value: false, configurable: true }); await act(async () => { window.dispatchEvent(new window.Event('offline')); }); console.log(html());") + co("tip", "useSyncExternalStore", "Prévu pour lire une valeur qui vit hors de React. Une version avec <code>useState</code> et <code>useEffect</code> est aussi une bonne réponse."), 10)
S.exercise(3, "Effet ou pas ?", "<p>Pour chaque besoin, dites où écrire le code : (a) titre de l’onglet, (b) total du panier, (c) envoi de la commande, (d) vider le formulaire quand on change de produit, (e) carte interactive d’une bibliothèque.</p>", corr(["(a) React 19 : une balise <code>&lt;title&gt;</code> dans le composant", "(b) un calcul pendant le rendu", "(c) le gestionnaire du formulaire", "(d) <code>&lt;Formulaire key={produit.id} /&gt;</code>", "(e) un effet, avec nettoyage : c’est bien un système extérieur"]), 6)
S.section("Projet Souqly · étape 4", project("Partagez le panier et gardez-le.", ["Placez votre réducteur dans un <code>PanierProvider</code>.", "Gardez le panier dans <code>localStorage</code>, en vérifiant ce que vous relisez.", "Ajoutez <code>useRetarde</code> à la recherche.", "Relisez chaque <code>useEffect</code> : est-il vraiment nécessaire ?"],
    "le panier survit au rechargement, même si vous abîmez sa valeur à la main."), tag="Projet")
S.section("L’essentiel", ul(["Un effet relie à un système extérieur, et se débranche.", "Une réponse en retard ne doit pas remplacer la bonne.", "Un hook partage une logique ; un contexte partage une valeur.", "Le meilleur effet est souvent celui que l’on n’écrit pas."]), tag="Résumé")

QUIZ = [
    ("À quoi sert la fonction rendue par useEffect ?", ["À relancer l’effet au prochain rendu", "À nettoyer : minuterie, abonnement, requête", "À afficher une erreur", "À changer l’état"], 1, "Elle est appelée avant le prochain effet et à la disparition du composant."),
    ("Deux recherches partent, la plus ancienne répond en dernier. Que faire ?", ["Rien", "Ignorer la réponse périmée dans le nettoyage", "Garder toujours la dernière réponse arrivée", "Utiliser une ref pour la liste"], 1, "Le nettoyage de l’ancien effet marque sa réponse comme inutile, ou annule la requête."),
    ("Que se passe-t-il quand on change ref.current ?", ["La page est redessinée", "Rien n’est redessiné", "L’effet se relance", "Une erreur"], 1, "Une ref garde une valeur sans provoquer de rendu."),
    ("Deux composants appellent useStockage. Partagent-ils le même état React ?", ["Oui", "Non, chaque appel a son propre état", "Oui, s’ils utilisent la même clé", "Seulement avec StrictMode"], 1, "Un hook partage du code. Pour partager une valeur, il faut un parent commun ou un contexte."),
    ("Quelle valeur convient mal à un contexte ?", ["La langue", "Le client connecté", "La position de la souris", "Le thème"], 2, "Elle change sans cesse et redessinerait tous les lecteurs du contexte."),
    ("Où écrire l’envoi d’une commande ?", ["Dans un useEffect qui surveille le panier", "Dans le gestionnaire de l’événement", "Dans le rendu", "Dans useMemo"], 1, "C’est la conséquence d’une action de l’utilisateur, pas d’un affichage."),
]
