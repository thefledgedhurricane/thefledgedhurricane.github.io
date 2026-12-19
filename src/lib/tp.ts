/**
 * Auto-graded practical work of the algorithmics course, for its two programming languages.
 * Each exercise is validated by running the student's code in the browser against tests.
 */

export type Lang = 'c' | 'python';

export type Test = {
  /** What the test shows to the student when it fails. */
  label: string;
  /** Lines typed at the keyboard. */
  stdin?: string;
  /** Regular expressions that must appear in the output, in this order (case is ignored). */
  expect: string[];
  /** Python only: code run after the student's, in the same namespace. */
  after?: string;
};

export type Exercise = {
  id: string;
  lang: Lang;
  tp: string;
  title: string;
  statement: string[];
  example?: string;
  starter: string;
  tests: Test[];
  /** C only: a main.c compiled with the student's file, for exercises on functions. */
  harness?: string;
};

export const langName: Record<Lang, string> = { c: 'Langage C', python: 'Python' };

export const TP_COURSE = 'algorithmique-programmation';

const n = (x: string) => `(?<![\\d.,])${x}(?![\\d]|[.,]\\d)`;

const cMain = (body: string) => `#include <stdio.h>\n\nint main(void) {\n${body}\n    return 0;\n}\n`;

const cHarness = (protos: string, checks: [string, string][]) =>
  `#include <stdio.h>
${protos}
int main(void) {
    int ko = 0;
${checks.map(([cond, msg]) => `    if (!(${cond})) { printf("Echec : ${msg}\\n"); ko++; }`).join('\n')}
    if (ko == 0) printf("TOUS LES TESTS PASSENT\\n");
    return 0;
}
`;

export const exercises: Exercise[] = [
  {
    id: 'c-somme-moyenne',
    lang: 'c',
    tp: 'TP 8',
    title: 'Somme et moyenne',
    statement: [
      'Lisez deux entiers au clavier.',
      'Affichez leur somme, puis leur moyenne avec une décimale. Attention à la division entière.',
    ],
    example: 'Avec 7 et 5 :\nSomme : 12\nMoyenne : 6.0',
    starter: cMain('    int premier_nombre, second_nombre;\n    /* Lisez les deux nombres, puis affichez les résultats. */'),
    tests: [
      { label: '7 et 5', stdin: '7\n5\n', expect: [n('12'), n('6\\.0')] },
      { label: '7 et 4', stdin: '7\n4\n', expect: [n('11'), n('5\\.5')] },
      { label: '100 et 1', stdin: '100\n1\n', expect: [n('101'), n('50\\.5')] },
    ],
  },
  {
    id: 'c-mention',
    lang: 'c',
    tp: 'TP 9a',
    title: 'La mention',
    statement: [
      'Lisez une note sur 20 (nombre réel) et affichez la mention.',
      '16 et plus : Très bien. 14 et plus : Bien. 12 et plus : Assez bien. 10 et plus : Passable. Sinon : Ajourné.',
      'Affichez seulement la mention, sans autre phrase contenant le mot « bien ».',
    ],
    example: '13 → Assez bien\n9.99 → Ajourné',
    starter: cMain('    float note_sur_20;\n    scanf("%f", &note_sur_20);\n    /* La lecture des valeurs est déjà écrite : continuez en dessous. */'),
    tests: [
      { label: '17', stdin: '17\n', expect: ['tr[eè]s bien'] },
      { label: '14', stdin: '14\n', expect: ['^(?![\\s\\S]*(tr[eè]s|assez))[\\s\\S]*bien'] },
      { label: '13', stdin: '13\n', expect: ['assez bien'] },
      { label: '10', stdin: '10\n', expect: ['passable'] },
      { label: '9.99', stdin: '9.99\n', expect: ['ajourn'] },
    ],
  },
  {
    id: 'c-calculatrice',
    lang: 'c',
    tp: 'TP 9a',
    title: 'La calculatrice avec switch',
    statement: [
      'Lisez un entier, un opérateur (+, -, * ou /) puis un second entier.',
      'Affichez le résultat avec un switch. Une division par zéro affiche « Erreur ». Un autre opérateur affiche « inconnu ».',
    ],
    example: '8 * 3 → 24\n5 / 0 → Erreur',
    starter: cMain('    int premier_nombre, second_nombre;\n    char operateur;\n    scanf("%d %c %d", &premier_nombre, &operateur, &second_nombre);\n    /* La lecture des valeurs est déjà écrite : continuez en dessous. */'),
    tests: [
      { label: '8 * 3', stdin: '8 * 3\n', expect: [n('24')] },
      { label: '8 - 30', stdin: '8 - 30\n', expect: [n('-22')] },
      { label: '40 / 5', stdin: '40 / 5\n', expect: [n('8')] },
      { label: '5 / 0', stdin: '5 / 0\n', expect: ['erreur'] },
      { label: '2 ? 2', stdin: '2 ? 2\n', expect: ['inconnu'] },
    ],
  },
  {
    id: 'c-premiers-pgcd',
    lang: 'c',
    tp: 'TP 9b',
    title: 'Nombres premiers et PGCD',
    statement: [
      'Lisez trois entiers : la borne des nombres premiers, puis les deux nombres du PGCD.',
      'Affichez les nombres premiers de 2 à la limite, sur une ligne, séparés par des espaces.',
      'Affichez ensuite le PGCD des deux derniers nombres (algorithme d’Euclide avec une boucle while).',
    ],
    example: 'Avec 20 48 18 :\n2 3 5 7 11 13 17 19\nPGCD = 6',
    starter: cMain('    int borne_premiers, nombre1_pgcd, nombre2_pgcd;\n    scanf("%d %d %d", &borne_premiers, &nombre1_pgcd, &nombre2_pgcd);\n    /* La lecture des valeurs est déjà écrite : continuez en dessous. */'),
    tests: [
      { label: '20 48 18', stdin: '20 48 18\n', expect: ['(?<!\\d)2\\s+3\\s+5\\s+7\\s+11\\s+13\\s+17\\s+19(?!\\s*\\d)', n('6')] },
      { label: '11 100 75', stdin: '11 100 75\n', expect: ['(?<!\\d)2\\s+3\\s+5\\s+7\\s+11(?!\\s*\\d)', n('25')] },
    ],
  },
  {
    id: 'c-bibliotheque',
    lang: 'c',
    tp: 'TP 10a',
    title: 'Ma bibliothèque de fonctions',
    statement: [
      'Écrivez le fichier maths.c : quatre fonctions, sans main. Le programme de test est fourni.',
      'est_premier(nombre) rend 1 ou 0, pgcd(premier_nombre, second_nombre), factorielle(nombre) en long long, somme_chiffres(nombre).',
    ],
    starter:
      'int est_premier(int nombre) {\n    /* à vous */\n    return 0;\n}\n\nint pgcd(int premier_nombre, int second_nombre) {\n    return 0;\n}\n\nlong long factorielle(int nombre) {\n    return 0;\n}\n\nint somme_chiffres(int nombre_restant) {\n    return 0;\n}\n',
    harness: cHarness('int est_premier(int n);\nint pgcd(int a, int b);\nlong long factorielle(int n);\nint somme_chiffres(int n);', [
      ['est_premier(97) == 1', 'est_premier(97)'],
      ['est_premier(2) == 1', 'est_premier(2)'],
      ['est_premier(1) == 0', 'est_premier(1)'],
      ['est_premier(91) == 0', 'est_premier(91)'],
      ['pgcd(48, 18) == 6', 'pgcd(48, 18)'],
      ['pgcd(17, 5) == 1', 'pgcd(17, 5)'],
      ['factorielle(0) == 1', 'factorielle(0)'],
      ['factorielle(20) == 2432902008176640000LL', 'factorielle(20)'],
      ['somme_chiffres(2026) == 10', 'somme_chiffres(2026)'],
      ['somme_chiffres(0) == 0', 'somme_chiffres(0)'],
    ]),
    tests: [{ label: 'les dix vérifications', expect: ['TOUS LES TESTS PASSENT'] }],
  },
  {
    id: 'c-recursivite',
    lang: 'c',
    tp: 'TP 10b',
    title: 'La récursivité',
    statement: [
      'Écrivez trois fonctions récursives, sans main et sans boucle. Le programme de test est fourni.',
      'fact(nombre) en long long, fib(rang) avec fib(0) = 0 et fib(1) = 1, pgcd(dividende, diviseur).',
    ],
    starter:
      'long long fact(int nombre) {\n    /* à vous */\n    return 0;\n}\n\nint fib(int rang) {\n    return 0;\n}\n\nint pgcd(int dividende, int diviseur) {\n    return 0;\n}\n',
    harness: cHarness('long long fact(int n);\nint fib(int n);\nint pgcd(int a, int b);', [
      ['fact(13) == 6227020800LL', 'fact(13)'],
      ['fact(0) == 1', 'fact(0)'],
      ['fib(0) == 0', 'fib(0)'],
      ['fib(10) == 55', 'fib(10)'],
      ['fib(25) == 75025', 'fib(25)'],
      ['pgcd(1071, 462) == 21', 'pgcd(1071, 462)'],
    ]),
    tests: [{ label: 'les six vérifications', expect: ['TOUS LES TESTS PASSENT'] }],
  },
  {
    id: 'py-bonjour',
    lang: 'python',
    tp: 'TP 11a',
    title: 'Bonjour, et dans dix ans',
    statement: ['Demandez un nom puis un âge.', 'Saluez la personne et affichez son âge dans 10 ans.'],
    example: 'Avec Sara et 19 :\nBonjour Sara ! Dans 10 ans : 29 ans.',
    starter: '# Le nom est déjà lu : lisez l’âge, puis affichez la phrase.\nnom_personne = input("Votre nom ? ")\n',
    tests: [
      { label: 'Sara, 19', stdin: 'Sara\n19\n', expect: ['bonjour\\s+sara', n('29')] },
      { label: 'Yassine, 40', stdin: 'Yassine\n40\n', expect: ['bonjour\\s+yassine', n('50')] },
    ],
  },
  {
    id: 'py-imc',
    lang: 'python',
    tp: 'TP 11b',
    title: 'L’indice de masse corporelle',
    statement: [
      'Demandez un poids en kg puis une taille en mètres.',
      'Affichez l’IMC (poids divisé par la taille au carré) avec une décimale.',
    ],
    example: '70 et 1.75 → IMC : 22.9',
    starter: '# Le poids est déjà lu : lisez la taille, puis affichez l’IMC.\npoids_kg = float(input("Poids ? "))\n',
    tests: [
      { label: '70 et 1.75', stdin: '70\n1.75\n', expect: [n('22\\.9')] },
      { label: '50 et 1.80', stdin: '50\n1.80\n', expect: [n('15\\.4')] },
      { label: '95 et 1.70', stdin: '95\n1.70\n', expect: [n('32\\.9')] },
    ],
  },
  {
    id: 'py-pfc',
    lang: 'python',
    tp: 'TP 11b',
    title: 'Pierre, feuille, ciseaux',
    statement: [
      'Lisez le choix du joueur 1 puis celui du joueur 2 (pierre, feuille ou ciseaux).',
      'Affichez « Joueur 1 gagne », « Joueur 2 gagne » ou « Égalité ».',
    ],
    example: 'pierre, ciseaux → Joueur 1 gagne',
    starter: '# La lecture des valeurs est déjà écrite : ajoutez votre code en dessous.\nchoix_joueur1 = input()\nchoix_joueur2 = input()\n',
    tests: [
      ['pierre', 'ciseaux', 'joueur 1'],
      ['feuille', 'pierre', 'joueur 1'],
      ['ciseaux', 'feuille', 'joueur 1'],
      ['feuille', 'ciseaux', 'joueur 2'],
      ['ciseaux', 'pierre', 'joueur 2'],
      ['pierre', 'pierre', '[eé]galit[eé]'],
    ].map(([a, b, r]) => ({ label: `${a} contre ${b}`, stdin: `${a}\n${b}\n`, expect: [r] })),
  },
  {
    id: 'py-fizzbuzz',
    lang: 'python',
    tp: 'TP 12a',
    title: 'FizzBuzz',
    statement: [
      'Lisez un entier (le dernier nombre) et affichez les nombres de 1 jusqu’à lui.',
      'Un multiple de 3 devient Fizz, un multiple de 5 devient Buzz, un multiple des deux devient FizzBuzz.',
    ],
    example: '15 → 1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz',
    starter: '# La lecture des valeurs est déjà écrite : ajoutez votre code en dessous.\ndernier_nombre = int(input())\n',
    tests: [
      { label: 'n = 15', stdin: '15\n', expect: ['^\\s*1\\s+2\\s+fizz\\s+4\\s+buzz\\s+fizz\\s+7\\s+8\\s+fizz\\s+buzz\\s+11\\s+fizz\\s+13\\s+14\\s+fizzbuzz\\s*$'] },
      { label: 'n = 5', stdin: '5\n', expect: ['^\\s*1\\s+2\\s+fizz\\s+4\\s+buzz\\s*$'] },
    ],
  },
  {
    id: 'py-notes',
    lang: 'python',
    tp: 'TP 12a',
    title: 'Analyser des notes',
    statement: [
      'Écrivez trois fonctions qui reçoivent une liste de notes ou une note.',
      'moyenne(notes_classe), nb_admis(notes_classe) (notes supérieures ou égales à 10), mention(note_etudiant) : « Très bien », « Bien », « Assez bien », « Passable » ou « Ajourné ».',
    ],
    starter: 'def moyenne(notes_classe):\n    pass\n\ndef nb_admis(notes_classe):\n    pass\n\ndef mention(note_etudiant):\n    pass\n',
    tests: [
      {
        label: 'les fonctions sur plusieurs listes',
        after: `assert abs(moyenne([12, 15, 9, 18, 7]) - 12.2) < 1e-9, "moyenne"
assert abs(moyenne([10]) - 10) < 1e-9, "moyenne d'une seule note"
assert nb_admis([12, 15, 9, 18, 7]) == 3, "nb_admis"
assert nb_admis([10, 9.99]) == 1, "nb_admis à la limite"
for note, attendu in [(17, "très bien"), (14, "bien"), (13, "assez bien"), (10, "passable"), (9.99, "ajourné")]:
    assert mention(note).strip().lower() == attendu, f"mention({note})"
print("TOUS LES TESTS PASSENT")`,
        expect: ['TOUS LES TESTS PASSENT'],
      },
    ],
  },
  {
    id: 'py-generateurs',
    lang: 'python',
    tp: 'TP 12b',
    title: 'Les générateurs',
    statement: [
      'Écrivez trois générateurs avec yield.',
      'compte(dernier_nombre) produit 1 à dernier_nombre. carres() produit 1, 4, 9… sans fin. fibonacci() produit 0, 1, 1, 2, 3… sans fin.',
    ],
    starter: 'def compte(dernier_nombre):\n    pass\n\ndef carres():\n    pass\n\ndef fibonacci():\n    pass\n',
    tests: [
      {
        label: 'les trois générateurs',
        after: `import inspect, itertools
for f in (compte, carres, fibonacci):
    assert inspect.isgeneratorfunction(f), f"{f.__name__} doit utiliser yield"
assert list(compte(5)) == [1, 2, 3, 4, 5], "compte(5)"
assert list(compte(0)) == [], "compte(0)"
assert list(itertools.islice(carres(), 6)) == [1, 4, 9, 16, 25, 36], "carres"
assert list(itertools.islice(fibonacci(), 12)) == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89], "fibonacci"
print("TOUS LES TESTS PASSENT")`,
        expect: ['TOUS LES TESTS PASSENT'],
      },
    ],
  },
];

export const byLang = (lang: Lang) => exercises.filter((e) => e.lang === lang);
export const getExercise = (id: string) => exercises.find((e) => e.id === id);
