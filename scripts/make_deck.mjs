// Workshop "bien demander à l'IA": slide deck and participants' exercise page, both standalone.
// Run: node scripts/make_deck.mjs
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import QRCode from 'qrcode';

const SITE = 'https://thefledgedhurricane.github.io';
const EXERCISES = `${SITE}/ia-entreprises/exercices/`;
const { blocks, exercises, quiz, families, sources } = JSON.parse(readFileSync('content/atelier.json', 'utf8'));
const checker = readFileSync('scripts/atelier_check.js', 'utf8');
const qr = await QRCode.toString(EXERCISES, { type: 'svg', margin: 2, color: { dark: '#0d1f1d', light: '#ffffff' } });

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const tag = (s) => `<span class="tag">${s}</span>`;
const card = (html, c = '') => `<div class="card ${c}">${html}</div>`;
const list = (items) => `<ul>${items.map((x) => `<li>${x}</li>`).join('')}</ul>`;
const timer = (min) => `<button class="timer" data-s="${min * 60}">${min}:00</button>`;
const copy = (text) => `<button class="copy" data-copy="${esc(text)}">انسخ الطلب</button>`;
const tester = (placeholder) => `<div class="tester"><textarea dir="auto" placeholder="${placeholder}"></textarea><div class="result" aria-live="polite"></div></div>`;
const url = `<p class="mono" dir="ltr">${EXERCISES.replace('https://', '')}</p>`;
const quizCards = () =>
  quiz
    .map(([q, verdict, why]) => `<details class="q"><summary>«${esc(q)}»</summary><p><b class="${verdict === 'مزيان' ? 'ok' : 'ko'}">${verdict}.</b> ${why}</p></details>`)
    .join('');

const alert = (min, title, body, note) => ({ min, kind: 'alert', html: `${tag('رد بالك')}<h1>${title}</h1><p class="big">${body}</p>`, note });
const s = (min, label, title, body, note, extra = {}) => ({ min, kind: '', html: `${tag(label)}<h2>${title}</h2>${body}`, note, ...extra });
const arch = (min, title, sub, note, extra = {}) => ({ min, kind: 'sec', html: `<div class="arch"><h1>${title}</h1><p class="big">${sub}</p></div>`, note, ...extra });

const problems = families.flatMap((f, fi) => f.problems.map((p, pi) => ({ ...p, family: f, id: `p${fi}-${pi}` })));
const map = `<div class="map">${families.map((f) => `<div style="--c:${f.color}"><h3>${f.name}</h3>${problems.filter((p) => p.family === f).map((p) => `<button class="go" data-go="${p.id}">${p.title}</button>`).join('')}</div>`).join('')}</div>`;

const problemSlides = families.flatMap((f) => [
  arch(0.5, f.name, f.line, 'سول القاعة: شكون فيكم عندو هاد المشكل؟', { color: f.color }),
  ...problems.filter((p) => p.family === f).flatMap((p) => [
    s(1.5, f.name, p.title, `<p class="pain">${p.pain}</p><h3>شنو دير، حتى بلا ذكاء اصطناعي</h3><ol class="steps">${p.steps.map((x) => `<li class="r">${x}</li>`).join('')}</ol>`, 'خلي الناس يحكيو كيفاش كيديرو دابا قبل ما تبين الخطوات.', { id: p.id, color: f.color }),
    s(1.5, f.name, 'فين يعاونك الذكاء الاصطناعي', `${card(`<p class="prompt">${esc(p.prompt)}</p>`)}<div class="actions">${copy(p.prompt)}<button class="go back" data-go="map">رجع للخريطة</button></div><p class="limit"><b>رد البال:</b> ${p.limit}</p>`, 'بدل ما بين [ ] بمثال من القاعة، بلا سميات وبلا نمر.', { color: f.color }),
    s(1.5, f.name, 'مثال بالأرقام', `<p class="pain">${p.ex}</p><h3>مثال على الجواب</h3>${card(`<p class="big"><bdi>${esc(p.answer)}</bdi></p>`, 'r')}<p class="limit r"><b>صححو:</b> ${p.fix}</p><p class="demand r">زيد قول ليه: ${p.follow}</p>`, 'الجواب هنا مكتوب كمثال. إلا كانت الكونيكسيون، جرب الطلب مباشرة وقارنو.', { color: f.color }),
  ]),
]);

const slides = [
  { min: 1, kind: 'sec', html: `<div class="arch"><h1>مشاكل الحانوت<br>وكيفاش نحلوها</h1><p class="big">ورشة لمالين المقاولات الصغيرة، والذكاء الاصطناعي بلا تعقيد</p><p>إيهاب عبد الباسط أنكي</p></div>`, note: 'كاس أتاي ومرحبا. قول للناس: غادي نهضرو على مشاكلكم، ماشي على التكنولوجيا.' },
  s(2, 'التيليفون', 'صور المربع وحل التمارين', `<div class="row"><div class="qr">${qr}</div><div class="col">${card('<p class="big">1. حل الكاميرا</p><p class="big">2. وجهها للمربع</p><p class="big">3. ضغط على الرابط</p>')}${url}</div></div>`, 'تسنى حتى يدخل كلشي. لي ما قدرش يقعد مع جارو.'),
  s(3, 'البداية', 'علاش حنا هنا', `<div class="facts"><p><b>+4 ملايين</b>مقاولة فالمغرب، 97% منها صغيرة جدا، حسب تقرير الكونفدرالية ديالها (2026)</p><p><b>+3 شهور</b>تأخر الخلاص لي كيخنق السيولة، حسب نفس التقرير</p><p><b>التمويل</b>الضمانات لي كيطلبو الأبناك فوق طاقة بزاف ديال الصغار</p><p><b>65%</b>من المقاولات اشتكاو من تعقيد المساطر (مندوبية التخطيط، 2019)</p></div><p class="src">${sources.map(([n, u]) => `<a href="${u}" target="_blank" rel="noopener">${n}</a>`).join(' | ')}</p>`, 'هاد الأرقام منقولة من الصحافة: راجعها فالمصادر قبل الورشة.'),
  s(5, 'الخريطة', 'شنو لي كيوجعك؟ صوتو', map, 'رفعو اليد لكل مشكل. بدا بالمشاكل لي خدات أكثر الأصوات: ضغط على المشكل باش تمشي ليه نيشان.', { id: 'map' }),
  arch(0.5, 'أولا: كيفاش تسول', 'الذكاء الاصطناعي بحال خدام جديد: سريع، ولكن ما عارف والو على حانوتك', 'هادي 10 دقايق ديال الأساس.'),
  s(3, 'تمرين', 'كتب الطلب بحال ديما', `<p class="big">ختار مشكل من الخريطة وطلب المساعدة.</p>${tester('كتب هنا، بالدارجة ولا كيف ما بغيتي')}${timer(3)}`, 'كتب طلب ديال شي متطوع. العلامات كتبين شنو كاين وشنو ناقص: غير مساعدة، ماشي نقطة.'),
  s(3, 'القاعدة', 'سبعة ديال الحوايج', `<table>${blocks.map(([n, what, ex], i) => `<tr class="r"><td><i>${i + 1}</i></td><td><b>${n}</b></td><td>${what}</td><td class="mut">${ex}</td></tr>`).join('')}</table>`, 'سطر بسطر. طلب من القاعة مثال لكل واحد.'),
  alert(1.5, 'ما تكتبش معلومات الناس', 'لا سمية الكليان، لا تيليفون، لا لاكارط، لا الحساب البنكي، لا الصحة، لا كلمة السر.', 'قراها بشوية. القانون 09-08 كيحمي المعطيات الشخصية.'),
  alert(1.5, 'الذكاء الاصطناعي كيخترع', 'كيعطيك ثمن ولا قانون ولا تاريخ غالط بكل ثقة. راجع قبل ما تصيفط ولا تمضي.', 'سول: شحال غيكلفك ثمن غالط تصيفط لـ50 كليان؟'),
  ...exercises.slice(0, 2).flatMap((c, i) => [
    s(3, `تمرين ${i + 1}`, c.title, `${card(`<p class="big">${c.story}</p>`)}<p class="demand">${c.bad}</p><p class="big"><b>كتب طلب حسن من هذا.</b></p>${timer(3)}`, 'ما تبينش التصحيح حتى يسالي الوقت.'),
    s(2, `تمرين ${i + 1}: التصحيح`, 'شنو كان ناقص', `<div class="row wide"><div class="col">${c.missing.map((m) => `<p class="miss r">${m}</p>`).join('')}</div><div class="col">${card(`<p class="prompt">${esc(c.good)}</p>`, 'r')}${copy(c.good)}</div></div>`, 'قارن مع جوج أجوبة من القاعة.'),
  ]),
  ...problemSlides,
  s(4, 'لعبة', 'مزيان، ضعيف ولا خطير؟', `<div class="quiz">${quizCards()}</div>`, 'صوتو قبل ما تحل كل وحدة.'),
  s(2, 'قبل ما نمشيو', 'مشكل واحد، هاد السيمانة', card('<p class="big">المشكل لي غادي نخدم عليه: ………………</p><p class="big">أول خطوة، وإمتى: ………………</p><p class="big">كيفاش غنعرف بلي تحسن: ………………</p>'), 'هادي هي النتيجة الحقيقية ديال الورشة: كل واحد يخرج بخطوة.'),
  { min: 5, kind: 'sec', html: `<div class="arch"><h1>أسئلتكم</h1><div class="qr small">${qr}</div>${url}</div>`, note: 'خلي المربع باين.' },
];

const total = slides.reduce((t, x) => t + x.min, 0);

const zellige = `url("data:image/svg+xml,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80"><rect width="80" height="80" fill="#10305c"/><g fill="#e8a12a"><rect x="22" y="22" width="36" height="36"/><rect x="22" y="22" width="36" height="36" transform="rotate(45 40 40)"/></g><g fill="#0e6b50"><rect x="29" y="29" width="22" height="22"/><rect x="29" y="29" width="22" height="22" transform="rotate(45 40 40)"/></g><circle cx="40" cy="40" r="7" fill="#fbf8f0"/><g fill="#fbf8f0"><path d="M0 0h10L0 10zM80 0H70l10 10zM0 80h10L0 70zM80 80H70l10-10z"/></g></svg>')}")`;

const base = `
:root{--bg:#fbf8f0;--ink:#14213d;--mut:#5b6478;--blue:#10305c;--green:#0e6b50;--saffron:#e8a12a;--red:#a8231b}
*{box-sizing:border-box}
body{margin:0;font-family:"Segoe UI",Tahoma,"Noto Naskh Arabic","Geeza Pro",sans-serif;color:var(--ink);background:var(--bg)}
h1,h2,h3,p{margin:0}
.card{background:#fff;border:2px solid #e6dcc3;border-top:8px solid var(--c,var(--green));border-radius:6px 6px 22px 22px;padding:.8em 1.1em}
.ok{color:var(--green)}.ko{color:var(--red)}.mut{color:var(--mut)}
.demand{background:#f3ead2;border-radius:12px;padding:.5em .9em;margin:.5em 0}
.prompt{line-height:1.7}
button{font:inherit;cursor:pointer;border:0;border-radius:99px}
.copy{background:var(--blue);color:#fff;padding:.3em 1.4em;align-self:flex-start;font-weight:700}
textarea{width:100%;font:inherit;border:2px solid #cbbd95;border-radius:14px;padding:.6em .9em;background:#fff;color:var(--ink);resize:none}
.result{display:flex;flex-wrap:wrap;gap:.4em;margin-top:.5em}
.result span{border-radius:99px;padding:0 .8em;font-weight:700;font-size:.85em}
.result .yes{background:#e3f3ec;color:var(--green)}.result .no{background:#fbe9e7;color:var(--red)}
.result .danger{flex-basis:100%;background:var(--red);color:#fff;border-radius:12px;padding:.4em .9em;font-size:1em}
details.q{background:#fff;border:2px solid #e6dcc3;border-radius:14px;padding:.4em 1em;margin-bottom:.5em}
summary{cursor:pointer}
.qr svg{display:block;background:#fff;border-radius:18px}
.mono{font-family:Consolas,monospace}
`;

const script = `
${checker}
document.querySelectorAll('.tester').forEach((box) => {
  const area = box.querySelector('textarea'), out = box.querySelector('.result');
  area.addEventListener('input', () => {
    const { found, dangers } = checkPrompt(area.value);
    out.innerHTML = area.value.trim()
      ? (dangers.length ? '<span class="danger">حبس! فالنص ديالك ' + dangers.join('، ') + '. مسحو قبل ما تصيفطو.</span>' : '') +
        found.map(([n, ok]) => '<span class="' + (ok ? 'yes' : 'no') + '">' + (ok ? '✓ ' : '✗ ') + n + '</span>').join('')
      : '';
  });
});
document.querySelectorAll('.copy').forEach((b) => b.addEventListener('click', async () => {
  await navigator.clipboard.writeText(b.dataset.copy);
  const label = b.textContent; b.textContent = 'تنسخ ✓'; setTimeout(() => (b.textContent = label), 2000);
}));
`;

const head = (title) => `<!doctype html>
<html lang="ar-MA" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<meta property="og:title" content="${title}"><meta property="og:image" content="${SITE}/og/ia-entreprises.png"><meta name="twitter:card" content="summary_large_image">`;

const deck = `${head('ورشة: مشاكل المقاولة الصغيرة وكيفاش نحلوها')}
<style>${base}
html,body{height:100%;overflow:hidden;background:#0b2242}
#stage{position:absolute;left:50%;top:50%;width:1920px;height:1080px;overflow:hidden;font-size:34px;line-height:1.5;background:var(--bg)}
#stage::after{content:"";position:absolute;left:0;right:0;bottom:0;height:40px;background:${zellige} center/40px}
section{position:absolute;inset:0;padding:40px 110px 130px;display:none;flex-direction:column;gap:20px}
section.on{display:flex;animation:in .5s ease-out}
@keyframes in{from{opacity:0}}
h1{font-size:92px;line-height:1.3}h2{font-size:60px;line-height:1.35;color:var(--c,var(--blue))}h3{font-size:36px;color:var(--c,var(--blue))}
.big{font-size:42px;line-height:1.55}
.tag{align-self:flex-start;font-size:28px;font-weight:700;padding:0 26px;border-radius:99px;background:var(--c,var(--green));color:#fff}
section.sec{align-items:center;justify-content:flex-end;padding-bottom:40px;text-align:center;background:${zellige} center/120px}
.arch{width:1240px;height:1000px;background:var(--c,#0b2242);color:#fff;border:14px solid var(--saffron);border-bottom:0;border-radius:620px 620px 0 0;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:30px;padding:120px 100px 40px}
section.alert{justify-content:center;background:var(--red);color:#fff;border:24px solid #ffd23f}
section.alert .tag{background:#ffd23f;color:#3a1200;font-size:44px}
section.alert h1{font-size:108px}section.alert .big{font-size:52px}
.row{display:flex;gap:30px}.row>*{flex:1}.col{display:flex;flex-direction:column;gap:18px}
.row.wide>:first-child{flex:.55}
.pain{font-size:44px;background:#fff;border-right:14px solid var(--c);border-radius:12px;padding:14px 30px}
.steps{margin:0;padding-right:60px;font-size:40px;line-height:1.9}
.steps li::marker{color:var(--c);font-weight:800}
section .card .prompt{font-size:40px}
section .row.wide .card .prompt{font-size:32px}
.actions{display:flex;gap:20px}
.back{background:#efe4c4;color:var(--ink);padding:.3em 1.4em}
.limit{background:#fbe9e7;border-right:14px solid var(--red);border-radius:12px;padding:12px 30px}
.map{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}
.map>div{display:flex;flex-direction:column;gap:10px}
.map h3{background:var(--c);color:#fff;text-align:center;border-radius:200px 200px 0 0;padding:26px 8px 6px;font-size:30px}
.map button{background:#fff;border:2px solid var(--c);border-radius:12px;font-size:21px;line-height:1.35;padding:10px;color:var(--ink)}
.map button:hover,.map button:focus-visible{background:var(--c);color:#fff}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.facts p{background:#fff;border:2px solid #e6dcc3;border-radius:22px;padding:18px 34px}.facts b{display:block;font-size:66px;color:var(--red);line-height:1.4}
.src{font-size:22px}.src a{color:var(--mut)}
table{border-collapse:collapse;width:100%;background:#fff;font-size:30px}
td{padding:13px 18px;border-bottom:1px solid #e6dcc3}
i{font-style:normal;display:grid;place-items:center;width:50px;height:50px;background:var(--green);color:#fff;font-weight:800;border-radius:50%}
.miss{background:#fbe9e7;border-right:12px solid var(--red);border-radius:12px;padding:10px 22px}
.demand{font-size:40px}
.quiz details{font-size:30px}
.tester textarea{height:210px}
.timer{align-self:flex-start;background:var(--saffron);color:#2b1700;font-weight:800;font-size:44px;padding:0 44px}
.timer.done{background:var(--red);color:#fff}
.qr svg{width:520px;height:520px}.qr{flex:none!important}.qr.small svg{width:380px;height:380px}
.mono{font-size:30px}
.r{visibility:hidden}.r.shown{visibility:visible}
#bar{position:absolute;z-index:1;left:110px;right:110px;bottom:52px;display:flex;align-items:center;gap:18px;font-size:20px;color:var(--mut)}
#progress{flex:1;height:6px;border-radius:9px;background:rgba(127,127,127,.25);overflow:hidden}#progress div{height:100%;background:var(--saffron)}
#bar button{width:50px;height:50px;background:#fff;color:var(--ink);box-shadow:0 8px 20px -10px #0007}
section.sec.on~#bar{color:#fff}
#note{display:none;position:absolute;left:110px;right:110px;bottom:120px;background:#fffbea;color:#222;border-radius:18px;padding:22px 30px;font-size:30px;box-shadow:0 20px 60px #0006;z-index:2}
@media print{@page{size:1920px 1080px;margin:0}html,body{height:auto;overflow:visible}#stage{position:static;transform:none!important;width:1920px;height:auto;overflow:visible}#stage::after{display:none}section{display:flex!important;position:relative;width:1920px;height:1080px;break-after:page;print-color-adjust:exact;-webkit-print-color-adjust:exact}.r{visibility:visible}#bar,#note{display:none}}
</style></head><body>
<div id="stage">
${slides.map((x) => `<section class="${x.kind}" id="${x.id || ''}" style="${x.color ? `--c:${x.color}` : ''}" data-min="${x.min}" data-note="${esc(x.note)}">${x.html}</section>`).join('\n')}
<div id="note"></div>
<div id="bar"><span id="info"></span><div id="progress"><div></div></div><button id="notes" title="Notes (N)">N</button><button id="full" title="Plein écran (F)">⛶</button><button id="prev" aria-label="لي فات">›</button><button id="next" aria-label="لي جاي">‹</button></div>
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
  document.activeElement.blur();
  if (i > 0 && !start) start = Date.now();
  tick();
}
function tick() {
  const planned = all.slice(0, i + 1).reduce((t, e) => t + +e.dataset.min, 0);
  const elapsed = start ? Math.floor((Date.now() - start) / 60000) : 0;
  $('info').textContent = (i + 1) + ' / ' + all.length + ' | دازت ' + elapsed + ' من ' + planned + ' دقيقة';
  $('progress').firstChild.style.width = ((i + 1) / all.length) * 100 + '%';
  note.textContent = all[i].dataset.note;
}
function next() { const hidden = all[i].querySelector('.r:not(.shown)'); hidden ? hidden.classList.add('shown') : show(i + 1); }
function fit() { stage.style.transform = 'translate(-50%,-50%) scale(' + Math.min(innerWidth / 1920, innerHeight / 1080) + ')'; }
const notes = () => (note.style.display = note.style.display === 'block' ? 'none' : 'block');
const full = () => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen());
addEventListener('keydown', (e) => {
  if (e.target.tagName === 'TEXTAREA') return;
  if (['ArrowRight', 'ArrowDown', 'PageDown', ' '].includes(e.key)) { e.preventDefault(); next(); }
  else if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(e.key)) show(i - 1);
  else if (e.key.toLowerCase() === 'n') notes();
  else if (e.key.toLowerCase() === 'f') full();
});
document.querySelectorAll('.go').forEach((b) => (b.onclick = () => show(all.findIndex((e) => e.id === b.dataset.go))));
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

const page = `${head('تمارين وحلول لمالين المقاولات الصغيرة')}
<style>${base}
body{font-size:17px;line-height:1.7}
main{max-width:720px;margin:auto;padding:20px 16px 60px;display:flex;flex-direction:column;gap:16px}
header{background:var(--blue);color:#fff;border:6px solid var(--saffron);border-bottom:0;border-radius:200px 200px 0 0;padding:64px 22px 22px;text-align:center}
h1{font-size:30px}h2{font-size:24px;margin-top:22px;color:var(--c,var(--blue))}h3{font-size:19px}
.alert{background:var(--red);color:#fff;border:6px solid #ffd23f;border-radius:18px;padding:18px;font-weight:800;font-size:19px}
.tester textarea{height:140px}
details.p{background:#fff;border:2px solid #e6dcc3;border-right:8px solid var(--c);border-radius:14px;padding:10px 14px}
details.p summary{font-weight:700}
</style></head><body><main>
<header><h1>مشاكل الحانوت وكيفاش نحلوها</h1><p>التمارين والحلول فالتيليفون ديالك</p></header>
<div class="alert">ما تكتبش سمية الكليان ولا التيليفون ولا لاكارط ولا الحساب البنكي.</div>
<h2>جرب الطلب ديالك</h2>
<p>هاد الفحص كيقلب على شي كلمات فالتيليفون ديالك. ما كيتصيفط والو. غير كيعاونك.</p>
${tester('كتب الطلب ديالك هنا')}
<h2>ختار المشكل ديالك</h2>
${families.map((f) => `<h2 style="--c:${f.color}">${f.name}</h2>${problems.filter((p) => p.family === f).map((p) => `<details class="p" style="--c:${f.color}"><summary>${p.title}</summary><p class="mut">${p.pain}</p><ol>${p.steps.map((x) => `<li>${x}</li>`).join('')}</ol><p class="demand">${esc(p.prompt)}</p>${copy(p.prompt)}<p class="ko"><b>رد البال:</b> ${p.limit}</p><p><b>مثال:</b> ${p.ex}</p><p class="demand"><bdi>${esc(p.answer)}</bdi></p><p><b>صححو:</b> ${p.fix}</p><p><b>زيد قول ليه:</b> ${p.follow}</p></details>`).join('')}`).join('')}
<h2>تمارين</h2>
${exercises.map((c) => card(`<h3>${c.title}</h3><p>${c.story}</p><p class="demand">${c.bad}</p><p><b>كتب طلب حسن منو:</b></p>${tester('الطلب ديالك')}<details><summary>شوف التصحيح</summary><p class="ko"><b>كان ناقص:</b></p>${list(c.missing)}<p class="prompt">${esc(c.good)}</p>${copy(c.good)}</details>`)).join('')}
<h2>مزيان، ضعيف ولا خطير؟</h2>
${quizCards()}
<p><a href="/ia-entreprises/kitab.pdf">حمل الكتيب للطبع (PDF)</a></p>
<p><a href="/ia-entreprises/">الدليل الكامل بالعربية</a></p>
</main><script>${script}</script></body></html>
`;

const sheet = (title, hint, cols, rows = 16) =>
  `<section class="sheet"><h2>${title}</h2><p>${hint}</p><table><tr>${cols.map((c) => `<th>${c}</th>`).join('')}</tr>${`<tr>${'<td></td>'.repeat(cols.length)}</tr>`.repeat(rows)}</table></section>`;

const booklet = `${head('الكتيب: مشاكل الحانوت وكيفاش نحلوها')}
<style>${base}
@page{size:A4;margin:14mm 13mm}
body{background:#fff;font-size:11.5pt;line-height:1.55;print-color-adjust:exact;-webkit-print-color-adjust:exact}
h1{font-size:30pt}h2{font-size:17pt;color:var(--c,var(--blue));border-bottom:3px solid var(--c,var(--saffron));margin-bottom:8px}h3{font-size:12.5pt}
.cover{height:262mm;display:flex;flex-direction:column;justify-content:center;gap:18px;text-align:center;background:var(--blue);color:#fff;border:8px solid var(--saffron);border-radius:95mm 95mm 0 0;padding:20mm;break-after:page}
.cover .qr svg{width:45mm;height:45mm;margin:auto}
.alert{background:var(--red);color:#fff;border:5px solid #ffd23f;border-radius:10px;padding:10px 16px;font-weight:800;margin:10px 0}
.problem{break-inside:avoid;border:1px solid #d8ccab;border-right:6px solid var(--c);border-radius:8px;padding:8px 12px;margin-bottom:10px}
.problem h3{color:var(--c)}
ol{margin:4px 0;padding-right:20px}
.sheet{break-before:page}
table{width:100%;border-collapse:collapse}th,td{border:1px solid #777;padding:4px 6px;height:12mm}th{background:#f3ead2;height:auto}
</style></head><body>
<div class="cover"><h1>مشاكل الحانوت<br>وكيفاش نحلوها</h1><p>كتيب عملي لمالين المقاولات الصغيرة، بالدارجة</p><div class="qr">${qr}</div>${url}<p>إيهاب عبد الباسط أنكي</p></div>
<h2>كيفاش تسول الذكاء الاصطناعي</h2>
<ol>${blocks.map(([n, what, ex]) => `<li><b>${n}:</b> ${what} <span class="mut">${ex}</span></li>`).join('')}</ol>
<div class="alert">ما تكتبش سمية الكليان ولا التيليفون ولا لاكارط ولا الحساب البنكي. وراجع أي رقم ولا قانون قبل ما تستعملو.</div>
<p class="mut">الأمثلة والأجوبة هنا مكتوبين للتعليم. هاد الكتيب ما كيعوضش المحاسب ولا المحامي.</p>
${families.map((f) => `<h2 style="--c:${f.color}">${f.name}</h2>${problems.filter((p) => p.family === f).map((p) => `<div class="problem" style="--c:${f.color}"><h3>${p.title}</h3><p class="mut">${p.pain}</p><ol>${p.steps.map((x) => `<li>${x}</li>`).join('')}</ol><p class="demand">${esc(p.prompt)}</p><p><b>مثال:</b> ${p.ex}</p><p><b>جواب:</b> <bdi>${esc(p.answer)}</bdi></p><p><b>صححو:</b> ${p.fix} <b>زيد قول ليه:</b> ${p.follow}</p><p class="ko"><b>رد البال:</b> ${p.limit}</p></div>`).join('')}`).join('')}
${sheet('الكارني', 'بلا ما تصور هاد الورقة وتصيفطها لشي تطبيق.', ['الكليان', 'التاريخ', 'المبلغ', 'تخلص', 'الباقي'])}
${sheet('الصندوق', 'كل نهار: شنو دخل وشنو خرج.', ['النهار', 'داخل', 'خارج', 'علاش', 'الباقي'])}
${sheet('السلعة', 'إلا وصلات لأقل كمية، كوموندي.', ['السلعة', 'أقل كمية', 'دابا', 'المورد', 'نكوموندي'])}
${sheet('الطلبيات', 'كل طلبية فسطر.', ['شكون', 'شنو', 'إمتى', 'التسبيق', 'تسلمات'])}
${sheet('حساب الثمن', 'السلعة + المصاريف + خدمتك + الربح.', ['المنتوج', 'السلعة', 'المصاريف', 'الخدمة', 'الربح', 'الثمن'], 12)}
${sheet('خطتي', 'مشكل واحد كل سيمانة.', ['المشكل', 'أول خطوة', 'إمتى', 'النتيجة'], 8)}
</body></html>
`;

for (const [dir, html] of [['presentation', deck], ['exercices', page], ['kitab', booklet]]) {
  mkdirSync(`public/ia-entreprises/${dir}`, { recursive: true });
  writeFileSync(`public/ia-entreprises/${dir}/index.html`, html);
}
writeFileSync('public/ia-entreprises/qr-exercices.svg', qr);
console.log(slides.length, 'slides,', total, 'minutes');
