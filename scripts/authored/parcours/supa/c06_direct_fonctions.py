"""Supabase · 6 : Realtime et Edge Functions."""
from sk import *
from supa_base import *

S = Session("supabase", "c06-direct-et-edge-functions", "Direct et Edge Functions",
            "Mettre l’écran à jour tout seul, et exécuter du code de confiance", part="Enrichir")

S.section("Deux besoins que la base ne couvre pas seule",
    lead("Driss attend une commande, l’écran ouvert. Il ne devrait pas recharger la page. Et quand elle arrive, il faut appeler la banque avec une clé que le navigateur ne doit jamais voir.")
    + tbl(["Besoin", "Pièce"], [["prévenir l’écran d’un changement", "Realtime"], ["exécuter du code avec un secret", "Edge Function"], ["lancer un travail à heure fixe", "pg_cron"], ["réagir à une écriture", "déclencheur ou webhook de base"]])
    + goals(["choisir entre les trois modes du direct ;", "écrire et sécuriser une fonction ;", "vérifier une signature ;", "programmer une tâche."]))

S.chapter("Le direct", "Sans recharger")
S.section("Trois modes", tbl(["Mode", "Transporte", "Exemple"], [["Broadcast", "un message, sans passer par une table", "« Amina écrit… », nouvelle commande"], ["Presence", "qui est là", "deux personnes modifient la même fiche"], ["Postgres Changes", "les lignes modifiées", "petit tableau de bord interne"]]) + co("tip", "Broadcast d’abord", "Supabase le recommande pour la charge : un déclencheur choisit ce qui part et à qui. Avec Postgres Changes, chaque modification est vérifiée pour chaque abonné."))
S.section("Prévenir l’artisan", fichier("""
create function public.annoncer_commande() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  perform realtime.send(
    jsonb_build_object('numero', new.id, 'total', new.total),   -- le strict nécessaire
    'nouvelle_commande',                                        -- l'événement
    'atelier:' || new.atelier_id,                               -- le canal
    true);                                                      -- privé
  return new;
end $$;
create trigger annonce after insert on public.commandes
  for each row execute function public.annoncer_commande();

create policy "les membres écoutent leur atelier" on realtime.messages
  for select to authenticated
  using ((select realtime.topic()) in (select 'atelier:' || atelier_id from public.membres where compte = (select auth.uid())));
""", "20260122_direct.sql", size="xs", lang="sql") + fichier("""
useEffect(() => {
  const canal = supabase.channel(`atelier:${atelierId}`, { config: { private: true } })
    .on("broadcast", { event: "nouvelle_commande" }, () => queryClient.invalidateQueries({ queryKey: ["commandes"] }))
    .subscribe();
  return () => { supabase.removeChannel(canal); };            // sinon, un abonnement de plus à chaque visite
}, [atelierId]);
""", "useCommandes.ts", size="xs") + co("key", "Le message prévient, la base fait foi", "À la réception, on recharge la liste. Un message peut se perdre pendant une coupure : on recharge aussi à la reconnexion.") + caption("Exemples non exécutés : le service Realtime n’était pas installé sur notre machine de test."))
S.section("Faut-il vraiment du direct ?", tbl(["Situation", "Solution simple"], [["l’état d’une livraison change deux fois par jour", "recharger au retour sur la page"], ["un compteur de visites", "demander toutes les 30 secondes"], ["une nouvelle commande à préparer", "direct"], ["une discussion", "direct"]]) + co("info", "Le coût", "Chaque onglet ouvert garde une connexion. Les offres limitent leur nombre."))

S.chapter("Les Edge Functions", "Du code de confiance, près de la base")
S.section("Une première fonction", deno("""
Deno.serve(async (req) => {
  if (req.method !== "POST") return Response.json({ erreur: "POST attendu" }, { status: 405 });

  const corps = await req.json().catch(() => null);
  const total = Number(corps?.total);
  if (!Number.isFinite(total) || total <= 0) return Response.json({ erreur: "total invalide" }, { status: 422 });

  return Response.json({ total, livraison: total >= 500 ? 0 : 40 });
});
""", "supabase/functions/livraison/index.ts", [{"m": "POST", "p": "/", "json": {"total": 620}}, {"m": "POST", "p": "/", "json": {"total": 120}}, {"m": "POST", "p": "/", "json": {"total": "x"}}, "/"], size="sm") + fichier("""
npx supabase functions new livraison
npx supabase functions serve                     # en local
npx supabase secrets set CLE_BANQUE=…            # jamais dans le code
npx supabase functions deploy livraison
""", "terminal.sh", size="sm") + co("info", "Deno, pas Node.js", "Le code est du TypeScript standard, avec <code>fetch</code>, <code>Request</code> et <code>Response</code>. Les paquets npm s’importent avec <code>npm:</code>."))
S.section("Agir au nom du client, ou du serveur", fichier("""
import { createClient } from "npm:@supabase/supabase-js@2";

Deno.serve(async (req) => {
  // 1. au nom du client : les politiques RLS s'appliquent
  const client = createClient(URL_PROJET, CLE_PUBLIQUE, {
    global: { headers: { Authorization: req.headers.get("Authorization") ?? "" } },
  });
  const { data: { user } } = await client.auth.getUser();
  if (!user) return new Response("Non connecté", { status: 401 });

  // 2. avec la clé secrète : tout est permis, donc on filtre soi-même
  const admin = createClient(URL_PROJET, CLE_SECRETE);
  const { data } = await admin.from("commandes").select("id, total").eq("client_id", user.id);
  return Response.json(data);
});
""", "index.ts", size="xs") + co("warn", "La clé secrète efface vos protections", "Dès qu’elle apparaît, chaque requête doit contenir son propre contrôle. Préférez la première forme tant qu’elle suffit."))
S.section("Recevoir un webhook signé", deno("""
const SECRET = Deno.env.get("SECRET_WEBHOOK")!;
const enc = new TextEncoder();
const cle = await crypto.subtle.importKey("raw", enc.encode(SECRET), { name: "HMAC", hash: "SHA-256" }, false, ["verify"]);
const octets = (hexa: string) => Uint8Array.from(hexa.match(/../g) ?? [], (x) => parseInt(x, 16));

Deno.serve(async (req) => {
  const brut = await req.text();                                        // le texte exact, avant JSON.parse
  const signature = octets(req.headers.get("x-signature") ?? "");
  const authentique = await crypto.subtle.verify("HMAC", cle, signature, enc.encode(brut));
  if (!authentique) return new Response("signature refusée", { status: 401 });

  const evenement = JSON.parse(brut);
  console.log("paiement", evenement.reference, "reçu");
  return new Response("ok");
});
""", "paiement/index.ts", [{"m": "POST", "p": "/", "corps": '{"reference":"A12"}', "h": {"x-signature": __import__("hmac").new(b"secret-demo", b'{"reference":"A12"}', "sha256").hexdigest()}, "note": "signé"}, {"m": "POST", "p": "/", "corps": '{"reference":"A13"}', "h": {"x-signature": "00ff"}, "note": "imité"}], env={"SECRET_WEBHOOK": "secret-demo"}) + co("tip", "Une fonction publique, mais vérifiée", "La banque n’a pas de compte Supabase : on déploie avec <code>--no-verify-jwt</code>. La signature remplace le jeton."))

S.chapter("À heure fixe", "pg_cron et files")
S.section("Un travail chaque nuit", fichier("""
select cron.schedule('paniers-abandonnes', '0 3 * * *', $$
  delete from public.paniers where modifie_le < now() - interval '30 days'
$$);

select jobname, status, start_time from cron.job_run_details order by start_time desc limit 5;
""", "20260123_taches.sql", size="sm", lang="sql") + tbl(["Travail", "Où"], [["nettoyer, calculer un résumé", "<code>pg_cron</code>, en SQL"], ["envoyer 500 emails", "une file (<code>pgmq</code>) lue par une fonction"], ["convertir une vidéo", "ailleurs : une fonction a un temps et une mémoire limités"]]) + co("warn", "L’heure est en UTC", "Le Maroc est à UTC+1 presque toute l’année, et à UTC pendant le ramadan. Une tâche à 3 h UTC peut donc tomber à 3 h ou 4 h."))

S.vote("Où mettre ce code ?", "Il faut appeler l’API d’une banque avec une clé privée. Où ?", ["Dans le navigateur, clé cachée dans une variable", "Dans une politique RLS", "Dans une Edge Function, clé dans les secrets", "Dans le stockage"], "C", "Tout ce qui arrive au navigateur se lit. La clé reste côté serveur.")
S.exercise(1, "Frais par ville", "<p>Écrivez une fonction qui rend 20 MAD pour Fès, 40 ailleurs, et 422 si la ville manque.</p>", deno("""
const TARIFS: Record<string, number> = { "Fès": 20 };

Deno.serve((req) => {
  const ville = new URL(req.url).searchParams.get("ville")?.trim();
  if (!ville) return Response.json({ erreur: "ville manquante" }, { status: 422 });
  return Response.json({ ville, frais: TARIFS[ville] ?? 40 });
});
""", "frais/index.ts", ["/?ville=F%C3%A8s", "/?ville=Oujda", "/"], size="sm"), 8)
S.exercise(2, "Le message perdu", "<p>Le téléphone de Driss passe dans un tunnel pendant deux minutes. Trois commandes arrivent. Que voit-il en sortant, et que faut-il prévoir ?</p>", corr(["Les messages envoyés pendant la coupure ne sont pas gardés pour lui.", "À la reconnexion, recharger la liste depuis la base.", "Recharger aussi quand l’onglet redevient visible.", "Pour une alerte indispensable, ajouter une notification ou un SMS."]), 6)
S.exercise(3, "Deux fois le même webhook", "<p>La banque envoie deux fois le même événement. Comment éviter de livrer deux fois ?</p>", fichier("""
create table evenements_recus (id text primary key, recu_le timestamptz default now());

insert into evenements_recus (id) values ('evt_123')
on conflict do nothing
returning id;                      -- aucune ligne : déjà traité, on répond 200 et on s'arrête
""", "idempotence.sql", size="sm") + "<p>L’enregistrement de l’événement et la mise à jour de la commande se font dans la même transaction, donc dans une seule fonction SQL.</p>", 8)
S.section("Projet Souqly · étape 6", project("Ajoutez le direct et une fonction.", ["Prévenez l’artisan d’une nouvelle commande par Broadcast.", "Écrivez la fonction qui calcule la livraison.", "Recevez un webhook signé, avec une signature fausse refusée.", "Programmez le nettoyage des paniers."],
    "envoyer deux fois le même webhook ne change la commande qu’une fois."), tag="Projet")
S.section("L’essentiel", ul(["Le direct prévient ; la base fait foi.", "Un secret vit dans une fonction, jamais dans le navigateur.", "Un webhook se vérifie sur le texte brut, puis se traite une seule fois.", "Les tâches programmées suivent l’heure UTC."]), tag="Résumé")

QUIZ = [
    ("Que faire à la réception d’un message du direct ?", ["Faire confiance à son contenu", "Recharger les données depuis la base", "Fermer la connexion", "Recharger tout le site"], 1, "La base est la seule source sûre."),
    ("Pourquoi appeler removeChannel au nettoyage de l’effet ?", ["Pour recevoir plus vite le prochain message", "Pour ne pas accumuler les abonnements", "Pour déconnecter le client", "Pour gagner un rendu"], 1, "Chaque visite de la page en créerait un de plus."),
    ("Pourquoi lire le texte brut avant JSON.parse dans un webhook ?", ["JSON.parse est trop lent", "La signature porte sur les octets exacts reçus", "Le JSON peut être vide", "La signature est rangée à l’intérieur du JSON reçu"], 1, "Un JSON réécrit peut différer d’un espace et changer la signature."),
    ("Quel est le risque d’utiliser la clé secrète dans une fonction ?", ["Elle ralentit la réponse", "RLS ne protège plus les requêtes", "Elle expire chaque nuit", "Elle bloque le direct"], 1, "Le filtre par client devient votre responsabilité."),
    ("Où ranger la clé de la banque ?", ["Dans le code de la fonction", "Dans les secrets du projet", "Dans la table profils", "Dans une variable NEXT_PUBLIC"], 1, "Les secrets sont lus par la fonction, hors de Git."),
    ("Quel mode du direct indique qui est en ligne ?", ["Broadcast", "Presence", "Postgres Changes", "Storage"], 1, "Presence partage l’état des personnes connectées."),
]
