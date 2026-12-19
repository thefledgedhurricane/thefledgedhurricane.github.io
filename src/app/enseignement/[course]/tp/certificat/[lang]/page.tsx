import type { Metadata } from 'next';
import Link from 'next/link';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import Certificate from '@/components/tp/Certificate';
import { TP_COURSE, type Lang } from '@/lib/tp';

export const metadata: Metadata = { title: 'Certificat', robots: { index: false } };

export const dynamicParams = false;
export const generateStaticParams = () => ['python', 'c'].map((lang) => ({ course: TP_COURSE, lang }));

export default async function CertificatePage({ params }: { params: Promise<{ lang: string }> }) {
  const lang = (await params).lang as Lang;
  return (
    <>
      <Header />
      <main className="page max-w-4xl py-12 lg:py-16">
        <Link href={`/enseignement/${TP_COURSE}/tp/`} className="text-[14px] text-ink-600 hover:text-navy-900 print:hidden">
          Tous les TP
        </Link>
        <div className="mt-8">
          <Certificate lang={lang} />
        </div>
      </main>
      <Footer />
    </>
  );
}
