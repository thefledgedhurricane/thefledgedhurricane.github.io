'use client';

import { useEffect, useRef } from 'react';
import { getGsap, introDone, prefersReducedMotion } from './gsap';

/** A figure that counts up from zero once the intro has finished. */
export default function CountUp({ value, className }: { value: number; className?: string }) {
  const ref = useRef<HTMLElement>(null);

  useEffect(() => {
    const el = ref.current!;
    if (prefersReducedMotion()) return;
    const { gsap } = getGsap();
    const state = { n: 0 };
    let tween: gsap.core.Tween | null = null;
    let cancelled = false;
    el.textContent = '0';
    introDone().then(() => {
      if (cancelled) return;
      tween = gsap.to(state, {
        n: value,
        duration: 1.8,
        delay: 0.5,
        ease: 'power3.out',
        onUpdate: () => (el.textContent = String(Math.round(state.n))),
      });
    });
    return () => {
      cancelled = true;
      tween?.kill();
      el.textContent = String(value);
    };
  }, [value]);

  return (
    <dd ref={ref as React.RefObject<HTMLElement & HTMLDListElement>} className={className}>
      {value}
    </dd>
  );
}
