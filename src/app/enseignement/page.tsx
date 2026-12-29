import { share } from '@/lib/share';
import Link from 'next/link';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import { courses, levelLabel } from '@/lib/courses';
import { parcours, stepCount, totalHours } from '@/lib/parcours';
import { deckCourses, deckLevelLabel, sectionCount } from '@/lib/decks';

export const metadata = share('cours', 'Cours en ligne', 'Quatre grands parcours, en IA et en développement web, vingt et un cours complets et six parcours guidés avec quiz, en accès libre.');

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
              Des cours libres d’accès, écrits pour mes étudiants. Deux formats : des cours complets, chapitre par
              chapitre, avec exercices corrigés, questions et notes de l’enseignant ; et des parcours guidés, où chaque
              leçon se termine par un quiz et 70 % de bonnes réponses ouvrent la suivante.
            </p>
            <p className="mt-4">Votre progression est enregistrée dans ce navigateur, sans compte.</p>
          </div>
        </div>

        <section aria-labelledby="grands-parcours" className="mt-24">
          <div className="flex flex-wrap items-baseline justify-between gap-4 border-b border-navy-900 pb-4">
            <h2 id="grands-parcours" className="text-3xl">Grands parcours</h2>
            <p className="text-[15px] text-ink-600">Plusieurs cours réunis dans l’ordre, des bases au niveau avancé</p>
          </div>
          <ul className="ledger">
            {parcours.map((p) => (
              <li key={p.id}>
                <Link href={`/enseignement/parcours/${p.id}/`} data-title={p.title} className="group grid gap-3 py-8 lg:grid-cols-12 lg:gap-8">
                  <span className="lg:col-span-5">
                    <span className="block text-[28px] leading-tight text-navy-900 transition-colors group-hover:text-steel-700">
                      {p.title}
                    </span>
                    <span className="mt-1 block text-[15px] text-ink-600">{p.subtitle}</span>
                  </span>
                  <span className="text-[15px] text-ink-700 lg:col-span-4">{p.description}</span>
                  <span className="num text-[14px] text-ink-600 lg:col-span-3 lg:text-right">
                    {p.level}
                    <br className="hidden lg:block" />
                    <span className="lg:hidden">, </span>
                    {p.stages.length} étapes, {stepCount(p)} chapitres et leçons, {totalHours(p)} h
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        </section>

        <section aria-labelledby="complets" className="mt-24">
          <div className="flex flex-wrap items-baseline justify-between gap-4 border-b border-navy-900 pb-4">
            <h2 id="complets" className="text-3xl">Cours complets</h2>
            <p className="text-[15px] text-ink-600">Chapitre par chapitre, exercices corrigés et quiz</p>
          </div>
          <ul className="ledger">
            {deckCourses.map((c) => (
              <li key={c.id}>
                <Link href={`/enseignement/${c.id}/`} data-title={c.title} className="group grid gap-3 py-8 lg:grid-cols-12 lg:gap-8">
                  <span className="text-[28px] leading-tight text-navy-900 transition-colors group-hover:text-steel-700 lg:col-span-5">
                    {c.title}
                  </span>
                  <span className="text-[15px] text-ink-700 lg:col-span-4">{c.description}</span>
                  <span className="num text-[14px] text-ink-600 lg:col-span-3 lg:text-right">
                    {deckLevelLabel[c.level]}
                    <br className="hidden lg:block" />
                    <span className="lg:hidden">, </span>
                    {c.sessions.length} chapitres, {sectionCount(c)} sections
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        </section>

        <section aria-labelledby="parcours" className="mt-24">
          <div className="flex flex-wrap items-baseline justify-between gap-4 border-b border-navy-900 pb-4">
            <h2 id="parcours" className="text-3xl">Parcours guidés</h2>
            <p className="text-[15px] text-ink-600">Leçons, exercices et quiz</p>
          </div>
          <ul className="ledger">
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
        </section>
      </main>
      <Footer />
    </>
  );
}
