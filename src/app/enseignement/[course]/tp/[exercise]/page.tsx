import type { Metadata } from 'next';
import { share } from '@/lib/share';
import Link from 'next/link';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import TpExercise from '@/components/tp/TpExercise';
import { exercises, getExercise, TP_COURSE } from '@/lib/tp';

type Params = { params: Promise<{ exercise: string }> };

export const dynamicParams = false;
export const generateStaticParams = () => exercises.map((e) => ({ course: TP_COURSE, exercise: e.id }));

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const ex = getExercise((await params).exercise);
  return ex ? share('tp', ex.title, ex.statement[0]) : {};
}

export default async function ExercisePage({ params }: Params) {
  const id = (await params).exercise;
  return (
    <>
      <Header />
      <main className="page py-12 lg:py-16">
        <Link href={`/enseignement/${TP_COURSE}/tp/`} className="text-[14px] text-ink-600 hover:text-navy-900">
          Tous les TP
        </Link>
        <div className="mt-8">
          <TpExercise key={id} id={id} />
        </div>
      </main>
      <Footer />
    </>
  );
}
