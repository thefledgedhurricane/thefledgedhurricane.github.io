'use client';

import { useEffect, useRef, useState } from 'react';
import { getGsap, prefersReducedMotion } from './gsap';

/** A small label that trails the pointer over elements marked data-cursor="…". */
export default function CursorLabel() {
  const el = useRef<HTMLDivElement>(null);
  const [text, setText] = useState('');

  useEffect(() => {
    if (prefersReducedMotion() || window.matchMedia('(hover: none)').matches) return;
    const { gsap } = getGsap();
    const node = el.current!;
    const xTo = gsap.quickTo(node, 'x', { duration: 0.45, ease: 'power3.out' });
    const yTo = gsap.quickTo(node, 'y', { duration: 0.45, ease: 'power3.out' });
    let current: string | null = null;

    const onMove = (e: PointerEvent) => {
      xTo(e.clientX + 18);
      yTo(e.clientY + 18);
      const target = (e.target as HTMLElement).closest<HTMLElement>('[data-cursor]');
      const label = target?.dataset.cursor ?? null;
      if (label !== current) {
        current = label;
        if (label) {
          setText(label);
          gsap.to(node, { scale: 1, opacity: 1, duration: 0.35, ease: 'power3.out' });
        } else {
          gsap.to(node, { scale: 0.6, opacity: 0, duration: 0.25, ease: 'power2.in' });
        }
      }
    };
    window.addEventListener('pointermove', onMove);
    return () => window.removeEventListener('pointermove', onMove);
  }, []);

  return (
    <div
      ref={el}
      aria-hidden
      className="pointer-events-none fixed left-0 top-0 z-[85] scale-[0.6] whitespace-nowrap rounded-full bg-navy-900 px-4 py-2 text-[13px] text-paper opacity-0"
    >
      {text}
    </div>
  );
}
