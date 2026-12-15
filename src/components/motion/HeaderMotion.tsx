'use client';

import { useEffect, useRef } from 'react';
import { getGsap, prefersReducedMotion } from './gsap';

export default function HeaderMotion({ className, children }: { className: string; children: React.ReactNode }) {
  const el = useRef<HTMLElement>(null);

  useEffect(() => {
    if (prefersReducedMotion()) return;
    const { gsap, ScrollTrigger } = getGsap();
    const node = el.current!;
    let hidden = false;
    const st = ScrollTrigger.create({
      start: 0,
      end: 'max',
      onUpdate: (self) => {
        const hide = self.direction === 1 && self.scroll() > 160;
        if (hide !== hidden) {
          hidden = hide;
          gsap.to(node, { yPercent: hide ? -100 : 0, duration: 0.6, ease: 'house' });
        }
      },
    });
    return () => st.kill();
  }, []);

  return (
    <header ref={el} className={className}>
      {children}
    </header>
  );
}
