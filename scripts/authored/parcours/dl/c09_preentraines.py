"""Deep learning · 9 : adapter un modèle préentraîné."""
from pk import *

S = Session("deep-learning", "c09-adapter-modeles-preentraines", "Adapter un modèle préentraîné",
            "Consignes, recherche documentaire (RAG), fine-tuning et LoRA : choisir la bonne méthode et évaluer le résultat", part="Les modèles modernes")

S.section("On part rarement de zéro",
    lead("Entraîner un grand modèle demande des moyens considérables. L’adapter à votre besoin est souvent à la portée d’un ordinateur, parfois sans aucun entraînement.")
    + tbl(["Méthode", "Ce qui change", "Quand"], [["Consigne et exemples", "le texte d’entrée", "toujours en premier"], ["RAG", "les documents fournis au modèle", "connaissances privées ou récentes"], ["Fine-tuning, LoRA", "les poids", "format, style ou tâche répétitive"], ["Entraînement complet", "tout", "très rarement"]])
    + goals(["choisir entre consigne, RAG et fine-tuning ;", "construire une recherche documentaire simple ;", "expliquer LoRA et calculer son économie ;", "évaluer un système fondé sur un modèle de langage."]))

S.chapter("Consignes et recherche documentaire", "Donner la bonne information au bon moment")
S.section("Une consigne utile",
    cols(code('''
Classe cet avis.
''', "vague.txt", lang="text"), code('''
Tu classes des avis de clients d'un hôtel.
Réponds par un seul mot : positif, négatif ou mixte.

Avis : « Chambre propre, mais trop de bruit. »
Réponse : mixte

Avis : « Accueil parfait, je reviendrai. »
Réponse :
''', "precise.txt", lang="text"))
    + ul(["le rôle et la tâche ;", "le format exact de la réponse ;", "un ou plusieurs exemples, dont un cas difficile ;", "quoi faire quand l’information manque."])
    + co("warn", "Une consigne n’est pas une protection", "Un document lu par le modèle peut contenir des instructions hostiles. Ne lui donnez jamais un accès que l’utilisateur ne devrait pas avoir."))
S.section("Le principe du RAG",
    boxes([("Question", "« délai de retour ? »", STEEL), ("Recherche", "passages proches"), ("Consigne", "question + passages", AMBER), ("Réponse", "avec ses sources", GREEN)], h=130, label="Recherche documentaire et génération")
    + corr(["Découper les documents en passages de quelques centaines de mots.", "Calculer un vecteur (plongement) par passage et les garder dans un index.", "Pour une question, chercher les passages les plus proches avec le cosinus.", "Demander au modèle de répondre <b>uniquement</b> à partir de ces passages, en les citant."], animate=False)
    + co("def", "RAG", "Génération augmentée par la recherche (<i>retrieval-augmented generation</i>)."), tag="Animé")
S.section("La recherche, en vingt lignes", lead("Ici, TF-IDF remplace les plongements d’un réseau : le principe est le même, et le programme n’a rien à télécharger.") + demo('''
from sklearn.feature_extraction.text import TfidfVectorizer

passages = [
    "Un article peut être retourné dans les 14 jours suivant la livraison.",
    "La livraison à Casablanca prend deux jours ouvrables.",
    "Le remboursement est versé sur la carte utilisée pour l'achat.",
    "Le magasin d'Oujda ouvre de 9 h à 19 h, sauf le dimanche.",
]
v = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
index = v.fit_transform(passages)

for question in ["Combien de jours pour retourner un article ?",
                 "À quelle heure ouvre le magasin ?",
                 "Avez-vous des vélos électriques ?"]:
    scores = (index @ v.transform([question]).T).toarray().ravel()
    i = scores.argmax()
    print(f"{question}\\n   {scores[i]:.2f}  {passages[i]}")
''', "recherche.py") + co("warn", "La troisième question", "Aucun passage n’y répond, mais la recherche en renvoie toujours un. Fixez un score minimum, et autorisez le modèle à dire « je ne sais pas »."))

S.chapter("Modifier les poids", "Le fine-tuning complet, puis la version légère")
S.section("LoRA : apprendre une petite correction",
    lead("Au lieu de modifier une grande matrice W, on la gèle et on apprend deux petites matrices A et B.")
    + eqm(r"\b{W}' = \b{W} + \frac{\alpha}{r} \, \b{B} \b{A} \quad \b{B} : d \times r \quad \b{A} : r \times d")
    + corr(["Une matrice 4096 × 4096 contient 16 777 216 poids.", "Avec un rang r = 8 : 2 × 4096 × 8 = 65 536 poids à apprendre.", "Rapport : 65 536 / 16 777 216."], "0,39 % des poids de cette matrice")
    + co("key", "Pourquoi cela marche", "On suppose que la correction utile est de rang faible. C’est la même idée que l’approximation par la SVD.")
    + co("tip", "QLoRA", "Le modèle gelé est stocké sur 4 bits, et seules A et B sont entraînées. La mémoire nécessaire diminue fortement."), tag="Exécution pas à pas")
S.section("LoRA écrit à la main", lead("Un réseau apprend à lire les chiffres. On lui présente ensuite les mêmes chiffres <b>couchés</b> (lignes et colonnes échangées), avec 300 exemples seulement.") + demo('''
import copy, torch
from torch import nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

X, y = load_digits(return_X_y=True)
X, y = torch.tensor(X / 16, dtype=torch.float32), torch.tensor(y)
Xa, Xt, ya, yt = train_test_split(X, y, train_size=1000, stratify=y, random_state=0)

class LoRA(nn.Module):
    def __init__(self, base, r=4, alpha=8):
        super().__init__()
        self.base, self.k = base, alpha / r
        for p in base.parameters():
            p.requires_grad = False                          # W est gelée
        self.A = nn.Parameter(torch.randn(r, base.in_features) * 0.02)
        self.B = nn.Parameter(torch.zeros(base.out_features, r))   # départ : correction nulle
    def forward(self, x):
        return self.base(x) + self.k * x @ self.A.T @ self.B.T

def entraine(m, X, y, pas, lr):
    opt = torch.optim.Adam([p for p in m.parameters() if p.requires_grad], lr=lr)
    for _ in range(pas):
        opt.zero_grad(); nn.functional.cross_entropy(m(X), y).backward(); opt.step()
def score(m, X):
    with torch.no_grad():
        return (m(X).argmax(1) == yt).float().mean().item()
def libres(m):
    return sum(p.numel() for p in m.parameters() if p.requires_grad)

def couche(X):
    return X.reshape(-1, 8, 8).transpose(1, 2).reshape(-1, 64)

torch.manual_seed(0)
m = nn.Sequential(nn.Linear(64, 256), nn.ReLU(), nn.Linear(256, 256), nn.ReLU(), nn.Linear(256, 10))
entraine(m, Xa, ya, 300, 1e-3)
print(f"d'origine   {libres(m):6d} poids   normal {score(m, Xt):.2f}   couché {score(m, couche(Xt)):.2f}")

l = copy.deepcopy(m)
for i in (0, 2, 4):
    l[i] = LoRA(l[i])
entraine(l, couche(Xa[:300]), ya[:300], 300, 5e-3)
print(f"avec LoRA   {libres(l):6d} poids   normal {score(l, Xt):.2f}   couché {score(l, couche(Xt)):.2f}")
''', "lora.py", size="xs") + co("warn", "L’oubli", "Comparez la colonne « normal » avant et après : en s’adaptant, le modèle perd une partie de sa première compétence. Ici, il suffit de retirer A et B pour retrouver exactement l’original."))
S.section("Choisir sa méthode",
    tbl(["Besoin", "Méthode"], [["répondre sur les documents de l’entreprise", "RAG"], ["informations qui changent chaque semaine", "RAG"], ["toujours le même format de sortie", "consigne et exemples, puis LoRA si nécessaire"], ["classer 100 000 messages par jour", "fine-tuning d’un petit encodeur"], ["vocabulaire et style d’un métier", "LoRA, souvent avec RAG"]])
    + co("key", "La règle", "Pour ajouter des <b>connaissances</b>, donnez des documents. Pour changer un <b>comportement</b>, ajustez les poids."))

S.chapter("Évaluer", "Un exemple réussi ne prouve rien")
S.section("Construire son évaluation",
    steps_row([("50 à 200 cas", "réels et variés"), ("Réponse attendue", "ou critères précis"), ("Mesure", "automatique si possible"), ("À chaque changement", "tout rejouer")])
    + tbl(["Partie", "Question", "Mesure"], [["Recherche", "le bon passage est-il trouvé ?", "rappel parmi les k premiers"], ["Fidélité", "la réponse vient-elle des passages ?", "part des affirmations justifiées"], ["Exactitude", "la réponse est-elle juste ?", "comparaison à la réponse attendue"], ["Refus", "dit-il « je ne sais pas » quand il le faut ?", "cas sans réponse dans les documents"], ["Coût", "combien de temps et d’argent ?", "délai, tokens par réponse"]])
    + co("warn", "Un modèle comme juge", "Un modèle de langage peut noter les réponses, mais il a ses préférences, par exemple pour les réponses longues. Vérifiez une partie de ses notes à la main."))
S.section("Projet final du parcours",
    lead("Choisissez <b>une</b> des trois propositions et livrez un dépôt Git complet.")
    + cards([("Images", "Classer des photos d’un domaine local (plantes, artisanat, déchets) par transfert.", NAVY, "chapitre 5"), ("Texte", "Classer des avis ou des demandes en français avec un encodeur préentraîné.", AMBER, "chapitres 7 et 9"), ("Documents", "Répondre à des questions sur un règlement, avec citations.", GREEN, "RAG")])
    + tbl(["Critère", "Points"], [["Problème, données et droits d’utilisation", "3"], ["Référence simple", "3"], ["Modèle et entraînement reproductible", "4"], ["Évaluation honnête, avec incertitude", "5"], ["Analyse de 20 erreurs", "3"], ["Fiche du modèle : usage, limites, risques", "2"]]))
S.vote("Quelle méthode ?", "Une banque veut un assistant qui répond sur ses tarifs, modifiés chaque mois. Que proposer ?", ["Réentraîner un modèle chaque mois", "Un RAG sur les documents de tarifs, avec citations", "Un GAN", "Augmenter la température"], "B", "Les connaissances changent souvent et doivent être vérifiables : on met à jour les documents, pas les poids.")
S.exercise(1, "Économie de LoRA", "<p>Une matrice 1024 × 1024 est adaptée avec r = 16. Combien de poids à apprendre, et quelle part du total ?</p>", corr(["2 × 1024 × 16 = 32 768", "1024² = 1 048 576", "32 768 / 1 048 576 = 1/32"], "32 768 poids, soit environ 3,1 %"), 4)
S.exercise(2, "Trouver la panne", "<p>Un RAG donne des réponses fausses. Sur 100 questions, le bon passage est trouvé 55 fois. Quand il est trouvé, la réponse est juste 50 fois sur 55. Que corriger d’abord ?</p>", corr(["Recherche : 55 % de rappel.", "Génération : 50 / 55 ≈ 91 % de réponses justes quand le passage est là.", "Même une génération parfaite resterait limitée par les 55 passages trouvés."], "la recherche : découpage, plongements, recherche par mots-clés en complément"), 6)
S.exercise(3, "Mesurer une recherche", "<p>Pour cinq questions, voici le rang du bon passage dans les résultats (0 : non trouvé). Calculez le rappel à 1, à 3, puis le MRR, la moyenne des 1 / rang.</p>", demo('''
rangs = {"A": [1, 3, 0, 2, 1], "B": [2, 2, 3, 2, 2]}

for moteur, r in rangs.items():
    rappel = lambda k: sum(0 < x <= k for x in r) / len(r)
    mrr = sum(1 / x for x in r if x) / len(r)
    print(f"moteur {moteur} : rappel@1 {rappel(1):.2f}   rappel@3 {rappel(3):.2f}   MRR {mrr:.2f}")
''', "rappel.py", size="sm")
    + co("key", "À retenir", "Quel moteur choisir ? Si l’on donne trois passages au modèle de langage, B : il ne rate rien. Si l’on montre un seul résultat, A. La mesure doit suivre l’usage. Et cinq questions ne suffisent pas pour décider : visez-en au moins cent."), 8)
S.section("L’essentiel", ul(["Consigne d’abord, RAG pour les connaissances, LoRA pour le comportement.", "LoRA apprend une correction de rang faible, W reste gelée.", "On évalue séparément la recherche et la réponse.", "On teste aussi les cas où il faut refuser de répondre."]), tag="Résumé")

QUIZ = [
    ("Quelle méthode essayer en premier ?", ["Le fine-tuning complet", "Une consigne claire avec des exemples", "Un nouveau modèle entraîné de zéro", "La quantification"], 1, "Elle est immédiate, peu coûteuse et sert de référence pour la suite."),
    ("Que fait LoRA ?", ["Il entraîne W entièrement, avec un taux très faible", "Il gèle W et apprend une correction de rang faible", "Il cherche des documents", "Il augmente le vocabulaire"], 1, "La correction BA contient très peu de paramètres."),
    ("Pourquoi initialiser B à zéro dans LoRA ?", ["Pour que A et B restent nuls tant que le modèle ne se trompe pas", "Pour que le modèle adapté soit identique à l’original au départ", "Pour bloquer le gradient", "Pour accélérer la prédiction"], 1, "BA = 0 au début. A étant non nulle, B reçoit bien un gradient."),
    ("Un RAG répond avec assurance alors qu’aucun passage n’est pertinent. Que manque-t-il ?", ["Une température plus élevée", "Un score minimum et une consigne de refus", "Un découpage en passages plus longs", "Un discriminateur"], 1, "La recherche renvoie toujours quelque chose : il faut savoir l’écarter."),
    ("Comment savoir si un changement de consigne améliore le système ?", ["En essayant une question", "En rejouant un même jeu de cas d’évaluation", "En regardant la longueur des réponses", "En demandant au modèle s’il va mieux"], 1, "Seule une comparaison sur les mêmes cas est fiable."),
]
