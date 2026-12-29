"""ML pratique · 6 : mettre en service."""
from pk import *

S = Session("machine-learning-pratique", "c06-mise-en-service", "Mettre en service et surveiller",
            "Rendre un entraînement reproductible, servir des prédictions, détecter la dérive et mener un projet complet", part="Du modèle au service")

S.section("Le modèle entraîné est un début",
    boxes([("Entraîner", "données + code"), ("Enregistrer", "modèle versionné"), ("Servir", "API ou lot", GREEN), ("Surveiller", "données, score", AMBER), ("Réentraîner", "si nécessaire")], label="Cycle de vie d’un modèle")
    + goals(["rendre un entraînement reproductible ;", "choisir entre prédiction par lot et en temps réel ;", "servir un modèle avec une petite API ;", "détecter une dérive et décider quand réentraîner."]), tag="Animé")

S.chapter("Reproduire et enregistrer", "Retrouver exactement le modèle d’il y a six mois")
S.section("Ce qu’il faut garder",
    tbl(["Élément", "Pourquoi", "Comment"], [["Code", "mêmes transformations", "Git, un commit par modèle"], ["Données", "même entraînement", "copie datée ou empreinte du fichier"], ["Versions des bibliothèques", "résultats et chargement identiques", "requirements.txt avec versions fixées"], ["Graine aléatoire", "même tirage", "random_state"], ["Mesures et réglages", "comparer les essais", "un tableau, ou un outil comme MLflow"]])
    + demo('''
import hashlib, io, json
import joblib, sklearn
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
m = make_pipeline(StandardScaler(), LogisticRegression())
auc = cross_val_score(m, X, y, cv=5, scoring="roc_auc").mean()

fichier = io.BytesIO()                      # en vrai : "modeles/risque-2027-01.joblib"
joblib.dump(m.fit(X, y), fichier)
fiche = {"modele": "risque-2027-01", "auc_cv": round(float(auc), 3), "n": len(y),
         "donnees": hashlib.sha256(X.tobytes()).hexdigest()[:12], "sklearn": sklearn.__version__}
print(json.dumps(fiche, indent=1))

fichier.seek(0)
print("identique après rechargement :", (joblib.load(fichier).predict(X) == m.predict(X)).all())
''', "enregistrer.py", size="xs")
    + co("warn", "Sécurité", "Un fichier joblib ou pickle peut exécuter du code à l’ouverture. Ne chargez que des fichiers dont vous connaissez l’origine."))

S.chapter("Servir des prédictions", "Par lot chaque nuit, ou à la demande")
S.section("Deux modes de service",
    tbl(["", "Par lot", "En temps réel"], [["Exemple", "la liste des 500 clients à appeler", "la fraude au moment du paiement"], ["Délai", "minutes ou heures", "quelques dizaines de millisecondes"], ["Complexité", "un script planifié", "une API, de la supervision"], ["À choisir si", "la décision peut attendre", "la décision est immédiate"]])
    + co("key", "Commencer par lot", "C’est plus simple à construire, à vérifier et à corriger. Passez au temps réel seulement si la décision l’exige."))
S.section("Une petite API", code('''
from fastapi import FastAPI
from pydantic import BaseModel, Field
import joblib, pandas as pd

app = FastAPI()
modele = joblib.load("modeles/risque-2027-01.joblib")

class Client(BaseModel):
    anciennete: float = Field(ge=0)               # refuse une valeur négative
    facture: float | None = None
    formule: str

@app.post("/risque")
def risque(c: Client):
    p = modele.predict_proba(pd.DataFrame([c.model_dump()]))[0, 1]
    return {"risque": round(float(p), 3), "version": "risque-2027-01"}
''', "api.py") + ul(["Le <b>pipeline complet</b> est chargé : l’API reçoit les données brutes.", "Les entrées sont validées avant d’atteindre le modèle.", "La réponse contient la version, pour pouvoir expliquer une décision plus tard."])
    + co("tip", "Pour l’essayer", "<code class=\"i\">uvicorn api:app</code>, puis ouvrez <code class=\"i\">/docs</code> dans le navigateur. Cet extrait suppose un modèle enregistré avec ces trois colonnes."))

S.chapter("Surveiller", "Le monde change, le modèle non")
S.section("Trois sortes de dérive",
    tbl(["Dérive", "Ce qui change", "Exemple"], [["Des données", "la distribution de X", "de nouveaux clients plus jeunes"], ["De la relation", "le lien entre X et y", "une offre concurrente change les raisons de partir"], ["Technique", "la fabrication des données", "une colonne passe de dirhams à centimes"]])
    + co("key", "Dans quel ordre surveiller", ul(["Le service répond-il, et en combien de temps ?", "Les entrées ressemblent-elles à celles de l’entraînement ?", "Les prédictions ont-elles la même répartition ?", "Quand les vraies réponses arrivent : le score tient-il ?"])))
S.section("Mesurer une dérive : l’indice PSI",
    eqm(r"\text{PSI} = \sum_k (q_k - p_k) \ln \frac{q_k}{p_k}")
    + lead("p est la répartition de référence par tranches, q la répartition actuelle.")
    + demo('''
import numpy as np

def psi(ref, act, k=10):
    bornes = np.quantile(ref, np.linspace(0, 1, k + 1))[1:-1]
    p = np.bincount(np.searchsorted(bornes, ref), minlength=k) / len(ref)
    q = np.bincount(np.searchsorted(bornes, act), minlength=k) / len(act)
    p, q = np.clip(p, 1e-4, None), np.clip(q, 1e-4, None)
    return ((q - p) * np.log(q / p)).sum()

rng = np.random.default_rng(0)
ref = rng.normal(200, 50, 20_000)                    # factures à l'entraînement
print("même loi          :", psi(ref, rng.normal(200, 50, 5000)).round(3))
print("moyenne +10 DH    :", psi(ref, rng.normal(210, 50, 5000)).round(3))
print("moyenne +40 DH    :", psi(ref, rng.normal(240, 50, 5000)).round(3))
''', "psi.py")
    + co("def", "Repères courants", "Moins de 0,1 : stable. De 0,1 à 0,25 : à examiner. Plus de 0,25 : changement important. Ce sont des usages, pas des lois : fixez vos seuils sur votre historique.")
    + co("tip", "Le lien avec la théorie", "Le PSI est la somme des deux divergences KL, D(p‖q) + D(q‖p)."))
S.section("Réentraîner sans risque",
    steps_row([("En parallèle", "le nouveau modèle prédit sans agir"), ("Sur une partie", "5 % des cas, puis 20 %"), ("Partout", "si les mesures tiennent"), ("Retour arrière", "l’ancien reste prêt")])
    + co("warn", "La boucle de rétroaction", "Si l’on appelle les clients à risque, certains restent grâce à l’appel. Le modèle suivant apprendrait qu’ils n’étaient pas à risque. Gardez un petit groupe témoin sans intervention."))
S.section("La fiche du modèle",
    tbl(["Rubrique", "Exemple"], [["Usage prévu", "choisir les clients à appeler ; pas pour fixer un prix"], ["Données", "clients actifs de 2025 et 2026, sans les professionnels"], ["Performance", "précision parmi les 500 premiers, avec intervalle de confiance"], ["Par groupe", "résultats par région et par ancienneté"], ["Limites", "non testé sur les offres lancées après l’entraînement"], ["Contact", "la personne responsable et la date de révision"]])
    + co("tip", "Données personnelles", "Au Maroc, la loi 09-08 encadre leur traitement. Vérifiez la finalité, la durée de conservation et les formalités auprès de la CNDP avant la mise en service."))
S.vote("Que s’est-il passé ?", "Un lundi, la moyenne de « facture » est multipliée par 100 et les prédictions s’affolent. Quelle est l’hypothèse la plus probable ?", ["Les clients dépensent cent fois plus", "Un changement technique dans la source de données", "Le modèle a oublié", "Il faut un réseau de neurones"], "B", "Un saut exact et soudain indique un changement d’unité ou de format. Réentraîner serait une erreur : il faut corriger la source.")
S.exercise(1, "Calculer un PSI", "<p>Référence : 50 % et 50 % sur deux tranches. Aujourd’hui : 70 % et 30 %. Calculez le PSI.</p>", corr(["Tranche 1 : (0,7 − 0,5) ln(0,7 / 0,5) = 0,2 × 0,336 = 0,067", "Tranche 2 : (0,3 − 0,5) ln(0,3 / 0,5) = −0,2 × (−0,511) = 0,102"], "≈ 0,17 : à examiner"), 6)
S.exercise(2, "Un détecteur de dérive", "<p>Écrivez une fonction qui calcule le PSI entre une référence et des données récentes, avec dix tranches tirées des quantiles. Testez-la sur trois situations.</p>", demo('''
import numpy as np

def psi(reference, recent, tranches=10):
    bords = np.quantile(reference, np.linspace(0, 1, tranches + 1))
    bords[0], bords[-1] = -np.inf, np.inf
    p = np.histogram(reference, bords)[0] / len(reference)
    q = np.clip(np.histogram(recent, bords)[0] / len(recent), 1e-4, None)      # jamais log(0)
    return np.sum((q - p) * np.log(q / p))

rng = np.random.default_rng(0)
ref = rng.normal(100, 15, 10_000)
for nom, x in [("stable", rng.normal(100, 15, 3000)), ("moyenne +5", rng.normal(105, 15, 3000)),
               ("moyenne +15", rng.normal(115, 15, 3000)), ("stable, 50 lignes", rng.normal(100, 15, 50))]:
    print(f"{nom:18s} PSI = {psi(ref, x):.3f}")
''', "derive.py", size="sm")
    + co("key", "À retenir", "Avec 50 lignes seulement, le PSI est grand alors que rien n’a changé : c’est le bruit de l’échantillon. Fixez un nombre minimal de lignes avant d’envoyer une alerte."), 12)
S.exercise(3, "Projet : votre premier modèle complet", "<p>Choisissez un jeu de données public avec une cible claire. Livrez : la phrase du problème, une référence, un pipeline, une validation adaptée, un seuil justifié, une fiche du modèle et un plan de surveillance.</p>",
    tbl(["Critère", "Points", "Ce qui est attendu"], [["Problème et mesure", "4", "une décision, un moment, une mesure justifiée"], ["Données", "4", "pipeline, aucune fuite"], ["Validation", "4", "séparation adaptée, dispersion donnée"], ["Décision", "4", "seuil calculé, erreurs analysées"], ["Service", "4", "fiche, version, surveillance"]]) + co("tip", "Conseil", "Un modèle simple et bien justifié vaut mieux qu’un modèle complexe sans explication."))
S.section("L’essentiel", ul(["Code, données, versions, graine et mesures sont enregistrés ensemble.", "On sert le pipeline complet, avec sa version.", "On surveille les entrées, les sorties, puis le score.", "On déploie par étapes, avec un retour arrière prêt."]), tag="Résumé")

QUIZ = [
    ("Pourquoi enregistrer le pipeline entier plutôt que le modèle seul ?", ["Pour réduire la taille du fichier", "Pour appliquer en service exactement les mêmes transformations", "Pour pouvoir réentraîner le modèle sans les données d’origine", "Pour cacher les données"], 1, "Recoder la préparation à part crée des écarts entre entraînement et service."),
    ("La liste des clients à appeler est établie une fois par mois. Quel mode choisir ?", ["Une API en temps réel", "Une prédiction par lot planifiée", "Un réentraînement à chaque clic", "Un modèle dans le navigateur"], 1, "La décision est mensuelle : un script planifié suffit."),
    ("Les entrées n’ont pas changé, mais le score baisse. Quelle dérive soupçonner ?", ["Une dérive des données", "Une dérive de la relation entre X et y", "Une dérive des données d’entrée seulement", "Une fuite de données"], 1, "Les mêmes profils ne mènent plus au même résultat."),
    ("Pourquoi garder un groupe témoin sans intervention ?", ["Pour réduire les coûts", "Pour mesurer l’effet réel de l’action et garder des étiquettes non influencées", "Pour accélérer l’API", "Pour avoir un second jeu de test, plus grand que celui du départ"], 1, "Sans lui, on ne sait pas ce qui se serait passé sans l’intervention."),
    ("Quel est le risque d’ouvrir un fichier pickle inconnu ?", ["Il efface les données d’entraînement", "Il peut exécuter du code malveillant", "Il perd ses décimales", "Aucun"], 1, "Le format permet d’exécuter du code au chargement."),
]
