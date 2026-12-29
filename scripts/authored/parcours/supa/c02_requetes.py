"""Supabase · 2 : supabase-js."""
from sk import *
from supa_base import *

CL = 'import { createClient } from "@supabase/supabase-js";\nexport const supabase = createClient(process.env.SUPABASE_URL!, process.env.SUPABASE_PUBLISHABLE_KEY!);'
FL = {"client.ts": CL}
LIBRE = OUVERT + "create policy ecrire on produits for all using (true) with check (true);"

S = Session("supabase", "c02-lire-et-ecrire", "Lire et écrire avec supabase-js",
            "Filtrer, joindre, paginer et modifier depuis TypeScript, avec des types exacts", part="Les bases")

S.section("Une API sans écrire de serveur",
    lead("Vous créez une table. Aussitôt, elle a une adresse HTTP. Un service nommé PostgREST traduit chaque requête en SQL, et la bibliothèque <code>supabase-js</code> écrit ces requêtes pour vous.")
    + supa("""
import { createClient } from "@supabase/supabase-js";

const supabase = createClient(process.env.SUPABASE_URL!, process.env.SUPABASE_PUBLISHABLE_KEY!);

const { data, error } = await supabase
  .from("produits")
  .select("nom, prix")
  .gt("stock", 0)
  .order("prix")
  .limit(3);

console.log(error ?? data);
""", "catalogue.ts", prep=OUVERT, size="sm")
    + goals(["lire avec filtres, tri et pages ;", "suivre une relation ;", "écrire et traiter les refus ;", "obtenir des types depuis le schéma."]))

S.chapter("Lire", "Filtrer, joindre, paginer")
S.section("Les filtres", supa("""
import { supabase } from "./client.ts";

const noms = (r: { data: { nom: string }[] | null }) => r.data?.map((p) => p.nom);

console.log(noms(await supabase.from("produits").select("nom").ilike("nom", "%vase%")));
console.log(noms(await supabase.from("produits").select("nom").gte("prix", 50).lte("prix", 500).order("nom")));
console.log(noms(await supabase.from("produits").select("nom").or("stock.eq.0,prix.gt.1000").order("nom")));
""", "filtres.ts", prep=OUVERT, files=FL, size="sm") + tbl(["Méthode", "SQL"], [["<code>eq</code>, <code>neq</code>, <code>gt</code>, <code>gte</code>, <code>lt</code>, <code>lte</code>", "<code>= &lt;&gt; &gt; &gt;= &lt; &lt;=</code>"], ["<code>in(\"id\", [1, 2])</code>", "<code>id IN (1, 2)</code>"], ["<code>is(\"artisan_id\", null)</code>", "<code>artisan_id IS NULL</code>"], ["<code>ilike</code>", "<code>ILIKE</code>"]]) + co("warn", "Dans or(), attention au texte du client", "<code>or()</code> reçoit une chaîne. Y coller une saisie permet d’ajouter un filtre. Utilisez les autres méthodes, qui protègent la valeur, ou une fonction SQL."))
S.section("Suivre une relation", supa("""
import { supabase } from "./client.ts";

const { data } = await supabase
  .from("artisans")
  .select("nom, ville, produits ( nom, prix )")
  .eq("ville", "Safi");
console.log(JSON.stringify(data));

const r = await supabase
  .from("produits")
  .select("nom, artisan:artisans!inner ( ville )")
  .eq("artisan.ville", "Marrakech");
console.log(JSON.stringify(r.data ?? r.error));
""", "relations.ts", prep=OUVERT, files=FL, size="sm") + co("key", "Une seule requête", "La clé étrangère suffit à Supabase pour trouver la relation. <code>!inner</code> garde seulement les produits dont l’artisan passe le filtre ; sans lui, tous les produits restent, avec un artisan vide."))
S.section("Paginer et compter", supa("""
import { supabase } from "./client.ts";

const TAILLE = 2;
async function page(n: number) {
  const debut = n * TAILLE;
  const { data, count, error } = await supabase
    .from("produits")
    .select("id, nom", { count: "exact" })
    .order("id")                                  // sans ordre, une ligne peut se répéter
    .range(debut, debut + TAILLE - 1);            // bornes comprises
  if (error) throw error;
  return { produits: data.map((p) => p.nom), pages: Math.ceil((count ?? 0) / TAILLE) };
}
console.log(await page(0), await page(2));
""", "pages.ts", prep=OUVERT, files=FL, size="sm") + co("warn", "Mille lignes au plus, par défaut", "Une lecture sans <code>range</code> s’arrête en silence à la limite du projet. Une statistique calculée en JavaScript devient alors fausse. Calculez-la en SQL."))

S.chapter("Écrire", "Et traiter le refus")
S.section("Ajouter, modifier, supprimer", supa("""
import { supabase } from "./client.ts";

const ajout = await supabase.from("produits").insert({ nom: "Théière", prix: 160, stock: 4 }).select("id, nom").single();
console.log(ajout.status, ajout.data);

const modif = await supabase.from("produits").update({ prix: 150 }).eq("id", ajout.data!.id).select("prix").single();
console.log(modif.status, modif.data);

const refus = await supabase.from("produits").insert({ nom: "Bol", prix: -5 });
console.log(refus.status, refus.error?.code, refus.error?.message);

const fin = await supabase.from("produits").delete().eq("id", ajout.data!.id);
console.log(fin.status);
""", "ecrire.ts", prep=LIBRE, files=FL, size="sm") + cols(co("key", "error n’est pas une exception", "La bibliothèque ne lance rien : elle rend <code>error</code>. L’oublier, c’est afficher « Enregistré » alors que rien ne l’est."), co("warn", "Toujours un filtre", "<code>update</code> ou <code>delete</code> sans <code>eq</code> vise toute la table. Et une politique RLS qui bloque donne zéro ligne, sans erreur : <code>.select().single()</code> le révèle.")))
S.section("Une opération à plusieurs étapes : rpc", supa("""
import { supabase } from "./client.ts";

const essai = async (q: number) => {
  const { data, error } = await supabase.rpc("vendre", { p_produit: 4, p_quantite: q });
  console.log(error ? `refusé (${error.code}) : ${error.message}` : `reste ${data}`);
};
await essai(2);
await essai(9);
""", "vendre.ts", prep=LIBRE + """
create function vendre(p_produit bigint, p_quantite int) returns int language plpgsql as $$
declare reste int;
begin
  update produits set stock = stock - p_quantite where id = p_produit and stock >= p_quantite returning stock into reste;
  if reste is null then raise exception 'stock insuffisant' using errcode = 'P0001'; end if;
  return reste;
end $$;""", files=FL, size="sm") + fichier("""
create function public.vendre(p_produit bigint, p_quantite int) returns int
language plpgsql as $$
declare reste int;
begin
  update public.produits set stock = stock - p_quantite
   where id = p_produit and stock >= p_quantite
   returning stock into reste;
  if reste is null then raise exception 'stock insuffisant'; end if;
  return reste;
end $$;
""", "20260115_vendre.sql", size="xs", lang="sql") + co("key", "Une fonction, une transaction", "Deux appels de <code>supabase-js</code> sont deux transactions. Dès que deux écritures vont ensemble, on les réunit dans une fonction SQL."))

S.chapter("Des types exacts", "Du schéma à l’éditeur")
S.section("Générer les types", fichier("""
npx supabase gen types typescript --local > src/base.types.ts
""", "terminal.sh", size="sm") + types("""
type Base = {                                   // extrait simplifié du fichier généré
  produits: { Row: { id: number; nom: string; prix: number; stock: number };
              Insert: { nom: string; prix: number; stock?: number } };
};
type Produit = Base["produits"]["Row"];
type NouveauProduit = Base["produits"]["Insert"];

const a: NouveauProduit = { nom: "Vase", prix: 90 };          // stock a une valeur par défaut
const b: NouveauProduit = { nom: "Vase", prix: "90" };
const c = (p: Produit) => p.description;
""", "types.ts") + co("tip", "Dans la CI", "Régénérez les types et comparez-les au fichier du dépôt. Une migration sans types à jour fait échouer la vérification."))

S.vote("Où est le problème ?", "<code>const { data } = await supabase.from(\"produits\").insert(p); afficher(\"Enregistré\");</code>", ["insert demande un tableau", "Le code ignore error", "Il manque order()", "data est toujours vide"], "B", "Un refus de la base ou de RLS passe inaperçu : le client croit que tout va bien.")
S.exercise(1, "Le catalogue filtré", "<p>Écrivez une fonction <code>chercher({ texte, max })</code>. Les deux critères sont facultatifs, et les produits épuisés sont exclus.</p>", supa("""
import { supabase } from "./client.ts";

async function chercher({ texte, max }: { texte?: string; max?: number }) {
  let q = supabase.from("produits").select("nom, prix").gt("stock", 0).order("prix");
  if (texte) q = q.ilike("nom", `%${texte}%`);
  if (max !== undefined) q = q.lte("prix", max);
  const { data, error } = await q;
  if (error) throw error;
  return data.map((p) => p.nom);
}
console.log(await chercher({}));
console.log(await chercher({ max: 100 }));
console.log(await chercher({ texte: "cuivre", max: 500 }));
""", "chercher.ts", prep=OUVERT, files=FL, size="sm"), 10)
S.exercise(2, "La statistique fausse", "<p>Un collègue calcule le chiffre d’affaires en lisant toutes les commandes puis en les additionnant. Que lui dire ?</p>", corr(["Au-delà de la limite du projet, il manque des lignes et le total est faux, sans erreur.", "Toutes les commandes voyagent jusqu’au navigateur, pour afficher un nombre.", "Écrire une vue ou une fonction SQL qui rend le total.", "Vérifier qui a le droit de l’appeler."]), 6)
S.exercise(3, "Une vue pour l’accueil", "<p>Créez une vue <code>catalogue</code> avec le nom du produit, son prix et la ville, et lisez-la. La vue doit respecter les règles RLS du visiteur.</p>", supa("""
import { supabase } from "./client.ts";

const { data, error } = await supabase.from("catalogue").select().order("prix").limit(2);
console.log(error ?? data);
""", "vue.ts", prep=OUVERT + "create view catalogue with (security_invoker = true) as select p.nom, p.prix, a.ville from produits p join artisans a on a.id = p.artisan_id where p.stock > 0;", files=FL, size="sm") + fichier("""
create view public.catalogue with (security_invoker = true) as
  select p.nom, p.prix, a.ville
  from public.produits p join public.artisans a on a.id = p.artisan_id
  where p.stock > 0;
""", "20260116_catalogue.sql", size="sm", lang="sql") + "<p>Sans <code>security_invoker</code>, la vue s’exécute avec les droits de son créateur et contourne RLS.</p>", 10)
S.section("Projet Souqly · étape 2", project("Affichez le catalogue depuis Supabase.", ["Générez les types de votre base.", "Écrivez la recherche avec filtres, tri et pages.", "Écrivez la fonction SQL <code>vendre</code>.", "Traitez <code>error</code> dans chaque appel."],
    "couper le réseau ou envoyer un prix négatif affiche un message clair."), tag="Projet")
S.section("L’essentiel", ul(["Une table devient une API ; <code>supabase-js</code> écrit les requêtes.", "On lit toujours <code>error</code>.", "Plusieurs écritures liées : une fonction SQL et <code>rpc</code>.", "Les types viennent du schéma, jamais recopiés à la main."]), tag="Résumé")

QUIZ = [
    ("Que rend supabase-js quand la base refuse une ligne ?", ["Il lance une exception", "Un objet error rempli", "Un tableau vide, sans autre information", "Il réessaie trois fois"], 1, "Il faut donc lire error à chaque appel."),
    ("Comment réunir deux écritures dans une transaction ?", ["En les écrivant sur la même ligne", "Avec une fonction SQL appelée par rpc", "Avec Promise.all", "En ajoutant un await"], 1, "Chaque appel HTTP est une transaction séparée."),
    ("À quoi sert !inner dans select ?", ["À garder les lignes même sans relation correspondante", "À écarter les lignes sans relation correspondante", "À charger la relation deux fois", "À cacher la relation au client"], 1, "C’est l’équivalent d’un INNER JOIN."),
    ("Que rend range(0, 9) ?", ["Neuf lignes au plus", "Dix lignes au plus", "La ligne 9", "Toutes les lignes sauf neuf"], 1, "Les deux bornes sont comprises."),
    ("Pourquoi calculer un total en SQL ?", ["JavaScript ne sait pas additionner", "La lecture peut être coupée à une limite", "SQL est obligatoire avec TypeScript", "Pour éviter les politiques RLS"], 1, "Au-delà de la limite, le total serait faux sans message."),
    ("Que fait security_invoker sur une vue ?", ["Il rend la vue plus rapide", "Il applique les droits de la personne qui lit", "Il interdit la lecture de la vue", "Il applique les droits de la personne qui a créé la vue"], 1, "La vue respecte alors les politiques RLS du visiteur."),
]
