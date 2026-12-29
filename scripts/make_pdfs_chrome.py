"""Imprime les diapositives d’un cours en PDF avec Chrome (Linux ou macOS) : public/pdf/<cours>/<chapitre>.pdf.

    python scripts/make_pdfs_chrome.py <cours>[/<début du chapitre>] ...

make_pdfs.py fait la même chose avec Edge sous Windows, pour tous les cours.
"""
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = next(p for p in map(shutil.which, ("google-chrome", "chromium", "chrome")) if p)
if len(sys.argv) < 2:
    raise SystemExit(__doc__)


def run(src):
    out = ROOT / "public" / "pdf" / src.parent.name / f"{src.stem}.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={prof}",
                        "--virtual-time-budget=8000", f"--print-to-pdf={out}", src.as_uri()],
                       capture_output=True, timeout=240, check=True)
    return f"{out.relative_to(ROOT)} {out.stat().st_size // 1024} Ko"


jobs = []
for arg in sys.argv[1:]:
    course, _, chapter = arg.partition("/")
    jobs += sorted((ROOT / "public" / "cours" / course).glob(f"{chapter}*.html"))
with ThreadPoolExecutor(3) as ex:
    for line in ex.map(run, jobs):
        print(line, flush=True)
