"""Maths · 2 : matrices et transformations."""
from pk import *

S = Session("mathematiques-pour-ia", "c02-matrices-transformations", "Matrices et transformations linéaires",
            "Lire une matrice comme un tableau de données ou une transformation, multiplier sans erreur de dimensions, inverser et résoudre un système",
            part="Algèbre linéaire")

S.section("Une matrice, deux lectures",
    cols(co("def", "Un tableau de données", "Chaque <b>ligne</b> est un exemple, chaque <b>colonne</b> une caractéristique. Mille appartements décrits par trois nombres donnent une matrice 1000 × 3."),
         co("def", "Une transformation", "Une matrice prend un vecteur et en rend un autre : elle tourne, étire, projette. Une couche d’un réseau de neurones est une telle transformation, suivie d’une fonction non linéaire."))
    + goals(["multiplier une matrice par un vecteur, puis par une matrice ;", "prévoir les dimensions du résultat avant de calculer ;",
             "voir une matrice 2 × 2 comme une transformation du plan ;", "résoudre un système linéaire et reconnaître une matrice non inversible."]))

S.chapter("Le produit matriciel", "Une suite de produits scalaires")
S.section("Matrice fois vecteur",
    eqm(r"\mat{1 & 2 \\ 3 & 4 \\ 5 & 6} \mat{10 \\ 1} = \mat{12 \\ 34 \\ 56}")
    + steps_row([("Ligne 1", "1×10 + 2×1 = 12"), ("Ligne 2", "3×10 + 4×1 = 34"), ("Ligne 3", "5×10 + 6×1 = 56")])
    + co("key", "Prédire pour tous les exemples à la fois", "Si X contient un exemple par ligne et w les poids, alors " + tex(r"\hat{\b{y}} = \b{X} \b{w}") +
         " donne toutes les prédictions en un seul produit."))
S.section("Matrice fois matrice : la règle des dimensions",
    eqm(r"(m \times n) \cdot (n \times p) \to (m \times p)")
    + cols(stack(eqm(r"\mat{1 & 2 \\ 3 & 4} \mat{0 & 1 \\ 1 & 0} = \mat{2 & 1 \\ 4 & 3}"), caption("La case (i, j) est le produit scalaire de la ligne i de A et de la colonne j de B.")),
           co("warn", "L’ordre compte", "En général AB ≠ BA. Ici, B placé à droite échange les <b>colonnes</b> de A ; placé à gauche, il échangerait ses <b>lignes</b>."))
    + tbl(["Produit", "Possible ?", "Résultat"], [["(32 × 784) · (784 × 128)", "oui", "32 × 128"], ["(32 × 784) · (128 × 784)", "non : 784 ≠ 128", "erreur de dimensions"], ["(32 × 784) · (128 × 784)ᵀ", "oui", "32 × 128"]]))
S.section("Transposée et identité",
    cols(stack(eqm(r"\mat{1 & 2 & 3 \\ 4 & 5 & 6}^\T = \mat{1 & 4 \\ 2 & 5 \\ 3 & 6}"), caption("Les lignes deviennent des colonnes.")),
         stack(eqm(r"\b{I} = \mat{1 & 0 \\ 0 & 1} \quad \b{I} \b{x} = \b{x}"), caption("L’identité ne change rien, comme le nombre 1.")))
    + co("tip", "Une formule très utile", tex(r"(\b{A}\b{B})^\T = \b{B}^\T \b{A}^\T") + " : l’ordre s’inverse. On s’en sert dans la rétropropagation."))

S.chapter("Voir une transformation", "Les colonnes disent où vont les axes")

def tr(M, colour, label):
    p = Plot(-1.5, 3, -1.5, 3, w=250, h=250, pad=(26, 10, 26, 24), label=label)
    p.axes(range(-1, 4), range(-1, 4))
    f = lambda x, y: (M[0][0] * x + M[0][1] * y, M[1][0] * x + M[1][1] * y)
    sq = [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)]
    p.line(sq, INK3, 1.6, dash="4 4").line([f(*q) for q in sq], colour, 2.4)
    p.line([(0, 0), f(1, 0)], RED, 3, arrow=True).line([(0, 0), f(0, 1)], GREEN, 3, arrow=True)
    p.text(125, 12, label, size=14, anchor="middle", data=False)
    return p.svg(clip=False)

S.section("Trois matrices, trois effets",
    cols(tr([[2, 0], [0, 1]], NAVY, "Étirer : (2 0 ; 0 1)"), tr([[0, -1], [1, 0]], NAVY, "Tourner : (0 −1 ; 1 0)"), tr([[1, 1], [0, 1]], NAVY, "Cisailler : (1 1 ; 0 1)"), c="1fr 1fr 1fr")
    + legend([(RED, "image du premier axe (1ʳᵉ colonne)", "line"), (GREEN, "image du second axe (2ᵉ colonne)", "line"), (INK3, "carré de départ", "line")])
    + co("key", "La lecture par colonnes", "La première colonne est l’image de (1 ; 0), la seconde l’image de (0 ; 1). Connaître ces deux images suffit pour connaître toute la transformation."))
S.section("Le déterminant et l’inverse",
    cols(stack(eqm(r"\text{det} \mat{a & b \\ c & d} = a d - b c"),
               eqm(r"\mat{a & b \\ c & d}^{-1} = \frac{1}{a d - b c} \mat{d & -b \\ -c & a}")),
         stack(co("def", "Le déterminant", "Sa valeur absolue est le facteur par lequel les aires sont multipliées."),
               co("warn", "Déterminant nul", "Le plan est écrasé sur une droite ou un point. L’information est perdue : la matrice n’a pas d’inverse.")))
    + co("ex", "En données", "Si une colonne est la copie d’une autre (prix en dirhams et prix en centimes), " + tex(r"\b{X}^\T \b{X}") + " n’est pas inversible et la régression a une infinité de solutions."))

S.chapter("Résoudre un système", "Retrouver l’entrée qui donne une sortie connue")
S.section("Un petit système complet",
    qbox("Deux cafés et un thé coûtent 25 DH. Un café et trois thés coûtent 25 DH. Quel est le prix de chacun ?")
    + eqm(r"\mat{2 & 1 \\ 1 & 3} \mat{c \\ t} = \mat{25 \\ 25}")
    + corr(["Déterminant : 2×3 − 1×1 = 5, non nul, donc une seule solution.",
            "Inverse : (1/5) (3 −1 ; −1 2).", "c = (3×25 − 25) / 5 = 10 et t = (−25 + 2×25) / 5 = 5.", "Vérification : 2×10 + 5 = 25 et 10 + 3×5 = 25."], "un café coûte 10 DH, un thé 5 DH")
    + demo('''
import numpy as np

A = np.array([[2, 1], [1, 3]])
b = np.array([25, 25])

print("déterminant :", round(np.linalg.det(A), 3))
print("solution    :", np.linalg.solve(A, b))
print("rang        :", np.linalg.matrix_rank(A))

copie = np.array([[1, 100], [2, 200]])      # deuxième colonne = 100 fois la première
print("rang avec une colonne redondante :", np.linalg.matrix_rank(copie))
''', "systeme.py")
    + co("tip", "Préférez solve à inv", "<code class=\"i\">np.linalg.solve</code> est plus rapide et plus précis que de calculer l’inverse puis de multiplier."), tag="Exécution pas à pas")

S.vote("Dimensions d’une couche", "Une couche reçoit un lot de 64 exemples de 20 caractéristiques et produit 10 sorties par exemple. On calcule XW. Quelle est la taille de W ?",
       ["10 × 20", "20 × 10", "64 × 10", "64 × 20"], "B", "X est de taille 64 × 20. Pour obtenir 64 × 10, il faut une matrice 20 × 10 : les dimensions intérieures (20) doivent être égales.")

S.exercise(1, "Un produit à la main", eqm(r"\mat{2 & 0 \\ 1 & 3} \mat{1 & 4 \\ 2 & 1}"),
    corr(["Ligne 1 : (2×1 + 0×2 ; 2×4 + 0×1) = (2 ; 8)", "Ligne 2 : (1×1 + 3×2 ; 1×4 + 3×1) = (7 ; 7)"], "(2 8 ; 7 7)"), 5)
S.exercise(2, "Composer deux transformations", "<p>R tourne de 90° : (0 −1 ; 1 0). E étire l’axe horizontal : (2 0 ; 0 1). Où arrive le point (1 ; 0) si l’on étire d’abord, puis si l’on tourne d’abord ?</p>",
    corr(["Étirer puis tourner : E(1 ; 0) = (2 ; 0), puis R(2 ; 0) = (0 ; 2). La matrice est RE.", "Tourner puis étirer : R(1 ; 0) = (0 ; 1), puis E(0 ; 1) = (0 ; 1). La matrice est ER."],
         "(0 ; 2) et (0 ; 1) : l’ordre change le résultat. La transformation appliquée en premier s’écrit à droite."), 8)
S.exercise(3, "Une couche de neurones, sans bibliothèque", "<p>Un lot de 3 élèves est décrit par 2 notes. Une couche calcule 2 sorties avec les poids W et le biais b. Écrivez le calcul pour tout le lot en une ligne, puis vérifiez la première ligne à la main.</p>", demo('''
import numpy as np

X = np.array([[12, 15], [8, 10], [18, 9]])       # (3 élèves, 2 notes)
W = np.array([[0.5, 1.0], [0.5, -1.0]])          # (2 entrées, 2 sorties)
b = np.array([0.0, 2.0])

Y = X @ W + b
print(Y)
print("à la main :", 12 * 0.5 + 15 * 0.5, 12 * 1.0 + 15 * -1.0 + 2)
print("tailles   :", X.shape, "@", W.shape, "->", Y.shape)
''', "couche.py", size="sm")
    + co("key", "À retenir", "La première sortie est une moyenne, la seconde un écart entre les deux notes. Une couche fabrique ainsi de nouvelles variables ; l’entraînement choisit lesquelles."), 10)
S.section("Projet · étape 2", project("Ajoutez les matrices à votre boîte à outils.", ['Écrivez <code>produit(A, B)</code> avec trois boucles, et refusez des tailles incompatibles avec un message clair.', 'Comparez avec <code>A @ B</code> sur dix matrices au hasard.', 'Tournez les quatre coins d’un carré de 30°, puis revenez au départ avec la matrice inverse.'],
    "<code>np.allclose</code> confirme vos dix résultats et le retour au point de départ."), tag="Projet")
S.section("L’essentiel", ul(["Une matrice range des données ou décrit une transformation.", "(m × n) · (n × p) donne (m × p), et AB ≠ BA en général.",
    "Les colonnes sont les images des axes.", "Déterminant nul : information perdue, pas d’inverse."]), tag="Résumé")

QUIZ = [
    ("Quelle est la taille du produit d’une matrice 5 × 3 par une matrice 3 × 2 ?", ["3 × 3", "5 × 2", "2 × 5", "Le produit est impossible"], 1, "Les dimensions intérieures (3) coïncident ; restent les dimensions extérieures."),
    ("Que représente la première colonne d’une matrice 2 × 2 vue comme transformation ?", ["L’image du vecteur (1 ; 0)", "La longueur du premier axe", "Le point fixe", "Le déterminant"], 0, "Multiplier la matrice par (1 ; 0) extrait sa première colonne."),
    ("Que vaut le déterminant de la matrice (2 4 ; 1 2) ?", ["8", "0", "4", "−8"], 1, "2×2 − 4×1 = 0 : les colonnes sont proportionnelles, la matrice n’est pas inversible."),
    ("À quoi est égale la transposée de AB ?", ["AᵀBᵀ", "BᵀAᵀ", "BA", "AB"], 1, "La transposition inverse l’ordre des facteurs."),
    ("Dans une matrice de données X de taille 1000 × 12, que représente 12 ?", ["Le nombre d’exemples", "Le nombre de caractéristiques", "Le nombre de classes", "Le nombre de prédictions"], 1, "Par convention, une ligne par exemple et une colonne par caractéristique."),
]
