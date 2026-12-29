"""DevOps · 6 : Kubernetes."""
from sk import *

S = Session("devops-cloud", "c06-kubernetes", "Kubernetes sans se perdre",
            "Pods, déploiements, services, sondes et ressources, et savoir s’en passer", part="Livrer")

S.section("Un chef d’orchestre pour conteneurs",
    lead("Vous lui dites : « je veux trois exemplaires de cette image ». Il les place, les surveille, remplace celui qui tombe, et livre la version suivante peu à peu. C’est puissant, et c’est beaucoup de choses à apprendre.")
    + co("def", "État voulu, état réel", "Vous décrivez ce que vous voulez. Des boucles comparent sans arrêt avec la réalité, et corrigent l’écart.")
    + js("""
function boucle(voulu, pods) {                              // le cœur d'un contrôleur
  const vivants = pods.filter((p) => p.etat === "marche");
  const actions = [];
  for (let i = vivants.length; i < voulu; i++) actions.push("créer un pod");
  for (let i = voulu; i < vivants.length; i++) actions.push("arrêter " + vivants[i].nom);
  return actions.length ? actions : ["rien à faire"];
}
const pods = [{ nom: "api-a", etat: "marche" }, { nom: "api-b", etat: "tombé" }, { nom: "api-c", etat: "marche" }];
console.log(boucle(3, pods)); console.log(boucle(1, pods)); console.log(boucle(2, pods));
""", "controleur.js")
    + goals(["nommer les objets de base ;", "écrire un déploiement correct ;", "trouver pourquoi un pod ne démarre pas ;", "décider si vous en avez besoin."]))

S.chapter("Les objets", "Une petite carte")
S.section("Qui fait quoi", tbl(["Objet", "Rôle", "Comparer à"], [["Pod", "un ou plusieurs conteneurs ensemble, jetables", "<code>docker run</code>"], ["Deployment", "N pods identiques, livraison progressive", "un service Compose"], ["Service", "une adresse stable devant des pods qui changent", "le nom d’un service"], ["Ingress, Gateway", "l’entrée depuis Internet", "Caddy, Nginx"], ["ConfigMap, Secret", "réglages et secrets", "fichiers d’environnement"], ["StatefulSet, PersistentVolumeClaim", "données qui restent", "volumes"], ["Job, CronJob", "travail unique ou programmé", "cron"]]) + co("warn", "Un Secret n’est pas chiffré", "Son contenu est en base64, lisible par qui a le droit de le lire. Il faut activer le chiffrement au repos, limiter les droits, ou brancher un coffre externe."))
S.section("Un déploiement complet", fichier("""
apiVersion: apps/v1
kind: Deployment
metadata: { name: api, labels: { app: api } }
spec:
  replicas: 3
  selector: { matchLabels: { app: api } }
  strategy: { rollingUpdate: { maxUnavailable: 0, maxSurge: 1 } }
  template:
    metadata: { labels: { app: api } }
    spec:
      securityContext: { runAsNonRoot: true, seccompProfile: { type: RuntimeDefault } }
      containers:
        - name: api
          image: ghcr.io/souqly/api:1.8.0
          ports: [{ containerPort: 8080 }]
          envFrom: [{ secretRef: { name: api } }]
          resources:
            requests: { cpu: 200m, memory: 256Mi }        # réservé
            limits: { memory: 512Mi }                     # au-delà : tué
          startupProbe:   { httpGet: { path: /health/live, port: 8080 }, periodSeconds: 2, failureThreshold: 30 }
          readinessProbe: { httpGet: { path: /health/ready, port: 8080 }, periodSeconds: 5 }
          livenessProbe:  { httpGet: { path: /health/live, port: 8080 }, periodSeconds: 10 }
          securityContext: { allowPrivilegeEscalation: false, readOnlyRootFilesystem: true, capabilities: { drop: [ALL] } }
---
apiVersion: v1
kind: Service
metadata: { name: api }
spec: { selector: { app: api }, ports: [{ port: 80, targetPort: 8080 }] }
""", "api.yaml", size="xs") + co("key", "Les étiquettes relient tout", "Le Service trouve ses pods par <code>app: api</code>. Une faute de frappe, et il n’a personne derrière lui."))
S.section("Les trois sondes", tbl(["Sonde", "Question", "Si elle échoue"], [["startup", "a-t-il fini de démarrer ?", "on attend, puis on redémarre"], ["readiness", "peut-il recevoir des clients ?", "retiré du Service, sans redémarrage"], ["liveness", "est-il bloqué ?", "redémarré"]]) + co("warn", "La base dans la sonde liveness", "La base tombe, toutes les sondes échouent, tous les pods redémarrent en boucle. La panne de la base devient une panne totale. Elle a sa place dans <i>readiness</i>, avec prudence."))

S.chapter("Dépanner", "Lire ce que le système raconte")
S.section("Les états fréquents", tbl(["État", "Cause", "Commande"], [["<code>Pending</code>", "pas assez de place, ou volume absent", "<code>kubectl describe pod</code>"], ["<code>ImagePullBackOff</code>", "nom d’image faux, accès refusé", "<code>kubectl describe pod</code>"], ["<code>CrashLoopBackOff</code>", "le programme s’arrête aussitôt", "<code>kubectl logs --previous</code>"], ["<code>OOMKilled</code>", "limite de mémoire atteinte", "<code>kubectl describe pod</code>"], ["en marche, mais <code>0/1</code>", "sonde readiness en échec", "<code>kubectl logs</code>"]]) + fichier("""
kubectl get pods -l app=api -w
kubectl describe pod api-7c9f-x2x          # lire « Events », tout en bas
kubectl logs api-7c9f-x2x --previous       # le journal de l'exemplaire tombé
kubectl get endpointslices -l kubernetes.io/service-name=api      # quels pods derrière le Service ?
kubectl port-forward svc/api 8080:80       # y accéder depuis son ordinateur
kubectl rollout undo deployment/api        # revenir à la version précédente
""", "terminal.sh", size="sm") + caption("Commandes et fichiers non exécutés ici. Pour vous entraîner sans serveur : <code>kind</code> ou <code>minikube</code>, sur votre ordinateur."))
S.section("Combien de place réserver ?", js("""
const noeud = { cpu: 4000, memoire: 16_000, reserve: 0.1 };                 // millicœurs, Mio, part du système
const pod = { cpu: 200, memoire: 256 };
const libre = (x) => x * (1 - noeud.reserve);
const parCpu = Math.floor(libre(noeud.cpu) / pod.cpu), parMemoire = Math.floor(libre(noeud.memoire) / pod.memoire);
console.log({ parCpu, parMemoire, place: Math.min(parCpu, parMemoire) });

// l'autoscaler : nombre voulu = nombre actuel × mesure / cible, arrondi au-dessus
const voulu = (n, mesure, cible) => Math.ceil(n * mesure / cible);
console.log("3 pods à 90 % pour une cible de 60 % →", voulu(3, 90, 60));
""", "place.js") + co("info", "Le calcul porte sur les réservations", "L’ordonnanceur regarde <code>requests</code>, pas l’usage réel. Trop haut, vous payez du vide. Trop bas, les voisins se gênent."))

S.chapter("Faut-il Kubernetes ?", "Une question honnête")
S.section("Le prix d’entrée", tbl(["Il apporte", "Il demande"], [["livraison progressive, réparation, montée en charge", "des mises à jour plusieurs fois par an"], ["la même description chez tous les fournisseurs", "réseau, droits, stockage, surveillance à régler"], ["un vaste écosystème", "du temps pour choisir et entretenir"]]) + tbl(["Outil autour", "Rôle"], [["Helm, Kustomize", "adapter les fichiers à chaque environnement"], ["Argo CD, Flux", "GitOps : Git décrit, l’outil applique et corrige"], ["cert-manager", "certificats"], ["Prometheus, Grafana", "mesures"]]) + co("key", "Pour Souqly, non", "Une équipe de trois et deux services : un conteneur géré rend le même service. Apprenez Kubernetes pour votre métier, installez-le pour un besoin."))

S.vote("Pourquoi ?", "Le pod affiche <code>Running</code> et <code>0/1</code>. Le site répond 503.", ["L’image est absente", "La sonde readiness échoue", "Le pod manque de mémoire", "Le DNS est faux"], "B", "Le programme tourne, mais se dit « pas prêt ». Le Service ne lui envoie donc personne.")
S.exercise(1, "Réparer le fichier", "<p>Le Service ne joint jamais les pods. Trouvez deux fautes.</p>" + fichier("""
kind: Deployment
spec:
  template:
    metadata: { labels: { app: souqly-api } }
    spec: { containers: [{ name: api, image: souqly/api:1.8.0, ports: [{ containerPort: 8080 }] }] }
---
kind: Service
spec:
  selector: { app: api }
  ports: [{ port: 80, targetPort: 3000 }]
""", "api.yaml", size="sm"), corr(["Le Service cherche <code>app: api</code>, les pods portent <code>app: souqly-api</code>.", "<code>targetPort</code> vaut 3000, le programme écoute sur 8080.", "<code>kubectl get endpointslices</code> aurait montré une liste vide."]), 6)
S.exercise(2, "La livraison bloquée", "<p>La nouvelle version démarre, un pod échoue, et la livraison ne va pas plus loin. Les clients ne voient rien. Pourquoi est-ce une bonne nouvelle ?</p>", corr(["<code>maxUnavailable: 0</code> : aucun ancien pod n’est retiré tant qu’un nouveau n’est pas prêt.", "La sonde readiness a donc protégé les clients.", "Lire <code>kubectl logs --previous</code>, puis <code>rollout undo</code>.", "Sans cette sonde, les trois pods auraient été remplacés par des pods cassés."]), 6)
S.exercise(3, "Conseiller un directeur", "<p>« Tous nos concurrents ont Kubernetes. » L’entreprise a deux développeurs et un site. Que répondre en cinq phrases ?</p>", corr(["Nommer le besoin réel : livrer sans coupure, tenir les pointes.", "Montrer qu’un conteneur géré le couvre.", "Estimer le temps : plusieurs jours par mois d’entretien.", "Garder la porte ouverte : nos images marcheront sur Kubernetes.", "Dire quand on y reviendra : plusieurs équipes, une dizaine de services."]), 6)
S.section("Projet Souqly · étape 6", project("Essayez Kubernetes chez vous.", ["Créez un groupe local avec <code>kind</code>.", "Déployez l’API avec sondes, limites et trois exemplaires.", "Supprimez un pod et regardez-le renaître.", "Livrez une version cassée, puis revenez en arrière."],
    "un script qui appelle l’API sans arrêt ne voit aucune erreur pendant ces essais."), tag="Projet")
S.section("L’essentiel", ul(["On décrit l’état voulu, des boucles le maintiennent.", "Étiquettes et ports relient les objets.", "Trois sondes, trois questions différentes.", "C’est un outil pour un besoin, pas un signe de sérieux."]), tag="Résumé")

QUIZ = [
    ("Que fait un Deployment quand un pod tombe ?", ["Il prévient par email", "Il en crée un autre", "Il arrête tout", "Il attend une commande"], 1, "Il ramène le nombre réel au nombre voulu."),
    ("Comment un Service trouve-t-il ses pods ?", ["Par leur adresse IP", "Par leurs étiquettes", "Par leur date", "Par le nom de l’image"], 1, "Les adresses changent sans cesse, pas les étiquettes."),
    ("Que se passe-t-il quand readiness échoue ?", ["Le pod est supprimé", "Le pod ne reçoit plus de clients", "Le nœud redémarre", "L’image est téléchargée à nouveau"], 1, "Il peut redevenir prêt plus tard."),
    ("Où lire la cause d’un CrashLoopBackOff ?", ["Dans le navigateur", "kubectl logs --previous", "Dans le DNS", "Dans le Dockerfile"], 1, "Le journal actuel peut être vide : l’exemplaire tombé a parlé."),
    ("Que regarde l’ordonnanceur pour placer un pod ?", ["Son âge", "Ses réservations (requests)", "Son usage d’hier", "La taille de l’image"], 1, "C’est la place promise qui compte."),
    ("Un Secret Kubernetes est-il chiffré par défaut ?", ["Oui, avec une clé propre à chaque espace de noms", "Non, il est seulement encodé en base64", "Oui, avec votre mot de passe", "Il n’est pas enregistré"], 1, "Le chiffrement au repos est à activer."),
]
