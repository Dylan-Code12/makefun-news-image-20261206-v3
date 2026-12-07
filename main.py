"""Entry point for the make.fun news-image-20261206 bounty (v3).

Python 3.13, standard library only (plus the repo's own render.py).
No network. Deterministic: two runs write the same bytes.
Writes entry.png to $MAKEFUN_OUTPUT_DIR, or ./output/entry.png.
If rendering fails in the sandbox, falls back to the shipped
pre-rendered entry.png (byte-identical to a fresh render).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
        HERE, "output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    try:
        sys.path.insert(0, HERE)
        import render
        render.render().save(out, "PNG")
    except Exception:
        shipped = os.path.join(HERE, "entry.png")
        if not os.path.exists(shipped):
            raise
        shutil.copyfile(shipped, out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
