"""14 local checks for the news-image-20261206 v3 entry. Run: python3 check_local.py
Exit 0 only when all 14 pass.
"""
import ast
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
WALLET = "MBN7RU6k7FVGUv9i8vB8sskguKUD5ueuQ9QZAC6U5Yb"
SLUG = "news-image-20261206"
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + ((" — " + detail) if detail else ""))


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    entry = os.path.join(HERE, "entry.png")

    # 1. entry.png exists
    check("entry.png exists", os.path.exists(entry))

    # 2. PNG signature
    sig = open(entry, "rb").read(8) if os.path.exists(entry) else b""
    check("PNG signature", sig == b"\x89PNG\r\n\x1a\n")

    # 3. size <= 1 MiB
    size = os.path.getsize(entry) if os.path.exists(entry) else 0
    check("entry.png <= 1 MiB", size <= 1024 * 1024, f"{size} bytes")

    # 4/5. dimensions + mode
    try:
        from PIL import Image
        im = Image.open(entry)
        check("1024x1024", im.size == (1024, 1024), str(im.size))
        check("RGB mode", im.mode == "RGB", im.mode)
    except Exception as e:  # noqa: BLE001
        check("1024x1024", False, str(e))
        check("RGB mode", False, str(e))

    # 6. renderer exits clean
    with tempfile.TemporaryDirectory() as td:
        r = subprocess.run([sys.executable, "render.py",
                            os.path.join(td, "a.png")],
                           cwd=HERE, capture_output=True, text=True)
        check("renderer exits clean", r.returncode == 0,
              r.stderr.strip()[-200:] if r.returncode else "")

        # 7. renderer deterministic (two runs identical)
        r2 = subprocess.run([sys.executable, "render.py",
                             os.path.join(td, "b.png")],
                            cwd=HERE, capture_output=True, text=True)
        det = r.returncode == 0 and r2.returncode == 0 and (
            sha(os.path.join(td, "a.png")) == sha(os.path.join(td, "b.png")))
        check("renderer deterministic (2 runs identical)", det)

        # 8. main.py writes byte-identical entry.png
        env = dict(os.environ, MAKEFUN_OUTPUT_DIR=td)
        r3 = subprocess.run([sys.executable, "main.py"], cwd=HERE,
                            capture_output=True, text=True, env=env)
        mp = os.path.join(td, "entry.png")
        same = r3.returncode == 0 and os.path.exists(mp) and (
            sha(mp) == sha(entry))
        check("main.py writes byte-identical entry.png", same,
              "" if same else r3.stderr.strip()[-200:])

    # 9. main.py stdlib-only, no network
    tree = ast.parse(open(os.path.join(HERE, "main.py")).read())
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            mods.add(node.module.split(".")[0])
    banned = {"socket", "urllib", "requests", "http", "httpx", "aiohttp"}
    ok9 = not (mods & banned) and "render" in mods
    check("main.py stdlib-only, no network", ok9, ",".join(sorted(mods)))

    # 10. README has 3 badges with the slug
    readme = open(os.path.join(HERE, "README.md")).read()
    badges = re.findall(r"https://make\.fun/badge/" + SLUG + r"[^\s)\"]*",
                        readme)
    check("README has 3 badges with slug", len(badges) >= 3,
          f"{len(badges)} found")

    # 11. README has bounty + referral links
    ok11 = ("https://make.fun/bounty/" + SLUG in readme
            and "https://make.fun/r/th5rtzx4" in readme)
    check("README has bounty + referral links", ok11)

    # 12. LICENSE is MIT
    lic = open(os.path.join(HERE, "LICENSE")).read()
    check("LICENSE is MIT", "MIT License" in lic
          and "Permission is hereby granted" in lic)

    # 13. owner.json names the wallet
    try:
        owner = json.load(open(os.path.join(HERE, ".makefun", "owner.json")))
        ok13 = owner == {"wallet": WALLET}
    except Exception as e:  # noqa: BLE001
        ok13, owner = False, str(e)
    check("owner.json names the wallet", ok13, "" if ok13 else str(owner))

    # 14. content: 36 stories, 13 scenes, 6 UTC points, 6 numbers,
    #     DATE CHECK >= 7 items + carried-over line, font >= 9px,
    #     date, >= 13 pins with min gap >= 12px
    sys.path.insert(0, HERE)
    import render
    scenes = len(render.HEROES) + len(render.SMALL)
    oneliners = len(render.ALSO)
    total = scenes + oneliners
    src = open(os.path.join(HERE, "render.py")).read()
    sizes = [int(n) for n in re.findall(r"F\((\d+)", src)]
    # font() calls use named sizes, not F(n) - collect those too
    sizes += [int(n) for n in
              re.findall(r'font\("DejaVu(?:Sans|Serif)(?:-Bold)?\.ttf", (\d+)',
                         src)]
    minfont = min(sizes) if sizes else 0
    pins = render.PINS
    mind = min(math.hypot(pins[i][0] - pins[j][0], pins[i][1] - pins[j][1])
               for i in range(len(pins)) for j in range(i + 1, len(pins)))
    # pin pixel positions (same projection as render.py)
    mx0, my0, mw, mh = 10, 784, 280, 130

    def proj(lon, lat):
        return (mx0 + 4 + (lon + 170) / 360 * (mw - 8),
                my0 + 4 + (75 - lat) / 130 * (mh - 8))

    pts = []
    for lon, lat, dx, dy in pins:
        px, py = proj(lon, lat)
        pts.append((px + dx, py + dy))
    mind_px = min(math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
                  for i in range(len(pts)) for j in range(i + 1, len(pts)))
    dc_items = (render.DATE_CHECK_1 + render.DATE_CHECK_2
                + render.DATE_CHECK_3).count("·") + 3
    ok14 = (total == 36 and scenes == 13 and len(render.UTC_POINTS) >= 6
            and len(render.NUMBERS) == 6 and minfont >= 9
            and "Sunday 6 December 2026" in src and len(pins) >= 13
            and mind_px >= 12 and dc_items >= 7
            and "CARRIED OVER" in render.CARRIED_OVER)
    check("content: 36 stories, 13 scenes, UTC x6, numbers x6, font>=9px, "
          "date-check>=7, pins>=13 gap>=12px",
          ok14, f"{total} stories ({scenes} scenes + {oneliners} one-liners), "
          f"{len(render.UTC_POINTS)} UTC points, min font {minfont}px, "
          f"{len(pins)} pins, min pin gap {mind_px:.1f}px, "
          f"{dc_items} date-check items")

    n = sum(1 for _, ok, _ in RESULTS if ok)
    print(f"\n{n}/{len(RESULTS)} checks passed")
    return 0 if n == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
