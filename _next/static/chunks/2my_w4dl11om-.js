(globalThis.TURBOPACK||(globalThis.TURBOPACK=[])).push(["object"==typeof document?document.currentScript:void 0,38130,a=>{"use strict";var b=a.i(18050),c=a.i(22016),d=a.i(71645),e=a.i(15512);let f={"c-somme-moyenne":{goal:"Comprendre le trajet lire, calculer, afficher, et la différence entre nombre entier et nombre réel.",inputs:[["premier_nombre","entier","le premier nombre saisi"],["second_nombre","entier","le second nombre saisi"]],outputs:["la somme (entière)","la moyenne (réelle, une décimale)"],steps:["Récupérer les deux nombres.","Calculer la somme.","Calculer la moyenne à partir de la somme.","Afficher les deux résultats."],algorithm:`Algorithme SommeEtMoyenne
Variables premier_nombre : Entier
          second_nombre  : Entier
          somme          : Entier
          moyenne        : R\xe9el
D\xe9but
  Lire(premier_nombre)
  Lire(second_nombre)
  somme ← premier_nombre + second_nombre
  moyenne ← somme / 2    // r\xe9elle
  \xc9crire(somme, moyenne)
Fin`,translation:[{idea:"Déclarer une variable",code:"int age_eleve;\ndouble prix_ticket;",explain:"En C, toute variable a un type annoncé avant de servir : int pour un entier, double pour un réel."},{idea:"Lire au clavier",code:'scanf("%d", &age_eleve);',explain:"%d annonce un entier. Le & donne l’adresse de la variable : scanf doit savoir où ranger la valeur."},{idea:"Division réelle",code:"double demi_age = age_eleve / 2.0;",explain:"Entre deux entiers, 7 / 2 vaut 3. Avec 2.0, le calcul est réel et vaut 3.5."},{idea:"Afficher",code:'printf("Prix : %.1f\\n", prix_ticket);',explain:"%d pour un entier, %.1f pour un réel avec une décimale, \\n pour passer à la ligne."}],trace:"premier_nombre = 7, second_nombre = 4 → somme = 11 → moyenne = 11 / 2.0 = 5.5",traps:["Oublier le & dans scanf.","Diviser par 2 au lieu de 2.0 et perdre la décimale."]},"c-mention":{goal:"Choisir un seul cas parmi plusieurs, en ordonnant correctement les conditions.",inputs:[["note_sur_20","réel","la note obtenue, sur 20"]],outputs:["une seule mention"],steps:["Lire la note.","Lister les cas et leurs bornes : 16, 14, 12, 10.","Tester du plus exigeant au moins exigeant.","Prévoir le cas restant : aucune des conditions n’est vraie."],algorithm:`Algorithme Mention
Variables note_sur_20 : R\xe9el
D\xe9but
  Lire(note_sur_20)
  Si note_sur_20 >= seuil le plus haut Alors
    \xc9crire(premi\xe8re mention)
  SinonSi note_sur_20 >= seuil suivant Alors
    \xc9crire(deuxi\xe8me mention)
  ...
  Sinon
    \xc9crire(mention restante)
  FinSi
Fin`,translation:[{idea:"Lire un réel",code:'float temperature;\nscanf("%f", &temperature);',explain:"%f lit un float."},{idea:"Choisir",code:'if (temperature >= 30) puts("Chaud");\nelse if (temperature >= 15) puts("Doux");\nelse puts("Froid");',explain:"Dès qu’une condition est vraie, les suivantes sont ignorées : l’ordre compte. puts affiche un texte et passe à la ligne."}],trace:"note_sur_20 = 13 → 13 >= 16 faux, 13 >= 14 faux, 13 >= 12 vrai → Assez bien",traps:["Commencer par la borne 10 : toutes les bonnes notes s’arrêteraient là.","Écrire > au lieu de >= : la borne elle-même serait mal classée."]},"c-calculatrice":{goal:"Aiguiller le programme selon une valeur, et traiter les cas interdits.",inputs:[["premier_nombre","entier","à gauche de l’opérateur"],["operateur","caractère","le signe de l’opération"],["second_nombre","entier","à droite de l’opérateur"]],outputs:["le résultat","ou « Erreur » (division par zéro)","ou « inconnu » (autre opérateur)"],steps:["Lire les trois valeurs.","Selon l’opérateur, faire le calcul.","Pour la division, vérifier d’abord que second_nombre n’est pas nul.","Traiter tout autre opérateur."],algorithm:`Algorithme Calculatrice
Variables premier_nombre : Entier
          second_nombre  : Entier
          operateur      : Caract\xe8re
D\xe9but
  Lire(premier_nombre)
  Lire(operateur)
  Lire(second_nombre)
  Selon operateur
    Cas '+' :
      \xc9crire(premier_nombre + second_nombre)
    Cas '-' : ...
    Cas '*' : ...
    Cas '/' :
      Si second_nombre = 0 Alors
        \xc9crire("Erreur")
      Sinon
        \xc9crire(premier_nombre / second_nombre)
      FinSi
    Autre : \xc9crire("inconnu")
  FinSelon
Fin`,translation:[{idea:"Lire un caractère après un nombre",code:'scanf("%d %c", &quantite, &unite);',explain:"L’espace avant %c saute les blancs ; %c lit un seul caractère."},{idea:"Selon la valeur",code:'switch (choix) {\n    case \'o\': puts("Oui"); break;\n    case \'n\': puts("Non"); break;\n    default:  puts("?");\n}',explain:"break termine le cas. Sans lui, l’exécution continue dans le cas suivant."},{idea:"Comparer",code:"if (stock == 0) ...",explain:"== compare, = affecte."}],trace:"8 * 3 → operateur = '*' → 24 ; 5 / 0 → operateur = '/' et second_nombre = 0 → Erreur",traps:["Oublier un break.","Diviser avant de tester second_nombre."]},"c-premiers-pgcd":{goal:"Décomposer un problème en deux sous-problèmes indépendants, chacun avec sa boucle.",inputs:[["borne_premiers","entier","jusqu’où chercher les nombres premiers"],["nombre1_pgcd","entier","premier nombre du PGCD"],["nombre2_pgcd","entier","second nombre du PGCD"]],outputs:["les nombres premiers sur une ligne","le PGCD"],steps:["Sous-problème 1 : pour chaque candidat de 2 à la borne, décider s’il est premier.","Décider « premier » : chercher un diviseur de 2 jusqu’à la racine du candidat ; un drapeau retient la réponse.","Sous-problème 2 : remplacer (nombre1_pgcd, nombre2_pgcd) par (nombre2_pgcd, reste) tant que nombre2_pgcd n’est pas nul."],algorithm:`Algorithme PremiersEtPGCD
Variables borne_premiers : Entier
          nombre1_pgcd, nombre2_pgcd : Entier
          candidat, diviseur, reste : Entier
          candidat_est_premier : Bool\xe9en
D\xe9but
  Lire(borne_premiers)
  Lire(nombre1_pgcd, nombre2_pgcd)
  Pour candidat de 2 \xe0 borne_premiers Faire
    candidat_est_premier ← Vrai
    diviseur ← 2
    TantQue candidat_est_premier
        ET diviseur \xd7 diviseur <= candidat Faire
      Si candidat mod diviseur = 0 Alors
        candidat_est_premier ← Faux
      FinSi
      diviseur ← diviseur + 1
    FinTantQue
    Si candidat_est_premier Alors
      \xc9crire(candidat)
    FinSi
  FinPour

  TantQue nombre2_pgcd <> 0 Faire
    reste ← nombre1_pgcd mod nombre2_pgcd
    nombre1_pgcd ← nombre2_pgcd
    nombre2_pgcd ← reste
  FinTantQue
  \xc9crire(nombre1_pgcd)
Fin`,translation:[{idea:"Boucle « pour »",code:"for (int i = 0; i < 5; i++) { ... }",explain:"Départ ; condition pour continuer ; évolution à chaque tour."},{idea:"Reste de la division",code:"if (total % 3 == 0) ...",explain:"% donne le reste ; un reste nul signifie « divisible »."},{idea:"Drapeau et sortie",code:"int trouve = 0;\n...\ntrouve = 1; break;",explain:"En C, 0 vaut faux et 1 vrai. break quitte la boucle courante seulement."},{idea:"Boucle « tant que »",code:"while (solde > 0) { ... }",explain:"Utile quand le nombre de tours n’est pas connu d’avance."}],trace:"PGCD(48, 18) : (48, 18) → (18, 12) → (12, 6) → (6, 0) → 6",traps:["Ne pas remettre candidat_est_premier à vrai pour chaque candidat.","Perdre nombre2_pgcd avant d’avoir calculé le reste."]},"c-bibliotheque":{goal:"Écrire des fonctions : une tâche, des paramètres en entrée, une valeur retournée.",inputs:[["nombre","entier","paramètre de est_premier et factorielle"],["nombre_restant","entier","paramètre de somme_chiffres : les chiffres pas encore comptés"],["premier_nombre, second_nombre","entiers","paramètres de pgcd"]],outputs:["chaque fonction retourne son résultat avec return ; elle n’affiche rien"],steps:["Traiter les quatre fonctions une par une.","est_premier : écarter nombre < 2, puis chercher un diviseur.","factorielle : accumuler un produit, en partant de 1.","somme_chiffres : prendre le dernier chiffre (modulo 10), puis le retirer (diviser par 10)."],algorithm:`Fonction factorielle(nombre : Entier) : Entier
Variables facteur, produit : Entier
D\xe9but
  produit ← 1
  Pour facteur de 2 \xe0 nombre Faire
    produit ← produit \xd7 facteur
  FinPour
  Retourner produit
FinFonction

Fonction somme_chiffres(nombre_restant : Entier) : Entier
Variables somme_des_chiffres : Entier
D\xe9but
  somme_des_chiffres ← 0
  TantQue nombre_restant > 0 Faire
    somme_des_chiffres ← somme_des_chiffres
        + (nombre_restant mod 10)
    nombre_restant ← nombre_restant div 10
  FinTantQue
  Retourner somme_des_chiffres
FinFonction`,translation:[{idea:"Définir une fonction",code:"int carre(int x) {\n    return x * x;\n}",explain:"Type du résultat, nom, paramètres typés. return rend la valeur et quitte la fonction."},{idea:"Grands entiers",code:"long long population = 8000000000LL;",explain:"Un int s’arrête vers 2 milliards ; long long va beaucoup plus loin (20! y tient)."},{idea:"Accumulateur",code:"int total = 0;\nfor (...) total += valeur;",explain:"Initialiser avant la boucle : 0 pour une somme, 1 pour un produit."}],trace:"somme_chiffres(2026) : 6, puis 2, puis 0, puis 2 → 10",traps:["Afficher au lieu de retourner.","Écrire un main : le programme de test en a déjà un."]},"c-recursivite":{goal:"Résoudre un problème à partir d’une version plus petite de lui-même.",inputs:[["nombre","entier","paramètre de fact"],["rang","entier","paramètre de fib : la position dans la suite"],["dividende, diviseur","entiers","paramètres de pgcd"]],outputs:["chaque fonction retourne son résultat"],steps:["Trouver le cas de base : la réponse connue sans calcul.","Trouver la relation avec un cas plus petit.","Vérifier que chaque appel se rapproche du cas de base."],algorithm:`Fonction fact(nombre : Entier) : Entier
D\xe9but
  Si nombre <= 1 Alors
    Retourner 1
  Sinon
    Retourner nombre \xd7 fact(nombre − 1)
  FinSi
FinFonction

Fonction fib(rang : Entier) : Entier
D\xe9but
  Si rang < 2 Alors
    Retourner rang
  Sinon
    Retourner fib(rang − 1) + fib(rang − 2)
  FinSi
FinFonction

Fonction pgcd(dividende, diviseur : Entier) : Entier
D\xe9but
  Si diviseur = 0 Alors
    Retourner dividende
  Sinon
    Retourner pgcd(diviseur,
                   dividende mod diviseur)
  FinSi
FinFonction`,translation:[{idea:"Une fonction qui s’appelle",code:"int somme(int n) {\n    if (n == 0) return 0;\n    return n + somme(n - 1);\n}",explain:"Le cas de base d’abord, puis l’appel sur un problème plus petit."}],trace:"fact(3) = 3 × fact(2) = 3 × 2 × fact(1) = 3 × 2 × 1 = 6",traps:["Oublier le cas de base : les appels ne s’arrêtent jamais.","fact en int : faux à partir de 13."]},"py-bonjour":{goal:"Récupérer des données, les convertir au bon type et composer une phrase.",inputs:[["nom_personne","texte","le nom de la personne saluée"],["age_actuel","entier","son âge aujourd’hui"]],outputs:["une phrase avec le nom et l’âge dans 10 ans"],steps:["Lire le nom.","Lire l’âge et le convertir en nombre.","Calculer l’âge futur.","Composer la phrase."],algorithm:`Algorithme Bonjour
Variables nom_personne : Cha\xeene
          age_actuel : Entier
          age_dans_10_ans : Entier
D\xe9but
  Lire(nom_personne)
  Lire(age_actuel)
  age_dans_10_ans ← age_actuel + 10
  \xc9crire("Bonjour ", nom_personne,
         " ! Dans 10 ans : ",
         age_dans_10_ans, " ans.")
Fin`,translation:[{idea:"Lire un texte",code:'ville = input("Ville ? ")',explain:"input rend toujours un texte."},{idea:"Convertir",code:'quantite = int(input("Quantité ? "))',explain:"int() transforme « 19 » en 19. Sans cela, on ne peut pas additionner."},{idea:"Insérer des valeurs dans un texte",code:'print(f"{quantite} articles à {ville}")',explain:"La lettre f avant les guillemets permet d’écrire des variables entre accolades."}],trace:"Sara, 19 → age_dans_10_ans = 29 → « Bonjour Sara ! Dans 10 ans : 29 ans. »",traps:["Additionner sans convertir.","Oublier le f : les accolades s’affichent telles quelles."]},"py-imc":{goal:"Traduire une formule en calcul et présenter le résultat arrondi.",inputs:[["poids_kg","réel","le poids, en kilogrammes"],["taille_m","réel","la taille, en mètres"]],outputs:["l’IMC avec une décimale"],steps:["Lire les deux mesures.","Calculer le carré de la taille.","Diviser le poids par ce carré.","Afficher avec une décimale."],algorithm:`Algorithme IMC
Variables poids_kg, taille_m, imc : R\xe9el
D\xe9but
  Lire(poids_kg)
  Lire(taille_m)
  imc ← poids_kg / (taille_m \xd7 taille_m)
  \xc9crire(imc arrondi \xe0 une d\xe9cimale)
Fin`,translation:[{idea:"Lire un réel",code:'prix_ticket = float(input("Prix ? "))',explain:"float() accepte les nombres à virgule, écrits avec un point."},{idea:"Puissance",code:"aire = cote ** 2",explain:"** élève à la puissance et passe avant la division."},{idea:"Arrondir à l’affichage",code:'print(f"{aire:.1f}")',explain:":.1f garde une décimale."}],trace:"70 kg, 1.75 m → 1.75² = 3.0625 → 70 / 3.0625 = 22.857 → 22.9",traps:["Utiliser int() sur taille_m.","Écrire poids_kg / taille_m * taille_m : cela redonne le poids."]},"py-pfc":{goal:"Recenser tous les cas avant d’écrire la moindre condition.",inputs:[["choix_joueur1","texte","ce que joue le joueur 1"],["choix_joueur2","texte","ce que joue le joueur 2"]],outputs:["« Joueur 1 gagne », « Joueur 2 gagne » ou « Égalité »"],steps:["Compter les cas : 3 × 3 = 9.","3 cas sont des égalités.","Parmi les 6 autres, lister les 3 où le joueur 1 gagne.","Le reste revient au joueur 2 : inutile de l’écrire."],algorithm:`Algorithme PierreFeuilleCiseaux
Variables choix_joueur1 : Cha\xeene
          choix_joueur2 : Cha\xeene
D\xe9but
  Lire(choix_joueur1)
  Lire(choix_joueur2)
  Si choix_joueur1 = choix_joueur2 Alors
    \xc9crire("\xc9galit\xe9")
  SinonSi le joueur 1 bat le 2 Alors
    \xc9crire("Joueur 1 gagne")
  Sinon
    \xc9crire("Joueur 2 gagne")
  FinSi
Fin`,translation:[{idea:"Comparer des textes",code:'if reponse == "oui":',explain:"La ligne finit par deux-points ; le bloc qui suit est indenté de 4 espaces."},{idea:"Plusieurs branches",code:"if x > 0:\n    ...\nelif x < 0:\n    ...\nelse:\n    ...",explain:"Une seule branche s’exécute."},{idea:"Chercher un couple dans une liste",code:'interdits = [("lundi", 8), ("jeudi", 14)]\nif (jour, heure) in interdits:',explain:"in répond vrai si le couple figure dans la liste. and et or donnent une autre solution."}],trace:"feuille contre ciseaux : différent, pas un cas gagnant du joueur 1 → Joueur 2 gagne",traps:["Oublier l’indentation.","Écrire les 9 cas un par un."]},"py-fizzbuzz":{goal:"Répéter un traitement et ordonner des conditions qui se recoupent.",inputs:[["dernier_nombre","entier","là où s’arrête le comptage"]],outputs:["n éléments, des nombres ou les mots Fizz, Buzz, FizzBuzz"],steps:["Parcourir les nombres de 1 à n.","Pour chacun, tester d’abord le cas le plus précis : multiple de 3 et de 5.","Puis multiple de 3, puis de 5.","Sinon afficher le nombre."],algorithm:`Algorithme FizzBuzz
Variables dernier_nombre : Entier
          nombre_courant : Entier
D\xe9but
  Lire(dernier_nombre)
  Pour nombre_courant de 1
      \xe0 dernier_nombre Faire
    Si nombre_courant mod 15 = 0 Alors
      \xc9crire("FizzBuzz")
    SinonSi nombre_courant mod 3 = 0 Alors
      \xc9crire("Fizz")
    SinonSi nombre_courant mod 5 = 0 Alors
      \xc9crire("Buzz")
    Sinon
      \xc9crire(nombre_courant)
    FinSi
  FinPour
Fin`,translation:[{idea:"Parcourir un intervalle",code:"for k in range(1, 6):\n    print(k)",explain:"range(1, 6) donne 1 à 5 : la borne de fin est exclue."},{idea:"Divisibilité",code:"if k % 2 == 0:",explain:"% donne le reste de la division."},{idea:"Rester sur la même ligne",code:'print(k, end=" ")',explain:"end remplace le retour à la ligne par un espace."}],trace:"nombre_courant = 15 → divisible par 15 → FizzBuzz ; nombre_courant = 9 → divisible par 3 → Fizz",traps:["Tester 3 avant 15 : FizzBuzz n’apparaît jamais.","Écrire range(1, dernier_nombre) et oublier le dernier."]},"py-notes":{goal:"Découper un traitement en fonctions courtes et réutilisables.",inputs:[["notes_classe","liste de réels","toutes les notes, pour moyenne et nb_admis"],["note_etudiant","réel","la note d’un seul étudiant, pour mention"]],outputs:["chaque fonction retourne une valeur"],steps:["moyenne : somme divisée par le nombre de notes.","nb_admis : parcourir et compter les notes d’au moins 10.","mention : tester du seuil le plus haut au plus bas."],algorithm:`Fonction nb_admis(
    notes_classe : Liste de R\xe9el) : Entier
Variables nombre_admis : Entier
          note_etudiant : R\xe9el
D\xe9but
  nombre_admis ← 0
  Pour chaque note_etudiant
      de notes_classe Faire
    Si note_etudiant >= 10 Alors
      nombre_admis ← nombre_admis + 1
    FinSi
  FinPour
  Retourner nombre_admis
FinFonction`,translation:[{idea:"Définir une fonction",code:"def double(x):\n    return 2 * x",explain:"return rend le résultat ; print ne ferait que l’afficher."},{idea:"Somme et longueur",code:"sum(temperatures)\nlen(temperatures)",explain:"Fonctions fournies par Python pour les listes."},{idea:"Compter",code:"total = 0\nfor t in temperatures:\n    if t > 30:\n        total += 1",explain:"Un compteur part de 0 et avance à chaque élément retenu."}],trace:"[12, 15, 9, 18, 7] → somme 61, moyenne 12.2, admis 3",traps:["Utiliser print au lieu de return.","Placer return à l’intérieur de la boucle."]},"py-generateurs":{goal:"Produire les valeurs d’une suite une par une, sans la construire en entier.",inputs:[["dernier_nombre","entier","paramètre de compte ; les deux autres n’en ont pas"]],outputs:["une suite de valeurs, produites à la demande"],steps:["Pour chaque suite, repérer l’état à retenir : le compteur, ou les deux derniers termes.","Produire la valeur courante.","Mettre l’état à jour.","Recommencer : sans fin pour carres et fibonacci."],algorithm:`G\xe9n\xe9rateur compte(dernier_nombre : Entier)
Variables valeur : Entier
D\xe9but
  Pour valeur de 1 \xe0 dernier_nombre Faire
    Produire valeur
  FinPour
Fin

G\xe9n\xe9rateur carres()
Variables rang : Entier
D\xe9but
  rang ← 1
  TantQue Vrai Faire
    Produire rang \xd7 rang
    rang ← rang + 1
  FinTantQue
Fin

G\xe9n\xe9rateur fibonacci()
Variables terme_courant : Entier
          terme_suivant : Entier
D\xe9but
  terme_courant ← 0
  terme_suivant ← 1
  TantQue Vrai Faire
    Produire terme_courant
    (terme_courant, terme_suivant) ←
      (terme_suivant,
       terme_courant + terme_suivant)
  FinTantQue
Fin`,translation:[{idea:"Produire une valeur",code:"def pairs():\n    k = 0\n    while True:\n        yield k\n        k += 2",explain:"yield rend une valeur et met la fonction en pause ; elle reprend à la demande suivante."},{idea:"Affectation double",code:"x, y = y, x",explain:"Les deux valeurs de droite sont calculées avant d’être rangées."}],trace:"fibonacci : (0, 1) produit 0 → (1, 1) produit 1 → (1, 2) produit 1 → (2, 3) produit 2",traps:["return à la place de yield : une seule valeur.","Mettre à jour les deux termes en deux lignes et perdre l’ancienne valeur."]}},g="overflow-x-auto whitespace-pre-wrap rounded-lg bg-ink-50 p-4 font-mono text-[13px] leading-relaxed text-ink-800";function h({n:a,title:c,open:d,children:e}){return(0,b.jsxs)("details",{open:d,className:"border-b border-ink-200 py-4",children:[(0,b.jsxs)("summary",{className:"cursor-pointer text-[18px] text-ink-900",children:[a,". ",c]}),(0,b.jsx)("div",{className:"mt-4 space-y-4 text-[15px] text-ink-700",children:e})]})}function i({guide:a}){return(0,b.jsxs)("section",{"aria-labelledby":"methode",className:"mb-10",children:[(0,b.jsx)("h2",{id:"methode",className:"text-2xl",children:"Méthode"}),(0,b.jsxs)("p",{className:"mt-2 text-[15px] text-ink-700",children:[(0,b.jsx)("strong",{children:"Objectif :"})," ",a.goal," Réfléchissez à chaque étape avant de l’ouvrir."]}),(0,b.jsxs)("div",{className:"mt-4 border-t border-ink-900",children:[(0,b.jsxs)(h,{n:1,title:"Comprendre : entrées et sorties",open:!0,children:[(0,b.jsx)("div",{className:"overflow-x-auto",children:(0,b.jsxs)("table",{className:"w-full text-left",children:[(0,b.jsx)("thead",{className:"text-ink-500",children:(0,b.jsxs)("tr",{children:[(0,b.jsx)("th",{className:"py-1 pr-4 font-normal",children:"Entrée"}),(0,b.jsx)("th",{className:"py-1 pr-4 font-normal",children:"Type"}),(0,b.jsx)("th",{className:"py-1 font-normal",children:"Rôle"})]})}),(0,b.jsx)("tbody",{children:a.inputs.map(([a,c,d])=>(0,b.jsxs)("tr",{className:"border-t border-ink-200",children:[(0,b.jsx)("td",{className:"py-2 pr-4 font-mono",children:a}),(0,b.jsx)("td",{className:"py-2 pr-4",children:c}),(0,b.jsx)("td",{className:"py-2",children:d})]},a))})]})}),(0,b.jsxs)("p",{children:[(0,b.jsx)("strong",{children:"Bien nommer :"})," le nom doit dire ce que la variable contient, sans relire l’énoncé. Demandez-vous : quoi, de quoi, dans quelle unité ? « poids_kg » renseigne ; « p » oblige à deviner."]}),(0,b.jsxs)("p",{children:[(0,b.jsx)("strong",{children:"Sorties :"})," ",a.outputs.join(", "),"."]})]}),(0,b.jsx)(h,{n:2,title:"Décomposer le problème",children:(0,b.jsx)("ol",{className:"list-decimal space-y-1 pl-5",children:a.steps.map(a=>(0,b.jsx)("li",{children:a},a))})}),(0,b.jsxs)(h,{n:3,title:"Écrire l’algorithme",children:[(0,b.jsx)("p",{children:"Essayez d’abord sur papier, puis comparez."}),(0,b.jsx)("pre",{className:g.replace("whitespace-pre-wrap","whitespace-pre"),children:a.algorithm})]}),(0,b.jsxs)(h,{n:4,title:"Traduire : les éléments du langage",children:[(0,b.jsx)("p",{children:"Les exemples portent sur d’autres données : adaptez-les à votre problème."}),a.translation.map(a=>(0,b.jsxs)("div",{children:[(0,b.jsx)("p",{className:"text-ink-900",children:a.idea}),(0,b.jsx)("pre",{className:`${g} mt-2`,children:a.code}),(0,b.jsx)("p",{className:"mt-2",children:a.explain})]},a.idea))]}),(0,b.jsxs)(h,{n:5,title:"Tester à la main et éviter les pièges",children:[(0,b.jsx)("pre",{className:g,children:a.trace}),(0,b.jsx)("ul",{className:"list-disc space-y-1 pl-5",children:a.traps.map(a=>(0,b.jsx)("li",{children:a},a))})]})]})]})}var j=a.i(55372);a.s(["default",0,function({id:a}){let g=(0,e.Q)(a),h=(0,e.k)(g.lang),k=h[h.indexOf(g)+1],[l,m]=(0,d.useState)(g.starter),[n,o]=(0,d.useState)("loading"),[p,q]=(0,d.useState)(!1),[r,s]=(0,d.useState)(null),[t,u]=(0,d.useState)(!1),[v,w]=(0,d.useState)("");function x(a){m(a),(0,j.u)(g.id,a)}return(0,d.useEffect)(()=>{let a=(0,j.z)()[g.id];a&&m(a.code),u(!!a?.passed),(0,j.o)(g.lang).then(()=>o("ready"),()=>o("failed"))},[g]),(0,b.jsxs)("div",{className:"grid gap-10 lg:grid-cols-12",children:[(0,b.jsxs)("div",{className:"lg:col-span-4",children:[(0,b.jsxs)("p",{className:"num text-[15px] text-steel-700",children:[g.tp,", ",e.O[g.lang]]}),(0,b.jsx)("h1",{className:"mt-3 text-4xl",children:g.title}),g.statement.map(a=>(0,b.jsx)("p",{className:"mt-4 text-ink-700",children:a},a)),g.example&&(0,b.jsx)("pre",{className:"mt-6 whitespace-pre-wrap rounded-xl bg-ink-50 p-4 font-mono text-[14px] text-ink-800",children:g.example}),t&&(0,b.jsx)("p",{className:"mt-6 font-medium text-navy-700",children:"TP validé"})]}),(0,b.jsxs)("div",{className:"min-w-0 lg:col-span-8",children:[f[g.id]&&(0,b.jsx)(i,{guide:f[g.id]}),(0,b.jsxs)("label",{htmlFor:"code",className:"text-[14px] text-ink-600",children:["Votre code (",g.harness?"maths.c":"c"===g.lang?"main.c":"tp.py",")"]}),(0,b.jsx)("textarea",{id:"code",value:l,onChange:a=>x(a.target.value),onKeyDown:a=>{if("Tab"!==a.key||a.shiftKey)return;a.preventDefault();let b=a.currentTarget,c=b.selectionStart;x(l.slice(0,c)+"    "+l.slice(b.selectionEnd)),requestAnimationFrame(()=>b.setSelectionRange(c+4,c+4))},spellCheck:!1,autoCapitalize:"off",autoCorrect:"off","data-lenis-prevent":!0,rows:18,className:"mt-2 w-full resize-y rounded-xl border-0 bg-navy-950 p-5 font-mono text-[14px] leading-relaxed text-navy-50"}),(0,b.jsxs)("div",{className:"mt-4 flex flex-wrap items-center gap-4",children:[(0,b.jsx)("button",{type:"button",onClick:async function(){q(!0),w(""),s(null);try{let a=await (0,j.X)(g,l);s(a),(0,j.u)(g.id,l,a.passed),a.passed&&u(!0),o("ready")}catch(a){w(a.message)}q(!1)},disabled:p,className:"btn-primary",children:p?"Vérification…":"Vérifier"}),(0,b.jsx)("button",{type:"button",onClick:()=>x(g.starter),className:"btn-quiet",children:"Recommencer"}),(0,b.jsxs)("p",{className:"text-[14px] text-ink-500",role:"status",children:["loading"===n&&("c"===g.lang?"Chargement du compilateur C (environ 20 Mo la première fois)…":"Chargement de Python…"),"failed"===n&&!v&&"Le moteur n’a pas pu être chargé. Réessayez avec « Vérifier »."]})]}),v&&(0,b.jsx)("p",{role:"alert",className:"mt-4 text-alert",children:v}),(0,b.jsx)("div",{"aria-live":"polite",children:r&&(0,b.jsxs)("div",{className:"mt-8 border-t border-ink-900 pt-6",children:[(0,b.jsx)("p",{className:"text-2xl",children:r.passed?"Tous les tests passent : TP validé.":"Pas encore : corrigez puis vérifiez à nouveau."}),r.compileError&&(0,b.jsx)("pre",{"data-lenis-prevent":!0,className:"mt-4 overflow-x-auto rounded-xl bg-ink-50 p-4 font-mono text-[13px] text-alert",children:r.compileError}),(0,b.jsx)("ul",{className:"ledger mt-4",children:r.tests.map(a=>(0,b.jsxs)("li",{className:"py-3",children:[(0,b.jsxs)("p",{className:a.ok?"text-navy-700":"text-alert",children:[a.ok?"Réussi":"Échoué"," : ",a.label]}),!a.ok&&(0,b.jsx)("pre",{"data-lenis-prevent":!0,className:"mt-2 max-h-52 overflow-auto rounded-lg bg-ink-50 p-3 font-mono text-[13px]",children:[a.output&&`Votre programme affiche :
${a.output}`,a.error].filter(Boolean).join("\n")||"Aucun affichage."})]},a.label))}),r.passed&&(0,b.jsx)(c.default,{href:k?`/enseignement/${e.N}/tp/${k.id}/`:`/enseignement/${e.N}/tp/`,className:"btn-primary mt-6",children:k?"TP suivant":"Voir mon certificat"})]})})]})]})}],38130)}]);