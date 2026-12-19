import type { Metadata } from 'next';
import Script from 'next/script';
import { Schibsted_Grotesk } from 'next/font/google';
import SmoothScroll from '@/components/motion/SmoothScroll';
import PageTransition from '@/components/motion/PageTransition';
import CursorLabel from '@/components/motion/CursorLabel';
import GridOverlay from '@/components/GridOverlay';
import Scramble from '@/components/motion/Scramble';
import Magnetic from '@/components/motion/Magnetic';
import { person } from '@/lib/profile';
import './globals.css';

const sans = Schibsted_Grotesk({
  subsets: ['latin'],
  variable: '--font-sans',
  display: 'swap',
});

export const metadata: Metadata = {
  metadataBase: new URL(process.env.URL ?? 'https://thefledgedhurricane.github.io'),
  title: { default: `${person.name}, docteur en IA et réalité virtuelle`, template: `%s | ${person.name}` },
  description: person.pitch,
  icons: {
    icon: [
      { url: '/favicon.svg', type: 'image/svg+xml' },
      { url: '/favicon.ico', sizes: '16x16 32x32 48x48' },
    ],
    apple: '/apple-touch-icon.png',
  },
  manifest: '/site.webmanifest',
  openGraph: {
    type: 'website',
    locale: 'fr_FR',
    title: person.name,
    description: person.pitch,
    images: [{ url: '/og/site.png', width: 1200, height: 627 }],
  },
  twitter: { card: 'summary_large_image', images: ['/og/site.png'] },
};

// Runs before first paint: enables motion styles, and the intro curtain on a first visit to the home page.
const boot = `(function(){try{var d=document.documentElement;if(matchMedia('(prefers-reduced-motion: reduce)').matches&&location.search.indexOf('motion')<0&&!sessionStorage.getItem('force-motion'))return;d.classList.add('js-motion');if(location.pathname==='/'&&!sessionStorage.getItem('intro-seen'))d.classList.add('intro');}catch(e){}})();`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="fr" className={sans.variable} suppressHydrationWarning>
            <body>
        <Script id="boot" strategy="beforeInteractive">{boot}</Script>
        <SmoothScroll />
        <PageTransition />
        <CursorLabel />
        <GridOverlay />
        <Scramble />
        <Magnetic />
        {children}
      </body>
    </html>
  );
}
