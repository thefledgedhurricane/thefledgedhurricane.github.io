"""Supabase · 5 : Storage."""
from sk import *
from supa_base import *

S = Session("supabase", "c05-fichiers-et-images", "Fichiers et images",
            "Envoyer, protéger et servir des photos sans remplir la base", part="Enrichir")

S.section("Une photo de 6 Mo prise au téléphone",
    lead("Driss photographie son vase et l’envoie depuis Safi, avec une connexion moyenne. Le catalogue affiche 24 produits. Sans précaution, la page pèse 144 Mo.")
    + tbl(["Où ranger le fichier ?", "Verdict"], [["dans une colonne <code>bytea</code>", "la base grossit, les sauvegardes aussi"], ["sur le disque du serveur", "perdu à la prochaine livraison"], ["dans un stockage d’objets", "fait pour cela, servi par un CDN"]])
    + boxes([("Navigateur", "réduit l’image"), ("Storage", "vérifie, range"), ("Table", "garde le chemin"), ("CDN", "sert les visiteurs", GREEN)], label="Le trajet d’une photo")
    + goals(["créer un espace public ou privé ;", "écrire les règles d’accès aux fichiers ;", "réduire avant l’envoi ;", "supprimer sans laisser de restes."])
    + caption("Le service Storage n’était pas installé sur notre machine de test : les exemples de ce chapitre qui l’appellent n’ont pas été exécutés."))

S.chapter("Envoyer", "Espaces, chemins, limites")
S.section("Un espace et ses limites", fichier("""
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('photos', 'photos', true, 2097152, array['image/webp', 'image/jpeg', 'image/avif']);   -- 2 Mo

insert into storage.buckets (id, name, public) values ('factures', 'factures', false);
""", "20260120_espaces.sql", size="sm", lang="sql") + tbl(["", "Espace public", "Espace privé"], [["Lecture", "par toute personne qui a l’adresse", "avec les droits, ou une adresse signée"], ["Écriture", "selon les politiques", "selon les politiques"], ["Pour", "photos du catalogue", "factures, pièces d’identité"]]) + co("warn", "Public veut dire public", "Une adresse impossible à deviner n’est pas une protection : elle se partage, se copie, se retrouve dans un historique."))
S.section("Envoyer une photo", fichier("""
export async function envoyerPhoto(fichier: File, artisanId: string) {
  const image = await reduire(fichier, 1600);                       // voir la suite
  const chemin = `${artisanId}/${crypto.randomUUID()}.webp`;        // jamais le nom donné par le client

  const { error } = await supabase.storage.from("photos")
    .upload(chemin, image, { contentType: "image/webp", cacheControl: "31536000" });
  if (error) throw error;

  return chemin;                                                    // c'est lui que garde la table produits
}

const { data } = supabase.storage.from("photos").getPublicUrl(chemin);
""", "photos.ts", size="sm") + cols(co("key", "Garder le chemin, pas l’adresse", "Le jour où le domaine ou l’outil change, une adresse complète en base devient fausse partout."), co("tip", "Un nouveau nom à chaque version", "On peut alors garder l’image en cache un an : elle ne change jamais.")))
S.section("Réduire dans le navigateur", fichier("""
async function reduire(fichier: File, cote: number): Promise<Blob> {
  const image = await createImageBitmap(fichier, { imageOrientation: "from-image" });
  const r = Math.min(1, cote / Math.max(image.width, image.height));     // jamais agrandir
  const toile = new OffscreenCanvas(Math.round(image.width * r), Math.round(image.height * r));
  toile.getContext("2d")!.drawImage(image, 0, 0, toile.width, toile.height);
  return toile.convertToBlob({ type: "image/webp", quality: 0.8 });
}
""", "reduire.ts", size="sm") + js("""
const cote = (l, h, max) => { const r = Math.min(1, max / Math.max(l, h)); return [Math.round(l * r), Math.round(h * r)]; };
console.log(cote(4032, 3024, 1600));
console.log(cote(800, 600, 1600));
""", "calcul.js", size="sm") + co("tip", "Un avantage discret", "Redessiner l’image efface ses métadonnées, dont la position GPS de l’atelier ou du domicile."))

S.chapter("Protéger", "Des politiques, comme pour les tables")
S.section("Un dossier par artisan", fichier("""
create policy "chacun écrit dans son dossier" on storage.objects
  for insert to authenticated
  with check (bucket_id = 'photos' and (storage.foldername(name))[1] = (select auth.uid())::text);

create policy "chacun supprime dans son dossier" on storage.objects
  for delete to authenticated
  using (bucket_id = 'photos' and (storage.foldername(name))[1] = (select auth.uid())::text);

create policy "chacun lit ses factures" on storage.objects
  for select to authenticated
  using (bucket_id = 'factures' and (storage.foldername(name))[1] = (select auth.uid())::text);
""", "20260120_droits_fichiers.sql", size="xs", lang="sql") + js("""
const dossiers = (chemin) => chemin.split("/").slice(0, -1);      // l'idée de storage.foldername
const permis = (moi, chemin) => dossiers(chemin)[0] === moi;
console.log(permis("driss", "driss/a1.webp"), permis("driss", "amina/a1.webp"), permis("driss", "a1.webp"));
""", "dossier.js", size="sm") + caption("Les fichiers sont décrits dans la table <code>storage.objects</code>. Les règles sont donc des politiques RLS ordinaires."))
S.section("Une adresse valable cinq minutes", fichier("""
const { data, error } = await supabase.storage
  .from("factures")
  .createSignedUrl(`${clientId}/2026-0012.pdf`, 300, { download: "facture-0012.pdf" });
""", "facture.ts", size="sm") + co("key", "Qui a le lien a le fichier", "Pendant cinq minutes, l’adresse marche pour tout le monde. On la crée au clic, pas à l’avance, et on ne l’écrit pas dans un email."))
S.section("Ne faites pas confiance au fichier", tbl(["Risque", "Protection"], [["un <code>.jpg</code> qui contient du HTML", "limiter les types dans l’espace, servir depuis un autre domaine"], ["un SVG avec un script", "refuser le SVG venant des clients"], ["un fichier de 4 Go", "<code>file_size_limit</code>, dans l’espace et pas seulement dans l’écran"], ["une photo interdite ou volée", "signalement et validation par une personne"]]))

S.chapter("Servir et nettoyer", "Vite, et sans restes")
S.section("La bonne taille au bon écran", fichier("""
<img
  src={url(chemin, 640)}
  srcSet={`${url(chemin, 320)} 320w, ${url(chemin, 640)} 640w, ${url(chemin, 1280)} 1280w`}
  sizes="(min-width: 60rem) 25vw, 50vw"
  width={640} height={640} loading="lazy" alt="Vase bleu à motifs géométriques" />

const url = (chemin: string, width: number) =>
  supabase.storage.from("photos").getPublicUrl(chemin, { transform: { width, quality: 75 } }).data.publicUrl;
""", "Photo.tsx", size="xs", lang="tsx") + co("info", "La transformation est une option payante", "Sinon, créez deux ou trois tailles dans le navigateur au moment de l’envoi. Avec Next.js, le composant <code>Image</code> fait ce travail."))
S.section("Supprimer proprement", corr(["Supprimer le produit dans la base.", "Puis supprimer le fichier avec <code>storage.from(\"photos\").remove([chemin])</code>.", "Si la seconde étape échoue, il reste un fichier orphelin : gênant, pas grave.", "Une tâche de nuit compare les chemins et efface les orphelins de plus de 24 heures."]) + co("warn", "Pas de DELETE sur storage.objects", "Effacer la ligne en SQL laisse le vrai fichier dans le stockage, invisible et facturé. Passez toujours par l’API."))

S.vote("Public ou privé ?", "Un artisan envoie la copie de sa carte d’identité pour vérifier son compte. Que choisir ?", ["Espace public, nom de fichier aléatoire", "Espace privé, adresse signée courte pour l’équipe", "Une colonne bytea dans profils", "Un email à l’administrateur"], "B", "Donnée très sensible : accès limité, durée courte, et suppression dès que la vérification est faite.")
S.exercise(1, "Le poids d’une page", "<p>24 produits, une photo de 6 Mo chacun. On passe à des images de 640 pixels de 60 ko, et 8 sont visibles au départ. Comparez, sur une connexion de 5 Mbit/s.</p>", js("""
const secondes = (mo) => Math.round(mo * 8 / 5 * 10) / 10;
console.log("avant :", 24 * 6, "Mo,", secondes(24 * 6), "s");
console.log("après :", 8 * 0.06, "Mo,", secondes(8 * 0.06), "s");
""", "poids.js"), 5)
S.exercise(2, "Contourner l’écran", "<p>L’écran refuse les fichiers de plus de 2 Mo. Pourquoi est-ce insuffisant, et que faut-il ajouter ?</p>", corr(["Un client peut appeler l’API sans passer par votre écran.", "Limiter la taille et les types dans l’espace lui-même.", "Limiter aussi le nombre de photos par produit, avec une contrainte ou une fonction.", "Garder le contrôle dans l’écran : il donne un message immédiat."]), 6)
S.exercise(3, "Les factures", "<p>Écrivez le chemin, la politique et le code pour qu’un client télécharge sa facture, et seulement la sienne.</p>", corr(["Chemin : <code>factures/&lt;id du client&gt;/&lt;numéro&gt;.pdf</code>, dans un espace privé.", "Écriture : aucune politique. Seul le serveur, avec la clé secrète, dépose les factures.", "Lecture : le premier dossier est égal à <code>auth.uid()</code>.", "Code : <code>createSignedUrl(chemin, 300)</code> au moment du clic.", "Test : avec un second compte, la même demande doit échouer."]), 8)
S.section("Projet Souqly · étape 5", project("Donnez des photos aux produits.", ["Créez un espace public pour les photos, avec limites de taille et de type.", "Réduisez l’image avant l’envoi.", "Écrivez les politiques « un dossier par artisan ».", "Créez un espace privé pour les factures."],
    "la page du catalogue pèse moins de 1 Mo sur un téléphone."), tag="Projet")
S.section("L’essentiel", ul(["Le fichier dans le stockage, le chemin dans la base.", "Les limites se règlent dans l’espace, pas seulement à l’écran.", "Privé et adresse signée pour tout ce qui est personnel.", "Une image réduite avant l’envoi sert tout le monde."]), tag="Résumé")

QUIZ = [
    ("Que garder dans la table produits ?", ["L’image en binaire", "Le chemin du fichier", "Une adresse signée", "Le nom donné par le client"], 1, "L’adresse se calcule ensuite, et peut changer."),
    ("Pourquoi donner un nouveau nom à chaque version d’une photo ?", ["Pour compter les versions", "Pour pouvoir la garder longtemps en cache", "Pour cacher la photo", "Parce que Storage interdit de remplacer"], 1, "Une adresse dont le contenu ne change jamais peut rester en cache un an."),
    ("À qui sert une adresse signée ?", ["Au compte qui l’a demandée seulement", "À toute personne qui la possède, pendant sa durée", "À toute personne connectée, sans limite de durée", "Au navigateur qui a servi au clic"], 1, "D’où une durée courte."),
    ("Où imposer la taille maximale d’un fichier ?", ["Dans l’écran seulement", "Dans l’espace de stockage", "Dans le nom du fichier", "Dans le CDN"], 1, "L’écran se contourne, l’espace non."),
    ("Pourquoi refuser le SVG d’un client ?", ["Il est toujours trop lourd", "Il peut contenir un script", "Il ne s’affiche pas au téléphone", "Il perd ses couleurs"], 1, "Un SVG est un document, pas une simple image."),
    ("Que laisse un DELETE SQL sur storage.objects ?", ["Rien, tout est effacé", "Le vrai fichier, invisible", "Une copie dans la corbeille", "Un lien vers l’ancienne photo"], 1, "Il faut passer par l’API de Storage."),
]
