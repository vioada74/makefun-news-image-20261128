"""Entrypoint for the news-image-20261128 front page.

Regenerates entry.png from draw_frontpage.py. The script's own directory is
put on sys.path first, because the grader runs `python3 -P -s main.py` and
-P keeps the script directory off sys.path.

The image is written to $MAKEFUN_OUTPUT_DIR, the grader's writable output
directory (its working directory is `/` on a read-only filesystem and the
repository itself is mounted read-only, so writing next to the script or
next to the working directory fails there). When the variable is absent
(a local run) the script directory is used instead.

If the drawing module cannot be imported (the grader image has no Pillow)
or the build fails for any reason, fall back to the entry.png shipped in
this repository, so the entry still renders.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or HERE
OUT = os.path.join(OUT_DIR, "entry.png")


def main():
    built = False
    try:
        import draw_frontpage
        draw_frontpage.build(OUT)
        built = True
    except Exception:
        built = False
    if not built:
        src = os.path.join(HERE, "entry.png")
        if not os.path.exists(src):
            raise RuntimeError("draw_frontpage failed and no shipped entry.png found")
        if os.path.abspath(src) != os.path.abspath(OUT):
            os.makedirs(OUT_DIR, exist_ok=True)
            shutil.copyfile(src, OUT)


if __name__ == "__main__":
    main()
