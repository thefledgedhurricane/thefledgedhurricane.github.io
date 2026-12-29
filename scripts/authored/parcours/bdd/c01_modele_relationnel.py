"""Bases de données · 1 : tables, clés et contraintes."""
from wk import *

S = Session("bases-de-donnees-sql", "c01-modele-relationnel", "Le modèle relationnel",
            "Tables, types, clés et contraintes : décrire des données que la base refuse d’abîmer", part="Les bases du SQL")

S.section("Pourquoi une base de données ?",
    lead("Souqly garde ses produits dans un fichier JSON. Deux artisans l’enregistrent en même temps : l’un des deux perd son travail.")
    + tbl(["Besoin", "Fichier JSON", "Base relationnelle"], [["Deux écritures en même temps", "la dernière efface l’autre", "gérées par des transactions"], ["Trouver un produit parmi un million", "tout relire", "un index"], ["Refuser un prix négatif", "à coder partout", "une contrainte, une seule fois"], ["Panne pendant l’écriture", "fichier peut-être abîmé", "tout est écrit, ou rien"]])
    + goals(["lire un schéma relationnel ;", "choisir le type d’une colonne ;", "créer des tables avec clés et contraintes ;", "expliquer pourquoi la base refuse une ligne."]))

S.chapter("Des tables et des liens", "Une ligne par chose, une colonne par propriété")
S.section("Table, ligne, colonne",
    tbl(["id", "nom", "ville", "metier"], [["1", "Amina", "Fès", "potière"], ["2", "Youssef", "Marrakech", "maroquinier"], ["3", "Khadija", "Taroudant", "tisserande"]])
    + cols(co("def", "Table", "Un type de chose : les artisans."), co("def", "Ligne", "Une chose précise : Amina."), co("def", "Colonne", "Une propriété, avec un type : la ville."), c="1fr 1fr 1fr")
    + co("key", "Une case, une valeur", "On n’écrit pas « rouge, bleu, vert » dans une case. Une liste demande une autre table : c’est l’objet du chapitre 5."))
S.section("Clé primaire et clé étrangère",
    cols(stack(tbl(["id", "nom"], [["1", "Amina"], ["2", "Youssef"]], hl_rows=(1,)), caption("artisans")),
         stack(tbl(["id", "nom", "artisan_id"], [["1", "Tajine émaillé", "1"], ["3", "Sac en cuir", "2"], ["4", "Babouches", "2"]], hl_rows=(1, 2)), caption("produits")))
    + cols(co("def", "Clé primaire", "Identifie une ligne. Elle est unique, jamais vide et ne change pas."), co("def", "Clé étrangère", "Contient la clé d’une ligne d’une autre table. <code>artisan_id = 2</code> veut dire « fait par Youssef »."))
    + co("tip", "Où placer la clé étrangère ?", "Du côté « plusieurs ». Un artisan fait plusieurs produits, donc le produit porte <code>artisan_id</code>."))
S.section("Le schéma de Souqly",
    boxes([("artisans", "qui fabrique"), ("produits", "ce qui est vendu"), ("lignes_commande", "quoi, combien"), ("commandes", "quand, statut"), ("clients", "qui achète")], label="Les cinq tables principales de Souqly")
    + tbl(["Table", "Clés étrangères", "Se lit"], [["produits", "artisan_id, categorie_id", "un produit a un artisan, et parfois une catégorie"], ["commandes", "client_id", "une commande appartient à un client"], ["lignes_commande", "commande_id, produit_id", "une ligne relie une commande et un produit"]])
    + caption("Cette base sert dans tout le cours. Les résultats affichés viennent d’une vraie base PostgreSQL."), tag="Animé")

S.chapter("Créer les tables", "Le schéma est la première ligne de défense")
S.section("Installer PostgreSQL",
    code('''
docker run --name souqly-db -e POSTGRES_PASSWORD=motdepasse -p 5432:5432 -d postgres
docker exec -it souqly-db psql -U postgres
''', "terminal", lang="bash")
    + tbl(["Dans psql", "Effet"], [["<code>\\l</code>", "lister les bases"], ["<code>\\dt</code>", "lister les tables"], ["<code>\\d produits</code>", "décrire une table"], ["<code>\\q</code>", "quitter"]])
    + co("tip", "Sans Docker", "L’installateur officiel de PostgreSQL convient aussi. DBeaver ou pgAdmin offrent une interface graphique."))
S.section("Choisir un type",
    tbl(["Donnée", "Type", "Piège évité"], [["Un nom, un texte", "<code>text</code>", "une longueur maximale choisie au hasard"], ["Un prix", "<code>numeric(10,2)</code>", "les arrondis des nombres à virgule flottante"], ["Une quantité", "<code>integer</code>", "2,5 tajines"], ["Un instant", "<code>timestamptz</code>", "l’heure sans son fuseau"], ["Un jour", "<code>date</code>", "une heure inutile"], ["Oui ou non", "<code>boolean</code>", "« oui », « Oui », « O », « 1 »"], ["Un téléphone", "<code>text</code>", "le zéro du début perdu"]]))
S.section("Pourquoi pas un nombre à virgule flottante ?", sql("""
SELECT 0.1::real + 0.2::real = 0.3::real AS avec_real,
       0.1::float8 + 0.2::float8         AS avec_float8,
       0.1::numeric + 0.2::numeric       AS avec_numeric;
""", "virgule.sql") + co("warn", "Jamais pour de l’argent", "Un nombre flottant est stocké en binaire, et 0,1 n’y tombe pas juste. Sur des milliers de factures, les écarts s’additionnent."))
S.section("CREATE TABLE", sql("""
CREATE TABLE artisans (
  id         integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nom        text NOT NULL,
  ville      text NOT NULL,
  inscrit_le date NOT NULL DEFAULT current_date
);

CREATE TABLE produits (
  id         integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nom        text NOT NULL,
  prix       numeric(10,2) NOT NULL CHECK (prix > 0),
  stock      integer NOT NULL DEFAULT 0 CHECK (stock >= 0),
  artisan_id integer NOT NULL REFERENCES artisans(id)
);
""", "schema.sql", base=False, out=False)
    + co("def", "GENERATED ALWAYS AS IDENTITY", "La base choisit elle-même le numéro suivant. C’est la forme standard ; <code>serial</code>, souvent vu dans les tutoriels, est plus ancien."))
S.section("Les contraintes",
    tbl(["Contrainte", "Garantit", "Exemple"], [["<code>NOT NULL</code>", "une valeur est présente", "le nom d’un produit"], ["<code>UNIQUE</code>", "pas de doublon", "l’email d’un client"], ["<code>CHECK</code>", "une règle sur la ligne", "un prix positif"], ["<code>REFERENCES</code>", "la ligne visée existe", "l’artisan d’un produit"], ["<code>DEFAULT</code>", "une valeur si on n’en donne pas", "un stock de 0"]])
    + co("key", "Pourquoi dans la base ?", "Le site, l’application mobile et le script d’import écrivent tous dans la même base. Une règle placée là vaut pour tous."))

S.chapter("Écrire des données", "INSERT, UPDATE, DELETE")
S.section("Ajouter, modifier, supprimer", sql("""
INSERT INTO produits (nom, prix, stock, artisan_id)
VALUES ('Lanterne en cuivre', 390, 4, 5)
RETURNING id, nom, stock;

UPDATE produits SET prix = 370 WHERE nom = 'Lanterne en cuivre' RETURNING nom, prix;

DELETE FROM produits WHERE nom = 'Lanterne en cuivre';
""", "ecrire.sql") + co("warn", "Un WHERE oublié", "<code>DELETE FROM produits;</code> vide la table entière. Écrivez d’abord le <code>SELECT</code> avec le même <code>WHERE</code>, vérifiez les lignes, puis remplacez-le par <code>DELETE</code>."))
S.section("La base refuse une ligne", sql("""
INSERT INTO produits (nom, prix, artisan_id) VALUES ('Vase', -20, 1);
INSERT INTO produits (nom, prix, artisan_id) VALUES ('Vase', 20, 99);
INSERT INTO clients (nom, email, ville) VALUES ('Nadia B.', 'nadia@example.com', 'Salé');
INSERT INTO produits (prix, artisan_id) VALUES (20, 1);
DELETE FROM artisans WHERE id = 1;
""", "refus.sql") + co("key", "Lire le message", "Chaque erreur nomme la contrainte. La dernière protège les produits d’Amina : on ne supprime pas un artisan qui a encore des produits."))
S.section("Que faire quand on supprime ?",
    tbl(["Sur la clé étrangère", "Effet", "Quand"], [["rien (par défaut)", "la suppression est refusée", "artisan et produits"], ["<code>ON DELETE CASCADE</code>", "les lignes liées partent aussi", "commande et ses lignes"], ["<code>ON DELETE SET NULL</code>", "le lien est vidé", "produit et catégorie facultative"]])
    + co("tip", "Souvent, ne pas supprimer", "Une commande passée doit rester lisible. On ajoute plutôt une colonne <code>retire_le</code> au produit, et le site n’affiche plus ceux qui sont retirés."))

S.vote("Où placer la clé ?", "Un client peut laisser plusieurs avis, et chaque avis vient d’un seul client. Où va la clé étrangère ?", ["Une colonne avis_id dans clients", "Une colonne client_id dans avis", "Une liste d’identifiants dans clients", "Dans les deux tables"], "B",
       "L’avis est du côté « plusieurs » : c’est lui qui porte la référence. Une liste dans une case ne peut pas être contrôlée par une clé étrangère.")
S.exercise(1, "Choisir les types", "<p>Donnez un type et une contrainte pour : le poids d’un colis en kilogrammes, un code postal, la note d’un avis (1 à 5), la date de livraison prévue, l’acceptation des conditions de vente.</p>",
    corr(["Poids : <code>numeric(6,3) CHECK (poids &gt; 0)</code>", "Code postal : <code>text NOT NULL</code>, car on ne fait pas de calcul avec", "Note : <code>integer CHECK (note BETWEEN 1 AND 5)</code>", "Livraison : <code>date</code>, vide tant qu’elle n’est pas connue", "Acceptation : <code>boolean NOT NULL</code>, ou mieux la date d’acceptation en <code>timestamptz</code>"]), 6)
S.exercise(2, "Prévoir les refus", "<p>Lesquelles de ces instructions échouent sur la base Souqly, et pourquoi ?</p>" + code("""
INSERT INTO categories (nom) VALUES ('Cuir');
INSERT INTO produits (nom, prix, artisan_id, categorie_id) VALUES ('Pouf', 600, 2, NULL);
UPDATE produits SET stock = stock - 1 WHERE nom = 'Babouches';
DELETE FROM commandes WHERE id = 1;
""", "a_prevoir.sql", lang="sql"), sql("""
INSERT INTO categories (nom) VALUES ('Cuir');
INSERT INTO produits (nom, prix, artisan_id, categorie_id) VALUES ('Pouf', 600, 2, NULL);
UPDATE produits SET stock = stock - 1 WHERE nom = 'Babouches';
DELETE FROM commandes WHERE id = 1;
""", "a_prevoir.sql") + co("ex", "Lecture", "La catégorie existe déjà. Le stock des babouches vaut 0 et deviendrait négatif. La catégorie d’un produit peut être vide, et la commande part avec ses lignes grâce à <code>ON DELETE CASCADE</code>."), 8)
S.exercise(3, "Créer la table des avis", "<p>Un avis relie un client et un produit, avec une note de 1 à 5, un commentaire facultatif et une date. Un client ne donne qu’un avis par produit.</p>", sql("""
CREATE TABLE avis (
  client_id   integer NOT NULL REFERENCES clients(id),
  produit_id  integer NOT NULL REFERENCES produits(id) ON DELETE CASCADE,
  note        integer NOT NULL CHECK (note BETWEEN 1 AND 5),
  commentaire text,
  publie_le   timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (client_id, produit_id)
);
INSERT INTO avis (client_id, produit_id, note) VALUES (1, 1, 5);
INSERT INTO avis (client_id, produit_id, note) VALUES (1, 1, 2);
""", "avis.sql") + co("key", "Une clé primaire à deux colonnes", "Le couple (client, produit) est unique : le second avis est refusé, sans une ligne de code dans l’application."), 10)
S.section("Projet Souqly · étape 1", project("Vous construisez la base de votre propre boutique d’artisans, qui servira jusqu’à la fin du parcours.", [
    "Lancez PostgreSQL et créez une base <code>souqly</code>.", "Écrivez <code>schema.sql</code> avec les tables artisans, categories, produits et clients.", "Ajoutez au moins cinq artisans et dix produits dans <code>donnees.sql</code>.", "Notez dans le README trois insertions que votre base refuse."],
    "les deux fichiers recréent toute la base, sans erreur, dans une base vide."), tag="Projet")
S.section("L’essentiel", ul(["Une table par type de chose, une valeur par case.", "La clé étrangère va du côté « plusieurs ».", "<code>numeric</code> pour l’argent, <code>timestamptz</code> pour un instant.", "Une règle vraie pour toutes les applications va dans la base."]), tag="Résumé")

QUIZ = [
    ("Quel type convient à un prix ?", ["real", "numeric(10,2)", "text", "integer, en arrondissant"], 1, "numeric garde la valeur décimale exacte ; real et float8 introduisent des arrondis binaires."),
    ("Un artisan a plusieurs produits. Où est la clé étrangère ?", ["Dans artisans", "Dans produits", "Dans une liste séparée par des virgules", "Dans les deux"], 1, "Elle va du côté « plusieurs » : chaque produit porte artisan_id."),
    ("Que fait UNIQUE sur l’email d’un client ?", ["Il rend l’email obligatoire", "Il refuse deux clients avec le même email", "Il chiffre l’email", "Il corrige les emails écrits deux fois"], 1, "UNIQUE interdit les doublons ; pour rendre la valeur obligatoire, il faut aussi NOT NULL."),
    ("Que se passe-t-il si l’on supprime un artisan qui a des produits, sans option particulière ?", ["Ses produits sont supprimés", "Leur artisan_id devient vide", "La base refuse la suppression", "Rien n’est vérifié"], 2, "Le comportement par défaut protège l’intégrité : aucune référence ne peut viser une ligne disparue."),
    ("Pourquoi stocker un numéro de téléphone en texte ?", ["Parce que integer refuse plus de cinq chiffres", "Parce que integer perd le zéro du début", "Parce que SQL l’impose", "Pour pouvoir l’additionner"], 1, "On ne calcule pas avec un téléphone, et 0600000001 deviendrait 600000001."),
    ("Que risque-t-on avec DELETE FROM produits; ?", ["Une erreur de syntaxe", "Supprimer une seule ligne", "Supprimer toutes les lignes", "Supprimer la table et ses colonnes"], 2, "Sans WHERE, toutes les lignes sont visées. La table vide, elle, reste."),
]
