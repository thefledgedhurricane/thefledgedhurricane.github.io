"""Deep learning · 6 : séquences."""
from pk import *

S = Session("deep-learning", "c06-sequences-plongements-lstm", "Séquences : plongements, RNN et LSTM",
            "Représenter des mots, lire une suite pas à pas, et comprendre pourquoi la mémoire des réseaux récurrents s’efface", part="Les architectures")

S.section("Quand l’ordre compte",
    qbox("« Le chien mord l’homme » et « L’homme mord le chien » contiennent les mêmes mots.")
    + tbl(["Entrée", "Sortie", "Exemple"], [["une suite", "une valeur", "l’avis est-il positif ?"], ["une suite", "une étiquette par élément", "la nature de chaque mot"], ["une suite", "une autre suite", "la traduction"], ["le début d’une suite", "l’élément suivant", "modèle de langage, prévision"]])
    + goals(["expliquer tokens et plongements ;", "calculer deux pas d’un réseau récurrent ;", "décrire les portes d’un LSTM ;", "préparer des suites de longueurs différentes."]))

S.chapter("Du texte aux vecteurs", "Des morceaux de mots, puis des coordonnées apprises")
S.section("Tokens et plongements",
    boxes([("« réapprendre »", "texte", STEEL), ("ré · apprend · re", "tokens"), ("412 · 87 · 23", "numéros"), ("3 vecteurs", "plongements", GREEN)], h=130, label="Du texte aux vecteurs")
    + caption("Découpage et numéros donnés à titre d’illustration : chaque modèle a les siens.")
    + co("def", "Plongement (embedding)", "Un tableau de V lignes et d colonnes : la ligne i est le vecteur du token i. Ces vecteurs sont des paramètres appris.")
    + co("key", "Pourquoi pas le one-hot ?", "En one-hot, « chat » est aussi loin de « chien » que de « camion ». Avec un plongement, des mots employés dans des contextes semblables se rapprochent.")
    + co("ex", "Taille", "Avec 30 000 tokens et 256 dimensions : 7 680 000 paramètres."), tag="Animé")
S.section("Apprendre des vecteurs à partir du contexte", lead("Une idée ancienne et efficace : compter quels mots apparaissent ensemble, puis réduire la dimension avec la SVD.") + demo('''
import numpy as np

phrases = ["le chat boit du lait", "le chien boit de l'eau", "le chat dort", "le chien dort",
           "la voiture roule vite", "le camion roule vite", "le camion transporte du sable",
           "la voiture transporte du sable", "le chat mange", "le chien mange"]
vides = {"le", "la", "du", "de", "l'eau"}
textes = [[m for m in p.split() if m not in vides] for p in phrases]
mots = sorted({m for t in textes for m in t})
C = np.zeros((len(mots), len(mots)))
for t in textes:
    for a in t:
        for b in t:
            if a != b:
                C[mots.index(a), mots.index(b)] += 1

U, s, _ = np.linalg.svd(np.log1p(C))
E = U[:, :4] * s[:4]                       # un vecteur de 4 nombres par mot
def cos(a, b):
    u, v = E[mots.index(a)], E[mots.index(b)]
    return u @ v / np.linalg.norm(u) / np.linalg.norm(v)

for a, b in [("chat", "chien"), ("voiture", "camion"), ("chat", "camion")]:
    print(f"cos({a}, {b}) = {cos(a, b):.2f}")
''', "plongements.py") + co("warn", "Les biais aussi s’apprennent", "Les vecteurs reflètent les textes utilisés, y compris leurs stéréotypes."))

S.chapter("Le réseau récurrent", "Une mémoire mise à jour à chaque élément")
S.section("Le principe",
    eqm(r"h_t = \text{tanh}(w_x x_t + w_h h_{t - 1} + b)")
    + boxes([("h₀ = 0", "départ", STEEL), ("h₁", "lit x₁"), ("h₂", "lit x₂"), ("h₃", "lit x₃"), ("ŷ", "décision", GREEN)], h=120, label="Réseau récurrent déroulé dans le temps")
    + corr(["Avec wₓ = 1, wₕ = 0,5, b = 0 et la suite (1 ; 0 ; 0).", "h₁ = tanh(1) ≈ 0,762", "h₂ = tanh(0,5 × 0,762) = tanh(0,381) ≈ 0,363", "h₃ = tanh(0,5 × 0,363) = tanh(0,182) ≈ 0,180"], "le souvenir du premier élément s’efface vite")
    + co("key", "Les mêmes poids à chaque pas", "Le réseau peut lire une suite de n’importe quelle longueur."), tag="Exécution pas à pas")
S.section("La mémoire courte",
    lead("Le gradient traverse un facteur " + tex(r"w_h \cdot \text{tanh}'") + " à chaque pas. Après 50 pas, il est presque nul, ou énorme.")
    + cols(co("warn", "Conséquence", "Dans « Les étudiants que j’ai rencontrés hier à la gare <b>sont</b>… », il faut se souvenir du pluriel lu plusieurs mots plus tôt."),
           co("tip", "Limiter l’explosion", "<code class=\"i\">nn.utils.clip_grad_norm_(modele.parameters(), 1.0)</code>")))
S.section("Le LSTM : décider quoi garder",
    tbl(["Élément", "Rôle", "Formule"], [["Porte d’oubli", "quelle part de l’ancienne mémoire garder", tex(r"f_t = \sigma(\dots)")], ["Porte d’entrée", "quelle part de la nouveauté écrire", tex(r"i_t = \sigma(\dots)")], ["Mémoire", "l’addition qui protège le gradient", tex(r"c_t = f_t \odot c_{t - 1} + i_t \odot g_t")], ["Porte de sortie", "ce que l’on montre", tex(r"h_t = o_t \odot \text{tanh}(c_t)")]])
    + caption("g est la nouveauté proposée. Chaque porte est calculée à partir de l’entrée et de l’état précédent.")
    + co("ex", "Calcul", "c = 2, porte d’oubli 0,9, porte d’entrée 0,1, nouveauté 1 : c devient 0,9×2 + 0,1×1 = <b>1,9</b>. Le souvenir est presque intact.")
    + co("def", "GRU", "Une variante à deux portes, plus légère, aux résultats souvent proches."))
S.section("RNN contre LSTM, sur une suite", lead("La tâche : retrouver le <b>premier</b> nombre d’une suite de bruit. Plus la suite est longue, plus la mémoire est mise à l’épreuve.") + demo('''
import torch
from torch import nn

def lot(n, T):
    x = torch.randn(n, T, 1) * 0.3
    y = torch.randint(0, 2, (n,))
    x[:, 0, 0] = y * 2.0 - 1                       # la réponse est au premier pas
    return x, y

class Lecteur(nn.Module):
    def __init__(self, genre):
        super().__init__()
        self.r = genre(1, 24, batch_first=True)
        self.f = nn.Linear(24, 2)
    def forward(self, x):
        return self.f(self.r(x)[0][:, -1])         # l'état du dernier pas

for T in (10, 60):
    for nom, genre in [("RNN", nn.RNN), ("LSTM", nn.LSTM)]:
        scores = []
        for graine in range(3):
            torch.manual_seed(graine)
            m = Lecteur(genre)
            if nom == "LSTM":                      # au départ, la porte d'oubli garde presque tout
                m.r.bias_ih_l0.data[24:48] = 3.0
            opt = torch.optim.Adam(m.parameters(), lr=5e-3)
            for _ in range(250):
                x, y = lot(64, T)
                opt.zero_grad(); nn.functional.cross_entropy(m(x), y).backward()
                nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
            with torch.no_grad():
                x, y = lot(1000, T); scores.append((m(x).argmax(1) == y).float().mean().item())
        print(f"longueur {T:2d}  {nom:4s}  exactitude " + "  ".join(f"{s:.2f}" for s in scores))
''', "memoire.py", size="xs") + caption("Trois graines par configuration ; 0,50 correspond au hasard."))

S.chapter("En pratique", "Préparer les suites et choisir le modèle")
S.section("Des longueurs différentes",
    cols(grid([[5, 9, 2, 7], [3, 8, 0, 0], [6, 0, 0, 0]], 220, title="numéros, complétés par 0", fmt=str), grid([[1, 1, 1, 1], [1, 1, 0, 0], [1, 0, 0, 0]], 220, title="masque", fmt=str))
    + co("def", "Remplissage et masque", "On complète les suites courtes, et le masque dit quelles positions ignorer dans le calcul et dans la perte.")
    + tbl(["Situation", "Choix raisonnable"], [["Texte", "un transformer préentraîné"], ["Capteur, petite mémoire, flux continu", "GRU ou LSTM"], ["Prévision d’une série courte", "d’abord une référence simple, puis un gradient boosting sur les valeurs passées"]])
    + co("tip", "La référence à battre", "Pour une série temporelle : « demain comme aujourd’hui », ou « comme le même jour la semaine dernière »."))
S.vote("Mémoire", "Dans un LSTM, la porte d’oubli vaut 1 et la porte d’entrée 0. Que devient la mémoire ?", ["Elle est effacée", "Elle est conservée telle quelle", "Elle est doublée", "Elle devient la nouvelle entrée"], "B", "c = 1 × ancienne mémoire + 0 × nouveauté.")
S.exercise(1, "Taille d’un modèle", "<p>Un modèle a un plongement de 10 000 tokens en dimension 64, puis un RNN simple de 128 unités (un seul biais par unité). Combien de paramètres ?</p>", corr(["Plongement : 10 000 × 64 = 640 000", "RNN : 64 × 128 + 128 × 128 + 128 = 24 704"], "664 704 ; presque tout est dans le plongement"), 6)
S.exercise(2, "Quel type de problème ?", "<p>Associez chaque tâche à un format : (a) sous-titrer une vidéo, (b) détecter un message haineux, (c) repérer les noms de villes dans un texte.</p>", corr(["(a) suite → suite", "(b) suite → une valeur", "(c) suite → une étiquette par token"]), 4)
S.exercise(3, "Masquer le remplissage", "<p>Deux phrases de longueurs 2 et 4 sont complétées par des zéros. Calculez la moyenne des vecteurs de chaque phrase, avec et sans masque.</p>", demo('''
import torch

pad = 0
tokens = torch.tensor([[5, 7, pad, pad], [5, 7, 3, 9]])
torch.manual_seed(0)
plongement = torch.nn.Embedding(10, 2, padding_idx=pad)
with torch.no_grad():
    plongement.weight[5], plongement.weight[7] = torch.tensor([2.0, 0.0]), torch.tensor([4.0, 2.0])

h = plongement(tokens)                                         # (2 phrases, 4 tokens, 2 valeurs)
masque = (tokens != pad).unsqueeze(-1)                         # (2, 4, 1)
juste = (h * masque).sum(1) / masque.sum(1)
print("sans masque :", h.mean(1)[0].tolist())
print("avec masque :", juste[0].tolist())
print("à la main   :", [(2 + 4) / 2, (0 + 2) / 2])
''', "masque.py", size="sm")
    + co("key", "À retenir", "Sans masque, la même phrase change de sens selon la longueur de ses voisines dans le lot. C’est l’une des erreurs les plus fréquentes, et rien ne la signale."), 10)
S.section("Projet · étape 6", project("Passez au texte : dites si un avis est positif ou négatif.", ['Prenez un jeu d’avis public, par exemple IMDB.', 'Construisez un vocabulaire des 10 000 mots les plus fréquents.', 'Comparez trois modèles : TF-IDF et régression logistique, moyenne de plongements, LSTM.', 'Mesurez aussi le temps d’entraînement.'],
    "vous savez dire si le LSTM mérite son temps de calcul sur votre problème."), tag="Projet")
S.section("L’essentiel", ul(["Un plongement transforme un token en vecteur appris.", "Un RNN met à jour une mémoire avec les mêmes poids.", "Le LSTM protège la mémoire par une addition et des portes.", "On complète les suites et on masque le remplissage."]), tag="Résumé")

QUIZ = [
    ("Qu’est-ce qu’une couche de plongement ?", ["Un tableau de vecteurs appris, un par token", "Une fonction d’activation", "Un filtre de convolution", "Un tableau de fréquences, une par token"], 0, "Lire le vecteur d’un token revient à prendre une ligne de ce tableau."),
    ("Pourquoi un RNN simple oublie-t-il le début d’une longue suite ?", ["Chaque pas a ses propres poids, trop nombreux pour apprendre", "Le gradient est multiplié à chaque pas et devient presque nul", "Il lit la suite à l’envers", "Il n’a pas de biais"], 1, "Un produit de nombreux facteurs inférieurs à 1 tend vers zéro."),
    ("Dans un LSTM, c = 4, oubli 0,5, entrée 1, nouveauté −1. Que vaut la nouvelle mémoire ?", ["1", "3", "2", "−1"], 0, "0,5 × 4 + 1 × (−1) = 1."),
    ("À quoi sert le masque ?", ["À cacher des données privées", "À ignorer les positions de remplissage", "À augmenter le vocabulaire", "À accélérer la carte graphique"], 1, "Sans lui, le modèle apprendrait sur des positions qui n’existent pas."),
    ("Quelle référence simple utiliser pour prévoir la température de demain ?", ["Un transformer", "La température d’aujourd’hui", "Zéro", "Un LSTM à trois couches"], 1, "Cette prévision « naïve » est souvent étonnamment difficile à battre."),
]
