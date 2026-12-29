"""DevOps · 1 : Linux, réseau, DNS, TLS."""
from sk import *

LOG = {"acces.log": "\n".join(["41.250.1.1 GET /api/produits 200 45", "41.250.1.1 GET /api/produits/4 200 30", "196.12.4.9 POST /api/connexion 401 80", "196.12.4.9 POST /api/connexion 401 81", "196.12.4.9 POST /api/connexion 401 79", "105.7.7.7 GET /api/commandes 500 912", "41.250.1.1 POST /api/commandes 201 120", "105.7.7.7 GET /api/commandes 500 903"])}
S = Session("devops-cloud", "c01-linux-et-reseau", "Linux, réseau, DNS et HTTPS",
            "Ce qui se passe entre une adresse tapée et votre programme", part="Les fondations")

S.section("« Le site ne marche pas »",
    lead("Quatre mots, cent causes possibles. Savoir où chercher vaut mieux que cent commandes apprises par cœur. On suit le chemin d’une requête, étape par étape.")
    + boxes([("DNS", "nom → adresse"), ("TCP", "port ouvert ?"), ("TLS", "certificat"), ("Proxy", "Nginx, Caddy"), ("Programme", "port 8080", GREEN)], label="Le chemin d’une requête")
    + tbl(["Message", "Étape en cause"], [["<code>Could not resolve host</code>", "DNS"], ["<code>Connection refused</code>", "aucun programme n’écoute sur ce port"], ["<code>Connection timed out</code>", "pare-feu, ou mauvaise adresse"], ["<code>certificate has expired</code>", "TLS"], ["<code>502 Bad Gateway</code>", "le proxy ne joint pas votre programme"]])
    + goals(["se repérer sur un serveur Linux ;", "lire un journal avec quelques commandes ;", "configurer un nom de domaine ;", "mettre un site en HTTPS."]))

S.chapter("Sur le serveur", "Se repérer et chercher")
S.section("Lire un journal", shell("""
awk '{print $4}' acces.log | sort | uniq -c | sort -rn
echo "--- erreurs 500"
grep ' 500 ' acces.log | awk '{print $1, $3, $5 " ms"}'
echo "--- trop d'échecs de connexion"
awk '$3=="/api/connexion" && $4==401 {n[$1]++} END {for (ip in n) if (n[ip] >= 3) print ip, n[ip]}' acces.log
""", "journal.sh", files=LOG) + co("key", "Le tube |", "Chaque commande fait une petite chose et passe son résultat à la suivante. <code>sort | uniq -c | sort -rn</code> compte et classe n’importe quoi."))
S.section("Les commandes du premier quart d’heure", tbl(["Question", "Commande"], [["Que tourne-t-il, avec quelle mémoire ?", "<code>htop</code>, <code>free -h</code>"], ["Le disque est-il plein ?", "<code>df -h</code>, puis <code>du -sh /var/* | sort -h</code>"], ["Qui écoute sur quel port ?", "<code>ss -ltnp</code>"], ["Le service a-t-il démarré ?", "<code>systemctl status souqly</code>"], ["Que dit-il ?", "<code>journalctl -u souqly --since \"10 min ago\"</code>"], ["Le programme répond-il, sur place ?", "<code>curl -i localhost:8080/health</code>"]]))
S.section("Droits et utilisateurs", shell("""
touch secret.env && chmod 600 secret.env && stat -c '%a %A' secret.env
mkdir depot && chmod 750 depot && stat -c '%a %A' depot
""", "droits.sh") + tbl(["Chiffre", "Droit"], [["4", "lire"], ["2", "écrire"], ["1", "exécuter, ou entrer dans un dossier"]]) + co("warn", "chmod 777 n’est jamais la réponse", "Il donne tout à tout le monde. Cherchez plutôt quel utilisateur lance le programme, et donnez-lui ce dossier. Et ce programme ne tourne pas en <code>root</code>."))

S.chapter("Du nom à l’adresse", "DNS et HTTPS")
S.section("Les enregistrements utiles", tbl(["Type", "Exemple", "Sert à"], [["A, AAAA", "<code>souqly.example → 203.0.113.10</code>", "nom vers adresse IPv4 ou IPv6"], ["CNAME", "<code>www → souqly.example</code>", "nom vers un autre nom"], ["MX", "<code>10 mail.example</code>", "recevoir les emails"], ["TXT", "<code>v=spf1 …</code>", "SPF, DKIM, preuves de propriété"], ["CAA", "<code>0 issue \"letsencrypt.org\"</code>", "qui peut émettre vos certificats"]]) + co("key", "Baisser le TTL avant un déménagement", "Un TTL de 86 400 garde l’ancienne adresse jusqu’à un jour. On le passe à 300 la veille, on change, puis on le remonte.") + fichier("""
dig +short souqly.example            # l'adresse vue d'ici
dig +trace souqly.example            # toute la chaîne, depuis la racine
""", "terminal.sh", size="sm"))
S.section("Un certificat, vu de près", shell("""
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -keyout cle.pem -out cert.pem -days 90 -subj "/CN=souqly.example" -addext "subjectAltName=DNS:souqly.example,DNS:www.souqly.example" 2>/dev/null
openssl x509 -in cert.pem -noout -subject -ext subjectAltName
openssl x509 -in cert.pem -noout -checkend 2592000 && echo "encore plus de 30 jours"
openssl verify cert.pem 2>&1 | grep -o 'self-signed certificate' | head -1
""", "certificat.sh") + cols(co("def", "Ce que prouve un certificat", "« Cette clé appartient bien à ce nom », signé par une autorité connue du navigateur. Le nôtre est signé par lui-même : il chiffre, mais ne prouve rien."), co("info", "Let’s Encrypt", "Des certificats gratuits et courts, à renouveler automatiquement. Caddy et Traefik le font seuls.")))
S.section("Un proxy devant votre programme", cols(fichier("""
souqly.example {
  encode zstd gzip
  handle /api/* {
    reverse_proxy api:8080
  }
  handle {
    reverse_proxy web:3000
  }
}
""", "Caddyfile", size="sm", lang="text"), fichier("""
server {
  listen 443 ssl;
  server_name souqly.example;
  location /api/ {
    proxy_pass http://127.0.0.1:8080;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For
      $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto
      $scheme;
  }
}
""", "nginx.conf", size="sm", lang="text")) + co("warn", "L’adresse du client", "Derrière un proxy, votre programme voit l’adresse du proxy. Il doit lire <code>X-Forwarded-For</code>, mais seulement s’il vient de <b>votre</b> proxy : un client peut écrire cet en-tête.") + caption("Configurations données en modèle, non exécutées."))

S.chapter("Fermer les portes", "Le minimum sur un serveur loué")
S.section("La première heure", corr(["Créer un utilisateur, interdire la connexion de <code>root</code>.", "Se connecter par clé SSH, couper les mots de passe.", "Pare-feu : ouvrir 22, 80 et 443, rien d’autre.", "Activer les mises à jour de sécurité automatiques.", "Ne jamais ouvrir la base : elle écoute sur le réseau privé.", "Installer une surveillance extérieure, qui prévient quand le site tombe."]) + co("warn", "Docker et le pare-feu", "<code>ports: \"5432:5432\"</code> ouvre la base au monde, même avec <code>ufw</code> actif : Docker écrit ses propres règles. Écrivez <code>\"127.0.0.1:5432:5432\"</code>, ou rien du tout."))

S.vote("Où chercher ?", "<code>curl localhost:8080/health</code> répond 200 sur le serveur. Depuis Internet, le site répond 502.", ["Le DNS", "Le programme", "Le lien entre le proxy et le programme", "Le navigateur"], "C", "502 vient du proxy : il existe et répond, mais il ne joint pas le programme. Adresse, port ou réseau Docker sont à vérifier.")
S.exercise(1, "Les plus lents", "<p>À partir du même journal (adresse, méthode, chemin, statut, durée), affichez les trois requêtes les plus lentes.</p>", shell("sort -k5,5nr acces.log | head -3 | awk '{print $5 \" ms\", $2, $3, $4}'", "lentes.sh", files=LOG), 6)
S.exercise(2, "Le disque plein", "<p>L’API répond 500 depuis cette nuit : « No space left on device ». Donnez vos étapes, sans rien casser.</p>", corr(["<code>df -h</code> : quel disque est plein ?", "<code>du -xsh /var/* | sort -h | tail</code> : descendre vers le plus gros dossier.", "Coupables fréquents : journaux sans limite, images Docker, sauvegardes locales.", "Regarder <b>ce que c’est</b> avant de supprimer ; ne jamais effacer un dossier de base de données.", "Ensuite : rotation des journaux, et alerte à 80 %."]), 8)
S.exercise(3, "Déménager", "<p>Passez le site d’un serveur à un autre sans coupure visible. Quel ordre ?</p>", corr(["Deux jours avant : TTL à 300 secondes.", "Installer le nouveau serveur et l’essayer avec <code>curl --resolve</code>, sans toucher au DNS.", "Garder une seule base pour les deux serveurs, ou couper les écritures un court moment.", "Changer l’enregistrement A, regarder le trafic glisser.", "Garder l’ancien serveur allumé quelques jours."]), 8)
S.section("Projet Souqly · étape 1", project("Installez un serveur.", ["Louez une petite machine ou créez une machine virtuelle.", "Suivez la liste de la première heure.", "Reliez un nom de domaine et obtenez un certificat.", "Placez un proxy devant l’API."],
    "votre site s’ouvre en HTTPS, et seuls trois ports répondent depuis l’extérieur."), tag="Projet")
S.section("L’essentiel", ul(["On suit la requête : DNS, port, certificat, proxy, programme.", "Quelques commandes reliées par des tubes suffisent pour un journal.", "Un certificat prouve un nom ; il se renouvelle seul.", "Trois ports ouverts, aucune base exposée."]), tag="Résumé")

QUIZ = [
    ("Que signifie « Connection refused » ?", ["Un pare-feu a ignoré la demande sans répondre", "Aucun programme n’écoute sur ce port", "Le certificat a expiré", "Le mot de passe est faux"], 1, "La machine a répondu, mais personne n’est à cette porte."),
    ("Que fait le TTL d’un enregistrement DNS ?", ["Il chiffre le nom", "Il dit combien de temps garder la réponse", "Il limite le nombre de visiteurs", "Il choisit le serveur le plus proche"], 1, "On le baisse avant un changement."),
    ("Que montre un 502 ?", ["Une erreur dans le navigateur", "Le proxy ne joint pas le programme", "Une page inexistante", "Un DNS absent"], 1, "Le proxy, lui, fonctionne."),
    ("Pourquoi éviter chmod 777 ?", ["Il ralentit le disque", "Il donne tous les droits à tous", "Il supprime le fichier", "Il ne marche pas sous Linux"], 1, "Il faut donner le bon droit au bon utilisateur."),
    ("Que faire du port de la base de données ?", ["L’ouvrir à tous avec un long mot de passe", "Le garder sur le réseau privé", "Le changer pour 5433", "L’ouvrir la nuit"], 1, "Un attaquant ne peut pas essayer ce qu’il ne peut pas joindre."),
    ("Que prouve un certificat signé par une autorité ?", ["Que le site est honnête", "Que la clé appartient à ce nom", "Que le site est rapide", "Que la base est sauvegardée"], 1, "Un site malhonnête peut aussi avoir un certificat valide."),
]
