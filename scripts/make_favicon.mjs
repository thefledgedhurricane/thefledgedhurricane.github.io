// Draws the site mark (a geometric "IA" monogram on the navy tile) and writes every icon
// the site needs: favicon.svg, favicon.ico (16/32/48), PNG sizes and the web manifest.
// Run: node scripts/make_favicon.mjs
import { writeFileSync } from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

const PUBLIC = path.resolve(import.meta.dirname, '..', 'public');
const NAVY = '#0B1E3B'; // navy-900, the site's deep navy
const ACCENT = '#8199BC'; // navy-300

// 64-unit grid. Stems are 7 units; the A's legs share one slope, its top is cut flat.
const glyphs = `
  <g transform="translate(-1.5 0)">
    <rect x="10" y="16" width="7" height="32" fill="#fff"/>
    <path fill="#fff" fill-rule="evenodd" d="M21 48 L30.5 16 L38.5 16 L48 48 L40.8 48 L38.6 40.5 L30.4 40.5 L28.2 48 Z
      M32.2 34.5 L36.8 34.5 L34.5 26.8 Z"/>
    <rect x="51" y="42" width="6" height="6" fill="${ACCENT}"/>
  </g>`;

const tile = (radius) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="${radius}" fill="${NAVY}"/>${glyphs}
</svg>`;

const rounded = tile(9); // browsers' tabs: a softly squared tile
const square = tile(0); // iOS and Android round the corners themselves

writeFileSync(path.join(PUBLIC, 'favicon.svg'), rounded.replace(/\n\s*/g, ' ').trim() + '\n');

const png = (svg, size) => sharp(Buffer.from(svg), { density: 72 * (size / 64) * 4 }).resize(size, size).png().toBuffer();

async function ico(sizes) {
  const images = await Promise.all(sizes.map((s) => png(rounded, s)));
  const header = Buffer.alloc(6 + 16 * sizes.length);
  header.writeUInt16LE(0, 0);
  header.writeUInt16LE(1, 2);
  header.writeUInt16LE(sizes.length, 4);
  let offset = header.length;
  sizes.forEach((s, i) => {
    const e = 6 + 16 * i;
    header.writeUInt8(s >= 256 ? 0 : s, e);
    header.writeUInt8(s >= 256 ? 0 : s, e + 1);
    header.writeUInt16LE(1, e + 4); // colour planes
    header.writeUInt16LE(32, e + 6); // bits per pixel
    header.writeUInt32LE(images[i].length, e + 8);
    header.writeUInt32LE(offset, e + 12);
    offset += images[i].length;
  });
  return Buffer.concat([header, ...images]);
}

writeFileSync(path.join(PUBLIC, 'favicon.ico'), await ico([16, 32, 48]));
writeFileSync(path.join(PUBLIC, 'favicon-16x16.png'), await png(rounded, 16));
writeFileSync(path.join(PUBLIC, 'favicon-32x32.png'), await png(rounded, 32));
writeFileSync(path.join(PUBLIC, 'apple-touch-icon.png'), await png(square, 180));
writeFileSync(path.join(PUBLIC, 'icon-192.png'), await png(square, 192));
writeFileSync(path.join(PUBLIC, 'icon-512.png'), await png(square, 512));

writeFileSync(
  path.join(PUBLIC, 'site.webmanifest'),
  JSON.stringify(
    {
      name: 'Ihababdelbasset Annaki',
      short_name: 'Annaki',
      icons: [
        { src: '/icon-192.png', sizes: '192x192', type: 'image/png' },
        { src: '/icon-512.png', sizes: '512x512', type: 'image/png' },
      ],
      theme_color: NAVY,
      background_color: '#FFFFFF',
      display: 'browser',
    },
    null,
    2,
  ) + '\n',
);
console.log('icons written');
