"""Deep learning · 3 : entraîner un réseau."""
import math

from pk import *

S = Session("deep-learning", "c03-entrainer-un-reseau", "Bien entraîner un réseau",
            "Initialisation, optimiseurs, normalisation et régularisation, avec une méthode pour diagnostiquer un entraînement", part="Les bases")

S.section("Le même réseau peut réussir ou échouer",
    lead("L’architecture ne fait pas tout. L’initialisation, l’optimiseur et la régularisation décident souvent du résultat.")
    + tbl(["Réglage", "Point de départ raisonnable"], [["Optimiseur", "AdamW"], ["Taux d’apprentissage", "0,001, puis chercher autour"], ["Taille de lot", "32 à 256"], ["Normalisation", "BatchNorm pour les images, LayerNorm pour les textes"], ["Régularisation", "décroissance des poids 0,01 et arrêt anticipé"]])
    + goals(["expliquer les gradients qui disparaissent ou explosent ;", "comparer SGD, momentum et Adam ;", "utiliser dropout, normalisation et arrêt anticipé ;", "lire une courbe d’entraînement."]))

S.chapter("Un bon départ", "Garder des signaux de taille raisonnable")
S.section("Gradients qui disparaissent ou explosent",
    lead("Dans un réseau profond, le gradient est multiplié à chaque couche.")
    + tbl(["Facteur moyen par couche", "Après 10 couches", "Après 50 couches"], [["0,5", "0,001", "≈ 10⁻¹⁵ : les premières couches n’apprennent plus"], ["1", "1", "1"], ["1,5", "58", "≈ 6 × 10⁸ : l’entraînement diverge"]])
    + cols(co("key", "Quatre remèdes", ul(["ReLU plutôt que sigmoïde", "une initialisation adaptée", "la normalisation", "les connexions résiduelles : " + tex(r"\b{h} + F(\b{h})")])),
           co("tip", "Contre l’explosion", "On limite la norme du gradient (<i>gradient clipping</i>), par exemple à 1. C’est courant pour les réseaux récurrents et les transformers.")))
S.section("L’initialisation des poids",
    tbl(["Méthode", "Variance des poids", "Pour"], [["Xavier (Glorot)", tex(r"\frac{2}{n_e + n_s}"), "tanh, sigmoïde"], ["He (Kaiming)", tex(r"\frac{2}{n_e}"), "ReLU"]])
    + caption("nₑ : nombre d’entrées de la couche ; nₛ : nombre de sorties.")
    + co("warn", "Jamais tous les poids à zéro", "Tous les neurones d’une couche auraient le même gradient et resteraient identiques. Le hasard brise cette symétrie.")
    + demo('''
import numpy as np

rng = np.random.default_rng(0)
x0 = rng.normal(size=(200, 256))
for nom, sd in [("trop petite", 0.01), ("He", np.sqrt(2 / 256)), ("trop grande", 0.2)]:
    h = x0
    for couche in range(20):
        h = np.maximum(0, h @ rng.normal(0, sd, (256, 256)))
    print(f"{nom:12s} écart-type après 20 couches : {h.std():.2e}")
''', "initialisation.py"))

S.chapter("Les optimiseurs", "Avancer plus vite et plus droit")
def opt(kind):
    x, y, pts, vx, vy, sx, sy = -4.0, 1.6, [], 0, 0, 0, 0
    for t in range(1, 26):
        pts.append((x, y))
        gx, gy = .2 * x, 3.6 * y
        if kind == "sgd":
            x, y = x - .5 * gx, y - .5 * gy
        elif kind == "mom":
            vx, vy = .8 * vx + gx, .8 * vy + gy
            x, y = x - .2 * vx, y - .2 * vy
        else:
            vx, vy, sx, sy = .9 * vx + .1 * gx, .9 * vy + .1 * gy, .99 * sx + .01 * gx * gx, .99 * sy + .01 * gy * gy
            x -= .3 * vx / (1 - .9 ** t) / (math.sqrt(sx / (1 - .99 ** t)) + 1e-8)
            y -= .3 * vy / (1 - .9 ** t) / (math.sqrt(sy / (1 - .99 ** t)) + 1e-8)
    return pts
o = Plot(-4.6, 1.6, -2, 2, w=620, h=300, label="Trajectoires des optimiseurs")
o.axes([-4, -2, 0], [-1, 0, 1])
for c in (.15, .6, 1.6, 3.2, 5.5):
    o.line([(math.sqrt(c / .1) * math.cos(t * math.pi / 40), math.sqrt(c / 1.8) * math.sin(t * math.pi / 40)) for t in range(81)], "#C9D2DC", 1.3)
for i, (k, c) in enumerate([("sgd", RED), ("mom", AMBER), ("adam", NAVY)], 1):
    o.line(opt(k), c, 2.4, step=i).dots(opt(k), c, 3.5, step=i)
o.dots([(0, 0)], GREEN, 7)
S.section("SGD, momentum, Adam",
    o.svg() + legend([(RED, "SGD", "line"), (AMBER, "momentum", "line"), (NAVY, "Adam", "line"), (GREEN, "minimum", "o")])
    + caption("Une vallée étroite, 25 pas pour chaque méthode, avec des réglages choisis pour l’illustration.")
    + tbl(["Optimiseur", "Idée", "Formule simplifiée"], [["SGD", "suivre la pente", tex(r"\b{w} \leftarrow \b{w} - \eta \b{g}")], ["Momentum", "garder de l’élan", tex(r"\b{v} \leftarrow \beta \b{v} + \b{g} \quad \b{w} \leftarrow \b{w} - \eta \b{v}")], ["Adam", "un pas adapté à chaque poids", tex(r"\b{w} \leftarrow \b{w} - \eta \frac{\hat{\b{m}}}{\sqrt{\hat{\b{v}}} + \varepsilon}")]])
    + co("def", "Dans Adam", "m est la moyenne récente du gradient, v celle de son carré. <b>AdamW</b> applique en plus la décroissance des poids séparément, ce qui fonctionne mieux."), tag="Animé")
lr = Plot(0, 100, 0, 1.1, w=520, h=210, label="Programme du taux d’apprentissage")
lr.axes([0, 10, 50, 100], [0, .5, 1], "% de l’entraînement", "taux / maximum").fn(lambda t: t / 10 if t < 10 else .5 * (1 + math.cos(math.pi * (t - 10) / 90)), NAVY, 3)
S.section("Faire varier le taux d’apprentissage", lr.svg() + caption("Montée progressive (warmup), puis décroissance en cosinus.")
    + co("key", "L’idée", "De petits pas au début, quand les gradients sont instables. De grands pas ensuite. De petits pas à la fin, pour se poser dans le minimum."))

S.chapter("Normaliser et régulariser", "Apprendre des règles, pas les exemples")
S.section("BatchNorm et LayerNorm",
    eqm(r"\hat{x} = \frac{x - \mu}{\sqrt{\sigma^2 + \varepsilon}} \quad y = \gamma \hat{x} + \beta")
    + tbl(["", "Moyenne calculée sur", "Usage", "Attention"], [["BatchNorm", "les exemples du lot, par canal", "images", "comportement différent à l’entraînement et en prédiction"], ["LayerNorm", "les valeurs d’un même exemple", "textes, transformers", "ne dépend pas du lot"]]))
S.section("Les outils contre le sur-apprentissage",
    tbl(["Outil", "Principe"], [["Plus de données, augmentation", "retourner, recadrer, bruiter : le remède le plus sûr"], ["Décroissance des poids", "ramener les poids vers zéro à chaque pas"], ["Dropout", "éteindre au hasard une partie des neurones pendant l’entraînement"], ["Arrêt anticipé", "garder le modèle au meilleur score de validation"]])
    + co("ex", "Dropout", "Avec p = 0,5, chaque neurone est éteint une fois sur deux, et les autres sont multipliés par 1 / (1 − p) = 2. En prédiction, tous sont actifs.")
    + demo('''
import torch, torch.nn as nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

X, y = load_digits(return_X_y=True)
Xa, Xt, ya, yt = train_test_split(X / 16, y, train_size=300, stratify=y, random_state=0)
Xa, Xt = (torch.tensor(a, dtype=torch.float32) for a in (Xa, Xt))
ya, yt = torch.tensor(ya), torch.tensor(yt)

def essai(dropout, decay, graine):
    torch.manual_seed(graine)
    m = nn.Sequential(nn.Linear(64, 256), nn.ReLU(), nn.Dropout(dropout),
                      nn.Linear(256, 256), nn.ReLU(), nn.Dropout(dropout), nn.Linear(256, 10))
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=decay)
    for _ in range(300):
        opt.zero_grad(); nn.functional.cross_entropy(m(Xa), ya).backward(); opt.step()
    m.eval()
    with torch.no_grad():
        return [(m(a).argmax(1) == b).float().mean() for a, b in ((Xa, ya), (Xt, yt))]

for nom, d, w in [("sans régularisation", 0.0, 0.0), ("dropout 0,5 + décroissance", 0.5, 0.01)]:
    s = torch.tensor([essai(d, w, g) for g in range(5)]).mean(0)
    print(f"{nom:27s} entraînement {s[0]:.3f}   test {s[1]:.3f}")
''', "regularisation.py", size="xs")
    + caption("Moyenne de cinq graines. Le gain est faible sur ce problème facile ; il devient important quand le réseau est grand et les données rares."))
S.section("Lire une courbe d’entraînement",
    tbl(["Ce que l’on voit", "Hypothèse", "Premier essai"], [["le coût ne baisse pas du tout", "bug, ou taux mal choisi", "apprendre 20 exemples par cœur"], ["le coût devient nan", "taux trop grand", "diviser par 10, limiter le gradient"], ["entraînement et validation restent hauts", "sous-apprentissage", "réseau plus grand, entraînement plus long"], ["la validation remonte", "sur-apprentissage", "augmentation, dropout, arrêt anticipé"], ["validation meilleure que l’entraînement", "souvent normal avec dropout", "comparer en mode évaluation"]])
    + co("key", "Une seule chose à la fois", "Notez chaque essai et ne changez qu’un réglage. Répétez avec plusieurs graines avant de conclure sur un petit écart."))
S.vote("Poids identiques", "Tous les poids d’une couche cachée sont initialisés à la même valeur. Que se passe-t-il ?", ["Le réseau apprend plus vite", "Les neurones de la couche restent identiques", "Le gradient explose", "Rien de particulier"], "B", "Même sortie, même gradient, même mise à jour : la couche se comporte comme un seul neurone.")
S.exercise(1, "Un pas de momentum", "<p>w = 1, v = 0, β = 0,9, η = 0,1. Les gradients successifs sont 2, puis 2. Donnez w après deux pas.</p>", corr(["v = 0,9×0 + 2 = 2 ; w = 1 − 0,2 = 0,8", "v = 0,9×2 + 2 = 3,8 ; w = 0,8 − 0,38 = 0,42"], "0,42, contre 0,6 pour SGD simple"), 5)
S.exercise(2, "Poser un diagnostic", "<p>Époque 5 : entraînement 0,40, validation 0,45. Époque 20 : 0,05 et 0,70. Que faire ?</p>", corr(["La validation remonte alors que l’entraînement baisse : sur-apprentissage.", "Garder le modèle d’une époque proche du minimum de validation.", "Ajouter augmentation de données, dropout ou décroissance des poids."], "arrêt anticipé d’abord, puis régularisation"), 5)
S.exercise(3, "Chercher le taux d’apprentissage", "<p>Entraînez le même réseau 40 pas avec plusieurs taux, et observez la perte finale. Quel ordre de grandeur choisir ?</p>", demo('''
import torch, torch.nn as nn
from sklearn.datasets import load_digits

X, y = load_digits(return_X_y=True)
X, y = torch.tensor(X / 16, dtype=torch.float32), torch.tensor(y)

for taux in [1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1.0]:
    torch.manual_seed(0)
    m = nn.Sequential(nn.Linear(64, 128), nn.ReLU(), nn.Linear(128, 10))
    opt = torch.optim.AdamW(m.parameters(), lr=taux)
    for pas in range(40):
        lot = torch.randint(0, len(X), (128,))
        perte = nn.functional.cross_entropy(m(X[lot]), y[lot])
        opt.zero_grad(); perte.backward(); opt.step()
    with torch.no_grad():
        print(f"taux {taux:<7} perte {nn.functional.cross_entropy(m(X), y):.3f}")
''', "chercher_taux.py", size="sm")
    + co("key", "À retenir", "Trop petit, le réseau avance à peine ; trop grand, la perte remonte. On cherche par puissances de 10, sur peu de pas. Le meilleur taux sur 40 pas est souvent un peu trop grand pour un long entraînement : on commence juste en dessous."), 10)
S.section("Projet · étape 3", project("Tenez un journal d’essais.", ['Partez d’un réseau qui apprend 20 exemples par cœur.', 'Changez un seul réglage à la fois : initialisation, taux, dropout.', 'Répétez chaque essai avec trois graines.', 'Notez le réglage, le score moyen et l’écart entre les graines.'],
    "votre journal montre au moins un réglage qui n’a rien changé, et vous l’avez gardé dans le tableau."), tag="Projet")
S.section("L’essentiel", ul(["Initialisation adaptée, jamais de poids identiques.", "AdamW et un taux de 0,001 pour commencer.", "La normalisation stabilise, la régularisation aide à généraliser.", "On change un réglage à la fois."]), tag="Résumé")

QUIZ = [
    ("Quelle initialisation convient à des couches ReLU ?", ["Tous les poids à 0", "Tous les poids à 1", "He : variance 2 / nombre d’entrées", "Xavier : variance 1 / nombre de sorties"], 2, "Le facteur 2 compense la moitié des signaux annulés par ReLU."),
    ("Que fait le dropout pendant la prédiction ?", ["Il éteint la moitié des neurones", "Rien : tous les neurones sont actifs", "Il double le taux d’apprentissage", "Il supprime les biais"], 1, "Il n’agit qu’à l’entraînement."),
    ("Qu’apporte Adam par rapport à SGD ?", ["Un pas adapté à chaque paramètre", "La garantie du minimum global", "Une absence de taux d’apprentissage", "Un réseau plus petit"], 0, "Il divise par une estimation de l’amplitude récente de chaque gradient."),
    ("Pourquoi une connexion résiduelle aide-t-elle un réseau profond ?", ["Elle réduit le nombre de données", "Elle offre au gradient un chemin direct", "Elle remplace l’activation", "Elle supprime les poids"], 1, "La dérivée de h + F(h) contient toujours le terme 1."),
    ("Quelle normalisation ne dépend pas des autres exemples du lot ?", ["BatchNorm", "LayerNorm", "Les deux", "Aucune"], 1, "LayerNorm utilise seulement les valeurs de l’exemple lui-même."),
]
