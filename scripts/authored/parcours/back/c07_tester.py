"""Back-end · 7 : tester l'API."""
from wk import *

BASE = {"db.js": DB, "souqly.sql": (HERE / "souqly.sql").read_text(encoding="utf-8")}
APP = """import express from "express";
import { db } from "./db.js";
export function creerApp({ db: base = db } = {}) {
  const app = express();
  app.use(express.json());
  app.use((req, res, next) => { req.artisan = Number(req.get("X-Artisan")) || null; next(); });
  app.get("/produits/:id", async (req, res) => {
    const { rows } = await base.query("SELECT id, nom, prix::float AS prix FROM produits WHERE id = $1", [req.params.id]);
    rows[0] ? res.json(rows[0]) : res.status(404).json({ title: "Produit introuvable" });
  });
  app.patch("/produits/:id", async (req, res) => {
    if (!req.artisan) return res.sendStatus(401);
    if (!(req.body?.prix > 0)) return res.status(422).json({ title: "Prix refusé" });
    const { rowCount } = await base.query("UPDATE produits SET prix = $1 WHERE id = $2 AND artisan_id = $3", [req.body.prix, req.params.id, req.artisan]);
    res.sendStatus(rowCount ? 204 : 404);
  });
  return app;
}
"""


def essai(src, name, files=None, size="sm"):
    """Fichier de tests lancé par node --test ; les durées, qui changent à chaque fois, sont retirées."""
    run = ("import { spawnSync } from 'node:child_process';\n"
           f"const r = spawnSync('node', ['--test', '--test-force-exit', '--test-reporter=spec', './{name}'], {{ encoding: 'utf8', env: {{ ...process.env, NODE_TEST_CONTEXT: undefined }} }});\n"
           "const t = r.stdout.replace(/ \\([\\d.]+ms\\)/g, '').split('\\n').filter((l) => !/^ℹ (suites|cancelled|skipped|todo|duration)/.test(l));\n"
           "const fin = t.findIndex((l) => /failing tests/.test(l)); console.log((fin > 0 ? t.slice(0, fin) : t).filter((l) => l.trim() && !/^\\s+at /.test(l)).join('\\n'));")
    return js(src, name, size=size, files=files, run=run)


S = Session("developpement-back-end-api", "c07-tester-l-api", "Tester l’API",
            "Tests unitaires, tests d’intégration avec une vraie base et cas d’erreur", part="Mettre en service")

S.section("Changer sans trembler",
    lead("Vendredi, 17 heures. Vous corrigez le calcul des frais de port. Qui vérifie que la connexion, le stock et les droits marchent encore ?")
    + tbl(["Sans tests", "Avec tests"], [["on essaie quelques pages à la main", "200 vérifications en quelques secondes"], ["on n’ose plus toucher au vieux code", "on le réécrit, les tests disent si tout tient"], ["le même bug revient", "un test l’attend"]])
    + goals(["écrire un test avec l’outil intégré à Node.js ;", "tester une règle sans base ni réseau ;", "tester une route avec une vraie base ;", "choisir les cas qui comptent."]))

S.chapter("Le test unitaire", "Une règle, sans base ni réseau")
S.section("Un premier test", essai("""
import { test } from "node:test";
import assert from "node:assert/strict";

function fraisDePort(total, ville) {
  if (total >= 500) return 0;
  return ville === "Fès" ? 20 : 45;
}

test("gratuit à partir de 500 dirhams", () => {
  assert.equal(fraisDePort(500, "Rabat"), 0);
});

test("payant juste en dessous", () => {
  assert.equal(fraisDePort(499.99, "Rabat"), 45);
});

test("tarif réduit à Fès", () => {
  assert.equal(fraisDePort(100, "Fès"), 20);
});
""", "frais.test.js") + co("tip", "Le lancer", "<code>node --test</code> trouve seul les fichiers <code>*.test.js</code>. Avec <code>--watch</code>, il recommence à chaque enregistrement. Vitest et Jest ont presque la même écriture."))
S.section("Quand un test échoue", essai("""
import { test } from "node:test";
import assert from "node:assert/strict";

const total = (lignes) => lignes.reduce((s, l) => s + l.prix * l.quantite, 0);

test("additionne les lignes", () => {
  assert.equal(total([{ prix: 60, quantite: 2 }, { prix: 180, quantite: 1 }]), 300);
});

test("des prix à virgule", () => {
  assert.equal(total([{ prix: 0.1, quantite: 3 }]), 0.3);
});
""", "total.test.js") + co("key", "Le test a trouvé un vrai défaut", "0,1 × 3 donne 0,30000000000000004. On corrige le <b>code</b>, en comptant en centimes, et non le test."))
S.section("Remplacer ce qui est lent ou imprévisible", essai("""
import { test } from "node:test";
import assert from "node:assert/strict";

function creerService({ depot, envoyerEmail, maintenant = () => new Date() }) {
  return {
    async confirmer(id) {
      const c = await depot.lire(id);
      if (!c) throw new Error("introuvable");
      await depot.marquer(id, "payée", maintenant());
      await envoyerEmail(c.email, "Commande confirmée");
    },
  };
}

test("confirme et prévient le client", async (t) => {
  const depot = { lire: async () => ({ email: "nadia@example.com" }), marquer: t.mock.fn(async () => {}) };
  const envoyerEmail = t.mock.fn(async () => {});
  const service = creerService({ depot, envoyerEmail, maintenant: () => new Date("2025-11-12") });

  await service.confirmer(7);

  assert.deepEqual(depot.marquer.mock.calls[0].arguments, [7, "payée", new Date("2025-11-12")]);
  assert.equal(envoyerEmail.mock.callCount(), 1);
});
""", "confirmer.test.js", size="xs") + co("def", "Injection de dépendances", "Le service reçoit son dépôt, son service d’email et son horloge. En production, on lui donne les vrais ; dans un test, des remplaçants."))

S.chapter("Le test d’intégration", "La route, le SQL et la base ensemble")
S.section("Tester une route", essai("""
import { test, beforeEach } from "node:test";
import assert from "node:assert/strict";
import request from "supertest";
import { creerApp } from "./app.js";
import { db } from "./db.js";

const app = creerApp();
beforeEach(() => db.query("UPDATE produits SET prix = 180 WHERE id = 1"));

test("GET rend le produit", async () => {
  const r = await request(app).get("/produits/1").expect(200).expect("Content-Type", /json/);
  assert.deepEqual(r.body, { id: 1, nom: "Tajine émaillé", prix: 180 });
});

test("GET 404 si le produit n'existe pas", async () => {
  await request(app).get("/produits/999").expect(404);
});

test("un artisan change le prix de son produit", async () => {
  await request(app).patch("/produits/1").set("X-Artisan", "1").send({ prix: 195 }).expect(204);
  const r = await request(app).get("/produits/1");
  assert.equal(r.body.prix, 195);
});
""", "produits.test.js", files={"app.js": APP, **BASE}, size="xs") + co("key", "Vérifier l’effet, pas seulement le code", "Le troisième test relit le produit : un 204 ne prouve pas que le prix a changé."))
S.section("Une base pour les tests", tbl(["Solution", "Avantage", "Limite"], [["PostgreSQL dans Docker", "la vraie base, la même version", "quelques secondes au démarrage"], ["PGlite, en mémoire", "rien à installer ; utilisée pour ce cours", "une seule connexion : ne teste pas la concurrence"], ["un faux dépôt", "très rapide", "ne voit ni erreur SQL, ni contrainte"], ["SQLite à la place", "simple", "un autre dialecte : des tests verts, une production en panne"]])
    + co("key", "Des tests indépendants", "Chaque test prépare ses données et ne compte pas sur le précédent. Deux méthodes : vider les tables avant chaque test, ou ouvrir une transaction et l’annuler à la fin."))
S.section("Tester les refus", essai("""
import { test } from "node:test";
import request from "supertest";
import { creerApp } from "./app.js";

const app = creerApp();
const cas = [
  { nom: "sans connexion",              artisan: null, id: 1,   corps: { prix: 100 }, statut: 401 },
  { nom: "produit d'un autre artisan",  artisan: 2,    id: 1,   corps: { prix: 100 }, statut: 404 },
  { nom: "produit inexistant",          artisan: 1,    id: 999, corps: { prix: 100 }, statut: 404 },
  { nom: "prix négatif",                artisan: 1,    id: 1,   corps: { prix: -5 },  statut: 422 },
  { nom: "prix absent",                 artisan: 1,    id: 1,   corps: {},            statut: 422 },
];

for (const c of cas) {
  test(`PATCH refusé : ${c.nom}`, async () => {
    const r = request(app).patch(`/produits/${c.id}`).send(c.corps);
    if (c.artisan) r.set("X-Artisan", String(c.artisan));
    await r.expect(c.statut);
  });
}
""", "refus.test.js", files={"app.js": APP, **BASE}, size="xs") + co("key", "Un tableau de cas", "Les failles d’accès se cachent dans les cas que personne n’essaie. Ajouter une ligne coûte dix secondes."))

S.chapter("Bien choisir", "Peu de tests, mais les bons")
S.section("Que tester ?", tbl(["Beaucoup", "Un peu", "Pas du tout"], [["règles d’argent, de stock et de droits", "le chemin normal de chaque route", "le code d’Express ou de PostgreSQL"], ["cas limites : 0, 1, maximum, vide", "un parcours complet d’achat", "les détails internes d’une fonction"], ["chaque bug déjà rencontré", "les messages importants", "les fichiers de configuration"]])
    + co("warn", "La couverture n’est pas la qualité", "Un test qui appelle une fonction sans rien vérifier donne 100 % de couverture. Pour juger un test, cassez volontairement le code : le test doit échouer."))
S.section("Dans l’intégration continue", code("""
# .github/workflows/tests.yml
name: tests
on: [push, pull_request]
jobs:
  api:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres
        env: { POSTGRES_PASSWORD: test }
        ports: ["5432:5432"]
        options: --health-cmd pg_isready --health-interval 5s --health-retries 10
    env:
      DATABASE_URL: postgres://postgres:test@localhost:5432/postgres
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 24, cache: npm }
      - run: npm ci
      - run: npm run migrer
      - run: npm test
""", "tests.yml", lang="text", size="xs") + caption("Le mot de passe « test » n’est pas un secret : cette base existe seulement pendant les tests."))

S.vote("Quel test manque ?", "Une route de suppression a deux tests : 204 pour un produit existant, 404 pour un produit absent. Lequel ajouter en premier ?", ["La vitesse de la route", "La suppression du produit d’un autre artisan", "Un deuxième produit existant", "Le message du journal"], "B", "C’est la faille la plus grave et la plus fréquente. Les deux tests présents passent même si aucun droit n’est vérifié.")
S.exercise(1, "Choisir les cas limites", "<p>Une fonction accorde 10 % de réduction de 3 à 9 pièces, et 20 % à partir de 10. Quelles quantités tester ?</p>", corr(["Autour de chaque frontière : 2 et 3, puis 9 et 10.", "Les extrêmes : 1, et une grande valeur comme 1 000.", "Les valeurs refusées : 0, −1, 2,5."], "1, 2, 3, 9, 10, 1 000, puis 0, −1 et 2,5"), 5)
S.exercise(2, "Un test qui ment", "<p>Ces deux tests sont verts, même si la route est cassée. Pourquoi ?</p>" + code("""
test("crée un produit", () => {
  request(app).post("/produits").send({ nom: "Vase" }).expect(201);
});

test("refuse un prix négatif", async () => {
  try { await creerProduit({ nom: "Vase", prix: -1 }); }
  catch (e) { assert.match(e.message, /prix/); }
});
""", "menteurs.test.js", lang="js"), corr(["Le premier n’attend pas la requête : la fonction finit avant la réponse. Il faut <code>async</code> et <code>await</code>.", "Le second passe si rien n’est lancé : <code>catch</code> n’est jamais exécuté.", "Il faut écrire <code>await assert.rejects(creerProduit(…), /prix/)</code>, qui échoue s’il n’y a pas d’erreur."]), 6)
S.exercise(3, "Du bug au test", "<p>Un client a commandé 0 pièce et reçu une confirmation. Écrivez d’abord le test, puis la correction.</p>", essai("""
import { test } from "node:test";
import assert from "node:assert/strict";

function verifierQuantite(q) {
  if (!Number.isInteger(q) || q < 1 || q > 10) throw new RangeError("Quantité de 1 à 10");
  return q;
}

for (const q of [0, -1, 2.5, 11, "3", NaN, undefined]) {
  test(`refuse ${JSON.stringify(q) ?? "undefined"}`, () => assert.throws(() => verifierQuantite(q), RangeError));
}
for (const q of [1, 10]) {
  test(`accepte ${q}`, () => assert.equal(verifierQuantite(q), q));
}
""", "quantite.test.js") + co("tip", "null dans la liste ?", "<code>JSON.stringify(NaN)</code> donne <code>null</code> : c’est le cas NaN. Le test reste juste, seul son nom est trompeur."), 8)
S.section("Projet Souqly · étape 7", project("Donnez un filet de sécurité à votre API.", ["Testez une règle de prix sans base.", "Testez chaque route : un succès, puis ses refus.", "Écrivez un test par case « non » de votre tableau des droits.", "Lancez les tests dans GitHub Actions."],
    "vous retirez une vérification de droit dans le code, et au moins un test devient rouge."), tag="Projet")
S.section("L’essentiel", ul(["Une règle se teste sans base ; une route se teste avec.", "Vérifier l’effet, pas seulement le code de statut.", "Les refus méritent autant de tests que les succès.", "Un bon test échoue quand on casse le code."]), tag="Résumé")

QUIZ = [
    ("Quelle est la différence principale entre test unitaire et test d’intégration ?", ["La langue", "Le premier isole une règle, le second fait travailler plusieurs parties ensemble", "Le premier se lance à la main, le second seulement dans l’intégration continue", "Le premier a besoin d’une base"], 1, "Le test d’intégration traverse la route, le SQL et la base."),
    ("Pourquoi passer l’horloge en paramètre ?", ["Pour aller plus vite", "Pour choisir la date dans le test et obtenir toujours le même résultat", "Pour que le test attende moins longtemps entre deux vérifications", "Parce que Date est obsolète"], 1, "Un test qui dépend de l’heure réelle réussit ou échoue selon le jour."),
    ("Un test vérifie seulement le statut 204 d’une modification. Que manque-t-il ?", ["Rien", "Relire la donnée pour voir si elle a changé", "Le temps de réponse", "Envoyer deux fois la même modification"], 1, "La route pourrait répondre 204 sans rien écrire."),
    ("Comment vérifier qu’un test est utile ?", ["Compter ses lignes", "Casser le code et voir s’il échoue", "Regarder le pourcentage de couverture", "Le lancer deux fois"], 1, "Un test qui reste vert quand le code est faux ne protège de rien."),
    ("Pourquoi éviter SQLite pour tester une API sur PostgreSQL ?", ["SQLite est payant", "Les deux dialectes diffèrent : un test vert ne prouve rien", "SQLite ne connaît ni les clés étrangères, ni les transactions", "Node.js ne le connaît pas"], 1, "Types, contraintes et fonctions ne se comportent pas de la même manière."),
    ("Pour une règle « gratuit à partir de 500 », quelles valeurs tester d’abord ?", ["100 et 1 000", "499,99 et 500", "500 seulement", "Des valeurs au hasard"], 1, "Les erreurs se cachent à la frontière, entre > et >=."),
]
