import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import ParcoursStages from '@/components/lms/ParcoursStages';
import { getParcours, parcours, stepCount, totalHours } from '@/lib/parcours';
import { share } from '@/lib/share';

type Params = { params: Promise<{ parcours: string }> };

export const generateStaticParams = () => parcours.map((p) => ({ parcours: p.id }));
export const dynamicParams = false;

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const p = getParcours((await params).parcours);
  return p ? share(`parcours-${p.id}`, `Parcours : ${p.title}`, p.description) : {};
}

export default async function ParcoursPage({ params }: Params) {
  const p = getParcours((await params).parcours);
  if (!p) notFound();
  const stats = [
    { k: 'Niveau', v: p.level },
    { k: 'Étapes', v: p.stages.length },
    { k: 'Chapitres et leçons', v: stepCount(p) },
    { k: 'Durée estimée', v: `${totalHours(p)} h` },
  ];
  return (
    <>
      <Header />
      <main>
        <section className="on-dark bg-navy-900 text-paper">
          <div className="page pb-16 pt-12 lg:pb-20 lg:pt-16">
            <Link href="/enseignement/" className="text-[14px] text-navy-200 hover:text-paper">
              Tous les cours
            </Link>
            <div className="mt-10 grid gap-12 lg:grid-cols-12 lg:gap-10">
              <div className="lg:col-span-7">
                <h1 className="text-[clamp(2.6rem,6vw,5.2rem)] leading-[1.02] text-paper">{p.title}</h1>
                <p className="mt-6 text-2xl text-navy-200">{p.subtitle}</p>
                <p className="mt-8 max-w-measure text-lg text-navy-100">{p.description}</p>
                <dl className="num mt-10 flex flex-wrap gap-x-10 gap-y-4">
                  {stats.map((s) => (
                    <div key={s.k}>
                      <dt className="text-[13px] text-navy-300">{s.k}</dt>
                      <dd className="mt-1 text-xl text-paper">{s.v}</dd>
                    </div>
                  ))}
                </dl>
              </div>
              <aside
                aria-labelledby="objectifs"
                className="h-fit rounded-2xl bg-navy-800 p-7 ring-1 ring-inset ring-navy-600 lg:col-span-4 lg:col-start-9 lg:mt-3"
              >
                <h2 id="objectifs" className="text-2xl text-paper">
                  À la fin, vous saurez
                </h2>
                <ul className="mt-5 space-y-4">
                  {p.outcomes.map((o) => (
                    <li key={o} className="border-l-2 border-steel-300 pl-4 text-[16px] leading-snug text-navy-50">
                      {o}
                    </li>
                  ))}
                </ul>
              </aside>
            </div>
          </div>
        </section>
        <section className="page grid gap-x-10 gap-y-12 pt-16 lg:grid-cols-12 lg:pt-20">
          <div className="lg:col-span-4">
            <h2 className="text-3xl">Avant de commencer</h2>
            <p className="mt-5 max-w-measure text-[16px] text-ink-700">{p.before}</p>
          </div>
          <div className="lg:col-span-7 lg:col-start-6">
            <h2 className="text-3xl">Ce que vous allez construire</h2>
            <ol className="ledger mt-5 border-t border-ink-900">
              {p.build.map((b) => (
                <li key={b.title} className="grid gap-x-8 gap-y-1 py-5 sm:grid-cols-[14rem_1fr]">
                  <h3 className="text-[18px] leading-snug">{b.title}</h3>
                  <p className="text-[16px] text-ink-700">{b.text}</p>
                </li>
              ))}
            </ol>
          </div>
        </section>
        <section className="page pb-24 pt-16 lg:pt-20">
          <ParcoursStages parcours={p} />
        </section>
      </main>
      <Footer />
    </>
  );
}
