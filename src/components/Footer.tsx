import Link from 'next/link';
import { person } from '@/lib/profile';

export default function Footer() {
  return (
    <footer className="bg-navy-950 text-navy-300">
      <div className="page flex flex-col gap-6 border-t border-navy-800 py-10 text-[14px] sm:flex-row sm:items-center sm:justify-between">
        <p>
          {person.name}, {person.location}
        </p>
        <div className="flex flex-wrap gap-x-8 gap-y-2">
          <Link href="/enseignement/" className="transition-colors hover:text-paper">
            Cours en ligne
          </Link>
          <Link href="/confidentialite/" className="transition-colors hover:text-paper">
            Confidentialité et mentions légales
          </Link>
          <a href={person.github} className="transition-colors hover:text-paper" rel="me noopener">
            GitHub
          </a>
          <span className="num">© {new Date().getFullYear()}</span>
        </div>
      </div>
    </footer>
  );
}
