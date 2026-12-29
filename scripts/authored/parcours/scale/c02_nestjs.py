"""Back-end à grande échelle · 2 : NestJS."""
from sk import *

S = Session("back-end-grande-echelle", "c02-nestjs", "Structurer avec NestJS",
            "Modules, injection, gardes et validation : un cadre pour les équipes Node.js", part="Mieux outiller")

S.section("Express vous laisse libre. Trop ?",
    lead("Dix développeurs, dix façons de ranger une API Express. NestJS impose une organisation, proche de Spring et d’Angular : modules, contrôleurs, services, injection.")
    + tbl(["Cadre Node.js", "Caractère"], [["Express", "minimal, partout"], ["Fastify", "rapide, schémas intégrés"], ["Hono", "très léger, tourne aussi en périphérie"], ["NestJS", "structuré, pour des équipes et de grands projets"]])
    + tbl(["NestJS", "Spring Boot"], [["<code>@Module</code>", "paquet et <code>@Configuration</code>"], ["<code>@Injectable</code>", "<code>@Service</code>"], ["<code>@Controller</code>", "<code>@RestController</code>"], ["<code>Guard</code>", "Spring Security"], ["<code>Pipe</code>", "<code>@Valid</code>"]])
    + goals(["écrire un module complet ;", "valider avec des DTO ;", "protéger avec une garde ;", "savoir quand ce cadre est de trop."]))

S.chapter("Un module", "Contrôleur, service, injection")
S.section("Les trois pièces", nest("""
@Injectable()
class ProduitsService {
  private readonly produits = [{ id: 4, nom: "Vase bleu", prix: 90 }];
  un(id: number) {
    const p = this.produits.find((x) => x.id === id);
    if (!p) throw new NotFoundException(`Produit ${id} introuvable`);
    return p;
  }
}

@Controller("produits")
class ProduitsController {
  constructor(@Inject(ProduitsService) private readonly service: ProduitsService) {}

  @Get(":id")
  un(@Param("id", ParseIntPipe) id: number) { return this.service.un(id); }
}

@Module({ controllers: [ProduitsController], providers: [ProduitsService], exports: [ProduitsService] })
class ProduitsModule {}

@Module({ imports: [ProduitsModule] })
class App {}
""", "produits.module.ts", ["/produits/4", "/produits/9", "/produits/abc"], size="sm") + co("info", "@Inject est souvent inutile", "Avec le compilateur de Nest, le type du paramètre suffit. Notre exécuteur ne garde pas ces types, d’où l’annotation écrite.")
    + co("key", "exports ouvre la porte", "Un autre module ne peut utiliser <code>ProduitsService</code> que s’il est exporté. Les frontières entre domaines deviennent visibles."))
S.section("Valider ce qui entre", nest("""
class NouveauProduit {
  @IsString() @Length(2, 80) nom!: string;
  @IsPositive() prix!: number;
  @IsInt() @Min(0) @Max(10_000) stock!: number;
}

@Controller("produits")
class ProduitsController {
  @Post()
  creer(@Body() d: NouveauProduit) { return { id: 5, ...d }; }
}
Reflect.defineMetadata("design:paramtypes", [NouveauProduit], ProduitsController.prototype, "creer");

@Module({ controllers: [ProduitsController] })
class App {}
""", "nouveau-produit.dto.ts", [{"m": "POST", "p": "/produits", "json": {"nom": "Bol", "prix": 35, "stock": 6}}, {"m": "POST", "p": "/produits", "json": {"nom": "B", "prix": -1, "stock": 6, "role": "admin"}}], max=420) + fichier("""
app.useGlobalPipes(new ValidationPipe({
  whitelist: true,              // retire les champs inconnus
  forbidNonWhitelisted: true,   // ou plutôt : les refuse
  transform: true,              // convertit en NouveauProduit
}));
""", "main.ts", size="sm") + caption("La ligne <code>Reflect.defineMetadata</code> remplace ce que le compilateur de Nest ajoute seul. Dans votre projet, elle n’existe pas."))

S.chapter("Autour de la route", "Garde, intercepteur, filtre")
S.section("L’ordre de passage", boxes([("Middleware", "brut"), ("Garde", "a-t-il le droit ?"), ("Pipe", "valide"), ("Contrôleur", "répond"), ("Intercepteur", "mesure, transforme"), ("Filtre", "erreurs", RED)], w=900, label="Le trajet d’une requête dans NestJS"))
S.section("Une garde et un rôle", nest("""
const Roles = (...r: string[]) => SetMetadata("roles", r);

@Injectable()
class RolesGuard implements CanActivate {
  constructor(@Inject(Reflector) private readonly reflector: Reflector) {}
  canActivate(ctx: ExecutionContext) {
    const requis = this.reflector.getAllAndOverride<string[]>("roles", [ctx.getHandler(), ctx.getClass()]);
    const role = ctx.switchToHttp().getRequest().headers["x-role-demo"];      // en vrai : lu dans un jeton vérifié
    if (!role) throw new UnauthorizedException();
    return !requis || requis.includes(role);                                  // false donne 403
  }
}

@Controller("admin")
@UseGuards(RolesGuard)
class AdminController {
  @Get("clients") @Roles("admin") clients() { return ["Sara", "Youssef"]; }
}

@Module({ controllers: [AdminController], providers: [RolesGuard] })
class App {}
""", "roles.guard.ts", ["/admin/clients", {"p": "/admin/clients", "h": {"x-role-demo": "client"}, "note": "client"}, {"p": "/admin/clients", "h": {"x-role-demo": "admin"}, "note": "admin"}]) + co("warn", "Fermer par défaut", "Déclarez la garde pour toute l’application avec <code>APP_GUARD</code>, puis marquez les routes publiques. Une garde oubliée sur un contrôleur laisse sinon la porte ouverte."))
S.section("Mesurer chaque route", nest("""
@Injectable()
class Journal implements NestInterceptor {
  intercept(ctx: ExecutionContext, suite: CallHandler) {
    const { method, url } = ctx.switchToHttp().getRequest();
    const debut = performance.now();
    return suite.handle().pipe(tap(() => console.log(method, url, performance.now() - debut < 1000 ? "rapide" : "lente")));
  }
}

@Controller()
@UseInterceptors(Journal)
class SalamController { @Get("salam") salam() { return "Salam"; } }

@Module({ controllers: [SalamController] })
class App {}
""", "journal.interceptor.ts", ["/salam"], size="sm"))

S.chapter("Juger le cadre", "Ce qu’il apporte, ce qu’il coûte")
S.section("Quand le choisir", tbl(["Choisir NestJS", "Rester avec Express, Hono ou les routes Next.js"], [["équipe nombreuse, projet long", "une ou deux personnes"], ["REST, files, WebSocket et tâches dans un même programme", "une dizaine de routes"], ["équipe venue de Java, C# ou Angular", "fonctions courtes, où le démarrage compte"]]) + co("tip", "Ce qui compte vraiment", "Une règle du métier ne doit connaître ni Nest, ni Express. Si changer de cadre oblige à réécrire vos règles, elles sont au mauvais endroit."))

S.vote("Où mettre ce contrôle ?", "« Un artisan ne peut modifier que ses propres produits. »", ["Dans un Pipe", "Dans une garde de rôle seulement", "Dans le service, qui connaît le produit", "Dans le middleware CORS"], "C", "La garde sait que c’est un artisan. Il faut lire le produit pour savoir à qui il appartient.")
S.exercise(1, "Le conflit", "<p>Ajoutez <code>POST /produits/:id/vente?q=</code> qui répond 409 quand le stock manque.</p>", nest("""
@Injectable()
class Stock {
  private stock = new Map([[4, 3]]);
  vendre(id: number, q: number) {
    const s = this.stock.get(id);
    if (s === undefined) throw new NotFoundException();
    if (q > s) throw new ConflictException({ message: "Stock insuffisant", disponible: s });
    this.stock.set(id, s - q);
    return { reste: s - q };
  }
}

@Controller("produits")
class VenteController {
  constructor(@Inject(Stock) private readonly stock: Stock) {}
  @Post(":id/vente") @HttpCode(200)
  vendre(@Param("id", ParseIntPipe) id: number, @Query("q", ParseIntPipe) q: number) { return this.stock.vendre(id, q); }
}

@Module({ controllers: [VenteController], providers: [Stock] })
class App {}
""", "vente.ts", [{"m": "POST", "p": "/produits/4/vente?q=2"}, {"m": "POST", "p": "/produits/4/vente?q=2"}]), 10)
S.exercise(2, "Tester sans serveur", "<p>Comment tester <code>Stock.vendre</code> ? Et le contrôleur ?</p>", corr(["Le service : <code>new Stock()</code>, puis appeler la méthode. Rien de Nest n’est nécessaire.", "Le contrôleur : <code>Test.createTestingModule({ … }).overrideProvider(Stock).useValue(faux)</code>.", "Quelques tests complets avec Supertest, gardes et validation comprises."]), 6)
S.exercise(3, "Deux modules qui s’appellent", "<p><code>CommandesModule</code> importe <code>ProduitsModule</code>, qui importe <code>CommandesModule</code>. Nest propose <code>forwardRef</code>. Est-ce la bonne réponse ?</p>", corr(["Cela démarre, mais le défaut reste : les deux domaines n’en font qu’un.", "Chercher qui a vraiment besoin de qui : une commande réserve du stock ; un produit n’a pas à connaître les commandes.", "Remplacer l’appel retour par un événement « commande passée ».", "Ou sortir la partie commune dans un troisième module."]), 8)
S.section("Projet Souqly · étape 2", project("Essayez un cadre structuré.", ["Créez un projet NestJS avec deux modules, produits et commandes.", "Validez les entrées et refusez les champs inconnus.", "Posez une garde pour toute l’application.", "Comparez ce code à votre version Express et Spring Boot."],
    "une route sans annotation particulière refuse un visiteur."), tag="Projet")
S.section("L’essentiel", ul(["Module, contrôleur, service : une place pour chaque chose.", "Garde pour l’accès, pipe pour la forme, service pour la règle.", "Une protection globale, des exceptions marquées.", "Un cadre aide une équipe ; il pèse sur un petit projet."]), tag="Résumé")

QUIZ = [
    ("À quoi sert exports dans un module ?", ["À rendre un service accessible depuis le navigateur", "À rendre un service utilisable par d’autres modules", "À produire du JavaScript", "À ouvrir une route"], 1, "Le reste demeure privé au module."),
    ("Que fait forbidNonWhitelisted ?", ["Il refuse une requête avec un champ inconnu", "Il interdit certains pays", "Il bloque les adresses IP", "Il retire les champs inconnus sans rien dire au client"], 0, "C’est une protection contre l’affectation de masse."),
    ("Que vérifie une garde ?", ["Le format du JSON", "Le droit d’accéder à la route", "La vitesse de la réponse", "La version de Node.js"], 1, "Le format est l’affaire des pipes."),
    ("Dans quel ordre passent garde et pipe ?", ["Pipe, puis garde", "Garde, puis pipe", "En même temps", "Au hasard"], 1, "On vérifie le droit avant de valider le contenu."),
    ("Que révèle un besoin de forwardRef ?", ["Un manque de mémoire", "Deux modules qui dépendent l’un de l’autre", "Une version trop ancienne", "Un module chargé avant la base de données"], 1, "Le découpage est à revoir."),
    ("Quel cadre choisir pour cinq routes en périphérie ?", ["NestJS, toujours", "Hono, ou un équivalent léger", "Spring Boot", "Aucun, c’est impossible"], 1, "Le démarrage et la taille comptent davantage."),
]
