// Share thumbnails (1200 × 627, LinkedIn's format), one per page, drawn from its content.
// Run after adding a course or an article: node scripts/make_og.mjs
import { mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import sharp from 'sharp';

const read = (f) => JSON.parse(readFileSync(f, 'utf8'));
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const FONT = "'Segoe UI', Arial, sans-serif";

function wrap(text, max) {
  const lines = [''];
  for (const word of text.split(' ')) {
    const last = lines[lines.length - 1];
    if (last && `${last} ${word}`.length > max) lines.push(word);
    else lines[lines.length - 1] = last ? `${last} ${word}` : word;
  }
  return lines;
}

/** Title on the left, what the page holds on the right. */
async function card(name, kind, title, items) {
  const size = title.length > 46 ? 50 : 62;
  const lines = wrap(title, size === 50 ? 23 : 18);
  const head = lines
    .map((l, i) => `<text x="72" y="${210 + i * size * 1.15}" font-size="${size}" font-weight="600" fill="#fff">${esc(l)}</text>`)
    .join('');
  const rows = items
    .slice(0, 5)
    .map((item, i) => {
      // Two lines at most inside a box.
      const [first, ...rest] = wrap(item, 34);
      const second = rest.join(' ');
      const label = second ? [first, second.length > 34 ? `${second.slice(0, 33).trim()}…` : second] : [first];
      const y = 120 + i * 80;
      const text = label
        .map((l, j) => `<text x="736" y="${y + (label.length > 1 ? 28 + j * 25 : 40)}" font-size="21" fill="#EEF2F7">${esc(l)}</text>`)
        .join('');
      return `<rect x="708" y="${y}" width="420" height="64" rx="12" fill="#132E55"/>
<rect x="708" y="${y}" width="8" height="64" rx="4" fill="#9DB1C6"/>
${text}`;
    })
    .join('');
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="627" font-family="${FONT}">
<rect width="1200" height="627" fill="#0B1E3B"/>
<text x="72" y="110" font-size="28" fill="#9DB1C6">${esc(kind)}</text>${head}${rows}
<text x="72" y="560" font-size="24" fill="#B3C3D9">Ihababdelbasset ANNAKI</text></svg>`;
  await sharp(Buffer.from(svg)).png().toFile(`public/og/${name}.png`);
}

mkdirSync('public/og', { recursive: true });

await card('site', 'Recherche et enseignement', 'Intelligence artificielle et réalité virtuelle', ['Recherche', 'Publications', 'Cours en ligne', 'Travaux pratiques', 'Articles']);
await card('cours', 'Accès libre', 'Cours en ligne', ['Algorithmique', 'Développement web', 'Intelligence artificielle', 'Programmation objet', 'Réalité étendue']);
await card('tp', 'Algorithmique et programmation', 'Travaux pratiques et certificats', ['Écrire le code en ligne', 'Python et langage C', 'Correction automatique', 'Méthode pas à pas', 'Certificat par langage']);
await card('legal', 'Loi 09-08', 'Confidentialité et mentions légales', ['Données traitées', 'Vos droits', 'Articles de loi', 'Droits d’auteur']);
await card('ia-entreprises-fr', 'Orientations pratiques', 'L’IA pour les petites entreprises', ['Cinq usages pour démarrer', 'Un plan sur un mois', 'Protéger les données', 'Vérifier les réponses', 'Savoir ne pas l’utiliser']);
// Arabic card, mirrored: title on the right.
const ar = (x, y, size, fill, s, weight = 400) =>
  `<text x="${x}" y="${y}" direction="rtl" text-anchor="start" font-size="${size}" font-weight="${weight}" fill="${fill}">${s}</text>`;
const points = ['ما هو الذكاء الاصطناعي', 'أول استعمال خطوة بخطوة', 'أمثلة حسب النشاط', 'حماية معطيات الزبائن', 'خطة ثلاثين يوماً'];
await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="627" font-family="'Segoe UI', Tahoma, sans-serif">
<rect width="1200" height="627" fill="#0B1E3B"/>
${ar(1128, 110, 30, '#9DB1C6', 'دليل عملي')}${ar(1128, 230, 62, '#fff', 'الذكاء الاصطناعي', 600)}${ar(1128, 320, 62, '#fff', 'للمقاولات الصغرى', 600)}
${points.map((p, i) => `<rect x="72" y="${120 + i * 80}" width="440" height="64" rx="12" fill="#132E55"/><rect x="504" y="${120 + i * 80}" width="8" height="64" rx="4" fill="#9DB1C6"/>${ar(480, 162 + i * 80, 26, '#EEF2F7', p)}`).join('')}
<text x="1128" y="560" text-anchor="end" font-size="24" fill="#B3C3D9">Ihababdelbasset ANNAKI</text></svg>`)).png().toFile('public/og/ia-entreprises.png');
await card('articles', 'Blog', 'Articles', read('content/articles.json').map((a) => a.title));

for (const f of readdirSync('content/decks').filter((f) => f.endsWith('.json'))) {
  const c = read(`content/decks/${f}`);
  await card(`course-${c.id}`, 'Cours en ligne', c.title, c.sessions.map((s) => s.title));
}
for (const f of readdirSync('content/courses').filter((f) => f.endsWith('.json'))) {
  const c = read(`content/courses/${f}`);
  await card(`course-${c.courseId}`, 'Parcours guidé', c.title, c.lessons.length > 2 ? c.lessons.map((l) => l.title) : c.lessons.flatMap((l) => [...l.sections.map((s) => s.title), ...l.objectives]));
}
for (const a of read('content/articles.json')) await card(`article-${a.slug}`, 'Article', a.title, a.visual);

// The slide decks are standalone HTML files: give each one its course thumbnail.
const SITE = 'https://thefledgedhurricane.github.io';
for (const id of readdirSync('public/cours')) {
  for (const f of readdirSync(`public/cours/${id}`).filter((f) => f.endsWith('.html'))) {
    const path = `public/cours/${id}/${f}`;
    const html = readFileSync(path, 'utf8');
    const title = html.match(/<title>(.*?)<\/title>/)?.[1];
    if (!title || html.includes('property="og:image"')) continue;
    const tags = `<meta property="og:title" content="${title.replace(/"/g, '&quot;')}"><meta property="og:image" content="${SITE}/og/course-${id}.png"><meta name="twitter:card" content="summary_large_image">`;
    writeFileSync(path, html.replace('</title>', () => `</title>\n${tags}`));
  }
}

for (const f of readdirSync('content/parcours').filter((f) => f.endsWith('.json'))) {
  const p = read(`content/parcours/${f}`);
  await card(`parcours-${p.id}`, 'Parcours', p.title, p.stages.map((s) => s.title));
}
