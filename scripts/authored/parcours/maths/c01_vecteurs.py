"""Maths · 1 : vecteurs, normes et similarité."""
import math

from pk import *

S = Session("mathematiques-pour-ia", "c01-vecteurs-normes-similarite", "Vecteurs, normes et similarité",
            "Représenter des données par des vecteurs, mesurer des longueurs et des distances, comparer avec le produit scalaire et le cosinus",
            part="Algèbre linéaire")

S.section("Pourquoi commencer par les vecteurs",
    lead("Un modèle d’apprentissage ne voit ni une image, ni un client, ni une phrase : il voit une <b>liste de nombres</b>. Cette liste est un vecteur.")
    + tbl(["Objet réel", "Vecteur", "Dimension"], [
        ["Un appartement", "(surface, pièces, étage) = (80 ; 3 ; 2)", "3"],
        ["Une image grise 28 × 28", "un nombre par pixel", "784"],
        ["Un mot dans un modèle de langage", "un plongement appris", "souvent plusieurs centaines"],
    ])
    + goals(["écrire une donnée sous forme de vecteur et calculer avec ;",
             "calculer les normes L1 et L2 et choisir une distance ;",
             "interpréter le produit scalaire comme une mesure d’accord ;",
             "comparer deux documents avec la similarité cosinus."]),
    notes="Insister sur le changement de regard : la dimension est un nombre de caractéristiques, pas une direction de l’espace physique.")

S.chapter("Calculer avec des vecteurs", "Deux opérations suffisent pour construire tout le reste")

p = Plot(-0.5, 5.5, -0.5, 5, w=440, h=330, label="Somme de deux vecteurs")
p.axes(range(0, 6), range(0, 6))
p.line([(0, 0), (3, 1)], NAVY, 3, arrow=True, step=1).text(1.7, 0.2, "u = (3 ; 1)", fill=NAVY, step=1)
p.line([(3, 1), (4, 4)], AMBER, 3, arrow=True, step=2).text(3.75, 2.4, "v = (1 ; 3)", fill=AMBER, step=2)
p.line([(0, 0), (4, 4)], GREEN, 3, arrow=True, step=3).text(1.0, 2.7, "u + v = (4 ; 4)", fill=GREEN, step=3)
S.section("Additionner et multiplier par un nombre",
    cols(stack(p.svg(), caption("On met les flèches bout à bout : la somme va du départ de la première à l’arrivée de la seconde.")),
         stack(eqm(r"\b{u} + \b{v} = \mat{3 \\ 1} + \mat{1 \\ 3} = \mat{4 \\ 4}"),
               eqm(r"2 \b{u} = 2 \mat{3 \\ 1} = \mat{6 \\ 2}"),
               co("def", "Combinaison linéaire", "Une somme de vecteurs multipliés par des nombres : " + tex(r"a \b{u} + b \b{v}") +
                  ". Une régression linéaire ou une couche de neurones ne calcule rien d’autre, avec des coefficients appris."))),
    tag="Animé")

S.chapter("Mesurer une longueur et une distance", "La norme dit si un vecteur est grand, la distance si deux vecteurs sont proches")
S.section("Deux normes à connaître",
    cols(stack(co("def", "Norme L2 (euclidienne)", "La longueur habituelle, donnée par Pythagore."),
               eqm(r"\|\b{x}\|_2 = \sqrt{x_1^2 + x_2^2 + \dots + x_n^2}")),
         stack(co("def", "Norme L1 (Manhattan)", "La somme des valeurs absolues, comme un trajet de rue en rue."),
               eqm(r"\|\b{x}\|_1 = |x_1| + |x_2| + \dots + |x_n|")))
    + co("ex", "Avec x = (3 ; −4)", "L2 : √(9 + 16) = <b>5</b>. L1 : 3 + 4 = <b>7</b>.")
    + co("key", "Où on les retrouve", "La régularisation Ridge pénalise le carré de la norme L2 des poids ; le Lasso pénalise leur norme L1 et peut mettre des poids exactement à zéro."))

S.section("La distance entre deux points",
    lead("La distance entre deux données est la norme de leur différence.")
    + eqm(r"d(\b{a}; \b{b}) = \|\b{a} - \b{b}\|_2")
    + tbl(["Appartement", "Surface (m²)", "Pièces", "Distance à A"], [
        ["A", "80", "3", "0"], ["B", "82", "6", "√(2² + 3²) ≈ 3,6"], ["C", "90", "3", "√(10² + 0²) = 10"]])
    + co("warn", "L’unité décide à votre place", "B paraît le plus proche de A alors qu’il a deux fois plus de pièces : la surface, exprimée en grands nombres, "
         "domine le calcul. C’est pour cela que l’on <b>met les variables à la même échelle</b> avant d’utiliser des distances."))

S.chapter("Le produit scalaire et le cosinus", "Un seul nombre qui dit si deux vecteurs vont dans le même sens")
S.section("Le produit scalaire",
    cols(stack(eqm(r"\b{u} \cdot \b{v} = u_1 v_1 + u_2 v_2 + \dots + u_n v_n"),
               eqm(r"\b{u} \cdot \b{v} = \|\b{u}\| \, \|\b{v}\| \, \text{cos}(\theta)"),
               co("ex", "Calcul", "(3 ; 1) · (1 ; 3) = 3×1 + 1×3 = <b>6</b>")),
         tbl(["Signe", "Angle", "Lecture"], [
             ["positif", "moins de 90°", "les vecteurs vont dans le même sens"],
             ["nul", "90°", "ils sont orthogonaux : aucun accord"],
             ["négatif", "plus de 90°", "ils s’opposent"]]))
    + co("key", "Le calcul central du machine learning", "La prédiction d’un modèle linéaire est un produit scalaire entre les poids et les données : "
         + tex(r"\hat{y} = \b{w} \cdot \b{x} + b") + ". L’attention des transformers compare aussi des vecteurs par produit scalaire."))

def cosfig():
    p = Plot(0, 5, 0, 5, w=420, h=320, label="Angles entre trois documents")
    p.axes(range(0, 6), range(0, 6), "mot « match »", "mot « but »")
    for i, (n, x, y, c) in enumerate([("A", 2, 1, NAVY), ("B", 4, 2, STEEL), ("C", 1, 4, RED)], 1):
        p.line([(0, 0), (x, y)], c, 3, arrow=True, step=i).text(x + .15, y - .35 if n == "A" else y + .22, f"{n} ({x} ; {y})", fill=c, step=i)
    return p.svg()

S.section("La similarité cosinus",
    cols(stack(cosfig(), caption("B est deux fois plus long que A, mais il pointe dans la même direction.")),
         stack(eqm(r"\text{cos}(\b{u}; \b{v}) = \frac{\b{u} \cdot \b{v}}{\|\b{u}\| \, \|\b{v}\|}"),
               ul(["cos(A, B) = (2×4 + 1×2) / (√5 × √20) = 10 / 10 = <b>1</b>",
                   "cos(A, C) = (2×1 + 1×4) / (√5 × √17) ≈ 6 / 9,22 ≈ <b>0,65</b>"]),
               co("key", "À retenir", "Le cosinus ignore la longueur : un texte et le même texte copié deux fois sont jugés identiques. Il va de −1 à 1."))),
    tag="Animé")

S.section("La même chose avec NumPy", demo('''
import numpy as np

A, B, C = np.array([2, 1]), np.array([4, 2]), np.array([1, 4])

def cosinus(u, v):
    return u @ v / (np.linalg.norm(u) * np.linalg.norm(v))

print("norme L2 de A :", round(np.linalg.norm(A), 3))
print("norme L1 de A :", np.abs(A).sum())
print("distance A-B  :", round(np.linalg.norm(A - B), 3))
print("cos(A, B)     :", round(cosinus(A, B), 3))
print("cos(A, C)     :", round(cosinus(A, C), 3))
''', "similarite.py") + co("tip", "Le symbole @", "Entre deux vecteurs NumPy, <code class=\"i\">@</code> calcule le produit scalaire. <code class=\"i\">*</code> multiplie case par case."))

S.vote("Choisir la bonne mesure", "Vous cherchez l’article le plus proche d’une question courte dans une base de textes longs. Que choisir ?",
       ["La distance euclidienne entre les comptes de mots", "La similarité cosinus", "La norme L1 de la question", "La différence des longueurs"], "B",
       "La question et les articles ont des longueurs très différentes. Le cosinus compare les directions, donc les sujets, sans être dominé par la longueur.")

S.exercise(1, "Normes et distance", "<p>Soient a = (1 ; 2 ; 2) et b = (4 ; 6 ; 2). Calculez ‖a‖₂, ‖a‖₁, puis la distance euclidienne entre a et b.</p>",
    corr(["‖a‖₂ = √(1 + 4 + 4) = √9 = 3", "‖a‖₁ = 1 + 2 + 2 = 5", "a − b = (−3 ; −4 ; 0), de norme √(9 + 16 + 0) = 5"], "3, 5 et 5"), 5)
S.exercise(2, "Recommander un film", "<p>Trois spectateurs notent l’action et la romance : Sara (5 ; 1), Omar (4 ; 1), Lina (1 ; 5). Avec le cosinus, de qui Sara est-elle la plus proche ?</p>",
    corr(["Sara · Omar = 20 + 1 = 21 ; normes √26 et √17 ; cosinus = 21 / √442 ≈ 0,999", "Sara · Lina = 5 + 5 = 10 ; normes √26 et √26 ; cosinus = 10 / 26 ≈ 0,385"],
         "Omar : on peut recommander à Sara les films qu’il a aimés"), 8)
S.exercise(3, "Un petit moteur de recherche", "<p>Quatre articles sont décrits par le nombre de fois où apparaissent « réseau », « image » et « cuisine ». Écrivez la fonction qui les classe pour une question, par similarité cosinus.</p>", demo('''
import numpy as np

articles = {"Réseaux et images": [8, 9, 0], "Réseau informatique": [7, 0, 0],
            "Photo culinaire": [0, 5, 6], "Recettes": [0, 1, 12]}
question = np.array([1, 1, 0])

def classer(question, articles):
    M = np.array(list(articles.values()), dtype=float)
    scores = M @ question / (np.linalg.norm(M, axis=1) * np.linalg.norm(question))
    return [(list(articles)[i], scores[i]) for i in np.argsort(-scores)]

for titre, score in classer(question, articles):
    print(f"{score:.3f}  {titre}")
''', "recherche.py", size="sm")
    + co("key", "À retenir", "Une seule multiplication <code>M @ question</code> calcule tous les produits scalaires à la fois. Les moteurs de recherche sémantique font ce calcul, avec des vecteurs appris de plusieurs centaines de nombres."), 10)
S.section("Projet · étape 1", project("Dans ce cours, vous écrivez <code>outils.py</code>, votre propre boîte à outils. Au dernier chapitre, elle entraînera un vrai classifieur.", ['Écrivez <code>norme</code>, <code>distance</code> et <code>cosinus</code> avec des boucles, puis avec NumPy.', 'Décidez ce que rend <code>cosinus</code> pour un vecteur nul.', 'Comparez leur temps sur 100 000 valeurs, avec <code>timeit</code>.'],
    "vos deux versions donnent le même résultat, et vous savez combien de fois NumPy est plus rapide."), tag="Projet")
S.section("L’essentiel", ul(["Une donnée est un vecteur ; sa dimension est le nombre de caractéristiques.",
    "La norme mesure une longueur, la distance est la norme d’une différence.",
    "Le produit scalaire mesure un accord ; le cosinus en retire l’effet des longueurs.",
    "Avant de comparer des distances, on met les variables à la même échelle."]), tag="Résumé")

QUIZ = [
    ("Quelle est la norme L2 du vecteur (6 ; 8) ?", ["14", "10", "100", "48"], 1, "√(36 + 64) = √100 = 10. La norme L1 vaudrait 14."),
    ("Deux vecteurs non nuls ont un produit scalaire égal à 0. Que peut-on dire ?", ["Ils sont égaux", "Ils sont orthogonaux", "Ils sont opposés", "L’un des deux est nul"], 1,
     "Le cosinus de leur angle est nul : l’angle vaut 90°."),
    ("Que devient cos(u, v) si l’on remplace v par 10 v ?", ["Il est multiplié par 10", "Il est divisé par 10", "Il ne change pas", "Il devient égal à 1"], 2,
     "Le facteur 10 apparaît au numérateur et au dénominateur : il se simplifie."),
    ("Pourquoi met-on les variables à l’échelle avant de calculer des distances ?", ["Pour que toutes les variables aient le même lien avec la cible", "Pour qu’une variable aux grandes valeurs ne domine pas les autres", "Pour rendre les distances négatives", "Parce que NumPy l’exige"], 1,
     "Une variable en grands nombres pèse davantage dans la somme des carrés, sans être plus importante."),
    ("Avec w = (2 ; −1), b = 3 et x = (4 ; 5), que vaut w · x + b ?", ["6", "16", "3", "0"], 0, "2×4 − 1×5 + 3 = 8 − 5 + 3 = 6."),
]
