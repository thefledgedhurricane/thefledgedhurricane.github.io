'use client';

import Link from 'next/link';
import { useCallback, useEffect, useState } from 'react';
import { getCourseProgress, markLessonCompleted, type CourseProgress } from '@/lib/lms-storage';
import { parts, type DeckCourse, type Session } from '@/lib/decks';
import { makeZip } from '@/lib/zip';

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

/** The PDF of a chapter: its slides, or its reading version. */
const pdfOf = (course: DeckCourse, s: Session) => (s.deck || s.pdf ? `/pdf/${course.id}/${s.slug}.pdf` : null);

function save(blob: Blob, name: string) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}

/**
 * The whole course on one line: a bar per chapter, as wide as its number of sections,
 * grouped by part and filled once the chapter is done.
 */
export function CourseMap({ course }: { course: DeckCourse }) {
  const { seen, seenCount, ready } = useSessionProgress(course);
  return (
    <nav aria-label="Plan du cours">
      <div className="flex flex-wrap items-baseline justify-between gap-x-6 gap-y-1">
        <p className="text-[15px] text-paper">Plan du cours</p>
        <p className="text-[14px] text-navy-300">
          {ready && seenCount > 0
            ? `${seenCount} chapitre${seenCount > 1 ? 's' : ''} sur ${course.sessions.length} terminé${seenCount > 1 ? 's' : ''}`
            : 'Chaque barre est un chapitre, sa largeur suit son nombre de sections'}
        </p>
      </div>
      <div className="mt-5 flex gap-3 sm:gap-4">
        {parts(course).map((p) => (
          <div key={p.part} className="min-w-0" style={{ flexGrow: p.sessions.reduce((n, s) => n + s.sections, 0), flexBasis: 0 }}>
            <ol className="flex gap-[3px]">
              {p.sessions.map((s) => (
                <li key={s.slug} className="min-w-0" style={{ flexGrow: s.sections, flexBasis: 0 }}>
                  <Link
                    href={`/enseignement/${course.id}/${s.slug}/`}
                    data-title={s.title}
                    aria-label={`Chapitre ${s.n} : ${s.title}${seen(s.slug) ? ' (terminé)' : ''}`}
                    className="group block rounded-sm"
                  >
                    <span
                      className={`block h-9 rounded-sm transition-colors duration-300 ${
                        seen(s.slug) ? 'bg-steel-300 group-hover:bg-paper' : 'bg-navy-700 group-hover:bg-navy-500'
                      }`}
                    />
                    <span className="num mt-2 hidden text-[12px] text-navy-300 transition-colors group-hover:text-paper sm:block">
                      {pad(s.n)}
                    </span>
                  </Link>
                </li>
              ))}
            </ol>
            <p className="mt-2 truncate text-[13px] text-navy-200 sm:mt-1" title={p.part}>
              {p.part}
            </p>
          </div>
        ))}
      </div>
    </nav>
  );
}

export default function DeckCourseSessions({ course }: { course: DeckCourse }) {
  const { ready, seen, seenCount } = useSessionProgress(course);
  const next = course.sessions.find((s) => !seen(s.slug)) ?? course.sessions[0];
  const share = seenCount / course.sessions.length;
  const withPdf = course.sessions.filter((s) => pdfOf(course, s));
  const [picked, setPicked] = useState<string[]>([]);
  const [busy, setBusy] = useState('');

  const toggle = (slug: string) => setPicked((p) => (p.includes(slug) ? p.filter((x) => x !== slug) : [...p, slug]));

  async function download(list: Session[], zipName: string) {
    if (list.length === 0 || busy) return;
    try {
      const files = [];
      for (let i = 0; i < list.length; i++) {
        setBusy(`Préparation ${i + 1} sur ${list.length}…`);
        const res = await fetch(pdfOf(course, list[i])!);
        if (!res.ok) throw new Error(String(res.status));
        files.push({ name: `${pad(list[i].n)}-${list[i].slug.replace(/^s\d+-/, '')}.pdf`, data: new Uint8Array(await res.arrayBuffer()) });
      }
      save(makeZip(files), zipName);
      setBusy('');
    } catch {
      setBusy('Échec du téléchargement : réessayez ou téléchargez les chapitres un par un.');
    }
  }

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-6 border-b border-ink-900 pb-6">
        <div>
          <h2 className="text-4xl">Chapitres</h2>
          <p className="num mt-3 text-[15px] text-ink-600">
            {ready ? `${seenCount} sur ${course.sessions.length} terminés` : `${course.sessions.length} chapitres`}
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
          {seenCount === 0 ? 'Commencer le cours' : seenCount === course.sessions.length ? 'Revoir depuis le début' : `Reprendre : chapitre ${next.n}`}
        </Link>
      </div>

      {withPdf.length > 0 && (
        <div className="mt-8 flex flex-wrap items-center gap-x-5 gap-y-3 rounded-2xl bg-ink-50 px-6 py-5 ring-1 ring-inset ring-ink-200">
          <p className="text-[15px] font-medium text-ink-900">Supports en PDF</p>
          <button
            type="button"
            className="text-[15px] text-navy-700 underline underline-offset-4"
            onClick={() => setPicked(picked.length === withPdf.length ? [] : withPdf.map((s) => s.slug))}
          >
            {picked.length === withPdf.length ? 'Tout désélectionner' : 'Tout sélectionner'}
          </button>
          <button
            type="button"
            disabled={picked.length === 0 || !!busy}
            className="btn-primary disabled:opacity-40"
            onClick={() => download(withPdf.filter((s) => picked.includes(s.slug)), `${course.id}-selection.zip`)}
          >
            Télécharger la sélection ({picked.length}) en ZIP
          </button>
          <button
            type="button"
            disabled={!!busy}
            className="text-[15px] text-navy-700 underline underline-offset-4 disabled:opacity-40"
            onClick={() => download(withPdf, `${course.id}-cours-complet.zip`)}
          >
            Tout le cours en ZIP
          </button>
          <p role="status" className="num text-[14px] text-ink-600">{busy}</p>
        </div>
      )}

      {parts(course).map((p) => (
        <div key={p.part} className="grid gap-x-8 border-b border-ink-200 py-10 lg:grid-cols-12">
          <h3 className="text-[15px] font-normal tracking-normal text-ink-600 lg:col-span-3">{p.part}</h3>
          <ol className="ledger lg:col-span-9">
            {p.sessions.map((s) => (
              <li key={s.slug} className="flex items-start gap-3">
                {pdfOf(course, s) ? (
                  <input
                    type="checkbox"
                    aria-label={`Sélectionner le chapitre ${s.n} pour le ZIP`}
                    checked={picked.includes(s.slug)}
                    onChange={() => toggle(s.slug)}
                    className="mt-[1.45rem] h-4 w-4 shrink-0 accent-navy-700"
                  />
                ) : (
                  <span className="w-4 shrink-0" aria-hidden />
                )}
                <Link
                  href={`/enseignement/${course.id}/${s.slug}/`}
                  data-title={s.title}
                  data-cursor="Ouvrir le chapitre"
                  className="group grid min-w-0 flex-1 grid-cols-[3rem_1fr] gap-x-4 gap-y-1 py-5 sm:grid-cols-[3rem_1fr_auto]"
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
                    {seen(s.slug) && <span className="ml-3 text-navy-700">Terminé</span>}
                  </span>
                </Link>
                {pdfOf(course, s) && (
                  <a
                    href={pdfOf(course, s)!}
                    download
                    aria-label={`Télécharger le PDF du chapitre ${s.n}`}
                    className="num mt-5 shrink-0 rounded-full px-3 py-1 text-[13px] text-navy-700 ring-1 ring-inset ring-navy-200 hover:bg-navy-50"
                  >
                    PDF
                  </a>
                )}
              </li>
            ))}
          </ol>
        </div>
      ))}
    </>
  );
}
