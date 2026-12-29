"""ML pratique · 1 : poser le problème."""
from pk import *

S = Session("machine-learning-pratique", "c01-poser-le-probleme", "Poser le problème et fixer une référence",
            "Transformer un besoin en problème d’apprentissage, choisir la cible et la mesure, puis battre une référence simple", part="Bien démarrer")

S.section("Un projet ne commence pas par un modèle",
    lead("Beaucoup de projets échouent avant la première ligne de code : la cible est floue, la mesure ne correspond pas au besoin, ou une règle simple suffisait.")
    + boxes([("Besoin", "quelle décision ?"), ("Cible", "que prédire, quand ?"), ("Mesure", "qu’est-ce qu’un succès ?", AMBER), ("Référence", "que fait-on déjà ?", GREEN)], label="Les quatre questions de départ")
    + goals(["formuler un besoin comme une classification, une régression ou un classement ;", "définir une cible connue au bon moment ;", "choisir une mesure liée au coût des erreurs ;", "construire une référence avant tout modèle."]), tag="Animé")

S.chapter("Du besoin à la cible", "Écrire en une phrase ce que le modèle prédit, pour qui et à quel moment")
S.section("Le cas suivi dans ce cours",
    qbox("Une entreprise de télécommunications perd des clients. Elle peut appeler 500 clients par mois pour leur proposer une offre. Qui appeler ?")
    + tbl(["Élément", "Réponse vague", "Réponse utilisable"], [["Unité", "les clients", "un client actif au 1ᵉʳ du mois"], ["Cible", "les départs", "résiliation dans les 60 jours suivants (oui ou non)"], ["Moment", "—", "le 1ᵉʳ du mois, avec les données déjà connues à cette date"], ["Action", "agir", "appeler les 500 clients au risque le plus élevé"]])
    + co("key", "La phrase à écrire", "« Le 1ᵉʳ de chaque mois, pour chaque client actif, prédire la probabilité de résiliation dans les 60 jours, afin de choisir 500 clients à appeler. »"))
S.section("Quel type de problème ?",
    tbl(["Question", "Type", "Sortie"], [["Ce client va-t-il partir ?", "classification binaire", "une probabilité"], ["Quel sera le montant de sa facture ?", "régression", "un nombre"], ["Quels produits montrer en premier ?", "classement", "un ordre"], ["Quels groupes de clients existent ?", "clustering", "des groupes, sans cible"]])
    + co("tip", "Quand se passer de machine learning", "Une règle connue et stable, très peu de données, ou aucune décision à prendre à partir de la prédiction : un tableau ou une règle fera mieux."))
S.section("Une cible peut être trompeuse",
    cols(co("warn", "Le substitut imparfait", "On veut mesurer la satisfaction, on n’a que les clics. Le modèle optimisera les clics, même s’ils viennent d’un titre trompeur."),
         co("warn", "L’étiquette incomplète", "Une fraude non détectée est notée « normale ». Le modèle apprend alors les fraudes <b>déjà connues</b>."))
    + co("key", "Trois questions à poser", ul(["Qui a produit l’étiquette, et comment ?", "Combien de temps faut-il pour la connaître ?", "Représente-t-elle vraiment ce que l’on veut améliorer ?"])))

S.chapter("Choisir la mesure", "Toutes les erreurs ne coûtent pas la même chose")
S.section("Relier la mesure au coût",
    tbl(["", "Prédit : part", "Prédit : reste"], [["Part vraiment", "80 (vrais positifs)", "20 (faux négatifs)"], ["Reste", "120 (faux positifs)", "780 (vrais négatifs)"]])
    + cols(stack(eqm(r"\text{précision} = \frac{80}{80 + 120} = 0,40"), eqm(r"\text{rappel} = \frac{80}{80 + 20} = 0,80")),
           co("ex", "En argent", "Un appel coûte 20 DH. Un départ évité rapporte 600 DH, et l’offre retient 30 % des clients appelés qui allaient partir. Gain : 80 × 0,30 × 600 − 200 × 20 = <b>10 400 DH</b>."))
    + co("warn", "Le piège de l’exactitude", "Ici, 10 % des clients partent. Prédire « reste » pour tout le monde donne 90 % d’exactitude et n’évite aucun départ."))
S.section("Un guide de choix",
    tbl(["Situation", "Mesure adaptée"], [["Classes équilibrées, coûts proches", "exactitude"], ["Événement rare à retrouver", "rappel à précision fixée, précision moyenne"], ["Capacité limitée (500 appels)", "précision parmi les 500 premiers"], ["La probabilité sert à un calcul", "entropie croisée ou score de Brier"], ["Régression, grandes erreurs graves", "RMSE"], ["Régression, valeurs extrêmes tolérées", "MAE"]])
    + co("tip", "Une mesure principale", "Choisissez-en une pour décider, et gardez les autres comme garde-fous : temps de réponse, équité entre groupes, coût."))

S.chapter("Construire une référence", "Le score que tout modèle doit dépasser")
S.section("Trois références, de la plus simple à la plus utile", steps_row([("Constante", "la classe la plus fréquente, ou la moyenne"), ("Règle métier", "« pas de connexion depuis 30 jours »"), ("Modèle linéaire", "quelques variables, une heure de travail")])
    + demo('''
from sklearn.datasets import make_classification
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score
from sklearn.model_selection import train_test_split

# 10 000 clients simulés, environ 10 % de départs
X, y = make_classification(n_samples=10_000, n_features=12, n_informative=5,
                           weights=[0.9], class_sep=0.8, random_state=0)
Xa, Xt, ya, yt = train_test_split(X, y, stratify=y, random_state=0)

for nom, m in [("constante", DummyClassifier(strategy="prior")),
               ("logistique", LogisticRegression())]:
    p = m.fit(Xa, ya).predict_proba(Xt)[:, 1]
    top = p.argsort(kind="stable")[::-1][:100]
    print(f"{nom:11s} exactitude {accuracy_score(yt, p > 0.5):.3f}"
          f"   précision moyenne {average_precision_score(yt, p):.3f}"
          f"   départs dans les 100 premiers {yt[top].sum()}")
''', "reference.py")
    + co("key", "Lecture", "L’exactitude change à peine, alors que la liste des 100 clients à appeler devient bien meilleure. La mesure choisie change la conclusion."))
S.vote("Le bon moment", "Pour prédire la résiliation au 1ᵉʳ mars, quelle variable est interdite ?", ["Le nombre d’appels en février", "L’ancienneté au 1ᵉʳ mars", "Le motif de résiliation enregistré par le service client", "Le type d’abonnement en février"], "C", "Le motif n’existe qu’après la résiliation. L’utiliser donnerait un score excellent en test et inutilisable en réalité.")
S.exercise(1, "Reformuler un besoin", "<p>« Nous voulons une IA pour réduire les absences aux rendez-vous d’une clinique. » Donnez l’unité, la cible, le moment de prédiction, l’action et la mesure.</p>",
    corr(["Unité : un rendez-vous. Cible : patient absent sans prévenir (oui ou non).", "Moment : 48 heures avant, avec les données connues à cette date.", "Action : appeler les patients les plus à risque, selon la capacité du secrétariat.", "Mesure : précision parmi les N appels possibles ; référence : appeler les patients déjà absents une fois."], "le modèle sert une action précise, avec une capacité connue"), 10)
S.exercise(2, "Est-ce rentable ?", "<p>Un modèle signale 50 machines ; 20 allaient vraiment tomber en panne. Une inspection coûte 300 DH et évite une panne de 2 000 DH. Quel est le gain ?</p>",
    corr(["Pannes évitées : 20 × 2 000 = 40 000 DH", "Inspections : 50 × 300 = 15 000 DH"], "25 000 DH, malgré une précision de seulement 40 %"), 5)
S.exercise(3, "Battre la référence", "<p>Sur les données <code>load_breast_cancer</code>, comparez la référence constante à une règle à une seule variable. Un modèle à 92 % d’exactitude est-il un bon résultat ?</p>", demo('''
from sklearn.datasets import load_breast_cancer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

X, y = load_breast_cancer(return_X_y=True, as_frame=True)
essais = {
    "constante": (DummyClassifier(), X),
    "un seul seuil": (DecisionTreeClassifier(max_depth=1, random_state=0), X[["worst perimeter"]]),
    "régression logistique": (make_pipeline(StandardScaler(), LogisticRegression()), X),
}
for nom, (modele, donnees) in essais.items():
    s = cross_val_score(modele, donnees, y, cv=5)
    print(f"{nom:22s} {s.mean():.3f}")
''', "references.py", size="sm")
    + co("key", "À retenir", "92 % semble excellent, mais une règle à un seul seuil s’en approche déjà. Sans référence, un score ne veut rien dire."), 12)
S.section("Projet · étape 1", project("Choisissez votre sujet : une table publique de 1 000 lignes au moins, avec une cible claire. Vous la suivrez jusqu’au dernier chapitre.", ['Écrivez la phrase : « prédire … pour … au moment de … ».', 'Chiffrez le coût d’une fausse alerte et celui d’un oubli.', 'Choisissez une mesure principale et justifiez-la.', 'Calculez la référence constante, puis une règle simple.'],
    "une personne qui ne connaît pas le machine learning comprend votre fiche d’une page."), tag="Projet")
S.section("L’essentiel", ul(["Une phrase : pour qui, quoi, quand, pour quelle décision.", "La cible doit être mesurable et fidèle au besoin.", "La mesure reflète le coût des erreurs.", "Sans référence, un score ne veut rien dire."]), tag="Résumé")

QUIZ = [
    ("Quelle est la première chose à définir dans un projet de machine learning ?", ["L’algorithme", "La décision que la prédiction doit aider à prendre", "La liste des algorithmes que l’on veut comparer", "Le langage de programmation"], 1, "La cible, la mesure et la référence découlent de cette décision."),
    ("2 % des transactions sont frauduleuses. Quelle exactitude obtient un modèle qui répond toujours « normale » ?", ["2 %", "50 %", "98 %", "100 %"], 2, "Il a raison sur 98 % des cas sans détecter une seule fraude."),
    ("L’équipe ne peut contrôler que 200 dossiers par semaine. Quelle mesure choisir ?", ["L’exactitude globale, calculée sur tous les dossiers", "La précision parmi les 200 dossiers les mieux classés", "Le nombre de variables", "La RMSE"], 1, "Seuls ces 200 dossiers seront vus : c’est là que le classement doit être bon."),
    ("Un modèle a 30 vrais positifs, 10 faux positifs et 20 faux négatifs. Quel est son rappel ?", ["0,75", "0,60", "0,50", "0,30"], 1, "30 / (30 + 20) = 0,60. La précision vaut 30 / 40 = 0,75."),
    ("À quoi sert un modèle de référence ?", ["À fournir un premier score que l’on publie à la place du jeu de test", "À savoir si un modèle plus complexe apporte vraiment quelque chose", "À augmenter les données", "À calculer le gradient"], 1, "Un score se juge par comparaison avec une solution simple."),
]
