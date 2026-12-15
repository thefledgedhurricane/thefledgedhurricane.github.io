'use client';

import { useEffect, useRef, useState } from 'react';
import Rows from './motion/Rows';
import { getGsap, prefersReducedMotion } from './motion/gsap';
import { publicationUrl, publications, topics, type Topic } from '@/lib/profile';

const colorOf = Object.fromEntries(topics.map((t) => [t.id, t.color])) as Record<Topic, string>;
const labelOf = Object.fromEntries(topics.map((t) => [t.id, t.label])) as Record<Topic, string>;
const order = Object.fromEntries(topics.map((t, i) => [t.id, i])) as Record<Topic, number>;

const firstYear = Math.min(...publications.map((p) => p.year));
const lastYear = Math.max(...publications.map((p) => p.year));
const years = Array.from({ length: lastYear - firstYear + 1 }, (_, i) => firstYear + i);
const byYear = years.map((y) =>
  publications.filter((p) => p.year === y).sort((a, b) => order[a.topic] - order[b.topic]),
);
const tallest = Math.max(...byYear.map((c) => c.length));

/**
 * The publication record: one dot per paper, by year and coloured by theme, with theme filters
 * that also filter the list below. The list is the table view of the chart.
 */
export default function PublicationsRecord() {
  const [active, setActive] = useState<Topic | null>(null);
  const [hovered, setHovered] = useState<string | null>(null);
  const chart = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (prefersReducedMotion()) return;
    const { gsap } = getGsap();
    const ctx = gsap.context(() => {
      gsap.from('[data-dot]', {
        scale: 0,
        duration: 0.6,
        ease: 'back.out(2)',
        stagger: { each: 0.035, from: 'start' },
        scrollTrigger: { trigger: chart.current, start: 'top 80%' },
      });
    }, chart);
    return () => ctx.revert();
  }, []);

  useEffect(() => {
    getGsap().ScrollTrigger.refresh();
  }, [active]);

  const shown = (t: Topic) => !active || active === t;
  const count = (t: Topic) => publications.filter((p) => p.topic === t).length;

  return (
    <>
      <div className="mt-16 grid grid-cols-12 gap-x-6 gap-y-12 border-t border-ink-200 pt-10">
        <div role="group" aria-label="Filtrer par thème" className="col-span-12 flex flex-col lg:col-span-5">
          <button
            type="button"
            aria-pressed={!active}
            onClick={() => setActive(null)}
            className={`flex items-baseline justify-between border-b border-ink-200 py-3 text-left text-[15px] transition-colors ${
              active ? 'text-ink-500 hover:text-ink-900' : 'text-ink-900'
            }`}
          >
            <span>Toutes les publications</span>
            <span className="num">{publications.length}</span>
          </button>
          {topics.map((t) => (
            <button
              key={t.id}
              type="button"
              aria-pressed={active === t.id}
              onClick={() => setActive(active === t.id ? null : t.id)}
              className={`group flex items-center gap-3 border-b border-ink-200 py-3 text-left text-[15px] transition-[opacity,color] ${
                shown(t.id) ? 'text-ink-900' : 'text-ink-500 opacity-60 hover:opacity-100'
              }`}
            >
              <span
                aria-hidden
                className="h-2.5 w-2.5 shrink-0 rounded-full transition-transform duration-300 group-hover:scale-150"
                style={{ background: t.color }}
              />
              <span className="flex-1">{t.label}</span>
              <span className="num">{count(t.id)}</span>
            </button>
          ))}
        </div>

        <figure className="col-span-12 lg:col-span-6 lg:col-start-7">
          <div ref={chart} className="flex items-end gap-2 border-b border-ink-900 sm:gap-4">
            {byYear.map((col, i) => (
              <div key={years[i]} className="flex flex-1 flex-col items-center">
                <span className="num mb-2 text-[12px] text-ink-500">{col.length || ''}</span>
                <div
                  className="flex flex-col-reverse items-center gap-1 pb-2"
                  style={{ minHeight: `${tallest * 30}px` }}
                >
                  {col.map((p) => (
                    <a
                      key={p.title}
                      data-dot
                      href={publicationUrl(p)}
                      data-cursor={p.title.length > 70 ? `${p.title.slice(0, 68)}…` : p.title}
                      aria-label={`${p.year}, ${labelOf[p.topic]} : ${p.title}`}
                      onPointerEnter={() => setHovered(p.title)}
                      onPointerLeave={() => setHovered(null)}
                      className="block rounded-full p-[3px]"
                    >
                      <span
                        className={`block h-[18px] w-[18px] rounded-full ring-2 ring-paper transition-[transform,background-color] duration-300 ${
                          hovered === p.title ? 'scale-[1.6]' : ''
                        }`}
                        style={{ background: shown(p.topic) ? colorOf[p.topic] : '#DADCE0' }}
                      />
                    </a>
                  ))}
                </div>
              </div>
            ))}
          </div>
          <div className="mt-2 flex gap-2 sm:gap-4">
            {years.map((y) => (
              <span key={y} className="num flex-1 text-center text-[13px] text-ink-600">
                {y}
              </span>
            ))}
          </div>
          <figcaption className="mt-4 text-[12px] text-ink-500">
            Une pastille par publication, colorée par thème. Survolez pour lire le titre, cliquez pour ouvrir l’article.
          </figcaption>
        </figure>
      </div>

      <Rows className="ledger mt-16 border-y border-ink-900 [--rule-color:#15171B]">
        {publications.map((p) => (
          <li key={p.title} className={shown(p.topic) ? '' : 'hidden'}>
            <a
              href={publicationUrl(p)}
              data-cursor={p.citations > 0 ? `Lire l’article, ${p.citations} citation${p.citations > 1 ? 's' : ''}` : 'Lire l’article'}
              onPointerEnter={() => setHovered(p.title)}
              onPointerLeave={() => setHovered(null)}
              className={`group grid grid-cols-12 gap-x-6 gap-y-1 py-6 transition-colors hover:bg-ink-50 ${
                hovered === p.title ? 'bg-ink-50' : ''
              }`}
            >
              <span className="num col-span-2 flex items-baseline gap-2.5 text-[15px] text-ink-500 lg:col-span-1">
                <span aria-hidden className="h-2 w-2 shrink-0 translate-y-[-1px] rounded-full" style={{ background: colorOf[p.topic] }} />
                {p.year}
              </span>
              <span className="col-span-10 text-[clamp(1.05rem,1.5vw,1.3rem)] font-medium leading-snug tracking-[-0.015em] text-ink-900 transition-colors group-hover:text-navy-700 lg:col-span-7">
                {p.title}
              </span>
              <span className="col-span-10 col-start-3 text-[14px] text-ink-600 lg:col-span-3 lg:col-start-auto">
                <span className="block">
                  {p.kind === 'Article' ? 'Article, ' : ''}
                  {p.venue}
                </span>
                <span className="mt-1 block text-[13px] text-ink-500">{labelOf[p.topic]}</span>
              </span>
              <span className="num col-span-10 col-start-3 text-[14px] text-ink-600 lg:col-span-1 lg:col-start-auto lg:text-right">
                {p.citations > 0 ? `${p.citations} cit.` : ''}
              </span>
            </a>
          </li>
        ))}
      </Rows>
    </>
  );
}
