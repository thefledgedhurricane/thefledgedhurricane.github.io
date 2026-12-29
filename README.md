# Ihababdelbasset Annaki — site personnel

Site statique Next.js (export), publié sur GitHub Pages.

- `npm install` puis `npm run dev` : développement sur http://localhost:3000
- `npm run build` : génère le site dans `out/`

## Où modifier le contenu

- `src/lib/profile.ts` : présentation, expérience, formation, publications, interventions
- `content/courses/*.json` : les cours, leçons, quiz et exercices
- `public/notebooks/` : notebooks ouverts dans Colab (le chemin Colab est défini dans `src/lib/courses.ts`)

## Icône du site

Le monogramme « IA. » (tuile bleu nuit du site) est dessiné en formes vectorielles par
`scripts/make_favicon.mjs`, qui écrit `favicon.svg`, `favicon.ico`, les PNG et `site.webmanifest`
dans `public/` : `node scripts/make_favicon.mjs`.

## Déploiement

Le site est publié sur GitHub Pages seulement (https://thefledgedhurricane.github.io). À chaque push
sur `main`, GitHub Actions (`.github/workflows/deploy.yml`) vérifie les types, lance `next build`
et publie `out/` sur la branche `gh-pages`. Les pull requests sont seulement construites.

Netlify ne déploie plus : `netlify.toml` contient `ignore = "exit 0"`, qui annule chaque build lancé
par l'intégration Git de Netlify.

Le formulaire de contact n'envoie rien lui-même : il ouvre la messagerie du visiteur avec l'objet et
le message remplis (lien `mailto:`). L'adresse et les liens LinkedIn et GitHub sont dans
`src/components/ContactForm.tsx` et `src/lib/contact.ts`. La page `/confidentialite/` (loi 09-08) affiche le
récépissé CNDP dès que `CNDP_RECEIPT` est renseigné. L'export et l'import de progression sont dans`src/lib/progress-file.ts`.

## Cours complets

Les cours complets (algorithmique et programmation, intelligence artificielle, programmation
orientée objet, développement logiciel professionnel, développement web : les bases) sont importés
depuis les dossiers d’enseignement, sans la marque de l’établissement :

```
python scripts/import_decks.py "E:/Projects/Teaching/Courses 2026-2027"
```

« Développement logiciel professionnel » reprend les séances de son dossier source, sans la séance PFE
ni la journée de démonstration : les numéros de séance et les barres de progression comptent les
séances en ligne. « Développement web : les bases » écrit ses séances 1 à 6 à partir des chapitres 1 à 5
du livre du cours (le chapitre CSS est partagé en deux séances), puis reprend les deux diaporamas du
dossier (révision, React). Lancer d’abord le convertisseur du livre, puis l’import :

```
cd scripts/authored
python web_book.py "E:/Projects/Teaching/Courses 2026-2027"
```

Le script lit `1_Cours/index.html` et les diapositives `Sxx_*.html` de chaque dossier, écrit des copies
rebaptisées dans `public/cours/<cours>/` et la description du cours dans `content/decks/<cours>.json`.
Il s’arrête si une mention de l’établissement subsiste. Les dossiers source ne sont jamais modifiés.

En ligne, les séances du dossier source deviennent des chapitres. `scripts/online_terms.py`, appelé
par l’import et par `build_xr.py`, retire des diapositives et des pages de lecture les horaires, les
dates, le logo et le badge du cours, et remplace « séance » par « chapitre ». Les prérequis affichés
sur la page du cours sont dans la configuration de chaque cours (`prerequisites`).

Chaque séance devient aussi une page de lecture : `scripts/deck_lessons.py` découpe les diapositives en
parties, sections, questions interactives (votes) et corrigés repliés, avec les notes de l’enseignant, et
écrit `content/decks/<cours>/<séance>.json`. Les styles des composants sont extraits des diapositives dans
`src/styles/deck-base.css` (généré) et ajustés au site dans `src/styles/deck-house.css`. Les diapositives
d’origine restent accessibles par le bouton « Mode présentation ». Les animations des diapositives sont
conservées : chaque section animée se rejoue sur la page (lecture automatique, pas à pas, « Tout afficher »).

Les devoirs surveillés, contrôles continus et examens restent en classe : l’import retire les diapositives
et les phrases qui les annoncent ou les préparent.

Certaines séances sont écrites pour le site, sans diapositives : les scripts de `scripts/authored/`
(boîte à outils commune dans `kit.py`, figures et calculs faits par le script) écrivent
`content/authored/<cours>/<séance>.json`, que l’import insère à sa place dans le cours :

```
cd scripts/authored
python ia_regression_approfondie.py
python ia_classification_logistique.py
python ia_bayes_ensembles.py
python ia_non_supervise_representations.py
```

Les chapitres d’apprentissage automatique du cours d’IA (de la régression linéaire à la fin) reçoivent en plus une
section « L’essentiel en mots simples » et des calculs à la main avant les exercices. Tout est dans
`scripts/ia_essentiel.py`, appelé par l’import ; les formules s’écrivent en LaTeX simplifié
(`scripts/authored/mathml.py`). Après une modification :

```
python scripts/ia_essentiel.py
python scripts/make_pdfs.py 4 pdf/intelligence-artificielle
```

La première commande met aussi à jour les diapositives (`scripts/ia_slides.py`) : présentation complète pour les chapitres
écrits pour le site, diapositives insérées dans la présentation d’origine pour les autres. La seconde imprime les PDF.

Le cours complet de réalité étendue (`realite-etendue`, 12 séances réparties en 4 parties) est
écrit avec cette boîte à outils (`scripts/authored/xr_s*.py`) et compilé à la fois en pages de
lecture (`content/decks/realite-etendue/`) et en diapositives interactives
(`public/cours/realite-etendue/*.html`, générées par `scripts/xr_slides.py`) par :

```
python scripts/build_xr.py
```

Chaque séance se termine par un quiz de cinq questions (70 % pour la valider), écrit dans
`scripts/quizzes/<cours>.py` et compilé dans `content/quizzes/<cours>.json` :

```
python scripts/quizzes/build.py
```

## Grands parcours

Un parcours réunit plusieurs cours dans l’ordre, sans les copier : chaque cours garde sa page et sa progression.
La liste des étapes est dans `content/parcours/<parcours>.json` (`from` et `to` limitent une étape à certains
chapitres d’un cours) ; la page est `/enseignement/parcours/<parcours>/`. Pour ajouter un parcours, créer son
fichier et l’importer dans `src/lib/parcours.ts`.

Les cours écrits pour les parcours sont dans `scripts/authored/parcours/<clé>/`, un fichier par chapitre avec son quiz.
Clés : `maths`, `ml`, `dl` (IA) ; `css`, `react`, `next`, `front` (front-end) ; `bdd`, `back`, `spring`, `supa`, `api`,
`scale`, `ops` (back-end) ; `projet` (projet full-stack).

```
python scripts/build_parcours.py            # pages, diapositives et quiz (ou une ou plusieurs clés)
python scripts/make_pdfs_chrome.py deep-learning/c05     # PDF d’un cours ou d’un chapitre
node scripts/make_og.mjs                    # images de partage
```

Les sorties affichées sous les programmes sont celles d’une vraie exécution, gardées dans `outputs/`. Après la
modification d’un exemple, définir `PARCOURS_PY` (un Python avec numpy, pandas, scipy, scikit-learn et torch) avant
la construction. Pour les cours web, définir `PARCOURS_WEB`, un dossier où sont installés les paquets npm cités en tête
de `wk.py` ; `PARCOURS_JAVA` et `PARCOURS_NEXT` servent aux cours Spring Boot et Next.js (voir `sk.py`), et les
exemples Supabase demandent Docker et `PARCOURS_SUPA_CLE`, la clé de signature des conteneurs. Les longues sections sont réparties sur plusieurs diapositives d’après la hauteur réelle des blocs,
mesurée par Chrome et gardée dans `heights.json`.

## TP corrigés et certificats

Les TP de Python et de C du cours d’algorithmique sont sur `/enseignement/algorithmique-programmation/tp/`.
Énoncés et tests : `src/lib/tp.ts`. Le code de l’étudiant s’exécute dans son navigateur : Python avec
Pyodide, C avec clang en WebAssembly (`public/tp/`, chargés depuis jsDelivr). Le certificat d’un langage
s’ouvre quand tous ses TP passent ; la page les réexécute avant de l’afficher. Sans serveur, ce certificat
est une attestation d’auto-formation : il n’est pas vérifiable par un tiers.
