'use client';

import { createElement, useEffect, useRef } from 'react';
import { getGsap, introDone, prefersReducedMotion } from './gsap';

type Props = {
  as?: 'h1' | 'h2' | 'h3' | 'p' | 'div' | 'span';
  children: React.ReactNode;
  className?: string;
  /** Play right after the intro instead of on scroll. */
  onLoad?: boolean;
  delay?: number;
};

/** Text that rises line by line out of a mask. */
export default function Reveal({ as = 'div', children, className, onLoad = false, delay = 0 }: Props) {
  const ref = useRef<HTMLElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el || prefersReducedMotion()) return;
    const { gsap, SplitText } = getGsap();
    let split: SplitText | null = null;
    let tween: gsap.core.Tween | null = null;
    let cancelled = false;

    const run = () => {
      if (cancelled) return;
      split = SplitText.create(el, { type: 'lines', mask: 'lines', linesClass: 'reveal-line-inner', autoSplit: true });
      gsap.set(el, { visibility: 'visible' });
      tween = gsap.from(split.lines, {
        yPercent: 110,
        duration: 1.1,
        ease: 'settle',
        stagger: 0.08,
        delay,
        scrollTrigger: onLoad ? undefined : { trigger: el, start: 'top 88%', once: true },
      });
    };

    if (onLoad) introDone().then(run);
    else run();

    return () => {
      cancelled = true;
      tween?.scrollTrigger?.kill();
      tween?.kill();
      split?.revert();
    };
  }, [onLoad, delay]);

  return createElement(as, { ref, className, 'data-reveal': '' }, children);
}
