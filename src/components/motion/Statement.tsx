'use client';

import { useEffect, useRef } from 'react';
import { getGsap, prefersReducedMotion } from './gsap';

const lines = ['Apprentissage non supervisé', 'Espaces latents', 'Séries temporelles'];

const statement =
  'J’apprends aux machines à trouver, sans étiquettes, la structure cachée des séries temporelles, en les projetant dans des espaces latents où les données semblables se rassemblent. Et j’apprends à mes étudiants à construire les leurs, de l’algorithme jusqu’au déploiement.';

/**
 * Three disciplines slide past each other as you scroll, then a one-sentence statement
 * lights up word by word.
 */
export default function Statement() {
  const band = useRef<HTMLDivElement>(null);
  const text = useRef<HTMLParagraphElement>(null);

  useEffect(() => {
    if (prefersReducedMotion()) return;
    const { gsap } = getGsap();
    const ctx = gsap.context(() => {
      const rows = band.current!.querySelectorAll<HTMLElement>('[data-row]');
      rows.forEach((row, i) => {
        const dir = i % 2 === 0 ? -1 : 1;
        gsap.fromTo(
          row,
          { xPercent: dir * -12 },
          {
            xPercent: dir * 12,
            ease: 'none',
            scrollTrigger: { trigger: band.current, start: 'top bottom', end: 'bottom top', scrub: 0.8 },
          },
        );
      });
      const words = text.current!.querySelectorAll<HTMLElement>('[data-word]');
      gsap.fromTo(
        words,
        { opacity: 0.14 },
        {
          opacity: 1,
          ease: 'none',
          stagger: 0.05,
          scrollTrigger: { trigger: text.current, start: 'top 80%', end: 'bottom 45%', scrub: true },
        },
      );
    });
    return () => ctx.revert();
  }, []);

  return (
    <section aria-label="Domaines" className="relative overflow-hidden border-t border-ink-200 py-24 lg:py-36">
      {/* The same series, now sorted into three groups by the particle world (desktop) */}
      <div data-world="sorted" data-world-tint="1" data-world-opacity="0.8" aria-hidden className="pointer-events-none absolute inset-x-[4%] top-[6%] hidden h-[50%] lg:block" />
      <div ref={band} aria-hidden className="select-none">
        {lines.map((l, i) => (
          <div
            key={l}
            data-row
            className={`whitespace-nowrap text-[clamp(3.2rem,11vw,11rem)] font-medium leading-[0.95] tracking-[-0.055em] ${
              i === 1 ? 'pl-[18vw] text-navy-900' : i === 2 ? 'pl-[6vw] text-ink-300' : 'text-ink-900'
            }`}
          >
            {l}
          </div>
        ))}
      </div>
      <p className="sr-only">Apprentissage non supervisé, espaces latents, séries temporelles.</p>
      <div className="page mt-20 grid grid-cols-12 gap-6 lg:mt-28">
        <p
          ref={text}
          className="col-span-12 text-[clamp(1.6rem,3.2vw,3rem)] font-medium leading-[1.12] tracking-[-0.03em] text-ink-900 lg:col-span-10 lg:col-start-3"
        >
          {statement.split(' ').map((w, i) => (
            <span key={i} data-word>
              {w}{' '}
            </span>
          ))}
        </p>
      </div>
    </section>
  );
}
