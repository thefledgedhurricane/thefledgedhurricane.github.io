// Workshop "bien demander à l'IA": slide deck and participants' exercise page, both standalone.
// Run: node scripts/make_deck.mjs
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import QRCode from 'qrcode';

const SITE = 'https://thefledgedhurricane.github.io';
const EXERCISES = `${SITE}/ia-entreprises/jarreb/`;
// 30-minute talk: one slide per family. Every use case is listed with what to ask the AI;
// one of them (MODELS) is worked through beside the list. Full prompts: phone page and guide.
const TITLE = 'منهجية وطرق استخدام وتوظيف الذكاء الاصطناعي في المقاولة';
const SUBTITLE = 'نماذج عملية';
const SPEAKER = 'ايهاب عبد الباسط عناقي';
const SPEAKER_ROLE = 'أستاذ محاضر متخصص في الذكاء الاصطناعي بجامعة محمد الأول بوجدة';
const MODELS = ['p0-2', 'p1-0', 'p2-0', 'p3-7', 'p4-0', 'p5-0', 'p6-3'];
const ASKS = [
  ['3 رسائل تذكير مهذبة', 'رسالة حول فاتورة حل أجلها', 'حساب التكلفة والثمن المناسب', 'جدول المصاريف أسبوعا بأسبوع', 'ملف من صفحة واحدة', 'أسئلة ووثائق للمحامي', 'اتفاق بسيط يراجعه مختص'],
  ['جدول الرصيد لأربعة أسابيع', 'رقم المبيعات الذي يجنب الخسارة', 'الربح الصافي وطريقة توزيعه', 'مقارنة محلين في جدول', '3 طرق لبلوغ العتبة', 'مدة الاسترجاع والمخاطر'],
  ['5 أفكار لاستقطاب الزبناء', 'أجوبة على «الثمن مرتفع»', 'أجوبة جاهزة وجدول للطلبيات', 'جواب علني هادئ', 'برنامج منشورات لشهر', 'الربح الحقيقي بعد المرجوعات'],
  ['ترحيب، غياب، أجوبة سريعة', 'برنامج أسبوعين من المنشورات', 'عنوان ووصف صادق للمنتوج', '3 صيغ لمنشور محلي', 'الجمهور والنص وقياس الربح', '10 أفكار من 20 ثانية', 'خطة بث دقيقة بدقيقة', 'ما ينجح وما أوقفه'],
  ['الحد الأدنى لكل سلعة', 'مقارنة عروض الموردين', 'برنامج الطلبيات إلى يوم العيد'],
  ['ورقة تعليمات لعامل جديد', 'ما أقوم به، ما أفوضه، ما أحذفه', 'أسئلة الاتفاق بين الشركاء'],
  ['شرح مبسط وأسئلة للمحاسب', 'طلب إداري بالعربية الفصحى', '5 أفكار دون تخفيض الثمن', 'كشف علامات الاحتيال'],
];
const { blocks, exercises, quiz, families } = JSON.parse(readFileSync('content/atelier.json', 'utf8'));
const checker = readFileSync('scripts/atelier_check.js', 'utf8');
const qr = await QRCode.toString(EXERCISES, { type: 'svg', margin: 2, color: { dark: '#0d1f1d', light: '#ffffff' } });

// Deterministic network drawing for the blue panels.
const net = (w, h, seed) => {
  let r = seed;
  const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
  const pts = [];
  for (let y = 0; y <= h; y += 150) for (let x = 0; x <= w; x += 160) pts.push([Math.round(x + rnd() * 110 - 55), Math.round(y + rnd() * 100 - 50)]);
  const lines = pts.flatMap((a, i) => pts.slice(i + 1).filter((b) => Math.hypot(a[0] - b[0], a[1] - b[1]) < 205 && rnd() > 0.25).map((b) => `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}"/>`));
  const dots = pts.map(([x, y], i) => `<circle cx="${x}" cy="${y}" r="${i % 7 === 0 ? 7 : 3.5}"${i % 7 === 0 ? ` class="pulse" style="animation-delay:-${(i % 5) * 0.8}s"` : ''}/>`);
  return `<svg class="net" viewBox="0 0 ${w} ${h}" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><g>${lines.join('')}${dots.join('')}</g></svg>`;
};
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
    .map(([q, verdict, why]) => `<details class="q"><summary>«${esc(q)}»</summary><p><b class="${verdict === 'جيد' ? 'ok' : 'ko'}">${verdict}.</b> ${why}</p></details>`)
    .join('');

const head2 = (title, label) => `<header class="s-head"><h2>${title}</h2>${tag(label)}</header>`;
const s = (min, label, title, body, note, extra = {}) => ({ min, kind: '', html: `${head2(title, label)}<div class="body">${body}</div>`, note, ...extra });
const problems = families.flatMap((f, fi) => f.problems.map((p, pi) => ({ ...p, family: f, id: `p${fi}-${pi}` })));
const words = (f) => (f.words ? `<table class="words">${f.words.map(([fr, ar]) => `<tr><td><bdi>${fr}</bdi></td><td>${ar}</td></tr>`).join('')}</table>` : '');
// Short case name: what comes before the colon, except for TikTok, where the colon tells two cases apart.
const caseName = (p) => (p.title.startsWith('تيك توك') ? p.title : p.title.split(':')[0]);
const axisSlides = families.map((f, fi) => {
  const cases = problems.filter((p) => p.family === f);
  const m = cases.find((p) => p.id === MODELS[fi]);
  if (!m || cases.length !== ASKS[fi].length) throw new Error(`MODELS / ASKS out of step with atelier.json: ${f.name}`);
  return s(2, `المحور ${fi + 1} / ${families.length}`, f.name, `<div class="axis"><table><tr><th>الحالة</th><th>ماذا نطلب من الذكاء الاصطناعي</th></tr>${cases.map((p, k) => `<tr${p === m ? ' class="pick"' : ''}><td><b>${caseName(p)}</b></td><td>${ASKS[fi][k]}</td></tr>`).join('')}</table><div class="col r"><h3>نموذج: ${caseName(m)}</h3><p class="pain">${esc(m.ex)}</p>${card(`<p><bdi>${esc(m.answer)}</bdi></p>`)}<p class="limit"><b>للمراجعة:</b> ${m.fix}</p></div></div>`, 'اذكر الحالات بسرعة، ثم اشرح النموذج.', { id: `axis-${fi}`, color: f.color, start: true });
});

const complaint = exercises[0];
const table = (rows, headers) => `<table>${headers ? `<tr>${headers.map((h) => `<th>${h}</th>`).join('')}</tr>` : ''}${rows.map(([a, ...rest]) => `<tr class="r"><td><b>${a}</b></td>${rest.map((x) => `<td>${x}</td>`).join('')}</tr>`).join('')}</table>`;

const slides = [
  { min: 0.5, kind: 'cover', html: `<div class="left">${net(1920, 1000, 7)}<h1>${TITLE}</h1><p>${SUBTITLE}</p><p class="by"><b>${SPEAKER}</b>${SPEAKER_ROLE}</p></div>`, note: 'الترحيب بالحضور ثم التقديم.' },
  s(1, 'المحاور', 'محاور العرض', `<div class="agenda"><button class="go" data-go="method"><b>المنهجية</b>اختيار المهمة، كتابة الطلب، ومراجعة الجواب</button><button class="go" data-go="uses"><b>طرق الاستخدام</b>الكتابة، الشرح، الحساب، التنظيم، التحليل</button></div><h3>نماذج عملية: ${families.length} محاور و${problems.length} حالة</h3><div class="axes">${families.map((f, i) => `<button class="go" data-go="axis-${i}" style="--c:${f.color}"><b>${f.name}</b>${f.line}</button>`).join('')}</div>`, 'اضغط على المحور للانتقال إليه.'),

  s(1.5, 'المنهجية', 'اختر المهمة المناسبة أولا', `<ol class="how">${['تتكرر كثيرا', 'تعتمد على الكتابة أو القراءة', 'يمكن تصحيح الخطأ فيها قبل أن يصل إلى الزبون', 'لا تحتاج إلى معطيات شخصية'].map((x) => `<li class="r">${x}</li>`).join('')}</ol><div class="row"><p class="fit r"><b>بداية جيدة:</b> الرد على الأسئلة المتكررة للزبناء</p><p class="limit r"><b>بداية سيئة:</b> حساب أجور العمال</p></div>`, 'اطلب من الحضور مثالا لمهمة تتكرر كل أسبوع.', { id: 'method', start: true }),
  s(3, 'المنهجية', 'سبعة عناصر للطلب الجيد', `<table>${blocks.map(([n, what, ex], i) => `<tr class="r"><td><i>${i + 1}</i></td><td><b>${n}</b></td><td>${what}</td><td class="mut">${ex}</td></tr>`).join('')}</table>`, 'سطرا بسطر.'),
  s(2.5, 'المنهجية', `مثال: ${complaint.title}`, `<p class="pain">${complaint.story}</p><div class="row wide"><div class="col"><h3>طلب ضعيف</h3><p class="demand">${complaint.bad}</p>${complaint.missing.map((m) => `<p class="miss r">${m}</p>`).join('')}</div><div class="col"><h3>طلب أفضل</h3>${card(`<p class="prompt">${esc(complaint.good)}</p>`, 'r')}${copy(complaint.good)}</div></div>`, 'بين ما ينقص في الطلب الضعيف، ثم اقرأ الطلب المحسن.'),
  { min: 1.5, kind: 'alert', html: `${head2('قاعدتان قبل كل استعمال', 'تنبيه')}<div class="row rules"><div class="warn"><h3>لا تكتبوا معطيات الأشخاص</h3><p>لا اسم الزبون، ولا الهاتف، ولا البطاقة الوطنية، ولا الحساب البنكي، ولا كلمة السر.</p></div><div class="warn"><h3>الذكاء الاصطناعي قد يخترع</h3><p>قد يعطي ثمنا أو قانونا أو تاريخا خاطئا بكل ثقة. راجعوا قبل الإرسال أو التوقيع.</p></div></div>`, note: 'القانون 09-08 يحمي المعطيات الشخصية.' },

  s(1.5, 'طرق الاستخدام', 'خمسة استعمالات داخل المقاولة', table([
    ['الكتابة', 'رسائل الزبناء، المنشورات، الطلبات الإدارية', 'جواب مهذب على شكاية'],
    ['الشرح', 'تبسيط وثيقة أو إشعار', 'أسئلة أطرحها على المحاسب'],
    ['الحساب', 'التكلفة، الثمن، المخزون', 'الحد الأدنى لكل سلعة'],
    ['التنظيم', 'جداول، لوائح، أوراق تعليمات', 'ورقة عمل لعامل جديد'],
    ['التحليل', 'مقارنة أرقام الشهر', 'أي قناة تجلب الطلبيات؟'],
  ], ['الاستعمال', 'المجال', 'مثال']), 'اسأل: أي استعمال ينفعك هذا الأسبوع؟', { kind: 'grid', id: 'uses', start: true }),

  ...axisSlides,

  s(1.5, 'التطبيق', 'خطة ثلاثين يوما', table([
    ['1', 'اختر مهمة واحدة، واحسب الوقت الذي تأخذه اليوم', 'كتبت المهمة ووقتها'],
    ['2', 'جرب ربع ساعة كل يوم، دون أسماء', 'ثلاثة طلبات تعطي جوابا جيدا'],
    ['3', 'اكتب قواعدك: من يستعمل، من يراجع، ما الممنوع', 'ورقة واحدة يعرفها كل العاملين'],
    ['4', 'قارن الوقت والأخطاء والتكلفة', 'قررت: أستمر، أو أعدل، أو أتوقف'],
  ], ['الأسبوع', 'ماذا تفعل', 'كيف تعرف أنك نجحت']), 'مهمة واحدة فقط في الشهر الأول.', { kind: 'grid', start: true }),
  { min: 3, kind: 'sec', start: true, html: `${net(1720, 852, 29)}<h1>شكرا على حسن إصغائكم</h1><p class="big">الأسئلة والنقاش · كل المواضيع والطلبات الجاهزة على الهاتف</p><div class="qr small">${qr}</div>${url}`, note: 'اترك الرمز ظاهرا.' },
];

const total = slides.reduce((t, x) => t + x.min, 0);

const base = `
@font-face{font-family:'Readex Pro';font-weight:200 700;font-display:swap;src:url(../../fonts/readex/arabic.woff2) format('woff2');unicode-range:U+0600-06FF,U+0750-077F,U+0870-08FF,U+200C-200E,U+2010-2011,U+FB50-FDFF,U+FE70-FEFF}
@font-face{font-family:'Readex Pro';font-weight:200 700;font-display:swap;src:url(../../fonts/readex/latin-ext.woff2) format('woff2');unicode-range:U+0100-02AF,U+1E00-1EFF,U+20A0-20C4}
@font-face{font-family:'Readex Pro';font-weight:200 700;font-display:swap;src:url(../../fonts/readex/latin.woff2) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+2000-200B,U+2012-206F,U+20AC,U+2122,U+2191,U+2193,U+2212}
:root{--ink:#1A2433;--ink-2:#44505F;--mut:#5B6877;--line:#D9DEE5;--line-2:#E8ECF1;--canvas:#EEF1F6;--surface:#fff;--btn:#E4E8EE;
--blue:#0866FF;--blue-d:#0553D1;--blue-t:#E6EFFF;--green:#137C3A;--green-t:#E2F5E9;--amber:#8A5200;--amber-t:#FFF0CC;--amber-f:#F7B928;--red:#C4202B;--red-t:#FDE6E7;
--shadow:0 1px 2px rgba(22,40,70,.12),0 8px 24px rgba(22,40,70,.08)}
*{box-sizing:border-box}
body{margin:0;font-family:'Readex Pro',"Segoe UI",system-ui,Tahoma,sans-serif;color:var(--ink);background:var(--canvas);-webkit-font-smoothing:antialiased}
h1,h2,h3,p{margin:0}
:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.card{background:var(--surface);border-radius:18px;padding:.8em 1.1em;box-shadow:var(--shadow)}
.ok{color:var(--green)}.ko{color:var(--red)}.mut{color:var(--mut)}
.demand{background:var(--amber-t);border-radius:14px;padding:.6em 1em;margin:.5em 0}
.prompt{line-height:1.7}
button{font:inherit;cursor:pointer;border:0;border-radius:999px}
.copy{background:var(--blue);color:#fff;padding:.35em 1.4em;align-self:flex-start;font-weight:700}
.copy:hover{background:var(--blue-d)}
textarea{width:100%;font:inherit;border:2px solid var(--line);border-radius:14px;padding:.6em .9em;background:#fff;color:var(--ink);resize:none}
.result{display:flex;flex-wrap:wrap;gap:.4em;margin-top:.5em}
.result span{border-radius:999px;padding:0 .8em;font-weight:700;font-size:.85em}
.result .yes{background:var(--green-t);color:var(--green)}.result .no{background:var(--red-t);color:var(--red)}
.result .danger{flex-basis:100%;background:var(--red);color:#fff;border-radius:12px;padding:.4em .9em;font-size:1em}
details.q{background:#fff;border:1px solid var(--line);border-radius:14px;padding:.4em 1em;margin-bottom:.5em}
summary{cursor:pointer}
.words td{padding:.25em .6em;border-bottom:1px solid var(--line);height:auto;border-inline:0;border-top:0}.words bdi{font-weight:700}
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
      ? (dangers.length ? '<span class="danger">توقف! في النص: ' + dangers.join('، ') + '. احذفه قبل الإرسال.</span>' : '') +
        found.map(([n, ok]) => '<span class="' + (ok ? 'yes' : 'no') + '">' + (ok ? '✓ ' : '✗ ') + n + '</span>').join('')
      : '';
  });
});
document.querySelectorAll('.copy').forEach((b) => b.addEventListener('click', async () => {
  await navigator.clipboard.writeText(b.dataset.copy);
  const label = b.textContent; b.textContent = 'تم النسخ ✓'; setTimeout(() => (b.textContent = label), 2000);
}));
`;

const head = (title) => `<!doctype html>
<html lang="ar-MA" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<meta property="og:title" content="${title}"><meta property="og:image" content="${SITE}/og/ia-entreprises.png"><meta name="twitter:card" content="summary_large_image">`;

const secs = slides.flatMap((x, k) => (x.start ? [k] : []));
const foot = (k) => {
  const cur = secs.filter((n) => n <= k).length - 1;
  return `<footer><span>${TITLE} · ${SPEAKER}</span><span class="seg">${secs.map((_, j) => `<i class="${j < cur ? 'past' : j === cur ? 'cur' : ''}"></i>`).join('')}<b dir="ltr">${k + 1} / ${slides.length}</b></span></footer>`;
};

const deck = `${head(`${TITLE}: ${SUBTITLE}`)}
<style>${base}
html,body{height:100%;overflow:hidden}
#stage{position:absolute;left:50%;top:50%;width:1920px;height:1080px;overflow:hidden;font-size:32px;line-height:1.45;background:var(--canvas)}
#top{position:absolute;top:0;left:0;right:0;height:82px;background:#fff;box-shadow:0 1px 2px rgba(22,40,70,.14);display:flex;align-items:center;gap:18px;padding:0 30px;z-index:1}
#top .mark{width:54px;height:54px;border-radius:50%;background:var(--blue);color:#fff;display:grid;place-items:center;font-weight:800;font-size:20px}
#top b{font-size:25px}#top small{display:block;color:var(--mut);font-size:18px;font-weight:500}
section{position:absolute;top:112px;left:100px;right:100px;height:852px;background:#fff;box-shadow:var(--shadow);border-radius:8px;padding:44px 72px 76px;display:none;flex-direction:column;gap:20px;overflow:hidden}
section.on{display:flex;animation:in .22s ease-out}
@keyframes in{from{opacity:0;transform:translateY(8px)}}
.s-head{display:flex;align-items:flex-start;justify-content:space-between;gap:24px}
h2{font-size:54px;line-height:1.3;font-weight:800}h3{font-size:32px;font-weight:800;color:var(--c,var(--blue))}
.tag{flex:none;margin-top:14px;font-size:23px;font-weight:700;padding:2px 22px;border-radius:999px;background:var(--blue-t);color:var(--c,var(--blue))}
.body{display:flex;flex-direction:column;gap:18px;min-height:0}
.big{font-size:38px;line-height:1.55}
footer{position:absolute;left:72px;right:72px;bottom:20px;display:flex;justify-content:space-between;align-items:center;font-size:18px;font-weight:600;color:var(--mut)}
.seg{display:flex;align-items:center;gap:5px}.seg i{width:20px;height:8px;border-radius:4px;background:var(--line)}.seg i.past{background:#9DB8E8}.seg i.cur{width:34px;background:var(--blue)}.seg b{margin-inline-start:14px;color:var(--ink-2)}
section.cover{padding:0;flex-direction:row;gap:0}
.cover .left{flex:0 0 1040px;background:var(--blue);color:#fff;padding:80px;display:flex;flex-direction:column;justify-content:flex-end;gap:28px}
.cover h1{font-size:76px;line-height:1.35;font-weight:800}.cover .left p{font-size:34px;color:#D3E3FF}
.cover .right{flex:1;padding:80px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;gap:16px}
.chip{background:var(--blue-t);color:var(--blue-d);border-radius:999px;padding:4px 24px;font-weight:700;font-size:28px}
.who{margin-top:56px;font-size:36px;font-weight:800}
section.sec{background:var(--blue);color:#fff;justify-content:flex-end;padding:70px 90px 110px;gap:22px}
section.sec h1{font-size:80px;line-height:1.3;font-weight:800}section.sec .big{color:#D3E3FF}
.parts{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:auto}.parts span{padding:4px 22px;border-radius:999px;background:rgba(255,255,255,.16);font-size:23px;font-weight:700}.parts span.on{background:#fff;color:var(--blue-d)}
section.sec footer{color:#C3D8FF}section.sec .seg b{color:#fff}section.sec .seg i{background:rgba(255,255,255,.28)}section.sec .seg i.past{background:rgba(255,255,255,.6)}section.sec .seg i.cur{background:#fff}
.warn{flex:1;background:var(--red-t);border:3px solid var(--red);border-radius:22px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:36px;text-align:center;padding:40px 110px}
.warn .ico{width:150px;height:150px;border-radius:50%;background:var(--red);color:#fff;display:grid;place-items:center;font-size:96px;font-weight:800;line-height:1}
.warn p{font-size:50px;line-height:1.6;font-weight:700}
section.alert h2{color:var(--red)}section.alert .tag{background:var(--red);color:#fff;font-size:28px}
.row{display:flex;gap:30px}.row>*{flex:1}.col{display:flex;flex-direction:column;gap:16px}
.row.wide>:first-child{flex:.55}
.pain{font-size:36px;background:var(--canvas);border-radius:16px;padding:16px 30px}
.how{margin:0;padding-right:44px;font-size:33px;line-height:1.55;display:flex;flex-direction:column;gap:10px}.how li::marker{color:var(--c);font-weight:800}
.steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:30px}
.steps li{position:relative;padding-top:80px}
.steps li::before{content:"";position:absolute;top:28px;right:70px;left:-22px;height:4px;background:var(--blue-t)}
.steps li:last-child::before{display:none}
.steps .no{position:absolute;top:0;right:0;width:60px;height:60px;border-radius:50%;background:var(--blue);color:#fff;font-weight:800;display:grid;place-items:center}
.steps p{font-size:32px;line-height:1.65}
.body .card{border:1px solid var(--line-2)}
.body .card .prompt{font-size:36px}
.body .row.wide .card .prompt{font-size:28px}
.actions{display:flex;gap:18px}
.back{background:var(--btn);color:var(--ink);padding:.35em 1.4em;font-weight:700}
.limit{background:var(--red-t);color:#7d0f18;border-radius:14px;padding:12px 30px}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:22px}
.facts p{background:var(--canvas);border-radius:18px;padding:18px 34px}.facts b{display:block;font-size:60px;color:var(--blue);line-height:1.35}
.src{font-size:20px}.src a{color:var(--mut)}
table{border-collapse:collapse;width:100%;font-size:27px}
td{padding:11px 18px;border-bottom:1px solid var(--line-2)}
i{font-style:normal}
td i{display:grid;place-items:center;width:44px;height:44px;background:var(--blue);color:#fff;font-weight:800;border-radius:50%}
.miss{background:var(--red-t);color:#7d0f18;border-radius:12px;padding:10px 22px}
.demand{font-size:34px}
.quiz details{font-size:26px}
.tester textarea{height:200px}
.timer{align-self:flex-start;background:var(--amber-f);color:#2b1700;font-weight:800;font-size:40px;padding:0 40px}
.timer.done{background:var(--red);color:#fff}
.qr svg{width:480px;height:480px}.qr{flex:none!important}.qr.small svg{width:340px;height:340px}
.mono{font-size:28px}
.r{visibility:hidden}.r.shown{visibility:visible}
#bar{position:absolute;left:50%;transform:translateX(-50%);bottom:22px;display:flex;align-items:center;gap:14px;background:#fff;box-shadow:var(--shadow);border-radius:999px;padding:10px 18px;font-size:20px;font-weight:700;color:var(--ink-2)}
#bar button{width:54px;height:54px;background:var(--btn);color:var(--ink)}
#info{min-width:330px;text-align:center}
#note{display:none;position:absolute;left:100px;right:100px;bottom:120px;background:var(--amber-t);border-radius:18px;padding:22px 30px;font-size:30px;box-shadow:0 20px 60px #0004;z-index:2}
@media print{@page{size:1920px 1080px;margin:0}html,body{height:auto;overflow:visible}#stage{position:static;transform:none!important;width:1920px;height:auto;overflow:visible;background:#fff}section{display:flex!important;position:relative;top:0;left:0;right:0;width:1920px;height:1080px;box-shadow:none;border-radius:0;break-after:page;print-color-adjust:exact;-webkit-print-color-adjust:exact}.r{visibility:visible}#top,#bar,#note{display:none}}
/* vivid */
.org{font-size:36px;font-weight:700;line-height:1.6;color:#0c2554;margin-top:24px}.when{font-size:29px;line-height:1.8;color:var(--ink-2)}.cover .who{margin-top:36px}
#stage{background:radial-gradient(900px 600px at 8% 100%,rgba(8,102,255,.16),transparent 70%),radial-gradient(800px 500px at 96% 6%,rgba(8,102,255,.13),transparent 70%),radial-gradient(rgba(8,102,255,.16) 1.6px,transparent 2px) 0 0/30px 30px,#EEF3FC}
#top{background:rgba(255,255,255,.92);border-bottom:4px solid transparent;border-image:linear-gradient(90deg,#0a3a99,#0866FF,#5aa2ff) 1}
#top .mark{background:linear-gradient(135deg,#3b8bff,#0553D1);box-shadow:0 6px 18px rgba(8,102,255,.45)}
section{border-radius:26px;box-shadow:0 2px 4px rgba(10,58,153,.08),0 30px 60px -24px rgba(10,58,153,.38)}
section.on{animation:none}
section:not(.sec):not(.cover)::before{content:"";position:absolute;top:0;bottom:0;right:0;width:14px;background:linear-gradient(180deg,#5aa2ff,#0866FF 45%,#0a3a99)}
section:not(.sec):not(.cover)::after{content:"";position:absolute;left:-120px;top:-120px;width:420px;height:420px;border-radius:50%;background:radial-gradient(rgba(8,102,255,.22) 2px,transparent 2.5px) 0 0/26px 26px;-webkit-mask:radial-gradient(closest-side,#000,transparent);mask:radial-gradient(closest-side,#000,transparent);pointer-events:none}
section>*{position:relative}section>footer{position:absolute}
h2{font-weight:700;color:#0c2554}.s-head h2::after{content:"";display:block;width:96px;height:7px;border-radius:9px;margin-top:6px;background:linear-gradient(270deg,#0866FF,#5aa2ff)}
.tag{background:linear-gradient(135deg,var(--c,#0866FF),#0a3a99);color:#fff;box-shadow:0 8px 20px -8px var(--c,#0866FF)}
.cover .left,section.sec{background:radial-gradient(700px 520px at 85% 8%,rgba(122,190,255,.55),transparent 65%),linear-gradient(140deg,#0866FF 0%,#0553D1 45%,#062a73 100%)}
.cover .left{position:relative;overflow:hidden}.cover .left>*:not(svg),section.sec>*:not(svg):not(footer){position:relative;z-index:1}
svg.net{position:absolute;inset:0;width:100%;height:100%;z-index:0;stroke:rgba(255,255,255,.2);stroke-width:1.4;fill:rgba(255,255,255,.6);-webkit-mask:linear-gradient(200deg,#000 25%,rgba(0,0,0,.2) 75%);mask:linear-gradient(200deg,#000 25%,rgba(0,0,0,.2) 75%)}
svg.net g{animation:drift 24s ease-in-out infinite alternate}
svg.net .pulse{fill:#bfe0ff;animation:pulse 4s ease-in-out infinite}
@keyframes drift{to{transform:translate(-28px,18px)}}
@keyframes pulse{50%{opacity:.25}}
.cover h1{text-shadow:0 10px 34px rgba(3,20,60,.35)}
.cover .right{background:radial-gradient(rgba(8,102,255,.17) 1.8px,transparent 2.2px) 0 0/28px 28px}
.chip{background:#fff;box-shadow:0 10px 26px -12px rgba(8,102,255,.6);border:1px solid #cfe0ff}
.who{color:#0c2554}
.cover .left{flex:1;justify-content:center;padding:120px}.cover h1{font-size:112px;line-height:1.4;max-width:1500px;text-wrap:balance}.cover .left p{font-size:46px}.cover .left p.by{margin-top:50px;font-size:34px;line-height:1.6;color:#D3E3FF}.cover .by b{display:block;font-size:48px;color:#fff}
.parts span{backdrop-filter:blur(6px);border:1px solid rgba(255,255,255,.22)}.parts span.on{box-shadow:0 10px 28px -8px rgba(0,0,0,.45)}
.pain{background:linear-gradient(270deg,#e2edff,#f7faff);border-right:10px solid var(--c,#0866FF)}
.steps .no{background:linear-gradient(135deg,#3b8bff,#0553D1);box-shadow:0 0 0 8px rgba(8,102,255,.14),0 10px 20px -8px #0553D1}
.steps li::before{background:linear-gradient(270deg,#9cc4ff,#dbe9ff)}
.steps p{background:#f5f9ff;border:1px solid #dbe8ff;border-radius:18px;padding:18px 22px;min-height:190px}
.how li{background:#f5f9ff;border:1px solid #dbe8ff;border-radius:14px;padding:6px 18px}
.body .card{background:linear-gradient(180deg,#fff,#f6f9ff);border:1px solid #d6e4ff;box-shadow:0 20px 40px -24px rgba(8,102,255,.55)}
.facts p{background:linear-gradient(160deg,#eef4ff,#fff);border:1px solid #d6e4ff;border-top:8px solid #0866FF;box-shadow:0 18px 34px -24px rgba(8,102,255,.6)}
.copy{background:linear-gradient(135deg,#2b80ff,#0553D1);box-shadow:0 12px 24px -12px #0553D1}
button{transition:transform .2s,box-shadow .2s,background .2s}button:active{transform:scale(.97)}
.seg i{transition:width .35s,background .35s}
#bar{border:1px solid #d6e4ff;box-shadow:0 16px 34px -18px rgba(10,58,153,.55)}
th{text-align:start;padding:8px 18px;font-size:25px;color:var(--blue-d);border-bottom:3px solid var(--blue-t)}
.axis{display:grid;grid-template-columns:1.4fr 1fr;gap:34px;align-items:start}.axis table{font-size:28px}.axis td{padding:15px 10px;line-height:1.4}.axis .pick td{background:var(--blue-t)}.axis .pain{font-size:31px;padding:16px 24px}.axis .card{padding:20px 26px;font-size:34px;line-height:1.6}.axis .limit{font-size:29px;padding:14px 24px}
.grid table{font-size:36px}.grid td{padding:24px 18px}.grid th{font-size:30px}
.agenda,.axes{display:grid;grid-template-columns:repeat(2,1fr);gap:20px}.axes{grid-template-columns:repeat(4,1fr)}
.agenda button,.axes button{display:flex;flex-direction:column;align-items:flex-start;text-align:start;background:#f5f9ff;border:1px solid #dbe8ff;border-top:7px solid var(--c,var(--blue));border-radius:18px;padding:22px 26px;font-size:28px;line-height:1.5;color:var(--ink)}
.agenda button:hover,.axes button:hover{background:var(--blue-t)}.agenda b,.axes b{font-size:37px;color:#0c2554}
.fit{background:var(--green-t);color:#0c4d24;border-radius:14px;padding:12px 30px}
.rules{flex:1}.rules .warn{gap:28px;padding:40px 60px}.rules h3{font-size:46px;color:var(--red)}.rules .warn p{font-size:38px}
/* motion */
.r{visibility:hidden;opacity:0;transform:translateY(18px);transition:opacity .5s ease,transform .6s cubic-bezier(.16,1,.3,1),visibility .5s}
.r.shown{visibility:visible;opacity:1;transform:none}
@media (prefers-reduced-motion:no-preference){
section.on{animation:enter .6s cubic-bezier(.16,1,.3,1) both}
section.on>.s-head,section.on>.body>*,section.on .cover-item,section.on.sec>h1,section.on.sec>.big,section.on.cover .left>h1,section.on.cover .left>p,section.on.cover .right>*{animation:rise .7s cubic-bezier(.16,1,.3,1) backwards}
section.on>.body>:nth-child(1){animation-delay:.08s}section.on>.body>:nth-child(2){animation-delay:.16s}section.on>.body>:nth-child(3){animation-delay:.24s}section.on>.body>:nth-child(4){animation-delay:.32s}section.on>.body>:nth-child(5){animation-delay:.4s}
section.on.sec>.big,section.on.cover .left>p,section.on.cover .right>:nth-child(2){animation-delay:.14s}section.on.cover .right>:nth-child(3){animation-delay:.22s}section.on.cover .right>:nth-child(4){animation-delay:.3s}
}
@keyframes enter{from{opacity:0;transform:translateX(-46px) scale(.985)}}
@keyframes rise{from{opacity:0;transform:translateY(26px)}}
@media print{section{box-shadow:none;border-radius:0}section,section *{animation:none!important;transition:none!important}.r{visibility:visible;opacity:1;transform:none}svg.net{-webkit-mask:none;mask:none;opacity:.45}}
</style></head><body>
<div id="stage">
<div id="top"><span class="mark">IA</span><div><b>${TITLE}</b><small>${SUBTITLE} · ${SPEAKER}</small></div></div>
${slides.map((x, k) => `<section class="${x.kind}" id="${x.id || ''}" style="${x.color ? `--c:${x.color}` : ''}" data-min="${x.min}" data-note="${esc(x.note)}">${x.html}${x.kind === 'cover' ? '' : foot(k)}</section>`).join('\n')}
<div id="note"></div>
<div id="bar"><button id="prev" aria-label="السابق">›</button><span id="info"></span><button id="next" aria-label="التالي">‹</button><button id="notes" title="Notes (N)">N</button><button id="full" title="Plein écran (F)">⛶</button></div>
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
  $('info').textContent = (i + 1) + ' / ' + all.length + '';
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

const page = `${head('الذكاء الاصطناعي للمقاولات الصغرى: على الهاتف')}
<style>${base}
body{font-size:17px;line-height:1.7}
.top{background:#fff;box-shadow:0 1px 2px rgba(22,40,70,.14);display:flex;align-items:center;gap:12px;padding:10px 16px}
.mark{flex:none;width:40px;height:40px;border-radius:50%;background:var(--blue);color:#fff;display:grid;place-items:center;font-weight:800;font-size:14px}
.top b{font-size:15px;line-height:1.3}.top small{display:block;color:var(--mut);font-size:13px;font-weight:500}
main{max-width:720px;margin:auto;padding:18px 14px 60px;display:flex;flex-direction:column;gap:14px}
header{background:var(--blue);color:#fff;border-radius:18px;padding:44px 22px 24px}
h1{font-size:28px;line-height:1.45}header p{color:#D3E3FF;margin-top:8px}
h2{font-size:21px;margin-top:20px;color:var(--c,var(--ink))}h3{font-size:18px}
.alert{background:var(--red-t);color:#7d0f18;border:2px solid var(--red);border-radius:16px;padding:16px;font-weight:700}
.tester textarea{height:140px}
details.p{background:#fff;border-radius:14px;padding:12px 16px;box-shadow:var(--shadow)}
details.p[open]{border-top:4px solid var(--c)}
details.p summary{font-weight:700}
main>.card h3{margin-bottom:6px}
</style></head><body>
<div class="top"><span class="mark">IA</span><div><b>الذكاء الاصطناعي للمقاولات الصغرى</b><small><bdi>Ihababdelbasset ANNAKI</bdi></small></div></div>
<main>
<header><h1>الذكاء الاصطناعي للمقاولات الصغرى</h1><p>حلول عملية للمشاكل اليومية</p></header>
<div class="alert">لا تكتبوا اسم الزبون ولا هاتفه ولا بطاقته ولا حسابه البنكي.</div>
<h2>جربوا طلبكم</h2>
<p>هذا الفحص يبحث عن كلمات داخل هاتفكم فقط، ولا يرسل أي شيء. هو للمساعدة.</p>
${tester('اكتب طلبك هنا')}
<h2>اختاروا الموضوع</h2>
${families.map((f) => `<h2 style="--c:${f.color}">${f.name}</h2>${f.words ? `<details class="p" style="--c:${f.color}"><summary>كلمات بالفرنسية في التطبيقات</summary>${words(f)}</details>` : ''}${problems.filter((p) => p.family === f).map((p) => `<details class="p" style="--c:${f.color}"><summary>${p.title}</summary><p class="mut">${p.pain}</p>${p.how ? `<p><b>كيف تبدأ</b></p>${list(p.how)}<p><b>نصائح</b></p>` : ''}<ol>${p.steps.map((x) => `<li>${x}</li>`).join('')}</ol><p class="demand">${esc(p.prompt)}</p>${copy(p.prompt)}<p class="ko"><b>انتباه:</b> ${p.limit}</p><p><b>مثال:</b> ${p.ex}</p><p class="demand"><bdi>${esc(p.answer)}</bdi></p><p><b>للتصحيح:</b> ${p.fix}</p><p><b>ثم اطلب منه:</b> ${p.follow}</p></details>`).join('')}`).join('')}
<h2>جربوا بأنفسكم</h2>
${exercises.map((c) => card(`<h3>${c.title}</h3><p>${c.story}</p><p class="demand">${c.bad}</p><p><b>اكتبوا صيغة أفضل:</b></p>${tester('طلبك')}<details><summary>المقترح</summary><p class="ko"><b>ما كان ينقص:</b></p>${list(c.missing)}<p class="prompt">${esc(c.good)}</p>${copy(c.good)}</details>`)).join('')}
<h2>طلب جيد، ضعيف أم خطير؟</h2>
${quizCards()}
<p><a href="/ia-entreprises/kitab.pdf">تحميل الدليل للطباعة (PDF)</a></p>
<p><a href="/ia-entreprises/tpe/">الدليل الكامل بالعربية</a></p>
</main><script>${script}</script></body></html>
`;

const sheet = (title, hint, cols, rows = 16) =>
  `<section class="sheet"><h2>${title}</h2><p>${hint}</p><table><tr>${cols.map((c) => `<th>${c}</th>`).join('')}</tr>${`<tr>${'<td></td>'.repeat(cols.length)}</tr>`.repeat(rows)}</table></section>`;

const booklet = `${head('الدليل العملي: الذكاء الاصطناعي للمقاولات الصغرى')}
<style>${base}
@page{size:A4;margin:14mm 13mm}
body{background:#fff;font-size:11.5pt;line-height:1.55;print-color-adjust:exact;-webkit-print-color-adjust:exact}
h1{font-size:28pt;line-height:1.5}h2{font-size:17pt;color:var(--c,var(--ink));border-bottom:3px solid var(--c,var(--blue));margin-bottom:8px}h3{font-size:12.5pt}
.cover{height:262mm;display:flex;flex-direction:column;justify-content:flex-end;gap:16px;background:var(--blue);color:#fff;border-radius:6mm;padding:18mm;break-after:page}
.cover .qr svg{width:42mm;height:42mm}
.alert{background:var(--red-t);color:#7d0f18;border:3px solid var(--red);border-radius:10px;padding:10px 16px;font-weight:700;margin:10px 0}
.problem{break-inside:avoid;border:1px solid var(--line);border-top:4px solid var(--c);border-radius:10px;padding:8px 12px;margin-bottom:10px}
.problem h3{color:var(--c)}
ol{margin:4px 0;padding-right:20px}
.sheet{break-before:page}
table{width:100%;border-collapse:collapse}th,td{border:1px solid #9aa3b0;padding:4px 6px;height:12mm}th{background:var(--blue-t);height:auto}
</style></head><body>
<div class="cover"><h1>الذكاء الاصطناعي للمقاولات الصغرى</h1><p>حلول عملية للمشاكل اليومية</p><div class="qr">${qr}</div>${url}<p><bdi>Ihababdelbasset ANNAKI</bdi></p></div>
<h2>كيف نخاطب الذكاء الاصطناعي</h2>
<ol>${blocks.map(([n, what, ex]) => `<li><b>${n}:</b> ${what} <span class="mut">${ex}</span></li>`).join('')}</ol>
<div class="alert">لا تكتبوا اسم الزبون ولا هاتفه ولا بطاقته ولا حسابه البنكي. وراجعوا كل رقم أو قانون قبل استعماله.</div>
<p class="mut">الأمثلة والأجوبة للتوضيح فقط. هذا الدليل لا يعوض المحاسب ولا المحامي.</p>
${families.map((f) => `<h2 style="--c:${f.color}">${f.name}</h2>${words(f)}${problems.filter((p) => p.family === f).map((p) => `<div class="problem" style="--c:${f.color}"><h3>${p.title}</h3><p class="mut">${p.pain}</p>${p.how ? `<p><b>كيف تبدأ</b></p>${list(p.how)}<p><b>نصائح</b></p>` : ''}<ol>${p.steps.map((x) => `<li>${x}</li>`).join('')}</ol><p class="demand">${esc(p.prompt)}</p><p><b>مثال:</b> ${p.ex}</p><p><b>الجواب:</b> <bdi>${esc(p.answer)}</bdi></p><p><b>للتصحيح:</b> ${p.fix} <b>ثم اطلب منه:</b> ${p.follow}</p><p class="ko"><b>انتباه:</b> ${p.limit}</p></div>`).join('')}`).join('')}
${sheet('سجل الديون', 'لا تصوروا هذه الورقة لإرسالها إلى أي تطبيق.', ['الزبون', 'التاريخ', 'المبلغ', 'المؤدى', 'الباقي'])}
${sheet('الصندوق', 'كل يوم: ما دخل وما خرج.', ['اليوم', 'الداخل', 'الخارج', 'السبب', 'الباقي'])}
${sheet('السلعة', 'عند بلوغ الحد الأدنى يتم الطلب.', ['السلعة', 'الحد الأدنى', 'الموجود', 'المورد', 'الكمية المطلوبة'])}
${sheet('الطلبيات', 'كل طلبية في سطر.', ['الزبون', 'الطلب', 'الموعد', 'التسبيق', 'التسليم'])}
${sheet('حساب الثمن', 'السلعة + المصاريف + العمل + الربح.', ['المنتوج', 'السلعة', 'المصاريف', 'العمل', 'الربح', 'الثمن'], 12)}
${sheet('خطتي', 'موضوع واحد كل أسبوع.', ['الموضوع', 'أول خطوة', 'الموعد', 'النتيجة'], 8)}
</body></html>
`;

for (const [dir, html] of [['presentation', deck], ['jarreb', page], ['kitab', booklet]]) {
  mkdirSync(`public/ia-entreprises/${dir}`, { recursive: true });
  writeFileSync(`public/ia-entreprises/${dir}/index.html`, html);
}
writeFileSync('public/ia-entreprises/qr-exercices.svg', qr);
mkdirSync('public/ia-entreprises/exercices', { recursive: true });
writeFileSync('public/ia-entreprises/exercices/index.html', `${head('الذكاء الاصطناعي للمقاولات الصغرى')}<meta http-equiv="refresh" content="0; url=/ia-entreprises/jarreb/"><link rel="canonical" href="${EXERCISES}"></head><body><p><a href="/ia-entreprises/jarreb/">الذكاء الاصطناعي للمقاولات الصغرى</a></p></body></html>
`);
console.log(slides.length, 'slides,', total, 'minutes');
