import type { Metadata } from 'next';
import Link from 'next/link';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import TpBoard from '@/components/tp/TpBoard';
import { TP_COURSE } from '@/lib/tp';

export const metadata: Metadata = {
  title: 'Travaux pratiques et certificats',
  description: 'TP de Python et de langage C corrigés automatiquement, avec un certificat par langage.',
};

export const dynamicParams = false;
export const generateStaticParams = () => [{ course: TP_COURSE }];

export default function TpPage() {
  return (
    <>
      <Header />
      <main className="page py-16 lg:py-24">
        <Link href={`/enseignement/${TP_COURSE}/`} className="text-[14px] text-ink-600 hover:text-navy-900">
          Retour au cours
        </Link>
        <h1 className="mt-8 text-5xl lg:text-6xl">Travaux pratiques</h1>
        <p className="mb-14 mt-6 max-w-measure text-ink-700">
          Écrivez votre code ici, vérifiez-le, et validez tous les TP d’un langage pour obtenir son certificat.
          Votre progression reste enregistrée dans ce navigateur.
        </p>
        <TpBoard />
      </main>
      <Footer />
    </>
  );
}
