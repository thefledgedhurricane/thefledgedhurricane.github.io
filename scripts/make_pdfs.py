"""Print every chapter to a PDF with headless Edge: public/pdf/<course>/<slug>.pdf.

Chapters marked "pdf": "reading" print their reading version (scripts/reading_pdf.py), the others their slides.

Usage: python scripts/make_pdfs.py [workers] [filter]   (skips PDFs newer than their source;
                                                         filter: only paths containing this text)
The PDFs are committed so the course pages can offer them as plain downloads.
"""
import json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from reading_pdf import page

ROOT = Path(__file__).resolve().parent.parent
EDGE = next(p for p in [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
] if os.path.exists(p))

jobs = []
for f in sorted((ROOT / "content" / "decks").glob("*.json")):
    course = json.loads(f.read_text(encoding="utf-8"))
    for s in course["sessions"]:
        out = ROOT / "public" / "pdf" / course["id"] / (s["slug"] + ".pdf")
        if s.get("pdf") == "reading":
            src = ROOT / "content" / "decks" / course["id"] / (s["slug"] + ".json")
            jobs.append((src, out, (course, s)))
        elif s.get("deck"):
            jobs.append((ROOT / "public" / s["deck"].lstrip("/"), out, None))
jobs.append((ROOT / "public/ia-entreprises/presentation/index.html", ROOT / "public/ia-entreprises/presentation.pdf", None))
if len(sys.argv) > 2:
    jobs = [j for j in jobs if sys.argv[2] in j[1].as_posix()]


def run(i_job):
    i, (src, out, reading) = i_job
    if out.exists() and out.stat().st_mtime > src.stat().st_mtime:
        return out.name, "skip"
    out.parent.mkdir(parents=True, exist_ok=True)
    # Work in a short temp path: Windows refuses file URLs past 260 characters (ERR_FILE_NOT_FOUND).
    work = Path(tempfile.mkdtemp(prefix=f"p{i}_", dir=os.environ.get("SHORT_TMP", tempfile.gettempdir())))
    tmp_src, tmp_out = work / "d.html", work / "o.pdf"
    if reading:
        tmp_src.write_text(page(*reading), encoding="utf-8")
    else:
        shutil.copyfile(src, tmp_src)
    for attempt in range(2):
        subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={work / 'prof'}", f"--print-to-pdf={tmp_out}", tmp_src.as_uri()],
                       capture_output=True, timeout=240)
        if tmp_out.exists() and tmp_out.stat().st_size > 20000:
            shutil.move(str(tmp_out), out)
            shutil.rmtree(work, ignore_errors=True)
            return out.name, "ok"
    return out.name, "FAILED"


workers = int(sys.argv[1]) if len(sys.argv) > 1 else 3
with ThreadPoolExecutor(workers) as ex:
    for name, status in ex.map(run, enumerate(jobs)):
        print(status, name, flush=True)
