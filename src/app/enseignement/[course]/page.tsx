import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import CourseLessons from '@/components/lms/CourseLessons';
import { courses, getCourse, levelLabel, difficultyLabel } from '@/lib/courses';
import { deckCourses, getDeckCourse, deckLevelLabel, sectionCount, correctionCount, type DeckCourse } from '@/lib/decks';
import { TP_COURSE } from '@/lib/tp';
import { share } from '@/lib/share';
import DeckCourseSessions, { CourseMap } from '@/components/lms/DeckCourse';

type Params = { params: Promise<{ course: string }> };

export function generateStaticParams() {
  return [...deckCourses, ...courses].map((c) => ({ course: c.id }));
}

export const dynamicParams = false;

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const id = (await params).course;
  const course = getDeckCourse(id) ?? getCourse(id);
  return course ? share(`course-${course.id}`, course.title, course.description) : {};
}

function DeckCoursePage({ course }: { course: DeckCourse }) {
  const stats = [
    { k: 'Niveau', v: deckLevelLabel[course.level] },
    { k: 'Chapitres', v: course.sessions.length },
    { k: 'Sections', v: sectionCount(course) },
    { k: 'Corrigés', v: correctionCount(course) },
  ];
  return (
    <>
      <Header />
      <main>
        <section className="on-dark bg-navy-900 text-paper">
          <div className="page pb-12 pt-12 lg:pb-16 lg:pt-16">
            <Link href="/enseignement/" className="text-[14px] text-navy-200 hover:text-paper">
              Tous les cours
            </Link>
            <div className="mt-10 grid gap-12 lg:grid-cols-12 lg:gap-10">
              <div className="lg:col-span-7">
                <h1 className="text-[clamp(2.6rem,6vw,5.2rem)] leading-[1.02] text-paper">{course.title}</h1>
                <p className="mt-8 max-w-measure text-lg text-navy-100">{course.description}</p>
                {course.id === TP_COURSE && (
                  <Link href={`/enseignement/${course.id}/tp/`} className="btn-light mt-8">
                    TP corrigés et certificat
                  </Link>
                )}
                <dl className="num mt-10 flex flex-wrap gap-x-10 gap-y-4">
                  {stats.map((s) => (
                    <div key={s.k}>
                      <dt className="text-[13px] text-navy-300">{s.k}</dt>
                      <dd className="mt-1 text-xl text-paper">{s.v}</dd>
                    </div>
                  ))}
                </dl>
              </div>
              {course.prerequisites && course.prerequisites.length > 0 && (
                <aside
                  aria-labelledby="prerequis"
                  className="h-fit rounded-2xl bg-navy-800 p-7 ring-1 ring-inset ring-navy-600 lg:col-span-4 lg:col-start-9 lg:mt-3"
                >
                  <h2 id="prerequis" className="text-2xl text-paper">
                    Prérequis
                  </h2>
                  <ul className="mt-5 space-y-4">
                    {course.prerequisites.map((p) => (
                      <li key={p} className="border-l-2 border-steel-300 pl-4 text-[16px] leading-snug text-navy-50">
                        {p}
                      </li>
                    ))}
                  </ul>
                </aside>
              )}
            </div>
          </div>
          <div className="bg-navy-950">
            <div className="page py-8">
              <CourseMap course={course} />
            </div>
          </div>
        </section>
        <section className="page pb-24 pt-16 lg:pt-20">
          <DeckCourseSessions course={course} />
        </section>
      </main>
      <Footer />
    </>
  );
}

export default async function CoursePage({ params }: Params) {
  const id = (await params).course;
  const deck = getDeckCourse(id);
  if (deck) return <DeckCoursePage course={deck} />;
  const course = getCourse(id);
  if (!course) notFound();

  return (
    <>
      <Header />
      <main>
        <section className="page py-16 lg:py-24">
          <Link href="/enseignement/" className="text-[14px] text-ink-600 hover:text-navy-900">
            Tous les cours
          </Link>
          <div className="mt-10 grid gap-10 lg:grid-cols-12">
            <div className="lg:col-span-7">
              <h1 className="text-5xl leading-[1.02] lg:text-7xl">{course.title}</h1>
              <p className="mt-6 text-2xl text-ink-600">{course.subtitle}</p>
              <p className="mt-8 max-w-measure text-ink-700">{course.description}</p>
            </div>
            <dl className="num flex h-fit flex-wrap gap-x-10 gap-y-4 border-t border-steel-400 pt-6 lg:col-span-4 lg:col-start-9 lg:mt-4">
              <div>
                <dt className="text-[13px] text-ink-600">Niveau</dt>
                <dd className="mt-1 text-xl text-navy-900">{levelLabel[course.level]}</dd>
              </div>
              <div>
                <dt className="text-[13px] text-ink-600">Leçons</dt>
                <dd className="mt-1 text-xl text-navy-900">{course.lessons.length}</dd>
              </div>
              <div>
                <dt className="text-[13px] text-ink-600">Durée</dt>
                <dd className="mt-1 text-xl text-navy-900">{course.estimatedHours} h</dd>
              </div>
            </dl>
          </div>
        </section>

        <section className="border-y border-ink-300 bg-ink-50 py-16">
          <div className="page grid gap-12 lg:grid-cols-2 lg:gap-20">
            <div>
              <h2 className="text-2xl text-ink-700">À la fin du cours, vous saurez</h2>
              <ul className="ledger mt-4">
                {course.learningOutcomes.map((o) => (
                  <li key={o} className="py-3 text-[16px]">{o}</li>
                ))}
              </ul>
            </div>
            {course.prerequisites && course.prerequisites.length > 0 && (
              <div>
                <h2 className="text-2xl text-ink-700">Prérequis</h2>
                <ul className="ledger mt-4">
                  {course.prerequisites.map((p) => (
                    <li key={p} className="py-3 text-[16px]">{p}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </section>

        <section className="page py-20">
          <CourseLessons course={course} />
        </section>

        {course.projectIdeas && course.projectIdeas.length > 0 && (
          <section className="on-dark bg-navy-900 py-20 text-paper">
            <div className="page">
              <h2 className="text-4xl text-paper">Pour aller plus loin</h2>
              <ul className="ledger mt-10 grid">
                {course.projectIdeas.map((p) => (
                  <li key={p.title} className="grid gap-2 py-6 sm:grid-cols-[1fr_2fr_auto] sm:gap-8">
                    <span className="text-[22px] text-paper">{p.title}</span>
                    <span className="text-navy-100">{p.description}</span>
                    <span className="text-[14px] text-steel-300">
                      {difficultyLabel[p.difficulty as keyof typeof difficultyLabel] ?? p.difficulty}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          </section>
        )}
      </main>
      <Footer />
    </>
  );
}
