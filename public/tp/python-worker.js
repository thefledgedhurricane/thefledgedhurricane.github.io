/* Runs a student's Python program in Pyodide, away from the page so it can be stopped. */
const BASE = 'https://cdn.jsdelivr.net/pyodide/v0.28.3/full/';
importScripts(BASE + 'pyodide.js');

const RUNNER = `
import builtins, io, sys, traceback

def run(code, stdin, after):
    lines = stdin.split("\\n")
    out = io.StringIO()
    def fake_input(prompt=""):
        out.write(str(prompt))
        if not lines or (len(lines) == 1 and lines[0] == ""):
            raise EOFError("input() est appelé plus de fois qu'il n'y a de valeurs. Lisez chaque valeur une seule fois : les lignes input() du code de départ comptent déjà.")
        value = lines.pop(0)
        out.write("\\n")
        return value
    old = sys.stdout, sys.stderr, builtins.input
    sys.stdout = sys.stderr = out
    builtins.input = fake_input
    error = ""
    try:
        space = {"__name__": "__main__"}
        exec(compile(code, "tp.py", "exec"), space)
        if after:
            exec(compile(after, "test.py", "exec"), space)
    except BaseException as e:
        error = "".join(traceback.format_exception_only(type(e), e)).strip()
    finally:
        sys.stdout, sys.stderr, builtins.input = old
    return [out.getvalue()[:20000], error]
`;

const ready = loadPyodide({ indexURL: BASE }).then((py) => {
  py.runPython(RUNNER);
  postMessage({ type: 'ready' });
  return py;
});

ready.catch((e) => postMessage({ type: 'failed', message: String(e) }));

onmessage = async ({ data }) => {
  const py = await ready;
  const run = py.globals.get('run');
  const runs = data.tests.map((t) => {
    const result = run(data.code, t.stdin || '', t.after || '');
    const [output, error] = result.toJs();
    result.destroy();
    return { output, error };
  });
  run.destroy();
  postMessage({ type: 'done', runs });
};
