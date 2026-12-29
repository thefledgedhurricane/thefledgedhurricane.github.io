"""Maths · 8 : théorie de l’information."""
import math

from pk import *

S = Session("mathematiques-pour-ia", "c08-entropie-information", "Entropie, entropie croisée et divergence KL",
            "Mesurer la surprise et l’incertitude, puis comparer deux distributions : la base des coûts de classification et des modèles de langage",
            part="Probabilités et information")

S.section("Mesurer la surprise",
    lead("« Il a plu à Tanger en janvier » surprend peu. « Il a neigé à Agadir en juillet » surprend beaucoup. La théorie de l’information transforme cette intuition en nombre.")
    + goals(["calculer l’information d’un événement et l’entropie d’une loi ;", "calculer une entropie croisée et l’utiliser comme coût ;", "interpréter la divergence KL ;", "relier l’entropie aux arbres de décision et à la perplexité."]))

S.chapter("L’entropie", "La surprise moyenne")
i_ = Plot(0, 1, 0, 6, w=420, h=280, label="Information selon la probabilité")
i_.axes([0, .25, .5, 1], range(0, 7, 2), "probabilité p", "bits").fn(lambda p: -math.log2(max(p, 1e-9)), NAVY, 3, lo=.01)
for k, (p_, t) in enumerate([(1, "certain : 0 bit"), (.5, "1 chance sur 2 : 1 bit"), (.125, "1 chance sur 8 : 3 bits")], 1):
    i_.dots([(p_, -math.log2(p_))], RED, 7, step=k).text(min(p_ + .03, .98), -math.log2(p_) + .55, t, fill=RED, anchor="end" if p_ == 1 else "start", step=k)
S.section("L’information d’un événement",
    cols(stack(i_.svg(), caption("Plus un événement est rare, plus il apporte d’information.")),
         stack(eqm(r"I(x) = -\text{log}_2 P(x)"), co("def", "Le bit", "L’information d’un choix entre deux possibilités également probables."),
               co("tip", "Bits ou nats", "Avec le logarithme naturel, on compte en nats. Les bibliothèques de deep learning utilisent ln. 1 bit = ln 2 ≈ 0,693 nat."))), tag="Animé")
H = lambda p: 0 if p in (0, 1) else -p * math.log2(p) - (1 - p) * math.log2(1 - p)
e_ = Plot(0, 1, 0, 1.1, w=420, h=280, label="Entropie d’une pièce")
e_.axes([0, .1, .5, .9, 1], [0, .5, 1], "probabilité de pile", "entropie (bits)").fn(H, NAVY, 3).dots([(.5, 1)], GREEN, 7).dots([(.9, H(.9))], AMBER, 7).text(.86, H(.9) + .1, "0,47", fill=AMBER, anchor="end")
S.section("L’entropie d’une distribution",
    cols(stack(e_.svg(), caption("L’incertitude est maximale quand la pièce est équilibrée.")),
         stack(eqm(r"H(P) = -\sum_x P(x) \, \text{log}_2 P(x)"),
               co("ex", "Pièce truquée à 90 %", "H = −0,9 log₂ 0,9 − 0,1 log₂ 0,1 ≈ 0,137 + 0,332 = <b>0,469 bit</b>."),
               co("key", "Lecture", "C’est le nombre moyen minimal de bits par symbole pour coder une suite de tirages, et une mesure d’incertitude."))))
S.section("Une application : les arbres de décision",
    lead("Un arbre peut choisir la question qui réduit le plus l’entropie des classes : c’est le <b>gain d’information</b>.")
    + corr(["Au départ : 4 « oui » et 4 « non ». Entropie = 1 bit.", "La question « Fait-il beau ? » sépare en deux groupes de 4 : (3 oui, 1 non) et (1 oui, 3 non).", "Entropie de chaque groupe : −0,75 log₂ 0,75 − 0,25 log₂ 0,25 ≈ 0,811.", "Moyenne après la question : 0,811."], "gain d’information ≈ 1 − 0,811 = 0,189 bit"), tag="Exécution pas à pas")

S.chapter("Comparer deux distributions", "La vérité d’un côté, le modèle de l’autre")
S.section("L’entropie croisée",
    eqm(r"H(P; Q) = -\sum_x P(x) \ln Q(x)")
    + lead("P est la vérité, Q la prédiction. Quand la bonne classe est connue avec certitude, il ne reste qu’un terme : <b>−ln de la probabilité donnée à la bonne classe</b>.")
    + tbl(["Probabilité donnée à la bonne classe", "Coût −ln p", "Commentaire"], [["0,99", "0,010", "sûr et juste"], ["0,70", "0,357", "juste, mais prudent"], ["0,33", "1,109", "au hasard entre trois classes"], ["0,01", "4,605", "sûr et faux : très puni"]], steps=[1, 2, 3, 4])
    + co("key", "Le coût des classifieurs", "Minimiser l’entropie croisée revient à maximiser la vraisemblance, vue au chapitre précédent."), tag="Animé")
S.section("La divergence de Kullback-Leibler",
    eqm(r"D(P \, \| \, Q) = \sum_x P(x) \ln \frac{P(x)}{Q(x)} = H(P; Q) - H(P)")
    + cols(co("def", "Interprétation", "Le surcoût payé quand on utilise Q alors que la réalité suit P. Elle est toujours positive ou nulle, et nulle seulement si P = Q."),
           co("warn", "Pas une distance", "D(P‖Q) et D(Q‖P) sont en général différentes. Et si Q donne 0 à un événement possible, la divergence est infinie."))
    + co("tip", "Où on la retrouve", "Auto-encodeurs variationnels, distillation de modèles, t-SNE et suivi de la dérive des données en production."))
S.section("La perplexité d’un modèle de langage",
    eqm(r"\text{perplexité} = e^{H} \quad \text{avec } H \text{ l’entropie croisée moyenne par token}")
    + co("ex", "Lecture", "Une entropie croisée de 3 nats donne une perplexité de e³ ≈ <b>20</b> : le modèle hésite en moyenne comme s’il choisissait entre 20 tokens équiprobables.")
    + demo('''
import numpy as np

def entropie(p):
    p = np.asarray(p); p = p[p > 0]
    return -(p * np.log2(p)).sum()

def kl(p, q):
    p, q = np.asarray(p), np.asarray(q)
    return (p * np.log(p / q)).sum()

print("pièce équilibrée :", entropie([0.5, 0.5]), "bit")
print("pièce truquée    :", round(entropie([0.9, 0.1]), 3), "bit")

P, Q = [0.7, 0.2, 0.1], [0.4, 0.4, 0.2]
print("KL(P||Q) =", round(kl(P, Q), 3), "  KL(Q||P) =", round(kl(Q, P), 3))

p_bon_token = np.array([0.5, 0.1, 0.25, 0.05])      # probabilités données aux bons tokens
ce = -np.log(p_bon_token).mean()
print("entropie croisée :", round(ce, 3), "  perplexité :", round(np.exp(ce), 2))
''', "information.py"))

S.vote("Le coût le plus élevé", "La bonne classe est « chat ». Quelle prédiction a la plus grande entropie croisée ?", ["chat 0,60 ; chien 0,40", "chat 0,34 ; chien 0,33 ; lapin 0,33", "chat 0,05 ; chien 0,95", "chat 0,95 ; chien 0,05"], "C", "Le coût dépend de la probabilité donnée au chat : −ln 0,05 ≈ 3,0. Se tromper avec assurance coûte cher.")
S.exercise(1, "Entropie d’un dé à quatre faces", "<p>Calculez l’entropie en bits d’un dé équilibré à quatre faces, puis celle de la loi (0,5 ; 0,25 ; 0,125 ; 0,125).</p>", corr(["Dé équilibré : log₂ 4 = 2 bits", "Seconde loi : 0,5×1 + 0,25×2 + 0,125×3 + 0,125×3 = 0,5 + 0,5 + 0,75"], "2 bits et 1,75 bit : la seconde loi est plus prévisible"), 6)
S.exercise(2, "Coût d’un lot", "<p>Un classifieur donne aux bonnes classes les probabilités 0,8 ; 0,5 ; 0,1. Calculez l’entropie croisée moyenne en nats.</p>", corr(["−ln 0,8 ≈ 0,223 ; −ln 0,5 ≈ 0,693 ; −ln 0,1 ≈ 2,303", "Somme ≈ 3,219, divisée par 3"], "≈ 1,073 ; le troisième exemple porte plus de 70 % du coût"), 6)
S.exercise(3, "Mesurer le hasard d’un texte", "<p>Calculez l’entropie des lettres d’une phrase. Puis calculez l’entropie d’une lettre quand on connaît la précédente. Laquelle est la plus petite ?</p>", demo('''
from collections import Counter
from math import log2

texte = "le chat dort sur le tapis et le chien dort sur le tapis du salon " * 3
entropie = lambda c: -sum(n / c.total() * log2(n / c.total()) for n in c.values())

lettres, paires = Counter(texte), Counter(zip(texte, texte[1:]))
H1 = entropie(lettres)
H2 = entropie(paires) - entropie(Counter(texte[:-1]))      # H(suivante | précédente)
print(f"une lettre seule            : {H1:.2f} bits, perplexité {2**H1:.1f}")
print(f"en connaissant la précédente : {H2:.2f} bits, perplexité {2**H2:.1f}")
''', "texte.py", size="sm")
    + co("key", "À retenir", "Le contexte réduit la surprise. Un modèle de langage pousse cette idée très loin : il regarde des milliers de tokens avant de prédire le suivant. Notre texte est court et répété ; un vrai texte serait moins prévisible."), 12)
S.section("Projet · dernière étape", project("Tout votre code se réunit : entraînez une régression logistique, sans bibliothèque d’apprentissage.", ['Écrivez <code>entropie_croisee(y, p)</code> et son gradient.', 'Vérifiez ce gradient avec <code>gradient_numerique</code>.', 'Entraînez avec <code>descente</code> sur <code>load_breast_cancer</code>, après avoir centré et réduit chaque colonne.', 'Donnez l’exactitude sur un jeu de test, avec son intervalle <code>bootstrap</code>.'],
    "votre exactitude égale celle de <code>LogisticRegression</code>, à un ou deux points près, et vous savez expliquer chaque ligne."), tag="Projet")
S.section("L’essentiel", ul(["L’information d’un événement est −log de sa probabilité.", "L’entropie est la surprise moyenne, maximale pour une loi uniforme.", "L’entropie croisée punit fort les erreurs faites avec assurance.", "KL = entropie croisée − entropie ; elle n’est pas symétrique."]), tag="Résumé")

QUIZ = [
    ("Combien de bits d’information apporte un événement de probabilité 1/16 ?", ["2", "4", "8", "16"], 1, "−log₂(1/16) = 4."),
    ("Quelle distribution sur 4 issues a la plus grande entropie ?", ["(1 ; 0 ; 0 ; 0)", "(0,7 ; 0,1 ; 0,1 ; 0,1)", "(0,25 ; 0,25 ; 0,25 ; 0,25)", "(0,5 ; 0,5 ; 0 ; 0)"], 2, "L’entropie est maximale quand toutes les issues sont également probables."),
    ("La bonne classe reçoit une probabilité de 0,5. Quel est le coût en nats ?", ["0,5", "0,693", "1", "2"], 1, "−ln 0,5 = ln 2 ≈ 0,693."),
    ("Quelle affirmation sur la divergence KL est juste ?", ["Elle donne la même valeur dans les deux sens", "Elle peut être négative", "Elle est nulle seulement si les deux lois sont égales", "Elle vaut toujours moins de 1"], 2, "Elle est positive ou nulle, non symétrique et peut être infinie."),
    ("Un modèle de langage a une perplexité de 50. Comment l’interpréter ?", ["Il trouve le bon token une fois sur 50 au plus", "Il hésite en moyenne comme entre 50 tokens équiprobables", "Il connaît 50 mots", "Son entropie croisée vaut 50"], 1, "La perplexité est l’exponentielle de l’entropie croisée moyenne ; plus elle est basse, mieux c’est."),
]
