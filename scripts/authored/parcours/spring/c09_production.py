"""Spring Boot · 9 : production."""
from sk import *
from spring_base import *

S = Session("java-spring-boot", "c09-mettre-en-production", "Mettre en production",
            "Santé, mesures, journaux, image Docker et arrêt propre", part="Passer à l’échelle")

S.section("« Ça marche » ne suffit plus",
    lead("En production, personne ne regarde la console. L’application doit dire elle-même si elle va bien, combien elle travaille, et s’arrêter sans perdre une commande.")
    + tbl(["Question de l’exploitant", "Réponse"], [["Est-elle vivante ? prête ?", "Actuator : <code>/actuator/health</code>"], ["Est-elle rapide ?", "métriques : durée, erreurs, connexions"], ["Que s’est-il passé à 14 h 03 ?", "journaux structurés, avec un identifiant de requête"], ["Puis-je la redémarrer ?", "arrêt progressif"]])
    + goals(["exposer l’état de l’application ;", "ajouter une mesure métier ;", "construire une petite image Docker ;", "choisir où héberger."]))

S.chapter("Observer", "Santé, mesures, journaux")
S.section("Actuator : l’état de l’application", spring("""
@Component
class Entrepot implements org.springframework.boot.health.contributor.HealthIndicator {
    public org.springframework.boot.health.contributor.Health health() {
        return org.springframework.boot.health.contributor.Health.up().withDetail("retard", "0 commande").build();
    }
}
""", "Entrepot.java", ["/actuator/health", "/actuator/health/liveness", "/actuator/health/readiness", {"p": "/actuator/env", "note": "non exposé"}], files=OUVERT, props={"management.endpoint.health.show-details": "always", "management.endpoint.health.probes.enabled": "true", "management.health.diskspace.enabled": "false", "management.health.ssl.enabled": "false"}, max=420)
    + cols(co("def", "Vivante (liveness)", "Sinon, on la redémarre. Ne dépend pas de la base : redémarrer dix serveurs ne répare pas une base arrêtée."), co("def", "Prête (readiness)", "Sinon, on ne lui envoie plus de clients, sans la tuer."))
    + co("warn", "N’exposez pas tout", "<code>/actuator/env</code> et <code>heapdump</code> peuvent révéler des secrets. On expose <code>health</code> et <code>prometheus</code>, sur un port interne."))
S.section("Mesurer le métier", spring("""
@RestController
class CommandeController {
    private final io.micrometer.core.instrument.Counter passees;
    CommandeController(io.micrometer.core.instrument.MeterRegistry mesures) {
        passees = io.micrometer.core.instrument.Counter.builder("souqly.commandes").tag("paiement", "carte").register(mesures);
    }
    @PostMapping("/commandes") String passer() { passees.increment(); return "ok"; }
}
""", "CommandeController.java", [{"m": "POST", "p": "/commandes"}, {"m": "POST", "p": "/commandes"}, "/actuator/metrics/souqly.commandes"], files=OUVERT, props={"management.endpoints.web.exposure.include": "health,metrics"}) + tbl(["Mesure", "Alerte utile"], [["taux d’erreurs 5xx", "plus de 1 % pendant 5 minutes"], ["durée au 95<sup>e</sup> centile", "plus de 800 ms"], ["connexions en attente du pool", "plus de zéro pendant 1 minute"], ["commandes par heure", "aucune, un samedi après-midi"]]) + co("warn", "Une étiquette a peu de valeurs", "Mettre l’identifiant du client dans une étiquette crée une série par client et sature l’outil de mesure."))
S.section("Des journaux que l’on peut chercher", fichier("""
logging:
  structured:
    format:
      console: ecs            # une ligne JSON par événement
  level:
    ma.souqly: info
""", "application-prod.yml", size="sm") + fichier("""
private static final Logger log = LoggerFactory.getLogger(Commandes.class);

log.atInfo().addKeyValue("commande", id).addKeyValue("total", total).log("commande passée");
""", "Commandes.java", size="sm") + co("warn", "Jamais dans un journal", "Mot de passe, jeton, numéro de carte, adresse complète d’un client. Les journaux sont lus et copiés par beaucoup de personnes."))

S.chapter("Livrer", "Image, arrêt et hébergement")
S.section("Une image en deux étapes", fichier("""
FROM eclipse-temurin:25-jdk AS construction
WORKDIR /src
COPY .mvn .mvn
COPY mvnw pom.xml ./
RUN ./mvnw -q dependency:go-offline              # gardé en cache tant que pom.xml ne change pas
COPY src src
RUN ./mvnw -q package -DskipTests && java -Djarmode=tools -jar target/*.jar extract --layers --launcher --destination couches

FROM eclipse-temurin:25-jre
WORKDIR /app
RUN useradd --system souqly
COPY --from=construction /src/couches/dependencies/ ./
COPY --from=construction /src/couches/spring-boot-loader/ ./
COPY --from=construction /src/couches/application/ ./
USER souqly
ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=75"
EXPOSE 8080
ENTRYPOINT ["java", "org.springframework.boot.loader.launch.JarLauncher"]
""", "Dockerfile") + cols(co("tip", "Sans Dockerfile", "<code>./mvnw spring-boot:build-image</code> fabrique une image correcte, sans écrire ce fichier."), co("info", "Pourquoi des couches ?", "Les bibliothèques changent rarement. Seule la petite couche de votre code est envoyée à chaque livraison.")) + caption("Fichier donné comme modèle : l’image n’a pas été construite pour ce cours."))
S.section("S’arrêter sans casser", cols(corr(["La plateforme annonce l’arrêt (SIGTERM).", "L’application n’est plus « prête ».", "Elle finit les requêtes en cours.", "Elle ferme le pool, puis s’arrête."]), fichier("""
server:
  shutdown: graceful
spring:
  lifecycle:
    timeout-per-shutdown-phase: 20s
  threads:
    virtual:
      enabled: true
  datasource:
    hikari:
      maximum-pool-size: 10
""", "application.yml", size="sm")) + co("warn", "Dix connexions par instance", "Avec cinq instances, cinquante connexions. Vérifiez la limite de votre base, souvent proche de cent."))
S.section("Où héberger ?", tbl(["Type", "Exemples", "Pour"], [["plateforme gérée", "Railway, Render, Fly.io", "un projet, une petite équipe"], ["conteneur géré", "Cloud Run, Azure Container Apps, AWS ECS", "une charge variable"], ["Kubernetes", "GKE, EKS, AKS, ou interne", "beaucoup de services, une équipe dédiée"], ["serveur loué", "un VPS avec Docker Compose", "un budget fixe, si vous savez l’administrer"]]) + co("info", "Vercel n’héberge pas Spring", "Vercel exécute surtout des sites et des fonctions courtes. Le montage courant : Next.js sur Vercel, Spring Boot dans un conteneur ailleurs, de préférence dans la même région.")
    + co("info", "Image native", "GraalVM compile l’application en un programme qui démarre en une fraction de seconde. La construction est longue, et certaines bibliothèques demandent des réglages."))

S.vote("Vivante ou prête ?", "La base est arrêtée depuis deux minutes. Que doit répondre l’application ?", ["Vivante et prête", "Vivante, mais pas prête", "Ni vivante ni prête", "Prête, mais pas vivante"], "B", "La redémarrer ne servirait à rien. On cesse de lui envoyer des clients jusqu’au retour de la base.")
S.exercise(1, "Combien de connexions ?", "<p>La base accepte 100 connexions. Vous avez 6 instances, une livraison progressive en ajoute 2, et l’équipe garde 10 connexions pour elle. Quelle taille de pool ?</p>", corr(["Instances au maximum pendant une livraison : 6 + 2 = 8", "Connexions disponibles : 100 − 10 = 90", "Par instance : 90 / 8 = 11,25", "On choisit 10, et on garde une marge."]), 5)
S.exercise(2, "Lire une panne", "<p>14 h 00 : durée des réponses normale. 14 h 05 : connexions en attente 0 → 40, processeur à 10 %. 14 h 06 : erreurs 503. Que chercher ?</p>", corr(["Le processeur est calme : le serveur attend, il ne calcule pas.", "Les connexions manquent : elles sont gardées trop longtemps.", "Chercher une requête SQL devenue lente, ou un appel réseau dans une transaction.", "Regarder ce qui a été livré vers 14 h 00, et revenir en arrière si c’est la cause.", "Augmenter le pool déplacerait seulement l’attente vers la base."]), 8)
S.exercise(3, "Relire un Dockerfile", "<p>Trouvez quatre problèmes.</p>" + fichier("""
FROM eclipse-temurin:latest
COPY . .
ENV DB_PASSWORD=souqly2026
RUN ./mvnw package
CMD java -jar target/souqly.jar
""", "Dockerfile", size="sm"), corr(["<code>latest</code> : la version de Java changera sans prévenir.", "Le mot de passe est écrit dans l’image, lisible par qui la télécharge.", "L’image finale contient le JDK, Maven et les sources ; l’application y tourne en root.", "<code>CMD</code> sans crochets passe par un shell : l’ordre d’arrêt peut ne pas arriver à Java."]), 8)
S.section("Projet Souqly · étape 9", project("Mettez l’API Java en ligne.", ["Exposez <code>health</code> et une mesure des commandes.", "Construisez l’image et lancez-la avec PostgreSQL dans Compose.", "Publiez-la sur la plateforme de votre choix.", "Livrez une nouvelle version pendant qu’un script appelle l’API."],
    "le script ne voit aucune erreur pendant la livraison."), tag="Projet")
S.section("L’essentiel", ul(["Vivante et prête sont deux questions différentes.", "On mesure le métier, pas seulement la machine.", "Une image en deux étapes, sans secret et sans root.", "Un arrêt progressif rend la livraison invisible."]), tag="Résumé")

QUIZ = [
    ("Que faire d’une instance vivante mais pas prête ?", ["La garder en service avec moins de requêtes", "Cesser de lui envoyer des requêtes", "La redémarrer en boucle", "Doubler sa mémoire"], 1, "Elle peut redevenir prête sans redémarrage."),
    ("Pourquoi ne pas exposer /actuator/env ?", ["Elle permet de modifier la base sans mot de passe", "Elle peut révéler la configuration et des secrets", "Elle arrête l’application", "Elle n’existe qu’en développement"], 1, "Seuls les points utiles doivent être ouverts."),
    ("À quoi sert la seconde étape du Dockerfile ?", ["À lancer les tests une seconde fois", "À garder seulement ce qui sert à l’exécution", "À compiler pour Windows", "À démarrer la base"], 1, "L’image est plus petite et contient moins de failles possibles."),
    ("Que mesure le 95e centile de la durée ?", ["La moyenne des réponses", "Une durée que 95 % des requêtes ne dépassent pas", "La plus longue réponse du jour", "Une durée que 95 % des requêtes dépassent largement"], 1, "Il montre les clients mal servis, que la moyenne cache."),
    ("Pourquoi éviter l’identifiant du client comme étiquette ?", ["Les étiquettes n’acceptent que des nombres", "Chaque client créerait une série de mesures", "Cela ralentit la base", "Les étiquettes sont publiques"], 1, "Une étiquette doit avoir peu de valeurs possibles."),
    ("Que permet server.shutdown: graceful ?", ["De refuser les requêtes en cours dès l’arrêt", "De finir les requêtes en cours avant l’arrêt", "D’éviter toute panne de la base", "De chiffrer les réponses"], 1, "Le client en cours reçoit sa réponse pendant une livraison."),
]
