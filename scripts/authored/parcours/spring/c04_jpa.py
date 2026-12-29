"""Spring Boot · 4 : JPA et Spring Data."""
from sk import *
from spring_base import *

F = {**VOIR, "Entites.java": ENTITES}
R = {"schema.sql": SCHEMA}

S = Session("java-spring-boot", "c04-jpa-et-spring-data", "Parler à la base avec JPA",
            "Entités, dépôts, requêtes et pagination, en gardant un œil sur le SQL produit", part="Les données")

S.section("Des objets d’un côté, des tables de l’autre",
    lead("JPA fait le lien entre vos classes et vos tables. Hibernate est le moteur qui écrit le SQL. C’est très productif, à condition de regarder ce qu’il écrit.")
    + boxes([("Service", "vos règles"), ("Dépôt", "Spring Data"), ("Hibernate", "écrit le SQL"), ("PostgreSQL", "exécute", GREEN)], label="Du service à la base")
    + goals(["écrire une entité et ses relations ;", "obtenir des requêtes depuis un nom de méthode ;", "choisir entre entité et projection ;", "paginer une liste."])
    + caption("Les exemples tournent sur H2, une base en mémoire réglée en mode PostgreSQL. Les lignes « SQL » viennent d’Hibernate."))

S.chapter("Les entités", "Une classe pour une table")
S.section("Écrire une entité", fichier("""
@Entity @Table(name = "produits")
class Produit {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private String nom;
    private BigDecimal prix;
    private int stock;

    @Version private long version;                    // voir le chapitre 5

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "artisan_id")
    private Artisan artisan;

    protected Produit() {}                            // demandé par JPA
    Produit(String nom, BigDecimal prix, int stock, Artisan artisan) { /* … */ }

    void retirer(int q) {
        if (q > stock) throw new IllegalStateException("Stock insuffisant");
        stock -= q;
    }
}
""", "Produit.java") + cols(co("key", "Une vraie classe", "Une entité a un identifiant et change au cours du temps. Un record est immuable : il convient aux DTO, pas aux entités."), co("warn", "Toujours LAZY", "Par défaut, <code>@ManyToOne</code> charge l’artisan à chaque fois. On précise <code>LAZY</code> et on charge la relation quand on en a besoin.")))
S.section("Le dépôt : une interface suffit", spring("""
interface Produits extends JpaRepository<Produit, Long> {
    List<Produit> findByStockGreaterThanOrderByPrixAsc(int minimum);
    boolean existsByNomIgnoreCase(String nom);
}

@RestController
class C {
    private final Produits produits;
    C(Produits p) { produits = p; }

    @GetMapping("/disponibles")
    List<String> disponibles() {
        return produits.findByStockGreaterThanOrderByPrixAsc(4).stream().map(p -> p.getNom() + " " + p.getPrix()).toList();
    }
    @GetMapping("/existe")
    boolean existe(@RequestParam String nom) { return produits.existsByNomIgnoreCase(nom); }
}
""", "Produits.java", ["/disponibles", "/existe?nom=VASE%20BLEU"], files=F, props=SQL_VU, ressources=R) + tbl(["Dans le nom", "Devient"], [["<code>GreaterThan</code>, <code>Between</code>", "<code>&gt; ?</code>, <code>BETWEEN ? AND ?</code>"], ["<code>Containing</code>, <code>IgnoreCase</code>", "<code>LIKE</code>, <code>UPPER(…)</code>"], ["<code>OrderByPrixAsc</code>", "<code>ORDER BY prix</code>"]]) + co("tip", "Au-delà de deux critères", "Un nom de méthode de soixante lettres se lit mal. On passe à <code>@Query</code>."))

S.chapter("Les requêtes", "Demander juste ce qu’il faut")
S.section("@Query et projections", spring("""
record Ligne(Long id, String nom, BigDecimal prix, String artisan) {}
record Resume(String ville, long produits, BigDecimal valeur) {}

interface Produits extends JpaRepository<Produit, Long> {
    @Query("select new ma.souqly.Ligne(p.id, p.nom, p.prix, a.nom) from Produit p join p.artisan a where a.ville = :ville order by p.nom")
    List<Ligne> parVille(@Param("ville") String ville);

    @Query("select new ma.souqly.Resume(a.ville, count(p), sum(p.prix * p.stock)) from Produit p join p.artisan a group by a.ville order by a.ville")
    List<Resume> resume();
}

@RestController
class C {
    private final Produits produits;
    C(Produits p) { produits = p; }
    @GetMapping("/produits") List<Ligne> parVille(@RequestParam String ville) { return produits.parVille(ville); }
    @GetMapping("/resume") List<Resume> resume() { return produits.resume(); }
}
""", "Projections.java", ["/produits?ville=Safi", "/resume"], files=F, props=SQL_VU, ressources=R, max=400) + tbl(["Besoin", "Choisir"], [["modifier un objet, appliquer une règle", "l’entité"], ["afficher une liste", "une projection : moins de colonnes, une seule requête"], ["un rapport complexe", "du SQL natif, ou <code>JdbcClient</code>"]]))
S.section("Paginer", spring("""
record Ligne(Long id, String nom, BigDecimal prix) {}

interface Produits extends JpaRepository<Produit, Long> {
    @Query("select new ma.souqly.Ligne(p.id, p.nom, p.prix) from Produit p")
    Page<Ligne> lignes(Pageable page);
}

@RestController
class C {
    private static final Set<String> TRIS = Set.of("nom", "prix");
    private final Produits produits;
    C(Produits p) { produits = p; }

    @GetMapping("/produits")
    Map<String, Object> liste(@RequestParam(defaultValue = "0") int page, @RequestParam(defaultValue = "nom") String tri) {
        if (!TRIS.contains(tri)) tri = "nom";                      // liste autorisée
        var r = produits.lignes(PageRequest.of(page, 2, Sort.by(tri).and(Sort.by("id"))));
        var rep = new LinkedHashMap<String, Object>();
        rep.put("elements", r.getContent()); rep.put("total", r.getTotalElements()); rep.put("pages", r.getTotalPages());
        return rep;
    }
}
""", "Pagination.java", ["/produits?tri=prix&page=1"], files=F, props=SQL_VU, ressources=R, max=300) + co("info", "Deux requêtes", "<code>Page</code> compte aussi le total. Sur une très grande table, <code>Slice</code> évite ce comptage et dit seulement s’il y a une suite."))
S.section("Quand JPA gêne : JdbcClient", spring("""
record Vente(String nom, BigDecimal prix) {}

@Repository
class Rapport {
    private final JdbcClient jdbc;
    Rapport(JdbcClient jdbc) { this.jdbc = jdbc; }

    List<Vente> plusChers(int n) {
        return jdbc.sql(\"\"\"
                select nom, prix from produits
                order by prix desc limit :n\"\"\")
            .param("n", n).query(Vente.class).list();
    }
}

@RestController
class C {
    private final Rapport rapport;
    C(Rapport r) { rapport = r; }
    @GetMapping("/plus-chers") List<Vente> r() { return rapport.plusChers(2); }
}
""", "Rapport.java", ["/plus-chers"], files=F, props=SQL_VU, ressources=R) + co("key", "Les deux ensemble", "JPA pour le métier, SQL pour les rapports. Les paramètres nommés gardent la protection contre l’injection."))

S.vote("Quelle solution ?", "Une page affiche 24 produits : nom, prix, ville de l’artisan. Que charger ?", ["Les 24 entités et leur artisan complet", "Une projection de trois colonnes", "Toute la table, filtrée en Java", "Une requête par produit"], "B", "On affiche sans modifier : une projection fait une seule requête et transporte peu.")
S.exercise(1, "Recherche par nom", "<p>Écrivez une recherche qui trouve « vase » dans <code>Vase bleu</code>, sans tenir compte des majuscules, triée par prix.</p>", spring("""
interface Produits extends JpaRepository<Produit, Long> {
    List<Produit> findByNomContainingIgnoreCaseOrderByPrix(String texte);
}

@RestController
class C {
    private final Produits produits;
    C(Produits p) { produits = p; }
    @GetMapping("/recherche") List<String> r(@RequestParam String q) {
        return produits.findByNomContainingIgnoreCaseOrderByPrix(q).stream().map(Produit::getNom).toList();
    }
}
""", "Recherche.java", ["/recherche?q=vase", "/recherche?q=LA"], files=F, props=BASE, ressources=R), 8)
S.exercise(2, "Qui a le plus de stock ?", "<p>Écrivez une requête qui rend le nom de chaque artisan et le total de ses pièces en stock, du plus grand au plus petit.</p>", spring("""
record StockArtisan(String nom, long pieces) {}

interface Produits extends JpaRepository<Produit, Long> {
    @Query("select new ma.souqly.StockArtisan(a.nom, sum(p.stock)) from Produit p join p.artisan a group by a.nom order by sum(p.stock) desc")
    List<StockArtisan> stocks();
}

@RestController
class C {
    private final Produits produits;
    C(Produits p) { produits = p; }
    @GetMapping("/stocks") List<StockArtisan> r() { return produits.stocks(); }
}
""", "Stocks.java", ["/stocks"], files=F, props=BASE, ressources=R), 8)
S.exercise(3, "Rendre l’entité en JSON ?", "<p>Un collègue rend directement <code>List&lt;Artisan&gt;</code>, avec ses produits, qui ont chacun un artisan. Que va-t-il se passer ?</p>", corr(["La conversion en JSON suit artisan, produits, artisan, produits… : une boucle sans fin.", "Hors transaction, lire une relation <code>LAZY</code> lance <code>LazyInitializationException</code>.", "La base entière devient un contrat public.", "Solution : un DTO ou une projection. <code>@JsonIgnore</code> ne règle que le premier point."]), 6)
S.section("Projet Souqly · étape 4", project("Branchez l’API Java sur la base Souqly.", ["Lancez PostgreSQL et donnez son adresse par variable d’environnement.", "Écrivez les entités <code>Artisan</code>, <code>Produit</code> et <code>Commande</code>.", "Écrivez la liste paginée avec une projection.", "Affichez le SQL en développement et comptez les requêtes."],
    "la page du catalogue fait au plus deux requêtes, quel que soit le nombre de produits."), tag="Projet")
S.section("L’essentiel", ul(["Une entité porte un identifiant et des règles ; un record sert aux échanges.", "Les relations sont <code>LAZY</code>, et chargées volontairement.", "Une projection pour afficher, une entité pour modifier.", "On regarde toujours le SQL produit."]), tag="Résumé")

QUIZ = [
    ("Quel rôle joue Hibernate ?", ["Il stocke les données sur le disque", "Il écrit le SQL à partir des entités", "Il sert les pages HTML", "Il chiffre les mots de passe"], 1, "C’est le moteur derrière JPA."),
    ("Pourquoi préciser LAZY sur @ManyToOne ?", ["Le chargement est immédiat par défaut", "LAZY rend la colonne facultative", "JPA l’exige pour compiler", "LAZY crée un index sur la colonne"], 0, "Sans cette précision, la relation est chargée même quand elle ne sert pas."),
    ("Que choisir pour afficher une liste ?", ["Une entité avec toutes ses relations", "Une projection avec les colonnes utiles", "Une procédure stockée", "Un fichier CSV"], 1, "On transporte moins et on évite les requêtes cachées."),
    ("Que fait Page de plus que Slice ?", ["Elle trie les lignes", "Elle compte le total", "Elle met la page en cache", "Elle supprime les doublons"], 1, "Ce comptage est une requête supplémentaire."),
    ("Pourquoi limiter les tris à une liste autorisée ?", ["Pour traduire les colonnes", "Pour que le client ne choisisse pas n’importe quel champ", "Parce que Sort n’accepte que deux champs", "Pour que la base n’ait plus besoin d’index sur ces colonnes"], 1, "Trier sur un champ privé révèle son ordre, et sur un champ sans index coûte cher."),
    ("Pourquoi un record ne convient-il pas à une entité ?", ["Il est trop lent", "Il est immuable et sans constructeur vide", "Il ne peut pas contenir de BigDecimal", "Il est réservé aux tests"], 1, "JPA crée l’objet vide puis le remplit, et suit ses changements."),
]
