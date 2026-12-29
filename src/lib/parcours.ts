import iaMachineLearning from '../../content/parcours/ia-machine-learning.json';
import frontEnd from '../../content/parcours/developpement-front-end.json';
import backEnd from '../../content/parcours/developpement-back-end.json';
import webFullStack from '../../content/parcours/developpement-web-full-stack.json';
import { getCourse, levelLabel } from './courses';
import { deckLevelLabel, getDeckCourse } from './decks';

/**
 * A parcours is an ordered path through existing courses. It only points to them:
 * each course keeps its own page and its own progress, and can be followed alone.
 */
type RawStage = { title: string; goal: string; course: string; from?: number; to?: number };
type RawParcours = {
  id: string;
  title: string;
  subtitle: string;
  description: string;
  level: string;
  outcomes: string[];
  /** What a reader should know before the first stage. */
  before: string;
  /** The projects built along the way. */
  build: { title: string; text: string }[];
  stages: RawStage[];
};

export type Step = { slug: string; title: string; n: number };
export type Stage = {
  title: string;
  goal: string;
  course: { id: string; title: string; level: string };
  /** Set when the stage uses only some chapters of the course. */
  range: string | null;
  unit: 'chapitres' | 'leçons';
  hours: number;
  steps: Step[];
};
export type Parcours = Omit<RawParcours, 'stages'> & { stages: Stage[] };

function resolve(s: RawStage): Stage {
  const deck = getDeckCourse(s.course);
  if (deck) {
    const from = s.from ?? 1;
    const to = s.to ?? deck.sessions.length;
    const steps = deck.sessions.filter((x) => x.n >= from && x.n <= to).map(({ slug, title, n }) => ({ slug, title, n }));
    if (steps.length !== to - from + 1) throw new Error(`Parcours : chapitres ${from} à ${to} introuvables dans ${s.course}`);
    return {
      title: s.title,
      goal: s.goal,
      course: { id: deck.id, title: deck.title, level: deckLevelLabel[deck.level] },
      range: steps.length < deck.sessions.length ? `chapitres ${from} à ${to}` : null,
      unit: 'chapitres',
      hours: steps.length * deck.hoursPerSession,
      steps,
    };
  }
  const course = getCourse(s.course);
  if (!course) throw new Error(`Parcours : cours inconnu ${s.course}`);
  return {
    title: s.title,
    goal: s.goal,
    course: { id: course.id, title: course.title, level: levelLabel[course.level] },
    range: null,
    unit: 'leçons',
    hours: course.estimatedHours,
    steps: course.lessons.map((l, i) => ({ slug: l.id, title: l.title, n: i + 1 })),
  };
}

export const parcours: Parcours[] = [iaMachineLearning, frontEnd, backEnd, webFullStack].map((p: RawParcours) => ({ ...p, stages: p.stages.map(resolve) }));

export const getParcours = (id: string) => parcours.find((p) => p.id === id);
export const stepCount = (p: Parcours) => p.stages.reduce((n, s) => n + s.steps.length, 0);
export const totalHours = (p: Parcours) => p.stages.reduce((n, s) => n + s.hours, 0);
