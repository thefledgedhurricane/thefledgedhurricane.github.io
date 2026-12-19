import type { Fragment, Role } from '@/lib/articles';

const roles: Record<Role, [string, string]> = {
  contexte: ['Contexte', 'bg-slate-200'],
  entree: ['Entrée', 'bg-sky-200'],
  condition: ['Condition', 'bg-amber-200'],
  traitement: ['Traitement', 'bg-violet-200'],
  sortie: ['Sortie', 'bg-emerald-200'],
};

/** An exercise statement with numbered highlights, then what each highlighted fragment means. */
export default function Enonce({ parts }: { parts: Fragment[] }) {
  const marked = parts.filter((p) => p.role);
  return (
    <>
      <p className="mt-6 rounded-xl border border-ink-200 p-5 text-[19px] leading-[2.1] text-ink-900">
        {parts.map((p, i) =>
          p.role ? (
            <mark key={i} className={`rounded px-1 py-0.5 text-ink-900 ${roles[p.role][1]}`}>
              {p.t}
              <sup className="ml-1 font-semibold">{marked.indexOf(p) + 1}</sup>
            </mark>
          ) : (
            p.t
          ),
        )}
      </p>
      <ol className="mt-6 space-y-4">
        {marked.map((p, i) => (
          <li key={i} className="flex gap-3">
            <span className={`num mt-1 grid h-7 w-7 shrink-0 place-items-center rounded-full text-[14px] font-semibold text-ink-900 ${roles[p.role!][1]}`}>
              {i + 1}
            </span>
            <span className="min-w-0 flex-1 text-ink-800">
              <strong className="block text-ink-900">
                {roles[p.role!][0]} : « {p.t} »
              </strong>
              {p.note}
              <span className="mt-2 block text-[14px] text-ink-500">Pseudo-code obtenu</span>
              <code className="mt-1 block overflow-x-auto whitespace-pre rounded-lg bg-ink-50 p-3 font-mono text-[14px] text-ink-900">
                {p.code}
              </code>
            </span>
          </li>
        ))}
      </ol>
    </>
  );
}
