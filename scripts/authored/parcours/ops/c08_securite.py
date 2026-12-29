"""DevOps · 8 : sécurité de bout en bout."""
from sk import *

S = Session("devops-cloud", "c08-securite-et-reprise", "Sécurité et reprise après incident",
            "OWASP, dépendances, secrets, sauvegardes et exercice de reprise", part="Exploiter")

S.section("Personne ne nous attaque, nous sommes trop petits",
    lead("Les robots ne lisent pas votre chiffre d’affaires. Quelques minutes après sa mise en ligne, un serveur reçoit déjà des essais sur <code>/wp-login.php</code> et <code>/.env</code>.")
    + co("key", "Se demander quatre choses", "Que protège-t-on ? Contre qui ? Par où entreraient-ils ? Que ferait-on alors ? Une heure devant un tableau, avec un schéma de Souqly, trouve plus de failles que bien des outils.")
    + goals(["relier chaque risque à une protection ;", "surveiller ses dépendances ;", "gérer les secrets ;", "prouver que l’on sait repartir."]))

S.chapter("Les risques", "Et leur protection")
S.section("Les familles de l’OWASP", tbl(["Risque", "Dans Souqly", "Protection"], [["contrôle d’accès défaillant", "lire la commande d’un autre", "vérifier le propriétaire, tester avec deux comptes"], ["mauvaise configuration", "base ouverte, page d’erreur détaillée", "tout en code, relu"], ["chaîne d’approvisionnement", "un paquet npm piégé", "verrouillage, analyse, délai avant mise à jour"], ["cryptographie", "mot de passe en SHA-1", "Argon2 ou bcrypt, TLS partout"], ["injection", "SQL, commande, HTML", "paramètres, échappement"], ["conception", "pas de limite d’essais", "penser l’abus dès le début"], ["authentification", "sessions sans fin", "fournisseur éprouvé, second facteur"], ["intégrité", "mise à jour non signée", "signatures, provenance"], ["journaux et alertes", "attaque vue après trois mois", "alertes sur les refus"], ["erreurs mal traitées", "une exception ouvre la porte", "refuser en cas de doute"]]) + caption("Les dix familles suivent l’édition 2025 du classement OWASP, avec nos exemples."))
S.section("Faire appeler votre serveur : SSRF", js("""
import { BlockList, isIP } from "node:net";
import { lookup } from "node:dns/promises";
const interdit = new BlockList();
for (const [r, n] of [["10.0.0.0", 8], ["172.16.0.0", 12], ["192.168.0.0", 16], ["127.0.0.0", 8], ["169.254.0.0", 16], ["0.0.0.0", 8], ["100.64.0.0", 10]]) interdit.addSubnet(r, n);
interdit.addAddress("::1", "ipv6"); interdit.addSubnet("fc00::", 7, "ipv6"); interdit.addSubnet("fe80::", 10, "ipv6");

async function permis(adresse) {
  const u = new URL(adresse);
  if (u.protocol !== "https:") return "refusé : https seulement";
  const hote = u.hostname.replace(/^\\[|\\]$/g, "");
  const ips = isIP(hote) ? [{ address: hote, family: isIP(hote) }] : await lookup(hote, { all: true });
  return ips.some((i) => interdit.check(i.address, i.family === 6 ? "ipv6" : "ipv4")) ? "refusé : réseau interne" : "permis";
}
for (const a of ["https://93.184.216.34/photo.jpg", "http://93.184.216.34/", "https://169.254.169.254/latest/meta-data", "https://localhost/admin", "https://[::1]/"])
  console.log(a.padEnd(42), await permis(a));
""", "ssrf.js", size="xs") + co("warn", "Vérifier, puis se connecter à la même adresse", "Le nom peut changer d’adresse entre le contrôle et l’appel. On se connecte à l’adresse vérifiée, on refuse les redirections, ou l’on passe par un proxy de sortie."))
S.section("Des en-têtes qui protègent", tbl(["En-tête", "Effet"], [["<code>Strict-Transport-Security</code>", "le navigateur n’utilise plus que HTTPS"], ["<code>Content-Security-Policy</code>", "seuls vos scripts s’exécutent"], ["<code>X-Content-Type-Options: nosniff</code>", "une image reste une image"], ["<code>Referrer-Policy</code>", "vos adresses ne partent pas ailleurs"], ["cookie <code>HttpOnly; Secure; SameSite=Lax</code>", "session hors de portée des scripts et des autres sites"]]))

S.chapter("Ce que vous n’avez pas écrit", "Dépendances et secrets")
S.section("Mille paquets inconnus", js("""
const verrou = { "express@5.1.0": ["body-parser@2.2.0", "debug@4.4.0"], "body-parser@2.2.0": ["qs@6.14.0", "debug@4.4.0"], "qs@6.14.0": ["side-channel@1.1.0"], "debug@4.4.0": ["ms@2.1.3"], "side-channel@1.1.0": [], "ms@2.1.3": [] };
function chemins(cible, de = "express@5.1.0", trajet = [de]) {
  if (de.startsWith(cible)) return [trajet.join(" → ")];
  return verrou[de].flatMap((d) => chemins(cible, d, [...trajet, d]));
}
console.log(Object.keys(verrou).length - 1, "paquets pour un seul demandé");
console.log(chemins("qs").join("\\n"));
""", "arbre.js") + corr(["Garder le fichier de verrouillage dans Git, installer avec <code>npm ci</code>.", "Laisser Dependabot ou Renovate proposer les mises à jour.", "Attendre quelques jours une version toute neuve, sauf correctif de sécurité : beaucoup de paquets piégés sont retirés en peu de temps.", "Couper les scripts d’installation par défaut.", "Avant d’ajouter un paquet : dix lignes à nous suffiraient-elles ?"]) + co("tip", "Une alerte n’est pas toujours un danger", "Une faille dans un outil de test ne touche pas vos clients. On demande : ce code reçoit-il des données de l’extérieur, en production ?"))
S.section("Les secrets", tbl(["Étape", "Outil"], [["ne jamais les envoyer", "<code>gitleaks</code> avant chaque commit, et protection de GitHub"], ["les ranger", "Vault, coffre du cloud, Doppler, SOPS"], ["les donner au programme", "au démarrage, par la plateforme"], ["les changer", "régulièrement, et sans coupure : deux valeurs acceptées un moment"]]) + shell("""
mkdir -p src propre
echo 'const cle = "sk_live_''DEMO0000000000"' > src/paiement.js
echo 'const cle = process.env.CLE' > propre/paiement.js
motifs='(sk_live_[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)'
for dossier in src propre; do
  if trouve=$(grep -rnEo "$motifs" "$dossier"); then echo "ENVOI REFUSÉ : ${trouve:0:28}…"
  else echo "$dossier : rien trouvé"; fi
done
""", "secrets.sh"))

S.chapter("Le mauvais jour", "Se relever")
S.section("Deux nombres à décider", cols(co("def", "RPO : combien de données perdues ?", "Une sauvegarde par nuit : jusqu’à 24 heures de commandes. Un journal continu de la base : quelques minutes."), co("def", "RTO : combien de temps arrêté ?", "Le temps réel de détection, de décision, de restauration et de vérification. Il se mesure.")) + js("""
const etapes = { "s'en rendre compte": 15, "décider": 10, "créer une base": 8, "restaurer 60 Go": 60 * 1024 / 50 / 60, "vérifier": 15, "rebrancher": 7 };
for (const [n, m] of Object.entries(etapes)) console.log(n.padEnd(20), Math.round(m), "min");
console.log("total".padEnd(20), Math.round(Object.values(etapes).reduce((a, b) => a + b)), "min");
""", "reprise.js") + co("warn", "Rançongiciel", "Il chiffre aussi les sauvegardes qu’il peut atteindre. Il en faut une que votre serveur peut écrire, mais ni modifier ni effacer."))
S.section("L’exercice de reprise", corr(["Choisir un scénario : « la base de production a été effacée à 11 h ».", "Prévenir l’équipe, lancer le chronomètre, travailler sur une copie.", "Suivre le guide écrit, sans aide de son auteur.", "Vérifier : nombre de commandes, dernière commande, total du jour.", "Noter ce qui manquait, corriger le guide, fixer la prochaine date."]) + co("info", "Données personnelles", "En cas de fuite, des délais légaux courent. Au Maroc, l’autorité est la CNDP ; en Europe, le RGPD prévoit une notification sous 72 heures dans la plupart des cas. Gardez le contact de votre conseil juridique dans le guide."))

S.vote("Quelle protection ?", "Un client change <code>/factures/812</code> en <code>/factures/813</code> et lit la facture d’un autre.", ["Des numéros impossibles à deviner", "Vérifier que la facture appartient au client", "Un pare-feu applicatif", "Un mot de passe plus long"], "B", "Un numéro difficile à deviner gêne, mais un lien partagé suffit à tout montrer. Seul le contrôle de propriété protège.")
S.exercise(1, "Modéliser une menace", "<p>Fonction : un artisan envoie une photo depuis une adresse web. Donnez quatre abus et leurs protections.</p>", corr(["Adresse interne : liste de refus après résolution, sans redirection.", "Fichier énorme ou très lent : taille et durée maximales.", "Fichier qui n’est pas une image : vérifier son contenu, puis la redessiner.", "Mille demandes : limite par compte, et traitement dans une file."]), 8)
S.exercise(2, "Le paquet piégé", "<p>Un paquet que vous utilisez a été piégé hier. Comment savoir en dix minutes si vous êtes touché ?</p>", corr(["Chercher nom et version dans tous les fichiers de verrouillage, ou dans vos SBOM.", "Regarder quand la CI l’a installé, et quels secrets elle avait alors.", "Changer ces secrets, même sans preuve.", "Revenir à une version saine, reconstruire et livrer.", "Chercher les connexions sortantes inhabituelles."]), 8)
S.exercise(3, "Votre RPO", "<p>Sauvegarde chaque nuit à 3 h. La base est perdue à 17 h. 40 commandes par heure, de 9 h à 21 h. Combien de commandes perdues ? Que proposer ?</p>", corr(["De 9 h à 17 h : 8 heures × 40 = 320 commandes.", "Des clients ont payé : on peut en retrouver une partie chez le prestataire de paiement.", "Sauvegarde continue des journaux de la base (PITR) : quelques minutes de perte.", "Une base gérée propose souvent cette option : vérifier qu’elle est activée."]), 6)
S.section("Projet Souqly · étape 8", project("Éprouvez Souqly.", ["Dessinez l’application et cherchez cinq abus.", "Lancez une analyse des dépendances, des images et des secrets.", "Échangez vos projets et attaquez celui d’un camarade, <b>avec son accord écrit</b>, en local.", "Faites l’exercice de reprise et mesurez RPO et RTO."],
    "vous avez restauré la base sur une machine neuve, avec le guide seul, et vous connaissez la durée."), tag="Projet")
S.section("L’essentiel", ul(["Le contrôle d’accès est le premier risque : on le teste avec deux comptes.", "Vos dépendances font partie de votre application.", "Un secret se range, se surveille et se change.", "La reprise se prouve par un exercice, chronomètre en main."]), tag="Résumé")

QUIZ = [
    ("Qu’est-ce qu’une attaque SSRF ?", ["Un vol de mot de passe par email", "Faire appeler une adresse interne par votre serveur", "Faire exécuter un script dans le navigateur d’un client", "Un excès de visiteurs"], 1, "Le serveur a accès à des endroits que l’attaquant ne peut pas joindre."),
    ("Que mesure le RPO ?", ["Le temps que l’on accepte pour remettre en marche", "La quantité de données que l’on accepte de perdre", "Le nombre d’attaques", "Le prix de la reprise"], 1, "Il fixe la fréquence des sauvegardes."),
    ("Pourquoi attendre avant d’installer une version toute neuve ?", ["Elle est toujours plus lente", "Une version piégée est souvent retirée en peu de temps", "Une version récente n’a pas encore de numéro définitif", "Pour économiser le réseau"], 1, "Un correctif de sécurité urgent reste une exception."),
    ("Quelle sauvegarde résiste à un rançongiciel ?", ["Celle du même disque", "Celle que le serveur ne peut ni modifier ni effacer", "Celle que le serveur remplace chaque nuit par une plus récente", "Celle dont le nom est caché"], 1, "L’attaquant a les droits de votre serveur."),
    ("Que fait HttpOnly sur un cookie ?", ["Il impose HTTPS", "Il le cache aux scripts de la page", "Il interdit son envoi vers un autre site", "Il le limite à une heure"], 1, "Un script injecté ne peut plus voler la session."),
    ("Des numéros de facture impossibles à deviner suffisent-ils ?", ["Oui, s’ils sont longs", "Non, il faut vérifier le propriétaire", "Oui, personne ne peut trouver ceux des autres", "Oui, si personne ne le sait"], 1, "Une adresse se partage et se copie."),
]
