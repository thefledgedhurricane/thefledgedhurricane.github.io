# Ihababdelbasset Annaki — site personnel

Site statique Next.js (export), prêt pour Netlify.

- `npm install` puis `npm run dev` : développement sur http://localhost:3000
- `npm run build` : génère le site dans `out/`

## Où modifier le contenu

- `src/lib/profile.ts` : présentation, expérience, formation, publications, interventions
- `content/courses/*.json` : les cours, leçons, quiz et exercices
- `public/notebooks/` : notebooks ouverts dans Colab (le chemin Colab est défini dans `src/lib/courses.ts`)

## Netlify

`netlify.toml` fixe la commande (`npm run build`) et le dossier publié (`out`).
Le formulaire de contact passe par Netlify Forms (`public/__forms.html`) ; les messages arrivent dans
l'onglet Forms du site Netlify, où l'on peut activer une notification par e-mail.
