"""CSS · 3 : Tailwind."""
from fk import *

S = Session("css-systemes-de-design", "c03-tailwind", "Tailwind CSS : styler dans le balisage",
            "Utilitaires, thème, variantes, composants, et les limites de la méthode", part="Le CSS moderne")

S.section("Trouver un nom pour chaque boîte",
    lead("<code>.carte-produit-interieur-haut</code>… Tailwind propose autre chose : de petites classes toutes prêtes, posées dans le balisage. On n’invente plus de noms, et supprimer un composant supprime son style.")
    + tbl(["On gagne", "On accepte"], [["aucun nom à trouver, aucune feuille qui grossit", "un balisage chargé"], ["une échelle commune d’espaces et de couleurs", "un vocabulaire à apprendre"], ["un changement reste local", "il faut des composants pour éviter les copies"]])
    + goals(["lire et écrire des classes utilitaires ;", "définir son thème ;", "combiner les variantes ;", "ranger les variantes d’un composant."]))

S.chapter("Les utilitaires", "Une classe, une déclaration")
S.section("Une carte complète", rendu("""
<article class="flex gap-4 rounded-xl border border-slate-200 p-4 shadow-sm">
  <div class="size-20 shrink-0 rounded-lg bg-sky-100"></div>
  <div class="min-w-0 flex-1">
    <h3 class="truncate font-semibold text-slate-900">Tapis berbère en laine naturelle d’Azilal</h3>
    <p class="text-sm text-slate-600">Tissé main, 120 × 180</p>
    <p class="mt-2 font-bold tabular-nums">1 200 MAD</p>
  </div>
</article>
""", "carte.html", cadres=[(420, 130)], css="body{padding:12px}", tailwind=True, alt="Une carte de produit avec image, titre coupé et prix")
    + tbl(["Classe", "Déclaration"], [["<code>p-4</code>", "<code>padding: 1rem</code> (4 × 0,25 rem)"], ["<code>size-20</code>", "largeur et hauteur de 5 rem"], ["<code>min-w-0</code>", "autorise le titre à se couper"], ["<code>p-[13px]</code>", "valeur libre : si elle revient souvent, il manque une valeur au thème"]]))
S.section("Ce que produit l’outil", shell("""
node -e "
import('@tailwindcss/node').then(async ({ compile }) => {
  const c = await compile('@import \\"tailwindcss/utilities\\" layer(utilities); @theme { --spacing: 0.25rem; --color-argile: #a5482a; }', { base: process.cwd(), onDependency() {} });
  console.log(c.build(['p-4', 'bg-argile', 'hover:underline', 'inexistante-7']).replace(/\\n\\n/g, '\\n').trim());
})"
""", "sortie.css", montre="# CSS produit pour : p-4  bg-argile  hover:underline  inexistante-7") + co("key", "Seulement ce qui est utilisé", "Tailwind lit vos fichiers et cherche des mots connus. La feuille finale contient ces classes et rien d’autre.")
    + co("warn", "Des classes entières", "<code>`bg-${couleur}-500`</code> ne marche pas : l’outil ne trouve jamais ce mot dans vos fichiers. Écrivez une table avec les noms complets."))
S.section("Votre thème", rendu("""
@theme {
  --color-argile-100: oklch(0.94 0.03 45);
  --color-argile-600: oklch(0.52 0.13 40);
  --font-titre: "DejaVu Serif", serif;
  --radius-carte: 1.25rem;
}
""", "app.css", '<div class="m-3 rounded-carte bg-argile-100 p-5"><h3 class="font-titre text-xl text-argile-600">Atelier Amina</h3><p class="mt-1 text-sm">Chaque variable du thème crée ses classes.</p></div>', [(420, 116)], tailwind=True, alt="Une carte aux couleurs du thème")
    + co("info", "Depuis la version 4", "Le thème s’écrit en CSS. Plus de fichier de configuration à démarrer, et chaque valeur reste une variable lisible par le navigateur : <code>var(--color-argile-600)</code>."))

S.chapter("Les variantes", "Quand appliquer une classe")
S.section("États, tailles, parents", rendu("""
<div class="@container p-3">
  <div class="grid gap-3 @sm:grid-cols-2">
    <a href="#" class="group rounded-lg border border-slate-300 p-3 transition hover:border-sky-600 focus-visible:outline-2">
      <span class="font-medium group-hover:underline">Vase bleu</span>
      <span class="block text-sm text-slate-500 dark:text-slate-300">90 MAD</span>
    </a>
    <label class="flex items-center gap-2 rounded-lg border border-slate-300 p-3 has-checked:border-sky-600 has-checked:bg-sky-50 dark:has-checked:bg-sky-950">
      <input type="checkbox" checked> Livraison offerte
    </label>
  </div>
</div>
""", "variantes.html", cadres=[(200, 150, "étroit"), (430, 110, "large"), (200, 150, "sombre", {"sombre": True})], css="@media (prefers-color-scheme:dark){html{background:#0f1b2d;color:#e8eff8}}", tailwind=True, alt="Le même bloc en étroit, en large et en sombre")
    + tbl(["Variante", "Quand"], [["<code>md:</code>, <code>@sm:</code>", "écran, conteneur assez large"], ["<code>hover:</code>, <code>focus-visible:</code>, <code>disabled:</code>", "état"], ["<code>group-hover:</code>, <code>peer-checked:</code>", "état d’un parent, d’un voisin"], ["<code>dark:</code>, <code>motion-reduce:</code>, <code>rtl:</code>", "préférence, sens d’écriture"], ["<code>data-[etat=ouvert]:</code>", "attribut posé par un composant"]]))
S.section("Un composant et ses variantes", js("""
const base = "inline-flex items-center rounded-lg font-medium";
const styles = {
  ton: { principal: "bg-sky-700 text-white", discret: "border border-slate-300", danger: "bg-red-700 text-white" },
  taille: { m: "h-10 px-4", s: "h-8 px-3 text-sm" },
};
export function bouton({ ton = "principal", taille = "m" } = {}) {
  if (!(ton in styles.ton)) throw new Error("ton inconnu : " + ton);
  return [base, styles.ton[ton], styles.taille[taille]].join(" ");
}
console.log(bouton());
console.log(bouton({ ton: "danger", taille: "s" }));
""", "bouton.js") + rendu("""
<button class="inline-flex items-center rounded-lg font-medium bg-sky-700 text-white h-10 px-4">Payer</button>
<button class="inline-flex items-center rounded-lg font-medium border border-slate-300 h-10 px-4">Annuler</button>
<button class="inline-flex items-center rounded-lg font-medium bg-red-700 text-white h-8 px-3 text-sm">Supprimer</button>
""", "boutons.html", cadres=[(420, 66)], css="body{padding:12px}", tailwind=True, montre=False, alt="Trois boutons") + co("tip", "Les outils courants", "<code>cva</code> ou <code>tailwind-variants</code> pour les variantes, <code>tailwind-merge</code> quand un parent doit remplacer une classe : dans <code>p-2 p-4</code>, c’est l’ordre de la feuille qui décide, pas l’ordre d’écriture."))

S.chapter("Avec mesure", "Quand ne pas l’utiliser")
S.section("Trois autres chemins", tbl(["Méthode", "Quand elle convient"], [["CSS Modules", "équipe à l’aise en CSS, styles riches"], ["CSS simple, couches et imbrication", "petit site, aucune étape de construction"], ["styles en JavaScript au fil de l’exécution", "projets existants ; coûteux avec les composants serveur"], ["Tailwind", "application en composants, plusieurs développeurs"]]) + co("warn", "@apply partout", "Recopier vos classes dans <code>.bouton { @apply … }</code> rend les inconvénients des deux mondes. Faites un composant."))

S.vote("Classe absente", "<code>class={`text-${etat}-600`}</code> ne colore rien en production. Que faire ?", ["Ajouter !important", "Écrire une table { ok: \"text-green-600\", … }", "Charger tout Tailwind", "Réinstaller le paquet"], "B", "Les noms complets apparaissent alors dans le fichier, et Tailwind les trouve.")
S.exercise(1, "Traduire", "<p>Écrivez en classes : colonne avec 1 rem d’écart, deux colonnes à partir de 48 rem, fond gris très clair, coins arrondis.</p>", fichier('<div class="grid gap-4 rounded-lg bg-slate-50 md:grid-cols-2">', "reponse.html", size="sm") + "<p><code>md</code> vaut 48 rem par défaut.</p>", 5)
S.exercise(2, "Un champ d’erreur", "<p>Sans JavaScript, montrez « Adresse incomplète » seulement quand le champ est invalide.</p>", rendu("""
<label class="block p-3">
  <span class="text-sm font-medium">Email</span>
  <input type="email" value="sara@" aria-invalid="true" class="peer mt-1 block w-full rounded-md border border-slate-400 px-3 py-1.5 aria-invalid:border-red-700">
  <span class="mt-1 hidden text-sm text-red-700 peer-aria-invalid:block">Adresse incomplète</span>
</label>
""", "champ.html", cadres=[(320, 120)], tailwind=True, alt="Un champ encadré de rouge avec un message") + "<p>En vrai, <code>peer-user-invalid:</code> attend que la personne ait fini d’écrire.</p>", 8)
S.exercise(3, "Relire", "<p>Qu’est-ce qui gêne ici ? <code>&lt;div class=\"mt-[17px] ml-[23px] text-[#1b4f8a] w-[347px]\"&gt;</code></p>", corr(["Quatre valeurs hors de l’échelle : le site perd son rythme.", "Une couleur en dur ne suivra pas le thème sombre.", "Une largeur fixe déborde sur un petit téléphone.", "Mieux : <code>mt-4 ms-6 text-marque w-full max-w-sm</code>, avec <code>marque</code> dans le thème."]), 5)
S.section("Projet Souqly · étape 3", project("Passez Souqly à Tailwind.", ["Écrivez votre thème : couleurs, polices, rayons.", "Refaites la carte, le bouton et le champ.", "Rangez les variantes du bouton dans une fonction.", "Installez l’extension de votre éditeur et le tri automatique des classes."],
    "aucune valeur entre crochets ne revient plus de deux fois."), tag="Projet")
S.section("L’essentiel", ul(["Une classe fait une chose ; le composant donne le nom.", "Le thème est une liste de variables CSS.", "Les noms de classes s’écrivent en entier.", "Il faut connaître le CSS : Tailwind en est l’écriture courte."]), tag="Résumé")

QUIZ = [
    ("Pourquoi `bg-${c}-500` ne fonctionne-t-il pas ?", ["Les accents graves sont interdits", "Tailwind cherche des noms complets dans les fichiers", "La couleur est trop claire", "Tailwind n’accepte pas les nombres au-delà de 400"], 1, "Il ne lance pas votre programme : il lit du texte."),
    ("Que vaut p-4 par défaut ?", ["4 pixels", "1 rem", "4 rem", "40 %"], 1, "Quatre fois 0,25 rem."),
    ("Où se définit le thème en version 4 ?", ["Dans le HTML", "Dans le CSS, avec @theme", "Dans package.json", "Sur le site de Tailwind"], 1, "Chaque variable crée ses classes."),
    ("À quoi sert group-hover: ?", ["À grouper des fichiers", "À réagir au survol d’un parent", "À animer une liste", "À cacher un menu"], 1, "Le parent porte la classe group."),
    ("Dans class=\"p-2 p-4\", qui gagne ?", ["Toujours la dernière écrite", "Celle placée le plus loin dans la feuille produite", "La plus petite", "Celle écrite en dernier dans l’attribut class"], 1, "L’ordre dans l’attribut ne compte pas."),
    ("Comment éviter de répéter vingt classes sur chaque bouton ?", ["Les copier avec soin", "Créer un composant Bouton", "Utiliser un identifiant", "Supprimer le style"], 1, "Le composant est l’unité de réutilisation."),
]
