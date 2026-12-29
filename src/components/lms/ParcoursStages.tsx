'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';
import { getCourseProgress } from '@/lib/lms-storage';
import type { Parcours } from '@/lib/parcours';

const pad = (n: number) => String(n).padStart(2, '0');

/** The stages of a parcours, with the progress already recorded in each course. */
export default function ParcoursStages({ parcours }: { parcours: Parcours }) {
  const [done, setDone] = useState<Set<string> | null>(null);
  useEffect(() => {
    const found = new Set<string>();
    for (const st of parcours.stages) {
      const lessons = getCourseProgress(st.course.id)?.lessons ?? {};
      for (const x of st.steps) if (lessons[x.slug]?.completed) found.add(`${st.course.id}/${x.slug}`);
    }
    setDone(found);
  }, [parcours]);

  const all = parcours.stages.flatMap((st) => st.steps.map((x) => ({ ...x, key: `${st.course.id}/${x.slug}` })));
  const count = done?.size ?? 0;
  const next = all.find((x) => !done?.has(x.key)) ?? all[0];

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-6 border-b border-ink-900 pb-6">
        <div>
          <h2 className="text-4xl">Étapes</h2>
          <p className="num mt-3 text-[15px] text-ink-600">
            {count > 0 ? `${count} sur ${all.length} chapitres et leçons terminés` : `${all.length} chapitres et leçons`}
          </p>
          <div className="mt-3 h-px w-64 bg-ink-200" aria-hidden>
            <div
              className="h-px origin-left bg-navy-900 transition-transform duration-700"
              style={{ transform: `scaleX(${count / all.length})` }}
            />
          </div>
        </div>
        <Link href={`/enseignement/${next.key}/`} data-title={next.title} data-magnetic className="btn-primary">
          {count === 0 ? 'Commencer le parcours' : count === all.length ? 'Revoir depuis le début' : `Reprendre : ${next.title}`}
        </Link>
      </div>

      <ol>
        {parcours.stages.map((st, i) => {
          const seen = st.steps.filter((x) => done?.has(`${st.course.id}/${x.slug}`)).length;
          return (
            <li key={st.course.id} className="grid gap-x-8 gap-y-6 border-b border-ink-200 py-12 lg:grid-cols-12">
              <div className="lg:col-span-5">
                <p className="num text-[15px] text-steel-700">Étape {i + 1}</p>
                <h3 className="mt-2 text-[28px] leading-tight">{st.title}</h3>
                <p className="mt-3 max-w-measure text-[16px] text-ink-700">{st.goal}</p>
                <p className="mt-5 text-[15px]">
                  <Link
                    href={`/enseignement/${st.course.id}/`}
                    data-title={st.course.title}
                    className="text-navy-700 underline underline-offset-4 hover:text-navy-900"
                  >
                    {st.course.title}
                  </Link>
                </p>
                <p className="num mt-1 text-[14px] text-ink-600">
                  {st.course.level}, {st.range ?? `${st.steps.length} ${st.unit}`}, {st.hours} h
                  {seen > 0 && `, ${seen} sur ${st.steps.length} terminé${seen > 1 ? 's' : ''}`}
                </p>
              </div>
              <ol className="ledger lg:col-span-7">
                {st.steps.map((x) => (
                  <li key={x.slug}>
                    <Link
                      href={`/enseignement/${st.course.id}/${x.slug}/`}
                      data-title={x.title}
                      className="group grid grid-cols-[2.5rem_1fr_auto] gap-x-3 py-3 text-[16px]"
                    >
                      <span className="num text-ink-500">{pad(x.n)}</span>
                      <span className="text-ink-900 transition-colors group-hover:text-navy-700">{x.title}</span>
                      <span className="text-[14px] text-navy-700">{done?.has(`${st.course.id}/${x.slug}`) ? 'Terminé' : ''}</span>
                    </Link>
                  </li>
                ))}
              </ol>
            </li>
          );
        })}
      </ol>
    </>
  );
}
