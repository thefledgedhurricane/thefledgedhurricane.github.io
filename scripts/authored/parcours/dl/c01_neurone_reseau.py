"""Deep learning · 1 : du neurone au réseau."""
import math

from pk import *

S = Session("deep-learning", "c01-du-neurone-au-reseau", "Du neurone au réseau",
            "Le neurone artificiel, ses limites sur le XOR, les fonctions d’activation et le perceptron multicouche", part="Les bases")

S.section("Pourquoi empiler des couches",
    lead("Un modèle linéaire trace une droite. Un réseau de neurones combine de nombreuses droites pour former des frontières courbes, et apprend lui-même les variables utiles.")
    + boxes([("Pixels", "données brutes", STEEL), ("Bords", "première couche"), ("Formes", "couches suivantes"), ("Objet", "décision", GREEN)], h=130, label="Des représentations de plus en plus abstraites")
    + goals(["calculer la sortie d’un neurone ;", "démontrer qu’un neurone seul ne résout pas le XOR ;", "choisir une fonction d’activation ;", "compter les paramètres d’un réseau dense."]), tag="Animé")

S.chapter("Le neurone artificiel", "Un produit scalaire suivi d’une décision douce")
S.section("Le calcul d’un neurone",
    eqm(r"z = w_1 x_1 + w_2 x_2 + b \quad a = \sigma(z)")
    + corr(["Entrée x = (2 ; 1), poids w = (0,5 ; −1), biais b = 0,5.", "z = 0,5×2 − 1×1 + 0,5 = 0,5", "a = σ(0,5) = 1 / (1 + e^(−0,5)) ≈ 0,62"], "le neurone répond 0,62")
    + co("def", "Vocabulaire", "<b>Poids</b> : l’importance de chaque entrée. <b>Biais</b> : le décalage du seuil. <b>Activation</b> : la fonction non linéaire appliquée à z.")
    + co("key", "Un modèle connu", "Un neurone à activation sigmoïde est une régression logistique."), tag="Exécution pas à pas")
def xor(net=False):
    p = Plot(-.5, 1.5, -.5, 1.5, w=330, h=310, label="Le problème XOR")
    p.axes([0, 1], [0, 1], "x₁", "x₂")
    if net:
        p.regions(lambda x, y: 1 if .5 < x + y < 1.5 else 0, [NAVY, AMBER], 60, 60)
        p.line([(-.5, 1), (1, -.5)], INK, 2).line([(0, 1.5), (1.5, 0)], INK, 2)
    p.dots([(0, 0), (1, 1)], NAVY, 11).dots([(0, 1), (1, 0)], AMBER, 11, shape="s")
    return p.svg()
S.section("La limite : le problème XOR",
    cols(stack(xor(), caption("Aucune droite ne sépare les ronds des carrés.")), stack(xor(True), caption("Deux droites suffisent : la bande centrale contient les carrés.")))
    + co("def", "Pourquoi c’est impossible avec un seul neurone", ul(["(0 ; 0) → 0 impose b &lt; 0", "(1 ; 0) → 1 et (0 ; 1) → 1 imposent w₁ + b &gt; 0 et w₂ + b &gt; 0", "En additionnant : w₁ + w₂ + b &gt; −b &gt; 0, alors que (1 ; 1) → 0 impose w₁ + w₂ + b &lt; 0"]))
    + co("key", "La solution", "Deux neurones tracent deux droites, un troisième combine leurs réponses. C’est un réseau à une couche cachée."))

S.chapter("Le perceptron multicouche", "Des couches de neurones reliées entre elles")
S.section("L’architecture",
    network([2, 4, 4, 1], ["entrée (2)", "cachée 1 (4)", "cachée 2 (4)", "sortie (1)"])
    + eqm(r"\b{h} = \text{ReLU}(\b{W}_1 \b{x} + \b{b}_1) \quad \hat{y} = \sigma(\b{W}_2 \b{h} + \b{b}_2)")
    + caption("Formule pour une seule couche cachée ; chaque couche supplémentaire répète la même opération.")
    + co("ex", "Compter les paramètres", "Une couche de m entrées et n neurones a m × n poids et n biais. Ici : (2×4 + 4) + (4×4 + 4) + (4×1 + 1) = 12 + 20 + 5 = <b>37</b>."), tag="Animé")
act = Plot(-4, 4, -1.2, 3, w=520, h=270, label="Fonctions d’activation")
act.axes(range(-4, 5, 2), range(-1, 4)).fn(lambda x: max(0, x), NAVY, 3).fn(sigmoid, AMBER, 3).fn(math.tanh, GREEN, 3).fn(lambda x: x * .5 * (1 + math.erf(x / math.sqrt(2))), RED, 2.2, dash="6 4")
S.section("Les fonctions d’activation",
    act.svg() + legend([(NAVY, "ReLU", "line"), (AMBER, "sigmoïde", "line"), (GREEN, "tanh", "line"), (RED, "GELU", "line")])
    + tbl(["Fonction", "Usage", "Attention"], [["ReLU", "couches cachées, choix par défaut", "un neurone toujours négatif n’apprend plus"], ["GELU", "transformers", "un peu plus coûteuse"], ["tanh", "réseaux récurrents", "gradient faible aux extrémités"], ["sigmoïde", "sortie binaire, portes", "à éviter dans les couches cachées profondes"], ["softmax", "sortie à plusieurs classes", "les sorties ont pour somme 1"]])
    + co("warn", "Sans activation, pas de profondeur", tex(r"\b{W}_2 (\b{W}_1 \b{x}) = (\b{W}_2 \b{W}_1) \b{x}") + " : deux couches linéaires n’en valent qu’une."))
S.section("Le XOR résolu à la main",
    lead("Avec h₁ = ReLU(x₁ + x₂), h₂ = ReLU(x₁ + x₂ − 1) et ŷ = h₁ − 2h₂ :")
    + tbl(["x₁", "x₂", "h₁", "h₂", "ŷ"], [["0", "0", "0", "0", "<b>0</b>"], ["0", "1", "1", "0", "<b>1</b>"], ["1", "0", "1", "0", "<b>1</b>"], ["1", "1", "2", "1", "<b>0</b>"]], steps=[1, 2, 3, 4])
    + demo('''
import numpy as np

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
W1, b1 = np.array([[1, 1], [1, 1]]), np.array([0, -1])
W2 = np.array([1, -2])

H = np.maximum(0, X @ W1 + b1)          # couche cachée
print("couche cachée :", H.tolist())
print("sortie        :", (H @ W2).tolist())
''', "xor.py")
    + co("tip", "Convention du code", "Les exemples sont en <b>lignes</b> : on écrit X @ W au lieu de Wx. Les poids sont alors transposés."), tag="Animé")
S.section("Largeur, profondeur et sortie",
    cols(co("def", "Approximation universelle", "Une seule couche cachée assez large peut approcher toute fonction continue sur un domaine borné. Le théorème ne dit ni combien de neurones il faut, ni comment les trouver."),
         co("key", "Pourquoi la profondeur", "Certaines fonctions s’écrivent avec beaucoup moins de neurones en plusieurs couches, car chaque couche réutilise la précédente."))
    + tbl(["Problème", "Dernière couche", "Coût"], [["Régression", "linéaire, 1 neurone", "erreur quadratique"], ["Deux classes", "sigmoïde, 1 neurone", "entropie croisée binaire"], ["K classes", "softmax, K neurones", "entropie croisée"], ["Plusieurs étiquettes à la fois", "K sigmoïdes", "entropie croisée binaire par étiquette"]]))
S.vote("Que vaut ce réseau ?", "Un réseau a dix couches linéaires, sans fonction d’activation. À quoi est-il équivalent ?", ["À dix modèles différents", "À une seule couche linéaire", "À un arbre de décision", "À un réseau ReLU"], "B", "Un produit de matrices est une matrice : la profondeur n’apporte rien sans non-linéarité.")
S.exercise(1, "Compter les paramètres", "<p>Un réseau classe des images 28 × 28 en 10 classes, avec deux couches cachées de 128 et 64 neurones. Combien de paramètres ?</p>", corr(["784 × 128 + 128 = 100 480", "128 × 64 + 64 = 8 256", "64 × 10 + 10 = 650"], "109 386 paramètres, dont 92 % dans la première couche"), 6)
S.exercise(2, "Une porte ET", "<p>Trouvez des poids et un biais pour qu’un neurone à seuil (sortie 1 si z &gt; 0) calcule x₁ ET x₂.</p>", corr(["Il faut z &gt; 0 seulement pour (1 ; 1).", "w₁ = w₂ = 1 et b = −1,5 : z vaut −1,5 ; −0,5 ; −0,5 ; 0,5."], "w = (1 ; 1), b = −1,5 (d’autres choix conviennent)"), 5)
S.exercise(3, "Pas de frontière sans activation", "<p>Entraînez deux petits réseaux sur des données en forme de lunes : l’un sans fonction d’activation, l’autre avec ReLU. Comparez aussi avec une régression logistique.</p>", demo('''
import warnings; warnings.filterwarnings("ignore")
from sklearn.datasets import make_moons
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier

X, y = make_moons(1000, noise=0.2, random_state=0)
Xa, Xt, ya, yt = train_test_split(X, y, random_state=0)
modeles = {
    "régression logistique": LogisticRegression(),
    "réseau sans activation": MLPClassifier((32, 32), activation="identity", max_iter=1000, random_state=0),
    "réseau avec ReLU": MLPClassifier((32, 32), activation="relu", max_iter=1000, random_state=0),
}
for nom, m in modeles.items():
    print(f"{nom:23s} {m.fit(Xa, ya).score(Xt, yt):.3f}")
''', "lunes.py", size="sm")
    + co("key", "À retenir", "Sans activation, plus de mille paramètres ne font pas mieux qu’une droite. C’est l’activation, et non le nombre de poids, qui permet de courber la frontière."), 10)
S.section("Projet · étape 1", project("Vous allez construire une reconnaissance d’images : d’abord sans aide, puis avec PyTorch.", ['Écrivez une classe <code>Reseau</code> en NumPy, avec son passage avant.', 'Donnez-lui des tailles libres, par exemple <code>[64, 32, 10]</code>.', 'Vérifiez la taille de sortie et que chaque ligne du softmax a pour somme 1.', 'Sans entraînement, mesurez l’exactitude sur <code>load_digits</code>.'],
    "l’exactitude est proche de 10 %, et vous savez expliquer pourquoi."), tag="Projet")
S.section("L’essentiel", ul(["Un neurone : produit scalaire, biais, activation.", "Sans non-linéarité, la profondeur ne sert à rien.", "ReLU pour les couches cachées, sortie choisie selon le problème.", "Paramètres d’une couche dense : m × n + n."]), tag="Résumé")

QUIZ = [
    ("Combien de paramètres a une couche dense de 10 entrées et 5 neurones ?", ["50", "55", "15", "60"], 1, "10 × 5 poids + 5 biais = 55."),
    ("Pourquoi un neurone seul ne résout-il pas le XOR ?", ["Il a trop de paramètres", "Sa frontière est une droite", "Il ne peut pas recevoir deux entrées", "La sigmoïde est trop lente"], 1, "Aucune droite ne sépare les deux classes du XOR."),
    ("Quelle activation choisir par défaut dans les couches cachées d’un réseau dense ?", ["Sigmoïde", "Softmax", "ReLU", "Aucune"], 2, "Son calcul est simple et son gradient vaut 1 pour les valeurs positives."),
    ("Quelle sortie pour classer une photo dans une seule classe parmi 20 ?", ["20 neurones avec softmax", "1 neurone linéaire", "20 neurones avec ReLU", "1 neurone avec sigmoïde"], 0, "Softmax donne 20 probabilités de somme 1."),
    ("Que garantit le théorème d’approximation universelle ?", ["Que l’entraînement trouvera toujours la solution", "Qu’un réseau assez large peut approcher une fonction continue sur un domaine borné", "Qu’un réseau à une couche cachée bat toujours un réseau profond, quelles que soient les données", "Que la profondeur est inutile"], 1, "Il parle d’existence, pas d’apprentissage ni de taille raisonnable."),
]
