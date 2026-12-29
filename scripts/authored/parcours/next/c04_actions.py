"""Next.js · 4 : actions serveur et formulaires."""
from fk import *

S = Session("nextjs-vercel", "c04-actions-serveur-et-formulaires", "Actions serveur et formulaires",
            "Écrire des données sans API, valider, répondre et rester sûr", part="Construire")

S.section("Un formulaire qui marche sans JavaScript",
    lead("Une action serveur est une fonction du serveur que l’on donne à un formulaire. Le navigateur l’appelle comme il envoie un formulaire depuis trente ans. Une fois React chargé, l’envoi se fait sans recharger la page.")
    + boxes([("Formulaire", "champs nommés"), ("Action", "vérifier, écrire"), ("Cache", "oublier"), ("Réponse", "message ou page", GREEN)], label="Le trajet d’une action")
    + goals(["écrire et valider une action ;", "rendre les erreurs champ par champ ;", "montrer l’attente ;", "traiter chaque action comme une porte publique."]))

S.chapter("Écrire", "De la validation à la redirection")
PAGE = {"app/produits/page.tsx": 'import { lire } from "@/lib/base";\nexport const dynamic = "force-dynamic";\nexport default async function P() { return <ul>{(await lire()).map((p) => <li key={p.nom}>{p.nom} : {p.prix} MAD</li>)}</ul>; }',
        "lib/base.ts": 'import { readFile, writeFile } from "node:fs/promises";\ntype P = { nom: string; prix: number };\nexport async function lire(): Promise<P[]> { try { return JSON.parse(await readFile("produits.json", "utf8")); } catch { return []; } }\nexport async function ajouter(p: P) { await writeFile("produits.json", JSON.stringify([...(await lire()), p])); }\n'}
FORMULAIRE = '''"use client";
import { useActionState } from "react";
import { creerProduit } from "./actions";

export function Formulaire() {
  const [etat, action, enCours] = useActionState(creerProduit, {});
  return (
    <form action={action}>
      <label>Nom <input name="nom" defaultValue={etat.valeurs?.nom} aria-invalid={!!etat.erreurs?.nom} /></label>
      {etat.erreurs?.nom && <p role="alert">{etat.erreurs.nom[0]}</p>}
      <label>Prix <input name="prix" defaultValue={etat.valeurs?.prix} aria-invalid={!!etat.erreurs?.prix} /></label>
      {etat.erreurs?.prix && <p role="alert">{etat.erreurs.prix[0]}</p>}
      <button disabled={enCours}>{enCours ? "Envoi…" : "Publier"}</button>
    </form>
  );
}
'''
ACTION = '''
"use server";
import { redirect } from "next/navigation";
import { z } from "zod";
import { ajouter } from "@/lib/base";

const Produit = z.object({
  nom: z.string().trim().min(2, "Donnez un nom d’au moins deux lettres"),
  prix: z.coerce.number("Un nombre, par exemple 90").positive("Le prix doit être positif"),
});
export type Etat = { erreurs?: { nom?: string[]; prix?: string[] }; valeurs?: { nom: string; prix: string } };

export async function creerProduit(_avant: Etat, donnees: FormData): Promise<Etat> {
  const brut = { nom: String(donnees.get("nom") ?? ""), prix: String(donnees.get("prix") ?? "") };
  const r = Produit.safeParse(brut);
  if (!r.success) return { erreurs: z.flattenError(r.error).fieldErrors, valeurs: brut };   // rien n'est perdu

  await ajouter(r.data);
  redirect("/produits");                                    // hors de tout try : redirect lance une exception
}
'''
S.section("L’action", nxt(ACTION, "app/nouveau/actions.ts", [{"p": "/nouveau", "form": {"nom": "B", "prix": "abc"}, "note": "refusé"}, {"p": "/nouveau", "form": {"nom": "Bol", "prix": "35"}, "note": "accepté"}, "/produits"],
    files={**PAGE, "app/nouveau/Formulaire.tsx": FORMULAIRE, "app/nouveau/page.tsx": 'import { Formulaire } from "./Formulaire";\nexport default function P() { return <Formulaire />; }'}) + caption("Ces envois ont été faits sans JavaScript, comme un navigateur ancien : le formulaire fonctionne quand même."))
S.section("Le formulaire", fichier(FORMULAIRE, "app/nouveau/Formulaire.tsx") + co("key", "L’état vient du serveur", "<code>useActionState</code> garde la dernière réponse de l’action. Les mêmes règles Zod peuvent aussi vérifier dans le navigateur, pour le confort. Celles du serveur, elles, protègent."))
S.section("Répondre tout de suite", composant("""
import { useOptimistic, useState, useTransition } from "react";

export function Favori({ enregistrer }: { enregistrer: (v: boolean) => Promise<void> }) {
  const [favori, setFavori] = useState(false);
  const [vu, prevoir] = useOptimistic(favori);
  const [, demarrer] = useTransition();
  const basculer = () => demarrer(async () => {
    const voulu = !vu;
    prevoir(voulu);                                       // affiché avant la réponse
    try { await enregistrer(voulu); demarrer(() => setFavori(voulu)); } catch { /* React revient seul à l'ancienne valeur */ }
  });
  return <button aria-pressed={vu} onClick={basculer}>{vu ? "♥" : "♡"}</button>;
}
""", "Favori.tsx", """
let echoue = false;
render(<Favori enregistrer={async () => { await new Promise((r) => setTimeout(r, 40)); if (echoue) throw new Error('réseau'); }} />);
const b = screen.getByRole('button'); const voir = (t: string) => console.log(t.padEnd(24), b.textContent);
await user.click(b); voir('juste après le clic'); await attendre(80); voir('réponse reçue');
echoue = true; await user.click(b); voir('second clic'); await attendre(80); voir('le serveur a échoué');
""", size="xs") + co("warn", "Pas pour un paiement", "L’affichage optimiste convient à un geste sans gravité. Pour de l’argent, on attend la vraie réponse."))

S.chapter("Rester sûr", "Une action est une adresse publique")
S.section("Trois contrôles, à chaque fois", fichier("""
"use server";
export async function supprimerProduit(donnees: FormData) {
  const client = await exigerSession();                              // 1. qui ?
  const id = z.coerce.number().int().positive().parse(donnees.get("id"));   // 2. quoi ?

  const n = await db.delete(produits)
    .where(and(eq(produits.id, id), eq(produits.artisanId, client.artisanId)));   // 3. à lui ?
  if (n.rowCount === 0) throw new Error("Produit introuvable");

  updateTag("produits");
}
""", "app/produits/actions.ts", size="sm") + co("warn", "Le bouton est caché ? Et alors ?", "Next.js donne à chaque action un identifiant, et n’importe qui peut envoyer une demande avec d’autres valeurs. Contrôler les droits dans la page ne protège pas l’action.") + tbl(["Offert par Next.js", "À vous"], [["identifiants difficiles à deviner, actions inutilisées retirées", "session et droits"], ["contrôle de l’origine de la demande", "validation de chaque valeur"], ["corps limité à 1 Mo par défaut", "limite du nombre d’essais"]]))
S.section("Ce que l’on rend", corr(["Un résultat attendu (champ faux, stock épuisé) : le <b>rendre</b>.", "Un imprévu (base absente) : le laisser <b>lever</b>, <code>error.tsx</code> l’affiche.", "Jamais le message d’une erreur SQL au visiteur.", "Seulement les champs utiles : la valeur rendue part dans le navigateur."]) + js("""
class Redirection extends Error {}
const redirect = (p) => { throw new Redirection(p); };                 // c'est ainsi que Next.js s'arrête

async function mauvaise() { try { redirect("/merci"); } catch { return { erreur: "Échec de la commande" }; } }
async function bonne() { try { /* écrire */ } catch { return { erreur: "Échec" }; } redirect("/merci"); }
console.log(await mauvaise());
await bonne().catch((e) => console.log("redirigé vers", e.message));
""", "redirect.js"))
S.section("Action, route ou API à part ?", tbl(["Besoin", "Choix"], [["un formulaire de ce site", "action serveur"], ["un webhook, une application mobile, un partenaire", "route HTTP"], ["lire des données pour une page", "composant serveur, sans action"], ["un back-end Spring ou Python existant", "l’appeler depuis le serveur Next.js"]]))

S.vote("Où est la faille ?", "La page <code>/admin</code> vérifie la session. L’action <code>supprimerClient(id)</code> ne vérifie rien.", ["Aucune : la page protège", "L’action peut être appelée sans passer par la page", "Il manque un CSS", "Le mot « use server » est mal placé"], "B", "Une action est une porte séparée : elle a besoin de sa propre serrure.")
S.exercise(1, "Double clic", "<p>Un client pressé clique deux fois sur « Commander » et reçoit deux tapis. Donnez une protection à l’écran, et une au serveur.</p>", corr(["Écran : bouton désactivé pendant l’envoi, avec <code>enCours</code>.", "Serveur : un numéro unique créé avec la page, dans un champ caché.", "Colonne unique en base : le second envoi retrouve la première commande.", "La première protège du geste, la seconde du réseau."]), 8)
S.exercise(2, "Le prix caché", "<p>Que penser de <code>&lt;input type=\"hidden\" name=\"prix\" value=\"1200\"&gt;</code> ?</p>", corr(["Le visiteur peut écrire 1.", "Un champ caché n’est caché qu’à l’œil.", "Envoyer l’identifiant et la quantité, relire le prix en base.", "Vérifier aussi la quantité : ni négative, ni mille."]), 5)
S.exercise(3, "Relire", "<p>Trouvez trois défauts.</p>" + fichier("""
"use server";
export async function changerEmail(id: number, email: string) {
  try {
    await db.update(clients).set({ email }).where(eq(clients.id, id));
    redirect("/profil");
  } catch (e) { return { erreur: String(e) }; }
}
""", "actions.ts", size="sm"), corr(["L’identifiant vient du navigateur : on change l’email de n’importe qui, puis on demande un nouveau mot de passe.", "Aucune validation, ni preuve que l’adresse appartient à la personne.", "<code>redirect</code> dans <code>try</code> : le succès devient une erreur.", "Et <code>String(e)</code> montre au visiteur les détails de la base."]), 8)
S.section("Projet Souqly · étape 4", project("Laissez les artisans publier.", ["Écrivez création, modification et suppression.", "Rendez les erreurs champ par champ, sans perdre la saisie.", "Ajoutez les trois contrôles à chaque action.", "Essayez sans JavaScript, puis avec un réseau lent."],
    "une demande envoyée à la main pour modifier le produit d’un autre est refusée."), tag="Projet")
S.section("L’essentiel", ul(["Une action reçoit des champs et rend un état.", "Attendu : rendre. Imprévu : lever.", "Qui, quoi, à lui : trois contrôles dans chaque action.", "<code>redirect</code> se place hors du <code>try</code>."]), tag="Résumé")

QUIZ = [
    ("Que rend useActionState ?", ["Une page complète", "L’état rendu par l’action, l’action et l’attente", "L’état du formulaire, sa validation et son style", "Une route"], 1, "On affiche ainsi erreurs et progression."),
    ("Pourquoi garder les valeurs saisies après une erreur ?", ["Pour les statistiques", "Pour éviter à la personne de tout retaper", "Pour les enregistrer malgré tout dans la base", "React l’exige"], 1, "Un formulaire vidé fait abandonner."),
    ("Que se passe-t-il si redirect() est dans un try ?", ["La redirection a lieu, puis le catch s’exécute aussi", "Le catch l’attrape et la redirection n’a pas lieu", "La page redirige deux fois", "Le build échoue"], 1, "redirect fonctionne en levant une exception."),
    ("Une action serveur est-elle joignable sans la page ?", ["Non, jamais", "Oui, comme toute adresse HTTP", "Seulement en développement", "Seulement par un administrateur"], 1, "Elle doit donc vérifier session et droits elle-même."),
    ("Quel choix pour recevoir un webhook de paiement ?", ["Une action serveur", "Une route HTTP", "Un composant client", "Un layout"], 1, "Le prestataire appelle une adresse stable, avec sa signature."),
    ("Que vaut un champ caché contenant le prix ?", ["Beaucoup : le visiteur ne peut pas le voir", "Rien : le visiteur peut le changer", "Il est chiffré par HTTPS", "Il est vérifié par React"], 1, "Le serveur relit le prix lui-même."),
]
