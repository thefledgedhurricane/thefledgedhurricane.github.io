'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';
import { byLang, getExercise, langName, TP_COURSE } from '@/lib/tp';
import { guides } from '@/lib/tp-guides';
import TpGuide from './TpGuide';
import { load, preload, save, verify, type Verdict } from '@/lib/tp-run';

export default function TpExercise({ id }: { id: string }) {
  const ex = getExercise(id)!;
  const list = byLang(ex.lang);
  const next = list[list.indexOf(ex) + 1];
  const [code, setCode] = useState(ex.starter);
  const [engine, setEngine] = useState<'loading' | 'ready' | 'failed'>('loading');
  const [running, setRunning] = useState(false);
  const [verdict, setVerdict] = useState<Verdict | null>(null);
  const [validated, setValidated] = useState(false);
  const [problem, setProblem] = useState('');

  useEffect(() => {
    const s = load()[ex.id];
    if (s) setCode(s.code);
    setValidated(!!s?.passed);
    preload(ex.lang).then(() => setEngine('ready'), () => setEngine('failed'));
  }, [ex]);

  function edit(value: string) {
    setCode(value);
    save(ex.id, value);
  }

  async function onVerify() {
    setRunning(true);
    setProblem('');
    setVerdict(null);
    try {
      const v = await verify(ex, code);
      setVerdict(v);
      save(ex.id, code, v.passed);
      if (v.passed) setValidated(true);
      setEngine('ready');
    } catch (e) {
      setProblem((e as Error).message);
    }
    setRunning(false);
  }

  return (
    <div className="grid gap-10 lg:grid-cols-12">
      <div className="lg:col-span-4">
        <p className="num text-[15px] text-steel-700">{ex.tp}, {langName[ex.lang]}</p>
        <h1 className="mt-3 text-4xl">{ex.title}</h1>
        {ex.statement.map((p) => (
          <p key={p} className="mt-4 text-ink-700">{p}</p>
        ))}
        {ex.example && (
          <pre className="mt-6 whitespace-pre-wrap rounded-xl bg-ink-50 p-4 font-mono text-[14px] text-ink-800">{ex.example}</pre>
        )}
        {validated && <p className="mt-6 font-medium text-navy-700">TP validé</p>}
      </div>

      <div className="min-w-0 lg:col-span-8">
        {guides[ex.id] && <TpGuide guide={guides[ex.id]} />}
        <label htmlFor="code" className="text-[14px] text-ink-600">
          Votre code ({ex.harness ? 'maths.c' : ex.lang === 'c' ? 'main.c' : 'tp.py'})
        </label>
        <textarea
          id="code"
          value={code}
          onChange={(e) => edit(e.target.value)}
          onKeyDown={(e) => {
            if (e.key !== 'Tab' || e.shiftKey) return;
            e.preventDefault();
            const t = e.currentTarget;
            const at = t.selectionStart;
            edit(code.slice(0, at) + '    ' + code.slice(t.selectionEnd));
            requestAnimationFrame(() => t.setSelectionRange(at + 4, at + 4));
          }}
          spellCheck={false}
          autoCapitalize="off"
          autoCorrect="off"
          data-lenis-prevent
          rows={18}
          className="mt-2 w-full resize-y rounded-xl border-0 bg-navy-950 p-5 font-mono text-[14px] leading-relaxed text-navy-50"
        />
        <div className="mt-4 flex flex-wrap items-center gap-4">
          <button type="button" onClick={onVerify} disabled={running} className="btn-primary">
            {running ? 'Vérification…' : 'Vérifier'}
          </button>
          <button type="button" onClick={() => edit(ex.starter)} className="btn-quiet">
            Recommencer
          </button>
          <p className="text-[14px] text-ink-500" role="status">
            {engine === 'loading' && (ex.lang === 'c' ? 'Chargement du compilateur C (environ 20 Mo la première fois)…' : 'Chargement de Python…')}
            {engine === 'failed' && !problem && 'Le moteur n’a pas pu être chargé. Réessayez avec « Vérifier ».'}
          </p>
        </div>

        {problem && <p role="alert" className="mt-4 text-alert">{problem}</p>}

        <div aria-live="polite">
          {verdict && (
            <div className="mt-8 border-t border-ink-900 pt-6">
              <p className="text-2xl">{verdict.passed ? 'Tous les tests passent : TP validé.' : 'Pas encore : corrigez puis vérifiez à nouveau.'}</p>
              {verdict.compileError && (
                <pre data-lenis-prevent className="mt-4 overflow-x-auto rounded-xl bg-ink-50 p-4 font-mono text-[13px] text-alert">
                  {verdict.compileError}
                </pre>
              )}
              <ul className="ledger mt-4">
                {verdict.tests.map((t) => (
                  <li key={t.label} className="py-3">
                    <p className={t.ok ? 'text-navy-700' : 'text-alert'}>
                      {t.ok ? 'Réussi' : 'Échoué'} : {t.label}
                    </p>
                    {!t.ok && (
                      <pre data-lenis-prevent className="mt-2 max-h-52 overflow-auto rounded-lg bg-ink-50 p-3 font-mono text-[13px]">
                        {[t.output && `Votre programme affiche :\n${t.output}`, t.error].filter(Boolean).join('\n') || 'Aucun affichage.'}
                      </pre>
                    )}
                  </li>
                ))}
              </ul>
              {verdict.passed && (
                <Link
                  href={next ? `/enseignement/${TP_COURSE}/tp/${next.id}/` : `/enseignement/${TP_COURSE}/tp/`}
                  className="btn-primary mt-6"
                >
                  {next ? 'TP suivant' : 'Voir mon certificat'}
                </Link>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
