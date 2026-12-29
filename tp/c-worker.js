/*
 * Compiles a student's C program with clang (WebAssembly build from YoWASP) and runs it
 * with a small WASI layer: keyboard input, screen output and exit are all a TP needs.
 */
import { runClang } from 'https://cdn.jsdelivr.net/npm/@yowasp/clang@22.0.0-git20695-13/gen/bundle.js';

const enc = new TextEncoder();
const dec = new TextDecoder();
const LIMIT = 20000;

function runWasm(module, stdin) {
  let memory;
  let output = '';
  let input = enc.encode(stdin);
  const view = () => new DataView(memory.buffer);
  const iovs = (ptr, len) =>
    Array.from({ length: len }, (_, i) =>
      new Uint8Array(memory.buffer, view().getUint32(ptr + 8 * i, true), view().getUint32(ptr + 8 * i + 4, true)));
  class Exit {
    constructor(code) { this.code = code; }
  }
  const wasi = {
    fd_write(fd, ptr, len, written) {
      let total = 0;
      for (const chunk of iovs(ptr, len)) {
        output += dec.decode(chunk.slice());
        total += chunk.length;
      }
      if (output.length > LIMIT) throw new Error('Le programme affiche trop de texte (boucle sans fin ?)');
      view().setUint32(written, total, true);
      return 0;
    },
    fd_read(fd, ptr, len, read) {
      let total = 0;
      for (const chunk of iovs(ptr, len)) {
        const n = Math.min(chunk.length, input.length);
        chunk.set(input.subarray(0, n));
        input = input.subarray(n);
        total += n;
        if (n < chunk.length) break;
      }
      view().setUint32(read, total, true);
      return 0;
    },
    fd_fdstat_get(fd, ptr) {
      if (fd > 2) return 8;
      new Uint8Array(memory.buffer, ptr, 24).fill(0);
      view().setUint8(ptr, 2); // a character device
      return 0;
    },
    fd_prestat_get: () => 8,
    fd_close: () => 0,
    fd_seek: () => 70,
    environ_sizes_get(count, size) { view().setUint32(count, 0, true); view().setUint32(size, 0, true); return 0; },
    environ_get: () => 0,
    args_sizes_get(count, size) { view().setUint32(count, 0, true); view().setUint32(size, 0, true); return 0; },
    args_get: () => 0,
    clock_time_get(id, precision, ptr) { view().setBigUint64(ptr, BigInt(Date.now()) * 1000000n, true); return 0; },
    random_get(ptr, len) { crypto.getRandomValues(new Uint8Array(memory.buffer, ptr, len)); return 0; },
    proc_exit(code) { throw new Exit(code); },
  };
  // Anything else the C library imports answers « not supported ».
  const imports = {};
  for (const imp of WebAssembly.Module.imports(module)) {
    imports[imp.module] ??= {};
    imports[imp.module][imp.name] = wasi[imp.name] ?? (() => 52);
  }
  try {
    const instance = new WebAssembly.Instance(module, imports);
    memory = instance.exports.memory;
    instance.exports._start();
  } catch (e) {
    if (!(e instanceof Exit)) return { output, error: `Arrêt du programme : ${e.message}` };
  }
  return { output, error: '' };
}

async function compile(files) {
  let log = '';
  const collect = (bytes) => { if (bytes) log += dec.decode(bytes.slice()); };
  const sources = Object.keys(files);
  try {
    const out = await runClang(['clang', '-Wall', ...sources, '-o', 'prog.wasm', '-lm'], files, { stdout: collect, stderr: collect });
    return { wasm: out['prog.wasm'], log };
  } catch (e) {
    return { wasm: null, log: log || String(e) };
  }
}

const ready = compile({ 'warmup.c': 'int main(void) { return 0; }\n' }).then((r) => {
  if (!r.wasm) throw new Error(r.log);
  postMessage({ type: 'ready' });
});

ready.catch((e) => postMessage({ type: 'failed', message: String(e) }));

self.onmessage = async ({ data }) => {
  await ready;
  const files = data.harness ? { 'maths.c': data.code, 'main.c': data.harness } : { 'main.c': data.code };
  const { wasm, log } = await compile(files);
  if (!wasm) {
    postMessage({ type: 'done', compileError: log, runs: [] });
    return;
  }
  const module = await WebAssembly.compile(wasm);
  postMessage({ type: 'running' });
  postMessage({ type: 'done', warnings: log, runs: data.tests.map((t) => runWasm(module, t.stdin || '')) });
};
