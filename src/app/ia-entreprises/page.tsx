import Link from 'next/link';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import { CONTACT_EMAIL } from '@/lib/contact';
import { share } from '@/lib/share';
import CopyButton from '@/components/CopyButton';
import sectors from '../../../content/pme.json';
import { sections, type Block } from './content';

const title = 'الذكاء الاصطناعي للمقاولات الصغرى: دليل عملي';
const meta = share('ia-entreprises', title, 'دليل مبسط خطوة بخطوة للمقاولات الصغرى المغربية: البداية، الأمثلة، وحماية معطيات الزبائن.');
export const metadata = { ...meta, openGraph: { ...meta.openGraph, locale: 'ar_MA' } };

function Item({ block }: { block: Block }) {
  if ('p' in block) return <p className="mt-4">{block.p}</p>;
  if ('note' in block) return <p className="mt-4 rounded-lg border-s-4 border-navy-700 bg-ink-50 p-4">{block.note}</p>;
  if ('list' in block)
    return (
      <ul className="mt-4 list-disc space-y-2 ps-6">
        {block.list.map((x) => (
          <li key={x}>{x}</li>
        ))}
      </ul>
    );
  if ('steps' in block)
    return (
      <ol className="mt-4 list-decimal space-y-3 ps-6 marker:font-semibold">
        {block.steps.map((x) => (
          <li key={x}>{x}</li>
        ))}
      </ol>
    );
  if ('prompt' in block)
    return (
      <figure className="mt-4 rounded-xl border border-ink-200 p-4">
        {block.label && <figcaption className="text-[15px] font-semibold text-navy-700">{block.label}</figcaption>}
        <p className="mt-1 text-ink-900">{block.prompt}</p>
        <div className="mt-2">
          <CopyButton text={block.prompt} />
        </div>
      </figure>
    );
  if ('cards' in block)
    return (
      <dl className="mt-4 space-y-3">
        {block.cards.map(([term, text]) => (
          <div key={term} className="rounded-lg bg-ink-50 p-4">
            <dt className="font-semibold text-ink-900">{term}</dt>
            <dd className="mt-1">{text}</dd>
          </div>
        ))}
      </dl>
    );
  if ('links' in block)
    return (
      <ul className="mt-4 space-y-2">
        {block.links.map(([url, label, why]) => (
          <li key={url}>
            <a href={url} target="_blank" rel="noopener" className="font-semibold text-navy-700 underline" dir="ltr">
              {label}
            </a>
            : {why}
          </li>
        ))}
      </ul>
    );
  const [head, ...rows] = block.table;
  return (
    <div className="mt-4 overflow-x-auto">
      <table className="w-full text-start text-[16px]">
        <thead>
          <tr className="border-b border-ink-900">
            {head.map((h) => (
              <th key={h} className="py-2 pe-3 text-start">{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row[0] + row[1]} className="border-b border-ink-200 align-top">
              {row.map((cell) => (
                <td key={cell} className="py-2 pe-3">{cell}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const lights = [
  ['bg-emerald-50 border-emerald-500', 'دعه يقوم بالعمل', 'أفكار، ترتيب نص، ترجمة أولية، صيغ Excel. خطأ صغير يُصلَح بسهولة.'],
  ['bg-amber-50 border-amber-500', 'هو يقترح وأنت تقرر', 'رسائل الزبائن، الإعلانات، عروض الأثمنة، التقارير. لا يخرج شيء دون مراجعتك.'],
  ['bg-rose-50 border-rose-500', 'الإنسان وحده', 'القرارات حول الأشخاص، الصحة، السلامة، القانون، الضرائب، التحويلات المالية.'],
];

const journey = [
  ['أن يعرفك الزبون', 'منشورات وإعلانات'],
  ['أن تجيبه', 'أجوبة متكررة وترجمة'],
  ['أن تبيع', 'عرض ثمن واضح'],
  ['أن تسلّم', 'مواعيد ورسائل الحالة'],
  ['أن يعود', 'تذكير لمن وافق'],
  ['أن تسيّر', 'مخزون وجداول ومحاضر'],
];

type Workshop = { name: string; links: string[][] };

/** One entry per category: add each new workshop to its category's list. */
const categories: { name: string; about: string; workshops: Workshop[] }[] = [
  {
    name: 'المقاولات الصغيرة والصغيرة جدا',
    about: 'الفلوس، الحساب، الكليان، السوشيال ميديا، السلعة، الخدامة والأوراق. بالدارجة، ومع أمثلة وطلبات واجدة للذكاء الاصطناعي.',
    workshops: [
      {
        name: 'الورشة 1: المشاكل والحلول',
        links: [
          ['/ia-entreprises/presentation/', 'العرض'],
          ['/ia-entreprises/jarreb/', 'فالتيليفون'],
          ['/ia-entreprises/kitab.pdf', 'الكتيب (PDF)'],
        ],
      },
    ],
  },
  { name: 'مشاريع الطلبة', about: 'من الفكرة لأول كليان، مع القراية وبميزانية صغيرة.', workshops: [] },
  { name: 'مدخول إضافي', about: 'مشاريع صغيرة جنب الخدمة ولا القراية: كيفاش تختار، تجرب وتحسب.', workshops: [] },
  { name: 'المقاولات المتوسطة', about: 'تنظيم الخدمة، المبيعات، المعطيات، وإدخال الذكاء الاصطناعي مع الفريق.', workshops: [] },
  { name: 'المقاول الذاتي والخدمة الحرة', about: 'تلقى الكليان، تحسب الثمن، وتنظم الوقت والأوراق.', workshops: [] },
  { name: 'التعاونيات', about: 'تعرف بالمنتوج المحلي، التغليف، البيع والتصدير.', workshops: [] },
  { name: 'التجارة الإلكترونية', about: 'المتجر أونلاين، التوصيل، الخلاص، والإعلانات.', workshops: [] },
  { name: 'الحماية من النصب فالأنترنيت', about: 'كيفاش تحمي الحسابات، الفلوس ومعلومات الكليان.', workshops: [] },
];

function Workshops() {
  return (
    <section id="workshops" className="mt-10 scroll-mt-6">
      <Heading>الورشات</Heading>
      {categories.map((c) => (
        <article key={c.name} className="mt-4 overflow-hidden rounded-2xl border border-ink-200">
          <p className="bg-navy-900 px-5 py-2 font-semibold text-paper">{c.name}</p>
          <div className="p-5">
            <p className="text-[16px]">{c.about}</p>
            {c.workshops.length === 0 && (
              <p className="mt-3 inline-block rounded-full bg-ink-50 px-4 text-[15px] text-ink-500">قريبا</p>
            )}
            {c.workshops.map((w) => (
              <div key={w.name} className="mt-4">
                <h3 className="text-xl font-bold leading-snug text-ink-900" style={{ fontFamily: 'inherit', letterSpacing: 0 }}>
                  {w.name}
                </h3>
                <p className="mt-3 flex flex-wrap gap-3">
                  {w.links.map(([href, label]) => (
                    <a key={href} href={href} className="rounded-full border border-blue-700 px-5 py-1 font-semibold text-blue-700 hover:bg-blue-50">
                      {label}
                    </a>
                  ))}
                </p>
              </div>
            ))}
          </div>
        </article>
      ))}
    </section>
  );
}

/** Guard rails added to every sector request. */
const guard = ' لا تخترع أي ثمن أو تاريخ أو معلومة. إذا نقصك شيء، اسألني قبل أن تكتب.';

const Heading = ({ children }: { children: string }) => (
  <h2 className="text-2xl leading-snug text-ink-900 lg:text-3xl" style={{ fontFamily: 'inherit', letterSpacing: 0 }}>
    {children}
  </h2>
);

function Sectors() {
  return (
    <>
      <section id="where" className="mt-14 scroll-mt-6">
        <Heading>أين تُدخل الذكاء الاصطناعي في مقاولتك</Heading>
        <p className="mt-3">اتبع رحلة الزبون، وابحث عن المحطة التي تضيّع فيها أكثر وقت.</p>
        <ol className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3">
          {journey.map(([stage, help], i) => (
            <li key={stage} className="rounded-2xl border border-ink-200 p-4">
              <span className="mt-1 block font-semibold text-ink-900">{i + 1}. {stage}</span>
              <span className="block text-[15px] leading-relaxed">{help}</span>
            </li>
          ))}
        </ol>
        <div className="mt-6 space-y-3">
          {lights.map(([tone, title, text]) => (
            <div key={title} className={`rounded-2xl border-s-8 p-4 ${tone}`}>
              <p className="font-semibold text-ink-900">{title}</p>
              <p className="text-[16px]">{text}</p>
            </div>
          ))}
        </div>
      </section>

      <section id="sectors" className="mt-14 scroll-mt-6">
        <Heading>اختر نشاطك</Heading>
        <p className="mt-3">لكل نشاط ثلاث مشاكل، وأين يساعدك الذكاء الاصطناعي، وطلب جاهز للنسخ. غيّر ما بين [ ].</p>
        <ul className="mt-4 flex flex-wrap gap-2">
          {sectors.map((s) => (
            <li key={s.id}>
              <a href={`#pme-${s.id}`} className="inline-block rounded-full border border-ink-200 px-4 py-1 text-[15px] hover:bg-ink-50">
                {s.name}
              </a>
            </li>
          ))}
        </ul>
        {sectors.map((s) => (
          <article key={s.id} id={`pme-${s.id}`} className="mt-8 scroll-mt-6 overflow-hidden rounded-2xl border border-ink-200">
            <h3 className="bg-navy-900 px-5 py-3 text-xl text-paper" style={{ fontFamily: 'inherit', letterSpacing: 0 }}>
              {s.name}
            </h3>
            <ul>
              {s.items.map(([problem, help, prompt]) => (
                <li key={problem} className="border-b border-ink-200 p-5">
                  <p className="font-semibold text-ink-900">المشكل: {problem}</p>
                  <p>دور الذكاء الاصطناعي: {help}.</p>
                  <p className="mt-3 rounded-xl bg-ink-50 p-4 text-[16px] text-ink-900">{prompt + guard}</p>
                  <div className="mt-2">
                    <CopyButton text={prompt + guard} />
                  </div>
                </li>
              ))}
            </ul>
            <p className="bg-rose-50 px-5 py-3 text-[16px]"><strong>يبقى بيدك:</strong> {s.human}</p>
          </article>
        ))}
      </section>
    </>
  );
}

export default function SmallBusinessAiGuide() {
  return (
    <>
      <Header />
      <main className="page py-12 lg:py-20">
        <div
          lang="ar"
          dir="rtl"
          className="mx-auto max-w-2xl text-[18px] leading-loose text-ink-800"
          style={{ fontFamily: "'Segoe UI', Tahoma, 'Noto Naskh Arabic', 'Geeza Pro', sans-serif" }}
        >
          <Link href="/ia-entreprises/fr/" lang="fr" dir="ltr" className="text-[14px] text-navy-700 underline">
            Version courte en français
          </Link>
          <div className="mt-6 rounded-3xl bg-navy-900 p-7 text-paper lg:p-10">
            <h1 className="text-3xl leading-snug lg:text-5xl" style={{ fontFamily: 'inherit', letterSpacing: 0, color: 'inherit', lineHeight: 1.5 }}>
              {title}
            </h1>
            <p className="mt-4 text-[19px]">
              لصاحب محل أو ورشة أو تعاونية أو مكتب، حتى إن لم يستعمل هذه الأدوات من قبل. ابحث عن نشاطك، وانسخ طلباً، وجرّبه اليوم.
            </p>
            <p className="mt-6 flex flex-wrap gap-3">
              <a href="#sectors" className="rounded-full bg-amber-400 px-6 py-2 font-semibold text-navy-900">اختر نشاطك</a>
              <a href="#first" className="rounded-full border border-paper px-6 py-2">أول استعمال</a>
              <a href="#workshops" className="rounded-full border border-paper px-6 py-2">الورشات</a>
            </p>
          </div>
          <Workshops />
          <nav aria-label="فهرس الدليل" className="mt-8 rounded-xl border border-ink-200 p-5">
            <p className="font-semibold text-ink-900">الفهرس</p>
            <ul className="mt-2">
              <li><a href="#where" className="text-navy-700 underline">أين تُدخل الذكاء الاصطناعي</a></li>
              <li><a href="#sectors" className="text-navy-700 underline">أمثلة لـ16 نشاطاً</a></li>
              {sections.map((s) => (
                <li key={s.id}>
                  <a href={`#${s.id}`} className="text-navy-700 underline">{s.title}</a>
                </li>
              ))}
            </ul>
          </nav>
          <Sectors />
          {sections.map((s) => (
            <section key={s.id} id={s.id} className="mt-12 scroll-mt-6">
              <h2 className="text-2xl leading-snug text-ink-900" style={{ fontFamily: 'inherit', letterSpacing: 0 }}>{s.title}</h2>
              {s.id === 'data' && (
                <p role="alert" className="mt-4 rounded-2xl border-4 border-amber-400 bg-red-700 p-5 text-2xl font-bold leading-relaxed text-white">
                  لا تكتب أبداً اسم زبون أو هاتفه أو بطاقته الوطنية أو حسابه البنكي.
                </p>
              )}
              {s.blocks.map((b, i) => (
                <Item key={i} block={b} />
              ))}
            </section>
          ))}
          <p className="mt-12">محتار في أول مهمة؟ صِفها لي في بضعة أسطر، دون معطيات شخصية.</p>
          <a href={`mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent('الذكاء الاصطناعي لمقاولتي')}`} className="btn-primary mt-4">
            راسلني بخصوص مقاولتك
          </a>
          <p className="mt-10 text-[14px] text-ink-500">
            إرشادات عامة لا تعوّض الاستشارة القانونية. الأمثلة والأرقام للتوضيح فقط.
          </p>
        </div>
      </main>
      <Footer />
    </>
  );
}
