# FIX LOG — Gemini red-team fixes, news-image Dec 6 v3

Date: 2026-12-07 ~14:15 VN. All fixes made in `render.py` only (data
strings + two coordinates), by hand in the editor's own tool calls.
No layout-system change, no stories added or removed (still 36 stories,
13 scenes, 6 UTC points, 6 numbers, 12 DATE CHECK items + carried-over
line), no submission, no repo, no bundle.

## Fix 1 — CRITICAL: superseded 49.04% removed from the UTC strip
- `UTC_POINTS` 03:00 slot: "Gambia count: 49.04%" → "Gambia count begins".
- Grep of all render data (`render.py`, `main.py`, `check_local.py`,
  `README.md`, `.makefun/`): zero occurrences of "49.04" remain.
- "39.25%" now appears 4x in `render.py` (numbers strip, hero 2 tag,
  hero 2 headline, UTC 17:08) and is the ONLY Gambia percentage on the
  canvas. (The string "49.04%" still appears only in NEWS-BRIEF-V3.md's
  verification log, correctly labelled SUPERSEDED — that file is a
  working document, not rendered onto the canvas.)

## Fix 2 — truncated one-liners #14–#36 (16 lines were clipping mid-word)
Measured every ALSO line against its real column width first; 16 lines
were over budget (worst #14 by 201px, #27 by 139px, #23/#24 by ~82px).
Trimmed redundant words from each clipped line's text (lead + source
unchanged, facts kept, no story dropped):
- #14 DR CONGO → "FRN rebels hold Luvungi; 12+ killed"
- #15 ETHIOPIA → "Reform recasting secession clause ratified"
- #17 NIGERIA → "30+ killed in Plateau village attacks"
- #20 UN → "Reasonable grounds: Israeli war crimes in Lebanon"
- #21 PHILIPPINES → "China water-cannons Philippine ship"
- #23 UKRAINE → "Russian strike kills 2 in Kyiv; mall hit, 3 dead"
- #24 CHESS → "Game 10 draw; Sindarov leads 6-4"
- #25 FRANCE → "Paris to halve Russian visas in 2027"
- #26 SNOOKER → "Trump beats Wu Yize 10-6 for 3rd UK title"
- #27 AI → "OpenAI + Anthropic: crypto flaws found; no threat"
- #30 MANGIONE → "Apologises, asks for 25-year sentence"
- #31 VENEZUELA → "Machado convoy stoned; no injuries"
- #32 PERU → "Navy shuts Pacific ports as El Nino floods hit"
- #33 GAIA → "ESA 2-billion-star map from 11-year dataset"
- #35 AUSTRALIA → "45C heatwave grips south-east Australia"
- #36 AUSTRALIA → "Social-media ban for under-16s hits 1.5M"
- Verified: 0 lines truncate (every line fits with ≥10px slack), and
  the rendered image was inspected crop by crop — all 23 one-liners end
  with a complete word before the source label, zero lines end in "…".

## Fix 3 — map pins + DATE CHECK padding
- Pin 3 (Jerusalem): dx/dy (4, -20) → (10, -26), i.e. ~6px north-east.
  Pin 1–Pin 3 centre distance 22.1px → 30.1px; min pin gap overall
  17.8px (check requires ≥12px). Visually confirmed: the two Levant
  pins are now clearly separated.
- DATE CHECK banner: `dy` 924 → 927 (+3px bottom padding above the
  banner). Visually confirmed: #36 AUSTRALIA no longer touches the
  orange strip; footer still clears the banner.

## Verification
- Re-rendered via `main.py`; renderer run twice → byte-identical.
- New `entry.png` sha256:
  d6f09b297dc5c9a8a7d6ba636cbf3ed1ca3edca23529c4bb36380d293a077543
  (1024x1024 RGB, 302,993 bytes, ≤1 MiB)
- `python3 check_local.py`: **14/14 PASS** (min pin gap 17.8px,
  36 stories = 13 scenes + 23 one-liners, 6 UTC points, 12 date-check
  items, deterministic render, main.py byte-identical).
- Visual check of the final entry.png: UTC strip (no 49.04%), both
  ALSO columns (no "…" mid-word), map pins (separated), DATE CHECK
  gap (clear) — all confirmed.

## Note for submission
`makefun-transcripts-v3.tar.gz` in this dir was built from the
pre-fix session and is now stale — rebuild the bundle (all builder
sessions together) at submit time. Nothing was submitted from this fix.
