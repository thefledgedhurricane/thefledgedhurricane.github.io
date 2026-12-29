"""Bases de données · 3 : les jointures."""
from wk import *

S = Session("bases-de-donnees-sql", "c03-jointures", "Les jointures",
            "Réunir plusieurs tables, garder les lignes sans correspondance et éviter les doublons", part="Les bases du SQL")

S.section("Réunir ce qui a été séparé",
    lead("Un produit ne contient que <code>artisan_id = 2</code>. Pour afficher « Sac en cuir, par Youssef », il faut réunir deux tables.")
    + sql("""
SELECT p.nom AS produit, p.prix, a.nom AS artisan, a.ville
FROM produits AS p
JOIN artisans AS a ON a.id = p.artisan_id
WHERE a.ville = 'Marrakech';
""", "premiere_jointure.sql")
    + goals(["écrire une jointure interne et une jointure externe ;", "traverser une relation plusieurs à plusieurs ;", "trouver les lignes sans correspondance ;", "repérer une jointure qui multiplie les lignes."]))

S.chapter("La jointure interne", "Les couples de lignes qui vont ensemble")
S.section("Ce que fait JOIN",
    cols(stack(tbl(["id", "nom", "artisan_id"], [["1", "Tajine émaillé", "1"], ["3", "Sac en cuir", "2"], ["4", "Babouches", "2"]], steps=[1, 2, 3]), caption("produits")),
         stack(tbl(["id", "nom"], [["1", "Amina"], ["2", "Youssef"], ["5", "Salma"]]), caption("artisans")))
    + tbl(["produit", "artisan"], [["Tajine émaillé", "Amina"], ["Sac en cuir", "Youssef"], ["Babouches", "Youssef"]], steps=[1, 2, 3])
    + co("key", "Deux conséquences", "Youssef apparaît deux fois, une par produit. Salma n’a aucun produit : elle disparaît du résultat."), tag="Animé")
S.section("Écrire une jointure lisible",
    tbl(["Conseil", "Pourquoi"], [["un alias court par table : <code>p</code>, <code>a</code>", "la requête reste lisible"], ["toujours préfixer les colonnes", "<code>nom</code> existe dans plusieurs tables"], ["la condition de lien dans <code>ON</code>, les filtres dans <code>WHERE</code>", "on voit d’où vient chaque règle"], ["partir de la table dont on veut les lignes", "on sait ce qu’une ligne représente"]])
    + sql("SELECT nom FROM produits JOIN artisans ON artisans.id = artisan_id;", "ambigu.sql"))
S.section("Plusieurs à plusieurs",
    lead("Une commande contient plusieurs produits, et un produit est dans plusieurs commandes. La table <code>lignes_commande</code> fait le lien et porte la quantité.")
    + sql("""
SELECT c.id AS commande, cl.nom AS client, p.nom AS produit, l.quantite,
       l.quantite * l.prix_unitaire AS montant
FROM commandes c
JOIN clients cl         ON cl.id = c.client_id
JOIN lignes_commande l  ON l.commande_id = c.id
JOIN produits p         ON p.id = l.produit_id
WHERE c.statut = 'livrée'
ORDER BY c.id, p.nom;
""", "details.sql")
    + co("tip", "Pourquoi prix_unitaire dans la ligne ?", "Le tajine coûte 180 aujourd’hui, mais 170 le jour de la commande. Une facture garde le prix payé."))

S.chapter("La jointure externe", "Garder aussi ce qui ne correspond pas")
S.section("LEFT JOIN", sql("""
SELECT a.nom AS artisan, p.nom AS produit
FROM artisans a
LEFT JOIN produits p ON p.artisan_id = a.id
ORDER BY a.id, p.id;
""", "left.sql") + co("def", "LEFT JOIN", "Garde toutes les lignes de la table de gauche. Quand rien ne correspond, les colonnes de droite valent NULL : c’est le cas de Salma."))
S.section("Trouver ce qui manque", sql("""
SELECT a.nom FROM artisans a
LEFT JOIN produits p ON p.artisan_id = a.id
WHERE p.id IS NULL;

SELECT cl.nom FROM clients cl
WHERE NOT EXISTS (SELECT 1 FROM commandes c WHERE c.client_id = cl.id);
""", "manquants.sql") + co("key", "Deux écritures, une idée", "« Les artisans sans produit », « les clients qui n’ont rien commandé » : <code>LEFT JOIN … IS NULL</code> ou <code>NOT EXISTS</code>. La seconde se lit presque comme la phrase."))
S.section("Le filtre au mauvais endroit", lead("On veut tous les artisans, avec leurs produits de plus de 300 dirhams.") + sql("""
SELECT a.nom, p.nom AS produit FROM artisans a
LEFT JOIN produits p ON p.artisan_id = a.id
WHERE p.prix > 300 ORDER BY a.id;

SELECT a.nom, p.nom AS produit FROM artisans a
LEFT JOIN produits p ON p.artisan_id = a.id AND p.prix > 300
ORDER BY a.id;
""", "on_ou_where.sql") + co("warn", "WHERE annule le LEFT JOIN", "Pour Brahim et Salma, <code>p.prix</code> vaut NULL, et <code>NULL &gt; 300</code> n’est pas vrai : WHERE les retire. Une condition sur la table de droite va dans <code>ON</code>."))
S.section("Quelle jointure choisir ?", tbl(["Question", "Jointure"], [["les produits avec leur artisan", "<code>JOIN</code> : le lien est obligatoire"], ["les produits avec leur catégorie, s’il y en a une", "<code>LEFT JOIN</code>"], ["les artisans sans produit", "<code>LEFT JOIN … IS NULL</code> ou <code>NOT EXISTS</code>"], ["comparer deux listes, des deux côtés", "<code>FULL JOIN</code>"], ["toutes les combinaisons taille × couleur", "<code>CROSS JOIN</code>"]])
    + sql("SELECT p.nom, coalesce(c.nom, 'sans catégorie') AS categorie\nFROM produits p LEFT JOIN categories c ON c.id = p.categorie_id\nWHERE p.artisan_id = 1;", "categorie.sql"))

S.chapter("Les lignes qui se multiplient", "L’erreur la plus coûteuse des rapports")
S.section("Deux relations dans la même requête", lead("Nadia a reçu deux colis pour la commande 1. On veut le montant de la commande.") + sql("""
SELECT c.id, sum(l.quantite * l.prix_unitaire) AS total
FROM commandes c JOIN lignes_commande l ON l.commande_id = c.id
WHERE c.id = 1 GROUP BY c.id;

SELECT c.id, sum(l.quantite * l.prix_unitaire) AS total
FROM commandes c JOIN lignes_commande l ON l.commande_id = c.id
JOIN colis k ON k.commande_id = c.id
WHERE c.id = 1 GROUP BY c.id;
""", "double.sql", prep="CREATE TABLE colis (id integer PRIMARY KEY, commande_id integer REFERENCES commandes(id)); INSERT INTO colis VALUES (1, 1), (2, 1);")
    + co("warn", "Le total a doublé", "Deux lignes × deux colis donnent quatre lignes. Aucune erreur ne s’affiche. Avant d’additionner, demandez : que représente une ligne du résultat ?"))
S.section("Une table avec elle-même", lead("Quels artisans travaillent dans la même ville ?") + sql("""
SELECT a.nom AS artisan, b.nom AS voisin, a.ville
FROM artisans a
JOIN artisans b ON b.ville = a.ville AND b.id > a.id;
""", "meme_ville.sql") + co("tip", "b.id &gt; a.id", "Sans cette condition, on aurait aussi « Amina, Amina » et le couple inversé « Salma, Amina »."))

S.vote("Prévoir le nombre de lignes", "Il y a 5 artisans et 8 produits, un artisan n’a aucun produit. Combien de lignes rend artisans LEFT JOIN produits ?", ["5", "8", "9", "40"], "C", "Une ligne par produit, soit 8, plus une ligne pour l’artisan sans produit : 9.")
S.exercise(1, "Le panier d’Omar", "<p>Listez les produits commandés par Omar : date, produit, quantité, statut de la commande, du plus récent au plus ancien.</p>", sql("""
SELECT c.passee_le, p.nom, l.quantite, c.statut
FROM clients cl
JOIN commandes c        ON c.client_id = cl.id
JOIN lignes_commande l  ON l.commande_id = c.id
JOIN produits p         ON p.id = l.produit_id
WHERE cl.email = 'omar@example.com'
ORDER BY c.passee_le DESC, p.nom;
""", "omar.sql"), 8)
S.exercise(2, "Jamais commandés", "<p>Quels produits n’ont jamais été commandés ? Donnez le produit et son artisan.</p>", sql("""
SELECT p.nom, a.nom AS artisan
FROM produits p
JOIN artisans a ON a.id = p.artisan_id
WHERE NOT EXISTS (SELECT 1 FROM lignes_commande l WHERE l.produit_id = p.id);
""", "jamais.sql"), 8)
S.exercise(3, "Qui achète à qui ?", "<p>Donnez, sans doublon, les couples client et artisan entre lesquels il y a eu au moins une commande non annulée.</p>", sql("""
SELECT DISTINCT cl.nom AS client, a.nom AS artisan
FROM commandes c
JOIN clients cl         ON cl.id = c.client_id
JOIN lignes_commande l  ON l.commande_id = c.id
JOIN produits p         ON p.id = l.produit_id
JOIN artisans a         ON a.id = p.artisan_id
WHERE c.statut <> 'annulée'
ORDER BY client, artisan;
""", "couples.sql") + co("tip", "DISTINCT n’est pas un pansement", "Ici, il répond à la question. S’il sert à cacher des doublons inattendus, cherchez plutôt la jointure qui les crée."), 10)
S.section("Projet Souqly · étape 3", project("Votre boutique affiche maintenant des pages complètes.", ["La fiche produit, avec l’artisan, la ville et la catégorie.", "La page d’un artisan, même s’il n’a encore rien publié.", "Le détail d’une commande, avec le montant de chaque ligne.", "La liste des produits jamais commandés."],
    "pour chaque requête, vous savez dire ce que représente une ligne du résultat."), tag="Projet")
S.section("L’essentiel", ul(["JOIN garde les couples qui correspondent ; LEFT JOIN garde aussi les autres.", "Une condition sur la table de droite d’un LEFT JOIN va dans ON.", "Plusieurs à plusieurs : une table de liaison.", "Avant d’additionner, vérifier ce que représente une ligne."]), tag="Résumé")

QUIZ = [
    ("Que rend LEFT JOIN pour une ligne de gauche sans correspondance ?", ["Rien", "La ligne, avec NULL à droite", "Une erreur", "La ligne, avec 0 dans les colonnes de droite"], 1, "Toutes les lignes de gauche sont gardées ; les colonnes de droite valent NULL."),
    ("Comment représenter « un étudiant suit plusieurs cours, un cours a plusieurs étudiants » ?", ["Une colonne cours_id dans etudiants", "Une liste de cours dans etudiants", "Une table inscriptions avec les deux clés", "Deux tables sans lien"], 2, "Une relation plusieurs à plusieurs passe par une table de liaison."),
    ("Un filtre sur la table de droite d’un LEFT JOIN est mis dans WHERE. Quel est l’effet ?", ["Aucun", "Les lignes sans correspondance disparaissent", "La requête échoue", "Les colonnes de droite deviennent NULL"], 1, "La comparaison avec NULL n’est pas vraie : la jointure devient en pratique une jointure interne."),
    ("Un total est deux fois trop grand après l’ajout d’une jointure. Quelle est la cause probable ?", ["Un arrondi", "La nouvelle table a plusieurs lignes par commande", "SUM compte aussi les lignes où le prix est NULL", "Un NULL"], 1, "Chaque ligne de commande est répétée pour chaque ligne de la table ajoutée."),
    ("Pourquoi garder prix_unitaire dans lignes_commande ?", ["Pour que SUM ne lise qu’une seule table à la fois", "Parce que le prix du produit peut changer ensuite", "Parce que la clé primaire l’exige", "Pour trier"], 1, "La facture doit montrer le prix au moment de l’achat."),
    ("Quelle écriture trouve les clients sans commande ?", ["JOIN commandes … WHERE c.id = 0", "NOT EXISTS (SELECT 1 FROM commandes c WHERE c.client_id = cl.id)", "WHERE commandes IS NULL", "JOIN commandes c ON c.client_id = cl.id WHERE c.id IS NULL"], 1, "NOT EXISTS garde les clients pour lesquels la sous-requête ne trouve aucune ligne."),
]
