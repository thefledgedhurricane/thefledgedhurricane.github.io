"""Deep learning · 8 : modèles génératifs."""
import math

from pk import *

S = Session("deep-learning", "c08-modeles-generatifs", "Modèles génératifs",
            "Auto-encodeurs, VAE, GAN et diffusion : apprendre à produire de nouvelles données, et savoir les évaluer", part="Les modèles modernes")

S.section("Apprendre à produire",
    cols(co("def", "Modèle discriminatif", "Il apprend " + tex(r"P(y|x)") + " : cette photo montre-t-elle un chat ?"), co("def", "Modèle génératif", "Il apprend la distribution des données, " + tex(r"P(x)") + " : produis une photo de chat."))
    + tbl(["Famille", "Principe", "Point fort", "Difficulté"], [["VAE", "compresser, puis reconstruire", "espace latent régulier", "images un peu floues"], ["GAN", "un faussaire contre un expert", "images nettes, génération rapide", "entraînement instable"], ["Diffusion", "retirer le bruit petit à petit", "qualité et variété", "génération plus lente"], ["Autorégressif", "un token après l’autre", "texte, code, son", "suite calculée pas à pas"]])
    + goals(["distinguer auto-encodeur et VAE ;", "expliquer le jeu entre générateur et discriminateur ;", "ajouter du bruit et l’enlever dans un modèle de diffusion ;", "évaluer une génération et ses risques."]))

S.chapter("Auto-encodeurs et VAE", "Passer par un goulot, puis reconstruire")
S.section("L’auto-encodeur",
    network([6, 3, 2, 3, 6], ["entrée", "encodeur", "code z", "décodeur", "copie"], w=620, h=320)
    + eqm(r"J = \| \b{x} - \hat{\b{x}} \|^2")
    + co("key", "Pourquoi le goulot", "Le code est plus petit que l’entrée : le réseau doit garder l’essentiel. Un auto-encodeur linéaire retrouve le même sous-espace que l’ACP.")
    + co("tip", "Un usage direct", "La détection d’anomalies : entraîné sur des pièces normales, il reconstruit mal une pièce défectueuse."), tag="Animé")
S.section("Le VAE : un espace où l’on peut se promener",
    lead("Dans un auto-encodeur simple, un code tiré au hasard peut ne correspondre à rien. Le VAE encode chaque donnée par une <b>petite distribution</b>.")
    + cols(eqm(r"\b{z} = \mu + \sigma \odot \varepsilon \quad \varepsilon \sim \N(0; \b{I})"), eqm(r"J = \text{reconstruction} + D(\N(\mu; \sigma^2) \, \| \, \N(0; 1))"))
    + eqm(r"D = \frac{1}{2} \left( \mu^2 + \sigma^2 - 1 - \ln \sigma^2 \right) \quad \text{par dimension}")
    + co("def", "L’astuce de reparamétrisation", "Le hasard est isolé dans ε. Le gradient peut donc passer par μ et σ.")
    + co("ex", "Calcul", "Pour μ = 1 et σ = 1 : D = ½(1 + 1 − 1 − 0) = 0,5. Pour μ = 0 et σ = 1 : D = 0, aucune pénalité."))

S.chapter("Les réseaux antagonistes (GAN)", "Un faussaire et un expert progressent ensemble")
S.section("Le jeu",
    boxes([("Bruit z", "hasard", STEEL), ("Générateur", "produit un faux"), ("Discriminateur", "vrai ou faux ?", AMBER), ("Gradient", "vers les deux", GREEN)], h=130, label="Principe du GAN")
    + eqm(r"\min_G \, \max_D \; \E[\ln D(\b{x})] + \E[\ln(1 - D(G(\b{z})))]")
    + corr(["Au début : D(faux) = 0,01. L’expert repère tout, et ln(1 − D) a une pente presque nulle : le faussaire apprend mal.", "En pratique, le générateur minimise donc −ln D(G(z)), dont la pente est forte quand il échoue.", "À l’équilibre idéal : D = 0,5 partout, l’expert ne fait pas mieux que le hasard."])
    + co("warn", "L’effondrement de modes", "Le générateur trouve une image qui trompe l’expert et ne produit plus qu’elle : bonne qualité, aucune variété."), tag="Exécution pas à pas")

S.chapter("Les modèles de diffusion", "Apprendre à enlever du bruit")
abar = [1, .8, .4, .1, .01]
def noisy(ab):
    rng = Rng(3)
    p = Plot(-3, 3, -3, 3, w=170, h=170, pad=(6, 6, 6, 6), label=f"Nuage bruité, part de signal {num(ab)}")
    pts = []
    for i in range(90):
        t = 2 * math.pi * i / 90
        pts.append((math.sqrt(ab) * 1.8 * math.cos(t) + math.sqrt(1 - ab) * rng.gauss(), math.sqrt(ab) * 1.8 * math.sin(t) + math.sqrt(1 - ab) * rng.gauss()))
    return p.dots(pts, NAVY, 3.4).svg()
S.section("Ajouter du bruit, puis apprendre le retour",
    cols(*[stack(noisy(a), caption(f"ᾱ = {num(a)}")) for a in abar], c="1fr 1fr 1fr 1fr 1fr")
    + eqm(r"\b{x}_t = \sqrt{\bar{\alpha}_t} \, \b{x}_0 + \sqrt{1 - \bar{\alpha}_t} \, \varepsilon")
    + eqm(r"J = \E \, \| \varepsilon - \varepsilon_\theta(\b{x}_t; t) \|^2")
    + steps_row([("Prendre", "une image et un instant t au hasard"), ("Bruiter", "avec la formule directe"), ("Prédire", "le bruit ajouté"), ("Corriger", "erreur quadratique")])
    + co("key", "Pour générer", "On part d’un bruit pur et on enlève, pas après pas, le bruit prédit par le réseau. L’entraînement est stable : c’est une simple régression."))
S.section("Une diffusion en deux dimensions", lead("Les données sont des points sur un cercle de rayon 2. Le modèle part du bruit et doit retrouver le cercle.") + demo('''
import math, torch
from torch import nn

torch.manual_seed(0)
T = 60
beta = torch.linspace(1e-3, 0.15, T)
alpha = 1 - beta
abar = alpha.cumprod(0)

def donnees(n):
    a = torch.rand(n) * 2 * math.pi
    return 2 * torch.stack([a.cos(), a.sin()], 1) + 0.05 * torch.randn(n, 2)

m = nn.Sequential(nn.Linear(4, 96), nn.SiLU(), nn.Linear(96, 96), nn.SiLU(), nn.Linear(96, 2))
def bruit_predit(x, t):
    s = t.float()[:, None] / T
    return m(torch.cat([x, s, s ** 2], 1))

opt = torch.optim.Adam(m.parameters(), lr=2e-3)
for pas in range(4000):
    x0, t, eps = donnees(256), torch.randint(0, T, (256,)), torch.randn(256, 2)
    xt = abar[t, None].sqrt() * x0 + (1 - abar[t, None]).sqrt() * eps
    opt.zero_grad(); ((eps - bruit_predit(xt, t)) ** 2).mean().backward(); opt.step()

with torch.no_grad():
    x = torch.randn(2000, 2)                                  # bruit pur
    r = x.norm(dim=1)
    print(f"bruit de départ : rayon {r.mean():.2f} ± {r.std():.2f}")
    for t in reversed(range(T)):
        e = bruit_predit(x, torch.full((2000,), t))
        x = (x - beta[t] / (1 - abar[t]).sqrt() * e) / alpha[t].sqrt()
        if t:
            x += beta[t].sqrt() * torch.randn_like(x)
    r = x.norm(dim=1)
    print(f"points générés  : rayon {r.mean():.2f} ± {r.std():.2f}   (cible : 2,00 ± 0,05)")
''', "diffusion.py", size="xs"))
S.section("Des images à partir d’un texte",
    tbl(["Ingrédient", "Rôle"], [["Diffusion latente", "travailler sur un code compressé par un auto-encodeur : beaucoup moins de calcul"], ["Encodeur de texte", "transformer la consigne en vecteurs"], ["Attention croisée", "relier les zones de l’image aux mots"], ["Guidage", "comparer la prédiction avec et sans texte, puis accentuer la différence"]])
    + eqm(r"\hat{\varepsilon} = \varepsilon_{\text{sans}} + g \, (\varepsilon_{\text{avec}} - \varepsilon_{\text{sans}})")
    + co("ex", "Effet du guidage g", "g = 1 : le modèle conditionné tel quel. g plus grand : plus fidèle au texte, mais moins varié et parfois artificiel."))

S.chapter("Évaluer et utiliser avec soin", "Une belle image n’est pas une preuve de qualité")
S.section("Ce que l’on mesure",
    tbl(["Critère", "Comment"], [["Qualité", "FID : distance entre images réelles et générées, plus bas est mieux"], ["Variété", "rappel, nombre de modes couverts"], ["Respect de la consigne", "score texte-image, jugement humain"], ["Mémorisation", "recherche des plus proches voisins dans les données d’entraînement"]])
    + cols(co("warn", "Risques", ul(["fausses images de personnes réelles", "copie d’œuvres présentes dans les données", "stéréotypes amplifiés"])), co("key", "Bonnes pratiques", ul(["signaler les contenus générés", "obtenir l’accord des personnes représentées", "documenter les données et les limites"]))))
S.vote("Reconnaître le problème", "Un GAN entraîné sur les chiffres de 0 à 9 ne produit que de très beaux 1. De quoi s’agit-il ?", ["Sous-apprentissage du discriminateur", "Effondrement de modes", "Gradient explosif", "Fuite de données"], "B", "Le générateur a trouvé une solution qui trompe le discriminateur et abandonne la variété.")
S.exercise(1, "Bruiter une valeur", "<p>x₀ = 3, ᾱ = 0,64 et ε = −0,5. Calculez x<sub>t</sub>, puis retrouvez x₀ si le réseau prédit parfaitement ε.</p>", corr(["√0,64 = 0,8 et √0,36 = 0,6", "xₜ = 0,8 × 3 + 0,6 × (−0,5) = 2,4 − 0,3 = 2,1", "x₀ = (2,1 − 0,6 × (−0,5)) / 0,8 = 2,4 / 0,8"], "xₜ = 2,1, et l’on retrouve bien 3"), 6)
S.exercise(2, "Pénalité d’un VAE", "<p>Calculez D pour μ = 0 et σ² = 0,25 (ln 0,25 ≈ −1,386). Pourquoi un σ trop petit est-il pénalisé ?</p>", corr(["D = ½ (0 + 0,25 − 1 + 1,386) = ½ × 0,636", "Un σ presque nul ramènerait à un auto-encodeur simple, avec des trous dans l’espace latent."], "≈ 0,318"), 6)
S.exercise(3, "Détecter une anomalie", "<p>Un auto-encodeur entraîné seulement sur des « 0 » reconstruit mal le reste. Servez-vous de son erreur pour repérer les autres chiffres.</p>", demo('''
import torch, torch.nn as nn
from sklearn.datasets import load_digits

X, y = load_digits(return_X_y=True)
X, y = torch.tensor(X / 16, dtype=torch.float32), torch.tensor(y)
zeros = X[y == 0]
appris, nouveaux, autres = zeros[:120], zeros[120:], X[y != 0]

torch.manual_seed(0)
m = nn.Sequential(nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 4), nn.ReLU(), nn.Linear(4, 32), nn.ReLU(), nn.Linear(32, 64))
opt = torch.optim.AdamW(m.parameters(), lr=3e-3)
for _ in range(1500):
    opt.zero_grad(); nn.functional.mse_loss(m(appris), appris).backward(); opt.step()

with torch.no_grad():
    erreur = lambda x: ((m(x) - x) ** 2).mean(1)
    seuil = erreur(appris).quantile(0.99) * 1.5
    print(f"zéros nouveaux signalés : {(erreur(nouveaux) > seuil).float().mean():.0%}")
    print(f"autres chiffres signalés : {(erreur(autres) > seuil).float().mean():.0%}")
''', "anomalie.py", size="xs")
    + co("key", "À retenir", "Aucun exemple d’anomalie n’a servi à l’entraînement. C’est utile en usine ou contre la fraude, quand les cas anormaux sont rares ou inconnus. Le seuil se règle ensuite selon le coût des fausses alertes."), 15)
S.section("Projet · étape 8", project("Faites dessiner votre modèle.", ['Entraînez un auto-encodeur sur FashionMNIST, avec 2 valeurs au milieu.', 'Tracez les vêtements dans ce plan, une couleur par classe.', 'Passez au VAE et parcourez le plan : une grille de 10 × 10 images décodées.', 'Cherchez dans les données l’image la plus proche d’une image produite.'],
    "vous pouvez montrer une zone du plan où une chaussure devient une botte, et prouver que le modèle ne recopie pas."), tag="Projet")
S.section("L’essentiel", ul(["Un modèle génératif apprend la distribution des données.", "VAE : reconstruire et garder un espace latent régulier.", "GAN : un jeu à deux, net mais instable.", "Diffusion : prédire le bruit, puis l’enlever pas à pas."]), tag="Résumé")

QUIZ = [
    ("Que doit prédire le réseau d’un modèle de diffusion classique ?", ["La classe de l’image", "Le bruit ajouté", "Le token suivant", "Le nombre de pas"], 1, "La perte est l’erreur quadratique entre le bruit réel et le bruit prédit."),
    ("À quoi sert le terme KL dans un VAE ?", ["À rendre la reconstruction plus fidèle à l’image d’origine", "À garder les codes proches d’une loi normale simple", "À tromper le discriminateur", "À réduire la taille des images"], 1, "Il permet de tirer un code au hasard et d’obtenir une donnée plausible."),
    ("À l’équilibre idéal d’un GAN, que répond le discriminateur ?", ["1 pour tout", "0 pour tout", "0,5 pour tout", "Il s’arrête"], 2, "Il ne peut plus distinguer le vrai du faux."),
    ("Pourquoi la diffusion latente est-elle plus rapide ?", ["Elle travaille sur une représentation compressée", "Elle n’utilise pas de réseau", "Elle remplace les nombreux pas par un seul", "Elle n’a pas besoin de données"], 0, "Le débruitage se fait sur un code bien plus petit que l’image."),
    ("Comment utiliser un auto-encodeur pour détecter des anomalies ?", ["En regardant la taille du code", "En mesurant l’erreur de reconstruction", "En l’entraînant seulement sur des anomalies", "En supprimant le décodeur"], 1, "Entraîné sur le normal, il reconstruit mal ce qu’il n’a jamais vu."),
]
