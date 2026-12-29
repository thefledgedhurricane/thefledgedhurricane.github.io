"""Spring Boot · 1 : Java moderne."""
from sk import *

S = Session("java-spring-boot", "c01-java-moderne", "Java moderne pour le back-end",
            "Records, types scellés, flux, Optional et threads virtuels : le Java que l’on écrit aujourd’hui", part="Les bases")

S.section("Le Java de 2026 n’est plus celui des vieux tutoriels",
    lead("Une banque, un opérateur, une administration : leurs serveurs tournent souvent en Java. Beaucoup d’offres demandent « Java, Spring Boot ». Le langage a beaucoup changé depuis Java 8.")
    + tbl(["Avant", "Aujourd’hui"], [["40 lignes de getters pour transporter trois valeurs", "<code>record Produit(long id, String nom, BigDecimal prix)</code>"], ["<code>if (x instanceof Carte) { Carte c = (Carte) x; … }</code>", "<code>switch</code> sur le type, vérifié par le compilateur"], ["<code>null</code> partout", "<code>Optional</code> pour un résultat qui peut manquer"], ["un thread du système par requête", "des threads virtuels, par milliers"]])
    + goals(["écrire des données avec des records ;", "traiter tous les cas avec un <code>switch</code> ;", "transformer des listes avec les flux ;", "comprendre les threads virtuels."]))

S.chapter("Décrire les données", "Moins de code, plus de garanties")
S.section("Un record valide ses données", java("""
record Produit(long id, String nom, BigDecimal prix, int stock) {
    Produit {                                       // constructeur compact
        nom = nom.strip();
        if (prix.signum() <= 0) throw new IllegalArgumentException("prix positif attendu");
    }
    boolean disponible() { return stock > 0; }
    Produit avecStock(int s) { return new Produit(id, nom, prix, s); }
}

void main() {
    var vase = new Produit(4, " Vase bleu ", new BigDecimal("90.00"), 3);
    IO.println(vase);
    IO.println(vase.avecStock(0).disponible());
    IO.println(vase.equals(new Produit(4, "Vase bleu", new BigDecimal("90.00"), 3)));
    try { new Produit(5, "Bol", BigDecimal.ZERO, 1); }
    catch (IllegalArgumentException e) { IO.println("refusé : " + e.getMessage()); }
}
""", "Produit.java") + co("key", "Immuable", "Un record ne change pas : on en crée un autre. Le partager entre deux requêtes est donc sans danger. <code>equals</code>, <code>hashCode</code> et <code>toString</code> sont fournis."))
S.section("L’argent se compte avec BigDecimal", java("""
void main() {
    IO.println(0.1 + 0.2);
    IO.println(new BigDecimal("0.1").add(new BigDecimal("0.2")));
    IO.println(new BigDecimal("90.0").equals(new BigDecimal("90.00")));
    IO.println(new BigDecimal("90.0").compareTo(new BigDecimal("90.00")) == 0);
    var ttc = new BigDecimal("33.33").multiply(new BigDecimal("1.20"));
    IO.println(ttc + "  →  " + ttc.setScale(2, RoundingMode.HALF_UP));
}
""", "Argent.java") + co("warn", "equals compare aussi le nombre de décimales", "90.0 et 90.00 sont différents pour <code>equals</code>. Pour comparer des montants, on utilise <code>compareTo</code>."))
S.section("Types scellés : la liste complète des cas", java("""
sealed interface Paiement permits Carte, Livraison, Virement {}
record Carte(String derniersChiffres) implements Paiement {}
record Livraison(String ville) implements Paiement {}
record Virement(String banque, boolean recu) implements Paiement {}

String etat(Paiement p) {
    return switch (p) {
        case Carte(var fin)                     -> "carte finissant par " + fin;
        case Livraison(var v) when v.equals("Agadir") -> "à la livraison, le jour même";
        case Livraison(var v)                   -> "à la livraison à " + v;
        case Virement(var b, var recu)          -> recu ? "virement reçu" : "en attente de " + b;
    };                                       // pas de default : le compilateur vérifie tout
}

void main() {
    for (var p : List.of(new Carte("4242"), new Livraison("Agadir"), new Livraison("Fès"), new Virement("la banque", false)))
        IO.println(etat(p));
}
""", "Paiement.java", size="xs") + co("tip", "Ajoutez un cas, le compilateur vous guide", "Un nouveau <code>record Portefeuille</code> dans la liste : chaque <code>switch</code> incomplet refuse de compiler. C’est l’équivalent des unions discriminées de TypeScript."))

S.chapter("Transformer", "Flux, Optional et regroupements")
VENTES = """
record Vente(String ville, String produit, int quantite, BigDecimal prix) {
    BigDecimal total() { return prix.multiply(BigDecimal.valueOf(quantite)); }
}
static final List<Vente> VENTES = List.of(
    new Vente("Fès", "Vase", 2, new BigDecimal("90")), new Vente("Rabat", "Tapis", 1, new BigDecimal("1200")),
    new Vente("Fès", "Bol", 6, new BigDecimal("35")), new Vente("Agadir", "Vase", 1, new BigDecimal("90")));
"""
S.section("Lire un flux de haut en bas", java(VENTES + """
void main() {
    var grosses = VENTES.stream()
        .filter(v -> v.total().compareTo(new BigDecimal("150")) > 0)
        .sorted(Comparator.comparing(Vente::total).reversed())
        .map(v -> v.produit() + " à " + v.ville() + " : " + v.total())
        .toList();
    grosses.forEach(IO::println);

    var parVille = VENTES.stream().collect(Collectors.groupingBy(Vente::ville, TreeMap::new,
        Collectors.reducing(BigDecimal.ZERO, Vente::total, BigDecimal::add)));
    IO.println(parVille);
}
""", "Ventes.java", size="xs") + co("info", "Vous connaissez déjà l’idée", "<code>filter</code>, <code>map</code> et <code>sorted</code> comme en JavaScript, <code>groupingBy</code> comme le <code>GROUP BY</code> de SQL. Sur beaucoup de lignes, laissez ce travail à la base."))
S.section("Optional : peut-être une valeur", java("""
Map<Long, String> noms = Map.of(4L, "Vase bleu", 5L, "Bol");

Optional<String> chercher(long id) { return Optional.ofNullable(noms.get(id)); }

void main() {
    IO.println(chercher(4).map(String::toUpperCase).orElse("inconnu"));
    IO.println(chercher(9).map(String::toUpperCase).orElse("inconnu"));
    try { chercher(9).orElseThrow(() -> new NoSuchElementException("produit 9 introuvable")); }
    catch (NoSuchElementException e) { IO.println(e.getMessage()); }
}
""", "Chercher.java") + cols(co("key", "Pour une valeur de retour", "La signature dit que le résultat peut manquer. L’appelant doit décider quoi faire."), co("warn", "À éviter", "<code>optional.get()</code> sans vérifier, un champ ou un paramètre de type <code>Optional</code>.")))

S.chapter("Beaucoup de travail à la fois", "Les threads virtuels")
S.section("Dix mille attentes en même temps", java("""
void main() throws Exception {
    var debut = System.nanoTime();
    try (var executeur = Executors.newVirtualThreadPerTaskExecutor()) {
        var taches = IntStream.range(0, 10_000)
            .mapToObj(i -> executeur.submit(() -> { Thread.sleep(200); return 1; })).toList();
        int fini = 0;
        for (var t : taches) fini += t.get();
        IO.println(fini + " tâches terminées");
    }
    long ms = (System.nanoTime() - debut) / 1_000_000;
    IO.println(ms < 10_000 ? "en moins de 10 secondes, au lieu de 33 minutes l'une après l'autre" : "lent");
}
""", "Attentes.java") + co("def", "Thread virtuel", "Un thread géré par Java, très léger. Quand il attend la base ou le réseau, il libère le vrai thread. On écrit du code simple, ligne par ligne, sans <code>async</code> ni <code>await</code>.")
    + co("warn", "Attendre n’est pas calculer", "Ils aident quand le programme attend. Pour un calcul lourd, le nombre de cœurs reste la limite. Et dix mille requêtes SQL attendront toujours les dix connexions du pool."))
S.section("Node.js ou Java ?", tbl(["", "Node.js", "Java et Spring"], [["Démarrage", "très rapide", "quelques secondes"], ["Mémoire au départ", "faible", "plus élevée"], ["Calcul lourd", "bloque la boucle", "plusieurs cœurs, naturellement"], ["Types", "TypeScript, effacés à l’exécution", "vérifiés aussi à l’exécution"], ["On le trouve dans", "startups, temps réel, équipes JavaScript", "banques, assurances, grands systèmes"]]) + co("key", "Les deux méritent d’être connus", "HTTP, SQL, les transactions, les droits et les tests ne changent pas. Seule l’écriture change."))

S.vote("Quel type ?", "Une recherche par identifiant peut ne rien trouver. Quel type de retour choisir ?", ["Produit, avec null si absent", "Optional&lt;Produit&gt;", "List&lt;Produit&gt;, vide si absent", "Object"], "B", "La signature annonce l’absence possible, et l’appelant doit la traiter.")
S.exercise(1, "Un record sûr", "<p>Écrivez <code>LignePanier(produit, quantite, prix)</code>. La quantité va de 1 à 10. Ajoutez <code>total()</code>, puis calculez le total d’un panier.</p>", java("""
record LignePanier(String produit, int quantite, BigDecimal prix) {
    LignePanier {
        if (quantite < 1 || quantite > 10) throw new IllegalArgumentException("quantité de 1 à 10");
    }
    BigDecimal total() { return prix.multiply(BigDecimal.valueOf(quantite)); }
}

void main() {
    var panier = List.of(new LignePanier("Vase", 2, new BigDecimal("90")), new LignePanier("Bol", 4, new BigDecimal("35.50")));
    IO.println(panier.stream().map(LignePanier::total).reduce(BigDecimal.ZERO, BigDecimal::add));
}
""", "Panier.java"), 8)
S.exercise(2, "Le cas oublié", "<p>Le statut d’une commande est <code>enum Statut { EN_ATTENTE, PAYEE, LIVREE, ANNULEE }</code>. Écrivez une fonction qui dit si l’on peut encore annuler, sans <code>default</code>. Pourquoi sans ?</p>", java("""
enum Statut { EN_ATTENTE, PAYEE, LIVREE, ANNULEE }

boolean annulable(Statut s) {
    return switch (s) {
        case EN_ATTENTE, PAYEE -> true;
        case LIVREE, ANNULEE -> false;
    };
}

void main() { for (var s : Statut.values()) IO.println(s + " : " + annulable(s)); }
""", "Statut.java") + "<p>Avec un <code>default</code>, un statut ajouté plus tard serait traité en silence. Sans lui, le code ne compile plus tant qu’on n’a pas décidé.</p>", 6)
S.exercise(3, "Le meilleur artisan", "<p>À partir de ventes <code>(artisan, montant)</code>, trouvez l’artisan qui a le plus vendu au total. Que se passe-t-il si la liste est vide ?</p>", java("""
record Vente(String artisan, int montant) {}

Optional<Map.Entry<String, Integer>> meilleur(List<Vente> ventes) {
    return ventes.stream()
        .collect(Collectors.groupingBy(Vente::artisan, Collectors.summingInt(Vente::montant)))
        .entrySet().stream().max(Map.Entry.comparingByValue());
}

void main() {
    IO.println(meilleur(List.of(new Vente("Amina", 300), new Vente("Driss", 450), new Vente("Amina", 200))));
    IO.println(meilleur(List.of()));
}
""", "Meilleur.java"), 8)
S.section("Projet Souqly · étape 1", project("Préparez le domaine de l’API Java.", ["Installez un JDK 25 et un éditeur (IntelliJ IDEA ou VS Code).", "Écrivez les records <code>Produit</code>, <code>Client</code> et <code>LigneCommande</code>, avec leurs règles.", "Écrivez une interface scellée pour les moyens de paiement.", "Calculez le total d’une commande avec un flux."],
    "un prix négatif ou une quantité nulle ne peut pas exister dans votre programme."), tag="Projet")
S.section("L’essentiel", ul(["Un record décrit une donnée et refuse les valeurs impossibles.", "Un type scellé et un <code>switch</code> sans <code>default</code> : aucun cas oublié.", "<code>BigDecimal</code> pour l’argent, <code>compareTo</code> pour comparer.", "Les threads virtuels rendent les attentes peu coûteuses, pas les calculs."]), tag="Résumé")

QUIZ = [
    ("Que fournit un record sans que vous l’écriviez ?", ["Des setters pour chaque champ", "equals, hashCode, toString et les accesseurs", "Une table dans la base", "Un contrôle des valeurs négatives"], 1, "Un record est immuable : pas de setters. Les règles de validation restent à écrire."),
    ("Comment comparer deux montants BigDecimal ?", ["Avec ==, comme deux entiers", "Avec equals, qui ignore les décimales", "Avec compareTo", "En les convertissant en double"], 2, "equals distingue 90.0 et 90.00 ; compareTo compare la valeur."),
    ("Pourquoi éviter default dans un switch sur un type scellé ?", ["default est plus lent à exécuter", "Le compilateur signale alors un cas oublié", "default est interdit avec les records", "Pour gagner une ligne"], 1, "Sans default, ajouter un cas oblige à revoir chaque switch."),
    ("Quand un thread virtuel aide-t-il ?", ["Quand le programme calcule longtemps", "Quand le programme attend le réseau ou la base", "Quand la mémoire est pleine", "Quand il n’y a qu’une requête par jour"], 1, "Il libère le vrai thread pendant l’attente."),
    ("Où Optional est-il à sa place ?", ["Dans une valeur de retour", "Dans chaque champ d’un record", "Dans les paramètres d’une méthode", "Dans une liste, pour chaque élément"], 0, "Il annonce à l’appelant que le résultat peut manquer."),
    ("Quel est l’équivalent de groupingBy en SQL ?", ["ORDER BY", "WHERE", "GROUP BY", "JOIN"], 2, "Les deux réunissent les éléments qui partagent une même clé."),
]
