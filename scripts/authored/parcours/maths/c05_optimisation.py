"""Maths · 5 : règle de la chaîne et descente de gradient."""
from pk import *

S = Session("mathematiques-pour-ia", "c05-regle-chaine-descente-gradient", "Règle de la chaîne et descente de gradient",
            "Dériver une fonction composée, descendre vers un minimum pas à pas et choisir le taux d’apprentissage",
            part="Analyse et optimisation")

S.section("Deux idées pour entraîner tous les modèles",
    boxes([("Entrée x", "une donnée"), ("Modèle", "ŷ = f(x ; w)"), ("Erreur", "J(ŷ ; y)", RED), ("Gradient", "∂J/∂w", AMBER), ("Mise à jour", "w ← w − η ∂J/∂w", GREEN)], label="Boucle d’apprentissage")
    + goals(["dériver une composée avec la règle de la chaîne ;", "exécuter à la main quelques pas de descente de gradient ;", "diagnostiquer un taux d’apprentissage trop petit ou trop grand ;", "expliquer minimum local, point-selle et convexité."]), tag="Animé")

S.chapter("La règle de la chaîne", "Les effets se multiplient le long du calcul")
S.section("L’idée",
    qbox("Si x double la vitesse de u, et si u triple la vitesse de y, alors x multiplie par six la vitesse de y.")
    + eqm(r"\frac{d y}{d x} = \frac{d y}{d u} \cdot \frac{d u}{d x}")
    + co("ex", "Pour y = (3x + 1)²", "On pose u = 3x + 1, donc y = u². Alors dy/du = 2u et du/dx = 3. Au total dy/dx = <b>6(3x + 1)</b>."))
S.section("Un neurone, dérivé étape par étape",
    lead("Un neurone calcule z = wx + b, puis a = σ(z). L’erreur est J = (a − y)². Prenons x = 2, w = 0,5, b = −1 et y = 1.")
    + boxes([("z = 0", "0,5 × 2 − 1"), ("a = 0,5", "σ(0)"), ("J = 0,25", "(0,5 − 1)²", RED)], h=130, label="Calcul d’un neurone")
    + corr(["∂J/∂a = 2(a − y) = 2(0,5 − 1) = −1", "∂a/∂z = a(1 − a) = 0,5 × 0,5 = 0,25", "∂z/∂w = x = 2 et ∂z/∂b = 1", "∂J/∂w = −1 × 0,25 × 2 = −0,5 ; ∂J/∂b = −1 × 0,25 × 1 = −0,25"], "∂J/∂w = −0,5 : augmenter w réduit l’erreur")
    + co("key", "La rétropropagation", "Un réseau de neurones applique exactement ce calcul, couche après couche, en partant de l’erreur."), tag="Exécution pas à pas")

S.chapter("La descente de gradient", "Faire un pas dans la bonne direction, puis recommencer")
S.section("L’algorithme",
    eqm(r"\b{w} \leftarrow \b{w} - \eta \, \nabla J(\b{w})")
    + tbl(["Pas", "w", "Pente 2(w − 3)", "Nouveau w (η = 0,25)"], [["1", "0", "−6", "0 + 1,5 = 1,5"], ["2", "1,5", "−3", "1,5 + 0,75 = 2,25"], ["3", "2,25", "−1,5", "2,25 + 0,375 = 2,625"], ["4", "2,625", "−0,75", "2,625 + 0,1875 = 2,8125"]], steps=[1, 2, 3, 4])
    + caption("Ici J(w) = (w − 3)², dont le minimum est en w = 3. À chaque pas, la distance au minimum est divisée par deux.")
    + co("def", "Le taux d’apprentissage η", "Il règle la longueur du pas. C’est souvent le premier réglage à ajuster."), tag="Animé")

def path(eta, colour, title, n=7):
    p = Plot(-1.2, 7.2, 0, 17, w=250, h=230, pad=(28, 8, 26, 24), label=title)
    p.axes([0, 3, 6], [0, 8, 16]).fn(lambda w: (w - 3) ** 2, INK3, 2, lo=-1.1, hi=7.1)
    w, pts = -.6, []
    for _ in range(n):
        pts.append((w, (w - 3) ** 2)); w -= eta * 2 * (w - 3)
    p.line(pts, colour, 2).dots(pts, colour, 5)
    p.axes_svg += p._text(125, 12, title, 14, "middle", colour, 700)  # hors du cadre découpé
    return p.svg()

S.section("Trop petit, bon, trop grand",
    cols(path(.03, AMBER, "η = 0,03 : trop lent"), path(.3, GREEN, "η = 0,3 : efficace"), path(1.03, RED, "η = 1,03 : diverge", 3), c="1fr 1fr 1fr")
    + tbl(["Symptôme pendant l’entraînement", "Cause probable", "Action"], [["l’erreur baisse très lentement", "η trop petit", "multiplier η par 3 ou 10"], ["l’erreur oscille ou augmente", "η trop grand", "diviser η par 3 ou 10"], ["l’erreur devient « nan »", "divergence", "réduire fortement η, vérifier les données"]]))
S.section("Le programme complet", demo('''
import numpy as np

x = np.array([1.0, 2.0, 3.0, 4.0])
y = np.array([3.0, 5.0, 7.0, 9.0])          # y = 2x + 1
w, b, eta = 0.0, 0.0, 0.1

for pas in range(1, 401):
    e = w * x + b - y
    w -= eta * 2 * np.mean(e * x)
    b -= eta * 2 * np.mean(e)
    if pas in (1, 10, 100, 400):
        print(f"pas {pas:3d}  w = {w:.3f}  b = {b:.3f}  J = {np.mean((w*x + b - y)**2):.6f}")
''', "descente.py") + co("key", "Ce qu’on observe", "L’erreur chute vite, puis l’ajustement fin de w et b demande beaucoup plus de pas. Mettre x à l’échelle accélérerait cette seconde phase."))

S.chapter("La forme du paysage", "Pourquoi certains problèmes sont faciles et d’autres non")
h = Plot(-2.3, 2.3, -4.5, 4, w=440, h=300, label="Minimum local et minimum global")
F = lambda x: x ** 4 - 3 * x ** 2 + x
h.axes(range(-2, 3), range(-4, 5, 2)).fn(F, NAVY, 3, lo=-2.09, hi=1.88)
h.dots([(-1.301, F(-1.301))], GREEN, 8).text(-1.301, F(-1.301) + .75, "minimum global", fill=GREEN, anchor="middle")
h.dots([(1.131, F(1.131))], AMBER, 8).text(1.05, F(1.131) - .6, "minimum local", fill=AMBER, anchor="middle")
S.section("Convexe ou non",
    cols(stack(h.svg(), caption("f(x) = x⁴ − 3x² + x. Le point d’arrivée dépend du point de départ.")),
         stack(co("def", "Fonction convexe", "Sa courbe a la forme d’un bol : tout minimum local est global. C’est le cas de la régression linéaire et de la régression logistique."),
               co("def", "Point-selle", "La pente est nulle, mais on peut encore descendre dans une direction. Ils sont fréquents quand il y a beaucoup de paramètres."),
               co("key", "Dans les réseaux de neurones", "L’erreur n’est pas convexe. En pratique, on cherche une bonne solution, pas la meilleure possible."))))
S.section("Trois façons d’estimer le gradient",
    tbl(["Variante", "Données par pas", "Caractère"], [["Par lot complet", "toutes", "pas stable, coûteux"], ["Stochastique", "un exemple", "pas rapide, très bruité"], ["Par mini-lots", "souvent 32 à 512", "le compromis utilisé en pratique"]])
    + co("def", "Époque", "Un passage complet sur les données. Avec 10 000 exemples et des mini-lots de 100, une époque compte 100 pas."))

S.vote("Diagnostiquer", "L’erreur vaut 2,1 ; 5,8 ; 41 ; 900 aux quatre premiers pas. Que faire d’abord ?", ["Continuer l’entraînement", "Augmenter le taux d’apprentissage", "Réduire le taux d’apprentissage", "Ajouter des couches"], "C",
       "L’erreur explose : chaque pas dépasse le minimum et s’en éloigne. Il faut réduire η.")
S.exercise(1, "Règle de la chaîne", "<p>Dérivez y = ln(1 + x²).</p>", corr(["u = 1 + x², du/dx = 2x", "y = ln u, dy/du = 1/u"], "dy/dx = 2x / (1 + x²)"), 5)
S.exercise(2, "Trois pas à la main", "<p>Minimisez J(w) = w² en partant de w = 4 avec η = 0,1. Donnez w après trois pas, puis dites ce qui se passe avec η = 1.</p>",
    corr(["Le pas est w ← w − 0,1 × 2w = 0,8 w", "4 → 3,2 → 2,56 → 2,048", "Avec η = 1 : w ← w − 2w = −w, donc 4 → −4 → 4 : on oscille sans avancer."], "2,048 ; avec η = 1, aucune convergence"), 8)
S.exercise(3, "Trouver le bon pas", "<p>Minimisez J(w₁, w₂) = w₁² + 10w₂² depuis (5 ; 5). Essayez plusieurs taux η sur 50 pas. À partir de quelle valeur l’algorithme diverge-t-il ?</p>", demo('''
import numpy as np

gradient = lambda w: np.array([2 * w[0], 20 * w[1]])

for eta in [0.01, 0.05, 0.09, 0.1, 0.11]:
    w = np.array([5.0, 5.0])
    for _ in range(50):
        w = w - eta * gradient(w)
    print(f"eta = {eta:<5} w = ({w[0]:.2e} ; {w[1]:.2e})")
''', "pas.py", size="sm")
    + co("key", "À retenir", "À chaque pas, w₂ est multiplié par 1 − 20η. Il faut |1 − 20η| &lt; 1, donc η &lt; 0,1. À η = 0,1 exactement, w₂ oscille sans avancer. La direction la plus raide impose le pas de toutes les autres."), 12)
S.section("Projet · étape 5", project("Ajoutez l’optimiseur.", ['Écrivez <code>descente(gradient, w0, eta, pas)</code> et gardez l’erreur de chaque pas.', 'Retrouvez une droite ŷ = wx + b sur 100 points bruités.', 'Tracez la courbe d’erreur pour trois taux.', 'Comparez avec <code>np.polyfit</code>.'],
    "votre droite est celle de <code>np.polyfit</code>, à trois décimales près."), tag="Projet")
S.section("L’essentiel", ul(["La règle de la chaîne multiplie les dérivées le long du calcul.", "Un pas : w ← w − η ∇J.", "Un η trop petit est lent, un η trop grand diverge.", "Les mini-lots donnent un gradient approché, rapide à calculer."]), tag="Résumé")

QUIZ = [
    ("Quelle est la dérivée de (2x − 5)² ?", ["2(2x − 5)", "4(2x − 5)", "(2x − 5)", "4x"], 1, "2u × u′ avec u′ = 2, soit 4(2x − 5)."),
    ("Avec J(w) = w², w = 5 et η = 0,1, que vaut w après un pas ?", ["4", "4,5", "6", "0"], 0, "La pente vaut 10 ; 5 − 0,1 × 10 = 4."),
    ("L’erreur baisse, mais extrêmement lentement. Quelle est la première hypothèse ?", ["Taux d’apprentissage trop grand", "Taux d’apprentissage trop petit", "Trop de données", "Fonction convexe"], 1, "Des pas trop courts progressent dans la bonne direction, mais lentement."),
    ("Avec 6 000 exemples et des mini-lots de 60, combien de pas compte une époque ?", ["60", "100", "6 000", "360"], 1, "6 000 / 60 = 100 pas."),
    ("Que garantit la convexité d’une fonction d’erreur ?", ["Une erreur finale nulle", "Que tout minimum local est global", "Que n’importe quel η convient", "Un seul pas suffit"], 1, "Elle n’empêche ni une erreur finale positive, ni une divergence si η est trop grand."),
]
