"""CSS et systèmes de design · 1 : cascade, flex, grid."""
from fk import *

S = Session("css-systemes-de-design", "c01-cascade-et-mise-en-page", "La cascade, Flexbox et Grid",
            "Savoir pourquoi une règle gagne, et placer n’importe quoi sans tâtonner", part="Le CSS moderne")

S.section("« J’ajoute !important et ça marche »",
    lead("Oui, une fois. La semaine suivante, il en faut un deuxième pour battre le premier. Le CSS n’est pas capricieux : il suit quatre règles, dans l’ordre.")
    + tbl(["Ordre", "Question", "Gagne"], [["1", "origine et importance", "votre feuille devant celle du navigateur ; <code>!important</code> inverse l’ordre"], ["2", "couche (<code>@layer</code>)", "la dernière déclarée"], ["3", "poids du sélecteur", "le plus précis : identifiant, puis classe, puis élément"], ["4", "position", "la dernière écrite"]])
    + goals(["prévoir quelle règle gagne ;", "ranger une feuille en couches ;", "choisir entre Flexbox et Grid ;", "écrire une mise en page complète."]))

S.chapter("Qui gagne ?", "La cascade")
S.section("Des couches plutôt que des combats", rendu("""
@layer base, composants, utilitaires;                 /* l'ordre se décide ici, une fois */

@layer utilitaires { .rouge { color: #b3261e; } }
@layer composants  { #menu .carte p { color: #1a4f8b; } }     /* plus précis, mais couche plus basse */
@layer base        { p { color: gray; } }
""", "couches.css", '<div id="menu" style="padding:12px 18px"><div class="carte"><p class="rouge" style="margin:0">Je suis rouge : la couche passe avant le poids.</p></div></div>', [(560, 50)], alt="Un texte rouge")
    + co("key", "Le poids ne compte que dans une même couche", "On peut ainsi intégrer une bibliothèque dans une couche basse, et la modifier avec une simple classe.")
    + co("warn", "Hors couche, on gagne", "Une règle écrite sans <code>@layer</code> bat toutes les couches. Rangez tout, ou presque rien."))
S.section("Une boîte sans surprise", rendu("""
*, *::before, *::after { box-sizing: border-box; }       /* la largeur comprend bordure et marge intérieure */
.simple { box-sizing: content-box; }
.simple, .bordure { width: 220px; padding: 16px; border: 4px solid #1a4f8b; margin: 10px; }
""", "boites.css", '<div class="simple">content-box : 260 px</div><div class="bordure">border-box : 220 px</div>', [(560, 150)], alt="La première boîte est plus large que la seconde")
    + tbl(["Unité", "Relative à", "Pour"], [["<code>rem</code>", "la taille choisie par le lecteur", "textes, espaces"], ["<code>%</code>, <code>fr</code>", "la place disponible", "colonnes"], ["<code>ch</code>", "la largeur d’un zéro", "longueur de ligne : 65ch"], ["<code>dvh</code>", "la hauteur visible, barre du téléphone comprise", "plein écran"], ["<code>px</code>", "rien", "bordures"]]))

S.chapter("Placer", "Une direction, ou deux ?")
S.section("Flexbox : une ligne qui s’adapte", rendu("""
.barre  { display: flex; align-items: center; gap: 16px; padding: 12px 18px; border-bottom: 1px solid #cdd6e2; }
.pousse { margin-inline-start: auto; }                   /* prend tout l'espace libre */
.barre input { flex: 1 1 12rem; min-width: 0; padding: 6px 10px; border: 1px solid #8a99ad; border-radius: 6px; }
""", "barre.css", '<nav class="barre"><b>Souqly</b><input placeholder="Chercher un produit" aria-label="Chercher"><span>Panier (2)</span></nav><nav class="barre"><b>Souqly</b><span>Catalogue</span><span class="pousse">Se connecter</span></nav>', [(700, 124)], alt="Deux barres de navigation")
    + tbl(["<code>flex</code>", "Sens"], [["<code>1 1 12rem</code>", "part de 12rem, grandit et rétrécit"], ["<code>none</code>", "garde sa taille"], ["<code>1</code>", "partage l’espace à égalité"]])
    + co("warn", "Le texte qui déborde", "Un élément flex refuse d’être plus petit que son contenu. <code>min-width: 0</code> lève cette limite."))
S.section("Grid : lignes et colonnes", rendu("""
.page {
  display: grid; min-height: 100vh; gap: 10px; padding: 10px;
  grid-template: "tete tete" auto
                 "cote corps" 1fr
                 "pied pied"  auto / 150px 1fr;
}
header { grid-area: tete; } aside { grid-area: cote; } main { grid-area: corps; } footer { grid-area: pied; }
""", "page.css", '<div class="page"><header>En-tête</header><aside>Filtres</aside><main>Produits</main><footer>Pied</footer></div>', [(620, 250)], css=".page>*{background:#e8eff8;border-radius:6px;padding:10px 14px;color:#1a4f8b;font-weight:600}", alt="Une page en quatre zones")
    + co("key", "La règle simple", "Une seule direction, tailles dictées par le contenu : Flexbox. Deux directions, ou un plan décidé d’avance : Grid. On les emboîte sans hésiter."))
S.section("Une grille de cartes sans media query", rendu("""
.cartes { display: grid; gap: 12px; padding: 12px; grid-template-columns: repeat(auto-fill, minmax(min(100%, 150px), 1fr)); }
.carte  { display: grid; grid-row: span 3; grid-template-rows: subgrid; gap: 4px; border: 1px solid #cdd6e2; border-radius: 8px; padding: 10px; }
""", "cartes.css", '<div class="cartes"><div class="carte"><b>Bol</b><span>Zellige</span><b>35 MAD</b></div><div class="carte"><b>Tapis berbère en laine</b><span>Fait main, 120 × 180</span><b>1 200 MAD</b></div><div class="carte"><b>Vase</b><span>Safi</span><b>90 MAD</b></div></div>', [(500, 175, "500 px"), (190, 330, "190 px")], alt="Trois cartes en ligne, puis en colonne")
    + co("def", "subgrid", "La carte emprunte les lignes de la grille parente : titres et prix restent alignés, même quand un titre prend deux lignes."))

S.chapter("Chercher la panne", "Avec les outils du navigateur")
S.section("Cinq réflexes", tbl(["Symptôme", "Cause fréquente"], [["la règle est barrée dans l’inspecteur", "une autre gagne : lire laquelle, juste au-dessus"], ["<code>z-index: 9999</code> sans effet", "un parent a créé son propre empilement (<code>opacity</code>, <code>transform</code>…)"], ["<code>height: 100%</code> sans effet", "le parent n’a pas de hauteur"], ["une barre horizontale apparaît", "un enfant plus large : chercher avec <code>* { outline: 1px solid red }</code>"], ["une marge disparaît", "deux marges verticales fusionnent ; <code>gap</code> évite le problème"]]) + rendu("""
<div style="position:relative; opacity:.99">              <!-- opacity crée un empilement -->
  <div class="a" style="position:absolute; z-index:9999">z-index 9999</div>
</div>
<div class="b" style="position:relative; z-index:1">z-index 1, pourtant devant</div>
""", "empilement.html", cadres=[(560, 90)], css="body{padding:14px}.a{background:#f3c9c5;padding:14px 20px;left:0;top:0}.b{background:#1a4f8b;color:#fff;padding:10px 16px;margin:26px 0 0 60px;width:260px}", alt="Le bloc de z-index 1 passe devant celui de 9999"))

S.vote("Flexbox ou Grid ?", "Un formulaire : étiquettes à gauche, champs à droite, toutes les colonnes alignées.", ["Flexbox sur chaque ligne", "Grid, deux colonnes", "Un tableau HTML", "Des positions absolues"], "B", "Les étiquettes doivent partager une même largeur d’une ligne à l’autre : il y a donc deux directions.")
S.exercise(1, "Qui gagne ?", "<p>Le lien porte <code>class=\"bouton\"</code> dans <code>&lt;nav id=\"haut\"&gt;</code>. Quelle couleur ?</p>" + fichier("""
#haut a { color: green; }
.bouton { color: blue; }
a       { color: black; }
.bouton { color: orange; }
""", "liens.css", size="sm"), "<p><b>Vert.</b> Un identifiant pèse plus que toutes les classes. Pour que <code>.bouton</code> gagne sans hausser le ton : écrire <code>:where(#haut) a</code>, dont l’identifiant ne pèse rien, ou ranger les règles en couches.</p>", 5)
S.exercise(2, "Centrer", "<p>Centrez un bloc dans l’écran, dans les deux directions, avec deux déclarations.</p>", rendu("""
.ecran { display: grid; place-items: center; min-height: 100dvh; }
""", "centre.css", '<div class="ecran"><div style="background:#e8eff8;padding:14px 22px;border-radius:8px">Au milieu</div></div>', [(560, 120)], alt="Un bloc centré"), 5)
S.exercise(3, "Le pied de page", "<p>Le pied remonte quand la page est courte. Collez-le en bas, sans position fixe.</p>", rendu("""
body { min-height: 100dvh; display: grid; grid-template-rows: auto 1fr auto; }
""", "pied.css", "<header>En-tête</header><main>Peu de contenu</main><footer>Pied de page</footer>", [(560, 160)], css="header,footer{background:#1a4f8b;color:#fff;padding:8px 14px}main{padding:14px}", alt="Le pied de page est en bas") + "<p>La ligne du milieu, <code>1fr</code>, prend la place restante.</p>", 6)
S.section("Projet Souqly · étape 1", project("Posez la structure du site.", ["Créez les couches de votre feuille.", "Écrivez l’en-tête, la page et le pied.", "Affichez les produits dans une grille avec <code>subgrid</code>.", "Essayez avec un titre de quatre lignes et un prix très long."],
    "de 320 à 1 600 pixels, rien ne déborde et aucun <code>!important</code> n’est écrit."), tag="Projet")
S.section("L’essentiel", ul(["Origine, couche, poids, position : dans cet ordre.", "Les couches rendent les combats inutiles.", "Flexbox pour une direction, Grid pour deux.", "L’inspecteur dit toujours quelle règle a gagné."]), tag="Résumé")

QUIZ = [
    ("Que regarde la cascade avant le poids du sélecteur ?", ["La longueur du fichier", "La couche de la règle", "Le nom de la classe", "La couleur"], 1, "Une règle simple d’une couche haute bat une règle précise d’une couche basse."),
    ("Que change box-sizing: border-box ?", ["La largeur comprend aussi la marge extérieure", "La largeur comprend bordure et marge intérieure", "La marge extérieure disparaît", "La boîte devient flexible"], 1, "La taille écrite est la taille vue."),
    ("Quel outil pour aligner lignes et colonnes ensemble ?", ["Flexbox", "Grid", "float", "z-index"], 1, "Grid travaille dans deux directions."),
    ("Pourquoi écrire min-width: 0 sur un élément flex ?", ["Pour lui interdire de rétrécir quand la place manque", "Pour lui permettre d’être plus étroit que son contenu", "Pour le centrer", "Pour imposer sa taille"], 1, "Sinon un mot long élargit toute la ligne."),
    ("Un z-index de 9999 reste derrière. Pourquoi ?", ["Le nombre est trop grand", "Un parent forme son propre empilement", "Il manque un point-virgule", "Les nombres au-dessus de 999 sont ignorés"], 1, "Le nombre ne compte qu’à l’intérieur de ce parent."),
    ("Que fait repeat(auto-fill, minmax(150px, 1fr)) ?", ["Quinze colonnes fixes", "Autant de colonnes que la largeur le permet", "Autant de lignes que la hauteur le permet", "Des lignes égales"], 1, "La grille s’adapte sans media query."),
]
