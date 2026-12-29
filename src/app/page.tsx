import Link from 'next/link';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import ContactForm from '@/components/ContactForm';
import Intro from '@/components/motion/Intro';
import Reveal from '@/components/motion/Reveal';
import ImageReveal from '@/components/motion/ImageReveal';
import HeroName from '@/components/motion/HeroName';
import Rows from '@/components/motion/Rows';
import CountUp from '@/components/motion/CountUp';
import Statement from '@/components/motion/Statement';
import LearningMotion from '@/components/motion/LearningMotion';
import ParticleWorld from '@/components/world/ParticleWorld';
import PublicationsRecord from '@/components/PublicationsRecord';
import { person, experience, education, publications, totalCitations, hIndex } from '@/lib/profile';
import { courses, levelLabel, totalLessons } from '@/lib/courses';
import { deckCourses, deckLevelLabel, totalSessions } from '@/lib/decks';

export default function Home() {
  return (
    <>
      <Intro />
      <Header overlay />
      <ParticleWorld />
      <main id="contenu">
        {/* ——— Hero ——— */}
        <section className="page relative flex min-h-[100svh] flex-col justify-start gap-10 pb-10 pt-24 lg:justify-between lg:gap-12 lg:pb-12 lg:pt-28">
          {/* Raw, unlabelled time series drawn by the particle world (desktop) */}
          <div data-world="series" aria-hidden className="pointer-events-none absolute left-[45%] right-[28.5%] top-[14%] hidden h-[30%] lg:block" />
          <div className="grid grid-cols-12 gap-x-6 gap-y-10">
            <div className="col-span-12 sm:col-span-7 lg:col-span-5">
              <Reveal as="p" onLoad className="text-[15px] text-ink-600">
                {person.title}. Maître de conférences en IA et développement avancé, Université Mohammed Premier
              </Reveal>
              <Reveal as="p" onLoad delay={0.15} className="mt-6 max-w-measure text-[clamp(1.15rem,1.5vw,1.35rem)] leading-snug tracking-[-0.01em] text-ink-900">
                {person.pitch}
              </Reveal>
              <dl className="num mt-10 grid grid-cols-4 gap-5">
                {[
                  { k: 'Publications', v: publications.length },
                  { k: 'Citations Scopus', v: totalCitations },
                  { k: 'Indice h Scopus', v: hIndex },
                  { k: 'Chapitres et leçons en ligne', v: totalLessons() + totalSessions() },
                ].map((s) => (
                  <div key={s.k} className="border-t border-ink-200 pt-3">
                    <CountUp value={s.v} className="text-[clamp(1.8rem,2.6vw,2.6rem)] font-medium leading-none tracking-[-0.04em] text-navy-900" />
                    <dt className="mt-1 text-[13px] text-ink-500">{s.k}</dt>
                  </div>
                ))}
              </dl>
            </div>
            <ImageReveal
              src="/portrait-academique.jpg"
              alt="Portrait d’Ihababdelbasset Annaki"
              className="col-span-7 aspect-[4/5] sm:col-span-4 lg:col-span-3 lg:col-start-10"
            />
          </div>
          <div className="max-lg:order-first">
            <HeroName first="Ihababdelbasset" last="Annaki" />
          </div>
        </section>

        <Statement />

        <div className="relative">
          <div data-world="none" className="hidden" />
          <LearningMotion />
        </div>

        {/* ——— Publications ——— */}
        <section id="publications" className="scroll-mt-4 border-t border-ink-200 py-24 lg:py-36">
          <div className="page">
            <div className="grid grid-cols-12 gap-6">
              <div className="col-span-12 lg:col-span-5">
                <Reveal as="h2" className="text-[clamp(2.5rem,6vw,5.5rem)]">
                  Publications
                </Reveal>
                <p className="mt-8 max-w-md text-ink-600">
                  Treize publications entre 2021 et 2026. Le cœur : apprentissage de représentations et clustering de
                  séries temporelles, appliqués à la navigation humaine en réalité virtuelle. Plus récemment : apprentissage par
                  renforcement et IA appliquée à l’entreprise.
                </p>
              </div>
              {/* The sorted series land in a latent space as three clusters (desktop) */}
              <figure className="col-span-7 col-start-6 hidden lg:block">
                <div data-world="clusters" data-world-tint="1" aria-hidden className="h-[340px] w-full" />
                <figcaption className="mt-2 text-center text-[12px] text-ink-500">
                  Illustration : un espace latent où trois groupes apparaissent sans étiquettes
                </figcaption>
              </figure>
            </div>
            <PublicationsRecord />
          </div>
        </section>

        {/* ——— Career ——— */}
        <section id="parcours" className="scroll-mt-4 bg-ink-50 py-24 lg:py-36">
          <div data-world="none" className="hidden" />
          <div className="page">
            <Reveal as="h2" className="text-[clamp(2.5rem,6vw,5.5rem)]">
              Parcours
            </Reveal>
            <div className="mt-16 grid gap-16 lg:grid-cols-2 lg:gap-24">
              <div>
                <h3 className="text-[15px] font-normal tracking-normal text-ink-600">Expérience</h3>
                <Rows className="ledger mt-4 border-t border-ink-900 [--rule-color:#15171B]">
                  {experience.map((r) => (
                    <li key={r.org + r.position} className="py-7">
                      <div className="flex flex-wrap items-baseline justify-between gap-x-6">
                        <p className="text-[22px] font-medium tracking-[-0.02em] text-ink-900">{r.position}</p>
                        <p className="num text-[14px] text-ink-500">{r.period}</p>
                      </div>
                      <p className="mt-1 text-[15px] text-navy-600">
                        {r.org}, {r.place}
                      </p>
                      <p className="mt-3 max-w-measure text-[15px] text-ink-700">{r.summary}</p>
                    </li>
                  ))}
                </Rows>
              </div>
              <div>
                <h3 className="text-[15px] font-normal tracking-normal text-ink-600">Formation</h3>
                <Rows className="ledger mt-4 border-t border-ink-900 [--rule-color:#15171B]">
                  {education.map((d) => (
                    <li key={d.school} className="py-7">
                      <div className="flex flex-wrap items-baseline justify-between gap-x-6">
                        <p className="text-[22px] font-medium tracking-[-0.02em] text-ink-900">{d.school}</p>
                        <p className="num text-[14px] text-ink-500">{d.period}</p>
                      </div>
                      <p className="mt-1 text-[15px] text-ink-700">{d.degree}</p>
                      {d.note && <p className="mt-1 text-[15px] text-navy-600">{d.note}</p>}
                    </li>
                  ))}
                </Rows>
              </div>
            </div>
          </div>
        </section>

        {/* ——— Teaching ——— */}
        <section className="on-dark bg-navy-900 py-24 text-paper lg:py-36">
          <div className="page grid gap-14 lg:grid-cols-12">
            <div className="lg:col-span-4">
              <Reveal as="h2" className="text-[clamp(2.5rem,4.4vw,4.4rem)] text-paper">
                Enseignement
              </Reveal>
              <p className="mt-8 max-w-sm text-navy-200">
                Vingt-sept cours en accès libre, écrits pour mes étudiants : vingt et un cours complets,
                chapitre par chapitre, et six parcours guidés avec quiz.
              </p>
              <Link href="/enseignement/" data-magnetic className="btn-light mt-10">
                Ouvrir les cours
              </Link>
              <div data-world="network" data-world-tone="light" aria-hidden className="mt-16 hidden h-[220px] w-full lg:block" />
            </div>
            <Rows as="ul" className="ledger border-y border-navy-700 [--rule-color:#132E55] lg:col-span-7 lg:col-start-6">
              {deckCourses.map((c) => (
                <li key={c.id}>
                  <Link
                    href={`/enseignement/${c.id}/`}
                    data-cursor="Ouvrir le cours"
                    data-title={c.title}
                    className="group grid gap-1 py-5 sm:grid-cols-[1fr_auto] sm:items-baseline sm:gap-8"
                  >
                    <span className="text-[clamp(1.2rem,1.8vw,1.6rem)] font-medium tracking-[-0.02em] text-paper transition-transform duration-500 ease-house group-hover:translate-x-2">
                      {c.title}
                    </span>
                    <span className="num text-[14px] text-navy-300">
                      {deckLevelLabel[c.level]}, {c.sessions.length} chapitres
                    </span>
                  </Link>
                </li>
              ))}
              {courses.map((c) => (
                <li key={c.id}>
                  <Link
                    href={`/enseignement/${c.id}/`}
                    data-cursor="Ouvrir le cours"
                    data-title={c.title}
                    className="group grid gap-1 py-5 sm:grid-cols-[1fr_auto] sm:items-baseline sm:gap-8"
                  >
                    <span className="text-[clamp(1.2rem,1.8vw,1.6rem)] font-medium tracking-[-0.02em] text-paper transition-transform duration-500 ease-house group-hover:translate-x-2">
                      {c.title}
                    </span>
                    <span className="num text-[14px] text-navy-300">
                      {levelLabel[c.level]}, {c.lessons.length} leçons, {c.estimatedHours} h
                    </span>
                  </Link>
                </li>
              ))}
            </Rows>
          </div>
        </section>

        {/* ——— Contact ——— */}
        <section id="contact" className="on-dark scroll-mt-4 bg-navy-950 py-24 text-paper lg:py-36">
          <div className="page grid gap-14 lg:grid-cols-12">
            <div className="lg:col-span-5">
              <Reveal as="h2" className="text-[clamp(2.5rem,5vw,5rem)] text-paper">
                Travaillons ensemble
              </Reveal>
              <p className="mt-8 max-w-sm text-navy-200">
                Collaboration de recherche, mission de conseil en IA ou intervention : décrivez votre projet en quelques
                lignes.
              </p>
              <div data-world="field" data-world-tone="light" data-world-opacity="0.45" aria-hidden className="mt-16 hidden h-[200px] w-full lg:block" />
            </div>
            <div className="lg:col-span-6 lg:col-start-7">
              <ContactForm />
            </div>
          </div>
        </section>
      </main>
      <Footer />
    </>
  );
}
