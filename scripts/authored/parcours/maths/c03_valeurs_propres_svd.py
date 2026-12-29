"""Maths · 3 : valeurs propres, SVD et ACP."""
import math

from pk import *

S = Session("mathematiques-pour-ia", "c03-valeurs-propres-svd", "Valeurs propres, SVD et réduction de dimension",
            "Trouver les directions importantes d’une transformation ou d’un nuage de points, et résumer des données avec peu de nombres",
            part="Algèbre linéaire")

S.section("Trouver les directions qui comptent",
    lead("Un tableau de cent colonnes contient rarement cent informations différentes. Les valeurs propres et la SVD trouvent les quelques directions qui résument l’essentiel.")
    + goals(["vérifier qu’un vecteur est propre et trouver les valeurs propres d’une matrice 2 × 2 ;", "relier la matrice de covariance à la forme d’un nuage de points ;",
             "expliquer l’ACP comme une projection sur les directions de plus grande variance ;", "utiliser la SVD pour compresser une matrice."]))

S.chapter("Vecteurs propres et valeurs propres", "Les directions qu’une matrice ne fait pas tourner")

p = Plot(-1.5, 3.5, -1.5, 3.5, w=420, h=360, label="Vecteurs propres")
p.axes(range(-1, 4), range(-1, 4))
p.line([(0, 0), (1, 1)], NAVY, 3.5, arrow=True, step=1).text(1.15, .75, "v = (1 ; 1)", fill=NAVY, step=1)
p.line([(0, 0), (3, 3)], AMBER, 2.4, arrow=True, step=2).text(1.45, 2.75, "Av = (3 ; 3)", fill=AMBER, step=2)
p.line([(0, 0), (1, 0)], STEEL, 3, arrow=True, step=3).text(.6, -.35, "x = (1 ; 0)", fill=STEEL, step=3)
p.line([(0, 0), (2, 1)], RED, 2.4, arrow=True, step=4).text(2.05, 1.25, "Ax = (2 ; 1)", fill=RED, step=4)
S.section("La définition, en image",
    cols(stack(p.svg(clip=False), caption("A = (2 1 ; 1 2). Le vecteur v est seulement allongé ; x change de direction.")),
         stack(eqm(r"\b{A} \b{v} = \lambda \b{v}"),
               co("def", "Vecteur propre", "Un vecteur <b>non nul</b> que la matrice allonge ou raccourcit sans changer sa droite. Le facteur λ est la <b>valeur propre</b>."),
               co("ex", "Vérifier", "A(1 ; 1) = (2 + 1 ; 1 + 2) = (3 ; 3) = <b>3</b> × (1 ; 1). La valeur propre est 3."))), tag="Animé")
S.section("Les calculer à la main",
    eqm(r"\text{det}(\b{A} - \lambda \b{I}) = 0")
    + corr(["A − λI = (2 − λ  1 ; 1  2 − λ)", "Déterminant : (2 − λ)² − 1 = 0, donc 2 − λ = ±1", "λ₁ = 3 et λ₂ = 1",
            "Pour λ₁ = 3 : −x + y = 0, soit la direction (1 ; 1). Pour λ₂ = 1 : x + y = 0, soit la direction (1 ; −1)."], "deux directions propres orthogonales, de facteurs 3 et 1")
    + co("tip", "Deux contrôles rapides", "La somme des valeurs propres est la trace (2 + 2 = 4 = 3 + 1) et leur produit est le déterminant (4 − 1 = 3 = 3 × 1).")
    + co("key", "Les matrices symétriques", "Une matrice symétrique réelle a des valeurs propres réelles et des directions propres orthogonales. Une matrice de covariance est toujours symétrique."), tag="Exécution pas à pas")

S.chapter("L’analyse en composantes principales", "Regarder un nuage de points sous son meilleur angle")
rng = Rng(11)
raw = [(a := rng.gauss(0, 1.5), a * .75 + rng.gauss(0, .5)) for _ in range(60)]
mx, my = sum(x for x, _ in raw) / 60, sum(y for _, y in raw) / 60
pts = [(x - mx, y - my) for x, y in raw]
cxx, cyy, cxy = (sum(x * x for x, _ in pts) / 59, sum(y * y for _, y in pts) / 59, sum(x * y for x, y in pts) / 59)
th = .5 * math.atan2(2 * cxy, cxx - cyy)
l1 = (cxx + cyy) / 2 + math.hypot((cxx - cyy) / 2, cxy); l2 = cxx + cyy - l1
part = 100 * l1 / (l1 + l2)
q = Plot(-4, 4, -3.4, 3.4, w=440, h=374, label="Composantes principales d’un nuage")
q.axes(range(-4, 5, 2), range(-2, 3, 2)).dots(pts, STEEL, 4.5)
q.line([(0, 0), (2 * math.sqrt(l1) * math.cos(th), 2 * math.sqrt(l1) * math.sin(th))], RED, 3.5, arrow=True, step=1)
q.line([(0, 0), (-2 * math.sqrt(l2) * math.sin(th), 2 * math.sqrt(l2) * math.cos(th))], GREEN, 3.5, arrow=True, step=2)
q.dots([((x * math.cos(th) + y * math.sin(th)) * math.cos(th), (x * math.cos(th) + y * math.sin(th)) * math.sin(th)) for x, y in pts], AMBER, 4, step=3)
S.section("L’ACP sur un nuage de points",
    cols(stack(q.svg(), legend([(RED, "1ʳᵉ composante", "line"), (GREEN, "2ᵉ composante", "line"), (AMBER, "projections", "o")])),
         stack(steps_row([("Centrer", "retirer la moyenne"), ("Covariance", "mesurer les liens")]), steps_row([("Diagonaliser", "trouver les axes"), ("Projeter", "garder les premiers")]).replace(">2<", ">4<").replace(">1<", ">3<"),
               co("ex", "Sur ces 60 points", f"Les valeurs propres de la covariance valent {num(l1)} et {num(l2)}. Le premier axe porte <b>{num(part, 0)} %</b> de la variance : une seule coordonnée résume presque tout."))),
    tag="Animé")
S.section("Covariance et variance expliquée",
    eqm(r"\b{C} = \frac{1}{n - 1} \b{X}^\T \b{X} \quad \text{(colonnes centrées)}")
    + eqm(r"\text{part de l’axe } k = \frac{\lambda_k}{\lambda_1 + \lambda_2 + \dots + \lambda_p}")
    + co("def", "Lecture", "La diagonale de C contient les variances, les autres cases les covariances. Un vecteur propre de C est une direction du nuage, sa valeur propre est la <b>variance</b> le long de cette direction.")
    + co("warn", "Ce que l’ACP ne fait pas", "Elle ne connaît pas la cible à prédire : une direction de faible variance peut être utile. Et si les unités diffèrent, il faut standardiser avant."))

S.chapter("La décomposition en valeurs singulières", "La même idée pour n’importe quelle matrice")
S.section("Trois matrices simples pour une compliquée",
    eqm(r"\b{X} = \b{U} \, \Sigma \, \b{V}^\T")
    + tbl(["Facteur", "Rôle", "Propriété"], [["Vᵀ", "tourne l’entrée", "lignes orthonormées"], ["Σ", "étire chaque axe", "valeurs singulières σ₁ ≥ σ₂ ≥ … ≥ 0"], ["U", "tourne la sortie", "colonnes orthonormées"]])
    + co("key", "Le lien avec l’ACP", "Si X est centrée, les colonnes de V sont les composantes principales et " + tex(r"\lambda_k = \frac{\sigma_k^2}{n - 1}") + ". Les bibliothèques calculent l’ACP de cette façon.")
    + co("ex", "Compresser", "Garder k valeurs singulières donne la meilleure approximation de rang k (erreur quadratique). Pour une image 1000 × 1000 et k = 50, on stocke 50 × (1000 + 1000 + 1) = 100 050 nombres au lieu d’un million."))
S.section("Vérifier avec NumPy", demo('''
import numpy as np

A = np.array([[2.0, 1.0], [1.0, 2.0]])
valeurs, vecteurs = np.linalg.eigh(A)          # eigh : pour les matrices symétriques
print("valeurs propres :", valeurs.round(3))

# Notes de 5 films (colonnes) par 4 spectateurs : deux goûts, action et romance
X = np.array([[5, 4, 5, 1, 1],
              [4, 5, 4, 1, 2],
              [1, 1, 2, 5, 4],
              [2, 1, 1, 4, 5]], dtype=float)
U, s, Vt = np.linalg.svd(X, full_matrices=False)
print("valeurs singulières :", s.round(2))
X2 = U[:, :2] * s[:2] @ Vt[:2]                 # approximation de rang 2
print("erreur maximale au rang 2 :", np.abs(X - X2).max().round(2))
print("énergie gardée :", round(float((s[:2]**2).sum() / (s**2).sum()), 3))
''', "svd.py") + co("key", "Lecture", "Deux valeurs singulières dominent, car il y a deux goûts dans ces notes. Les systèmes de recommandation exploitent cette structure."))

S.vote("Choisir le nombre d’axes", "Les valeurs propres de la covariance sont 6 ; 3 ; 0,8 ; 0,2. Combien d’axes garder pour conserver au moins 90 % de la variance ?",
       ["1", "2", "3", "4"], "B", "Le total vaut 10. Le premier axe porte 60 %, les deux premiers 90 %.")
S.exercise(1, "Valeurs propres", "<p>Trouvez les valeurs propres de A = (4 1 ; 2 3), puis une direction propre pour la plus grande.</p>",
    corr(["(4 − λ)(3 − λ) − 2 = λ² − 7λ + 10 = 0", "(λ − 5)(λ − 2) = 0, donc λ = 5 ou λ = 2 ; contrôle : 5 + 2 = 7 = 4 + 3", "Pour λ = 5 : −x + y = 0, direction (1 ; 1). En effet A(1 ; 1) = (5 ; 5)."], "5 et 2 ; direction (1 ; 1)"), 10)
S.exercise(2, "Économie de stockage", "<p>Une matrice 2000 × 500 est approchée au rang 20 par la SVD. Combien de nombres stocke-t-on, et quelle part de l’original ?</p>",
    corr(["20 × (2000 + 500 + 1) = 50 020 nombres", "Original : 2000 × 500 = 1 000 000 nombres"], "50 020 nombres, soit environ 5 %"), 5)
S.exercise(3, "Compresser une image", "<p>Compressez une image de chiffre 8 × 8 avec la SVD. Combien de rangs faut-il pour garder 95 % de l’énergie, c’est-à-dire de la somme des σ² ?</p>", demo('''
import numpy as np
from sklearn.datasets import load_digits

A = load_digits().images[0]
U, s, Vt = np.linalg.svd(A)
energie = np.cumsum(s**2) / np.sum(s**2)

for r in range(1, 6):
    A_r = U[:, :r] * s[:r] @ Vt[:r]
    erreur = np.linalg.norm(A - A_r) / np.linalg.norm(A)
    print(f"rang {r} : énergie {energie[r-1]:.3f}   erreur relative {erreur:.3f}   nombres gardés {r * (8 + 8 + 1)}")
''', "compresser.py", size="sm")
    + co("key", "À retenir", "Deux rangs suffisent ici pour dépasser 95 %. L’erreur relative vaut exactement la racine de 1 − énergie. Remarquez aussi le nombre de valeurs gardées : sur une image de 64 pixels, la SVD n’économise rien dès le rang 4. Elle devient utile sur de grandes matrices."), 10)
S.section("Projet · étape 3", project("Réduisez un vrai jeu de données à deux dimensions.", ['Écrivez <code>acp(X, k)</code> : centrer, calculer la SVD, projeter.', 'Appliquez-la aux chiffres de <code>load_digits</code>, avec k = 2.', 'Tracez le nuage, une couleur par chiffre.', 'Comparez avec <code>PCA</code> de scikit-learn : un axe peut changer de signe.'],
    "votre nuage a la même forme que celui de scikit-learn, et vous savez dire quels chiffres se mélangent."), tag="Projet")
S.section("L’essentiel", ul(["Un vecteur propre garde sa direction ; la valeur propre est le facteur d’étirement.", "Les axes de l’ACP sont les vecteurs propres de la covariance.",
    "La SVD existe pour toute matrice et donne la meilleure approximation de rang k.", "On standardise avant une ACP quand les unités diffèrent."]), tag="Résumé")

QUIZ = [
    ("Que signifie Av = 4v pour un vecteur v non nul ?", ["v est quatre fois plus long que les autres vecteurs", "v est un vecteur propre de valeur propre 4", "A est la matrice identité", "Le déterminant de A vaut 4"], 1, "La matrice multiplie v par 4 sans changer sa droite."),
    ("Les valeurs propres d’une matrice 2 × 2 sont 6 et 1. Que valent sa trace et son déterminant ?", ["7 et 6", "6 et 7", "5 et 6", "7 et 1"], 0, "Trace = somme = 7 ; déterminant = produit = 6."),
    ("Que représente la plus grande valeur propre de la matrice de covariance ?", ["La moyenne des données", "La variance le long du premier axe principal", "Le nombre de variables", "La variance de la variable la plus dispersée"], 1, "Chaque valeur propre est la variance des données projetées sur l’axe correspondant."),
    ("Pourquoi standardiser avant une ACP sur des variables en mètres et en dirhams ?", ["Pour que les axes trouvés ne soient plus perpendiculaires entre eux", "Pour éviter que la variable aux plus grandes valeurs ne dicte les axes", "Pour rendre la matrice inversible", "Pour supprimer la moyenne de la cible"], 1, "L’ACP cherche la variance maximale, et la variance dépend des unités."),
    ("À quelles matrices s’applique la SVD ?", ["Seulement aux matrices carrées", "Seulement aux matrices symétriques", "Seulement aux matrices inversibles", "À toutes les matrices réelles"], 3, "Contrairement à la diagonalisation, elle existe toujours, même pour une matrice rectangulaire."),
]
