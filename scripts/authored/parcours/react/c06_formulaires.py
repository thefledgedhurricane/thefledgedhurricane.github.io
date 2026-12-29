"""React et TypeScript · 6 : formulaires, connexion, accessibilité."""
from wk import *

S = Session("react-typescript", "c06-formulaires-et-connexion", "Formulaires, connexion et accessibilité",
            "Des formulaires que tout le monde peut remplir, des erreurs claires et un client connecté", part="Une application complète")

S.section("C’est là que les ventes se perdent",
    lead("Un client remplit douze champs, valide, et lit « Formulaire invalide ». Où est l’erreur ? Il ferme la page.")
    + tbl(["Un bon formulaire", "Concrètement"], [["demande peu", "pas de téléphone si on n’appelle jamais"], ["aide à remplir", "le bon clavier, le remplissage automatique"], ["dit où est l’erreur, et comment la corriger", "un message sous le champ"], ["garde la saisie", "même après un refus du serveur"], ["marche au clavier et au lecteur d’écran", "étiquettes, ordre, focus"]])
    + goals(["envoyer un formulaire avec une action ;", "afficher les erreurs du navigateur et de l’API ;", "rendre un formulaire accessible ;", "gérer connexion et déconnexion."]))

S.chapter("Le formulaire", "Laisser le navigateur travailler")
S.section("Les bons attributs", code("""
<label htmlFor="email">Email</label>
<input id="email" name="email" type="email" autoComplete="email" required />

<label htmlFor="tel">Téléphone</label>
<input id="tel" name="tel" type="tel" autoComplete="tel" aria-describedby="aide-tel" />
<p id="aide-tel">Pour que le livreur puisse vous joindre.</p>

<label htmlFor="mdp">Mot de passe</label>
<input id="mdp" name="motDePasse" type="password" autoComplete="current-password" required />
""", "champs.tsx", lang="tsx") + tbl(["Attribut", "Gain"], [["<code>label</code> + <code>htmlFor</code>", "un clic sur le texte active le champ, le lecteur d’écran le nomme"], ["<code>type=\"email\"</code>", "le clavier avec @ sur un téléphone"], ["<code>autoComplete</code>", "remplissage et gestionnaire de mots de passe"], ["<code>name</code>", "la clé dans <code>FormData</code>"]]) + co("warn", "placeholder n’est pas une étiquette", "Il disparaît dès la première lettre, et son contraste est souvent trop faible."))
S.section("Contrôlé ou non ?", tbl(["", "Contrôlé", "Non contrôlé"], [["La valeur vit dans", "l’état React", "le champ lui-même"], ["Écriture", "<code>value</code> et <code>onChange</code>", "<code>defaultValue</code>, puis <code>FormData</code>"], ["Convient à", "une recherche en direct, un total recalculé", "la plupart des formulaires que l’on envoie"]]) + co("tip", "Un grand formulaire ?", "Pour vingt champs, des étapes et des listes, React Hook Form fait gagner du temps. Il s’accorde avec Zod."))
S.section("Un formulaire complet", composant("""
import { useActionState } from "react";
import { z } from "zod";

const Avis = z.object({
  note: z.coerce.number("Choisissez une note").int().min(1, "Choisissez une note").max(5),
  texte: z.string().trim().min(10, "Au moins 10 caractères").max(500),
});
type Etat = { erreurs?: Record<string, string[] | undefined>; general?: string; ok?: boolean; saisie?: string };

export function FormulaireAvis({ envoyer }: { envoyer: (a: z.infer<typeof Avis>) => Promise<void> }) {
  const [etat, action, enCours] = useActionState(async (_: Etat, donnees: FormData): Promise<Etat> => {
    const saisie = String(donnees.get("texte") ?? "");
    const r = Avis.safeParse(Object.fromEntries(donnees));
    if (!r.success) return { erreurs: z.flattenError(r.error).fieldErrors, saisie };
    try { await envoyer(r.data); return { ok: true }; }
    catch (e) { return { general: e instanceof Error ? e.message : "Erreur", saisie }; }
  }, {});

  if (etat.ok) return <p role="status">Merci pour votre avis !</p>;
  const err = etat.erreurs?.texte?.[0];
  return (
    <form action={action} noValidate>
      {etat.general && <p role="alert">{etat.general}</p>}
      <label htmlFor="note">Note</label>
      <input id="note" name="note" type="number" min={1} max={5} defaultValue={5} />
      <label htmlFor="texte">Votre avis</label>
      <textarea id="texte" name="texte" defaultValue={etat.saisie} aria-invalid={!!err} aria-describedby={err ? "err-texte" : undefined} />
      {err && <p id="err-texte">{err}</p>}
      <button disabled={enCours}>{enCours ? "Envoi…" : "Publier"}</button>
    </form>
  );
}
""", "FormulaireAvis.tsx", "let n = 0; render(<FormulaireAvis envoyer={async () => { if (n++ === 0) throw new Error('Connexion perdue, réessayez'); }} />);\nconst champ = () => screen.getByLabelText('Votre avis') as HTMLTextAreaElement; const publier = async () => { await user.click(screen.getByRole('button')); await attendre(20); };\nawait user.type(champ(), 'Beau'); await publier(); console.log('trop court   :', document.getElementById('err-texte')?.textContent, '| saisie gardée :', champ().value);\nawait user.type(champ(), ' tajine, bien emballé'); await publier(); console.log('réseau coupé :', screen.getByRole('alert').textContent, '| saisie gardée :', champ().value);\nawait publier(); console.log('réussi       :', screen.getByRole('status').textContent);", size="xs"))
S.section("Ce qu’il faut remarquer", tbl(["Dans le code", "Pourquoi"], [["<code>useActionState</code>", "réunit l’envoi, le résultat et l’attente"], ["<code>defaultValue={etat.saisie}</code>", "React vide le formulaire après une action : on rend la saisie"], ["<code>disabled={enCours}</code>", "évite le double clic, sans remplacer la clé d’idempotence de l’API"], ["<code>aria-invalid</code>, <code>aria-describedby</code>", "le lecteur d’écran lit l’erreur avec le champ"], ["le schéma Zod", "le même que celui de l’API, si vous le partagez"]]) + co("key", "Deux validations", "Celle du navigateur aide le visiteur. Celle du serveur protège la base. La seconde ne se supprime jamais."))

S.chapter("Accessible à tous", "Un clavier, un lecteur d’écran, une main occupée")
S.section("Cinq vérifications rapides", tbl(["Essayez", "Vous devez pouvoir"], [["la touche Tab, sans souris", "atteindre et voir chaque élément actif"], ["Entrée et Échap", "envoyer un formulaire, fermer une fenêtre"], ["un zoom à 200 %", "tout lire sans défilement horizontal"], ["un contraste de 4,5 pour 1", "lire le texte en plein soleil"], ["Lighthouse ou axe", "corriger les oublis automatiques"]]) + co("warn", "Un div cliquable", "<code>&lt;div onClick&gt;</code> ne reçoit pas le focus, ne réagit pas à Entrée et n’est pas annoncé. <code>&lt;button&gt;</code> fait tout cela sans effort."))
S.section("Une fenêtre modale", composant("""
import { useEffect, useRef, type ReactNode } from "react";

type Props = { ouverte: boolean; titre: string; onFermer: () => void; children: ReactNode };

export function Modale({ ouverte, titre, onFermer, children }: Props) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (ouverte && !d.open) d.showModal();             // focus piégé, Échap, fond inactif : fournis
    if (!ouverte && d.open) d.close();
  }, [ouverte]);
  return (
    <dialog ref={ref} aria-labelledby="titre-modale" onClose={onFermer}>
      <h2 id="titre-modale">{titre}</h2>
      {children}
      <button onClick={onFermer}>Fermer</button>
    </dialog>
  );
}
""", "Modale.tsx", "", show_out=False) + co("key", "La plateforme d’abord", "<code>&lt;dialog&gt;</code> gère le focus, la touche Échap et l’arrière-plan. Avant d’installer une bibliothèque, regardez ce que le navigateur sait déjà faire."))

S.chapter("Le client connecté", "Demander au serveur, pas à localStorage")
S.section("Qui est là ?", composant("""
import { QueryClient, QueryClientProvider, useQuery, useQueryClient } from "@tanstack/react-query";
import type { ReactNode } from "react";

type Client = { id: number; nom: string };
function useClient() {
  return useQuery({
    queryKey: ["moi"], staleTime: 60_000, retry: false,
    queryFn: async (): Promise<Client | null> => {
      const r = await fetch("/api/moi", { credentials: "include" });      // envoie le cookie
      if (r.status === 401) return null;                                  // pas une erreur
      if (!r.ok) throw new Error(`Réponse ${r.status}`);
      return r.json();
    },
  });
}
function Reserve({ children }: { children: ReactNode }) {
  const { data, isPending } = useClient();
  if (isPending) return <p>Un instant…</p>;               // ne pas montrer « connexion » par erreur
  return data ? children : <a href="/connexion?retour=/mes-commandes">Connectez-vous</a>;
}
function Menu() {
  const cache = useQueryClient();
  const sortir = async () => { await fetch("/api/deconnexion", { method: "POST", credentials: "include" }); cache.clear(); location.assign?.("/"); };
  return <button onClick={sortir}>Se déconnecter</button>;
}
export const App = () => <QueryClientProvider client={new QueryClient()}><Reserve><h1>Mes commandes</h1><Menu /></Reserve></QueryClientProvider>;
""", "session.tsx", "for (const [nom, rep] of [['sans cookie', () => new Response(null, { status: 401 })], ['avec cookie', () => Response.json({ id: 1, nom: 'Nadia' })]] as const) { (globalThis as any).fetch = async () => rep(); const r = render(<App />); const debut = r.container.textContent; await attendre(30); console.log(nom, ':', debut, '→', html(r.container)); r.unmount(); }", size="xs"))
S.section("Ce qu’il faut remarquer", tbl(["Point", "Raison"], [["le cookie est <code>HttpOnly</code> : React ne le voit pas", "un script injecté ne peut pas le voler ; on demande donc <code>/moi</code>"], ["trois états : inconnu, connecté, non connecté", "sinon l’écran de connexion clignote à chaque chargement"], ["<code>cache.clear()</code> à la sortie", "la personne suivante, sur le même ordinateur, ne voit rien"], ["<code>?retour=</code>", "ramène où l’on voulait aller, si l’adresse commence par <code>/</code> et non par <code>//</code>"], ["en développement, un proxy Vite vers l’API", "même origine : ni CORS, ni cookie bloqué"]]) + code("""
// vite.config.ts
server: { proxy: { "/api": "http://localhost:3000" } }
""", "vite.config.ts", lang="ts"))

S.vote("Que montrer d’abord ?", "Au chargement, on ne sait pas encore si le client est connecté. Que doit afficher une page réservée ?", ["Le formulaire de connexion", "Un écran d’attente discret", "Les données de la dernière visite", "Une erreur"], "B", "Afficher la connexion ferait croire au client qu’il a été déconnecté. On attend la réponse de /moi.")
S.exercise(1, "Réparer un formulaire", "<p>Trouvez cinq défauts.</p>" + code("""
<div className="form">
  <input placeholder="Email" onChange={…} />
  <input placeholder="Mot de passe" type="text" onChange={…} />
  <span style={{ color: "red" }}>{erreur && "Invalide"}</span>
  <div className="btn" onClick={envoyer}>OK</div>
</div>
""", "Connexion.tsx", lang="tsx"), corr(["Pas de <code>&lt;form&gt;</code> : la touche Entrée ne fait rien.", "Pas de <code>&lt;label&gt;</code>, seulement des placeholders.", "Le mot de passe est visible, et aucun <code>autoComplete</code> n’aide le gestionnaire.", "Un <code>div</code> à la place d’un <code>&lt;button&gt;</code>.", "« Invalide » ne dit ni où, ni pourquoi ; et la couleur seule ne suffit pas.", "« OK » ne dit pas ce qui va se passer : « Se connecter »."]), 6)
S.exercise(2, "Afficher les erreurs de l’API", "<p>L’API répond 422 avec <code>{ erreurs: [{ champ, message }] }</code>. Écrivez la fonction qui prépare un message par champ, et un message général pour les autres cas.</p>", js("""
import { z } from "zod";
const Probleme = z.object({
  title: z.string(),
  erreurs: z.array(z.object({ champ: z.string(), message: z.string() })).optional(),
});
type Erreurs = { general?: string; champs: Record<string, string> };

function preparer(statut: number, corps: unknown): Erreurs {
  const r = Probleme.safeParse(corps);
  if (statut >= 500 || !r.success) return { general: "Un problème est survenu, réessayez.", champs: {} };
  if (!r.data.erreurs?.length) return { general: r.data.title, champs: {} };
  const champs: Record<string, string> = {};
  for (const e of r.data.erreurs) champs[e.champ] ??= e.message;      // la première par champ
  return { champs };
}

console.log(preparer(422, { title: "Valeurs refusées", erreurs: [{ champ: "prix", message: "Le prix doit être positif" }] }));
console.log(preparer(409, { title: "Cet email est déjà utilisé" }));
console.log(preparer(502, "<html>Bad gateway</html>"));
""", "erreurs.ts", size="xs"), 10)
S.exercise(3, "Penser le parcours d’achat", "<p>Un visiteur non connecté remplit son panier, puis clique sur « Commander ». Décrivez les étapes pour qu’il ne perde rien.</p>", corr(["Le panier reste dans <code>localStorage</code>, visible sans compte.", "« Commander » mène à <code>/connexion?retour=/commande</code>.", "Après la connexion, on fusionne le panier local avec celui du compte, puis on revient à la commande.", "L’API vérifie prix et stock, et signale ce qui a changé avant de valider.", "La clé d’idempotence est créée à l’ouverture de l’écran : un double clic ne crée qu’une commande.", "Souvent, mieux encore : permettre l’achat sans compte."]), 10)
S.section("Projet Souqly · étape 6", project("Permettez d’acheter.", ["Écrivez inscription, connexion et déconnexion.", "Écrivez le formulaire de commande : adresse, livraison, récapitulatif.", "Affichez les erreurs 422 sous chaque champ, et le 409 du stock.", "Faites tout le parcours au clavier, puis au téléphone."],
    "une personne qui ne connaît pas votre site passe une commande sans votre aide."), tag="Projet")
S.section("L’essentiel", ul(["Étiquettes, types et <code>autoComplete</code> : beaucoup d’aide pour peu de code.", "Une erreur dit où, pourquoi, et garde la saisie.", "<code>button</code>, <code>form</code>, <code>dialog</code> avant toute imitation.", "Le serveur dit qui est connecté ; le site le demande."]), tag="Résumé")

QUIZ = [
    ("Pourquoi un placeholder ne remplace-t-il pas un label ?", ["Il est envoyé au serveur avec la valeur", "Il disparaît à la saisie et est mal annoncé", "Il est interdit", "Il n’accepte pas le français"], 1, "Le visiteur ne sait plus ce que le champ attend dès qu’il a commencé à écrire."),
    ("À quoi sert aria-describedby sur un champ en erreur ?", ["À colorer le champ", "À relier le message d’erreur au champ pour les lecteurs d’écran", "À empêcher l’envoi du formulaire tant que l’erreur est présente", "À vider le champ"], 1, "Le message est lu avec le champ, au lieu d’être perdu ailleurs dans la page."),
    ("La validation dans le navigateur suffit-elle ?", ["Oui", "Non, le serveur doit aussi valider", "Oui, si elle utilise un schéma Zod", "Oui, en HTTPS"], 1, "On peut appeler l’API sans passer par le formulaire."),
    ("Pourquoi appeler /moi au lieu de lire le cookie ?", ["C’est plus rapide", "Le cookie HttpOnly est invisible pour JavaScript", "Le cookie expire avant l’affichage de la page", "React l’exige"], 1, "C’est justement ce qui le protège d’un script injecté."),
    ("Que faire du cache de requêtes à la déconnexion ?", ["Le garder", "Le vider", "Le copier dans localStorage", "L’envoyer au serveur"], 1, "Sinon les données du client restent visibles pour la personne suivante."),
    ("Quel élément pour une action de suppression ?", ["<div onClick>", "<a href=\"#\">", "<button type=\"button\">", "<span role=\"img\">"], 2, "Un bouton reçoit le focus, réagit au clavier et est annoncé correctement."),
]
