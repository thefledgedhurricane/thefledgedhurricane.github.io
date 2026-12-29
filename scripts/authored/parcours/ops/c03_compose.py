"""DevOps · 3 : Compose et environnements."""
from sk import *

S = Session("devops-cloud", "c03-compose-et-environnements", "Compose : tout l’environnement en une commande",
            "Réseaux, volumes, santé, secrets, et un petit serveur de production", part="Les fondations")

S.section("« Installe d’abord PostgreSQL 17, Redis, puis… »",
    lead("Un nouveau développeur arrive. Une page de vingt étapes l’attend, dont trois sont périmées. Avec Compose, il tape une commande et boit un thé.")
    + goals(["décrire plusieurs services ;", "attendre qu’un service soit vraiment prêt ;", "garder les données et les sauvegarder ;", "savoir jusqu’où Compose suffit en production."]))

S.chapter("Décrire", "Services, réseau, volumes")
COMPOSE = """
name: souqly
services:
  api:
    build: ./api
    environment:
      DATABASE_URL: postgres://souqly:dev@base:5432/souqly      # « base » est un nom d'hôte
      REDIS_URL: redis://cache:6379
    ports: ["127.0.0.1:8080:8080"]
    depends_on:
      base: { condition: service_healthy }
      migrations: { condition: service_completed_successfully }
    develop:
      watch:
        - { action: sync+restart, path: ./api/src, target: /app/src }

  migrations:
    build: ./api
    command: ["node", "dist/migrer.js"]
    environment: { DATABASE_URL: postgres://souqly:dev@base:5432/souqly }
    depends_on: { base: { condition: service_healthy } }

  base:
    image: postgres:17-alpine
    environment: { POSTGRES_USER: souqly, POSTGRES_PASSWORD: dev, POSTGRES_DB: souqly }
    volumes: ["donnees:/var/lib/postgresql/data"]
    healthcheck: { test: ["CMD-SHELL", "pg_isready -U souqly"], interval: 2s, retries: 15 }

  cache:
    image: redis:8-alpine

volumes:
  donnees:
"""
S.section("Le fichier complet", fichier(COMPOSE, "compose.yaml") + co("key", "Le nom du service est son adresse", "Dans le réseau de Compose, <code>base</code> mène à PostgreSQL. <code>localhost</code> désigne le conteneur lui-même : c’est l’erreur la plus fréquente."))
S.section("L’ordre de départ", shell("""
docker compose -f compose.yaml config --format json | node -e '
const c = JSON.parse(require("fs").readFileSync(0)).services, fait = [];
while (fait.length < Object.keys(c).length) for (const [n, s] of Object.entries(c)) if (!fait.includes(n) && Object.keys(s.depends_on ?? {}).every((d) => fait.includes(d))) fait.push(n);
console.log(fait.join(" → "));'
""", "ordre.sh", files={"compose.yaml": COMPOSE, "api/Dockerfile": "FROM scratch"}, montre="# ordre de départ, calculé depuis le fichier ci-dessus") + tbl(["Condition", "Attend"], [["<code>service_started</code>", "le conteneur existe : la base n’est peut-être pas prête"], ["<code>service_healthy</code>", "son contrôle de santé réussit"], ["<code>service_completed_successfully</code>", "il a fini, sans erreur"]]) + co("warn", "Et après le départ ?", "La base peut redémarrer à tout moment. Votre programme doit savoir se reconnecter ; Compose n’attend qu’au départ."))
S.section("Les commandes de chaque jour", fichier("""
docker compose up -d --wait          # démarre et attend que tout soit prêt
docker compose watch                 # recopie le code à chaque changement
docker compose logs -f api           # suit un journal
docker compose exec base psql -U souqly
docker compose down                  # arrête, garde les données
docker compose down -v               # arrête et EFFACE les volumes
""", "terminal.sh", size="sm") + co("warn", "-v efface vos données", "Sur votre ordinateur, on recommence. Sur un serveur, on pleure."))

S.chapter("Plusieurs environnements", "Le même fichier, des variantes")
S.section("Surcharger", fichier("""
# compose.prod.yaml : docker compose -f compose.yaml -f compose.prod.yaml up -d
services:
  api:
    image: ghcr.io/souqly/api:1.8.0
    build: !reset null
    restart: unless-stopped
    environment: { DATABASE_URL_FILE: /run/secrets/database_url }
    secrets: [database_url]
    logging: { driver: json-file, options: { max-size: 10m, max-file: "5" } }
    deploy: { resources: { limits: { memory: 512M } } }
  base:
    restart: unless-stopped
secrets:
  database_url: { file: ./secrets/database_url }
""", "compose.prod.yaml", size="sm") + tbl(["Réglage", "Sans lui"], [["<code>restart</code>", "après un redémarrage du serveur, rien ne revient"], ["<code>max-size</code>", "les journaux remplissent le disque"], ["limite de mémoire", "un service peut étouffer les autres"], ["<code>secrets</code>", "un secret en variable apparaît dans <code>docker inspect</code>"]]))
S.section("Sauvegarder et restaurer", fichier("""
#!/bin/bash
set -euo pipefail
f="souqly-$(date +%F-%H%M).dump"
docker compose exec -T base pg_dump -U souqly -Fc souqly > "$f"
test -s "$f"                                            # un fichier vide n'est pas une sauvegarde
rclone copy "$f" sauvegardes:souqly/                    # ailleurs que sur ce serveur

# l'essai mensuel
docker compose exec -T base createdb -U souqly essai
docker compose exec -T base pg_restore -U souqly -d essai < "$f"
docker compose exec -T base psql -U souqly -d essai -c "select count(*) from commandes"
""", "sauvegarde.sh", size="sm") + co("def", "Règle 3-2-1", "Trois copies, sur deux supports différents, dont une ailleurs. Une copie sur le même disque disparaît avec lui."))

S.chapter("Jusqu’où aller ?", "Compose en production")
S.section("Un serveur, un fichier", tbl(["Compose convient", "Il faut autre chose"], [["un seul serveur", "plusieurs serveurs"], ["une courte coupure est acceptée", "aucune coupure, jamais"], ["charge connue", "charge qui varie beaucoup"]]) + co("tip", "Entre les deux", "Coolify, Dokku ou Kamal ajoutent à un serveur loué des livraisons sans coupure, des certificats et des retours en arrière, sans Kubernetes."))

S.vote("Connexion refusée", "Dans le conteneur de l’API : <code>connect ECONNREFUSED 127.0.0.1:5432</code>. PostgreSQL tourne. Que corriger ?", ["Ouvrir le port 5432 sur Internet", "Remplacer localhost par le nom du service", "Augmenter la mémoire", "Réinstaller Docker"], "B", "Pour l’API, <code>localhost</code> est son propre conteneur. La base s’appelle <code>base</code>.")
S.exercise(1, "Ajouter un service", "<p>Ajoutez un faux serveur d’emails (Mailpit), visible seulement sur votre machine, port 8025.</p>", fichier("""
  courriel:
    image: axllent/mailpit:v1.27
    ports: ["127.0.0.1:8025:8025"]       # la page web ; SMTP reste interne sur courriel:1025
""", "compose.yaml", size="sm") + "<p>L’API envoie vers <code>courriel:1025</code>. Aucun vrai client ne recevra d’email d’essai.</p>", 6)
S.exercise(2, "Où sont mes données ?", "<p>Après <code>docker compose down</code> puis <code>up</code>, la base est vide. Le fichier n’a pas de section <code>volumes</code>. Expliquez.</p>", corr(["Les données étaient dans le conteneur, ou dans un volume sans nom.", "<code>down</code> supprime le conteneur ; le suivant repart de zéro.", "Déclarer un volume nommé et le relier au dossier des données.", "Ce volume n’est pas une sauvegarde : il disparaît avec le disque."]), 5)
S.exercise(3, "Changer de version de PostgreSQL", "<p>Vous passez de <code>postgres:16</code> à <code>postgres:17</code>. Le conteneur ne démarre plus. Pourquoi, et que faire ?</p>", corr(["Le format des fichiers change entre deux versions majeures.", "Remettre 16, faire un <code>pg_dump</code>, vérifier le fichier.", "Créer un <b>nouveau</b> volume avec 17, restaurer, contrôler les comptes de lignes.", "Garder l’ancien volume jusqu’à être sûr."]), 8)
S.section("Projet Souqly · étape 3", project("Offrez un environnement en une commande.", ["Écrivez <code>compose.yaml</code> : site, API, base, cache et emails.", "Ajoutez contrôles de santé et migrations.", "Écrivez la sauvegarde et son essai de restauration.", "Faites installer le projet par un camarade."],
    "du clonage au site ouvert, il lui faut moins de dix minutes et aucune question."), tag="Projet")
S.section("L’essentiel", ul(["Le nom du service sert d’adresse.", "On attend qu’un service soit prêt, pas seulement démarré.", "Un volume garde, une sauvegarde protège.", "Compose suffit à un serveur ; au-delà, on change d’outil."]), tag="Résumé")

QUIZ = [
    ("Quelle adresse utiliser pour joindre la base depuis l’API ?", ["localhost", "Le nom du service", "L’adresse IP publique", "Le nom de l’image"], 1, "Compose fournit un DNS interne."),
    ("Que garantit service_healthy ?", ["Que le service ne tombera jamais", "Que son contrôle de santé a réussi avant la suite", "Que le service redémarre seul après chaque erreur", "Qu’il a une sauvegarde"], 1, "Le départ attend, mais la suite reste à gérer."),
    ("Que fait docker compose down -v ?", ["Il affiche la version", "Il supprime aussi les volumes", "Il sauvegarde les données", "Il redémarre tout"], 1, "Les données de la base partent avec."),
    ("Pourquoi écrire 127.0.0.1:8080:8080 ?", ["Pour aller plus vite", "Pour n’ouvrir le port que sur cette machine", "Pour ouvrir le port à tout le réseau local", "Pour économiser la mémoire"], 1, "Sans adresse, le port est ouvert sur toutes les interfaces."),
    ("Que demande la règle 3-2-1 ?", ["Trois copies, deux par jour, une par mois", "Trois copies, deux supports, une ailleurs", "Trois sauvegardes par jour", "Deux mots de passe"], 1, "Un incendie ne doit pas tout emporter."),
    ("Comment changer de version majeure de PostgreSQL ?", ["Changer l’étiquette, rien d’autre", "Exporter, puis restaurer dans un nouveau volume", "Effacer le volume", "Attendre une mise à jour automatique"], 1, "Les fichiers ne sont pas compatibles entre versions majeures."),
]
