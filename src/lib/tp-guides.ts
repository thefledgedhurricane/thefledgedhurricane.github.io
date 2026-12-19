/**
 * The method shown with each TP, in the order one thinks about a problem: what goes in and out,
 * how to cut it into steps, the algorithm in words, the language elements needed to translate it,
 * and a case to run by hand. The translation examples use other data than the exercise, so that
 * the student still has to write the program.
 */

export type Guide = {
  goal: string;
  inputs: [name: string, type: string, meaning: string][];
  outputs: string[];
  steps: string[];
  algorithm: string;
  translation: { idea: string; code: string; explain: string }[];
  trace: string;
  traps: string[];
};

export const guides: Record<string, Guide> = {
  'c-somme-moyenne': {
    goal: 'Comprendre le trajet lire, calculer, afficher, et la différence entre nombre entier et nombre réel.',
    inputs: [
      ['a', 'entier', 'le premier nombre'],
      ['b', 'entier', 'le second nombre'],
    ],
    outputs: ['la somme (entière)', 'la moyenne (réelle, une décimale)'],
    steps: ['Récupérer les deux nombres.', 'Calculer la somme.', 'Calculer la moyenne à partir de la somme.', 'Afficher les deux résultats.'],
    algorithm: `LIRE a, b
somme ← a + b
moyenne ← somme / 2      (division réelle)
AFFICHER somme, moyenne`,
    translation: [
      { idea: 'Déclarer une variable', code: 'int age;\ndouble prix;', explain: 'En C, toute variable a un type annoncé avant de servir : int pour un entier, double pour un réel.' },
      { idea: 'Lire au clavier', code: 'scanf("%d", &age);', explain: '%d annonce un entier. Le & donne l’adresse de la variable : scanf doit savoir où ranger la valeur.' },
      { idea: 'Division réelle', code: 'double moitie = age / 2.0;', explain: 'Entre deux entiers, 7 / 2 vaut 3. Avec 2.0, le calcul est réel et vaut 3.5.' },
      { idea: 'Afficher', code: 'printf("Prix : %.1f\\n", prix);', explain: '%d pour un entier, %.1f pour un réel avec une décimale, \\n pour passer à la ligne.' },
    ],
    trace: 'a = 7, b = 4 → somme = 11 → moyenne = 11 / 2.0 = 5.5',
    traps: ['Oublier le & dans scanf.', 'Diviser par 2 au lieu de 2.0 et perdre la décimale.'],
  },
  'c-mention': {
    goal: 'Choisir un seul cas parmi plusieurs, en ordonnant correctement les conditions.',
    inputs: [['note', 'réel', 'la note sur 20']],
    outputs: ['une seule mention'],
    steps: [
      'Lire la note.',
      'Lister les cas et leurs bornes : 16, 14, 12, 10.',
      'Tester du plus exigeant au moins exigeant.',
      'Prévoir le cas restant : aucune des conditions n’est vraie.',
    ],
    algorithm: `LIRE note
SI note >= seuil le plus haut ALORS afficher la première mention
SINON SI note >= seuil suivant ALORS afficher la deuxième
...
SINON afficher le cas restant`,
    translation: [
      { idea: 'Lire un réel', code: 'float temperature;\nscanf("%f", &temperature);', explain: '%f lit un float.' },
      { idea: 'Choisir', code: 'if (temperature >= 30) puts("Chaud");\nelse if (temperature >= 15) puts("Doux");\nelse puts("Froid");', explain: 'Dès qu’une condition est vraie, les suivantes sont ignorées : l’ordre compte. puts affiche un texte et passe à la ligne.' },
    ],
    trace: 'note = 13 → 13 >= 16 faux, 13 >= 14 faux, 13 >= 12 vrai → Assez bien',
    traps: ['Commencer par la borne 10 : toutes les bonnes notes s’arrêteraient là.', 'Écrire > au lieu de >= : la borne elle-même serait mal classée.'],
  },
  'c-calculatrice': {
    goal: 'Aiguiller le programme selon une valeur, et traiter les cas interdits.',
    inputs: [
      ['a', 'entier', 'le premier nombre'],
      ['op', 'caractère', 'l’opérateur'],
      ['b', 'entier', 'le second nombre'],
    ],
    outputs: ['le résultat', 'ou « Erreur » (division par zéro)', 'ou « inconnu » (autre opérateur)'],
    steps: ['Lire les trois valeurs.', 'Selon l’opérateur, faire le calcul.', 'Pour la division, vérifier d’abord que b n’est pas nul.', 'Traiter tout autre opérateur.'],
    algorithm: `LIRE a, op, b
SELON op
   CAS '+' : afficher a + b
   CAS '-' : ...
   CAS '*' : ...
   CAS '/' : SI b = 0 ALORS « Erreur » SINON afficher a / b
   AUTRE   : « inconnu »`,
    translation: [
      { idea: 'Lire un caractère après un nombre', code: 'scanf("%d %c", &quantite, &unite);', explain: 'L’espace avant %c saute les blancs ; %c lit un seul caractère.' },
      { idea: 'Selon la valeur', code: "switch (choix) {\n    case 'o': puts(\"Oui\"); break;\n    case 'n': puts(\"Non\"); break;\n    default:  puts(\"?\");\n}", explain: 'break termine le cas. Sans lui, l’exécution continue dans le cas suivant.' },
      { idea: 'Comparer', code: 'if (stock == 0) ...', explain: '== compare, = affecte.' },
    ],
    trace: "8 * 3 → op = '*' → 24 ; 5 / 0 → op = '/' et b = 0 → Erreur",
    traps: ['Oublier un break.', 'Diviser avant de tester b.'],
  },
  'c-premiers-pgcd': {
    goal: 'Décomposer un problème en deux sous-problèmes indépendants, chacun avec sa boucle.',
    inputs: [
      ['limite', 'entier', 'jusqu’où chercher les nombres premiers'],
      ['a, b', 'entiers', 'les deux nombres du PGCD'],
    ],
    outputs: ['les nombres premiers sur une ligne', 'le PGCD'],
    steps: [
      'Sous-problème 1 : pour chaque n de 2 à la limite, décider s’il est premier.',
      'Décider « premier » : chercher un diviseur de 2 jusqu’à la racine de n ; un drapeau retient la réponse.',
      'Sous-problème 2 : remplacer (a, b) par (b, reste de a par b) tant que b n’est pas nul.',
    ],
    algorithm: `POUR n de 2 à limite
   premier ← vrai
   POUR d de 2 tant que d × d <= n
      SI n est divisible par d ALORS premier ← faux, sortir
   SI premier ALORS afficher n

TANT QUE b <> 0
   r ← a modulo b ; a ← b ; b ← r
AFFICHER a`,
    translation: [
      { idea: 'Boucle « pour »', code: 'for (int i = 0; i < 5; i++) { ... }', explain: 'Départ ; condition pour continuer ; évolution à chaque tour.' },
      { idea: 'Reste de la division', code: 'if (total % 3 == 0) ...', explain: '% donne le reste ; un reste nul signifie « divisible ».' },
      { idea: 'Drapeau et sortie', code: 'int trouve = 0;\n...\ntrouve = 1; break;', explain: 'En C, 0 vaut faux et 1 vrai. break quitte la boucle courante seulement.' },
      { idea: 'Boucle « tant que »', code: 'while (solde > 0) { ... }', explain: 'Utile quand le nombre de tours n’est pas connu d’avance.' },
    ],
    trace: 'PGCD(48, 18) : (48, 18) → (18, 12) → (12, 6) → (6, 0) → 6',
    traps: ['Ne pas remettre premier à vrai pour chaque n.', 'Perdre b avant d’avoir calculé le reste.'],
  },
  'c-bibliotheque': {
    goal: 'Écrire des fonctions : une tâche, des paramètres en entrée, une valeur retournée.',
    inputs: [
      ['n', 'entier', 'paramètre de est_premier, factorielle et somme_chiffres'],
      ['a, b', 'entiers', 'paramètres de pgcd'],
    ],
    outputs: ['chaque fonction retourne son résultat avec return ; elle n’affiche rien'],
    steps: [
      'Traiter les quatre fonctions une par une.',
      'est_premier : écarter n < 2, puis chercher un diviseur.',
      'factorielle : accumuler un produit, en partant de 1.',
      'somme_chiffres : prendre le dernier chiffre (modulo 10), puis le retirer (diviser par 10).',
    ],
    algorithm: `FONCTION factorielle(n)
   resultat ← 1
   POUR i de 2 à n : resultat ← resultat × i
   RETOURNER resultat

FONCTION somme_chiffres(n)
   s ← 0
   TANT QUE n > 0 : s ← s + (n modulo 10) ; n ← n / 10
   RETOURNER s`,
    translation: [
      { idea: 'Définir une fonction', code: 'int carre(int x) {\n    return x * x;\n}', explain: 'Type du résultat, nom, paramètres typés. return rend la valeur et quitte la fonction.' },
      { idea: 'Grands entiers', code: 'long long population = 8000000000LL;', explain: 'Un int s’arrête vers 2 milliards ; long long va beaucoup plus loin (20! y tient).' },
      { idea: 'Accumulateur', code: 'int total = 0;\nfor (...) total += valeur;', explain: 'Initialiser avant la boucle : 0 pour une somme, 1 pour un produit.' },
    ],
    trace: 'somme_chiffres(2026) : 6, puis 2, puis 0, puis 2 → 10',
    traps: ['Afficher au lieu de retourner.', 'Écrire un main : le programme de test en a déjà un.'],
  },
  'c-recursivite': {
    goal: 'Résoudre un problème à partir d’une version plus petite de lui-même.',
    inputs: [
      ['n', 'entier', 'paramètre de fact et fib'],
      ['a, b', 'entiers', 'paramètres de pgcd'],
    ],
    outputs: ['chaque fonction retourne son résultat'],
    steps: [
      'Trouver le cas de base : la réponse connue sans calcul.',
      'Trouver la relation avec un cas plus petit.',
      'Vérifier que chaque appel se rapproche du cas de base.',
    ],
    algorithm: `fact(n) : SI n <= 1 ALORS 1 SINON n × fact(n − 1)
fib(n)  : SI n < 2  ALORS n SINON fib(n − 1) + fib(n − 2)
pgcd    : SI b = 0  ALORS a SINON pgcd(b, a modulo b)`,
    translation: [
      { idea: 'Une fonction qui s’appelle', code: 'int somme(int n) {\n    if (n == 0) return 0;\n    return n + somme(n - 1);\n}', explain: 'Le cas de base d’abord, puis l’appel sur un problème plus petit.' },
    ],
    trace: 'fact(3) = 3 × fact(2) = 3 × 2 × fact(1) = 3 × 2 × 1 = 6',
    traps: ['Oublier le cas de base : les appels ne s’arrêtent jamais.', 'fact en int : faux à partir de 13.'],
  },
  'py-bonjour': {
    goal: 'Récupérer des données, les convertir au bon type et composer une phrase.',
    inputs: [
      ['nom', 'texte', 'le nom de la personne'],
      ['age', 'entier', 'son âge'],
    ],
    outputs: ['une phrase avec le nom et l’âge dans 10 ans'],
    steps: ['Lire le nom.', 'Lire l’âge et le convertir en nombre.', 'Calculer l’âge futur.', 'Composer la phrase.'],
    algorithm: `LIRE nom
LIRE age (entier)
futur ← age + 10
AFFICHER « Bonjour nom ! Dans 10 ans : futur ans. »`,
    translation: [
      { idea: 'Lire un texte', code: 'ville = input("Ville ? ")', explain: 'input rend toujours un texte.' },
      { idea: 'Convertir', code: 'quantite = int(input("Quantité ? "))', explain: 'int() transforme « 19 » en 19. Sans cela, on ne peut pas additionner.' },
      { idea: 'Insérer des valeurs dans un texte', code: 'print(f"{quantite} articles à {ville}")', explain: 'La lettre f avant les guillemets permet d’écrire des variables entre accolades.' },
    ],
    trace: 'Sara, 19 → futur = 29 → « Bonjour Sara ! Dans 10 ans : 29 ans. »',
    traps: ['Additionner sans convertir.', 'Oublier le f : les accolades s’affichent telles quelles.'],
  },
  'py-imc': {
    goal: 'Traduire une formule en calcul et présenter le résultat arrondi.',
    inputs: [
      ['poids', 'réel', 'en kilogrammes'],
      ['taille', 'réel', 'en mètres'],
    ],
    outputs: ['l’IMC avec une décimale'],
    steps: ['Lire les deux mesures.', 'Calculer le carré de la taille.', 'Diviser le poids par ce carré.', 'Afficher avec une décimale.'],
    algorithm: `LIRE poids, taille
imc ← poids / (taille × taille)
AFFICHER imc arrondi à une décimale`,
    translation: [
      { idea: 'Lire un réel', code: 'prix = float(input("Prix ? "))', explain: 'float() accepte les nombres à virgule, écrits avec un point.' },
      { idea: 'Puissance', code: 'aire = cote ** 2', explain: '** élève à la puissance et passe avant la division.' },
      { idea: 'Arrondir à l’affichage', code: 'print(f"{aire:.1f}")', explain: ':.1f garde une décimale.' },
    ],
    trace: '70 kg, 1.75 m → 1.75² = 3.0625 → 70 / 3.0625 = 22.857 → 22.9',
    traps: ['Utiliser int() sur la taille.', 'Écrire poids / taille * taille : cela redonne le poids.'],
  },
  'py-pfc': {
    goal: 'Recenser tous les cas avant d’écrire la moindre condition.',
    inputs: [
      ['a', 'texte', 'choix du joueur 1'],
      ['b', 'texte', 'choix du joueur 2'],
    ],
    outputs: ['« Joueur 1 gagne », « Joueur 2 gagne » ou « Égalité »'],
    steps: [
      'Compter les cas : 3 × 3 = 9.',
      '3 cas sont des égalités.',
      'Parmi les 6 autres, lister les 3 où le joueur 1 gagne.',
      'Le reste revient au joueur 2 : inutile de l’écrire.',
    ],
    algorithm: `LIRE a, b
SI a = b ALORS « Égalité »
SINON SI (a, b) est un cas gagnant du joueur 1 ALORS « Joueur 1 gagne »
SINON « Joueur 2 gagne »`,
    translation: [
      { idea: 'Comparer des textes', code: 'if reponse == "oui":', explain: 'La ligne finit par deux-points ; le bloc qui suit est indenté de 4 espaces.' },
      { idea: 'Plusieurs branches', code: 'if x > 0:\n    ...\nelif x < 0:\n    ...\nelse:\n    ...', explain: 'Une seule branche s’exécute.' },
      { idea: 'Chercher un couple dans une liste', code: 'interdits = [("lundi", 8), ("jeudi", 14)]\nif (jour, heure) in interdits:', explain: 'in répond vrai si le couple figure dans la liste. and et or donnent une autre solution.' },
    ],
    trace: 'feuille contre ciseaux : différent, pas un cas gagnant du joueur 1 → Joueur 2 gagne',
    traps: ['Oublier l’indentation.', 'Écrire les 9 cas un par un.'],
  },
  'py-fizzbuzz': {
    goal: 'Répéter un traitement et ordonner des conditions qui se recoupent.',
    inputs: [['n', 'entier', 'le dernier nombre']],
    outputs: ['n éléments, des nombres ou les mots Fizz, Buzz, FizzBuzz'],
    steps: ['Parcourir les nombres de 1 à n.', 'Pour chacun, tester d’abord le cas le plus précis : multiple de 3 et de 5.', 'Puis multiple de 3, puis de 5.', 'Sinon afficher le nombre.'],
    algorithm: `LIRE n
POUR i de 1 à n
   SI i divisible par 15 ALORS « FizzBuzz »
   SINON SI divisible par 3 ALORS « Fizz »
   SINON SI divisible par 5 ALORS « Buzz »
   SINON afficher i`,
    translation: [
      { idea: 'Parcourir un intervalle', code: 'for k in range(1, 6):\n    print(k)', explain: 'range(1, 6) donne 1 à 5 : la borne de fin est exclue.' },
      { idea: 'Divisibilité', code: 'if k % 2 == 0:', explain: '% donne le reste de la division.' },
      { idea: 'Rester sur la même ligne', code: 'print(k, end=" ")', explain: 'end remplace le retour à la ligne par un espace.' },
    ],
    trace: 'i = 15 → divisible par 15 → FizzBuzz ; i = 9 → divisible par 3 → Fizz',
    traps: ['Tester 3 avant 15 : FizzBuzz n’apparaît jamais.', 'Écrire range(1, n) et oublier n.'],
  },
  'py-notes': {
    goal: 'Découper un traitement en fonctions courtes et réutilisables.',
    inputs: [
      ['notes', 'liste de réels', 'pour moyenne et nb_admis'],
      ['note', 'réel', 'pour mention'],
    ],
    outputs: ['chaque fonction retourne une valeur'],
    steps: ['moyenne : somme divisée par le nombre de notes.', 'nb_admis : parcourir et compter les notes d’au moins 10.', 'mention : tester du seuil le plus haut au plus bas.'],
    algorithm: `FONCTION nb_admis(notes)
   compteur ← 0
   POUR chaque n de notes : SI n >= 10 ALORS compteur ← compteur + 1
   RETOURNER compteur`,
    translation: [
      { idea: 'Définir une fonction', code: 'def double(x):\n    return 2 * x', explain: 'return rend le résultat ; print ne ferait que l’afficher.' },
      { idea: 'Somme et longueur', code: 'sum(temperatures)\nlen(temperatures)', explain: 'Fonctions fournies par Python pour les listes.' },
      { idea: 'Compter', code: 'total = 0\nfor t in temperatures:\n    if t > 30:\n        total += 1', explain: 'Un compteur part de 0 et avance à chaque élément retenu.' },
    ],
    trace: '[12, 15, 9, 18, 7] → somme 61, moyenne 12.2, admis 3',
    traps: ['Utiliser print au lieu de return.', 'Placer return à l’intérieur de la boucle.'],
  },
  'py-generateurs': {
    goal: 'Produire les valeurs d’une suite une par une, sans la construire en entier.',
    inputs: [['n', 'entier', 'paramètre de compte ; les deux autres n’en ont pas']],
    outputs: ['une suite de valeurs, produites à la demande'],
    steps: ['Pour chaque suite, repérer l’état à retenir : le compteur, ou les deux derniers termes.', 'Produire la valeur courante.', 'Mettre l’état à jour.', 'Recommencer : sans fin pour carres et fibonacci.'],
    algorithm: `compte(n) : POUR i de 1 à n : PRODUIRE i
carres()  : i ← 1 ; TOUJOURS : PRODUIRE i × i ; i ← i + 1
fibonacci : a, b ← 0, 1 ; TOUJOURS : PRODUIRE a ; (a, b) ← (b, a + b)`,
    translation: [
      { idea: 'Produire une valeur', code: 'def pairs():\n    k = 0\n    while True:\n        yield k\n        k += 2', explain: 'yield rend une valeur et met la fonction en pause ; elle reprend à la demande suivante.' },
      { idea: 'Affectation double', code: 'x, y = y, x', explain: 'Les deux valeurs de droite sont calculées avant d’être rangées.' },
    ],
    trace: 'fibonacci : (0, 1) produit 0 → (1, 1) produit 1 → (1, 2) produit 1 → (2, 3) produit 2',
    traps: ['return à la place de yield : une seule valeur.', 'Mettre à jour a puis b en deux lignes et perdre l’ancienne valeur.'],
  },
};
