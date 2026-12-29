"""Front-end avancé · 6 : langues et sens d’écriture."""
from fk import *

CARTE = '<div class="carte"><div class="photo"></div><div><b>{n}</b><p>{t}</p></div><button>{b} <span class="fleche">→</span></button></div>'
FR = CARTE.format(n="Tapis berbère", t="Laine, 120 × 180", b="Voir")
AR = CARTE.format(n="سجاد أمازيغي", t="صوف، 120 × 180", b="عرض")
S = Session("front-end-avance", "c06-langues-et-sens-d-ecriture", "Français, arabe, anglais : une seule application",
            "Traductions, pluriels, nombres, dates et mise en page de droite à gauche", part="Aller plus loin")

S.section("« Vous avez 1 articles »",
    lead("Trois langues, deux sens d’écriture, des pluriels à six formes. Ajouté à la fin, c’est une réécriture. Prévu dès le début, c’est presque gratuit.")
    + goals(["organiser les textes ;", "laisser <code>Intl</code> écrire nombres et dates ;", "traiter les vrais pluriels ;", "écrire un CSS qui marche dans les deux sens."]))

S.chapter("Les textes", "Des phrases entières")
S.section("Ne jamais coller des morceaux", js("""
// mauvais : l'ordre des mots change d'une langue à l'autre
const colle = (n) => "Vous avez " + n + " article" + (n > 1 ? "s" : "");
console.log(colle(0));

const messages = {
  fr: { panier: { one: "Vous avez {n} article", other: "Vous avez {n} articles" } },
  en: { panier: { one: "You have {n} item", other: "You have {n} items" } },
  ar: { panier: { zero: "سلتك فارغة", one: "لديك منتج واحد", two: "لديك منتجان", few: "لديك {n} منتجات", many: "لديك {n} منتجًا", other: "لديك {n} منتج" } },
};
function t(langue, cle, n) {
  const formes = messages[langue][cle], forme = new Intl.PluralRules(langue).select(n);
  return (formes[forme] ?? formes.other).replace("{n}", new Intl.NumberFormat(langue === "ar" ? "ar-MA" : langue).format(n));
}
for (const n of [0, 1, 2, 5, 11, 100]) console.log(String(n).padStart(3), "|", t("fr", "panier", n), "|", t("en", "panier", n), "|", t("ar", "panier", n));
""", "pluriels.js", size="xs") + co("key", "0 est singulier en français, pluriel en anglais", "Et l’arabe a six formes. <code>Intl.PluralRules</code> connaît ces règles pour toutes les langues : n’écrivez jamais <code>n &gt; 1</code>."))
S.section("Nombres, prix, dates", js("""
const d = new Date("2026-12-29T17:30:00Z"), o = { dateStyle: "long", timeStyle: "short", timeZone: "Africa/Casablanca" };
for (const l of ["fr-MA", "ar-MA", "en-GB"]) {
  console.log(l, "|", new Intl.NumberFormat(l, { style: "currency", currency: "MAD" }).format(1234.5), "|", new Intl.DateTimeFormat(l, o).format(d));
}
console.log(new Intl.RelativeTimeFormat("fr", { numeric: "auto" }).format(-1, "day"), "|", new Intl.ListFormat("fr").format(["bol", "vase", "plat"]));
console.log(["Zellige", "écharpe", "Étagère", "bol"].sort().join(", "), " puis ", ["Zellige", "écharpe", "Étagère", "bol"].sort(new Intl.Collator("fr").compare).join(", "));
""", "formats.js", size="xs") + co("tip", "Stocker neutre, afficher local", "En base : date en UTC, montant en centimes avec sa devise. Le format se choisit au dernier moment."))
S.section("Avec une bibliothèque", fichier("""
// messages/fr.json   { "Panier": { "titre": "Votre panier", "articles": "{n, plural, =0 {Aucun article} one {# article} other {# articles}}" } }
import { getTranslations } from "next-intl/server";

export default async function Panier() {
  const t = await getTranslations("Panier");
  return <><h1>{t("titre")}</h1><p>{t("articles", { n: 3 })}</p></>;
}
""", "app/[locale]/panier/page.tsx", size="xs") + tbl(["Outil", "Pour"], [["next-intl", "Next.js, composants serveur"], ["i18next, react-i18next", "tout cadre, grand écosystème"], ["Crowdin, Tolgee, Weblate", "travailler avec des traducteurs"]]) + caption("Le format des messages s’appelle ICU. Exemple non exécuté."))

S.chapter("De droite à gauche", "Un CSS sans gauche ni droite")
CSS = """
.carte { display: flex; align-items: center; gap: 12px; padding: 12px; border-inline-start: 4px solid #1a4f8b; }
.carte button { margin-inline-start: auto; }                 /* pas margin-left */
.carte p { margin-block: 2px 0; }
[dir="rtl"] .fleche { display: inline-block; scale: -1 1; }        /* la flèche se retourne */
"""
PLUS = ".carte{background:#f2f6fb;border-radius:6px;margin:10px}.photo{width:52px;height:52px;background:#cfdff0;border-radius:6px}button{border:1px solid #8a99ad;border-radius:6px;background:#fff;padding:6px 12px}p{font-size:14px;color:#51617a}"
S.section("Propriétés logiques", rendu(CSS, "carte.css", FR, [(350, 100, 'dir="ltr"'), (350, 100, 'dir="rtl"', {"dir": "rtl", "lang": "ar", "corps": AR})], css=PLUS, alt="La même carte en français et en arabe, disposée en miroir")
    + tbl(["Physique", "Logique", "Tailwind"], [["<code>margin-left</code>", "<code>margin-inline-start</code>", "<code>ms-4</code>"], ["<code>padding-right</code>", "<code>padding-inline-end</code>", "<code>pe-4</code>"], ["<code>left: 0</code>", "<code>inset-inline-start: 0</code>", "<code>start-0</code>"], ["<code>text-align: left</code>", "<code>text-align: start</code>", "<code>text-start</code>"]]) + co("key", "Une seule feuille", "Flexbox et Grid suivent déjà le sens d’écriture. Avec les propriétés logiques, il ne reste presque rien à écrire pour l’arabe."))
S.section("Ce qui se retourne, ou pas", tbl(["Se retourne", "Ne se retourne pas"], [["flèches Suivant et Retour", "lecture, pause : ▶"], ["barre de progression, fil d’Ariane", "logos, photos"], ["panneau latéral, défilement", "numéros de téléphone, code"], ["ordre des étapes", "horloge"]]) + rendu("""
<p>الهاتف: 0612-345-678 (المتجر)</p>
<p>الهاتف: <bdi dir="ltr">0612-345-678</bdi> (المتجر)</p>
<p>البائع: <bdi>Atelier Amina!</bdi></p>
""", "melange.html", cadres=[(420, 116, "", {"dir": "rtl", "lang": "ar"})], css="p{margin:6px 14px}", alt="Un numéro de téléphone lu correctement dans un texte arabe grâce à bdi") + co("def", "bdi", "Isole un texte dont on ignore le sens : nom d’un client, d’un atelier. Sans lui, chiffres et ponctuation peuvent changer de place."))

S.chapter("En ligne", "Adresses et moteurs")
S.section("Une adresse par langue", corr(["<code>/fr/produits</code>, <code>/ar/produits</code> : chaque langue se partage et se référence.", "<code>&lt;html lang=\"ar\" dir=\"rtl\"&gt;</code> : lecteurs d’écran, polices et césure en dépendent.", "Balises <code>hreflang</code> entre versions, et une par défaut.", "Première visite : proposer selon <code>Accept-Language</code>, puis respecter le choix.", "Dans le menu, chaque langue écrite dans sa langue : « العربية », pas « Arabe », et pas de drapeau."]) + js("""
function choisir(entete, disponibles, defaut = "fr") {
  const voulues = entete.split(",").map((x) => { const [l, q] = x.trim().split(";q="); return [l.split("-")[0], q ? Number(q) : 1]; }).sort((a, b) => b[1] - a[1]);
  return voulues.find(([l]) => disponibles.includes(l))?.[0] ?? defaut;
}
console.log(choisir("ar-MA,ar;q=0.9,fr;q=0.8", ["fr", "ar", "en"]), choisir("de,en;q=0.5", ["fr", "ar", "en"]), choisir("ja", ["fr", "ar", "en"]));
""", "langue.js"))
S.section("Laisser de la place", tbl(["Texte", "Attention"], [["allemand, français", "souvent un tiers plus long que l’anglais"], ["arabe", "plus haut : augmenter l’interligne, éviter l’italique et l’espacement des lettres"], ["tamazight (ⵜⴰⵎⴰⵣⵉⵖⵜ)", "prévoir une police, comme Noto Sans Tifinagh"], ["images avec texte", "à traduire aussi : préférer du vrai texte"]]))

S.vote("Quel code ?", "Afficher « 3 commandes » en français et en arabe.", ["n + \" commande\" + (n > 1 ? \"s\" : \"\")", "Un message avec toutes les formes de pluriel", "Une image par nombre", "Toujours « commande(s) »"], "B", "Le message complet laisse chaque langue choisir forme et ordre des mots.")
S.exercise(1, "Corriger la feuille", "<p>Rendez ces règles valables dans les deux sens.</p>" + fichier(".prix { float: right; margin-left: 8px; border-top-left-radius: 6px; text-align: right; }", "prix.css", size="sm"), fichier(".prix { float: inline-end; margin-inline-start: 8px; border-start-start-radius: 6px; text-align: end; }", "prix.css", size="sm"), 5)
S.exercise(2, "Le tri du catalogue", "<p>« Écharpe » arrive après « Zellige ». Pourquoi ? Où corriger si la base fait le tri ?</p>", corr(["Le tri par défaut compare des codes : É vient après Z.", "En JavaScript : <code>Intl.Collator(\"fr\")</code>.", "En PostgreSQL : <code>ORDER BY nom COLLATE \"fr-x-icu\"</code>.", "Trier dans la base si la liste a des pages : sinon, chaque page est triée à part."]), 6)
S.exercise(3, "Une clé manquante", "<p>Une traduction arabe manque. Que montrer au client, et comment l’apprendre avant lui ?</p>", corr(["Montrer le français, jamais <code>panier.titre</code>.", "Comparer les clés de tous les fichiers dans la CI.", "Taper les messages : une clé inconnue devient une erreur TypeScript.", "Essayer une fausse langue, « [Ṽøţřé þåñîéř~~~] » : les textes oubliés et les débordements sautent aux yeux."]), 6)
S.section("Projet Souqly · étape 6", project("Ouvrez Souqly en arabe.", ["Sortez tous les textes et écrivez les pluriels.", "Passez le CSS aux propriétés logiques.", "Ajoutez <code>/fr</code> et <code>/ar</code>, avec <code>lang</code> et <code>dir</code>.", "Faites relire l’arabe par une personne qui le parle."],
    "un client arabophone achète sans rencontrer un mot de français ni un bouton du mauvais côté."), tag="Projet")
S.section("L’essentiel", ul(["Des phrases entières, jamais des morceaux collés.", "<code>Intl</code> connaît pluriels, dates, monnaies et tri.", "Début et fin, pas gauche et droite.", "Une langue, une adresse."]), tag="Résumé")

QUIZ = [
    ("Pourquoi ne pas écrire n > 1 pour le pluriel ?", ["Les nombres décimaux ne se comparent pas ainsi", "Les règles changent d’une langue à l’autre", "TypeScript le refuse", "0 n’existe pas"], 1, "L’arabe a six formes, l’anglais met zéro au pluriel."),
    ("Par quoi remplacer margin-left ?", ["margin-right", "margin-inline-start", "margin-top", "padding-left"], 1, "Elle suit le sens d’écriture."),
    ("À quoi sert <bdi> ?", ["À mettre en gras", "À isoler un texte dont on ignore le sens d’écriture", "À indiquer aux moteurs dans quelle langue est la page", "À cacher un nom"], 1, "Un nom latin dans une phrase arabe reste lisible."),
    ("Quelle icône ne se retourne pas en arabe ?", ["Flèche Suivant", "Lecture ▶", "Flèche Retour", "Fil d’Ariane"], 1, "Elle évoque un appareil, pas un sens de lecture."),
    ("Comment garder un montant en base ?", ["« 1 234,50 DH »", "En centimes, avec la devise", "En texte arabe", "En euros, toujours"], 1, "Le format dépend du lecteur, pas de la donnée."),
    ("Pourquoi une adresse par langue ?", ["Pour ralentir les robots", "Pour partager et référencer chaque version", "Pour éviter les traductions", "Pour que chaque langue ait sa propre base"], 1, "Un cookie seul cacherait les autres langues aux moteurs."),
]
