import algorithmique from '../../content/courses/algorithmique.json';
import developpementWeb from '../../content/courses/developpement-web.json';
import langageC from '../../content/courses/langage-c.json';
import python from '../../content/courses/python.json';
import iaApprentissage from '../../content/courses/ia-apprentissage.json';
import sqlDatabases from '../../content/courses/sql-databases.json';
import dataEngineering from '../../content/courses/data-engineering.json';

export type CodeExample = {
  title: string;
  language: string;
  code: string;
  explanation?: string;
};

export type QuizQuestion = {
  id: string;
  question: string;
  options: { id: string; text: string }[];
  correctOptionId: string;
  explanation?: string;
};

export type LessonSection = {
  id: string;
  title: string;
  content: string;
  estimatedMinutes?: number;
  codeExamples?: CodeExample[];
  keyTakeaways?: string[];
};

export type PracticeExercise = {
  title: string;
  description: string;
  difficulty: 'easy' | 'medium' | 'hard';
  hints?: string[];
  solution?: string;
};

export type Lesson = {
  id: string;
  title: string;
  description: string;
  estimatedMinutes: number;
  objectives: string[];
  sections: LessonSection[];
  quiz?: QuizQuestion[];
  notebookUrl?: string;
  references?: { title: string; url: string; type: string }[];
  practiceExercises?: PracticeExercise[];
  type?: 'text' | 'interactive' | 'quiz' | 'video';
  interactiveCategory?: 'algorithms' | 'dataStructures' | 'graphs' | 'math' | 'all';
  cheatSheet?: string;
};

export type Course = {
  id: string;
  title: string;
  subtitle: string;
  description: string;
  level: 'beginner' | 'intermediate' | 'advanced';
  category: string;
  estimatedHours: number;
  prerequisites?: string[];
  learningOutcomes: string[];
  lessons: Lesson[];
  projectIdeas?: { title: string; description: string; difficulty: string }[];
};

type RawCourse = Omit<Course, 'id'> & { courseId: string };

const raw = [
  algorithmique,
  python,
  iaApprentissage,
  dataEngineering,
  sqlDatabases,
  developpementWeb,
  langageC,
] as unknown as RawCourse[];

export const courses: Course[] = raw.map(({ courseId, ...rest }) => ({ ...rest, id: courseId }));

export function getCourse(id: string) {
  return courses.find((c) => c.id === id);
}

export const levelLabel: Record<Course['level'], string> = {
  beginner: 'Débutant',
  intermediate: 'Intermédiaire',
  advanced: 'Avancé',
};

export const difficultyLabel: Record<PracticeExercise['difficulty'], string> = {
  easy: 'Facile',
  medium: 'Moyen',
  hard: 'Difficile',
};

export const PASS_MARK = 70;

/** Colab opens notebooks straight from the GitHub repository that hosts this site. */
export const NOTEBOOK_REPO = 'thefledgedhurricane/thefledgedhurricane.github.io';
export const NOTEBOOK_PATH_PREFIX = 'public';

export function colabUrl(notebookUrl: string) {
  if (notebookUrl.startsWith('http')) return notebookUrl;
  return `https://colab.research.google.com/github/${NOTEBOOK_REPO}/blob/main/${NOTEBOOK_PATH_PREFIX}${notebookUrl}`;
}

export function totalLessons() {
  return courses.reduce((n, c) => n + c.lessons.length, 0);
}
