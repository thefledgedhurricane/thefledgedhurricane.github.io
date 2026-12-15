'use client';

import { useEffect, useState } from 'react';
import type { TocEntry } from '@/lib/deckLessons';

function goTo(id: string) {
  const el = document.getElementById(id);
  if (!el) return;
  const lenis = (window as unknown as { __lenis?: { scrollTo: (t: HTMLElement, o?: object) => void } }).__lenis;
  if (lenis) lenis.scrollTo(el, { offset: -24 });
  else el.scrollIntoView({ behavior: 'smooth', block: 'start' });
  history.replaceState(null, '', `#${id}`);
}

/** The session's contents, following the reader; plus a reading-progress rule. */
export default function SessionToc({ entries }: { entries: TocEntry[] }) {
  const [active, setActive] = useState<string>(entries[0]?.id ?? '');
  const [open, setOpen] = useState(false);
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    const targets = entries.map((e) => document.getElementById(e.id)).filter(Boolean) as HTMLElement[];
    const onScroll = () => {
      const line = window.innerHeight * 0.3;
      let current = targets[0]?.id ?? '';
      for (const t of targets) {
        if (t.getBoundingClientRect().top <= line) current = t.id;
        else break;
      }
      setActive(current);
      const article = document.getElementById('session-article');
      if (article) {
        const r = article.getBoundingClientRect();
        const total = r.height - window.innerHeight;
        setProgress(Math.min(1, Math.max(0, total > 0 ? -r.top / total : 1)));
      }
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    return () => {
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', onScroll);
    };
  }, [entries]);

  const activeIndex = entries.findIndex((e) => e.id === active);
  const sections = entries.filter((e) => !e.chapter).length;
  const doneSections = entries.slice(0, activeIndex + 1).filter((e) => !e.chapter).length;

  const list = (
    <ol className="space-y-px">
      {entries.map((e) => {
        const current = e.id === active;
        return (
          <li key={e.id}>
            <a
              href={`#${e.id}`}
              onClick={(ev) => {
                ev.preventDefault();
                setOpen(false);
                goTo(e.id);
              }}
              aria-current={current ? 'location' : undefined}
              className={
                e.chapter
                  ? `mt-5 block pb-1 text-[14px] font-medium leading-snug ${current ? 'text-navy-900' : 'text-ink-900 hover:text-navy-700'}`
                  : `block border-l py-[5px] pl-3 text-[13.5px] leading-snug transition-colors ${
                      current ? 'border-navy-900 text-navy-900' : 'border-ink-200 text-ink-500 hover:text-ink-900'
                    }`
              }
            >
              {e.title}
            </a>
          </li>
        );
      })}
    </ol>
  );

  return (
    <>
      <div className="fixed inset-x-0 top-0 z-50 h-[2px] bg-transparent" aria-hidden>
        <div className="h-full origin-left bg-navy-900" style={{ transform: `scaleX(${progress})` }} />
      </div>

      <nav aria-label="Dans cette séance">
        <button
          type="button"
          className="btn-quiet w-full lg:hidden"
          aria-expanded={open}
          onClick={() => setOpen((o) => !o)}
        >
          {open ? 'Masquer le sommaire' : `Sommaire de la séance (${doneSections}/${sections})`}
        </button>
        <div className={`${open ? 'mt-4 block' : 'hidden'} lg:block`}>
          <p className="num hidden text-[13px] text-ink-500 lg:block">
            {doneSections} sur {sections} sections
          </p>
          <div className="mt-2 hidden h-px bg-ink-200 lg:block" aria-hidden>
            <div className="h-px origin-left bg-navy-900 transition-transform duration-300" style={{ transform: `scaleX(${progress})` }} />
          </div>
          <div className="lg:mt-2">{list}</div>
        </div>
      </nav>
    </>
  );
}
