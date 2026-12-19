import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import Enonce from '@/components/Enonce';
import { articles, frDate, getArticle } from '@/lib/articles';
import { share } from '@/lib/share';

type Params = { params: Promise<{ slug: string }> };

const SITE = process.env.URL ?? 'https://thefledgedhurricane.github.io';

export const dynamicParams = false;
export const generateStaticParams = () => articles.map((a) => ({ slug: a.slug }));

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const a = getArticle((await params).slug);
  return a ? share(`article-${a.slug}`, a.title, a.description, 'article') : {};
}

export default async function ArticlePage({ params }: Params) {
  const a = getArticle((await params).slug);
  if (!a) notFound();
  const linkedin = `https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(`${SITE}/articles/${a.slug}/`)}`;
  return (
    <>
      <Header />
      <main className="page py-12 lg:py-16">
        <article className="mx-auto max-w-2xl">
          <Link href="/articles/" className="text-[14px] text-ink-600 hover:text-navy-900">
            Tous les articles
          </Link>
          <h1 className="mt-8 text-4xl lg:text-5xl">{a.title}</h1>
          <p className="num mt-4 text-[14px] text-ink-500">Ihababdelbasset Annaki, {frDate(a.date)}</p>
          <img src={`/og/article-${a.slug}.png`} alt="" width={1200} height={627} className="mt-8 w-full rounded-xl" />
          {a.blocks.map((b, i) =>
            b.steps ? (
              <ol key={i} start={b.start} className="mt-4 list-decimal space-y-3 pl-6 text-[18px] leading-relaxed text-ink-800 marker:font-semibold">
                {b.steps.map((step) => (
                  <li key={step}>{step}</li>
                ))}
              </ol>
            ) : b.links ? (
              <aside key={i} className="mt-6 rounded-xl border border-ink-200 p-4">
                <p className="font-semibold text-ink-900">Pour aller plus loin</p>
                <ul className="mt-2 space-y-2 text-[15px] text-ink-700">
                  {b.links.map((l) => (
                    <li key={l.url}>
                      <a href={l.url} target="_blank" rel="noopener" className="font-medium text-navy-700 underline">
                        {l.label}
                      </a>
                      {' : '}
                      {l.why}
                    </li>
                  ))}
                </ul>
              </aside>
            ) : b.img ? (
              <figure key={i} className="mt-6">
                <img src={b.img} alt={b.alt} width={b.w ?? 571} height={b.height ?? 400} loading="lazy" className="w-full rounded-xl border border-ink-200" />
                <figcaption className="mt-2 text-[13px] text-ink-500">{b.source ? `Capture : ${b.source}` : 'Schéma simplifié : votre écran peut différer légèrement.'}</figcaption>
              </figure>
            ) : b.enonce ? (
              <Enonce key={i} parts={b.enonce} />
            ) : b.h ? (
              <h2 key={i} className="mt-10 text-2xl">{b.h}</h2>
            ) : b.code ? (
              <pre key={i} className="mt-4 overflow-x-auto rounded-xl bg-ink-50 p-4 font-mono text-[14px]">{b.code}</pre>
            ) : (
              <p key={i} className="mt-4 text-[18px] leading-relaxed text-ink-800">{b.p}</p>
            ),
          )}
          <a href={linkedin} target="_blank" rel="noopener" className="btn-primary mt-12">
            Partager sur LinkedIn
          </a>
        </article>
      </main>
      <Footer />
    </>
  );
}
