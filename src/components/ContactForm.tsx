'use client';

import { useState } from 'react';

export const CONTACT_EMAIL = 'ihababdelbasset.annaki@gmail.com';

const PROFILES = [
  { name: 'LinkedIn', href: 'https://www.linkedin.com/in/ihababdelbasset-annaki/' },
  { name: 'GitHub', href: 'https://github.com/thefledgedhurricane' },
];

/**
 * The site is static (GitHub Pages), so nothing is sent from here: the form opens the
 * visitor's mail app with the subject and message filled in. The address stays visible
 * for anyone without a mail app.
 */
export default function ContactForm() {
  const [opened, setOpened] = useState(false);

  function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = new FormData(e.currentTarget);
    const subject = String(data.get('subject') ?? '');
    const body = String(data.get('message') ?? '');
    window.location.href = `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    setOpened(true);
  }

  return (
    <form onSubmit={onSubmit} className="grid gap-5">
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
        <button type="submit" data-magnetic className="btn-light">
          Écrire le message
        </button>
        <p className="text-[14px] text-navy-200">
          ou directement à{' '}
          <a href={`mailto:${CONTACT_EMAIL}`} className="text-paper underline decoration-navy-400 underline-offset-[5px] hover:decoration-paper">
            {CONTACT_EMAIL}
          </a>
        </p>
      </div>
      <ul className="flex flex-wrap gap-x-8 gap-y-2 border-t border-navy-700 pt-5 text-[15px]">
        {PROFILES.map((p) => (
          <li key={p.name}>
            <a href={p.href} target="_blank" rel="noopener me" className="text-paper underline decoration-navy-400 underline-offset-[5px] hover:decoration-paper">
              {p.name}
            </a>
          </li>
        ))}
      </ul>
      {opened && (
        <p role="status" className="text-[14px] text-navy-200">
          Votre messagerie s’ouvre avec le message prêt à envoyer. Rien ne s’ouvre ? Copiez l’adresse ci-dessus.
        </p>
      )}
    </form>
  );
}
