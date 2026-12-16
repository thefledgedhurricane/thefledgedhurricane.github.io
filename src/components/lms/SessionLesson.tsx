import Link from 'next/link';
import '@/styles/deck-base.css';
import '@/styles/deck-house.css';
import type { DeckCourse } from '@/lib/decks';
import { loadSessionBlocks, loadSessionQuiz, tocOf, type Block, type SectionBlock } from '@/lib/deckLessons';
import DeckQuestion from './DeckQuestion';
import SessionFinish from './SessionFinish';
import SessionToc from './SessionToc';
import StepPlayer from './StepPlayer';

const toneClass: Record<SectionBlock['tone'], string> = {
  '': 'text-ink-500',
  n: 'text-ink-500',
  v: 'text-[#4B3F8F]',
  g: 'text-[#1E6B47]',
  a: 'text-[#7D5310]',
  r: 'text-alert',
};

function Notes({ html }: { html: string }) {
  if (!html) return null;
  return (
    <details className="group mt-6">
      <summary className="inline-flex cursor-pointer list-none items-center gap-2 text-[14px] text-ink-600 hover:text-navy-900 [&::-webkit-details-marker]:hidden">
        <span aria-hidden className="transition-transform duration-300 group-open:rotate-90">›</span>
        Note de l’enseignant
      </summary>
      <div
        className="mt-3 space-y-3 border-l border-steel-300 pl-5 text-[15.5px] leading-relaxed text-ink-700"
        dangerouslySetInnerHTML={{ __html: html }}
      />
    </details>
  );
}

function Heading({ b }: { b: Exclude<Block, { kind: 'chapter' }> }) {
  return (
    <div className="flex flex-wrap items-baseline justify-between gap-x-6 gap-y-1">
      <h3 className="max-w-[34ch] text-[26px] leading-[1.12] lg:text-[30px]">{b.title}</h3>
      {b.tag && (
        <span className={`text-[14px] ${b.kind === 'section' ? toneClass[b.tone] : 'text-[#4B3F8F]'}`}>
          {b.kind === 'quiz' ? 'Question' : b.tag}
        </span>
      )}
    </div>
  );
}

function Body({ html, steps }: { html: string; steps: number }) {
  const body = (
    <div className="lx mt-7">
      <div className="s-body" dangerouslySetInnerHTML={{ __html: html }} />
    </div>
  );
  return steps > 0 ? <StepPlayer steps={steps}>{body}</StepPlayer> : body;
}

export default function SessionLesson({ course, index }: { course: DeckCourse; index: number }) {
  const s = course.sessions[index];
  const blocks = loadSessionBlocks(course.id, s.slug);
  const quiz = loadSessionQuiz(course.id, s.slug);

  return (
    <main>
      <header className="page pb-14 pt-10 lg:pb-20 lg:pt-14">
        <nav aria-label="Fil d’Ariane" className="flex flex-wrap gap-x-2 text-[14px] text-ink-600">
          <Link href="/enseignement/" className="hover:text-navy-900">
            Cours
          </Link>
          <span aria-hidden>/</span>
          <Link href={`/enseignement/${course.id}/`} className="hover:text-navy-900">
            {course.title}
          </Link>
        </nav>
        <div className="mt-10 grid gap-10 lg:grid-cols-12">
          <div className="lg:col-span-8">
            <p className="num text-[15px] text-steel-700">
              {`Chapitre ${s.n} sur ${course.sessions.length}${s.part ? `, ${s.part}` : ''}`}
            </p>
            <h1 className="mt-4 text-[clamp(2.4rem,5vw,4.6rem)] leading-[1.02]">{s.title}</h1>
            <p className="mt-6 max-w-measure text-[19px] leading-relaxed text-ink-700">{s.summary}</p>
          </div>
          <div className="flex flex-col justify-end gap-6 lg:col-span-4">
            <dl className="num grid grid-cols-3 border-t border-ink-900 pt-4 text-[14px]">
              <div>
                <dt className="text-ink-500">Sections</dt>
                <dd className="mt-1 text-2xl text-ink-900">{s.sections}</dd>
              </div>
              <div>
                <dt className="text-ink-500">Corrigés</dt>
                <dd className="mt-1 text-2xl text-ink-900">{s.corrections}</dd>
              </div>
              <div>
                <dt className="text-ink-500">Diapositives</dt>
                <dd className="mt-1 text-2xl text-ink-900">{s.slides}</dd>
              </div>
            </dl>
            {s.deck && (
              <a href={s.deck} target="_blank" rel="noopener" className="btn-quiet self-start">
                Mode présentation
              </a>
            )}
          </div>
        </div>
      </header>

      <div className="page grid gap-10 pb-28 lg:grid-cols-[15rem_minmax(0,1fr)] lg:gap-16">
        <aside className="lg:sticky lg:top-8 lg:max-h-[calc(100vh-4rem)] lg:self-start lg:overflow-y-auto lg:pb-10" data-lenis-prevent>
          <SessionToc
            entries={[...tocOf(blocks), ...(quiz.length ? [{ id: 'quiz-de-seance', title: 'Quiz du chapitre', chapter: true }] : [])]}
          />
        </aside>

        <article id="session-article" className="min-w-0 max-w-[52rem]">
          {blocks.map((b, i) => {
            if (b.kind === 'chapter') {
              return (
                <section key={b.id} id={b.id} className={`scroll-mt-8 ${i === 0 ? '' : 'mt-28'} border-t-2 border-navy-900 pt-8`}>
                  <h2 className="text-[clamp(2rem,3.6vw,3.2rem)]">{b.title}</h2>
                  {b.sub && <p className="mt-4 max-w-measure text-[18px] text-ink-600">{b.sub}</p>}
                </section>
              );
            }
            if (b.kind === 'quiz') {
              return (
                <section key={b.id} id={b.id} className="mt-20 scroll-mt-8">
                  <Heading b={b} />
                  <div className="mt-7">
                    <DeckQuestion q={b} />
                  </div>
                  <Notes html={b.notes} />
                </section>
              );
            }
            return (
              <section key={b.id} id={b.id} className="mt-20 scroll-mt-8 border-t border-ink-200 pt-8">
                {b.folded ? (
                  <details className="group">
                    <summary className="cursor-pointer list-none [&::-webkit-details-marker]:hidden">
                      <Heading b={b} />
                      <span className="mt-5 inline-flex items-center gap-3 text-[15px] font-medium text-navy-800">
                        <span
                          aria-hidden
                          className="grid h-[22px] w-[22px] place-items-center rounded-full border border-current text-[15px] leading-none transition-transform duration-500 ease-house group-open:rotate-45"
                        >
                          +
                        </span>
                        <span className="group-open:hidden">Afficher le corrigé</span>
                        <span className="hidden group-open:inline">Masquer le corrigé</span>
                      </span>
                    </summary>
                    <Body html={b.html} steps={b.steps} />
                    <Notes html={b.notes} />
                  </details>
                ) : (
                  <>
                    <Heading b={b} />
                    <Body html={b.html} steps={b.steps} />
                    <Notes html={b.notes} />
                  </>
                )}
              </section>
            );
          })}

          <SessionFinish course={course} index={index} quiz={quiz} />
        </article>
      </div>
    </main>
  );
}
