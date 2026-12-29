"""ML pratique · 5 : interpréter et décider."""
from pk import *

S = Session("machine-learning-pratique", "c05-interpreter-et-decider", "Interpréter le modèle et décider",
            "Calibrer les probabilités, choisir un seuil selon les coûts, expliquer les prédictions et vérifier l’équité", part="Du modèle au service")

S.section("Un bon score ne suffit pas",
    lead("Avant d’agir, il faut savoir si les probabilités sont fiables, à partir de quel risque intervenir, sur quoi le modèle s’appuie et pour qui il se trompe.")
    + goals(["lire une courbe de calibration ;", "calculer le seuil de décision à partir des coûts ;", "utiliser l’importance par permutation sans la surinterpréter ;", "comparer les erreurs entre groupes."]))

S.chapter("Des probabilités fiables", "Quand le modèle dit 70 %, a-t-il raison 7 fois sur 10 ?")
c_ = Plot(0, 1, 0, 1, w=400, h=360, label="Courbe de calibration")
c_.axes([0, .25, .5, .75, 1], [0, .25, .5, .75, 1], "probabilité annoncée", "fréquence observée").line([(0, 0), (1, 1)], INK3, 2, dash="5 4")
c_.line([(.05, .15), (.25, .34), (.5, .5), (.75, .65), (.95, .82)], RED, 3).dots([(.05, .15), (.25, .34), (.5, .5), (.75, .65), (.95, .82)], RED, 6)
c_.line([(.95, .82), (.95, .95)], AMBER, 2.5).text(.93, .9, "trop sûr", fill=AMBER, anchor="end")
S.section("La calibration",
    cols(stack(c_.svg(), legend([(RED, "modèle", "line"), (INK3, "calibration parfaite", "line")]), caption("Courbe d’illustration : un modèle trop sûr de lui.")),
         stack(co("def", "Comment la construire", "On regroupe les prédictions par tranches, puis on compare la probabilité moyenne annoncée à la fréquence réelle."),
               eqm(r"\text{Brier} = \frac{1}{n} \sum_i (p_i - y_i)^2"),
               co("key", "Classer n’est pas calibrer", "Une AUC parfaite est possible avec des probabilités fausses : l’AUC ne regarde que l’ordre."),
               co("tip", "Corriger", "<code class=\"i\">CalibratedClassifierCV</code> apprend une correction sur des données non utilisées pour l’entraînement."))))

S.chapter("Choisir le seuil", "0,5 n’a rien de particulier")
S.section("Le seuil vient des coûts",
    lead("On intervient si le gain attendu dépasse le coût : p × gain > coût.")
    + eqm(r"\text{seuil} = \frac{\text{coût de l’intervention}}{\text{gain si elle est utile}}")
    + corr(["Appeler un client coûte 20 DH.", "S’il allait partir, l’appel le retient 3 fois sur 10 et rapporte 600 DH : gain moyen 180 DH.", "Seuil = 20 / 180 ≈ 0,11."], "on appelle dès 11 % de risque, bien en dessous de 0,5")
    + co("warn", "Une condition", "Ce calcul suppose des probabilités calibrées. Sinon, cherchez le seuil qui maximise le gain sur le jeu de validation."), tag="Exécution pas à pas")
S.section("Trouver le seuil par le calcul", demo('''
import numpy as np
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

X, y = make_classification(12_000, 12, n_informative=5, weights=[0.9], class_sep=0.8, random_state=0)
Xa, X2, ya, y2 = train_test_split(X, y, test_size=0.5, stratify=y, random_state=0)
Xv, Xt, yv, yt = train_test_split(X2, y2, test_size=0.5, stratify=y2, random_state=0)
m = LogisticRegression().fit(Xa, ya)

def gain(p, y, seuil):
    appel = p >= seuil
    return 180 * (appel & (y == 1)).sum() - 20 * appel.sum()

pv, pt = m.predict_proba(Xv)[:, 1], m.predict_proba(Xt)[:, 1]
seuils = np.linspace(0.02, 0.9, 89)
s = seuils[np.argmax([gain(pv, yv, t) for t in seuils])]
print(f"seuil trouvé sur la validation : {s:.2f}   (théorie : {20/180:.2f})")
for nom, t in [("0,50", 0.5), ("théorique", 20 / 180), ("trouvé", s)]:
    print(f"gain sur le test, seuil {nom:9s} : {gain(pt, yt, t):6d} DH")
''', "seuil.py") + co("key", "Lecture", "Le modèle est le même dans les trois cas. Seule la règle de décision change, et avec elle le gain."))

S.chapter("Expliquer le modèle", "Comprendre sur quoi il s’appuie")
S.section("L’importance par permutation",
    steps_row([("Mesurer", "le score sur la validation"), ("Mélanger", "une colonne au hasard"), ("Comparer", "la baisse du score est son importance")])
    + demo('''
from sklearn.datasets import load_diabetes
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split

d = load_diabetes(as_frame=True)                     # progression du diabète à un an
Xa, Xv, ya, yv = train_test_split(d.data, d.target, random_state=0)
m = RandomForestRegressor(300, min_samples_leaf=5, random_state=0, n_jobs=2).fit(Xa, ya)
r = permutation_importance(m, Xv, yv, n_repeats=20, random_state=0)
print("R² de validation :", round(m.score(Xv, yv), 2))
for i in r.importances_mean.argsort()[::-1][:4]:
    print(f"{d.data.columns[i]:4s} {r.importances_mean[i]:.3f} ± {r.importances_std[i]:.3f}")
''', "permutation.py")
    + caption("bmi : indice de masse corporelle ; bp : tension moyenne ; s1 à s6 : mesures sanguines, dont s5, liée aux triglycérides."))
S.section("Quel outil pour quelle question ?",
    tbl(["Question", "Outil", "Limite"], [["Quelles variables comptent ?", "importance par permutation", "partagée ou masquée entre variables corrélées"], ["Quel est l’effet moyen d’une variable ?", "dépendance partielle", "suppose des combinaisons parfois irréalistes"], ["Pourquoi cette prédiction ?", "valeurs SHAP", "décrit le modèle, pas la réalité"], ["Que faudrait-il changer ?", "exemple contrefactuel", "le changement peut être impossible"]])
    + co("warn", "Expliquer n’est pas prouver une cause", "« Les clients qui appellent le support partent plus » ne veut pas dire que supprimer le support les retiendra. Pour une cause, il faut une expérience, par exemple un test A/B."))
S.section("Vérifier l’équité",
    tbl(["Groupe", "Bons dossiers", "Bons dossiers refusés", "Taux de refus à tort"], [["A", "400", "40", "10 %"], ["B", "100", "25", "<b>25 %</b>"], ["Ensemble", "500", "65", "13 %"]])
    + co("ex", "Lecture", "Le taux global de 13 % cache un écart : un bon dossier du groupe B est refusé 2,5 fois plus souvent.")
    + co("def", "Plusieurs définitions", "Même taux d’acceptation, mêmes taux d’erreur, même calibration : quand les groupes ont des fréquences différentes, ces critères ne peuvent en général pas être tous satisfaits. Le choix est une décision humaine, à documenter.")
    + co("warn", "Retirer la colonne ne suffit pas", "L’adresse ou l’établissement peuvent révéler indirectement le groupe. Il faut mesurer les erreurs par groupe."))
S.vote("Le seuil d’un dépistage", "Un examen complémentaire coûte 100 DH et évite en moyenne 5 000 DH si la personne est malade. À partir de quel risque le proposer, d’après ce seul calcul ?", ["50 %", "20 %", "2 %", "0,2 %"], "C", "100 / 5 000 = 0,02. Quand rater un cas coûte cher, le seuil est bas.")
S.exercise(1, "Score de Brier", "<p>Prédictions 0,9 ; 0,2 ; 0,6. Réalité 1 ; 0 ; 0. Calculez le score de Brier.</p>", corr(["(0,9 − 1)² = 0,01 ; (0,2 − 0)² = 0,04 ; (0,6 − 0)² = 0,36", "Moyenne : 0,41 / 3"], "≈ 0,137 ; plus il est bas, mieux c’est"), 5)
S.exercise(2, "Deux variables jumelles", "<p>« Surface en m² » et « surface en pieds carrés » sont toutes deux dans une forêt. Leur importance par permutation est presque nulle. La surface est-elle inutile ?</p>", corr(["Quand on mélange l’une, le modèle utilise l’autre : le score baisse peu.", "On mélange les deux ensemble, ou on retire l’une des deux, puis on recommence."], "non : l’importance est masquée par la redondance"), 6)
S.exercise(3, "Une importance trompeuse", "<p>Ajoutez à un jeu de données une colonne de hasard, avec beaucoup de valeurs différentes. Comparez l’importance donnée par la forêt et l’importance par permutation.</p>", demo('''
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split

X, y = make_classification(1500, n_features=4, n_informative=2, n_redundant=0, flip_y=0.2, shuffle=False, random_state=1)
X[:, 0:2] = X[:, 0:2].round()                                       # peu de valeurs différentes
X = np.column_stack([X, np.random.default_rng(0).normal(size=1500)])
noms = ["utile A", "utile B", "inutile C", "inutile D", "hasard"]
Xa, Xt, ya, yt = train_test_split(X, y, random_state=0)

foret = RandomForestClassifier(300, random_state=0).fit(Xa, ya)
perm = permutation_importance(foret, Xt, yt, n_repeats=20, random_state=0).importances_mean
for n, a, b in zip(noms, foret.feature_importances_, perm):
    print(f"{n:10s} forêt {a:.2f}   permutation {b:+.3f}")
''', "importance.py", size="sm")
    + co("key", "À retenir", "L’importance de la forêt est calculée sur l’entraînement et favorise les colonnes aux nombreuses valeurs : le hasard y paraît plus utile que la colonne A. La permutation, mesurée sur le test, le remet près de zéro."), 12)
S.section("Projet · étape 5", project("Passez du score à la décision.", ['Tracez la courbe de calibration de votre modèle.', 'Calculez le seuil qui coûte le moins, avec les coûts de l’étape 1.', 'Listez les cinq variables les plus importantes : sont-elles plausibles ?', 'Comparez les erreurs entre deux groupes de personnes, si vos données en contiennent.'],
    "vous pouvez écrire : « avec ce seuil, le modèle économise environ … par mois »."), tag="Projet")
S.section("L’essentiel", ul(["AUC pour l’ordre, calibration pour la valeur des probabilités.", "Le seuil se calcule avec les coûts.", "L’importance décrit le modèle, pas les causes.", "On mesure les erreurs par groupe, pas seulement en moyenne."]), tag="Résumé")

QUIZ = [
    ("Un modèle calibré annonce 30 % de risque pour 1 000 clients. Combien partiront environ ?", ["30", "300", "700", "1 000"], 1, "La calibration signifie que la fréquence observée est proche de la probabilité annoncée."),
    ("Une intervention coûte 50 DH et rapporte 400 DH quand elle est utile. Quel seuil choisir ?", ["0,50", "0,125", "0,80", "0,05"], 1, "50 / 400 = 0,125."),
    ("Que mesure l’importance par permutation ?", ["L’effet causal d’une variable", "La baisse du score quand on mélange la variable", "Le nombre de valeurs manquantes", "La corrélation entre la variable et la cible"], 1, "Elle dit à quel point ce modèle dépend de la variable pour prédire."),
    ("Deux modèles ont la même AUC. Peuvent-ils avoir des probabilités de qualité différente ?", ["Oui, l’AUC ne dépend que de l’ordre", "Non, l’AUC mesure justement cela", "Seulement en régression", "Seulement avec des arbres"], 0, "Élever toutes les probabilités au carré garde l’ordre et l’AUC, mais change la calibration."),
    ("On retire la variable « sexe » du modèle. Est-il équitable ?", ["Oui, automatiquement", "Pas forcément : d’autres variables peuvent la révéler", "Oui, puisque le modèle ne voit plus cette information", "Seulement si le modèle est linéaire"], 1, "Il faut comparer les taux d’erreur entre les groupes."),
]
