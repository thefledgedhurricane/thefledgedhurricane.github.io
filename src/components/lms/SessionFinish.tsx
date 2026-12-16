'use client';

import Link from 'next/link';
import type { QuizQuestion } from '@/lib/courses';
import type { DeckCourse } from '@/lib/decks';
import Quiz from './Quiz';
import { useSessionProgress } from './DeckCourse';

/** End of a session: record it as studied, then move on. */
export default function SessionFinish({
  course,
  index,
  quiz,
}: {
  course: DeckCourse;
  index: number;
  quiz: QuizQuestion[];
}) {
  const s = course.sessions[index];
  const prev = course.sessions[index - 1];
  const next = course.sessions[index + 1];
  const { ready, seen, markSeen, seenCount } = useSessionProgress(course);
  const done = ready && seen(s.slug);

  return (
    <>
      {quiz.length > 0 && (
        <section id="quiz-de-seance" className="mt-24 scroll-mt-24 border-t-2 border-navy-900 pt-10">
          <Quiz
            key={s.slug}
            questions={quiz}
            passed={done}
            heading="Quiz du chapitre"
            passMessage="Quiz validé : le chapitre est marqué comme terminé."
            onPass={() => markSeen(s.slug)}
          />
        </section>
      )}

      <section className={`${quiz.length ? 'mt-16 border-t border-ink-300' : 'mt-24 border-t-2 border-navy-900'} pt-10`}>
        <div className="flex flex-wrap items-center justify-between gap-6">
          <div>
            <h2 className="text-3xl">{done ? 'Chapitre terminé' : 'Fin du chapitre'}</h2>
            <p className="num mt-2 text-[15px] text-ink-600">
              {ready ? `${seenCount} chapitre${seenCount > 1 ? 's' : ''} sur ${course.sessions.length} terminé${seenCount > 1 ? 's' : ''} dans ce cours` : ' '}
            </p>
          </div>
          {!done && (
            <button type="button" className="btn-primary" onClick={() => markSeen(s.slug)}>
              Marquer comme terminée
            </button>
          )}
        </div>
      </section>

      <nav className="mt-14 grid gap-6 border-t border-ink-300 pt-8 sm:grid-cols-2" aria-label="Chapitre précédent et suivant">
        <div>
          {prev && (
            <Link href={`/enseignement/${course.id}/${prev.slug}/`} className="group block">
              <span className="text-[14px] text-ink-600">Chapitre {prev.n}</span>
              <span className="mt-1 block text-xl leading-snug text-navy-900 group-hover:text-steel-700">{prev.title}</span>
            </Link>
          )}
        </div>
        <div className="sm:text-right">
          {next ? (
            <Link
              href={`/enseignement/${course.id}/${next.slug}/`}
              onClick={() => !done && markSeen(s.slug)}
              className="group block"
            >
              <span className="text-[14px] text-ink-600">Chapitre {next.n}</span>
              <span className="mt-1 block text-xl leading-snug text-navy-900 group-hover:text-steel-700">{next.title}</span>
            </Link>
          ) : (
            <Link href={`/enseignement/${course.id}/`} className="group block">
              <span className="text-[14px] text-ink-600">Dernier chapitre</span>
              <span className="mt-1 block text-xl text-navy-900 group-hover:text-steel-700">Retour au cours</span>
            </Link>
          )}
        </div>
      </nav>
    </>
  );
}
