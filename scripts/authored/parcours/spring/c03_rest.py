"""Spring Boot · 3 : API REST, DTO, validation, erreurs."""
from sk import *
from spring_base import OUVERT

DEPOT = {**OUVERT, "Catalogue.java": """
@org.springframework.stereotype.Component class Catalogue {
  final Map<Long, Produit> produits = new TreeMap<>(Map.of(1L, new Produit(1, "Tapis berbère", new BigDecimal("1200.00"), 3, 7), 4L, new Produit(4, "Vase bleu", new BigDecimal("90.00"), 12, 2)));
  Optional<Produit> un(long id) { return Optional.ofNullable(produits.get(id)); }
  Produit ajouter(String nom, BigDecimal prix, int stock) { var p = new Produit(produits.size() + 3, nom, prix, stock, 2); produits.put(p.id(), p); return p; }
}
record Produit(long id, String nom, BigDecimal prix, int stock, long artisanId) {}"""}

S = Session("java-spring-boot", "c03-api-rest-et-validation", "Une API REST propre",
            "Routes, objets d’échange, validation et erreurs au format standard", part="Construire l’API")

S.section("Ne montrez pas votre base au monde",
    lead("Une équipe rend directement ses objets <code>Client</code> en JSON. Un jour, elle ajoute le champ <code>motDePasseHache</code> à la classe. Le lendemain, il est public.")
    + boxes([("Requête", "JSON du client"), ("DTO d’entrée", "validé"), ("Service", "règles"), ("DTO de sortie", "choisi"), ("Réponse", "JSON", GREEN)], label="Du JSON reçu au JSON rendu")
    + co("def", "DTO, objet d’échange", "Un record écrit pour une requête ou une réponse. Il dit exactement ce qui entre et ce qui sort.")
    + goals(["écrire les routes d’une ressource ;", "séparer entrée, domaine et sortie ;", "valider avec des annotations ;", "rendre des erreurs au format <code>ProblemDetail</code>."]))

S.chapter("Les routes", "Lire, créer, répondre avec le bon code")
S.section("Lire et créer", spring("""
record NouveauProduit(String nom, BigDecimal prix, int stock) {}
record ProduitVue(long id, String nom, BigDecimal prix, boolean disponible) {
    static ProduitVue de(Produit p) { return new ProduitVue(p.id(), p.nom(), p.prix(), p.stock() > 0); }
}

@RestController
@RequestMapping("/api/produits")
class ProduitController {
    private final Catalogue catalogue;
    ProduitController(Catalogue catalogue) { this.catalogue = catalogue; }

    @GetMapping("/{id}")
    ResponseEntity<ProduitVue> un(@PathVariable long id) {
        return ResponseEntity.of(catalogue.un(id).map(ProduitVue::de));      // 200 ou 404
    }

    @PostMapping
    ResponseEntity<ProduitVue> creer(@RequestBody NouveauProduit d) {
        var p = catalogue.ajouter(d.nom(), d.prix(), d.stock());
        var adresse = ServletUriComponentsBuilder.fromCurrentRequest().path("/{id}").buildAndExpand(p.id()).toUri();
        return ResponseEntity.created(adresse).body(ProduitVue.de(p));       // 201 et Location
    }
}
""", "ProduitController.java", ["/api/produits/4", "/api/produits/99", {"m": "POST", "p": "/api/produits", "json": {"nom": "Bol", "prix": 35, "stock": 6}}], files=DEPOT, entetes=["Location"]) + caption("Le stock exact et l’artisan restent dans l’API. Le client reçoit seulement <code>disponible</code>."))
S.section("D’où viennent les paramètres ?", tbl(["Annotation", "Source", "Exemple"], [["<code>@PathVariable</code>", "le chemin", "<code>/produits/4</code>"], ["<code>@RequestParam</code>", "la chaîne de requête", "<code>?ville=Fès&amp;page=2</code>"], ["<code>@RequestBody</code>", "le corps JSON", "<code>{ \"nom\": \"Bol\" }</code>"], ["<code>@RequestHeader</code>", "un en-tête", "<code>Idempotency-Key</code>"]]) + co("tip", "Une conversion ratée donne 400", "<code>/produits/abc</code> avec un <code>long id</code> : Spring répond 400 sans appeler votre méthode."))

S.chapter("Valider", "Des règles écrites à côté des données")
VALIDE = """
record NouveauProduit(
    @NotBlank(message = "Le nom est obligatoire") @Size(max = 80) String nom,
    @NotNull @Positive(message = "Le prix doit être positif") @Digits(integer = 8, fraction = 2) BigDecimal prix,
    @PositiveOrZero int stock) {}
"""
S.section("@Valid déclenche les contrôles", spring(VALIDE + """
@RestController
class ProduitController {
    @PostMapping("/api/produits")
    NouveauProduit creer(@Valid @RequestBody NouveauProduit d) { return d; }
}

@RestControllerAdvice
class Erreurs {
    @ExceptionHandler(MethodArgumentNotValidException.class)
    ProblemDetail invalide(MethodArgumentNotValidException e) {
        var p = ProblemDetail.forStatusAndDetail(HttpStatus.valueOf(422), "Certaines valeurs sont refusées");
        p.setTitle("Valeurs refusées");
        p.setProperty("erreurs", e.getFieldErrors().stream()
            .map(f -> Map.of("champ", f.getField(), "message", f.getDefaultMessage()))
            .sorted(Comparator.comparing(m -> m.get("champ"))).toList());
        return p;
    }
}
""", "Validation.java", [{"m": "POST", "p": "/api/produits", "json": {"nom": "Bol", "prix": 35, "stock": 6}}, {"m": "POST", "p": "/api/produits", "json": {"nom": " ", "prix": -5, "stock": 1}}], files=OUVERT, max=400, entetes=["Content-Type"]) + co("warn", "Oublier @Valid", "Sans lui, les annotations du record ne servent à rien et tout passe. Un test avec une valeur fausse vous protège de cet oubli."))
S.section("Votre propre règle", spring("""
@Constraint(validatedBy = TelephoneMarocain.Controle.class)
@Retention(RetentionPolicy.RUNTIME)
@interface TelephoneMarocain {
    String message() default "Numéro attendu : 06…, 07… ou +212…";
    Class<?>[] groups() default {};
    Class<? extends Payload>[] payload() default {};

    class Controle implements ConstraintValidator<TelephoneMarocain, String> {
        public boolean isValid(String v, ConstraintValidatorContext c) {
            return v == null || v.replace(" ", "").matches("(0|\\\\+212)[5-7]\\\\d{8}");   // null : l'affaire de @NotNull
        }
    }
}

record Contact(@TelephoneMarocain String telephone) {}

@RestController
class ContactController {
    private final Validator validateur;
    ContactController(Validator v) { validateur = v; }

    @GetMapping("/essai")
    Map<String, String> essai() {
        var r = new TreeMap<String, String>();
        for (var t : List.of("06 12 34 56 78", "+212612345678", "123"))
            r.put(t, validateur.validate(new Contact(t)).stream().map(ConstraintViolation::getMessage).findFirst().orElse("accepté"));
        return r;
    }
}
""", "TelephoneMarocain.java", ["/essai"], files=OUVERT))

S.chapter("Les erreurs", "Un seul endroit, un seul format")
S.section("Exceptions du métier et ProblemDetail", spring("""
class Introuvable extends RuntimeException { Introuvable(String m) { super(m); } }
class StockInsuffisant extends RuntimeException {
    final int disponible;
    StockInsuffisant(int disponible) { super("Stock insuffisant"); this.disponible = disponible; }
}

@RestController
class VenteController {
    private final Catalogue catalogue;
    VenteController(Catalogue c) { catalogue = c; }

    @PostMapping("/api/produits/{id}/vente")
    String vendre(@PathVariable long id, @RequestParam int quantite) {
        var p = catalogue.un(id).orElseThrow(() -> new Introuvable("Produit " + id + " introuvable"));
        if (p.stock() < quantite) throw new StockInsuffisant(p.stock());
        if (quantite == 0) throw new IllegalStateException("table produits, colonne x");   // un bug
        return "vendu";
    }
}

@RestControllerAdvice
class Erreurs {
    @ExceptionHandler ProblemDetail e(Introuvable e) { return ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND, e.getMessage()); }
    @ExceptionHandler ProblemDetail e(StockInsuffisant e) {
        var p = ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT, e.getMessage());
        p.setProperty("disponible", e.disponible);
        return p;
    }
    @ExceptionHandler ProblemDetail bug(Exception e) {
        System.out.println("[journal] " + e.getMessage());                    // le détail reste chez nous
        return ProblemDetail.forStatusAndDetail(HttpStatus.INTERNAL_SERVER_ERROR, "Erreur interne");
    }
}
""", "Erreurs.java", [{"m": "POST", "p": "/api/produits/99/vente?quantite=1"}, {"m": "POST", "p": "/api/produits/4/vente?quantite=50"}, {"m": "POST", "p": "/api/produits/4/vente?quantite=0"}], files=DEPOT) + co("def", "ProblemDetail", "Le format standard des erreurs HTTP (RFC 9457) : <code>type</code>, <code>title</code>, <code>status</code>, <code>detail</code>, plus vos champs."))
S.section("Ne pas avaler les erreurs du cadre", tbl(["Situation", "Réponse correcte", "Avec un attrape-tout maladroit"], [["JSON coupé", "400", "500"], ["mauvaise méthode", "405", "500"], ["route inconnue", "404", "500"]]) + co("key", "Étendre ResponseEntityExceptionHandler", "Cette classe de Spring traite déjà les erreurs du protocole, au format <code>ProblemDetail</code>. Votre classe <code>@RestControllerAdvice</code> l’étend et n’ajoute que les erreurs du métier."))

S.vote("Quel objet rendre ?", "La classe <code>Client</code> contient nom, email, mot de passe haché et date de naissance. Que rend <code>GET /moi</code> ?", ["Client, avec @JsonIgnore sur le mot de passe", "Un record MonProfil(nom, email)", "Une Map remplie à la main", "Client, le navigateur filtrera"], "B", "La liste est ce que l’on autorise. Avec @JsonIgnore, chaque nouveau champ devient public si on oublie l’annotation.")
S.exercise(1, "Modifier un prix", "<p>Écrivez <code>PATCH /api/produits/{id}/prix</code>. Le prix est positif et ne change pas de plus de 50 % en une fois.</p>", spring("""
record NouveauPrix(@NotNull @Positive BigDecimal prix) {}

@RestController
class PrixController {
    private final Catalogue catalogue;
    PrixController(Catalogue c) { catalogue = c; }

    @PatchMapping("/api/produits/{id}/prix")
    ResponseEntity<?> changer(@PathVariable long id, @Valid @RequestBody NouveauPrix d) {
        var p = catalogue.un(id).orElse(null);
        if (p == null) return ResponseEntity.notFound().build();
        var ecart = d.prix().subtract(p.prix()).abs();
        if (ecart.multiply(BigDecimal.TWO).compareTo(p.prix()) > 0)
            return ResponseEntity.unprocessableContent().body(ProblemDetail.forStatusAndDetail(HttpStatus.valueOf(422), "Changement supérieur à 50 %"));
        return ResponseEntity.ok(Map.of("id", id, "prix", d.prix()));
    }
}
""", "PrixController.java", [{"m": "PATCH", "p": "/api/produits/4/prix", "json": {"prix": 110}}, {"m": "PATCH", "p": "/api/produits/4/prix", "json": {"prix": 900}}], files=DEPOT), 12)
S.exercise(2, "Trouver les fautes", "<p>Que corriger dans cette route ?</p>" + fichier("""
@GetMapping("/supprimerProduit")
public String suppr(@RequestParam long id) {
    depot.deleteById(id);
    return "OK";
}
""", "ProduitController.java", size="sm"), corr(["Un GET ne doit rien modifier : un robot ou un préchargement supprimerait des produits. Il faut <code>DELETE /api/produits/{id}</code>.", "Le verbe n’a pas sa place dans l’adresse.", "Aucun contrôle de droit : qui peut supprimer ?", "La réponse attendue est 204, sans corps."]), 6)
S.exercise(3, "Le même contrat qu’en Node.js", "<p>L’API Express du cours précédent et celle-ci doivent rendre la même erreur 422. Comment le vérifier sans relire les deux codes ?</p>", corr(["Écrire le contrat une fois, en OpenAPI.", "Lancer les mêmes requêtes contre les deux serveurs et comparer statut, type de contenu et champs.", "Mettre ces requêtes dans la CI : un écart fait échouer la construction."]), 6)
S.section("Projet Souqly · étape 3", project("Écrivez l’API du catalogue en Java.", ["Créez les routes de lecture, d’ajout et de modification des produits.", "Écrivez un DTO d’entrée et un DTO de sortie.", "Validez chaque entrée.", "Étendez <code>ResponseEntityExceptionHandler</code> et ajoutez vos erreurs."],
    "JSON coupé, champ faux, produit absent : trois réponses 4xx claires, aucun 500."), tag="Projet")
S.section("L’essentiel", ul(["Un DTO d’entrée, un DTO de sortie : la base reste cachée.", "<code>@Valid</code> déclenche les règles ; sans lui, rien n’est vérifié.", "Le service lance une exception du métier, un seul endroit la traduit.", "<code>ProblemDetail</code> est le format commun des erreurs."]), tag="Résumé")

QUIZ = [
    ("Que se passe-t-il si l’on oublie @Valid ?", ["Les champs invalides sont mis à null", "Les données sont acceptées sans contrôle", "La réponse est toujours 422", "Seul @NotBlank est vérifié"], 1, "Les annotations du record ne sont lues que si la validation est demandée."),
    ("Que rend ResponseEntity.of(Optional.empty()) ?", ["200 avec null", "204 sans corps", "404", "500"], 2, "La méthode choisit entre 200 et 404."),
    ("Quel est l’intérêt principal d’un DTO de sortie ?", ["Il contient toujours les mêmes champs que l’entité", "Il choisit ce que le client peut voir", "Il évite d’écrire des tests", "Il remplace la validation"], 1, "Un champ ajouté au domaine ne devient pas public par accident."),
    ("Où traduire « stock insuffisant » en 409 ?", ["Dans chaque méthode du contrôleur", "Dans une classe @RestControllerAdvice", "Dans la base", "Dans le navigateur"], 1, "Un seul endroit donne un format constant."),
    ("Que répondre après une création réussie ?", ["200 et le texte OK", "201 et l’en-tête Location", "204 et le nouvel objet", "302 vers la liste"], 1, "201 annonce la création, Location donne l’adresse."),
    ("Pourquoi un GET ne doit-il pas supprimer ?", ["GET est limité à 100 appels", "Un robot ou un préchargement peut l’appeler", "GET n’accepte pas de paramètre", "La réponse d’un GET ne peut pas être vide"], 1, "GET est défini comme une lecture, que tout logiciel peut répéter."),
]
