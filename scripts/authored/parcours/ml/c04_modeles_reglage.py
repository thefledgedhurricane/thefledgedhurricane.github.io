"""ML pratique · 4 : modèles tabulaires et réglage."""
import math

from pk import *

S = Session("machine-learning-pratique", "c04-modeles-et-reglage", "Choisir et régler un modèle",
            "Comparer quelques familles de modèles sur données tabulaires, comprendre leurs hyperparamètres et chercher efficacement", part="Entraîner et choisir")

S.section("Peu de modèles, bien comparés",
    lead("Pour des données en tableau, trois familles suffisent le plus souvent : un modèle linéaire, une forêt aléatoire et un gradient boosting.")
    + tbl(["Modèle", "Points forts", "Points faibles"], [["Linéaire régularisé", "rapide, lisible, solide avec peu de données", "ne voit pas seul les interactions"], ["Forêt aléatoire", "peu de réglages, robuste", "gros, extrapole mal"], ["Gradient boosting", "souvent très bon sur les tableaux", "plus de réglages, sur-apprend si l’on insiste"]])
    + goals(["distinguer paramètre et hyperparamètre ;", "expliquer comment le boosting corrige ses erreurs ;", "utiliser l’arrêt anticipé ;", "choisir entre grille, recherche aléatoire et recherche bayésienne."]))

S.chapter("Le gradient boosting pas à pas", "Chaque petit arbre corrige ce que les précédents ont manqué")
S.section("Un calcul à la main",
    lead("On prédit le prix (en milliers de DH) de trois appartements de 50, 80 et 120 m² : 400, 700 et 1 000. Le taux d’apprentissage vaut 0,5.")
    + corr(["Départ : la moyenne, (400 + 700 + 1 000) / 3 = 700.", "Résidus : −300 ; 0 ; +300.", "Premier arbre, question « surface &lt; 65 ? » : à gauche −300 ; à droite (0 + 300) / 2 = 150.",
            "Mise à jour avec 0,5 : 700 − 150 = 550 ; 700 + 75 = 775 ; 775.", "Nouveaux résidus : −150 ; −75 ; +225. L’arbre suivant apprend ces résidus-là."],
           "l’erreur quadratique moyenne passe de 60 000 à 26 250")
    + eqm(r"F_m(x) = F_{m - 1}(x) + \eta \, h_m(x)")
    + co("key", "Pourquoi « gradient » ?", "Pour l’erreur quadratique, le résidu est l’opposé du gradient (à un facteur près). Le boosting est une descente de gradient dont chaque pas est un arbre."), tag="Exécution pas à pas")

def boost():
    xs = [i / 24 for i in range(25)]
    rng = Rng(5)
    ys = [math.sin(5 * x) + rng.gauss(0, .15) for x in xs]
    F, snaps = [sum(ys) / 25] * 25, {}
    for m in range(1, 41):
        r = [y - f for y, f in zip(ys, F)]
        best = None
        for k in range(1, 25):
            a, b = sum(r[:k]) / k, sum(r[k:]) / (25 - k)
            sse = sum((v - a) ** 2 for v in r[:k]) + sum((v - b) ** 2 for v in r[k:])
            if best is None or sse < best[0]:
                best = (sse, k, a, b)
        _, k, a, b = best
        F = [f + .5 * (a if i < k else b) for i, f in enumerate(F)]
        snaps[m] = list(F)
    p = Plot(0, 1, -1.5, 1.5, w=460, h=300, label="Boosting de petits arbres")
    p.axes([0, .5, 1], [-1, 0, 1]).dots(list(zip(xs, ys)), STEEL, 5)
    for i, m in enumerate((1, 5, 40), 1):
        pts = []
        for j, x in enumerate(xs):
            pts += [(x - 1 / 48, snaps[m][j]), (x + 1 / 48, snaps[m][j])]
        p.line(pts, RED, 3, step=i, until=i + 1 if i < 3 else None)
        p.text(.62, 1.3, f"{m} arbre{'s' if m > 1 else ''}", fill=RED, step=i, until=i + 1 if i < 3 else None, weight=600)
    return p.svg()

S.section("Voir la correction progressive", cols(stack(boost(), caption("Chaque arbre n’a qu’une seule question. Leur somme suit peu à peu la courbe.")),
    tbl(["Hyperparamètre", "Effet"], [["nombre d’arbres", "plus : meilleur ajustement, puis sur-apprentissage"], ["taux d’apprentissage", "plus petit : plus d’arbres nécessaires, souvent meilleur"], ["taille des arbres", "plus grands : interactions plus complexes"], ["exemples minimum par feuille", "plus grand : modèle plus lisse"]])), tag="Animé")

S.chapter("Régler sans se perdre", "Chercher où c’est utile, s’arrêter à temps")
S.section("Paramètres et hyperparamètres",
    cols(co("def", "Paramètre", "Appris par l’algorithme : poids, seuils des arbres."), co("def", "Hyperparamètre", "Fixé avant l’entraînement : profondeur, taux d’apprentissage, régularisation."))
    + tbl(["Recherche", "Principe", "Quand"], [["Grille", "toutes les combinaisons", "un ou deux hyperparamètres"], ["Aléatoire", "des combinaisons tirées au sort", "trois ou plus : le bon choix par défaut"], ["Bayésienne", "les essais passés guident les suivants", "entraînements longs"]])
    + co("key", "Pourquoi l’aléatoire bat souvent la grille", "Peu d’hyperparamètres comptent vraiment. Avec 9 essais, une grille 3 × 3 ne teste que 3 valeurs de chacun ; le tirage aléatoire en teste 9.")
    + co("tip", "Échelle logarithmique", "Pour un taux d’apprentissage ou une régularisation, cherchez 0,001 ; 0,01 ; 0,1, pas 0,1 ; 0,2 ; 0,3."))
S.section("Comparer et régler avec scikit-learn", demo('''
import numpy as np
from scipy.stats import loguniform, randint
from sklearn.datasets import fetch_openml, load_breast_cancer, make_classification
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RandomizedSearchCV, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = make_classification(4000, 20, n_informative=8, n_clusters_per_class=4,
                           flip_y=0.05, random_state=1)
Xa, Xt, ya, yt = train_test_split(X, y, stratify=y, random_state=0)

candidats = {"logistique": make_pipeline(StandardScaler(), LogisticRegression()),
             "forêt": RandomForestClassifier(200, random_state=0, n_jobs=2),
             "boosting": HistGradientBoostingClassifier(random_state=0)}
for nom, m in candidats.items():
    s = cross_val_score(m, Xa, ya, cv=5, scoring="roc_auc")
    print(f"{nom:11s} AUC {s.mean():.3f} ± {s.std():.3f}")

rech = RandomizedSearchCV(
    HistGradientBoostingClassifier(early_stopping=True, max_iter=500, random_state=0),
    {"learning_rate": loguniform(0.02, 0.3), "max_leaf_nodes": randint(7, 63),
     "min_samples_leaf": randint(5, 60), "l2_regularization": loguniform(1e-3, 10)},
    n_iter=12, cv=3, scoring="roc_auc", random_state=0).fit(Xa, ya)
from sklearn.metrics import roc_auc_score
defaut = candidats["boosting"].fit(Xa, ya)
print("test, boosting par défaut :", round(roc_auc_score(yt, defaut.predict_proba(Xt)[:, 1]), 3))
print("test, boosting réglé      :", round(rech.score(Xt, yt), 3))
'''.replace("fetch_openml, load_breast_cancer, make_classification", "make_classification"), "reglage.py", size="xs")
    + co("key", "Le réglage n’est pas magique", "Ici, passer du modèle linéaire au boosting change tout, alors que le réglage ne gagne rien de mesurable sur le test. C’est fréquent : de meilleures variables ou plus de données rapportent souvent davantage."))
S.section("L’arrêt anticipé",
    lead("On ajoute des arbres tant que l’erreur de validation baisse. Si elle ne s’améliore plus pendant un certain nombre d’étapes, la <b>patience</b>, on s’arrête.")
    + tbl(["Itérations", "50", "100", "150", "200", "250"], [["Erreur d’entraînement", "0,40", "0,30", "0,24", "0,19", "0,15"], ["Erreur de validation", "0,42", "0,35", "<b>0,33</b>", "0,34", "0,36"]])
    + co("ex", "Lecture", "Le meilleur modèle est celui de l’itération 150. Après, l’entraînement progresse encore, mais la validation se dégrade."))
S.vote("Le bon premier geste", "Vous disposez de 300 exemples et de 15 variables. Par quel modèle commencer ?", ["Un réseau de neurones profond", "Une régression logistique régularisée", "Un gradient boosting de 5 000 arbres", "Une moyenne de 50 modèles"], "B", "Avec peu de données, un modèle simple et régularisé est difficile à battre et sert de référence. On compare ensuite avec une forêt.")
S.exercise(1, "Coût d’une recherche", "<p>Une grille contient 4 taux, 5 profondeurs et 3 régularisations, en validation croisée à 5 plis. Combien d’entraînements ? Combien avec 20 tirages aléatoires ?</p>", corr(["Grille : 4 × 5 × 3 = 60 combinaisons, × 5 plis = 300", "Aléatoire : 20 × 5 = 100"], "300 contre 100, sans compter le réentraînement final"), 5)
S.exercise(2, "Un pas de boosting", "<p>Reprenez l’exemple des appartements après le premier arbre. Un second arbre demande « surface &lt; 100 ? ». Donnez les nouvelles prédictions avec un taux de 0,5.</p>",
    corr(["Résidus : −150 et −75 à gauche, +225 à droite.", "Valeurs des feuilles : gauche (−150 − 75) / 2 = −112,5 ; droite 225.", "Mise à jour : 550 − 56,25 = 493,75 ; 775 − 56,25 = 718,75 ; 775 + 112,5 = 887,5."], "493,75 ; 718,75 ; 887,5 : les prédictions se rapprochent de 400 ; 700 ; 1 000"), 10)
S.exercise(3, "Le boosting en dix lignes", "<p>Écrivez un gradient boosting pour la régression avec de petits arbres : à chaque tour, un arbre apprend l’erreur restante. Suivez l’erreur de test.</p>", demo('''
import numpy as np
from sklearn.datasets import make_friedman1
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor

X, y = make_friedman1(1000, noise=1.0, random_state=0)
Xa, Xt, ya, yt = train_test_split(X, y, random_state=0)
taux, prediction, test = 0.1, np.full(len(ya), ya.mean()), np.full(len(yt), ya.mean())

for tour in range(1, 301):
    arbre = DecisionTreeRegressor(max_depth=3, random_state=0).fit(Xa, ya - prediction)   # l'erreur restante
    prediction += taux * arbre.predict(Xa)
    test += taux * arbre.predict(Xt)
    if tour in (1, 10, 50, 100, 300):
        rmse = lambda a, b: np.sqrt(np.mean((a - b) ** 2))
        print(f"{tour:3d} arbres : entraînement {rmse(ya, prediction):.2f}   test {rmse(yt, test):.2f}")
''', "boosting.py", size="sm")
    + co("key", "À retenir", "L’erreur d’entraînement continue de baisser, l’erreur de test finit par ne plus suivre. Le bruit des données a un écart-type de 1 : aucun modèle ne peut faire mieux en test, en moyenne."), 15)
S.section("Projet · étape 4", project("Comparez peu de modèles, mais bien.", ['Essayez trois familles : linéaire, forêt, gradient boosting.', 'Même découpage, même mesure, plusieurs graines.', 'Réglez seulement le meilleur, par recherche aléatoire.', 'Notez chaque essai dans un tableau, même les mauvais.'],
    "votre tableau montre l’écart entre les modèles et sa variation d’un pli à l’autre."), tag="Projet")
S.section("L’essentiel", ul(["Trois familles : linéaire, forêt, boosting.", "Le boosting additionne de petits arbres qui corrigent les résidus.", "Recherche aléatoire, échelle logarithmique, arrêt anticipé.", "Les variables et les données comptent plus que le réglage fin."]), tag="Résumé")

QUIZ = [
    ("Lequel est un hyperparamètre ?", ["Le poids d’une variable", "Le seuil appris par un arbre", "La profondeur maximale d’un arbre", "La moyenne d’une feuille"], 2, "Elle est fixée avant l’entraînement ; les autres sont appris."),
    ("Que prédit chaque nouvel arbre d’un gradient boosting (erreur quadratique) ?", ["La cible d’origine", "Les résidus du modèle actuel", "Le numéro de la classe", "Le poids des exemples précédents"], 1, "Il apprend ce que la somme des arbres précédents n’a pas encore expliqué."),
    ("Pourquoi la recherche aléatoire est-elle souvent plus efficace qu’une grille ?", ["Elle n’a pas besoin de validation", "Elle essaie davantage de valeurs différentes des hyperparamètres importants", "Elle apprend de chaque essai pour choisir le suivant avec précision", "Elle n’entraîne qu’un modèle"], 1, "Une grille répète les mêmes valeurs quand un hyperparamètre sans effet varie."),
    ("On divise le taux d’apprentissage d’un boosting par 10. Que faut-il en général changer ?", ["Réduire le nombre d’arbres", "Augmenter le nombre d’arbres", "Supprimer la validation", "Mettre les variables à l’échelle"], 1, "Chaque arbre corrige moins : il en faut davantage."),
    ("Quel modèle extrapole mal au-delà des valeurs vues à l’entraînement ?", ["La régression linéaire", "La forêt aléatoire", "La régression Ridge", "Une droite ajustée"], 1, "Une forêt prédit des moyennes de cibles déjà vues ; elle ne dépasse pas leur maximum."),
]
