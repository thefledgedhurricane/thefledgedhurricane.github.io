'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';
import { byLang, langName, TP_COURSE, type Lang } from '@/lib/tp';
import { load, type Saved } from '@/lib/tp-run';

export default function TpBoard() {
  const [saved, setSaved] = useState<Saved>({});
  useEffect(() => setSaved(load()), []);

  return (
    <div className="grid gap-16 lg:grid-cols-2 lg:gap-12">
      {(['python', 'c'] as Lang[]).map((lang) => {
        const list = byLang(lang);
        const done = list.filter((e) => saved[e.id]?.passed).length;
        return (
          <section key={lang} aria-labelledby={lang}>
            <div className="flex items-baseline justify-between gap-4 border-b border-ink-900 pb-4">
              <h2 id={lang} className="text-3xl">{langName[lang]}</h2>
              <p className="num text-[15px] text-ink-600">{done} sur {list.length} validés</p>
            </div>
            <ol className="ledger">
              {list.map((e) => (
                <li key={e.id}>
                  <Link href={`/enseignement/${TP_COURSE}/tp/${e.id}/`} className="group flex items-baseline gap-4 py-4">
                    <span className="num w-16 shrink-0 text-[14px] text-ink-500">{e.tp}</span>
                    <span className="flex-1 text-[18px] text-ink-900 transition-colors group-hover:text-navy-700">{e.title}</span>
                    {saved[e.id]?.passed && <span className="text-[14px] font-medium text-navy-700">Validé</span>}
                  </Link>
                </li>
              ))}
            </ol>
            <div className="mt-6 rounded-2xl bg-navy-900 p-6 text-paper">
              <p className="text-[18px]">Certificat {langName[lang]}</p>
              <p className="mt-1 text-[14px] text-navy-200">
                {done === list.length
                  ? 'Tous les TP sont validés : votre certificat est disponible.'
                  : `Encore ${list.length - done} TP à valider pour l’obtenir.`}
              </p>
              {done === list.length && (
                <Link href={`/enseignement/${TP_COURSE}/tp/certificat/${lang}/`} className="btn-light mt-4">
                  Obtenir mon certificat
                </Link>
              )}
            </div>
          </section>
        );
      })}
    </div>
  );
}
