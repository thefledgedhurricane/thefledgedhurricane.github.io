'use client';

import Link from 'next/link';
import { useCallback, useEffect, useState } from 'react';
import { getCourseProgress, markLessonCompleted, type CourseProgress } from '@/lib/lms-storage';
import { parts, type DeckCourse } from '@/lib/decks';

/** Which sessions of a slide course have been seen, kept in this browser. */
export function useSessionProgress(course: DeckCourse) {
  const [progress, setProgress] = useState<CourseProgress | null>(null);
  useEffect(() => setProgress(getCourseProgress(course.id)), [course.id]);
  const seen = useCallback((slug: string) => !!progress?.lessons[slug]?.completed, [progress]);
  const markSeen = useCallback(
    (slug: string) => {
      markLessonCompleted(course.id, slug);
      setProgress(getCourseProgress(course.id));
    },
    [course.id],
  );
  const seenCount = course.sessions.filter((s) => seen(s.slug)).length;
  return { ready: progress !== null, seen, markSeen, seenCount };
}

const pad = (n: number) => String(n).padStart(2, '0');

export default function DeckCourseSessions({ course }: { course: DeckCourse }) {
  const { ready, seen, seenCount } = useSessionProgress(course);
  const next = course.sessions.find((s) => !seen(s.slug)) ?? course.sessions[0];
  const share = seenCount / course.sessions.length;

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-6 border-b border-ink-900 pb-6">
        <div>
          <h2 className="text-4xl">Séances</h2>
          <p className="num mt-3 text-[15px] text-ink-600">
            {ready ? `${seenCount} sur ${course.sessions.length} terminées` : `${course.sessions.length} séances`}
          </p>
          <div className="mt-3 h-px w-64 bg-ink-200" aria-hidden>
            <div className="h-px origin-left bg-navy-900 transition-transform duration-700" style={{ transform: `scaleX(${share})` }} />
          </div>
        </div>
        <Link
          href={`/enseignement/${course.id}/${next.slug}/`}
          data-title={next.title}
          data-magnetic
          className="btn-primary"
        >
          {seenCount === 0 ? 'Commencer le cours' : seenCount === course.sessions.length ? 'Revoir depuis le début' : `Reprendre : séance ${next.n}`}
        </Link>
      </div>

      {parts(course).map((p) => (
        <div key={p.part} className="grid gap-x-8 border-b border-ink-200 py-10 lg:grid-cols-12">
          <h3 className="text-[15px] font-normal tracking-normal text-ink-600 lg:col-span-3">{p.part}</h3>
          <ol className="ledger lg:col-span-9">
            {p.sessions.map((s) => (
              <li key={s.slug}>
                <Link
                  href={`/enseignement/${course.id}/${s.slug}/`}
                  data-title={s.title}
                  data-cursor="Ouvrir la séance"
                  className="group grid grid-cols-[3rem_1fr] gap-x-4 gap-y-1 py-5 sm:grid-cols-[3rem_1fr_auto]"
                >
                  <span className="num pt-1 text-[15px] text-ink-500">{pad(s.n)}</span>
                  <span>
                    <span className="block text-[clamp(1.15rem,1.6vw,1.4rem)] font-medium leading-snug tracking-[-0.015em] text-ink-900 transition-colors group-hover:text-navy-700">
                      {s.title}
                    </span>
                    <span className="mt-1 block max-w-measure text-[15px] text-ink-600">{s.summary}</span>
                  </span>
                  <span className="num col-start-2 text-[14px] text-ink-500 sm:col-start-auto sm:pt-1 sm:text-right">
                    {s.sections} sections
                    {seen(s.slug) && <span className="ml-3 text-navy-700">Terminée</span>}
                  </span>
                </Link>
              </li>
            ))}
          </ol>
        </div>
      ))}
    </>
  );
}
