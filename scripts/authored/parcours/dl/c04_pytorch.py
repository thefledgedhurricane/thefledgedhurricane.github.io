"""Deep learning · 4 : PyTorch."""
from pk import *

S = Session("deep-learning", "c04-pytorch", "PyTorch en pratique",
            "Tenseurs, dérivation automatique, modules, chargement des données et une boucle d’entraînement réutilisable", part="Les bases")

S.section("Ce que PyTorch fait pour vous",
    cols(co("def", "Tenseurs", "Des tableaux comme ceux de NumPy, qui peuvent aussi être calculés sur une carte graphique."), co("def", "Autograd", "Le passage arrière est construit automatiquement pendant le passage avant."))
    + tbl(["À la main", "Avec PyTorch"], [["écrire le passage arrière", "<code class=\"i\">perte.backward()</code>"], ["mettre à jour chaque poids", "<code class=\"i\">optimiseur.step()</code>"], ["découper les lots", "<code class=\"i\">DataLoader</code>"], ["initialiser et regrouper les poids", "<code class=\"i\">nn.Module</code>"]])
    + goals(["manipuler des tenseurs et leurs tailles ;", "utiliser autograd et connaître ses pièges ;", "définir un modèle avec nn.Module ;", "écrire une boucle avec validation et sauvegarde."]))

S.chapter("Tenseurs et dérivation automatique", "Des tableaux qui se souviennent de leurs calculs")
S.section("Les tenseurs", demo('''
import torch

x = torch.arange(12, dtype=torch.float32).reshape(3, 4)
print("taille :", tuple(x.shape), " type :", x.dtype)
print("moyenne par colonne :", x.mean(dim=0).tolist())

ligne = torch.tensor([10.0, 20.0, 30.0, 40.0])
print("diffusion (3,4) + (4,) :", (x + ligne)[0].tolist())
print("produit (3,4) @ (4,2)  :", tuple((x @ torch.ones(4, 2)).shape))
print("images :", tuple(torch.zeros(32, 3, 28, 28).flatten(1).shape))
''', "tenseurs.py") + co("warn", "La diffusion silencieuse", "Une prédiction de taille (32, 1) moins une cible de taille (32,) donne un tableau (32, 32), sans erreur. Vérifiez les tailles avant de calculer une perte."))
S.section("Autograd", lead("Reprenons le petit réseau du chapitre sur la rétropropagation : on doit retrouver 24 et 4.") + demo('''
import torch

w1 = torch.tensor(0.5, requires_grad=True)
w2 = torch.tensor(3.0, requires_grad=True)
x, y = 2.0, 1.0

J = (w2 * torch.relu(w1 * x) - y) ** 2
J.backward()
print("dJ/dw1 =", w1.grad.item(), "  dJ/dw2 =", w2.grad.item())

J = (w2 * torch.relu(w1 * x) - y) ** 2
J.backward()                                   # sans remise à zéro
print("second passage : dJ/dw1 =", w1.grad.item())
''', "autograd.py")
    + cols(co("warn", "Les gradients s’additionnent", "Appelez <code class=\"i\">optimiseur.zero_grad()</code> avant chaque passage arrière."), co("tip", "Pour prédire", "<code class=\"i\">with torch.no_grad():</code> évite de garder le graphe et économise la mémoire.")))

S.chapter("Un entraînement complet", "Une structure à réutiliser dans tous vos projets")
S.section("Les cinq lignes du cœur",
    traced_code('''
sorties = modele(x)
perte = critere(sorties, y)
optimiseur.zero_grad()
perte.backward()
optimiseur.step()
''', "coeur.py", [(0, "<b>Avant</b> : le modèle calcule ses scores."), (1, "<b>Perte</b> : on compare aux bonnes réponses."), (2, "<b>Remise à zéro</b> des anciens gradients."), (3, "<b>Arrière</b> : autograd calcule tous les gradients."), (4, "<b>Mise à jour</b> des poids.")]), tag="Animé")
S.section("Le programme entier", demo('''
import copy, torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

torch.manual_seed(0)
appareil = "cuda" if torch.cuda.is_available() else "cpu"
X, y = load_digits(return_X_y=True)
X, y = torch.tensor(X / 16, dtype=torch.float32), torch.tensor(y)
i_a, i_r = train_test_split(range(len(y)), test_size=0.4, stratify=y, random_state=0)
i_v, i_t = train_test_split(i_r, test_size=0.5, stratify=y[i_r], random_state=0)
charge = {n: DataLoader(TensorDataset(X[i], y[i]), batch_size=64, shuffle=(n == "app"))
          for n, i in [("app", i_a), ("val", i_v), ("test", i_t)]}

class Reseau(nn.Module):
    def __init__(self, cachee=128):
        super().__init__()
        self.couches = nn.Sequential(nn.Linear(64, cachee), nn.ReLU(), nn.Dropout(0.2),
                                     nn.Linear(cachee, 10))
    def forward(self, x):
        return self.couches(x)                 # des scores, sans softmax

def evaluer(modele, lots):
    modele.eval()
    with torch.no_grad():
        ok = sum((modele(x.to(appareil)).argmax(1).cpu() == y).sum().item() for x, y in lots)
    return ok / len(lots.dataset)

modele = Reseau().to(appareil)
opt = torch.optim.AdamW(modele.parameters(), lr=1e-3)
critere = nn.CrossEntropyLoss()
meilleur, etat, attente = 0, None, 0
for epoque in range(1, 101):
    modele.train()
    for x, cible in charge["app"]:
        opt.zero_grad()
        critere(modele(x.to(appareil)), cible.to(appareil)).backward()
        opt.step()
    score = evaluer(modele, charge["val"])
    if score > meilleur:
        meilleur, etat, attente = score, copy.deepcopy(modele.state_dict()), 0
    else:
        attente += 1
    if attente == 10:                          # arrêt anticipé
        break
modele.load_state_dict(etat)
print(f"arrêt à l'époque {epoque}, meilleure validation {meilleur:.3f}")
print(f"test : {evaluer(modele, charge['test']):.3f}")
''', "entrainement.py", size="xs"))
S.section("Les erreurs les plus fréquentes",
    tbl(["Erreur", "Symptôme", "Correction"], [["softmax avant CrossEntropyLoss", "apprentissage lent", "donner les scores bruts : la perte applique softmax"], ["oublier zero_grad", "coût instable", "l’appeler à chaque pas"], ["oublier eval()", "prédictions qui changent d’un appel à l’autre", "eval() pour prédire, train() pour entraîner"], ["données et modèle sur deux appareils", "message d’erreur explicite", ".to(appareil) des deux côtés"], ["accumuler perte au lieu de perte.item()", "mémoire qui grossit", "item() ou detach()"]])
    + co("key", "Sauvegarder", "<code class=\"i\">torch.save(modele.state_dict(), \"m.pt\")</code> enregistre les poids. Au chargement, on recrée l’architecture puis on appelle <code class=\"i\">load_state_dict</code>."))
S.section("Passer à l’échelle",
    tbl(["Technique", "Effet"], [["GPU", "accélère fortement les produits de matrices"], ["Précision mixte (autocast)", "moins de mémoire, souvent plus rapide sur GPU"], ["Accumulation de gradients", "simule un grand lot avec peu de mémoire"], ["torch.compile", "optimise le modèle, après une première exécution plus lente"]])
    + co("tip", "Sans carte graphique", "Google Colab donne un accès limité à un GPU : menu Exécution, puis Modifier le type d’exécution. Tous les exemples de ce cours fonctionnent aussi sur un processeur ordinaire."))
S.vote("Trouver l’erreur", "Un modèle avec dropout donne des prédictions différentes à chaque appel sur la même image. Que manque-t-il ?", ["zero_grad()", "modele.eval()", "backward()", "Un taux d’apprentissage plus petit"], "B", "En mode entraînement, le dropout éteint des neurones au hasard à chaque appel.")
S.exercise(1, "Prévoir les tailles", "<p>x a la taille (16, 3, 32, 32). Quelle est la taille après flatten(1), puis après nn.Linear(3072, 100) ?</p>", corr(["3 × 32 × 32 = 3072 : flatten(1) donne (16, 3072)", "La couche linéaire agit sur la dernière dimension."], "(16, 3072), puis (16, 100)"), 4)
S.exercise(2, "Réparer la boucle", "<p>Trouvez les trois erreurs.</p>" + code('''
for x, y in lots:
    sortie = torch.softmax(modele(x), dim=1)
    perte = nn.CrossEntropyLoss()(sortie, y)
    perte.backward()
    opt.step()
    total += perte
''', "a_reparer.py"), corr(["CrossEntropyLoss attend des scores : retirer softmax.", "Ajouter opt.zero_grad() avant backward().", "total += perte.item(), pour ne pas garder tous les graphes en mémoire."], "scores bruts, zero_grad, item"), 6)
S.exercise(3, "Un jeu de données à soi", "<p>Écrivez une classe <code>Dataset</code> qui normalise les images et ajoute un léger décalage au hasard, à l’entraînement seulement. Vérifiez un lot.</p>", demo('''
import torch
from sklearn.datasets import load_digits
from torch.utils.data import DataLoader, Dataset

class Chiffres(Dataset):
    def __init__(self, images, cibles, augmenter=False):
        self.x = torch.tensor(images / 16, dtype=torch.float32).unsqueeze(1)      # (N, 1, 8, 8)
        self.y, self.augmenter = torch.tensor(cibles), augmenter
    def __len__(self):
        return len(self.y)
    def __getitem__(self, i):
        x = self.x[i]
        if self.augmenter:
            x = torch.roll(x, int(torch.randint(-1, 2, ())), dims=2)              # une colonne à gauche ou à droite
        return x, self.y[i]

d = load_digits()
torch.manual_seed(0)
entrainement = Chiffres(d.images[:1500], d.target[:1500], augmenter=True)
x, y = next(iter(DataLoader(entrainement, batch_size=32, shuffle=True)))
print(len(entrainement), tuple(x.shape), x.dtype, tuple(y.shape), y.dtype)
print("entre", x.min().item(), "et", x.max().item())
print("même image, tirée quatre fois :", len({entrainement[0][0].numpy().tobytes() for _ in range(4)}), "versions")
''', "dataset.py", size="xs")
    + co("key", "À retenir", "Vérifiez toujours un lot avant d’entraîner : tailles, types, valeurs extrêmes. <code>torch.roll</code> fait revenir de l’autre côté la colonne qui sort ; c’est sans danger ici, car le bord est presque toujours vide."), 12)
S.section("Projet · étape 4", project("Passez à PyTorch et à de vraies images : FashionMNIST, 70 000 photos de vêtements.", ['Chargez les données avec <code>torchvision</code>.', 'Réécrivez votre réseau, avec entraînement et évaluation dans deux fonctions.', 'Gardez le meilleur modèle dans un fichier, puis rechargez-le.', 'Affichez dix images mal classées.'],
    "le modèle rechargé donne exactement le même score."), tag="Projet")
S.section("L’essentiel", ul(["Avant, perte, zéro, arrière, pas.", "Les gradients s’accumulent si l’on n’y prend pas garde.", "train() et eval() changent dropout et BatchNorm.", "On vérifie les tailles, puis le test des 20 exemples."]), tag="Résumé")

QUIZ = [
    ("Pourquoi appeler zero_grad() à chaque pas ?", ["Pour réinitialiser les poids", "Parce que PyTorch additionne les gradients successifs", "Parce que les poids changent de taille à chaque pas", "Pour passer en mode évaluation"], 1, "Sans remise à zéro, le pas utiliserait aussi les gradients des lots précédents."),
    ("Que doit recevoir nn.CrossEntropyLoss ?", ["Des probabilités après softmax", "Des scores bruts", "Des classes prédites", "Des valeurs entre −1 et 1"], 1, "Elle applique elle-même log-softmax, de façon numériquement stable."),
    ("Quelle est la taille de (8, 1, 28, 28) après flatten(1) ?", ["(8, 784)", "(6272,)", "(8, 28, 28)", "(1, 784)"], 0, "La première dimension, celle du lot, est conservée : 1 × 28 × 28 = 784."),
    ("À quoi sert torch.no_grad() ?", ["À arrêter l’entraînement", "À éviter de construire le graphe pendant la prédiction", "À désactiver le dropout", "À mettre les gradients à zéro avant le pas suivant"], 1, "Cela économise mémoire et temps. Le dropout, lui, dépend de eval()."),
    ("Que contient state_dict() ?", ["Le code du modèle", "Les paramètres et tampons du modèle", "Les données d’entraînement", "Le graphe de calcul"], 1, "Il faut recréer l’architecture avant de recharger ces valeurs."),
]
