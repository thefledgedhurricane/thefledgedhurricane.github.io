"""Maths · 7 : estimation et maximum de vraisemblance."""
import math

from pk import *

S = Session("mathematiques-pour-ia", "c07-estimation-vraisemblance", "Estimation et maximum de vraisemblance",
            "Passer d’un échantillon à une conclusion : estimation, biais, intervalle de confiance et vraisemblance, l’origine des fonctions de coût",
            part="Probabilités et information")

S.section("Apprendre, c’est estimer",
    boxes([("Population", "loi inconnue", STEEL), ("Échantillon", "données observées"), ("Estimation", "paramètres du modèle", GREEN)], h=130, label="De la population à l’estimation")
    + goals(["distinguer un paramètre et son estimation ;", "calculer un intervalle de confiance simple ;", "écrire une vraisemblance et la maximiser ;", "expliquer d’où viennent l’erreur quadratique et l’entropie croisée."]), tag="Animé")

S.chapter("Estimer à partir d’un échantillon", "Une estimation change quand l’échantillon change")
S.section("Moyenne, variance, biais",
    cols(eqm(r"\bar{x} = \frac{1}{n} \sum_i x_i"), eqm(r"s^2 = \frac{1}{n - 1} \sum_i (x_i - \bar{x})^2"))
    + co("def", "Biais et variance d’un estimateur", "Le <b>biais</b> est l’écart entre la moyenne des estimations et la vraie valeur. La <b>variance</b> dit combien l’estimation bouge d’un échantillon à l’autre.")
    + co("ex", "Pourquoi n − 1 ?", "Les écarts sont mesurés autour de x̄, calculée sur les mêmes données. Ils sont donc un peu trop petits ; diviser par n − 1 corrige ce biais.")
    + co("warn", "Dans le code", "<code class=\"i\">np.var</code> divise par n, <code class=\"i\">pandas</code> divise par n − 1. Précisez <code class=\"i\">ddof=1</code> dans NumPy pour obtenir s²."))
S.section("L’intervalle de confiance",
    eqm(r"\bar{x} \pm 1,96 \, \frac{s}{\sqrt{n}}")
    + co("ex", "Exactitude d’un modèle", "Un modèle réussit 180 exemples sur 200, soit 0,90. L’erreur type vaut √(0,9 × 0,1 / 200) ≈ 0,021. L’intervalle à 95 % est environ <b>[0,86 ; 0,94]</b>.")
    + tbl(["Taille du jeu de test", "Marge pour une exactitude de 0,90"], [["100", "± 0,059"], ["400", "± 0,029"], ["10 000", "± 0,006"]])
    + co("key", "Conséquence", "Pour diviser la marge par 2, il faut 4 fois plus d’exemples. Un écart de 1 point mesuré sur 100 exemples ne prouve rien.")
    + co("warn", "La bonne lecture", "Le niveau de 95 % décrit la <b>méthode</b> : si l’on répétait l’expérience, environ 95 % des intervalles construits ainsi contiendraient la vraie valeur."))

S.chapter("Le maximum de vraisemblance", "Choisir les paramètres qui rendent les données les plus plausibles")
v = Plot(0, 1, 0, .0025, w=440, h=300, label="Vraisemblance d’une pièce")
Lk = lambda t: t ** 7 * (1 - t) ** 3
v.axes([0, .25, .5, .7, 1], [], "θ, probabilité de pile", "L(θ)").fn(Lk, NAVY, 3)
v.dots([(.5, Lk(.5))], AMBER, 7, step=1).text(.47, Lk(.5) + .00012, "θ = 0,5", anchor="end", fill=AMBER, step=1)
v.dots([(.7, Lk(.7))], GREEN, 8, step=2).line([(.7, 0), (.7, Lk(.7))], GREEN, 1.6, dash="4 4", step=2).text(.68, .00242, "maximum en 0,7", fill=GREEN, anchor="middle", step=2)
S.section("Une pièce lancée dix fois",
    cols(stack(v.svg(), caption("On observe 7 piles et 3 faces. Chaque θ donne une probabilité différente à cette observation.")),
         stack(eqm(r"L(\theta) = \theta^7 (1 - \theta)^3"),
               corr(["On prend le logarithme : ℓ(θ) = 7 ln θ + 3 ln(1 − θ)", "On dérive : 7/θ − 3/(1 − θ) = 0", "7(1 − θ) = 3θ, donc 7 = 10θ"], "θ̂ = 0,7, la proportion observée"))), tag="Animé")
S.section("Pourquoi le logarithme",
    lead("Pour des exemples indépendants, la vraisemblance est un produit de nombres souvent plus petits que 1.")
    + eqm(r"\ln \prod_i P(x_i|\theta) = \sum_i \ln P(x_i|\theta)")
    + cols(co("key", "Trois avantages", ul(["un produit devient une somme, plus simple à dériver ;", "on évite les nombres trop petits pour l’ordinateur ;", "le maximum reste au même endroit, car ln est croissant."])),
           co("def", "Le coût habituel", "Les bibliothèques <b>minimisent</b> : on utilise l’opposé, la <b>log-vraisemblance négative</b>.")))
S.section("D’où viennent les fonctions de coût",
    tbl(["Hypothèse sur la cible", "Log-vraisemblance négative", "Coût obtenu"], [
        ["ŷ plus un bruit normal de variance constante", tex(r"\frac{1}{2 \sigma^2} \sum_i (y_i - \hat{y}_i)^2 + \text{cste}"), "erreur quadratique"],
        ["Bernoulli de probabilité p", tex(r"-\sum_i [y_i \ln p_i + (1 - y_i) \ln(1 - p_i)]"), "entropie croisée binaire"]])
    + co("key", "Le point à retenir", "L’erreur quadratique et l’entropie croisée ne sont pas des recettes arbitraires. Chacune correspond à une hypothèse sur la façon dont les données sont produites.")
    + co("tip", "Et la régularisation ?", "Ajouter un a priori normal centré sur les poids revient à ajouter une pénalité L2 : c’est la régression Ridge, vue comme un maximum a posteriori."))
S.section("Vérifier par le calcul", demo('''
import numpy as np

# 1. La pièce : on essaie toutes les valeurs de theta
theta = np.linspace(0.01, 0.99, 99)
log_l = 7 * np.log(theta) + 3 * np.log(1 - theta)
print("theta du maximum :", round(theta[log_l.argmax()], 2))

# 2. Pourquoi le logarithme : 2000 lancers
rng = np.random.default_rng(1)
p = np.full(2000, 0.5)
print("produit direct   :", np.prod(p))
print("somme des logs   :", round(np.log(p).sum(), 1))

# 3. Biais de la variance sur de petits échantillons (vraie valeur : 4)
ech = rng.normal(0, 2, size=(100_000, 5))
print("division par n   :", round(ech.var(axis=1).mean(), 2))
print("division par n-1 :", round(ech.var(axis=1, ddof=1).mean(), 2))
''', "vraisemblance.py") + co("warn", "Le produit vaut 0", "0,5²⁰⁰⁰ est trop petit pour un nombre flottant. La somme des logarithmes, elle, reste exploitable."))

S.vote("Comparer deux modèles", "Sur 100 exemples de test, le modèle A obtient 0,91 et le modèle B 0,89. Que conclure ?", ["A est meilleur, c’est prouvé", "L’écart est plus petit que l’incertitude : il faut plus de données", "B est meilleur sur de nouvelles données", "Les deux modèles sont identiques"], "B",
       "Avec 100 exemples, la marge est d’environ 0,06 pour chacun. On ne peut ni départager les modèles, ni conclure qu’ils se valent.")
S.exercise(1, "Intervalle de confiance", "<p>Un temps de réponse a une moyenne de 120 ms et un écart-type de 30 ms sur 225 mesures. Donnez l’intervalle à 95 % de la moyenne.</p>", corr(["Erreur type : 30 / √225 = 30 / 15 = 2 ms", "Marge : 1,96 × 2 ≈ 3,9 ms"], "[116,1 ; 123,9] ms"), 5)
S.exercise(2, "Maximum de vraisemblance", "<p>Des durées entre deux pannes suivent la loi exponentielle de densité λe<sup>−λx</sup>. On observe 2, 4 et 6 jours. Estimez λ.</p>",
    corr(["ℓ(λ) = 3 ln λ − λ(2 + 4 + 6) = 3 ln λ − 12λ", "ℓ′(λ) = 3/λ − 12 = 0"], "λ̂ = 0,25, l’inverse de la durée moyenne (4 jours)"), 8)
S.exercise(3, "L’incertitude par rééchantillonnage", "<p>Vous avez mesuré 12 temps de réponse. Estimez un intervalle de confiance à 95 % pour la médiane : retirez 12 valeurs avec remise, calculez la médiane, recommencez 10 000 fois.</p>", demo('''
import numpy as np

temps = np.array([92, 98, 101, 105, 110, 112, 118, 121, 130, 142, 180, 310])
rng = np.random.default_rng(0)
tirages = rng.choice(temps, size=(10_000, len(temps)), replace=True)

for nom, f in [("moyenne", np.mean), ("médiane", np.median)]:
    bas, haut = np.percentile(f(tirages, axis=1), [2.5, 97.5])
    print(f"{nom} : {f(temps):.1f}   intervalle à 95 % : [{bas:.1f} ; {haut:.1f}]")
''', "bootstrap.py", size="sm")
    + co("key", "À retenir", "Cette méthode, le <i>bootstrap</i>, marche pour presque toute mesure, même sans formule. Une seule valeur extrême, 310, élargit beaucoup l’intervalle de la moyenne ; la médiane y résiste mieux."), 12)
S.section("Projet · étape 7", project("Mesurez l’incertitude de vos résultats.", ['Écrivez <code>bootstrap(donnees, statistique, n)</code>.', 'Appliquez-la à l’exactitude d’un modèle sur 200 exemples de test.', 'Comparez avec la formule de l’intervalle de confiance.', 'Refaites l’essai avec 2 000 exemples.'],
    "les deux méthodes donnent presque le même intervalle, et vous savez combien d’exemples il faut pour le diviser par deux."), tag="Projet")
S.section("L’essentiel", ul(["Une estimation est toujours accompagnée d’une incertitude.", "La marge diminue comme 1/√n.", "Le maximum de vraisemblance choisit les paramètres qui rendent les données les plus plausibles.", "Bruit normal : erreur quadratique. Bernoulli : entropie croisée."]), tag="Résumé")

QUIZ = [
    ("Pour diviser par 3 la largeur d’un intervalle de confiance, il faut multiplier la taille de l’échantillon par…", ["3", "6", "9", "27"], 2, "La marge est proportionnelle à 1/√n : il faut n multiplié par 3² = 9."),
    ("On observe 12 succès sur 40 essais. Quelle est l’estimation du maximum de vraisemblance ?", ["0,12", "0,30", "0,40", "0,50"], 1, "Pour une loi de Bernoulli, c’est la proportion observée : 12 / 40."),
    ("Pourquoi maximise-t-on le logarithme de la vraisemblance ?", ["Pour que le maximum soit atteint plus près de la moyenne", "Pour changer un produit en somme et éviter les nombres minuscules", "Pour rendre les probabilités négatives", "Pour supprimer le biais"], 1, "Le logarithme est croissant : le maximum reste au même endroit."),
    ("Quelle hypothèse conduit à l’erreur quadratique ?", ["Un bruit uniforme entre 0 et 1", "Un bruit normal de variance constante", "Des variables indépendantes", "Des classes équilibrées"], 1, "La log-vraisemblance d’une loi normale contient le carré de l’écart à la moyenne."),
    ("Pourquoi divise-t-on par n − 1 dans la variance d’un échantillon ?", ["Pour retirer le premier exemple", "Pour corriger le biais dû à l’usage de la moyenne de l’échantillon", "Pour réduire la variance", "Pour ne pas compter la valeur la plus éloignée de la moyenne"], 1, "Les écarts à x̄ sont en moyenne trop petits ; n − 1 compense."),
]
