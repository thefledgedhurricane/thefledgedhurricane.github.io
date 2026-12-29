"""Bases de données · 4 : agrégations, sous-requêtes, CTE, fenêtres."""
from wk import *

S = Session("bases-de-donnees-sql", "c04-agreger-et-analyser", "Agréger et analyser",
            "GROUP BY, sous-requêtes, WITH et fonctions de fenêtre pour répondre à de vraies questions", part="Les bases du SQL")

S.section("Des lignes aux réponses",
    lead("Un artisan ne demande pas « la liste des lignes de commande ». Il demande : combien ai-je vendu ce mois-ci, et quel est mon meilleur produit ?")
    + sql("""
SELECT count(*) AS produits, count(categorie_id) AS avec_categorie,
       round(avg(prix), 2) AS prix_moyen, min(prix) AS moins_cher, sum(stock) AS pieces
FROM produits;
""", "resume.sql")
    + co("tip", "count(*) ou count(colonne)", "Le premier compte les lignes ; le second compte les valeurs présentes. Les agrégats ignorent NULL.")
    + goals(["grouper avec GROUP BY et filtrer les groupes ;", "découper une requête avec WITH ;", "comparer une ligne à son groupe avec une fenêtre ;", "éviter la division entière et les groupes oubliés."]))

S.chapter("Grouper", "Une ligne de résultat par groupe")
S.section("GROUP BY", sql("""
SELECT a.nom AS artisan, count(*) AS produits, sum(p.prix * p.stock) AS valeur_du_stock
FROM produits p JOIN artisans a ON a.id = p.artisan_id
GROUP BY a.id, a.nom
ORDER BY valeur_du_stock DESC;
""", "par_artisan.sql") + cols(co("key", "La règle", "Chaque colonne du SELECT est soit dans GROUP BY, soit dans un agrégat."), co("tip", "Grouper par la clé", "Deux artisans peuvent porter le même nom. On groupe par <code>a.id</code>, puis par le nom affiché.")))
S.section("WHERE filtre les lignes, HAVING les groupes",
    boxes([("FROM", "les tables"), ("WHERE", "les lignes"), ("GROUP BY", "les groupes"), ("HAVING", "les groupes gardés"), ("SELECT", "les calculs"), ("ORDER BY", "le tri")], label="Ordre logique avec GROUP BY")
    + sql("""
SELECT cl.nom, count(*) AS commandes
FROM commandes c JOIN clients cl ON cl.id = c.client_id
WHERE c.statut <> 'annulée'
GROUP BY cl.id, cl.nom
HAVING count(*) >= 2;
""", "fideles.sql"), tag="Animé")
S.section("Compter aussi les zéros", sql("""
SELECT a.nom, count(p.id) AS produits, count(*) AS piege
FROM artisans a LEFT JOIN produits p ON p.artisan_id = a.id
GROUP BY a.id, a.nom ORDER BY a.id;
""", "zeros.sql") + co("warn", "Salma n’a pas un produit", "LEFT JOIN lui donne une ligne remplie de NULL, que <code>count(*)</code> compte. Il faut compter la clé de la table de droite."))
S.section("Plusieurs mesures à la fois : FILTER", sql("""
SELECT count(*) AS total,
       count(*) FILTER (WHERE statut = 'livrée')  AS livrees,
       count(*) FILTER (WHERE statut = 'annulée') AS annulees,
       count(*) FILTER (WHERE statut = 'annulée') / count(*) AS taux_faux,
       round(100.0 * count(*) FILTER (WHERE statut = 'annulée') / count(*), 1) AS taux_pct
FROM commandes;
""", "taux.sql") + co("warn", "La division entière", "1 / 5 vaut 0 entre deux entiers. Multipliez par 100.0, avec la virgule, pour obtenir un nombre décimal."))

S.chapter("Découper une question", "Sous-requêtes et WITH")
S.section("Une requête dans une requête", sql("""
SELECT nom, prix FROM produits
WHERE prix > (SELECT avg(prix) FROM produits)
ORDER BY prix;
""", "au_dessus.sql") + tbl(["Forme", "Rend", "Exemple"], [["scalaire", "une valeur", "<code>prix &gt; (SELECT avg(prix) …)</code>"], ["liste", "une colonne", "<code>id IN (SELECT …)</code>"], ["existence", "vrai ou faux", "<code>EXISTS (SELECT 1 …)</code>"], ["table", "des lignes", "<code>FROM (SELECT …) AS t</code>"]]))
S.section("WITH : nommer les étapes", sql("""
WITH totaux AS (          -- étape 1 : le montant de chaque commande
  SELECT c.id, c.client_id, sum(l.quantite * l.prix_unitaire) AS montant
  FROM commandes c JOIN lignes_commande l ON l.commande_id = c.id
  WHERE c.statut <> 'annulée'
  GROUP BY c.id
)
SELECT cl.nom, count(*) AS commandes, sum(t.montant) AS depense, round(avg(t.montant), 2) AS panier_moyen
FROM totaux t JOIN clients cl ON cl.id = t.client_id
GROUP BY cl.id, cl.nom
ORDER BY depense DESC;
""", "panier.sql") + co("key", "Lire de haut en bas", "Chaque étape a un nom et peut être lancée seule pour vérifier. C’est aussi le remède au total doublé du chapitre 3 : on agrège d’abord, on joint ensuite."))

S.chapter("Les fonctions de fenêtre", "Comparer une ligne à son groupe sans perdre la ligne")
S.section("OVER", sql("""
SELECT nom, categorie_id, prix,
       round(avg(prix) OVER (PARTITION BY categorie_id), 2) AS moyenne_categorie,
       rank() OVER (ORDER BY prix DESC) AS rang
FROM produits WHERE categorie_id IS NOT NULL
ORDER BY categorie_id, prix;
""", "fenetre.sql") + co("def", "Fenêtre", "GROUP BY réduit chaque groupe à une ligne. OVER garde toutes les lignes et ajoute le calcul à côté."))
S.section("Le meilleur de chaque groupe", lead("Le produit le plus cher de chaque artisan : une question très fréquente, difficile avec GROUP BY seul.") + sql("""
WITH classes AS (
  SELECT artisan_id, nom, prix,
         row_number() OVER (PARTITION BY artisan_id ORDER BY prix DESC, id) AS n
  FROM produits
)
SELECT a.nom AS artisan, c.nom AS produit, c.prix
FROM classes c JOIN artisans a ON a.id = c.artisan_id
WHERE c.n = 1 ORDER BY c.prix DESC;
""", "meilleur.sql"))
S.section("Cumul et évolution", sql("""
WITH mois AS (
  SELECT date_trunc('month', c.passee_le)::date AS mois, sum(l.quantite * l.prix_unitaire) AS ventes
  FROM commandes c JOIN lignes_commande l ON l.commande_id = c.id
  WHERE c.statut <> 'annulée' GROUP BY 1
)
SELECT mois, ventes, sum(ventes) OVER (ORDER BY mois) AS cumul,
       ventes - lag(ventes) OVER (ORDER BY mois) AS evolution
FROM mois ORDER BY mois;
""", "cumul.sql") + tbl(["Fonction", "Donne"], [["<code>row_number()</code>", "1, 2, 3, 4 : un numéro par ligne"], ["<code>rank()</code>", "1, 2, 2, 4 : les ex æquo partagent leur rang"], ["<code>lag(x)</code>", "la valeur de la ligne précédente"], ["<code>sum(x) OVER (ORDER BY …)</code>", "le cumul"]]))

S.vote("WHERE ou HAVING ?", "On veut les villes qui comptent au moins deux clients. Où placer la condition ?", ["WHERE count(*) &gt;= 2", "HAVING count(*) &gt;= 2", "ORDER BY count(*)", "LIMIT 2"], "B", "Le nombre de clients n’existe qu’après le regroupement : c’est HAVING. WHERE est évalué avant.")
S.exercise(1, "Le tableau de bord", "<p>Pour chaque artisan, même sans vente, donnez le nombre de pièces vendues et le chiffre d’affaires, hors commandes annulées.</p>", sql("""
WITH ventes AS (
  SELECT p.artisan_id, sum(l.quantite) AS pieces, sum(l.quantite * l.prix_unitaire) AS chiffre
  FROM lignes_commande l
  JOIN commandes c ON c.id = l.commande_id AND c.statut <> 'annulée'
  JOIN produits p  ON p.id = l.produit_id
  GROUP BY p.artisan_id
)
SELECT a.nom, coalesce(v.pieces, 0) AS pieces, coalesce(v.chiffre, 0) AS chiffre
FROM artisans a LEFT JOIN ventes v ON v.artisan_id = a.id
ORDER BY chiffre DESC, a.nom;
""", "tableau_de_bord.sql"), 12)
S.exercise(2, "La requête refusée", "<p>Pourquoi PostgreSQL refuse-t-il cette requête ? Proposez deux corrections.</p>" + code("SELECT categorie_id, nom, max(prix) FROM produits GROUP BY categorie_id;", "refusee.sql", lang="sql"),
    sql("SELECT categorie_id, nom, max(prix) FROM produits GROUP BY categorie_id;", "refusee.sql") + corr(["Un groupe contient plusieurs noms : la base ne sait pas lequel afficher.", "Pour le prix maximal seulement : retirer <code>nom</code>.", "Pour le produit le plus cher de chaque catégorie : <code>row_number()</code>, puis <code>n = 1</code>."], animate=False), 6)
S.exercise(3, "Part de chaque produit", "<p>Pour les commandes non annulées, donnez le chiffre d’affaires de chaque produit et sa part du total, en pourcentage.</p>", sql("""
SELECT p.nom, sum(l.quantite * l.prix_unitaire) AS chiffre,
       round(100 * sum(l.quantite * l.prix_unitaire)
             / sum(sum(l.quantite * l.prix_unitaire)) OVER (), 1) AS part
FROM lignes_commande l
JOIN commandes c ON c.id = l.commande_id AND c.statut <> 'annulée'
JOIN produits p  ON p.id = l.produit_id
GROUP BY p.id, p.nom
ORDER BY chiffre DESC;
""", "parts.sql") + co("key", "sum(sum(…)) OVER ()", "La somme intérieure est calculée par groupe. La fenêtre vide additionne ensuite tous les groupes."), 12)
S.section("Projet Souqly · étape 4", project("L’artisan ouvre son espace et voit ses chiffres.", ["Chiffre d’affaires par mois, avec le cumul.", "Les trois meilleurs produits de chaque artisan.", "Le panier moyen des clients.", "Le taux d’annulation, en pourcentage."],
    "vous avez vérifié un des totaux à la main, sur deux ou trois commandes."), tag="Projet")
S.section("L’essentiel", ul(["WHERE avant le regroupement, HAVING après.", "<code>count(p.id)</code> après un LEFT JOIN, pas <code>count(*)</code>.", "WITH découpe une question difficile en étapes vérifiables.", "Une fenêtre calcule sur le groupe et garde chaque ligne."]), tag="Résumé")

QUIZ = [
    ("Quelle clause filtre les groupes ?", ["WHERE", "HAVING", "ORDER BY", "LIMIT"], 1, "HAVING est évalué après GROUP BY, il peut donc utiliser un agrégat."),
    ("Que compte count(telephone) ?", ["Toutes les lignes", "Les lignes où telephone n’est pas NULL", "Les téléphones différents", "Les lignes où telephone est NULL"], 1, "Un agrégat sur une colonne ignore NULL ; pour les valeurs différentes, il faut count(DISTINCT telephone)."),
    ("Que vaut 1 / 4 entre deux entiers en PostgreSQL ?", ["0.25", "0", "1", "Une erreur"], 1, "La division de deux entiers est entière. 1.0 / 4 donne 0.25."),
    ("Quelle est la différence entre GROUP BY et une fenêtre ?", ["Aucune", "La fenêtre garde toutes les lignes", "La fenêtre est réservée aux dates", "GROUP BY garde toutes les lignes"], 1, "GROUP BY rend une ligne par groupe ; OVER ajoute le calcul à chaque ligne."),
    ("Comment obtenir le produit le plus cher de chaque artisan ?", ["max(prix) et nom avec GROUP BY artisan_id", "row_number() par artisan, puis garder n = 1", "ORDER BY prix DESC LIMIT 1", "HAVING max(prix)"], 1, "La numérotation par artisan, triée par prix, donne le rang 1 à son produit le plus cher."),
    ("Quel est l’intérêt principal de WITH ?", ["Garder le résultat pour les prochaines requêtes", "Nommer des étapes et rendre la requête lisible", "Éviter les index", "Remplacer INSERT"], 1, "Chaque étape porte un nom, peut être testée seule et réutilisée plus bas dans la requête."),
]
