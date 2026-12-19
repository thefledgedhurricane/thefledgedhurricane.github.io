import type { ReactNode } from 'react';
import type { Guide } from '@/lib/tp-guides';

const pre = 'overflow-x-auto whitespace-pre-wrap rounded-lg bg-ink-50 p-4 font-mono text-[13px] leading-relaxed text-ink-800';

function Step({ n, title, open, children }: { n: number; title: string; open?: boolean; children: ReactNode }) {
  return (
    <details open={open} className="border-b border-ink-200 py-4">
      <summary className="cursor-pointer text-[18px] text-ink-900">
        {n}. {title}
      </summary>
      <div className="mt-4 space-y-4 text-[15px] text-ink-700">{children}</div>
    </details>
  );
}

/** The five moments of algorithmic thinking, one panel each, opened as the student needs them. */
export default function TpGuide({ guide }: { guide: Guide }) {
  return (
    <section aria-labelledby="methode" className="mb-10">
      <h2 id="methode" className="text-2xl">Méthode</h2>
      <p className="mt-2 text-[15px] text-ink-700">
        <strong>Objectif :</strong> {guide.goal} Réfléchissez à chaque étape avant de l’ouvrir.
      </p>
      <div className="mt-4 border-t border-ink-900">
        <Step n={1} title="Comprendre : entrées et sorties" open>
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead className="text-ink-500">
                <tr>
                  <th className="py-1 pr-4 font-normal">Entrée</th>
                  <th className="py-1 pr-4 font-normal">Type</th>
                  <th className="py-1 font-normal">Rôle</th>
                </tr>
              </thead>
              <tbody>
                {guide.inputs.map(([name, type, meaning]) => (
                  <tr key={name} className="border-t border-ink-200">
                    <td className="py-2 pr-4 font-mono">{name}</td>
                    <td className="py-2 pr-4">{type}</td>
                    <td className="py-2">{meaning}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p>
            <strong>Bien nommer :</strong> le nom doit dire ce que la variable contient, sans relire l’énoncé. Demandez-vous :
            quoi, de quoi, dans quelle unité ? « poids_kg » renseigne ; « p » oblige à deviner.
          </p>
          <p>
            <strong>Sorties :</strong> {guide.outputs.join(', ')}.
          </p>
        </Step>
        <Step n={2} title="Décomposer le problème">
          <ol className="list-decimal space-y-1 pl-5">
            {guide.steps.map((s) => (
              <li key={s}>{s}</li>
            ))}
          </ol>
        </Step>
        <Step n={3} title="Écrire l’algorithme">
          <p>Essayez d’abord sur papier, puis comparez.</p>
          <pre className={pre.replace('whitespace-pre-wrap', 'whitespace-pre')}>{guide.algorithm}</pre>
        </Step>
        <Step n={4} title="Traduire : les éléments du langage">
          <p>Les exemples portent sur d’autres données : adaptez-les à votre problème.</p>
          {guide.translation.map((t) => (
            <div key={t.idea}>
              <p className="text-ink-900">{t.idea}</p>
              <pre className={`${pre} mt-2`}>{t.code}</pre>
              <p className="mt-2">{t.explain}</p>
            </div>
          ))}
        </Step>
        <Step n={5} title="Tester à la main et éviter les pièges">
          <pre className={pre}>{guide.trace}</pre>
          <ul className="list-disc space-y-1 pl-5">
            {guide.traps.map((t) => (
              <li key={t}>{t}</li>
            ))}
          </ul>
        </Step>
      </div>
    </section>
  );
}
