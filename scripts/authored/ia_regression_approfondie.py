"""IA · Régression approfondie : modèles, optimisation, régularisation."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Rng, Session,
                 caption, cards, co, code, cols, corr, eq, esc, legend, lead, lstsq, mse, num, qbox, reveal, stack,
                 steps_row, tbl, traced_code, ul)
from mathml import eqm, tex

S = Session(
    "intelligence-artificielle",
    "regression-approfondie",
    "Régression approfondie : optimiser et régulariser",
    "Régression multiple en matrices, mise à l’échelle, descente stochastique, sur-apprentissage, Ridge, Lasso et Elastic Net",
)

# ----------------------------------------------------------------------------------------------
S.section(
    "Où en sommes-nous, et où allons-nous ?",
    steps_row([
        ("Une variable", "La droite des moindres carrés, vue en séance précédente"),
        ("Plusieurs variables", "Le même modèle, écrit avec des matrices"),
        ("Optimiser", "Équation normale, gradient, gradient stochastique"),
        ("Généraliser", "Sur-apprentissage, biais et variance, régularisation"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "écrire une régression multiple sous la forme <b>ŷ = Xw</b> et la résoudre par l’<b>équation normale</b> ;",
        "expliquer pourquoi on <b>standardise</b> les variables avant une descente de gradient ;",
        "distinguer gradient <b>complet</b>, <b>stochastique</b> et par <b>mini-lots</b> ;",
        "reconnaître un modèle en <b>sur-apprentissage</b> à partir des erreurs d’entraînement et de validation ;",
        "choisir entre <b>Ridge</b>, <b>Lasso</b> et <b>Elastic Net</b>, et régler λ par validation croisée.",
    ])),
    notes="La séance précédente a posé la régression linéaire simple : une droite, deux paramètres, la MSE, la "
    "solution des moindres carrés et une première descente de gradient. Aujourd’hui on passe à l’échelle : plusieurs "
    "variables, de grands jeux de données, et surtout la question qui compte en pratique, celle de la généralisation.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("La régression multiple, en matrices", "Un modèle, autant de variables qu’on veut")

S.section(
    "Plusieurs variables, un seul modèle",
    cols(
        stack(
            lead("Le prix d’un appartement ne dépend pas que de sa surface. On ajoute des variables, et le modèle "
                 "reste une <b>somme pondérée</b>."),
            eqm(r"\hat{y} = w_0 + w_1 x_1 + w_2 x_2 + \dots + w_p x_p"),
            co("def", "Lire les poids", "<p><b>w<sub>j</sub></b> est la variation de ŷ quand x<sub>j</sub> augmente "
               "de 1, <b>les autres variables restant fixes</b>. C’est un effet « toutes choses égales par ailleurs ».</p>"),
        ),
        stack(
            tbl(["Surface (m²)", "Chambres", "Distance (km)", "Prix (k€)"],
                [["45", "1", "2,0", "182"], ["62", "2", "4,5", "215"], ["80", "3", "1,2", "330"],
                 ["95", "3", "6,0", "305"], ["120", "4", "3,1", "455"]], cls="c"),
            co("warn", "Attention aux unités", "Un poids n’est comparable à un autre que si les variables sont "
               "sur la même échelle. 0,8 k€ par m² et 25 k€ par chambre ne disent rien de leur importance relative.",
               tight=True),
        ),
    ),
    tag="Cours",
)

# Matrix figure: X (4×2) · w (2×1) = ŷ (4×1), hand example x = 1..4, y = 2, 3, 5, 6.
xs, ys = [1, 2, 3, 4], [2, 3, 5, 6]
w_hand = lstsq([[1, x] for x in xs], ys)  # [0.5, 1.4]


def matrix_figure():
    cell, gap = 46, 4
    parts = []

    def box(x, y, txt, fill="#fff", stroke=LINE, colour=INK, w=cell):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{cell - 8}" rx="2" fill="{fill}" stroke="{stroke}"/>'
                f'<text x="{x + w / 2}" y="{y + (cell - 8) / 2}" font-size="17" text-anchor="middle" '
                f'dominant-baseline="central" style="fill:{colour}" font-weight="600">{txt}</text>')

    X0, Y0 = 40, 50
    parts.append(f'<text x="{X0 + cell}" y="24" font-size="15" text-anchor="middle" style="fill:{INK2}">X</text>')
    for i, x in enumerate(xs):
        parts.append(box(X0, Y0 + i * cell, "1", CANVAS))
        parts.append(box(X0 + cell + gap, Y0 + i * cell, str(x)))
    WX = X0 + 2 * cell + 60
    parts.append(f'<text x="{WX - 30}" y="{Y0 + 2 * cell - 4}" font-size="26" text-anchor="middle" style="fill:{INK3}">×</text>')
    parts.append(f'<text x="{WX + cell / 2}" y="24" font-size="15" text-anchor="middle" style="fill:{INK2}">w</text>')
    parts.append(box(WX, Y0 + cell, "w₀"))
    parts.append(box(WX, Y0 + 2 * cell, "w₁"))
    YX = WX + cell + 60
    parts.append(f'<text x="{YX - 30}" y="{Y0 + 2 * cell - 4}" font-size="26" text-anchor="middle" style="fill:{INK3}">=</text>')
    parts.append(f'<text x="{YX + 60}" y="24" font-size="15" text-anchor="middle" style="fill:{INK2}">ŷ</text>')
    svg = "".join(parts)
    anim = []
    for i, x in enumerate(xs):
        st = i + 1
        y = Y0 + i * cell
        hl = (f'<rect x="{X0 - 4}" y="{y - 4}" width="{2 * cell + gap + 8}" height="{cell}" rx="3" fill="none" '
              f'stroke="{AMBER}" stroke-width="2.5"/>'
              f'<rect x="{WX - 4}" y="{Y0 + cell - 4}" width="{cell + 8}" height="{2 * cell}" rx="3" fill="none" '
              f'stroke="{AMBER}" stroke-width="2.5"/>')
        anim.append(f'<g class="rv" data-step="{st}" data-until="{st + 1}">{hl}</g>')
        anim.append(f'<g class="rv" data-step="{st}">{box(YX, y, f"w₀ + {x}·w₁", "#fff", NAVY, NAVY, w=120)}</g>')
    return f'<svg class="fig" viewBox="0 0 520 260" role="img" aria-label="Produit matrice-vecteur">{svg}{"".join(anim)}</svg>'


S.section(
    "Écrire le modèle avec des matrices",
    cols(
        stack(
            matrix_figure(),
            caption("Chaque ligne de X est un exemple, précédé d’un 1 pour l’ordonnée à l’origine. "
                    "Le produit ligne × poids donne une prédiction."),
        ),
        stack(
            eqm(r"\hat{\b{y}} = \b{X}\,\b{w}", "", step=1),
            co("def", "Les dimensions", "<p><b>X</b> : n × (p + 1), une ligne par exemple, une colonne par variable "
               "plus la colonne de 1.<br><b>w</b> : (p + 1) × 1.<br><b>ŷ, y</b> : n × 1.</p>", tight=True),
            eqm(r"\text{MSE}(\b{w}) = \frac{1}{n}\,\|\b{y} - \b{X}\b{w}\|^2", step=4),
        ),
        c="1.1fr 1fr",
    ),
    tag="Animé",
    notes="Faire le produit à la main pour la première ligne, puis laisser l’animation remplir les autres. Insister : "
    "la colonne de 1 est ce qui permet d’écrire w₀ dans le même produit que les autres poids.",
)

S.section(
    "L’équation normale",
    cols(
        stack(
            lead("Comme en dimension 1, on annule la dérivée de l’erreur. Le calcul tient en trois lignes."),
            corr([
                "Gradient de la MSE : " + tex(r"\nabla\text{MSE}(\b{w}) = -\frac{2}{n}\,\b{X}^\T(\b{y} - \b{X}\b{w})") + ".",
                "On l’annule : " + tex(r"\b{X}^\T\b{X}\,\b{w} = \b{X}^\T\b{y}") + ". Ce sont les <b>équations normales</b>.",
                "Si XᵀX est inversible : " + tex(r"\b{w}^* = (\b{X}^\T\b{X})^{-1}\,\b{X}^\T\b{y}") + ".",
            ]),
        ),
        stack(
            co("key", "À retenir", "Une seule formule, aucune itération, aucun taux d’apprentissage : la solution exacte."),
            co("warn", "Les limites", ul([
                "inverser XᵀX coûte de l’ordre de <b>p³</b> opérations : lent quand p dépasse quelques milliers ;",
                "si deux variables sont (presque) proportionnelles, XᵀX est <b>non inversible</b> ou mal conditionnée ;",
                "il faut toutes les données en mémoire.",
            ])),
        ),
    ),
    tag="Cours",
)

S.section(
    "Calcul à la main : quatre points",
    cols(
        stack(
            qbox(f"<b>Données :</b> x = 1, 2, 3, 4 et y = 2, 3, 5, 6. On cherche ŷ = w₀ + w₁x."),
            tbl(["Étape", "Calcul", "Résultat"], [
                ["XᵀX", tex(r"\mat{n & \sum x \\ \sum x & \sum x^2}"), tex(r"\mat{4 & 10 \\ 10 & 30}")],
                ["Xᵀy", tex(r"\mat{\sum y \\ \sum x y}"), tex(r"\mat{16 \\ 47}")],
                ["det", "4 × 30 − 10 × 10", "20"],
                ["(XᵀX)⁻¹", "diagonale échangée, signes changés", tex(r"\frac{1}{20}\mat{30 & -10 \\ -10 & 4}")],
                ["w*", tex(r"\frac{1}{20}\mat{30 \times 16 - 10 \times 47 \\ -10 \times 16 + 4 \times 47}"),
                 tex(rf"\mat{{{num(w_hand[0])} \\ {num(w_hand[1])}}}")],
            ], cls="c", steps=[1, 2, 3, 4, 5]),
        ),
        stack(
            (lambda p: (p.axes(xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 2, 4, 6, 8], xlabel="x", ylabel="y"),
                        p.dots(list(zip(xs, ys))),
                        p.fn(lambda x: w_hand[0] + w_hand[1] * x, NAVY, step=5),
                        p.text(4.6, w_hand[0] + w_hand[1] * 4.6 + 0.5, f"ŷ = {num(w_hand[0])} + {num(w_hand[1])}x",
                               anchor="end", fill=NAVY, step=5))[0].svg())(
                Plot(0, 5, 0, 8, w=440, h=320, label="Droite des moindres carrés sur quatre points")),
            co("ex", "Vérification", f"ŷ(1) = 1,9 ; ŷ(2) = 3,3 ; ŷ(3) = 4,7 ; ŷ(4) = 6,1. "
               "Les résidus 0,1 ; −0,3 ; 0,3 ; −0,1 ont une somme nulle, comme toujours avec une constante.",
               tight=True),
        ),
    ),
    tag="Exécution pas à pas",
)

S.exercise(
    1, "L’équation normale à la main",
    qbox("<b>Données :</b> x = 0, 1, 2, 3 et y = 1, 3, 4, 6.")
    + ul(["Calculez XᵀX et Xᵀy.", "Inversez XᵀX (matrice 2 × 2 : échanger la diagonale, changer le signe "
          "des autres termes, diviser par le déterminant).", "Déduisez w₀ et w₁, puis la prédiction pour x = 5."]),
    corr([
        tex(r"\b{X}^\T\b{X} = \mat{4 & 6 \\ 6 & 14}") + " et " + tex(r"\b{X}^\T\b{y} = \mat{14 \\ 0+3+8+18} = \mat{14 \\ 29}") + ".",
        "det = 4 × 14 − 6 × 6 = 20, donc " + tex(r"(\b{X}^\T\b{X})^{-1} = \frac{1}{20}\mat{14 & -6 \\ -6 & 4}") + ".",
        tex(r"\b{w} = \frac{1}{20}\mat{14 \times 14 - 6 \times 29 \\ -6 \times 14 + 4 \times 29} = \frac{1}{20}\mat{22 \\ 32} = \mat{1,1 \\ 1,6}") + ".",
    ], "ŷ = 1,1 + 1,6x, et pour x = 5 : ŷ = 9,1.")
    + code("""import numpy as np

X = np.array([[1, 0], [1, 1], [1, 2], [1, 3]])
y = np.array([1, 3, 4, 6])
w = np.linalg.solve(X.T @ X, X.T @ y)   # plus stable que inv()
print(np.round(w, 2))""", "equation_normale.py", "[1.1 1.6]"),
    minutes=12,
    notes="Faire remarquer qu’on n’inverse jamais explicitement en pratique : on résout le système XᵀXw = Xᵀy.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Optimiser à grande échelle", "Quand la formule fermée ne suffit plus")

S.section(
    "Équation normale ou descente de gradient ?",
    tbl(["", "Équation normale", "Descente de gradient"], [
        ["Principe", "Résoudre XᵀXw = Xᵀy", "Petits pas dans la direction −∇MSE"],
        ["Hyperparamètres", "Aucun", "Taux α, nombre d’itérations"],
        ["Coût", "≈ n·p² + p³", "≈ n·p par itération"],
        ["Beaucoup de variables (p grand)", "Lent", "Adapté"],
        ["Beaucoup d’exemples (n grand)", "Données en mémoire", "Par lots : adapté"],
        ["Autres modèles (logistique, réseaux)", "N’existe pas", "Toujours applicable"],
    ], cls="c")
    + co("key", "En pratique", "scikit-learn résout <code class=\"i\">LinearRegression</code> par une "
         "décomposition (formule exacte) ; dès que le modèle n’a plus de solution fermée, c’est le gradient qui travaille.",
         tight=True),
    tag="Cours",
)


# Gradient descent on f(w) = (w1² + k·w2²)/2, unscaled (k = 12) vs scaled (k = 1).
def gd_path(k, alpha, start=(-4.0, 1.6), n=14):
    w1, w2 = start
    out = [(w1, w2)]
    for _ in range(n):
        w1, w2 = w1 - alpha * w1, w2 - alpha * k * w2
        out.append((w1, w2))
    return out


def contour_plot(k, alpha, title, colour):
    p = Plot(-4.6, 1.2, -2.0, 2.0, w=380, h=300, pad=(16, 12, 28, 16), label=title)
    for c in (0.5, 2, 4.5, 8, 12.5):
        pts = [(math.sqrt(2 * c) * math.cos(t / 60 * 2 * math.pi), math.sqrt(2 * c / k) * math.sin(t / 60 * 2 * math.pi))
               for t in range(61)]
        p.line(pts, "#C6D2DE", 1.2)
    p.dots([(0, 0)], INK, r=4)
    path = gd_path(k, alpha)
    p.dots([path[0]], colour, r=5)
    for i in range(1, len(path)):
        p.line([path[i - 1], path[i]], colour, 2.2, step=i)
        p.dots([path[i]], colour, r=3.5, step=i)
    p.text(-4.4, 1.8, title, size=14, fill=INK2, weight=600)
    return p.svg(), path


svg_raw, path_raw = contour_plot(12, 0.15, "Variables brutes", RED)
svg_std, path_std = contour_plot(1, 0.6, "Variables standardisées", GREEN)
S.section(
    "Mettre les variables à l’échelle",
    cols(stack(svg_raw, caption(f"Vallée étroite : le gradient zigzague, et après 14 pas on est encore à "
                                f"w₁ = {num(path_raw[-1][0])}.")),
         stack(svg_std, caption(f"Vallée ronde : chaque pas va droit au minimum ; après 14 pas, "
                                f"w₁ = {num(path_std[-1][0], 4)}."))),
    tag="Animé",
)
S.section(
    "Standardiser : la recette",
    cols(
        stack(
            eqm(r"z = \frac{x - \mu}{\sigma}", ""),
            lead("Chaque variable est centrée (moyenne 0) et réduite (écart-type 1). Les courbes de niveau de l’erreur "
                 "deviennent plus rondes, et un seul taux α convient à toutes les directions."),
        ),
        stack(
            co("warn", "La fuite de données", "μ et σ se calculent sur l’<b>entraînement seulement</b>, puis s’appliquent "
               "telles quelles à la validation et au test. Les calculer sur toutes les données, c’est laisser filtrer "
               "de l’information du test."),
            code("""from sklearn.preprocessing import StandardScaler

scaler = StandardScaler().fit(X_train)   # μ et σ du train
X_train_s = scaler.transform(X_train)
X_test_s = scaler.transform(X_test)      # mêmes μ, σ""", "standardiser.py"),
        ),
    ),
    tag="Méthode",
)


# Learning rate on f(w) = (w − 3)².
def lr_plot(alpha, title, colour):
    p = Plot(-1.5, 7.5, -1, 18, w=300, h=260, pad=(14, 10, 26, 14), label=title)
    p.fn(lambda w: (w - 3) ** 2, "#9DB1C6", 2)
    w = 0.0
    pts = [(w, (w - 3) ** 2)]
    for _ in range(6):
        w = w - alpha * 2 * (w - 3)
        pts.append((w, (w - 3) ** 2))
    p.dots([pts[0]], colour, r=5)
    for i in range(1, len(pts)):
        a, b = pts[i - 1], pts[i]
        if -1.5 <= b[0] <= 7.5 and b[1] <= 18:
            p.line([a, b], colour, 2, step=i)
            p.dots([b], colour, r=4, step=i)
    p.text(-1.3, 17, title, size=13, fill=INK2, weight=600)
    return p.svg(), pts


lr = [lr_plot(0.05, "α = 0,05 : trop petit", AMBER), lr_plot(0.4, "α = 0,4 : bien réglé", GREEN),
      lr_plot(1.05, "α = 1,05 : diverge", RED)]
S.section(
    "Le taux d’apprentissage, vu de près",
    cols(*[s for s, _ in lr], c="1fr 1fr 1fr", gap=16)
    + caption(f"Six pas sur f(w) = (w − 3)², depuis w = 0. Avec α = 0,05 on n’atteint que w = {num(lr[0][1][-1][0])} ; "
              f"avec α = 0,4, w = {num(lr[1][1][-1][0], 3)} ; avec α = 1,05 chaque pas dépasse le minimum un peu plus "
              f"loin (w = {num(lr[2][1][-1][0])}).")
    + co("tip", "Le réflexe", "Tracer l’erreur au fil des itérations. Elle stagne : augmenter α. Elle oscille ou "
         "explose : le diminuer. Elle baisse régulièrement : c’est bon.", tight=True),
    tag="Animé",
)

# Batch vs stochastic: y = 2x + 1 + noise.
rng = Rng(11)
data = [(x, 2 * x + 1 + rng.gauss(0, 0.6)) for x in [rng.uniform(-2, 2) for _ in range(40)]]


def full_loss(w0, w1):
    return sum((w0 + w1 * x - y) ** 2 for x, y in data) / len(data)


def batch_curve(alpha=0.1, n=40):
    w0 = w1 = 0.0
    out = [full_loss(w0, w1)]
    for _ in range(n):
        g0 = sum(2 * (w0 + w1 * x - y) for x, y in data) / len(data)
        g1 = sum(2 * (w0 + w1 * x - y) * x for x, y in data) / len(data)
        w0, w1 = w0 - alpha * g0, w1 - alpha * g1
        out.append(full_loss(w0, w1))
    return out


def sgd_curve(alpha=0.05, n=40, batch=1, seed=5):
    r = Rng(seed)
    w0 = w1 = 0.0
    out = [full_loss(w0, w1)]
    for _ in range(n):
        idx = [int(r.uniform(0, len(data))) for _ in range(batch)]
        g0 = sum(2 * (w0 + w1 * data[i][0] - data[i][1]) for i in idx) / batch
        g1 = sum(2 * (w0 + w1 * data[i][0] - data[i][1]) * data[i][0] for i in idx) / batch
        w0, w1 = w0 - alpha * g0, w1 - alpha * g1
        out.append(full_loss(w0, w1))
    return out


bc, sc, mc = batch_curve(), sgd_curve(), sgd_curve(alpha=0.08, batch=8, seed=9)
top = max(bc[0], sc[0]) * 1.05
p = Plot(0, 40, 0, top, w=760, h=320, label="Erreur au fil des mises à jour")
p.axes(xticks=[0, 10, 20, 30, 40], yticks=[0, 2, 4, 6, 8][: int(top // 2) + 1], xlabel="mises à jour", ylabel="MSE")
p.line(list(enumerate(bc)), NAVY, 2.5, step=1)
p.line(list(enumerate(sc)), AMBER, 2, step=2)
p.line(list(enumerate(mc)), GREEN, 2.2, step=3)
S.section(
    "Gradient complet, stochastique, par mini-lots",
    stack(
        cards([
            ("Complet (batch)", "Le gradient moyen sur les n exemples, à chaque pas. Précis, mais chaque pas coûte n calculs.", NAVY,
             "g = moyenne sur n"),
            ("Stochastique (SGD)", "Un exemple tiré au hasard par pas. Pas très bruités, mais immédiats : on progresse dès le premier exemple.", AMBER,
             "g = un exemple"),
            ("Mini-lots", "Quelques dizaines d’exemples par pas : le compromis standard, et celui des réseaux de neurones.", GREEN,
             "g = moyenne sur b"),
        ], small=True),
        p.svg(),
        legend([(NAVY, "complet, α = 0,1", "line"), (AMBER, "stochastique, α = 0,05", "line"), (GREEN, "mini-lots de 8, α = 0,08", "line")]),
        caption("Même problème (40 points, y ≈ 2x + 1) : la courbe stochastique descend en zigzag, celle des mini-lots "
                "est plus lisse. Calculé par le script de la séance."),
    ),
    tag="Animé",
)

S.exercise(
    2, "Deux pas de gradient stochastique",
    qbox("<b>Modèle :</b> ŷ = w₀ + w₁x, perte d’un exemple (ŷ − y)², α = 0,1, départ w₀ = w₁ = 0.")
    + ul(["Pas 1 avec l’exemple (x = 2, y = 5).", "Pas 2 avec l’exemple (x = 1, y = 2).",
          "Rappel : ∂/∂w₀ = 2(ŷ − y) et ∂/∂w₁ = 2(ŷ − y)·x."]),
    corr([
        "Pas 1 : ŷ = 0, erreur ŷ − y = −5. Gradients : −10 et −20. Donc w₀ = 0 + 1 = 1 et w₁ = 0 + 2 = 2.",
        "Pas 2 : ŷ = 1 + 2 × 1 = 3, erreur = 1. Gradients : 2 et 2. Donc w₀ = 1 − 0,2 = 0,8 et w₁ = 2 − 0,2 = 1,8.",
        "Le second pas a corrigé le premier, trop grand pour cet exemple : c’est le zigzag du gradient stochastique.",
    ], "après deux pas, w₀ = 0,8 et w₁ = 1,8.")
    + traced_code("""w0, w1, alpha = 0.0, 0.0, 0.1
for x, y in [(2, 5), (1, 2)]:
    err = (w0 + w1 * x) - y
    w0 = w0 - alpha * 2 * err
    w1 = w1 - alpha * 2 * err * x
    print(round(w0, 2), round(w1, 2))""", "sgd.py", [
        (0, "Initialisation : w₀ = w₁ = 0, α = 0,1."),
        (2, "Premier exemple (2, 5) : err = 0 − 5 = −5."),
        (3, "w₀ = 0 − 0,1 × 2 × (−5) = 1."),
        (4, "w₁ = 0 − 0,1 × 2 × (−5) × 2 = 2."),
        (2, "Second exemple (1, 2) : err = (1 + 2) − 2 = 1."),
        (4, "w₀ = 0,8 et w₁ = 1,8 : affichés à la fin du second tour."),
    ], out="1.0 2.0\n0.8 1.8"),
    minutes=10,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Quand le modèle épouse trop les données", "Sous-apprentissage, sur-apprentissage, biais et variance")

S.section(
    "Régression polynomiale : fabriquer des variables",
    cols(
        stack(
            lead("Une droite ne suit pas une courbe. Astuce : on ajoute x², x³… comme de <b>nouvelles variables</b>."),
            eqm(r"\hat{y} = w_0 + w_1 x + w_2 x^2 + \dots + w_d x^d"),
            co("key", "Toujours une régression linéaire", "Le modèle est non linéaire en x mais <b>linéaire en w</b> : "
               "les moindres carrés et l’équation normale s’appliquent tels quels, avec X = [1, x, x², …, x<sup>d</sup>]."),
        ),
        code("""from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline

modele = make_pipeline(PolynomialFeatures(degree=3),
                       LinearRegression())
modele.fit(X_train, y_train)""", "polynomiale.py"),
    ),
    tag="Cours",
)

# Polynomial fits on noisy sin(2πx).
rng = Rng(3)
f_true = lambda x: math.sin(2 * math.pi * x)
train_x = [i / 9 for i in range(10)]
train = [(x, f_true(x) + rng.gauss(0, 0.22)) for x in train_x]
val = [(x, f_true(x) + rng.gauss(0, 0.22)) for x in [rng.uniform(0.02, 0.98) for _ in range(30)]]


def poly_fit(points, d, lam=0.0):
    X = [[x ** j for j in range(d + 1)] for x, _ in points]
    return lstsq(X, [y for _, y in points], lam)


def poly(w):
    return lambda x: sum(c * x ** j for j, c in enumerate(w))


fits = {d: poly_fit(train, d) for d in range(0, 10)}
err_tr = {d: mse([y for _, y in train], [poly(fits[d])(x) for x, _ in train]) for d in fits}
err_va = {d: mse([y for _, y in val], [poly(fits[d])(x) for x, _ in val]) for d in fits}

p = Plot(0, 1, -1.8, 1.8, w=760, h=340, label="Trois degrés de polynôme")
p.axes(xticks=[0, 0.5, 1], yticks=[-1.5, 0, 1.5], xlabel="x", ylabel="y")
p.fn(f_true, "#C6D2DE", 2, dash="6 5")
p.dots(train, INK, r=5.5)
p.fn(poly(fits[1]), AMBER, 2.6, step=1)
p.fn(poly(fits[3]), GREEN, 2.6, step=2)
p.fn(poly(fits[9]), RED, 2.4, step=3)
S.section(
    "Degré 1, 3, 9 : trop simple, juste, trop souple",
    stack(
        p.svg(),
        legend([("#9DB1C6", "fonction réelle sin(2πx)", "line"), (AMBER, "degré 1", "line"), (GREEN, "degré 3", "line"),
                (RED, "degré 9", "line")]),
        tbl(["Degré", "MSE entraînement", "MSE validation", "Diagnostic"], [
            ["1", num(err_tr[1], 3), num(err_va[1], 3), "sous-apprentissage : erreurs hautes partout"],
            ["3", num(err_tr[3], 3), num(err_va[3], 3), "bon compromis"],
            ["9", num(err_tr[9], 3), num(err_va[9], 3), "sur-apprentissage : passe par chaque point, se trompe ailleurs"],
        ], cls="c", steps=[1, 2, 3]),
    ),
    tag="Animé",
    notes="Dix points d’entraînement tirés de sin(2πx) avec du bruit, trente points de validation. Le polynôme de degré 9 "
    "a dix coefficients pour dix points : il les interpole exactement (erreur d’entraînement nulle) et oscille entre eux.",
)

top = max(err_va[d] for d in range(10)) * 1.08
top = min(top, 1.2)
p = Plot(0, 9, 0, top, w=760, h=320, label="Erreur selon le degré")
p.axes(xticks=list(range(10)), yticks=[0, 0.25, 0.5, 0.75, 1.0][: int(top / 0.25) + 1], xlabel="degré du polynôme", ylabel="MSE",
       fmt=lambda v: num(v, 2))
p.line([(d, err_tr[d]) for d in range(10)], NAVY, 2.6, step=1)
p.dots([(d, err_tr[d]) for d in range(10)], NAVY, r=4.5, step=1)
p.line([(d, min(err_va[d], top)) for d in range(10)], RED, 2.6, step=2)
p.dots([(d, min(err_va[d], top)) for d in range(10)], RED, r=4.5, step=2)
best = min(range(10), key=lambda d: err_va[d])
p.rect(best - 0.4, 0, 0.8, top, GREEN, 0.10, step=3)
p.text(best, top * 0.93, "meilleur degré", anchor="middle", fill=GREEN, size=13, weight=600, step=3)
S.section(
    "Erreur d’entraînement, erreur de validation",
    stack(
        p.svg(),
        legend([(NAVY, "entraînement", "line"), (RED, "validation", "line")]),
        co("key", "La signature du sur-apprentissage", "L’erreur d’entraînement baisse toujours avec la complexité. "
           "L’erreur de validation baisse, puis <b>remonte</b> : l’écart entre les deux courbes mesure ce que le modèle "
           f"a appris par cœur. Ici, le minimum de validation est au degré {best}.", tight=True),
    ),
    tag="Animé",
)


def target(cx, cy, title, spread, offset, seed):
    r = Rng(seed)
    out = [f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{c}" stroke-width="1.5"/>'
           for rr, c in ((70, LINE), (47, LINE), (24, LINE))]
    out.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="{INK}"/>')
    for _ in range(9):
        x = cx + offset[0] + r.gauss(0, spread)
        y = cy + offset[1] + r.gauss(0, spread)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{NAVY}" stroke="#fff" stroke-width="1.5"/>')
    out.append(f'<text x="{cx}" y="{cy + 92}" font-size="14" text-anchor="middle" style="fill:{INK2}" font-weight="600">{title}</text>')
    return "".join(out)


dart = ('<svg class="fig" viewBox="0 0 760 220" role="img" aria-label="Biais et variance">'
        + target(95, 90, "biais faible, variance faible", 6, (0, 0), 1)
        + target(285, 90, "biais faible, variance forte", 24, (0, 0), 2)
        + target(475, 90, "biais fort, variance faible", 6, (30, -22), 3)
        + target(665, 90, "biais fort, variance forte", 22, (28, -18), 4) + "</svg>")
S.section(
    "Biais et variance",
    stack(
        dart,
        cols(
            stack(
                eqm(r"\text{erreur moyenne} = \text{biais}^2 + \text{variance} + \text{bruit}"),
                ul(["<b>Biais</b> : l’erreur moyenne d’un modèle trop rigide, qui se trompe de la même façon quel que "
                    "soit l’échantillon (degré 1).",
                    "<b>Variance</b> : la sensibilité du modèle à l’échantillon ; un autre tirage donnerait une courbe "
                    "très différente (degré 9).",
                    "<b>Bruit</b> : l’erreur irréductible, présente dans les données elles-mêmes."]),
            ),
            co("tip", "Le compromis", "Augmenter la complexité baisse le biais et augmente la variance. On cherche le "
               "point où leur somme est minimale : c’est le creux de la courbe de validation."),
        ),
    ),
    tag="Cours",
)

S.exercise(
    3, "Diagnostiquer quatre modèles",
    tbl(["Modèle", "MSE entraînement", "MSE validation"],
        [["A", "4,10", "4,25"], ["B", "0,02", "3,90"], ["C", "0,85", "0,97"], ["D", "2,60", "1,10"]], cls="c")
    + ul(["Pour chaque modèle : sous-apprentissage, sur-apprentissage, ou bon compromis ?",
          "Le modèle D a une erreur de validation plus basse que celle d’entraînement. Est-ce possible ? Que vérifier ?"]),
    corr([
        "A : les deux erreurs sont hautes et proches. <b>Sous-apprentissage</b> (biais fort) : modèle trop simple.",
        "B : erreur d’entraînement quasi nulle, validation haute. <b>Sur-apprentissage</b> (variance forte).",
        "C : erreurs basses et proches. <b>Bon compromis</b>.",
        "D : possible par hasard sur une petite validation, mais suspect. Vérifier la séparation des données "
        "(fuite ?), la taille de la validation, et refaire l’estimation par validation croisée.",
    ], "A sous-apprend, B sur-apprend, C est le bon modèle, D doit être vérifié."),
    minutes=8,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Régulariser", "Ridge, Lasso et Elastic Net")

S.section(
    "Pénaliser les grands coefficients",
    cols(
        stack(
            lead("Un polynôme qui sur-apprend a des coefficients <b>énormes</b> qui se compensent. On ajoute à l’erreur "
                 "un terme qui coûte d’autant plus que les poids sont grands."),
            eqm(r"J(\b{w}) = \text{MSE}(\b{w}) + \lambda \sum_j w_j^2", step=1),
            eqm(r"\b{w}^* = (\b{X}^\T\b{X} + \lambda\b{I})^{-1}\,\b{X}^\T\b{y}", step=2),
        ),
        stack(
            co("def", "Ridge (pénalité L2)", "λ ≥ 0 règle la force de la pénalité. λ = 0 : moindres carrés ordinaires. "
               "λ très grand : tous les poids sont écrasés vers 0. On ne pénalise pas w₀."),
            co("tip", "Un bonus numérique", "Ajouter λI rend XᵀX + λI <b>toujours inversible</b> : Ridge règle aussi "
               "le problème des variables colinéaires.", tight=True),
        ),
    ),
    tag="Cours",
)

lams = [0.0, 1e-4, 1e-2]
p = Plot(0, 1, -1.8, 1.8, w=760, h=320, label="Ridge sur le polynôme de degré 9")
p.axes(xticks=[0, 0.5, 1], yticks=[-1.5, 0, 1.5], xlabel="x", ylabel="y")
p.fn(f_true, "#C6D2DE", 2, dash="6 5")
p.dots(train, INK, r=5.5)
ridge = {}
for i, (lam, colour) in enumerate(zip(lams, [RED, AMBER, GREEN]), 1):
    ridge[lam] = poly_fit(train, 9, lam)
    p.fn(poly(ridge[lam]), colour, 2.5, step=i, until=None if i == len(lams) else i + 1)
va_r = {lam: mse([y for _, y in val], [poly(ridge[lam])(x) for x, _ in val]) for lam in lams}
big = {lam: max(abs(c) for c in ridge[lam][1:]) for lam in lams}
S.section(
    "Ridge : l’effet de λ",
    stack(
        p.svg(),
        tbl(["λ", "plus grand |wⱼ|", "MSE validation"],
            [[num(lam, 4) if lam else "0", f"{big[lam]:,.0f}".replace(",", " "), num(va_r[lam], 3)] for lam in lams],
            cls="c", steps=[1, 2, 3]),
        caption("Même polynôme de degré 9, mêmes dix points. Avec un peu de pénalité, le plus grand coefficient passe de "
                "plusieurs centaines de milliers à une dizaine, et la courbe redevient raisonnable. Trop de pénalité "
                "(λ = 0,01) raidit de nouveau le modèle : l’erreur de validation remonte."),
    ),
    tag="Animé",
)

# Lasso and ridge paths on synthetic standardized data.
rng = Rng(21)
n, true_w = 60, [3.0, -2.0, 0.8, 0.0, 0.0]
Xs = [[rng.gauss() for _ in range(5)] for _ in range(n)]
Ys = [sum(a * b for a, b in zip(r, true_w)) + rng.gauss(0, 1.0) for r in Xs]
# standardize columns, centre y
for j in range(5):
    m = sum(r[j] for r in Xs) / n
    s = math.sqrt(sum((r[j] - m) ** 2 for r in Xs) / n)
    for r in Xs:
        r[j] = (r[j] - m) / s
my = sum(Ys) / n
Ys = [y - my for y in Ys]


def lasso(lam, iters=300):
    w = [0.0] * 5
    for _ in range(iters):
        for j in range(5):
            rho = sum(Xs[i][j] * (Ys[i] - sum(Xs[i][k] * w[k] for k in range(5) if k != j)) for i in range(n)) / n
            w[j] = math.copysign(max(abs(rho) - lam, 0.0), rho)  # columns have mean square 1
    return w


def ridge_w(lam):
    return lstsq(Xs, Ys, lam * n, penalize_first=True)


grid = [10 ** (-2 + 3.4 * i / 40) for i in range(41)]
lasso_paths = [lasso(l) for l in grid]
ridge_paths = [ridge_w(l * 10) for l in grid]
names = ["x₁ (vrai poids 3)", "x₂ (−2)", "x₃ (0,8)", "x₄ (0)", "x₅ (0)"]
colours = [NAVY, RED, GREEN, AMBER, VIOLET]


def path_plot(paths, title):
    p = Plot(-2, 1.4, -2.4, 3.3, w=380, h=300, pad=(40, 12, 26, 38), label=title)
    p.axes(xticks=[-2, -1, 0, 1], yticks=[-2, 0, 2], xlabel="log₁₀ λ", fmt=lambda v: num(v, 0))
    for j in range(5):
        p.line([(math.log10(l), w[j]) for l, w in zip(grid, paths)], colours[j], 2.4, step=j + 1)
    p.text(-1.9, 3.1, title, size=14, fill=INK2, weight=600)
    return p.svg()


zero_at = {}
for j in range(5):
    for l, w in zip(grid, lasso_paths):
        if abs(w[j]) < 1e-9:
            zero_at[j] = l
            break
S.section(
    "Lasso : des coefficients exactement nuls",
    stack(
        eqm(r"J(\b{w}) = \text{MSE}(\b{w}) + \lambda \sum_j |w_j|"),
        cols(path_plot(ridge_paths, "Ridge (L2)"), path_plot(lasso_paths, "Lasso (L1)")),
        legend([(c, nme, "line") for c, nme in zip(colours, names)]),
        co("key", "La différence qui compte", "Ridge rapproche tous les poids de 0 sans jamais les y amener. Lasso les "
           "<b>annule un par un</b> quand λ grandit : il fait de la <b>sélection de variables</b>. Ici, x₄ et x₅, "
           "sans effet réel, sont éliminés les premiers, dès λ ≈ "
           f"{num(min(zero_at.get(3, 1), zero_at.get(4, 1)), 2)}.", tight=True),
    ),
    tag="Animé",
    notes="Données simulées : 60 exemples, 5 variables standardisées, y = 3x₁ − 2x₂ + 0,8x₃ + bruit. Les chemins sont "
    "calculés par descente de coordonnées (Lasso) et par la formule fermée (Ridge).",
)


# Geometry: constrained optimum on the circle and the diamond for f(w) = (w − c)ᵀ A (w − c).
A = [[1.4, 0.4], [0.4, 1.0]]
cvec = (2.3, 1.4)
t = 1.0


def fq(w1, w2):
    d1, d2 = w1 - cvec[0], w2 - cvec[1]
    return A[0][0] * d1 * d1 + 2 * A[0][1] * d1 * d2 + A[1][1] * d2 * d2


def argmin_on(points):
    return min(points, key=lambda w: fq(*w))


circle_pts = [(t * math.cos(2 * math.pi * i / 3600), t * math.sin(2 * math.pi * i / 3600)) for i in range(3600)]
diamond_pts = []
for i in range(3600):
    s = 4 * i / 3600
    k, u = int(s), s - int(s)
    corners = [(t, 0), (0, t), (-t, 0), (0, -t), (t, 0)]
    a, b = corners[k], corners[k + 1]
    diamond_pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
opt_l2, opt_l1 = argmin_on(circle_pts), argmin_on(diamond_pts)


def ellipse(level, n=120):
    # eigen-decomposition of the 2×2 symmetric A
    a, b, d = A[0][0], A[0][1], A[1][1]
    tr, det = a + d, a * d - b * b
    l1 = tr / 2 + math.sqrt(tr * tr / 4 - det)
    l2 = tr / 2 - math.sqrt(tr * tr / 4 - det)
    v1 = (b, l1 - a)
    nv = math.hypot(*v1)
    v1 = (v1[0] / nv, v1[1] / nv)
    v2 = (-v1[1], v1[0])
    r1, r2 = math.sqrt(level / l1), math.sqrt(level / l2)
    return [(cvec[0] + r1 * math.cos(th) * v1[0] + r2 * math.sin(th) * v2[0],
             cvec[1] + r1 * math.cos(th) * v1[1] + r2 * math.sin(th) * v2[1])
            for th in [2 * math.pi * i / n for i in range(n + 1)]]


def geo_plot(region, opt, title, colour):
    p = Plot(-1.6, 3.4, -1.4, 2.6, w=380, h=300, pad=(12, 12, 12, 12), label=title)
    p.line([(-1.6, 0), (3.4, 0)], LINE, 1)
    p.line([(0, -1.4), (0, 2.6)], LINE, 1)
    p.raw(f'<path d="M' + "L".join(f"{p.sx(x):.1f},{p.sy(y):.1f}" for x, y in region[::30]) +
          f'Z" fill="{colour}" fill-opacity="0.12" stroke="{colour}" stroke-width="2"/>')
    p.dots([cvec], INK, r=4.5)
    p.text(cvec[0], cvec[1] + 0.22, "moindres carrés", size=12, fill=INK2, anchor="middle")
    lv = fq(*opt)
    for i, f in enumerate((0.15, 0.4, 0.7, 1.0), 1):
        p.line(ellipse(lv * f), STEEL, 1.6, step=i, dash="4 4" if f < 1 else None)
    p.dots([opt], colour, r=6.5, step=4)
    p.text(opt[0] + 0.12, opt[1] - 0.25, f"({num(opt[0])} ; {num(opt[1])})", size=12, fill=colour, weight=600, step=4)
    p.text(-1.5, 2.45, title, size=14, fill=INK2, weight=600)
    return p.svg()


S.section(
    "Pourquoi L1 annule-t-il des poids ?",
    stack(
        cols(geo_plot(circle_pts, opt_l2, "Contrainte L2 : un disque", NAVY),
             geo_plot(diamond_pts, opt_l1, "Contrainte L1 : un losange", RED)),
        caption("Les ellipses sont les niveaux de l’erreur, centrées sur la solution des moindres carrés. On les agrandit "
                "jusqu’à toucher la région permise : le point de contact est la solution régularisée. Le losange a des "
                "<b>coins sur les axes</b>, souvent touchés en premier : un des poids y vaut exactement 0."),
    ),
    tag="Animé",
    notes="Le point de contact est calculé (minimum de l’erreur quadratique sur le bord de chaque région), pas dessiné à "
    f"l’œil. Sur le disque il vaut ({num(opt_l2[0])} ; {num(opt_l2[1])}) ; sur le losange, il tombe sur le coin "
    f"({num(opt_l1[0])} ; {num(opt_l1[1])}) : w₂ est annulé.",
)

S.section(
    "Elastic Net, et le choix de λ",
    cols(
        stack(
            eqm(r"J(\b{w}) = \text{MSE}(\b{w}) + \lambda \left[ \rho \sum_j |w_j| + (1 - \rho) \sum_j w_j^2 \right]"),
            tbl(["", "Ridge", "Lasso", "Elastic Net"], [
                ["Pénalité", "L2", "L1", "mélange"],
                ["Poids nuls", "non", "oui", "oui"],
                ["Variables corrélées", "les garde ensemble", "en choisit une, au hasard", "les garde en groupe"],
                ["Quand ?", "beaucoup de petits effets", "peu de variables utiles", "variables nombreuses et corrélées"],
            ], cls="c"),
        ),
        stack(
            co("key", "λ se choisit par validation croisée", "On essaie une grille de valeurs (souvent logarithmique : "
               "10⁻⁴, 10⁻³, …, 10²) et on garde celle qui minimise l’erreur moyenne de validation."),
            code("""from sklearn.linear_model import RidgeCV, LassoCV

ridge = RidgeCV(alphas=np.logspace(-4, 2, 30)).fit(X, y)
lasso = LassoCV(cv=5).fit(X, y)
print(ridge.alpha_, lasso.alpha_)   # λ retenus""", "choisir_lambda.py"),
            co("warn", "Vocabulaire", "scikit-learn appelle λ <code class=\"i\">alpha</code>, à ne pas confondre avec le "
               "taux d’apprentissage α.", tight=True),
        ),
    ),
    tag="Méthode",
)

S.exercise(
    4, "Ridge à une variable",
    qbox("<b>Modèle sans constante :</b> ŷ = w·x, données x = 1, 2, 3 et y = 1, 2, 3.")
    + ul(["Montrez que J(w) = Σ(wxᵢ − yᵢ)² + λw² est minimal pour w = Σxᵢyᵢ / (Σxᵢ² + λ).",
          "Calculez w pour λ = 0, λ = 7 et λ = 14.", "Que se passe-t-il quand λ → ∞ ?"]),
    corr([
        "J′(w) = 2Σ(wxᵢ − yᵢ)xᵢ + 2λw = 0, donc w(Σxᵢ² + λ) = Σxᵢyᵢ.",
        "Ici Σxᵢyᵢ = Σxᵢ² = 14. Donc w = 14 / (14 + λ).",
        "λ = 0 : w = 1 (la droite passe par tous les points). λ = 7 : w = 14/21 ≈ 0,67. λ = 14 : w = 0,5.",
        "Quand λ → ∞, w → 0 : la pénalité l’emporte sur les données.",
    ], "w = 1 ; 0,67 ; 0,5, et w tend vers 0."),
    minutes=10,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Lire et diagnostiquer une régression")

rng = Rng(8)
quad = [(x, 0.5 * x * x - x + 2 + rng.gauss(0, 0.7)) for x in [i * 6 / 29 for i in range(30)]]
w_lin = lstsq([[1, x] for x, _ in quad], [y for _, y in quad])
w_q = lstsq([[1, x, x * x] for x, _ in quad], [y for _, y in quad])
res_lin = [(x, y - (w_lin[0] + w_lin[1] * x)) for x, y in quad]
res_q = [(x, y - (w_q[0] + w_q[1] * x + w_q[2] * x * x)) for x, y in quad]


def res_plot(res, title, colour):
    p = Plot(0, 6, -3.2, 3.2, w=380, h=260, pad=(36, 10, 24, 30), label=title)
    p.axes(xticks=[0, 2, 4, 6], yticks=[-2, 0, 2], xlabel="x", fmt=lambda v: num(v, 0))
    p.line([(0, 0), (6, 0)], INK3, 1.2, dash="4 4")
    p.dots(res, colour, r=4.5)
    p.text(0.2, 2.9, title, size=13, fill=INK2, weight=600)
    return p.svg()


S.section(
    "Lire les résidus",
    stack(
        cols(res_plot(res_lin, "Droite sur des données courbes", RED), res_plot(res_q, "Polynôme de degré 2", GREEN)),
        cols(
            co("warn", "Un motif = une information oubliée", "Des résidus en U : le modèle rate une courbure. Un "
               "éventail qui s’ouvre : la variance de l’erreur dépend de x (essayer log y). Des groupes : une variable "
               "catégorielle manque.", tight=True),
            co("ex", "Des résidus sans structure", "Un nuage centré sur 0, d’épaisseur constante : le modèle a "
               "capturé ce qui est capturable ; le reste est du bruit.", tight=True),
        ),
    ),
    tag="Méthode",
)

S.section(
    "Variables catégorielles et interactions",
    cols(
        stack(
            lead("Une régression ne multiplie que des nombres. Une variable comme le quartier se code en "
                 "<b>indicatrices</b> (one-hot), une colonne par modalité."),
            tbl(["Quartier", "centre", "gare", "port"], [["centre", "1", "0", "0"], ["gare", "0", "1", "0"],
                                                       ["port", "0", "0", "1"]], cls="c"),
            co("warn", "Le piège des indicatrices", "Avec une constante, garder les trois colonnes les rend colinéaires "
               "(leur somme vaut 1). On en retire une : <code class=\"i\">OneHotEncoder(drop='first')</code>.",
               tight=True),
        ),
        stack(
            co("def", "Interaction", "Le terme x₁·x₂ laisse l’effet de x₁ dépendre de x₂ : un mètre carré de plus "
               "ne vaut pas la même chose au centre et en périphérie."),
            eqm(r"\hat{y} = w_0 + w_1 \cdot \text{surface} + w_2 \cdot \text{centre} + w_3 \cdot \text{surface} \cdot \text{centre}", "xs"),
        ),
    ),
    tag="Cours",
)

S.section(
    "Panorama : quelle régression choisir ?",
    tbl(["Situation", "Modèle", "Pourquoi"], [
        ["Relation linéaire, peu de variables", "Moindres carrés", "Solution exacte, interprétable"],
        ["Relation courbe", "Polynomiale (+ Ridge)", "Variables fabriquées, régularisées"],
        ["Beaucoup de variables, peu utiles", "Lasso", "Sélectionne les variables"],
        ["Variables corrélées", "Ridge ou Elastic Net", "Stabilise les poids"],
        ["Très grand jeu de données", "SGDRegressor", "Gradient par mini-lots"],
        ["Relations complexes, interactions inconnues", "Arbres, forêts, boosting", "Voir les séances de classification"],
    ], cls="c"),
    tag="Synthèse",
)

S.section(
    "À retenir de la séance",
    cards([
        ("Matrices", "ŷ = Xw ; équation normale w* = (XᵀX)⁻¹Xᵀy.", NAVY, "np.linalg.solve(X.T@X, X.T@y)"),
        ("Échelle", "Standardiser avant le gradient ; μ et σ du train seulement.", STEEL, "StandardScaler"),
        ("Gradient", "Complet, stochastique, mini-lots : précision contre vitesse.", AMBER, "w ← w − α∇J"),
        ("Généraliser", "Erreur de validation en U ; biais contre variance.", RED, "train ≪ val : sur-apprend"),
        ("Ridge / Lasso", "L2 rétrécit, L1 annule ; λ par validation croisée.", GREEN, "RidgeCV, LassoCV"),
        ("Diagnostic", "Des résidus structurés signalent un modèle incomplet.", VIOLET, "tracer y − ŷ"),
    ], n=3),
    tag="Synthèse",
)

S.write()
