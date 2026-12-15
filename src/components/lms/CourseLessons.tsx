'use client';

import Link from 'next/link';
import type { Course } from '@/lib/courses';
import { useProgress } from '@/lib/useProgress';

export default function CourseLessons({ course }: { course: Course }) {
  const { ready, done, unlocked, completedCount, reset } = useProgress(course);
  const next = course.lessons.findIndex((l) => !done(l.id));

  return (
    <div>
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-navy-900 pb-4">
        <h2 className="text-3xl">Leçons</h2>
        <p className="num text-[14px] text-ink-600" aria-live="polite">
          {ready ? `${completedCount} sur ${course.lessons.length} terminées` : ' '}
        </p>
      </div>
      <ol className="ledger">
        {course.lessons.map((lesson, i) => {
          const open = !ready || unlocked(i);
          const finished = ready && done(lesson.id);
          const body = (
            <>
              <span className="num text-2xl text-steel-600">{i + 1}</span>
              <span>
                <span className={`block text-[22px] leading-snug ${open ? 'text-navy-900' : 'text-ink-500'}`}>
                  {lesson.title}
                </span>
                <span className="mt-1 block text-[15px] text-ink-600">{lesson.description}</span>
              </span>
              <span className="num text-[14px] text-ink-600 sm:text-right">
                {finished ? <span className="text-navy-700">Terminée</span> : open ? `${lesson.estimatedMinutes} min` : 'Verrouillée'}
              </span>
            </>
          );
          const cls = 'grid grid-cols-[2.5rem_1fr] gap-x-4 gap-y-2 py-6 sm:grid-cols-[3rem_1fr_8rem]';
          return (
            <li key={lesson.id}>
              {open ? (
                <Link href={`/enseignement/${course.id}/${lesson.id}/`} data-title={lesson.title} className={`${cls} group`}>
                  {body}
                </Link>
              ) : (
                <div className={cls} aria-disabled>
                  {body}
                </div>
              )}
            </li>
          );
        })}
      </ol>
      <div className="mt-10 flex flex-wrap items-center gap-6">
        {ready && next !== -1 && (
          <Link href={`/enseignement/${course.id}/${course.lessons[next].id}/`} className="btn-primary">
            {completedCount === 0 ? 'Commencer le cours' : 'Reprendre le cours'}
          </Link>
        )}
        {ready && completedCount > 0 && (
          <button type="button" onClick={reset} className="text-[14px] text-ink-600 underline underline-offset-4 hover:text-navy-900">
            Effacer ma progression
          </button>
        )}
      </div>
    </div>
  );
}
