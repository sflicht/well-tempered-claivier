"""Make an instrumented copy of the assembled player for local browser tests."""
import argparse
from pathlib import Path

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--album", action="store_true", help="exercise the album and MP3s")
args = parser.parse_args()
source = here.parent / ("index.html" if args.album else "Ink-and-Air-Live.html")
if not source.is_file():
    parser.error(f"Build or unpack {source.name} next to the tests folder first.")
html = source.read_text(encoding="utf-8")
# Keep all audio URLs relative to the release and isolate the suite's bookmarks.
for before, after in [
    ("<head>", '<head><base href="../">'),
    ("inkandair.passages.2", "inkandair.tests.passages"),
    ("</body>", '<script src="tests/player.js"></script></body>'),
]:
    if html.count(before) != 1:
        parser.error(f"Unexpected {source.name} format. Expected one {before!r}.")
    html = html.replace(before, after)
out = here / ("album.generated.html" if args.album else "live.generated.html")
out.write_text(html, encoding="utf-8")
print(f"Open {out} in a browser and click Run checks.")
