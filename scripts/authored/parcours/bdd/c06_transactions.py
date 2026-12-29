"""Bases de données · 6 : transactions et accès simultanés."""
from wk import *

S = Session("bases-de-donnees-sql", "c06-transactions-et-concurrence", "Transactions et accès simultanés",
            "Tout ou rien, dernière pièce en stock, verrous et niveaux d’isolation", part="Concevoir et exploiter")

S.section("Une commande, trois écritures",
    boxes([("1. Commande", "INSERT"), ("2. Lignes", "INSERT", AMBER), ("3. Stock", "UPDATE", GREEN)], label="Les trois écritures d’une commande")
    + lead("Le serveur s’arrête entre l’étape 2 et l’étape 3. La commande existe, mais le stock n’a pas bougé : Souqly vendra une pièce qu’elle n’a plus.")
    + goals(["écrire une transaction et l’annuler ;", "expliquer ACID avec un exemple ;", "vendre la dernière pièce une seule fois ;", "choisir entre verrou et numéro de version."]), tag="Animé")

S.chapter("La transaction", "Tout, ou rien")
S.section("BEGIN, COMMIT, ROLLBACK", sql("""
BEGIN;
INSERT INTO commandes (client_id, passee_le, statut) VALUES (4, '2025-11-12', 'en attente');
INSERT INTO lignes_commande VALUES (6, 3, 1, 450);
UPDATE produits SET stock = stock - 1 WHERE id = 3;
COMMIT;

SELECT stock FROM produits WHERE id = 3;
""", "commande.sql") + tbl(["Instruction", "Effet"], [["<code>BEGIN</code>", "ouvre la transaction"], ["<code>COMMIT</code>", "rend toutes les écritures définitives, d’un coup"], ["<code>ROLLBACK</code>", "les annule toutes"]]))
S.section("Une erreur annule tout", sql("""
BEGIN;
INSERT INTO commandes (client_id, passee_le, statut) VALUES (4, '2025-11-12', 'en attente');
UPDATE produits SET stock = stock - 1 WHERE nom = 'Babouches';
SELECT count(*) FROM commandes;
ROLLBACK;
SELECT count(*) AS commandes FROM commandes;
""", "echec.sql") + co("key", "Ce qui s’est passé", "Il n’y a plus de babouches : la contrainte refuse le stock négatif. PostgreSQL bloque alors la suite de la transaction. Après le ROLLBACK, il reste bien 5 commandes : aucune commande à moitié créée."))
S.section("ACID", tbl(["Lettre", "Promesse", "Pour Souqly"], [["<b>A</b>tomicité", "tout ou rien", "jamais de commande sans ses lignes"], ["<b>C</b>ohérence", "les contraintes sont respectées à la fin", "jamais de stock négatif"], ["<b>I</b>solation", "les transactions simultanées ne se mélangent pas", "deux clients, une seule dernière pièce"], ["<b>D</b>urabilité", "après COMMIT, une panne ne perd rien", "une commande confirmée reste"]]))

S.chapter("Deux clients au même moment", "La dernière pièce en stock")
S.section("La mise à jour perdue",
    tbl(["Temps", "Nadia", "Omar", "Stock"], [["1", "lit le stock : 1", "", "1"], ["2", "", "lit le stock : 1", "1"], ["3", "1 ≥ 1, elle écrit 0", "", "0"], ["4", "", "1 ≥ 1, il écrit 0", "0"], ["5", "commande confirmée", "commande confirmée", "0"]], steps=[1, 2, 3, 4, 5])
    + co("warn", "Deux ventes, une pièce", "Chaque programme est correct tout seul. Le défaut est dans l’espace entre la lecture et l’écriture. Il n’apparaît presque jamais en test, et souvent un jour de promotion."), tag="Animé")
S.section("Solution 1 : une seule instruction", sql("""
UPDATE produits SET stock = 1 WHERE id = 3;

-- Nadia, puis Omar
UPDATE produits SET stock = stock - 1 WHERE id = 3 AND stock >= 1 RETURNING stock;
UPDATE produits SET stock = stock - 1 WHERE id = 3 AND stock >= 1 RETURNING stock;
""", "atomique.sql") + co("key", "Lire et écrire ensemble", "La seconde instruction attend la première, relit la ligne, et ne trouve plus de stock : zéro ligne modifiée. L’application répond alors « épuisé ». C’est la solution à essayer d’abord."))
S.section("Solution 2 : verrouiller la ligne", code("""
BEGIN;
SELECT stock, prix FROM produits WHERE id = 3 FOR UPDATE;
-- les autres transactions qui veulent cette ligne attendent ici
-- … calculs dans l'application : promotion, frais de port …
UPDATE produits SET stock = stock - 1 WHERE id = 3;
COMMIT;
""", "verrou.sql", lang="sql") + cols(co("def", "FOR UPDATE", "Réserve les lignes lues jusqu’à la fin de la transaction."), co("warn", "Transaction courte", "N’appelez pas le service de paiement en gardant un verrou : tous les autres clients attendraient sa réponse.")))
S.section("Solution 3 : un numéro de version", lead("Deux personnes modifient la même fiche dans l’administration. On ne va pas verrouiller une ligne pendant leur pause café.") + sql("""
ALTER TABLE produits ADD COLUMN version integer NOT NULL DEFAULT 1;

-- Les deux ont lu la version 1
UPDATE produits SET prix = 190, version = version + 1 WHERE id = 1 AND version = 1;
UPDATE produits SET prix = 175, version = version + 1 WHERE id = 1 AND version = 1;
SELECT nom, prix, version FROM produits WHERE id = 1;
""", "version.sql") + co("key", "Verrou optimiste", "La seconde modification touche 0 ligne : l’application affiche « cette fiche a changé, relisez-la ». Rien n’est écrasé en silence."))
S.section("Choisir", tbl(["Situation", "Solution"], [["compteur, stock, solde", "une seule instruction avec sa condition"], ["calcul entre la lecture et l’écriture, durée très courte", "<code>FOR UPDATE</code>"], ["une personne modifie un formulaire", "numéro de version"], ["règle qui porte sur plusieurs lignes", "isolation <code>SERIALIZABLE</code>, avec nouvel essai"]]))

S.chapter("L’isolation", "Ce qu’une transaction voit des autres")
S.section("Trois niveaux dans PostgreSQL", tbl(["Niveau", "Ce que la transaction voit", "À prévoir"], [["<code>READ COMMITTED</code> (par défaut)", "à chaque instruction, les données validées à cet instant", "deux lectures peuvent différer"], ["<code>REPEATABLE READ</code>", "une photo prise à la première instruction", "une erreur si une ligne a changé entre-temps"], ["<code>SERIALIZABLE</code>", "comme si les transactions passaient une par une", "recommencer en cas d’erreur 40001"]])
    + co("tip", "Le niveau par défaut suffit souvent", "Avec des instructions atomiques et des contraintes, READ COMMITTED couvre la plupart des besoins d’un site."))
S.section("L’interblocage", tbl(["Temps", "Transaction A", "Transaction B"], [["1", "verrouille le produit 1", "verrouille le produit 2"], ["2", "demande le produit 2 : attend B", "demande le produit 1 : attend A"], ["3", "PostgreSQL le détecte", "une des deux est annulée"]], steps=[1, 2, 3])
    + co("key", "Prévenir", "Verrouillez toujours les lignes dans le même ordre, par exemple par <code>id</code> croissant. Et prévoyez de recommencer la transaction annulée."), tag="Animé")
S.section("Un point de retour", sql("""
BEGIN;
UPDATE produits SET stock = stock + 10 WHERE id = 4;
SAVEPOINT avant_promo;
UPDATE produits SET prix = -1 WHERE id = 4;
ROLLBACK TO avant_promo;
COMMIT;
SELECT nom, prix, stock FROM produits WHERE id = 4;
""", "savepoint.sql") + co("def", "SAVEPOINT", "Permet d’annuler une partie de la transaction et de garder le reste. Utile pour un import où quelques lignes peuvent échouer."))

S.vote("Quelle solution ?", "Un bon de réduction est valable 100 fois. Mille clients l’utilisent en même temps. Que faire ?", ["Lire le compteur, tester en JavaScript, puis écrire", "UPDATE bons SET restant = restant - 1 WHERE code = … AND restant &gt; 0", "Verrouiller toute la table", "Compter les commandes chaque nuit"], "B", "Une seule instruction teste et écrit. Le nombre de lignes modifiées, 1 ou 0, dit si le bon a été accordé.")
S.exercise(1, "Un transfert", "<p>Un portefeuille client permet de transférer 100 dirhams d’un compte à un autre. Écrivez la transaction. Le solde ne doit jamais être négatif.</p>", sql("""
CREATE TABLE comptes (id integer PRIMARY KEY, solde numeric(10,2) NOT NULL CHECK (solde >= 0));
INSERT INTO comptes VALUES (1, 150), (2, 20);

BEGIN;
UPDATE comptes SET solde = solde - 100 WHERE id = 1;
UPDATE comptes SET solde = solde + 100 WHERE id = 2;
COMMIT;
SELECT * FROM comptes ORDER BY id;

BEGIN;
UPDATE comptes SET solde = solde - 100 WHERE id = 1;
ROLLBACK;
SELECT sum(solde) AS total FROM comptes;
""", "transfert.sql", base=False) + co("ex", "Vérification", "Le second transfert est refusé par la contrainte. Le total reste 170 dans les deux cas : l’argent n’a ni disparu, ni été créé."), 10)
S.exercise(2, "Trouver le défaut", "<p>Que peut-il se passer si deux clients exécutent ce code en même temps ? Proposez une correction.</p>" + code("""
const { rows } = await db.query("SELECT count(*) AS n FROM inscriptions WHERE atelier_id = 7");
if (Number(rows[0].n) < 12) {
  await db.query("INSERT INTO inscriptions (atelier_id, client_id) VALUES (7, $1)", [client]);
}
""", "inscription.js", lang="js"), corr(["Les deux lisent 11, les deux insèrent : 13 inscrits pour 12 places.", "Une contrainte CHECK ne peut pas compter d’autres lignes.", "Correction : garder <code>places_restantes</code> dans la table <code>ateliers</code>.", "Dans une transaction : <code>UPDATE ateliers SET places_restantes = places_restantes - 1 WHERE id = 7 AND places_restantes &gt; 0</code>, puis l’INSERT seulement si une ligne a été modifiée."]), 10)
S.exercise(3, "Annuler une commande", "<p>Écrivez la transaction qui annule la commande 5 et remet ses pièces en stock. L’exécuter deux fois ne doit pas rendre le stock deux fois.</p>", sql("""
WITH annulee AS (
  UPDATE commandes SET statut = 'annulée'
  WHERE id = 5 AND statut IN ('en attente', 'payée') RETURNING id
)
UPDATE produits p SET stock = p.stock + l.quantite
FROM lignes_commande l JOIN annulee a ON a.id = l.commande_id
WHERE p.id = l.produit_id;

WITH annulee AS (
  UPDATE commandes SET statut = 'annulée'
  WHERE id = 5 AND statut IN ('en attente', 'payée') RETURNING id
)
UPDATE produits p SET stock = p.stock + l.quantite
FROM lignes_commande l JOIN annulee a ON a.id = l.commande_id
WHERE p.id = l.produit_id;
""", "annuler.sql", size="xs") + co("key", "Une opération que l’on peut répéter", "Le statut sert de garde : la seconde fois, aucune commande ne change, donc aucun stock ne bouge. Et une seule instruction est déjà une transaction."), 12)
S.section("Projet Souqly · étape 6", project("Rendez l’achat fiable.", ["Écrivez la transaction complète d’une commande à deux produits.", "Provoquez un échec au milieu et vérifiez qu’il ne reste rien.", "Ouvrez deux terminaux psql et vendez la dernière pièce depuis les deux.", "Notez dans le README ce que voit le second client."],
    "avec deux terminaux, une seule vente aboutit, à chaque essai."), tag="Projet")
S.section("L’essentiel", ul(["Des écritures liées vont dans une même transaction.", "Lire puis écrire est dangereux ; une seule instruction avec sa condition est sûre.", "Un numéro de version protège les formulaires.", "Transactions courtes, verrous toujours dans le même ordre."]), tag="Résumé")

QUIZ = [
    ("Que fait ROLLBACK ?", ["Il valide la transaction", "Il annule toutes les écritures de la transaction", "Il annule seulement la dernière instruction", "Il redémarre la base"], 1, "La base revient à l’état d’avant BEGIN."),
    ("Que garantit l’atomicité ?", ["La vitesse", "Que toutes les écritures ont lieu, ou aucune", "Que les données sont chiffrées", "Qu’une seule personne est connectée"], 1, "C’est le « tout ou rien » de la transaction."),
    ("Comment décrémenter un stock sans risque ?", ["Lire, calculer en JavaScript, écrire", "UPDATE … SET stock = stock - 1 WHERE id = … AND stock >= 1", "SELECT stock, vérifier dans le code, puis UPDATE avec la nouvelle valeur", "Attendre une seconde"], 1, "Le test et l’écriture se font dans la même instruction, sur la ligne à jour."),
    ("À quoi sert une colonne version ?", ["À garder l’historique complet", "À détecter qu’une ligne a changé depuis sa lecture", "À retrouver l’ancienne valeur d’une ligne modifiée", "À remplacer la clé primaire"], 1, "Si la version ne correspond plus, l’UPDATE touche 0 ligne et l’application prévient l’utilisateur."),
    ("Pourquoi ne pas appeler le service de paiement pendant une transaction ouverte ?", ["Un ROLLBACK annulerait aussi le paiement chez la banque", "Les verrous resteraient pris pendant toute la réponse", "Le paiement serait gratuit", "La connexion serait chiffrée deux fois"], 1, "Un appel réseau peut durer des secondes ; les autres clients attendraient la ligne verrouillée."),
    ("Comment réduire les interblocages ?", ["Verrouiller toujours dans le même ordre", "Ajouter de la mémoire", "Supprimer les clés étrangères", "Utiliser OFFSET"], 0, "Si tout le monde prend les verrous dans le même ordre, aucun cycle d’attente ne peut se former."),
]
