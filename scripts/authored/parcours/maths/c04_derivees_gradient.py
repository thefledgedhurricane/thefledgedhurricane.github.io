"""Maths · 4 : dérivées et gradient."""
import math

from pk import *

S = Session("mathematiques-pour-ia", "c04-derivees-gradient", "Dérivées, dérivées partielles et gradient",
            "Mesurer l’effet d’un petit changement, avec une puis plusieurs variables, et lire la direction de plus forte montée",
            part="Analyse et optimisation")

S.section("La question que pose l’apprentissage",
    qbox("Si j’augmente un peu ce poids, l’erreur du modèle monte-t-elle ou descend-elle ? Et de combien ?")
    + lead("La dérivée répond à cette question pour un poids. Le gradient y répond pour tous les poids en même temps.")
    + goals(["interpréter une dérivée comme une pente ;", "dériver les fonctions usuelles du machine learning ;", "calculer des dérivées partielles et un gradient ;", "vérifier un gradient par différences finies."]))

S.chapter("La dérivée", "La pente de la courbe, en un point")
f = lambda x: x * x
p = Plot(-.5, 3.2, -1, 9, w=440, h=340, label="De la sécante à la tangente")
p.axes(range(0, 4), range(0, 10, 3), "x", "f(x) = x²").fn(f, NAVY, 3, lo=-.5, hi=3)
for i, (h, c) in enumerate([(2, STEEL), (1, AMBER)], 1):
    s = (f(1 + h) - f(1)) / h
    p.fn(lambda x, s=s: 1 + s * (x - 1), c, 2, step=i, until=i + 1, lo=.3, hi=3.1, n=2).dots([(1 + h, f(1 + h))], c, 6, step=i, until=i + 1)
    p.text(.1, 7.5, f"h = {h} : pente {num(s)}", fill=c, step=i, until=i + 1)
p.fn(lambda x: 1 + 2 * (x - 1), RED, 2.6, step=3, lo=0, hi=3.1, n=2).text(.1, 7.5, "h → 0 : pente 2", fill=RED, step=3).dots([(1, 1)], INK, 6)
S.section("De la pente moyenne à la pente exacte",
    cols(stack(p.svg(), caption("Le second point se rapproche de x = 1. La droite devient la tangente.")),
         stack(eqm(r"f'(x) = \text{lim} \frac{f(x + h) - f(x)}{h} \quad (h \to 0)"),
               co("ex", "Pour f(x) = x²", tex(r"\frac{(x + h)^2 - x^2}{h} = 2 x + h") + ", qui tend vers <b>2x</b>. En x = 1, la pente est 2."),
               co("key", "Lecture pratique", "Si f′(x) = 2, augmenter x de 0,01 augmente f d’environ 0,02."))), tag="Animé")
S.section("Les dérivées à connaître",
    tbl(["Fonction", "Dérivée", "Où on la rencontre"], [
        [tex(r"x^n"), tex(r"n x^{n - 1}"), "erreur quadratique"], [tex(r"e^x"), tex(r"e^x"), "softmax"], [tex(r"\ln x"), tex(r"\frac{1}{x}"), "log-vraisemblance"],
        [tex(r"\sigma(x) = \frac{1}{1 + e^{-x}}"), tex(r"\sigma(x) (1 - \sigma(x))"), "régression logistique"], [tex(r"\text{ReLU}(x) = \max(0; x)"), "0 si x &lt; 0, 1 si x &gt; 0", "réseaux de neurones"]])
    + cols(co("def", "Somme et produit", tex(r"(f + g)' = f' + g'") + " et " + tex(r"(f g)' = f' g + f g'")),
           co("tip", "ReLU en zéro", "La fonction n’est pas dérivable en 0. Les bibliothèques choisissent une valeur par convention, en général 0.")))
sg = Plot(-6, 6, 0, 1, w=560, h=250, label="Sigmoïde et sa dérivée")
sg.axes(range(-6, 7, 2), [0, .25, .5, 1]).fn(sigmoid, NAVY, 3).fn(lambda x: sigmoid(x) * (1 - sigmoid(x)), RED, 2.6)
S.section("Un cas important : la sigmoïde",
    sg.svg() + legend([(NAVY, "sigmoïde", "line"), (RED, "sa dérivée", "line")])
    + co("warn", "La pente s’éteint", "La dérivée vaut au plus 0,25 et devient presque nulle quand |x| dépasse 5. Dans un réseau profond, multiplier de tels nombres fait disparaître le gradient."))

S.chapter("Plusieurs variables", "Faire varier un seul poids à la fois, puis tout rassembler")
S.section("Dérivées partielles et gradient",
    lead("Pour une dérivée partielle, on dérive par rapport à une variable en traitant les autres comme des constantes.")
    + eqm(r"f(x; y) = x^2 + 3 y^2 \quad \frac{\partial f}{\partial x} = 2 x \quad \frac{\partial f}{\partial y} = 6 y")
    + eqm(r"\nabla f = \mat{\frac{\partial f}{\partial x} \\ \frac{\partial f}{\partial y}} = \mat{2 x \\ 6 y}")
    + co("ex", "Au point (2 ; 1)", "Le gradient vaut (4 ; 6). Un petit pas sur y change f plus vite qu’un petit pas sur x."))
g = Plot(-3, 3.4, -2.2, 2.2, w=460, h=320, label="Lignes de niveau et gradient")
g.axes(range(-3, 4), range(-2, 3), "x", "y")
for c in (1, 3, 7, 12):
    g.line([(math.sqrt(c) * math.cos(t * math.pi / 40), math.sqrt(c / 3) * math.sin(t * math.pi / 40)) for t in range(81)], STEEL, 1.6)
for i, (x, y) in enumerate([(2, 1), (-1.2, 1.35), (-2, -1)], 1):
    g.dots([(x, y)], INK, 5, step=i).line([(x, y), (x + .16 * 2 * x, y + .16 * 6 * y)], RED, 3, arrow=True, step=i).line([(x, y), (x - .13 * 2 * x, y - .13 * 6 * y)], GREEN, 3, arrow=True, step=i)
S.section("Le gradient montre la montée",
    cols(stack(g.svg(), legend([(RED, "gradient ∇f", "line"), (GREEN, "direction opposée −∇f", "line")])),
         stack(co("key", "Deux propriétés", ul(["Le gradient pointe vers la <b>plus forte augmentation</b> de f.", "Il est perpendiculaire à la ligne de niveau."])),
               co("def", "Pour apprendre", "On veut réduire l’erreur : on avance donc dans la direction <b>−∇f</b>. C’est la descente de gradient, sujet du chapitre suivant."))), tag="Animé")
S.section("Le gradient d’un modèle réel",
    lead("Pour la régression ŷ = wx + b avec l’erreur quadratique moyenne :")
    + eqm(r"J(w; b) = \frac{1}{n} \sum_i (w x_i + b - y_i)^2")
    + cols(eqm(r"\frac{\partial J}{\partial w} = \frac{2}{n} \sum_i (\hat{y}_i - y_i) \, x_i"), eqm(r"\frac{\partial J}{\partial b} = \frac{2}{n} \sum_i (\hat{y}_i - y_i)"))
    + corr(["Données (1 ; 3) et (2 ; 5), départ w = 0 et b = 0. Les prédictions valent 0.", "Erreurs ŷ − y : −3 et −5.", "∂J/∂w = (2/2) (−3×1 − 5×2) = −13", "∂J/∂b = (2/2) (−3 − 5) = −8"], "les deux sont négatives : il faut augmenter w et b"), tag="Exécution pas à pas")

S.chapter("Vérifier un gradient", "Un test simple contre les erreurs de calcul")
S.section("Les différences finies", eqm(r"\frac{\partial J}{\partial w} \approx \frac{J(w + \varepsilon) - J(w - \varepsilon)}{2 \varepsilon}") + demo('''
import numpy as np

x, y = np.array([1.0, 2.0]), np.array([3.0, 5.0])

def J(w, b):
    return np.mean((w * x + b - y) ** 2)

def gradient(w, b):
    e = w * x + b - y
    return float(2 * np.mean(e * x)), float(2 * np.mean(e))

eps = 1e-5
num_w = (J(eps, 0) - J(-eps, 0)) / (2 * eps)
num_b = (J(0, eps) - J(0, -eps)) / (2 * eps)
print("formule   :", gradient(0.0, 0.0))
print("numérique :", round(num_w, 6), round(num_b, 6))
''', "verifier_gradient.py") + co("tip", "Quand l’utiliser", "Cette méthode demande deux évaluations par paramètre : trop lente pour entraîner, parfaite pour tester une formule."))
S.vote("Interpréter un gradient", "L’erreur a pour gradient (−4 ; 0,1) par rapport aux poids (w₁ ; w₂). Que faire pour la réduire ?",
       ["Augmenter w₁ surtout", "Diminuer w₁ surtout", "Augmenter w₂ surtout", "Ne rien changer"], "A", "La dérivée par rapport à w₁ est négative et grande : augmenter w₁ fait baisser l’erreur.")
S.exercise(1, "Dérivées", "<p>Dérivez f(x) = 3x² − 4x + 1 et trouvez le x où la pente est nulle.</p>", corr(["f′(x) = 6x − 4", "6x − 4 = 0 donne x = 2/3", "f est une parabole ouverte vers le haut : c’est un minimum."], "x = 2/3"), 5)
S.exercise(2, "Un gradient complet", "<p>Soit f(a ; b) = a²b + 5b. Calculez ∇f au point (3 ; 2), puis estimez f(3,01 ; 2).</p>",
    corr(["∂f/∂a = 2ab = 12 et ∂f/∂b = a² + 5 = 14", "f(3 ; 2) = 18 + 10 = 28", "Pour un pas de 0,01 sur a : f ≈ 28 + 12 × 0,01 = 28,12 (valeur exacte : 28,1202)"], "∇f = (12 ; 14) et f(3,01 ; 2) ≈ 28,12"), 8)
S.exercise(3, "Vérifier un gradient par le calcul", "<p>L’erreur d’un modèle ŷ = wx + b est J = moyenne de (wx + b − y)². Écrivez son gradient exact, puis comparez-le aux différences finies.</p>", demo('''
import numpy as np

x, y = np.array([1.0, 2.0, 3.0]), np.array([2.0, 3.0, 5.0])
J = lambda p: np.mean((p[0] * x + p[1] - y) ** 2)

def gradient(p):
    e = p[0] * x + p[1] - y
    return np.array([np.mean(2 * e * x), np.mean(2 * e)])

def gradient_numerique(f, p, eps=1e-5):
    g = np.zeros_like(p)
    for i in range(len(p)):
        d = np.zeros_like(p); d[i] = eps
        g[i] = (f(p + d) - f(p - d)) / (2 * eps)
    return g

p = np.array([0.5, 0.0])
print("exact     :", gradient(p))
print("numérique :", gradient_numerique(J, p))
''', "verifier.py", size="sm")
    + co("key", "À retenir", "<code>gradient_numerique</code> marche pour n’importe quelle fonction, mais demande deux évaluations par paramètre. On s’en sert pour vérifier, jamais pour entraîner."), 12)
S.section("Projet · étape 4", project("Votre boîte à outils apprend à dériver.", ['Ajoutez <code>gradient_numerique</code>.', 'Écrivez à la main le gradient de la perte logistique, pour un exemple.', 'Comparez les deux en cinq points tirés au hasard.', 'Essayez ε = 10⁻¹, 10⁻⁵ et 10⁻¹² : lequel est le plus précis, et pourquoi ?'],
    "l’écart relatif est inférieur à 10⁻⁶, et vous savez expliquer pourquoi un ε trop petit est mauvais."), tag="Projet")
S.section("L’essentiel", ul(["La dérivée mesure l’effet d’un petit changement.", "Le gradient rassemble les dérivées partielles et pointe vers la plus forte montée.", "Pour réduire une erreur, on suit l’opposé du gradient.", "Les différences finies vérifient une formule."]), tag="Résumé")

QUIZ = [
    ("Quelle est la dérivée de f(x) = 5x³ ?", ["15x²", "5x²", "15x³", "3x²"], 0, "On multiplie par l’exposant et on le diminue de 1 : 5 × 3 × x²."),
    ("Quelle est la valeur maximale de la dérivée de la sigmoïde ?", ["1", "0,5", "0,25", "Elle n’a pas de maximum"], 2, "Elle vaut σ(1 − σ), maximal pour σ = 0,5, donc 0,25."),
    ("Pour f(x ; y) = xy², que vaut ∂f/∂y ?", ["y²", "2xy", "2y", "x"], 1, "x est traité comme une constante : la dérivée de y² est 2y."),
    ("Dans quelle direction pointe le gradient ?", ["Vers le minimum exact", "Vers la plus forte augmentation locale", "Le long de la ligne de niveau", "Vers l’origine"], 1, "C’est une information locale : son opposé donne la descente la plus rapide au départ du point."),
    ("À quoi servent les différences finies ?", ["À entraîner de grands réseaux plus vite", "À vérifier un gradient calculé par une formule", "À normaliser les données", "À choisir le nombre de couches"], 1, "Elles sont simples et fiables, mais trop coûteuses quand il y a beaucoup de paramètres."),
]
