"""Deep learning · 7 : attention et transformers."""
import math

from pk import *

S = Session("deep-learning", "c07-attention-transformers", "Attention et transformers",
            "Requêtes, clés et valeurs, attention calculée à la main, bloc transformer et modèles de langage", part="Les architectures")

S.section("Regarder toute la phrase à la fois",
    qbox("« Le trophée ne rentre pas dans la valise parce qu’<b>il</b> est trop grand. » Que désigne « il » ?")
    + lead("Un réseau récurrent lit mot après mot. L’attention permet à chaque mot de consulter directement tous les autres, et de choisir lesquels comptent.")
    + goals(["calculer une attention à la main ;", "expliquer têtes, positions et masque causal ;", "décrire un bloc transformer ;", "comprendre comment un modèle de langage génère du texte."]))

S.chapter("L’attention", "Une moyenne pondérée, dont les poids sont calculés")
S.section("Requête, clé, valeur",
    cards([("Requête (Q)", "ce que le token cherche", NAVY, "« de qui parle-t-on ? »"), ("Clé (K)", "ce que chaque token propose", AMBER, "« je suis un nom, un objet »"), ("Valeur (V)", "l’information transmise", GREEN, "le contenu du token")])
    + eqm(r"\text{Attention}(\b{Q}; \b{K}; \b{V}) = \text{softmax}\left( \frac{\b{Q} \b{K}^\T}{\sqrt{d}} \right) \b{V}")
    + steps_row([("Comparer", "requête · clé"), ("Diviser", "par √d"), ("Softmax", "des poids de somme 1"), ("Moyenne", "des valeurs")])
    + co("def", "Auto-attention", "Q, K et V sont trois transformations linéaires <b>apprises</b> des mêmes tokens.")
    + co("tip", "Pourquoi √d ?", "Le produit scalaire de deux vecteurs aléatoires de variance 1 a pour variance d. Sans division, softmax donnerait presque tout le poids à un seul token, et le gradient serait presque nul."))
S.section("Une attention à la main",
    lead("Un token a la requête q = (1 ; 1), en dimension d = 2. Trois tokens proposent :")
    + tbl(["Token", "Clé", "Valeur", "q · k", "÷ √2", "Poids"], [["A", "(1 ; 0)", "10", "1", "0,71", "0,20"], ["B", "(1 ; 1)", "20", "2", "1,41", "0,40"], ["C", "(0 ; 2)", "30", "2", "1,41", "0,40"]], steps=[1, 2, 3])
    + corr(["Exponentielles : e^0,707 ≈ 2,03 ; e^1,414 ≈ 4,11 ; 4,11. Somme ≈ 10,26.", "Poids : 0,198 ; 0,401 ; 0,401.", "Sortie : 0,198×10 + 0,401×20 + 0,401×30 ≈ 22,0"], "≈ 22,0 : un mélange où B et C comptent deux fois plus que A", animate=False), tag="Animé")

toks = ["le", "chat", "noir", "dort"]
S.section("Le masque causal",
    cols(grid([[1, 0, 0, 0], [.4, .6, 0, 0], [.1, .6, .3, 0], [.1, .5, .1, .3]], 260, cell=48, title="poids (ligne : token qui lit)", shade=True, fmt=lambda v: num(v, 1)),
         stack(co("def", "Ne pas voir la suite", "Pour prédire le token suivant, un token ne peut consulter que lui-même et les précédents. Les scores des positions futures sont mis à −∞, donc leur poids devient 0."),
               co("ex", "Lecture", "Suite : « " + " ".join(toks) + " ». La dernière ligne montre « dort » qui regarde surtout « chat ». Valeurs d’illustration.")))
    + co("key", "Un avantage à l’entraînement", "Avec ce masque, une phrase de n tokens donne n prédictions en un seul passage."))
S.section("Le programme", demo('''
import numpy as np

def softmax(z):
    e = np.exp(z - z.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)

def attention(Q, K, V, causal=False):
    s = Q @ K.T / np.sqrt(K.shape[-1])
    if causal:
        s = np.where(np.triu(np.ones_like(s), 1) == 1, -np.inf, s)
    A = softmax(s)
    return A @ V, A

sortie, poids = attention(np.array([[1., 1.]]), np.array([[1., 0], [1, 1], [0, 2]]),
                          np.array([[10.], [20], [30]]))
print("poids  :", poids.round(3))
print("sortie :", sortie.round(2))

X = np.random.default_rng(0).normal(size=(4, 8))
print("masque causal :")
print(attention(X, X, X, causal=True)[1].round(2))
''', "attention.py"))

S.chapter("Le transformer", "De l’attention, un petit réseau, et on recommence")
S.section("Le bloc",
    boxes([("Entrée", "n × d", STEEL), ("Attention", "+ résiduelle"), ("Réseau dense", "+ résiduelle"), ("Sortie", "n × d", GREEN)], h=120, label="Bloc transformer")
    + tbl(["Élément", "Rôle"], [["Plusieurs têtes", "plusieurs attentions en parallèle, chacune avec ses matrices : accord, sens, position…"], ["Réseau dense", "transforme chaque token séparément, souvent en dimension 4d"], ["Connexions résiduelles, LayerNorm", "permettent d’empiler des dizaines de blocs"], ["Positions", "ajoutées aux plongements ou intégrées à l’attention : sans elles, l’ordre serait ignoré"]])
    + co("warn", "Le coût", "Chaque token regarde tous les autres : doubler la longueur multiplie par quatre le nombre de scores d’attention."), tag="Animé")
S.section("Trois familles",
    tbl(["Famille", "Attention", "Exemples", "Usage"], [["Encodeur", "dans les deux sens", "BERT, CamemBERT", "classer, chercher, extraire"], ["Décodeur", "causale", "GPT, Llama, Mistral", "générer du texte"], ["Encodeur-décodeur", "les deux, plus une attention croisée", "T5, transformer d’origine", "traduire, résumer"]]))
S.section("Un petit transformer qui apprend", lead("La tâche : inverser une suite de huit chiffres. Chaque sortie doit aller chercher la bonne position : c’est exactement le rôle de l’attention.") + demo('''
import torch
from torch import nn

class Petit(nn.Module):
    def __init__(self, d=48, T=8, positions=True):
        super().__init__()
        self.tok = nn.Embedding(10, d)
        self.pos = nn.Parameter(torch.randn(T, d) * 0.1) if positions else 0
        bloc = nn.TransformerEncoderLayer(d, nhead=4, dim_feedforward=96, dropout=0.0,
                                          batch_first=True, norm_first=True)
        self.blocs = nn.TransformerEncoder(bloc, 2, enable_nested_tensor=False)
        self.fin = nn.Linear(d, 10)
    def forward(self, x):
        return self.fin(self.blocs(self.tok(x) + self.pos))

for positions in (True, False):
    torch.manual_seed(0)
    m = Petit(positions=positions)
    opt = torch.optim.AdamW(m.parameters(), lr=2e-3)
    for pas in range(500):
        x = torch.randint(0, 10, (64, 8))
        opt.zero_grad()
        nn.functional.cross_entropy(m(x).transpose(1, 2), x.flip(1)).backward()
        opt.step()
    m.eval()
    with torch.no_grad():
        x = torch.randint(0, 10, (500, 8))
        ok = (m(x).argmax(-1) == x.flip(1)).float().mean()
        print(f"positions : {positions!s:5s}  chiffres justes : {ok:.2f}")
        if positions:
            print("exemple :", x[0].tolist(), "->", m(x[:1]).argmax(-1)[0].tolist())
''', "inverser.py", size="xs") + co("key", "Lecture", "Sans positions, le modèle voit un sac de chiffres : il ne peut pas savoir lequel est le dernier."))

S.chapter("Les modèles de langage", "Prédire le token suivant, encore et encore")
S.section("Générer du texte",
    boxes([("Le début", "« Il fait très »", STEEL), ("Modèle", "un score par token"), ("Softmax", "chaud 0,5 ; froid 0,3 ; …"), ("Tirage", "« chaud »", GREEN)], h=120, label="Boucle de génération")
    + lead("On ajoute le token choisi au texte, puis on recommence.")
    + eqm(r"P(i) = \frac{e^{z_i / T}}{\sum_j e^{z_j / T}}")
    + tbl(["Réglage", "Effet"], [["T proche de 0", "toujours le token le plus probable : stable, répétitif"], ["T = 1", "les probabilités du modèle"], ["T > 1", "plus de variété, plus d’erreurs"], ["top-p = 0,9", "on tire parmi les tokens les plus probables qui totalisent 90 %"]])
    + co("ex", "Calcul", "Scores (2 ; 1 ; 0). Pour T = 1 : (0,67 ; 0,24 ; 0,09). Pour T = 0,5 : (0,87 ; 0,12 ; 0,02)."), tag="Animé")
S.section("Comment un assistant est entraîné",
    steps_row([("Préentraînement", "prédire le token suivant sur d’immenses textes"), ("Instructions", "imiter de bonnes réponses"), ("Préférences", "favoriser les réponses jugées meilleures")])
    + cols(co("warn", "Ce que cela implique", "Le modèle est entraîné à produire une suite <b>plausible</b>, pas à garantir la vérité. Une affirmation fausse peut être très bien écrite."),
           co("key", "Vérifier", "Demandez des sources et ouvrez-les, refaites les calculs, testez le code.")))
S.vote("Pourquoi le masque ?", "On entraîne un modèle de langage sans masque causal. Que se passe-t-il ?", ["Il apprend mieux", "Il recopie le token à prédire, qu’il voit déjà", "Il ne peut plus calculer softmax", "Il oublie les positions"], "B", "La réponse est dans l’entrée : le coût devient presque nul, mais la génération échoue, car le futur n’existe pas encore.")
S.exercise(1, "Attention à deux tokens", "<p>Requête q = (2 ; 0), clés k₁ = (1 ; 0) et k₂ = (0 ; 1), valeurs 5 et 15. Pour simplifier, on divise les scores par 2. Calculez la sortie.</p>",
    corr(["Scores : 2 et 0, divisés par 2 : 1 et 0.", "Softmax : e / (e + 1) ≈ 0,731 et 0,269.", "Sortie : 0,731 × 5 + 0,269 × 15"], "≈ 7,69"), 8)
S.exercise(2, "Taille d’une couche d’attention", "<p>Une attention à 8 têtes travaille en dimension d = 512, avec quatre matrices d × d (Q, K, V, sortie) sans biais. Combien de paramètres ? Quelle est la dimension d’une tête ?</p>", corr(["4 × 512 × 512 = 1 048 576", "512 / 8 = 64"], "1 048 576 paramètres, 64 dimensions par tête ; le nombre de têtes ne change pas le total"), 5)
S.exercise(3, "Changer la température", "<p>Un modèle donne les scores 3, 2 et 0 à trois tokens. Calculez les probabilités pour T = 0,5, 1 et 2, puis tirez 1 000 tokens à chaque température.</p>", demo('''
import torch

scores = torch.tensor([3.0, 2.0, 0.0])
tokens = ["tapis", "canapé", "nuage"]
torch.manual_seed(0)
for T in [0.5, 1.0, 2.0]:
    p = torch.softmax(scores / T, dim=0)
    tirages = torch.multinomial(p, 1000, replacement=True).bincount(minlength=3)
    print(f"T = {T}  ", "  ".join(f"{t} {q:.2f} ({n})" for t, q, n in zip(tokens, p.tolist(), tirages.tolist())))
''', "temperature.py", size="sm")
    + co("key", "À retenir", "Une température basse rend le modèle prévisible, une température haute lui laisse dire « nuage ». Elle ne rend pas le modèle plus savant : elle change seulement la prise de risque."), 10)
S.section("Projet · étape 7", project("Écrivez un petit modèle de langage.", ['Prenez un texte libre de droits d’au moins un mégaoctet, et découpez-le en caractères.', 'Assemblez deux blocs de transformer avec leur masque causal.', 'Suivez la perte de validation et la perplexité.', 'Générez 300 caractères à trois températures.'],
    "votre modèle invente des mots qui ressemblent à du français, et sa perplexité est bien plus basse que celle d’un modèle qui ne regarde que le caractère précédent."), tag="Projet")
S.section("L’essentiel", ul(["Attention : comparer, normaliser, faire une moyenne pondérée.", "Les positions donnent l’ordre, le masque cache le futur.", "Un bloc : attention, réseau dense, résiduelles, normalisation.", "Un modèle de langage prédit le token suivant : plausible ne veut pas dire vrai."]), tag="Résumé")

QUIZ = [
    ("Que valent, en somme, les poids d’attention d’un token ?", ["0", "1", "d", "Le nombre de têtes"], 1, "Ils viennent d’un softmax."),
    ("Pourquoi divise-t-on les scores par √d ?", ["Pour que la somme des poids d’attention soit égale à 1", "Pour éviter un softmax trop concentré quand d est grand", "Pour ajouter les positions", "Pour cacher le futur"], 1, "La variance du produit scalaire augmente avec la dimension."),
    ("Que se passe-t-il sans information de position ?", ["Le modèle ne distingue pas l’ordre des tokens", "Le modèle devient causal", "Le modèle ne lit plus que le premier token", "Rien"], 0, "Permuter les entrées permuterait simplement les sorties (sans masque)."),
    ("La longueur d’un texte passe de 1 000 à 4 000 tokens. Le nombre de scores d’attention est multiplié par…", ["2", "4", "8", "16"], 3, "Il est proportionnel au carré de la longueur : 4² = 16."),
    ("Quelle famille choisir pour classer des avis clients ?", ["Un encodeur comme CamemBERT", "Un réseau de convolution pour images", "Un décodeur sans entraînement", "Un modèle de diffusion"], 0, "Un encodeur lit la phrase dans les deux sens et produit une bonne représentation à classer."),
]
