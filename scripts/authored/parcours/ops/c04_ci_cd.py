"""DevOps · 4 : CI/CD avec GitHub Actions."""
from sk import *

S = Session("devops-cloud", "c04-integration-et-livraison-continues", "Livrer dix fois par jour, sans peur",
            "GitHub Actions, environnements, livraison progressive et retour en arrière", part="Livrer")

S.section("La livraison du vendredi soir",
    lead("Trois semaines de travail livrées d’un coup, à la main, par la seule personne qui connaît les étapes. Quand cela casse, quarante changements sont suspects. Livrer souvent rend chaque livraison petite, donc banale.")
    + boxes([("Pull request", "vérifier"), ("Image", "construire une fois"), ("Recette", "essayer"), ("Production", "peu à peu"), ("Mesurer", "garder ou revenir", GREEN)], label="D’une pull request à la production")
    + goals(["écrire un flux rapide et sûr ;", "livrer la même image partout ;", "faire passer peu à peu les clients ;", "revenir en arrière en deux minutes."]))

S.chapter("Vérifier", "Vite, sinon personne n’attend")
S.section("Un flux complet", fichier("""
name: verifier
on:
  pull_request:
  push: { branches: [main] }
permissions: { contents: read }                         # le moins possible
concurrency: { group: "${{ github.workflow }}-${{ github.ref }}", cancel-in-progress: true }

jobs:
  qualite:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    strategy:
      fail-fast: false
      matrix: { tache: [lint, typecheck, test, build] }
    services:
      base:
        image: postgres:17-alpine
        env: { POSTGRES_PASSWORD: ci }
        ports: ["5432:5432"]
        options: --health-cmd pg_isready --health-interval 2s --health-retries 15
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-node@v5
        with: { node-version: 24, cache: npm }
      - run: npm ci
      - run: npm run ${{ matrix.tache }}
        env: { DATABASE_URL: "postgres://postgres:ci@localhost:5432/postgres" }
""", ".github/workflows/verifier.yml") + tbl(["Ligne", "Effet"], [["<code>concurrency</code>", "un nouveau commit annule la vérification précédente"], ["<code>matrix</code>", "quatre tâches en même temps"], ["<code>timeout-minutes</code>", "une tâche bloquée ne tourne pas six heures"], ["<code>cache</code>", "les paquets déjà téléchargés sont gardés"]]))
S.section("Gagner du temps", js("""
const taches = { lint: 40, types: 50, tests: 180, build: 90 }, installer = 30;
const suite = installer + Object.values(taches).reduce((a, b) => a + b);
const parallele = installer + Math.max(...Object.values(taches));
const testsEnTrois = installer + Math.max(...Object.values({ ...taches, tests: taches.tests / 3 }));
console.log({ suite, parallele, testsEnTrois });
""", "duree.js") + co("key", "Moins de dix minutes", "Au-delà, on change de sujet, puis on empile les pull requests. La plus longue tâche fixe la durée : c’est elle qu’il faut découper."))
S.section("La sécurité du flux", tbl(["Risque", "Protection"], [["une action externe modifiée", "la fixer par son empreinte : <code>uses: org/action@&lt;sha&gt;</code>"], ["un titre de pull request contenant une commande", "passer la valeur par <code>env</code>, jamais directement dans <code>run</code>"], ["une clé du cloud gardée des années", "OIDC : une identité de quelques minutes, sans secret"], ["<code>pull_request_target</code> avec le code d’un inconnu", "ne jamais l’exécuter avec vos secrets"]]) + shell("""
TITRE='Corrige $(echo MACHINE-PRISE)'
echo "--- collé dans la commande"; bash -c "echo Titre : $TITRE"
echo "--- passé par une variable";  TITRE="$TITRE" bash -c 'echo "Titre : $TITRE"'
""", "injection.sh"))

S.chapter("Livrer", "Construire une fois, promouvoir")
S.section("La même image, partout", fichier("""
jobs:
  image:
    if: github.ref == 'refs/heads/main'
    permissions: { contents: read, packages: write }
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: docker/login-action@v3
        with: { registry: ghcr.io, username: "${{ github.actor }}", password: "${{ secrets.GITHUB_TOKEN }}" }
      - uses: docker/build-push-action@v6
        with: { push: true, tags: "ghcr.io/souqly/api:sha-${{ github.sha }}", cache-from: "type=gha", cache-to: "type=gha,mode=max" }

  recette:    { needs: image,   uses: ./.github/workflows/livrer.yml, with: { env: recette } }
  production: { needs: recette, uses: ./.github/workflows/livrer.yml, with: { env: production } }
""", ".github/workflows/livrer-main.yml", size="xs") + co("key", "Ce qui est testé est ce qui est livré", "Reconstruire pour la production peut donner autre chose. Seule la configuration change d’un environnement à l’autre. L’environnement <code>production</code> de GitHub peut demander l’accord d’une personne.") + caption("Flux donnés en modèles, non exécutés ici. Vérifiez les versions des actions au moment de les utiliser."))
S.section("Quatre façons de basculer", tbl(["Méthode", "Principe", "Retour en arrière"], [["remplacer", "arrêter l’ancien, lancer le nouveau", "lent, avec coupure"], ["progressive", "instance par instance", "quelques minutes"], ["bleu et vert", "deux environnements, on change l’aiguillage", "immédiat"], ["canari", "5 % des clients d’abord", "immédiat, peu de clients touchés"]]) + js("""
import { createHash } from "node:crypto";
const dansCanari = (client, pourcent) => createHash("sha256").update("prix-v2:" + client).digest().readUInt32BE() % 100 < pourcent;
const clients = Array.from({ length: 10_000 }, (_, i) => "client-" + i);
for (const p of [5, 25]) console.log(p + " % :", clients.filter((c) => dansCanari(c, p)).length);
console.log("toujours le même choix :", dansCanari("client-7", 25) === dansCanari("client-7", 25));
console.log("qui était dans 5 % reste dans 25 % :", clients.filter((c) => dansCanari(c, 5)).every((c) => dansCanari(c, 25)));
""", "canari.js"))
S.section("Livrer n’est pas activer", js("""
const drapeaux = { nouveauPanier: { actif: true, pourcent: 0, comptes: ["equipe-1"] } };
const actif = (nom, client) => { const d = drapeaux[nom]; return !!d?.actif && (d.comptes.includes(client) || d.pourcent === 100); };
console.log("équipe :", actif("nouveauPanier", "equipe-1"), "| client :", actif("nouveauPanier", "sara"));
drapeaux.nouveauPanier.actif = false;                  // coupé en une seconde, sans livraison
console.log("après coupure :", actif("nouveauPanier", "equipe-1"));
""", "drapeaux.js") + co("warn", "Un drapeau se supprime", "Dix drapeaux donnent 1 024 combinaisons, que personne n’a testées. Notez une date de fin pour chacun."))

S.chapter("Quand ça casse", "Revenir, puis comprendre")
S.section("Revenir en arrière", corr(["Le signal : erreurs ou durée au-dessus de la limite, juste après la livraison.", "Remettre l’image précédente. On ne corrige pas sous pression.", "La base ? Les migrations doivent convenir à l’ancienne version : ajouter d’abord, retirer plus tard.", "Prévenir l’équipe et les clients.", "Le lendemain : comprendre, sans chercher un coupable."]) + tbl(["Mesure DORA", "Question"], [["fréquence des livraisons", "livrons-nous souvent ?"], ["délai du commit à la production", "combien de temps attend un changement ?"], ["taux d’échec", "combien de livraisons cassent quelque chose ?"], ["durée de rétablissement", "combien de temps pour revenir ?"]]))

S.vote("Le vendredi", "« On ne livre jamais le vendredi. » Que révèle cette règle ?", ["Une bonne organisation", "Des livraisons encore risquées", "Un outil trop lent", "Un manque de serveurs"], "B", "Avec de petites livraisons et un retour rapide, le jour importe peu. La règle est raisonnable <b>en attendant</b>, mais la cause reste à traiter.")
S.exercise(1, "Accélérer", "<p>Le flux dure 18 minutes : installation 4, lint 1, tests 11, image 2, à la suite. Proposez trois changements et la nouvelle durée.</p>", corr(["Cache des paquets : installation de 4 à 1 minute.", "Lint, tests et image en parallèle.", "Tests en trois parts : environ 4 minutes.", "Durée : 1 + max(1, 4, 2) = 5 minutes.", "Le prix : davantage de machines en même temps."]), 6)
S.exercise(2, "La migration dangereuse", "<p>La nouvelle version supprime la colonne <code>tel</code>. Pendant la livraison progressive, des erreurs apparaissent. Pourquoi, et quel ordre fallait-il ?</p>", corr(["L’ancienne version tourne encore, et lit <code>tel</code>.", "Livraison 1 : le code n’utilise plus <code>tel</code>.", "Attendre d’être sûr de ne pas revenir en arrière.", "Livraison 2 : la migration supprime la colonne."]), 6)
S.exercise(3, "Relire un flux", "<p>Trouvez trois dangers.</p>" + fichier("""
on: pull_request_target
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
        with: { ref: "${{ github.event.pull_request.head.sha }}" }
      - run: echo "Test de ${{ github.event.pull_request.title }}"
      - run: npm ci && npm test
        env: { CLE_CLOUD: "${{ secrets.CLE_CLOUD }}" }
""", "test.yml", size="sm"), corr(["<code>pull_request_target</code> et le code de l’inconnu : son <code>npm test</code> s’exécute avec vos secrets.", "Le titre est collé dans la commande : injection.", "Une clé du cloud, durable, donnée à des tests qui n’en ont pas besoin.", "Correction : <code>pull_request</code>, valeur passée par <code>env</code>, aucun secret ici."]), 8)
S.section("Projet Souqly · étape 4", project("Automatisez la livraison.", ["Écrivez le flux de vérification, en moins de cinq minutes.", "Construisez l’image une seule fois et livrez-la en recette.", "Ajoutez un accord pour la production.", "Livrez une version volontairement cassée, puis revenez en arrière avec un chronomètre."],
    "vous revenez à la version précédente en moins de deux minutes."), tag="Projet")
S.section("L’essentiel", ul(["De petites livraisons, donc peu de suspects.", "Une image construite une fois, promue partout.", "Quelques clients d’abord, tous ensuite.", "Revenir en arrière d’abord, comprendre ensuite."]), tag="Résumé")

QUIZ = [
    ("Pourquoi construire l’image une seule fois ?", ["Pour économiser le disque", "Pour livrer exactement ce qui a été testé", "Pour que chaque environnement ait ses propres réglages dedans", "Pour éviter les étiquettes"], 1, "Une reconstruction peut contenir d’autres versions de paquets."),
    ("Qu’est-ce qu’une livraison canari ?", ["Une livraison de nuit", "Une petite part des clients reçoit d’abord la nouvelle version", "Un test sur un ordinateur", "Tous les clients reçoivent la nouvelle version, puis on mesure les erreurs"], 1, "Un défaut touche alors peu de monde."),
    ("Que faire en premier quand une livraison casse le site ?", ["Chercher qui l’a écrite", "Revenir à la version précédente", "Corriger directement en production", "Attendre le lundi"], 1, "On rétablit le service, puis on cherche la cause."),
    ("À quoi sert OIDC dans un flux ?", ["À accélérer les tests", "À obtenir un accès court au cloud, sans clé enregistrée", "À garder la clé du cloud chiffrée dans les réglages du dépôt", "À choisir la machine"], 1, "Rien à voler ni à renouveler à la main."),
    ("Comment supprimer une colonne sans panne ?", ["En même temps que le code", "Dans une livraison suivante, une fois le code débarrassé d’elle", "Dans la même livraison, en plaçant la migration avant le nouveau code", "En production, à la main"], 1, "L’ancienne et la nouvelle version cohabitent."),
    ("Que permet un drapeau de fonctionnalité ?", ["De revenir à l’ancienne base sans migration", "De livrer du code sans l’activer", "De changer de base", "De traduire le site"], 1, "On peut l’ouvrir à quelques comptes, puis le couper aussitôt."),
]
