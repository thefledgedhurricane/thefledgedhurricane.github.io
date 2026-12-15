'use client';

import { useEffect, useRef } from 'react';
import { getGsap, introDone, prefersReducedMotion } from './gsap';
import PortraitGL from './PortraitGL';

/** A photograph uncovered from the bottom edge, settling as it appears. */
export default function ImageReveal({ src, alt, className = '' }: { src: string; alt: string; className?: string }) {
  const frame = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = frame.current!;
    if (prefersReducedMotion()) return;
    const { gsap } = getGsap();
    let tl: gsap.core.Timeline | null = null;
    let cancelled = false;
    introDone().then(() => {
      if (cancelled) return;
      gsap.set(el, { visibility: 'visible' });
      tl = gsap
        .timeline({ delay: 0.15 })
        .fromTo(el, { clipPath: 'inset(100% 0% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.4, ease: 'house' })
        .fromTo(el.firstElementChild, { scale: 1.25 }, { scale: 1, duration: 1.8, ease: 'settle' }, 0);
    });
    return () => {
      cancelled = true;
      tl?.kill();
    };
  }, []);

  return (
    <div ref={frame} data-reveal className={`overflow-hidden ${className}`}>
      <PortraitGL src={src} alt={alt} />
    </div>
  );
}
