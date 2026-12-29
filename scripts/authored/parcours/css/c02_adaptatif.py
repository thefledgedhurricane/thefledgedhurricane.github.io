"""CSS · 2 : adaptatif et container queries."""
from fk import *

S = Session("css-systemes-de-design", "c02-mise-en-page-adaptative", "Du téléphone au grand écran",
            "Mobile d’abord, tailles fluides, container queries et images", part="Le CSS moderne")

S.section("Trois largeurs ne suffisent plus",
    lead("Téléphone, tablette, ordinateur ? Il y a aussi la fenêtre à moitié d’écran, le téléphone pliant, et le lecteur qui grossit le texte à 200 %. On ne vise pas des appareils : on laisse le contenu dire quand il est à l’étroit.")
    + goals(["écrire mobile d’abord ;", "rendre textes et espaces fluides ;", "adapter un composant à sa place, pas à l’écran ;", "servir la bonne image."]))

S.chapter("Mobile d’abord", "Le plus simple par défaut")
S.section("Ajouter, au lieu de défaire", rendu("""
.fiche { display: grid; gap: 14px; padding: 14px; }              /* téléphone : une colonne */
.photo { background: #cfdff0; border-radius: 8px; aspect-ratio: 4 / 3; }

@media (width >= 30rem) {                                      /* assez de place : deux colonnes */
  .fiche { grid-template-columns: 2fr 3fr; align-items: start; }
}
""", "fiche.css", '<div class="fiche"><div class="photo"></div><div><h3 style="margin:0">Tapis berbère</h3><p style="margin:6px 0">Laine naturelle, tissé main à Azilal.</p><b>1 200 MAD</b></div></div>', [(230, 320, "230 px"), (500, 170, "500 px")], alt="Une colonne à 230 pixels, deux colonnes à 500")
    + co("key", "Des seuils en rem", "Quand le lecteur double la taille du texte, un seuil en <code>rem</code> suit. Un seuil en pixels garde deux colonnes illisibles.")
    + fichier('<meta name="viewport" content="width=device-width, initial-scale=1">', "index.html", size="sm")
    + caption("Sans cette ligne, le téléphone dessine une page de 980 pixels, puis la rétrécit. Et n’ajoutez jamais <code>user-scalable=no</code> : zoomer est un droit."))
S.section("Des tailles qui glissent", rendu("""
h1 { font-size: clamp(1.4rem, 0.9rem + 2.6vw, 2.6rem); margin: 0; line-height: 1.15; text-wrap: balance; }
p  { max-width: 65ch; text-wrap: pretty; }
body { padding: clamp(12px, 4vw, 40px); }
""", "fluide.css", "<h1>Des objets faits main, partout au Maroc</h1><p>Chaque pièce est signée par son artisan.</p>", [(240, 200, "240 px"), (500, 200, "500 px")], alt="Le titre grandit avec la largeur")
    + js("""
const px = (rem) => rem * 16;
const titre = (largeur) => Math.min(px(2.6), Math.max(px(1.4), px(0.9) + 0.026 * largeur)).toFixed(1);
for (const l of [320, 768, 1280]) console.log(l + " px →", titre(l), "px");
""", "clamp.js") + co("tip", "Gardez une part en rem", "Une taille écrite seulement en <code>vw</code> ne grossit pas avec le zoom du texte."))

S.chapter("Le composant avant l’écran", "Container queries")
S.section("Le même composant, deux places", rendu("""
.zone { container: zone / inline-size; }                         /* « mesure-toi ici » */
.produit { display: grid; gap: 8px; border: 1px solid #cdd6e2; border-radius: 8px; padding: 10px; }

@container zone (width >= 300px) {
  .produit { grid-template-columns: 90px 1fr; align-items: center; }
}
""", "produit.css", '<div class="page"><div class="zone"><div class="produit"><div class="im"></div><div><b>Vase bleu</b><br>90 MAD</div></div></div><div class="zone"><div class="produit"><div class="im"></div><div><b>Vase bleu</b><br>90 MAD</div></div></div></div>', [(640, 190)], css=".page{display:grid;grid-template-columns:160px 1fr;gap:16px;padding:12px}.im{background:#cfdff0;border-radius:6px;height:76px}", alt="Le même composant, vertical à gauche et horizontal à droite")
    + co("key", "L’écran est le même", "Une media query aurait donné la même forme aux deux. Un composant de bibliothèque ne sait pas où il sera posé : il regarde son conteneur.")
    + co("warn", "Pas soi-même", "Un élément ne peut pas s’interroger sur sa propre taille. Le conteneur est toujours un <b>parent</b>."))
S.section("Choisir selon le contenu", rendu("""
.champ:has(input:user-invalid, input[aria-invalid="true"]) { color: #b3261e; border-color: currentColor; }
.liste:not(:has(li))::before { content: "Votre panier est vide."; color: #51617a; }
""", "has.css", '<label class="champ">Email<input value="sara@" aria-invalid="true"></label><label class="champ">Ville<input value="Fès"></label><ul class="liste"></ul>', [(560, 150)], css="body{padding:12px}.champ{display:flex;gap:10px;border:1px solid #cdd6e2;border-radius:6px;padding:6px 10px;margin-bottom:8px}.champ input{border:0;flex:1}.liste{margin:0;padding:0}", alt="Le champ en erreur est encadré de rouge")
    + co("def", ":has()", "« Le parent qui contient… ». Avant, il fallait du JavaScript."))

S.chapter("Images et préférences", "Moins lourd, plus respectueux")
S.section("La bonne image", fichier("""
<img src="/tapis-800.avif" alt="Tapis berbère à losanges rouges"
     srcset="/tapis-400.avif 400w, /tapis-800.avif 800w, /tapis-1600.avif 1600w"
     sizes="(width >= 60rem) 33vw, (width >= 30rem) 50vw, 100vw"
     width="800" height="600" loading="lazy" decoding="async">
""", "tapis.html", size="sm") + js("""
const fichiers = [400, 800, 1600];
const choisir = (cssPx, densite) => fichiers.find((f) => f >= cssPx * densite) ?? fichiers.at(-1);
console.log("téléphone 390 px, écran ×2, pleine largeur →", choisir(390, 2));
console.log("ordinateur 1440 px, un tiers →", choisir(1440 / 3, 1));
""", "choix-image.js") + tbl(["Attribut", "Évite"], [["<code>width</code> et <code>height</code>", "la page qui saute au chargement"], ["<code>sizes</code>", "de charger l’image de 1600 px pour une vignette"], ["<code>loading=\"lazy\"</code>", "les images jamais vues ; à ne pas mettre sur la première"]]) + caption("Le navigateur reste libre de son choix : il peut réutiliser une image plus grande déjà en cache."))
S.section("Écouter le lecteur", tbl(["Préférence", "Requête"], [["thème sombre", "<code>prefers-color-scheme: dark</code>"], ["moins de mouvement", "<code>prefers-reduced-motion: reduce</code>"], ["plus de contraste", "<code>prefers-contrast: more</code>"], ["pas de souris précise", "<code>pointer: coarse</code> : boutons plus grands"], ["pas de survol", "<code>hover: none</code> : ne rien cacher derrière un survol"]]))

S.vote("Media ou container ?", "Une carte de produit apparaît dans la page, dans un panneau latéral et dans un email interne.", ["Une media query par page", "Une container query dans la carte", "Trois composants", "Du JavaScript qui mesure l’écran"], "B", "Sa forme dépend de la place reçue, pas de l’écran.")
S.exercise(1, "Un tableau sur téléphone", "<p>Un tableau de six colonnes déborde. Rendez-le utilisable sans changer le HTML.</p>", rendu("""
.defile { overflow-x: auto; }                    /* le tableau défile, pas la page */
.defile table { min-width: 34rem; border-collapse: collapse; }
.defile :is(th, td):first-child { position: sticky; left: 0; background: #fff; box-shadow: 1px 0 #cdd6e2; }
""", "tableau.css", '<div class="defile" tabindex="0" role="region" aria-label="Commandes"><table><tr><th>Numéro<th>Client<th>Ville<th>Date<th>Total<th>État</tr><tr><td>12<td>Sara<td>Fès<td>3 déc.<td>90 MAD<td>payée</tr><tr><td>13<td>Omar<td>Oujda<td>4 déc.<td>450 MAD<td>envoyée</tr></table></div>', [(360, 120)], css="th,td{padding:7px 12px;text-align:left;border-bottom:1px solid #cdd6e2;white-space:nowrap}", script="document.querySelector('.defile').scrollLeft=90", alt="La première colonne reste visible pendant le défilement") + "<p><code>tabindex=\"0\"</code> permet de défiler au clavier.</p>", 8)
S.exercise(2, "Lire une formule", "<p>Que vaut <code>clamp(1rem, 4vw, 1.5rem)</code> à 320, 480 et 1 000 pixels ? Quel est le défaut ?</p>", js("""
for (const l of [320, 480, 1000]) console.log(l, Math.min(24, Math.max(16, 0.04 * l)));
""", "valeurs.js") + "<p>La partie centrale ne contient que des <code>vw</code> : entre les deux bornes, le zoom du texte n’a pas d’effet. Écrire plutôt <code>0.6rem + 1.6vw</code>.</p>", 5)
S.exercise(3, "Sans survol", "<p>« Ajouter au panier » n’apparaît qu’au survol de la carte. Que se passe-t-il au doigt et au clavier ? Corrigez.</p>", fichier("""
.ajouter { opacity: 1; }
@media (hover: hover) and (pointer: fine) {
  .carte .ajouter { opacity: 0; }
  .carte:is(:hover, :focus-within) .ajouter { opacity: 1; }
}
""", "ajouter.css", size="sm") + "<p>Au doigt, pas de survol : le bouton restait introuvable. <code>:focus-within</code> le montre aussi au clavier.</p>", 6)
S.section("Projet Souqly · étape 2", project("Adaptez tout le site.", ["Écrivez chaque page pour 320 pixels d’abord.", "Transformez la carte de produit avec une container query.", "Donnez tailles et formats aux images.", "Essayez avec le texte à 200 %."],
    "à 320 pixels et texte doublé, on peut acheter un produit sans défilement horizontal."), tag="Projet")
S.section("L’essentiel", ul(["On part du petit écran et on ajoute.", "Un composant regarde son conteneur, une page regarde l’écran.", "<code>clamp</code> remplace bien des seuils.", "Une image a une taille, un format et un texte."]), tag="Résumé")

QUIZ = [
    ("À quoi réagit une container query ?", ["À la taille de l’écran", "À la taille d’un parent déclaré conteneur", "À la taille du texte seulement", "À la largeur de la fenêtre du navigateur"], 1, "Le même composant peut donc avoir deux formes sur un même écran."),
    ("Pourquoi écrire un seuil en rem ?", ["Il reste identique quel que soit le réglage du lecteur", "Il suit la taille de texte choisie par le lecteur", "Les pixels sont interdits", "Pour les vieux navigateurs"], 1, "Un texte agrandi a besoin de plus de place."),
    ("Que fait clamp(a, b, c) ?", ["Il additionne trois tailles", "Il garde b entre a et c", "Il choisit au hasard", "Il anime de a vers c"], 1, "Une valeur fluide avec deux bornes."),
    ("À quoi servent width et height sur une image ?", ["À télécharger une version plus petite du fichier", "À réserver sa place avant le chargement", "À la compresser", "À choisir son format"], 1, "La page ne saute plus."),
    ("Que choisit .champ:has(input:focus) ?", ["Le champ de saisie", "Le parent dont la saisie est active", "Le champ placé juste après la saisie", "Le premier champ"], 1, "Le sélecteur porte sur le parent."),
    ("Faut-il mettre loading=\"lazy\" sur la grande image du haut ?", ["Oui, elle est la plus lourde de la page", "Non, elle doit arriver au plus vite", "Seulement en AVIF", "Seulement sur ordinateur"], 1, "La retarder ralentit l’affichage principal."),
]
