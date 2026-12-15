"""IA · Non supervisé (2) : clustering avancé, représentations et séries temporelles."""

import math

from kit import (AMBER, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Rng, Session, caption, cards,
                 co, code, cols, corr, eq, legend, lead, num, qbox, stack, steps_row, tbl, ul)

S = Session(
    "intelligence-artificielle",
    "non-supervise-representations",
    "Non supervisé (2) : clustering avancé et représentations",
    "Clustering hiérarchique, DBSCAN, mélanges gaussiens et EM, t-SNE et UMAP, auto-encodeurs et espaces latents, "
    "clustering de séries temporelles avec DTW",
)

S.section(
    "Au-delà de k-means",
    steps_row([
        ("Hiérarchique", "Une hiérarchie de groupes, sans fixer k"),
        ("Densité", "DBSCAN : des formes quelconques et du bruit"),
        ("Probabiliste", "Mélanges gaussiens : des appartenances souples"),
        ("Représentations", "t-SNE, UMAP, auto-encodeurs, espaces latents"),
        ("Séries temporelles", "Comparer des courbes décalées : DTW"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "construire et lire un <b>dendrogramme</b>, et choisir un critère de liaison ;",
        "régler <b>DBSCAN</b> (ε, minPts) et reconnaître points cœurs, frontières et bruit ;",
        "dérouler une itération de l’algorithme <b>EM</b> pour un mélange gaussien ;",
        "expliquer ce qu’est un <b>espace latent</b> et ce qu’apprend un <b>auto-encodeur</b> ;",
        "calculer une distance <b>DTW</b> et l’utiliser pour regrouper des séries temporelles.",
    ])),
    notes="La séance précédente a couvert k-means, la PCA, la détection d’anomalies et le coefficient de silhouette. "
    "On s’appuie dessus.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Clustering hiérarchique")

pts = {"A": (1.0, 1.0), "B": (1.5, 1.4), "C": (5.0, 5.0), "D": (5.6, 4.6), "E": (3.2, 3.9), "F": (1.2, 2.6)}


def dist(a, b):
    return math.dist(a, b)


def agglomerate(points, linkage="single"):
    clusters = {k: [k] for k in points}
    merges = []
    while len(clusters) > 1:
        best = None
        keys = sorted(clusters)
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                ds = [dist(points[p], points[q]) for p in clusters[a] for q in clusters[b]]
                d = {"single": min(ds), "complete": max(ds), "average": sum(ds) / len(ds)}[linkage]
                if best is None or d < best[0] - 1e-12:
                    best = (d, a, b)
        d, a, b = best
        new = a + b
        merges.append((a, b, d, new))
        clusters[new] = clusters.pop(a) + clusters.pop(b)
    return merges


merges = agglomerate(pts, "single")
merges_c = agglomerate(pts, "complete")

# Leaf order from the final tree.
def leaves(name):
    for a, b, _, new in merges:
        if new == name:
            return leaves(a) + leaves(b)
    return [name]


order = leaves(merges[-1][3])
xpos = {k: i + 1 for i, k in enumerate(order)}
height = {k: 0.0 for k in pts}
top = max(m[2] for m in merges)
p = Plot(0.3, len(order) + 0.7, -0.35, top * 1.12, w=420, h=320, pad=(44, 14, 14, 32), label="Dendrogramme")
p.axes(xticks=[], yticks=[0, 1, 2], ylabel="distance de fusion", grid=False, fmt=lambda v: num(v, 0))
for k in order:
    p.text(xpos[k], -0.3, k, anchor="middle", fill=INK, weight=600, size=14)
for i, (a, b, d, new) in enumerate(merges, 1):
    p.line([(xpos[a], height[a]), (xpos[a], d), (xpos[b], d), (xpos[b], height[b])], NAVY, 2.4, step=i)
    xpos[new] = (xpos[a] + xpos[b]) / 2
    height[new] = d
cut = (merges[-2][2] + merges[-1][2]) / 2
p.line([(0.4, cut), (len(order) + 0.6, cut)], RED, 1.8, dash="6 4", step=len(merges) + 1)
p.text(len(order) + 0.6, cut + 0.08, "coupe : 2 groupes", anchor="end", fill=RED, size=12, weight=600,
       step=len(merges) + 1)

q = Plot(0, 6.5, 0, 6, w=320, h=300, pad=(30, 12, 12, 28), label="Six points")
q.axes(xticks=[0, 2, 4, 6], yticks=[0, 2, 4, 6], fmt=lambda v: num(v, 0))
for k, (x, y) in pts.items():
    q.dots([(x, y)], NAVY, r=6)
    q.text(x + 0.18, y + 0.18, k, fill=INK, weight=600, size=13)
S.section(
    "Fusionner pas à pas : le dendrogramme",
    cols(
        stack(q.svg()),
        stack(p.svg(), caption("Liaison simple. Chaque étape fusionne les deux groupes les plus proches ; la hauteur "
                               "du trait est la distance de fusion.")),
        stack(
            tbl(["Étape", "Fusion", "Distance"],
                [[str(i), f"{a} + {b}", num(d, 2)] for i, (a, b, d, _) in enumerate(merges, 1)], cls="c",
                steps=list(range(1, len(merges) + 1))),
            co("key", "Pas de k à fixer", "On coupe l’arbre à la hauteur voulue. Une grande marche verticale avant "
               "une fusion signale des groupes bien séparés.", tight=True),
        ),
        c="0.9fr 1.1fr 1fr",
    ),
    tag="Animé",
)

S.section(
    "Le critère de liaison",
    cols(
        tbl(["Liaison", "Distance entre deux groupes", "Comportement"], [
            ["Simple", "plus petite distance entre deux points", "suit des formes allongées ; effet de chaîne"],
            ["Complète", "plus grande distance entre deux points", "groupes compacts, sensibles aux points isolés"],
            ["Moyenne", "moyenne de toutes les distances", "compromis"],
            ["Ward", "hausse de l’inertie intra-groupe due à la fusion", "groupes sphériques, proche de k-means"],
        ], steps=[1, 2, 3, 4]),
        stack(
            co("ex", "Sur nos six points", f"Avec la liaison complète, les fusions se font dans le même ordre, mais "
               f"les hauteurs changent : la dernière passe de {num(merges[-1][2], 2)} à {num(merges_c[-1][2], 2)}. "
               f"La liaison complète mesure le diamètre du groupe fusionné, d’où une marche bien plus nette.",
               tight=True),
            co("warn", "Coût", "L’algorithme de base est en O(n²) en mémoire (toutes les distances) : il convient "
               "jusqu’à quelques dizaines de milliers de points.", tight=True),
            code("""from scipy.cluster.hierarchy import linkage, dendrogram, fcluster
Z = linkage(X, method="ward")
dendrogram(Z)
etiquettes = fcluster(Z, t=2, criterion="maxclust")""", "hierarchique.py"),
        ),
    ),
    tag="Cours",
)

# ----------------------------------------------------------------------------------------------
S.chapter("DBSCAN : le clustering par densité")

rng = Rng(4)
moons = []
truth = []
for i in range(60):
    t = math.pi * i / 59
    moons.append((math.cos(t) + rng.gauss(0, 0.07), math.sin(t) + rng.gauss(0, 0.07)))
    truth.append(0)
for i in range(60):
    t = math.pi * i / 59
    moons.append((1 - math.cos(t) + rng.gauss(0, 0.07), 0.45 - math.sin(t) + rng.gauss(0, 0.07)))
    truth.append(1)
for xy in ((-1.2, -0.6), (2.25, 1.2), (0.5, 1.4), (-0.9, 1.3), (2.3, -0.7), (0.4, -0.95)):
    moons.append(xy)
    truth.append(-1)


def kmeans(X, k, iters=50):
    C = [X[0], X[len(X) // 2]][:k]
    lab = [0] * len(X)
    for _ in range(iters):
        lab = [min(range(k), key=lambda c: math.dist(x, C[c])) for x in X]
        C = [tuple(sum(v) / max(1, sum(1 for l in lab if l == c)) for v in zip(*[x for x, l in zip(X, lab) if l == c]))
             or C[c] for c in range(k)]
    return lab


def dbscan(X, eps, min_pts):
    n = len(X)
    nb = [[j for j in range(n) if math.dist(X[i], X[j]) <= eps] for i in range(n)]
    core = [len(nb[i]) >= min_pts for i in range(n)]
    lab = [-1] * n
    c = 0
    for i in range(n):
        if lab[i] != -1 or not core[i]:
            continue
        stack_ = [i]
        lab[i] = c
        while stack_:
            j = stack_.pop()
            if not core[j]:
                continue
            for k in nb[j]:
                if lab[k] == -1:
                    lab[k] = c
                    stack_.append(k)
        c += 1
    return lab, core


km = kmeans(moons, 2)
db, core = dbscan(moons, 0.25, 5)
n_clusters = len(set(l for l in db if l >= 0))
n_noise = sum(1 for l in db if l < 0)
PAL = [NAVY, AMBER, GREEN, VIOLET, STEEL]


def moon_plot(labels, title, cores=None, step=None, until=None):
    p = Plot(-1.4, 2.4, -1.0, 1.75, w=380, h=290, pad=(12, 12, 12, 12), label=title)
    for (x, y), l, i in zip(moons, labels, range(len(moons))):
        if l < 0:
            p.dots([(x, y)], RED, r=4.5, shape="x", step=step, until=until)
        else:
            small = cores is not None and not cores[i]
            p.dots([(x, y)], PAL[l % len(PAL)], r=3 if small else 4.8, step=step, until=until,
                   opacity=0.65 if small else 1)
    p.text(-1.3, 1.62, title, fill=INK2, weight=600, size=13)
    return p.svg()


S.section(
    "Quand k-means échoue",
    stack(
        cols(moon_plot(km, "k-means, k = 2"), moon_plot(db, "DBSCAN, ε = 0,25, minPts = 5", cores=core)),
        caption(f"Deux croissants imbriqués et six points parasites. k-means coupe par une droite, car il cherche des "
                f"groupes ronds autour d’un centre. DBSCAN suit la densité : il trouve {n_clusters} groupes et "
                f"marque {n_noise} points comme <b>bruit</b> (croix rouges). Les petits points sont des points "
                f"frontières."),
    ),
    tag="Cours",
)

S.section(
    "Comment fonctionne DBSCAN",
    cols(
        stack(
            cards([
                ("Point cœur", "Au moins minPts points (lui compris) à distance ≤ ε.", NAVY, ""),
                ("Point frontière", "Pas cœur, mais dans le voisinage d’un point cœur.", AMBER, ""),
                ("Bruit", "Ni l’un ni l’autre : n’appartient à aucun groupe.", RED, ""),
            ], n=3, small=True),
            ul(["prendre un point cœur non visité et ouvrir un groupe ;",
                "y ajouter tout son voisinage, puis le voisinage de chaque nouveau point cœur, de proche en proche ;",
                "recommencer jusqu’à épuisement des points cœurs ; le reste est du bruit."]),
        ),
        stack(
            co("key", "Ce qu’on gagne", "Pas de k à donner, des groupes de forme quelconque, et une détection "
               "d’anomalies intégrée."),
            co("warn", "Ce qu’on perd", "Un seul ε pour tout le jeu : des groupes de densités très différentes posent "
               "problème (HDBSCAN lève cette limite). Standardiser les variables avant.", tight=True),
            co("tip", "Régler ε", "Tracer, pour chaque point, la distance à son k-ième voisin (k = minPts), triée : "
               "on prend ε au niveau du « coude ».", tight=True),
        ),
    ),
    tag="Cours",
)

line_pts = [1, 2, 3, 3.5, 7, 8, 8.5, 12]
db1, core1 = dbscan([(x, 0) for x in line_pts], 1.0, 3)
S.exercise(
    1, "DBSCAN à la main",
    qbox("Points sur une droite : " + " ; ".join(num(x, 1) for x in line_pts) + ". Paramètres ε = 1 et minPts = 3 "
         "(le point lui-même compte).")
    + ul(["Pour chaque point, comptez ses voisins à distance ≤ 1.", "Repérez les points cœurs, frontières et le bruit.",
          "Combien de groupes ?"]),
    corr([
        "Voisinages : 1 → {1, 2} ; 2 → {1, 2, 3} ; 3 → {2, 3, 3,5} ; 3,5 → {3, 3,5} ; 7 → {7, 8} ; "
        "8 → {7, 8, 8,5} ; 8,5 → {8, 8,5} ; 12 → {12}.",
        "Points cœurs (≥ 3 voisins) : " + ", ".join(num(x, 1) for x, c in zip(line_pts, core1) if c) + ".",
        "Frontières : 1 et 3,5 (voisins de 2 ou 3), 7 et 8,5 (voisins de 8). Bruit : 12.",
        f"{len(set(l for l in db1 if l >= 0))} groupes : {{1 ; 2 ; 3 ; 3,5}} et {{7 ; 8 ; 8,5}}.",
    ], "deux groupes et un point de bruit (12)."),
    minutes=10,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Mélanges gaussiens et algorithme EM")

rng = Rng(21)
data = sorted([rng.gauss(2.0, 0.7) for _ in range(45)] + [rng.gauss(5.5, 1.1) for _ in range(55)])


def npdf(x, m, s):
    return math.exp(-((x - m) / s) ** 2 / 2) / (s * math.sqrt(2 * math.pi))


def em(xs, mu, sd, pi, iters):
    hist = [(mu[:], sd[:], pi[:])]
    for _ in range(iters):
        R = []
        for x in xs:
            w = [pi[k] * npdf(x, mu[k], sd[k]) for k in range(2)]
            s = sum(w)
            R.append([v / s for v in w])
        for k in range(2):
            nk = sum(r[k] for r in R)
            mu[k] = sum(r[k] * x for r, x in zip(R, xs)) / nk
            sd[k] = math.sqrt(sum(r[k] * (x - mu[k]) ** 2 for r, x in zip(R, xs)) / nk)
            pi[k] = nk / len(xs)
        hist.append((mu[:], sd[:], pi[:]))
    return hist


hist = em(data, [3.0, 4.0], [1.5, 1.5], [0.5, 0.5], 40)
shown = (0, 1, 5, 40)
p = Plot(-1, 9.5, 0, 0.42, w=640, h=300, label="EM sur un mélange de deux gaussiennes")
p.axes(xticks=[0, 2, 4, 6, 8], yticks=[0, 0.2, 0.4], xlabel="x", fmt=lambda v: num(v, 1))
p.dots([(x, 0.012) for x in data], INK3, r=3.2, opacity=0.7)
for i, it in enumerate(shown, 1):
    mu, sd, pi = hist[it]
    last = i == len(shown)
    until = None if last else i + 1
    p.fn(lambda x, mu=mu, sd=sd, pi=pi: pi[0] * npdf(x, mu[0], sd[0]), NAVY, 2.6, n=240, step=i, until=until)
    p.fn(lambda x, mu=mu, sd=sd, pi=pi: pi[1] * npdf(x, mu[1], sd[1]), AMBER, 2.6, n=240, step=i, until=until)
    p.text(9.3, 0.39, f"itération {it}", anchor="end", fill=INK, weight=600, size=14, step=i, until=until)
mu_f, sd_f, pi_f = hist[-1]
S.section(
    "Des appartenances souples",
    cols(
        stack(p.svg(), caption("Cent valeurs tirées de deux gaussiennes (μ = 2 et 5,5). EM part de deux "
                               "composantes presque superposées et les sépare en quelques itérations.")),
        stack(
            eq("p(x) = Σ<sub>k</sub> π<sub>k</sub> · 𝒩(x ; μ<sub>k</sub>, σ<sub>k</sub>)"),
            tbl(["Itération", "μ₁", "μ₂", "π₁"],
                [[str(it), num(hist[it][0][0]), num(hist[it][0][1]), num(hist[it][2][0])] for it in shown],
                cls="c", steps=[1, 2, 3, 4]),
            co("def", "Un modèle génératif", "Chaque point vient d’une composante k, choisie avec probabilité πₖ. On "
               "ne sait pas laquelle : on estime une <b>probabilité d’appartenance</b> à chaque groupe.", tight=True),
        ),
        c="1.25fr 1fr",
    ),
    tag="Animé",
)

S.section(
    "L’algorithme EM",
    cols(
        stack(
            co("def", "Étape E (espérance)", "Pour chaque point, la <b>responsabilité</b> de chaque composante : "
               "r<sub>ik</sub> = π<sub>k</sub> 𝒩(x<sub>i</sub> ; μ<sub>k</sub>, σ<sub>k</sub>) / Σ<sub>j</sub> "
               "π<sub>j</sub> 𝒩(x<sub>i</sub> ; μ<sub>j</sub>, σ<sub>j</sub>)."),
            co("def", "Étape M (maximisation)", "Ré-estimer chaque composante avec ces poids : N<sub>k</sub> = "
               "Σ r<sub>ik</sub>, μ<sub>k</sub> = Σ r<sub>ik</sub> x<sub>i</sub> / N<sub>k</sub>, π<sub>k</sub> = "
               "N<sub>k</sub> / n, et σ<sub>k</sub> de même."),
        ),
        stack(
            co("key", "k-means en version souple", "k-means affecte chaque point à <b>un</b> centre (0 ou 1) ; EM le "
               "partage entre les composantes. k-means est le cas limite d’un mélange de gaussiennes rondes de même "
               "variance."),
            co("warn", "Optimum local", "Comme k-means, EM dépend de l’initialisation : on relance plusieurs fois "
               "(n_init) et on garde la meilleure vraisemblance. Choisir k avec le critère BIC.", tight=True),
            code("""from sklearn.mixture import GaussianMixture
gm = GaussianMixture(n_components=2, n_init=5).fit(X)
gm.predict_proba(X[:3])   # appartenances souples
gm.bic(X)                 # pour comparer plusieurs k""", "melange.py"),
        ),
    ),
    tag="Cours",
)

r_a = 0.5 * npdf(3, 2, 1)
r_b = 0.5 * npdf(3, 5, 1)
S.exercise(
    2, "Une étape E",
    qbox("Deux composantes de même poids (π = 0,5) et d’écart-type 1, centrées en μ₁ = 2 et μ₂ = 5. On observe "
         "x = 3. On donne e<sup>−0,5</sup> ≈ 0,607 et e<sup>−2</sup> ≈ 0,135.")
    + ul(["Calculez les responsabilités r₁ et r₂ de x = 3.", "Et pour x = 3,5 ?"]),
    corr([
        "Les facteurs communs (π et 1/√(2π)) se simplifient : il reste e<sup>−(3−2)²/2</sup> = e<sup>−0,5</sup> et "
        "e<sup>−(3−5)²/2</sup> = e<sup>−2</sup>.",
        f"r₁ = 0,607 / (0,607 + 0,135) ≈ {num(r_a / (r_a + r_b), 3)} et r₂ ≈ {num(r_b / (r_a + r_b), 3)}.",
        "x = 3,5 est à égale distance des deux centres : r₁ = r₂ = 0,5.",
    ], "r₁ ≈ 0,82 ; r₂ ≈ 0,18."),
    minutes=8,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Représentations et espaces latents")

S.section(
    "Visualiser en 2D : t-SNE et UMAP",
    cols(
        tbl(["", "ACP", "t-SNE", "UMAP"], [
            ["Type", "linéaire", "non linéaire", "non linéaire"],
            ["Préserve", "la variance globale", "les voisinages proches", "les voisinages, un peu de structure globale"],
            ["Vitesse", "très rapide", "lente au-delà de 10⁵ points", "rapide"],
            ["Nouveaux points", "projection directe", "non (il faut tout refaire)", "oui (transform)"],
            ["Usage", "pré-traitement, compression", "exploration visuelle", "exploration, pré-traitement"],
        ], steps=[1, 2, 3, 4, 5]),
        stack(
            co("def", "L’idée de t-SNE", "Convertir les distances en probabilités d’être voisins, en haute dimension "
               "puis en 2D, et déplacer les points 2D pour que les deux distributions se ressemblent."),
            co("warn", "Ne pas sur-interpréter", "Avec t-SNE, la taille d’un groupe et la distance entre deux groupes "
               "n’ont pas de sens. Le paramètre <i>perplexité</i> (5 à 50) change beaucoup la figure : en essayer "
               "plusieurs.", tight=True),
        ),
    ),
    tag="Cours",
)


def nn_diagram():
    layers = [6, 4, 2, 4, 6]
    xsx = [60, 180, 300, 420, 540]
    colours = [STEEL, STEEL, AMBER, STEEL, STEEL]
    out = []
    pos = []
    for li, (n, x) in enumerate(zip(layers, xsx)):
        ys = [150 + (j - (n - 1) / 2) * 38 for j in range(n)]
        pos.append([(x, y) for y in ys])
    for li in range(len(layers) - 1):
        step = li + 1
        for (x1, y1) in pos[li]:
            for (x2, y2) in pos[li + 1]:
                out.append(f'<line class="rv" data-step="{step}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                           f'stroke="{LINE}" stroke-width="1"/>')
    for li, layer in enumerate(pos):
        step = li if li else None
        for (x, y) in layer:
            attr = f' class="rv" data-step="{step}"' if step else ""
            out.append(f'<circle{attr} cx="{x}" cy="{y}" r="11" fill="#fff" stroke="{colours[li]}" stroke-width="2.4"/>')
    labels = [(60, "entrée x"), (180, "encodeur"), (300, "code z"), (420, "décodeur"), (540, "sortie x̂")]
    for i, (x, s) in enumerate(labels):
        attr = f' class="rv" data-step="{i}"' if i else ""
        out.append(f'<text{attr} x="{x}" y="290" text-anchor="middle" font-size="14" font-weight="600" '
                   f'fill="{AMBER if i == 2 else INK}">{s}</text>')
    return ('<svg class="fig" viewBox="0 0 600 310" role="img" aria-label="Auto-encodeur" '
            'style="width:100%;height:auto">' + "".join(out) + "</svg>")


S.section(
    "Les auto-encodeurs",
    cols(
        stack(nn_diagram(), caption("Un réseau qui doit reproduire son entrée en passant par un goulot étroit : le "
                                    "<b>code</b> z, de petite dimension.")),
        stack(
            eq("z = f<sub>θ</sub>(x)  puis  x̂ = g<sub>φ</sub>(z)"),
            eq("perte = ‖x − x̂‖²"),
            co("key", "Pourquoi ça marche", "Pour reconstruire x à partir de deux nombres, le réseau doit trouver ce qui "
               "<b>compte</b> dans les données. Aucune étiquette n’est nécessaire : la cible est l’entrée elle-même "
               "(apprentissage auto-supervisé)."),
            co("ex", "Lien avec l’ACP", "Un auto-encodeur linéaire avec une perte quadratique retrouve le même "
               "sous-espace que l’ACP. Les couches non linéaires lui permettent de suivre des structures courbes.",
               tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Animé",
)

S.section(
    "L’espace latent : à quoi sert-il ?",
    cols(
        cards([
            ("Clustering", "Regrouper les codes z plutôt que les données brutes : k-means, GMM ou DBSCAN dans l’espace "
             "latent.", NAVY, "deep clustering"),
            ("Anomalies", "Un exemple mal reconstruit (‖x − x̂‖ élevé) ne ressemble pas aux données d’entraînement.",
             RED, "seuil sur l’erreur"),
            ("Compression", "Stocker ou transmettre z à la place de x.", STEEL, "z de dimension 2 à 64"),
            ("Génération", "Les auto-encodeurs variationnels (VAE) imposent une forme à l’espace latent : on peut y "
             "tirer de nouveaux z et les décoder.", VIOLET, "VAE"),
        ], n=2),
        stack(
            co("def", "Apprentissage de représentations", "Apprendre une transformation des données où les tâches "
               "suivantes deviennent simples. Les plongements de mots, les modèles de langue et les modèles "
               "auto-supervisés de séries temporelles suivent cette logique."),
            code("""import torch.nn as nn

encodeur = nn.Sequential(nn.Linear(64, 32), nn.ReLU(),
                         nn.Linear(32, 2))
decodeur = nn.Sequential(nn.Linear(2, 32), nn.ReLU(),
                         nn.Linear(32, 64))
# pour chaque lot x : perte = ((decodeur(encodeur(x)) - x)**2).mean()""", "autoencodeur.py"),
        ),
    ),
    tag="Cours",
)

S.vote(
    "Question éclair",
    "Un auto-encodeur entraîné sur des battements cardiaques normaux reçoit un battement anormal. Que se passe-t-il, "
    "le plus souvent ?",
    ["Il le reconstruit parfaitement", "L’erreur de reconstruction est élevée", "Le code z est nul",
     "Le réseau refuse l’entrée"],
    "B",
    "Le réseau n’a appris à reconstruire que ce qui ressemble aux données d’entraînement. Une forte erreur de "
    "reconstruction sert de score d’anomalie.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Clustering de séries temporelles")

ts_a = [0, 1, 3, 2, 1, 0]
ts_b = [0, 0, 1, 3, 2, 1]


def dtw(a, b):
    n, m = len(a), len(b)
    D = [[math.inf] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = abs(a[i - 1] - b[j - 1]) + min(D[i - 1][j], D[i][j - 1], D[i - 1][j - 1])
    path = [(n, m)]
    i, j = n, m
    while (i, j) != (1, 1):
        cands = [(D[i - 1][j - 1], i - 1, j - 1), (D[i - 1][j], i - 1, j), (D[i][j - 1], i, j - 1)]
        _, i, j = min(c for c in cands if c[1] >= 1 and c[2] >= 1)
        path.append((i, j))
    return D, path[::-1]


D, path = dtw(ts_a, ts_b)
euc = sum(abs(x - y) for x, y in zip(ts_a, ts_b))

p = Plot(-0.5, 5.5, -4.8, 3.6, w=560, h=340, pad=(16, 16, 16, 16), label="Alignement DTW")
off = -4.2
p.line([(i, v) for i, v in enumerate(ts_a)], NAVY, 2.8)
p.dots([(i, v) for i, v in enumerate(ts_a)], NAVY, r=5)
p.line([(i, v + off) for i, v in enumerate(ts_b)], AMBER, 2.8)
p.dots([(i, v + off) for i, v in enumerate(ts_b)], AMBER, r=5, shape="s")
for i in range(6):
    p.line([(i, ts_a[i]), (i, ts_b[i] + off)], RED, 1.3, dash="3 3", step=1, until=2)
for i, j in path:
    p.line([(i - 1, ts_a[i - 1]), (j - 1, ts_b[j - 1] + off)], GREEN, 1.6, step=2)
p.text(-0.4, 3.3, "série a", fill=NAVY, weight=600, size=13)
p.text(-0.4, off - 0.3, "série b (même forme, décalée)", fill=AMBER, weight=600, size=13)
S.section(
    "Comparer deux courbes décalées",
    cols(
        stack(p.svg(), legend([(RED, "point à point (euclidienne)", "line"), (GREEN, "alignement DTW", "line")])),
        stack(
            co("warn", "La distance point à point", f"Comparer a[t] à b[t] pénalise le décalage : somme des écarts = "
               f"{euc}, alors que les deux séries ont la même forme."),
            co("def", "Dynamic Time Warping", "DTW autorise à étirer le temps : un point de a peut être apparié à "
               "plusieurs points de b. On cherche l’alignement de coût minimal, par programmation dynamique.",
               tight=True),
            co("ex", "Résultat", f"Distance DTW = {num(D[-1][-1], 0)} : l’alignement absorbe le décalage.", tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Animé",
)

order_cells = sorted(((i, j) for i in range(1, 7) for j in range(1, 7)), key=lambda c: (c[0], c[1]))
rows = []
for i in range(1, 7):
    row = [f"a = {ts_a[i - 1]}"]
    for j in range(1, 7):
        on_path = (i, j) in path
        val = num(D[i][j], 0)
        row.append(f"<b>{val}</b>" if on_path else val)
    rows.append(row)
S.section(
    "La table de DTW",
    cols(
        stack(
            eq("D(i, j) = |a<sub>i</sub> − b<sub>j</sub>| + min( D(i−1, j), D(i, j−1), D(i−1, j−1) )"),
            tbl([""] + [f"b = {v}" for v in ts_b], rows, cls="c", steps=list(range(1, 7)),
                hl_rows=[]),
            caption("En gras : le chemin d’alignement optimal, retrouvé en remontant depuis la case (6, 6)."),
        ),
        stack(
            co("key", "La même idée qu’en programmation dynamique", "Chaque case ne dépend que de ses trois voisines "
               "déjà calculées : O(n·m) opérations, comme la distance d’édition vue plus tôt dans le cours."),
            co("tip", "Accélérer", "On limite souvent le chemin à une bande autour de la diagonale (fenêtre de "
               "Sakoe-Chiba) : plus rapide, et on évite les alignements absurdes.", tight=True),
            code("""def dtw(a, b):
    n, m = len(a), len(b)
    D = [[float("inf")] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cout = abs(a[i-1] - b[j-1])
            D[i][j] = cout + min(D[i-1][j], D[i][j-1], D[i-1][j-1])
    return D[n][m]

print(dtw([0, 1, 3, 2, 1, 0], [0, 0, 1, 3, 2, 1]))""", "dtw.py", f"{num(D[-1][-1], 0)}"),
        ),
    ),
    tag="Exécution pas à pas",
)

e_a, e_b = [1, 2, 3], [1, 3, 3]
De, pe = dtw(e_a, e_b)
S.exercise(
    3, "DTW à la main",
    qbox("Calculez la distance DTW (coût |aᵢ − bⱼ|) entre a = (1, 2, 3) et b = (1, 3, 3). Comparez à la somme des "
         "écarts point à point.")
    + ul(["Remplissez la table 3 × 3.", "Donnez la distance et le chemin optimal."]),
    corr([
        "Ligne a = 1 : 0 ; 2 ; 4. Ligne a = 2 : 1 ; 1 ; 2. Ligne a = 3 : 3 ; 1 ; 1.",
        f"Distance DTW = {num(De[-1][-1], 0)}. Chemin : " + " → ".join(f"({i}, {j})" for i, j in pe) + ".",
        "Point à point : 0 + 1 + 0 = 1. Ici il n’y a pas de décalage à absorber, et DTW n’est pas plus petite : "
        "elle ne l’est jamais plus que la distance point à point, qui est l’un des chemins possibles.",
    ], f"DTW = {num(De[-1][-1], 0)}, égale à la somme des écarts point à point."),
    minutes=10,
)

S.section(
    "Trois façons de regrouper des séries",
    stack(
        tbl(["Approche", "Principe", "Exemples d’outils"], [
            ["Sur les valeurs brutes", "une distance entre séries (euclidienne, DTW), puis k-medoids ou clustering "
             "hiérarchique", "tslearn : TimeSeriesKMeans(metric=\"dtw\"), k-Shape"],
            ["Sur des caractéristiques", "résumer chaque série (moyenne, tendance, saisonnalité, autocorrélation), "
             "puis un clustering classique", "tsfresh, catch22"],
            ["Sur des représentations apprises", "un encodeur (auto-encodeur, modèle auto-supervisé) produit un vecteur "
             "par série, regroupé dans l’espace latent", "auto-encodeurs récurrents ou convolutifs, apprentissage "
             "contrastif"],
        ], steps=[1, 2, 3]),
        cols(
            co("warn", "Normaliser chaque série", "Sans z-normalisation, on regroupe par niveau moyen plutôt que par "
               "forme.", tight=True),
            co("warn", "La moyenne de séries", "Avec DTW, la « moyenne » d’un groupe n’est pas la moyenne point à "
               "point : on utilise un médoïde ou une moyenne DTW (DBA).", tight=True),
        ),
    ),
    tag="Méthode",
)

S.vote(
    "Quiz de sortie",
    "Vous devez regrouper des milliers de points GPS formant des itinéraires de formes variées, avec des relevés "
    "aberrants. Quel algorithme essayer en premier ?",
    ["k-means", "DBSCAN", "Un mélange gaussien à 2 composantes", "La régression logistique"],
    "B",
    "DBSCAN trouve des groupes de forme quelconque sans fixer k et classe les points isolés comme bruit.",
)

S.section(
    "À retenir de la séance",
    cards([
        ("Hiérarchique", "Fusions successives ; on coupe le dendrogramme.", NAVY, "liaison simple, complète, Ward"),
        ("DBSCAN", "Densité ; formes quelconques ; bruit.", RED, "ε et minPts"),
        ("Mélange gaussien", "Appartenances souples, estimées par EM.", AMBER, "étape E, étape M"),
        ("t-SNE · UMAP", "Pour voir, pas pour mesurer.", STEEL, "perplexité 5 à 50"),
        ("Auto-encodeur", "Reconstruire x via un code z compact.", VIOLET, "‖x − x̂‖²"),
        ("Séries temporelles", "DTW aligne les décalages.", GREEN, "O(n·m), bande de Sakoe-Chiba"),
    ], n=3),
    tag="Synthèse",
)

S.write()

if __name__ == "__main__":
    print("single", [(a, b, round(d, 3)) for a, b, d, _ in merges])
    print("complete", [(a, b, round(d, 3)) for a, b, d, _ in merges_c])
    print("dbscan", n_clusters, n_noise, "km", km.count(0), km.count(1))
    print("line", db1, core1)
    print("em", hist[-1])
    print("dtw", D[-1][-1], path, euc, "ex", De[-1][-1], pe)
    print("resp", r_a / (r_a + r_b))
