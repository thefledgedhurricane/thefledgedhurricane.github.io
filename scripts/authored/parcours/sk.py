"""
Boîte à outils des cours sur les plateformes : celle de wk.py, plus des serveurs réellement lancés.

    java(...)    programme Java lancé tel quel
    spring(...)  application Spring Boot compilée, démarrée, puis interrogée
    nxt(...)     application Next.js construite, démarrée, puis interrogée
    shell(...)   commande lancée dans un dossier d’exemple
    fichier(...) fichier montré sans être exécuté (configuration, commande d’un service en ligne)

Pour un exemple nouveau ou modifié, définir PARCOURS_JAVA (dossiers jdk/ et base/cp.txt, le classpath
d’un projet Spring Boot) et PARCOURS_NEXT (dossier où next, react, tailwindcss et zod sont installés).
"""

import html as _html
import http.client
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import tempfile
import threading
import time
from pathlib import Path

import wk
from wk import *  # noqa: F401,F403
from wk import _cached, _run, code, kit

for _l, _w in {
    "java": "abstract boolean break byte case catch char class continue default do double else enum extends final finally float for if implements import "
            "instanceof int interface long new null package private protected public record return sealed permits short static super switch this throw throws "
            "true false try var void while yield when non",
    "yaml": "true false null", "docker": "FROM RUN COPY WORKDIR CMD ENTRYPOINT EXPOSE ENV ARG USER HEALTHCHECK AS VOLUME LABEL",
    "css": "", "hcl": "resource variable output provider terraform module data true false", "go": "package import func return if else for range type struct var const go defer map chan nil err",
    "php": "function return class public private new if else foreach as use namespace fn", "cs": "var new return public class record async await using namespace string int decimal bool",
    "graphql": "type query mutation subscription input enum interface union scalar extend fragment on schema", "proto": "syntax message service rpc returns package import repeated optional string int32 int64 bool double",
}.items():
    kit._LANG_KW.setdefault(_l, set(_w.split()))
    kit._LANG_FN.setdefault(_l, set())

_avant = kit.highlight


def _hl(src, lang="python"):
    if lang not in ("yaml", "docker", "hcl", "graphql"):
        return _avant(src, lang)
    out = []
    for m in re.finditer(r"(?P<c>(?<![\w&])#[^\n]*)|(?P<s>\"[^\"\n]*\")|(?P<f>^[ \t-]*[\w./-]+(?=:(?:\s|$)))|(?P<n>\b\d+(?:\.\d+)?\b)|(?P<w>[A-Za-z_]\w*)|(?P<o>.)", src, re.S | re.M):
        k, v = m.lastgroup, m.group(0)
        k = ("k" if v in kit._LANG_KW[lang] else "o") if k == "w" else k
        out.append(kit.esc(v) if k == "o" else f'<span class="{k}">{kit.esc(v)}</span>')
    return "".join(out)


kit.highlight = _hl

_JAVA_IMPORTS = """import java.math.*; import java.net.URI; import java.time.*; import java.util.*; import java.util.concurrent.*; import java.util.function.*; import java.util.stream.*;
import jakarta.persistence.*; import jakarta.validation.*; import jakarta.validation.constraints.*;
import org.springframework.boot.*; import org.springframework.boot.autoconfigure.*; import org.springframework.boot.context.properties.*;
import org.springframework.context.*; import org.springframework.context.annotation.*; import org.springframework.context.event.*; import org.springframework.stereotype.*;
import org.springframework.http.*; import org.springframework.web.bind.annotation.*; import org.springframework.web.bind.*; import org.springframework.web.servlet.support.ServletUriComponentsBuilder;
import org.springframework.data.domain.*; import org.springframework.data.jpa.repository.*; import org.springframework.data.repository.query.Param;
import org.springframework.transaction.annotation.*; import org.springframework.transaction.event.*;
import org.springframework.cache.annotation.*; import org.springframework.scheduling.annotation.*; import org.springframework.beans.factory.annotation.*;
import org.springframework.security.config.*; import org.springframework.security.config.annotation.web.builders.HttpSecurity; import org.springframework.security.config.annotation.web.configuration.*;
import org.springframework.security.config.annotation.method.configuration.*; import org.springframework.security.access.prepost.*; import org.springframework.security.core.*;
import org.springframework.security.core.annotation.*; import org.springframework.security.core.userdetails.*; import org.springframework.security.crypto.password.*;
import org.springframework.security.crypto.factory.*; import org.springframework.security.provisioning.*; import org.springframework.security.web.*; import org.springframework.security.oauth2.jwt.*;
import org.springframework.http.HttpStatus; import org.springframework.cache.annotation.Cacheable; import org.springframework.data.jpa.repository.Query; import org.springframework.data.jpa.repository.EntityGraph; import org.springframework.data.jpa.repository.Modifying; import org.springframework.data.domain.Page; import org.springframework.security.core.userdetails.User; import java.util.List; import java.util.Optional;
import jakarta.persistence.Id; import jakarta.persistence.Entity; import jakarta.persistence.Table; import jakarta.persistence.Version; import jakarta.validation.Valid;
import org.springframework.security.config.http.SessionCreationPolicy; import org.springframework.security.oauth2.server.resource.authentication.*; import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.validation.annotation.Validated; import java.lang.annotation.Retention; import java.lang.annotation.RetentionPolicy; import jakarta.persistence.Column; import jakarta.persistence.Transient; import org.springframework.context.annotation.Configuration; import org.springframework.context.annotation.Bean; import org.springframework.transaction.annotation.Transactional;
"""
_BASE_PROPS = {"spring.main.banner-mode": "off", "logging.level.root": "error", "server.port": "0", "spring.main.log-startup-info": "false",
               "spring.datasource.url": "jdbc:h2:mem:souqly;MODE=PostgreSQL;DATABASE_TO_LOWER=TRUE", "spring.flyway.enabled": "false"}


def _env(var, name):
    p = os.environ.get(var)
    if not p:
        raise SystemExit(f"{name} : exemple nouveau ou modifié, définir {var} pour l’exécuter")
    return Path(p)


def _files(d, files):
    for n, c in files.items():
        (d / n).parent.mkdir(parents=True, exist_ok=True)
        (d / n).write_text(c.strip("\n") + "\n", encoding="utf-8")


def _texte(t):
    """Texte visible d’une page HTML."""
    t = re.sub(r"(?s)<(script|style|head|template)\b.*?</\1>|<!--.*?-->", "", t)
    t = re.sub(r"</(p|h\d|li|div|header|main|nav|section|label|button|a|td|tr)>", " · ", t)
    t = _html.unescape(re.sub(r"<[^>]+>", "", t))
    return re.sub(r"(\s*·\s*)+", " · ", re.sub(r"\s+", " ", t)).strip(" ·")


def _visite(cmd, cwd, port, demandes, name, env=None, entetes=(), max=260, pret="/", journal=True, page=False):
    """Démarre un serveur, envoie les demandes, rend les échanges et ce que le serveur a écrit."""
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True,
                         env={**os.environ, "NO_COLOR": "1", "TZ": "Africa/Casablanca", "NEXT_TELEMETRY_DISABLED": "1", **(env or {})})
    lignes, out = [], []
    threading.Thread(target=lambda: [lignes.append(x.rstrip()) for x in p.stdout], daemon=True).start()
    try:
        for _ in range(600):
            if p.poll() is not None:
                break
            try:
                socket.create_connection(("127.0.0.1", port), 0.3).close()
                break
            except OSError:
                time.sleep(0.1)
        if p.poll() is not None:
            time.sleep(0.3)
            raise SystemExit(f"{name} : le serveur s’est arrêté\n" + "\n".join(lignes)[-3500:])
        time.sleep(0.4)
        vu, vars_ = len(lignes), {}
        for d in demandes:
            d = {"p": d} if isinstance(d, str) else d
            m, h = d.get("m", "GET"), {k: v.format(**vars_) if "{" in v else v for k, v in d.get("h", {}).items()}
            body = d.get("corps")
            if "json" in d:
                body, h = json.dumps(d["json"], ensure_ascii=False), {"Content-Type": "application/json", **h}
            if "form" in d:  # envoie le formulaire de la page comme un navigateur sans JavaScript
                m = "POST"
                g = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
                g.request("GET", d["p"], None, h)
                f = re.findall(r"(?s)<form\b.*?</form>", g.getresponse().read().decode())
                if not f:
                    raise SystemExit(f"{name} : aucun formulaire dans {d['p']}")
                time.sleep(0.2)
                vu = len(lignes)
                champs = re.findall(r'<input type="hidden" name="([^"]*)"(?: value="([^"]*)")?', f[d.get("numero", 0)])
                champs = [(_html.unescape(x), _html.unescape(y)) for x, y in champs] + list(d["form"].items())
                body = "".join(f'--limite\r\nContent-Disposition: form-data; name="{x}"\r\n\r\n{y}\r\n' for x, y in champs) + "--limite--\r\n"
                h = {"Content-Type": "multipart/form-data; boundary=limite", "Origin": f"http://127.0.0.1:{port}", **h}
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
            c.request(m, d["p"], body.encode() if body else None, h)
            r = c.getresponse()
            t = r.read().decode("utf-8", "replace")
            if "garde" in d:  # retient une valeur de la réponse, pour les demandes suivantes
                cle = d["garde"]
                vars_[cle] = json.loads(t)[cle] if t.startswith("{") else t
            if "cookie" in d:
                vars_["cookie"] = (r.getheader("set-cookie") or "").split(";")[0]
            if d.get("cache"):
                continue
            out.append(f"{m} {d['p']}{'  (' + d['note'] + ')' if d.get('note') else ''}  →  {r.status}")
            out += [f"  {e}: {r.getheader(e)}" for e in entetes if r.getheader(e)]
            if page and r.status in (302, 303, 307, 308) and r.getheader("location"):
                t = "vers " + re.sub(r"^http://(127.0.0.1|localhost):\d+", "", r.getheader("location"))
            if "extrait" in d:  # seulement les morceaux qui suivent ce motif
                t = "\n  ".join(_html.unescape(x) for x in re.findall(d["extrait"], t))
            elif d.get("muet"):
                t = ""
            elif page and "<" in t[:20]:
                t = _texte(t)
            if t:
                out.append("  " + (t if len(t) <= max else t[:max] + "…"))
            time.sleep(d.get("attend", 0.15))
            if journal:
                out += ["  [serveur] " + x for x in lignes[vu:] if x.strip() and not re.match(r"\s+at .*[(/:]", x)]
            vu = len(lignes)
        return "\n".join(out).replace(f"127.0.0.1:{port}", "localhost:3000" if "next" in " ".join(cmd) else "localhost:8080")
    finally:
        try:
            os.killpg(p.pid, signal.SIGTERM)
            p.wait(10)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            pass


def _port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _stocke(genre, name, src, options, go, var):
    def run(_, __):
        base = _env(var, name)
        d = Path(tempfile.mkdtemp(prefix="ex-", dir=base))
        try:
            return go(base, d)
        finally:
            shutil.rmtree(d, ignore_errors=True)
    os.environ.setdefault("PARCOURS_WEB", tempfile.gettempdir()) if os.environ.get(var) else None
    return _cached(f"{genre}\n{name}\n{src}\n{json.dumps(options, sort_keys=True, ensure_ascii=False)}", run, name)


def java(src, name="Exemple.java", size="sm", cache="", ok=(0,)):
    """Programme Java. cache : code ajouté à la fin du fichier sans être montré (souvent void main)."""
    src = src.strip("\n")

    def go(base, d):
        _files(d, {name: src + "\n" + cache})
        r = subprocess.run([str(base / "jdk/bin/java"), "-Dfile.encoding=UTF-8", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8", name], cwd=d, capture_output=True, text=True, timeout=90)
        if r.returncode not in ok:
            raise SystemExit(f"{name} : échec\n{r.stdout}\n{r.stderr}")
        return r.stdout + (r.stderr if r.returncode else "")
    return code(src, name, out=_stocke("java", name, src, [cache], go, "PARCOURS_JAVA"), size=size, lang="java")


def spring(src, name, demandes=(), size="xs", files=None, props=None, ressources=None, entetes=(), max=260, tests=None, show_out=True, app=True):
    """
    Application Spring Boot : src et files sont compilés dans le paquet ma.souqly, avec des imports cachés.
    demandes : requêtes envoyées. tests : nom d’une classe de test à lancer avec JUnit à la place.
    """
    src = src.strip("\n")
    files, props, ressources = files or {}, {**_BASE_PROPS, **(props or {})}, ressources or {}

    def go(base, d):
        main = "@SpringBootApplication public class Souqly { public static void main(String[] a) { SpringApplication.run(Souqly.class, a); } }" if app else ""
        extra = ("import org.junit.jupiter.api.*; import org.springframework.boot.test.context.*; import org.springframework.boot.webmvc.test.autoconfigure.*; "
                 "import org.springframework.boot.data.jpa.test.autoconfigure.*; import org.springframework.test.web.servlet.assertj.*; import org.springframework.test.context.bean.override.mockito.*; "
                 "import org.springframework.security.test.context.support.*; import static org.assertj.core.api.Assertions.*; import static org.mockito.Mockito.*; import static org.mockito.ArgumentMatchers.*;") if tests else ""
        noms = []
        for i, (n, c) in enumerate({name: src, "Souqly.java": main, **files}.items()):
            if not c:
                continue
            publique = n != name and f"public class {n[:-5]} " in c  # fichier caché qui doit rester public
            c = c if publique else re.sub(r"(?m)^public (?=(?:final |abstract |sealed )*(?:class|record|interface|enum)\b)", "", c)
            propres = "\n".join(re.findall(r"(?m)^import .*;$", c))
            c = re.sub(r"(?m)^import .*;$|^package .*;$", "", c)
            f = n if publique else f"F{i}.java"
            _files(d, {f"src/{f}": "package ma.souqly;\n" + _JAVA_IMPORTS + extra + propres + "\n" + c})
            noms.append(f"src/{f}")
        cp = (base / "base/cp.txt").read_text().strip()
        r = subprocess.run([str(base / "jdk/bin/javac"), "-parameters", "-proc:none", "-nowarn", "-encoding", "UTF-8", "-cp", cp, "-d", "classes", *noms], cwd=d, capture_output=True, text=True, timeout=120)
        if r.returncode:
            raise SystemExit(f"{name} : ne compile pas\n{r.stdout}{r.stderr}")
        port = _port()
        _files(d, {"classes/application.properties": "\n".join(f"{k}={v}" for k, v in {**props, "server.port": port}.items()), **{f"classes/{k}": v for k, v in ressources.items()}})
        cmd = [str(base / "jdk/bin/java"), "-Xmx384m", "-XX:TieredStopAtLevel=1", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8", "--enable-native-access=ALL-UNNAMED", "-XX:+EnableDynamicAgentLoading", "-Xshare:auto", "-cp", f"classes:{cp}"]
        if tests:
            _files(d, {"l/Lance.java": _LANCE})
            r = subprocess.run([str(base / "jdk/bin/javac"), "-cp", cp + ":" + _launcher(base), "-d", "classes", "l/Lance.java"], cwd=d, capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(r.stderr)
            cmd[-1] += ":" + _launcher(base)
            r = subprocess.run([*cmd, "Lance", *["ma.souqly." + t for t in tests.split()]], cwd=d, capture_output=True, text=True, timeout=180)
            if "✔" not in r.stdout or "✘" in r.stdout:
                raise SystemExit(f"{name} : tests non lancés\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
            return "\n".join(x for x in r.stdout.splitlines() if x.lstrip().startswith(("✔", "✘", "→", "bilan")))
        return _visite([*cmd, "ma.souqly.Souqly"], d, port, demandes, name, entetes=entetes, max=max)

    if not demandes and not tests:
        return code(src, name, size=size, lang="java")
    text = _stocke("spring", name, src, [list(demandes), files, props, ressources, list(entetes), max, tests, app], go, "PARCOURS_JAVA")
    return code(src, name, out=text if show_out else None, size=size, lang="java")


_LANCE = """
import org.junit.platform.launcher.*; import org.junit.platform.launcher.core.*; import org.junit.platform.engine.*; import org.junit.platform.engine.discovery.*; import java.util.*;
public class Lance { static int bons, faux;
  public static void main(String[] a) {
    var req = LauncherDiscoveryRequestBuilder.request().selectors(Arrays.stream(a).map(DiscoverySelectors::selectClass).toList()).build();
    LauncherFactory.create().execute(req, new TestExecutionListener() {
      public void executionFinished(TestIdentifier t, TestExecutionResult r) {
        boolean ok = r.getStatus() == TestExecutionResult.Status.SUCCESSFUL;
        if (t.isTest() || !ok) { if (ok) bons++; else faux++; System.out.println((ok ? "✔ " : "✘ ") + t.getDisplayName());
          if (!ok) r.getThrowable().ifPresent(e -> { System.out.println("  → " + String.valueOf(e.getMessage()).strip().replaceAll("\\\\s+", " ")); if (!t.isTest()) e.printStackTrace(); }); } } });
    System.out.println("bilan : " + bons + " réussis, " + faux + " en échec"); System.exit(0); } }
"""


def _launcher(base):
    return next(str(p) for p in (Path.home() / ".m2/repository/org/junit/platform/junit-platform-launcher").rglob("*.jar") if "sources" not in p.name)


_NEXT = {
    "package.json": '{"name":"souqly","private":true,"type":"module"}',
    "next.config.ts": 'import path from "node:path";\nexport default { turbopack: { root: path.resolve("..") }, outputFileTracingRoot: path.resolve("..") };',
    "tsconfig.json": '{"compilerOptions":{"strict":true,"noEmit":true,"jsx":"react-jsx","module":"esnext","moduleResolution":"bundler","target":"es2022","lib":["dom","dom.iterable","esnext"],"skipLibCheck":true,"esModuleInterop":true,"resolveJsonModule":true,"isolatedModules":true,"allowJs":true,"incremental":true,"plugins":[{"name":"next"}],"paths":{"@/*":["./*"]}},"include":["**/*.ts","**/*.tsx",".next/types/**/*.ts"],"exclude":["node_modules"]}',
    "app/layout.tsx": 'export default function Layout({ children }: { children: React.ReactNode }) { return <html lang="fr"><body>{children}</body></html>; }',
}


def nxt(src, name, demandes=(), size="xs", files=None, entetes=(), max=260, build=False, env=None, page=True, journal=True, config=None):
    """Application Next.js : src est placé dans name. build : montre le tableau des routes ; demandes : pages visitées."""
    src = src.strip("\n")
    files = {**_NEXT, **(files or {}), **({"next.config.ts": _NEXT["next.config.ts"].replace("default {", "default { " + config + ",")} if config else {})}

    def go(base, d):
        _files(d, {**files, name: src})
        nb = str(base / "node_modules/next/dist/bin/next")
        e = {**os.environ, "NEXT_TELEMETRY_DISABLED": "1", "NO_COLOR": "1", "CI": "1", "TZ": "Africa/Casablanca", **(env or {})}
        r = subprocess.run(["node", nb, "build"], cwd=d, capture_output=True, text=True, timeout=240, env=e)
        if r.returncode:
            raise SystemExit(f"{name} : next build échoue\n{r.stdout[-3500:]}\n{r.stderr[-3500:]}")
        out = []
        if build:
            t = r.stdout
            t = t[t.index("Route (app)"):]
            out.append("\n".join(x.rstrip() for x in t.splitlines() if x.strip()))
        if demandes:
            port = _port()
            out.append(_visite(["node", nb, "start", "-p", str(port), "-H", "127.0.0.1"], d, port, demandes, name, env={k: v for k, v in e.items() if k not in os.environ or os.environ[k] != v}, entetes=entetes, max=max, page=page, journal=journal))
        return "\n".join(out)

    text = _stocke("next", name, src, [list(demandes), files, list(entetes), max, build, env, page, journal], go, "PARCOURS_NEXT") if demandes or build else None
    return code(src, name, out=text, size=size, lang="css" if name.endswith(".css") else "tsx")


def shell(cmd, name, files=None, size="sm", montre="", lang="bash", ok=(0,)):
    """Commande lancée dans un dossier qui contient files. montre : ce qui est affiché à la place de la commande."""
    files = files or {}

    def go(env, d):
        _files(d, files)
        r = subprocess.run(["bash", "-c", cmd], cwd=d, capture_output=True, text=True, timeout=120, env={**os.environ, "NO_COLOR": "1", "TZ": "Africa/Casablanca", "PATH": f"{env}/node_modules/.bin:" + os.environ["PATH"]})
        if r.returncode not in ok:
            raise SystemExit(f"{name} : échec\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
        return r.stdout + r.stderr
    text = _cached("shell\n" + cmd + json.dumps(files, sort_keys=True, ensure_ascii=False), go, name)
    return code((montre or cmd).strip("\n"), name, out=text, size=size, lang=lang)


def fichier(src, name, size="xs", lang=None):
    ext = name.rsplit(".", 1)[-1].lower()
    return code(src.strip("\n"), name, size=size, lang=lang or {"yml": "yaml", "yaml": "yaml", "sh": "bash", "tf": "hcl", "properties": "yaml", "mjs": "js", "json": "json"}.get(ext, "docker" if "Dockerfile" in name else ext))


# --- Supabase -----------------------------------------------------------------------------
# Trois conteneurs locaux : PostgreSQL (parcours-db), PostgREST (55431) et le service Auth (55433).
# Un relais leur donne les adresses /rest/v1 et /auth/v1 d’un vrai projet.
# PARCOURS_SUPA_CLE : la clé de signature donnée aux conteneurs à leur création.
_RELAIS = """
import http from 'node:http';
import { SignJWT } from 'jose';
const cible = { '/rest/v1': 55431, '/auth/v1': 55433 };
const s = http.createServer((q, r) => {
  const base = Object.keys(cible).find((b) => q.url.startsWith(b));
  const headers = { ...q.headers }; if (!headers.authorization && headers.apikey) headers.authorization = 'Bearer ' + headers.apikey;
  q.pipe(http.request({ port: cible[base], host: '127.0.0.1', method: q.method, path: q.url.slice(base.length) || '/', headers }, (x) => { r.writeHead(x.statusCode, x.headers); x.pipe(r); }));
});
await new Promise((ok) => s.listen(0, '127.0.0.1', ok));
const cle = (role) => new SignJWT({ role }).setProtectedHeader({ alg: 'HS256' }).setIssuedAt().setExpirationTime('1h').sign(new TextEncoder().encode(process.env.PARCOURS_SUPA_CLE));
process.env.SUPABASE_URL = `http://127.0.0.1:${s.address().port}`;
process.env.SUPABASE_PUBLISHABLE_KEY = await cle('anon');
process.env.SUPABASE_SECRET_KEY = await cle('service_role');
"""


def _psql(texte, name, ok=False):
    r = subprocess.run(["docker", "exec", "-i", "parcours-db", "psql", "-U", "postgres", "-X", "-q", "-P", "pager=off", *([] if ok else ["-v", "ON_ERROR_STOP=1"])], input=texte, capture_output=True, text=True, timeout=60)
    if r.returncode and not ok:
        raise SystemExit(f"{name} : SQL en échec\n{r.stdout}\n{r.stderr}")
    return r.stdout + r.stderr


def _remet_a_zero(prep, name):
    _psql("drop schema public cascade; create schema public; grant usage on schema public to anon, authenticated, service_role; delete from auth.users;\n"
          "alter default privileges in schema public grant all on tables to anon, authenticated, service_role; alter default privileges in schema public grant all on sequences to anon, authenticated, service_role;\n"
          + prep + "\n; notify pgrst, 'reload schema';", name)


def supa(src, name, prep="", size="xs", files=None, cache=""):
    """Programme qui utilise supabase-js. prep : SQL lancé avant. cache : code caché ajouté à la fin."""
    import fcntl
    src = src.strip("\n")
    files = files or {}

    def go(env, d):
        if not os.environ.get("PARCOURS_SUPA_CLE"):
            raise SystemExit(f"{name} : définir PARCOURS_SUPA_CLE, la clé de signature des conteneurs, pour l’exécuter")
        with open(Path(tempfile.gettempdir()) / "parcours-supa.lock", "w") as verrou:
            fcntl.flock(verrou, fcntl.LOCK_EX)
            _remet_a_zero(prep, name)
            time.sleep(1.2)
            _files(d, {"package.json": '{"type":"module"}', "_relais.mjs": _RELAIS, **files, "ex.ts": src + "\n" + cache,
                       "_run.ts": "import './_relais.mjs';\nawait import('./ex.ts');\nprocess.exit(0);"})
            return _run(["node", str(env / "node_modules/tsx/dist/cli.mjs"), "_run.ts"], d, name)
    return code(src, name, out=_cached("supa\n" + name + "\n" + src + "\n" + prep + "\n" + cache + json.dumps(files, sort_keys=True), go, name), size=size, lang="tsx")


def supasql(src, name, prep="", size="xs", montre_erreurs=False):
    """SQL lancé dans la base du projet Supabase local (rôles anon et authenticated, auth.uid())."""
    import fcntl
    src = src.strip("\n")

    def go(env, d):
        with open(Path(tempfile.gettempdir()) / "parcours-supa.lock", "w") as verrou:
            fcntl.flock(verrou, fcntl.LOCK_EX)
            _remet_a_zero(prep, name)
            return _psql(src, name, ok=montre_erreurs)
    return code(src, name, out=_cached("supasql\n" + src + "\n" + prep, go, name) or "(fait)", size=size, lang="sql")


def deno(src, name, demandes, size="xs", files=None, env=None, max=260, entetes=()):
    """Fonction Edge lancée par Deno, puis interrogée."""
    src = src.strip("\n")
    files = files or {}

    def go(base, d):
        _files(d, {name.replace("/", "_"): src, **files})
        port = _port()
        return _visite([str(base / "node_modules/.bin/deno"), "run", "-A", "--quiet", "--no-lock", name.replace("/", "_")], d, port, demandes, name,
                       env={**(env or {}), "DENO_SERVE_ADDRESS": f"tcp:127.0.0.1:{port}", "DENO_NO_UPDATE_CHECK": "1"}, max=max, entetes=entetes)
    return code(src, name, out=_cached("deno\n" + name + src + json.dumps([demandes, files, env, max, list(entetes)], sort_keys=True), go, name), size=size, lang="tsx")


def nest(src, name, demandes, size="xs", files=None, max=260):
    """Module NestJS (class App) lancé par Node.js, puis interrogé."""
    src = src.strip("\n")
    files = files or {}
    entete = ('import "reflect-metadata";\nimport { Module, Controller, Get, Post, Patch, Body, Param, Query, Injectable, Inject, ParseIntPipe, NotFoundException, ConflictException, UseGuards, UseInterceptors, ValidationPipe, HttpCode, ForbiddenException, UnauthorizedException, SetMetadata } from "@nestjs/common";\n'
              'import type { CanActivate, ExecutionContext, NestInterceptor, CallHandler } from "@nestjs/common";\nimport { NestFactory, Reflector } from "@nestjs/core";\nimport { IsString, IsInt, Min, Max, Length, IsPositive } from "class-validator";\nimport { Type } from "class-transformer";\nimport { tap } from "rxjs";\n')

    def go(env, d):
        port = _port()
        _files(d, {"package.json": '{"type":"module"}', "tsconfig.json": '{"compilerOptions":{"experimentalDecorators":true,"target":"es2023","module":"esnext","moduleResolution":"bundler","useDefineForClassFields":false}}', **files,
                   "m.ts": entete + src + f"\nconst app = await NestFactory.create(App, {{ logger: false }});\napp.useGlobalPipes(new ValidationPipe({{ whitelist: true, forbidNonWhitelisted: true, transform: true }}));\nawait app.listen({port}, '127.0.0.1');"})
        return _visite(["node", str(env / "node_modules/tsx/dist/cli.mjs"), "m.ts"], d, port, demandes, name, max=max)
    return code(src, name, out=_cached("nest\n" + name + src + json.dumps([demandes, files, max], sort_keys=True, ensure_ascii=False), go, name), size=size, lang="tsx")
