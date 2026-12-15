'use client';

import Link from 'next/link';
import dynamic from 'next/dynamic';
import { useEffect, useState } from 'react';
import Markdown, { CodeBlock } from './Markdown';
import Quiz from './Quiz';
import { colabUrl, difficultyLabel, type Course } from '@/lib/courses';
import { useProgress } from '@/lib/useProgress';

const courseLanguage: Record<string, string> = { 'langage-c': 'c', 'sql-databases': 'sql', 'developpement-web': 'javascript' };

const InteractiveDemo = dynamic(() => import('@/components/interactive/InteractiveDemo'), {
  ssr: false,
  loading: () => <p className="py-10 text-center text-ink-600">Chargement de la démonstration…</p>,
});

export default function LessonClient({ course, index }: { course: Course; index: number }) {
  const lesson = course.lessons[index];
  const prev = course.lessons[index - 1];
  const next = course.lessons[index + 1];
  const { ready, done, unlocked, complete, completedCount } = useProgress(course);
  const [tocOpen, setTocOpen] = useState(false);

  useEffect(() => setTocOpen(false), [lesson.id]);

  const hasQuiz = !!lesson.quiz?.length;
  const finished = ready && done(lesson.id);
  const open = !ready || unlocked(index);
  const blocker = course.lessons.findIndex((l) => !done(l.id));

  const toc = (
    <nav aria-label="Leçons du cours">
      <Link href={`/enseignement/${course.id}/`} className="text-xl leading-snug text-navy-900 hover:text-steel-700">
        {course.title}
      </Link>
      <div className="mt-4 h-px bg-ink-300">
        <div
          className="h-px bg-steel-500 transition-[width] duration-500"
          style={{ width: `${(completedCount / course.lessons.length) * 100}%` }}
        />
      </div>
      <p className="num mt-2 text-[13px] text-ink-600">
        {completedCount} sur {course.lessons.length} terminées
      </p>
      <ol className="mt-6 space-y-1">
        {course.lessons.map((l, i) => {
          const current = i === index;
          const reachable = !ready || unlocked(i);
          const label = (
            <>
              <span className="num w-5 shrink-0 text-steel-600">{ready && done(l.id) ? '✓' : i + 1}</span>
              <span>{l.title}</span>
            </>
          );
          return (
            <li key={l.id}>
              {reachable ? (
                <Link
                  href={`/enseignement/${course.id}/${l.id}/`}
                  aria-current={current ? 'page' : undefined}
                  className={`flex gap-3 border-l py-2 pl-4 text-[15px] leading-snug transition-colors ${
                    current ? 'border-steel-500 text-navy-900' : 'border-transparent text-ink-600 hover:text-navy-900'
                  }`}
                >
                  {label}
                </Link>
              ) : (
                <span className="flex gap-3 border-l border-transparent py-2 pl-4 text-[15px] leading-snug text-ink-400">
                  {label}
                </span>
              )}
            </li>
          );
        })}
      </ol>
    </nav>
  );

  if (!open) {
    const target = course.lessons[blocker];
    return (
      <main className="page py-24">
        <div className="max-w-measure">
          <h1 className="text-4xl">{lesson.title}</h1>
          <p className="mt-6 text-ink-700">
            Cette leçon s’ouvre quand les précédentes sont terminées. Reprenez à « {target.title} ».
          </p>
          <Link href={`/enseignement/${course.id}/${target.id}/`} className="btn-primary mt-8">
            Aller à la leçon {blocker + 1}
          </Link>
        </div>
      </main>
    );
  }

  return (
    <div className="page grid gap-12 py-12 lg:grid-cols-[17rem_1fr] lg:gap-16 lg:py-16">
      <aside className="lg:sticky lg:top-8 lg:max-h-[calc(100vh-4rem)] lg:self-start lg:overflow-y-auto">
        <button
          type="button"
          className="btn-quiet w-full lg:hidden"
          aria-expanded={tocOpen}
          onClick={() => setTocOpen((o) => !o)}
        >
          {tocOpen ? 'Masquer le sommaire' : `Sommaire du cours (${index + 1}/${course.lessons.length})`}
        </button>
        <div className={`${tocOpen ? 'mt-6 block' : 'hidden'} lg:block`}>{toc}</div>
      </aside>

      <main className="min-w-0 max-w-[46rem]">
        <p className="num text-[15px] text-steel-700">
          Leçon {index + 1} sur {course.lessons.length}, {lesson.estimatedMinutes} min
        </p>
        <h1 className="mt-3 text-4xl leading-[1.05] lg:text-6xl">{lesson.title}</h1>
        <p className="mt-6 text-[19px] leading-relaxed text-ink-700">{lesson.description}</p>

        {lesson.objectives.length > 0 && (
          <div className="mt-10 border-l-2 border-steel-400 pl-6">
            <h2 className="text-xl text-ink-700">Objectifs</h2>
            <ul className="mt-3 space-y-1.5 text-[16px]">
              {lesson.objectives.map((o) => (
                <li key={o}>{o}</li>
              ))}
            </ul>
          </div>
        )}

        {lesson.notebookUrl && (
          <div className="mt-10 flex flex-col gap-4 bg-navy-900 p-6 text-paper sm:flex-row sm:items-center sm:justify-between">
            <p className="text-navy-100">
              <span className="block text-xl text-paper">Travaux pratiques</span>
              Un notebook prêt à exécuter dans Google Colab.
            </p>
            <a href={colabUrl(lesson.notebookUrl)} target="_blank" rel="noopener noreferrer" className="btn-light shrink-0">
              Ouvrir dans Colab
            </a>
          </div>
        )}

        {lesson.sections.map((s) => (
          <section key={s.id} className="mt-16">
            <h2 className="border-t border-ink-300 pt-8 text-3xl lg:text-4xl">{s.title}</h2>
            <div className="mt-6">
              <Markdown>{s.content}</Markdown>
            </div>
            {s.codeExamples?.map((ex) => (
              <div key={ex.title}>
                <CodeBlock code={ex.code} language={ex.language} title={ex.title} />
                {ex.explanation && <p className="-mt-4 mb-8 text-[15px] text-ink-600">{ex.explanation}</p>}
              </div>
            ))}
            {s.keyTakeaways && s.keyTakeaways.length > 0 && (
              <div className="mt-8 bg-ink-200/60 px-6 py-5">
                <h3 className="font-sans text-[15px] font-semibold text-navy-900">À retenir</h3>
                <ul className="mt-2 list-disc space-y-1 pl-5 text-[16px] marker:text-navy-400">
                  {s.keyTakeaways.map((k) => (
                    <li key={k}>{k}</li>
                  ))}
                </ul>
              </div>
            )}
          </section>
        ))}

        {lesson.type === 'interactive' && (
          <section className="mt-16">
            <h2 className="border-t border-ink-300 pt-8 text-3xl">Démonstration interactive</h2>
            <div className="mt-6 border border-ink-300 bg-white">
              <InteractiveDemo category={lesson.interactiveCategory ?? 'all'} className="!bg-transparent !shadow-none" />
            </div>
          </section>
        )}

        {lesson.practiceExercises && lesson.practiceExercises.length > 0 && (
          <section className="mt-16">
            <h2 className="border-t border-ink-300 pt-8 text-3xl">Exercices</h2>
            <ol className="mt-6 space-y-10">
              {lesson.practiceExercises.map((ex, i) => (
                <li key={ex.title}>
                  <div className="flex flex-wrap items-baseline justify-between gap-4">
                    <h3 className="text-2xl">
                      <span className="num text-steel-600">{i + 1}.</span> {ex.title}
                    </h3>
                    <span className="text-[14px] text-ink-600">{difficultyLabel[ex.difficulty]}</span>
                  </div>
                  <p className="mt-3">{ex.description}</p>
                  {ex.hints && ex.hints.length > 0 && (
                    <details className="mt-4 text-[16px]">
                      <summary className="cursor-pointer text-navy-800 underline decoration-steel-400 underline-offset-4">
                        Voir les indices
                      </summary>
                      <ul className="mt-2 list-disc pl-5 text-ink-700">
                        {ex.hints.map((h) => (
                          <li key={h}>{h}</li>
                        ))}
                      </ul>
                    </details>
                  )}
                  {ex.solution && (
                    <details className="mt-3 text-[16px]">
                      <summary className="cursor-pointer text-navy-800 underline decoration-steel-400 underline-offset-4">
                        Voir une solution
                      </summary>
                      <CodeBlock code={ex.solution} language={courseLanguage[course.id] ?? "python"} title="Solution" />
                    </details>
                  )}
                </li>
              ))}
            </ol>
          </section>
        )}

        {lesson.cheatSheet && (
          <details className="mt-16 border-t border-ink-300 pt-8">
            <summary className="cursor-pointer text-3xl text-navy-900">Aide-mémoire</summary>
            <pre className="mt-6 whitespace-pre-wrap bg-ink-200/60 p-6 font-mono text-[14px] leading-relaxed">
              {lesson.cheatSheet}
            </pre>
          </details>
        )}

        {lesson.references && lesson.references.length > 0 && (
          <section className="mt-16">
            <h2 className="border-t border-ink-300 pt-8 text-3xl">Pour approfondir</h2>
            <ul className="mt-6 space-y-2">
              {lesson.references.map((r) => (
                <li key={r.url}>
                  <a href={r.url} target="_blank" rel="noopener noreferrer" className="link">
                    {r.title}
                  </a>
                </li>
              ))}
            </ul>
          </section>
        )}

        <section className="mt-16 border-t-2 border-navy-900 pt-10">
          {hasQuiz ? (
            <Quiz key={lesson.id} questions={lesson.quiz!} passed={finished} onPass={(score) => complete(lesson.id, score)} />
          ) : (
            <div className="flex flex-wrap items-center justify-between gap-4">
              <p className="text-ink-700">
                {finished ? 'Leçon terminée.' : 'Pas de quiz pour cette leçon. Marquez-la comme terminée pour continuer.'}
              </p>
              {!finished && (
                <button type="button" className="btn-primary" onClick={() => complete(lesson.id)}>
                  Marquer comme terminée
                </button>
              )}
            </div>
          )}
        </section>

        <nav className="mt-16 grid gap-4 border-t border-ink-300 pt-8 sm:grid-cols-2" aria-label="Leçon précédente et suivante">
          <div>
            {prev && (
              <Link href={`/enseignement/${course.id}/${prev.id}/`} className="group block">
                <span className="text-[14px] text-ink-600">Précédente</span>
                <span className="block text-xl text-navy-900 group-hover:text-steel-700">{prev.title}</span>
              </Link>
            )}
          </div>
          <div className="sm:text-right">
            {next &&
              (finished ? (
                <Link href={`/enseignement/${course.id}/${next.id}/`} className="group block">
                  <span className="text-[14px] text-ink-600">Suivante</span>
                  <span className="block text-xl text-navy-900 group-hover:text-steel-700">{next.title}</span>
                </Link>
              ) : (
                <p className="text-[15px] text-ink-600">
                  {hasQuiz ? 'Réussissez le quiz pour ouvrir la leçon suivante.' : 'Terminez cette leçon pour ouvrir la suivante.'}
                </p>
              ))}
            {!next && finished && (
              <Link href={`/enseignement/${course.id}/`} className="group block">
                <span className="text-[14px] text-ink-600">Cours terminé</span>
                <span className="block text-xl text-navy-900 group-hover:text-steel-700">Retour au sommaire</span>
              </Link>
            )}
          </div>
        </nav>
      </main>
    </div>
  );
}
