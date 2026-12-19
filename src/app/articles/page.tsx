import Link from 'next/link';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import { articles, frDate } from '@/lib/articles';
import { share } from '@/lib/share';

export const metadata = share('articles', 'Articles', 'Notes sur la programmation, l’intelligence artificielle et l’enseignement.');

export default function ArticlesPage() {
  return (
    <>
      <Header />
      <main className="page py-16 lg:py-24">
        <h1 className="text-5xl lg:text-7xl">Articles</h1>
        <ul className="ledger mt-12 border-t border-ink-900">
          {articles.map((a) => (
            <li key={a.slug}>
              <Link href={`/articles/${a.slug}/`} className="group grid gap-6 py-8 sm:grid-cols-[18rem_1fr]">
                <img src={`/og/article-${a.slug}.png`} alt="" width={1200} height={627} className="w-full rounded-lg" />
                <span>
                  <span className="block text-2xl text-ink-900 group-hover:text-navy-700">{a.title}</span>
                  <span className="mt-2 block max-w-measure text-ink-700">{a.description}</span>
                  <span className="num mt-3 block text-[14px] text-ink-500">{frDate(a.date)}</span>
                </span>
              </Link>
            </li>
          ))}
        </ul>
      </main>
      <Footer />
    </>
  );
}
