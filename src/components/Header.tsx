import Link from 'next/link';
import HeaderMotion from './motion/HeaderMotion';

const nav = [
  { href: '/#recherche', label: 'Recherche' },
  { href: '/#publications', label: 'Publications' },
  { href: '/enseignement/', label: 'Enseignement' },
  { href: '/articles/', label: 'Articles' },
  { href: '/ia-entreprises/', label: 'Entreprises' },
  { href: '/#contact', label: 'Contact' },
];

/**
 * On the home page the header floats over everything, in white with difference blending,
 * so it reads on both the white and the navy sections; it slips away while scrolling down.
 */
export default function Header({ overlay = false }: { overlay?: boolean }) {
  const tone = overlay ? 'text-paper' : 'text-ink-900';
  const inner = (
    <div className={`page flex h-20 items-center justify-between text-[15px] ${tone}`}>
      <Link href="/" className="u-link whitespace-nowrap font-medium tracking-[-0.01em]">
        I. Annaki
      </Link>
      <nav aria-label="Navigation principale">
        <ul className="flex items-center gap-3 text-[13px] sm:gap-8 sm:text-[15px]">
          {nav.map((item) => (
            <li key={item.href} className={item.href === '/#publications' ? 'hidden md:block' : item.href === '/#recherche' || item.href === '/#contact' ? 'hidden sm:block' : ''}>
              <Link href={item.href} data-scramble className={`u-link ${overlay ? '' : 'text-ink-600 hover:text-ink-900'}`}>
                {item.label}
              </Link>
            </li>
          ))}
        </ul>
      </nav>
    </div>
  );

  if (!overlay) return <header className="border-b border-ink-200">{inner}</header>;
  return (
    <HeaderMotion className="pointer-events-none fixed inset-x-0 top-0 z-[70] mix-blend-difference [&_a]:pointer-events-auto">
      {inner}
    </HeaderMotion>
  );
}
