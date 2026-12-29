// Exécute un exemple SQL sur une vraie base PostgreSQL (PGlite) et affiche les résultats en tableaux.
// node run_sql.mjs <base.sql|-> <préparation cachée> <exemple>
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
const { PGlite } = await import(pathToFileURL(createRequire(process.cwd() + '/x.js').resolve('@electric-sql/pglite')).href);
const [base, prep, file] = process.argv.slice(2);
const raw = (v) => v;
const parsers = Object.fromEntries([1082, 1083, 1114, 1184, 1186, 1700, 20].map((o) => [o, raw]));
const db = await PGlite.create({ parsers });
if (base !== '-') await db.exec(readFileSync(base, 'utf8'));
await db.exec("SET timezone = 'Africa/Casablanca';" + readFileSync(prep, 'utf8'));

// Coupe aux points-virgules, sauf dans les textes, les commentaires et les blocs $$.
function split(s) {
  const out = []; let cur = '', i = 0;
  while (i < s.length) {
    const m = /^(--[^\n]*|'(?:[^']|'')*'|\$\$[\s\S]*?\$\$)/.exec(s.slice(i));
    if (m) { cur += m[0]; i += m[0].length; continue; }
    if (s[i] === ';') { out.push(cur); cur = ''; } else cur += s[i];
    i++;
  }
  return [...out, cur].filter((x) => x.replace(/--[^\n]*/g, '').trim());
}
const show = (v) => v === null ? 'NULL' : typeof v === 'object' ? JSON.stringify(v) : String(v);
function table({ fields, rows }) {
  const names = fields.map((f) => f.name);
  const cells = rows.map((r) => r.map(show));
  const w = names.map((n, j) => Math.max(n.length, ...cells.map((c) => c[j].length)));
  const right = names.map((_, j) => rows.length > 0 && rows.every((r) => r[j] === null || /^-?\d+(\.\d+)?$/.test(show(r[j]))));
  const line = (c) => c.map((x, j) => right[j] ? x.padStart(w[j]) : x.padEnd(w[j])).join(' | ').trimEnd();
  if (names[0] === 'QUERY PLAN') return cells.map((c) => c[0]).join('\n');
  return [line(names), w.map((n) => '-'.repeat(n)).join('-+-'), ...cells.map(line),
    `(${rows.length} ligne${rows.length > 1 ? 's' : ''})`].join('\n');
}
const out = [];
for (const q of split(readFileSync(file, 'utf8'))) {
  const verb = q.replace(/--[^\n]*/g, '').trim().split(/\s+/)[0].toUpperCase();
  try {
    const r = await db.query(q, [], { rowMode: 'array' });
    if (r.fields.length) out.push(table(r));
    else if (verb === 'WITH') out.push(`${/\)\s*(INSERT|UPDATE|DELETE)/i.exec(q)[1].toUpperCase()} : ${r.affectedRows} ligne${r.affectedRows > 1 ? 's' : ''}`);
    else if (['INSERT', 'UPDATE', 'DELETE'].includes(verb)) out.push(`${verb} : ${r.affectedRows} ligne${r.affectedRows > 1 ? 's' : ''}`);
    else out.push(verb);
  } catch (e) { out.push('ERREUR : ' + e.message); }
}
console.log(out.join('\n'));
process.exit(0);
