"""Deep learning · 2 : rétropropagation."""
from pk import *

S = Session("deep-learning", "c02-retropropagation", "La rétropropagation",
            "Le graphe de calcul, le passage avant et le passage arrière, d’abord à la main puis en NumPy", part="Les bases")

S.section("Le problème à résoudre",
    lead("Un réseau peut avoir des millions de poids. Il faut savoir dans quel sens modifier <b>chacun</b> pour réduire l’erreur.")
    + cols(co("warn", "La méthode naïve", "Bouger chaque poids et refaire le calcul : un million de poids demande plus d’un million de passages."), co("key", "La rétropropagation", "Un passage avant et un passage arrière donnent <b>tous</b> les gradients, pour quelques fois le coût d’un passage avant."))
    + goals(["dessiner un graphe de calcul ;", "propager un gradient à travers +, × et ReLU ;", "calculer toutes les dérivées d’un petit réseau ;", "écrire un réseau complet en NumPy."]))

S.chapter("Le graphe de calcul", "Découper une formule en opérations simples")
S.section("Avant, puis arrière",
    lead("Prenons f = (x + y) × z avec x = 2, y = 3 et z = 4.")
    + boxes([("q = x + y", "2 + 3 = 5"), ("f = q × z", "5 × 4 = 20", GREEN)], w=520, h=120, label="Passage avant")
    + corr(["On part de la fin : ∂f/∂f = 1.", "Multiplication : ∂f/∂q = z = 4 et ∂f/∂z = q = 5.", "Addition : elle transmet le gradient tel quel, donc ∂f/∂x = 4 et ∂f/∂y = 4."], "∇f = (4 ; 4 ; 5)")
    + tbl(["Opération", "Ce qu’elle fait du gradient reçu"], [["Addition", "le copie vers chaque entrée"], ["Multiplication", "le multiplie par l’<b>autre</b> entrée"], ["ReLU", "le laisse passer si z &gt; 0, sinon le bloque"], ["Valeur utilisée deux fois", "additionne les gradients reçus"]]), tag="Exécution pas à pas")

S.chapter("Un réseau entier à la main", "Un poids par couche, tous les gradients")
S.section("Le passage avant",
    lead("Réseau : h = ReLU(w₁x), ŷ = w₂h, erreur J = (ŷ − y)². Valeurs : x = 2, w₁ = 0,5, w₂ = 3, y = 1.")
    + boxes([("z = 1", "0,5 × 2"), ("h = 1", "ReLU(1)"), ("ŷ = 3", "3 × 1"), ("J = 4", "(3 − 1)²", RED)], h=130, label="Passage avant du réseau"), tag="Animé")
S.section("Le passage arrière",
    corr(["∂J/∂ŷ = 2(ŷ − y) = 2 × 2 = <b>4</b>", "∂J/∂w₂ = 4 × h = 4 × 1 = <b>4</b>", "∂J/∂h = 4 × w₂ = 4 × 3 = <b>12</b>", "∂J/∂z = 12 × 1 = <b>12</b>, car z &gt; 0", "∂J/∂w₁ = 12 × x = 12 × 2 = <b>24</b>"], "∂J/∂w₁ = 24 et ∂J/∂w₂ = 4")
    + co("ex", "Vérifier l’effet d’un pas", "Avec η = 0,01 : w₁ = 0,5 − 0,24 = 0,26 et w₂ = 3 − 0,04 = 2,96. Alors h = 0,52, ŷ ≈ 1,54 et J ≈ <b>0,29</b> au lieu de 4.")
    + co("key", "L’économie", "∂J/∂h est calculé une fois, puis réutilisé pour tout ce qui précède. C’est ce partage qui rend la méthode rapide."), tag="Exécution pas à pas")
S.section("La version matricielle",
    lead("Pour un lot X (une ligne par exemple), H = ReLU(XW₁ + b₁) et des scores Z = HW₂ + b₂ :")
    + tbl(["Grandeur", "Formule", "Taille"], [["Erreur de sortie", tex(r"\b{D}_2 = \frac{1}{n} (\hat{\b{Y}} - \b{Y})"), "n × K"], ["Gradient de W₂", tex(r"\b{H}^\T \b{D}_2"), "m × K"], ["Erreur cachée", tex(r"\b{D}_1 = (\b{D}_2 \b{W}_2^\T) \odot \text{ReLU}'"), "n × m"], ["Gradient de W₁", tex(r"\b{X}^\T \b{D}_1"), "d × m"]])
    + co("key", "Un résultat élégant", "Avec softmax et entropie croisée, le gradient par rapport aux scores est simplement <b>probabilités − réponses</b>. C’est pour cela que les bibliothèques réunissent les deux.")
    + co("tip", "Contrôler par les tailles", "Le gradient d’une matrice a toujours la taille de cette matrice. Cette règle suffit souvent à retrouver où placer une transposée."))

S.chapter("Le réseau complet en NumPy", "Quarante lignes, sans bibliothèque de deep learning")
S.section("Reconnaître des chiffres manuscrits", demo('''
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

X, y = load_digits(return_X_y=True)                  # images 8 x 8, 10 classes
Xa, Xt, ya, yt = train_test_split(X / 16, y, stratify=y, random_state=0)
rng = np.random.default_rng(0)
W1, b1 = rng.normal(0, np.sqrt(2 / 64), (64, 32)), np.zeros(32)
W2, b2 = rng.normal(0, np.sqrt(2 / 32), (32, 10)), np.zeros(10)

def avant(X):
    H = np.maximum(0, X @ W1 + b1)
    Z = H @ W2 + b2
    P = np.exp(Z - Z.max(1, keepdims=True))
    return H, P / P.sum(1, keepdims=True)

for epoque in range(1, 31):
    ordre = rng.permutation(len(Xa))
    for i in range(0, len(ordre), 32):
        lot = ordre[i:i + 32]
        x, cible = Xa[lot], np.eye(10)[ya[lot]]
        H, P = avant(x)
        D2 = (P - cible) / len(lot)                  # passage arrière
        D1 = (D2 @ W2.T) * (H > 0)
        W2 -= 0.2 * H.T @ D2;  b2 -= 0.2 * D2.sum(0)
        W1 -= 0.2 * x.T @ D1;  b1 -= 0.2 * D1.sum(0)
    if epoque in (1, 5, 30):
        J = -np.log(avant(Xa)[1][range(len(ya)), ya]).mean()
        print(f"époque {epoque:2d}  coût {J:.3f}  exactitude test {(avant(Xt)[1].argmax(1) == yt).mean():.3f}")
''', "reseau.py", size="xs") + co("key", "Tout est là", "Passage avant, coût, passage arrière, mise à jour. Les bibliothèques automatisent le passage arrière, mais la boucle reste la même."))
S.section("Vérifier son passage arrière",
    lead("Une erreur de signe ou de transposée ne provoque pas toujours de message : le réseau apprend mal, sans rien dire.")
    + steps_row([("Peu de poids", "un réseau minuscule"), ("Différences finies", "(J(w+ε) − J(w−ε)) / 2ε"), ("Comparer", "écart relatif sous 10⁻⁶"), ("Sur-apprendre", "20 exemples doivent être appris par cœur")])
    + co("tip", "Le test des 20 exemples", "Un réseau correct atteint une erreur presque nulle sur 20 exemples. S’il n’y arrive pas, il y a un bug ou un mauvais réglage."))
S.vote("Gradient bloqué", "Pour un exemple, un neurone ReLU reçoit z = −2. Que vaut le gradient transmis à ses poids pour cet exemple ?", ["−2", "0", "1", "Cela dépend du taux d’apprentissage"], "B", "La pente de ReLU est nulle pour z < 0 : rien ne passe. Si c’est le cas pour tous les exemples, le neurone n’apprend plus.")
S.exercise(1, "Un graphe à deux chemins", "<p>Soit f = x × (x + 1) avec x = 3, vu comme a = x + 1 puis f = x × a. Calculez ∂f/∂x par rétropropagation.</p>", corr(["Avant : a = 4, f = 12.", "Chemin direct : ∂f/∂x = a = 4.", "Par a : ∂f/∂a = x = 3, puis ∂a/∂x = 1, soit 3.", "On additionne : 4 + 3."], "7 ; vérification : f = x² + x, f′ = 2x + 1 = 7"), 6)
S.exercise(2, "Refaire le calcul", "<p>Reprenez le réseau h = ReLU(w₁x), ŷ = w₂h avec x = 1, w₁ = 2, w₂ = −1, y = 1. Donnez les deux gradients.</p>", corr(["Avant : z = 2, h = 2, ŷ = −2, J = 9.", "∂J/∂ŷ = 2 × (−3) = −6", "∂J/∂w₂ = −6 × 2 = −12", "∂J/∂h = −6 × (−1) = 6, puis ∂J/∂w₁ = 6 × 1 × 1 = 6"], "∂J/∂w₁ = 6 et ∂J/∂w₂ = −12"), 8)
S.exercise(3, "Écrire autograd", "<p>Écrivez une petite classe qui se souvient de ses calculs et propage les gradients. Vérifiez-la sur f = x × (x + 1) en x = 3.</p>", demo('''
class Valeur:
    def __init__(self, v, parents=()):
        self.v, self.grad, self.parents = v, 0.0, parents        # parents : (valeur, dérivée locale)

    def __add__(self, o):
        o = o if isinstance(o, Valeur) else Valeur(o)
        return Valeur(self.v + o.v, ((self, 1), (o, 1)))

    def __mul__(self, o):
        o = o if isinstance(o, Valeur) else Valeur(o)
        return Valeur(self.v * o.v, ((self, o.v), (o, self.v)))

    def backward(self):
        ordre, vus = [], set()
        def visiter(n):
            if id(n) not in vus:
                vus.add(id(n))
                for p, _ in n.parents: visiter(p)
                ordre.append(n)
        visiter(self)
        self.grad = 1.0
        for n in reversed(ordre):                               # de la sortie vers les entrées
            for p, locale in n.parents:
                p.grad += n.grad * locale                       # les chemins s'additionnent

x = Valeur(3.0)
f = x * (x + 1)
f.backward()
print("f =", f.v, "  df/dx =", x.grad)
''', "mini_autograd.py", size="xs")
    + co("key", "À retenir", "On retrouve 7, comme à l’exercice 1. PyTorch fait la même chose avec des tenseurs. Le <code>+=</code> explique aussi pourquoi il faut appeler <code>zero_grad()</code> avant chaque pas."), 15)
S.section("Projet · étape 2", project("Votre réseau NumPy apprend.", ['Ajoutez le passage arrière à la classe <code>Reseau</code>.', 'Vérifiez chaque gradient par différences finies, sur trois exemples.', 'Entraînez sur <code>load_digits</code>, par lots de 32.', 'Tracez l’erreur d’entraînement et de test.'],
    "vous dépassez 95 % d’exactitude sur le test, sans bibliothèque de deep learning."), tag="Projet")
S.section("L’essentiel", ul(["Avant : on calcule et on garde les valeurs intermédiaires.", "Arrière : on multiplie les dérivées locales, on additionne les chemins.", "Softmax et entropie croisée : gradient = probabilités − réponses.", "On teste avec les différences finies et sur 20 exemples."]), tag="Résumé")

QUIZ = [
    ("Quel est l’avantage de la rétropropagation sur les différences finies ?", ["Elle donne des gradients approchés, mais avec moins de mémoire", "Elle donne tous les gradients pour quelques fois le coût d’un passage avant", "Elle trouve le minimum global", "Elle supprime le sur-apprentissage"], 1, "Les différences finies demandent des passages supplémentaires pour chaque poids."),
    ("Dans f = a × b avec a = 5 et b = −2, le gradient reçu vaut 3. Quel gradient va vers a ?", ["15", "−6", "−2", "3"], 1, "On multiplie par l’autre entrée : 3 × (−2) = −6."),
    ("Une valeur est utilisée à deux endroits du graphe. Que fait-on de ses gradients ?", ["On garde le plus grand", "On les additionne", "On les multiplie", "On prend leur moyenne"], 1, "C’est la règle de la chaîne à plusieurs chemins."),
    ("Softmax donne (0,7 ; 0,2 ; 0,1) et la bonne classe est la première. Quel est le gradient par rapport aux scores ?", ["(0,3 ; 0,2 ; 0,1)", "(−0,3 ; 0,2 ; 0,1)", "(0,7 ; 0,2 ; 0,1)", "(1 ; 0 ; 0)"], 1, "Probabilités − réponses = (0,7 − 1 ; 0,2 ; 0,1)."),
    ("Un réseau n’arrive pas à apprendre 20 exemples par cœur. Que soupçonner ?", ["Un manque de données", "Une erreur dans le code ou un mauvais réglage", "Une fuite de données", "Un réseau trop grand pour si peu d’exemples"], 1, "Sur 20 exemples, un réseau correct doit pouvoir atteindre une erreur presque nulle."),
]
