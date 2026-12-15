'use client';

import { useEffect } from 'react';
import Lenis from 'lenis';
import { getGsap, prefersReducedMotion } from './gsap';

/** Lenis smooth scrolling, driven by the GSAP ticker so ScrollTrigger stays in sync. */
export default function SmoothScroll() {
  useEffect(() => {
    if (prefersReducedMotion()) return;
    document.documentElement.classList.add('js-motion');
    const { gsap, ScrollTrigger } = getGsap();

    const lenis = new Lenis({ duration: 1.15, anchors: { offset: -16 }, autoRaf: false });
    lenis.on('scroll', ScrollTrigger.update);
    const tick = (time: number) => lenis.raf(time * 1000);
    gsap.ticker.add(tick);
    gsap.ticker.lagSmoothing(0);
    (window as Window & { __lenis?: Lenis }).__lenis = lenis;

    return () => {
      gsap.ticker.remove(tick);
      lenis.destroy();
      document.documentElement.classList.remove('js-motion');
    };
  }, []);

  return null;
}
