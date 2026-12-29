"""Spring Boot · 2 : démarrer, injection de dépendances, configuration."""
from sk import *

OUVERT = {"Securite.java": "@Configuration class Securite { @Bean SecurityFilterChain filtre(HttpSecurity h) throws Exception { return h.csrf(c -> c.disable()).authorizeHttpRequests(a -> a.anyRequest().permitAll()).build(); } }"}

S = Session("java-spring-boot", "c02-demarrer-avec-spring-boot", "Démarrer avec Spring Boot",
            "Un premier serveur, l’injection de dépendances, la configuration et les profils", part="Les bases")

S.section("Un serveur complet en un fichier",
    lead("Spring Boot assemble pour vous le serveur HTTP, la conversion JSON, la base et la sécurité. Il faut comprendre ce qu’il assemble, sinon la première erreur semble magique.")
    + spring("""
@RestController
class SalamController {
    @GetMapping("/salam")
    Map<String, String> salam(@RequestParam(defaultValue = "le monde") String nom) {
        return Map.of("message", "Salam " + nom);
    }
}
""", "SalamController.java", ["/salam", "/salam?nom=Amina", "/oups"], files=OUVERT, size="sm")
    + goals(["créer un projet et le lancer ;", "laisser Spring relier les objets ;", "séparer la configuration du code ;", "lire une erreur de démarrage."])
    + caption("Dans ce cours, les imports sont omis à l’écran : votre éditeur les ajoute. Une classe de sécurité ouverte est aussi présente dans nos exemples jusqu’au chapitre 6."))
S.section("Créer le projet", cols(corr(["Ouvrez <code>start.spring.io</code>.", "Choisissez Maven, Java 25 et la dernière version stable de Spring Boot.", "Ajoutez Spring Web, Validation, Spring Data JPA, Flyway, PostgreSQL et Actuator.", "Téléchargez, ouvrez le dossier, lancez."], animate=False), fichier("""
./mvnw spring-boot:run      # lancer
./mvnw test                 # tester
./mvnw package              # fabriquer le .jar
java -jar target/souqly-0.0.1.jar
""", "terminal.sh", size="sm"))
    + tbl(["Dossier", "Contenu"], [["<code>src/main/java</code>", "votre code, sous un paquet comme <code>ma.souqly</code>"], ["<code>src/main/resources</code>", "<code>application.yml</code> et les migrations"], ["<code>src/test/java</code>", "les tests"], ["<code>pom.xml</code>", "les dépendances et leurs versions"]]))

S.chapter("Le conteneur", "Qui crée les objets ?")
S.section("Le problème : tout fabriquer soi-même", cols(fichier("""
class CommandeService {
  private final Stock stock =
      new StockPostgres(new Pool("jdbc:…"));
  private final Courriel courriel =
      new CourrielSmtp("smtp.example.com");
}
""", "Avant.java", size="sm"), fichier("""
@Service
class CommandeService {
  private final Stock stock;
  private final Courriel courriel;

  CommandeService(Stock s, Courriel c) {
    this.stock = s;
    this.courriel = c;
  }
}
""", "Apres.java", size="sm")) + co("def", "Injection de dépendances", "La classe annonce ce dont elle a besoin dans son constructeur. Spring crée ces objets, appelés <b>beans</b>, et les fournit. En test, vous donnez un faux stock, sans toucher au service."))
S.section("Spring relie les pièces", spring("""
interface Courriel { void envoyer(String a, String texte); }

@Component
class CourrielConsole implements Courriel {
    public void envoyer(String a, String texte) { System.out.println("à " + a + " : " + texte); }
}

@Service
class CommandeService {
    private final Courriel courriel;
    CommandeService(Courriel courriel) { this.courriel = courriel; }   // injection

    String confirmer(int numero) {
        courriel.envoyer("sara@example.com", "Commande " + numero + " confirmée");
        return "confirmée";
    }
}

@RestController
class CommandeController {
    private final CommandeService service;
    CommandeController(CommandeService service) { this.service = service; }

    @PostMapping("/commandes/{n}/confirmation")
    String confirmer(@PathVariable int n) { return service.confirmer(n); }
}
""", "Commandes.java", [{"m": "POST", "p": "/commandes/12/confirmation"}], files=OUVERT)
    + tbl(["Annotation", "Pour"], [["<code>@Component</code>", "un objet géré par Spring"], ["<code>@Service</code>", "une règle du métier"], ["<code>@Repository</code>", "l’accès aux données"], ["<code>@RestController</code>", "des routes HTTP qui rendent du JSON"], ["<code>@Bean</code>", "un objet que vous construisez dans une classe <code>@Configuration</code>"]]))
S.section("Un seul objet pour toutes les requêtes", spring("""
@RestController
class CompteurController {
    private int visites = 0;                    // partagé par toutes les requêtes !

    @GetMapping("/visites")
    int visites() { return ++visites; }
}
""", "CompteurController.java", ["/visites", "/visites", "/visites"], files=OUVERT, size="sm") + co("warn", "Un bean est unique par défaut", "Deux clients en même temps modifient la même variable, et des visites se perdent. Un service ne garde aucun état propre à une requête : cet état va dans la base."))

S.chapter("Configurer", "Le même programme, plusieurs environnements")
S.section("Des réglages typés et vérifiés", spring("""
@ConfigurationProperties("souqly")
@Validated
record Reglages(@NotBlank String devise, @Min(1) @Max(100) int produitsParPage, Duration delaiPanier) {}

@Configuration
@EnableConfigurationProperties(Reglages.class)
class ReglagesConfig {}

@RestController
class InfoController {
    private final Reglages r;
    InfoController(Reglages r) { this.r = r; }
    @GetMapping("/info") Reglages info() { return r; }
}
""", "Reglages.java", ["/info"], files=OUVERT, props={"souqly.devise": "MAD", "souqly.produits-par-page": "24", "souqly.delai-panier": "30m"}, size="xs")
    + fichier("""
souqly:
  devise: MAD
  produits-par-page: 24
  delai-panier: 30m
spring:
  datasource:
    url: ${DATABASE_URL}          # vient de l'environnement, jamais écrit ici
""", "application.yml", size="sm") + co("key", "Échouer au démarrage", "Un réglage absent ou hors limites arrête l’application tout de suite, avec un message clair. C’est mieux qu’une panne le vendredi soir."))
S.section("Les profils", cols(tbl(["Profil", "Base", "Emails"], [["<code>dev</code>", "locale", "affichés dans la console"], ["<code>test</code>", "jetable", "faux"], ["<code>prod</code>", "PostgreSQL géré", "vrais"]]), fichier("""
# application-dev.yml est ajouté
# à application.yml
SPRING_PROFILES_ACTIVE=dev \\
  ./mvnw spring-boot:run
""", "terminal.sh", size="sm")) + co("info", "Qui gagne ?", "Une variable d’environnement l’emporte sur le fichier du profil, qui l’emporte sur <code>application.yml</code>. <code>SOUQLY_DEVISE=EUR</code> remplace <code>souqly.devise</code>."))
S.section("Lire une erreur de démarrage", tbl(["Message", "Cause fréquente"], [["<code>required a bean of type 'Courriel' that could not be found</code>", "annotation oubliée, ou classe hors du paquet de l’application"], ["<code>expected single matching bean but found 2</code>", "deux implémentations : ajouter <code>@Primary</code> ou <code>@Qualifier</code>"], ["<code>Port 8080 was already in use</code>", "une autre instance tourne encore"], ["<code>dependencies … form a cycle</code>", "deux services ont besoin l’un de l’autre : sortir la partie commune"]]) + co("tip", "Lisez la fin", "La cause est souvent dans le dernier « Caused by », ou dans le cadre « APPLICATION FAILED TO START »."))

S.vote("Où est l’erreur ?", "Un service garde <code>private Client clientCourant</code> et le remplit à chaque requête. Que risque-t-on ?", ["Rien, chaque requête a son service", "Un client voit les données d’un autre", "Le service démarre plus lentement", "Le compilateur refuse"], "B", "Le bean est partagé. Deux requêtes simultanées écrasent la même variable.")
S.exercise(1, "Deux implémentations", "<p>Ajoutez une interface <code>Livraison</code> avec une version « coursier » et une version « poste ». Le coursier est choisi par défaut.</p>", spring("""
interface Livraison { String delai(); }
@Component @Primary class Coursier implements Livraison { public String delai() { return "24 heures"; } }
@Component class Poste implements Livraison { public String delai() { return "5 jours"; } }

@RestController
class LivraisonController {
    private final Livraison parDefaut;
    private final List<Livraison> toutes;                 // Spring sait aussi donner la liste
    LivraisonController(Livraison parDefaut, List<Livraison> toutes) { this.parDefaut = parDefaut; this.toutes = toutes; }

    @GetMapping("/livraison") String une() { return parDefaut.delai(); }
    @GetMapping("/livraisons") List<String> toutes() { return toutes.stream().map(Livraison::delai).toList(); }
}
""", "Livraison.java", ["/livraison", "/livraisons"], files=OUVERT), 10)
S.exercise(2, "Tester sans Spring", "<p>Vérifiez que <code>CommandeService.confirmer(12)</code> envoie un message, sans lancer de serveur ni envoyer d’email.</p>", java("""
interface Courriel { void envoyer(String a, String texte); }

class CommandeService {
    private final Courriel courriel;
    CommandeService(Courriel courriel) { this.courriel = courriel; }
    String confirmer(int n) { courriel.envoyer("sara@example.com", "Commande " + n + " confirmée"); return "confirmée"; }
}

void main() {
    var envoyes = new ArrayList<String>();
    var service = new CommandeService((a, texte) -> envoyes.add(texte));   // un faux courriel
    IO.println(service.confirmer(12) + " " + envoyes);
}
""", "Essai.java") + "<p>L’injection par constructeur rend ce test possible : c’est son premier avantage.</p>", 8)
S.exercise(3, "Où mettre ce réglage ?", "<p>Pour chacun, dites : code, <code>application.yml</code> ou variable d’environnement. (a) mot de passe de la base, (b) nombre de produits par page, (c) taux maximal d’une réduction fixé par la loi du métier, (d) adresse de la base en production.</p>", corr(["(a) variable d’environnement, fournie par un coffre à secrets", "(b) <code>application.yml</code>, modifiable sans recompiler", "(c) dans le code, avec un test : c’est une règle, pas un réglage", "(d) variable d’environnement"]), 5)
S.section("Projet Souqly · étape 2", project("Créez le projet Spring Boot de Souqly.", ["Générez le projet et lancez-le.", "Ajoutez une route <code>/info</code> et un record de réglages validé.", "Créez les profils <code>dev</code> et <code>prod</code>.", "Donnez une valeur interdite à un réglage et lisez l’erreur."],
    "l’application refuse de démarrer avec un réglage faux, et le message dit lequel."), tag="Projet")
S.section("L’essentiel", ul(["Une classe demande ses dépendances dans son constructeur ; Spring les fournit.", "Un bean est partagé : aucun état propre à une requête.", "Les réglages sont typés, validés et séparés des secrets.", "Une bonne erreur arrive au démarrage, pas en production."]), tag="Résumé")

QUIZ = [
    ("Pourquoi injecter par le constructeur ?", ["C’est la seule façon acceptée par Java", "On peut fournir un faux objet dans un test", "Cela crée un objet par requête", "Cela évite d’écrire des interfaces"], 1, "Les dépendances sont visibles, obligatoires et remplaçables."),
    ("Combien d’instances d’un @Service existent par défaut ?", ["Une par requête", "Une par client connecté", "Une seule", "Une par thread"], 2, "La portée par défaut est « singleton »."),
    ("Où placer le mot de passe de la base ?", ["Dans application.yml, versionné avec Git", "Dans une variable d’environnement", "Dans une constante Java privée", "Dans le README du projet"], 1, "Un secret ne se trouve ni dans le code ni dans Git."),
    ("« expected single matching bean but found 2 » : que faire ?", ["Relancer l’application plusieurs fois", "Choisir avec @Primary ou @Qualifier", "Supprimer l’interface commune", "Augmenter la mémoire de Java"], 1, "Spring ne devine pas laquelle des deux implémentations utiliser."),
    ("Que fait @RestController ?", ["Il ouvre une connexion à la base", "Il protège les routes par mot de passe", "Il rend le résultat des méthodes en JSON", "Il redémarre le serveur après une erreur"], 2, "Il combine @Controller et @ResponseBody."),
    ("Une variable d’environnement et application.yml donnent deux valeurs. Laquelle gagne ?", ["Celle du fichier", "La variable d’environnement", "La plus ancienne", "Aucune, le démarrage échoue"], 1, "Cela permet de changer un réglage sans modifier l’application."),
]
