'use client';

import { useEffect, useRef } from 'react';
import { getGsap, prefersReducedMotion } from './gsap';

/**
 * Wraps a list: as it scrolls into view, each row rises into place one after another,
 * and the list's top rule draws in from the left.
 */
export default function Rows({
  as: Tag = 'ol',
  className,
  children,
}: {
  as?: 'ol' | 'ul';
  className?: string;
  children: React.ReactNode;
}) {
  const ref = useRef<HTMLOListElement & HTMLUListElement>(null);

  useEffect(() => {
    const list = ref.current;
    if (!list || prefersReducedMotion()) return;
    const { gsap, ScrollTrigger } = getGsap();
    const rows = Array.from(list.children) as HTMLElement[];
    gsap.set(rows, { opacity: 0, y: 28 });
    const triggers = ScrollTrigger.batch(rows, {
      start: 'top 92%',
      once: true,
      onEnter: (batch) =>
        gsap.to(batch, { opacity: 1, y: 0, duration: 0.9, ease: 'settle', stagger: 0.07, overwrite: true }),
    });
    const rule = gsap.fromTo(
      list,
      { '--rule': 0 },
      { '--rule': 1, duration: 1.4, ease: 'house', scrollTrigger: { trigger: list, start: 'top 92%', once: true } },
    );
    return () => {
      triggers.forEach((t) => t.kill());
      rule.scrollTrigger?.kill();
      rule.kill();
      gsap.set(rows, { clearProps: 'all' });
    };
  }, []);

  return (
    <Tag ref={ref} className={`rule-draw ${className ?? ''}`}>
      {children}
    </Tag>
  );
}
