/**
 * Moves a learner's progress (TP, courses, certificate name) from one browser to another
 * through a file. Nothing is sent anywhere. An imported TP is not taken on trust: the
 * certificate runs every solution again.
 */

const TP = 'tp:algorithmique';
const NAME = 'tp:nom';
const COURSES = 'lms:progress:v2';
const KIND = 'progression-annaki';

type Obj = Record<string, unknown>;

const isObj = (v: unknown): v is Obj => typeof v === 'object' && v !== null && !Array.isArray(v);

function read(key: string): Obj {
  try {
    const v = JSON.parse(localStorage.getItem(key) ?? '{}');
    return isObj(v) ? v : {};
  } catch {
    return {};
  }
}

export function exportProgress() {
  const data = { kind: KIND, version: 1, tp: read(TP), courses: read(COURSES), name: localStorage.getItem(NAME) ?? '' };
  const url = URL.createObjectURL(new Blob([JSON.stringify(data)], { type: 'application/json' }));
  const a = document.createElement('a');
  a.href = url;
  a.download = 'ma-progression.json';
  a.click();
  URL.revokeObjectURL(url);
}

/** Adds the file's progress to what this browser already has: nothing validated is lost. */
export async function importProgress(file: File) {
  const invalid = new Error('Ce fichier n’est pas une progression exportée depuis ce site.');
  if (file.size > 2_000_000) throw invalid;
  let data: unknown;
  try {
    data = JSON.parse(await file.text());
  } catch {
    throw invalid;
  }
  if (!isObj(data) || data.kind !== KIND || !isObj(data.tp)) throw invalid;

  const tp = read(TP);
  for (const [id, entry] of Object.entries(data.tp)) {
    if (!isObj(entry) || typeof entry.code !== 'string') continue;
    const mine = isObj(tp[id]) ? (tp[id] as Obj) : {};
    const passed = typeof entry.passed === 'string' ? entry.passed : mine.passed;
    tp[id] = { code: entry.code, passed };
  }
  localStorage.setItem(TP, JSON.stringify(tp));

  const theirs = isObj(data.courses) && isObj(data.courses.courses) ? data.courses.courses : null;
  if (theirs) {
    const mine = read(COURSES);
    const courses: Obj = isObj(mine.courses) ? mine.courses : {};
    for (const [id, c] of Object.entries(theirs)) {
      if (!isObj(c) || !isObj(c.lessons) || !Object.values(c.lessons).every(isObj)) continue;
      const old = isObj(courses[id]) ? (courses[id] as Obj) : {};
      courses[id] = { ...old, ...c, lessons: { ...(isObj(old.lessons) ? old.lessons : {}), ...c.lessons } };
    }
    localStorage.setItem(COURSES, JSON.stringify({ version: 2, courses }));
  }

  if (typeof data.name === 'string' && data.name && !localStorage.getItem(NAME)) {
    localStorage.setItem(NAME, data.name.slice(0, 60));
  }
}
