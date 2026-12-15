"""IA · Classification (1) : la régression logistique."""

import math

from kit import (AMBER, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Rng, Session, caption, cards,
                 co, code, cols, corr, eq, legend, lead, log_loss, logistic_fit, num, qbox, sigmoid, softmax, stack,
                 steps_row, tbl, traced_code, ul)

S = Session(
    "intelligence-artificielle",
    "classification-regression-logistique",
    "Classification (1) : la régression logistique",
    "Sigmoïde, frontière de décision, entropie croisée, gradient, seuil, cotes et classification multiclasse (softmax)",
)

S.section(
    "Où en sommes-nous, et où allons-nous ?",
    steps_row([
        ("Régression", "Prédire un nombre : moindres carrés, gradient, régularisation"),
        ("Classer", "Prédire une catégorie, avec une probabilité"),
        ("Apprendre", "Entropie croisée et descente de gradient"),
        ("Plusieurs classes", "Un contre tous, puis softmax"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "expliquer pourquoi une droite de régression ne convient pas pour classer ;",
        "calculer une probabilité avec la <b>sigmoïde</b> et tracer la <b>frontière de décision</b> ;",
        "écrire l’<b>entropie croisée</b> et faire un pas de gradient à la main ;",
        "choisir un <b>seuil</b> et lire un coefficient comme un effet sur les <b>cotes</b> ;",
        "passer à K classes avec la <b>softmax</b>.",
    ])),
)

# ----------------------------------------------------------------------------------------------
S.chapter("De la régression à la classification")

S.section(
    "Prédire une catégorie",
    cols(
        tbl(["Problème", "Entrées", "Sortie"], [
            ["Filtre anti-spam", "mots, expéditeur, liens", "spam / légitime"],
            ["Dépistage", "âge, analyses, symptômes", "malade / sain"],
            ["Réussite au module", "heures de travail, assiduité", "réussi / échoué"],
            ["Reconnaissance de chiffres", "pixels", "0, 1, …, 9"],
        ], cls="c"),
        stack(
            co("def", "Classification binaire", "La sortie y vaut 0 ou 1. On veut mieux qu’une étiquette : une "
               "<b>probabilité</b> P(y = 1 | x), pour savoir à quel point le modèle est sûr de lui."),
            co("tip", "Le nom trompe", "La « régression » logistique est un modèle de <b>classification</b>. Elle "
               "régresse… une probabilité.", tight=True),
        ),
    ),
    tag="Cours",
)

# Hours studied vs pass/fail.
hours = [0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 8, 9]
passed = [0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 1]
Xh = [[1, h] for h in hours]
w_lin = [0.0, 0.0]
# least squares line on 0/1 targets
n = len(hours)
mx, my = sum(hours) / n, sum(passed) / n
w_lin[1] = sum((h - mx) * (y - my) for h, y in zip(hours, passed)) / sum((h - mx) ** 2 for h in hours)
w_lin[0] = my - w_lin[1] * mx
w_log, _ = logistic_fit(Xh, passed, alpha=0.3, iters=20000)

p = Plot(0, 10, -0.35, 1.35, w=760, h=330, label="Réussite selon les heures de travail")
p.axes(xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 0.5, 1], xlabel="heures de travail", ylabel="réussite", fmt=lambda v: num(v, 1))
p.dots([(h, y) for h, y in zip(hours, passed)], INK, r=6)
p.fn(lambda x: w_lin[0] + w_lin[1] * x, AMBER, 2.6, step=1)
p.rect(0, 1, 10, 0.35, RED, 0.08, step=1)
p.rect(0, -0.35, 10, 0.35, RED, 0.08, step=1)
p.text(9.8, 1.25, "au-dessus de 1 : pas une probabilité", anchor="end", fill=RED, size=12, step=1)
p.fn(lambda x: sigmoid(w_log[0] + w_log[1] * x), NAVY, 3, step=2)
S.section(
    "Pourquoi une droite ne suffit pas",
    stack(
        p.svg(),
        legend([(AMBER, "droite des moindres carrés", "line"), (NAVY, "régression logistique", "line")]),
        caption(f"Seize étudiants. La droite prédit {num(w_lin[0] + w_lin[1] * 10)} pour 10 heures : ce n’est pas une "
                f"probabilité. La courbe en S reste entre 0 et 1 et passe 0,5 vers "
                f"{num(-w_log[0] / w_log[1], 1)} heures."),
    ),
    tag="Animé",
)

p = Plot(-6, 6, -0.1, 1.1, w=560, h=300, label="La sigmoïde")
p.axes(xticks=[-6, -4, -2, 0, 2, 4, 6], yticks=[0, 0.5, 1], xlabel="z", fmt=lambda v: num(v, 1))
p.line([(-6, 0.5), (6, 0.5)], LINE, 1.2, dash="4 4")
p.fn(sigmoid, NAVY, 3)
for i, z in enumerate((-2, 0, 2), 1):
    p.line([(z, 0), (z, sigmoid(z))], STEEL, 1.4, dash="3 3", step=i)
    p.dots([(z, sigmoid(z))], AMBER, r=6, step=i)
    p.text(z + 0.25, sigmoid(z) - 0.08, f"σ({z}) = {num(sigmoid(z), 2)}", fill=AMBER, size=13, weight=600, step=i)
S.section(
    "La fonction sigmoïde",
    cols(
        stack(p.svg()),
        stack(
            eq("σ(z) = <sup>1</sup>⁄<sub>1 + e<sup>−z</sup></sub>"),
            ul(["σ(z) est toujours entre 0 et 1 ;", "σ(0) = 0,5 ;", "σ(−z) = 1 − σ(z) : la courbe est symétrique ;",
                "σ′(z) = σ(z)·(1 − σ(z)), une dérivée qu’on calcule sans effort."]),
        ),
        c="1.3fr 1fr",
    ),
    tag="Animé",
)

S.section(
    "Le modèle logistique",
    cols(
        stack(
            eq("z = w<sub>0</sub> + w<sub>1</sub>x<sub>1</sub> + … + w<sub>p</sub>x<sub>p</sub>", step=1),
            eq("p = P(y = 1 | x) = σ(z)", step=2),
            eq("ŷ = 1 si p ≥ 0,5, c’est-à-dire si z ≥ 0", step=3),
        ),
        stack(
            co("def", "Deux étages", "Une combinaison linéaire, comme en régression, puis la sigmoïde qui la "
               "transforme en probabilité."),
            co("key", "La frontière de décision", "Les points où p = 0,5 sont ceux où <b>z = 0</b> : une droite en "
               "dimension 2, un plan en dimension 3, un hyperplan au-delà. La régression logistique est un "
               "<b>classifieur linéaire</b>."),
        ),
    ),
    tag="Cours",
)

# 2-D boundary trained by gradient descent.
rng = Rng(42)
A = [(rng.gauss(2.0, 0.9), rng.gauss(2.2, 0.9)) for _ in range(25)]
B = [(rng.gauss(4.6, 0.9), rng.gauss(4.4, 0.9)) for _ in range(25)]
X2 = [[1, x, y] for x, y in A + B]
y2 = [0] * 25 + [1] * 25
snaps_at = (2, 10, 60, 2000)
w2, snaps = logistic_fit(X2, y2, alpha=0.4, iters=2000, snapshots=snaps_at)
acc = sum((sigmoid(w2[0] + w2[1] * r[1] + w2[2] * r[2]) >= 0.5) == bool(t) for r, t in zip(X2, y2)) / len(y2)

p = Plot(-0.5, 7.5, -0.5, 7.5, w=520, h=400, pad=(40, 14, 14, 36), label="Frontière de décision")
p.axes(xticks=[0, 2, 4, 6], yticks=[0, 2, 4, 6], xlabel="x₁", ylabel="x₂", fmt=lambda v: num(v, 0))
p.regions(lambda x, y: int(sigmoid(w2[0] + w2[1] * x + w2[2] * y) >= 0.5), [NAVY, AMBER], step=len(snaps_at))
p.dots(A, NAVY, r=5.5)
p.dots(B, AMBER, r=5.5, shape="s")


def boundary(w, level=0.5):
    z = math.log(level / (1 - level))
    return [(x, (z - w[0] - w[1] * x) / w[2]) for x in (-0.5, 7.5)]


for i, it in enumerate(snaps_at, 1):
    last = i == len(snaps_at)
    p.line(boundary(snaps[it]), INK if last else STEEL, 2.6 if last else 1.8, dash=None if last else "5 4",
           step=i, until=None if last else i + 1)
for lvl in (0.1, 0.9):
    p.line(boundary(w2, lvl), INK3, 1.2, dash="2 4", step=len(snaps_at))
S.section(
    "La frontière, apprise pas à pas",
    cols(
        stack(p.svg(), legend([(NAVY, "classe 0", "o"), (AMBER, "classe 1", "s")])),
        stack(
            tbl(["Itérations", "w₀", "w₁", "w₂"],
                [[str(it), num(snaps[it][0]), num(snaps[it][1]), num(snaps[it][2])] for it in snaps_at],
                cls="c", steps=[1, 2, 3, 4]),
            co("ex", "Ce qu’on voit", f"La frontière z = 0 tourne et se place entre les deux nuages. Les pointillés fins "
               f"sont les lignes p = 0,1 et p = 0,9 : plus on s’éloigne de la frontière, plus le modèle est sûr. "
               f"Exactitude sur ces 50 points : {num(acc * 100, 0)} %.", tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Animé",
    notes="Données simulées : deux nuages gaussiens de 25 points. Descente de gradient complète, α = 0,4. Les droites "
    "intermédiaires sont les frontières après 2, 10, 60 et 2 000 itérations.",
)

w_ex = (-4.0, 0.8)
S.exercise(
    1, "Probabilité et décision",
    qbox("<b>Modèle appris :</b> z = −4 + 0,8·h, où h est le nombre d’heures de travail.")
    + ul(["Calculez la probabilité de réussite pour h = 3 et pour h = 6.", "Quelle décision avec le seuil 0,5 ?",
          "À partir de combien d’heures le modèle prédit-il la réussite ?"]),
    corr([
        f"h = 3 : z = −4 + 2,4 = −1,6 et p = σ(−1,6) ≈ {num(sigmoid(-1.6), 2)}. Décision : échec.",
        f"h = 6 : z = −4 + 4,8 = 0,8 et p = σ(0,8) ≈ {num(sigmoid(0.8), 2)}. Décision : réussite.",
        "Frontière : z = 0 ⇔ 0,8·h = 4 ⇔ h = 5.",
    ], "p ≈ 0,17 puis 0,69 ; réussite prédite à partir de 5 heures."),
    minutes=8,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Apprendre les poids", "L’entropie croisée et son gradient")

p = Plot(0, 1, 0, 5, w=560, h=300, label="Coût d’un exemple selon la probabilité prédite")
p.axes(xticks=[0, 0.25, 0.5, 0.75, 1], yticks=[0, 1, 2, 3, 4, 5], xlabel="p prédite", ylabel="coût", fmt=lambda v: num(v, 2))
p.fn(lambda x: -math.log(max(x, 1e-4)), NAVY, 2.8, lo=0.007, step=1)
p.fn(lambda x: -math.log(max(1 - x, 1e-4)), RED, 2.8, hi=0.993, step=2)
p.text(0.1, 4.6, "si y = 1 : −log p", fill=NAVY, weight=600, size=13, step=1)
p.text(0.9, 4.6, "si y = 0 : −log(1 − p)", fill=RED, weight=600, size=13, anchor="end", step=2)
S.section(
    "Mesurer l’erreur : l’entropie croisée",
    cols(
        stack(p.svg()),
        stack(
            eq("J(w) = −<sup>1</sup>⁄<sub>n</sub> Σ [ y log p + (1 − y) log(1 − p) ]"),
            co("def", "Lire la formule", "Pour un exemple positif, le coût est −log p : nul si p = 1, infini si p → 0. "
               "Le modèle est puni d’autant plus qu’il se trompe <b>avec assurance</b>."),
            co("warn", "Pourquoi pas la MSE ?", "Avec la sigmoïde, la MSE n’est plus convexe : la descente peut "
               "s’arrêter dans un creux local. L’entropie croisée, elle, est convexe.", tight=True),
            co("tip", "D’où vient-elle ?", "C’est l’opposé de la log-vraisemblance : minimiser J revient à choisir les "
               "poids qui rendent les étiquettes observées les plus probables.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Animé",
)

S.section(
    "Le gradient : une forme déjà connue",
    cols(
        stack(
            eq("∂J/∂w<sub>j</sub> = <sup>1</sup>⁄<sub>n</sub> Σ (p<sub>i</sub> − y<sub>i</sub>) x<sub>ij</sub>"),
            eq("w ← w − α · <sup>1</sup>⁄<sub>n</sub> Xᵀ(p − y)"),
        ),
        stack(
            co("key", "La même mise à jour qu’en régression linéaire", "On remplace seulement la prédiction ŷ = Xw par "
               "p = σ(Xw). L’erreur (p − y) pondère chaque exemple : un exemple bien classé avec assurance ne pousse "
               "presque plus les poids."),
            co("warn", "Pas de formule fermée", "Annuler ce gradient ne donne pas d’équation qu’on sait résoudre : il faut "
               "itérer (gradient, Newton, L-BFGS dans scikit-learn).", tight=True),
        ),
    ),
    tag="Cours",
)

pts = [(1, 0), (2, 0), (4, 1), (5, 1)]
alpha = 0.5
w = [0.0, 0.0]
rows = []
pr = [sigmoid(w[0] + w[1] * x) for x, _ in pts]
g0 = sum(p_ - y for p_, (x, y) in zip(pr, pts)) / 4
g1 = sum((p_ - y) * x for p_, (x, y) in zip(pr, pts)) / 4
w1 = [w[0] - alpha * g0, w[1] - alpha * g1]
pr1 = [sigmoid(w1[0] + w1[1] * x) for x, _ in pts]
S.section(
    "Un pas de gradient à la main",
    cols(
        stack(
            qbox("<b>Données :</b> (x, y) = (1, 0), (2, 0), (4, 1), (5, 1). Départ w₀ = w₁ = 0, α = 0,5."),
            tbl(["x", "y", "p = σ(0)", "p − y", "(p − y)·x"],
                [[str(x), str(y), "0,5", num(0.5 - y, 1), num((0.5 - y) * x, 1)] for x, y in pts], cls="c",
                steps=[1, 1, 1, 1]),
        ),
        stack(
            corr([
                f"Moyennes : ∂J/∂w₀ = {num(g0, 2)} et ∂J/∂w₁ = (0,5 + 1 − 2 − 2,5) / 4 = {num(g1, 2)}.",
                f"Mise à jour : w₀ = 0 − 0,5 × {num(g0, 2)} = {num(w1[0], 3)} et w₁ = 0 + 0,5 × 0,75 = {num(w1[1], 3)}.",
                "Nouvelles probabilités : " + ", ".join(num(v, 2) for v in pr1)
                + ". Les positifs montent, mais les négatifs aussi : avec w₀ = 0, la frontière reste en x = 0. "
        "Les pas suivants feront baisser w₀ et la déplaceront vers x = 3.",
            ]),
        ),
    ),
    tag="Exécution pas à pas",
)

Xp = [[1, x] for x, _ in pts]
yp = [y for _, y in pts]
w_p, _ = logistic_fit(Xp, yp, alpha=0.5, iters=1000)
S.section(
    "La régression logistique en Python, sans bibliothèque",
    cols(
        code("""import math

def sigmoide(z):
    return 1 / (1 + math.exp(-z))

donnees = [(1, 0), (2, 0), (4, 1), (5, 1)]
w0, w1, alpha = 0.0, 0.0, 0.5
for _ in range(1000):
    g0 = g1 = 0.0
    for x, y in donnees:
        erreur = sigmoide(w0 + w1 * x) - y
        g0 += erreur / len(donnees)
        g1 += erreur * x / len(donnees)
    w0, w1 = w0 - alpha * g0, w1 - alpha * g1
print(round(w0, 2), round(w1, 2), round(-w0 / w1, 2))""", "logistique.py",
             f"{round(w_p[0], 2)} {round(w_p[1], 2)} {round(-w_p[0] / w_p[1], 2)}"),
        stack(
            co("ex", "Lire la sortie", f"La frontière est en x = {num(-w_p[0] / w_p[1], 2)}, au milieu des deux groupes "
               "(2 et 4). Les poids continuent de grandir si on itère plus : les données sont parfaitement séparables, "
               "et le modèle devient de plus en plus sûr."),
            co("warn", "Données séparables", "Sans régularisation, les poids divergent lentement vers l’infini. "
               "C’est une raison de plus de régulariser (paramètre C de scikit-learn).", tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Python",
)

S.exercise(
    2, "Un pas de gradient",
    qbox("<b>Données :</b> (x, y) = (0, 0) et (2, 1). Départ w₀ = w₁ = 0, α = 1.")
    + ul(["Calculez les deux gradients.", "Mettez les poids à jour.", "Quelle est la nouvelle probabilité pour x = 2 ?"]),
    corr([
        "p = 0,5 pour les deux points. Erreurs p − y : 0,5 et −0,5.",
        "∂J/∂w₀ = (0,5 − 0,5)/2 = 0 et ∂J/∂w₁ = (0,5 × 0 − 0,5 × 2)/2 = −0,5.",
        "w₀ = 0 et w₁ = 0 + 1 × 0,5 = 0,5.",
        f"Pour x = 2 : z = 1 et p = σ(1) ≈ {num(sigmoid(1), 3)}.",
    ], "w = (0 ; 0,5) et p(x = 2) ≈ 0,73."),
    minutes=8,
)

S.vote(
    "Question éclair",
    "Un exemple positif (y = 1) reçoit p = 0,01. Que vaut son coût dans l’entropie croisée ?",
    ["0,01", "0,99", "environ 4,6", "1"],
    "C",
    f"Le coût vaut −log(0,01) ≈ {num(-math.log(0.01), 1)}. Se tromper avec assurance coûte cher : c’est voulu.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Seuil, cotes et régularisation")

probs = [0.95, 0.88, 0.81, 0.74, 0.66, 0.58, 0.47, 0.41, 0.33, 0.27, 0.18, 0.06]
truth = [1, 1, 1, 0, 1, 1, 0, 1, 0, 0, 0, 0]


def metrics(th):
    tp = sum(1 for p_, t in zip(probs, truth) if p_ >= th and t)
    fp = sum(1 for p_, t in zip(probs, truth) if p_ >= th and not t)
    fn = sum(1 for p_, t in zip(probs, truth) if p_ < th and t)
    prec = tp / (tp + fp) if tp + fp else 0
    rec = tp / (tp + fn) if tp + fn else 0
    return tp, fp, fn, prec, rec


rows = []
for th in (0.3, 0.5, 0.7):
    tp, fp, fn, pr_, rc = metrics(th)
    rows.append([num(th, 1), str(tp), str(fp), str(fn), num(pr_, 2), num(rc, 2)])
S.section(
    "Choisir le seuil",
    cols(
        stack(
            lead("0,5 n’est qu’une convention. Le seuil se choisit selon le <b>coût des erreurs</b>."),
            tbl(["Seuil", "VP", "FP", "FN", "Précision", "Rappel"], rows, cls="c", steps=[1, 2, 3]),
            caption("Douze patients, probabilités prédites de 0,95 à 0,06, six malades. VP : vrais positifs, FP : faux "
                    "positifs, FN : malades non détectés."),
        ),
        stack(
            co("ex", "Dépistage", "Rater un malade coûte plus cher qu’un test de contrôle inutile : on <b>baisse</b> le seuil "
               "pour augmenter le rappel."),
            co("ex", "Filtre anti-spam", "Perdre un vrai courriel coûte plus cher que laisser passer un spam : on "
               "<b>monte</b> le seuil pour gagner en précision."),
            co("tip", "Pour aller plus loin", "La courbe ROC balaie tous les seuils d’un coup : voir la séance sur "
               "l’évaluation des modèles.", tight=True),
        ),
    ),
    tag="Méthode",
)

S.section(
    "Lire un coefficient : les cotes",
    cols(
        stack(
            eq("cote = <sup>p</sup>⁄<sub>1 − p</sub>   et   log(cote) = z = w<sub>0</sub> + Σ w<sub>j</sub>x<sub>j</sub>"),
            co("def", "La cote (odds)", "p = 0,8 donne une cote de 4 : « 4 contre 1 ». La régression logistique est "
               "linéaire sur le <b>logarithme de la cote</b>."),
        ),
        stack(
            co("key", "Interprétation de wⱼ", f"Augmenter xⱼ de 1 <b>multiplie la cote par e<sup>wⱼ</sup></b>. Avec "
               f"w = 0,8 par heure de travail, chaque heure multiplie la cote de réussite par e<sup>0,8</sup> ≈ "
               f"{num(math.exp(0.8), 2)}."),
            co("warn", "Pas la probabilité", "L’effet sur p lui-même dépend du point de départ : +1 heure fait passer p "
               "de 0,17 à 0,31 à 3 heures, mais de 0,69 à 0,83 à 6 heures.", tight=True),
        ),
    ),
    tag="Cours",
)

S.section(
    "Régulariser la régression logistique",
    cols(
        stack(
            eq("J(w) = entropie croisée + λ ‖w‖²"),
            ul(["mêmes pénalités qu’en régression : <b>L2</b> (par défaut), <b>L1</b> pour sélectionner des variables, "
                "ou Elastic Net ;",
                "scikit-learn règle l’inverse de la pénalité : <b>C = 1/λ</b>. Petit C : modèle très régularisé ;",
                "standardiser les variables avant, pour que la pénalité traite chacune de la même façon."]),
        ),
        code("""from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

modele = make_pipeline(StandardScaler(),
                       LogisticRegression(C=1.0))
modele.fit(X_train, y_train)
p = modele.predict_proba(X_test)[:, 1]   # P(y = 1)
y_pred = (p >= 0.3).astype(int)          # seuil choisi""", "logistique_sklearn.py"),
    ),
    tag="Python",
)

# Non-linear boundary with polynomial features.
rng = Rng(5)
inner = []
outer = []
for _ in range(40):
    a = rng.uniform(0, 2 * math.pi)
    r = abs(rng.gauss(0.9, 0.35))
    inner.append((r * math.cos(a), r * math.sin(a)))
for _ in range(40):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.gauss(2.4, 0.35)
    outer.append((r * math.cos(a), r * math.sin(a)))
feat = lambda x, y: [1, x, y, x * x, y * y, x * y]
Xc = [feat(x, y) for x, y in inner + outer]
yc = [0] * 40 + [1] * 40
wc, _ = logistic_fit(Xc, yc, alpha=0.3, iters=4000)
wl, _ = logistic_fit([[1, x, y] for x, y in inner + outer], yc, alpha=0.3, iters=4000)
acc_lin = sum((sigmoid(wl[0] + wl[1] * x + wl[2] * y) >= 0.5) == bool(t) for (x, y), t in zip(inner + outer, yc)) / 80
acc_poly = sum((sigmoid(sum(a * b for a, b in zip(feat(x, y), wc))) >= 0.5) == bool(t)
               for (x, y), t in zip(inner + outer, yc)) / 80


def ring_plot(clf, title):
    p = Plot(-3.4, 3.4, -3.4, 3.4, w=380, h=360, pad=(14, 14, 14, 14), label=title)
    p.regions(clf, [NAVY, AMBER], nx=48, ny=48, opacity=0.18)
    p.dots(inner, NAVY, r=4.5)
    p.dots(outer, AMBER, r=4.5, shape="s")
    p.text(-3.2, 3.1, title, fill=INK2, weight=600, size=13)
    return p.svg()


S.section(
    "Quand la frontière n’est pas une droite",
    stack(
        cols(
            ring_plot(lambda x, y: int(sigmoid(wl[0] + wl[1] * x + wl[2] * y) >= 0.5), "Variables x₁, x₂"),
            ring_plot(lambda x, y: int(sigmoid(sum(a * b for a, b in zip(feat(x, y), wc))) >= 0.5),
                      "Avec x₁², x₂², x₁x₂"),
        ),
        caption(f"Deux anneaux. Une frontière droite plafonne à {num(acc_lin * 100, 0)} % d’exactitude ; en ajoutant "
                f"les termes de degré 2, la frontière z = 0 devient une ellipse et atteint {num(acc_poly * 100, 0)} %."),
        co("key", "La même astuce qu’en régression", "On fabrique des variables, le modèle reste linéaire en w. "
           "Les SVM à noyau et les réseaux de neurones automatisent cette fabrication.", tight=True),
    ),
    tag="Cours",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Plusieurs classes", "Un contre tous, puis la softmax")

rng = Rng(19)
centres = [(1.5, 1.5), (5.0, 2.0), (3.2, 5.0)]
groups = [[(rng.gauss(cx, 0.8), rng.gauss(cy, 0.8)) for _ in range(20)] for cx, cy in centres]


def softmax_fit(groups, alpha=0.3, iters=3000):
    K = len(groups)
    data = [((1, x, y), k) for k, g in enumerate(groups) for x, y in g]
    W = [[0.0, 0.0, 0.0] for _ in range(K)]
    for _ in range(iters):
        G = [[0.0, 0.0, 0.0] for _ in range(K)]
        for r, k in data:
            pk = softmax([sum(a * b for a, b in zip(W[c], r)) for c in range(K)])
            for c in range(K):
                e = pk[c] - (1 if c == k else 0)
                for j in range(3):
                    G[c][j] += e * r[j] / len(data)
        W = [[W[c][j] - alpha * G[c][j] for j in range(3)] for c in range(K)]
    return W


W = softmax_fit(groups)
cls3 = lambda x, y: max(range(3), key=lambda c: W[c][0] + W[c][1] * x + W[c][2] * y)
p = Plot(-0.5, 7, -0.5, 7, w=440, h=380, pad=(14, 14, 14, 14), label="Trois classes")
p.regions(cls3, [NAVY, AMBER, GREEN], nx=52, ny=48, opacity=0.18, step=1)
for g, colour, shape in zip(groups, [NAVY, AMBER, GREEN], ["o", "s", "o"]):
    p.dots(g, colour, r=5, shape=shape)
z_ex = [2, 1, 0.1]
sm = softmax(z_ex)
S.section(
    "La régression softmax",
    cols(
        stack(p.svg(), caption("Trois classes, une région par classe, séparées par des segments de droite. "
                               "Modèle softmax entraîné par descente de gradient.")),
        stack(
            eq("p<sub>k</sub> = <sup>e<sup>z<sub>k</sub></sup></sup>⁄<sub>Σ<sub>j</sub> e<sup>z<sub>j</sub></sup></sub>"),
            co("def", "Un score par classe", "Chaque classe k a ses propres poids et un score z<sub>k</sub>. La softmax "
               "transforme les K scores en K probabilités positives de somme 1. On prédit la classe la plus probable."),
            co("ex", "Exemple", f"Scores (2 ; 1 ; 0,1) → probabilités ({num(sm[0], 3)} ; {num(sm[1], 3)} ; "
               f"{num(sm[2], 3)}).", tight=True),
            co("tip", "Un contre tous", "L’autre approche : K classifieurs binaires « classe k contre les autres », puis "
               "le plus confiant l’emporte. Plus simple, mais les probabilités ne somment pas à 1.", tight=True),
        ),
        c="1.1fr 1fr",
    ),
    tag="Animé",
)

ex3 = softmax([1, 0, -1])
S.exercise(
    3, "La softmax à la main",
    qbox("<b>Scores :</b> z = (1 ; 0 ; −1) pour les classes chat, chien, oiseau. On donne e ≈ 2,718 et e⁻¹ ≈ 0,368.")
    + ul(["Calculez les trois probabilités.", "Quelle classe est prédite ?",
          "Que deviennent les probabilités si on ajoute 5 à chaque score ?"]),
    corr([
        "Exponentielles : 2,718 ; 1 ; 0,368. Somme : 4,086.",
        f"p = ({num(ex3[0], 3)} ; {num(ex3[1], 3)} ; {num(ex3[2], 3)}) : on prédit « chat ».",
        "Ajouter une constante à tous les scores multiplie numérateur et dénominateur par e⁵ : les probabilités ne "
        "changent pas. (C’est ce qu’on exploite en soustrayant le max pour éviter les débordements.)",
    ], "chat, avec une probabilité d’environ 0,67."),
    minutes=8,
)

S.section(
    "Avec scikit-learn",
    cols(
        code("""from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

X, y = load_iris(return_X_y=True)          # 3 espèces
X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.3, stratify=y, random_state=0)

modele = LogisticRegression(max_iter=500)  # softmax
modele.fit(X_tr, y_tr)
print(modele.predict_proba(X_te[:2]).round(2))
print(modele.score(X_te, y_te))            # exactitude""", "softmax_iris.py"),
        stack(
            co("key", "Une seule interface", "<code class=\"i\">fit</code>, <code class=\"i\">predict</code>, "
               "<code class=\"i\">predict_proba</code> : comme pour tous les modèles de scikit-learn. Avec plus de deux "
               "classes, LogisticRegression utilise la softmax."),
            co("tip", "À essayer", "Changez C (0,01 ; 1 ; 100) et comparez l’exactitude de test. Que se passe-t-il pour "
               "les probabilités ?", tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Python",
)

S.vote(
    "Quiz de sortie",
    "Une régression logistique à deux variables peut-elle séparer deux classes disposées en anneaux concentriques ?",
    ["Oui, toujours", "Non, jamais", "Oui, si on ajoute des variables comme x₁² et x₂²", "Seulement avec la softmax"],
    "C",
    "Sa frontière est linéaire en ses variables. En ajoutant des termes de degré 2, la frontière devient une conique "
    "dans le plan d’origine.",
)

S.section(
    "À retenir de la séance",
    cards([
        ("Sigmoïde", "p = σ(w₀ + Σwⱼxⱼ), entre 0 et 1.", NAVY, "σ(z) = 1/(1 + e⁻ᶻ)"),
        ("Frontière", "z = 0 : un hyperplan. Classifieur linéaire.", STEEL, "ŷ = 1 si z ≥ 0"),
        ("Entropie croisée", "Convexe ; punit les erreurs sûres d’elles.", RED, "−[y log p + (1−y) log(1−p)]"),
        ("Gradient", "Xᵀ(p − y)/n, comme en régression linéaire.", AMBER, "w ← w − α∇J"),
        ("Seuil et cotes", "Seuil selon le coût des erreurs ; e^w multiplie la cote.", GREEN, "cote = p/(1 − p)"),
        ("Multiclasse", "Softmax : K scores, K probabilités de somme 1.", VIOLET, "pₖ = e^zₖ / Σ e^zⱼ"),
    ], n=3),
    tag="Synthèse",
)

S.write()
