# Ihababdelbasset Annaki — site personnel

Site statique Next.js (export), prêt pour Netlify.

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

## Netlify

`netlify.toml` fixe la commande (`npm run build`) et le dossier publié (`out`).

Le déploiement passe par GitHub Actions (`.github/workflows/deploy.yml`) : à chaque push sur `main`,
le site est construit (vérification des types, `next build`) puis publié sur GitHub Pages (branche
`gh-pages`). Netlify (https://iannaki.netlify.app) construit le même commit par son intégration Git.
Pour que ce soit plutôt GitHub Actions qui publie sur Netlify, ajouter les secrets du dépôt
`NETLIFY_AUTH_TOKEN` et `NETLIFY_SITE_ID`, puis désactiver les builds automatiques côté Netlify.
Les pull requests sont seulement construites.
Le formulaire de contact passe par Netlify Forms (`public/__forms.html`) ; les messages arrivent dans
l'onglet Forms du site Netlify, où l'on peut activer une notification par e-mail.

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
