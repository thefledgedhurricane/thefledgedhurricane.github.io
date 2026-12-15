'use client';

import dynamic from 'next/dynamic';
import { useEffect, useRef, useState } from 'react';
import type { CarpetHandle } from './CarpetScene';
import { PROFILES } from './trajectories';
import { getGsap } from '../motion/gsap';

const CarpetScene = dynamic(() => import('./CarpetScene'), { ssr: false });
const COLORS = ['#0B1E3B', '#56769A', '#A23B2E'];

const steps = [
  {
    title: 'Marcher dans une tâche de mémoire',
    body: 'Le VR Magic Carpet adapte le test des blocs de Corsi à la réalité virtuelle : le participant mémorise une séquence de cibles, puis la reproduit en marchant sur un tapis.',
  },
  {
    title: 'Enregistrer chaque trajectoire',
    body: 'La position et la vitesse sont captées en continu. Chaque passage devient une série temporelle, comparable d’un participant à l’autre.',
  },
  {
    title: 'Laisser les données se regrouper',
    body: 'Le clustering de séries temporelles regroupe les trajectoires sans étiquettes. Les groupes obtenus séparent les profils de navigation et distinguent les sujets sains des patients atteints de troubles vestibulaires ou de la mémoire spatiale.',
  },
];

export default function ResearchStory() {
  const section = useRef<HTMLElement>(null);
  const scene = useRef<CarpetHandle>(null);
  const rail = useRef<HTMLDivElement>(null);
  const [step, setStep] = useState(0);

  useEffect(() => {
    const { ScrollTrigger } = getGsap();
    const st = ScrollTrigger.create({
      trigger: section.current,
      start: 'top top',
      end: 'bottom bottom',
      onUpdate: (self) => {
        scene.current?.setProgress(self.progress);
        if (rail.current) rail.current.style.transform = `scaleX(${self.progress})`;
        setStep(self.progress < 0.36 ? 0 : self.progress < 0.6 ? 1 : 2);
      },
      onRefresh: (self) => scene.current?.setProgress(self.progress),
    });
    // The scene loads lazily; give it the current progress once it exists.
    const t = setInterval(() => {
      if (scene.current) {
        scene.current.setProgress(st.progress);
        clearInterval(t);
      }
    }, 100);
    return () => {
      clearInterval(t);
      st.kill();
    };
  }, []);

  return (
    <section ref={section} id="recherche" aria-labelledby="recherche-titre" className="relative h-[320vh] bg-paper">
      <div className="sticky top-0 flex h-screen flex-col overflow-hidden lg:flex-row">
        <div className="page relative z-10 flex flex-1 flex-col justify-start pt-2 lg:w-[38%] lg:max-w-none lg:flex-none lg:justify-center lg:pr-0 lg:pt-0">
          <h2 id="recherche-titre" className="text-[15px] font-normal tracking-normal text-ink-600">
            Recherche, un terrain d’application
          </h2>
          <div className="mt-3 h-px w-full bg-ink-200 lg:mt-6">
            <div ref={rail} className="h-px w-full origin-left scale-x-0 bg-navy-900" />
          </div>
          <ol>
            {steps.map((s, i) => (
              <li
                key={s.title}
                className={`py-3 lg:py-5 [&+li]:border-t [&+li]:border-ink-200 transition-opacity duration-500 ${i === step ? 'opacity-100' : 'opacity-35'}`}
                aria-current={i === step ? 'step' : undefined}
              >
                <p className="flex gap-4 text-[clamp(1.05rem,2vw,1.75rem)] font-medium leading-tight tracking-[-0.02em] text-ink-900">
                  <span className="num text-navy-400">{i + 1}</span>
                  {s.title}
                </p>
                <div
                  className={`grid transition-[grid-template-rows] duration-500 ease-house ${i === step ? 'grid-rows-[1fr]' : 'grid-rows-[0fr]'}`}
                >
                  <p className="overflow-hidden pl-8 text-[15px] leading-snug text-ink-700 lg:text-[16px] lg:leading-normal">
                    <span className="block pt-2 lg:pt-3">{s.body}</span>
                  </p>
                </div>
              </li>
            ))}
          </ol>
          <ul
            className={`mt-1 grid gap-1 border-t border-ink-200 pt-3 text-[13px] lg:mt-2 lg:gap-2 lg:pt-5 lg:text-[14px] transition-opacity duration-500 ${step === 2 ? 'opacity-100' : 'opacity-0'}`}
          >
            {PROFILES.map((p, i) => (
              <li key={p.label} className="grid grid-cols-[1.5rem_1fr] items-baseline gap-x-3">
                <span className="inline-block h-[2px] w-6 translate-y-[-3px]" style={{ background: COLORS[i] }} />
                <span className="text-ink-900">{p.label}</span>
                <span className="col-start-2 hidden text-[13px] text-ink-500 lg:block">{p.note}</span>
              </li>
            ))}
          </ul>
        </div>
        <div className="relative order-first h-[42svh] shrink-0 lg:order-none lg:h-auto lg:min-h-0 lg:flex-1">
          <CarpetScene ref={scene} className="absolute inset-x-0 bottom-8 top-0 lg:bottom-0" />
          <p className="absolute bottom-1 left-6 right-6 text-[10px] leading-snug text-ink-500 lg:bottom-6 lg:left-auto lg:right-16 lg:max-w-xs lg:text-right lg:text-[12px]">
            Illustration : trajectoires simulées selon le protocole du VR Magic Carpet. Les résultats publiés portent sur
            des données cliniques.
          </p>
        </div>
      </div>
    </section>
  );
}
