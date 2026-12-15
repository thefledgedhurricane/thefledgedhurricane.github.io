import type { Metadata } from 'next';
import Link from 'next/link';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import { courses, levelLabel } from '@/lib/courses';

export const metadata: Metadata = {
  title: 'Cours en ligne',
  description: 'Sept cours en accès libre : algorithmique, Python, IA, data engineering, SQL, web et langage C.',
};

export default function TeachingPage() {
  return (
    <>
      <Header />
      <main className="page py-20 lg:py-28">
        <div className="grid gap-10 lg:grid-cols-12">
          <div className="lg:col-span-5">
            <h1 className="text-5xl lg:text-7xl">Cours en ligne</h1>
          </div>
          <div className="text-ink-700 lg:col-span-6 lg:col-start-7 lg:pt-4">
            <p>
              Ces cours accompagnent mes enseignements à l’ESEF d’Oujda. Ils sont libres d’accès et se suivent dans
              l’ordre : chaque leçon se termine par un quiz, et 70 % de bonnes réponses ouvrent la leçon suivante.
            </p>
            <p className="mt-4">Votre progression est enregistrée dans ce navigateur, sans compte.</p>
          </div>
        </div>

        <ul className="ledger mt-20 border-t border-navy-900">
          {courses.map((c) => (
            <li key={c.id}>
              <Link href={`/enseignement/${c.id}/`} data-title={c.title} className="group grid gap-3 py-8 lg:grid-cols-12 lg:gap-8">
                <span className="lg:col-span-5">
                  <span className="block text-[28px] leading-tight text-navy-900 transition-colors group-hover:text-steel-700">
                    {c.title}
                  </span>
                  <span className="mt-1 block text-[15px] text-ink-600">{c.subtitle}</span>
                </span>
                <span className="text-[15px] text-ink-700 lg:col-span-4">{c.description}</span>
                <span className="num text-[14px] text-ink-600 lg:col-span-3 lg:text-right">
                  {levelLabel[c.level]}
                  <br className="hidden lg:block" />
                  <span className="lg:hidden">, </span>
                  {c.lessons.length} leçons, {c.estimatedHours} h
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
