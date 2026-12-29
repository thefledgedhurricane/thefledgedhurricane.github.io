"""
Boîte à outils des cours de front-end : celle de sk.py, plus un vrai navigateur (Chrome sans fenêtre).

    rendu(src, name, corps, cadres)   photo de la page, en un ou plusieurs formats d’écran
    navig(src, name)                  programme exécuté dans une page ; montre ce qu’il écrit

Pour un exemple nouveau ou modifié, définir PARCOURS_WEB et PARCOURS_NEXT, et avoir google-chrome.
"""

import base64
import functools
import html as _h
import http.server
import json
import os
import re
import subprocess
import tempfile
import threading
from pathlib import Path

from sk import *
from sk import _files, _stocke, code

RESET = """*,*::before,*::after{box-sizing:border-box}body{margin:0;font:16px/1.5 "Noto Sans",system-ui,sans-serif;color:#16233a;background:#fff}
img{max-width:100%;display:block}button,input,select,textarea{font:inherit}"""


class _Muet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def _chrome(dossier, args, page="_cadres.html"):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Muet, directory=str(dossier)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
            return subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--lang=fr-FR", f"--user-data-dir={prof}", *args, f"http://127.0.0.1:{s.server_port}/{page}"],
                                  capture_output=True, text=True, timeout=60, env={**os.environ, "LANGUAGE": "fr", "TZ": "Africa/Casablanca"})
    finally:
        s.shutdown()


_TW = """
import { compile } from '@tailwindcss/node'; import fs from 'node:fs';
const css = fs.readFileSync('_entree.css', 'utf8'), html = fs.readFileSync('_corps.html', 'utf8');
const c = await compile(css, { base: process.cwd(), onDependency() {} });
fs.writeFileSync('_tw.css', c.build([...new Set(html.split(/[\\s"'`<>=]+/))]));
"""


def rendu(src, name, corps="", cadres=((560, 260),), css="", size="xs", alt="", tailwind=False, reset=True, w=760, script="", montre=True, attributs="", tete=""):
    """src est la feuille de style (name en .css) ou le corps (name en .html). cadres : (largeur, hauteur[, titre[, options]]) ;
    options : {"sombre": True, "dir": "rtl", "corps": …, "attr": 'data-theme="x"'}."""
    src = src.strip("\n")
    est_css = name.endswith(".css")
    cadres = [(*c, *(("", {})[len(c) - 2:])) for c in cadres]

    def go(base, d):
        style = (RESET if reset and not tailwind else "") + css + (src if est_css else "")
        commun = corps if est_css else (corps or src)
        if tailwind:
            _files(d, {"_entree.css": '@import "tailwindcss";\n' + css + (src if est_css else ""), "_corps.html": commun + "".join(c[3].get("corps", "") for c in cadres), "_tw.mjs": _TW})
            r = subprocess.run(["node", "_tw.mjs"], cwd=d, capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(f"{name} : {r.stderr[-1500:]}")
            style = (Path(d) / "_tw.css").read_text()
        blocs = []
        for i, (lw, lh, titre, o) in enumerate(cadres):
            _files(d, {f"c{i}.html": f'<!doctype html><html lang="{o.get("lang", "fr")}" dir="{o.get("dir", "ltr")}" {o.get("attr", attributs)}><meta charset="utf-8">{tete}<style>{style}</style><body>{o.get("corps", commun)}</body><script type="module">{script}{o.get("script", "")}</script></html>'})
            t = f"<figcaption>{_h.escape(titre)}</figcaption>" if titre else ""
            blocs.append(f'<figure style="width:{lw + 2}px">{t}<iframe src="c{i}.html" style="width:{lw}px;height:{lh}px;color-scheme:{"dark" if o.get("sombre") else "light"}"></iframe></figure>')
        larg = sum(c[0] + 2 for c in cadres) + 14 * (len(cadres) - 1) + 4
        haut = max(c[1] for c in cadres) + 6 + (24 if any(c[2] for c in cadres) else 0)
        _files(d, {"_cadres.html": f'<!doctype html><meta charset="utf-8"><style>body{{margin:2px;display:flex;gap:14px;background:#fff;font:600 14px/24px "Noto Sans",sans-serif;color:#51617a}}figure{{margin:0;flex:none}}iframe{{border:1px solid #cdd6e2;border-radius:6px;display:block}}</style>{"".join(blocs)}'})
        f = Path(d) / "_vue.png"
        r = _chrome(d, [f"--window-size={max(larg, 500)},{haut}", "--force-device-scale-factor=1.6", "--virtual-time-budget=3000", f"--screenshot={f}"])
        if not f.exists():
            raise SystemExit(f"{name} : pas d’image\n{r.stderr[-800:]}")
        nx = Path(os.environ["PARCOURS_NEXT"]) / "node_modules/sharp"
        subprocess.run(["node", "-e", f"require({json.dumps(str(nx))})('_vue.png').extract({{left:0,top:0,width:{round(larg * 1.6)},height:{round(haut * 1.6) - 1}}}).webp({{quality:82}}).toFile('_vue.webp')"], cwd=d, check=True)
        return json.dumps([larg, haut, base64.b64encode((Path(d) / "_vue.webp").read_bytes()).decode()])

    larg, haut, b64 = json.loads(_stocke("rendu", name, src, [corps, [list(c) for c in cadres], css, tailwind, reset, script, attributs] + ([tete] if tete else []), go, "PARCOURS_WEB"))
    img = f'<img src="data:image/webp;base64,{b64}" width="{larg}" height="{haut}" alt="{_h.escape(alt or "Résultat dans le navigateur", quote=True)}" style="display:block;width:100%;max-width:{min(larg, w)}px;height:auto;margin:10px auto 0">'
    return (code(src, name, size=size, lang="css" if est_css else "html") if montre else "") + img


_LANCE = """
import { chromium } from '@playwright/test';
const b = await chromium.launch({ channel: 'chrome' });
const p = await (await b.newContext({ locale: 'fr-FR', timezoneId: 'Africa/Casablanca' })).newPage();
await p.goto(process.argv[2]);
await p.waitForFunction(() => window._fini, null, { timeout: Number(process.argv[3]) });
console.log((await p.evaluate(() => window._s)).join('\\n'));
await b.close();
"""


def navig(src, name, files=None, size="xs", html="", attente=20000, montre=True):
    """Module JavaScript exécuté dans une page servie en HTTP ; console.log est affiché."""
    src = src.strip("\n")

    def go(base, d):
        page = f"""<!doctype html><html lang="fr"><meta charset="utf-8"><body>{html}
<script>window._s=[];const _f=(x)=>typeof x==='string'?x:JSON.stringify(x);console.log=(...a)=>{{_s.push(a.map(_f).join(' '))}};
addEventListener('error',e=>_s.push('ERREUR '+e.message));addEventListener('unhandledrejection',e=>_s.push('ERREUR '+(e.reason?.message??e.reason)));</script>
<script type="module">try{{await import("./{name}")}}catch(e){{_s.push('ERREUR '+e.message)}}window._fini=true</script></body></html>"""
        _files(d, {**(files or {}), name: src, "_cadres.html": page, "_lance.mjs": _LANCE})
        s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Muet, directory=str(d)))
        threading.Thread(target=s.serve_forever, daemon=True).start()
        try:
            r = subprocess.run(["node", "_lance.mjs", f"http://localhost:{s.server_port}/_cadres.html", str(attente)], cwd=d, capture_output=True, text=True, timeout=60)
        finally:
            s.shutdown()
        t = r.stdout.strip("\n")
        if r.returncode or not t or "ERREUR" in t:
            raise SystemExit(f"{name} : échec dans le navigateur\n{t}\n{r.stderr[-800:]}")
        return t

    return code(src, name, out=_stocke("navig", name, src, [files or {}, html, attente], go, "PARCOURS_WEB"), size=size, lang="js") if montre else ""


def vitest(src, name, files=None, size="xs"):
    """Tests d’interface lancés par Vitest ; les durées sont retirées."""
    run = ("import { spawnSync } from 'node:child_process'; import { writeFileSync } from 'node:fs';\n"
           "writeFileSync('./vitest.config.mjs', \"export default { test: { environment: 'jsdom', globals: true, reporters: ['verbose'] } };\");\n"
           "const r = spawnSync('node', ['../node_modules/vitest/vitest.mjs', 'run', '--root', '.'], { encoding: 'utf8', env: { ...process.env, NO_COLOR: '1', CI: '1' } });\n"
           "const l = (r.stdout + '\\n' + r.stderr).split('\\n').filter((x) => /^\\s*(✓|×|→|Tests |AssertionError|TestingLibrary)/.test(x)).map((x) => x.replace(/ \\d+ms$/, '').trim()); if (!l.length || /failed/.test(r.stdout)) { console.error(r.stdout, r.stderr); process.exit(3); } console.log([...new Set(l)].join('\\n'));")
    return js(src, name, size=size, files=files, run=run, lang="tsx")
