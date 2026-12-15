import type { Metadata } from 'next';
import { notFound } from 'next/navigation';
import Header from '@/components/Header';
import LessonClient from '@/components/lms/LessonClient';
import { courses, getCourse } from '@/lib/courses';

type Params = { params: Promise<{ course: string; lesson: string }> };

export function generateStaticParams() {
  return courses.flatMap((c) => c.lessons.map((l) => ({ course: c.id, lesson: l.id })));
}

export const dynamicParams = false;

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const p = await params;
  const course = getCourse(p.course);
  const lesson = course?.lessons.find((l) => l.id === p.lesson);
  return lesson && course ? { title: `${lesson.title}, ${course.title}`, description: lesson.description } : {};
}

export default async function LessonPage({ params }: Params) {
  const p = await params;
  const course = getCourse(p.course);
  const index = course?.lessons.findIndex((l) => l.id === p.lesson) ?? -1;
  if (!course || index === -1) notFound();

  return (
    <>
      <Header />
      <LessonClient course={course} index={index} />
    </>
  );
}
