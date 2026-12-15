'use client';

import { useState } from 'react';

type Status = 'idle' | 'sending' | 'sent' | 'error';

/** Submits to Netlify Forms. The static twin of this form lives in public/__forms.html. */
export default function ContactForm() {
  const [status, setStatus] = useState<Status>('idle');

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    setStatus('sending');
    const data = new FormData(form);
    try {
      const res = await fetch('/__forms.html', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams(data as unknown as Record<string, string>).toString(),
      });
      if (!res.ok) throw new Error(String(res.status));
      form.reset();
      setStatus('sent');
    } catch {
      setStatus('error');
    }
  }

  if (status === 'sent') {
    return (
      <div role="status" className="border-t border-steel-300 pt-8">
        <p className="text-3xl text-paper">Message envoyé.</p>
        <p className="mt-3 text-navy-200">Je vous réponds en général sous quelques jours.</p>
      </div>
    );
  }

  return (
    <form name="contact" method="POST" onSubmit={onSubmit} className="grid gap-5">
      <input type="hidden" name="form-name" value="contact" />
      <p className="hidden">
        <label>
          Ne pas remplir : <input name="bot-field" />
        </label>
      </p>
      <div className="grid gap-5 sm:grid-cols-2">
        <label className="grid gap-2 text-[14px] text-navy-200">
          Nom
          <input name="name" required minLength={2} autoComplete="name" className="field" />
        </label>
        <label className="grid gap-2 text-[14px] text-navy-200">
          E-mail
          <input name="email" type="email" required autoComplete="email" className="field" />
        </label>
      </div>
      <label className="grid gap-2 text-[14px] text-navy-200">
        Objet
        <select name="subject" className="field" defaultValue="Collaboration de recherche">
          <option className="text-ink">Collaboration de recherche</option>
          <option className="text-ink">Conseil en IA ou data</option>
          <option className="text-ink">Enseignement, conférence</option>
          <option className="text-ink">Autre</option>
        </select>
      </label>
      <label className="grid gap-2 text-[14px] text-navy-200">
        Message
        <textarea name="message" required minLength={10} rows={5} className="field resize-y" />
      </label>
      <div className="flex flex-wrap items-center gap-6 pt-2">
        <button type="submit" data-magnetic className="btn-light" disabled={status === 'sending'}>
          {status === 'sending' ? 'Envoi…' : 'Envoyer le message'}
        </button>
        {status === 'error' && (
          <p role="alert" className="text-[14px] text-steel-200">
            Le message n’est pas parti. Vérifiez votre connexion puis réessayez.
          </p>
        )}
      </div>
    </form>
  );
}
