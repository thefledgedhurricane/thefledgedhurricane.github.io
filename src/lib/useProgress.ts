'use client';

import { useCallback, useEffect, useState } from 'react';
import { getCourseProgress, markLessonCompleted, resetCourseProgress, type CourseProgress } from './lms-storage';
import type { Course } from './courses';

/** Progress for one course, read from localStorage after mount (the pages are static). */
export function useProgress(course: Course) {
  const [progress, setProgress] = useState<CourseProgress | null>(null);

  useEffect(() => {
    setProgress(getCourseProgress(course.id));
  }, [course.id]);

  const done = useCallback((lessonId: string) => !!progress?.lessons[lessonId]?.completed, [progress]);

  /** A lesson opens once every earlier lesson is completed. */
  const unlocked = useCallback(
    (index: number) => course.lessons.slice(0, index).every((l) => done(l.id)),
    [course.lessons, done],
  );

  const complete = useCallback(
    (lessonId: string, quizScore?: number) => {
      markLessonCompleted(course.id, lessonId, quizScore);
      setProgress(getCourseProgress(course.id));
    },
    [course.id],
  );

  const reset = useCallback(() => {
    resetCourseProgress(course.id);
    setProgress(getCourseProgress(course.id));
  }, [course.id]);

  const completedCount = course.lessons.filter((l) => done(l.id)).length;

  return { ready: progress !== null, progress, done, unlocked, complete, reset, completedCount };
}
