# Sunday, 6 December 2026 — The World in One Image (v3, final edition)

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/Dylan-Code12/makefun-news-image-20261206-v3/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/Dylan-Code12/makefun-news-image-20261206-v3/reward.svg)](https://make.fun/bounty/news-image-20261206)

Entry for the [make.fun bounty — Sum up 6 December's world news in one image](https://make.fun/bounty/news-image-20261206) ($100, top 50 paid, deadline 07:00 VN Tue 8 Dec 2026).

## What it is

A deterministic Python program (`render.py`, Pillow) that draws a 1024×1024
newspaper front page summarising verified world news of Sunday 6 December
2026 — 36 stories across 6 continents:

- **Lead:** Israel kills Hamas military chief Nafez Sabih in Gaza (confirmed
  by Hamas; 6 killed incl. 2 children, 12 wounded).
- **Hero #2:** Barrow wins a third term in Gambia — final count 39.25% to
  34.50%, all 53 constituencies, turnout 68.84%.
- **Hero #3:** Eisenkot forms an emergency government hours before the
  midnight deadline; Knesset votes within 7 days.
- **10 more illustrated scenes** (pins 4–13): Verstappen wins the Abu Dhabi
  finale, Bitcoin rebounds to $47,201, IRGC's 5-tanker Hormuz claim,
  CENTCOM's F-16 cause ("incorrect targeting"), Narooma shark attack,
  Azores floods, Senegal's Bargny boat tragedy (~200 dead), Reko Diq mine
  (8 hostages killed), the US air-traffic ground stop (22 centres), and
  El Niño floods (34 dead) — plus 23 one-liners, a "SUNDAY IN NUMBERS"
  strip, a "THE DAY IN UTC" timeline, a date-check strip naming 12 stories
  deliberately left out (wrong dates), and a carried-over line for Dec-5
  stories kept only for a Sunday development.

Every figure is verified against live reporting at build time (late-Dec-6
outcomes re-verified on 7 Dec: Gambia final declaration, Sabih confirmed,
F1 finale, chess Game 10, Eisenkot deadline, Bitcoin Sunday close).
All text is drawn with code — no image model ever freehands text.

## Run

```sh
python3 main.py            # writes output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
python3 check_local.py     # 14 local checks — must be 14/14
```

`main.py` is standard library only (plus the repo's own `render.py`), runs
offline, and is deterministic: two runs write the same bytes. If rendering
fails in the sandbox it falls back to the shipped pre-rendered `entry.png`.

## Referral

Built with [make.fun](https://make.fun/r/th5rtzx4) — join via my referral link.
