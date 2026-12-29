"""Back-end à grande échelle · 4 : Redis et le cache."""
from sk import *

R = """
import { createClient } from "redis";
export const redis = await createClient({ url: "redis://127.0.0.1:56379/%d" }).connect();
await redis.flushDb();
"""


def rd(src, name, n, size="sm", files=None):
    return js(src, name, size=size, lang="js", files={"redis.js": R % n, **(files or {})}, run=f"await import('./{name}');\nprocess.exit(0);")


S = Session("back-end-grande-echelle", "c04-redis-et-cache", "Redis et l’art du cache",
            "Aller vite sans mentir : durées, oubli, verrous, classements et limites", part="Choisir où ranger")

S.section("La réponse la plus rapide est celle qu’on ne calcule pas",
    lead("La page d’accueil de Souqly fait la même requête de 80 ms, dix mille fois par heure, pour un résultat qui change deux fois par jour.")
    + tbl(["Étage", "Durée d’accès, en ordre de grandeur", "Oubli"], [["navigateur", "immédiat", "en-têtes HTTP"], ["CDN", "10 à 50 ms", "purge par adresse ou étiquette"], ["mémoire du serveur", "moins de 0,01 ms", "chaque serveur a la sienne"], ["Redis", "environ 1 ms", "partagé"], ["base", "1 à 100 ms", "la vérité"]])
    + co("def", "Redis", "Une base en mémoire, partagée, très rapide : textes, listes, ensembles, classements. Valkey en est une version libre, née en 2024.")
    + goals(["mettre une lecture en cache ;", "choisir une durée et une règle d’oubli ;", "éviter la ruée ;", "utiliser Redis au-delà du cache."]))

S.chapter("Le cache", "Lire, garder, oublier")
S.section("Lire à côté", rd("""
import { redis } from "./redis.js";
let lectures = 0;
const base = { lire: async (id) => { lectures++; return { id, nom: "Vase bleu", prix: 90 }; } };

async function produit(id) {
  const cle = `produit:v1:${id}`;
  const vu = await redis.get(cle);
  if (vu) return JSON.parse(vu);
  const p = await base.lire(id);
  await redis.set(cle, JSON.stringify(p), { EX: 300 + Math.floor(Math.random() * 60) });   // jamais sans durée
  return p;
}
await produit(4); await produit(4); await produit(4);
console.log("lectures en base :", lectures, "| durée restante > 0 :", (await redis.ttl("produit:v1:4")) > 0);

await redis.del("produit:v1:4");                       // après une modification en base
await produit(4);
console.log("lectures en base :", lectures);
""", "cache.js", 1) + tbl(["Dans la clé", "Pourquoi"], [["un nom et une version, <code>produit:v1</code>", "changer le format sans lire l’ancien"], ["tout ce qui change la réponse", "langue, client, page"], ["une durée un peu aléatoire", "les clés n’expirent pas toutes à la même seconde"]]))
S.section("Supprimer, ne pas réécrire", tbl(["Étape", "Écrire la nouvelle valeur", "Supprimer la clé"], [["deux modifications se croisent", "l’ancienne peut écraser la nouvelle", "la prochaine lecture va chercher la vérité"], ["la valeur n’est plus demandée", "travail inutile", "rien à faire"]]) + co("key", "La base d’abord, le cache ensuite", "On valide la transaction, puis on supprime la clé. Une petite fenêtre d’erreur demeure : la durée la referme.")
    + co("warn", "Ne pas mettre en cache", "Le stock au moment de payer, un droit que l’on vient de retirer, une réponse d’erreur, une donnée personnelle sous une clé commune."))
S.section("La ruée", rd("""
import { redis } from "./redis.js";
let calculs = 0;
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
const accueil = async () => { calculs++; await pause(60); return "page"; };

async function sansProtection() { return (await redis.get("a")) ?? (await redis.set("a", await accueil(), { EX: 60 }), "page"); }

async function avecVerrou() {
  for (;;) {
    const v = await redis.get("b"); if (v) return v;
    if (await redis.set("b:verrou", "1", { NX: true, PX: 5000 })) {           // un seul gagne
      try { const v = await accueil(); await redis.set("b", v, { EX: 60 }); return v; } finally { await redis.del("b:verrou"); }
    }
    await pause(20);
  }
}
await Promise.all(Array.from({ length: 50 }, sansProtection)); console.log("sans protection :", calculs, "calculs"); calculs = 0;
await Promise.all(Array.from({ length: 50 }, avecVerrou)); console.log("avec verrou :", calculs, "calcul");
""", "ruee.js", 2, size="xs") + co("info", "Servir l’ancien pendant le calcul", "Autre solution, souvent meilleure : rendre la valeur périmée et recalculer en arrière-plan. C’est <code>stale-while-revalidate</code> dans HTTP."))

S.chapter("Bien plus qu’un cache", "Compter, classer, limiter")
S.section("Compteurs et classements", rd("""
import { redis } from "./redis.js";
const jour = "ventes:2026-12-29";

await redis.zIncrBy(jour, 3, "Bol zellige"); await redis.zIncrBy(jour, 1, "Tapis berbère");
await redis.zIncrBy(jour, 2, "Vase bleu"); await redis.zIncrBy(jour, 4, "Vase bleu");
console.log(await redis.zRangeWithScores(jour, 0, 1, { REV: true }));

const visite = (client) => redis.pfAdd("visiteurs:2026-12-29", client);
for (const c of ["sara", "ali", "sara", "nora"]) await visite(c);
console.log("visiteurs différents :", await redis.pfCount("visiteurs:2026-12-29"));
""", "classement.js", 3))
S.section("Limiter les tentatives", rd("""
import { redis } from "./redis.js";

async function autorise(qui, max = 3, secondes = 60) {
  const cle = `connexion:${qui}`;
  const [n] = await redis.multi().incr(cle).expire(cle, secondes, "NX").exec();    // ensemble, ou pas du tout
  return n <= max;
}
for (let i = 1; i <= 5; i++) console.log(i, await autorise("sara@example.com"));
console.log("autre compte :", await autorise("ali@example.com"));
""", "limite.js", 4) + co("tip", "Deux limites", "Une par compte, une par adresse IP. La première protège Sara, la seconde arrête celui qui essaie un mot de passe sur mille comptes."))
S.section("Exploiter Redis", tbl(["Réglage", "Conseil"], [["<code>maxmemory</code> et politique d’oubli", "<code>allkeys-lru</code> pour un cache ; <code>noeviction</code> pour des files"], ["persistance", "inutile pour un cache, nécessaire pour des files ou sessions"], ["<code>KEYS *</code>", "jamais en production : tout s’arrête pendant la lecture. Utiliser <code>SCAN</code>"], ["panne de Redis", "le site doit continuer, plus lentement"], ["accès", "mot de passe, réseau privé, jamais ouvert sur Internet"]]))

S.vote("Le prix affiché est ancien", "Un artisan change un prix ; le catalogue montre l’ancien pendant cinq minutes. Quelle est la bonne correction ?", ["Supprimer tout le cache chaque minute", "Supprimer la clé du produit après la modification", "Ne plus rien mettre en cache", "Demander à l’artisan d’attendre"], "B", "On oublie exactement ce qui a changé, au moment où cela change. La durée reste le filet de sécurité.")
S.exercise(1, "Est-ce utile ?", "<p>Une lecture coûte 80 ms en base, 1 ms dans Redis. Calculez la durée moyenne pour 50 %, 90 % et 99 % de réussite du cache.</p>", js("""
for (const h of [0.5, 0.9, 0.99]) console.log(`${h * 100} %`, (1 + (1 - h) * 80).toFixed(1), "ms");
""", "moyenne.js") + "<p>Redis est interrogé à chaque fois, d’où le 1. Avec un taux faible, le cache ajoute surtout de la complexité.</p>", 5)
S.exercise(2, "Clé dangereuse", "<p><code>const cle = \"panier\"</code>, puis <code>redis.set(cle, JSON.stringify(panierDeSara))</code>. Que se passe-t-il ensuite ?</p>", corr(["Ali demande son panier et reçoit celui de Sara.", "Mettre l’identifiant dans la clé : <code>panier:v1:{client}</code>.", "Ajouter une durée.", "Écrire un test avec deux clients : c’est lui qui trouve ce défaut."]), 5)
S.exercise(3, "Redis est tombé", "<p>Redis ne répond plus. Le site aussi. Que changer ?</p>", corr(["Un délai court sur chaque appel à Redis, 50 ms par exemple.", "En cas d’échec, lire la base : le cache est une aide, pas une condition.", "Vérifier que la base supporte ce surcroît, sinon limiter les pages les plus chères.", "Pour la limite de connexions, décider : laisser passer ou refuser ?", "Essayer pour de vrai : arrêter Redis en recette."]), 8)
S.section("Projet Souqly · étape 4", project("Accélérez l’accueil.", ["Mesurez l’accueil avant tout changement.", "Mettez en cache la liste, avec durée et suppression à la modification.", "Limitez les tentatives de connexion.", "Arrêtez Redis pendant que le site tourne."],
    "sans Redis, le site répond encore, et vous connaissez vos deux durées."), tag="Projet")
S.section("L’essentiel", ul(["On lit le cache, sinon la base, puis on garde avec une durée.", "Après une modification, on supprime la clé.", "Un verrou ou l’ancienne valeur évite la ruée.", "Le site doit survivre à la perte du cache."]), tag="Résumé")

QUIZ = [
    ("Que faire du cache après une modification en base ?", ["Rien, il se corrige seul tout de suite", "Supprimer la clé concernée", "Écrire l’ancienne valeur", "Redémarrer Redis"], 1, "La lecture suivante ira chercher la nouvelle valeur."),
    ("Qu’appelle-t-on la ruée ?", ["Beaucoup de clés effacées ensemble car la mémoire est pleine", "Beaucoup de requêtes qui recalculent la même valeur ensemble", "Un vol de mots de passe", "Une file trop longue"], 1, "Elle arrive quand une clé très demandée expire."),
    ("Pourquoi une durée légèrement aléatoire ?", ["Pour cacher les clés", "Pour éviter que toutes expirent en même temps", "Pour économiser la mémoire", "Pour que les valeurs les plus lues restent plus longtemps"], 1, "Le travail de recalcul est étalé."),
    ("Que faut-il éviter en production ?", ["SCAN", "KEYS *", "EXPIRE", "GET"], 1, "Cette commande bloque Redis pendant qu’elle parcourt tout."),
    ("Que doit contenir la clé d’un panier ?", ["Le mot panier seulement", "L’identifiant du client", "La date du jour", "Le total"], 1, "Sinon, un client reçoit le panier d’un autre."),
    ("Que fait NX dans SET … NX ?", ["Il chiffre la valeur", "Il écrit seulement si la clé n’existe pas", "Il écrit seulement si la clé existe déjà", "Il supprime la clé"], 1, "C’est la base d’un verrou simple."),
]
