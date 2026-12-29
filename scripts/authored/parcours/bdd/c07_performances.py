"""Bases de données · 7 : index, plans, vues, migrations, droits, sauvegardes."""
from wk import *

GROS = """
CREATE TABLE visites (id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY, client_id integer NOT NULL, produit_id integer NOT NULL, page text NOT NULL, vue_le timestamptz NOT NULL);
INSERT INTO visites (client_id, produit_id, page, vue_le)
SELECT 1 + (i * 7919) % 5000, 1 + (i * 31) % 800, '/produits/' || (1 + (i * 31) % 800), timestamptz '2025-01-01' + i * interval '2 minutes' FROM generate_series(1, 200000) AS i;
ANALYZE visites;
SET max_parallel_workers_per_gather = 0;
"""

S = Session("bases-de-donnees-sql", "c07-performances-et-exploitation", "Performances et exploitation",
            "Index, plans d’exécution, vues, migrations, droits et sauvegardes", part="Concevoir et exploiter")

S.section("Rapide avec 100 lignes, lent avec 200 000",
    lead("Votre requête répond en une milliseconde sur votre ordinateur. Six mois plus tard, la page met trois secondes. Le code n’a pas changé : les données, si.")
    + goals(["lire un plan d’exécution ;", "créer l’index qui sert une requête ;", "faire évoluer un schéma sans perdre de données ;", "limiter les droits et restaurer une sauvegarde."])
    + caption("Les mesures de ce chapitre viennent d’une table de 200 000 visites. Les durées dépendent de la machine ; comparez-les entre elles."))

S.chapter("Les index", "Le sommaire du livre")
S.section("Lire toute la table, ou aller droit au but",
    cols(co("def", "Sans index", "La base lit les 200 000 lignes et garde celles du client 42. C’est chercher un mot en lisant tout le livre."), co("def", "Avec un index", "Un arbre trié donne la place des bonnes lignes. C’est utiliser l’index à la fin du livre."))
    + Plot(1, 6, 0, 210, w=760, h=250, label="Lignes examinées selon la taille de la table").axes([1, 2, 3, 4, 5, 6], [0, 100, 200], xlabel="millions de lignes", ylabel="lignes lues (échelle relative)").fn(lambda x: 33 * x, RED, 3).fn(lambda x: 6 + 1.2 * math.log2(x), GREEN, 3).svg()
    + legend([(RED, "lecture complète : proportionnelle à la taille", "line"), (GREEN, "arbre : presque constante", "line")]) + caption("Schéma de principe, sans mesure."))
S.section("EXPLAIN ANALYZE, sans index", sql("""
EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF)
SELECT id, page FROM visites WHERE client_id = 42;
""", "avant.sql", prep=GROS) + tbl(["Dans le plan", "Signifie"], [["<code>Seq Scan</code>", "toute la table est lue"], ["<code>Rows Removed by Filter</code>", "les lignes lues pour rien"], ["<code>actual time</code>", "le temps mesuré, en millisecondes"]]))
S.section("Avec un index", sql("""
CREATE INDEX visites_client_idx ON visites (client_id);

EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF)
SELECT id, page FROM visites WHERE client_id = 42;
""", "apres.sql", prep=GROS) + co("key", "La bonne habitude", "Mesurer, créer l’index, mesurer encore. Sans amélioration nette, on retire l’index : il ralentit chaque écriture et prend de la place."))
S.section("Quand la base ignore l’index", tbl(["Requête", "Pourquoi", "Remède"], [["<code>WHERE lower(email) = …</code>", "l’index porte sur <code>email</code>, pas sur <code>lower(email)</code>", "un index sur <code>lower(email)</code>"], ["<code>WHERE nom LIKE '%cuir%'</code>", "le début est inconnu", "l’extension <code>pg_trgm</code>"], ["une condition vraie pour 60 % des lignes", "tout lire est plus rapide", "aucun, c’est normal"], ["une toute petite table", "elle tient dans une page", "aucun, c’est normal"]])
    + co("warn", "Les clés étrangères", "PostgreSQL crée un index pour les clés primaires et UNIQUE, mais <b>pas</b> pour les clés étrangères. Ajoutez-le sur <code>produits.artisan_id</code> si vous affichez les produits d’un artisan."))
S.section("Un index sur plusieurs colonnes", sql("""
CREATE INDEX visites_client_date_idx ON visites (client_id, vue_le DESC);

EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT page, vue_le FROM visites WHERE client_id = 42 ORDER BY vue_le DESC LIMIT 10;

EXPLAIN (COSTS OFF)
SELECT count(*) FROM visites WHERE vue_le = '2025-03-01';
""", "compose.sql", prep=GROS) + co("key", "L’ordre compte", "L’annuaire est trié par nom, puis par prénom. Il aide pour « El Amrani » et pour « El Amrani, Nadia », beaucoup moins pour tous les prénoms « Nadia ». Mettez d’abord la colonne comparée avec <code>=</code>, puis celle du tri."))
S.section("Une requête par ligne : le problème N + 1", cols(code("""
// 1 requête, puis 1 par produit
const produits = await lire(
  "SELECT * FROM produits");
for (const p of produits) {
  p.artisan = await lire(
    "SELECT * FROM artisans WHERE id = $1",
    [p.artisan_id]);
}
""", "lent.js", lang="js"), code("""
// 1 seule requête
const produits = await lire(`
  SELECT p.*, a.nom AS artisan
  FROM produits p
  JOIN artisans a
    ON a.id = p.artisan_id`);
""", "rapide.js", lang="js")) + co("warn", "Aucun index n’aide ici", "Avec 100 produits et 2 ms par aller-retour, la première version attend 202 ms sur le réseau, la seconde 2 ms. Comptez les requêtes d’une page avant d’optimiser l’une d’elles."))

S.chapter("Faire évoluer la base", "Vues et migrations")
S.section("Une vue : une requête qui a un nom", sql("""
CREATE VIEW ventes AS
SELECT c.id AS commande_id, c.passee_le, p.artisan_id, p.nom AS produit,
       l.quantite, l.quantite * l.prix_unitaire AS montant
FROM commandes c
JOIN lignes_commande l ON l.commande_id = c.id
JOIN produits p        ON p.id = l.produit_id
WHERE c.statut <> 'annulée';

SELECT artisan_id, sum(montant) AS chiffre FROM ventes GROUP BY artisan_id ORDER BY chiffre DESC;
""", "vue.sql") + co("def", "Vue et vue matérialisée", "La vue ordinaire relance sa requête à chaque lecture : toujours à jour. La vue matérialisée garde le résultat : rapide, mais à rafraîchir avec <code>REFRESH</code>."))
S.section("Les migrations", code("""
migrations/
  001_schema_initial.sql
  002_ajouter_avis.sql
  003_ajouter_slug_produits.sql
""", "dossier", lang="text") + tbl(["Règle", "Pourquoi"], [["un fichier numéroté par changement", "toutes les bases suivent le même chemin"], ["un fichier déjà appliqué ne se modifie plus", "la production l’a déjà exécuté"], ["la base note les fichiers appliqués", "l’outil sait où reprendre"], ["la migration est relue avec le code", "les deux partent ensemble"]]) + co("tip", "Outils", "node-pg-migrate, Flyway, Prisma Migrate, Drizzle Kit. Le principe est le même partout."))
S.section("Ajouter une colonne obligatoire", lead("Sur une table qui contient déjà des lignes, on procède en trois temps.") + sql("""
ALTER TABLE produits ADD COLUMN slug text NOT NULL;

ALTER TABLE produits ADD COLUMN slug text;                       -- 1. facultative
UPDATE produits SET slug = replace(lower(nom), ' ', '-');        -- 2. remplir
ALTER TABLE produits ALTER COLUMN slug SET NOT NULL;             -- 3. obligatoire
ALTER TABLE produits ADD CONSTRAINT produits_slug_key UNIQUE (slug);
SELECT id, slug FROM produits WHERE id < 4;
""", "003_ajouter_slug.sql") + co("key", "Sans interruption", "Pendant le déploiement, l’ancien et le nouveau code tournent ensemble. On ajoute d’abord, on déploie, et on ne supprime l’ancienne colonne que dans une migration suivante."))

S.chapter("Protéger les données", "Droits et sauvegardes")
S.section("Le moindre privilège", sql("""
CREATE ROLE souqly_api LOGIN;
GRANT SELECT, INSERT, UPDATE ON produits, commandes TO souqly_api;

SET ROLE souqly_api;
SELECT count(*) FROM produits;
DELETE FROM produits;
SELECT email FROM clients;
""", "droits.sql") + co("key", "Pourquoi s’en soucier ?", "Si l’API a une faille, l’attaquant n’a que les droits de l’API. Elle ne se connecte donc jamais avec le compte <code>postgres</code>, qui peut tout faire."))
S.section("Sauvegarder, et surtout restaurer", code("""
# sauvegarder
pg_dump --format=custom --file=souqly_2025-11-12.dump souqly

# restaurer dans une base de test, puis vérifier
createdb souqly_test
pg_restore --dbname=souqly_test souqly_2025-11-12.dump
psql souqly_test -c "SELECT count(*) FROM commandes"
""", "terminal", lang="bash") + tbl(["Question", "Réponse à écrire avant la panne"], [["Combien de données peut-on perdre ?", "une journée ? une minute ?"], ["Combien de temps sans site ?", "une heure ?"], ["Où est la copie ?", "ailleurs que sur le même serveur"], ["Quand a-t-on testé la restauration ?", "chaque mois, avec une date notée"]]) + co("warn", "Une sauvegarde jamais restaurée", "ce n’est qu’un espoir. Beaucoup d’équipes découvrent le jour de la panne que le fichier est vide ou incomplet."))

S.vote("Quel index ?", "La page « mes commandes » exécute WHERE client_id = $1 ORDER BY passee_le DESC LIMIT 20. Quel index convient le mieux ?", ["(passee_le)", "(client_id, passee_le DESC)", "(passee_le, client_id)", "(statut)"], "B", "On va droit au client, et ses commandes sont déjà triées : la base lit 20 lignes et s’arrête.")
S.exercise(1, "Lire un plan", "<p>Que dit ce plan, et que proposez-vous ?</p>" + sql("""
EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF)
SELECT count(*) FROM visites WHERE produit_id = 100;
""", "plan.sql", prep=GROS), corr(["<code>Seq Scan</code> : toute la table est lue.", "250 lignes sont gardées et 199 750 sont écartées : la condition est très sélective.", "Un index sur <code>produit_id</code> est utile."]) + sql("""
CREATE INDEX visites_produit_idx ON visites (produit_id);
EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF)
SELECT count(*) FROM visites WHERE produit_id = 100;
""", "corrige.sql", prep=GROS), 8)
S.exercise(2, "Écrire une migration", "<p>Le statut « remboursée » doit devenir possible pour une commande. Écrivez la migration.</p>", sql("""
BEGIN;
ALTER TABLE commandes DROP CONSTRAINT commandes_statut_check;
ALTER TABLE commandes ADD CONSTRAINT commandes_statut_check
  CHECK (statut IN ('en attente', 'payée', 'livrée', 'annulée', 'remboursée'));
COMMIT;
UPDATE commandes SET statut = 'remboursée' WHERE id = 4 RETURNING id, statut;
UPDATE commandes SET statut = 'perdue' WHERE id = 4;
""", "004_statut_remboursee.sql") + co("tip", "Dans une transaction", "Les changements de schéma sont eux aussi annulables dans PostgreSQL : la table n’est jamais vue sans sa contrainte."), 8)
S.exercise(3, "Diagnostiquer une page lente", "<p>La page d’un artisan affiche 50 produits et met 1,5 seconde. Le journal montre 51 requêtes de 28 ms chacune. Par quoi commencez-vous ?</p>",
    corr(["51 requêtes : 1 pour la liste, puis 1 par produit. C’est un N + 1.", "51 × 28 ms ≈ 1,43 s : presque tout le temps est là.", "On remplace par une jointure, ou par une seconde requête avec <code>WHERE produit_id = ANY($1)</code>.", "Ensuite seulement, on lit le plan de la requête restante : 28 ms peut cacher un index manquant sur la clé étrangère."], "réduire le nombre de requêtes, puis indexer"), 6)
S.section("Projet Souqly · étape 7", project("Préparez votre base pour de vrais utilisateurs.", ["Créez 100 000 visites avec <code>generate_series</code>, puis mesurez deux requêtes avant et après index.", "Transformez vos scripts en migrations numérotées.", "Créez un rôle <code>souqly_api</code> aux droits limités.", "Sauvegardez, supprimez la base, restaurez-la."],
    "votre README contient deux plans comparés et la date de votre restauration réussie."), tag="Projet")
S.section("L’essentiel", ul(["Mesurer avec EXPLAIN ANALYZE avant et après.", "Un index sert une requête précise ; les clés étrangères n’en ont pas d’office.", "Le schéma change par migrations numérotées, jamais à la main.", "Droits limités, et restauration testée."]), tag="Résumé")

QUIZ = [
    ("Que signifie Seq Scan dans un plan ?", ["La table entière est lue", "Un index est utilisé", "La table est triée", "La requête est en cache"], 0, "La base lit chaque ligne et écarte celles qui ne conviennent pas. C’est normal pour une petite table."),
    ("Quel est le coût d’un index ?", ["Aucun", "Des écritures plus lentes et de la place", "Des lectures plus lentes sur la colonne indexée", "La perte des contraintes"], 1, "Chaque INSERT, et souvent UPDATE, doit aussi mettre l’index à jour."),
    ("L’index (ville, nom) aide surtout…", ["WHERE nom = 'Amina'", "WHERE ville = 'Fès' AND nom = 'Amina'", "WHERE nom = 'Amina' ORDER BY ville", "WHERE metier = 'potière'"], 1, "Un index composé s’utilise à partir de sa première colonne."),
    ("Une page fait 1 requête, puis 1 par produit affiché. Comment s’appelle ce problème ?", ["Interblocage", "N + 1", "Injection", "Troisième forme normale"], 1, "La solution est une jointure ou une seule requête groupée."),
    ("Une migration déjà appliquée en production contient une erreur. Que faire ?", ["Corriger le fichier, puis relancer toutes les migrations", "Écrire une nouvelle migration qui corrige", "Supprimer la base", "Changer la table à la main"], 1, "Le fichier déjà exécuté ne sera pas relancé ; la correction doit être un nouveau pas, le même pour toutes les bases."),
    ("Comment savoir qu’une sauvegarde est bonne ?", ["Le fichier existe", "La commande n’a pas affiché d’erreur", "On l’a restaurée et vérifiée", "Elle est sur le même serveur"], 2, "Seule une restauration réelle prouve que les données peuvent être récupérées."),
]
