"""Back-end à grande échelle · 8 : panorama des langages et cadres."""
from sk import *

S = Session("back-end-grande-echelle", "c08-panorama-des-back-ends", "Panorama : Python, Go, PHP, C#, Rust",
            "La même route dans cinq écosystèmes, pour choisir et apprendre vite", part="Voir plus large")

S.section("Une même idée, plusieurs accents",
    lead("Vous savez écrire une API en Node.js et en Java. Changer de cadre prend alors quelques semaines, pas quelques années : routes, validation, base, droits et tests sont partout.")
    + tbl(["Écosystème", "Cadres", "On le trouve surtout"], [["JavaScript, TypeScript", "Express, NestJS, Hono, Next.js", "web, startups, équipes uniques"], ["Java, Kotlin", "Spring Boot, Quarkus, Micronaut", "banques, assurances, administrations"], ["C#", "ASP.NET Core", "entreprises, monde Microsoft"], ["Python", "FastAPI, Django, Flask", "données, IA, outils internes"], ["PHP", "Laravel, Symfony", "sites, agences, commerce"], ["Go", "bibliothèque standard, Gin, Echo", "infrastructure, services rapides"], ["Ruby", "Rails", "produits construits vite"], ["Rust", "Axum, Actix", "très forte exigence de vitesse et de mémoire"], ["Elixir", "Phoenix", "direct, beaucoup de connexions"]])
    + goals(["reconnaître les mêmes pièces partout ;", "lire une route en cinq langages ;", "choisir pour un projet ;", "apprendre un nouveau cadre en deux semaines."]))

S.chapter("La même route, cinq fois", "Créer un produit, avec validation")
S.section("Python et FastAPI", demo("""
from decimal import Decimal
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="Souqly")

class NouveauProduit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nom: str = Field(min_length=2, max_length=80)
    prix: Decimal = Field(gt=0, decimal_places=2)

def artisan(authorization: str | None = Header(default=None)) -> str:
    if authorization != "Bearer jeton-demo":                 # en vrai : un jeton vérifié
        raise HTTPException(401, "Connexion demandée")
    return "Driss"

@app.post("/produits", status_code=201)
def creer(d: NouveauProduit, qui: str = Depends(artisan)):
    return {"id": 5, **d.model_dump(), "artisan": qui}

client = TestClient(app)
h = {"Authorization": "Bearer jeton-demo"}
r = client.post("/produits", json={"nom": "Bol", "prix": "35.00"}, headers=h); print(r.status_code, r.json())
r = client.post("/produits", json={"nom": "B", "prix": -1}, headers=h); print(r.status_code, [e["loc"][-1] for e in r.json()["detail"]])
print(client.post("/produits", json={"nom": "Bol", "prix": 35}).status_code, list(client.get("/openapi.json").json()["paths"]))
""", "main.py", size="xs") + co("key", "Le contrat est offert", "FastAPI produit OpenAPI et une page d’essai depuis les types. C’est le choix courant pour servir un modèle d’IA. Django apporte en plus une administration, des comptes et un ORM."))
S.section("Go", fichier("""
type NouveauProduit struct {
	Nom  string `json:"nom"`
	Prix int64  `json:"prixCentimes"`
}

func creer(depot Depot) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		var d NouveauProduit
		dec := json.NewDecoder(http.MaxBytesReader(w, r.Body, 1<<20))
		dec.DisallowUnknownFields()
		if err := dec.Decode(&d); err != nil {
			http.Error(w, "JSON refusé", http.StatusBadRequest)
			return
		}
		if len(d.Nom) < 2 || d.Prix <= 0 {
			http.Error(w, "valeurs refusées", http.StatusUnprocessableEntity)
			return
		}
		id, err := depot.Creer(r.Context(), d)      // l'erreur est une valeur, à traiter ici
		if err != nil {
			http.Error(w, "erreur interne", http.StatusInternalServerError)
			return
		}
		w.WriteHeader(http.StatusCreated)
		json.NewEncoder(w).Encode(map[string]int64{"id": id})
	}
}

mux := http.NewServeMux()
mux.HandleFunc("POST /produits", creer(depot))
""", "main.go", lang="go") + co("info", "Peu de magie", "Un seul fichier exécutable, démarrage immédiat, peu de mémoire. En échange, chaque erreur se traite à la main."))
S.section("PHP et C#", cols(fichier("""
// Laravel
Route::middleware('auth:sanctum')
  ->post('/produits', function (Request $r) {
    $d = $r->validate([
      'nom'  => ['required', 'string', 'min:2', 'max:80'],
      'prix' => ['required', 'decimal:0,2', 'gt:0'],
    ]);
    return $r->user()->produits()->create($d);
  });
""", "routes/api.php", lang="php"), fichier("""
// ASP.NET Core
record NouveauProduit(
  [property: StringLength(80, MinimumLength = 2)]
  string Nom,
  [property: Range(0.01, 1e8)] decimal Prix);

app.MapPost("/produits",
  async (NouveauProduit d, Boutique db) => {
    var p = new Produit(d.Nom, d.Prix);
    db.Add(p);
    await db.SaveChangesAsync();
    return Results.Created($"/produits/{p.Id}", p);
  }).RequireAuthorization();
""", "Program.cs", lang="cs")) + caption("Les exemples en Go, PHP et C# n’ont pas été exécutés pour ce cours. Ceux en Python l’ont été."))
S.section("Les mêmes pièces", tbl(["Pièce", "Express", "Spring", "FastAPI", "Laravel", "ASP.NET"], [["validation", "Zod", "Bean Validation", "Pydantic", "<code>validate</code>", "annotations"], ["base", "Drizzle, Prisma", "JPA", "SQLAlchemy", "Eloquent", "EF Core"], ["migrations", "drizzle-kit", "Flyway", "Alembic", "artisan", "EF"], ["travaux", "BullMQ", "Spring Batch, files", "Celery", "Queues", "Hangfire"], ["tests", "Vitest", "JUnit", "pytest", "Pest", "xUnit"]]))

S.chapter("Choisir et apprendre", "Avec de bons critères")
S.section("Ce qui décide vraiment", tbl(["Critère", "Question"], [["l’équipe", "que sait-elle déjà, qui peut-on recruter ici ?"], ["l’écosystème", "la bibliothèque dont nous avons besoin existe-t-elle ?"], ["l’exploitation", "savons-nous le déployer et le surveiller ?"], ["la durée", "sera-t-il maintenu dans huit ans ?"], ["la vitesse", "rarement décisive : la base et le réseau dominent"]]) + js("""
const criteres = { equipe: 5, ecosysteme: 3, exploitation: 3, duree: 2, vitesse: 1 };
const options = { "Spring Boot": [4, 5, 4, 5, 4], "Express": [5, 4, 5, 4, 3], "Go": [1, 3, 4, 5, 5] };
for (const [nom, notes] of Object.entries(options)) {
  const total = Object.values(criteres).reduce((s, poids, i) => s + poids * notes[i], 0);
  console.log(nom.padEnd(12), total, "/ 70");
}
""", "choix.js") + co("warn", "Un tableau aide à discuter", "Les poids et les notes sont les vôtres. Si le résultat vous surprend, cherchez quel critère vous aviez oublié."))
S.section("Deux semaines pour un nouveau cadre", corr(["Jours 1 et 2 : le langage, avec de petits exercices.", "Jours 3 et 4 : une route, sa validation, ses erreurs.", "Jours 5 à 7 : la base, une transaction, une migration.", "Jours 8 et 9 : connexion et droits.", "Jours 10 et 11 : tests.", "Jours 12 à 14 : image Docker, mise en ligne, et relecture par quelqu’un du métier."]) + co("tip", "Gardez toujours le même projet", "Refaire Souqly permet de ne pas penser au sujet, seulement à l’outil. Le contrat OpenAPI et la collection de tests servent tels quels."))

S.vote("Quel cadre ?", "Un laboratoire veut exposer un modèle PyTorch à une application web.", ["Laravel", "FastAPI", "Rails", "Un script PHP"], "B", "Le modèle est en Python : le servir dans le même langage évite un intermédiaire.")
S.exercise(1, "Traduire", "<p>Traduisez en Express et Zod la route FastAPI de ce chapitre, avec les mêmes statuts.</p>", api("""
import express from "express";
import { z } from "zod";
export const app = express();
app.use(express.json());

const NouveauProduit = z.strictObject({ nom: z.string().min(2).max(80), prix: z.string().regex(/^\\d+(\\.\\d{1,2})?$/) });
const artisan = (req, res, next) => req.get("authorization") === "Bearer jeton-demo" ? (req.qui = "Driss", next()) : res.sendStatus(401);

app.post("/produits", artisan, (req, res) => {
  const r = NouveauProduit.safeParse(req.body);
  if (!r.success) return res.status(422).json(r.error.issues.map((e) => e.path[0]));
  res.status(201).json({ id: 5, ...r.data, artisan: req.qui });
});
""", "produits.js", "[{ m: 'POST', p: '/produits', json: { nom: 'Bol', prix: '35.00' }, h: { authorization: 'Bearer jeton-demo' } }, { m: 'POST', p: '/produits', json: { nom: 'B', prix: '-1' }, h: { authorization: 'Bearer jeton-demo' } }, { m: 'POST', p: '/produits', json: {} }]", size="sm"), 10)
S.exercise(2, "Conseiller", "<p>(a) agence qui livre vingt sites vitrines par an, (b) banque avec une équipe Java, (c) service qui reçoit 50 000 connexions permanentes, (d) étudiant seul, projet en un mois.</p>", corr(["(a) Laravel, ou un outil de contenu : vite livré, facile à héberger", "(b) Spring Boot : l’équipe et les règles existent", "(c) Go ou Elixir, après un essai mesuré", "(d) ce qu’il connaît déjà : Next.js et Supabase, par exemple"]), 6)
S.exercise(3, "Lire une offre d’emploi", "<p>« Développeur back-end, .NET 10, EF Core, RabbitMQ, Azure ». Vous connaissez Spring Boot et BullMQ. Que dire en entretien ?</p>", corr(["Relier : EF Core comme JPA (N + 1, transactions), RabbitMQ comme BullMQ (reprises, idempotence).", "Montrer un projet déployé, testé, avec ses décisions écrites.", "Dire honnêtement ce qui manque : le langage et Azure.", "Donner un plan de deux semaines, déjà commencé si possible."]), 6)
S.section("Projet Souqly · étape 8", project("Refaites une partie de Souqly ailleurs.", ["Choisissez un langage que vous ne connaissez pas.", "Écrivez trois routes, avec base et validation.", "Passez la même collection de tests que votre API principale.", "Écrivez une page : ce qui est mieux, ce qui est moins bien."],
    "la collection passe sans modification sur vos deux API."), tag="Projet")
S.section("L’essentiel", ul(["Les cadres changent, les idées restent.", "L’équipe et l’écosystème pèsent plus que la vitesse.", "Un contrat et des tests communs permettent de comparer.", "Refaire un projet connu est la meilleure façon d’apprendre."]), tag="Résumé")

QUIZ = [
    ("Quel critère compte souvent le plus dans le choix d’un cadre ?", ["Le logo", "Ce que l’équipe sait déjà", "La vitesse mesurée sur « Hello World »", "La date de création"], 1, "Elle décide de la qualité et du délai."),
    ("Que produit FastAPI à partir des types ?", ["Une base de données", "Un contrat OpenAPI", "Une application mobile", "Un certificat"], 1, "La documentation suit le code."),
    ("Comment Go signale-t-il une erreur ?", ["Par une exception", "Par une valeur rendue, à tester", "Par un arrêt du programme", "Par un email"], 1, "D’où les nombreux « if err != nil »."),
    ("Quel est l’équivalent de JPA en .NET ?", ["Hangfire", "EF Core", "xUnit", "Razor"], 1, "Mêmes idées, mêmes pièges, dont le N + 1."),
    ("Pourquoi la vitesse du langage est-elle rarement décisive ?", ["Tous les langages ont la même", "La base et le réseau prennent l’essentiel du temps", "Les clients aiment attendre", "Les langages récents se compilent tous de la même façon"], 1, "Une requête SQL lente efface tout gain."),
    ("Que garder pour comparer deux API écrites différemment ?", ["Le même nombre de fichiers et la même structure interne", "Le même contrat et la même collection de tests", "Le même nom de variables", "Le même hébergeur"], 1, "Le comportement se compare, pas le style."),
]
