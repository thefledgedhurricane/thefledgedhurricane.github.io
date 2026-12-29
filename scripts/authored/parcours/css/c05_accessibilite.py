"""CSS · 5 : accessibilité."""
from fk import *

S = Session("css-systemes-de-design", "c05-accessibilite", "L’accessibilité, dès le premier jour",
            "Clavier, lecteurs d’écran, noms, focus, annonces et vérification", part="Le design en équipe")

S.section("Rangez votre souris",
    lead("Essayez de commander sur votre site avec la seule touche Tab. Beaucoup de gens y sont obligés : bras cassé, tremblements, vue faible, ou simple panne de pavé tactile. Selon l’OMS, environ une personne sur six vit avec un handicap important.")
    + tbl(["Principe WCAG", "Question"], [["perceptible", "puis-je le voir, l’entendre ou le lire autrement ?"], ["utilisable", "puis-je le faire au clavier, sans limite de temps ?"], ["compréhensible", "le message d’erreur m’aide-t-il ?"], ["robuste", "les outils d’assistance le comprennent-ils ?"]])
    + goals(["choisir la bonne balise ;", "donner un nom à chaque commande ;", "gérer le focus ;", "tester vite et souvent."]))

S.chapter("La bonne balise", "Le plus gros du travail")
S.section("Le faux bouton", composant("""
export function Comparaison({ ajouter }: { ajouter: (d: string) => void }) {
  return (
    <>
      <div className="bouton" onClick={() => ajouter("div")}>Ajouter</div>
      <button onClick={() => ajouter("button")}>Ajouter</button>
    </>
  );
}
""", "Comparaison.tsx", """
render(<Comparaison ajouter={(d) => console.log('ajouté par', d)} />);
await user.tab(); console.log('premier arrêt de Tab :', document.activeElement?.tagName);
await user.keyboard('{Enter}'); await user.keyboard(' ');
console.log('boutons vus par un lecteur d’écran :', screen.getAllByRole('button').length);
""", size="xs") + co("key", "Une balise, quatre cadeaux", "<code>&lt;button&gt;</code> apporte le focus, Entrée, Espace et l’annonce « bouton ». Un <code>&lt;div&gt;</code> n’apporte rien.")
    + tbl(["Pour", "Balise"], [["aller ailleurs", "<code>&lt;a href&gt;</code>"], ["agir ici", "<code>&lt;button&gt;</code>"], ["se repérer", "<code>&lt;header&gt; &lt;nav&gt; &lt;main&gt; &lt;footer&gt;</code>"], ["une liste de choses", "<code>&lt;ul&gt;</code>"], ["replier", "<code>&lt;details&gt;</code>"]]))
S.section("Donner un nom", composant("""
export function Panier() {
  return (
    <section aria-labelledby="t">
      <h2 id="t">Panier</h2>
      <button>✕</button>
      <button aria-label="Retirer le vase bleu">✕</button>
      <input placeholder="Code promo" />
      <label>Ville <input /></label>
    </section>
  );
}
""", "Panier.tsx", """
render(<Panier />);
const { computeAccessibleName } = await import('dom-accessibility-api');
for (const e of screen.getAllByRole('button')) console.log('bouton :', JSON.stringify(computeAccessibleName(e)));
console.log('par étiquette « Ville » :', screen.queryAllByLabelText('Ville').length, '| « Code promo » :', screen.queryAllByLabelText('Code promo').length);
""", size="xs") + co("warn", "Le placeholder n’est pas une étiquette", "Il disparaît dès la première lettre, et il est souvent trop pâle.") + co("tip", "La première règle d’ARIA", "Ne pas utiliser ARIA si une balise HTML suffit. Un mauvais <code>role</code> est pire que rien : il promet un comportement qui n’existe pas."))

S.chapter("Le focus", "Où suis-je ?")
S.section("Le montrer", rendu("""
:focus-visible { outline: 3px solid #1a4f8b; outline-offset: 3px; }      /* au clavier, pas à la souris */

.saut { position: absolute; inset-inline-start: 12px; top: -60px; }
.saut:focus { top: 8px; }                                              /* apparaît au premier Tab */
""", "focus.css", '<a class="saut" href="#c">Aller au contenu</a><nav><a href="#">Accueil</a> <a href="#">Catalogue</a> <a href="#">Panier</a></nav>', [(400, 100, "au premier Tab")], css="nav{padding:56px 14px 12px;display:flex;gap:18px}.saut{background:#fff;padding:4px 10px}", script="document.querySelector('.saut').focus({focusVisible:true})", alt="Le lien « Aller au contenu » apparaît, entouré d’un trait bleu")
    + co("warn", "outline: none", "Cette ligne rend un site inutilisable au clavier. Changez le style du contour, ne le supprimez pas."))
S.section("Le déplacer, l’annoncer", composant("""
import { useRef, useState } from "react";

export function Liste({ depart }: { depart: string[] }) {
  const [produits, setProduits] = useState(depart);
  const [message, setMessage] = useState("");
  const titre = useRef<HTMLHeadingElement>(null);
  const retirer = (p: string) => {
    setProduits((l) => l.filter((x) => x !== p));
    setMessage(`${p} retiré du panier`);
    titre.current?.focus();                          // le bouton va disparaître : où ira le focus ?
  };
  return (
    <>
      <h2 ref={titre} tabIndex={-1}>Panier ({produits.length})</h2>
      <ul>{produits.map((p) => <li key={p}>{p} <button onClick={() => retirer(p)}>Retirer {p}</button></li>)}</ul>
      <p role="status">{message}</p>
    </>
  );
}
""", "Liste.tsx", """
render(<Liste depart={['Vase', 'Bol']} />);
await user.click(screen.getByText('Retirer Vase'));
console.log('focus :', document.activeElement?.textContent, '| annonce :', screen.getByRole('status').textContent);
""", size="xs") + tbl(["Zone", "Lecture"], [["<code>role=\"status\"</code>", "après la phrase en cours"], ["<code>role=\"alert\"</code>", "tout de suite : à garder pour une vraie urgence"]]) + caption("La zone doit exister <b>avant</b> le message, sinon beaucoup de lecteurs ne disent rien."))

S.chapter("Formulaires et couleurs", "Les erreurs les plus courantes")
S.section("Un champ complet", rendu("""
<label for="tel">Téléphone</label>
<p id="aide">Pour prévenir le livreur. Exemple : 0612345678</p>
<input id="tel" type="tel" autocomplete="tel" inputmode="tel" value="06123"
       aria-describedby="aide erreur" aria-invalid="true" required>
<p id="erreur">⚠ Il manque des chiffres : il en faut dix.</p>
""", "champ.html", cadres=[(440, 150)], css="body{padding:12px}label{font-weight:600}p{margin:2px 0;font-size:14px;color:#51617a}input{width:100%;padding:7px 10px;border:2px solid #b3261e;border-radius:6px;margin:4px 0}#erreur{color:#b3261e}", alt="Un champ avec étiquette, aide et message d’erreur")
    + corr(["Une étiquette visible, reliée au champ.", "Un message qui dit comment corriger.", "La couleur ne porte jamais seule l’information : un signe et un texte.", "<code>autocomplete</code> : moins à taper pour tous.", "Une cible d’au moins 24 pixels, plutôt 44 au doigt."]))
S.section("Vérifier", tbl(["Moyen", "Trouve", "Durée"], [["axe, Lighthouse, dans la CI", "une partie seulement : contrastes, noms absents", "secondes"], ["Tab, d’un bout à l’autre", "focus perdu, ordre étrange, piège", "5 minutes"], ["zoom à 200 %, puis 400 %", "texte coupé", "2 minutes"], ["NVDA, VoiceOver ou TalkBack", "ce que la page raconte vraiment", "30 minutes"], ["une personne concernée", "ce que vous n’imaginiez pas", "une rencontre"]]) + co("info", "Pas seulement une bonne action", "L’acte européen sur l’accessibilité s’applique depuis juin 2025 à une grande partie du commerce en ligne vendu dans l’Union. Renseignez-vous si vous exportez."))

S.vote("Quelle balise ?", "Une icône de corbeille qui supprime une ligne.", ["Un div avec onclick et un curseur main", "Un button avec aria-label « Supprimer la commande 12 »", "Un lien vers # avec l’icône", "Un span avec role et tabindex"], "B", "C’est une action, donc un bouton. Et il faut un nom : l’icône seule ne se lit pas.")
S.exercise(1, "Texte des images", "<p>Quel <code>alt</code> pour : (a) photo d’un vase en vente, (b) trait décoratif, (c) logo qui mène à l’accueil, (d) graphique des ventes ?</p>", corr(["(a) « Vase bleu à motifs géométriques, 30 cm »", "(b) <code>alt=\"\"</code> : vide, mais présent", "(c) « Souqly, accueil » : la destination", "(d) une phrase de conclusion, et les chiffres dans un tableau à côté"]), 5)
S.exercise(2, "Les fenêtres pièges", "<p>Une fenêtre s’ouvre. Au clavier, Tab parcourt la page <b>derrière</b>. Que faut-il, et quel est le plus court chemin ?</p>", corr(["Le focus entre dans la fenêtre à l’ouverture.", "La page derrière devient inerte.", "Échap ferme, et le focus revient au bouton.", "Le plus court chemin : <code>&lt;dialog&gt;</code> et <code>showModal()</code>, qui font tout cela."]), 6)
S.exercise(3, "Écrire le test", "<p>Écrivez un test qui échoue si le bouton « Payer » n’est pas atteignable au clavier.</p>", composant("""
export function Paiement() {
  return <form><label>Nom <input /></label><button type="button">Payer</button></form>;
}
""", "Paiement.tsx", """
render(<Paiement />);
let trouve = false;
for (let i = 0; i < 10 && !trouve; i++) { await user.tab(); trouve = document.activeElement === screen.getByRole('button', { name: 'Payer' }); }
console.log(trouve ? 'atteint au clavier' : 'ÉCHEC');
""", size="sm") + "<p>On presse Tab jusqu’à dix fois, en cherchant le bouton par son rôle et son nom.</p>", 8)
S.section("Projet Souqly · étape 5", project("Rendez Souqly utilisable par tous.", ["Commandez au clavier seul et notez chaque blocage.", "Corrigez noms, étiquettes et focus.", "Ajoutez axe dans vos tests.", "Écoutez la page produit avec un lecteur d’écran."],
    "une personne commande les yeux fermés, avec un lecteur d’écran, sans votre aide."), tag="Projet")
S.section("L’essentiel", ul(["La bonne balise fait l’essentiel.", "Chaque commande a un nom, chaque champ une étiquette.", "Le focus se voit et ne se perd jamais.", "Un outil trouve une partie des défauts, le clavier trouve la suite."]), tag="Résumé")

QUIZ = [
    ("Quelle est la première règle d’ARIA ?", ["Mettre un rôle partout", "Ne pas l’utiliser si une balise HTML suffit", "Ajouter un rôle à chaque balise de la page", "Le réserver aux images"], 1, "La balise apporte aussi le comportement."),
    ("Quel alt pour une image décorative ?", ["« image »", "Vide : alt=\"\"", "Le nom du fichier", "Aucun attribut"], 1, "Sans attribut, certains lecteurs disent le nom du fichier."),
    ("Que faut-il à un bouton qui ne montre qu’une icône ?", ["Une ombre", "Un nom accessible", "Un double clic", "Un son"], 1, "Avec aria-label, ou un texte caché visuellement."),
    ("Quand le style :focus-visible apparaît-il surtout ?", ["À chaque clic de souris sur un bouton", "Lors de la navigation au clavier", "Au chargement", "À l’impression"], 1, "La souris ne le déclenche pas sur un bouton."),
    ("Un test automatique sans erreur prouve-t-il l’accessibilité ?", ["Oui, si toutes les pages du site sont testées", "Non, il ne trouve qu’une partie des défauts", "Oui, avec un score de 100", "Seulement en français"], 1, "Il ne juge ni l’ordre, ni le sens, ni la facilité."),
    ("Comment annoncer « Produit ajouté » ?", ["Par une couleur", "Dans une zone role=\"status\" déjà présente", "En déplaçant le focus en haut de la page", "En rechargeant la page"], 1, "Le lecteur d’écran la lit sans déplacer le focus."),
]
