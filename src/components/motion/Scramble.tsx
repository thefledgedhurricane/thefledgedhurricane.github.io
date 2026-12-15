'use client';

import { useEffect } from 'react';
import { prefersReducedMotion } from './gsap';

const GLYPHS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#%&*+=<>/';

/**
 * On hover, text marked data-scramble decodes itself from random glyphs, left to right,
 * like a model resolving its output. Delegated: one listener for the whole document.
 */
export default function Scramble() {
  useEffect(() => {
    if (prefersReducedMotion() || window.matchMedia('(hover: none)').matches) return;
    const busy = new WeakSet<HTMLElement>();

    const run = (el: HTMLElement) => {
      if (busy.has(el)) return;
      const final = el.dataset.scrambleText ?? el.textContent ?? '';
      el.dataset.scrambleText = final;
      busy.add(el);
      const width = el.getBoundingClientRect().width;
      el.style.display = 'inline-block';
      el.style.minWidth = `${width}px`;
      let frame = 0;
      const total = final.length * 2 + 6;
      const tick = () => {
        frame++;
        const settled = Math.floor((frame / total) * final.length);
        el.textContent = final
          .split('')
          .map((ch, i) => (i < settled || ch === ' ' ? ch : GLYPHS[(Math.random() * GLYPHS.length) | 0]))
          .join('');
        if (frame < total) requestAnimationFrame(tick);
        else {
          el.textContent = final;
          busy.delete(el);
        }
      };
      requestAnimationFrame(tick);
    };

    const onOver = (e: PointerEvent) => {
      const el = (e.target as HTMLElement).closest<HTMLElement>('[data-scramble]');
      if (el) run(el.querySelector<HTMLElement>('[data-scramble-target]') ?? el);
    };
    document.addEventListener('pointerover', onOver);
    return () => document.removeEventListener('pointerover', onOver);
  }, []);

  return null;
}
