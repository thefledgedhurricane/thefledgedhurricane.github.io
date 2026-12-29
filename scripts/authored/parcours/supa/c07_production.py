"""Supabase · 7 : Next.js, recherche, production."""
from sk import *
from supa_base import *

S = Session("supabase", "c07-nextjs-et-production", "Avec Next.js, puis en production",
            "Sessions côté serveur, recherche, sauvegardes, vitesse et coût", part="Mettre en service")

S.section("Du prototype au service",
    lead("Le prototype marche. Avant d’ouvrir à de vrais clients, il reste à rendre les pages côté serveur, à trouver les produits par le sens, et à répondre à une question : que se passe-t-il si la base disparaît demain ?")
    + goals(["relier Supabase à Next.js ;", "ajouter une recherche en français ;", "préparer la mise en production ;", "surveiller la vitesse et le coût."]))

S.chapter("Avec Next.js", "La session dans un cookie")
S.section("Deux clients", fichier("""
// lib/supabase/client.ts : composants du navigateur
import { createBrowserClient } from "@supabase/ssr";
export const creerClient = () =>
  createBrowserClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!);

// lib/supabase/serveur.ts : composants serveur, actions, routes
import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";
export async function creerClientServeur() {
  const boite = await cookies();
  return createServerClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!, {
    cookies: {
      getAll: () => boite.getAll(),
      setAll: (liste) => {
        try { liste.forEach(({ name, value, options }) => boite.set(name, value, options)); }
        catch { /* un composant serveur ne peut pas écrire de cookie : proxy.ts s'en charge */ }
      },
    },
  });
}
""", "lib/supabase", size="xs", lang="tsx") + co("key", "Un client par requête", "Côté serveur, ne gardez jamais ce client dans une variable globale : deux visiteurs partageraient la même session."))
S.section("Une page protégée", fichier("""
export default async function MesCommandes() {
  const supabase = await creerClientServeur();
  const { data } = await supabase.auth.getClaims();             // vérifie la signature du jeton
  if (!data?.claims) redirect("/connexion");

  const { data: commandes, error } = await supabase
    .from("commandes").select("id, total, statut").order("id", { ascending: false });
  if (error) throw error;                                       // affiché par error.tsx
  return <ListeCommandes commandes={commandes} />;              // RLS a déjà filtré
}
""", "app/commandes/page.tsx", size="sm") + co("info", "proxy.ts", "Ce fichier de Next.js, autrefois <code>middleware.ts</code>, renouvelle le jeton à chaque visite. Copiez l’exemple officiel : quelques lignes, mais leur ordre compte.") + caption("Ces deux fichiers sont des modèles. Le cours « Next.js et Vercel » exécute une application complète."))

S.chapter("Chercher", "Par les mots, puis par le sens")
S.section("Recherche en français", supasql("""
create extension if not exists unaccent;
create text search configuration fr (copy = french);
alter text search configuration fr alter mapping for hword, hword_part, word with unaccent, french_stem;

select nom from produits
where to_tsvector('fr', nom) @@ websearch_to_tsquery('fr', 'tapis berberes');

select nom from produits
where to_tsvector('fr', nom) @@ websearch_to_tsquery('fr', 'lampes -tapis');
""", "recherche.sql", prep=SCHEMA, size="sm") + co("key", "Accents, pluriels et exclusions", "« berberes » trouve « berbère ». Le signe moins exclut un mot. En production, on garde ce <code>tsvector</code> dans une colonne calculée, avec un index GIN."))
S.section("Recherche par le sens : pgvector", fichier("""
create extension vector;
alter table produits add column sens vector(1536);
create index on produits using hnsw (sens vector_cosine_ops);

create function proches(demande vector(1536), n int) returns table (id bigint, nom text, distance float)
language sql stable as $$
  select id, nom, sens <=> demande from produits order by sens <=> demande limit n
$$;
""", "20260125_sens.sql", size="sm", lang="sql") + demo("""
import numpy as np
# des vecteurs inventés à trois dimensions, pour comprendre le calcul
v = {"Vase bleu": [.9, .1, .2], "Pichet en terre": [.8, .2, .3], "Tapis berbère": [.1, .9, .4]}
demande = np.array([.85, .15, .2])          # « quelque chose pour mettre des fleurs »
cos = lambda a, b: 1 - a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
for nom, x in sorted(v.items(), key=lambda t: cos(np.array(t[1]), demande)):
    print(f"{nom:16} {cos(np.array(x), demande):.3f}")
""", "distance.py") + co("info", "Le vecteur vient d’un modèle", "Une fonction envoie le texte du produit à un modèle d’« embedding » et range le résultat. La recherche fait de même avec la demande. Le parcours IA explique ces vecteurs."))

S.chapter("Mettre en service", "Sauvegardes, vitesse, coût")
S.section("La liste avant l’ouverture", tbl(["Point", "Vérifier"], [["Sécurité", "RLS partout ; conseiller de sécurité sans alerte ; second facteur pour l’équipe"], ["Emails", "votre fournisseur, votre domaine, confirmation activée"], ["Sauvegardes", "une restauration réellement essayée"], ["Adresses de retour", "la liste ne contient que vos domaines"], ["Région", "proche de vos clients et du serveur Next.js"], ["Offre", "le projet ne sera pas mis en pause"]]) + co("warn", "Une sauvegarde jamais restaurée est un espoir", "Restaurez-la dans un autre projet, une fois par trimestre, et notez la durée. Les fichiers de Storage ne sont pas dans la sauvegarde de la base."))
S.section("Trouver ce qui est lent", supasql("""
explain (costs off) select * from produits where artisan_id = 2;
create index on produits (artisan_id);
set enable_seqscan = off;                      -- la table est minuscule : on force pour la démonstration
explain (costs off) select * from produits where artisan_id = 2;
""", "plan.sql", prep=SCHEMA, size="sm") + tbl(["Signe", "Piste"], [["une requête en tête du rapport de performance", "index, ou projection plus petite"], ["trop de connexions depuis des fonctions", "passer par le pool, en mode transaction"], ["politique RLS lente", "<code>(select auth.uid())</code> et index sur la colonne"], ["trafic sortant élevé", "images trop lourdes, listes sans limite"]]))
S.section("Se connecter depuis un autre serveur", tbl(["Connexion", "Pour"], [["directe, port 5432", "migrations, serveur qui reste allumé"], ["pool de session", "le même serveur, sur un réseau IPv4"], ["pool de transaction, port 6543", "fonctions courtes : Vercel, Lambda"]]) + co("tip", "Spring Boot et Supabase", "Votre API Java peut utiliser cette base et vérifier les jetons de Supabase Auth, grâce aux clés publiques du projet. Elle se connecte avec un rôle PostgreSQL à elle, aux droits limités."))
S.section("Ce que cela coûte", corr(["Lister les compteurs : base, trafic sortant, fichiers, comptes actifs, fonctions.", "Estimer un mois : visiteurs × pages × poids.", "Fixer un plafond de dépense et une alerte.", "Comparer à un serveur loué, <b>avec</b> le temps d’administration."]) + co("info", "Les prix changent", "Lisez la page officielle le jour du choix ; ce cours ne donne volontairement aucun montant."))

S.vote("Quelle priorité ?", "Le site ouvre demain. Une seule chose peut encore être faite. Laquelle ?", ["Ajouter la recherche par le sens", "Vérifier RLS avec deux comptes", "Changer la couleur du bouton", "Réduire le nombre de tables"], "B", "Une fuite de données le premier jour ne se rattrape pas. Le reste peut attendre.")
S.exercise(1, "Le trafic", "<p>3 000 visiteurs par mois, 8 pages chacun, 0,9 Mo par page. Quel trafic sortant ? Et si les images passent de 700 à 200 ko par page ?</p>", js("""
const go = (moParPage) => (3000 * 8 * moParPage / 1000).toFixed(1) + " Go";
console.log(go(0.9), "puis", go(0.4));
""", "trafic.js"), 5)
S.exercise(2, "Mots ou sens ?", "<p>Quelle recherche pour : (a) « lampe cuivre », (b) « cadeau pour une amie qui aime le thé », (c) une référence « SQ-0042 » ?</p>", corr(["(a) par les mots : précise et peu coûteuse", "(b) par le sens : aucun mot commun avec « théière »", "(c) égalité simple, sur une colonne indexée", "En pratique, on combine les deux premières et on mesure sur de vraies demandes."]), 5)
S.exercise(3, "Partir", "<p>Écrivez un plan pour quitter Supabase pour un PostgreSQL à vous et une API Spring Boot, sans arrêter le site plus de dix minutes.</p>", corr(["Faire passer peu à peu les écritures par l’API Java, sur la même base.", "Installer la réplication logique vers la nouvelle base.", "Migrer les comptes : exporter <code>auth.users</code>, avec les mots de passe hachés en bcrypt.", "Copier les fichiers vers un stockage compatible S3.", "Couper les écritures, attendre la fin de la réplication, changer l’adresse, vérifier.", "Garder l’ancien projet en lecture pendant un mois."]), 10)
S.section("Projet Souqly · étape 7", project("Ouvrez Souqly au public.", ["Reliez Next.js et Supabase avec des sessions côté serveur.", "Ajoutez la recherche en français.", "Suivez la liste avant l’ouverture.", "Restaurez une sauvegarde dans un autre projet et chronométrez."],
    "vous savez dire en combien de minutes Souqly revient après une perte de la base."), tag="Projet")
S.section("L’essentiel", ul(["Un client Supabase par requête côté serveur.", "La recherche par mots suffit souvent ; le sens la complète.", "Une sauvegarde se prouve en la restaurant.", "On connaît ses compteurs avant de recevoir la facture."]), tag="Résumé")

QUIZ = [
    ("Pourquoi ne pas garder le client serveur dans une variable globale ?", ["Il occupe trop de mémoire", "Deux visiteurs partageraient une session", "Next.js interdit les variables", "Il expire après une minute"], 1, "Chaque requête a ses propres cookies."),
    ("Que permet pgvector ?", ["De chercher un mot exact plus vite qu’un index", "De chercher des textes proches par le sens", "De chiffrer les colonnes", "De compter les connexions"], 1, "On compare des vecteurs produits par un modèle."),
    ("Quelle connexion pour une fonction courte sur Vercel ?", ["Directe, port 5432", "Le pool en mode transaction", "Une connexion par visiteur, gardée une heure", "Aucune, c’est impossible"], 1, "Beaucoup de fonctions ouvriraient sinon trop de connexions."),
    ("Comment savoir si une sauvegarde est bonne ?", ["Elle existe dans la liste", "On l’a restaurée ailleurs", "Son fichier est gros", "Elle date d’hier"], 1, "Seule une restauration réussie le prouve."),
    ("Que contient la sauvegarde de la base ?", ["Les tables et les photos", "Les tables, mais pas les fichiers de Storage", "Seulement les comptes", "Les fichiers de Storage, mais pas les tables"], 1, "Les fichiers demandent leur propre copie."),
    ("« berberes » doit trouver « berbère ». Que faut-il ?", ["Un modèle d’intelligence artificielle", "Une configuration de recherche sans accents", "Un index unique", "Une colonne en majuscules"], 1, "unaccent et la racine française des mots suffisent."),
]
