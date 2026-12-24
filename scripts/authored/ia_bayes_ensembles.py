"""IA · Classification (3) : Bayes naïf et méthodes d'ensemble."""

import math

from kit import (AMBER, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Rng, Session, caption, cards,
                 co, code, cols, corr, eq, legend, lead, num, qbox, stack, steps_row, tbl, ul)
from mathml import eqm

S = Session(
    "intelligence-artificielle",
    "classification-bayes-ensembles",
    "Classification (3) : Bayes naïf et méthodes d’ensemble",
    "Théorème de Bayes, classifieur naïf et lissage de Laplace, bagging et forêts aléatoires, AdaBoost, gradient "
    "boosting, classes déséquilibrées",
)

S.section(
    "Le plan de la séance",
    steps_row([
        ("Probabilités", "Le théorème de Bayes, et pourquoi il surprend"),
        ("Bayes naïf", "Un classifieur qui compte, rapide et robuste"),
        ("Bagging", "Moyenner des modèles instables : forêts aléatoires"),
        ("Boosting", "Corriger les erreurs du modèle précédent"),
        ("Déséquilibre", "Quand une classe est rare"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "appliquer le théorème de Bayes et le classifieur <b>naïf</b>, avec le <b>lissage de Laplace</b> ;",
        "expliquer pourquoi un <b>vote</b> de modèles moyens peut battre chacun d’eux ;",
        "décrire le <b>bagging</b>, les <b>forêts aléatoires</b>, <b>AdaBoost</b> et le <b>gradient boosting</b> ;",
        "traiter un problème à <b>classes déséquilibrées</b> sans se laisser tromper par l’exactitude.",
    ])),
)

# ----------------------------------------------------------------------------------------------
S.chapter("Le classifieur bayésien naïf")

prev, sens, fpr = 0.01, 0.99, 0.05
pm_pos = prev * sens / (prev * sens + (1 - prev) * fpr)
N = 10000
sick, healthy = int(N * prev), int(N * (1 - prev))
tp, fp = round(sick * sens), round(healthy * fpr)
S.section(
    "Le théorème de Bayes",
    cols(
        stack(
            eqm(r"P(A \,|\, B) = \frac{P(B \,|\, A) \cdot P(A)}{P(B)}", ""),
            qbox("<b>Dépistage.</b> Une maladie touche 1 % de la population. Le test détecte 99 % des malades, mais "
                 "donne un résultat positif à tort chez 5 % des personnes saines. Votre test est positif : quelle est "
                 "la probabilité d’être malade ?"),
            co("warn", "L’intuition dit 99 %", "C’est confondre P(+ | malade) et P(malade | +). Le théorème de Bayes "
               "fait le pont, en tenant compte de la rareté de la maladie (la probabilité <i>a priori</i>).", tight=True),
        ),
        stack(
            tbl(["Sur 10 000 personnes", "Test +", "Test −", "Total"], [
                ["Malades", str(tp), str(sick - tp), str(sick)],
                ["Saines", str(fp), str(healthy - fp), str(healthy)],
                ["Total", str(tp + fp), str(N - tp - fp), str(N)],
            ], cls="c", steps=[1, 2, 3]),
            corr([
                f"Parmi les {tp + fp} positifs, seuls {tp} sont malades.",
                f"P(malade | +) = {tp} / {tp + fp} ≈ {num(pm_pos * 100, 1)} %.",
            ], "environ 17 % : la plupart des positifs sont des faux positifs.", animate=True),
        ),
    ),
    tag="Animé",
)

S.section(
    "Du théorème au classifieur",
    cols(
        stack(
            eqm(r"P(y \,|\, x_1 , \dots , x_p) \propto P(y) \cdot P(x_1 , \dots , x_p \,|\, y)", step=1),
            eqm(r"\approx P(y) \cdot \prod_j P(x_j \,|\, y)", step=2),
            eqm(r"\hat{y} = \text{argmax}_y \left[ \log P(y) + \sum_j \log P(x_j \,|\, y) \right]", step=3),
        ),
        stack(
            co("def", "L’hypothèse naïve", "Sachant la classe, les variables sont supposées <b>indépendantes</b>. "
               "C’est presque toujours faux (« gratuit » et « offre » apparaissent ensemble), mais le classement reste "
               "souvent bon : on ne demande pas des probabilités exactes, seulement le bon <b>argmax</b>."),
            co("tip", "Pourquoi les logarithmes ?", "Un produit de centaines de petites probabilités tombe à 0 en "
               "virgule flottante. Une somme de logarithmes, non.", tight=True),
            co("key", "Apprendre = compter", "P(y) et chaque P(xⱼ | y) s’estiment par des fréquences : un seul passage "
               "sur les données, aucune descente de gradient.", tight=True),
        ),
    ),
    tag="Cours",
)

vocab = ["gratuit", "offre", "réunion", "rapport"]
cnt = {"spam": [6, 4, 0, 0], "ham": [1, 2, 5, 4]}
prior = {"spam": 0.4, "ham": 0.6}
V = len(vocab)


def lik(cls, word, alpha=1):
    c = cnt[cls]
    return (c[vocab.index(word)] + alpha) / (sum(c) + alpha * V)


def posterior(words, alpha=1):
    sc = {k: prior[k] * math.prod(lik(k, w, alpha) for w in words) for k in cnt}
    return sc, sc["spam"] / sum(sc.values())


msg = ["gratuit", "réunion"]
raw_sc = {k: prior[k] * math.prod(cnt[k][vocab.index(w)] / sum(cnt[k]) for w in msg) for k in cnt}
sc, p_spam = posterior(msg)
S.section(
    "Exemple : un filtre anti-spam",
    stack(
        lead("Apprentissage sur 10 courriels : 4 spams, 6 légitimes. On compte les occurrences de quatre mots."),
        cols(
            tbl(["Mot", "dans les spams", "dans les légitimes"],
                [[w, str(cnt["spam"][i]), str(cnt["ham"][i])] for i, w in enumerate(vocab)]
                + [["Total", str(sum(cnt["spam"])), str(sum(cnt["ham"]))]], cls="c"),
            stack(
                qbox("<b>Nouveau message :</b> « gratuit … réunion ». Spam ou pas ?"),
                corr([
                    f"Sans précaution : P(réunion | spam) = 0/10 = 0, donc le score spam vaut "
                    f"{num(raw_sc['spam'], 0)}, quels que soient les autres mots. Un seul mot jamais vu annule tout.",
                    "Lissage de Laplace : P(mot | classe) = (compte + 1) / (total + V), avec V = 4 mots.",
                    f"Spam : 0,4 × 7/14 × 1/14 = {num(sc['spam'], 4)}. Légitime : 0,6 × 2/16 × 6/16 = "
                    f"{num(sc['ham'], 4)}.",
                    f"Normalisation : P(spam | message) = {num(sc['spam'], 4)} / {num(sum(sc.values()), 4)} ≈ "
                    f"{num(p_spam, 2)}.",
                ], "légitime, avec une probabilité de spam d’environ 0,34."),
            ),
            c="1fr 1.3fr",
        ),
    ),
    tag="Exécution pas à pas",
)

_, p_ex = posterior(["gratuit", "offre"])
S.exercise(
    1, "Bayes naïf à la main",
    qbox("Avec le même tableau de comptes et le lissage de Laplace, classez le message « gratuit … offre ».")
    + ul(["Calculez les deux scores non normalisés.", "Déduisez P(spam | message).",
          "Que se passerait-il sans lissage pour un message contenant « rapport » ?"]),
    corr([
        f"Spam : 0,4 × 7/14 × 5/14 = {num(posterior(['gratuit', 'offre'])[0]['spam'], 4)}.",
        f"Légitime : 0,6 × 2/16 × 3/16 = {num(posterior(['gratuit', 'offre'])[0]['ham'], 4)}.",
        f"P(spam | message) ≈ {num(p_ex, 2)} : spam.",
        "Sans lissage, P(rapport | spam) = 0 : le message serait déclaré légitime à coup sûr, même rempli de "
        "« gratuit ».",
    ], f"spam, avec une probabilité d’environ {num(p_ex, 2)}."),
    minutes=10,
)


def gauss(x, m, s):
    return math.exp(-((x - m) / s) ** 2 / 2) / (s * math.sqrt(2 * math.pi))


mA, sA, mB, sB = 2.0, 0.8, 5.0, 1.2
lo_, hi_ = mA, mB
for _ in range(60):
    mid = (lo_ + hi_) / 2
    if gauss(mid, mA, sA) > gauss(mid, mB, sB):
        lo_ = mid
    else:
        hi_ = mid
bnd = (lo_ + hi_) / 2
p = Plot(-1, 9, 0, 0.55, w=620, h=280, label="Bayes naïf gaussien")
p.axes(xticks=[0, 2, 4, 6, 8], yticks=[0, 0.25, 0.5], xlabel="x (par ex. longueur du message)", fmt=lambda v: num(v, 2))
p.rect(-1, 0, bnd + 1, 0.55, NAVY, 0.07, step=2)
p.rect(bnd, 0, 9 - bnd, 0.55, AMBER, 0.09, step=2)
p.fn(lambda x: gauss(x, mA, sA), NAVY, 2.8, step=1)
p.fn(lambda x: gauss(x, mB, sB), AMBER, 2.8, step=1)
p.line([(bnd, 0), (bnd, 0.52)], INK, 1.8, dash="5 4", step=2)
p.text(bnd + 0.12, 0.5, f"frontière x ≈ {num(bnd, 2)}", fill=INK, weight=600, size=13, step=2)
S.section(
    "Variables continues : Bayes naïf gaussien",
    cols(
        stack(p.svg(), legend([(NAVY, "classe A : μ = 2, σ = 0,8", "line"), (AMBER, "classe B : μ = 5, σ = 1,2", "line")])),
        stack(
            co("def", "Une gaussienne par classe et par variable", "On estime moyenne et écart-type de xⱼ dans chaque "
               "classe ; P(xⱼ | y) devient une densité normale."),
            co("ex", "Lecture", "À probabilités a priori égales, on prédit la classe dont la densité est la plus haute. "
               "La frontière n’est pas au milieu (3,5) : la classe B, plus étalée, « gagne » plus tôt.", tight=True),
            code("""from sklearn.naive_bayes import GaussianNB, MultinomialNB
GaussianNB().fit(X_train, y_train)         # variables continues
MultinomialNB(alpha=1.0).fit(X_mots, y)    # comptes de mots, Laplace""", "bayes.py"),
        ),
        c="1.2fr 1fr",
    ),
    tag="Animé",
)

# ----------------------------------------------------------------------------------------------
S.chapter("La sagesse des foules", "Pourquoi combiner des modèles")


def majority(n, p):
    return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n // 2 + 1, n + 1))


ns = list(range(1, 52, 2))
p = Plot(0, 52, 0.5, 1.0, w=620, h=300, label="Vote majoritaire")
p.axes(xticks=[1, 11, 21, 31, 41, 51], yticks=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0], xlabel="nombre de classifieurs",
       ylabel="exactitude du vote", fmt=lambda v: num(v, 1) if v < 2 else str(int(v)))
for i, (pp, colour) in enumerate(((0.55, STEEL), (0.6, NAVY), (0.7, AMBER)), 1):
    pts = [(n, majority(n, pp)) for n in ns]
    p.line(pts, colour, 2.6, step=i)
    p.dots(pts[::5], colour, r=4, step=i)
    p.text(51, pts[-1][1] - 0.025, f"p = {num(pp, 2)}", anchor="end", fill=colour, weight=600, size=13, step=i)
S.section(
    "Un vote de modèles moyens",
    cols(
        stack(p.svg(), caption(f"n classifieurs <b>indépendants</b>, chacun juste avec probabilité p. Avec p = 0,7 : "
                               f"{num(majority(5, 0.7), 3)} pour 5 votants, {num(majority(25, 0.7), 3)} pour 25.")),
        stack(
            co("key", "La condition", "Le vote n’aide que si les modèles sont <b>meilleurs que le hasard</b> et se "
               "trompent <b>sur des exemples différents</b>. Dix copies du même modèle votent comme un seul."),
            co("def", "Deux familles", "<b>Bagging</b> : des modèles entraînés en parallèle sur des données "
               "perturbées, puis moyennés. <b>Boosting</b> : des modèles entraînés en série, chacun corrigeant le "
               "précédent."),
        ),
        c="1.2fr 1fr",
    ),
    tag="Animé",
)

rng = Rng(11)
draws = [int(rng.uniform(0, 10)) + 1 for _ in range(10)]
uniq = sorted(set(draws))
S.section(
    "Bagging : le bootstrap",
    cols(
        stack(
            lead("Bagging = <b>b</b>ootstrap <b>agg</b>regat<b>ing</b>. On tire n exemples <b>avec remise</b> parmi n, "
                 "on entraîne un modèle, et on recommence B fois."),
            tbl(["Échantillon d’origine", " ".join(str(i) for i in range(1, 11))], [
                ["Tirage bootstrap", " ".join(str(d) for d in draws)],
                ["Exemples jamais tirés (out-of-bag)", " ".join(str(i) for i in range(1, 11) if i not in uniq)],
            ], cls="c", steps=[1, 2]),
            eqm(r"P(\text{exemple tiré au moins une fois}) = 1 - \left( 1 - \frac{1}{n} \right)^n \to 1 - \frac{1}{e} \approx 63,2 \, %", "xs", step=3),
        ),
        stack(
            co("ex", "Ce tirage", f"{len(uniq)} exemples distincts sur 10 ; certains apparaissent deux fois ou plus.",
               tight=True),
            co("key", "L’erreur out-of-bag", "Chaque modèle n’a pas vu environ 37 % des données : on l’évalue dessus. "
               "On obtient une estimation de l’erreur de test <b>sans</b> jeu de validation séparé."),
            co("tip", "Pour quels modèles ?", "Le bagging réduit la <b>variance</b>. Il sert surtout pour les modèles "
               "instables, comme les arbres profonds.", tight=True),
        ),
    ),
    tag="Animé",
)

S.section(
    "Les forêts aléatoires",
    cols(
        stack(
            steps_row([
                ("Bootstrap", "Un échantillon par arbre"),
                ("Arbre profond", "À chaque nœud, seules m variables tirées au hasard sont candidates"),
                ("Vote", "Classe majoritaire (ou moyenne en régression)"),
            ]),
            co("key", "Pourquoi tirer les variables ?", "Sans cela, tous les arbres choisissent la même variable "
               "dominante en haut : ils se ressemblent et le vote n’apporte rien. Tirer m ≈ √p variables "
               "<b>décorrèle</b> les arbres."),
        ),
        stack(
            code("""from sklearn.ensemble import RandomForestClassifier

foret = RandomForestClassifier(
    n_estimators=300,       # nombre d'arbres
    max_features="sqrt",    # m = racine de p
    oob_score=True, random_state=0)
foret.fit(X_train, y_train)
print(foret.oob_score_)               # exactitude out-of-bag
print(foret.feature_importances_)     # importance des variables""", "foret.py"),
            co("tip", "Peu de réglages", "Plus d’arbres ne fait jamais sur-apprendre ; cela coûte seulement du temps. "
               "C’est un excellent premier modèle sur données tabulaires.", tight=True),
        ),
    ),
    tag="Python",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Le boosting", "Corriger les erreurs, un modèle après l’autre")

xs = list(range(1, 11))
ys = [1, 1, 1, -1, -1, 1, 1, -1, -1, -1]


def best_stump(w):
    best = None
    for t in [i + 0.5 for i in range(0, 11)]:
        for sgn in (1, -1):
            pred = [sgn if x < t else -sgn for x in xs]
            err = sum(wi for wi, p_, y in zip(w, pred, ys) if p_ != y)
            if best is None or err < best[0] - 1e-12:
                best = (err, t, sgn, pred)
    return best


w = [0.1] * 10
rounds = []
for r in range(3):
    err, t, sgn, pred = best_stump(w)
    a = 0.5 * math.log((1 - err) / err)
    rounds.append(dict(w=w[:], err=err, t=t, sgn=sgn, pred=pred, alpha=a))
    w = [wi * math.exp(-a * y * p_) for wi, y, p_ in zip(w, ys, pred)]
    s = sum(w)
    w = [wi / s for wi in w]
final = [sum(r_["alpha"] * r_["pred"][i] for r_ in rounds) for i in range(10)]
acc_final = sum((f > 0) == (y > 0) for f, y in zip(final, ys))

p = Plot(0.3, 10.7, -0.3, 3.4, w=700, h=330, pad=(70, 20, 16, 36), label="AdaBoost, trois tours")
p.axes(xticks=xs, yticks=[], xlabel="x", grid=False, fmt=lambda v: str(int(v)))
for r, r_ in enumerate(rounds):
    yrow = 2.8 - r * 1.15
    p.text(0.35, yrow + 0.35, f"Tour {r + 1}", fill=INK2, weight=600, size=13, step=r + 1)
    for x, y, wi in zip(xs, ys, r_["w"]):
        p.dots([(x, yrow)], NAVY if y > 0 else AMBER, r=3 + 26 * math.sqrt(wi), shape="o" if y > 0 else "s",
               step=r + 1)
    t = r_["t"]
    p.line([(t, yrow - 0.42), (t, yrow + 0.42)], RED, 2.4, step=r + 1)
    p.text(t + 0.1, yrow - 0.4, f"ε = {num(r_['err'], 2)}, α = {num(r_['alpha'], 2)}", fill=RED, size=12, step=r + 1)
S.section(
    "AdaBoost, tour par tour",
    stack(
        p.svg(), legend([(NAVY, "classe +1", "o"), (AMBER, "classe −1", "s"), (RED, "seuil de la souche", "line")]),
        caption("Dix points, des « souches » (arbres d’une seule question x &lt; seuil). La taille d’un point est "
                "son poids : les points mal classés grossissent au tour suivant."),
        cols(stack(
            eqm(r"\varepsilon_t = \sum_{\text{mal classés}} w_i", "xs"),
            eqm(r"\alpha_t = \frac{1}{2} \ln \left( \frac{1 - \varepsilon_t}{\varepsilon_t} \right)", "xs"),
        ), stack(
            eqm(r"w_i \leftarrow w_i \cdot e^{-\alpha_t\, y_i\, h_t(x_i)} \text{, puis normaliser}", "xs"),
            eqm(r"H(x) = \text{signe} \left( \sum_t \alpha_t \, h_t(x) \right)", "xs"),
        )),
        co("ex", "Résultat", f"Chaque souche seule se trompe sur au moins 2 points. Leur vote pondéré après 3 "
           f"tours classe correctement {acc_final} points sur 10.", tight=True),
    ),
    tag="Animé",
    notes="Les seuils et poids sont calculés par le script : à chaque tour, la souche choisie minimise l’erreur "
    "pondérée. Les ex æquo sont départagés par le premier seuil trouvé.",
)

r0 = rounds[0]
S.section(
    "Le premier tour en chiffres",
    cols(
        tbl(["x", "y", "poids", "h₁(x)", "nouveau poids"],
            [[str(x), f"{y:+d}", num(r0["w"][i], 2), f"{r0['pred'][i]:+d}", num(rounds[1]["w"][i], 3)]
             for i, (x, y) in enumerate(zip(xs, ys))], cls="c", steps=[1] * 10,
            hl_rows=[i for i in range(10) if r0["pred"][i] != ys[i]]),
        stack(
            corr([
                f"Meilleure souche : seuil {num(r0['t'], 1)}. Elle se trompe sur "
                f"{sum(p_ != y for p_, y in zip(r0['pred'], ys))} points : ε₁ = {num(r0['err'], 2)}.",
                f"α₁ = ½ ln(0,8 / 0,2) = ½ ln 4 ≈ {num(r0['alpha'], 3)}.",
                f"Mal classés : 0,1 × e<sup>α</sup> = 0,2 ; bien classés : 0,1 × e<sup>−α</sup> = 0,05. Après "
                f"normalisation (somme 2 × 0,2 + 8 × 0,05 = 0,8) : {num(0.2 / 0.8, 3)} et {num(0.05 / 0.8, 4)}.",
                "Les deux points mal classés pèsent maintenant la moitié du total : la prochaine souche devra s’en "
                "occuper.",
            ]),
        ),
        c="1fr 1.1fr",
    ),
    tag="Exécution pas à pas",
)

S.exercise(
    2, "Mettre à jour les poids",
    qbox("Au tour t, cinq points ont chacun le poids 0,2. La souche se trompe sur un seul point.")
    + ul(["Calculez ε et α.", "Calculez les nouveaux poids, normalisés.", "Que vaut α si ε = 0,5 ? Interprétez."]),
    corr([
        f"ε = 0,2 et α = ½ ln(0,8/0,2) = ½ ln 4 ≈ {num(0.5 * math.log(4), 3)}.",
        "Point mal classé : 0,2 × 2 = 0,4. Bien classés : 0,2 × 0,5 = 0,1 chacun. Somme : 0,8.",
        "Normalisés : 0,5 pour le point mal classé, 0,125 pour chacun des quatre autres.",
        "ε = 0,5 donne α = ½ ln 1 = 0 : un modèle qui fait comme le hasard ne reçoit aucune voix.",
    ], "α ≈ 0,69 ; poids 0,5 et 4 × 0,125."),
    minutes=8,
)

# Gradient boosting on a 1-D regression.
rng = Rng(3)
gx = sorted(rng.uniform(0, 10) for _ in range(40))
gy = [math.sin(x * 0.8) * 2 + 0.3 * x + rng.gauss(0, 0.35) for x in gx]


def fit_stump(xv, rv):
    best = None
    for i in range(1, len(xv)):
        t = (xv[i - 1] + xv[i]) / 2
        L = [r for x, r in zip(xv, rv) if x < t]
        R = [r for x, r in zip(xv, rv) if x >= t]
        ml, mr = sum(L) / len(L), sum(R) / len(R)
        sse = sum((r - ml) ** 2 for r in L) + sum((r - mr) ** 2 for r in R)
        if best is None or sse < best[0]:
            best = (sse, t, ml, mr)
    _, t, ml, mr = best
    return lambda x: ml if x < t else mr


lr = 0.3
base = sum(gy) / len(gy)
models = []
pred = [base] * len(gx)
mse_hist = {}
for m in range(1, 101):
    res = [y - p_ for y, p_ in zip(gy, pred)]
    h = fit_stump(gx, res)
    models.append(h)
    pred = [p_ + lr * h(x) for p_, x in zip(pred, gx)]
    mse_hist[m] = sum((y - p_) ** 2 for y, p_ in zip(gy, pred)) / len(gy)


def F(x, m):
    return base + lr * sum(h(x) for h in models[:m])


stages = (1, 5, 20, 100)
p = Plot(0, 10, -2.5, 6, w=640, h=320, label="Gradient boosting")
p.axes(xticks=[0, 2, 4, 6, 8, 10], yticks=[-2, 0, 2, 4, 6], xlabel="x", ylabel="y", fmt=lambda v: num(v, 0))
p.dots(list(zip(gx, gy)), INK3, r=4.5)
for i, m in enumerate(stages, 1):
    last = i == len(stages)
    p.fn(lambda x, m=m: F(x, m), NAVY if last else AMBER, 2.8, n=400, step=i, until=None if last else i + 1)
    p.text(0.2, 5.5, f"{m} arbre{'s' if m > 1 else ''} : MSE = {num(mse_hist[m], 2)}", fill=INK, weight=600,
           size=14, step=i, until=None if last else i + 1)
S.section(
    "Le gradient boosting",
    stack(
        p.svg(), caption("Quarante points, des souches de régression, taux d’apprentissage 0,3. Chaque nouvel "
                         "arbre est ajusté sur les <b>résidus</b> du modèle courant."),
        cols(
            eqm(r"F_0(x) = \bar{y} \text{ (la moyenne des y)}", step=1),
            eqm(r"r_i = y_i - F_{m-1}(x_i)", step=2),
            eqm(r"F_m(x) = F_{m-1}(x) + \eta \cdot h_m(x)", step=3),
            c="1fr 1fr 1fr",
        ),
        cols(
            co("key", "Pourquoi « gradient » ?", "Les résidus sont l’opposé du gradient de la perte quadratique. Avec "
               "une autre perte (entropie croisée, perte absolue), on ajuste l’arbre sur l’opposé de son gradient : "
               "c’est une descente de gradient dans l’espace des fonctions.", tight=True),
            co("warn", "Il peut sur-apprendre", "Contrairement à la forêt, chaque arbre ajouté réduit l’erreur "
               "d’entraînement. On règle le nombre d’arbres et η par validation, avec arrêt précoce.", tight=True),
        ),
    ),
    tag="Animé",
)

S.section(
    "Bagging ou boosting ?",
    stack(
        tbl(["", "Bagging · forêt aléatoire", "Boosting · AdaBoost, gradient boosting"], [
            ["Entraînement", "en parallèle, indépendant", "en série, chaque modèle dépend du précédent"],
            ["Modèles de base", "arbres profonds (faible biais, forte variance)", "arbres peu profonds (fort biais)"],
            ["Réduit surtout", "la variance", "le biais"],
            ["Risque de sur-apprentissage", "faible quand on ajoute des arbres", "réel : nombre d’arbres et η à régler"],
            ["Réglages", "peu", "plus nombreux, mais souvent les meilleurs scores sur données tabulaires"],
            ["Bibliothèques", "RandomForestClassifier", "HistGradientBoostingClassifier, XGBoost, LightGBM, CatBoost"],
        ], steps=[1, 2, 3, 4, 5, 6]),
        code("""from sklearn.ensemble import HistGradientBoostingClassifier

gb = HistGradientBoostingClassifier(
    learning_rate=0.1, max_iter=500,
    early_stopping=True, validation_fraction=0.1)
gb.fit(X_train, y_train)
print(gb.n_iter_, gb.score(X_test, y_test))""", "boosting.py"),
    ),
    tag="Synthèse",
)

S.vote(
    "Question éclair",
    "On passe une forêt aléatoire de 100 à 1 000 arbres. Que devient l’erreur de test, en général ?",
    ["Elle augmente : sur-apprentissage", "Elle se stabilise ou baisse légèrement", "Elle devient nulle",
     "Elle oscille fortement"],
    "B",
    "La moyenne de plus d’arbres réduit la variance jusqu’à un plateau ; la forêt ne sur-apprend pas en ajoutant des "
    "arbres. Le boosting, lui, peut sur-apprendre.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Classes déséquilibrées")

S.section(
    "Le piège de l’exactitude",
    cols(
        stack(
            qbox("<b>Fraude bancaire.</b> Sur 1 000 transactions, 10 sont frauduleuses. Un « modèle » qui répond "
                 "toujours « légitime »…"),
            tbl(["", "Prédit fraude", "Prédit légitime"], [
                ["Fraude réelle", "0", "10"],
                ["Légitime réelle", "0", "990"],
            ], cls="c", steps=[1, 1]),
            corr([
                "Exactitude : 990 / 1 000 = 99 %.",
                "Rappel sur la fraude : 0 / 10 = 0 %. Le modèle est inutile.",
            ]),
        ),
        stack(
            co("key", "Regarder la classe rare", "Utiliser la <b>matrice de confusion</b>, le <b>rappel</b>, la "
               "<b>précision</b>, le F1 ou l’aire sous la courbe précision-rappel, pas l’exactitude seule."),
            co("warn", "Découper avec soin", "Stratifier le découpage train / test (stratify=y) pour garder la même "
               "proportion de fraudes partout.", tight=True),
        ),
    ),
    tag="Animé",
)

S.section(
    "Quatre remèdes",
    cards([
        ("Pondérer les classes", "Une erreur sur la classe rare coûte plus cher dans la perte.", NAVY,
         "class_weight=\"balanced\""),
        ("Sous-échantillonner", "Retirer des exemples de la classe majoritaire. Rapide, mais on perd des données.",
         STEEL, "RandomUnderSampler"),
        ("Sur-échantillonner", "Dupliquer ou synthétiser des exemples rares (SMOTE interpole entre voisins).", AMBER,
         "SMOTE"),
        ("Déplacer le seuil", "Garder le modèle, baisser le seuil de décision pour gagner du rappel.", GREEN,
         "predict_proba ≥ 0,2"),
    ], n=2)
    + co("warn", "Rééchantillonner seulement l’entraînement", "Le jeu de test garde la distribution réelle, sinon les "
         "scores sont faux. Dans une validation croisée, le rééchantillonnage se fait à l’intérieur de chaque pli "
         "(pipeline imbalanced-learn).", tight=True),
    tag="Méthode",
)

S.exercise(
    3, "Évaluer un détecteur de fraude",
    qbox("Sur 1 000 transactions dont 10 fraudes, un modèle signale 25 transactions, dont 8 fraudes.")
    + ul(["Construisez la matrice de confusion.", "Calculez exactitude, précision et rappel.",
          "Le modèle est-il meilleur que « toujours légitime » ?"]),
    corr([
        "VP = 8, FP = 17, FN = 2, VN = 973.",
        f"Exactitude = (8 + 973) / 1 000 = {num(981 / 1000 * 100, 1)} %. Précision = 8/25 = {num(8 / 25, 2)}. "
        f"Rappel = 8/10 = {num(0.8, 2)}.",
        "Son exactitude est plus basse (98,1 % contre 99 %), mais il attrape 80 % des fraudes au prix de 17 "
        "vérifications inutiles : il est bien plus utile.",
    ], "précision 0,32, rappel 0,80 : bien meilleur malgré une exactitude plus faible."),
    minutes=8,
)

S.vote(
    "Quiz de sortie",
    "Quelle méthode entraîne ses modèles en série, chacun se concentrant sur les erreurs des précédents ?",
    ["Le bagging", "La forêt aléatoire", "Le boosting", "Bayes naïf"],
    "C",
    "Le boosting (AdaBoost, gradient boosting) est séquentiel. Bagging et forêts entraînent leurs arbres "
    "indépendamment.",
)

S.section(
    "À retenir de la séance",
    cards([
        ("Bayes", "P(y | x) ∝ P(y)·P(x | y). Ne pas oublier l’a priori.", NAVY, "≈ 17 % au dépistage"),
        ("Bayes naïf", "Indépendance sachant la classe ; apprendre = compter.", STEEL, "Laplace : (c + 1)/(n + V)"),
        ("Vote", "Des modèles variés et meilleurs que le hasard.", VIOLET, "p = 0,7 → 0,84 à 5 votants"),
        ("Bagging", "Bootstrap + moyenne ; réduit la variance.", GREEN, "forêt : m ≈ √p variables"),
        ("Boosting", "En série ; réduit le biais ; à régler.", AMBER, "α = ½ ln((1 − ε)/ε)"),
        ("Déséquilibre", "Rappel, précision, pondération, seuil.", RED, "jamais l’exactitude seule"),
    ], n=3),
    tag="Synthèse",
)

S.write()

if __name__ == "__main__":
    print("bayes", round(pm_pos, 4), sc, p_spam, p_ex, "bnd", bnd)
    for r_ in rounds:
        print("round", r_["t"], r_["sgn"], round(r_["err"], 3), round(r_["alpha"], 3))
    print("final", acc_final, [round(f, 2) for f in final])
    print("draws", draws, uniq, "maj", majority(5, 0.7), majority(25, 0.7))
    print("gb", {m: round(mse_hist[m], 3) for m in stages})
