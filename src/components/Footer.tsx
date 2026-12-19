import Link from 'next/link';
import { CONTACT_EMAIL } from '@/lib/contact';
import { person } from '@/lib/profile';

const columns = [
  {
    title: 'Le site',
    links: [
      { label: 'Accueil', href: '/' },
      { label: 'Cours en ligne', href: '/enseignement/' },
      { label: 'Travaux pratiques et certificats', href: '/enseignement/algorithmique-programmation/tp/' },
      { label: 'Publications', href: '/#publications' },
      { label: 'Articles', href: '/articles/' },
      { label: 'IA pour les entreprises', href: '/ia-entreprises/' },
    ],
  },
  {
    title: 'Informations légales',
    links: [
      { label: 'Politique de confidentialité', href: '/confidentialite/' },
      { label: 'Mentions légales', href: '/confidentialite/#mentions' },
      { label: 'Vos droits (loi 09-08)', href: '/confidentialite/#droits' },
      { label: 'Droits d’auteur', href: '/confidentialite/#propriete' },
    ],
  },
  {
    title: 'Contact',
    links: [
      { label: 'Écrire un e-mail', href: `mailto:${CONTACT_EMAIL}` },
      { label: 'LinkedIn', href: 'https://www.linkedin.com/in/ihababdelbasset-annaki/' },
      { label: 'GitHub', href: person.github },
    ],
  },
];

const link = 'transition-colors hover:text-paper';

export default function Footer() {
  return (
    <footer className="bg-navy-950 text-navy-300">
      <div className="page border-t border-navy-800 py-12 text-[14px]">
        <div className="grid gap-10 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <p className="text-[17px] text-paper">{person.name}</p>
            <p className="mt-2 max-w-[28ch]">{person.title}</p>
            <p className="mt-2">{person.location}</p>
          </div>
          {columns.map((c) => (
            <nav key={c.title} aria-label={c.title}>
              <p className="text-paper">{c.title}</p>
              <ul className="mt-3 space-y-2">
                {c.links.map((l) => (
                  <li key={l.label}>
                    {l.href.startsWith('/') ? (
                      <Link href={l.href} className={link}>
                        {l.label}
                      </Link>
                    ) : (
                      <a href={l.href} className={link} rel="me noopener">
                        {l.label}
                      </a>
                    )}
                  </li>
                ))}
              </ul>
            </nav>
          ))}
        </div>
        <p className="num mt-10 border-t border-navy-800 pt-6">
          © {new Date().getFullYear()} Ihababdelbasset ANNAKI. Tous droits réservés.
        </p>
      </div>
    </footer>
  );
}
