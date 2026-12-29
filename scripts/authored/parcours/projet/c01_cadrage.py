"""Projet full-stack · 1 : cadrage et architecture."""
from fk import *

S = Session("projet-full-stack", "c01-cadrage-et-architecture", "Du besoin au plan",
            "Parler aux gens, choisir une première version, dessiner, estimer", part="Préparer")

S.section("Six mois de code, personne ne l’utilise",
    lead("Vous savez maintenant construire une interface, une API, une base, et les mettre en ligne. Reste la question la plus difficile : <b>quoi construire ?</b> Ce cours réunit les deux parcours, front-end et back-end, dans un produit complet : Souqly, de l’idée à la soutenance.")
    + boxes([("Besoin", "écouter"), ("Version 1", "peu, mais complet"), ("Architecture", "dessiner"), ("Construire", "par tranches"), ("Exploiter", "mesurer, corriger", GREEN)], label="Le chemin du projet")
    + goals(["mener cinq entretiens utiles ;", "écrire des récits vérifiables ;", "dessiner l’architecture ;", "prévoir le travail par tranches."]))

S.chapter("Le besoin", "Avant l’écran")
S.section("De vraies questions", tbl(["À éviter", "À demander"], [["« Utiliseriez-vous une application pour vendre ? »", "« Comment avez-vous vendu votre dernière pièce ? »"], ["« Combien paieriez-vous ? »", "« Que payez-vous aujourd’hui pour cela ? »"], ["« Aimez-vous cette maquette ? »", "« Vous voulez publier ce vase. Montrez-moi. »"]]) + co("key", "Le passé, pas l’avenir", "Les gens sont polis, et se trompent sur ce qu’ils feront. Ce qu’ils ont fait hier ne ment pas. Cinq entretiens d’une demi-heure changent souvent tout le projet."))
S.section("Un récit que l’on peut vérifier", fichier("""
Récit : publier un produit
En tant qu’artisane, je veux publier une pièce depuis mon téléphone, afin de vendre sans ordinateur.

Critères
  Étant donné une photo de 8 Mo et un réseau lent
  Quand Amina valide nom, prix et stock
  Alors la fiche est en ligne en moins de 30 secondes, et l’envoi reprend après une coupure

  Étant donné un prix vide ou négatif
  Alors un message explique la faute, et la photo n’est pas perdue

Hors sujet : plusieurs photos, vidéo, traduction automatique
""", "recits/publier.md", size="sm", lang="text") + co("tip", "« Hors sujet »", "C’est la ligne qui sauve le calendrier. On y met tout ce que quelqu’un pourrait supposer."))
S.section("Choisir la version 1", js("""
const idees = [
  ["acheter, paiement à la livraison", 10, 5], ["publier un produit", 9, 5], ["paiement par carte", 6, 8], ["avis des clients", 5, 3],
  ["discussion en direct", 4, 8], ["conseils par IA", 4, 5], ["thème sombre", 1, 1],
];
let reste = 18;
for (const [nom, valeur, effort] of idees.toSorted((a, b) => b[1] / b[2] - a[1] / a[2])) {
  const pris = effort <= reste; if (pris) reste -= effort;
  console.log(pris ? "v1    " : "après ", nom.padEnd(34), (valeur / effort).toFixed(1));
}
""", "version1.js", size="xs") + co("warn", "Le calcul propose, vous décidez", "Le thème sombre passe grâce à son petit effort, le paiement par carte non. Est-ce raisonnable pour une boutique ? Ici, oui : au Maroc, le paiement à la livraison reste courant. Ailleurs, non."))

S.chapter("L’architecture", "Assez de dessin pour commencer")
S.section("Trois schémas suffisent", tbl(["Schéma", "Montre", "Pour qui"], [["contexte", "Souqly, ses utilisateurs, banque, transporteur, email", "tout le monde"], ["conteneurs", "site, API, base, stockage, file", "l’équipe"], ["parcours critique", "la commande, étape par étape, pannes comprises", "ceux qui codent"]]) + boxes([("Site", "Next.js"), ("API", "Spring Boot ou Supabase"), ("PostgreSQL", "vérité"), ("File", "emails, photos"), ("Stockage", "images", GREEN)], label="Les conteneurs de Souqly"))
S.section("Deux chemins, un même produit", tbl(["", "Chemin A : Next.js et Supabase", "Chemin B : Next.js et Spring Boot"], [["Règles métier", "actions serveur, fonctions SQL, RLS", "services Java"], ["Première version", "2 à 3 semaines, seul", "4 à 6 semaines, à deux"], ["Équipe idéale", "petite, TypeScript", "séparée, ou habituée à Java"], ["Exploitation", "Vercel, Supabase", "conteneurs, base gérée"], ["À surveiller", "règles RLS, dépendance aux services", "deux livraisons à coordonner"]]) + co("key", "Faites les deux", "Le chapitre 2 suit le chemin A, le chapitre 3 le chemin B, avec la même interface et les mêmes tests. Comparer vaut mieux que dix articles. Durées données en ordre de grandeur, pour un étudiant à plein temps."))
S.section("Le contrat d’abord", fichier("""
export const Produit = z.object({
  id: z.uuid(), nom: z.string().min(2).max(80), prixCentimes: z.int().positive(),
  stock: z.int().nonnegative(), atelier: z.object({ id: z.uuid(), nom: z.string() }), photo: z.url().nullable(),
});
export const PasserCommande = z.object({
  cle: z.uuid(),                                                     // une seule commande par clé
  lignes: z.array(z.object({ produitId: z.uuid(), quantite: z.int().min(1).max(20) })).min(1),
  livraison: z.object({ nom: z.string(), telephone: z.string(), adresse: z.string(), ville: z.string() }),
});                                                                   // aucun prix : le serveur le relit
""", "packages/contrats/index.ts", size="xs") + caption("Interface et serveur avancent ensemble : l’une avec des réponses simulées (MSW), l’autre avec ses tests."))

S.chapter("Le plan", "Des tranches, pas des couches")
S.section("Une tranche traverse tout", tbl(["Par couches", "Par tranches"], [["semaine 1 : toute la base", "semaine 1 : voir un produit, en ligne"], ["semaine 2 : toute l’API", "semaine 2 : passer une commande"], ["semaine 3 : tous les écrans", "semaine 3 : publier un produit"], ["semaine 4 : on découvre que rien ne s’emboîte", "chaque semaine : quelque chose à montrer"]]) + js("""
// trois estimations par tranche : optimiste, probable, pessimiste (jours)
const tranches = { "voir": [2, 3, 6], "commander": [4, 6, 14], "publier": [3, 5, 10], "exploiter": [2, 4, 9] };
let jours = 0, variance = 0;
for (const [o, p, x] of Object.values(tranches)) { jours += (o + 4 * p + x) / 6; variance += ((x - o) / 6) ** 2; }
console.log("moyenne :", jours.toFixed(0), "jours | à annoncer :", Math.ceil(jours + 1.65 * Math.sqrt(variance)), "jours");
""", "estimer.js") + co("def", "Terminé", "Écrit, testé, relu, en ligne, surveillé, documenté. « Il ne reste que les tests » veut dire « pas terminé »."))

S.vote("Première semaine", "Que livrer en premier ?", ["Tout le schéma de la base", "Une page produit réelle, en ligne, avec sa CI", "Le système de design complet", "La connexion avec cinq fournisseurs"], "B", "Une tranche fine traverse tout : elle révèle tôt les problèmes de base, de déploiement et de droits.")
S.exercise(1, "Réécrire", "<p>« Le site doit être rapide et moderne. » Faites-en deux critères vérifiables.</p>", corr(["« Sur un téléphone moyen en 4G, le catalogue s’affiche en moins de 2,5 s au 75<sup>e</sup> centile. »", "« Une personne qui n’a jamais vu le site commande en moins de trois minutes, sans aide. »", "« Moderne » : demander un exemple aimé et un exemple détesté."]), 6)
S.exercise(2, "Le parcours qui casse", "<p>Commande : vérifier le stock, enregistrer, prévenir l’artisan, écrire au client. Pour chaque étape, que se passe-t-il en cas de panne ?</p>", corr(["Stock et commande : une seule transaction, tout ou rien.", "Artisan et client : dans la file, écrits dans la même transaction, puis réessayés.", "Réponse perdue : la clé de commande évite le double.", "Le client voit un numéro dès que la transaction est validée."]), 10)
S.exercise(3, "Dire non", "<p>À deux semaines de la fin, le client demande la discussion en direct. Que répondre ?</p>", corr(["Chercher le besoin : « poser une question sur une pièce ».", "Proposer plus petit : un lien WhatsApp vers l’atelier, en une heure.", "Sinon, montrer le plan : « Elle entre si autre chose sort. Laquelle ? »", "Écrire la décision."]), 6)
S.section("Projet · livrable 1", project("Écrivez le dossier de départ.", ["Menez trois entretiens au moins et notez les faits.", "Rédigez six récits, avec critères et hors sujet.", "Dessinez les trois schémas.", "Écrivez le contrat et un plan par tranches."],
    "une personne extérieure lit quatre pages et raconte votre version 1 sans se tromper."), tag="Projet")
S.section("L’essentiel", ul(["On demande ce qui a été fait, pas ce qui le serait.", "Une version 1 est petite et complète.", "Le contrat permet d’avancer à deux.", "Chaque semaine, une tranche en ligne."]), tag="Résumé")

QUIZ = [
    ("Quelle question donne une réponse utile ?", ["Aimeriez-vous cette idée ?", "Comment avez-vous fait la dernière fois ?", "Paieriez-vous 100 MAD ?", "Que voudriez-vous voir dans notre application ?"], 1, "Un fait passé est plus sûr qu’une intention."),
    ("Qu’est-ce qu’une tranche verticale ?", ["Toute la base de données", "Une fonction complète, de l’écran à la base", "Une colonne CSS", "Un écran complet, avec des données inventées"], 1, "Elle peut être montrée et utilisée."),
    ("Pourquoi écrire une partie « hors sujet » ?", ["Pour remplir la page", "Pour rendre visibles les limites avant de commencer", "Pour cacher un oubli", "Pour garder la liste des idées à faire la semaine suivante"], 1, "On évite les attentes silencieuses."),
    ("Pourquoi le contrat de commande ne contient-il aucun prix ?", ["Parce que le client le connaît déjà à l’écran", "Parce que le serveur le relit lui-même", "Pour aller plus vite", "Parce qu’il est secret"], 1, "Le client pourrait envoyer 1 dirham."),
    ("Quand une tâche est-elle terminée ?", ["Quand le code est écrit", "Quand elle est en ligne, testée et surveillée", "Quand elle marche chez moi", "Quand la relecture est faite et le code fusionné"], 1, "Le reste du travail existe, même s’il ne se voit pas."),
    ("Que faire d’une demande tardive ?", ["L’accepter toujours", "Chercher le besoin, puis échanger contre autre chose", "La refuser sans parler", "La placer en tête de liste et repousser la date de fin"], 1, "Le temps ne s’étend pas : quelque chose doit sortir."),
]
