import { readFileSync } from 'node:fs';
import path from 'node:path';
import type { QuizQuestion } from '@/lib/courses';

/**
 * The reading version of a session, extracted from its deck by scripts/import_decks.py.
 * Read at build time only (server components), so the HTML never ships twice.
 */

export type ChapterBlock = { kind: 'chapter'; id: string; title: string; sub: string };
export type SectionBlock = {
  kind: 'section';
  id: string;
  title: string;
  tag: string;
  tone: '' | 'v' | 'g' | 'a' | 'r' | 'n';
  /** Corrections: closed until the learner opens them. */
  folded: boolean;
  html: string;
  /** Steps of the slide animation, replayed on the page; 0 when static. */
  steps: number;
  notes: string;
};
export type QuestionBlock = {
  kind: 'quiz';
  id: string;
  title: string;
  tag: string;
  notes: string;
  question: string;
  options: { id: string; html: string }[];
  answer: string;
  explanation: string;
};
export type Block = ChapterBlock | SectionBlock | QuestionBlock;

export function loadSessionBlocks(courseId: string, slug: string): Block[] {
  const file = path.join(process.cwd(), 'content', 'decks', courseId, `${slug}.json`);
  return (JSON.parse(readFileSync(file, 'utf-8')) as { blocks: Block[] }).blocks;
}

/** The end-of-session quiz, written by scripts/quizzes/build.py. */
export function loadSessionQuiz(courseId: string, slug: string): QuizQuestion[] {
  const file = path.join(process.cwd(), 'content', 'quizzes', `${courseId}.json`);
  const all = JSON.parse(readFileSync(file, 'utf-8')) as Record<string, QuizQuestion[]>;
  return all[slug] ?? [];
}

export type TocEntry = { id: string; title: string; chapter: boolean };

export const tocOf = (blocks: Block[]): TocEntry[] =>
  blocks.map((b) => ({ id: b.id, title: b.title, chapter: b.kind === 'chapter' }));
