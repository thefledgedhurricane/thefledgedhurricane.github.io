"""
Boîte à outils des cours du parcours web : celle de pk.py, plus des exemples réellement exécutés.

    sql(...)    requêtes lancées sur PostgreSQL (PGlite), avec la base souqly.sql
    js(...)     programme lancé par Node.js ; ts et tsx sont acceptés
    types(...)  ce que répond le compilateur TypeScript

Les sorties sont gardées dans outputs/. Pour un exemple nouveau ou modifié, définir PARCOURS_WEB :
un dossier où sont installés @electric-sql/pglite express zod typescript tsx react react-dom jsdom vitest
@testing-library/react @testing-library/user-event react-router @tanstack/react-query supertest jose.
"""

import hashlib
import math  # noqa: F401
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pk  # d’abord : il rend kit.py accessible
from pk import *  # noqa: F401,F403
import kit  # noqa: E402
from pk import code, esc

HERE = Path(__file__).resolve().parent
_SQL_KW = ("select from where and or not in is null as on join inner left right full outer cross using group by having order asc desc limit "
           "offset distinct insert into values update set delete create table view index unique primary key foreign references check default "
           "constraint alter add drop column begin commit rollback savepoint to with recursive union all except intersect case when then else end "
           "between like ilike exists any generated always identity cascade restrict explain analyze over partition rows returning conflict do "
           "nothing grant revoke role login password materialized refresh if interval for share isolation level serializable repeatable read "
           "true false type rename concurrently filter lateral row security enable policy trigger function language returns execute each before after").split()
_SQL_TY = "integer int text numeric date timestamptz boolean jsonb uuid bigint smallint real varchar time".split()
kit._LANG_KW["tsx"] = kit._LANG_KW["js"] | set("interface type enum implements readonly as keyof unknown any never string number boolean satisfies private".split())
kit._LANG_FN["tsx"] = kit._LANG_FN["js"]
_highlight = kit.highlight


def _hl(src, lang="python"):
    if lang in ("ts", "tsx", "jsx"):
        return _highlight(src, "tsx")
    if lang != "sql":
        return _highlight(src, lang)
    out = []
    for m in re.finditer(r"(?P<c>--[^\n]*)|(?P<s>'(?:[^']|'')*')|(?P<n>\b\d+(?:\.\d+)?\b)|(?P<w>[^\W\d]\w*)|(?P<o>.)", src, re.S):
        kind, v = m.lastgroup, m.group(0)
        if kind == "w":
            kind = "k" if v.lower() in _SQL_KW else "b" if v.lower() in _SQL_TY else "f" if src[m.end():m.end() + 1] == "(" and v.isalpha() and v.lower() in (
                "count sum avg min max round coalesce lower upper length now row_number rank lag extract concat nullif greatest abs date_trunc string_agg".split()) or v.lower() in ("row_number", "date_trunc", "string_agg", "dense_rank") else "o"
        out.append(esc(v) if kind == "o" else f'<span class="{kind}">{esc(v)}</span>')
    return "".join(out)


kit.highlight = _hl


def _cached(key_src, run, name):
    key = hashlib.sha1(key_src.encode()).hexdigest()[:16]
    pk.used.add(key)
    f = pk._STORE / f"{key}.txt"
    if not f.exists():
        env = os.environ.get("PARCOURS_WEB")
        if not env:
            raise SystemExit(f"{name} : exemple nouveau ou modifié, définir PARCOURS_WEB pour l’exécuter")
        pk._STORE.mkdir(exist_ok=True)
        d = Path(tempfile.mkdtemp(prefix="ex-", dir=env))
        try:
            text = run(Path(env), d)
        finally:
            shutil.rmtree(d)
        f.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")
    return f.read_text(encoding="utf-8").rstrip("\n")


def _run(cmd, cwd, name, ok=(0,)):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=120, env={**os.environ, "NO_COLOR": "1", "FORCE_COLOR": "0", "TZ": "Africa/Casablanca", "NODE_NO_WARNINGS": "1"})
    if r.returncode not in ok:
        raise SystemExit(f"{name} : échec\n{r.stdout[-1500:]}\n{r.stderr[-2500:]}")
    return r.stdout


def sql(src, name="", size="sm", prep="", base=True, out=True):
    """Requêtes et leurs vrais résultats. prep : instructions lancées avant, sans être montrées."""
    src = src.strip("\n")
    seed = (HERE / "souqly.sql").read_text(encoding="utf-8") if base else ""

    def run(env, d):
        (d / "p.sql").write_text(prep)
        (d / "q.sql").write_text(src)
        return _run(["node", str(HERE / "run_sql.mjs"), str(HERE / "souqly.sql") if base else "-", str(d / "p.sql"), str(d / "q.sql")], env, name or src[:40])

    text = _cached(f"sql\n{seed}\n{prep}\n{src}", run, name or src[:40])
    return code(src, name, out=text if out else None, size=size, lang="sql")


def js(src, name, size="sm", files=None, run="", lang=None, show_out=True):
    """
    Programme lancé par Node.js. files : autres fichiers {nom: contenu} que l’exemple importe.
    run : programme caché qui utilise l’exemple (l’exemple est alors importé sous son nom).
    """
    src = src.strip("\n")
    files = files or {}
    lang = lang or name.rsplit(".", 1)[-1]

    def go(env, d):
        base = name.replace("/", "_")
        for n, c in {base: src, **files}.items():
            (d / n).parent.mkdir(parents=True, exist_ok=True)
            (d / n).write_text(c, encoding="utf-8")
        entry = base
        if run:
            entry = "__run.tsx" if lang == "tsx" else "__run.mjs" if lang == "js" else "__run.ts"
            (d / entry).write_text(run, encoding="utf-8")
        (d / "package.json").write_text('{"type":"module"}')
        (d / "tsconfig.json").write_text('{"compilerOptions":{"jsx":"react-jsx","module":"esnext","moduleResolution":"bundler","target":"es2023"}}')
        cmd = ["node", str(env / "node_modules/tsx/dist/cli.mjs"), entry] if lang in ("ts", "tsx", "jsx") else ["node", entry]
        return _run(cmd, d, name)

    text = _cached("js\n" + name + "\n" + src + "\n" + run + "\n" + "\n".join(f"{k}\n{v}" for k, v in sorted(files.items())), go, name)
    return code(src, name, out=text if show_out else None, size=size, lang=lang)


def types(src, name, size="sm", files=None):
    """Montre les erreurs du compilateur TypeScript (mode strict), ou « aucune erreur »."""
    src = src.strip("\n")
    files = files or {}

    def go(env, d):
        for n, c in {name: src, **files}.items():
            (d / n).write_text(c, encoding="utf-8")
        (d / "package.json").write_text('{"type":"module"}')
        (d / "tsconfig.json").write_text('{"compilerOptions":{"strict":true,"noEmit":true,"noUncheckedIndexedAccess":true,"jsx":"react-jsx","module":"esnext",'
                                         '"moduleResolution":"bundler","target":"es2023","lib":["es2023","dom","dom.iterable"],"skipLibCheck":true,"allowImportingTsExtensions":true,"types":[]}}')
        t = _run([str(env / "node_modules/.bin/tsc"), "-p", ".", "--pretty", "false"], d, name, ok=(0, 1, 2))
        return re.sub(r"\((\d+),\d+\): error (TS\d+): ", r" ligne \1, \2 : ", t) or "aucune erreur"

    text = _cached("types\n" + name + "\n" + src + "\n".join(f"{k}\n{v}" for k, v in sorted(files.items())), go, name)
    return code(src, name, out=text, size=size, lang="tsx")


def project(step, items, result):
    """Étape du projet fil rouge, à la fin de chaque chapitre."""
    return pk.lead(step) + pk.corr(items, animate=False) + pk.co("ex", "Vous avez réussi si…", result)


# --- serveurs d’exemple -------------------------------------------------------------------
# Programme caché : lance l’application Express de l’exemple et affiche chaque échange.
VISITE = """
export async function visite(app, demandes, { entetes = [], max = 230 } = {}) {
  const s = app.listen(0); await new Promise((r) => s.once('listening', r));
  const url = `http://127.0.0.1:${s.address().port}`;
  for (const d of demandes) {
    const { m = 'GET', p, json, corps, h = {}, note } = typeof d === 'string' ? { p: d } : d;
    const r = await fetch(url + p, { method: m, redirect: 'manual',
      headers: { ...(json ? { 'content-type': 'application/json' } : {}), ...h }, body: json ? JSON.stringify(json) : corps });
    const t = await r.text();
    console.log(`${m} ${p}${note ? '  (' + note + ')' : ''}  →  ${r.status}`);
    for (const e of entetes) if (r.headers.get(e)) console.log(`  ${e}: ${r.headers.get(e)}`);
    if (t) console.log('  ' + (t.length > max ? t.slice(0, max) + '…' : t));
  }
  s.close(); s.closeAllConnections();
}
"""
# Même interface que le fichier db.js montré dans le cours (paquet pg), sur une base PGlite en mémoire.
DB = """
import { PGlite } from '@electric-sql/pglite';
import { readFileSync } from 'node:fs';
const base = await PGlite.create();
await base.exec(readFileSync(new URL('./souqly.sql', import.meta.url), 'utf8'));
const rend = (r) => ({ rows: r.rows, rowCount: r.fields.length ? r.rows.length : r.affectedRows });
export const db = { query: async (t, v) => rend(await base.query(t, v)), exec: (t) => base.exec(t) };
export const transaction = (travail) => base.transaction((tx) => travail({ query: async (t, v) => rend(await tx.query(t, v)) }));
"""


def api(src, name, demandes, size="sm", files=None, entetes=(), db=False, max=230, imp="app"):
    """Exemple qui exporte une application Express ; demandes = tableau JavaScript des requêtes envoyées."""
    files = {"_visite.mjs": VISITE, **(files or {})}
    if db:
        files |= {"db.js": DB, "souqly.sql": (HERE / "souqly.sql").read_text(encoding="utf-8")}
    import json
    run = (f"import {{ {imp} }} from './{name.replace('/', '_')}';\nimport {{ visite }} from './_visite.mjs';\n"
           f"await visite({imp}, {demandes}, {{ entetes: {json.dumps(list(entetes))}, max: {max} }});\nprocess.exit(0);")
    return js(src, name, size=size, files=files, run=run)


# --- composants React ---------------------------------------------------------------------
# Navigateur simulé (jsdom), chargé avant React ; `html` affiche ce que contient la page.
DOM = """
import { JSDOM } from 'jsdom';
const d = new JSDOM('<!doctype html><html><body></body></html>', { url: 'http://localhost/', pretendToBeVisual: true });
for (const k of ['window', 'document', 'HTMLElement', 'HTMLInputElement', 'HTMLFormElement', 'Element', 'Node', 'Event', 'MouseEvent', 'KeyboardEvent',
  'InputEvent', 'CustomEvent', 'MutationObserver', 'DocumentFragment', 'getComputedStyle', 'localStorage', 'FormData', 'requestAnimationFrame', 'cancelAnimationFrame'])
  Object.defineProperty(globalThis, k, { value: k === 'window' ? d.window : typeof d.window[k] === 'function' && !/^[A-Z]/.test(k) ? d.window[k].bind(d.window) : d.window[k], configurable: true, writable: true });
Object.defineProperty(globalThis, 'navigator', { value: d.window.navigator, configurable: true });
globalThis.IS_REACT_ACT_ENVIRONMENT = true;
export const html = (n = document.body) => n.innerHTML.replace(/^<div>|<\\/div>$/g, '');
"""


def composant(src, name, scenario, size="sm", files=None, show_out=True):
    """Composant React rendu dans un navigateur simulé. scenario : code caché qui l’utilise (render, screen, clic, html)."""
    noms = ", ".join(re.findall(r"export (?:function|const) (\w+)", src))
    run = ("import './_dom.mjs';\nimport { html } from './_dom.mjs';\nimport * as React from 'react';\n"
           "const { render, screen, act, waitFor, within } = await import('@testing-library/react');\n"
           "const user = (await import('@testing-library/user-event')).default.setup();\n"
           "const attendre = (ms: number) => act(() => new Promise<void>((r) => setTimeout(r, ms)));\n"
           f"const {{ {noms} }} = await import('./{name}');\n{scenario}\nprocess.exit(0);")
    return js(src, name, size=size, files={"_dom.mjs": DOM, **(files or {})}, run=run, lang="tsx", show_out=show_out)
