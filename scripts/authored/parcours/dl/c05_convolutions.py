"""Deep learning · 5 : réseaux de convolution."""
from pk import *

S = Session("deep-learning", "c05-reseaux-de-convolution", "Réseaux de convolution",
            "Filtres, cartes de caractéristiques, pooling, calcul des tailles et apprentissage par transfert pour les images", part="Les architectures")

S.section("Pourquoi pas un réseau dense ?",
    lead("Une image couleur de 224 × 224 pixels contient 150 528 nombres. Une seule couche dense de 1 000 neurones aurait 150 millions de poids.")
    + cols(co("def", "Connexions locales", "Un neurone regarde une petite zone : un bord se reconnaît avec quelques pixels voisins."), co("def", "Poids partagés", "Le même filtre parcourt toute l’image : un chat reste un chat, à gauche comme à droite."))
    + goals(["calculer une convolution à la main ;", "prévoir la taille et le nombre de paramètres d’une couche ;", "expliquer pooling et champ récepteur ;", "adapter un modèle préentraîné à ses images."]))

S.chapter("La convolution", "Une petite fenêtre qui glisse sur l’image")
img = [[0, 0, 1, 1], [0, 0, 1, 1], [0, 0, 1, 1], [0, 0, 1, 1]]
ker = [[-1, 1], [-1, 1]]
out = [[sum(ker[a][b] * img[i + a][j + b] for a in range(2) for b in range(2)) for j in range(3)] for i in range(3)]
def frame(i, j, step, until):
    hot = [(i + a, j + b) for a in range(2) for b in range(2)]
    part = [[out[r][c] if (r, c) <= (i, j) else "·" for c in range(3)] for r in range(3)]
    g = cols(grid(img, 200, hot=hot, title="image 4 × 4"), grid(ker, 110, title="filtre 2 × 2"), grid(part, 160, hot=[(i, j)], title="résultat 3 × 3"), c="1.3fr .8fr 1.1fr")
    return rv(g, step, until)
S.section("Un filtre qui détecte un bord",
    '<div class="capx">' + frame(0, 0, 1, 2) + frame(0, 1, 2, 3) + frame(0, 2, 3, 4) + frame(2, 2, 4, None) + '</div>'
    + co("ex", "Le calcul de la case du milieu, première ligne", "(−1)×0 + 1×1 + (−1)×0 + 1×1 = <b>2</b> : le passage du noir (0) au blanc (1) est exactement là. Ailleurs, le résultat est 0.")
    + co("key", "Les filtres sont appris", "Personne n’écrit ces nombres. La rétropropagation trouve les filtres utiles : bords et couleurs d’abord, textures et parties d’objets dans les couches suivantes."), tag="Animé")
S.section("Tailles et paramètres",
    eqm(r"\text{sortie} = \left( \frac{n + 2 p - k}{s} \right) + 1 \quad \text{(arrondi vers le bas avant le + 1)}")
    + tbl(["Symbole", "Sens", "Exemple"], [["n", "taille de l’entrée", "32"], ["k", "taille du filtre", "3"], ["p", "bordure ajoutée (padding)", "1"], ["s", "pas du déplacement (stride)", "1"]])
    + corr(["Taille : (32 + 2 − 3) / 1 + 1 = 32 : la taille est conservée.", "Un filtre voit tous les canaux : 3 × 3 × 3 = 27 poids et 1 biais.", "Avec 64 filtres : 64 × 28 = 1 792 paramètres."], "sortie 64 × 32 × 32, pour 1 792 paramètres")
    + co("tip", "À retenir", "Le nombre de paramètres ne dépend pas de la taille de l’image. Avec k = 3, p = 1 et s = 1, la taille ne change pas."), tag="Exécution pas à pas")

S.chapter("Construire un réseau", "Moins de pixels, plus de canaux")
S.section("Pooling et champ récepteur",
    cols(stack(cols(grid([[1, 3, 2, 0], [4, 2, 1, 1], [0, 1, 5, 6], [2, 0, 7, 3]], 190, hot=[(0, 0), (0, 1), (1, 0), (1, 1)], title="entrée"), grid([[4, 2], [2, 7]], 110, hot=[(0, 0)], title="max 2 × 2"), c="1.6fr 1fr"), caption("Max-pooling : on garde le maximum de chaque bloc.")),
         stack(co("def", "Pooling", "Réduit la taille et rend la réponse moins sensible à un petit déplacement."), co("def", "Champ récepteur", "La zone de l’image vue par un neurone. Deux convolutions 3 × 3 successives voient 5 × 5, trois voient 7 × 7.")))
    + boxes([("Image", "3 × 32 × 32", STEEL), ("Conv + pool", "32 × 16 × 16"), ("Conv + pool", "64 × 8 × 8"), ("Moyenne", "64"), ("Dense", "10 classes", GREEN)], h=130, label="Architecture d’un petit réseau de convolution"), tag="Animé")
S.section("Le programme", demo('''
import torch
from torch import nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

X, y = load_digits(return_X_y=True)
X = torch.tensor(X / 16, dtype=torch.float32).reshape(-1, 1, 8, 8)     # (lot, canal, h, l)
y = torch.tensor(y)
Xa, Xt, ya, yt = train_test_split(X, y, train_size=1000, stratify=y, random_state=0)

def decale(X):                                   # les mêmes chiffres, 1 pixel à droite
    return torch.roll(X, 1, dims=3)

def cnn():
    return nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.Conv2d(16, 32, 3, padding=1),
                         nn.ReLU(), nn.MaxPool2d(2), nn.Conv2d(32, 32, 3, padding=1), nn.ReLU(),
                         nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(32, 10))
def dense():
    return nn.Sequential(nn.Flatten(), nn.Linear(64, 160), nn.ReLU(), nn.Linear(160, 10))

for nom, fabrique in [("dense", dense), ("convolution", cnn)]:
    torch.manual_seed(0)
    m = fabrique(); opt = torch.optim.AdamW(m.parameters(), lr=3e-3)
    for epoque in range(40):
        for lot in torch.randperm(len(Xa)).split(64):
            opt.zero_grad(); nn.functional.cross_entropy(m(Xa[lot]), ya[lot]).backward(); opt.step()
    m.eval()
    with torch.no_grad():
        s, d = ((m(a).argmax(1) == yt).float().mean().item() for a in (Xt, decale(Xt)))
    n = sum(p.numel() for p in m.parameters())
    print(f"{nom:12s} {n:6d} paramètres   test {s:.3f}   test décalé {d:.3f}")
''', "cnn.py", size="xs") + co("key", "Lecture", "À nombre de paramètres proche, comparez surtout la dernière colonne : le réseau de convolution résiste bien mieux au déplacement, car ses filtres cherchent un motif partout."))
S.section("Les architectures qui ont compté",
    tbl(["Année", "Réseau", "Idée"], [["1998", "LeNet-5", "convolutions et pooling pour lire des chiffres"], ["2012", "AlexNet", "ReLU, dropout et GPU sur ImageNet"], ["2014", "VGG", "beaucoup de petits filtres 3 × 3"], ["2015", "ResNet", "connexions résiduelles, plus de 100 couches"], ["2020", "Vision Transformer", "l’image découpée en morceaux, traités par attention"]])
    + eqm(r"\b{y} = F(\b{x}) + \b{x}")
    + co("def", "Connexion résiduelle", "Le bloc apprend seulement la <b>différence</b> avec son entrée. S’il n’a rien à ajouter, il lui suffit de rendre F proche de zéro."))

S.chapter("L’apprentissage par transfert", "Profiter d’un modèle entraîné sur des millions d’images")
S.section("Deux stratégies",
    tbl(["Vos données", "Stratégie", "Taux d’apprentissage"], [["quelques centaines d’images", "geler le réseau, entraîner la dernière couche", "0,001 pour la tête"], ["quelques milliers", "puis dégeler les dernières couches", "10 fois plus petit pour les couches dégelées"], ["images très différentes (radios, satellite)", "dégeler davantage, comparer à un entraînement complet", "petit, avec montée progressive"]])
    + code('''
import torch
from torch import nn
from torchvision.models import resnet18, ResNet18_Weights

poids = ResNet18_Weights.DEFAULT
modele = resnet18(weights=poids)
for p in modele.parameters():
    p.requires_grad = False                         # geler
modele.fc = nn.Linear(modele.fc.in_features, 4)     # nouvelle tête : 4 classes
opt = torch.optim.AdamW(modele.fc.parameters(), lr=1e-3)
preparation = poids.transforms()                    # la même préparation qu'à l'origine
''', "transfert.py")
    + co("warn", "Même préparation", "Taille, échelle et normalisation doivent être celles du modèle d’origine. C’est l’oubli le plus fréquent.")
    + co("tip", "Augmentation", "Retournement, recadrage, luminosité : seulement si l’étiquette reste vraie. Un 6 retourné à 180° devient un 9."))
S.vote("Calculer une taille", "Une image 64 × 64 passe dans une convolution k = 5, p = 2, s = 2. Quelle est la taille de sortie ?", ["64 × 64", "32 × 32", "30 × 30", "31 × 31"], "B", "(64 + 4 − 5) / 2 = 31,5, arrondi à 31, puis + 1 = 32.")
S.exercise(1, "Une convolution à la main", "<p>Appliquez le filtre (1 0 ; 0 −1) à l’image (2 1 0 ; 1 3 1 ; 0 1 2), sans bordure, avec un pas de 1.</p>", corr(["Haut gauche : 2 − 3 = −1 ; haut droite : 1 − 1 = 0", "Bas gauche : 1 − 1 = 0 ; bas droite : 3 − 2 = 1"], "(−1 0 ; 0 1)"), 6)
S.exercise(2, "Compter un réseau", "<p>Conv(1 → 8, k = 3, p = 1), max-pool 2, Conv(8 → 16, k = 3, p = 1), max-pool 2, puis une couche dense vers 10 classes. Entrée 28 × 28. Combien de paramètres ?</p>", corr(["Conv 1 : 8 × (9 × 1 + 1) = 80 ; taille 28, puis 14.", "Conv 2 : 16 × (9 × 8 + 1) = 1 168 ; taille 14, puis 7.", "Dense : 16 × 7 × 7 = 784 entrées ; 784 × 10 + 10 = 7 850."], "80 + 1 168 + 7 850 = 9 098"), 8)
S.exercise(3, "Le décalage qui trompe un réseau dense", "<p>Entraînez un réseau dense et un réseau de convolution sur les chiffres, puis testez-les sur des images décalées d’un pixel. Lequel résiste le mieux ?</p>", demo('''
import torch, torch.nn as nn
from sklearn.datasets import load_digits

d = load_digits()
X, y = torch.tensor(d.images / 16, dtype=torch.float32).unsqueeze(1), torch.tensor(d.target)
Xa, ya, Xt, yt = X[:1300], y[:1300], X[1300:], y[1300:]
Xd = torch.roll(Xt, 1, dims=3)                                     # un pixel vers la droite

def dense(): return nn.Sequential(nn.Flatten(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 10))
def conv():
    return nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(),
                         nn.AdaptiveMaxPool2d(2), nn.Flatten(), nn.Linear(128, 10))

for nom, f in [("dense", dense), ("convolution", conv)]:
    s = []
    for graine in range(3):
        torch.manual_seed(graine)
        m = f(); opt = torch.optim.AdamW(m.parameters(), lr=3e-3)
        for _ in range(300):
            lot = torch.randint(0, len(Xa), (128,))
            opt.zero_grad(); nn.functional.cross_entropy(m(Xa[lot]), ya[lot]).backward(); opt.step()
        with torch.no_grad():
            s.append([(m(a).argmax(1) == yt).float().mean() for a in (Xt, Xd)])
    s = torch.tensor(s).mean(0)
    print(f"{nom:12s} normales {s[0]:.3f}   décalées {s[1]:.3f}   {sum(p.numel() for p in m.parameters())} paramètres")
''', "decalage.py", size="xs")
    + co("key", "À retenir", "Le réseau dense a appris une valeur pour chaque pixel : un décalage change tout. La convolution applique le même filtre partout et résiste mieux, sans être parfaite. D’où l’intérêt d’ajouter des images décalées à l’entraînement."), 15)
S.section("Projet · étape 5", project("Votre réseau apprend à voir.", ['Remplacez les couches denses par deux blocs de convolution.', 'Comparez à nombre de paramètres égal.', 'Ajoutez une augmentation simple et mesurez son effet.', 'Essayez un ResNet-18 préentraîné, en n’entraînant que la dernière couche.'],
    "votre CNN dépasse 90 % sur FashionMNIST, et vous savez quelles classes il confond."), tag="Projet")
S.section("L’essentiel", ul(["Un filtre local et partagé détecte un motif partout.", "Sortie : (n + 2p − k) / s, arrondi vers le bas, + 1.", "On réduit la taille et on augmente les canaux.", "Avec peu d’images, partir d’un modèle préentraîné."]), tag="Résumé")

QUIZ = [
    ("Combien de paramètres ont 32 filtres 3 × 3 sur une image à 3 canaux, biais compris ?", ["288", "320", "896", "864"], 2, "32 × (3 × 3 × 3 + 1) = 32 × 28 = 896."),
    ("Quelle est la sortie pour n = 28, k = 5, p = 0, s = 1 ?", ["28", "24", "23", "26"], 1, "(28 − 5) / 1 + 1 = 24."),
    ("Que signifie « poids partagés » ?", ["Tous les filtres d’une couche ont les mêmes poids", "Le même filtre est appliqué à toutes les positions", "Deux réseaux partagent un fichier", "Les biais sont nuls"], 1, "C’est ce qui réduit les paramètres et permet de reconnaître un motif partout."),
    ("Quel est le champ récepteur de deux convolutions 3 × 3 successives (pas de 1) ?", ["3 × 3", "5 × 5", "6 × 6", "9 × 9"], 1, "Chaque couche ajoute un pixel de chaque côté."),
    ("Vous avez 300 photos de feuilles malades. Par quoi commencer ?", ["Un ResNet entraîné depuis zéro, avec beaucoup d’époques", "Un modèle préentraîné gelé, avec une nouvelle dernière couche", "Un réseau dense sur les pixels", "Un modèle de langage"], 1, "300 images ne suffisent pas à apprendre de bons filtres ; ceux d’ImageNet se réutilisent bien."),
]
