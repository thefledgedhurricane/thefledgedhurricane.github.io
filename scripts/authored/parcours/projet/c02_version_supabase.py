"""Projet full-stack · 2 : version Next.js et Supabase."""
from fk import *

PREP = """

CREATE TABLE produits (id int PRIMARY KEY, nom text, prix_centimes int, stock int CHECK (stock >= 0));
CREATE TABLE commandes (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, cle uuid UNIQUE NOT NULL, client uuid NOT NULL, total_centimes int NOT NULL);
CREATE TABLE lignes (commande_id bigint REFERENCES commandes, produit_id int REFERENCES produits, quantite int, prix_centimes int);
CREATE TABLE a_envoyer (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, sujet text, contenu jsonb, envoye_le timestamptz);
INSERT INTO produits VALUES (1, 'Tapis', 120000, 1), (2, 'Vase', 9000, 12);
"""
S = Session("projet-full-stack", "c02-version-next-et-supabase", "Chemin A : Next.js et Supabase",
            "Une commande sûre, des droits en base, une interface et une mise en ligne", part="Construire deux fois")

S.section("Seul, et en ligne vendredi",
    lead("Une personne, trois semaines, un vrai produit. On utilise les services là où ils sont forts : comptes, fichiers, droits en base. On garde pour soi la seule partie délicate : <b>passer une commande</b>.")
    + tbl(["Tranche", "Ce que l’on assemble", "Cours"], [["1. voir", "App Router, Supabase, Vercel", "Next.js 1 à 3"], ["2. commander", "fonction SQL, action serveur", "Supabase 6, Next.js 4"], ["3. publier", "comptes, RLS, stockage", "Supabase 3 à 5"], ["4. exploiter", "mesures, cron, sauvegarde", "Next.js 9, DevOps 7"]])
    + goals(["écrire une commande dans une transaction ;", "relier interface, action et base ;", "vérifier les droits avec deux comptes ;", "livrer une branche avec sa base."]))

S.chapter("Le cœur", "Une commande, tout ou rien")
S.section("La fonction SQL", supasql("""
CREATE FUNCTION passer_commande(p_cle uuid, p_client uuid, p_lignes jsonb) RETURNS commandes LANGUAGE plpgsql AS $$
DECLARE c commandes; l record; v_total int := 0; v_prix int;
BEGIN
  SELECT * INTO c FROM commandes WHERE cle = p_cle AND client = p_client;
  IF FOUND THEN RETURN c; END IF;                                              -- déjà passée : même réponse

  INSERT INTO commandes (cle, client, total_centimes) VALUES (p_cle, p_client, 0) RETURNING * INTO c;
  FOR l IN SELECT * FROM jsonb_to_recordset(p_lignes) AS x(produit int, quantite int) ORDER BY produit LOOP
    IF l.quantite NOT BETWEEN 1 AND 20 THEN RAISE EXCEPTION 'quantité refusée'; END IF;
    UPDATE produits SET stock = stock - l.quantite WHERE id = l.produit AND stock >= l.quantite RETURNING prix_centimes INTO v_prix;
    IF NOT FOUND THEN RAISE EXCEPTION 'stock épuisé : produit %', l.produit; END IF;
    INSERT INTO lignes VALUES (c.id, l.produit, l.quantite, v_prix);
    v_total := v_total + v_prix * l.quantite;
  END LOOP;
  UPDATE commandes SET total_centimes = v_total WHERE id = c.id RETURNING * INTO c;
  INSERT INTO a_envoyer (sujet, contenu) VALUES ('commande', jsonb_build_object('id', c.id));   -- email plus tard, sans l'oublier
  RETURN c;
END $$;

SELECT id, total_centimes FROM passer_commande('00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-0000000000aa', '[{"produit":2,"quantite":2},{"produit":1,"quantite":1}]');
SELECT id, total_centimes FROM passer_commande('00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-0000000000aa', '[{"produit":2,"quantite":2},{"produit":1,"quantite":1}]');
SELECT id FROM passer_commande('00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-0000000000aa', '[{"produit":2,"quantite":1},{"produit":1,"quantite":1}]');
SELECT (SELECT json_agg(stock ORDER BY id) FROM produits) AS stocks, (SELECT count(*) FROM commandes) AS commandes, (SELECT count(*) FROM a_envoyer) AS emails;
""", "passer_commande.sql", prep=PREP, size="xs", montre_erreurs=True) + corr(["Le deuxième appel, identique, rend la même commande.", "La troisième commande échoue sur le tapis : le vase déjà retiré revient, tout est annulé.", "Les lignes sont prises dans l’ordre des numéros : deux commandes croisées ne se bloquent pas.", "L’email est noté dans la même transaction : ni oublié, ni envoyé pour rien."]))
S.section("Les droits", fichier("""
alter table commandes enable row level security;
create policy "lire ses commandes" on commandes for select to authenticated using (client = (select auth.uid()));
-- aucune règle d'écriture : on ne crée une commande que par la fonction

revoke execute on function passer_commande from public, anon, authenticated;
grant execute on function passer_commande to service_role;        -- appelée par notre serveur, qui connaît le vrai client
""", "migrations/0004_droits.sql", size="xs") + co("warn", "Le client est un paramètre", "La fonction reçoit <code>p_client</code>. Ouverte à tous, elle permettrait de commander au nom d’un autre. Soit on la réserve au serveur, soit elle lit <code>auth.uid()</code> elle-même."))

S.chapter("Les couches", "Du bouton à la base")
S.section("L’action", nxt("""
"use server";
import { redirect } from "next/navigation";
import { z } from "zod";
import { base, exigerClient } from "@/lib/serveur";

const Demande = z.object({ cle: z.uuid(), lignes: z.array(z.object({ produit: z.int(), quantite: z.int().min(1).max(20) })).min(1) });

export async function commander(_: { erreur?: string }, d: FormData): Promise<{ erreur?: string }> {
  const client = await exigerClient();                       // vient de la session, jamais du formulaire
  let brut: unknown; try { brut = JSON.parse(String(d.get("lignes"))); } catch { return { erreur: "Panier illisible" }; }
  const r = Demande.safeParse({ cle: d.get("cle"), lignes: brut });
  if (!r.success) return { erreur: "Panier incomplet" };

  const { data, error } = await base.rpc("passer_commande", { p_cle: r.data.cle, p_client: client.id, p_lignes: r.data.lignes });
  if (error?.message.startsWith("stock épuisé")) return { erreur: "Une pièce vient d’être vendue. Votre panier est conservé." };
  if (error) throw new Error("commande impossible", { cause: error });       // error.tsx, et le journal
  redirect(`/commandes/${data.id}`);
}
""", "app/panier/actions.ts", [{"p": "/panier", "form": {"lignes": "[]"}, "note": "panier vide"}, {"p": "/panier", "form": {"lignes": '[{"produit":1,"quantite":1}]'}, "note": "dernier tapis"}, {"p": "/panier", "form": {"lignes": '[{"produit":1,"quantite":1}]'}, "note": "un autre client"}], files={
    "lib/serveur.ts": 'let stock = 1, n = 11;\nexport const exigerClient = async () => ({ id: "aa" });\nexport const base = { async rpc(_n: string, _a: object): Promise<{ data: { id: number }; error: null | { message: string } }> { if (stock < 1) return { data: { id: 0 }, error: { message: "stock épuisé : produit 1" } }; stock--; return { data: { id: ++n }, error: null }; } };\n',
    "app/panier/page.tsx": 'import { randomUUID } from "node:crypto";\nimport { Formulaire } from "./Formulaire";\nexport const dynamic = "force-dynamic";\nexport default function P() { return <Formulaire cle={randomUUID()} />; }',
    "app/panier/Formulaire.tsx": '"use client";\nimport { useActionState } from "react";\nimport { commander } from "./actions";\nexport function Formulaire({ cle }: { cle: string }) { const [e, a, p] = useActionState(commander, {}); return <form action={a}><input type="hidden" name="cle" value={cle} />{e.erreur && <p role="alert">{e.erreur}</p>}<button disabled={p}>Commander</button></form>; }',
    "app/commandes/[id]/page.tsx": "export default function P() { return <p>Merci</p>; }"}) + caption("Pour cet exemple, <code>base.rpc</code> est un remplaçant en mémoire. La fonction SQL, elle, a été exécutée plus haut dans PostgreSQL."))
S.section("L’écran", tbl(["État", "Ce que l’on montre"], [["panier vide", "une phrase et un lien vers le catalogue"], ["envoi", "bouton bloqué, « Envoi de la commande… »"], ["pièce vendue entre-temps", "message, ligne en cause, reste du panier intact"], ["panne", "« Rien n’a été enregistré » : seulement si c’est vrai ; sinon « Vérifions votre commande »"], ["succès", "numéro, suite prévue, contact"]]) + co("key", "Après une coupure, on ne sait pas", "La commande est peut-être passée. Grâce à la clé, « Réessayer » est sans danger : même clé, même commande."))

S.chapter("En ligne", "Une branche, une base")
S.section("Le chemin d’une modification", corr(["Branche Git et migration locale : <code>supabase migration new</code>.", "Pull request : tests, aperçu Vercel, base de la branche.", "Relecture : la migration convient-elle à l’ancien code ?", "Fusion : migration d’abord, puis nouvelle version.", "Vérification : une commande d’essai, automatique, après chaque livraison."]) + fichier("""
// app/api/cron/envois/route.ts : vide la table a_envoyer, chaque minute
const { data: lot } = await base.rpc("prendre_envois", { max: 20 });      // FOR UPDATE SKIP LOCKED
for (const e of lot ?? []) await envoyer(e, { idempotencyKey: `envoi-${e.id}` });
""", "route.ts", size="xs"))

S.vote("Où calculer le total ?", "Le total de la commande.", ["Dans le navigateur, déjà affiché", "Dans la transaction, avec les prix de la base", "Dans l’email", "Dans un champ caché"], "B", "Seul le prix lu au moment de réserver le stock fait foi.")
S.exercise(1, "Annuler", "<p>Écrivez en SQL l’annulation d’une commande : stock rendu, une seule fois.</p>", supasql("""
CREATE FUNCTION annuler(p_id bigint) RETURNS text LANGUAGE plpgsql AS $$
BEGIN
  UPDATE commandes SET etat = 'annulée' WHERE id = p_id AND etat = 'reçue';
  IF NOT FOUND THEN RETURN 'rien à faire'; END IF;               -- déjà annulée, ou déjà partie
  UPDATE produits p SET stock = stock + l.quantite FROM lignes l WHERE l.commande_id = p_id AND l.produit_id = p.id;
  RETURN 'annulée';
END $$;
SELECT annuler(1); SELECT annuler(1);
SELECT nom, stock FROM produits ORDER BY id;
""", "annuler.sql", prep=PREP + "ALTER TABLE commandes ADD etat text NOT NULL DEFAULT 'reçue'; UPDATE produits SET stock = 0 WHERE id = 1; INSERT INTO commandes (cle, client, total_centimes) VALUES (gen_random_uuid(), gen_random_uuid(), 120000); INSERT INTO lignes VALUES (1, 1, 1, 120000);", size="xs"), 12)
S.exercise(2, "Deux comptes", "<p>Écrivez les cinq essais de droits à faire avec Sara et Omar avant d’ouvrir.</p>", corr(["Omar lit la commande de Sara par l’API : liste vide.", "Omar modifie le prix d’un produit d’un autre atelier : refusé.", "Sans connexion, lire les commandes : refusé.", "Appeler <code>passer_commande</code> avec la clé publique : refusé.", "Lire la photo privée d’un atelier avec un lien expiré : refusé."]), 8)
S.exercise(3, "Trop de services ?", "<p>Comptez les services extérieurs de cette version. Pour chacun, que se passe-t-il s’il tombe une heure ?</p>", corr(["Vercel : site arrêté.", "Supabase : ni catalogue frais, ni commande ; les pages en cache restent lisibles.", "Email : les messages attendent dans la table, rien n’est perdu.", "Suivi d’erreurs : on perd la vue, pas les ventes.", "Conclusion : une page d’état, et les pages publiques en cache."]), 8)
S.section("Projet · livrable 2", project("Livrez la version A.", ["Mettez la tranche « voir » en ligne le premier jour.", "Écrivez la commande et ses essais : double envoi, stock, droits.", "Ajoutez publication et photos pour les artisans.", "Faites commander cinq personnes et observez en silence."],
    "vingt clics rapides sur la dernière pièce donnent une commande et un message clair."), tag="Projet")
S.section("L’essentiel", ul(["Une transaction pour stock, commande et message à envoyer.", "Le client vient de la session, le prix de la base.", "Une clé rend « Réessayer » sans danger.", "Les services gérés font gagner des semaines ; connaissez leur panne."]), tag="Résumé")

QUIZ = [
    ("Pourquoi noter l’email dans la même transaction ?", ["Pour l’envoyer plus vite", "Pour ne jamais l’oublier, ni l’envoyer sans commande", "Pour que le client le reçoive avant la fin de la commande", "Pour économiser une table"], 1, "Les deux existent ensemble, ou pas du tout."),
    ("Que rend un second appel avec la même clé ?", ["Une erreur 500", "La commande déjà créée", "Une nouvelle commande", "Un remboursement"], 1, "Le client peut réessayer sans crainte."),
    ("D’où vient l’identité du client ?", ["Du formulaire", "De la session, lue par le serveur", "De l’adresse de la page", "D’un champ caché, rempli par le serveur"], 1, "Un champ de formulaire se modifie."),
    ("Que devient le vase déjà retiré quand le tapis manque ?", ["Il est réservé au client pendant quelques minutes", "Il revient : toute la transaction est annulée", "Il est vendu seul", "Il passe en négatif"], 1, "Tout ou rien."),
    ("Pourquoi traiter les produits dans l’ordre des numéros ?", ["Pour l’affichage", "Pour éviter que deux commandes se bloquent l’une l’autre", "Pour le prix", "Pour que les produits les plus anciens soient vendus en premier"], 1, "Un ordre commun évite l’interblocage."),
    ("Dans quel ordre livrer une migration compatible ?", ["Code, puis base", "Base, puis code", "Les deux à la même seconde", "Jamais"], 1, "Le nouveau code trouve la base prête, l’ancien marche encore."),
]
