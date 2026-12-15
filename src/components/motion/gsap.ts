'use client';

import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { SplitText } from 'gsap/SplitText';
import { CustomEase } from 'gsap/CustomEase';

let registered = false;

export function getGsap() {
  if (!registered && typeof window !== 'undefined') {
    gsap.registerPlugin(ScrollTrigger, SplitText, CustomEase);
    CustomEase.create('house', '0.76, 0, 0.24, 1');
    CustomEase.create('settle', '0.22, 1, 0.36, 1');
    registered = true;
  }
  return { gsap, ScrollTrigger, SplitText };
}

export function prefersReducedMotion() {
  if (typeof window === 'undefined') return false;
  // ?motion=1 forces animations on, to preview them on a machine with animations turned off.
  if (new URLSearchParams(location.search).has('motion')) sessionStorage.setItem('force-motion', '1');
  if (sessionStorage.getItem('force-motion')) return false;
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

/** Resolves once the intro curtain has lifted (immediately if there is none). */
export function introDone(): Promise<void> {
  if (typeof window === 'undefined') return Promise.resolve();
  const w = window as Window & { __introDone?: Promise<void> };
  return w.__introDone ?? Promise.resolve();
}
