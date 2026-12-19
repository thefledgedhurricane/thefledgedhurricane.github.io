// Workshop "bien demander à l'IA": slide deck and participants' exercise page, both standalone.
// Run: node scripts/make_deck.mjs
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import QRCode from 'qrcode';

const SITE = 'https://thefledgedhurricane.github.io';
const EXERCISES = `${SITE}/ia-entreprises/exercices/`;
const { blocks, cases, quiz } = JSON.parse(readFileSync('content/atelier.json', 'utf8'));
const checker = readFileSync('scripts/atelier_check.js', 'utf8');
const qr = await QRCode.toString(EXERCISES, { type: 'svg', margin: 2, color: { dark: '#0d1f1d', light: '#ffffff' } });

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const nl = (s) => esc(s).replace(/\n/g, '<br>');
const ar = (s) => `<p class="ar" lang="ar" dir="rtl">${s}</p>`;
const tag = (s, c = '') => `<span class="tag ${c}">${s}</span>`;
const card = (html, c = '') => `<div class="shell ${c}"><div class="core">${html}</div></div>`;
const list = (items, c = '') => `<ul class="${c}">${items.map((x) => `<li>${x}</li>`).join('')}</ul>`;
const timer = (min) => `<button class="timer" data-s="${min * 60}">${min}:00</button>`;
const copy = (text) => `<button class="copy" data-copy="${esc(text)}">Copier la demande</button>`;
const tester = (placeholder) => `<div class="tester"><textarea placeholder="${placeholder}"></textarea><div class="result" aria-live="polite"></div></div>`;
const quizCards = () =>
  quiz
    .map(
      ([q, verdict, why]) =>
        `<details class="q"><summary>« ${esc(q)} »</summary><p><b class="${verdict === 'Bon' ? 'ok' : 'ko'}">${verdict}.</b> ${why}</p></details>`,
    )
    .join('');

/** A full red warning. */
const alert = (min, title, body, arabic, note) => ({
  min,
  kind: 'alert',
  html: `${tag('Alerte')}<h1>${title}</h1><p class="big">${body}</p>${ar(arabic)}`,
  note,
});
const section = (min, n, title, sub, note) => ({ min, kind: 'sec', html: `<div class="num">${n}</div><h1>${title}</h1><p class="big">${sub}</p>`, note });
const s = (min, label, title, body, note) => ({ min, kind: '', html: `${tag(label)}<h2>${title}</h2>${body}`, note });

const slides = [
  { min: 1, kind: 'sec', html: `<h1>Bien demander<br>à l’IA</h1><p class="big">Atelier pratique pour petites entreprises</p>${ar('كيفاش تطلب من الذكاء الاصطناعي باش يعاونك بصح')}<p>Ihababdelbasset ANNAKI</p>`, note: 'Une phrase sur vous, une promesse : à la fin, chacun a une demande qui marche pour son métier.' },
  s(2, 'Sur votre téléphone', 'Scannez : les exercices sont là', `<div class="row"><div class="qr">${qr}</div><div class="col">${card('<p class="big">1. Ouvrez l’appareil photo.</p><p class="big">2. Visez le carré.</p><p class="big">3. Touchez le lien.</p>')}<p class="mono">${EXERCISES.replace('https://', '')}</p>${ar('صور المربع بالتيليفون وحل الرابط')}</div></div>`, 'Attendez que la salle ait ouvert la page. Mettez en binôme ceux qui n’y arrivent pas ou lisent mal le français.'),
  s(1, 'Programme', 'Une heure, surtout de la pratique', `<table><tr><th>Temps</th><th>Partie</th><th>Ce que vous faites</th></tr><tr><td>8 min</td><td><b>Ce que vous écrivez aujourd’hui</b></td><td>Vous testez votre demande</td></tr><tr><td>10 min</td><td><b>Les sept morceaux d’une bonne demande</b></td><td>Vous les repérez</td></tr><tr><td>28 min</td><td><b>Quatre cas réels</b></td><td>Vous écrivez, puis on corrige</td></tr><tr><td>14 min</td><td><b>Bon, faible ou dangereux ?</b></td><td>Vous votez et repartez avec une demande</td></tr></table>`, 'Annoncez : on écrit beaucoup, on écoute peu.'),
  section(0, '1', 'Ce que vous écrivez aujourd’hui', 'Sans correction, sans honte.', 'Objectif : un point de départ honnête.'),
  s(4, 'Exercice 1', 'Écrivez la demande que vous feriez ce soir', `<p class="big">Choisissez une tâche de votre travail. Écrivez comme d’habitude.</p>${ar('كتب الطلب بحال اللي كتكتبو ديما')}${tester('Tapez ici une demande, telle que vous l’écrivez aujourd’hui')}${timer(4)}`, 'Demandez à deux volontaires de dicter leur demande, tapez-la ici. L’outil coche les morceaux présents. C’est une aide simple par mots repérés, pas une note.'),
  s(3, 'Comparer', 'La même envie, deux demandes', `<div class="row">${card(`<h3 class="ko">Demande vague</h3><p class="demand">fais moi une pub pour mon miel</p><p class="mut">L’IA devine : le public, le prix, les qualités. Elle remplit les trous avec des généralités, parfois fausses.</p>`)}${card(`<h3 class="ok">Demande précise</h3><p class="demand">Trois publications de 3 lignes pour les familles de notre ville. Miel en pot de 500 g, 90 DH, vente le samedi à notre local. Aucune vertu médicale.</p><p class="mut">Elle n’a plus rien à deviner sur l’essentiel. Il vous reste à relire.</p>`)}</div>`, 'Si la connexion le permet, lancez les deux en direct et faites comparer par la salle.'),
  alert(2, 'Ne collez jamais les données d’un client', 'Ni nom, ni téléphone, ni adresse, ni carte nationale, ni compte bancaire, ni santé, ni mot de passe.', 'ما تكتبش معلومات الزبناء: لا اسم، لا تيليفون، لا لاكارط', 'Lisez lentement. Loi 09-08 ; pour un traitement de données clients, renvoyer vers la CNDP.'),
  alert(2, 'L’IA peut inventer, avec assurance', 'Prix, dates, lois, références : tout ce qui sort de votre entreprise est vérifié par vous.', 'يقدر يخترع. راجع كل رقم وكل تاريخ قبل ما تصيفط', 'Demandez à la salle ce que coûterait un faux prix envoyé à 50 clients.'),
  section(0, '2', 'Les sept morceaux', 'Une bonne demande se construit comme une commande à un employé nouveau.', 'Image à garder : un employé nouveau, rapide, qui ne connaît rien de votre boutique.'),
  s(4, 'La méthode', 'Sept questions, dans l’ordre', `<table class="blocks">${blocks.map(([n, name, what, arabic]) => `<tr class="r"><td><i>${n}</i></td><td><b>${name}</b></td><td>${what}</td><td lang="ar" dir="rtl">${arabic}</td></tr>`).join('')}</table>`, 'Une ligne par clic. Pour chaque ligne, demandez un exemple à la salle.'),
  s(4, 'Exemple complet', 'Une boulangerie, un four en panne', `<div class="built">${blocks.map(([n, name, , , example]) => `<p class="r"><i>${n}</i><b>${name}</b><span>${example}</span></p>`).join('')}</div>`, 'Faites lire chaque morceau par une personne différente.'),
  s(2, 'Retour sur vous', 'Que manquait-il à votre demande ?', `<p class="big">Reprenez votre premier texte. Comptez les morceaux présents, sur sept.</p>${list(blocks.map((b) => b[1]), 'cols')}${ar('شحال من واحد من سبعة كان فالطلب ديالك؟')}`, 'Vote à main levée : 1 à 2 morceaux, 3 à 4, 5 et plus.'),
  section(0, '3', 'Quatre cas réels', 'Vous écrivez d’abord. La correction vient après.', 'Binômes recommandés, surtout pour ceux qui sont moins à l’aise en français : ils peuvent écrire en arabe.'),
  ...cases.flatMap((c, i) => [
    s(3, `Cas ${i + 1} · ${c.job}`, c.title, `${card(`<p class="big">${c.story}</p>`)}${ar(c.arabic)}<div class="row"><div>${card(`<h3 class="ko">Ce qu’on écrit souvent</h3><p class="demand">${esc(c.bad)}</p>`)}</div><div class="col"><p class="big"><b>À vous : écrivez mieux.</b></p>${timer(3)}</div></div>`, 'Laissez écrire. Ne montrez pas la suite avant la fin du temps.'),
    s(2, `Cas ${i + 1} · Correction`, 'Ce qui manquait, et une bonne demande', `<div class="row wide"><div class="col">${c.missing.map((m) => `<p class="miss r">${m}</p>`).join('')}</div><div class="col">${card(`<p class="prompt">${nl(c.good)}</p>`, 'r')}${copy(c.good)}</div></div>`, 'Comparez avec deux réponses de la salle avant d’afficher la demande complète.'),
    s(2, `Cas ${i + 1} · Relire`, 'Avant d’envoyer, vérifiez', `<div class="row"><div class="col">${c.check.map((x) => `<p class="check r">${esc(x)}</p>`).join('')}</div>${card(`<h3>Puis relancez</h3>${c.follow.map((f) => `<p class="demand">${esc(f)}</p>`).join('')}`)}</div>`, 'Insistez : la première réponse est un brouillon.'),
  ]),
  section(0, '4', 'Bon, faible ou dangereux ?', 'Vous votez avant d’ouvrir.', 'Main levée pour chaque proposition.'),
  s(5, 'Vote', 'Jugez ces demandes', `<div class="quiz">${quizCards()}</div>`, 'Cliquez sur une demande pour afficher le verdict. Pour chaque « faible », faites proposer une amélioration.'),
  alert(2, 'Certaines décisions restent humaines', 'Embaucher, licencier, accorder un crédit, santé, sécurité, loi, impôts, virement d’argent.', 'فالقرارات على الناس والصحة والقانون والفلوس، الإنسان هو اللي كيقرر', 'Ajoutez les arnaques : voix imitée, urgence, code reçu par SMS à ne jamais donner.'),
  s(5, 'Exercice final', 'Votre demande, en sept morceaux', `<p class="big">Réécrivez la demande du début. Objectif : au moins six morceaux, aucune donnée personnelle.</p>${tester('Votre nouvelle demande')}${timer(5)}`, 'Comparez avec le premier essai. Faites lire une ou deux demandes.'),
  s(2, 'Cette semaine', 'Trois lignes à écrire avant de partir', card('<p class="big">Je vais utiliser l’IA pour : ………………………</p><p class="big">Je vais mesurer : ………………………</p><p class="big">La personne qui relit : ………………………</p>') + ar('هاد السيمانة: شنو غادي تجرب، وشنو غادي تقيس، وشكون غادي يراجع'), 'C’est le résultat concret de l’atelier.'),
  { min: 5, kind: 'sec', html: `<h1>Vos questions</h1><div class="qr small">${qr}</div><p class="mono">${EXERCISES.replace('https://', '')}</p>`, note: 'Laissez le code affiché.' },
];

const total = slides.reduce((t, x) => t + x.min, 0);

const base = `
:root{--bg:#f3f5f2;--ink:#0d1f1d;--mut:#5f7773;--pri:#0b6b61;--acc:#f59e0b;--red:#c9251b;--ok:#11713a}
*{box-sizing:border-box}
body{margin:0;font-family:"Plus Jakarta Sans","Segoe UI",system-ui,sans-serif;color:var(--ink);background:var(--bg)}
h1,h2,h3{margin:0;letter-spacing:-.03em;font-weight:800}
p{margin:0}
.ar{font-family:"Segoe UI",Tahoma,sans-serif;direction:rtl;text-align:right;color:var(--pri);font-weight:600}
.shell{background:rgba(13,60,55,.05);border:1px solid rgba(13,60,55,.09);padding:.35em;border-radius:1.3em}
.core{background:#fff;border-radius:1em;padding:1em 1.2em;height:100%;box-shadow:0 30px 60px -40px rgba(11,80,72,.4)}
.ok{color:var(--ok)}.ko{color:var(--red)}.mut{color:var(--mut)}
.demand{font-family:Consolas,monospace;background:#eef2ef;border-radius:.6em;padding:.6em .8em;margin:.5em 0}
.prompt{line-height:1.45}
button{font:inherit;cursor:pointer;border:0;border-radius:99px}
.copy{background:var(--ink);color:#fff;padding:.5em 1.3em;align-self:flex-start;font-weight:700}
textarea{width:100%;font:inherit;border:2px solid rgba(13,60,55,.25);border-radius:.8em;padding:.7em .9em;background:#fff;color:var(--ink);resize:none}
.result{display:flex;flex-wrap:wrap;gap:.4em;margin-top:.5em}
.result span{border-radius:99px;padding:.15em .8em;font-weight:700;font-size:.85em}
.result .yes{background:#e6f8ec;color:var(--ok)}.result .no{background:#fdecea;color:var(--red)}
.result .danger{flex-basis:100%;background:var(--red);color:#fff;border-radius:.6em;padding:.5em .9em;font-size:1em}
details.q{background:#fff;border-radius:.8em;padding:.5em 1em;margin-bottom:.5em;box-shadow:0 20px 40px -30px rgba(11,80,72,.4)}
details.q summary{cursor:pointer}
.qr svg{display:block;background:#fff;border-radius:24px}
`;

const script = `
${checker}
document.querySelectorAll('.tester').forEach((box) => {
  const area = box.querySelector('textarea'), out = box.querySelector('.result');
  area.addEventListener('input', () => {
    const { found, dangers } = checkPrompt(area.value);
    out.innerHTML = area.value.trim()
      ? (dangers.length ? '<span class="danger">STOP : votre texte contient ' + dangers.join(', ') + '. Effacez avant d’envoyer à une IA.</span>' : '') +
        found.map(([n, ok]) => '<span class="' + (ok ? 'yes' : 'no') + '">' + (ok ? '✓ ' : '✗ ') + n + '</span>').join('')
      : '';
  });
});
document.querySelectorAll('.copy').forEach((b) => b.addEventListener('click', async () => {
  await navigator.clipboard.writeText(b.dataset.copy);
  const label = b.textContent; b.textContent = 'Copié ✓'; setTimeout(() => (b.textContent = label), 2000);
}));
`;

const head = (title) => `<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<meta property="og:title" content="${title}"><meta property="og:image" content="${SITE}/og/ia-entreprises.png"><meta name="twitter:card" content="summary_large_image">`;

const deck = `${head('Atelier : bien demander à l’IA')}
<style>${base}
html,body{height:100%;overflow:hidden;background:#dfe4df}
#stage{position:absolute;left:50%;top:50%;width:1920px;height:1080px;overflow:hidden;font-size:31px;line-height:1.38;background:radial-gradient(900px 600px at 92% -8%,rgba(20,184,166,.2),transparent 70%),radial-gradient(800px 600px at -6% 108%,rgba(245,158,11,.16),transparent 70%),var(--bg)}
section{position:absolute;inset:0;padding:60px 110px 110px;display:none;flex-direction:column;gap:26px}
section.on{display:flex;animation:in .6s cubic-bezier(.32,.72,0,1)}
@keyframes in{from{opacity:0;transform:translateY(40px)}}
h1{font-size:104px;line-height:1.02}h2{font-size:62px;line-height:1.05}h3{font-size:32px;margin-bottom:6px}
.big{font-size:40px;line-height:1.35}.ar{font-size:36px}
.tag{align-self:flex-start;font-size:19px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;padding:10px 20px;border-radius:99px;background:rgba(11,107,97,.1);color:var(--pri)}
section.sec{justify-content:center;background:linear-gradient(135deg,#0d1f1d,#0b3b36);color:#e3f6f2}
section.sec .ar{color:#5eead4}.num{font-size:240px;font-weight:800;line-height:.9;color:rgba(94,234,212,.2)}
section.alert{justify-content:center;background:var(--red);color:#fff;border:22px solid #ffd23f}
section.alert .tag{background:#ffd23f;color:#3a1200;font-size:30px}
section.alert h1{font-size:112px}section.alert .big{font-size:48px}section.alert .ar{color:#fff;font-size:52px}
.row{display:flex;gap:30px}.row>*{flex:1}.col{display:flex;flex-direction:column;gap:18px}
.row.wide>:first-child{flex:.6}
ul{margin:0;padding-left:34px}ul.cols{columns:2;font-size:38px;line-height:1.7}
table{border-collapse:collapse;width:100%;background:#fff;border-radius:20px;overflow:hidden}
th{background:var(--ink);color:#fff;text-align:left}th,td{padding:16px 22px;border-bottom:1px solid #dde5e0;vertical-align:middle}
.blocks td{padding:17px 22px}.blocks td:last-child{text-align:right;color:var(--pri);font-weight:600}
i{font-style:normal;display:inline-grid;place-items:center;width:48px;height:48px;border-radius:50%;background:var(--pri);color:#fff;font-weight:800;font-size:24px;flex:none}
.built{display:flex;flex-direction:column;gap:12px}
.built p{display:flex;gap:22px;align-items:center;background:#fff;border-radius:18px;padding:13px 24px}.built b{width:250px;color:var(--pri)}.built span{flex:1}
.miss{background:#fdecea;border-left:10px solid var(--red);border-radius:12px;padding:16px 22px}
.check{background:#e6f8ec;border-left:10px solid var(--ok);border-radius:12px;padding:16px 22px}
.row.wide .prompt{font-size:31px}.demand{font-size:28px}
.quiz details{font-size:29px}
.tester textarea{height:210px}
.timer{align-self:flex-start;background:var(--acc);color:#2b1700;font-weight:800;font-size:44px;padding:10px 44px}
.timer.done{background:var(--red);color:#fff}
.qr svg{width:520px;height:520px}.qr{flex:none!important}.qr.small svg{width:380px;height:380px}
.mono{font-family:Consolas,monospace;font-size:34px}
.r{visibility:hidden}.r.shown{visibility:visible}
#bar{position:absolute;left:110px;right:110px;bottom:34px;display:flex;align-items:center;gap:18px;font-size:20px;color:var(--mut)}
#progress{flex:1;height:6px;border-radius:9px;background:rgba(127,127,127,.25);overflow:hidden}#progress div{height:100%;background:#14b8a6}
#bar button{width:52px;height:52px;background:#fff;color:var(--ink);box-shadow:0 8px 20px -10px #0007}
#note{display:none;position:absolute;left:110px;right:110px;bottom:104px;background:#fffbea;color:#222;border-radius:18px;padding:22px 30px;font-size:28px;box-shadow:0 20px 60px #0006;z-index:2}
@media print{@page{size:1920px 1080px;margin:0}html,body{height:auto;overflow:visible}#stage{position:static;transform:none!important;width:1920px;height:auto;overflow:visible}section{display:flex!important;position:relative;width:1920px;height:1080px;break-after:page;print-color-adjust:exact;-webkit-print-color-adjust:exact}.r{visibility:visible}#bar,#note{display:none}}
</style></head><body>
<div id="stage">
${slides.map((x) => `<section class="${x.kind}" data-min="${x.min}" data-note="${esc(x.note)}">${x.html}</section>`).join('\n')}
<div id="note"></div>
<div id="bar"><span id="info"></span><div id="progress"><div></div></div><button id="notes" title="Notes (N)">N</button><button id="full" title="Plein écran (F)">⛶</button><button id="prev" aria-label="Précédent">‹</button><button id="next" aria-label="Suivant">›</button></div>
</div>
<script>
${script}
const all = [...document.querySelectorAll('section')], stage = document.getElementById('stage'), note = document.getElementById('note');
const $ = (id) => document.getElementById(id);
let i = 0, start = 0;
function show(n) {
  i = Math.min(Math.max(n, 0), all.length - 1);
  all.forEach((e, k) => e.classList.toggle('on', k === i));
  history.replaceState(null, '', '#' + (i + 1));
  if (i > 0 && !start) start = Date.now();
  tick();
}
function tick() {
  const planned = all.slice(0, i + 1).reduce((t, e) => t + +e.dataset.min, 0);
  const elapsed = start ? Math.floor((Date.now() - start) / 60000) : 0;
  $('info').textContent = (i + 1) + ' / ' + all.length + ' · écoulé ' + elapsed + ' min · repère ' + planned + ' / ${total} min';
  $('progress').firstChild.style.width = ((i + 1) / all.length) * 100 + '%';
  note.textContent = all[i].dataset.note;
}
function next() { const hidden = all[i].querySelector('.r:not(.shown)'); hidden ? hidden.classList.add('shown') : show(i + 1); }
function fit() { stage.style.transform = 'translate(-50%,-50%) scale(' + Math.min(innerWidth / 1920, innerHeight / 1080) + ')'; }
const notes = () => (note.style.display = note.style.display === 'block' ? 'none' : 'block');
const full = () => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen());
addEventListener('keydown', (e) => {
  if (e.target.tagName === 'TEXTAREA') return;
  if (['ArrowRight', 'PageDown', ' '].includes(e.key)) { e.preventDefault(); next(); }
  else if (['ArrowLeft', 'PageUp'].includes(e.key)) show(i - 1);
  else if (e.key.toLowerCase() === 'n') notes();
  else if (e.key.toLowerCase() === 'f') full();
});
$('next').onclick = next; $('prev').onclick = () => show(i - 1); $('notes').onclick = notes; $('full').onclick = full;
document.querySelectorAll('.timer').forEach((b) => {
  let left = +b.dataset.s, id = 0;
  const draw = () => (b.textContent = Math.floor(left / 60) + ':' + String(left % 60).padStart(2, '0'));
  b.onclick = () => {
    if (id) { clearInterval(id); id = 0; return; }
    if (!left) { left = +b.dataset.s; b.classList.remove('done'); draw(); return; }
    id = setInterval(() => { left--; draw(); if (!left) { clearInterval(id); id = 0; b.classList.add('done'); } }, 1000);
  };
});
addEventListener('resize', fit); setInterval(tick, 30000); fit(); show((parseInt(location.hash.slice(1)) || 1) - 1);
</script></body></html>
`;

const page = `${head('Exercices : bien demander à l’IA')}
<style>${base}
body{font-size:17px;line-height:1.55}
main{max-width:720px;margin:auto;padding:20px 16px 60px;display:flex;flex-direction:column;gap:18px}
header{background:linear-gradient(135deg,#0d1f1d,#0b3b36);color:#e3f6f2;border-radius:24px;padding:26px 22px}header .ar{color:#5eead4}
h1{font-size:34px}h2{font-size:24px;margin-top:22px}h3{font-size:18px;margin-bottom:4px}
.alert{background:var(--red);color:#fff;border:6px solid #ffd23f;border-radius:18px;padding:18px;font-weight:800;font-size:19px}.alert .ar{color:#fff}
.tester textarea{height:150px}
details{background:#fff;border-radius:14px;padding:10px 14px}summary{cursor:pointer;font-weight:700}
.prompt{background:#eef2ef;border-radius:12px;padding:12px;margin:10px 0}
</style></head><body><main>
<header><h1>Bien demander à l’IA</h1><p>Vos exercices, sur votre téléphone.</p>${ar('التمارين ديالك فالتيليفون')}</header>
<div class="alert">Ne tapez jamais le nom, le téléphone, la carte nationale ou le compte d’un client.${ar('ما تكتبش معلومات الزبناء')}</div>
<h2>Testez votre demande</h2>
<p>Le contrôle repère quelques mots sur votre appareil. Rien n’est envoyé. Il aide, il ne juge pas.</p>
${tester('Écrivez votre demande ici')}
<h2>Les sept morceaux</h2>
${blocks.map(([n, name, what, arabic, example]) => card(`<h3>${n}. ${name}</h3><p>${what}</p>${ar(arabic)}<p class="demand">${example}</p>`)).join('')}
<h2>Quatre cas à travailler</h2>
${cases.map((c, i) => card(`<h3>Cas ${i + 1} : ${c.title}</h3><p class="mut">${c.job}</p><p>${c.story}</p>${ar(c.arabic)}<p class="demand">${esc(c.bad)}</p><p><b>Écrivez une meilleure demande :</b></p>${tester('Votre version')}<details><summary>Voir la correction</summary><p class="ko"><b>Il manquait :</b></p>${list(c.missing)}<p class="prompt">${nl(c.good)}</p>${copy(c.good)}<p class="ok"><b>Avant d’envoyer :</b></p>${list(c.check.map(esc))}<p><b>Puis relancez :</b></p>${list(c.follow.map(esc))}</details>`)).join('')}
<h2>Bon, faible ou dangereux ?</h2>
${quizCards()}
<p><a href="/ia-entreprises/">Le guide complet en arabe</a></p>
</main><script>${script}</script></body></html>
`;

for (const [dir, html] of [['presentation', deck], ['exercices', page]]) {
  mkdirSync(`public/ia-entreprises/${dir}`, { recursive: true });
  writeFileSync(`public/ia-entreprises/${dir}/index.html`, html);
}
writeFileSync('public/ia-entreprises/qr-exercices.svg', qr);
console.log(slides.length, 'slides,', total, 'minutes');
