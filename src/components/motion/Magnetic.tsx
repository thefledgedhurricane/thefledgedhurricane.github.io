'use client';

import { useEffect } from 'react';
import { getGsap, prefersReducedMotion } from './gsap';

/** Buttons marked data-magnetic lean toward the pointer and spring back when it leaves. */
export default function Magnetic() {
  useEffect(() => {
    if (prefersReducedMotion() || window.matchMedia('(hover: none)').matches) return;
    const { gsap } = getGsap();
    let active: HTMLElement | null = null;

    const onMove = (e: PointerEvent) => {
      const el = (e.target as HTMLElement).closest<HTMLElement>('[data-magnetic]');
      if (active && active !== el) {
        gsap.to(active, { x: 0, y: 0, duration: 0.8, ease: 'elastic.out(1, 0.4)' });
        active = null;
      }
      if (!el) return;
      active = el;
      const r = el.getBoundingClientRect();
      const dx = e.clientX - (r.left + r.width / 2);
      const dy = e.clientY - (r.top + r.height / 2);
      gsap.to(el, { x: dx * 0.3, y: dy * 0.4, duration: 0.5, ease: 'power3.out' });
    };
    window.addEventListener('pointermove', onMove);
    return () => window.removeEventListener('pointermove', onMove);
  }, []);
  return null;
}
