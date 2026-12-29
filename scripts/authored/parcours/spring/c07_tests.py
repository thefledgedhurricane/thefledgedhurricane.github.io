"""Spring Boot · 7 : tester."""
from sk import *
from spring_base import *

SERVICE = """
interface Produits extends JpaRepository<Produit, Long> {}

@Service
class Vente {
    private final Produits produits;
    Vente(Produits p) { produits = p; }
    @Transactional int vendre(long id, int q) {
        var p = produits.findById(id).orElseThrow(() -> new NoSuchElementException("Produit " + id + " introuvable"));
        p.retirer(q);
        return p.getStock();
    }
}

@RestController
class VenteController {
    private final Vente vente;
    VenteController(Vente v) { vente = v; }
    @PostMapping("/api/produits/{id}/vente") Map<String, Integer> v(@PathVariable long id, @RequestParam int q) { return Map.of("stock", vente.vendre(id, q)); }
    @ExceptionHandler ProblemDetail e(IllegalStateException e) { return ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT, e.getMessage()); }
}
"""
F = {**OUVERT, "Entites.java": ENTITES, "Vente.java": SERVICE}
R = {"schema.sql": SCHEMA}

S = Session("java-spring-boot", "c07-tester-une-application-spring", "Tester une application Spring",
            "Tests unitaires, tests de tranche, vraie base avec Testcontainers", part="Sécuriser et vérifier")

S.section("Quel test pour quelle question ?",
    lead("Lancer toute l’application pour vérifier une multiplication prend dix secondes de trop. Simuler la base pour vérifier du SQL ne prouve rien. On choisit le plus petit test qui répond à la question.")
    + tbl(["Question", "Test", "Démarre"], [["Ma règle est-elle juste ?", "JUnit seul", "rien"], ["Ma route rend-elle le bon JSON ?", "<code>@WebMvcTest</code>", "la couche web"], ["Ma requête SQL est-elle juste ?", "<code>@DataJpaTest</code>", "la couche des données"], ["Tout marche-t-il ensemble ?", "<code>@SpringBootTest</code>", "l’application entière"]])
    + goals(["écrire un test qui se lit comme une phrase ;", "tester une route sans lancer de serveur ;", "tester les droits ;", "utiliser une vraie base PostgreSQL."]))

S.chapter("Tester une règle", "JUnit, AssertJ et Mockito")
S.section("Un test unitaire", spring("""
class ProduitTest {
    private final Produit vase = new Produit("Vase", new BigDecimal("90"), 3, null);

    @Test @DisplayName("retirer diminue le stock")
    void retirer() {
        vase.retirer(2);
        assertThat(vase.getStock()).isEqualTo(1);
    }

    @Test @DisplayName("retirer trop est refusé, et ne change rien")
    void retirerTrop() {
        assertThatThrownBy(() -> vase.retirer(4))
            .isInstanceOf(IllegalStateException.class).hasMessage("Stock insuffisant");
        assertThat(vase.getStock()).isEqualTo(3);
    }
}
""", "ProduitTest.java", files=F, tests="ProduitTest", size="sm") + co("key", "Pas d’annotation Spring", "La règle est dans une classe ordinaire : le test dure quelques millisecondes. Mettez-y le plus de règles possible."))
S.section("Remplacer un voisin avec Mockito", spring("""
class VenteTest {
    private final Produits produits = mock(Produits.class);
    private final Vente vente = new Vente(produits);

    @Test @DisplayName("vendre rend le stock restant")
    void vendre() {
        when(produits.findById(1L)).thenReturn(Optional.of(new Produit("Bol", new BigDecimal("35"), 10, null)));
        assertThat(vente.vendre(1, 4)).isEqualTo(6);
    }

    @Test @DisplayName("un produit absent est signalé")
    void absent() {
        when(produits.findById(9L)).thenReturn(Optional.empty());
        assertThatThrownBy(() -> vente.vendre(9, 1)).hasMessageContaining("introuvable");
    }
}
""", "VenteTest.java", files=F, tests="VenteTest", size="sm") + co("warn", "Simuler peu", "Un test qui simule cinq objets répète le code au lieu de le vérifier. Si la préparation est plus longue que le test, passez au niveau supérieur."))

S.chapter("Tester une tranche", "La route, puis les données")
S.section("La couche web", spring("""
@WebMvcTest(VenteController.class)
@Import(Securite.class)                             // nos règles d'accès, sinon celles par défaut
class VenteControllerTest {
    @Autowired MockMvcTester mvc;
    @MockitoBean Vente vente;                       // le vrai service n'est pas chargé

    @Test @DisplayName("vente réussie : 200 et le stock restant")
    void reussie() {
        when(vente.vendre(4, 2)).thenReturn(10);
        assertThat(mvc.post().uri("/api/produits/4/vente?q=2"))
            .hasStatusOk().bodyJson().extractingPath("$.stock").isEqualTo(10);
    }

    @Test @DisplayName("stock insuffisant : 409")
    void conflit() {
        when(vente.vendre(4, 99)).thenThrow(new IllegalStateException("Stock insuffisant"));
        assertThat(mvc.post().uri("/api/produits/4/vente?q=99"))
            .hasStatus(409).bodyJson().extractingPath("$.detail").isEqualTo("Stock insuffisant");
    }

    @Test @DisplayName("quantité illisible : 400")
    void illisible() {
        assertThat(mvc.post().uri("/api/produits/4/vente?q=deux")).hasStatus(400);
    }
}
""", "VenteControllerTest.java", files=F, tests="VenteControllerTest") + co("warn", "403 partout ?", "Ce test ne charge pas vos classes <code>@Configuration</code>. Sans <code>@Import(Securite.class)</code>, Spring Security applique ses règles par défaut et refuse chaque POST."))
S.section("Les droits aussi se testent", spring("""
@WebMvcTest(AdminController.class)
@Import(Regles.class)
class AdminTest {
    @Autowired MockMvcTester mvc;

    @Test @DisplayName("visiteur : 401")
    void visiteur() { assertThat(mvc.get().uri("/admin/clients")).hasStatus(401); }

    @Test @WithMockUser(roles = "CLIENT") @DisplayName("client : 403")
    void client() { assertThat(mvc.get().uri("/admin/clients")).hasStatus(403); }

    @Test @WithMockUser(roles = "ADMIN") @DisplayName("administrateur : 200")
    void admin() { assertThat(mvc.get().uri("/admin/clients")).hasStatusOk(); }
}
""", "AdminTest.java", files={"Admin.java": """
@RestController class AdminController { @GetMapping("/admin/clients") String c() { return "clients"; } }
@Configuration class Regles { @Bean SecurityFilterChain f(HttpSecurity h) throws Exception { return h.authorizeHttpRequests(a -> a.requestMatchers("/admin/**").hasRole("ADMIN").anyRequest().authenticated()).httpBasic(Customizer.withDefaults()).build(); } }"""}, tests="AdminTest", size="sm") + co("tip", "Trois tests par route protégée", "Sans identité, avec le mauvais rôle, avec le bon. C’est peu de code, et cela attrape l’oubli le plus coûteux."))
S.section("La couche des données", spring("""
@DataJpaTest
class ProduitsTest {
    @Autowired Produits produits;

    @Test @DisplayName("un stock négatif est refusé par la base")
    void contrainte() {
        var p = produits.findById(1L).orElseThrow();
        var faux = new Produit("Faux", new BigDecimal("10"), -1, p.getArtisan());
        assertThatThrownBy(() -> produits.saveAndFlush(faux))
            .isInstanceOf(org.springframework.dao.DataIntegrityViolationException.class);
    }

    @Test @DisplayName("chaque test est annulé : la base reste à cinq produits")
    void isole() { assertThat(produits.count()).isEqualTo(5); }
}
""", "ProduitsTest.java", files=F, props=BASE, ressources=R, tests="ProduitsTest", size="sm"))

S.chapter("Tester l’ensemble", "Avec la vraie base")
S.section("Testcontainers : PostgreSQL le temps du test", fichier("""
@SpringBootTest(webEnvironment = WebEnvironment.RANDOM_PORT)
@Testcontainers
class CommandeIT {
    @Container @ServiceConnection                      // Spring reçoit l'adresse tout seul
    static PostgreSQLContainer pg = new PostgreSQLContainer("postgres:17-alpine");

    @LocalServerPort int port;

    @Test void passerCommande() {
        var client = RestClient.create("http://localhost:" + port);
        var r = client.post().uri("/api/commandes")
            .body(Map.of("lignes", List.of(Map.of("produitId", 1, "quantite", 1))))
            .retrieve().toBodilessEntity();
        assertThat(r.getStatusCode().value()).isEqualTo(201);
    }
}
""", "CommandeIT.java") + cols(co("key", "Pourquoi pas H2 ?", "H2 imite PostgreSQL sans l’être : <code>jsonb</code>, <code>ON CONFLICT</code> ou les verrous diffèrent. Nos exemples l’utilisent pour rester légers ; votre projet doit tester sur PostgreSQL."), co("info", "Il faut Docker", "Le conteneur démarre une fois pour toute la classe. Cet exemple n’a pas été exécuté pour ce cours.")))
S.section("La bonne répartition", tbl(["Niveau", "Combien", "Durée"], [["règles, sans Spring", "beaucoup", "millisecondes"], ["tranches web et données", "quelques-uns par route et par requête", "quelques secondes"], ["application entière", "les parcours qui rapportent de l’argent", "dizaines de secondes"]]) + co("tip", "Un contexte réutilisé", "Spring garde l’application entre deux classes de test qui ont la même configuration. Chaque <code>@MockitoBean</code> différent oblige à en démarrer une autre."))

S.vote("Quel test ?", "Une requête <code>@Query</code> doit exclure les produits épuisés. Quel test choisir ?", ["Un test unitaire avec un dépôt simulé", "@WebMvcTest", "@DataJpaTest avec des données choisies", "Un clic dans le navigateur"], "C", "Un dépôt simulé rend ce qu’on lui dit de rendre. Seule une vraie base exécute la requête.")
S.exercise(1, "Tester les limites", "<p>La livraison est gratuite à partir de 500 MAD, sinon 40 MAD. Écrivez les tests utiles.</p>", spring("""
class Livraison {
    static int frais(int total) { return total >= 500 ? 0 : 40; }
}

class LivraisonTest {
    @org.junit.jupiter.params.ParameterizedTest(name = "total {0} → frais {1}")
    @org.junit.jupiter.params.provider.CsvSource({"0,40", "499,40", "500,0", "501,0"})
    void frais(int total, int attendu) { assertThat(Livraison.frais(total)).isEqualTo(attendu); }
}
""", "LivraisonTest.java", files=OUVERT, tests="LivraisonTest", size="sm") + "<p>Les valeurs intéressantes sont autour de la limite : 499, 500 et 501.</p>", 8)
S.exercise(2, "Un test inutile", "<p>Que prouve ce test ?</p>" + fichier("""
@Test void trouve() {
    when(produits.findById(1L)).thenReturn(Optional.of(vase));
    assertThat(produits.findById(1L)).contains(vase);
}
""", "ProduitsTest.java", size="sm"), corr(["Il vérifie seulement que Mockito rend ce qu’on lui a demandé.", "Aucune ligne de l’application n’est exécutée.", "On teste soit le service qui appelle le dépôt, soit le dépôt avec une vraie base."]), 5)
S.exercise(3, "Le test qui échoue une fois sur dix", "<p>Un test compare la date d’une commande à <code>Instant.now()</code>. Il échoue parfois. Pourquoi, et que faire ?</p>", corr(["Le temps avance entre la création et la comparaison.", "Injecter une horloge (<code>java.time.Clock</code>) dans le service.", "En test, donner <code>Clock.fixed(…)</code> : l’heure ne bouge plus.", "Un test instable se corrige tout de suite : sinon l’équipe apprend à ignorer les échecs."]), 6)
S.section("Projet Souqly · étape 7", project("Donnez un filet à l’API Java.", ["Testez chaque règle du domaine sans Spring.", "Écrivez trois tests de droits par route protégée.", "Testez vos requêtes avec <code>@DataJpaTest</code>.", "Testez « passer commande » avec Testcontainers."],
    "retirer volontairement un contrôle de droit fait échouer au moins un test."), tag="Projet")
S.section("L’essentiel", ul(["Le plus petit test qui répond à la question.", "Les règles dans des classes ordinaires, testées sans Spring.", "Une requête se vérifie avec une vraie base.", "Les refus se testent autant que les succès."]), tag="Résumé")

QUIZ = [
    ("Que charge @WebMvcTest ?", ["Toute l’application et la base", "La couche web seulement", "Rien, c’est un test unitaire", "Seulement les entités"], 1, "Les services sont à remplacer avec @MockitoBean."),
    ("Pourquoi tester une requête avec un dépôt simulé ne sert-il à rien ?", ["Mockito ne connaît pas les interfaces", "La requête n’est jamais exécutée", "Le test est trop lent", "Les simulations sont réservées au web"], 1, "On vérifierait la réponse qu’on a soi-même préparée."),
    ("Quel avantage de Testcontainers sur H2 ?", ["Il évite d’installer Docker", "C’est le même moteur qu’en production", "Il est toujours plus rapide", "Il écrit les tests à votre place"], 1, "Les différences entre H2 et PostgreSQL disparaissent."),
    ("Que devient la base après chaque test @DataJpaTest ?", ["Elle garde les nouvelles lignes", "La transaction est annulée", "Elle est effacée du disque", "Elle est copiée en production"], 1, "Chaque test repart du même état."),
    ("Quels montants tester pour « gratuit à partir de 500 » ?", ["100 et 1000", "499, 500 et 501", "500 seulement", "Tous les nombres de 0 à 1000"], 1, "Les erreurs se cachent à la limite."),
    ("Que faire d’un test qui échoue parfois ?", ["Le relancer jusqu’au succès", "Trouver la cause et la corriger", "Le supprimer sans regarder", "Augmenter la mémoire"], 1, "Un test instable fait perdre confiance dans tous les autres."),
]
