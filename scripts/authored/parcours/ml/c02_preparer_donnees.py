"""ML pratique · 2 : préparer les données."""
from pk import *

S = Session("machine-learning-pratique", "c02-preparer-les-donnees", "Préparer les données sans fuite",
            "Explorer, traiter les valeurs manquantes et les catégories, mettre à l’échelle, et tout enfermer dans un pipeline", part="Bien démarrer")

S.section("Les données d’abord",
    lead("Les bibliothèques entraînent un modèle en une ligne. Le vrai travail est de lui donner des données justes, préparées de la même façon à l’entraînement et en service.")
    + goals(["repérer les problèmes d’un tableau avant de modéliser ;", "traiter valeurs manquantes, catégories et échelles ;", "reconnaître une fuite de données ;", "écrire un pipeline scikit-learn complet."]))

S.chapter("Explorer avant de transformer", "Dix minutes d’exploration évitent des jours d’erreur")
S.section("La liste de contrôle",
    tbl(["Vérifier", "Question", "Problème typique"], [["Taille et types", "combien de lignes, quels types ?", "des nombres lus comme du texte"], ["Doublons", "un client apparaît-il deux fois ?", "le même exemple à l’entraînement et au test"], ["Valeurs manquantes", "combien, et pourquoi ?", "−999 ou 0 utilisés comme code"], ["Valeurs extrêmes", "possibles ou erronées ?", "un âge de 230 ans"], ["Cible", "quelle répartition ?", "un événement très rare"], ["Temps", "de quand datent les lignes ?", "une règle qui a changé en cours d’année"]])
    + co("key", "Séparer d’abord", "Mettez le jeu de test de côté <b>avant</b> l’exploration détaillée. Sinon, vos choix s’adaptent à lui sans que vous le remarquiez."))
S.section("Pourquoi une valeur manque",
    cols(co("def", "Au hasard", "Un capteur a perdu quelques mesures. Remplacer par la médiane est raisonnable."), co("def", "Pour une raison", "Les clients aisés ne déclarent pas leur revenu. L’absence est une information : ajoutez une colonne « valeur manquante »."))
    + tbl(["Méthode", "Avantage", "Limite"], [["Supprimer les lignes", "simple", "perd des données, peut créer un biais"], ["Médiane ou mode", "robuste, rapide", "réduit la variance de la colonne"], ["Indicateur de manque", "garde l’information", "ajoute une colonne"], ["Modèle qui les accepte", "rien à remplacer", "certains arbres boostés seulement"]]))

S.chapter("Transformer les variables", "Donner à l’algorithme une forme qu’il sait lire")
S.section("Les catégories",
    cols(stack(tbl(["ville", "Tanger", "Fès", "Oujda"], [["Fès", "0", "1", "0"], ["Tanger", "1", "0", "0"], ["Oujda", "0", "0", "1"]]), caption("Encodage one-hot : une colonne par valeur.")),
         stack(co("def", "Sans ordre", "Ville, opérateur : <b>one-hot</b>."), co("def", "Avec un ordre", "Faible &lt; moyen &lt; élevé : <b>0, 1, 2</b>.")))
    + co("warn", "L’erreur classique", "Coder Tanger = 1, Fès = 2, Oujda = 3 fait croire à un modèle linéaire que Oujda vaut trois fois Tanger.")
    + co("tip", "Beaucoup de valeurs différentes", "Avec des milliers de codes postaux, regroupez les valeurs rares ou utilisez un encodage par la cible, calculé en validation croisée."))
S.section("Mettre à l’échelle",
    cols(stack(co("def", "Standardiser", "Moyenne 0, écart-type 1."), eqm(r"z = \frac{x - \mu}{\sigma}")), stack(co("def", "Ramener entre 0 et 1", "Sensible aux valeurs extrêmes."), eqm(r"x' = \frac{x - \min}{\max - \min}")))
    + tbl(["Algorithme", "Mise à l’échelle"], [["k plus proches voisins, SVM, k-means, ACP", "indispensable"], ["Régression régularisée, réseaux de neurones", "indispensable en pratique"], ["Arbres, forêts, boosting", "inutile"]]))
S.section("Créer des variables utiles",
    tbl(["Donnée brute", "Variable créée", "Pourquoi"], [["date de naissance", "âge au moment de la prédiction", "plus direct"], ["heure de la visite", "sinus et cosinus de l’heure", "23 h et 0 h deviennent voisines"], ["montant et revenu", "montant / revenu", "un effort relatif"], ["historique d’achats", "nombre d’achats sur 30 jours", "un comportement récent"], ["prix très étalés", "ln(1 + prix)", "réduit l’effet des extrêmes"]])
    + co("key", "La meilleure source d’idées", "Demandez à une personne du métier ce qu’elle regarde pour décider."))

S.chapter("Éviter les fuites de données", "Un score trop beau est souvent faux")
S.section("Qu’est-ce qu’une fuite ?",
    co("def", "Fuite de données", "Le modèle utilise, à l’entraînement, une information qu’il n’aura pas au moment de prédire, ou qui vient du jeu de test.")
    + tbl(["Forme", "Exemple"], [["Variable du futur", "le motif de résiliation"], ["Préparation avant la séparation", "sélectionner les variables sur toutes les données"], ["Même personne des deux côtés", "deux radios d’un patient, une par jeu"], ["Futur dans le passé", "un mélange aléatoire de données temporelles"]]))
S.section("Une fuite, en direct",
    lead("Voici des variables <b>tirées au hasard</b>, sans aucun lien avec la cible. Un modèle honnête doit obtenir environ 0,50.")
    + demo('''
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline

y = np.repeat([0, 1], 50)              # une cible sans lien avec X
faux, juste = [], []
for graine in range(20):               # 20 tirages, pour ne pas dépendre d'un seul
    X = np.random.default_rng(graine).normal(size=(100, 5000))      # du bruit

    # Faux : on choisit les 20 "meilleures" variables avec toutes les données
    X20 = SelectKBest(f_classif, k=20).fit_transform(X, y)
    faux.append(cross_val_score(LogisticRegression(), X20, y, cv=5).mean())

    # Juste : la sélection est refaite à l'intérieur de chaque pli
    m = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression())
    juste.append(cross_val_score(m, X, y, cv=5).mean())

print("avec fuite :", np.mean(faux).round(2))
print("sans fuite :", np.mean(juste).round(2))
''', "fuite.py") + co("warn", "Le modèle n’a rien appris", "La sélection avait vu les réponses du jeu de validation. Le bon score venait d’elle, pas du modèle."))

S.chapter("Le pipeline", "Une seule recette pour l’entraînement, la validation et la mise en service")
S.section("Un pipeline complet", demo('''
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

rng = np.random.default_rng(3)
n = 2000
df = pd.DataFrame({"anciennete": rng.exponential(24, n), "facture": rng.normal(200, 60, n),
                   "formule": rng.choice(["mobile", "fibre", "duo"], n)})
risque = 0.5 - 0.06 * df.anciennete + 0.006 * (df.facture - 200) + 0.9 * (df.formule == "mobile")
y = rng.random(n) < 1 / (1 + np.exp(-risque))
df.loc[rng.random(n) < 0.1, "facture"] = np.nan          # 10 % de valeurs manquantes

nombres = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler())
prep = ColumnTransformer([("num", nombres, ["anciennete", "facture"]),
                          ("cat", OneHotEncoder(handle_unknown="ignore"), ["formule"])])
modele = make_pipeline(prep, LogisticRegression())

auc = cross_val_score(modele, df, y, cv=5, scoring="roc_auc")
print("AUC :", auc.mean().round(3), "±", auc.std().round(3))
modele.fit(df, y)
client = pd.DataFrame({"anciennete": [2], "facture": [np.nan], "formule": ["satellite"]})
print("risque d'un nouveau client :", modele.predict_proba(client)[0, 1].round(2))
''', "pipeline.py", size="xs")
    + co("key", "Ce que le pipeline garantit", "La médiane, l’échelle et les catégories sont apprises <b>sur les plis d’entraînement seulement</b>, puis appliquées telles quelles. Une facture absente et une formule jamais vue ne font pas échouer la prédiction."))
S.vote("Chercher la fuite", "Quelle étape peut être faite sur toutes les données avant de séparer entraînement et test ?", ["Calculer la moyenne pour standardiser", "Sélectionner les variables les plus corrélées à la cible", "Supprimer les lignes exactement dupliquées", "Encoder les villes par la moyenne de la cible"], "C", "Retirer les doublons n’apprend aucun paramètre et évite même qu’un exemple se trouve des deux côtés. Les autres étapes utilisent des informations du test.")
S.exercise(1, "Choisir la préparation", "<p>Proposez un traitement pour : (a) niveau d’études, (b) couleur préférée, (c) revenu avec 25 % de valeurs manquantes, (d) heure d’appel, pour une régression logistique.</p>",
    corr(["(a) ordinal : 0, 1, 2… (ou one-hot si les écarts ne sont pas réguliers)", "(b) one-hot", "(c) logarithme, médiane et indicateur de valeur manquante, puis standardisation", "(d) sinus et cosinus de 2π × heure / 24"], "chaque type de variable a sa branche dans le ColumnTransformer"), 8)
S.exercise(2, "Corriger un code", "<p>Quel est le problème, et comment le corriger ?</p>" + code('''
X = StandardScaler().fit_transform(X)
Xa, Xt, ya, yt = train_test_split(X, y)
modele = SVC().fit(Xa, ya)
print(modele.score(Xt, yt))
''', "a_corriger.py"), corr(["La moyenne et l’écart-type sont calculés avec le jeu de test : c’est une fuite.", "On sépare d’abord, puis on met la standardisation dans le modèle."], animate=True) + code('''
Xa, Xt, ya, yt = train_test_split(X, y, stratify=y, random_state=0)
modele = make_pipeline(StandardScaler(), SVC()).fit(Xa, ya)
print(modele.score(Xt, yt))
''', "corrige.py"), 6)
S.exercise(3, "Reconnaître une fuite dans une table", "<p>Une banque prédit les défauts de paiement au moment de la demande de crédit. Voici la corrélation de chaque colonne avec la cible. Laquelle est suspecte, et que vérifier ?</p>", demo('''
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
n = 2000
revenu = rng.normal(9000, 2500, n)
defaut = rng.random(n) < 1 / (1 + np.exp((revenu - 5000) / 1500))
df = pd.DataFrame({
    "revenu": revenu,
    "anciennete": rng.integers(0, 20, n),
    "nb_relances": rng.poisson(np.where(defaut, 4, 0.1)),        # relances envoyées après un retard
    "defaut": defaut.astype(int),
})
print(df.corr()["defaut"].drop("defaut").round(2))
print()
print(df.groupby("defaut")["nb_relances"].mean().round(2))
''', "suspecte.py", size="sm")
    + co("key", "À retenir", "<code>nb_relances</code> prédit trop bien. Les relances partent <b>après</b> un retard : au moment de la demande, elles n’existent pas. La question à poser pour chaque colonne : « cette valeur était-elle connue à cet instant ? »"), 10)
S.section("Projet · étape 2", project("Préparez vos données dans un pipeline.", ['Remplissez la liste de contrôle du chapitre pour vos colonnes.', 'Supprimez toute colonne inconnue au moment de la prédiction, et notez pourquoi.', 'Écrivez un <code>ColumnTransformer</code> pour les nombres et les catégories.', 'Créez deux variables qui ont un sens dans votre métier.'],
    "votre pipeline accepte une ligne avec une valeur manquante et une catégorie jamais vue."), tag="Projet")
S.section("L’essentiel", ul(["Séparer le test d’abord, explorer ensuite.", "Une valeur manquante peut être une information.", "Tout ce qui apprend un paramètre va dans le pipeline.", "Un score trop beau se vérifie avant de se fêter."]), tag="Résumé")

QUIZ = [
    ("Comment encoder la variable « ville » pour une régression logistique ?", ["1, 2, 3 selon l’ordre alphabétique", "One-hot", "La longueur du nom", "On la supprime toujours"], 1, "Il n’y a pas d’ordre entre les villes : une colonne par valeur évite d’en inventer un."),
    ("Quel algorithme n’a pas besoin de mise à l’échelle ?", ["k plus proches voisins", "SVM à noyau", "Forêt aléatoire", "k-means"], 2, "Un arbre compare une variable à un seuil : l’unité ne change pas l’ordre des valeurs."),
    ("Pourquoi placer l’imputation dans le pipeline ?", ["Pour que la médiane tienne compte de toutes les lignes, y compris celles du test", "Pour que la médiane soit apprise seulement sur les données d’entraînement de chaque pli", "Pour éviter d’utiliser pandas", "Parce que la médiane dépend de la cible"], 1, "Calculée sur toutes les données, elle ferait passer de l’information du test vers l’entraînement."),
    ("Un modèle obtient 0,99 d’AUC sur un problème réputé difficile. Que faire d’abord ?", ["Le mettre en service", "Chercher une fuite de données", "Ajouter des variables", "Augmenter la taille du modèle"], 1, "Une variable du futur ou un doublon entre les jeux est l’explication la plus fréquente."),
    ("Les revenus élevés sont plus souvent non déclarés. Quel traitement garde cette information ?", ["Supprimer les lignes concernées", "Remplacer par 0", "Médiane et colonne « valeur manquante »", "Ignorer le problème"], 2, "L’indicateur permet au modèle d’utiliser le fait que la valeur manque."),
]
