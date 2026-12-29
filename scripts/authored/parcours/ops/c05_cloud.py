"""DevOps · 5 : cloud et Terraform."""
from sk import *

S = Session("devops-cloud", "c05-cloud-et-terraform", "Le cloud, décrit par du code",
            "Choisir un modèle, maîtriser le coût et écrire son infrastructure avec Terraform", part="Livrer")

S.section("La console aux mille boutons",
    lead("AWS propose plus de deux cents services. Souqly en a besoin de six. Le reste du travail : savoir lesquels, combien ils coûtent, et pouvoir tout recréer un lundi matin.")
    + tbl(["Besoin", "AWS", "Google Cloud", "Azure", "Autres"], [["conteneur géré", "ECS, App Runner", "Cloud Run", "Container Apps", "Railway, Render, Fly.io"], ["fonction", "Lambda", "Cloud Run functions", "Functions", "Cloudflare Workers, Vercel"], ["PostgreSQL géré", "RDS, Aurora", "Cloud SQL", "Database for PostgreSQL", "Neon, Supabase"], ["fichiers", "S3", "Cloud Storage", "Blob Storage", "Cloudflare R2"], ["file", "SQS", "Pub/Sub", "Service Bus", "Upstash"], ["machine", "EC2", "Compute Engine", "Virtual Machines", "Hetzner, OVHcloud, DigitalOcean"]])
    + goals(["choisir le bon niveau de service ;", "estimer une facture ;", "écrire l’infrastructure en code ;", "donner le moins de droits possible."]))

S.chapter("Choisir", "Qui s’occupe de quoi ?")
S.section("Plus géré, moins libre", tbl(["", "Machine", "Conteneur géré", "Fonction"], [["Vous gérez", "système, mises à jour, tout", "l’image", "le code"], ["À zéro visiteur", "vous payez", "selon l’offre", "presque rien"], ["Premier appel", "immédiat", "parfois lent", "parfois lent"], ["Travail long", "oui", "oui", "limité en durée"], ["Changer de fournisseur", "facile", "facile", "plus difficile"]]) + co("key", "Conteneur géré par défaut", "Votre image marche partout, sans système à entretenir. Machine pour un budget fixe, fonction pour un travail court et irrégulier."))
S.section("Régions, zones et loi", tbl(["Notion", "Pourquoi elle compte"], [["région", "distance aux clients ; pays où dorment les données"], ["zone", "un bâtiment indépendant : deux zones survivent à une panne d’électricité"], ["loi 09-08 au Maroc, RGPD en Europe", "déclaration, transferts à l’étranger, droits des personnes"]]) + js("""
// la lumière dans la fibre parcourt environ 200 km par milliseconde ; il faut l'aller et le retour
const villes = { "Madrid": 830, "Paris": 1900, "Francfort": 2250, "Virginie": 6100 };
for (const [v, km] of Object.entries(villes)) console.log(`Casablanca → ${v.padEnd(9)} au moins ${Math.round(2 * km / 200)} ms`);
""", "distance.js") + caption("Distances approchées, à vol d’oiseau. En pratique, comptez une fois et demie à deux fois plus."))
S.section("Lire une facture avant de la recevoir", js("""
// des prix INVENTÉS pour la méthode : prenez ceux du site officiel
const prix = { heureInstance: 0.04, goBase: 0.12, goSortant: 0.09, passerelleHeure: 0.045 };
const mois = 730;
const poste = {
  "2 instances": 2 * mois * prix.heureInstance,
  "base, 50 Go": 50 * prix.goBase + mois * 0.03,
  "trafic, 800 Go": 800 * prix.goSortant,
  "passerelle réseau oubliée": mois * prix.passerelleHeure,
};
for (const [n, v] of Object.entries(poste)) console.log(n.padEnd(27), v.toFixed(0));
console.log("total".padEnd(27), Object.values(poste).reduce((a, b) => a + b).toFixed(0));
""", "facture.js") + co("warn", "Les surprises habituelles", "Trafic sortant, passerelle réseau, journaux gardés pour toujours, machine d’essai oubliée. Le premier jour, créez une <b>alerte de budget</b>. Elle prévient, mais ne coupe pas toujours : lisez la règle."))

S.chapter("Terraform", "Une description, un plan, une application")
S.section("Décrire", fichier("""
terraform {
  required_providers { aws = { source = "hashicorp/aws", version = "~> 6.0" } }
  backend "s3" { bucket = "souqly-etat", key = "production.tfstate", region = "eu-west-3", use_lockfile = true }
}

variable "environnement" { type = string }

resource "aws_s3_bucket" "photos" {
  bucket = "souqly-photos-${var.environnement}"
  tags   = { projet = "souqly", environnement = var.environnement }
}

resource "aws_s3_bucket_public_access_block" "photos" {
  bucket                  = aws_s3_bucket.photos.id        # crée aussi l'ordre entre les deux
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

output "photos" { value = aws_s3_bucket.photos.bucket }
""", "photos.tf", size="sm") + cols(co("info", "OpenTofu", "Une version libre, née en 2023, presque identique. Pulumi et CDK font la même chose avec TypeScript ou Python."), co("warn", "L’état contient des secrets", "Ce fichier relie votre code aux objets réels, mots de passe compris. Stockage distant, chiffré, avec verrou. Jamais dans Git.")))
S.section("Le plan : lire avant d’agir", js("""
function plan(voulu, etat) {
  const lignes = [];
  for (const [n, v] of Object.entries(voulu)) {
    if (!(n in etat)) lignes.push(`+ créer    ${n}`);
    else if (etat[n].nom !== v.nom) lignes.push(`± REMPLACER ${n} (le nom ne se modifie pas)`);
    else if (JSON.stringify(etat[n]) !== JSON.stringify(v)) lignes.push(`~ modifier ${n}`);
  }
  for (const n of Object.keys(etat)) if (!(n in voulu)) lignes.push(`- détruire ${n}`);
  return lignes.length ? lignes : ["aucun changement"];
}
const etat = { base: { nom: "souqly", taille: 50 }, photos: { nom: "photos" }, essai: { nom: "essai" } };
const voulu = { base: { nom: "souqly-prod", taille: 50 }, photos: { nom: "photos", version: true }, file: { nom: "travaux" } };
console.log(plan(voulu, etat).join("\\n"));
console.log(plan(etat, etat)[0]);
""", "plan.js") + co("warn", "Remplacer une base, c’est la perdre", "Cherchez <code>destroy</code> et <code>must be replaced</code> dans chaque plan. Sur une base : <code>lifecycle { prevent_destroy = true }</code> et la protection du fournisseur."))
S.section("En équipe", fichier("""
terraform fmt -check && terraform validate
terraform plan -out=plan.bin          # joint à la pull request, relu par quelqu'un
terraform apply plan.bin              # applique exactement ce plan, après fusion
""", "terminal.sh", size="sm") + corr(["Un état par environnement, pour qu’une erreur en recette ne touche pas la production.", "Rien à la main dans la console : sinon, le prochain plan voudra l’annuler.", "Un objet déjà créé à la main s’adopte avec un bloc <code>import</code>.", "Des modules seulement quand la répétition apparaît."]) + caption("Terraform n’a pas été exécuté pour ce cours ; la fonction <code>plan</code> ci-dessus montre son principe."))

S.chapter("Les droits", "Le moins possible")
S.section("Une politique étroite", fichier("""
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["s3:GetObject", "s3:PutObject"],
    "Resource": "arn:aws:s3:::souqly-photos-production/*"
  }]
}
""", "api-photos.json", size="sm") + tbl(["Règle", "Raison"], [["une identité par service", "savoir qui a fait quoi, couper un seul service"], ["des rôles, pas des clés", "rien à voler dans un fichier"], ["second facteur pour les personnes", "un mot de passe finit par fuir"], ["ni <code>*</code> ni administrateur « pour l’instant »", "ce qui est provisoire dure"]]))

S.vote("Que faire du plan ?", "Le plan annonce : <code>aws_db_instance.souqly must be replaced</code>.", ["Appliquer : Terraform sait", "S’arrêter et chercher quel réglage force ce remplacement", "Supprimer le fichier d’état", "Relancer jusqu’à un meilleur résultat"], "B", "Remplacer signifie détruire puis créer : les données partent avec l’ancienne base.")
S.exercise(1, "Choisir un hébergement", "<p>(a) API Spring Boot, dix requêtes par seconde toute la journée, (b) conversion d’une photo à chaque envoi, vingt fois par jour, (c) site Next.js, (d) export mensuel de trois heures.</p>", corr(["(a) conteneur géré, deux instances", "(b) fonction : payée à l’usage", "(c) Vercel, ou un conteneur géré", "(d) tâche de conteneur programmée : trop longue pour une fonction"]), 6)
S.exercise(2, "Baisser la facture", "<p>Instances utilisées à 8 %, 2 To de journaux, 1 To de trafic d’images, trois environnements d’essai allumés la nuit. Que faire, dans quel ordre ?</p>", corr(["Éteindre les essais la nuit et le week-end : environ deux tiers d’économie sur eux.", "Durée de conservation des journaux : 30 jours.", "Des machines plus petites ; garder une marge pour la pointe.", "Images compressées et derrière un CDN.", "S’engager sur un an seulement après avoir ajusté les tailles."]), 8)
S.exercise(3, "La clé dans le dépôt", "<p>Une clé AWS d’administrateur vient d’être envoyée sur un dépôt public. Vos dix premières minutes ?</p>", corr(["Désactiver la clé tout de suite : des robots la trouvent en quelques minutes.", "Regarder les actions faites avec elle (CloudTrail), dans <b>toutes</b> les régions.", "Chercher machines, utilisateurs et clés créés par l’attaquant.", "Prévenir le fournisseur.", "Ensuite : plus de clés durables, des rôles et OIDC."]), 8)
S.section("Projet Souqly · étape 5", project("Décrivez votre infrastructure.", ["Dessinez les six services dont vous avez besoin.", "Estimez la facture avec les prix du jour, et créez une alerte de budget.", "Écrivez un stockage de fichiers et ses droits avec Terraform ou OpenTofu.", "Détruisez et recréez la recette."],
    "la recette renaît en une commande, et votre estimation est juste à 20 % près."), tag="Projet")
S.section("L’essentiel", ul(["Le conteneur géré est un bon point de départ.", "On estime la facture avant, on pose une alerte le premier jour.", "Un plan se lit ligne par ligne, surtout les destructions.", "Des rôles étroits, pas de clés durables."]), tag="Résumé")

QUIZ = [
    ("Que signifie « must be replaced » dans un plan ?", ["Une simple mise à jour", "L’objet sera détruit puis recréé", "Un fichier est mal nommé", "Le plan est périmé"], 1, "Sur une base, les données seraient perdues."),
    ("Pourquoi ne pas mettre l’état Terraform dans Git ?", ["Il change à chaque commit et bloque les fusions", "Il contient des secrets et doit être verrouillé", "Git refuse ce format", "Il change de langue"], 1, "On utilise un stockage distant chiffré."),
    ("Quel choix pour vingt petits travaux par jour ?", ["Une grande machine allumée", "Une fonction", "Un groupe Kubernetes", "Un second bureau"], 1, "On paie l’usage, presque rien au repos."),
    ("Que fait une alerte de budget ?", ["Elle coupe toujours les services", "Elle prévient quand un montant est atteint", "Elle baisse les prix", "Elle rembourse les erreurs"], 1, "Couper demande souvent un réglage de plus."),
    ("À quoi servent deux zones ?", ["À doubler la vitesse", "À survivre à la panne d’un site", "À garder deux versions de l’application", "À parler deux langues"], 1, "Elles ont une alimentation et un réseau séparés."),
    ("Pourquoi préférer un rôle à une clé ?", ["Il est plus facile à écrire", "Il donne un accès temporaire, sans secret à garder", "Il donne un accès permanent, plus simple à surveiller", "Il donne plus de droits"], 1, "Rien de durable ne peut être volé."),
]
