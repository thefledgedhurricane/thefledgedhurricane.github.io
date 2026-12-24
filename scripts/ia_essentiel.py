r"""
« L'essentiel » of the machine-learning chapters of the AI course (from linear regression to the end).

For each chapter: the idea in plain words, how to read its symbols, and small calculations done by
hand, placed just before the exercise that needs them. Also turns the flat formulas of the imported
decks into real ones, and drops the last mentions of operations research (no longer in the course).

    python scripts/ia_essentiel.py      updates content/decks/ and public/cours/ in place (repeatable)

scripts/import_decks.py calls enrich() and clean(), so a new import keeps all of this.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "authored"))

from kit import Session, co, cols, corr, lead, stack, steps_row, tbl, ul  # noqa: E402
from mathml import eqm, tex as t  # noqa: E402

COURSE = "intelligence-artificielle"
PREFIX = "e-"
HAND = "Calcul à la main"

# slug -> [(title of the block to insert before, or None for « after the opening section », block)]
EXTRA: dict[str, list] = {}


def add(slug, before, title, body, tag=HAND, tone="a"):
    s = Session(COURSE, slug, "", "")
    s.section(title, body, tag=tag, tone=tone)
    b = s.blocks[0]
    b["id"] = PREFIX + b["id"][2:]
    EXTRA.setdefault(slug, []).append((before, b))


def intro(slug, idea, steps, symbols):
    add(slug, None, "L’essentiel en mots simples",
        lead(idea) + steps_row(steps)
        + tbl(["On écrit", "On lit", "Ça veut dire"], symbols),
        tag="À lire d’abord", tone="g")


def hand(slug, before, title, given, table, steps, answer, remember):
    """Statement, optional table, numbered steps, answer, and one sentence to keep."""
    add(slug, before, title,
        co("plain", "Les données", given, tight=True) + (table or "")
        + corr(steps, answer, animate=False) + co("key", "À retenir", remember, tight=True))


# ---------------------------------------------------------------- 7 · La régression linéaire
R = "s08-aa-regression"
intro(R,
      "On a des exemples (heures de travail, note obtenue) et on cherche la <b>droite</b> qui passe au plus près "
      "de tous les points. Une fois la droite trouvée, elle sert à <b>prédire</b> un cas nouveau.",
      [("Tracer", "On propose une droite : une pente w et un départ b"),
       ("Mesurer", "On regarde de combien elle se trompe sur chaque point"),
       ("Améliorer", "On change w et b pour que l’erreur baisse")],
      [[t(r"\hat{y}"), "y chapeau", "La valeur <b>prédite</b> par la droite"],
       [t(r"y"), "y", "La <b>vraie</b> valeur, connue dans les données"],
       [t(r"\bar{x}"), "x barre", "La <b>moyenne</b> des x"],
       [t(r"\sum_i e_i"), "somme des e i", "On <b>additionne</b> les e de tous les points : " + t(r"e_1 + e_2 + e_3 + \dots")],
       [t(r"\frac{\partial J}{\partial w}"), "dérivée de J par rapport à w",
        "La <b>pente</b> de l’erreur : si w augmente un peu, J monte ou descend ?"]])

hand(R, "Exercice 2 · Comparer deux droites", "L’erreur d’une droite sur trois points",
     "Trois élèves : 1 h de travail → note 2 ; 2 h → 7 ; 3 h → 6. On essaie la droite " + t(r"\hat{y} = 2x + 2") + ".",
     tbl(["x", "y (vrai)", "ŷ = 2x + 2 (prédit)", "e = y − ŷ", "e²"],
         [["1", "2", "2 × 1 + 2 = 4", "2 − 4 = −2", "4"], ["2", "7", "2 × 2 + 2 = 6", "7 − 6 = 1", "1"],
          ["3", "6", "2 × 3 + 2 = 8", "6 − 8 = −2", "4"]], cls="c"),
     ["On prédit : on remplace x dans la formule de la droite.",
      "On calcule l’écart <b>vrai − prédit</b>, puis on le met au carré.",
      "On fait la moyenne des carrés : " + t(r"J = \frac{4 + 1 + 4}{3} = \frac{9}{3} = 3") + "."],
     "la MSE de cette droite vaut 3.",
     "MSE = moyenne des (vrai − prédit)². Plus elle est petite, meilleure est la droite.")

hand(R, "Calcul à la main sur nos six points", "La meilleure droite sur trois points",
     "Les mêmes trois élèves : (1 ; 2), (2 ; 7), (3 ; 6). Moyennes : "
     + t(r"\bar{x} = \frac{1+2+3}{3} = 2") + " et " + t(r"\bar{y} = \frac{2+7+6}{3} = 5") + ".",
     tbl(["x", "y", t(r"x - \bar{x}"), t(r"y - \bar{y}"), "produit", t(r"(x - \bar{x})^2")],
         [["1", "2", "−1", "−3", "3", "1"], ["2", "7", "0", "2", "0", "0"], ["3", "6", "1", "1", "1", "1"],
          ["<b>Somme</b>", "", "", "", "<b>4</b>", "<b>2</b>"]], cls="c"),
     ["La pente : somme des produits divisée par somme des carrés, " + t(r"w = \frac{4}{2} = 2") + ".",
      "Le départ : " + t(r"b = \bar{y} - w\,\bar{x} = 5 - 2 \times 2 = 1") + ".",
      "Vérification : prédictions 3, 5, 7 ; écarts −1, 2, −1 ; " + t(r"J = \frac{1 + 4 + 1}{3} = 2")
      + ". C’est mieux que 3, l’erreur de la droite 2x + 2."],
     "ŷ = 2x + 1. Pour 4 h de travail, on prédit 2 × 4 + 1 = 9.",
     "Toujours le même ordre : les moyennes, les écarts, les deux sommes, puis w, puis b.")

hand(R, "Exercice 4 · Mettre à jour les poids", "Trois pas de descente, avec un seul poids",
     "L’erreur est " + t(r"J(w) = (w - 3)^2") + ", sa pente est " + t(r"J'(w) = 2(w - 3)")
     + ". Le meilleur w est donc 3. On part de w = 0 avec α = 0,25.",
     tbl(["Pas", "w", "Pente 2(w − 3)", "Nouveau w = w − 0,25 × pente", "J après le pas"],
         [["1", "0", "−6", "0 + 1,5 = 1,5", "2,25"], ["2", "1,5", "−3", "1,5 + 0,75 = 2,25", "0,56"],
          ["3", "2,25", "−1,5", "2,25 + 0,375 = 2,625", "0,14"]], cls="c"),
     ["La pente est négative : l’erreur baisse quand w augmente, donc on augmente w.",
      "On recommence avec le nouveau w. Les pas raccourcissent, car la pente s’adoucit.",
      "L’erreur passe de 9 à 2,25, puis 0,56, puis 0,14."],
     "w = 2,625 après trois pas ; il se rapproche de 3.",
     "Nouveau poids = ancien poids − α × pente. Rien d’autre.")

hand(R, "Exercice 5 · Choisir et appliquer une régression", "Une prédiction à plusieurs variables, puis une probabilité",
     "<b>A.</b> " + t(r"\text{prix} = 8 \times \text{surface} + 15 \times \text{pièces} - 2 \times \text{âge} + 20")
     + " (en k DH), pour 50 m², 2 pièces, 5 ans.<br><b>B.</b> Réussite à un examen : "
     + t(r"z = 0,5 x - 2") + ", pour x = 6 heures de travail.", None,
     ["<b>A.</b> On remplace chaque variable : 8 × 50 + 15 × 2 − 2 × 5 + 20.",
      "On additionne : 400 + 30 − 10 + 20 = <b>440 k DH</b>.",
      "<b>B.</b> Le score : z = 0,5 × 6 − 2 = 1.",
      "La sigmoïde le transforme en probabilité : " + t(r"\sigma(1) = \frac{1}{1 + e^{-1}} = \frac{1}{1 + 0,368} \approx 0,73")
      + ", plus que 0,5 : on prédit « réussi »."],
     "440 k DH ; 73 % de chances de réussir.",
     "Régression multiple : on additionne les effets. Logistique : on additionne, puis on passe dans σ.")

# ---------------------------------------------------------------- 8 · Régression approfondie
A = "regression-approfondie"
intro(A,
      "C’est la même droite qu’au chapitre précédent, avec <b>plusieurs variables</b>. Les matrices servent seulement à "
      "ranger les nombres dans un tableau. Le vrai danger est ailleurs : un modèle trop souple <b>apprend par cœur</b> "
      "les exemples et se trompe sur les nouveaux, comme un élève qui récite les corrigés sans comprendre.",
      [("Ranger", "Les données dans un tableau X, les réponses dans y"),
       ("Résoudre", "Par une formule exacte, ou par petits pas"),
       ("Freiner", "Une pénalité λ empêche les poids de devenir énormes")],
      [[t(r"\b{X}"), "matrice X", "Le tableau : une ligne par exemple, une colonne par variable"],
       [t(r"\b{X}^\T"), "X transposée", "Le même tableau, lignes et colonnes échangées"],
       [t(r"\b{X}\b{w}"), "X fois w", "Toutes les prédictions, calculées d’un coup"],
       [t(r"\sum_j w_j^2"), "somme des w j au carré", "La taille des poids. Ridge la limite"],
       [t(r"\lambda"), "lambda", "La force du frein : 0 = aucun frein, grand = poids proches de 0"]])

hand(A, "L’équation normale", "Multiplier un tableau par des poids",
     "Trois exemples x = 1, 2, 3, et les poids " + t(r"w_0 = 1") + ", " + t(r"w_1 = 2")
     + ". La première colonne de X ne contient que des 1 : elle sert à ajouter " + t(r"w_0") + ".",
     eqm(r"\b{X}\,\b{w} = \mat{1 & 1 \\ 1 & 2 \\ 1 & 3} \mat{1 \\ 2} = \mat{3 \\ 5 \\ 7}"),
     ["Ligne 1 : 1 × 1 + 1 × 2 = 3.", "Ligne 2 : 1 × 1 + 2 × 2 = 5.", "Ligne 3 : 1 × 1 + 3 × 2 = 7."],
     "les trois prédictions sont 3, 5 et 7, comme avec la droite 1 + 2x.",
     "Une ligne × les poids = une prédiction : on multiplie case par case, puis on additionne.")

hand(A, "Calcul à la main : quatre points", "L’équation normale sur trois points déjà connus",
     "On reprend les points du chapitre précédent : (1 ; 2), (2 ; 7), (3 ; 6). La réponse est connue : ŷ = 1 + 2x. "
     "Retrouvons-la avec les matrices.",
     eqm(r"\b{X}^\T\b{X} = \mat{n & \sum x \\ \sum x & \sum x^2} = \mat{3 & 6 \\ 6 & 14} \quad "
         r"\b{X}^\T\b{y} = \mat{\sum y \\ \sum x y} = \mat{15 \\ 34}", "xs"),
     ["Les sommes : 1 + 2 + 3 = 6 ; 1 + 4 + 9 = 14 ; 2 + 7 + 6 = 15 ; 1 × 2 + 2 × 7 + 3 × 6 = 34.",
      "Le déterminant : 3 × 14 − 6 × 6 = 6.",
      "L’inverse : on échange la diagonale, on change le signe des deux autres, on divise par 6 : "
      + t(r"\frac{1}{6} \mat{14 & -6 \\ -6 & 3}") + ".",
      t(r"w_0 = \frac{14 \times 15 - 6 \times 34}{6} = \frac{6}{6} = 1") + " et "
      + t(r"w_1 = \frac{-6 \times 15 + 3 \times 34}{6} = \frac{12}{6} = 2") + "."],
     "ŷ = 1 + 2x, la même droite que par les moindres carrés.",
     "L’équation normale est la méthode des moindres carrés, écrite pour autant de variables qu’on veut.")

hand(A, "Le taux d’apprentissage, vu de près", "Standardiser trois valeurs",
     "Une variable prend les valeurs 2, 4 et 6.", None,
     ["La moyenne : " + t(r"\mu = \frac{2 + 4 + 6}{3} = 4") + ".",
      "L’écart-type : " + t(r"\sigma = \sqrt{\frac{(2-4)^2 + (4-4)^2 + (6-4)^2}{3}} = \sqrt{\frac{8}{3}} \approx 1,63") + ".",
      "Chaque valeur : " + t(r"\frac{2 - 4}{1,63} \approx -1,22") + " ; " + t(r"\frac{4 - 4}{1,63} = 0") + " ; "
      + t(r"\frac{6 - 4}{1,63} \approx 1,22") + "."],
     "−1,22 ; 0 ; 1,22.",
     "Après standardisation, 0 veut dire « dans la moyenne » et 1 « un écart-type au-dessus ».")

hand(A, "Exercice 2 · Deux pas de gradient stochastique", "Un seul pas, avec un seul exemple",
     "Modèle " + t(r"\hat{y} = w_0 + w_1 x") + ", départ " + t(r"w_0 = w_1 = 0")
     + ", α = 0,1. Un seul exemple : x = 1, y = 3.", None,
     ["Prédire : ŷ = 0 + 0 × 1 = 0.", "Se tromper : ŷ − y = 0 − 3 = −3. La prédiction est trop basse.",
      "Les deux pentes : 2 × (−3) = −6 et 2 × (−3) × 1 = −6.",
      "Corriger : " + t(r"w_0 = 0 - 0,1 \times (-6) = 0,6") + " et " + t(r"w_1 = 0,6") + ".",
      "Vérifier : ŷ = 0,6 + 0,6 × 1 = 1,2. L’erreur au carré passe de 9 à (1,2 − 3)² = 3,24."],
     "w₀ = 0,6 et w₁ = 0,6 ; on s’est rapproché de 3.",
     "Prédire, mesurer l’erreur, corriger : un pas de gradient stochastique ne regarde qu’un exemple à la fois.")

add(A, "Exercice 3 · Diagnostiquer quatre modèles", "Lire deux erreurs comme deux notes",
    lead("L’erreur d’entraînement, c’est l’exercice déjà corrigé en classe. L’erreur de validation, c’est l’examen.")
    + tbl(["Entraînement", "Validation", "Écart", "L’élève…", "Diagnostic"],
          [["5,0", "5,2", "0,2", "rate les deux", "Sous-apprentissage : modèle trop simple"],
           ["0,1", "4,0", "3,9", "récite par cœur, rate l’examen", "Sur-apprentissage : modèle trop souple"],
           ["0,8", "0,9", "0,1", "a compris", "Bon compromis"]])
    + co("key", "À retenir", "Deux questions, dans l’ordre : l’erreur d’entraînement est-elle basse ? "
         "Puis : l’écart avec la validation est-il petit ?", tight=True), tag="Exemple simple")

hand(A, "Exercice 4 · Ridge à une variable", "L’effet du frein λ sur un poids",
     "Modèle ŷ = w·x, deux points : (1 ; 2) et (2 ; 4). Formule de Ridge à une variable : "
     + t(r"w = \frac{\sum x y}{\sum x^2 + \lambda}") + ".",
     tbl(["λ", "Calcul", "w"], [["0", t(r"\frac{10}{5 + 0}"), "2"], ["5", t(r"\frac{10}{5 + 5}"), "1"],
                                ["15", t(r"\frac{10}{5 + 15}"), "0,5"]], cls="c"),
     ["Les deux sommes : Σxy = 1 × 2 + 2 × 4 = 10 et Σx² = 1 + 4 = 5.",
      "Sans frein (λ = 0), w = 2 : la droite passe par les deux points.",
      "Plus λ grandit, plus on divise par un grand nombre : w se rapproche de 0 sans jamais y arriver."],
     "w = 2, puis 1, puis 0,5.",
     "Ridge ajoute Σw², Lasso ajoute Σ|w|. Pour les poids 3 et −2 : Ridge compte 9 + 4 = 13, Lasso compte 3 + 2 = 5.")

# ---------------------------------------------------------------- 9 · Régression logistique
L = "classification-regression-logistique"
intro(L,
      "On ne prédit plus un nombre mais un <b>oui ou non</b>. On calcule d’abord un score, comme en régression, puis on "
      "l’écrase entre 0 et 1 pour obtenir une <b>probabilité</b>. Au-dessus de 0,5, on répond oui.",
      [("Score", "z = une somme pondérée, un nombre quelconque"),
       ("Probabilité", "σ(z) ramène ce nombre entre 0 et 1"),
       ("Décision", "Oui si la probabilité dépasse le seuil")],
      [[t(r"\sigma(z)"), "sigma de z", "La fonction en S : score très négatif → 0, nul → 0,5, très positif → 1"],
       [t(r"e^{-z}"), "exponentielle de moins z", "Sur la calculatrice : touche " + t(r"e^x") + ". " + t(r"e^0 = 1")],
       [t(r"P(y = 1 \,|\, x)"), "probabilité que y = 1 sachant x", "La chance que la réponse soit oui, quand on connaît x"],
       [t(r"\log p"), "logarithme de p", "Ici, le logarithme naturel (touche ln) : 0 si p = 1, très négatif si p est proche de 0"]])

hand(L, "Exercice 1 · Probabilité et décision", "Du score à la décision",
     "Modèle : " + t(r"z = -2 + 0,5 h") + ", où h est le nombre d’heures de travail.",
     tbl(["h", "z = −2 + 0,5 h", "e⁻ᶻ", "p = 1 / (1 + e⁻ᶻ)", "Décision"],
         [["2", "−1", "2,718", "1 / 3,718 ≈ 0,27", "échec"], ["4", "0", "1", "1 / 2 = 0,5", "juste au seuil"],
          ["8", "2", "0,135", "1 / 1,135 ≈ 0,88", "réussite"]], cls="c"),
     ["On calcule le score z.", "On calcule e⁻ᶻ à la calculatrice, puis 1 / (1 + e⁻ᶻ).",
      "Frontière : z = 0, donc 0,5 h = 2, donc h = 4 heures."],
     "0,27 pour 2 h ; 0,88 pour 8 h ; on bascule à 4 h.",
     "Le signe de z suffit pour décider : z négatif → non, z positif → oui.")

hand(L, "Le gradient : une forme déjà connue", "L’entropie croisée sur trois exemples",
     "Trois prédictions. Le coût d’un exemple est −log(probabilité donnée à la <b>bonne</b> réponse).",
     tbl(["y (vrai)", "p (chance de oui)", "Chance de la bonne réponse", "Coût"],
         [["1", "0,9", "0,9", "−log 0,9 ≈ 0,11"], ["0", "0,2", "1 − 0,2 = 0,8", "−log 0,8 ≈ 0,22"],
          ["1", "0,3", "0,3", "−log 0,3 ≈ 1,20"]], cls="c"),
     ["Exemple 1 : bonne réponse, sûr de lui : coût presque nul.",
      "Exemple 3 : le modèle penchait du mauvais côté : coût élevé.",
      "La moyenne : " + t(r"J = \frac{0,11 + 0,22 + 1,20}{3} \approx 0,51") + "."],
     "J ≈ 0,51.",
     "La formule à deux termes paraît longue, mais un seul sert à la fois : le premier si y = 1, le second si y = 0.")

hand(L, "Régulariser la régression logistique", "Passer de la probabilité à la cote",
     "La cote compare les chances de réussir aux chances d’échouer.",
     tbl(["p", "Cote = p / (1 − p)", "On dit"],
         [["0,5", "0,5 / 0,5 = 1", "1 contre 1"], ["0,75", "0,75 / 0,25 = 3", "3 contre 1"],
          ["0,9", "0,9 / 0,1 = 9", "9 contre 1"]], cls="c"),
     ["Un poids w = 0,7 multiplie la cote par " + t(r"e^{0,7} \approx 2") + " à chaque unité de plus.",
      "Avec p = 0,75, la cote est 3. Une heure de plus : la cote devient 3 × 2 = 6.",
      "Retour à la probabilité : " + t(r"p = \frac{6}{1 + 6} \approx 0,86") + "."],
     "une heure de plus fait passer p de 0,75 à 0,86 environ.",
     "Le poids multiplie la <b>cote</b>, pas la probabilité.")

hand(L, "Exercice 3 · La softmax à la main", "La softmax avec deux classes",
     "Deux scores : 2 pour « chat », 0 pour « chien ».", None,
     ["L’exponentielle de chaque score : " + t(r"e^2 \approx 7,39") + " et " + t(r"e^0 = 1") + ".",
      "Leur somme : 7,39 + 1 = 8,39.",
      "Chaque part : " + t(r"\frac{7,39}{8,39} \approx 0,88") + " et " + t(r"\frac{1}{8,39} \approx 0,12") + "."],
     "chat avec une probabilité de 0,88 ; le total fait bien 1.",
     "Softmax = exponentielle de chaque score, divisée par la somme. Avec deux classes, on retrouve la sigmoïde : σ(2) ≈ 0,88.")

# ---------------------------------------------------------------- 10 · KNN, arbres, SVM
K = "s09-aa-svm-knn-arbres"
intro(K,
      "Quatre façons de décider à quelle classe appartient un nouvel exemple. Aucune n’est la meilleure partout : "
      "il faut savoir ce que fait chacune.",
      [("KNN", "Demander l’avis des voisins les plus proches"),
       ("Arbre", "Poser des questions oui / non, comme au jeu « Qui est-ce ? »"),
       ("SVM", "Tracer la route la plus large possible entre deux groupes"),
       ("Forêt", "Faire voter beaucoup d’arbres différents")],
      [[t(r"d(a,b)"), "distance entre a et b", "À quel point deux exemples se ressemblent : petit = proches"],
       [t(r"\sqrt{x}"), "racine carrée de x", t(r"\sqrt{25} = 5") + ", car 5 × 5 = 25"],
       [t(r"p_k"), "p k", "La part de la classe k dans un groupe : 3 élèves sur 4 → 0,75"],
       [t(r"w \cdot x"), "w scalaire x", "On multiplie case par case, puis on additionne : " + t(r"w_1 x_1 + w_2 x_2")]])

hand(K, "Exercice 1 · KNN à la main", "Trois voisins qui votent",
     "Points sur une ligne : 1 (classe A), 2 (A), 4 (B), 7 (B). Nouveau point : 3,2.",
     tbl(["Point", "Classe", "Distance à 3,2", "Rang"],
         [["4", "B", "0,8", "1"], ["2", "A", "1,2", "2"], ["1", "A", "2,2", "3"], ["7", "B", "3,8", "4"]], cls="c"),
     ["On calcule la distance à chaque point, puis on trie.",
      "k = 1 : le plus proche est 4 → classe <b>B</b>.",
      "k = 3 : on garde 4, 2 et 1 → B, A, A → classe <b>A</b>, deux voix contre une.",
      "Avec deux coordonnées, seule la distance change : entre (1 ; 2) et (4 ; 6), "
      + t(r"\sqrt{(4-1)^2 + (6-2)^2} = \sqrt{9 + 16} = 5") + "."],
     "B avec un voisin, A avec trois voisins.",
     "Distances, tri, vote : c’est tout l’algorithme. Changer k peut changer la réponse.")

hand(K, "Exercice 2 · Choisir une question avec Gini", "Le Gini d’un panier de fruits",
     "Un panier : 5 pommes et 5 oranges. La question « est-il rouge ? » le coupe en deux : à gauche 4 pommes et 1 orange, "
     "à droite 1 pomme et 4 oranges.", None,
     ["Avant : " + t(r"\text{Gini} = 1 - (0,5^2 + 0,5^2) = 0,5") + ", le mélange maximal.",
      "À gauche : " + t(r"1 - (0,8^2 + 0,2^2) = 1 - 0,68 = 0,32") + ".",
      "À droite : 1 pomme et 4 oranges, le même calcul : 0,32.",
      "Moyenne pondérée par la taille : " + t(r"\frac{5}{10} \times 0,32 + \frac{5}{10} \times 0,32 = 0,32") + ".",
      "Gain : 0,5 − 0,32 = 0,18."],
     "la question fait gagner 0,18.",
     "Gini = 0 : panier pur. Une bonne question donne deux paniers plus purs que celui de départ.")

hand(K, "Exercice 3 · Marge et noyau", "De quel côté, et à quelle distance ?",
     "Frontière : " + t(r"f(x) = x_1 + x_2 - 4") + ". Deux points : (3 ; 3) et (1 ; 1).", None,
     ["(3 ; 3) : f = 3 + 3 − 4 = 2, positif → classe <b>+1</b>.",
      "(1 ; 1) : f = 1 + 1 − 4 = −2, négatif → classe <b>−1</b>.",
      "La distance à la frontière : " + t(r"\frac{|f(x)|}{\sqrt{w_1^2 + w_2^2}} = \frac{2}{\sqrt{1 + 1}} \approx 1,41")
      + " pour les deux points."],
     "les deux points sont à 1,41 de la frontière, un de chaque côté.",
     "Le signe donne la classe, la valeur donne la distance. Une frontière à égale distance des deux groupes a la plus "
     "grande marge.")

hand(K, "Exercice 4 · Une forêt à la main", "Cinq arbres qui votent",
     "Pour un nouvel élève, cinq arbres répondent : Réussi, Réussi, Échec, Réussi, Échec.", None,
     ["Réussi : 3 voix. Échec : 2 voix.", "La classe majoritaire l’emporte : <b>Réussi</b>.",
      "La part des voix sert de probabilité : 3 / 5 = 0,6."],
     "Réussi, avec une confiance de 60 %.",
     "Chaque arbre s’entraîne sur un tirage <b>avec remise</b>. Avec les élèves A, B, C, D, un tirage possible est "
     "B, B, D, A : B compte deux fois, C n’est pas vu.")

# ---------------------------------------------------------------- 11 · Bayes, ensembles
B = "classification-bayes-ensembles"
intro(B,
      "Deux idées. <b>Bayes</b> : partir de ce qu’on croyait avant, puis corriger avec ce qu’on observe. "
      "<b>Les ensembles</b> : plusieurs avis moyens valent mieux qu’un seul, à condition qu’ils ne fassent pas tous la même erreur.",
      [("Bayes naïf", "Compter les mots, multiplier les fréquences"),
       ("Bagging", "Des modèles séparés, puis un vote"),
       ("Boosting", "Chaque modèle corrige les fautes du précédent")],
      [[t(r"P(A \,|\, B)"), "probabilité de A sachant B", "La chance de A quand on sait déjà que B est vrai"],
       [t(r"\propto"), "proportionnel à", "Égal, à un même facteur près : assez pour comparer deux classes"],
       [t(r"\prod_j"), "produit sur j", "On <b>multiplie</b> tous les termes (Σ, lui, additionne)"],
       [t(r"\text{argmax}_y"), "argmax sur y", "La classe y qui donne le plus grand score"]])

hand(B, "Du théorème au classifieur", "Bayes avec deux boîtes de billes",
     "Boîte 1 : 3 rouges et 1 bleue. Boîte 2 : 1 rouge et 3 bleues. On choisit une boîte au hasard, on tire une bille : "
     "elle est <b>rouge</b>. De quelle boîte vient-elle ?", None,
     ["Boîte 1 et rouge : 0,5 × 3/4 = 0,375.", "Boîte 2 et rouge : 0,5 × 1/4 = 0,125.",
      "Rouge, toutes boîtes : 0,375 + 0,125 = 0,5.",
      t(r"P(\text{boîte 1} \,|\, \text{rouge}) = \frac{0,375}{0,5} = 0,75") + "."],
     "75 % de chances que ce soit la boîte 1 (au lieu de 50 % avant de voir la bille).",
     "Bayes = la part du scénario qui nous intéresse, divisée par le total des scénarios possibles.")

hand(B, "Exercice 1 · Bayes naïf à la main", "Va-t-on jouer dehors ?",
     "Sur 10 jours passés, on a joué 6 fois. Aujourd’hui il y a du soleil et du vent.",
     tbl(["", "Jours", "Avec soleil", "Avec vent"], [["On a joué", "6", "3 sur 6", "2 sur 6"],
                                                  ["On n’a pas joué", "4", "1 sur 4", "3 sur 4"]], cls="c"),
     ["Score de « jouer » : " + t(r"\frac{6}{10} \times \frac{3}{6} \times \frac{2}{6} = 0,1") + ".",
      "Score de « ne pas jouer » : " + t(r"\frac{4}{10} \times \frac{1}{4} \times \frac{3}{4} = 0,075") + ".",
      "Pour obtenir une probabilité, on divise par la somme : " + t(r"\frac{0,1}{0,1 + 0,075} \approx 0,57") + "."],
     "on joue, avec une probabilité de 0,57.",
     "Un score par classe : fréquence de la classe × fréquence de chaque observation dans cette classe. Le plus grand gagne.")

hand(B, "Bagging : le bootstrap", "Pourquoi trois avis valent mieux qu’un",
     "Trois modèles indépendants, chacun juste 7 fois sur 10. Le vote est juste si au moins deux ont raison.", None,
     ["Les trois ont raison : 0,7 × 0,7 × 0,7 = 0,343.",
      "Deux exactement ont raison : 0,7 × 0,7 × 0,3 = 0,147, et il y a 3 façons : 3 × 0,147 = 0,441.",
      "Au total : 0,343 + 0,441 = 0,784."],
     "le vote est juste 78 % du temps, contre 70 % pour un modèle seul.",
     "Ce gain disparaît si les modèles se trompent tous sur les mêmes exemples.")

hand(B, "Exercice 2 · Mettre à jour les poids", "Un tour d’AdaBoost sur quatre points",
     "Quatre points de poids 0,25. Le modèle se trompe sur un seul point.",
     tbl(["Point", "Avant", "Multiplié par", "Après", "Normalisé"],
         [["mal classé", "0,25", t(r"e^{\alpha} \approx 1,73"), "0,433", "0,5"],
          ["bien classé (× 3)", "0,25", t(r"e^{-\alpha} \approx 0,577"), "0,144", "0,167"]], cls="c"),
     ["L’erreur : ε = 0,25, le poids du point raté.",
      "La voix du modèle : " + t(r"\alpha = \frac{1}{2} \ln \left( \frac{0,75}{0,25} \right) = \frac{1}{2} \ln 3 \approx 0,55") + ".",
      "La somme des nouveaux poids : 0,433 + 3 × 0,144 ≈ 0,866. On divise chaque poids par cette somme."],
     "le point raté passe de 0,25 à 0,5 : il pèse autant que les trois autres réunis.",
     "Point raté → poids plus lourd. Le modèle suivant est obligé de s’en occuper.")

hand(B, "Bagging ou boosting ?", "Le gradient boosting sur trois points",
     "Trois valeurs à prédire : 2, 4 et 9. On avance avec η = 0,5.",
     tbl(["y", "Départ (moyenne)", "Résidu", "L’arbre prédit", "Nouvelle prédiction"],
         [["2", "5", "−3", "−2", "5 + 0,5 × (−2) = 4"], ["4", "5", "−1", "−2", "5 + 0,5 × (−2) = 4"],
          ["9", "5", "4", "4", "5 + 0,5 × 4 = 7"]], cls="c"),
     ["On part de la moyenne : (2 + 4 + 9) / 3 = 5.", "On calcule ce qui manque : vrai − prédit, soit −3, −1 et 4.",
      "Un petit arbre sépare les deux premiers points du troisième et prédit la moyenne de chaque groupe : −2 et 4.",
      "On ajoute la moitié de sa réponse. La somme des erreurs au carré passe de 9 + 1 + 16 = 26 à 4 + 0 + 4 = 8."],
     "les prédictions passent de 5, 5, 5 à 4, 4, 7.",
     "Chaque arbre apprend ce que les précédents ont manqué, puis on avance d’un petit pas η.")

# ---------------------------------------------------------------- 12 · Évaluation
V = "s11-evaluation-modeles"
intro(V,
      "Un modèle s’évalue comme un élève : sur un examen <b>jamais vu</b>. Et une seule note ne suffit pas. Pour un filet de "
      "pêche, on demande deux choses : a-t-il attrapé tous les poissons (<b>rappel</b>) ? Et n’a-t-il remonté que des "
      "poissons (<b>précision</b>) ?",
      [("Séparer", "Des données pour apprendre, d’autres pour juger"),
       ("Compter", "Les bonnes réponses et les deux sortes d’erreurs"),
       ("Répéter", "Plusieurs découpages : la validation croisée")],
      [["VP", "vrai positif", "Le modèle dit oui, et c’est vrai"], ["FP", "faux positif", "Le modèle dit oui, mais c’est faux : fausse alerte"],
       ["FN", "faux négatif", "Le modèle dit non, mais c’était oui : un cas raté"], ["VN", "vrai négatif", "Le modèle dit non, et c’est vrai"],
       [t(r"\sqrt{\text{MSE}}"), "racine de la MSE", "La RMSE : elle remet l’erreur dans l’unité de départ"]])

hand(V, "Exercice 2 · Calculer les métriques", "Trier dix fruits",
     "Dix fruits, dont 4 pommes. Le modèle annonce 5 pommes ; 3 en sont vraiment.",
     tbl(["", "Prédit pomme", "Prédit autre"], [["Vraie pomme", "VP = 3", "FN = 4 − 3 = 1"],
                                              ["Autre fruit", "FP = 5 − 3 = 2", "VN = 6 − 2 = 4"]], cls="c"),
     ["Exactitude : " + t(r"\frac{3 + 4}{10} = 0,7") + ", 7 réponses justes sur 10.",
      "Précision : " + t(r"\frac{3}{3 + 2} = 0,6") + ", parmi les 5 pommes annoncées, 3 sont vraies.",
      "Rappel : " + t(r"\frac{3}{3 + 1} = 0,75") + ", parmi les 4 vraies pommes, 3 sont trouvées.",
      "F1 : " + t(r"\frac{2 \times 3}{2 \times 3 + 2 + 1} = \frac{6}{9} \approx 0,67") + "."],
     "exactitude 0,7 ; précision 0,6 ; rappel 0,75 ; F1 0,67.",
     "Précision : on divise par ce que le modèle a <b>annoncé</b>. Rappel : on divise par ce qui <b>existe</b>.")

hand(V, "Exercice 3 · Effet du seuil", "Un même modèle, trois seuils",
     "Quatre exemples, avec leur score : 0,9 (oui) ; 0,6 (non) ; 0,4 (oui) ; 0,1 (non). Il y a donc 2 vrais « oui ».",
     tbl(["Seuil", "Prédits oui", "VP", "FP", "Précision", "Rappel"],
         [["0,8", "0,9", "1", "0", "1 / 1 = 100 %", "1 / 2 = 50 %"],
          ["0,5", "0,9 ; 0,6", "1", "1", "1 / 2 = 50 %", "1 / 2 = 50 %"],
          ["0,3", "0,9 ; 0,6 ; 0,4", "2", "1", "2 / 3 ≈ 67 %", "2 / 2 = 100 %"]], cls="c"),
     ["On prédit « oui » pour chaque score supérieur ou égal au seuil.",
      "Seuil haut : peu de « oui », presque tous justes, mais on en rate.",
      "Seuil bas : on trouve tous les « oui », avec une fausse alerte."],
     "le seuil 0,3 trouve tout ; le seuil 0,8 ne se trompe jamais quand il dit oui.",
     "Quand le seuil baisse, le rappel ne peut pas baisser. La précision, elle, baisse le plus souvent, mais pas toujours.")

hand(V, "Exercice 4 · MAE, MSE, RMSE", "Trois erreurs, trois mesures",
     "Valeurs vraies : 3, 5, 10. Prédictions : 4, 5, 7.",
     tbl(["y", "ŷ", "y − ŷ", "|y − ŷ|", "(y − ŷ)²"], [["3", "4", "−1", "1", "1"], ["5", "5", "0", "0", "0"],
                                                      ["10", "7", "3", "3", "9"]], cls="c"),
     ["MAE : " + t(r"\frac{1 + 0 + 3}{3} \approx 1,33") + ".", "MSE : " + t(r"\frac{1 + 0 + 9}{3} \approx 3,33") + ".",
      "RMSE : " + t(r"\sqrt{3,33} \approx 1,83") + "."],
     "MAE 1,33 ; MSE 3,33 ; RMSE 1,83.",
     "La RMSE dépasse la MAE dès que les erreurs sont inégales : le carré fait peser les plus grosses.")

hand(V, "Exercice 6 · Comparer deux modèles par validation croisée", "Une validation croisée à trois plis",
     "Six exemples numérotés de 1 à 6, trois plis de deux exemples.",
     tbl(["Tour", "On entraîne sur", "On teste sur", "Score"],
         [["1", "3, 4, 5, 6", "1, 2", "0,8"], ["2", "1, 2, 5, 6", "3, 4", "0,9"], ["3", "1, 2, 3, 4", "5, 6", "0,7"]], cls="c"),
     ["Chaque exemple sert une fois de test, et deux fois à l’entraînement.",
      "La moyenne : " + t(r"\frac{0,8 + 0,9 + 0,7}{3} = 0,8") + ".",
      "L’écart-type : " + t(r"\sqrt{\frac{0^2 + 0,1^2 + (-0,1)^2}{3}} \approx 0,08") + "."],
     "0,80 ± 0,08.",
     "On compare deux modèles sur la moyenne, et aussi sur la régularité : un petit écart-type rassure.")

# ---------------------------------------------------------------- 13 · Non supervisé (1)
N = "s10-aa-non-supervise"
intro(N,
      "Ici, personne ne donne la bonne réponse. On demande à la machine de <b>ranger</b> les données, comme on trie des "
      "vêtements mélangés sans étiquettes : par ressemblance.",
      [("k-means", "Faire k tas, chacun autour de son centre"), ("ACP", "Résumer beaucoup de colonnes en quelques-unes"),
       ("Anomalies", "Repérer ce qui ne ressemble à rien d’autre")],
      [["k", "k", "Le nombre de groupes, choisi par vous"],
       [t(r"c_1 , c_2"), "c 1, c 2", "Les centres des groupes : la moyenne de leurs points"],
       ["Inertie", "inertie", "La somme des distances au carré entre chaque point et son centre : petite = groupes serrés"],
       ["Q1, Q3", "premier et troisième quartiles", "Un quart des valeurs est sous Q1, un quart au-dessus de Q3"]])

hand(N, "Exercice 1 · k-means à la main", "k-means sur quatre nombres",
     "Quatre points : 1, 3, 8, 10. On veut k = 2 groupes. Centres de départ : 1 et 3.",
     tbl(["Tour", "Centres", "Groupe 1", "Groupe 2", "Nouveaux centres"],
         [["1", "1 et 3", "{1}", "{3, 8, 10}", "1 et 21 / 3 = 7"], ["2", "1 et 7", "{1, 3}", "{8, 10}", "2 et 9"],
          ["3", "2 et 9", "{1, 3}", "{8, 10}", "inchangés : fini"]], cls="c"),
     ["Chaque point rejoint le centre le plus proche.", "Chaque centre devient la moyenne de son groupe.",
      "Au tour 2, le point 3 change de groupe : il est à 2 du centre 1 et à 4 du centre 7."],
     "deux groupes, {1, 3} et {8, 10}, de centres 2 et 9.",
     "Affecter, recalculer, recommencer, jusqu’à ce que plus rien ne bouge.")

hand(N, "Exercice 2 · Inertie et coude", "L’inertie sur les mêmes quatre points",
     "Les points 1, 3, 8, 10. On compare un seul groupe et deux groupes.", None,
     ["k = 1, centre 5,5 : (−4,5)² + (−2,5)² + 2,5² + 4,5² = 20,25 + 6,25 + 6,25 + 20,25 = <b>53</b>.",
      "k = 2, centres 2 et 9 : 1 + 1 + 1 + 1 = <b>4</b>.",
      "k = 4, un groupe par point : <b>0</b>, mais on n’a plus rien regroupé."],
     "l’inertie chute de 53 à 4, puis presque plus rien à gagner : le coude est à k = 2.",
     "On ne cherche pas l’inertie la plus petite, mais l’endroit où elle cesse de chuter.")

hand(N, "La PCA avec scikit-learn", "Une ACP à la main, sur une matrice simple",
     "La matrice de covariance de deux variables est " + t(r"C = \mat{2 & 1 \\ 1 & 2}")
     + ". On propose deux directions : (1 ; 1) et (1 ; −1).", None,
     ["Direction (1 ; 1) : " + t(r"\mat{2 & 1 \\ 1 & 2} \mat{1 \\ 1} = \mat{3 \\ 3} = 3 \mat{1 \\ 1}")
      + ". Même direction, multipliée par <b>3</b>.",
      "Direction (1 ; −1) : " + t(r"\mat{2 & 1 \\ 1 & 2} \mat{1 \\ -1} = \mat{1 \\ -1}") + ". Multipliée par <b>1</b>.",
      "Ces facteurs, 3 et 1, sont les variances le long de chaque direction. Le total est 4.",
      "Part de la première : " + t(r"\frac{3}{4} = 75 \, %") + "."],
     "l’axe (1 ; 1) porte 75 % de la variance ; on garde celui-là en premier.",
     "Vecteur propre = une direction que la matrice ne fait qu’étirer. Valeur propre = de combien elle l’étire.")

hand(N, "Exercice 4 · Repérer les anomalies", "La règle de l’IQR sur sept valeurs",
     "Sept valeurs déjà triées : 4, 5, 5, 6, 7, 8, 20.", None,
     ["La médiane est la valeur du milieu : 6.",
      "Q1 est la médiane de la moitié basse (4, 5, 5) : 5. Q3 est celle de la moitié haute (7, 8, 20) : 8.",
      "IQR = Q3 − Q1 = 3, et 1,5 × 3 = 4,5.",
      "Les barrières : 5 − 4,5 = 0,5 et 8 + 4,5 = 12,5."],
     "20 dépasse 12,5 : c’est une anomalie. Les autres valeurs sont normales.",
     "Trier, trouver Q1 et Q3, calculer l’IQR, poser les deux barrières.")

hand(N, "Exercice 5 · Synthèse : silhouette et choix de méthode", "La silhouette d’un point",
     "Groupes {1, 3} et {8, 10}. On regarde le point 3.", None,
     ["a, la distance moyenne à son propre groupe : |3 − 1| = 2.",
      "b, la distance moyenne à l’autre groupe : (5 + 7) / 2 = 6.",
      t(r"s = \frac{b - a}{\max(a ; b)} = \frac{6 - 2}{6} \approx 0,67") + "."],
     "s ≈ 0,67 : le point 3 est bien placé.",
     "Près des siens (a petit) et loin des autres (b grand) : s se rapproche de 1.")

# ---------------------------------------------------------------- 14 · Non supervisé (2)
P = "non-supervise-representations"
intro(P,
      "k-means impose le nombre de groupes et des groupes ronds. Ce chapitre montre comment s’en libérer, puis comment "
      "<b>résumer</b> des données compliquées en quelques nombres faciles à comparer.",
      [("Hiérarchique", "Fusionner les plus proches, comme un arbre généalogique"),
       ("DBSCAN", "Suivre les zones où les points sont serrés"),
       ("Mélange", "Dire « 80 % groupe 1, 20 % groupe 2 »"),
       ("Auto-encodeur", "Résumer, puis reconstruire")],
      [[t(r"\varepsilon"), "epsilon", "DBSCAN : le rayon dans lequel on cherche des voisins"],
       [t(r"\cN(x \,;\, \mu , \sigma)"), "loi normale en x", "La hauteur de la courbe en cloche de centre μ et de largeur σ"],
       [t(r"r_{ik}"), "r i k", "La part du point i qui revient au groupe k, entre 0 et 1"],
       [t(r"\hat{x}"), "x chapeau", "La reconstruction de x : proche de x si le résumé est bon"],
       [t(r"\| x - \hat{x} \|^2"), "norme au carré", "La somme des écarts au carré, case par case"]])

hand(P, "Le critère de liaison", "Un dendrogramme sur quatre nombres",
     "Quatre points sur une ligne : 1, 2, 5, 10.",
     tbl(["Fusion", "Liaison simple (les plus proches)", "Liaison complète (les plus éloignés)"],
         [["{1} et {2}", "1", "1"], ["{1, 2} et {5}", "5 − 2 = 3", "5 − 1 = 4"],
          ["{1, 2, 5} et {10}", "10 − 5 = 5", "10 − 1 = 9"]], cls="c"),
     ["On fusionne d’abord les deux points les plus proches : 1 et 2.",
      "On recalcule les distances entre groupes, puis on fusionne de nouveau.",
      "La hauteur de chaque trait du dendrogramme est la distance de fusion."],
     "même ordre de fusion avec les deux liaisons, mais des hauteurs différentes.",
     "Couper l’arbre à la hauteur 4,5 (liaison simple) donne deux groupes : {1, 2, 5} et {10}.")

hand(P, "Exercice 1 · DBSCAN à la main", "Compter les voisins",
     "Points : 1 ; 1,5 ; 2 ; 6 ; 6,4 ; 10. Rayon ε = 1, et il faut au moins 3 points (le point lui-même compte).",
     tbl(["Point", "Voisins à 1 ou moins", "Nombre", "Statut"],
         [["1", "1 ; 1,5 ; 2", "3", "cœur"], ["1,5", "1 ; 1,5 ; 2", "3", "cœur"], ["2", "1 ; 1,5 ; 2", "3", "cœur"],
          ["6", "6 ; 6,4", "2", "bruit"], ["6,4", "6 ; 6,4", "2", "bruit"], ["10", "10", "1", "bruit"]], cls="c"),
     ["On compte les voisins de chaque point.", "3 ou plus : le point est un cœur, il ouvre ou agrandit un groupe.",
      "6 et 6,4 sont voisins, mais aucun des deux n’est un cœur : ils ne forment pas de groupe."],
     "un seul groupe, {1 ; 1,5 ; 2}, et trois points de bruit.",
     "Avec minPts = 2, les points 6 et 6,4 formeraient un second groupe : le réglage change le résultat.")

hand(P, "Exercice 2 · Une étape E", "L’étape M : des moyennes pondérées",
     "Trois points, avec leur part dans chaque groupe (l’étape E vient de les calculer).",
     tbl(["x", "Part du groupe 1", "Part du groupe 2"], [["1", "1", "0"], ["2", "0,8", "0,2"], ["6", "0", "1"]], cls="c"),
     ["La taille des groupes : " + t(r"N_1 = 1 + 0,8 + 0 = 1,8") + " et " + t(r"N_2 = 0 + 0,2 + 1 = 1,2") + ".",
      "Le centre 1 : " + t(r"\mu_1 = \frac{1 \times 1 + 0,8 \times 2}{1,8} = \frac{2,6}{1,8} \approx 1,44") + ".",
      "Le centre 2 : " + t(r"\mu_2 = \frac{0,2 \times 2 + 1 \times 6}{1,2} = \frac{6,4}{1,2} \approx 5,33") + ".",
      "Le poids du groupe 1 : " + t(r"\pi_1 = \frac{1,8}{3} = 0,6") + "."],
     "μ₁ ≈ 1,44 ; μ₂ ≈ 5,33 ; π₁ = 0,6 et π₂ = 0,4.",
     "C’est k-means, sauf qu’un point peut compter pour 0,8 dans un groupe et 0,2 dans l’autre.")

hand(P, "L’espace latent : à quoi sert-il ?", "L’erreur de reconstruction",
     "Un auto-encodeur reçoit x = (1 ; 2 ; 3) et rend x̂ = (1 ; 1,5 ; 3,5).", None,
     ["Les écarts, case par case : 0 ; 0,5 ; −0,5.", "Leurs carrés : 0 ; 0,25 ; 0,25.",
      t(r"\| x - \hat{x} \|^2 = 0 + 0,25 + 0,25 = 0,5") + "."],
     "l’erreur vaut 0,5 : la reconstruction est proche de l’original.",
     "Si un autre exemple donne une erreur de 12, il ne ressemble pas aux données apprises : c’est peut-être une anomalie.")

hand(P, "Exercice 3 · DTW à la main", "Une petite table DTW",
     "Deux séries : a = (0, 2) et b = (0, 0, 2). La même montée, un temps plus tard.",
     tbl(["", "b = 0", "b = 0", "b = 2"], [["a = 0", "0", "0 + 0 = 0", "2 + 0 = 2"],
                                          ["a = 2", "2 + 0 = 2", "2 + 0 = 2", "0 + 0 = <b>0</b>"]], cls="c"),
     ["Première case : |0 − 0| = 0.",
      "Chaque autre case : l’écart entre les deux valeurs, plus la <b>plus petite</b> des cases voisines déjà remplies "
      "(à gauche, au-dessus, en diagonale).",
      "La distance se lit dans la dernière case, en bas à droite."],
     "distance DTW = 0 : les deux séries ont exactement la même forme.",
     "DTW peut faire attendre une série : ici, le premier 0 de a est associé aux deux 0 de b.")

# ---------------------------------------------------------------- flat formulas and leftovers
_NEXT = "Apprentissage non supervisé (1) : k-means, ACP et détection d’anomalies."
_REPLACE = [
    ("vue en chapitre précédent", "vue au chapitre précédent"),
    # Operations research left the course: next chapter, teacher's notes, course map.
    ("Introduction à la recherche opérationnelle : modélisation et programmation linéaire (méthode graphique).", _NEXT),
    ("Annoncer le chapitre 12 : introduction à la recherche opérationnelle : modéliser un problème d’optimisation et le "
     "résoudre graphiquement par la programmation linéaire.", "Annoncer la suite : l’apprentissage non supervisé."),
    ("apprentissage automatique, puis recherche opérationnelle et synthèse.", "puis apprentissage automatique."),
    ('<div class="gl">RO · Synthèse</div>', '<div class="gl">Synthèse</div>'),
    # « Chapitre suivant »: the order of the chapters online.
    ("Apprentissage automatique (2) : k plus proches voisins, SVM, arbres de décision, forêts aléatoires.",
     "Régression approfondie : plusieurs variables, sur-apprentissage, Ridge et Lasso."),
    ("Apprentissage non supervisé : clustering, réduction de dimensionnalité, détection d’anomalies.",
     "Classification (3) : Bayes naïf et méthodes d’ensemble."),
    ("Évaluation des modèles : métriques, validation croisée, surapprentissage.",
     "Non supervisé (2) : clustering hiérarchique, DBSCAN, mélanges gaussiens et représentations."),
    # Raw markup shown as text.
    ("==w = Σ(x−x̄)(y−ȳ) / Σ(x−x̄)²== puis b = ȳ − w·x̄.",
     t(r"w = \frac{\sum (x - \bar{x})(y - \bar{y})}{\sum (x - \bar{x})^2}") + " puis " + t(r"b = \bar{y} - w\,\bar{x}") + "."),
]
# Content of flat .eq boxes -> LaTeX
_EQ = {
    "d(a, b) = √( (a<sub>1</sub> − b<sub>1</sub>)² + (a<sub>2</sub> − b<sub>2</sub>)² )":
        r"d(a,b) = \sqrt{(a_1 - b_1)^2 + (a_2 - b_2)^2}",
    "z = (x − moyenne) / écart-type": r"z = \frac{x - \text{moyenne}}{\text{écart-type}}",
    "Gini = 1 − Σ p<sub>k</sub>²        Entropie = − Σ p<sub>k</sub> · log<sub>2</sub> p<sub>k</sub>":
        r"\text{Gini} = 1 - \sum_k p_k^2 \quad \text{Entropie} = -\sum_k p_k \cdot {\log}_2 p_k",
    "minimiser  ½ ‖w‖²   sous les contraintes   y<sub>i</sub> (w · x<sub>i</sub> + b) ≥ 1":
        r"\text{minimiser } \frac{1}{2} \|w\|^2 \text{ avec } y_i (w \cdot x_i + b) \ge 1 \text{ pour tout } i",
    "Inertie = Σ (x − centre de son groupe)²": r"\text{Inertie} = \sum (x - \text{centre de son groupe})^2",
    "s = (b − a) / max(a, b)": r"s = \frac{b - a}{\max(a ; b)}",
    "Erreur = biais² + variance + bruit irréductible":
        r"\text{Erreur} = \text{biais}^2 + \text{variance} + \text{bruit irréductible}",
}


# Chapter numbers quoted in the reading pages (the slides keep the numbers of their own footer).
_NUMBERS = [
    ("Chapitres 8 à 9 : <b>supervisé</b>. Chapitre 10 : <b>non supervisé</b>.",
     "Chapitres 7 à 12 : <b>supervisé</b>. Chapitres 13 et 14 : <b>non supervisé</b>."),
    ("(chapitre 11)", "(chapitre 12)"),
    ("<th>Lecture</th><th>Chapitre 8</th>", "<th>Lecture</th><th>Chapitre 7</th>"),
]


def clean(s: str) -> str:
    """Applies to a slide deck (HTML) or to the html/notes of a reading block."""
    import re
    for a, b in _REPLACE:
        s = s.replace(a, b)

    # (…)² of the decks: the closing bracket only stretches when both are under the exponent.
    s = re.sub(r'<mo fence="true" stretchy="true">\(</mo>((?:(?!fence=|</math>).)*?)<msup><mo fence="true" stretchy="true">\)</mo>'
               r"<mn>2</mn></msup>",
               r'<msup><mrow><mo fence="true" stretchy="true">(</mo>\1<mo fence="true" stretchy="true">)</mo></mrow><mn>2</mn></msup>', s)
    # « y log p », not « ylogp ».
    thin = '<mspace width="0.17em"/>'
    log = '<mi mathvariant="normal">log</mi>'
    s = re.sub(f"(?<!{re.escape(thin)}){re.escape(log)}(?=<msub>)", thin + log + thin, s)
    s = re.sub(f"(?<!{re.escape(thin)}){re.escape(log)}(?=<mo)", thin + log, s)

    def flat(m):
        key = re.sub(r"[ \u00a0\u2002\u2003]+", " ", m.group(1)).strip()
        src = _FLAT.get(key)
        return eqm(src, "xs") if src else m.group(0)

    return re.sub(r'<div class="eq(?! m)[^"]*"[^>]*>(.*?)</div>', flat, s, flags=re.S)


_FLAT = {" ".join(k.split()): v for k, v in _EQ.items()}


def enrich(slug: str, blocks: list) -> list:
    """Blocks of a chapter, with « l'essentiel » inserted. Running it twice changes nothing."""
    from ia_slides import renumber
    out = [dict(b) for b in blocks if not b["id"].startswith(PREFIX)]
    for b in out:
        for k in ("html", "notes"):
            if b.get(k):
                b[k] = clean(b[k])
                for old, new in _NUMBERS:
                    b[k] = b[k].replace(old, new)
                b[k] = renumber(slug, b[k])
    used = set()
    for before, block in EXTRA.get(slug, []):
        if before is None:
            i = 1
        else:
            i = next((j for j, b in enumerate(out) if b["title"] == before), None)
            if i is None:
                raise SystemExit(f"{slug}: section introuvable : {before}")
            # A section that opens a part goes after the part's heading, never before it.
        if block["id"] in used:
            raise SystemExit(f"{slug}: titre en double : {block['title']}")
        used.add(block["id"])
        out.insert(i, block)
    return out


def main():
    from ia_slides import PILLS, slides
    from online_terms import online
    index = ROOT / "content" / "decks" / f"{COURSE}.json"
    course = json.loads(index.read_text(encoding="utf-8"))
    for s in course["sessions"]:
        f = ROOT / "content" / "decks" / COURSE / f"{s['slug']}.json"
        if s["slug"] in PILLS:
            src = ROOT / "content" / "authored" / COURSE / f"{s['slug']}.json"
            blocks = json.loads(online(src.read_text(encoding="utf-8")))["blocks"]
        else:
            blocks = json.loads(f.read_text(encoding="utf-8"))["blocks"]
            deck = ROOT / "public" / s["deck"].lstrip("/")
            old = deck.read_text(encoding="utf-8")
            new = clean(old)
            if new != old:
                deck.write_text(new, encoding="utf-8", newline="\n")
                print("diapositives mises à jour :", s["slug"])
        blocks = enrich(s["slug"], blocks)
        f.write_text(json.dumps({"blocks": blocks}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        if s["slug"] in EXTRA:
            s["deck"] = f"/cours/{COURSE}/{s['slug']}.html"
            s["slides"] = slides(course, s, blocks)
            s.pop("pdf", None)
        s["sections"] = sum(1 for b in blocks if b["kind"] != "chapter")
        s["questions"] = sum(1 for b in blocks if b["kind"] == "quiz")
        s["corrections"] = sum(1 for b in blocks if b.get("folded"))
        print(f"{s['slug']}: {s['sections']} sections, {len(EXTRA.get(s['slug'], []))} ajoutées, {s['slides']} diapositives")
    index.write_text(json.dumps(course, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
