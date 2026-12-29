"""CSS · 6 : mouvement, et de la maquette au code."""
from fk import *

S = Session("css-systemes-de-design", "c06-animation-et-maquettes", "Mouvement, et de la maquette au code",
            "Transitions, animations fluides, View Transitions et travail avec Figma", part="Le design en équipe")

S.section("Un mouvement répond à une question",
    lead("D’où vient ce panneau ? Mon clic a-t-il compté ? Où est passé l’article ? Si l’animation ne répond à rien, elle fait seulement attendre.")
    + tbl(["Usage", "Durée courante"], [["bouton, survol", "100 à 150 ms"], ["menu, bulle", "150 à 200 ms"], ["panneau, dialogue", "200 à 300 ms"], ["changement de page", "300 ms au plus"]])
    + goals(["animer sans ralentir la page ;", "faire entrer et sortir un élément ;", "respecter ceux que le mouvement gêne ;", "traduire une maquette en code."]))

S.chapter("Animer", "Peu de propriétés suffisent")
S.section("Transition et images clés", rendu("""
.carte { transition: translate 150ms ease-out, box-shadow 150ms ease-out; }
.carte:hover { translate: 0 -4px; box-shadow: 0 8px 20px #16233a33; }

@keyframes attente { to { background-position: -200% 0; } }
.squelette { background: linear-gradient(90deg, #e8eff8 40%, #f8fbff 50%, #e8eff8 60%) 0 0 / 200%; animation: attente 1.4s linear infinite; }
""", "mouvement.css", '<div class="r"><div class="carte">Au repos</div><div class="carte s">Survolée</div><div class="carte squelette">&nbsp;</div></div>', [(500, 96)], css=".r{display:flex;gap:18px;padding:22px}.r>*{flex:1;border:1px solid #cdd6e2;border-radius:8px;padding:12px;text-align:center}.s{translate:0 -4px;box-shadow:0 8px 20px #16233a33}", alt="Une carte au repos, une carte soulevée, un bloc de chargement")
    + tbl(["Propriété animée", "Travail du navigateur"], [["<code>transform</code>, <code>translate</code>, <code>scale</code>, <code>opacity</code>", "assembler : léger"], ["<code>color</code>, <code>box-shadow</code>", "repeindre"], ["<code>width</code>, <code>top</code>, <code>margin</code>", "recalculer la page : à éviter"]]))
S.section("La courbe change tout", navig("""
const b = document.body.appendChild(document.createElement("div"));
for (const courbe of ["linear", "ease-out", "ease-in"]) {
  const a = b.animate({ translate: ["0px", "100px"] }, { duration: 200, easing: courbe, fill: "both" });
  a.pause();
  const positions = [50, 100, 150].map((t) => { a.currentTime = t; return Math.round(parseFloat(getComputedStyle(b).translate)); });
  console.log(courbe.padEnd(9), positions.join("  "));
  a.cancel();
}
""", "courbes.js") + co("key", "Entrer vite, finir doucement", "Avec <code>ease-out</code>, plus de la moitié du chemin est faite au quart du temps : l’interface paraît répondre tout de suite.") + caption("Position en pixels après 50, 100 et 150 ms, mesurée dans le navigateur."))
S.section("Entrer et sortir", fichier("""
.bulle { opacity: 1; translate: 0; transition: opacity 160ms, translate 160ms, display 160ms allow-discrete, overlay 160ms allow-discrete; }
.bulle:not(:popover-open) { opacity: 0; translate: 0 8px; }          /* état de sortie */
@starting-style { .bulle:popover-open { opacity: 0; translate: 0 8px; } }   /* état d'entrée */

@media (prefers-reduced-motion: reduce) {
  *, ::before, ::after { animation-duration: 1ms !important; transition-duration: 1ms !important; }
}
""", "bulle.css", size="xs") + co("warn", "Le mouvement rend certaines personnes malades", "Vertige, nausée, migraine. Avec <code>prefers-reduced-motion</code>, remplacez les déplacements par un simple fondu, ou rien. C’est le seul <code>!important</code> facile à défendre."))
S.section("D’une page à l’autre", navig("""
const p = document.body.appendChild(document.createElement("p"));
p.textContent = "liste"; p.style.viewTransitionName = "produit";
console.log("disponible :", "startViewTransition" in document);

const t = document.startViewTransition(() => { p.textContent = "fiche"; p.style.fontSize = "40px"; });
await t.updateCallbackDone;                         // photo avant, changement, photo après
console.log("contenu :", p.textContent);
""", "transition.js") + tbl(["Contexte", "Outil"], [["même document", "<code>document.startViewTransition()</code>"], ["d’un document à l’autre", "<code>@view-transition { navigation: auto }</code>"], ["React", "Motion ; composant <code>ViewTransition</code>, à vérifier selon la version"], ["scénario complexe", "GSAP, Lottie, Rive"]]))

S.chapter("De la maquette au code", "Travailler avec Figma")
S.section("Lire avant d’écrire", corr(["Repérer ce qui se répète : ce sont les composants.", "Relever les valeurs, et les relier aux jetons : 15 px est sans doute 16.", "Demander les états absents : vide, chargement, erreur, texte très long.", "Demander ce qui se passe entre 390 et 1 440 pixels.", "Vérifier contrastes et ordre de lecture <b>avant</b> de coder."]) + tbl(["Figma", "CSS"], [["auto layout", "Flexbox"], ["hug, fill, fixed", "<code>fit-content</code>, <code>flex: 1</code>, taille fixe"], ["variables", "variables CSS, jetons"], ["composant et variantes", "composant et propriétés"], ["contraintes", "Grid, container queries"]]))
S.section("Les jetons, une seule source", js("""
const figma = { couleur: { marque: { clair: "#1a4f8b", sombre: "#8fc0f5" }, texte: { clair: "#16233a", sombre: "#e8eff8" } }, espace: { s: { valeur: 8 }, m: { valeur: 16 } } };

const css = Object.entries(figma).flatMap(([famille, jetons]) => Object.entries(jetons).map(([nom, v]) =>
  `  --${famille}-${nom}: ${"clair" in v ? `light-dark(${v.clair}, ${v.sombre})` : `${v.valeur / 16}rem`};`));
console.log(":root {\\n" + css.join("\\n") + "\\n}");
""", "jetons.js", size="xs") + co("info", "En équipe", "Style Dictionary fait ce travail pour le web, iOS et Android. Une modification dans la maquette devient une pull request."))
S.section("Code produit par une IA", tbl(["Elle fait bien", "À vérifier"], [["un premier jet depuis une image", "balises : souvent trop de <code>&lt;div&gt;</code>"], ["des variantes d’un composant", "valeurs en dur au lieu de vos jetons"], ["du texte d’exemple", "états vides, erreurs, clavier"], ["traduire d’un cadre à l’autre", "propriétés inventées ou périmées"]]) + co("tip", "Donnez-lui votre système", "Vos jetons, deux composants existants et vos règles d’accessibilité changent plus le résultat qu’une longue demande."))

S.vote("Que faut-il animer ?", "Le panneau du panier glisse depuis la droite, avec des saccades.", ["Animer right, de -300px à 0", "Animer translate, de 100% à 0", "Animer width, de 0 à 300px", "Allonger la durée à deux secondes"], "B", "Le navigateur déplace une image déjà dessinée, sans recalculer la page.")
S.exercise(1, "Supprimer", "<p>Quelles animations garder ? (a) logo qui tourne sans fin, (b) article qui rejoint le panier, (c) texte qui apparaît lettre par lettre, (d) bouton qui s’enfonce, (e) fond qui défile à une autre vitesse.</p>", corr(["Garder (b) et (d) : elles confirment une action.", "Supprimer (a) : elle attire l’œil pour rien. Au-delà de cinq secondes, il faut d’ailleurs pouvoir l’arrêter.", "Supprimer (c) : elle ralentit la lecture.", "Supprimer (e), ou la couper avec <code>prefers-reduced-motion</code>."]), 5)
S.exercise(2, "Hauteur inconnue", "<p>Animez l’ouverture d’une réponse de FAQ dont la hauteur varie, sans JavaScript.</p>", fichier("""
.reponse { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 200ms ease-out; }
details[open] + .reponse, .ouvert .reponse { grid-template-rows: 1fr; }
.reponse > div { overflow: hidden; }
""", "faq.css", size="sm") + "<p>Passer de <code>0fr</code> à <code>1fr</code> s’anime, contrairement à <code>height: auto</code>. Les navigateurs récents offrent aussi <code>interpolate-size: allow-keywords</code>.</p>", 8)
S.exercise(3, "Les questions au designer", "<p>On vous donne une seule image de la page « Mes commandes », avec quatre commandes parfaites. Écrivez cinq questions.</p>", corr(["Que voit-on sans aucune commande ?", "Et pendant le chargement, et si le réseau échoue ?", "Avec 200 commandes : pages, ou défilement ?", "Un produit au nom de 90 caractères ?", "Sur un téléphone de 360 pixels, quelles colonnes restent ?"]), 6)
S.section("Projet Souqly · étape 6", project("Donnez vie à la maquette.", ["Dessinez trois écrans dans Figma ou Penpot, avec leurs états.", "Reliez les variables aux jetons du code.", "Animez l’ajout au panier et le panneau.", "Vérifiez tout avec le mouvement réduit."],
    "un camarade ne distingue pas votre page de la maquette, et le panneau reste fluide sur un téléphone modeste."), tag="Projet")
S.section("L’essentiel", ul(["Un mouvement explique, sinon on l’enlève.", "<code>translate</code> et <code>opacity</code> d’abord.", "Le mouvement réduit est un réglage de santé.", "Une maquette montre un état ; demandez les autres."]), tag="Résumé")

QUIZ = [
    ("Quelles propriétés s’animent à moindre coût ?", ["width et height", "transform et opacity", "margin et top", "font-size et padding"], 1, "Le navigateur n’a pas à recalculer la page."),
    ("Que fait prefers-reduced-motion ?", ["Il ralentit la page", "Il indique que la personne veut moins de mouvement", "Il accélère les animations", "Il indique que l’appareil est trop lent pour animer"], 1, "On retire les déplacements, pas l’information."),
    ("Quelle durée pour un retour de bouton ?", ["1 seconde", "Environ 120 ms", "600 ms", "5 secondes"], 1, "Plus long, l’interface paraît molle."),
    ("Pourquoi ease-out pour une entrée ?", ["Il est plus joli à l’arrêt", "Le mouvement commence vite et finit doucement", "Le mouvement commence doucement et finit vite", "Il est obligatoire"], 1, "La réponse au clic paraît immédiate."),
    ("Que demander quand la maquette ne montre qu’un écran parfait ?", ["Une autre couleur", "Les états vide, chargement et erreur", "Un plus grand logo", "La version imprimée de ce même écran"], 1, "Ce sont ceux que les clients rencontreront aussi."),
    ("À quoi correspond l’auto layout de Figma ?", ["À une image", "À Flexbox", "À z-index", "À une animation"], 1, "Direction, espacement et alignement ont leurs équivalents."),
]
