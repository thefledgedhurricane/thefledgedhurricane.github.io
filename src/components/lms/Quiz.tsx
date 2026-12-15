'use client';

import { useState } from 'react';
import { PASS_MARK, type QuizQuestion } from '@/lib/courses';

export default function Quiz({
  questions,
  passed,
  onPass,
  heading = 'Quiz',
  passMessage = 'Quiz validé : la leçon suivante est ouverte.',
}: {
  questions: QuizQuestion[];
  passed: boolean;
  onPass: (score: number) => void;
  heading?: string;
  passMessage?: string;
}) {
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [checked, setChecked] = useState(false);

  const right = questions.filter((q) => answers[q.id] === q.correctOptionId).length;
  const score = Math.round((right / questions.length) * 100);
  const allAnswered = questions.every((q) => answers[q.id]);

  function check() {
    setChecked(true);
    if (score >= PASS_MARK) onPass(score);
  }

  return (
    <div>
      <div className="flex flex-wrap items-baseline justify-between gap-4">
        <h2 className="text-3xl lg:text-4xl">{heading}</h2>
        <p className="text-[15px] text-ink-600">
          {questions.length} question{questions.length > 1 ? 's' : ''}, {PASS_MARK} % pour valider
        </p>
      </div>

      {passed && !checked && (
        <p className="mt-4 text-[15px] text-navy-700">Vous avez déjà validé ce quiz. Vous pouvez le refaire pour réviser.</p>
      )}

      <ol className="mt-8 space-y-10">
        {questions.map((q, qi) => (
          <li key={q.id}>
            <fieldset>
              <legend className="text-[22px] leading-snug text-navy-900">
                <span className="num text-steel-600">{qi + 1}.</span> {q.question}
              </legend>
              <div className="mt-4 grid gap-2">
                {q.options.map((o) => {
                  const selected = answers[q.id] === o.id;
                  const correct = o.id === q.correctOptionId;
                  let tone = selected ? 'border-navy-900 bg-navy-50' : 'border-ink-300 hover:border-ink-500';
                  if (checked && correct) tone = 'border-navy-700 bg-navy-50';
                  else if (checked && selected) tone = 'border-[#8A2B2B] bg-[#F6E9E6]';
                  return (
                    <label
                      key={o.id}
                      className={`flex cursor-pointer items-start gap-3 border px-4 py-3 text-[16px] transition-colors ${tone} ${checked ? 'cursor-default' : ''}`}
                    >
                      <input
                        type="radio"
                        name={q.id}
                        value={o.id}
                        checked={selected}
                        disabled={checked}
                        onChange={() => setAnswers((a) => ({ ...a, [q.id]: o.id }))}
                        className="mt-1.5 accent-navy-900"
                      />
                      <span className="flex-1">{o.text}</span>
                      {checked && correct && <span className="text-[14px] text-navy-700">Bonne réponse</span>}
                      {checked && selected && !correct && <span className="text-[14px] text-[#8A2B2B]">Votre réponse</span>}
                    </label>
                  );
                })}
              </div>
              {checked && q.explanation && <p className="mt-3 text-[15px] text-ink-700">{q.explanation}</p>}
            </fieldset>
          </li>
        ))}
      </ol>

      <div className="mt-10 flex flex-wrap items-center gap-6" aria-live="polite">
        {!checked ? (
          <>
            <button type="button" className="btn-primary" disabled={!allAnswered} onClick={check}>
              Vérifier mes réponses
            </button>
            {!allAnswered && <span className="text-[14px] text-ink-600">Répondez à toutes les questions.</span>}
          </>
        ) : (
          <>
            <p className="num text-3xl text-navy-900">{score} %</p>
            <p className="text-ink-700">
              {score >= PASS_MARK ? passMessage : `Il faut ${PASS_MARK} %. Relisez les explications puis réessayez.`}
            </p>
            <button
              type="button"
              className="btn-quiet"
              onClick={() => {
                setAnswers({});
                setChecked(false);
              }}
            >
              Recommencer
            </button>
          </>
        )}
      </div>
    </div>
  );
}
