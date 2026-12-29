"""Spring Boot · 6 : Spring Security."""
from sk import *

BASE_SEC = {"Routes.java": """
@RestController class Routes {
  @GetMapping("/api/produits") String p() { return "catalogue"; }
  @GetMapping("/api/moi") String moi(Authentication a) { return a.getName(); }
  @GetMapping("/api/admin/clients") String admin() { return "liste des clients"; }
}"""}
JETONS = """
@Configuration
class Cles {
    private final javax.crypto.SecretKey cle;
    Cles(@Value("${souqly.jwt.secret}") String s) {
        cle = new javax.crypto.spec.SecretKeySpec(s.getBytes(), "HmacSHA256");
    }
    @Bean JwtDecoder decodeur() { return NimbusJwtDecoder.withSecretKey(cle).build(); }
    @Bean JwtEncoder encodeur() { return new NimbusJwtEncoder(new com.nimbusds.jose.jwk.source.ImmutableSecret<>(cle)); }
}
"""
SECRET = {"souqly.jwt.secret": "un-secret-de-demonstration-de-32-octets-ou-plus"}
COMPTES = """
@Configuration class Comptes {
  @Bean PasswordEncoder hacheur() { return PasswordEncoderFactories.createDelegatingPasswordEncoder(); }
  @Bean UserDetailsService lesComptes(PasswordEncoder h) { return new InMemoryUserDetailsManager(
    User.withUsername("sara").password(h.encode("motdepasse-sara")).roles("CLIENT").build(), User.withUsername("admin").password(h.encode("motdepasse-admin")).roles("ADMIN").build()); }
}
"""
CONNEXION = """
record Identifiants(String nom, String motDePasse) {}
@RestController class ConnexionController {
  private final UserDetailsService comptes; private final PasswordEncoder hacheur; private final JwtEncoder encodeur;
  ConnexionController(UserDetailsService c, PasswordEncoder h, JwtEncoder e) { comptes = c; hacheur = h; encodeur = e; }
  @PostMapping("/connexion") ResponseEntity<?> connexion(@RequestBody Identifiants d) {
    UserDetails u; try { u = comptes.loadUserByUsername(d.nom()); } catch (UsernameNotFoundException e) { return ResponseEntity.status(401).build(); }
    if (!hacheur.matches(d.motDePasse(), u.getPassword())) return ResponseEntity.status(401).build();
    var c = JwtClaimsSet.builder().subject(u.getUsername()).issuedAt(Instant.now()).expiresAt(Instant.now().plus(Duration.ofMinutes(15))).claim("roles", u.getAuthorities().stream().map(GrantedAuthority::getAuthority).filter(x -> x.startsWith("ROLE_")).map(x -> x.substring(5)).toList()).build();
    return ResponseEntity.ok(Map.of("jeton", encodeur.encode(JwtEncoderParameters.from(JwsHeader.with(org.springframework.security.oauth2.jose.jws.MacAlgorithm.HS256).build(), c)).getTokenValue()));
  }
}
"""
REGLES = """
@Configuration
@EnableMethodSecurity
class Securite {
    @Bean
    SecurityFilterChain filtre(HttpSecurity http) throws Exception {
        return http
            .csrf(c -> c.disable())                                // API à jetons, sans cookie
            .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .authorizeHttpRequests(a -> a
                .requestMatchers(HttpMethod.GET, "/api/produits/**").permitAll()
                .requestMatchers("/connexion").permitAll()
                .requestMatchers("/api/admin/**").hasRole("ADMIN")
                .anyRequest().authenticated())                     // tout le reste : connecté
            .oauth2ResourceServer(o -> o.jwt(j -> j.jwtAuthenticationConverter(roles())))
            .build();
    }

    private JwtAuthenticationConverter roles() {
        var droits = new JwtGrantedAuthoritiesConverter();
        droits.setAuthoritiesClaimName("roles");                   // notre champ dans le jeton
        droits.setAuthorityPrefix("ROLE_");
        var c = new JwtAuthenticationConverter();
        c.setJwtGrantedAuthoritiesConverter(droits);
        return c;
    }
}
"""
TOUT = {**BASE_SEC, "Cles.java": JETONS, "Comptes.java": COMPTES, "Connexion.java": CONNEXION}
SARA = {"m": "POST", "p": "/connexion", "json": {"nom": "sara", "motDePasse": "motdepasse-sara"}, "garde": "jeton", "cache": True}

S = Session("java-spring-boot", "c06-spring-security", "Sécuriser avec Spring Security",
            "Filtres, mots de passe, jetons JWT et droits par rôle et par propriétaire", part="Sécuriser et vérifier")

S.section("Tout est fermé, et c’est voulu",
    lead("Ajoutez Spring Security au projet : chaque route répond aussitôt 401. Ce n’est pas une panne. On part d’une porte fermée, puis on ouvre ce qui doit l’être.")
    + boxes([("Requête", "avec ou sans jeton"), ("Filtres", "qui êtes-vous ?"), ("Règles", "avez-vous le droit ?"), ("Contrôleur", "votre code", GREEN)], label="La chaîne de filtres")
    + tbl(["Question", "Nom", "Refus"], [["Qui êtes-vous ?", "authentification", "401"], ["Avez-vous le droit ?", "autorisation", "403"]])
    + goals(["écrire les règles d’accès ;", "stocker un mot de passe ;", "émettre et vérifier un JWT ;", "vérifier que la ressource appartient au client."]))

S.chapter("L’identité", "Mots de passe et jetons")
S.section("Hacher un mot de passe", spring("""
@RestController
class Essai {
    private final PasswordEncoder hacheur = PasswordEncoderFactories.createDelegatingPasswordEncoder();

    @GetMapping("/essai")
    List<Object> essai() {
        var h1 = hacheur.encode("motdepasse-sara");
        var h2 = hacheur.encode("motdepasse-sara");
        return List.of(h1.substring(0, 15) + "…", h1.equals(h2), hacheur.matches("motdepasse-sara", h1), hacheur.matches("autre", h1));
    }
}
""", "Essai.java", ["/essai"], files={"S.java": "@Configuration class Sec { @Bean SecurityFilterChain f(HttpSecurity h) throws Exception { return h.authorizeHttpRequests(a -> a.anyRequest().permitAll()).build(); } }"}, size="sm") + co("info", "Le préfixe {bcrypt}", "Il indique l’algorithme. Le jour où vous en changez, les anciens mots de passe restent vérifiables, et sont hachés à nouveau à la prochaine connexion."))
S.section("Émettre un jeton", fichier("""
@PostMapping("/connexion")
ResponseEntity<?> connexion(@RequestBody Identifiants d) {
    var compte = comptes.findByEmail(d.email()).orElse(null);
    if (compte == null || !hacheur.matches(d.motDePasse(), compte.motDePasse()))
        return ResponseEntity.status(401).build();              // même réponse dans les deux cas

    var maintenant = Instant.now();
    var contenu = JwtClaimsSet.builder()
        .subject(compte.id().toString())
        .issuedAt(maintenant).expiresAt(maintenant.plus(Duration.ofMinutes(15)))
        .claim("roles", compte.roles())
        .build();
    var entete = JwsHeader.with(MacAlgorithm.HS256).build();
    return ResponseEntity.ok(Map.of("jeton", encodeur.encode(JwtEncoderParameters.from(entete, contenu)).getTokenValue()));
}
""", "ConnexionController.java") + co("warn", "Signé, pas chiffré", "Tout le monde peut lire un JWT. On n’y met ni mot de passe, ni donnée privée. Et il reste valable jusqu’à son expiration : d’où une durée courte.")
    + co("tip", "Souvent, vous n’écrirez pas ce code", "Keycloak, Auth0, Supabase Auth ou Clerk émettent les jetons. Spring les vérifie avec une seule ligne : <code>spring.security.oauth2.resourceserver.jwt.issuer-uri</code>."))

S.chapter("Les droits", "Par route, par rôle, par propriétaire")
S.section("Les règles d’accès", spring(REGLES, "Securite.java", ["/api/produits", "/api/moi", SARA, {"p": "/api/moi", "h": {"Authorization": "Bearer {jeton}"}, "note": "Sara"}, {"p": "/api/admin/clients", "h": {"Authorization": "Bearer {jeton}"}, "note": "Sara"}, {"p": "/api/moi", "h": {"Authorization": "Bearer {jeton}x"}, "note": "jeton modifié"}], files=TOUT, props=SECRET) + co("key", "Finir par anyRequest().authenticated()", "Une route oubliée reste fermée. La première règle qui correspond s’applique : on écrit du plus précis au plus général."))
S.section("La ressource est-elle à ce client ?", spring("""
record Commande(long id, String client, String contenu) {}

@Service
class Commandes {
    private final Map<Long, Commande> toutes = Map.of(1L, new Commande(1, "sara", "Vase"), 2L, new Commande(2, "youssef", "Tapis"));

    @PostAuthorize("returnObject.isEmpty() or returnObject.get().client() == authentication.name or hasRole('ADMIN')")
    public Optional<Commande> une(long id) { return Optional.ofNullable(toutes.get(id)); }

    @PreAuthorize("hasRole('ADMIN')")
    public int nombre() { return toutes.size(); }
}

@RestController
class CommandeController {
    private final Commandes commandes;
    CommandeController(Commandes c) { commandes = c; }
    @GetMapping("/api/commandes/{id}") ResponseEntity<Commande> une(@PathVariable long id) { return ResponseEntity.of(commandes.une(id)); }
    @GetMapping("/api/commandes/nombre") int nombre() { return commandes.nombre(); }
}
""", "Commandes.java", [SARA, {"p": "/api/commandes/1", "h": {"Authorization": "Bearer {jeton}"}}, {"p": "/api/commandes/2", "h": {"Authorization": "Bearer {jeton}"}, "note": "celle de Youssef"}, {"p": "/api/commandes/nombre", "h": {"Authorization": "Bearer {jeton}"}}], files={**TOUT, "Securite.java": REGLES}, props=SECRET) + co("warn", "La faille la plus fréquente des API", "Être connecté ne suffit pas. Sans ce contrôle, changer <code>1</code> en <code>2</code> dans l’adresse montre la commande d’un autre. Le plus sûr est de le mettre dans la requête : <code>findByIdAndClientId(id, moi)</code>."))
S.section("CSRF et CORS, sans copier-coller", tbl(["", "CSRF", "CORS"], [["Le risque", "un autre site envoie une requête avec votre cookie", "un autre site lit vos réponses"], ["Concerne", "les sessions par cookie", "les appels d’un navigateur entre deux domaines"], ["Avec un jeton en en-tête", "on peut le couper", "à régler : lister les domaines autorisés"], ["Avec un cookie de session", "<b>à garder</b>", "à régler si front et API sont sur deux domaines"]]) + fichier("""
@Bean CorsConfigurationSource cors() {
    var c = new CorsConfiguration();
    c.setAllowedOrigins(List.of("https://souqly.example"));      // jamais "*" avec des cookies
    c.setAllowedMethods(List.of("GET", "POST", "PATCH", "DELETE"));
    c.setAllowedHeaders(List.of("Authorization", "Content-Type"));
    var s = new UrlBasedCorsConfigurationSource();
    s.registerCorsConfiguration("/api/**", c);
    return s;
}
""", "Cors.java", size="xs"))

S.vote("401 ou 403 ?", "Sara est connectée et demande la liste des clients, réservée aux administrateurs. Quelle réponse ?", ["200 et une liste vide", "401", "403", "500"], "C", "On sait qui elle est ; elle n’a pas le droit. 401 voudrait dire « je ne sais pas qui vous êtes ».")
S.exercise(1, "Écrire les règles", "<p>Donnez l’ordre des règles : tout le monde lit <code>/api/produits</code> ; un artisan ajoute des produits ; un client passe commande ; seul l’administrateur voit <code>/actuator</code>, sauf <code>/actuator/health</code>, public.</p>", fichier("""
.authorizeHttpRequests(a -> a
    .requestMatchers("/actuator/health").permitAll()
    .requestMatchers("/actuator/**").hasRole("ADMIN")
    .requestMatchers(HttpMethod.GET, "/api/produits/**").permitAll()
    .requestMatchers("/api/produits/**").hasRole("ARTISAN")
    .requestMatchers(HttpMethod.POST, "/api/commandes").hasRole("CLIENT")
    .anyRequest().authenticated())
""", "Securite.java", size="sm") + "<p>La règle publique sur <code>health</code> doit précéder celle d’<code>/actuator/**</code>, sinon elle ne sert jamais.</p>", 8)
S.exercise(2, "Le rôle ne suffit pas", "<p>Driss est artisan. Il appelle <code>PATCH /api/produits/1</code>, un produit d’Amina. La règle <code>hasRole('ARTISAN')</code> le laisse passer. Corrigez.</p>", corr(["Lire l’identité dans le jeton, jamais dans le corps de la requête.", "Chercher le produit avec son propriétaire : <code>findByIdAndArtisanId(id, moi)</code>.", "Rien trouvé : 404, sans révéler que le produit existe ailleurs.", "Écrire un test avec deux artisans : le second doit échouer."]), 8)
S.exercise(3, "Un secret dans Git", "<p>Le secret de signature des jetons a été publié dans un dépôt. Que peut faire un attaquant, et que faites-vous ?</p>", corr(["Il fabrique un jeton pour n’importe quel client, ou avec le rôle ADMIN.", "Changer le secret tout de suite : tous les jetons actuels deviennent invalides, les clients se reconnectent.", "Chercher dans les journaux des actions anormales depuis la date de publication.", "Supprimer le fichier ne suffit pas : il reste dans l’historique.", "Ensuite : secret dans un coffre, et détection automatique des secrets dans la CI."]), 8)
S.section("Projet Souqly · étape 6", project("Fermez l’API, puis ouvrez le nécessaire.", ["Écrivez les règles d’accès, terminées par <code>authenticated()</code>.", "Ajoutez l’inscription et la connexion, ou un fournisseur d’identité.", "Vérifiez le propriétaire sur chaque produit et chaque commande.", "Écrivez un tableau : route, visiteur, client, artisan, administrateur."],
    "avec le jeton de Sara, aucune adresse ne montre une donnée de Youssef."), tag="Projet")
S.section("L’essentiel", ul(["Fermé par défaut, ouvert route par route.", "401 : identité inconnue. 403 : droit refusé.", "Un jeton est court, signé et lisible par tous.", "Rôle et propriétaire : les deux contrôles sont nécessaires."]), tag="Résumé")

QUIZ = [
    ("Pourquoi terminer par anyRequest().authenticated() ?", ["Pour accélérer les filtres", "Une route oubliée reste fermée", "Spring l’exige pour démarrer", "Pour désactiver les sessions"], 1, "Un oubli donne un refus visible plutôt qu’une fuite."),
    ("Que contient un JWT signé ?", ["Des données que chacun peut lire", "Des données chiffrées avec le secret", "Le mot de passe haché du client", "Une clé de la base"], 0, "La signature empêche la modification, pas la lecture."),
    ("Quand garder la protection CSRF ?", ["Quand l’identité voyage dans un cookie", "Quand le jeton est dans l’en-tête Authorization", "Jamais dans une application récente", "Quand l’API rend du XML"], 0, "Le navigateur joint le cookie tout seul, même si la demande vient d’un autre site."),
    ("Sara lit la commande de Youssef en changeant l’adresse. Que manque-t-il ?", ["Un mot de passe plus long", "Le contrôle du propriétaire", "Le format HTTPS", "Un index sur la table"], 1, "Elle est bien connectée, mais la ressource n’est pas à elle."),
    ("Pourquoi la même réponse pour un email inconnu et un mauvais mot de passe ?", ["Pour réduire la taille du code", "Pour ne pas révéler qui est inscrit", "Parce que HTTP n’a qu’un code pour les deux", "Pour éviter une requête SQL"], 1, "Sinon, on peut tester une liste d’adresses."),
    ("Deux règles correspondent à une route. Laquelle s’applique ?", ["La plus stricte", "La première écrite", "La dernière écrite", "Aucune des deux"], 1, "D’où l’ordre : du plus précis au plus général."),
]
