'use client';

import { useEffect, useRef, useState } from 'react';
import { getGsap, prefersReducedMotion } from './gsap';

/**
 * Opening curtain, once per visit: the name sets in, the navy panel lifts.
 * Other animations wait on window.__introDone.
 */
export default function Intro() {
  const panel = useRef<HTMLDivElement>(null);
  const [show, setShow] = useState(true);

  useEffect(() => {
    const w = window as Window & { __introDone?: Promise<void> };
    if (prefersReducedMotion() || !document.documentElement.classList.contains('intro')) {
      setShow(false);
      w.__introDone = Promise.resolve();
      return;
    }
    sessionStorage.setItem('intro-seen', '1');
    let resolve!: () => void;
    w.__introDone = new Promise((r) => (resolve = r));

    const { gsap } = getGsap();
    const el = panel.current!;
    const tl = gsap.timeline({
      onComplete: () => {
        document.documentElement.classList.remove('intro');
        setShow(false);
      },
    });
    tl.from(el.querySelectorAll('[data-intro-line]'), { yPercent: 110, duration: 0.9, ease: 'settle', stagger: 0.1 })
      .from(el.querySelector('[data-intro-rule]'), { scaleX: 0, transformOrigin: 'left', duration: 0.9, ease: 'house' }, '<0.2')
      .to(el.querySelectorAll('[data-intro-line]'), { yPercent: -110, duration: 0.6, ease: 'house', stagger: 0.05 }, '+=0.35')
      .to(el, { yPercent: -100, duration: 1, ease: 'house' }, '<0.25')
      .add(() => resolve(), '<0.45');

    return () => {
      tl.kill();
      resolve();
    };
  }, []);

  if (!show) return null;

  return (
    <div ref={panel} className="intro-panel fixed inset-0 z-[100] items-end bg-navy-950 text-paper" aria-hidden>
      <div className="page pb-14">
        <div className="overflow-hidden">
          <p data-intro-line className="text-[15px] text-navy-300">
            Intelligence artificielle, réalité virtuelle, sciences cognitives
          </p>
        </div>
        <div data-intro-rule className="my-6 h-px w-full bg-navy-600" />
        <div className="overflow-hidden">
          <p data-intro-line className="text-[clamp(2.5rem,7vw,6.5rem)] font-medium leading-none tracking-[-0.04em]">
            Ihababdelbasset Annaki
          </p>
        </div>
      </div>
    </div>
  );
}
