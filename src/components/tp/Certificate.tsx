'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';
import { byLang, langName, TP_COURSE, type Lang } from '@/lib/tp';
import { recheck } from '@/lib/tp-run';

type State = { step: 'checking'; done: number; total: number } | { step: 'refused'; missing: string[] } | { step: 'ok' } | { step: 'error'; message: string };

const NAME_KEY = 'tp:nom';

export default function Certificate({ lang }: { lang: Lang }) {
  const list = byLang(lang);
  const [state, setState] = useState<State>({ step: 'checking', done: 0, total: list.length });
  const [name, setName] = useState('');
  const [date, setDate] = useState('');
  const back = `/enseignement/${TP_COURSE}/tp/`;

  useEffect(() => {
    let live = true;
    setName(localStorage.getItem(NAME_KEY) ?? '');
    setDate(new Date().toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }));
    recheck(lang, (done, total) => live && setState({ step: 'checking', done, total })).then(
      (failed) => live && setState(failed.length ? { step: 'refused', missing: failed.map((e) => `${e.tp}, ${e.title}`) } : { step: 'ok' }),
      (e: Error) => live && setState({ step: 'error', message: e.message }),
    );
    return () => {
      live = false;
    };
  }, [lang]);

  if (state.step === 'checking') {
    return <p role="status" className="text-xl">Vérification de vos TP : {state.done + 1} sur {state.total}…</p>;
  }
  if (state.step === 'error') return <p role="alert" className="text-alert">{state.message}</p>;
  if (state.step === 'refused') {
    return (
      <div>
        <p className="text-2xl">Le certificat n’est pas encore disponible.</p>
        <p className="mt-3 text-ink-700">TP à valider :</p>
        <ul className="ledger mt-2 max-w-md">
          {state.missing.map((m) => (
            <li key={m} className="py-2">{m}</li>
          ))}
        </ul>
        <Link href={back} className="btn-primary mt-6">Retour aux TP</Link>
      </div>
    );
  }

  const ready = name.trim().length >= 3;
  return (
    <div>
      <div className="flex flex-wrap items-end gap-4 print:hidden">
        <label className="grid flex-1 gap-2 text-[14px] text-ink-600">
          Votre nom complet, tel qu’il doit figurer sur le certificat
          <input
            value={name}
            maxLength={60}
            autoComplete="name"
            onChange={(e) => {
              setName(e.target.value);
              localStorage.setItem(NAME_KEY, e.target.value);
            }}
            className="w-full rounded-lg border border-ink-300 px-4 py-3 text-[17px] text-ink-900"
          />
        </label>
        <button type="button" onClick={() => window.print()} disabled={!ready} className="btn-primary">
          Télécharger en PDF
        </button>
      </div>
      <p className="mt-3 text-[14px] text-ink-500 print:hidden">Dans la fenêtre d’impression, choisissez « Enregistrer au format PDF ». Votre nom reste dans ce navigateur : voir la{' '}
        <Link href="/confidentialite/" className="underline">politique de confidentialité</Link>.</p>

      <article className="certificate mt-10 border-[10px] border-navy-900 bg-paper p-8 text-center sm:p-14">
        <p className="text-[15px] text-ink-600">Certificat de réussite</p>
        <h1 className="mt-4 text-[clamp(2.2rem,5vw,3.6rem)] text-navy-900">{langName[lang]}</h1>
        <p className="mt-8 text-ink-600">décerné à</p>
        <p className="mx-auto mt-2 max-w-xl break-words border-b border-ink-300 pb-3 text-[clamp(1.6rem,3.5vw,2.6rem)] text-ink-900">
          {name.trim() || 'Votre nom'}
        </p>
        <p className="mx-auto mt-6 max-w-xl text-ink-700">
          pour avoir validé les {list.length} travaux pratiques en {langName[lang]} du cours en ligne « Algorithmique et programmation ».
        </p>
        <p className="mx-auto mt-4 max-w-2xl text-[14px] text-ink-500">{list.map((e) => e.title).join(', ')}.</p>
        <div className="mt-10 flex flex-wrap items-end justify-between gap-6 text-left text-[14px] text-ink-600">
          <p>Le {date}</p>
          <p className="text-right">
            <span className="block text-[17px] text-ink-900">Ihababdelbasset Annaki</span>
            Enseignant du cours
          </p>
        </div>
        <p className="mt-6 text-[12px] text-ink-500">
          Attestation d’auto-formation : les exercices sont corrigés automatiquement dans le navigateur de l’apprenant.
        </p>
      </article>
    </div>
  );
}
