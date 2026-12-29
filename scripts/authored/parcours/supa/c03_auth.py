"""Supabase · 3 : Auth."""
from sk import *
from supa_base import *

CL = 'import { createClient } from "@supabase/supabase-js";\nexport const supabase = createClient(process.env.SUPABASE_URL!, process.env.SUPABASE_PUBLISHABLE_KEY!);'
FL = {"client.ts": CL}
PROFILS = """
create table profils (id uuid primary key references auth.users on delete cascade, nom text not null, role text not null default 'client');
alter table profils enable row level security;
create policy "mon profil" on profils for select to authenticated using (id = auth.uid());
create or replace function creer_profil() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.profils (id, nom) values (new.id, coalesce(new.raw_user_meta_data ->> 'nom', 'Sans nom'));
  return new;
end $$;
drop trigger if exists a_l_inscription on auth.users;
create trigger a_l_inscription after insert on auth.users for each row execute function creer_profil();
"""

S = Session("supabase", "c03-comptes-et-connexion", "Comptes et connexion",
            "Inscription, sessions, connexion sans mot de passe et profils", part="Protéger")

S.section("Ne réécrivez pas l’authentification",
    lead("Hachage, confirmation d’email, mot de passe oublié, connexion Google, limites contre les robots : c’est long, et chaque oubli est une faille. Supabase Auth s’en charge.")
    + boxes([("Formulaire", "email, mot de passe"), ("Auth", "vérifie, crée un jeton"), ("Navigateur", "garde la session"), ("API", "lit le jeton"), ("RLS", "auth.uid()", GREEN)], label="Du formulaire à la base")
    + goals(["inscrire et connecter un client ;", "comprendre la session et son renouvellement ;", "créer un profil automatiquement ;", "proposer d’autres modes de connexion."]))

S.chapter("Les comptes", "S’inscrire, se connecter, sortir")
S.section("Inscription et connexion", supa("""
import { supabase } from "./client.ts";

const inscription = await supabase.auth.signUp({
  email: "sara@example.com", password: "tapis-vert-2026",
  options: { data: { nom: "Sara" } },
});
console.log("inscrite :", inscription.data.user?.email, inscription.error?.message ?? "");

await supabase.auth.signOut();
const faux = await supabase.auth.signInWithPassword({ email: "sara@example.com", password: "autre" });
console.log(faux.error?.status, faux.error?.code);

const inconnu = await supabase.auth.signInWithPassword({ email: "personne@example.com", password: "autre" });
console.log(inconnu.error?.status, inconnu.error?.code);

const bon = await supabase.auth.signInWithPassword({ email: "sara@example.com", password: "tapis-vert-2026" });
console.log("connectée :", bon.data.user?.email);
""", "comptes.ts", files=FL, size="sm") + co("key", "Même réponse pour les deux échecs", "On ne révèle pas quelles adresses sont inscrites. Gardez cette règle dans vos propres messages.") + caption("La confirmation par email est coupée sur notre copie locale. Gardez-la en production."))
S.section("Dans le jeton", supa("""
import { supabase } from "./client.ts";
const { data } = await supabase.auth.signUp({ email: "sara@example.com", password: "tapis-vert-2026" });

const contenu = JSON.parse(Buffer.from(data.session!.access_token.split(".")[1], "base64url").toString());
console.log({ role: contenu.role, aud: contenu.aud, "sub = id du compte": contenu.sub === data.user!.id });
console.log("durée :", contenu.exp - contenu.iat, "secondes");

const neuf = await supabase.auth.refreshSession();
console.log("jeton renouvelé :", neuf.data.session!.refresh_token !== data.session!.refresh_token);
""", "jeton.ts", files=FL, size="sm") + tbl(["Jeton", "Durée", "Rôle"], [["d’accès", "une heure environ", "joint à chaque requête ; la base y lit <code>auth.uid()</code>"], ["de renouvellement", "longue, usage unique", "obtenir un nouveau jeton d’accès"]]) + co("warn", "getSession ou getUser ?", "Sur un serveur, <code>getSession()</code> lit un cookie que le client peut avoir modifié. Pour décider d’un droit, utilisez <code>getClaims()</code> ou <code>getUser()</code>, qui vérifient le jeton."))
S.section("Un profil créé à l’inscription", supa("""
import { supabase } from "./client.ts";

await supabase.auth.signUp({ email: "sara@example.com", password: "tapis-vert-2026", options: { data: { nom: "Sara" } } });
const { data } = await supabase.from("profils").select("nom, role").single();
console.log(data);
""", "profil.ts", prep=PROFILS, files=FL, size="sm") + fichier("""
create table public.profils (
  id   uuid primary key references auth.users on delete cascade,
  nom  text not null,
  role text not null default 'client'
);
create function public.creer_profil() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  insert into public.profils (id, nom)
  values (new.id, coalesce(new.raw_user_meta_data ->> 'nom', 'Sans nom'));
  return new;
end $$;
create trigger a_l_inscription after insert on auth.users
  for each row execute function public.creer_profil();
""", "20260118_profils.sql", size="xs", lang="sql") + co("warn", "Le rôle ne vient jamais du client", "<code>options.data</code> est choisi par la personne qui s’inscrit. Y lire <code>role: \"admin\"</code> donnerait les clés à n’importe qui. Un rôle se range dans une table protégée ou dans <code>app_metadata</code>, modifiable par le serveur seul."))

S.chapter("Au-delà du mot de passe", "Lien, code, réseau social, second facteur")
S.section("Les modes de connexion", tbl(["Mode", "Code", "À savoir"], [["lien par email", "<code>signInWithOtp({ email })</code>", "pas de mot de passe à retenir ; dépend de la boîte de réception"], ["code par SMS", "<code>signInWithOtp({ phone })</code>", "pratique au Maroc ; chaque SMS est payant"], ["Google, Apple…", "<code>signInWithOAuth({ provider: \"google\" })</code>", "déclarer l’adresse de retour chez le fournisseur"], ["second facteur", "<code>auth.mfa.enroll(…)</code>", "à exiger pour les administrateurs"]]) + fichier("""
await supabase.auth.signInWithOAuth({
  provider: "google",
  options: { redirectTo: "https://souqly.example/auth/retour" },   // doit être dans la liste autorisée
});
""", "google.ts", size="sm") + co("info", "Les emails d’essai sont limités", "Le service d’envoi fourni sert aux tests. Pour de vrais clients, branchez votre fournisseur d’emails dans les réglages."))
S.section("Suivre la session dans React", fichier("""
export function useSession() {
  const [session, setSession] = useState<Session | null | undefined>(undefined);   // undefined : on ne sait pas encore

  useEffect(() => {
    const { data } = supabase.auth.onAuthStateChange((_evenement, s) => setSession(s));
    return () => data.subscription.unsubscribe();
  }, []);

  return session;
}
""", "useSession.ts", size="sm") + cols(co("tip", "Trois états", "Inconnu, déconnecté, connecté. Sans le premier, la page de connexion apparaît un instant à un client déjà connecté."), co("warn", "Ce n’est qu’un affichage", "Cacher un bouton n’est pas une protection. La base doit refuser aussi : c’est le chapitre suivant.")))

S.vote("Où ranger le rôle ?", "Souqly a des clients, des artisans et des administrateurs. Où ranger ce rôle ?", ["Dans options.data à l’inscription", "Dans le localStorage du navigateur", "Dans une table que seul le serveur modifie", "Dans l’adresse de la page"], "C", "Les autres endroits sont modifiables par la personne connectée.")
S.exercise(1, "Un message utile", "<p>Écrivez une fonction qui transforme le code d’erreur d’Auth en message pour le client.</p>", js("""
const MESSAGES = {
  invalid_credentials: "Email ou mot de passe incorrect.",
  email_not_confirmed: "Confirmez votre adresse : un email vous a été envoyé.",
  weak_password: "Choisissez un mot de passe plus long.",
  over_request_rate_limit: "Trop d'essais. Réessayez dans quelques minutes.",
};
const message = (erreur) => MESSAGES[erreur?.code] ?? "Connexion impossible pour le moment.";

console.log(message({ code: "invalid_credentials" }));
console.log(message({ code: "unexpected_failure" }));
""", "messages.js"), 6)
S.exercise(2, "Mot de passe oublié", "<p>Décrivez les étapes, du clic au nouveau mot de passe. Quel message après le premier formulaire ?</p>", corr(["<code>resetPasswordForEmail(email, { redirectTo })</code>.", "Message identique, que le compte existe ou non : « Si cette adresse est inscrite, un lien vient de partir. »", "Le lien ouvre votre page avec une session temporaire.", "La page appelle <code>updateUser({ password })</code>.", "On prévient le client par email que son mot de passe a changé."]), 8)
S.exercise(3, "Supprimer mon compte", "<p>Un client demande la suppression de son compte. Pourquoi ne peut-on pas le faire depuis le navigateur, et que devient son historique ?</p>", corr(["Supprimer un compte demande la clé secrète : <code>auth.admin.deleteUser(id)</code>, côté serveur.", "Le serveur vérifie que l’identifiant est celui de la personne connectée.", "Les tables liées avec <code>on delete cascade</code> se vident.", "Les factures à conserver doivent être détachées ou rendues anonymes, selon la loi et votre comptable."]), 8)
S.section("Projet Souqly · étape 3", project("Ouvrez des comptes.", ["Créez les pages d’inscription, de connexion et de mot de passe oublié.", "Ajoutez la table des profils et son déclencheur.", "Ajoutez une connexion par Google ou par lien.", "Affichez « Bonjour Sara » sans clignotement au chargement."],
    "modifier <code>role</code> depuis la console du navigateur ne change rien."), tag="Projet")
S.section("L’essentiel", ul(["Auth gère comptes et jetons ; la base lit <code>auth.uid()</code>.", "Le jeton d’accès est court et se renouvelle.", "Les métadonnées de l’inscription ne donnent aucun droit.", "Un profil se crée avec un déclencheur, dans la même transaction."]), tag="Résumé")

QUIZ = [
    ("Que contient auth.uid() ?", ["L’identifiant de la session, lu dans la base", "L’identifiant du compte, lu dans le jeton", "Le rôle PostgreSQL de la base", "Le numéro de la commande"], 1, "C’est le lien entre la connexion et vos tables."),
    ("Pourquoi ne pas lire le rôle dans options.data ?", ["Ce champ est limité à dix lettres", "La personne qui s’inscrit choisit cette valeur", "Il est effacé après une heure", "Cette valeur est visible de tous les autres comptes"], 1, "Un attaquant écrirait simplement « admin »."),
    ("Que faire côté serveur pour vérifier l’identité ?", ["Lire getSession()", "Appeler getClaims() ou getUser()", "Lire le nom dans l’adresse", "Faire confiance au bouton affiché"], 1, "Ces méthodes vérifient le jeton."),
    ("À quoi sert le jeton de renouvellement ?", ["À changer de mot de passe", "À obtenir un nouveau jeton d’accès", "À confirmer l’adresse email", "À signer les images"], 1, "Le client reste connecté sans retaper son mot de passe."),
    ("Que répondre à « mot de passe oublié » pour une adresse inconnue ?", ["« Adresse inconnue »", "Le même message que pour une adresse connue", "Une erreur 500", "Un lien vers l’inscription seulement"], 1, "On ne révèle pas qui est client."),
    ("Pourquoi trois états pour la session dans React ?", ["Pour distinguer un artisan d’un client et d’un administrateur", "Pour distinguer « pas encore connu » de « déconnecté »", "React exige trois valeurs", "Pour garder trois comptes"], 1, "Cela évite d’afficher la page de connexion par erreur."),
]
