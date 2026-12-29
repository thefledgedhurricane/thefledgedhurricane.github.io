"""Bases de données · 2 : SELECT, WHERE, tri, NULL."""
from wk import *

S = Session("bases-de-donnees-sql", "c02-interroger-une-table", "Interroger une table",
            "Choisir des colonnes, filtrer, trier, paginer et comprendre NULL", part="Les bases du SQL")

S.section("Décrire le résultat, pas le chemin",
    lead("En JavaScript, vous écrivez comment parcourir une liste. En SQL, vous décrivez les lignes que vous voulez ; la base choisit comment les trouver.")
    + cols(code("""
const resultat = [];
for (const p of produits) {
  if (p.prix < 200) {
    resultat.push(p.nom);
  }
}
""", "boucle.js", lang="js"), code("""
SELECT nom
FROM produits
WHERE prix < 200;
""", "requete.sql", lang="sql"))
    + goals(["filtrer avec WHERE, LIKE, IN et BETWEEN ;", "éviter les pièges de NULL ;", "trier et paginer ;", "expliquer l’ordre d’exécution d’une requête."]))

S.chapter("Choisir et filtrer", "SELECT pour les colonnes, WHERE pour les lignes")
S.section("Une première requête", sql("""
SELECT nom, prix, prix * 1.20 AS prix_ttc
FROM produits
WHERE prix < 200
ORDER BY prix;
""", "premiere.sql") + cols(co("def", "AS", "Donne un nom à une colonne calculée."), co("tip", "Évitez SELECT *", "Nommez les colonnes utiles : la requête reste juste quand la table change, et transporte moins de données.")))
S.section("Les conditions", tbl(["Écriture", "Garde les lignes où…"], [["<code>prix BETWEEN 100 AND 200</code>", "le prix va de 100 à 200, bornes comprises"], ["<code>ville IN ('Fès', 'Rabat')</code>", "la ville est l’une des deux"], ["<code>nom LIKE 'T%'</code>", "le nom commence par T"], ["<code>nom ILIKE '%cuir%'</code>", "le nom contient cuir, majuscules ignorées"], ["<code>NOT (stock = 0)</code>", "le stock n’est pas nul"]])
    + sql("""
SELECT nom, prix, stock FROM produits
WHERE (nom ILIKE '%tapis%' OR nom ILIKE '%coussin%') AND stock > 0;
""", "conditions.sql"))
S.section("Le piège de AND et OR", lead("On veut les produits en stock d’Amina (artisan 1) ou de Youssef (artisan 2).") + sql("""
SELECT nom, stock FROM produits WHERE artisan_id = 1 OR artisan_id = 2 AND stock > 5;
SELECT nom, stock FROM produits WHERE (artisan_id = 1 OR artisan_id = 2) AND stock > 10;
""", "priorite.sql") + co("warn", "AND passe avant OR", "La première requête lit « artisan 1, ou bien (artisan 2 avec plus de 5 en stock) ». Mettez des parenthèses dès que les deux se mélangent."))

S.chapter("NULL : valeur inconnue", "Ni zéro, ni texte vide")
S.section("Trois réponses possibles", sql("""
SELECT NULL = NULL AS egal, NULL <> 5 AS different, NULL IS NULL AS est_null;
SELECT nom FROM artisans WHERE telephone = NULL;
SELECT nom FROM artisans WHERE telephone IS NULL;
""", "null.sql") + co("key", "La logique", "« Est-ce que deux valeurs inconnues sont égales ? » On ne sait pas : la réponse est NULL. Et WHERE ne garde que les lignes où la réponse est <b>vrai</b>. Utilisez donc <code>IS NULL</code>."))
S.section("Remplacer une valeur absente", sql("""
SELECT nom, coalesce(telephone, 'à compléter') AS telephone FROM artisans ORDER BY nom;
""", "coalesce.sql") + co("warn", "Un NOT IN qui ne rend rien", "<code>WHERE id NOT IN (1, NULL)</code> ne garde aucune ligne : la comparaison avec NULL n’est jamais vraie. Préférez <code>NOT EXISTS</code>, vu au chapitre 4."))

S.chapter("Trier, limiter, transformer", "Ce que le site affiche vraiment")
S.section("Trier et paginer", sql("""
SELECT id, nom, prix FROM produits ORDER BY prix DESC, id LIMIT 3;
SELECT id, nom, prix FROM produits ORDER BY prix DESC, id LIMIT 3 OFFSET 3;
""", "pages.sql") + co("key", "Toujours un tri complet", "Sans <code>ORDER BY</code>, l’ordre n’est pas garanti. L’ajout de <code>id</code> départage les prix égaux : sans lui, un produit peut apparaître sur deux pages."))
S.section("Paginer un grand tableau", tbl(["", "OFFSET", "Par curseur"], [["Écriture", "<code>LIMIT 20 OFFSET 40000</code>", "<code>WHERE id &gt; 40000 ORDER BY id LIMIT 20</code>"], ["Travail", "lit 40 020 lignes, en jette 40 000", "va droit à la bonne ligne grâce à l’index"], ["Nouvelle ligne pendant la lecture", "décale les pages", "ne décale rien"], ["Aller à la page 12", "possible", "impossible"]]) + co("tip", "En pratique", "OFFSET convient à une petite administration. Le curseur convient à un fil qui défile."))
S.section("Calculer une valeur : CASE", sql("""
SELECT nom, stock,
       CASE WHEN stock = 0 THEN 'épuisé'
            WHEN stock < 6 THEN 'bientôt épuisé'
            ELSE 'disponible' END AS etat
FROM produits
ORDER BY stock;
""", "etat.sql"))
S.section("Textes et dates", sql("""
SELECT id, passee_le, passee_le + 7 AS livraison_prevue, extract(month FROM passee_le) AS mois
FROM commandes
WHERE passee_le >= '2025-10-01' AND passee_le < '2025-11-01';

SELECT upper(left(nom, 1)) AS initiale, length(nom) AS lettres, ville || ', Maroc' AS lieu
FROM artisans WHERE id < 3;
""", "dates.sql") + co("tip", "Borne de fin exclue", "Pour un mois, écrivez « ≥ le premier jour, &lt; le premier jour du mois suivant ». La règle marche aussi avec des heures."))
S.section("Dans quel ordre la requête est-elle lue ?",
    boxes([("FROM", "la table"), ("WHERE", "les lignes"), ("SELECT", "les colonnes"), ("ORDER BY", "le tri"), ("LIMIT", "la coupe")], label="Ordre logique d’une requête")
    + sql("SELECT nom, prix * 1.20 AS ttc FROM produits WHERE ttc < 200;", "alias.sql")
    + co("key", "Pourquoi cette erreur ?", "WHERE est évalué avant SELECT : l’alias n’existe pas encore. ORDER BY vient après, il peut donc utiliser l’alias."), tag="Animé")

S.vote("Combien de lignes ?", "Deux artisans sur cinq n’ont pas de téléphone. Combien de lignes rend WHERE telephone &lt;&gt; '0600000001' ?", ["4", "3", "2", "0"], "C",
       "Trois artisans ont un téléphone, dont un est celui exclu : il reste 2 lignes. Pour les deux NULL, la comparaison n’est ni vraie ni fausse, et la ligne est écartée.")
S.exercise(1, "Écrire trois requêtes", "<p>(a) Les artisans de Fès, du plus récent au plus ancien. (b) Les produits entre 100 et 300 dirhams encore en stock. (c) Les produits sans catégorie.</p>", sql("""
SELECT nom, inscrit_le FROM artisans WHERE ville = 'Fès' ORDER BY inscrit_le DESC;
SELECT nom, prix, stock FROM produits WHERE prix BETWEEN 100 AND 300 AND stock > 0 ORDER BY prix;
SELECT nom FROM produits WHERE categorie_id IS NULL;
""", "corrige1.sql"), 8)
S.exercise(2, "Trouver l’erreur", "<p>Cette requête doit donner les commandes d’octobre, livrées ou payées. Elle rend trop de lignes. Pourquoi ?</p>" + code("""
SELECT id, passee_le, statut FROM commandes
WHERE statut = 'livrée' OR statut = 'payée'
  AND passee_le >= '2025-10-01' AND passee_le < '2025-11-01';
""", "trop.sql", lang="sql"), lead("AND est lu avant OR : toutes les commandes livrées passent, même celles de septembre.") + sql("""
SELECT id, passee_le, statut FROM commandes
WHERE statut IN ('livrée', 'payée')
  AND passee_le >= '2025-10-01' AND passee_le < '2025-11-01';
""", "juste.sql"), 6)
S.exercise(3, "La recherche du site", "<p>Le visiteur tape « tis » et trie par prix croissant, deux produits par page. Écrivez la requête de la première page, avec un état lisible du stock.</p>", sql("""
SELECT nom, prix, CASE WHEN stock > 0 THEN 'en stock' ELSE 'épuisé' END AS etat
FROM produits
WHERE nom ILIKE '%' || 'tis' || '%'
ORDER BY prix, id
LIMIT 2;
""", "recherche.sql") + co("warn", "Le texte vient du visiteur", "Dans l’application, il ne sera jamais collé dans la requête : il passera par un paramètre. C’est le sujet du cours de back-end."), 8)
S.section("Projet Souqly · étape 2", project("La page d’accueil de votre boutique a besoin de quatre listes.", ["Les dix produits les plus récents encore en stock.", "Une recherche par texte, avec tri et pagination.", "Les produits bientôt épuisés, pour l’administration.", "Les artisans dont la fiche est incomplète."],
    "chaque requête est dans <code>requetes.sql</code>, avec une phrase qui dit à quel écran elle sert."), tag="Projet")
S.section("L’essentiel", ul(["SQL décrit le résultat ; la base choisit le chemin.", "Parenthèses dès que AND et OR se mélangent.", "<code>IS NULL</code>, jamais <code>= NULL</code>.", "Pas de pagination sans un tri qui départage toutes les lignes."]), tag="Résumé")

QUIZ = [
    ("Quelle condition trouve les artisans sans téléphone ?", ["telephone = NULL", "telephone = ''", "telephone IS NULL", "NOT telephone"], 2, "Une comparaison avec NULL n’est jamais vraie ; IS NULL est le test prévu."),
    ("Pourquoi WHERE ne peut-il pas utiliser un alias du SELECT ?", ["Les alias sont réservés aux tables", "WHERE est évalué avant SELECT", "Il faut des guillemets", "C’est possible"], 1, "L’ordre logique est FROM, WHERE, SELECT, ORDER BY, LIMIT."),
    ("Que garde nom LIKE 'B%' ?", ["Les noms qui contiennent B", "Les noms qui commencent par B", "Les noms qui finissent par B", "Le nom exact B%"], 1, "% remplace une suite quelconque de caractères, ici après le B."),
    ("Comment lire a OR b AND c ?", ["(a OR b) AND c", "a OR (b AND c)", "Cela dépend des données", "C’est une erreur"], 1, "AND est prioritaire sur OR."),
    ("Pourquoi ajouter id à ORDER BY prix ?", ["Pour aller plus vite", "Pour départager les prix égaux et garder des pages stables", "Parce que id est obligatoire", "Pour que PostgreSQL utilise l’index de la clé primaire"], 1, "Avec des prix égaux, l’ordre serait libre et un produit pourrait changer de page."),
    ("Quelle fonction remplace NULL par une autre valeur ?", ["length", "coalesce", "nullif", "left"], 1, "coalesce rend le premier de ses arguments qui n’est pas NULL."),
]
