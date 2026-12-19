// Simplified drawings of the Windows screens used in the installation guide, with the place to click circled.
// They are drawings, not screenshots. Run: node scripts/make_schemas.mjs
import { mkdirSync } from 'node:fs';
import sharp from 'sharp';

const DIR = 'public/articles/installation/schemas';
const W = 800;
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

const rect = (x, y, w, h, fill, stroke = 'none', r = 6) =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}"/>`;
const text = (x, y, s, { size = 22, fill = '#1b1b1b', weight = 400, mono = false } = {}) =>
  `<text xml:space="preserve" x="${x}" y="${y}" font-size="${size}" font-weight="${weight}" fill="${fill}" font-family="${mono ? "Consolas, 'Courier New', monospace" : "'Segoe UI', Arial, sans-serif"}">${esc(s)}</text>`;
/** Red frame around the target, with the order of the click. */
const mark = (n, x, y, w, h) =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="8" fill="none" stroke="#d0021b" stroke-width="4"/>
<circle cx="${x + w}" cy="${y}" r="18" fill="#d0021b"/>${text(x + w - 6, y + 7, String(n), { size: 20, fill: '#fff', weight: 700 })}`;

const win = (title, h, body) =>
  `${rect(2, 2, W - 4, h - 4, '#f7f7f7', '#8a8a8a', 10)}${rect(3, 3, W - 6, 48, '#e8e8e8')}
${text(20, 35, title, { size: 20 })}${text(W - 110, 34, '—   ☐   ✕', { size: 18 })}${body}`;

async function draw(name, h, content) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${h}">${rect(0, 0, W, h, '#ffffff')}${content}</svg>`;
  await sharp(Buffer.from(svg)).png().toFile(`${DIR}/${name}.png`);
}

/** A terminal window: each line is [text, colour]. */
async function terminal(name, title, lines, marks = '') {
  const h = 90 + lines.length * 34;
  const body = lines.map(([s, c = '#f2f2f2'], i) => text(24, 90 + i * 34, s, { size: 21, fill: c, mono: true })).join('');
  await draw(name, h + 10, win(title, h, rect(3, 51, W - 6, h - 54, '#0c0c0c', 'none', 0) + body + marks));
}

async function search(name, query, result, kind) {
  await draw(name, 380, `${rect(2, 2, W - 4, 376, '#f3f3f3', '#8a8a8a', 12)}
${rect(30, 24, 740, 52, '#fff', '#8a8a8a', 26)}${text(60, 58, `🔍  ${query}`)}
${text(40, 122, 'Meilleur résultat', { size: 19, weight: 700 })}
${rect(30, 140, 640, 84, '#e1ecf7')}${text(52, 176, result, { size: 22 })}${text(52, 208, kind, { size: 17, fill: '#555' })}
${text(40, 344, 'Touche Windows, puis tapez le début du nom.', { size: 19, fill: '#555' })}
${mark(1, 30, 24, 740, 52)}${mark(2, 30, 140, 640, 84)}`);
}

mkdirSync(DIR, { recursive: true });
const Y = '#f9f1a5';
const G = '#9ee493';

await search('ouvrir-powershell', 'powershell', 'Windows PowerShell', 'Application');

await terminal('lire-powershell', 'Windows PowerShell', [
  ['PS C:\\Users\\etudiant\\Documents\\code> python --version'],
  ['Python 3.15.3', G],
  ['PS C:\\Users\\etudiant\\Documents\\code> _'],
  [''],
  ['1 : le dossier où vous êtes', Y],
  ['2 : la commande que vous tapez, puis Entrée', Y],
  ['3 : la réponse de l’ordinateur', Y],
], `${mark(1, 18, 68, 424, 30)}${mark(2, 450, 68, 190, 30)}${mark(3, 18, 103, 168, 30)}`);

await draw('extensions-fichiers', 450, win('Documents — Explorateur de fichiers', 446, `
${text(30, 92, 'Nouveau     Trier     Affichage ▾     …')}
${rect(280, 112, 280, 224, '#fff', '#bbb')}
${text(300, 148, 'Grandes icônes')}${text(300, 190, 'Détails')}${text(300, 232, 'Liste')}${text(300, 300, 'Afficher                ▸')}
${rect(330, 342, 440, 88, '#fff', '#bbb')}${text(350, 376, 'Volet de navigation')}${text(350, 414, '✓ Extensions de noms de fichiers')}
${mark(1, 246, 66, 140, 38)}${mark(2, 290, 272, 250, 42)}${mark(3, 340, 388, 400, 36)}`));

await draw('dossier-gcc', 420, win('bin — Explorateur de fichiers', 416, `
${rect(30, 68, 740, 46, '#fff', '#999')}${text(48, 99, 'C:\\msys64\\ucrt64\\bin', { mono: true })}
${text(48, 160, 'Nom', { weight: 700 })}${text(480, 160, 'Type', { weight: 700 })}
${text(48, 204, 'ar.exe')}${text(480, 204, 'Application')}
${text(48, 248, 'as.exe')}${text(480, 248, 'Application')}
${text(48, 292, 'gcc.exe')}${text(480, 292, 'Application')}
${text(48, 336, 'ld.exe')}${text(480, 336, 'Application')}
${text(48, 390, 'Vérifiez que gcc.exe est là, puis copiez l’adresse du haut.', { size: 19, fill: '#555' })}
${mark(1, 36, 264, 700, 42)}${mark(2, 30, 68, 740, 46)}`));

await search('chercher-variables', 'variables', 'Modifier les variables d’environnement pour votre compte', 'Panneau de configuration');

await draw('variables-path', 470, win('Variables d’environnement', 466, `
${text(30, 92, 'Variables utilisateur pour etudiant')}
${rect(30, 108, 740, 180, '#fff', '#999')}
${text(46, 142, 'Variable', { weight: 700 })}${text(260, 142, 'Valeur', { weight: 700 })}
${rect(34, 160, 732, 40, '#cde4f7')}${text(46, 188, 'Path')}${text(260, 188, 'C:\\Users\\etudiant\\AppData\\…')}
${text(46, 232, 'TEMP')}${text(260, 232, 'C:\\Users\\etudiant\\AppData\\…')}
${rect(420, 306, 150, 44, '#fff', '#777')}${text(432, 336, 'Nouvelle…')}${rect(590, 306, 150, 44, '#fff', '#777')}${text(618, 336, 'Modifier…')}
${text(30, 392, 'Variables système : ne touchez pas à cette partie.', { fill: '#555' })}
${rect(590, 410, 150, 42, '#fff', '#777')}${text(645, 439, 'OK')}
${mark(1, 34, 160, 732, 40)}${mark(2, 590, 306, 150, 44)}${mark(3, 590, 410, 150, 42)}`));

await draw('ajouter-chemin', 440, win('Modifier la variable d’environnement', 436, `
${rect(30, 70, 540, 290, '#fff', '#999')}
${text(46, 108, '%USERPROFILE%\\AppData\\Local\\…', { size: 19, mono: true })}
${text(46, 148, '(vos lignes existantes : n’y touchez pas)', { size: 19, fill: '#666' })}
${rect(36, 172, 528, 40, '#cde4f7')}${text(46, 199, 'C:\\msys64\\ucrt64\\bin', { mono: true })}
${rect(600, 70, 165, 44, '#fff', '#777')}${text(636, 100, 'Nouveau')}
${rect(600, 126, 165, 44, '#fff', '#777')}${text(640, 156, 'Modifier')}
${rect(600, 182, 165, 44, '#fff', '#777')}${text(626, 212, 'Supprimer')}
${rect(420, 376, 150, 44, '#fff', '#777')}${text(475, 406, 'OK')}
${mark(1, 600, 70, 165, 44)}${mark(2, 36, 172, 528, 40)}${mark(3, 420, 376, 150, 44)}`));

await terminal('verifier-gcc', 'Windows PowerShell (rouvert)', [
  ['PS C:\\Users\\etudiant> where.exe gcc'],
  ['C:\\msys64\\ucrt64\\bin\\gcc.exe', G],
  ['PS C:\\Users\\etudiant> gcc --version'],
  ['gcc.exe (Rev3, Built by MSYS2 project) 16.2.0', G],
]);

await terminal('installer-gcc', 'MSYS2 UCRT64', [
  ['$ pacman -S mingw-w64-ucrt-x86_64-gcc'],
  ['resolving dependencies...'],
  [':: Proceed with installation? [Y/n] Y', Y],
  ['(…) installing mingw-w64-ucrt-x86_64-gcc'],
  ['$ _'],
], mark(1, 250, 138, 260, 30));

await terminal('programme-python', 'Terminal de VS Code', [
  ['PS C:\\Users\\etudiant\\Documents\\code> python bonjour.py'],
  ['Bonjour', G],
]);
await terminal('programme-c', 'Terminal de VS Code', [
  ['PS C:\\Users\\etudiant\\Documents\\code> gcc bonjour.c -o bonjour'],
  ['PS C:\\Users\\etudiant\\Documents\\code> .\\bonjour'],
  ['Bonjour', G],
]);
await terminal('programme-java', 'Terminal de VS Code', [
  ['PS C:\\Users\\etudiant\\Documents\\code> javac Bonjour.java'],
  ['PS C:\\Users\\etudiant\\Documents\\code> java Bonjour'],
  ['Bonjour', G],
]);
await terminal('programme-js', 'Terminal de VS Code', [
  ['PS C:\\Users\\etudiant\\Documents\\code> node bonjour.js'],
  ['Bonjour', G],
]);
