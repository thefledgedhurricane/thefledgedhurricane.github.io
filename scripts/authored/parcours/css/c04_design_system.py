"""CSS · 4 : jetons, composants, thème sombre."""
from fk import *

J = """:root { color-scheme: light dark;
  --fond: light-dark(#ffffff, #0f1b2d); --surface: light-dark(#f2f6fb, #1a2a42);
  --texte: light-dark(#16233a, #e8eff8); --marque: light-dark(#1a4f8b, #8fc0f5); --sur-marque: light-dark(#ffffff, #0f1b2d); }
"""
S = Session("css-systemes-de-design", "c04-systeme-de-design", "Construire un système de design",
            "Jetons, thème sombre, composants accessibles avec Radix et shadcn/ui", part="Le design en équipe")

S.section("Quatorze gris différents",
    lead("Cherchez les couleurs d’un site de trois ans : quatorze gris, neuf bleus, six rayons. Personne ne l’a décidé. Un système de design, c’est cela : <b>décider une fois</b>, puis réutiliser.")
    + boxes([("Valeurs", "bleu-700 : #1a4f8b"), ("Rôles", "marque, texte, surface"), ("Composants", "Bouton, Champ"), ("Modèles", "formulaire, liste", GREEN)], label="Du plus petit au plus grand")
    + goals(["nommer des jetons par leur rôle ;", "ajouter un thème sombre ;", "partir de composants accessibles ;", "faire vivre le système."]))

S.chapter("Les jetons", "Des noms qui disent à quoi ça sert")
S.section("Valeur, puis rôle", rendu(J + """
body   { background: var(--fond); color: var(--texte); }
.carte { background: var(--surface); }
.bouton { background: var(--marque); color: var(--sur-marque); }
""", "jetons.css", '<div class="carte"><b>Votre panier</b><p>Deux articles, 125 MAD</p><button class="bouton">Commander</button></div>', [(300, 170, "clair"), (300, 170, "sombre", {"sombre": True})], css=".carte{margin:14px;padding:14px 18px;border-radius:12px}.carte p{margin:4px 0 12px}.bouton{border:0;border-radius:8px;padding:8px 16px;font-weight:600}", alt="La même carte en clair et en sombre")
    + co("key", "« marque », pas « bleu »", "Les composants ne connaissent que des rôles. Le jour où la marque devient verte, ou la nuit tombée, on change les valeurs, pas les composants."))
S.section("Laisser choisir", rendu("""
:root                     { color-scheme: light dark; }     /* suit le système */
:root[data-theme="clair"]  { color-scheme: light; }
:root[data-theme="sombre"] { color-scheme: dark; }
""", "theme.css", '<p>light-dark() suit color-scheme</p>', [(300, 60, "système clair, choix sombre", {"attr": 'data-theme="sombre"'}), (300, 60, "système sombre, choix clair", {"sombre": True, "attr": 'data-theme="clair"'})], css="body{background:light-dark(#fff,#0f1b2d);color:light-dark(#16233a,#e8eff8)}p{margin:16px}", alt="Le choix de la personne passe avant le système")
    + fichier("""
<script>   /* dans <head>, avant le premier affichage : sinon, un éclair blanc */
  const t = localStorage.getItem("theme");
  if (t === "clair" || t === "sombre") document.documentElement.dataset.theme = t;
</script>
""", "head.html", size="sm") + co("warn", "Le sombre n’est pas le clair inversé", "Pas de noir pur, des couleurs un peu moins vives, et la hauteur se montre par une surface plus claire, car les ombres ne se voient plus."))
S.section("Vérifier les contrastes", js("""
const canal = (v) => (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
const lum = (h) => [1, 3, 5].map((i) => canal(parseInt(h.slice(i, i + 2), 16))).reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
const contraste = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05); };

const paires = { "texte sur fond": ["#16233a", "#ffffff"], "bouton clair": ["#ffffff", "#1a4f8b"], "bouton sombre": ["#0f1b2d", "#8fc0f5"], "gris trop clair": ["#a8b3c2", "#ffffff"] };
for (const [nom, [a, b]] of Object.entries(paires)) { const c = contraste(a, b); console.log(nom.padEnd(17), c.toFixed(1), c >= 4.5 ? "ok" : "REFUSÉ"); }
""", "contrastes.js", size="xs") + co("tip", "Dans vos tests", "Ce contrôle prend une seconde. Lancé à chaque changement de jeton, il empêche un gris illisible d’arriver en ligne."))

S.chapter("Les composants", "Ne pas réinventer le menu")
S.section("Une boîte de dialogue, sans bibliothèque", rendu("""
<button commandfor="retirer" command="show-modal">Retirer</button>

<dialog id="retirer" aria-labelledby="titre">
  <h2 id="titre">Retirer le tapis du panier ?</h2>
  <form method="dialog">
    <button value="non" autofocus>Garder</button>
    <button value="oui" class="danger">Retirer</button>
  </form>
</dialog>
""", "dialogue.html", cadres=[(460, 190)], css="body{padding:12px}dialog{border:0;border-radius:12px;padding:20px 24px;box-shadow:0 10px 40px #0005}dialog::backdrop{background:#0f1b2d88}h2{font-size:18px;margin:0 0 14px}form{display:flex;gap:10px;justify-content:end}button{border:1px solid #8a99ad;border-radius:8px;padding:6px 14px;background:#fff}.danger{background:#b3261e;color:#fff;border-color:#b3261e}", script="document.getElementById('retirer').showModal()", alt="Une boîte de dialogue ouverte au-dessus de la page assombrie")
    + tbl(["Offert par <code>&lt;dialog&gt;</code>", "À la main"], [["Échap ferme", "écouter le clavier"], ["la page derrière ne reçoit plus le focus", "un piège à focus délicat"], ["le focus revient au bouton", "le mémoriser"], ["au-dessus de tout", "une guerre de <code>z-index</code>"]]) + caption("De même, l’attribut <code>popover</code> convient aux menus et aux bulles."))
S.section("Radix et shadcn/ui", tbl(["Famille", "Exemples", "On reçoit"], [["sans style", "Radix, Base UI, React Aria, Headless UI", "le comportement et l’accessibilité ; le style est à vous"], ["à copier", "shadcn/ui", "le code du composant <b>dans votre projet</b>, avec Tailwind"], ["complète", "MUI, Ant Design, Mantine", "tout, avec un style reconnaissable"]]) + fichier("""
npx shadcn@latest init
npx shadcn@latest add button dialog combobox        # écrit dans components/ui/, à vous de les modifier
""", "terminal.sh", size="sm") + co("info", "Le code est à vous, l’entretien aussi", "Aucune mise à jour automatique : une correction doit être reprise à la main. En échange, rien ne vous empêche de changer un détail.") + caption("Commandes non exécutées pour ce cours."))
S.section("Une bonne interface de composant", composant("""
import type { ComponentPropsWithRef } from "react";

type Props = ComponentPropsWithRef<"button"> & { ton?: "principal" | "discret" | "danger"; enCours?: boolean };

export function Bouton({ ton = "principal", enCours = false, type = "button", disabled, children, ...reste }: Props) {
  return (
    <button type={type} data-ton={ton} aria-busy={enCours || undefined} disabled={disabled || enCours} {...reste}>
      {enCours ? "Un instant…" : children}
    </button>
  );
}
""", "Bouton.tsx", """
render(<><Bouton onClick={() => console.log('clic')}>Payer</Bouton><Bouton enCours ton="danger">Supprimer</Bouton></>);
await user.click(screen.getByText('Payer')); console.log(html());
""", size="xs") + corr(["Peu de propriétés, nommées par intention : <code>ton</code>, pas <code>couleurFond</code>.", "Tout ce qu’accepte un vrai bouton passe : <code>onClick</code>, <code>aria-label</code>, <code>ref</code>.", "<code>type=\"button\"</code> par défaut : sinon, il envoie le formulaire."]))

S.chapter("Faire vivre", "Un produit pour l’équipe")
S.section("Le garder utile", corr(["Documenter avec Storybook : chaque état, visible et testé.", "Dire quand <b>ne pas</b> utiliser un composant.", "Relier aux maquettes : mêmes noms dans Figma et dans le code.", "Annoncer les changements, avec un délai avant suppression.", "Commencer avec cinq composants vraiment utilisés, pas cinquante."]))

S.vote("Quel nom ?", "Vous choisissez un nom pour la couleur des messages d’erreur.", ["rouge-600", "texte-danger", "couleur-3", "b3261e"], "B", "Le rôle reste vrai en thème sombre, où la valeur sera plus claire.")
S.exercise(1, "Ranger", "<p>Classez en valeur, rôle ou composant : <code>bleu-700</code>, <code>surface</code>, <code>bouton-rayon</code>, <code>16px</code>, <code>texte-discret</code>.</p>", corr(["Valeurs : <code>bleu-700</code>, <code>16px</code>.", "Rôles : <code>surface</code>, <code>texte-discret</code>.", "Composant : <code>bouton-rayon</code>. À créer seulement s’il diffère du rayon commun."]), 5)
S.exercise(2, "Trop de propriétés", "<p><code>&lt;Carte grande avecOmbre sansBord titreGras iconeGauche fondBleu /&gt;</code>. Que proposer ?</p>", corr(["Six booléens : 64 combinaisons, dont peu sont voulues.", "Une propriété <code>variante</code> avec deux ou trois choix décidés.", "Des morceaux à assembler : <code>&lt;Carte&gt;&lt;Carte.Titre/&gt;…&lt;/Carte&gt;</code>.", "L’icône devient un enfant, pas une propriété."]), 8)
S.exercise(3, "Construire ou prendre ?", "<p>Il vous faut un bouton, un calendrier accessible au clavier et une liste avec recherche. Que construisez-vous ?</p>", corr(["Bouton : le construire, c’est une balise et des jetons.", "Calendrier : le prendre (React Aria, Base UI, ou <code>&lt;input type=\"date\"&gt;</code>). Clavier, langues et lecteurs d’écran demandent des mois.", "Liste avec recherche : la prendre aussi, puis l’habiller."]), 5)
S.section("Projet Souqly · étape 4", project("Écrivez votre système.", ["Listez les couleurs et tailles déjà utilisées, réduisez-les.", "Définissez dix jetons par rôle, en clair et en sombre.", "Construisez cinq composants.", "Ajoutez le test des contrastes."],
    "passer tout le site en sombre ne demande de modifier aucun composant."), tag="Projet")
S.section("L’essentiel", ul(["Un jeton porte un rôle, pas une couleur.", "Le thème change les valeurs, jamais les composants.", "Le HTML offre déjà dialogue et bulle.", "On prend les composants difficiles, on construit les simples."]), tag="Résumé")

QUIZ = [
    ("Quel est le meilleur nom de jeton ?", ["bleu", "surface-elevee", "couleur-7", "nouveau-gris"], 1, "Il décrit le rôle, valable dans tous les thèmes."),
    ("Que fait light-dark(a, b) ?", ["Il mélange deux couleurs", "Il choisit selon le color-scheme en cours", "Il choisit selon l’heure affichée par l’ordinateur", "Il calcule un contraste"], 1, "Une seule variable suffit pour deux thèmes."),
    ("Que reçoit-on avec shadcn/ui ?", ["Une dépendance fermée", "Le code des composants dans son projet", "Un thème WordPress", "Un accès à des composants hébergés en ligne"], 1, "On peut tout modifier, et on doit tout entretenir."),
    ("Pourquoi écrire type=\"button\" ?", ["Pour que la touche Tab puisse l’atteindre", "Pour ne pas envoyer le formulaire par erreur", "Pour l’animation", "C’est obligatoire en React"], 1, "Dans un formulaire, un bouton envoie par défaut."),
    ("Quel contraste minimal pour un texte courant ?", ["2", "4,5", "10", "21"], 1, "C’est le niveau AA des règles WCAG."),
    ("Où placer le script qui lit le thème choisi ?", ["À la fin de la page", "Dans head, avant le premier affichage", "En bas de page, après tous les autres scripts", "Sur le serveur de base"], 1, "Sinon la page apparaît d’abord dans le mauvais thème."),
]
