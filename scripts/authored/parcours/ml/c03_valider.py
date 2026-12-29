"""ML pratique · 3 : valider."""
import math

from pk import *

S = Session("machine-learning-pratique", "c03-valider-un-modele", "Valider un modèle honnêtement",
            "Séparer les données selon leur structure, utiliser la validation croisée et lire les courbes d’apprentissage", part="Entraîner et choisir")

S.section("La seule question qui compte",
    qbox("Quel score ce modèle aura-t-il sur des données qu’il n’a jamais vues ?")
    + tbl(["Jeu", "Sert à", "Combien de fois"], [["Entraînement", "apprendre les paramètres", "autant que nécessaire"], ["Validation", "comparer et régler", "souvent"], ["Test", "estimer le score final", "une fois, à la fin"]])
    + goals(["choisir une séparation adaptée à la structure des données ;", "utiliser la validation croisée et lire sa dispersion ;", "diagnostiquer sous-apprentissage et sur-apprentissage ;", "protéger le jeu de test."]))

S.chapter("Séparer correctement", "La validation doit imiter l’utilisation réelle")

def folds(kind):
    out, cell, gap = "", 62, 5
    for r in range(4):
        y = 26 + r * 34
        out_r = f'<text x="0" y="{y + 13}" font-size="12.5" dominant-baseline="central" style="fill:{INK2}">Pli {r + 1}</text>'
        for c in range(5):
            if kind == "k":
                fill = AMBER if c == r else NAVY
            else:
                fill = NAVY if c <= r else AMBER if c == r + 1 else "#E3E4E6"
            out_r += f'<rect x="{44 + c * (cell + gap)}" y="{y}" width="{cell}" height="26" rx="4" fill="{fill}"/>'
        out += f'<g class="rv" data-step="{r + 1}">{out_r}</g>'
    lab = "données mélangées, découpées en blocs" if kind == "k" else "temps →"
    return f'<svg class="fig" viewBox="0 0 385 166" role="img" aria-label="Validation croisée"><text x="44" y="12" font-size="13" style="fill:{INK2}">{lab}</text>{out}</svg>'

S.section("La validation croisée",
    cols(stack(co("def", "K plis", "Chaque bloc sert une fois de validation. On moyenne les scores."), folds("k")),
         stack(co("def", "Séries temporelles", "On valide toujours <b>après</b> la période d’entraînement."), folds("t")))
    + legend([(NAVY, "entraînement", "s"), (AMBER, "validation", "s"), ("#E3E4E6", "non utilisé", "s")])
    + caption("Quatre plis sont dessinés ; pour K = 5, un cinquième pli valide le dernier bloc."), tag="Animé")
S.section("Quelle séparation choisir ?",
    tbl(["Structure des données", "Séparation", "Dans scikit-learn"], [["Lignes indépendantes", "aléatoire, stratifiée si les classes sont déséquilibrées", "StratifiedKFold"], ["Plusieurs lignes par personne", "par groupe : une personne d’un seul côté", "GroupKFold"], ["Données datées, prédiction du futur", "par le temps", "TimeSeriesSplit"], ["Nouvelles villes, nouveaux hôpitaux", "par site", "LeaveOneGroupOut"]])
    + demo('''
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold, KFold, cross_val_score

rng = np.random.default_rng(0)
patients = np.repeat(np.arange(60), 10)               # 60 patients, 10 mesures chacun
signature = rng.normal(size=(60, 8))                  # chaque patient a son profil
X = signature[patients] + rng.normal(0, 0.3, (600, 8))
y = rng.integers(0, 2, 60)[patients]                  # diagnostic sans lien avec X

foret = RandomForestClassifier(100, random_state=0, n_jobs=2)
print("plis aléatoires :", cross_val_score(foret, X, y, cv=KFold(5, shuffle=True, random_state=0)).mean().round(2))
print("plis par patient:", cross_val_score(foret, X, y, groups=patients, cv=GroupKFold(5)).mean().round(2))
''', "groupes.py")
    + co("warn", "Ce que montre l’exemple", "Le diagnostic est tiré au hasard : rien n’est à apprendre. Avec des plis aléatoires, la forêt <b>reconnaît les patients</b> et le score est trompeur."))

S.chapter("Diagnostiquer", "Trop simple, trop complexe, ou pas assez de données ?")
u = Plot(0, 10, 0, 1, w=440, h=290, label="Erreur selon la complexité")
u.axes([], [], "complexité du modèle", "erreur")
tr_, va_ = (lambda x: .75 * math.exp(-.38 * x) + .02), (lambda x: .72 * math.exp(-.5 * x) + .16 + .0058 * x * x)
u.fn(tr_, NAVY, 3).fn(va_, RED, 3)
best = min((i / 100 for i in range(1001)), key=va_)
u.line([(best, 0), (best, va_(best))], GREEN, 2, dash="5 4").text(best, va_(best) + .1, "meilleur compromis", fill=GREEN, anchor="middle")
u.text(.3, .16, "sous-apprentissage", fill=INK2, size=13).text(9.8, .3, "sur-apprentissage", fill=INK2, anchor="end", size=13)
S.section("Sous-apprentissage et sur-apprentissage",
    cols(stack(u.svg(), legend([(NAVY, "entraînement", "line"), (RED, "validation", "line")])),
         tbl(["Observation", "Diagnostic", "Remède"], [["les deux erreurs sont élevées", "sous-apprentissage", "modèle plus riche, meilleures variables, moins de régularisation"], ["entraînement bas, validation haute", "sur-apprentissage", "plus de données, régularisation, modèle plus simple"], ["les deux basses et proches", "bon ajustement", "vérifier l’absence de fuite"]])))
S.section("La courbe d’apprentissage",
    lead("Faut-il collecter plus de données ? On entraîne sur des tailles croissantes et on regarde si la validation progresse encore.")
    + demo('''
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import learning_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_digits(return_X_y=True)                   # chiffres manuscrits 8 x 8
m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
tailles, app, val = learning_curve(m, X, y, cv=5, shuffle=True, random_state=0,
                                   train_sizes=[50, 100, 200, 400, 800, 1400])
for t, a, v in zip(tailles, app.mean(1), val.mean(1)):
    print(f"{t:5d} exemples   entraînement {a:.3f}   validation {v:.3f}")
''', "courbe_apprentissage.py")
    + co("key", "Lecture", "Si la validation monte encore, plus de données aideront. Si les deux courbes se sont rejointes à un niveau insuffisant, il faut un autre modèle ou d’autres variables."))

S.chapter("Protéger le jeu de test", "On ne peut l’ouvrir qu’une fois")
S.section("L’optimisme caché",
    corr(["On compare 100 modèles sans aucune valeur sur 200 exemples de validation.", "Chacun obtient environ 0,50, avec un écart-type de √(0,25 / 200) ≈ 0,035.", "Le meilleur des 100 dépasse la moyenne d’environ 2,5 écarts-types : 0,50 + 2,5 × 0,035."], "≈ 0,59, par pur hasard")
    + co("key", "Conséquence", "Le score de validation du modèle <b>choisi</b> est trop optimiste. C’est pour cela qu’il faut un jeu de test qui n’a servi à aucun choix.")
    + co("tip", "Peu de données ?", "Utilisez une validation croisée imbriquée : une boucle intérieure pour régler, une boucle extérieure pour estimer."), tag="Exécution pas à pas")
S.vote("Prévoir les ventes", "Vous prévoyez les ventes de la semaine suivante avec trois ans d’historique. Quelle validation choisir ?", ["Une séparation aléatoire à 80 / 20", "Cinq plis mélangés", "Entraîner sur le passé, valider sur les semaines suivantes, plusieurs fois", "Valider sur les données d’entraînement"], "C", "Mélanger les dates laisserait le modèle voir le futur. La validation doit imiter l’usage : le passé prédit la suite.")
S.exercise(1, "Lire des scores", "<p>Le modèle A obtient 0,86 ; 0,87 ; 0,85 ; 0,86 ; 0,86 en cinq plis, le modèle B 0,95 ; 0,78 ; 0,91 ; 0,80 ; 0,89. Lequel choisir ?</p>",
    corr(["Moyennes : A = 0,860 ; B = 0,866.", "Dispersion : A reste entre 0,85 et 0,87 ; B entre 0,78 et 0,95.", "L’écart des moyennes est négligeable devant la dispersion de B."], "plutôt A, plus stable ; il faut aussi comprendre ce qui distingue les plis où B échoue"), 6)
S.exercise(2, "Poser un diagnostic", "<p>Entraînement 0,99, validation 0,81. Avec deux fois plus de données : 0,98 et 0,86. Que conclure ?</p>", corr(["Un grand écart : sur-apprentissage.", "L’écart passe de 0,18 à 0,12 quand les données doublent."], "plus de données aident encore ; la régularisation est l’autre piste, moins coûteuse à essayer"), 5)
S.exercise(3, "Le piège des groupes", "<p>Chaque patient a dix mesures. Comparez une validation croisée ordinaire et une validation par patient. À quel score croire ?</p>", demo('''
import numpy as np
from sklearn.model_selection import GroupKFold, KFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier

rng = np.random.default_rng(0)
patients = np.repeat(np.arange(60), 10)
profil = rng.normal(size=(60, 8))                    # chaque patient a son profil…
malade = rng.integers(0, 2, 60)                      # …sans aucun lien avec la maladie
X = profil[patients] + rng.normal(0, 0.2, (600, 8))
y = malade[patients]

knn = KNeighborsClassifier(3)
melange = cross_val_score(knn, X, y, cv=KFold(5, shuffle=True, random_state=0)).mean()
groupes = cross_val_score(knn, X, y, cv=GroupKFold(5), groups=patients).mean()
print(f"plis mélangés    : {melange:.2f}")
print(f"plis par patient : {groupes:.2f}")
''', "groupes.py", size="sm")
    + co("key", "À retenir", "Il n’y a rien à apprendre ici : la maladie est tirée au hasard. Avec les plis mélangés, le modèle reconnaît le patient au lieu de la maladie. Seul le second score annonce ce qui arrivera avec un nouveau patient."), 12)
S.section("Projet · étape 3", project("Écrivez votre plan de validation avant tout réglage.", ['Vos données ont-elles des dates ? des groupes ? des classes rares ?', 'Choisissez la séparation qui imite l’utilisation réelle.', 'Mettez le jeu de test de côté, dans un fichier à part.', 'Tracez la courbe d’apprentissage de votre premier modèle.'],
    "vous savez dire si votre projet a besoin de plus de données ou d’un autre modèle, courbe à l’appui."), tag="Projet")
S.section("L’essentiel", ul(["La validation imite l’utilisation réelle.", "Groupes et dates imposent leur séparation.", "On regarde la moyenne et la dispersion des plis.", "Le jeu de test sert une seule fois."]), tag="Résumé")

QUIZ = [
    ("Vous avez 20 photos par animal et voulez reconnaître la maladie de nouveaux animaux. Comment séparer ?", ["Au hasard, photo par photo, en gardant les proportions", "Par animal : toutes ses photos d’un seul côté", "Par taille de fichier", "Sans séparer"], 1, "Sinon le modèle peut reconnaître l’animal au lieu de la maladie."),
    ("Entraînement 0,72 et validation 0,71, alors que l’on vise 0,90. Quel est le diagnostic ?", ["Sur-apprentissage", "Sous-apprentissage", "Fuite de données", "Tout va bien"], 1, "Les deux scores sont faibles et proches : le modèle ou les variables sont trop pauvres."),
    ("À quoi sert le jeu de test ?", ["À choisir le meilleur modèle parmi plusieurs essais", "À estimer une seule fois le score du modèle final", "À augmenter l’entraînement", "À choisir les variables"], 1, "Toute décision prise avec lui rend son estimation optimiste."),
    ("Pourquoi stratifier une séparation ?", ["Pour garder la même proportion de chaque classe dans les deux jeux", "Pour avoir autant d’exemples de chaque classe dans l’entraînement", "Pour supprimer les valeurs extrêmes", "Pour avoir plus d’exemples"], 0, "C’est important surtout quand une classe est rare."),
    ("On garde le meilleur de 200 modèles d’après la validation. Son score de validation est…", ["une estimation juste", "en moyenne trop optimiste", "toujours trop faible", "égal au score de test"], 1, "Le maximum profite du hasard : c’est l’effet de la sélection."),
]
