"""Supabase · 1 : projet, CLI, migrations."""
from sk import *
from supa_base import *

S = Session("supabase", "c01-un-projet-supabase", "Un projet Supabase",
            "Ce que contient la plateforme, travailler en local et versionner le schéma", part="Les bases")

S.section("Un back-end complet autour de PostgreSQL",
    lead("Vous avez une idée et un week-end. Il faut une base, des comptes, des images et une API. Supabase fournit ces pièces, déjà reliées. Au centre, une vraie base PostgreSQL, qui vous appartient.")
    + tbl(["Pièce", "Rôle", "Chapitre"], [["Base de données", "PostgreSQL, avec ses extensions", "1"], ["Data API", "vos tables accessibles en HTTP", "2"], ["Auth", "comptes, connexion, jetons", "3"], ["Row Level Security", "qui voit quelle ligne", "4"], ["Storage", "fichiers et images", "5"], ["Realtime, Edge Functions", "direct, et code côté serveur", "6"]])
    + goals(["situer chaque pièce ;", "travailler sur votre ordinateur ;", "écrire une migration ;", "choisir la bonne clé."])
    + caption("Les exemples de ce cours ont été lancés sur PostgreSQL, l’API et le service Auth de Supabase, installés en local."))
S.section("Supabase, ou votre propre serveur ?", tbl(["Supabase convient", "Un serveur à vous convient"], [["création, lecture et modification de données", "beaucoup de règles entre plusieurs systèmes"], ["petite équipe, besoin d’aller vite", "équipe back-end en place"], ["comptes, fichiers et direct déjà prêts", "contraintes d’hébergement particulières"]]) + co("key", "Ce n’est pas un choix définitif", "C’est du PostgreSQL : <code>pg_dump</code> emporte tout. Spring Boot ou Node.js peuvent se connecter à la même base et prendre en charge les parties complexes.")
    + tbl(["Voisins", "Différence principale"], [["Firebase", "base de documents, propriétaire de Google"], ["Neon", "PostgreSQL géré et ses branches, centré sur la base"], ["Appwrite, PocketBase", "plus simples à héberger soi-même"]]))

S.chapter("Travailler en local", "Rien de cliqué, tout de versionné")
S.section("La ligne de commande", fichier("""
npm install supabase --save-dev
npx supabase init                       # crée le dossier supabase/
npx supabase start                      # lance toute la plateforme dans Docker
npx supabase migration new produits     # crée un fichier de migration vide
npx supabase db reset                   # efface la base LOCALE, rejoue migrations et données d'essai
npx supabase link --project-ref abcd    # relie au projet en ligne
npx supabase db push                    # applique les migrations nouvelles en ligne
npx supabase gen types typescript --local > src/base.types.ts
""", "terminal.sh", size="sm") + tbl(["Dossier", "Contenu"], [["<code>supabase/migrations</code>", "le schéma, fichier par fichier, dans Git"], ["<code>supabase/seed.sql</code>", "des données d’essai"], ["<code>supabase/functions</code>", "les Edge Functions"], ["<code>supabase/config.toml</code>", "les réglages locaux"]]) + co("warn", "Le tableau de bord est tentant", "Une table créée à la souris en production n’existe dans aucun fichier. Un collègue ne pourra pas la recréer. On clique en local, puis <code>supabase db diff -f nom</code> écrit la migration."))
S.section("Une première migration", supasql("""
create table public.artisans (
  id    bigint generated always as identity primary key,
  nom   text not null,
  ville text not null
);

create table public.produits (
  id         bigint generated always as identity primary key,
  nom        text not null check (char_length(nom) between 2 and 80),
  prix       numeric(10,2) not null check (prix > 0),
  stock      int not null default 0 check (stock >= 0),
  artisan_id bigint not null references public.artisans on delete restrict,
  cree_le    timestamptz not null default now()
);

create index on public.produits (artisan_id);              -- une clé étrangère n'est pas indexée d'office

alter table public.artisans enable row level security;     -- fermé par défaut
alter table public.produits enable row level security;

select tablename, rowsecurity from pg_tables where schemaname = 'public';
""", "20260110090000_produits.sql", size="sm") + co("key", "Activez RLS dès la création", "Une table du schéma <code>public</code> est accessible par l’API. Sans RLS, toute personne qui a l’adresse du site peut la lire, et souvent la modifier."))

S.chapter("Les clés", "Publique ou secrète")
S.section("Deux clés, deux mondes", tbl(["Clé", "Rôle dans la base", "Où"], [["publique (<code>publishable</code>, autrefois <code>anon</code>)", "<code>anon</code>, puis <code>authenticated</code> après connexion", "le navigateur, le téléphone"], ["secrète (<code>secret</code>, autrefois <code>service_role</code>)", "<code>service_role</code>, qui <b>ignore RLS</b>", "le serveur seulement"], ["mot de passe de la base", "<code>postgres</code>", "les migrations, jamais l’application web"]]) + co("warn", "La clé secrète dans le navigateur", "C’est l’erreur la plus grave : tout visiteur peut lire et effacer toute la base. Dans Next.js, une variable <code>NEXT_PUBLIC_…</code> part dans le navigateur.")
    + co("info", "La clé publique est vraiment publique", "On la voit dans l’onglet Réseau, et c’est normal. Ce n’est pas elle qui protège vos données : ce sont vos politiques RLS."))
S.section("Trois environnements", boxes([("Local", "Docker, données fausses"), ("Aperçu", "un projet ou une branche"), ("Production", "vraies données", GREEN)], label="De l’ordinateur à la production") + corr(["Écrire la migration en local et lancer <code>db reset</code>.", "Ouvrir une pull request : la CI rejoue toutes les migrations.", "Vérifier sur l’environnement d’aperçu.", "Après fusion, la CI lance <code>db push</code> sur la production."]) + co("info", "Un projet gratuit s’endort", "Un projet inactif est mis en pause : vérifiez avant une démonstration."))

S.vote("Que faire ?", "Il manque une colonne <code>description</code> en production. Quelle est la bonne méthode ?", ["L’ajouter dans le tableau de bord", "Modifier la première migration", "Écrire une nouvelle migration et la pousser", "Recréer la table"], "C", "La même modification passe en local, en aperçu et en production, et reste dans Git.")
S.exercise(1, "Une table commandes", "<p>Écrivez la migration : une commande appartient à un compte, a un statut parmi quatre et une date. Elle disparaît avec le compte.</p>", supasql("""
create table public.commandes (
  id        bigint generated always as identity primary key,
  client_id uuid not null default auth.uid() references auth.users on delete cascade,
  statut    text not null default 'en attente'
            check (statut in ('en attente', 'payée', 'livrée', 'annulée')),
  cree_le   timestamptz not null default now()
);
create index on public.commandes (client_id);
alter table public.commandes enable row level security;

select column_name, data_type, column_default from information_schema.columns where table_name = 'commandes' and table_schema = 'public';
""", "20260112100000_commandes.sql", size="sm") + "<p>Attention : effacer un compte efface ici ses commandes. Si la comptabilité doit les garder, on choisit <code>on delete set null</code> et on accepte une colonne vide.</p>", 10)
S.exercise(2, "Quelle clé ?", "<p>(a) page catalogue dans le navigateur, (b) tâche de nuit qui supprime les paniers abandonnés, (c) application mobile, (d) webhook de paiement reçu par le serveur.</p>", corr(["(a) clé publique", "(b) clé secrète, côté serveur", "(c) clé publique : une application se démonte, tout secret y serait lisible", "(d) clé secrète, après avoir vérifié la signature du webhook"]), 5)
S.exercise(3, "La fuite", "<p>La clé secrète a été publiée sur GitHub il y a une heure. Donnez l’ordre des actions.</p>", corr(["Créer une nouvelle clé secrète et la placer sur le serveur.", "Désactiver l’ancienne, tout de suite.", "Lire les journaux : lectures massives, suppressions, comptes créés.", "Prévenir les responsables ; si des données personnelles ont fui, la loi impose des démarches.", "Ajouter un contrôle automatique des secrets avant chaque envoi."]), 8)
S.section("Projet Souqly · étape 1", project("Créez le projet Supabase de Souqly.", ["Installez la ligne de commande et lancez la plateforme en local.", "Écrivez les migrations des artisans, produits et commandes.", "Écrivez un fichier de données d’essai.", "Lancez <code>supabase db reset</code> deux fois."],
    "la base renaît identique à chaque fois, et chaque table a RLS activé."), tag="Projet")
S.section("L’essentiel", ul(["Supabase, c’est PostgreSQL et des services autour.", "Le schéma vit dans des migrations, pas dans des clics.", "La clé publique est visible ; la clé secrète reste sur le serveur.", "RLS s’active à la création de la table."]), tag="Résumé")

QUIZ = [
    ("Qu’est-ce qui protège les données avec la clé publique ?", ["Le secret de cette clé", "Les politiques RLS", "Le nom de domaine du site", "Le format JSON"], 1, "La clé est visible de tous ; les règles sont dans la base."),
    ("Que fait la clé secrète ?", ["Elle chiffre les lignes de la base", "Elle ignore les politiques RLS", "Elle limite l’accès en lecture", "Elle expire après une heure"], 1, "Elle est réservée à un serveur de confiance."),
    ("Que fait supabase db reset ?", ["Il efface la base de production", "Il recrée la base locale depuis les migrations", "Il recrée les migrations depuis la base locale", "Il réinitialise les mots de passe"], 1, "C’est la preuve que vos migrations suffisent."),
    ("Pourquoi éviter de créer une table à la souris en production ?", ["Le tableau de bord est plus lent", "Le changement n’est écrit dans aucun fichier", "Les tables créées ainsi sont vides", "La souris n’accepte pas les accents"], 1, "Personne ne peut le relire ni le rejouer."),
    ("Que peut lire tout le monde sur une table publique sans RLS ?", ["Seulement les noms des colonnes", "Toutes les lignes", "Seulement ses propres lignes", "Rien"], 1, "L’API donne alors accès à la table entière."),
    ("Comment quitter Supabase en gardant ses données ?", ["C’est impossible", "Avec pg_dump, car c’est du PostgreSQL", "En copiant les pages du tableau de bord", "En changeant de clé publique"], 1, "La base est standard."),
]
