/** Runs a solution against its tests, and keeps the validated ones in this browser. */
import { exercises, type Exercise, type Lang } from './tp';

export type TestResult = { label: string; ok: boolean; output: string; error: string };
export type Verdict = { passed: boolean; compileError?: string; tests: TestResult[] };

type Run = { output: string; error: string };

const workers: Partial<Record<Lang, { worker: Worker; ready: Promise<void> }>> = {};

function getWorker(lang: Lang) {
  let w = workers[lang];
  if (w) return w;
  const worker =
    lang === 'c' ? new Worker('/tp/c-worker.js', { type: 'module' }) : new Worker('/tp/python-worker.js');
  const ready = new Promise<void>((resolve, reject) => {
    const fail = () => {
      stop(lang);
      reject(new Error('Le moteur d’exécution n’a pas pu être chargé. Vérifiez votre connexion puis réessayez.'));
    };
    worker.addEventListener('error', fail);
    worker.addEventListener('message', ({ data }) => {
      if (data.type === 'ready') resolve();
      if (data.type === 'failed') fail();
    });
  });
  w = workers[lang] = { worker, ready };
  return w;
}

function stop(lang: Lang) {
  workers[lang]?.worker.terminate();
  delete workers[lang];
}

/** Downloads the engine ahead of the first « Vérifier ». */
export function preload(lang: Lang) {
  return getWorker(lang).ready;
}

function execute(ex: Exercise, code: string): Promise<{ compileError?: string; runs: Run[] }> {
  const { worker, ready } = getWorker(ex.lang);
  return ready.then(
    () =>
      new Promise((resolve) => {
        let timer: ReturnType<typeof setTimeout>;
        const limit = (ms: number) => {
          clearTimeout(timer);
          timer = setTimeout(() => {
            worker.removeEventListener('message', listen);
            stop(ex.lang);
            resolve({
              runs: ex.tests.map(() => ({ output: '', error: 'Trop long : le programme contient sans doute une boucle sans fin.' })),
            });
          }, ms);
        };
        const listen = ({ data }: MessageEvent) => {
          // Compiling can be slow on a small machine; running a TP should not be.
          if (data.type === 'running') limit(8000);
          if (data.type !== 'done') return;
          clearTimeout(timer);
          worker.removeEventListener('message', listen);
          resolve(data);
        };
        worker.addEventListener('message', listen);
        limit(ex.lang === 'c' ? 60000 : 10000);
        worker.postMessage({ code, tests: ex.tests, harness: ex.harness });
      }),
  );
}

export async function verify(ex: Exercise, code: string): Promise<Verdict> {
  const { compileError, runs } = await execute(ex, code);
  if (compileError) return { passed: false, compileError, tests: [] };
  const tests = ex.tests.map((t, i) => {
    const { output, error } = runs[i];
    let rest = output;
    const found = t.expect.every((pattern) => {
      const m = new RegExp(pattern, 'i').exec(rest);
      if (m) rest = rest.slice(m.index + m[0].length);
      return !!m;
    });
    return { label: t.label, ok: found && !error, output, error };
  });
  return { passed: tests.every((t) => t.ok), tests };
}

/* --- what the student has validated ------------------------------------------------------- */

const KEY = 'tp:algorithmique';

export type Saved = Record<string, { code: string; passed?: string }>;

export function load(): Saved {
  try {
    return JSON.parse(localStorage.getItem(KEY) ?? '{}');
  } catch {
    return {};
  }
}

/** `passed` holds the code that was validated, so the certificate can check it again. */
export function save(id: string, code: string, passed?: boolean) {
  const all = load();
  all[id] = { code, passed: passed ? code : all[id]?.passed };
  localStorage.setItem(KEY, JSON.stringify(all));
}

/**
 * Run every validated solution again. A certificate is only delivered when all pass now,
 * so marking an exercise as done by hand in the browser storage is not enough.
 */
export async function recheck(lang: Lang, onStep: (done: number, total: number) => void) {
  const list = exercises.filter((e) => e.lang === lang);
  const saved = load();
  const failed: Exercise[] = [];
  for (const [i, ex] of list.entries()) {
    onStep(i, list.length);
    const code = saved[ex.id]?.passed;
    if (!code || !(await verify(ex, code)).passed) failed.push(ex);
  }
  return failed;
}
