'use client';

import { useState } from 'react';
import type { QuestionBlock } from '@/lib/deckLessons';

/** A check-your-understanding question: pick an answer, then see why. */
export default function DeckQuestion({ q }: { q: QuestionBlock }) {
  const [picked, setPicked] = useState<string | null>(null);
  const answered = picked !== null;
  const right = picked === q.answer;

  return (
    <div className="border border-ink-300 p-6 sm:p-8">
      <div className="lx text-[19px] leading-[1.5] text-ink-900" dangerouslySetInnerHTML={{ __html: q.question }} />
      <div className="mt-6 grid gap-2" role="radiogroup" aria-label="Réponses possibles">
        {q.options.map((o) => {
          const isAnswer = o.id === q.answer;
          const isPicked = o.id === picked;
          let tone = 'border-ink-300 hover:border-navy-900';
          if (answered && isAnswer) tone = 'border-navy-900 bg-navy-50';
          else if (answered && isPicked) tone = 'border-alert bg-[#F8EDEB]';
          else if (answered) tone = 'border-ink-200 text-ink-500';
          return (
            <button
              key={o.id}
              type="button"
              role="radio"
              aria-checked={isPicked}
              disabled={answered}
              onClick={() => setPicked(o.id)}
              className={`lx flex items-start gap-4 border px-4 py-3 text-left text-[16px] transition-colors duration-300 disabled:cursor-default ${tone}`}
            >
              <span
                className={`num grid h-7 w-7 shrink-0 place-items-center rounded-full border text-[13px] font-medium ${
                  answered && isAnswer ? 'border-navy-900 bg-navy-900 text-paper' : 'border-current'
                }`}
              >
                {o.id}
              </span>
              <span className="flex-1 pt-0.5" dangerouslySetInnerHTML={{ __html: o.html }} />
            </button>
          );
        })}
      </div>
      <div aria-live="polite">
        {answered && (
          <div className="mt-6 border-t border-ink-200 pt-5">
            <p className={`text-[15px] font-medium ${right ? 'text-navy-900' : 'text-alert'}`}>
              {right ? 'Bonne réponse.' : `Pas tout à fait : la bonne réponse est ${q.answer}.`}
            </p>
            <div className="lx mt-2 text-[16px] leading-relaxed text-ink-800" dangerouslySetInnerHTML={{ __html: q.explanation }} />
            <button type="button" onClick={() => setPicked(null)} className="mt-4 text-[14px] text-ink-600 underline underline-offset-4 hover:text-navy-900">
              Réessayer
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
