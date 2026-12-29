"""Projet full-stack · 6 : soutenance et portfolio."""
from fk import *

S = Session("projet-full-stack", "c06-soutenance-et-portfolio", "Montrer, expliquer, continuer",
            "Une démonstration, un dépôt lisible, des réponses solides et la suite", part="Exploiter")

S.section("Dix minutes pour six mois",
    lead("Un jury, un client ou un recruteur ne lira pas vos quinze mille lignes. Il verra une démonstration, un README, et la façon dont vous parlez de vos erreurs. Préparez les trois.")
    + goals(["construire une démonstration sans surprise ;", "rendre un dépôt compréhensible en deux minutes ;", "défendre un choix ;", "choisir quoi apprendre ensuite."]))

S.chapter("La démonstration", "Une histoire, pas un menu")
S.section("Dix minutes", tbl(["Minute", "On montre"], [["0 – 1", "Driss, son problème, ce qu’il faisait avant"], ["1 – 4", "Driss publie un vase au téléphone ; Sara l’achète"], ["4 – 5", "deux personnes veulent la dernière pièce : une seule l’obtient"], ["5 – 7", "l’architecture, en un schéma ; une décision difficile"], ["7 – 9", "les mesures : charge, tests, une panne et son compte rendu"], ["9 – 10", "ce qui manque, ce que vous feriez autrement"]]) + co("warn", "Le réseau de la salle", "Données d’essai prêtes et remises à zéro par une commande, version de secours sur votre machine, courte vidéo en dernier recours. Répétez trois fois à voix haute."))
S.section("Remettre à zéro", shell("""
set -e
node graine.js > avant.txt && node graine.js > apres.txt
cmp avant.txt apres.txt && echo "données identiques à chaque répétition"
head -3 apres.txt
""", "demo.sh", files={"graine.js": 'let g = 42; const h = () => (g = (g * 1103515245 + 12345) % 2147483648) / 2147483648;\nconst noms = ["Vase", "Tapis", "Bol", "Lampe"], villes = ["Safi", "Fès", "Salé"];\nfor (let i = 1; i <= 20; i++) console.log(i, noms[Math.floor(h() * 4)], "de", villes[Math.floor(h() * 3)], Math.round(h() * 900 + 30), "MAD");\n'}))

S.chapter("Le dépôt", "Votre meilleure lettre")
S.section("Un README qui répond", fichier("""
# Souqly : vendre son artisanat depuis un téléphone

[Essayer](https://…)  ·  compte d'essai : demo@… / voir la page  ·  [Vidéo, 2 min](…)

![Le catalogue sur téléphone](docs/catalogue.webp)

## Ce que ça fait
Publier une pièce en 30 s · acheter sans compte · ne jamais vendre deux fois la dernière

## Comment c'est fait
Schéma · Next.js, Spring Boot, PostgreSQL · décisions : docs/decisions/

## Mesures
120 commandes/s avant attente · LCP 1,9 s au p75 · 84 tests, 3 min de CI        (vos vrais chiffres)

## Lancer
docker compose up        puis http://localhost:3000

## Limites connues
Un seul entrepôt · pas de paiement par carte · arabe relu à 60 %
""", "README.md", size="xs", lang="text") + co("key", "Les limites rassurent", "Les dire montre que vous les voyez. Les cacher laisse le lecteur les découvrir."))
S.section("Avant de rendre public", corr(["Chercher les secrets dans <b>tout</b> l’historique ; une clé trouvée est changée, pas seulement effacée.", "Aucune vraie donnée de client, même dans les images.", "Licence et sources des photos, polices et bibliothèques.", "Installation essayée par quelqu’un d’autre, sur une machine neuve.", "Aide d’une IA ou d’un camarade : la dire. Vous devez pouvoir expliquer chaque ligne."]))

S.chapter("Les questions", "Répondre sans réciter")
S.section("Celles qui reviennent", tbl(["Question", "Ce que l’on cherche à savoir"], [["« Que se passe-t-il si deux clients achètent la dernière pièce ? »", "transactions, concurrence"], ["« Pourquoi pas des microservices ? »", "savoir choisir simple"], ["« Comment savez-vous que ça marche ? »", "tests, mesures"], ["« Racontez une erreur. »", "honnêteté, apprentissage"], ["« Et avec cent fois plus de clients ? »", "où est le coude, quoi changer d’abord"], ["« Que fait un attaquant ? »", "droits, entrées, secrets"]]) + co("tip", "La forme d’une bonne réponse", "Contexte, choix, raison, <b>prix payé</b>. « Nous étions deux, donc un seul serveur. Prix : une panne arrête tout. À trois équipes, je séparerais les paiements. »"))
S.section("« Je ne sais pas »", ul(["« Je ne l’ai pas mesuré. Voici comment je le ferais. »", "« Je connais le principe, pas la pratique. »", "Jamais : inventer. Une réponse fausse coûte toutes les bonnes."]))

S.chapter("Et après", "Continuer à progresser")
S.section("Choisir une direction", tbl(["Si vous aimez…", "Creusez", "Un premier pas"], [["les interfaces", "accessibilité, animation, performance", "corriger un défaut dans une bibliothèque ouverte"], ["les données", "PostgreSQL en profondeur, flux", "lire un plan d’exécution chaque semaine"], ["la fiabilité", "Kubernetes, observabilité", "exploiter un petit service pour de vrais gens"], ["la sécurité", "OWASP, essais d’intrusion", "s’exercer sur des sites prévus pour cela"], ["les produits", "entretiens, mesure d’usage", "aider un commerce de votre quartier"], ["l’IA", "évaluation, recherche, agents", "le parcours IA de ce site"]]) + co("info", "Suivre sans se noyer", "Un nouvel outil chaque semaine ne fait pas progresser. HTTP, SQL, le navigateur, les tests et l’écoute des gens changent lentement : c’est là que votre temps rapporte."))

S.vote("Que montrer d’abord ?", "Votre démonstration commence.", ["La liste des bibliothèques", "Une personne et son problème, puis la solution en action", "Le fichier de configuration", "Le formulaire de connexion"], "B", "Le public comprend alors pourquoi chaque choix technique existe.")
S.exercise(1, "Défendre un choix", "<p>Rédigez en cinq phrases votre décision entre chemin A et chemin B, prix payé compris.</p>", corr(["Contexte : taille de l’équipe, délai, clients prévus.", "Choix, en une phrase.", "Deux raisons, dont une mesurée.", "Ce que l’on perd.", "Le signe qui ferait changer d’avis."]), 10)
S.exercise(2, "Le chiffre fragile", "<p>« Notre site supporte un million d’utilisateurs. » Que demandera un bon jury ? Reformulez.</p>", corr(["Un million par jour, par mois, en même temps ?", "Mesuré comment, sur quelle machine, avec quelles données ?", "Mieux : « 120 commandes par seconde sur deux serveurs, avec 50 000 produits ; ensuite, la base attend »."]), 6)
S.exercise(3, "Relire un camarade", "<p>Donnez-vous dix minutes sur le dépôt d’un autre. Que regarder ?</p>", corr(["Ai-je compris le but en une minute ?", "Démarre-t-il du premier coup ?", "Le code le plus risqué a-t-il des tests ?", "Les droits sont-ils vérifiés au serveur ?", "Dire une force, une question, une amélioration."]), 10)
S.section("Projet · livrable final", project("Présentez Souqly.", ["Préparez la démonstration, avec données remises à zéro.", "Terminez README, schémas et décisions.", "Faites-vous poser les six questions par un camarade.", "Montrez le site à un vrai artisan, et écoutez."],
    "une personne qui ne code pas explique à votre place à quoi sert Souqly."), tag="Projet")
S.section("Grille d’évaluation", tbl(["Critère", "Poids", "Excellent"], [["Besoin", "15 %", "entretiens, version 1 justifiée"], ["Interface", "20 %", "claire, rapide, accessible, au téléphone"], ["Serveur et données", "25 %", "règles justes sous la concurrence, droits essayés"], ["Livraison", "15 %", "automatique, réversible, surveillée"], ["Qualité", "15 %", "tests utiles, code lisible, décisions écrites"], ["Présentation", "10 %", "honnête, préparée, limites dites"]]))
S.section("L’essentiel", ul(["Raconter une personne avant une architecture.", "Un dépôt se comprend en deux minutes.", "Tout choix a un prix : dites-le.", "Le métier s’apprend en servant de vrais utilisateurs."]), tag="Résumé")

QUIZ = [
    ("Par quoi commence une bonne démonstration ?", ["Les versions des outils", "Une personne et son problème", "Le schéma de la base", "Les excuses"], 1, "Le reste prend alors son sens."),
    ("Que faire d’une clé secrète trouvée dans l’historique ?", ["Effacer le fichier", "La changer, puis nettoyer", "La cacher dans une image", "Rien, si elle est ancienne"], 1, "Elle a peut-être déjà été copiée."),
    ("Pourquoi écrire les limites connues ?", ["Pour que personne ne pose de question", "Pour montrer que vous les maîtrisez", "Pour allonger le texte", "Pour éviter les tests"], 1, "Le lecteur vous fait davantage confiance."),
    ("Que manque-t-il à « nous avons choisi PostgreSQL car c’est le meilleur » ?", ["Une liste de tous ses avantages", "Le contexte et le prix payé", "La version", "Une citation"], 1, "Un choix n’est bon que dans une situation."),
    ("Que répondre à une question dont on ignore la réponse ?", ["Inventer avec assurance", "Le dire, et expliquer comment on chercherait", "Changer de sujet", "Répondre à une question voisine que l’on connaît"], 1, "La méthode compte autant que le savoir."),
    ("Pourquoi des données d’essai fixes ?", ["Pour gagner de la place", "Pour répéter la même démonstration sans surprise", "Pour cacher des défauts", "Pour montrer au jury des chiffres plus favorables"], 1, "Chaque répétition ressemble au jour J."),
]
