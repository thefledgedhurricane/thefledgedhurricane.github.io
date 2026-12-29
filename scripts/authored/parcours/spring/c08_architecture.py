"""Spring Boot · 8 : architecture, événements, cache, tâches."""
from sk import *
from spring_base import *

F = {**OUVERT}

S = Session("java-spring-boot", "c08-architecture-cache-evenements", "Architecture, cache et événements",
            "Ranger par domaine, découpler avec des événements, aller plus vite sans mentir", part="Passer à l’échelle")

S.section("Le dossier service contient 60 fichiers",
    lead("Au début, on range par couche : <code>controller</code>, <code>service</code>, <code>repository</code>. Un an plus tard, changer le panier oblige à ouvrir quatre dossiers.")
    + cols(fichier("""
ma.souqly
  controller/  (22 fichiers)
  service/     (60 fichiers)
  repository/  (25 fichiers)
  entity/      (25 fichiers)
""", "par couche", size="sm", lang="text"), fichier("""
ma.souqly
  catalogue/   Produits, ProduitController…
  commande/    Commandes, PasserCommande…
  paiement/
  notification/
""", "par domaine", size="sm", lang="text"))
    + goals(["ranger le code par domaine ;", "faire parler deux domaines par événements ;", "mettre en cache sans servir du faux ;", "lancer un travail en arrière-plan ou à heure fixe."]))

S.chapter("Découper", "Des domaines qui se connaissent peu")
S.section("Un domaine, une porte", tbl(["Visible des autres", "Caché"], [["<code>catalogue.Catalogue</code> : <code>reserver(id, quantite)</code>", "les entités, le dépôt, les requêtes"], ["<code>commande.CommandePassee</code>, un événement", "les étapes de la commande"]]) + co("key", "En Java, ne pas écrire public", "Sans ce mot, une classe n’est visible que dans son paquet. Le compilateur garde la frontière pour vous. Spring Modulith vérifie ces règles dans un test et dessine la carte des modules.")
    + co("info", "Un seul programme suffit souvent", "Un monolithe bien découpé se livre, se teste et se débogue simplement. Séparer en services vient plus tard, si une équipe ou une charge l’exige."))
S.section("Dire ce qui s’est passé", spring("""
record CommandePassee(long numero, String email) {}

@Service
class Commandes {
    private final ApplicationEventPublisher evenements;
    Commandes(ApplicationEventPublisher e) { evenements = e; }

    @Transactional
    public String passer(long numero, boolean echec) {
        evenements.publishEvent(new CommandePassee(numero, "sara@example.com"));
        System.out.println("commande " + numero + " enregistrée");
        if (echec) throw new IllegalStateException("paiement refusé");
        return "ok";
    }
}

@Component
class Notifications {
    @TransactionalEventListener                     // seulement après la validation
    void surCommande(CommandePassee e) { System.out.println("email à " + e.email() + " pour la commande " + e.numero()); }
}

@RestController
class C {
    private final Commandes commandes;
    C(Commandes c) { commandes = c; }
    @PostMapping("/commandes/{n}") String p(@PathVariable long n, @RequestParam(defaultValue = "false") boolean echec) {
        try { return commandes.passer(n, echec); } catch (IllegalStateException e) { return e.getMessage(); }
    }
}
""", "Evenements.java", [{"m": "POST", "p": "/commandes/12"}, {"m": "POST", "p": "/commandes/13?echec=true"}], files=F) + co("key", "Pas d’email pour une commande annulée", "L’écouteur attend la validation de la transaction. La commande ne connaît pas les emails : on ajoutera la facture sans toucher à ce code.")
    + co("warn", "Un événement en mémoire peut se perdre", "Si le serveur s’arrête juste après la validation, l’email ne part jamais. Pour une action indispensable, on écrit l’événement dans une table, dans la même transaction. C’est le patron « outbox »."))

S.chapter("Aller plus vite", "Cache et arrière-plan")
S.section("Mettre en cache, puis oublier au bon moment", spring("""
@Configuration @EnableCaching class CacheConfig {}

@Service
class Catalogue {
    private String nom = "Vase bleu";

    @Cacheable("fiches")
    public String fiche(long id) { System.out.println("lecture en base"); return nom; }

    @CacheEvict(cacheNames = "fiches", key = "#id")
    public void renommer(long id, String n) { nom = n; }
}

@RestController
class C {
    private final Catalogue catalogue;
    C(Catalogue c) { catalogue = c; }
    @GetMapping("/fiches/{id}") String f(@PathVariable long id) { return catalogue.fiche(id); }
    @PutMapping("/fiches/{id}") void r(@PathVariable long id, @RequestParam String nom) { catalogue.renommer(id, nom); }
}
""", "Cache.java", ["/fiches/4", "/fiches/4", {"m": "PUT", "p": "/fiches/4?nom=Vase%20vert"}, "/fiches/4"], files=F) + tbl(["Où", "Pour"], [["mémoire (Caffeine)", "un seul serveur, données petites, durée courte"], ["Redis", "plusieurs serveurs qui doivent voir la même valeur"], ["CDN et en-têtes HTTP", "ce qui est public : la requête n’arrive même pas"]]) + co("warn", "Jamais sans durée", "Une clé sans expiration remplit la mémoire et garde une erreur pour toujours. Et on ne met pas en cache un stock que l’on va vendre."))
S.section("Arrière-plan et heure fixe", spring("""
@Configuration @EnableAsync class Config {}

@Service
class Factures {
    @Async
    public void produire(long n) {
        try { Thread.sleep(300); } catch (InterruptedException e) { Thread.currentThread().interrupt(); return; }
        System.out.println("facture " + n + " prête");
    }
}

@RestController
class C {
    private final Factures factures;
    C(Factures f) { factures = f; }
    @PostMapping("/factures/{n}") ResponseEntity<Void> f(@PathVariable long n) {
        factures.produire(n);
        System.out.println("réponse envoyée");
        return ResponseEntity.accepted().build();          // 202 : accepté, pas encore fait
    }
}
""", "Factures.java", [{"m": "POST", "p": "/factures/12", "attend": 0.8}], files=F, size="sm") + fichier("""
@Scheduled(cron = "0 0 3 * * *", zone = "Africa/Casablanca")   // chaque nuit à 3 h
void libererPaniersAbandonnes() { … }
""", "Paniers.java", size="sm") + co("warn", "Deux serveurs, deux exécutions", "Avec plusieurs instances, chacune lance la tâche. ShedLock ou un verrou en base laisse passer une seule."))
S.section("Appeler un autre service", fichier("""
@Bean RestClient banque(RestClient.Builder b) {
    var http = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(2)).build();
    var fabrique = new JdkClientHttpRequestFactory(http);
    fabrique.setReadTimeout(Duration.ofSeconds(5));                   // jamais d'attente sans fin
    return b.baseUrl("https://banque.example").requestFactory(fabrique).build();
}

@Retryable(maxRetries = 3, delay = 200, multiplier = 2)               // seulement si l'appel est idempotent
Paiement etat(String reference) {
    return banque.get().uri("/paiements/{r}", reference).retrieve().body(Paiement.class);
}
""", "Banque.java") + co("key", "Prévoir la panne des autres", "Un délai maximal, peu de reprises, et une réponse de secours. Le cours « Plateformes d’API » y consacre un chapitre."))

S.vote("Que faire en premier ?", "La page d’accueil met 900 ms. Quelle est la première action ?", ["Ajouter Redis", "Passer aux microservices", "Mesurer où part le temps", "Doubler la mémoire"], "C", "Souvent, un N + 1 ou un index manquant explique tout. Un cache cacherait le problème sans le régler.")
S.exercise(1, "Ranger", "<p>Dans quel domaine placer : (a) calcul des frais de livraison, (b) envoi du SMS « colis en route », (c) baisse du stock, (d) remboursement ? Les domaines sont catalogue, commande, livraison, paiement et notification.</p>", corr(["(a) livraison, qui donne un prix à la commande", "(b) notification, sur un événement de livraison", "(c) catalogue, par sa porte <code>reserver</code>", "(d) paiement, sur un événement <code>CommandeAnnulee</code>"]), 6)
S.exercise(2, "Un cache dangereux", "<p><code>@Cacheable(\"panier\") Panier monPanier()</code> lit l’identité dans le contexte de sécurité. Quel est le problème ?</p>", corr(["Sans paramètre, la clé est la même pour tout le monde.", "Le premier panier lu est servi à tous les clients : c’est une fuite de données.", "Mettre l’identifiant dans la clé : <code>monPanier(clientId)</code>.", "Et se demander si ce cache est utile : un panier change souvent et se lit vite."]), 6)
S.exercise(3, "Outbox", "<p>Décrivez la table et les étapes pour qu’un email de confirmation parte toujours, même après un arrêt brutal.</p>", corr(["Table <code>evenements(id, type, contenu, cree_le, traite_le)</code>.", "Dans la transaction de la commande : insérer la commande <b>et</b> l’événement.", "Une tâche lit les événements sans <code>traite_le</code>, envoie, puis note la date.", "Un arrêt entre l’envoi et la note provoque un second envoi : le destinataire doit reconnaître un doublon grâce à l’identifiant.", "Garantie obtenue : au moins une fois, jamais zéro."]), 10)
S.section("Projet Souqly · étape 8", project("Mettez de l’ordre et de l’air.", ["Rangez le code par domaine, avec le moins de classes publiques possible.", "Envoyez l’email de commande sur un événement, après validation.", "Mettez en cache la liste des catégories, avec une durée.", "Libérez chaque nuit les paniers abandonnés."],
    "supprimer le paquet <code>notification</code> n’empêche pas de passer commande."), tag="Projet")
S.section("L’essentiel", ul(["Un paquet par domaine, une porte par paquet.", "Un événement annonce un fait ; après la validation, jamais avant.", "Un cache a une clé complète, une durée et une règle d’oubli.", "On mesure avant d’ajouter une pièce."]), tag="Résumé")

QUIZ = [
    ("Quel avantage à ranger par domaine ?", ["Le programme démarre plus vite", "Un changement touche un seul dossier", "Il n’y a plus besoin de tests", "Spring trouve mieux les beans"], 1, "Le code qui change ensemble se trouve ensemble."),
    ("Quand @TransactionalEventListener s’exécute-t-il par défaut ?", ["Avant la première requête SQL", "Après la validation de la transaction", "Même si la transaction échoue", "Au prochain démarrage"], 1, "Une commande annulée n’envoie donc pas d’email."),
    ("Que garantit le patron outbox ?", ["Une livraison unique, sans doublon possible", "Une livraison au moins une fois", "Une réponse plus rapide au client", "Un ordre alphabétique des messages"], 1, "Le destinataire doit savoir ignorer un doublon."),
    ("Quel est le risque d’un cache sans l’identité dans la clé ?", ["Une erreur de compilation", "Servir les données d’un client à un autre", "Garder les données plus longtemps que prévu", "Une base plus lente"], 1, "La clé doit contenir tout ce qui change la réponse."),
    ("Que signifie 202 Accepted ?", ["Le travail a échoué et sera repris ensuite", "Le travail est accepté et se fera ensuite", "La requête doit être répétée", "Le client doit se connecter"], 1, "Le client pourra demander l’état plus tard."),
    ("Une tâche @Scheduled tourne sur trois serveurs. Que se passe-t-il ?", ["Elle s’exécute trois fois", "Spring choisit un serveur", "Elle ne s’exécute pas", "Elle s’exécute une fois sur trois"], 0, "Il faut un verrou partagé pour une exécution unique."),
]
