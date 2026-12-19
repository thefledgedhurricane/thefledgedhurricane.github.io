import Link from 'next/link';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import { CONTACT_EMAIL } from '@/lib/contact';
import { share } from '@/lib/share';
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
          <h1 className="mt-6 text-3xl leading-snug text-ink-900 lg:text-5xl" style={{ fontFamily: 'inherit', letterSpacing: 0 }}>
            {title}
          </h1>
          <p className="mt-6 text-[20px]">
            هذا الدليل لصاحب محل أو ورشة أو تعاونية أو مقاولة صغيرة، حتى إن لم يستعمل هذه الأدوات من قبل. اقرأه بالترتيب، وجرّب بعد كل جزء.
          </p>
          <nav aria-label="فهرس الدليل" className="mt-8 rounded-xl border border-ink-200 p-5">
            <p className="font-semibold text-ink-900">الفهرس</p>
            <ul className="mt-2">
              {sections.map((s) => (
                <li key={s.id}>
                  <a href={`#${s.id}`} className="text-navy-700 underline">{s.title}</a>
                </li>
              ))}
            </ul>
          </nav>
          {sections.map((s) => (
            <section key={s.id} id={s.id} className="mt-12 scroll-mt-6">
              <h2 className="text-2xl leading-snug text-ink-900" style={{ fontFamily: 'inherit', letterSpacing: 0 }}>{s.title}</h2>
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
