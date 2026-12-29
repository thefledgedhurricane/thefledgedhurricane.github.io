"""Supabase · 4 : Row Level Security."""
from sk import *
from supa_base import *

B = OUVERT + COMMANDES + UTILISATEURS + f"insert into commandes (client_id, article, total) values ('{SARA}', 'Vase bleu', 90), ('{SARA}', 'Bol zellige', 70), ('{YOUSSEF}', 'Tapis berbère', 1200);"
MIENNES = """
create policy "je lis mes commandes" on commandes for select to authenticated using ((select auth.uid()) = client_id);
create policy "je passe mes commandes" on commandes for insert to authenticated with check ((select auth.uid()) = client_id);
"""


def role(uid, corps, r="authenticated"):
    return f"begin;\n{en_tant_que(r, uid)}\n{corps}\nrollback;"


S = Session("supabase", "c04-row-level-security", "Protéger les lignes avec RLS",
            "Écrire, combiner et tester des politiques d’accès dans la base", part="Protéger")

S.section("Le navigateur parle directement à votre base",
    lead("Sans serveur au milieu, qui empêche Sara de lire les commandes de Youssef ? La base elle-même. Chaque table porte ses règles : c’est la <b>Row Level Security</b>.")
    + boxes([("Requête", "select * from commandes"), ("Politique", "client_id = moi ?"), ("Résultat", "mes lignes seulement", GREEN)], label="RLS ajoute un filtre à chaque requête")
    + co("key", "Un WHERE que l’on ne peut pas retirer", "La règle s’applique à l’API, à Realtime, à un script oublié, à tout rôle qui n’a pas le droit de la contourner.")
    + goals(["écrire une politique de lecture et d’écriture ;", "distinguer <code>using</code> et <code>with check</code> ;", "gérer rôles et équipes ;", "prouver que ça marche."]))

S.chapter("Les politiques", "Fermer, puis ouvrir")
S.section("Trois états d’une table", tbl(["État", "Lecture par l’API"], [["RLS désactivée", "<b>tout le monde lit tout</b>"], ["RLS activée, aucune politique", "personne ne lit rien"], ["RLS activée, politiques", "ce que les politiques permettent"]]) + supasql("""
-- Sara, avec RLS activée et aucune politique
begin;
set local role authenticated;
select count(*) from commandes;
rollback;
""", "ferme.sql", prep=B, size="sm") + caption("Trois commandes existent, zéro est visible. Aucune erreur : l’API rend un tableau vide."))
S.section("Mes commandes, et rien d’autre", supasql("""
create policy "je lis mes commandes" on commandes
  for select to authenticated
  using ((select auth.uid()) = client_id);

-- ce que voit Sara
""" + role(SARA, "select article, total from commandes;") + """
-- ce que voit Youssef
""" + role(YOUSSEF, "select article, total from commandes;"), "lecture.sql", prep=B, size="xs") + co("info", "Se mettre à la place d’un client", "L’API fait exactement cela : elle prend le rôle <code>authenticated</code> et pose le contenu du jeton. On peut donc tester ses règles dans un éditeur SQL.")
    + co("tip", "(select auth.uid())", "Avec le <code>select</code>, PostgreSQL calcule la valeur une fois par requête et non une fois par ligne. Ajoutez aussi un index sur <code>client_id</code>."))
S.section("using et with check", tbl(["Clause", "Porte sur", "Sert à"], [["<code>using</code>", "la ligne qui existe déjà", "<code>select</code>, <code>update</code>, <code>delete</code>"], ["<code>with check</code>", "la ligne telle qu’elle sera écrite", "<code>insert</code>, <code>update</code>"]]) + supasql("""
create policy "je passe mes commandes" on commandes
  for insert to authenticated
  with check ((select auth.uid()) = client_id);

-- Sara commande au nom de Youssef
""" + role(SARA, f"insert into commandes (client_id, article, total) values ('{YOUSSEF}', 'Tapis', 1200);"), "ecriture.sql", prep=B + MIENNES.split("\n")[1], size="xs", montre_erreurs=True) + co("warn", "Le trou classique du UPDATE", "Une politique <code>update</code> avec un <code>using</code> et un <code>with check (true)</code> laisse Sara donner sa commande à Youssef, ou en changer le total. RLS choisit les <b>lignes</b>, pas les colonnes : pour figer une colonne, on retire le droit avec <code>revoke update</code> puis <code>grant update (adresse)</code>."))

S.chapter("Des règles réelles", "Artisans, équipes, administrateurs")
S.section("Un artisan gère ses produits", supasql("""
create policy "tout le monde lit" on produits for select to anon, authenticated using (true);

create policy "l'artisan modifie" on produits
  for update to authenticated
  using (artisan_id in (select id from artisans where compte = (select auth.uid())))
  with check (artisan_id in (select id from artisans where compte = (select auth.uid())));

-- Sara tient l'atelier 2 : le produit 2 est à elle, le produit 1 non
""" + role(SARA, "update produits set prix = 95 where id in (1, 2) returning id, nom, prix;"), "artisans.sql", prep=SCHEMA + UTILISATEURS + f"alter table artisans add compte uuid references auth.users; update artisans set compte = '{SARA}' where id = 2; alter table artisans enable row level security; create policy l on artisans for select using (true); alter table produits enable row level security;", size="xs") + co("key", "Une seule ligne modifiée", "Le produit 1 n’est pas « refusé » : il est invisible pour cette modification. Votre code doit donc vérifier le nombre de lignes touchées."))
S.section("Un administrateur", supasql("""
create schema if not exists prive;
create or replace function prive.est_admin() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profils where id = (select auth.uid()) and role = 'admin')
$$;
grant usage on schema prive to authenticated;

create policy "l'administrateur lit tout" on commandes
  for select to authenticated using ((select prive.est_admin()));
""" + role(SARA, "select count(*) as vues_par_sara from commandes;") + "\n" + role(YOUSSEF, "select count(*) as vues_par_youssef from commandes;"), "admin.sql",
    prep=B + MIENNES + f"create table profils (id uuid primary key, role text not null default 'client'); alter table profils enable row level security; insert into profils values ('{SARA}', 'admin'), ('{YOUSSEF}', 'client');", size="xs") + cols(co("info", "Les politiques s’additionnent", "Deux politiques sur la même action sont reliées par <b>OU</b>. Sara voit ses commandes ou, comme administratrice, toutes."), co("warn", "security definer", "La fonction s’exécute avec les droits de son auteur et passe outre RLS. On la garde courte, hors du schéma <code>public</code>, avec un <code>search_path</code> vide.")))

S.chapter("Prouver", "Une règle non testée est une supposition")
S.section("Des tests dans la base", fichier("""
begin;
select plan(3);

select tests.authenticate_as('sara');
select results_eq('select count(*) from commandes', array[2::bigint], 'Sara voit ses deux commandes');
select throws_ok(
  $$ insert into commandes (client_id, article, total) values (tests.get_supabase_uid('youssef'), 'x', 1) $$,
  '42501', null, 'Sara ne commande pas pour un autre');

select tests.clear_authentication();
select is_empty('select 1 from commandes', 'un visiteur ne voit rien');

select * from finish();
rollback;
""", "supabase/tests/commandes.test.sql", size="sm", lang="sql") + caption("Lancé par <code>supabase test db</code>, avec pgTAP et les fonctions d’aide du paquet <code>basejump-supabase_test_helpers</code>. Exemple non exécuté pour ce cours.") + tbl(["À tester pour chaque table", "Résultat attendu"], [["visiteur sans compte", "rien, ou le public seulement"], ["compte A sur une ligne de A", "permis"], ["compte A sur une ligne de B", "zéro ligne ou refus"], ["écrire au nom d’un autre", "refus 42501"]]))
S.section("Et depuis l’API", supa("""
import { createClient } from "@supabase/supabase-js";
const nouveau = () => createClient(process.env.SUPABASE_URL!, process.env.SUPABASE_PUBLISHABLE_KEY!, { auth: { persistSession: false } });

const sara = nouveau(), youssef = nouveau(), visiteur = nouveau();
await sara.auth.signUp({ email: "s@example.com", password: "tapis-vert-2026" });
await youssef.auth.signUp({ email: "y@example.com", password: "tapis-bleu-2026" });

await sara.from("commandes").insert({ article: "Vase bleu", total: 90 });       // client_id rempli par défaut

console.log("Sara    :", (await sara.from("commandes").select("article")).data);
console.log("Youssef :", (await youssef.from("commandes").select("article")).data);
console.log("visiteur:", (await visiteur.from("commandes").select("article")).data);
const vol = await youssef.from("commandes").insert({ client_id: (await sara.auth.getUser()).data.user!.id, article: "x", total: 1 });
console.log("vol     :", vol.status, vol.error?.message);
""", "droits.ts", prep=COMMANDES + MIENNES, size="xs"))

S.vote("Que voit-elle ?", "RLS est activée sur <code>commandes</code>, sans aucune politique. Sara, connectée, lit la table. Que reçoit-elle ?", ["Toutes les commandes", "Ses commandes", "Un tableau vide", "Une erreur 500"], "C", "Sans politique, rien n’est permis. L’absence d’erreur surprend souvent : pensez aux politiques devant une liste vide.")
S.exercise(1, "Des avis", "<p>Écrivez les politiques d’une table <code>avis(id, client_id, produit_id, texte)</code> : tout le monde lit ; un client connecté écrit en son nom et supprime les siens ; personne ne modifie.</p>", supasql("""
alter table avis enable row level security;
create policy "lecture publique" on avis for select to anon, authenticated using (true);
create policy "écrire en mon nom" on avis for insert to authenticated with check ((select auth.uid()) = client_id);
create policy "supprimer les miens" on avis for delete to authenticated using ((select auth.uid()) = client_id);
-- aucune politique update : personne ne modifie

select policyname, cmd from pg_policies where tablename = 'avis' order by cmd;
""", "avis.sql", prep="create table avis (id bigint generated always as identity primary key, client_id uuid not null, produit_id bigint not null, texte text not null);", size="sm"), 10)
S.exercise(2, "Trouver la faille", "<p>Qu’est-ce qui ne va pas ?</p>" + fichier("""
create policy "lecture" on profils for select using (true);
create policy "modifier" on profils for update to authenticated
  using ((select auth.uid()) = id);        -- profils(id, nom, telephone, role)
""", "profils.sql", size="sm"), corr(["La première règle donne le téléphone de tous les clients à tout visiteur.", "La seconde laisse chacun modifier sa ligne entière, donc sa colonne <code>role</code> : tout le monde peut devenir administrateur.", "Lecture : limiter à sa propre ligne, et exposer les noms publics par une vue.", "Écriture : <code>revoke update on profils from authenticated;</code> puis <code>grant update (nom, telephone) on profils to authenticated;</code>."]), 8)
S.exercise(3, "Un atelier à plusieurs", "<p>Un atelier a plusieurs membres : <code>membres(atelier_id, compte, role)</code>. Écrivez la règle de lecture des commandes d’un atelier. Quel index faut-il ?</p>", fichier("""
create policy "les membres lisent" on commandes_atelier for select to authenticated
using (atelier_id in (select atelier_id from membres where compte = (select auth.uid())));

create index on membres (compte, atelier_id);
create index on commandes_atelier (atelier_id);
""", "ateliers.sql", size="sm") + "<p>Une politique sur <code>membres</code> qui lit <code>membres</code> tourne en rond. On passe alors par une fonction <code>security definer</code>.</p>", 10)
S.section("Projet Souqly · étape 4", project("Fermez toutes les tables.", ["Activez RLS partout et écrivez les politiques.", "Dressez un tableau : table, visiteur, client, artisan, administrateur.", "Écrivez un test pour chaque case « interdit ».", "Lancez le conseiller de sécurité du tableau de bord."],
    "avec deux comptes et la console du navigateur, aucun ne lit les données de l’autre."), tag="Projet")
S.section("L’essentiel", ul(["RLS sans politique ferme tout ; sans RLS, tout est ouvert.", "<code>using</code> regarde l’ancienne ligne, <code>with check</code> la nouvelle.", "RLS filtre les lignes ; les droits de colonne se règlent avec <code>grant</code>.", "Chaque interdiction a son test."]), tag="Résumé")

QUIZ = [
    ("Que lit l’API sur une table avec RLS activée et sans politique ?", ["Toutes les lignes", "Aucune ligne", "Les dix premières lignes", "Les lignes sans propriétaire"], 1, "Tout est refusé tant qu’aucune politique n’ouvre."),
    ("Quelle clause contrôle la ligne insérée ?", ["using", "with check", "order by", "returning"], 1, "using concerne les lignes déjà présentes."),
    ("Deux politiques select existent sur une table. Comment se combinent-elles ?", ["Il faut satisfaire les deux", "Une seule suffit", "La plus récente l’emporte", "Elles s’annulent"], 1, "Les politiques permissives sont reliées par OU."),
    ("Que se passe-t-il quand un UPDATE vise la ligne d’un autre ?", ["La base lance toujours une erreur", "Aucune ligne n’est modifiée", "La ligne est modifiée", "La session est fermée"], 1, "La ligne est invisible ; il faut vérifier le nombre de lignes."),
    ("Comment empêcher un client de modifier sa colonne role ?", ["Avec un bouton désactivé", "Avec des droits par colonne", "Avec un index sur role", "En renommant la colonne"], 1, "RLS choisit les lignes ; grant choisit les colonnes."),
    ("Pourquoi écrire (select auth.uid()) ?", ["La valeur est calculée une fois par ligne lue", "La valeur est calculée une fois par requête", "Pour cacher l’identifiant", "Pour autoriser les visiteurs"], 1, "Sur une grande table, la différence de vitesse est nette."),
]
