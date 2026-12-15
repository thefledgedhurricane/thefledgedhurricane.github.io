'use client';

import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react';
import { prefersReducedMotion } from '@/components/motion/gsap';

const STEP_MS = 1500;

/**
 * Replays a slide's animation inside the lesson: the same .rv / data-step / data-until /
 * data-at markup as the deck. It plays once when the section first comes into view; the
 * reader can then step through it, replay it, or show everything at once.
 */
export default function StepPlayer({ steps, children }: { steps: number; children: ReactNode }) {
  const box = useRef<HTMLDivElement>(null);
  const [step, setStep] = useState(steps);
  const [active, setActive] = useState(false); // false: final state, everything shown
  const [playing, setPlaying] = useState(false);

  // Apply a step to the DOM, the way the deck does.
  useEffect(() => {
    const root = box.current?.querySelector<HTMLElement>('.lx');
    if (!root) return;
    root.classList.toggle('lx-play', active);
    const st = active ? step : steps;
    root.querySelectorAll<HTMLElement | SVGElement>('.rv').forEach((e) => {
      const from = Number(e.dataset.step || 0);
      const until = e.dataset.until !== undefined ? Number(e.dataset.until) : Infinity;
      e.classList.toggle('on', st >= from && st < until);
    });
    root.querySelectorAll<HTMLElement | SVGElement>('[data-at]').forEach((e) => {
      e.classList.toggle(e.dataset.cls || 'mk', !active || step >= Number(e.dataset.at));
    });
  }, [active, step, steps]);

  // Auto-advance while playing.
  useEffect(() => {
    if (!playing) return;
    if (step >= steps) {
      setPlaying(false);
      return;
    }
    const t = window.setTimeout(() => setStep((s) => s + 1), step === 0 ? 700 : STEP_MS);
    return () => window.clearTimeout(t);
  }, [playing, step, steps]);

  const play = useCallback(() => {
    setActive(true);
    setStep(0);
    setPlaying(true);
  }, []);

  // First time the section is well in view: play it once.
  useEffect(() => {
    const el = box.current;
    if (!el || prefersReducedMotion()) return;
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          io.disconnect();
          play();
        }
      },
      { threshold: 0.35 },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [play]);

  const go = (d: number) => {
    setActive(true);
    setPlaying(false);
    setStep((s) => Math.max(0, Math.min(steps, (active ? s : steps) + d)));
  };

  const shown = active ? step : steps;
  const btn =
    'grid h-8 min-w-8 place-items-center rounded-full border border-ink-300 px-2 text-[13px] text-ink-800 transition-colors hover:border-navy-900 hover:text-navy-900 disabled:opacity-35 disabled:hover:border-ink-300';

  return (
    <div ref={box}>
      <div className="mt-6 flex flex-wrap items-center gap-2" role="group" aria-label="Animation pas à pas">
        <button type="button" className={btn} onClick={() => go(-1)} disabled={shown <= 0} aria-label="Étape précédente">
          ←
        </button>
        <button type="button" className={btn} onClick={() => go(1)} disabled={shown >= steps} aria-label="Étape suivante">
          →
        </button>
        <span className="num min-w-[6.5rem] px-1 text-[13px] text-ink-600" aria-live="polite">
          Étape {shown} sur {steps}
        </span>
        <span className="h-px w-16 bg-ink-200" aria-hidden>
          <span
            className="block h-px origin-left bg-navy-900 transition-transform duration-500"
            style={{ transform: `scaleX(${steps ? shown / steps : 1})` }}
          />
        </span>
        <button
          type="button"
          className={`${btn} ml-2`}
          onClick={() => (playing ? setPlaying(false) : shown >= steps ? play() : (setActive(true), setPlaying(true)))}
        >
          {playing ? 'Pause' : shown >= steps ? 'Rejouer' : 'Lecture'}
        </button>
        {active && (
          <button
            type="button"
            className="px-2 text-[13px] text-ink-600 underline-offset-4 hover:text-navy-900 hover:underline"
            onClick={() => {
              setPlaying(false);
              setActive(false);
            }}
          >
            Tout afficher
          </button>
        )}
      </div>
      {children}
    </div>
  );
}
