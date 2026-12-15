'use client';

import { useEffect, useRef } from 'react';
import { usePathname, useRouter } from 'next/navigation';
import { getGsap, prefersReducedMotion } from './gsap';

/**
 * A navy panel sweeps up over the page on internal navigation, then lifts off the new one.
 * Works by intercepting clicks on same-origin links that go to another page.
 */
export default function PageTransition() {
  const panel = useRef<HTMLDivElement>(null);
  const label = useRef<HTMLParagraphElement>(null);
  const router = useRouter();
  const pathname = usePathname();
  const covering = useRef(false);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (prefersReducedMotion() || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const a = (e.target as HTMLElement).closest('a');
      if (!a || a.target || a.hasAttribute('download')) return;
      const url = new URL(a.href, location.href);
      if (url.origin !== location.origin) return;
      if (url.pathname === location.pathname) return; // same page: let anchors scroll
      // Capture phase: take over before next/link navigates on its own.
      e.preventDefault();
      e.stopPropagation();
      if (covering.current) return;
      const { gsap } = getGsap();
      covering.current = true;
      const title = (a.dataset.title ?? a.textContent ?? '').trim().replace(/\s+/g, ' ').slice(0, 60);
      label.current!.textContent = title;
      gsap.timeline()
        .set(panel.current, { display: 'flex', yPercent: 100 })
        .set(label.current, { yPercent: 110 })
        .to(panel.current, { yPercent: 0, duration: 0.8, ease: 'house' })
        .to(label.current, { yPercent: 0, duration: 0.7, ease: 'settle' }, '-=0.35')
        .add(() => router.push(url.pathname + url.search + url.hash));
    };
    document.addEventListener('click', onClick, true);
    return () => document.removeEventListener('click', onClick, true);
  }, [router]);

  useEffect(() => {
    if (!covering.current) return;
    covering.current = false;
    const { gsap, ScrollTrigger } = getGsap();
    const lenis = (window as Window & { __lenis?: { scrollTo: (y: number, o: object) => void } }).__lenis;
    if (!location.hash) {
      lenis?.scrollTo(0, { immediate: true });
      window.scrollTo(0, 0);
    }
    ScrollTrigger.refresh();
    gsap.timeline()
      .to(label.current, { yPercent: -110, duration: 0.55, ease: 'house', delay: 0.15 })
      .to(panel.current, { yPercent: -100, duration: 0.9, ease: 'house' }, '-=0.3')
      .set(panel.current, { display: 'none' });
  }, [pathname]);

  return (
    <div ref={panel} aria-hidden className="pointer-events-none fixed inset-0 z-[90] hidden items-end bg-navy-950 text-paper">
      <div className="page overflow-hidden pb-14">
        <p ref={label} className="text-[clamp(2.2rem,6vw,5.5rem)] font-medium leading-none tracking-[-0.045em]" />
      </div>
    </div>
  );
}
