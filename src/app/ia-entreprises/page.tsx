import Link from 'next/link';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import { share } from '@/lib/share';

const title = 'ورشات الذكاء الاصطناعي';
const meta = share('ia-entreprises', title, 'ورشات عملية بالدارجة للمقاولات والمشاريع: العروض، الكتيبات، والدليل العملي.');
export const metadata = { ...meta, openGraph: { ...meta.openGraph, locale: 'ar_MA' } };

/** One badge per category. A category with links is open; the others show "قريبا". */
const categories: { name: string; about: string; workshop?: string; links?: string[][] }[] = [
  {
    name: 'المقاولات الصغيرة والصغيرة جدا',
    about: 'الفلوس، الحساب، الكليان، السوشيال ميديا، السلعة، الخدامة والأوراق. بالدارجة، ومع أمثلة وطلبات واجدة للذكاء الاصطناعي.',
    workshop: 'الورشة 1: المشاكل والحلول',
    links: [
      ['/ia-entreprises/presentation/', 'العرض'],
      ['/ia-entreprises/jarreb/', 'فالتيليفون'],
      ['/ia-entreprises/kitab.pdf', 'الكتيب (PDF)'],
      ['/ia-entreprises/tpe/', 'الدليل العملي'],
    ],
  },
  { name: 'مشاريع الطلبة', about: 'من الفكرة لأول كليان، مع القراية وبميزانية صغيرة.' },
  { name: 'مدخول إضافي', about: 'مشاريع صغيرة جنب الخدمة ولا القراية: كيفاش تختار، تجرب وتحسب.' },
  { name: 'المقاولات المتوسطة', about: 'تنظيم الخدمة، المبيعات، المعطيات، وإدخال الذكاء الاصطناعي مع الفريق.' },
  { name: 'المقاول الذاتي والخدمة الحرة', about: 'تلقى الكليان، تحسب الثمن، وتنظم الوقت والأوراق.' },
  { name: 'التعاونيات', about: 'تعرف بالمنتوج المحلي، التغليف، البيع والتصدير.' },
  { name: 'التجارة الإلكترونية', about: 'المتجر أونلاين، التوصيل، الخلاص، والإعلانات.' },
  { name: 'الحماية من النصب فالأنترنيت', about: 'كيفاش تحمي الحسابات، الفلوس ومعلومات الكليان.' },
];

const plain = { fontFamily: 'inherit', letterSpacing: 0, color: 'inherit' };

export default function Workshops() {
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
          <h1 className="mt-6 text-3xl text-ink-900 lg:text-4xl" style={{ ...plain, color: undefined, lineHeight: 1.5 }}>
            {title}
          </h1>
          {categories.map((c) => (
            <section key={c.name} className="mt-6 rounded-3xl bg-navy-900 p-7 text-paper lg:p-10">
              <h2 className="text-3xl lg:text-4xl" style={{ ...plain, lineHeight: 1.5 }}>
                {c.name}
              </h2>
              <p className="mt-4 text-[19px]">{c.about}</p>
              {c.workshop && <p className="mt-4 text-xl font-bold text-amber-400">{c.workshop}</p>}
              <p className="mt-4 flex flex-wrap gap-3">
                {c.links ? (
                  c.links.map(([href, label], i) => (
                    <a
                      key={href}
                      href={href}
                      className={
                        i === 0
                          ? 'rounded-full bg-amber-400 px-6 py-2 font-semibold text-navy-900'
                          : 'rounded-full border border-paper px-6 py-2'
                      }
                    >
                      {label}
                    </a>
                  ))
                ) : (
                  <span className="rounded-full border border-dashed border-paper px-6 py-1 text-[16px]">قريبا</span>
                )}
              </p>
            </section>
          ))}
        </div>
      </main>
      <Footer />
    </>
  );
}
