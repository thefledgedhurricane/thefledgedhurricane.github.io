'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';
import { byLang, langName, TP_COURSE, type Lang } from '@/lib/tp';
import { load, type Saved } from '@/lib/tp-run';
import { exportProgress, importProgress } from '@/lib/progress-file';

export default function TpBoard() {
  const [saved, setSaved] = useState<Saved>({});
  const [message, setMessage] = useState('');
  useEffect(() => setSaved(load()), []);

  async function onImport(input: HTMLInputElement) {
    const file = input.files?.[0];
    if (!file) return;
    try {
      await importProgress(file);
      setSaved(load());
      setMessage('Progression importée.');
    } catch (e) {
      setMessage((e as Error).message);
    }
    input.value = '';
  }

  return (
    <>
    <section aria-labelledby="transfert" className="mb-14 rounded-2xl border border-navy-900 p-6 sm:p-8">
      <h2 id="transfert" className="text-2xl">Sauvegarder ou reprendre ma progression</h2>
      <p className="mt-3 max-w-measure text-[15px] text-ink-700">
        Il n’y a pas de compte : vos TP validés et votre code sont gardés dans le navigateur de cet ordinateur seulement. Ces
        boutons servent à les emporter avec vous, par exemple de la salle de TP à la maison.
      </p>
      <ol className="mt-4 max-w-measure list-decimal space-y-1 pl-5 text-[15px] text-ink-700">
        <li>Avant de quitter ce poste, cliquez sur « Exporter » : un fichier ma-progression.json est téléchargé.</li>
        <li>Gardez ce fichier (clé USB, e-mail à vous-même).</li>
        <li>Sur l’autre poste, ouvrez cette page et cliquez sur « Importer », puis choisissez le fichier.</li>
      </ol>
      <div className="mt-5 flex flex-wrap items-center gap-4">
        <button type="button" onClick={exportProgress} className="btn-primary">
          Exporter ma progression
        </button>
        <label className="btn-quiet cursor-pointer focus-within:border-ink-900">
          Importer un fichier
          <input type="file" accept="application/json,.json" className="sr-only" onChange={(e) => onImport(e.currentTarget)} />
        </label>
        <p role="status" className="text-[14px] text-ink-600">{message}</p>
      </div>
    </section>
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
    </>
  );
}
