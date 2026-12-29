"""Bases de données · 5 : du besoin au schéma, normalisation."""
from wk import *

S = Session("bases-de-donnees-sql", "c05-concevoir-un-schema", "Concevoir un schéma",
            "Partir du besoin, dessiner entités et cardinalités, passer aux tables et normaliser", part="Concevoir et exploiter")

S.section("Un mauvais schéma coûte cher longtemps",
    lead("Voici la première version de Souqly, tenue dans un tableur.")
    + tbl(["commande", "client", "email", "produits", "artisan", "ville_artisan"], [["1", "Nadia", "nadia@example.com", "2 tajines, 4 bols", "Amina", "Fès"], ["3", "Nadia", "nadia@exemple.com", "tapis", "Khadija", "Taroudant"], ["6", "Omar", "omar@example.com", "tajine", "Amina", "Fes"]])
    + tbl(["Anomalie", "Ici"], [["Modification", "Nadia a deux emails : lequel est juste ?"], ["Insertion", "impossible d’ajouter un artisan qui n’a rien vendu"], ["Suppression", "effacer la commande 3 fait disparaître Khadija"], ["Recherche", "combien de tajines vendus ? Il faut relire du texte"]])
    + goals(["trouver les entités et les relations d’un besoin ;", "dessiner un schéma avec ses cardinalités ;", "le traduire en tables ;", "vérifier les trois premières formes normales."]))

S.chapter("Du besoin au dessin", "Entités, attributs, relations")
S.section("Lire le besoin",
    qbox("Un <b>artisan</b> propose des <b>produits</b>. Un <b>client</b> passe des <b>commandes</b> qui contiennent un ou plusieurs produits. Il peut laisser un <b>avis</b>, noté de 1 à 5, sur un produit qu’il a acheté.")
    + tbl(["Dans la phrase", "Devient", "Exemple"], [["un nom important", "une entité", "artisan, produit, client, commande"], ["un détail de ce nom", "un attribut", "la ville, le prix, la date"], ["un verbe entre deux noms", "une relation", "propose, passe, contient"], ["« un », « plusieurs », « peut »", "une cardinalité", "0, 1 ou n"]])
    + co("tip", "Le test de l’entité", "Peut-on en citer plusieurs exemples, et les distinguer les uns des autres ? « Amina » et « Youssef » : oui, artisan est une entité. « Prix » : non, c’est un attribut."))
S.section("Les cardinalités",
    tbl(["Relation", "D’un côté", "De l’autre"], [["artisan propose produit", "un artisan : 0 à n produits", "un produit : exactement 1 artisan"], ["client passe commande", "un client : 0 à n commandes", "une commande : exactement 1 client"], ["commande contient produit", "une commande : 1 à n produits", "un produit : 0 à n commandes"], ["client note produit", "un client : 0 à n produits", "un produit : 0 à n avis"]], steps=[1, 2, 3, 4])
    + co("key", "Deux questions par relation", "Combien au minimum ? Combien au maximum ? Posez-les dans les deux sens, à la personne qui connaît le métier."), tag="Animé")
S.section("Dessiner avec du texte", code("""
erDiagram
  ARTISANS  ||--o{ PRODUITS        : propose
  CLIENTS   ||--o{ COMMANDES       : passe
  COMMANDES ||--|{ LIGNES_COMMANDE : contient
  PRODUITS  ||--o{ LIGNES_COMMANDE : apparait_dans
  CLIENTS   ||--o{ AVIS            : ecrit
  PRODUITS  ||--o{ AVIS            : recoit
""", "schema.mmd (Mermaid)", lang="text") + tbl(["Signe", "Se lit"], [["<code>||</code>", "exactement un"], ["<code>o{</code>", "zéro ou plusieurs"], ["<code>|{</code>", "un ou plusieurs"], ["<code>o|</code>", "zéro ou un"]]) + co("tip", "Dans le README", "GitHub dessine ce bloc Mermaid. Le schéma vit avec le code, et ses changements se relisent dans une pull request."))

S.chapter("Du dessin aux tables", "Trois règles suffisent presque toujours")
S.section("Les règles de passage", tbl(["Relation", "Traduction", "Exemple"], [["un à plusieurs", "clé étrangère du côté « plusieurs »", "<code>produits.artisan_id</code>"], ["plusieurs à plusieurs", "une table de liaison, avec les deux clés", "<code>lignes_commande</code>"], ["un à un", "clé étrangère avec <code>UNIQUE</code>", "<code>boutiques.artisan_id UNIQUE</code>"]])
    + tbl(["Minimum", "Contrainte"], [["0 (facultatif)", "la clé étrangère accepte NULL"], ["1 (obligatoire)", "<code>NOT NULL</code>"]])
    + co("warn", "Ce que le schéma ne garantit pas", "« Une commande contient au moins un produit » ne s’exprime pas avec une simple contrainte. L’application crée la commande et ses lignes dans une même transaction : chapitre 6."))
S.section("Choisir la clé primaire", tbl(["Choix", "Avantage", "Limite"], [["entier généré", "court, rapide, facile à lire", "se devine : <code>/commandes/1042</code>"], ["UUID", "se crée partout, ne se devine pas", "plus long"], ["donnée du métier (email)", "aucune colonne en plus", "peut changer, et il faut alors tout modifier"]])
    + sql("SELECT length(gen_random_uuid()::text) AS longueur, gen_random_uuid() <> gen_random_uuid() AS differents;", "uuid.sql")
    + co("key", "Notre choix", "Un entier généré comme clé, et <code>UNIQUE</code> sur l’email. Un identifiant qui se devine n’est pas une faille si l’API vérifie les droits ; il l’est si elle ne le fait pas."))

S.chapter("Normaliser", "Chaque information à un seul endroit")
S.section("Les trois premières formes normales", tbl(["Forme", "Règle", "Question à se poser"], [["1ʳᵉ", "une seule valeur par case", "y a-t-il une liste dans une case ?"], ["2ᵉ", "chaque colonne dépend de toute la clé", "avec une clé double, une colonne ne dépend-elle que d’une moitié ?"], ["3ᵉ", "aucune colonne ne dépend d’une autre colonne ordinaire", "si je connais cette colonne, est-ce que j’en déduis une autre ?"]])
    + co("tip", "Une phrase pour s’en souvenir", "Chaque colonne dépend de la clé, de toute la clé, et de rien d’autre que la clé."))
S.section("Normaliser pas à pas",
    tbl(["commande_id", "produit_id", "quantite", "nom_produit", "artisan", "ville_artisan"], [["1", "1", "2", "Tajine émaillé", "Amina", "Fès"], ["1", "2", "4", "Bol bleu de Fès", "Amina", "Fès"], ["2", "3", "1", "Sac en cuir", "Youssef", "Marrakech"]])
    + corr(["Clé : (commande_id, produit_id). Une valeur par case : la 1ʳᵉ forme est respectée.", "<code>nom_produit</code> et <code>artisan</code> dépendent de <code>produit_id</code> seul : ils partent dans <b>produits</b>. C’est la 2ᵉ forme.", "Dans produits, <code>ville_artisan</code> dépend de l’artisan, pas du produit : elle part dans <b>artisans</b>. C’est la 3ᵉ forme."], "lignes_commande (commande_id, produit_id, quantite), produits, artisans"), tag="Animé")
S.section("Copier une donnée, quand c’est voulu", tbl(["Copie", "Bonne raison"], [["<code>prix_unitaire</code> dans la ligne de commande", "ce n’est pas une copie : c’est le prix <b>de ce jour-là</b>"], ["l’adresse de livraison dans la commande", "le client peut déménager ensuite"], ["la note moyenne dans le produit", "une lecture très fréquente, recalculée à chaque avis"]])
    + co("key", "Normaliser d’abord", "On copie seulement pour garder l’histoire, ou parce qu’une mesure montre un problème de vitesse. Dans ce second cas, on écrit aussi qui met la copie à jour."))
S.section("Quand un champ JSON est raisonnable", sql("""
CREATE TABLE fiches (produit_id integer PRIMARY KEY, details jsonb NOT NULL);
INSERT INTO fiches VALUES
  (1, '{"diametre_cm": 28, "four": true}'),
  (5, '{"largeur_cm": 170, "longueur_cm": 240, "matiere": "laine"}');

SELECT produit_id, details->>'matiere' AS matiere, (details->>'largeur_cm')::int AS largeur
FROM fiches WHERE details @> '{"matiere": "laine"}';
""", "json.sql", base=False) + cols(co("ex", "Oui", "Des caractéristiques différentes pour chaque type de produit."), co("warn", "Non", "Le prix, le stock ou l’artisan : ils ont besoin de types, de contraintes et de jointures.")))

S.vote("Quelle forme normale ?", "Table employes (id, nom, service_id, nom_du_service). Quel est le problème ?", ["1ʳᵉ forme : une liste dans une case", "2ᵉ forme : une partie de la clé", "3ᵉ forme : nom_du_service dépend de service_id", "Aucun"], "C", "La clé est id. Mais connaître service_id suffit pour connaître nom_du_service : il doit aller dans une table services.")
S.exercise(1, "Un cabinet médical", "<p>Des patients prennent rendez-vous avec des médecins. Un médecin a une ou plusieurs spécialités. Un rendez-vous a une date, une durée et un motif. Donnez les tables et leurs clés.</p>",
    corr(["Entités : patients, medecins, specialites, rendez_vous", "Médecin et spécialité : plusieurs à plusieurs, donc <code>medecins_specialites (medecin_id, specialite_id)</code>", "<code>rendez_vous (id, patient_id NOT NULL, medecin_id NOT NULL, debut timestamptz, duree_min, motif)</code>", "Pour refuser deux rendez-vous au même moment : <code>UNIQUE (medecin_id, debut)</code>, ou une contrainte d’exclusion si les durées varient"], "cinq tables"), 12)
S.exercise(2, "Réparer un schéma", "<p>Trouvez au moins quatre défauts.</p>" + code("""
CREATE TABLE commande (
  numero      text,
  client      text,
  email       text,
  produit1    text,
  produit2    text,
  produit3    text,
  total       real,
  date        text,
  livree      text      -- 'oui', 'Oui', 'non'
);
""", "a_reparer.sql", lang="sql"), corr(["Pas de clé primaire.", "<code>produit1, produit2, produit3</code> : une liste déguisée. Que faire d’un quatrième produit ? Il faut une table de lignes.", "Le client est recopié dans chaque commande : table clients et clé étrangère.", "<code>real</code> pour de l’argent : <code>numeric(10,2)</code>.", "Date en texte : ni tri, ni calcul. <code>timestamptz</code>.", "Oui et non en texte : <code>boolean</code>, ou un statut limité par <code>CHECK</code>."]), 8)
S.exercise(3, "Ajouter les favoris et les tailles", "<p>Un client peut mettre un produit en favori. Certains produits existent en plusieurs tailles, chacune avec son stock et son prix. Que faut-il ajouter ou déplacer ?</p>", sql("""
CREATE TABLE favoris (
  client_id  integer NOT NULL REFERENCES clients(id)  ON DELETE CASCADE,
  produit_id integer NOT NULL REFERENCES produits(id) ON DELETE CASCADE,
  ajoute_le  timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (client_id, produit_id)
);
CREATE TABLE variantes (
  id         integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  produit_id integer NOT NULL REFERENCES produits(id) ON DELETE CASCADE,
  taille     text NOT NULL,
  prix       numeric(10,2) NOT NULL CHECK (prix > 0),
  stock      integer NOT NULL DEFAULT 0 CHECK (stock >= 0),
  UNIQUE (produit_id, taille)
);
""", "evolution.sql", out=False) + co("key", "Ce qui se déplace", "Le prix et le stock quittent <code>produits</code>, et la ligne de commande vise désormais une <b>variante</b>. Un produit sans taille a une seule variante, « unique » : le code n’a qu’un seul cas à traiter."), 12)
S.section("Projet Souqly · étape 5", project("Relisez votre schéma avec un regard de concepteur.", ["Écrivez le besoin en cinq phrases, avec les minimums et les maximums.", "Dessinez le schéma en Mermaid dans le README.", "Vérifiez les trois formes normales, table par table.", "Ajoutez commandes, lignes_commande et avis."],
    "une autre personne comprend votre base en lisant seulement le dessin."), tag="Projet")
S.section("L’essentiel", ul(["Le besoin d’abord : noms, verbes, minimums et maximums.", "Plusieurs à plusieurs : toujours une table de liaison.", "Chaque information à un seul endroit.", "On recopie une donnée pour garder l’histoire, ou après avoir mesuré."]), tag="Résumé")

QUIZ = [
    ("Comment traduire une relation plusieurs à plusieurs ?", ["Une clé étrangère de chaque côté", "Une table de liaison avec les deux clés", "Une colonne avec une liste", "Une seule grande table"], 1, "Chaque ligne de la table de liaison représente un couple, et peut porter une quantité ou une date."),
    ("Que contrôle la première forme normale ?", ["Une seule valeur par case", "La présence d’index", "Le nombre de tables", "Les droits d’accès"], 0, "Une liste dans une case empêche de filtrer, de compter et de contrôler proprement."),
    ("produits (id, nom, artisan_id, ville_artisan) : quel est le défaut ?", ["Il manque un prix", "ville_artisan dépend de artisan_id, pas de la clé", "artisan_id devrait faire partie de la clé primaire", "Aucun"], 1, "C’est une violation de la troisième forme normale : la ville appartient à la table artisans."),
    ("Une commande a exactement un client. Quelle contrainte ?", ["client_id sans contrainte", "client_id NOT NULL REFERENCES clients(id)", "client_id UNIQUE REFERENCES clients(id)", "Une table de liaison"], 1, "Le minimum de 1 donne NOT NULL ; UNIQUE limiterait chaque client à une seule commande."),
    ("Pourquoi recopier l’adresse de livraison dans la commande ?", ["Pour que le client puisse la modifier plus tard", "Pour garder l’adresse utilisée ce jour-là", "Parce que c’est obligatoire", "Pour gagner de la place"], 1, "L’adresse du client peut changer ; celle de la commande est un fait passé."),
    ("Quel usage de jsonb est raisonnable ?", ["Le prix et le stock", "Des caractéristiques variables selon le type de produit", "Les identifiants des commandes", "Toutes les données, pour éviter de concevoir un schéma"], 1, "Ce qui est commun et contrôlé mérite une vraie colonne ; ce qui varie d’un produit à l’autre peut aller dans jsonb."),
]
