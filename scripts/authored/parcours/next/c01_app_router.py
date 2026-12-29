"""Next.js et Vercel · 1 : l’App Router et le rendu."""
from fk import *

DONNEES = {"lib/produits.ts": """
export type Produit = { id: number; nom: string; ville: string; prix: number };
const produits: Produit[] = [{ id: 1, nom: "Tapis berbère", ville: "Azilal", prix: 1200 }, { id: 2, nom: "Vase bleu", ville: "Safi", prix: 90 }, { id: 3, nom: "Bol en zellige", ville: "Fès", prix: 35 }];
export async function lireProduits() { return produits; }
export async function lireProduit(id: number) { return produits.find((p) => p.id === id); }
"""}
S = Session("nextjs-vercel", "c01-app-router-et-rendu", "Next.js : pages, serveur et navigateur",
            "Routes par dossiers, composants serveur et client, page prête d’avance ou à la demande", part="Construire")

S.section("Une page blanche, puis une roue, puis la boutique",
    lead("Une application React seule envoie une page vide et un gros programme. Le téléphone télécharge, exécute, demande les données, puis affiche. Next.js prépare la page <b>sur le serveur</b> : le client lit tout de suite, et les moteurs de recherche aussi.")
    + tbl(["", "React avec Vite", "Next.js"], [["Première réponse", "page presque vide", "page complète"], ["Accès à la base", "par une API", "directement, dans un composant serveur"], ["Il faut un serveur", "non", "oui, sauf export statique"], ["Convient à", "outil interne, tableau de bord", "boutique, site public, application complète"]])
    + goals(["créer des routes avec des dossiers ;", "choisir entre composant serveur et client ;", "lire le tableau de <code>next build</code> ;", "passer des données au navigateur."])
    + caption("Ce cours utilise Next.js 16. Les pages montrées ont été construites avec <code>next build</code>, puis visitées."))

S.chapter("Des dossiers, des pages", "La route se lit dans l’arborescence")
S.section("Le catalogue", nxt("""
import Link from "next/link";
import { lireProduits } from "@/lib/produits";

export default async function Catalogue() {                    // un composant serveur peut être async
  const produits = await lireProduits();
  return (
    <main>
      <h1>Catalogue</h1>
      <ul>
        {produits.map((p) => <li key={p.id}><Link href={`/produits/${p.id}`}>{p.nom}</Link></li>)}
      </ul>
    </main>
  );
}
""", "app/produits/page.tsx", ["/produits"], files={**DONNEES, "app/page.tsx": "export default function P() { return <h1>Souqly</h1>; }"}) + tbl(["Fichier", "Adresse"], [["<code>app/page.tsx</code>", "<code>/</code>"], ["<code>app/produits/page.tsx</code>", "<code>/produits</code>"], ["<code>app/produits/[id]/page.tsx</code>", "<code>/produits/7</code>"], ["<code>app/(compte)/profil/page.tsx</code>", "<code>/profil</code> : les parenthèses n’apparaissent pas"], ["<code>app/aide/[...chemin]/page.tsx</code>", "<code>/aide/a/b/c</code>"], ["<code>app/_outils/…</code>", "aucune : dossier privé"]]))
S.section("Une page par produit", nxt("""
import { notFound } from "next/navigation";
import { lireProduit, lireProduits } from "@/lib/produits";

export async function generateStaticParams() {                 // pages préparées pendant le build
  return (await lireProduits()).map((p) => ({ id: String(p.id) }));
}

export default async function Fiche({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;                                 // depuis Next 15, il faut attendre
  const p = await lireProduit(Number(id));
  if (!p) notFound();                                          // rend la page 404, avec le bon statut
  return <main><h1>{p.nom}</h1><p>{p.ville}, {p.prix} MAD</p></main>;
}
""", "app/produits/[id]/page.tsx", ["/produits/2", "/produits/99"], files={**DONNEES, "app/not-found.tsx": "export default function N() { return <p>Cette page n’existe pas.</p>; }"}, build=True)
    + co("key", "Lire le tableau", "<b>○</b> page fixe. <b>●</b> pages fixes, une par paramètre connu. <b>ƒ</b> page calculée à chaque demande. Regardez-le à chaque construction : une page devenue ƒ sans raison coûte en temps et en argent."))

S.chapter("Serveur ou navigateur ?", "La frontière la plus importante")
S.section("Deux familles", tbl(["", "Composant serveur (par défaut)", "Composant client (<code>\"use client\"</code>)"], [["S’exécute", "sur le serveur", "sur le serveur pour la première page, puis dans le navigateur"], ["Peut lire", "base, fichiers, secrets", "<code>window</code>, position, stockage local"], ["État, clics, effets", "non", "oui"], ["Code envoyé au client", "aucun", "le sien et celui de ses imports"]]) + nxt("""
import { lireProduit } from "@/lib/produits";
import { Quantite } from "./Quantite";

export default async function Page() {
  const p = await lireProduit(2);
  const cleBanque = process.env.CLE_BANQUE;                    // reste ici
  console.log("clé lue sur le serveur :", Boolean(cleBanque));
  return <main><h1>{p!.nom}</h1><Quantite prix={p!.prix} /></main>;     // seul « prix » voyage
}
""", "app/vase/page.tsx", ["/vase"], files={**DONNEES, "app/vase/Quantite.tsx": '"use client";\nimport { useState } from "react";\nexport function Quantite({ prix }: { prix: number }) {\n  const [n, setN] = useState(1);\n  return <button onClick={() => setN(n + 1)}>{n} × {prix} MAD</button>;\n}\n'}, env={"CLE_BANQUE": "x"}, build=False)
    + fichier("""
"use client";
import { useState } from "react";

export function Quantite({ prix }: { prix: number }) {
  const [n, setN] = useState(1);
  return <button onClick={() => setN(n + 1)}>{n} × {prix} MAD</button>;
}
""", "app/vase/Quantite.tsx", size="xs") + co("info", "Page fixe", "La page est préparée une fois, pendant le build : la ligne du journal s’affiche alors, pas à chaque visite."))
S.section("Garder la frontière basse", corr(["Laisser la page et les listes sur le serveur.", "Mettre <code>\"use client\"</code> sur le bouton, pas sur la page.", "Passer un composant serveur comme <code>children</code> d’un composant client : il reste sur le serveur.", "Ne passer que des valeurs simples : textes, nombres, dates, objets. Pas de fonction, sauf une action serveur.", "Écrire <code>import \"server-only\"</code> dans les fichiers qui lisent la base."]) + co("warn", "Tout ce qui est passé se lit", "Un objet <code>client</code> entier donné à un composant client arrive dans la page, téléphone et adresse compris. Choisissez les champs."))
S.section("Même page, autre résultat : l’hydratation", js("""
const serveur = () => new Date("2026-12-29T23:30:00Z").toLocaleDateString("fr-FR", { timeZone: "UTC" });
const navigateur = () => new Date("2026-12-29T23:30:00Z").toLocaleDateString("fr-FR", { timeZone: "Europe/Paris" });
console.log("serveur    :", serveur());
console.log("à Paris    :", navigateur(), serveur() === navigateur() ? "" : "→ erreur d'hydratation");
""", "date.js") + co("def", "Hydratation", "React reprend le HTML du serveur et y branche les clics. Le texte doit être identique des deux côtés. Dates sans fuseau, <code>Math.random()</code> et <code>localStorage</code> sont les causes habituelles."))

S.vote("Où mettre « use client » ?", "Une page affiche 200 produits. Chacun a un bouton « favori ».", ["En haut de la page", "Dans le composant du bouton", "Dans le layout", "Dans chaque fichier"], "B", "Les 200 fiches restent sur le serveur : seul le petit bouton part dans le navigateur.")
S.exercise(1, "Serveur ou client ?", "<p>(a) menu qui s’ouvre, (b) liste des commandes lue en base, (c) carte géographique interactive, (d) pied de page, (e) champ de recherche avec suggestions.</p>", corr(["Serveur : (b) et (d).", "Client : (a), (c) et (e).", "Pour (a), <code>&lt;details&gt;</code> ou <code>popover</code> évitent même le JavaScript."]), 5)
S.exercise(2, "Les adresses", "<p>Donnez les fichiers pour : <code>/</code>, <code>/ateliers</code>, <code>/ateliers/amina</code>, <code>/ateliers/amina/avis</code>, et <code>/connexion</code> rangée dans un groupe « compte ».</p>", corr(["<code>app/page.tsx</code>", "<code>app/ateliers/page.tsx</code>", "<code>app/ateliers/[atelier]/page.tsx</code>", "<code>app/ateliers/[atelier]/avis/page.tsx</code>", "<code>app/(compte)/connexion/page.tsx</code>"]), 6)
S.exercise(3, "La fuite", "<p>Que voit un curieux dans le code source de la page ? <code>&lt;Avatar client={client} /&gt;</code>, où <code>client</code> vient de <code>select * from clients</code> et <code>Avatar</code> est un composant client.</p>", corr(["Tout l’objet : email, téléphone, mot de passe haché.", "Corriger l’appel : <code>&lt;Avatar nom={client.nom} photo={client.photo} /&gt;</code>.", "Corriger la source : une fonction <code>lireProfilPublic</code> qui choisit ses colonnes."]), 6)
S.section("Projet Souqly · étape 1", project("Démarrez Souqly avec Next.js.", ["Créez le projet avec <code>npx create-next-app@latest</code>.", "Écrivez l’accueil, le catalogue et la fiche.", "Ajoutez un choix de quantité, seul composant client.", "Lisez le tableau de <code>next build</code>."],
    "avec JavaScript désactivé, on lit encore tout le catalogue."), tag="Projet")
S.section("L’essentiel", ul(["Un dossier est un morceau d’adresse, <code>page.tsx</code> une page.", "Serveur par défaut, client pour les interactions.", "Ce que l’on passe au client devient public.", "Le tableau du build dit quand chaque page est calculée."]), tag="Résumé")

QUIZ = [
    ("Que signifie ƒ dans le tableau de next build ?", ["Une page en erreur", "Une page calculée à chaque demande", "Une page préparée une fois pendant le build", "Une fonction JavaScript"], 1, "Une page fixe porte le signe ○."),
    ("Que peut faire un composant serveur ?", ["Écouter un clic", "Lire la base de données", "Utiliser useState", "Lire localStorage"], 1, "Il ne s’exécute jamais dans le navigateur."),
    ("À quoi sert generateStaticParams ?", ["À valider un formulaire", "À lister les pages à préparer pendant le build", "À lister les paramètres acceptés dans l’adresse de recherche", "À traduire les adresses"], 1, "Une page fixe est créée pour chaque paramètre rendu."),
    ("Un composant client s’exécute-t-il aussi sur le serveur ?", ["Jamais", "Oui, pour produire la première page", "Seulement en développement", "Seulement sur Vercel"], 1, "D’où l’erreur « window is not defined »."),
    ("Que devient une propriété passée à un composant client ?", ["Elle reste secrète", "Elle voyage dans la page et peut être lue", "Elle est chiffrée", "Elle reste au serveur, seul le rendu voyage"], 1, "On ne passe que ce qui peut être public."),
    ("Quelle est la cause fréquente d’une erreur d’hydratation ?", ["Une image trop lourde", "Un texte différent entre serveur et navigateur", "Un composant client placé dans une page serveur", "Trop de composants"], 1, "Une date locale ou un nombre au hasard suffit."),
]
