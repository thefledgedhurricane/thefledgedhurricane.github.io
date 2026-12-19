import type { Metadata } from 'next';
import { notFound } from 'next/navigation';
import { share } from '@/lib/share';
import Header from '@/components/Header';
import LessonClient from '@/components/lms/LessonClient';
import { courses, getCourse } from '@/lib/courses';
import { deckCourses, getDeckCourse } from '@/lib/decks';
import SessionLesson from '@/components/lms/SessionLesson';
import Footer from '@/components/Footer';

type Params = { params: Promise<{ course: string; lesson: string }> };

export function generateStaticParams() {
  return [
    ...deckCourses.flatMap((c) => c.sessions.map((s) => ({ course: c.id, lesson: s.slug }))),
    ...courses.flatMap((c) => c.lessons.map((l) => ({ course: c.id, lesson: l.id }))),
  ];
}

export const dynamicParams = false;

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const p = await params;
  const deck = getDeckCourse(p.course);
  const session = deck?.sessions.find((s) => s.slug === p.lesson);
  if (deck && session) return share(`course-${deck.id}`, `${session.title}, ${deck.title}`, session.summary);
  const course = getCourse(p.course);
  const lesson = course?.lessons.find((l) => l.id === p.lesson);
  return lesson && course ? share(`course-${p.course}`, `${lesson.title}, ${course.title}`, lesson.description) : {};
}

export default async function LessonPage({ params }: Params) {
  const p = await params;
  const deck = getDeckCourse(p.course);
  if (deck) {
    const i = deck.sessions.findIndex((s) => s.slug === p.lesson);
    if (i === -1) notFound();
    return (
      <>
        <Header />
        <SessionLesson course={deck} index={i} />
        <Footer />
      </>
    );
  }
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
