'use client';

import { useEffect, useRef } from 'react';
import { getGsap, introDone, prefersReducedMotion } from './gsap';

/**
 * The name, set to the full width of the page. It rises in after the intro,
 * then each letter drifts apart at its own pace as the hero scrolls away.
 */
export default function HeroName({ first, last }: { first: string; last: string }) {
  const root = useRef<HTMLHeadingElement>(null);

  // Fit the longest line exactly to the container width.
  useEffect(() => {
    const el = root.current!;
    const fit = () => {
      const line = el.querySelector<HTMLElement>('[data-fit]')!;
      el.style.fontSize = '100px';
      const ratio = el.clientWidth / line.scrollWidth;
      el.style.fontSize = `${Math.floor(100 * ratio * 0.995)}px`;
    };
    fit();
    document.fonts?.ready.then(fit);
    const ro = new ResizeObserver(fit);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  useEffect(() => {
    const el = root.current!;
    if (prefersReducedMotion()) return;
    const { gsap } = getGsap();
    const chars = Array.from(el.querySelectorAll<HTMLElement>('[data-char]'));
    let ctx: gsap.Context | null = null;
    let cancelled = false;

    introDone().then(() => {
      if (cancelled) return;
      ctx = gsap.context(() => {
        gsap.set(el, { visibility: 'visible' });
        gsap.from(chars, { yPercent: 105, duration: 1.2, ease: 'settle', stagger: { each: 0.028, from: 'start' } });
        // Scroll: letters leave at slightly different speeds, like type lifting off a page.
        chars.forEach((c, i) => {
          const drift = 0.35 + ((i * 37) % 11) / 11; // deterministic spread
          gsap.to(c, {
            yPercent: -60 * drift,
            opacity: 0.15,
            ease: 'none',
            scrollTrigger: { trigger: el, start: 'clamp(top 75%)', end: 'clamp(bottom top)', scrub: 0.6 },
          });
        });
      }, el);
    });
    return () => {
      cancelled = true;
      ctx?.revert();
    };
  }, []);

  const word = (w: string, fit?: boolean) => (
    <span className="block overflow-hidden pb-[0.06em]" {...(fit ? { 'data-fit': '' } : {})} style={{ width: 'fit-content' }}>
      {w.split('').map((ch, i) => (
        <span key={i} data-char className="inline-block will-change-transform">
          {ch}
        </span>
      ))}
    </span>
  );

  return (
    <h1
      ref={root}
      data-reveal
      aria-label={`${first} ${last}`}
      className="w-full whitespace-nowrap font-medium leading-[0.86] tracking-[-0.06em] text-ink-900"
    >
      <span aria-hidden>
        {word(first, true)}
        <span className="flex justify-end">{word(last)}</span>
      </span>
    </h1>
  );
}
