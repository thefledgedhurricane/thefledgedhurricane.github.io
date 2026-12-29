"""Spring Boot · 5 : transactions, N+1, verrouillage, Flyway."""
from sk import *
from spring_base import *

F = {**VOIR, "Entites.java": ENTITES}
R = {"schema.sql": SCHEMA}

S = Session("java-spring-boot", "c05-transactions-et-migrations", "Transactions, N+1 et migrations",
            "Tout ou rien, sans requêtes cachées, avec un schéma versionné", part="Les données")

S.section("Trois pièges qui n’apparaissent qu’en production",
    lead("Avec trois produits et un seul utilisateur, tout marche. Puis viennent mille produits, deux clients au même instant et un schéma à modifier sans arrêter le site.")
    + tbl(["Piège", "Symptôme", "Remède"], [["une opération à moitié faite", "commande payée, stock inchangé", "<code>@Transactional</code>"], ["N + 1 requêtes", "une page lente, une base surchargée", "charger la relation en une fois"], ["deux ventes simultanées", "un stock faux", "verrou optimiste"], ["un schéma modifié à la main", "« chez moi, ça marche »", "migrations Flyway"]])
    + goals(["délimiter une transaction ;", "reconnaître et corriger un N + 1 ;", "gérer deux écritures simultanées ;", "faire évoluer le schéma sans risque."]))

S.chapter("Les transactions", "Tout, ou rien")
S.section("@Transactional sur le service", spring("""
interface Produits extends JpaRepository<Produit, Long> {}

@Service
class Vente {
    private final Produits produits;
    Vente(Produits p) { produits = p; }

    @Transactional
    void vendre(Map<Long, Integer> panier) {
        panier.forEach((id, q) -> produits.findById(id).orElseThrow().retirer(q));
    }                                              // pas de save : JPA voit les changements

    @Transactional(readOnly = true)
    Map<String, Integer> stocks() {
        return produits.findAll().stream().collect(Collectors.toMap(Produit::getNom, Produit::getStock, (a, b) -> a, TreeMap::new));
    }
}

@RestController
class C {
    private final Vente vente;
    C(Vente v) { vente = v; }
    @PostMapping("/ventes") String v(@RequestBody TreeMap<Long, Integer> panier) {
        try { vente.vendre(panier); return "vendu"; } catch (IllegalStateException e) { return "annulé : " + e.getMessage(); }
    }
    @GetMapping("/stocks") Map<String, Integer> s() { return vente.stocks(); }
}
""", "Vente.java", ["/stocks", {"m": "POST", "p": "/ventes", "json": {"1": 1, "2": 2}}, {"m": "POST", "p": "/ventes", "json": {"1": 1, "5": 1}, "note": "plateau épuisé"}, "/stocks"], files=F, props=BASE, ressources=R)
    + co("key", "Le tapis de la seconde vente est revenu", "L’exception annule toute la transaction. Le stock n’a baissé qu’une fois."))
S.section("Trois façons de perdre la transaction", tbl(["Erreur", "Ce qui se passe"], [["appeler <code>this.vendre()</code> depuis la même classe", "l’appel ne passe pas par Spring : pas de transaction"], ["lancer une exception vérifiée (<code>IOException</code>)", "par défaut, la transaction est validée. Ajouter <code>rollbackFor</code>"], ["attraper l’exception dans la méthode", "Spring ne la voit pas et valide"]]) + co("warn", "Rien de lent à l’intérieur", "Un appel à la banque ou un email dans la transaction garde une connexion et des verrous. On valide d’abord, on appelle ensuite."))

S.chapter("N + 1", "La requête qui se multiplie")
S.section("Le voir", spring("""
interface Artisans extends JpaRepository<Artisan, Long> {}

@RestController
class C {
    private final Artisans artisans;
    C(Artisans a) { artisans = a; }

    @GetMapping("/artisans")
    @Transactional(readOnly = true)
    List<String> liste() {
        return artisans.findAll().stream().map(a -> a.getNom() + " : " + a.getProduits().size()).toList();
    }
}
""", "Artisans.java", ["/artisans"], files=F, props=SQL_VU, ressources=R) + caption("Trois artisans : une requête pour la liste, puis une par artisan. Avec 500 artisans, 501 requêtes."))
S.section("Le corriger", spring("""
interface Artisans extends JpaRepository<Artisan, Long> {
    @EntityGraph(attributePaths = "produits")
    List<Artisan> findAllByOrderByNom();
}

@RestController
class C {
    private final Artisans artisans;
    C(Artisans a) { artisans = a; }

    @GetMapping("/artisans")
    List<String> liste() {
        return artisans.findAllByOrderByNom().stream().map(a -> a.getNom() + " : " + a.getProduits().size()).toList();
    }
}
""", "Artisans.java", ["/artisans"], files=F, props=SQL_VU, ressources=R) + tbl(["Solution", "Quand"], [["<code>@EntityGraph</code> ou <code>join fetch</code>", "on a besoin des objets liés"], ["une projection avec <code>count</code>", "on veut seulement un nombre"], ["<code>default_batch_fetch_size: 50</code>", "filet de sécurité : les relations arrivent par paquets"]]) + co("tip", "Coupez open-in-view", "<code>spring.jpa.open-in-view: false</code>. Les requêtes cachées pendant la conversion en JSON deviennent des erreurs visibles, dès le développement."))

S.chapter("Deux clients en même temps", "Le verrou optimiste")
S.section("@Version refuse l’écriture périmée", spring("""
record Changement(@NotNull BigDecimal prix, long version) {}
interface Produits extends JpaRepository<Produit, Long> {}

@RestController
class C {
    private final Produits produits;
    C(Produits p) { produits = p; }

    @PutMapping("/produits/{id}/prix")
    @Transactional
    ResponseEntity<?> prix(@PathVariable long id, @RequestBody Changement d) {
        var p = produits.findById(id).orElseThrow();
        if (p.getVersion() != d.version())
            return ResponseEntity.status(409).body(Map.of("message", "Modifié entre-temps", "version", p.getVersion()));
        p.setPrix(d.prix());
        produits.flush();
        return ResponseEntity.ok(Map.of("version", p.getVersion()));
    }
}
""", "Prix.java", [{"m": "PUT", "p": "/produits/2/prix", "json": {"prix": 95, "version": 0}, "note": "Amina"}, {"m": "PUT", "p": "/produits/2/prix", "json": {"prix": 80, "version": 0}, "note": "Driss, page ouverte avant"}], files=F, props=SQL_VU, ressources=R, max=200)
    + co("key", "La version est aussi dans le UPDATE", "<code>where id=? and version=?</code> : si deux transactions passent le contrôle ensemble, une seule modifie la ligne. L’autre reçoit une exception."))

S.chapter("Les migrations", "Le schéma dans Git")
S.section("Flyway applique les fichiers dans l’ordre", spring("""
@RestController
class C {
    private final JdbcClient jdbc;
    C(JdbcClient j) { jdbc = j; }

    @GetMapping("/migrations")
    List<String> m() {
        return jdbc.sql("select \\"version\\" || ' ' || \\"description\\" from \\"flyway_schema_history\\" where \\"version\\" is not null order by \\"installed_rank\\"").query(String.class).list();
    }
}
""", "Migrations.java", ["/migrations"], files=OUVERT, props={"spring.flyway.enabled": "true", "spring.jpa.hibernate.ddl-auto": "none"},
    ressources={"db/migration/V1__schema_initial.sql": SCHEMA, "db/migration/V2__ajouter_description.sql": "alter table produits add column description varchar(2000);", "db/migration/V3__index_artisan.sql": "create index produits_artisan on produits (artisan_id);"})
    + fichier("""
src/main/resources/db/migration/
  V1__schema_initial.sql
  V2__ajouter_description.sql      -- alter table produits add column description varchar(2000);
  V3__index_artisan.sql            -- create index produits_artisan on produits (artisan_id);
""", "dossier", size="sm", lang="text") + cols(co("warn", "Jamais modifier une migration partie", "Flyway compare une empreinte du fichier. On corrige avec un nouveau fichier."), co("warn", "ddl-auto: update", "Pratique le premier jour, dangereux ensuite. En production : <code>validate</code> ou <code>none</code>.")))
S.section("Renommer une colonne sans arrêt", corr(["Ajouter la nouvelle colonne, vide permise.", "Livrer un code qui écrit dans les deux et lit l’ancienne.", "Copier les anciennes valeurs, par lots.", "Livrer un code qui lit la nouvelle.", "Supprimer l’ancienne, dans une livraison suivante."]) + co("info", "Pourquoi tant d’étapes ?", "Pendant une livraison, l’ancienne et la nouvelle version tournent ensemble. Le schéma doit convenir aux deux."))

S.vote("Combien de requêtes ?", "Une page liste 50 commandes et affiche le nom du client de chacune, relation LAZY, sans précaution. Tous les clients sont différents.", ["1", "2", "51", "2500"], "C", "Une pour les commandes, puis une par client. Un <code>join fetch</code> ramène à une seule.")
S.exercise(1, "Un compte exact, sans N + 1", "<p>Rendez, pour chaque artisan, son nom et son nombre de produits, en une requête et sans charger les produits.</p>", spring("""
record Compte(String nom, long produits) {}

interface Artisans extends JpaRepository<Artisan, Long> {
    @Query("select new ma.souqly.Compte(a.nom, count(p)) from Artisan a left join a.produits p group by a.id, a.nom order by a.nom")
    List<Compte> comptes();
}

@RestController
class C {
    private final Artisans artisans;
    C(Artisans a) { artisans = a; }
    @GetMapping("/comptes") List<Compte> c() { return artisans.comptes(); }
}
""", "Comptes.java", ["/comptes"], files=F, props=SQL_VU, ressources=R) + "<p>Le <code>left join</code> garde les artisans sans produit.</p>", 10)
S.exercise(2, "Vendre sans lire", "<p>Retirez du stock en une seule instruction, sûre même avec deux clients simultanés.</p>", spring("""
interface Produits extends JpaRepository<Produit, Long> {
    @Modifying
    @Query("update Produit p set p.stock = p.stock - :q where p.id = :id and p.stock >= :q")
    int retirer(@Param("id") long id, @Param("q") int q);
}

@RestController
class C {
    private final Produits produits;
    C(Produits p) { produits = p; }
    @PostMapping("/produits/{id}/retrait") @Transactional
    ResponseEntity<String> r(@PathVariable long id, @RequestParam int q) {
        return produits.retirer(id, q) == 1 ? ResponseEntity.ok("retiré") : ResponseEntity.status(409).body("stock insuffisant");
    }
}
""", "Retrait.java", [{"m": "POST", "p": "/produits/4/retrait?q=4"}, {"m": "POST", "p": "/produits/4/retrait?q=4"}], files=F, props=SQL_VU, ressources=R) + "<p>La base vérifie et modifie dans la même instruction. Le nombre de lignes touchées dit si la vente est possible.</p>", 10)
S.exercise(3, "L’ordre des opérations", "<p>Une méthode transactionnelle : (1) crée la commande, (2) appelle la banque, (3) retire le stock, (4) envoie un email. Que changer ?</p>", corr(["L’appel à la banque peut durer dix secondes, verrous gardés. Si le stock manque ensuite, l’argent est déjà pris.", "Première transaction : créer la commande « en attente » et réserver le stock.", "Hors transaction : demander le paiement, avec une clé d’idempotence.", "Seconde transaction : marquer « payée », ou libérer le stock.", "L’email part après la validation, par un événement (chapitre 8)."]), 10)
S.section("Projet Souqly · étape 5", project("Rendez les commandes fiables.", ["Écrivez <code>passerCommande</code> dans une seule transaction.", "Ajoutez un test : un panier avec un produit épuisé ne change aucun stock.", "Comptez les requêtes de chaque page et corrigez les N + 1.", "Remplacez la création automatique du schéma par Flyway."],
    "supprimer la base et relancer l’application recrée le même schéma, sans aucune action à la main."), tag="Projet")
S.section("L’essentiel", ul(["<code>@Transactional</code> se place sur le service, autour d’un travail court.", "Lire le SQL révèle les N + 1 ; <code>@EntityGraph</code> ou une projection les corrige.", "<code>@Version</code> protège des écritures périmées.", "Chaque changement de schéma est un fichier versionné."]), tag="Résumé")

QUIZ = [
    ("Que devient la transaction si une RuntimeException sort de la méthode ?", ["Elle est validée", "Elle est annulée", "Elle est mise en pause", "Elle est relancée trois fois"], 1, "Les exceptions non vérifiées provoquent l’annulation."),
    ("Pourquoi this.vendre() n’ouvre-t-il pas de transaction ?", ["Une transaction ne s’ouvre que depuis un contrôleur annoté", "L’appel ne passe pas par l’objet géré par Spring", "this est interdit dans un service", "Il manque un paramètre à la méthode"], 1, "La transaction est ajoutée par un intermédiaire placé autour du bean."),
    ("Qu’est-ce que le problème N + 1 ?", ["Une page de trop dans la pagination", "Une requête pour la liste, puis une par élément", "Un index en double", "Une connexion qui reste ouverte"], 1, "Le nombre de requêtes grandit avec le nombre de lignes."),
    ("Que fait @Version ?", ["Elle date la dernière lecture", "Elle refuse d’écraser une modification plus récente", "Elle garde toutes les anciennes valeurs", "Elle numérote les livraisons de l’API"], 1, "Le UPDATE vérifie le numéro lu au départ."),
    ("Une migration déjà appliquée contient une erreur. Que faire ?", ["Corriger le fichier d’origine", "Ajouter une nouvelle migration", "Effacer l’historique de Flyway", "Modifier la base de production à la main"], 1, "L’historique doit rester identique partout."),
    ("Pourquoi ne pas appeler la banque dans la transaction ?", ["Les transactions interdisent le réseau", "Elle garderait verrous et connexion pendant l’attente", "La banque refuse les appels Java", "La base annulerait le paiement en cas de coupure réseau"], 1, "Une transaction doit rester courte."),
]
