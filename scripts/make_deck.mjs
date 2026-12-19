// Slide deck of the workshop "AI for small businesses": a standalone page with speaker notes (in French)
// and a QR code to the guide. Run: node scripts/make_deck.mjs
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import QRCode from 'qrcode';

const SITE = 'https://thefledgedhurricane.github.io';
const GUIDE = `${SITE}/ia-entreprises/`;
const sectors = JSON.parse(readFileSync('content/pme.json', 'utf8'));
const qr = await QRCode.toString(GUIDE, { type: 'svg', margin: 2, errorCorrectionLevel: 'M', color: { dark: '#0B1E3B', light: '#ffffff' } });

const list = (items) => `<ul>${items.map((x) => `<li>${x}</li>`).join('')}</ul>`;
const cards = (items) => `<div class="cards">${items.map(([a, b]) => `<div><b>${a}</b><span>${b}</span></div>`).join('')}</div>`;
const prompt = (text, label = 'الطلب') => `<p class="prompt"><b>${label}</b>${text}</p>`;
const qrBlock = `<div class="qr">${qr}<p dir="ltr">${GUIDE.replace('https://', '')}</p></div>`;

/** [minutes, title, html, note for the speaker, extra class] */
const slides = [
  [2, 'الذكاء الاصطناعي في خدمة مقاولتك', `<p class="lead">ورشة عملية للمقاولات الصغرى: أين يساعدك، وأين لا.</p><p>Ihababdelbasset ANNAKI</p>`, 'Présentez-vous en deux phrases. Promesse : chacun repart avec une tâche à tester cette semaine.', 'dark'],
  [2, 'امسح الرمز: الدليل في هاتفك', qrBlock, 'Laissez le temps de scanner. Aidez les personnes qui n’y arrivent pas. L’adresse est écrite sous le code.'],
  [1, 'ماذا ستأخذ معك اليوم', list(['مهمة واحدة تبدأ بها هذا الأسبوع', 'طلباً مكتوباً لنشاطك', 'قواعد تحمي زبائنك', 'خطة على 30 يوماً']), 'Annoncez le déroulé et la place des questions.'],
  [3, 'سؤال لكم أولاً', `<p class="lead">ما المهمة التي تأخذ منكم أكثر وقت كل أسبوع؟</p>${list(['الرد على الزبائن', 'الكتابة والإعلانات', 'الحسابات والمخزون', 'الأوراق والإدارة'])}`, 'Vote à main levée. Notez les réponses au tableau : vous y reviendrez pour choisir les métiers à montrer.'],
  [2, 'ما هو الذكاء الاصطناعي الذي نتحدث عنه', `<p class="lead">تكتب له بلغتك، فيجيبك بنص.</p>${list(['يشبه متدرباً سريعاً يكتب جيداً', 'لا يعرف محلك ولا أثمنتك ما لم تخبره', 'يجيب بثقة حتى حين يخطئ'])}`, 'Image à garder : le stagiaire rapide qui ne connaît pas encore la boutique.'],
  [2, 'احذر: قد يخترع', cards([['رقم غير صحيح', 'ثمن أو تاريخ أو نسبة'], ['قانون غير موجود', 'يبدو مقنعاً'], ['وعد لم تقله', 'في إعلان أو رسالة']]), 'Règle : tout chiffre qui sort de l’entreprise est vérifié.'],
  [3, 'أين تُدخله: رحلة الزبون', cards([['📣 يعرفك', 'منشورات'], ['💬 تجيبه', 'أجوبة وترجمة'], ['🧾 تبيع', 'عرض ثمن'], ['📦 تسلم', 'رسائل الحالة'], ['🔁 يعود', 'تذكير بإذنه'], ['📊 تسير', 'جداول ومحاضر']]), 'Demandez à chacun d’entourer l’étape qui lui coûte le plus. C’est là qu’on commence.'],
  [3, 'الإشارة الضوئية', `<div class="lights"><p class="g">🟢 <b>دعه يعمل</b> أفكار، ترتيب، ترجمة أولية، صيغ Excel</p><p class="o">🟡 <b>يقترح وأنت تقرر</b> رسائل، إعلانات، عروض أثمنة، تقارير</p><p class="r">🔴 <b>الإنسان وحده</b> الأشخاص، الصحة، السلامة، القانون، المال</p></div>`, 'Diapositive centrale. Faites classer trois tâches dites par la salle.'],
  [2, 'بأي أداة أبدأ؟', `${list(['ChatGPT', 'Gemini', 'Microsoft Copilot', 'Claude'])}<p>أداة واحدة، النسخة المجانية أولاً، ومن الموقع الرسمي.</p>`, 'Ne recommandez pas une marque. Les offres et les prix changent : renvoyez aux sites officiels.'],
  [3, 'الطلب الجيد: خمسة أسئلة', cards([['من أنت؟', 'صاحب محلبة'], ['ماذا تريد؟', 'إعلاناً'], ['لمن؟', 'عائلات الحي'], ['ما المعلومات؟', 'رايب يحضر كل صباح'], ['ما الشكل؟', 'أربعة أسطر بالدارجة']]), 'Faites répéter les cinq questions.'],
  [3, 'قبل وبعد', `${prompt('اكتب لي إعلان.', '❌ ضعيف')}${prompt('أنا صاحب محلبة. اكتب إعلاناً من أربعة أسطر بالدارجة لعائلات الحي عن رايب يحضر كل صباح. لا تخترع معلومات. اترك الثمن فارغاً.', '✅ جيد')}`, 'Comparez les deux réponses en direct si la connexion le permet. Sinon, préparez des captures avant la séance.'],
  [4, 'تجربة مباشرة', `<p class="lead">أعطوني نشاطكم ومشكلاً حقيقياً، ونكتب الطلب معاً.</p>${list(['نكتب الطلب', 'نقرأ الجواب بعين ناقدة', 'نطلب التصحيح: أقصر، أوضح، بالدارجة'])}`, 'Démonstration avec une personne volontaire. Aucune donnée personnelle à l’écran. Prévoyez un plan B hors connexion.'],
  ...sectors.map((s) => [
    1,
    `${s.icon} ${s.name}`,
    `<table><tr><th>المشكل</th><th>دور الذكاء الاصطناعي</th></tr>${s.items.map(([p, h]) => `<tr><td>${p}</td><td>${h}</td></tr>`).join('')}</table>${prompt(s.items[0][2], 'طلب للتجربة')}<p class="r">🔴 ${s.human}</p>`,
    'Une minute si ce métier est dans la salle, quelques secondes sinon (touche flèche). Les trois demandes complètes sont dans le guide.',
  ]),
  [5, 'دوركم: اكتبوا طلبكم', `<p class="lead">خمس دقائق، ورقة أو هاتف.</p>${list(['اختر مشكلاً من نشاطك', 'أجب عن الأسئلة الخمسة', 'لا تكتب أي اسم أو رقم هاتف', 'تبادل مع جارك وصححا'])}<div class="mini">${qr}</div>`, 'Passez dans les rangs. Demandez à deux personnes de lire leur demande.'],
  [3, 'معطيات زبائنك أمانة', `${list(['لا أسماء ولا هواتف ولا عناوين', 'لا بطاقة وطنية ولا حساب بنكي ولا كلمة سر', 'لا ملفات عمال ولا معلومات صحية'])}<p>القانون 09-08، واللجنة المكلفة: CNDP.</p>`, 'Ce n’est pas un avis juridique : pour un traitement de données clients, renvoyez vers la CNDP ou un spécialiste.'],
  [2, 'لا تكتب هكذا، اكتب هكذا', `${prompt('السيد [الاسم]، هاتفه [الرقم]، لم يؤد منذ شهرين.', '❌')}${prompt('زبون لم يؤد فاتورة منذ شهرين. اكتب تذكيراً مهذباً دون تهديد.', '✅')}`, 'Faites anonymiser un deuxième exemple par la salle.'],
  [2, 'احذر النصب', list(['لا ربح مضمون', 'الصوت والصورة قد يقلدان: اتصل على الرقم المعروف', 'رمز SMS لا يعطى لأحد', 'لا تطبيقات مقلدة ولا روابط مجانية مشبوهة']), 'Demandez si quelqu’un a déjà reçu un message suspect.'],
  [2, 'خطة 30 يوماً', `<table><tr><th>الأسبوع</th><th>العمل</th></tr><tr><td>1</td><td>مهمة واحدة وقياس وقتها</td></tr><tr><td>2</td><td>تجربة دون معطيات حساسة</td></tr><tr><td>3</td><td>ورقة قواعد للفريق</td></tr><tr><td>4</td><td>قياس الوقت والأخطاء ثم القرار</td></tr></table>`, 'Insistez : arrêter après un mois est un résultat acceptable.'],
  [2, 'التزامي لهذا الأسبوع', `<p class="lead">سأجرب الذكاء الاصطناعي في: ................</p><p class="lead">سأقيس: ................</p><p class="lead">سيراجع: ................</p>`, 'Chacun écrit les trois lignes. C’est le livrable de l’atelier.'],
  [5, 'أسئلة؟ والدليل معكم', qrBlock, 'Laissez le code affiché pendant les questions.', 'dark'],
];

const total = slides.reduce((t, s) => t + s[0], 0);
const html = `<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>عرض: الذكاء الاصطناعي للمقاولات الصغرى</title>
<meta property="og:title" content="الذكاء الاصطناعي للمقاولات الصغرى"><meta property="og:image" content="${SITE}/og/ia-entreprises.png"><meta name="twitter:card" content="summary_large_image">
<style>
*{box-sizing:border-box;margin:0}
body{background:#0B1E3B;font-family:'Segoe UI',Tahoma,'Noto Naskh Arabic',sans-serif;color:#14213A;overflow:hidden;height:100vh;display:grid;place-items:center}
#stage{width:1280px;height:720px;position:relative}
section{position:absolute;inset:0;display:none;flex-direction:column;gap:22px;padding:56px 72px 64px;background:#fff;border-radius:18px;overflow:auto;font-size:28px;line-height:1.7}
section.on{display:flex}
section.dark{background:#0B1E3B;color:#fff}
h2{font-size:46px;line-height:1.35;border-inline-start:12px solid #E9A23B;padding-inline-start:24px}
ul{padding-inline-start:34px;font-size:32px}
.lead{font-size:38px}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.cards div{background:#EEF2F7;border-radius:16px;padding:24px;color:#14213A}
.cards b{display:block;font-size:30px}
.prompt{background:#FFF4DF;border-radius:16px;padding:18px 26px;font-size:26px}
.prompt b{display:block;color:#8A5200;font-size:22px}
table{border-collapse:collapse;width:100%;font-size:25px}
th,td{text-align:right;padding:8px 14px;border-bottom:1px solid #C9D3E3;vertical-align:top}
.lights p{border-radius:16px;padding:26px;margin-bottom:18px}
.lights b{margin-inline:14px}
.g{background:#E5F6EC}.o{background:#FFF4DF}
p.r{background:#FDE8EB;border-radius:14px;padding:12px 22px;font-size:25px}
.qr{margin:auto;text-align:center;color:#14213A;background:#fff;border-radius:20px;padding:16px}
.qr svg{width:380px;height:380px;display:block;margin:auto}
.mini svg{width:150px;height:150px;position:absolute;bottom:40px;left:60px}
#bar{position:fixed;bottom:12px;left:16px;right:16px;display:flex;justify-content:space-between;align-items:center;color:#B3C3D9;font-size:15px;direction:ltr}
#bar button{font:inherit;color:#fff;background:#1C355C;border:0;border-radius:8px;padding:6px 14px;margin-right:6px;cursor:pointer}
#note{display:none;position:fixed;bottom:58px;left:16px;right:16px;background:#FFFBEA;color:#222;border-radius:12px;padding:14px 20px;font-size:18px;direction:ltr;text-align:left;box-shadow:0 8px 30px #0008}
@media print{@page{size:1280px 720px;margin:0}body{display:block;height:auto;overflow:visible;background:#fff}#stage{transform:none!important;height:auto}section{display:flex;position:relative;width:1280px;height:720px;break-after:page;border-radius:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}#bar,#note{display:none!important}}
</style></head><body>
<div id="stage">
${slides.map(([min, title, body, note, cls = '']) => `<section class="${cls}" data-min="${min}" data-note="${note.replace(/"/g, '&quot;')}"><h2>${title}</h2>${body}</section>`).join('\n')}
</div>
<div id="note" lang="fr"></div>
<div id="bar" lang="fr"><span><button id="prev" aria-label="Diapositive précédente">◀</button><button id="next" aria-label="Diapositive suivante">▶</button><button id="notes">Notes (N)</button><button id="full">Plein écran (F)</button></span><span id="info"></span></div>
<script>
const s=[...document.querySelectorAll('section')],stage=document.getElementById('stage'),note=document.getElementById('note'),info=document.getElementById('info');
let i=Math.min(Math.max((parseInt(location.hash.slice(1))||1)-1,0),s.length-1),start=0;
function show(n){i=Math.min(Math.max(n,0),s.length-1);s.forEach((e,k)=>e.classList.toggle('on',k===i));history.replaceState(null,'','#'+(i+1));if(i>0&&!start)start=Date.now();tick()}
function tick(){const planned=s.slice(0,i+1).reduce((t,e)=>t+ +e.dataset.min,0),min=start?Math.floor((Date.now()-start)/60000):0;info.textContent=(i+1)+' / '+s.length+'  ·  écoulé '+min+' min  ·  repère '+planned+' / ${total} min';note.textContent=s[i].dataset.note+'  ('+s[i].dataset.min+' min)'}
function fit(){const k=Math.min(innerWidth/1300,(innerHeight-60)/730);stage.style.transform='scale('+k+')'}
function toggle(){note.style.display=note.style.display==='block'?'none':'block'}
function full(){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}
addEventListener('keydown',e=>{if(['ArrowLeft','PageDown',' '].includes(e.key)){e.preventDefault();show(i+1)}else if(['ArrowRight','PageUp'].includes(e.key))show(i-1);else if(e.key==='Home')show(0);else if(e.key==='End')show(s.length-1);else if(e.key==='n'||e.key==='N')toggle();else if(e.key==='f'||e.key==='F')full()});
document.getElementById('next').onclick=()=>show(i+1);document.getElementById('prev').onclick=()=>show(i-1);document.getElementById('notes').onclick=toggle;document.getElementById('full').onclick=full;
stage.onclick=()=>show(i+1);addEventListener('resize',fit);setInterval(tick,30000);fit();show(i);
</script></body></html>
`;
mkdirSync('public/ia-entreprises/presentation', { recursive: true });
writeFileSync('public/ia-entreprises/presentation/index.html', html);
writeFileSync('public/ia-entreprises/qr-guide.svg', qr);
console.log(slides.length, 'slides,', total, 'minutes');
