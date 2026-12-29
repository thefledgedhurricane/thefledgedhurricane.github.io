"""Maths · 6 : probabilités et théorème de Bayes."""
import math

from pk import *

S = Session("mathematiques-pour-ia", "c06-probabilites-bayes", "Probabilités, variables aléatoires et Bayes",
            "Raisonner avec l’incertitude : probabilités conditionnelles, théorème de Bayes, espérance, variance et lois usuelles",
            part="Probabilités et information")

S.section("Pourquoi un modèle parle en probabilités",
    lead("Un bon filtre ne dit pas seulement « spam ». Il dit « spam à 97 % ». Cette nuance permet de décider, de trier et de reconnaître ses doutes.")
    + goals(["calculer des probabilités conditionnelles ;", "appliquer le théorème de Bayes sans se laisser piéger par les événements rares ;", "calculer une espérance et une variance ;", "choisir une loi : Bernoulli, binomiale, normale."]))

S.chapter("Conditionner et inverser", "Mettre à jour une croyance avec une observation")
S.section("La probabilité conditionnelle",
    tbl(["", "Contient « gratuit »", "Ne le contient pas", "Total"], [["Spam", "60", "40", "100"], ["Normal", "20", "380", "400"], ["Total", "80", "420", "500"]])
    + eqm(r"P(A|B) = \frac{P(A \text{ et } B)}{P(B)}")
    + cols(co("ex", "P(« gratuit » | spam)", "60 / 100 = <b>0,60</b> : on regarde la ligne des spams."), co("ex", "P(spam | « gratuit »)", "60 / 80 = <b>0,75</b> : on regarde la colonne du mot."))
    + co("warn", "Deux questions différentes", "P(A|B) et P(B|A) ne sont pas égales. Les confondre est l’erreur la plus fréquente en probabilités.")
    + co("def", "Indépendance", "A et B sont indépendants si P(A|B) = P(A) : connaître B n’apprend rien sur A."))
S.section("Le théorème de Bayes",
    eqm(r"P(H|D) = \frac{P(D|H) \, P(H)}{P(D)}")
    + tbl(["Terme", "Nom", "Sens"], [["P(H)", "a priori", "ce que l’on croit avant l’observation"], ["P(D|H)", "vraisemblance", "la probabilité de l’observation si H est vraie"], ["P(H|D)", "a posteriori", "la croyance mise à jour"]]))
S.section("Le test médical qui surprend",
    qbox("Une maladie touche 1 personne sur 100. Un test détecte 90 % des malades et se trompe sur 5 % des personnes saines. Votre test est positif. Quel est le risque réel ?")
    + corr(["Imaginons 10 000 personnes : 100 malades et 9 900 saines.", "Malades positifs : 90 % de 100 = 90.", "Saines positives : 5 % de 9 900 = 495.", "Parmi les 90 + 495 = 585 positifs, 90 sont malades."], "90 / 585 ≈ 15 %")
    + co("key", "L’oubli de la fréquence de base", "La maladie est rare : les faux positifs, pris dans un grand groupe sain, sont plus nombreux que les vrais. Un détecteur de fraude rencontre exactement ce problème."), tag="Exécution pas à pas")

S.chapter("Variables aléatoires", "Résumer le hasard avec quelques nombres")
S.section("Espérance et variance",
    cols(stack(eqm(r"\E[X] = \sum_x x \, P(X = x)"), eqm(r"\text{Var}(X) = \E[(X - \mu)^2] = \E[X^2] - \mu^2")),
         stack(co("def", "Espérance μ", "La moyenne que l’on approche en répétant l’expérience un grand nombre de fois."), co("def", "Variance et écart-type", "La dispersion autour de μ. L’écart-type σ est la racine de la variance : il a l’unité de X.")))
    + co("ex", "Un dé équilibré", "E[X] = (1 + 2 + 3 + 4 + 5 + 6) / 6 = 3,5. E[X²] = 91 / 6 ≈ 15,17. Variance ≈ 15,17 − 12,25 = <b>2,92</b>, écart-type ≈ <b>1,71</b>.")
    + co("tip", "Règles de calcul", "E[aX + b] = a E[X] + b et Var(aX + b) = a² Var(X). C’est ce qui justifie la standardisation z = (x − μ) / σ, de moyenne 0 et de variance 1."))

n = Plot(-4, 4, 0, .45, w=520, h=280, label="Loi normale")
pdf = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
n.axes(range(-4, 5), [0, .2, .4], "écarts-types autour de la moyenne")
for i, (k, c) in enumerate([(1, NAVY), (2, STEEL), (3, AMBER)], 1):
    xs = [-k + 2 * k * j / 80 for j in range(81)]
    d = "M" + "L".join(f"{n.sx(x):.1f},{n.sy(y):.1f}" for x, y in [(-k, 0)] + [(x, pdf(x)) for x in xs] + [(k, 0)]) + "Z"
    n.raw(f'<path d="{d}" fill="{c}" opacity="0.22"/>', step=i)
    n.text(2.1, .43 - .045 * i, f"±{k}σ : {['68', '95', '99,7'][k - 1]} %", fill=c, step=i, weight=600)
n.fn(pdf, INK, 2.4)
S.section("Les lois à connaître",
    tbl(["Loi", "Modélise", "Espérance", "Variance"], [["Bernoulli(p)", "un clic ou non", "p", "p(1 − p)"], ["Binomiale(n ; p)", "le nombre de clics sur n visites", "np", "np(1 − p)"], ["Normale(μ ; σ²)", "une mesure, un bruit", "μ", "σ²"]]))
S.section("La loi normale",
    n.svg() + caption("Loi normale : environ 95 % des valeurs sont à moins de deux écarts-types de la moyenne.")
    + co("key", "Théorème central limite", "La moyenne de nombreuses mesures indépendantes suit à peu près une loi normale, même si chaque mesure n’est pas normale (la variance doit être finie)."), tag="Animé")

S.chapter("Vérifier par la simulation", "Compter au lieu de calculer")
S.section("Le test médical, simulé", demo('''
import numpy as np

rng = np.random.default_rng(0)
N = 1_000_000
malade = rng.random(N) < 0.01
positif = np.where(malade, rng.random(N) < 0.90, rng.random(N) < 0.05)

print("P(positif)          :", round(positif.mean(), 4))
print("P(malade | positif) :", round(malade[positif].mean(), 3))
print("valeur de Bayes     :", round(0.9 * 0.01 / (0.9 * 0.01 + 0.05 * 0.99), 3))

des = rng.integers(1, 7, N)
print("dé : moyenne", round(des.mean(), 2), " variance", round(des.var(), 2))
''', "simulation.py") + co("tip", "Un réflexe utile", "Quand un calcul de probabilité vous surprend, simulez-le en quelques lignes."))

S.vote("Un détecteur de fraude", "0,1 % des paiements sont frauduleux. Un modèle détecte 99 % des fraudes et signale à tort 1 % des paiements normaux. Parmi les paiements signalés, quelle part est frauduleuse ?",
       ["Environ 99 %", "Environ 50 %", "Environ 9 %", "Environ 0,1 %"], "C", "Sur 100 000 paiements : 99 fraudes signalées et environ 999 faux signalements. 99 / 1 098 ≈ 9 %.")
S.exercise(1, "Espérance d’un jeu", "<p>Un jeu coûte 5 DH. On gagne 20 DH avec une probabilité de 0,2, sinon rien. Quel est le gain moyen par partie ?</p>", corr(["Recette moyenne : 0,2 × 20 = 4 DH", "Moins le prix : 4 − 5 = −1 DH"], "une perte moyenne de 1 DH par partie"), 5)
S.exercise(2, "Bayes sur deux usines", "<p>L’usine A produit 70 % des pièces, avec 2 % de défauts ; l’usine B 30 %, avec 6 % de défauts. Une pièce est défectueuse. Quelle est la probabilité qu’elle vienne de B ?</p>",
    corr(["P(défaut) = 0,7 × 0,02 + 0,3 × 0,06 = 0,014 + 0,018 = 0,032", "P(B | défaut) = 0,018 / 0,032"], "0,5625, soit environ 56 %"), 8)
S.exercise(3, "Un filtre de messages", "<p>D’après des messages déjà triés, « gratuit » apparaît dans 40 % des spams et 2 % des autres, « réunion » dans 3 % et 25 %. Un message sur cinq est un spam. En supposant les mots indépendants, calculez la probabilité de spam selon les mots présents.</p>", demo('''
P_SPAM = 0.2
MOTS = {"gratuit": (0.40, 0.02), "réunion": (0.03, 0.25)}    # (chez les spams, chez les autres)

def proba_spam(presents):
    spam, autre = P_SPAM, 1 - P_SPAM
    for mot, (ps, pa) in MOTS.items():
        spam *= ps if mot in presents else 1 - ps
        autre *= pa if mot in presents else 1 - pa
    return spam / (spam + autre)

for m in [[], ["gratuit"], ["réunion"], ["gratuit", "réunion"]]:
    print(f"{proba_spam(m):.3f}  {m}")
''', "spam.py", size="sm")
    + co("key", "À retenir", "C’est la classification naïve bayésienne. « Naïve », car les mots ne sont pas vraiment indépendants. L’absence d’un mot est aussi une information : elle entre dans le calcul."), 12)
S.section("Projet · étape 6", project("Donnez des probabilités à votre boîte à outils.", ['Écrivez <code>bayes(prior, vraisemblances)</code>, pour deux classes ou plus.', 'Vérifiez le test médical du chapitre par une simulation d’un million de personnes.', 'Refaites le calcul avec des logarithmes, pour 1 000 mots : que se passe-t-il sans eux ?'],
    "calcul et simulation s’accordent, et votre version avec logarithmes ne rend jamais 0/0."), tag="Projet")
S.section("L’essentiel", ul(["P(A|B) n’est pas P(B|A).", "Bayes combine la vraisemblance et la fréquence de base.", "L’espérance donne le centre, la variance la dispersion.", "La loi normale apparaît quand on fait la moyenne de nombreux effets."]), tag="Résumé")

QUIZ = [
    ("Sur 200 e-mails, 50 sont des spams et 30 de ces spams contiennent un lien. Que vaut P(lien | spam) ?", ["0,15", "0,25", "0,60", "0,30"], 2, "On se limite aux 50 spams : 30 / 50 = 0,60."),
    ("Pourquoi un test fiable peut-il donner surtout de faux positifs ?", ["Parce que le test est mal programmé", "Parce que l’événement recherché est rare", "Parce que la variance est nulle", "Parce que P(A|B) = P(B|A)"], 1, "Un petit taux d’erreur appliqué à un très grand groupe produit beaucoup de fausses alertes."),
    ("X vaut 0 ou 10 avec la même probabilité. Que valent l’espérance et l’écart-type ?", ["5 et 5", "5 et 25", "10 et 5", "0 et 10"], 0, "La moyenne est 5 et les deux valeurs sont à distance 5 ; la variance vaut 25."),
    ("Dans une loi normale, quelle part des valeurs est à moins de deux écarts-types de la moyenne ?", ["50 %", "68 %", "95 %", "100 %"], 2, "Environ 95 % ; à un écart-type, environ 68 %."),
    ("Que devient la variance si l’on multiplie une variable par 3 ?", ["Elle ne change pas", "Elle est multipliée par 3", "Elle est multipliée par 9", "Elle est divisée par 3"], 2, "Var(aX) = a² Var(X)."),
]
