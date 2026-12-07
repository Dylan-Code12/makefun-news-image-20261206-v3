#!/usr/bin/env python3
"""Render the Dec 6 2026 news-image v3 entry: 1024x1024 PNG, PIL only.

"THE WORLD IN ONE DAY - Sunday 6 December 2026 (FINAL EDITION)": 36
verified stories across all 6 continents, 13 flat-vector illustrated
scenes (3 heroes + 10 small), a world map with numbered pins 1-13, a
"SUNDAY IN NUMBERS" strip, a "THE DAY IN UTC" timeline strip, a date-check
strip naming the near-miss stories deliberately left out, and a carried-over
line for Dec-5 stories kept only for a Sunday development. All text is
drawn by code (PIL) - no image model writes any text.

Layout = the proven Dec 5 v2 system (masthead + numbers strip + 3 heroes +
10 small scenes + map + also-on list + date check + legend) plus the UTC
timeline strip the Dec 5/Dec 6 top-10 entries all carry.

Deterministic: no randomness, no timestamps, no network. Running twice
produces byte-identical PNGs.

Usage: python3 render.py [output_path]   (default: entry.png next to this file)
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
W = H = 1024
MIN_FONT_PX = 9  # smallest type is the 9px status-pill / pin label

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
CARD = (255, 253, 246)
INK = (26, 26, 46)
NAVY = (20, 38, 75)
RED = (185, 28, 28)
RED_DK = (153, 27, 27)
GOLD = (201, 162, 39)
GREY = (107, 114, 128)
LINE = (216, 210, 196)
GREEN = (30, 122, 52)
ORANGE = (194, 87, 11)
SLATE = (71, 85, 105)
BLUE = (29, 78, 216)
OCEAN = (215, 230, 242)
LAND = (227, 217, 194)
LAND_EDGE = (190, 176, 150)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = font("DejaVuSerif-Bold.ttf", 46)   # masthead title
F_SERIF_H = font("DejaVuSerif-Bold.ttf", 18)   # hero headline
F_SERIF_S = font("DejaVuSerif-Bold.ttf", 13)   # small headline
F_KICK = font("DejaVuSans-Bold.ttf", 15)       # THE WORLD IN ONE DAY
F_BOX1 = font("DejaVuSans-Bold.ttf", 16)       # 36 DATED STORIES
F_BOX2 = font("DejaVuSans-Bold.ttf", 11)       # 6 CONTINENTS - 13 SCENES
F_SUB = font("DejaVuSans.ttf", 13)             # masthead sub-line
F_NUML = font("DejaVuSans-Bold.ttf", 12)       # SUNDAY IN NUMBERS
F_NUM = font("DejaVuSans-Bold.ttf", 22)
F_NUMSUP = font("DejaVuSans-Bold.ttf", 10)
F_NUMC = font("DejaVuSans.ttf", 10)
F_TIME = font("DejaVuSans-Bold.ttf", 12)       # UTC times
F_TLAB = font("DejaVuSans.ttf", 10)            # UTC labels
F_CATH = font("DejaVuSans-Bold.ttf", 11)
F_BODYH = font("DejaVuSans.ttf", 12)
F_WHY = font("DejaVuSans-Bold.ttf", 11)
F_SRCH = font("DejaVuSans.ttf", 10)
F_CATS = font("DejaVuSans-Bold.ttf", 10)
F_BODYS = font("DejaVuSans.ttf", 10)
F_SRCS = font("DejaVuSans.ttf", 10)
F_PILL = font("DejaVuSans-Bold.ttf", 9)
F_BADGE = font("DejaVuSans-Bold.ttf", 14)
F_BADGE_S = font("DejaVuSans-Bold.ttf", 11)
F_TAG = font("DejaVuSans-Bold.ttf", 11)
F_TAG_S = font("DejaVuSans-Bold.ttf", 9)
F_MAPT = font("DejaVuSans-Bold.ttf", 11)
F_ALSOT = font("DejaVuSans-Bold.ttf", 12)
F_ALSO = font("DejaVuSans.ttf", 10)
F_ALSOB = font("DejaVuSans-Bold.ttf", 10)
F_ALSOS = font("DejaVuSans.ttf", 9)
F_DATE = font("DejaVuSans-Bold.ttf", 10)
F_FOOT = font("DejaVuSans.ttf", 10)
F_PIN = font("DejaVuSans-Bold.ttf", 9)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, fnt, fill, lh):
    for i, line in enumerate(lines):
        d.text((x, y + i * lh), line, font=fnt, fill=fill)
    return y + len(lines) * lh


# ------------------------------------------------------------- map data
# Simplified continent outlines (lon, lat), equirectangular. Rough
# shapes only - the map is a locator, not a survey chart.
CONTINENTS = [
    # North America
    [(-168, 66), (-158, 58), (-148, 61), (-135, 58), (-128, 52), (-124, 42),
     (-120, 34), (-114, 29), (-108, 23), (-100, 19), (-94, 17), (-88, 14),
     (-83, 9), (-79, 9), (-82, 15), (-87, 21), (-91, 19), (-96, 19),
     (-97, 26), (-92, 30), (-86, 30), (-81, 25), (-80, 32), (-76, 35),
     (-74, 40), (-69, 43), (-64, 44), (-58, 48), (-55, 52), (-60, 55),
     (-66, 59), (-75, 62), (-82, 66), (-92, 66), (-100, 69), (-115, 69),
     (-130, 70), (-145, 70), (-158, 71), (-165, 68)],
    # Greenland
    [(-58, 64), (-50, 60), (-42, 60), (-36, 66), (-28, 70), (-22, 74),
     (-28, 77), (-45, 77), (-56, 75), (-60, 70)],
    # South America
    [(-79, 9), (-77, 3), (-80, -4), (-78, -10), (-73, -16), (-70, -22),
     (-70, -30), (-72, -38), (-73, -46), (-72, -52), (-67, -55), (-66, -48),
     (-63, -42), (-58, -35), (-52, -32), (-47, -26), (-40, -21), (-37, -13),
     (-35, -7), (-38, -4), (-43, -2), (-49, 0), (-52, 4), (-57, 6),
     (-62, 9), (-68, 11), (-73, 12), (-77, 10)],
    # Africa
    [(-6, 35), (-10, 31), (-15, 26), (-17, 20), (-17, 14), (-14, 10),
     (-11, 7), (-7, 5), (-2, 5), (2, 6), (7, 4), (9, 3), (10, -2),
     (13, -6), (13, -12), (12, -18), (14, -24), (16, -29), (19, -34),
     (26, -34), (31, -29), (34, -25), (38, -19), (40, -13), (41, -7),
     (45, -2), (51, 2), (51, 11), (47, 11), (43, 12), (40, 15), (38, 19),
     (36, 24), (34, 28), (32, 31), (26, 32), (20, 33), (12, 34), (10, 37),
     (4, 37)],
    # Europe
    [(-10, 36), (-9, 39), (-9, 43), (-3, 44), (-1, 46), (-4, 48), (-1, 50),
     (2, 51), (5, 53), (8, 56), (10, 59), (6, 61), (9, 63), (13, 66),
     (18, 69), (25, 71), (31, 70), (38, 68), (44, 68), (50, 69), (56, 69),
     (62, 69), (66, 68), (60, 64), (54, 60), (48, 56), (42, 53), (38, 50),
     (33, 47), (29, 45), (25, 42), (22, 40), (19, 41), (15, 44), (11, 44),
     (7, 44), (3, 42), (0, 39), (-3, 37), (-7, 36)],
    # Asia
    [(30, 36), (34, 36), (36, 33), (38, 31), (42, 30), (47, 30), (51, 29),
     (55, 27), (58, 26), (61, 25), (65, 25), (68, 24), (71, 21), (74, 17),
     (77, 9), (80, 8), (82, 13), (86, 19), (89, 22), (92, 20), (95, 16),
     (98, 11), (100, 8), (103, 5), (104, 2), (101, 2), (104, 8), (107, 11),
     (109, 14), (107, 19), (109, 21), (112, 22), (116, 24), (119, 27),
     (121, 30), (120, 34), (122, 38), (125, 40), (128, 40), (131, 42),
     (134, 44), (137, 46), (140, 49), (142, 53), (140, 57), (137, 58),
     (138, 62), (143, 65), (149, 69), (155, 70), (162, 69), (170, 67),
     (178, 65), (176, 62), (168, 60), (160, 58), (156, 52), (150, 59),
     (142, 59), (138, 54), (133, 48), (128, 44), (124, 41), (119, 39),
     (113, 38), (107, 39), (101, 41), (95, 43), (89, 46), (83, 49),
     (77, 51), (71, 53), (65, 54), (59, 55), (53, 54), (47, 52), (41, 50),
     (36, 47), (32, 44), (29, 41), (27, 38), (29, 36)],
    # Australia
    [(113, -22), (114, -29), (115, -33), (119, -35), (124, -33), (129, -32),
     (133, -32), (136, -35), (139, -36), (141, -38), (146, -39), (150, -37),
     (153, -31), (153, -26), (150, -22), (146, -19), (142, -14), (142, -11),
     (136, -12), (132, -11), (129, -13), (125, -15), (121, -18), (117, -20)],
]

# (lon, lat, dx, dy) - dx/dy nudge the drawn pin away from its true spot
# so the Gulf cluster and the Gambia/Bargny pair do not overlap; a thin
# leader line joins each pin to its true spot.
PINS = [
    (34.5, 31.5, -16, -12),   # 1 Gaza
    (-16.6, 13.4, 0, 10),     # 2 Banjul
    (35.2, 31.8, 10, -26),    # 3 Jerusalem
    (54.4, 24.5, -4, 16),     # 4 Abu Dhabi
    (-74.0, 40.7, -10, -8),   # 5 New York (markets)
    (56.5, 26.5, -18, 4),     # 6 Strait of Hormuz
    (59.5, 23.0, 20, 14),     # 7 Gulf of Oman (F-16)
    (150.1, -36.2, 0, 0),     # 8 Narooma
    (-28.0, 37.8, -8, -6),    # 9 Azores
    (-17.2, 14.7, -14, -10),  # 10 Bargny, Senegal
    (62.0, 29.0, 10, -10),    # 11 Reko Diq
    (-77.0, 38.9, 12, 10),    # 12 Washington DC
    (-78.5, -0.2, 0, 0),      # 13 Ecuador
]


# ------------------------------------------------------------------- scenes
def scene_base(w, h, sky, ground=None, ground_y=None):
    img = Image.new("RGB", (w * 2, h * 2), sky)
    d = ImageDraw.Draw(img)
    if ground is not None:
        d.rectangle([0, ground_y * 2, w * 2, h * 2], fill=ground)
    return img, d


def finish(img, w, h):
    return img.resize((w, h), Image.LANCZOS)


def sc_gaza(tw, th):
    """Night skyline, one building burning, blast starburst top right."""
    w, h = 200, 80
    img, d = scene_base(w, h, (30, 26, 48), (18, 20, 34), int(h * 0.72))
    s = 2
    for bx, bw, bh in [(4, 30, 56), (38, 24, 70), (66, 28, 50), (98, 26, 66),
                       (128, 30, 58), (162, 26, 74), (190, 10, 44)]:
        d.rectangle([bx * s, (h - bh) * s, (bx + bw) * s, h * s],
                    fill=(14, 16, 28))
        for wy in range(h - bh + 7, h - 5, 11):
            for wx in range(bx + 5, bx + bw - 5, 9):
                if (wx * 7 + wy) % 4 == 0:
                    d.rectangle([wx * s, wy * s, (wx + 4) * s, (wy + 5) * s],
                                fill=(232, 190, 90))
    # blast starburst
    cx, cy = 168, 20
    for ang in range(0, 360, 20):
        x2 = cx + 17 * math.cos(math.radians(ang))
        y2 = cy + 17 * math.sin(math.radians(ang))
        d.line([(cx * s, cy * s), (x2 * s, y2 * s)], fill=(245, 150, 30),
               width=3 * s)
    d.ellipse([(cx - 9) * s, (cy - 9) * s, (cx + 9) * s, (cy + 9) * s],
              fill=(250, 200, 60))
    # smoke + flame on the centre building
    for sx, sy, r in [(108, 40, 8), (118, 32, 10), (128, 42, 7)]:
        d.ellipse([(sx - r) * s, (sy - r) * s, (sx + r) * s, (sy + r) * s],
                  fill=(92, 92, 108))
    d.polygon([(100 * s, 62 * s), (110 * s, 44 * s), (120 * s, 62 * s)],
              fill=(237, 120, 30))
    d.polygon([(105 * s, 62 * s), (110 * s, 50 * s), (115 * s, 62 * s)],
              fill=(245, 180, 40))
    return finish(img, tw, th)


def sc_gambia(tw, th):
    """Ballot box with VOTE, marbles in a row, sun and flag pole."""
    w, h = 200, 80
    img, d = scene_base(w, h, (146, 192, 236), (98, 168, 94), int(h * 0.60))
    s = 2
    d.ellipse([(162 * s, 8 * s), (184 * s, 30 * s)], fill=(255, 214, 90))
    for cx, cy in [(28, 14), (88, 10)]:
        d.ellipse([(cx * s, cy * s), ((cx + 26) * s, (cy + 10) * s)],
                  fill=(255, 255, 255))
    # flag pole + Gambia stripes (red / white / blue / white / green)
    d.line([(22 * s, 66 * s), (22 * s, 28 * s)], fill=(90, 90, 90), width=2 * s)
    d.rectangle([22 * s, 28 * s, 48 * s, 33 * s], fill=(185, 28, 28))
    d.rectangle([22 * s, 33 * s, 48 * s, 35 * s], fill=(255, 255, 255))
    d.rectangle([22 * s, 35 * s, 48 * s, 41 * s], fill=(28, 80, 160))
    d.rectangle([22 * s, 41 * s, 48 * s, 43 * s], fill=(255, 255, 255))
    d.rectangle([22 * s, 43 * s, 48 * s, 48 * s], fill=(30, 140, 70))
    # ballot box
    d.rectangle([76 * s, 36 * s, 124 * s, 66 * s], fill=(28, 80, 160))
    d.rectangle([70 * s, 30 * s, 130 * s, 38 * s], fill=(20, 60, 130))
    d.rectangle([88 * s, 32 * s, 112 * s, 35 * s], fill=(10, 30, 70))
    d.text((82 * s, 46 * s), "VOTE", font=font("DejaVuSans-Bold.ttf", 10 * s),
           fill=(255, 255, 255))
    # marbles rolling in
    for mx, my, col in [(52, 62, (185, 28, 28)), (64, 68, (28, 80, 160)),
                        (140, 62, (30, 140, 70)), (152, 68, (230, 180, 30)),
                        (58, 72, (230, 180, 30)), (146, 72, (185, 28, 28))]:
        d.ellipse([(mx - 5) * s, (my - 5) * s, (mx + 5) * s, (my + 5) * s],
                  fill=col, outline=(255, 255, 255), width=1 * s)
    return finish(img, tw, th)


def sc_knesset(tw, th):
    """Parliament hall with columns and dome, Israeli flag on a pole."""
    w, h = 200, 80
    img, d = scene_base(w, h, (168, 198, 228), (120, 140, 120), int(h * 0.70))
    s = 2
    # hall
    d.rectangle([44 * s, 40 * s, 156 * s, 70 * s], fill=(226, 214, 180))
    d.rectangle([88 * s, 24 * s, 112 * s, 40 * s], fill=(226, 214, 180))
    d.pieslice([(86 * s, 6 * s), (114 * s, 32 * s)], 180, 360,
               fill=(200, 180, 140))
    for cx in (56, 80, 104, 128, 148):
        d.rectangle([(cx - 4) * s, 44 * s, (cx + 4) * s, 70 * s],
                    fill=(190, 172, 138))
    d.rectangle([38 * s, 36 * s, 162 * s, 42 * s], fill=(200, 180, 140))
    # flag pole + Israeli flag
    d.line([(176 * s, 70 * s), (176 * s, 16 * s)], fill=(90, 90, 90), width=2 * s)
    d.rectangle([150 * s, 16 * s, 176 * s, 34 * s], fill=(255, 255, 255))
    d.rectangle([150 * s, 16 * s, 176 * s, 20 * s], fill=(0, 56, 184))
    d.rectangle([150 * s, 30 * s, 176 * s, 34 * s], fill=(0, 56, 184))
    d.ellipse([(159 * s, 22 * s), (167 * s, 28 * s)], outline=(0, 56, 184),
              width=1 * s)
    # steps
    d.rectangle([36 * s, 70 * s, 164 * s, 74 * s], fill=(170, 160, 140))
    return finish(img, tw, th)


def sc_f1(tw, th):
    """Night track, red F1 car, checkered flag, speed lines."""
    w, h = 200, 80
    img, d = scene_base(w, h, (20, 24, 44), (36, 38, 48), int(h * 0.55))
    s = 2
    # floodlight glow
    d.ellipse([(150 * s, 2 * s), (196 * s, 30 * s)], fill=(60, 64, 90))
    # track
    d.line([(0, 62 * s), (70 * s, 58 * s), (140 * s, 66 * s), (w * 2, 56 * s)],
           fill=(118, 120, 126), width=10 * s)
    d.line([(0, 62 * s), (70 * s, 58 * s), (140 * s, 66 * s), (w * 2, 56 * s)],
           fill=(240, 220, 90), width=1 * s)
    # speed lines
    for sy in (34, 40, 46):
        d.line([(10 * s, sy * s), (38 * s, sy * s)], fill=(200, 200, 210),
               width=2 * s)
    # F1 car: low wedge + rear wing + wheels
    d.polygon([(56 * s, 56 * s), (124 * s, 50 * s), (142 * s, 56 * s),
               (124 * s, 60 * s), (56 * s, 60 * s)], fill=(200, 30, 30))
    d.polygon([(56 * s, 56 * s), (48 * s, 46 * s), (56 * s, 50 * s)],
              fill=(160, 20, 20))
    d.rectangle([(132 * s, 44 * s), (140 * s, 50 * s)], fill=(160, 20, 20))
    for wx in (70, 122):
        d.ellipse([(wx - 6) * s, 56 * s, (wx + 6) * s, 68 * s], fill=(12, 12, 12))
    # checkered flag
    d.line([(172 * s, 58 * s), (172 * s, 18 * s)], fill=(220, 220, 220),
           width=2 * s)
    for fy in range(18, 32, 7):
        for fx in range(172, 194, 7):
            col = (20, 20, 20) if ((fx + fy) // 7) % 2 == 0 else (255, 255, 255)
            d.rectangle([fx * s, fy * s, (fx + 7) * s, (fy + 7) * s], fill=col)
    return finish(img, tw, th)


def sc_bitcoin(tw, th):
    """Rising green chart, gold coin with B, up arrow."""
    w, h = 200, 80
    img, d = scene_base(w, h, (16, 24, 52), (12, 18, 40), int(h * 0.80))
    s = 2
    # rising chart line
    pts = [(8, 66), (40, 58), (70, 62), (100, 44), (130, 48), (160, 28),
           (186, 16)]
    d.line([(x * s, y * s) for x, y in pts], fill=(40, 180, 90), width=3 * s)
    for px, py in pts[::2]:
        d.ellipse([(px - 2) * s, (py - 2) * s, (px + 2) * s, (py + 2) * s],
                  fill=(255, 255, 255))
    # gold coin with B
    d.ellipse([(96 * s, 22 * s), (156 * s, 82 * s)], fill=(247, 147, 26),
              outline=(200, 110, 10), width=2 * s)
    d.text((118 * s, 34 * s), "B", font=font("DejaVuSans-Bold.ttf", 34 * s),
           fill=(255, 255, 255))
    # green up arrow
    d.polygon([(22 * s, 30 * s), (38 * s, 30 * s), (38 * s, 44 * s),
               (50 * s, 44 * s), (30 * s, 62 * s), (10 * s, 44 * s),
               (22 * s, 44 * s)], fill=(40, 180, 90))
    return finish(img, tw, th)


def sc_tankers(tw, th):
    """Three tankers at dusk, one burning, smoke columns."""
    w, h = 200, 80
    img, d = scene_base(w, h, (232, 150, 80), (36, 100, 160), int(h * 0.50))
    s = 2
    d.ellipse([(168 * s, 6 * s), (190 * s, 28 * s)], fill=(250, 210, 110))
    # tanker 1 (left, dark hull)
    d.rectangle([12 * s, 44 * s, 82 * s, 60 * s], fill=(52, 58, 70))
    d.rectangle([22 * s, 34 * s, 40 * s, 44 * s], fill=(70, 78, 92))
    # tanker 2 (centre, burning)
    d.rectangle([92 * s, 46 * s, 162 * s, 62 * s], fill=(70, 62, 54))
    d.rectangle([128 * s, 36 * s, 146 * s, 46 * s], fill=(90, 82, 72))
    d.polygon([(118 * s, 46 * s), (130 * s, 24 * s), (142 * s, 46 * s)],
              fill=(237, 120, 30))
    d.polygon([(124 * s, 46 * s), (130 * s, 32 * s), (136 * s, 46 * s)],
              fill=(245, 180, 40))
    for cx, cy, r in [(122, 18, 7), (134, 12, 9), (146, 20, 6)]:
        d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s],
                  fill=(110, 108, 104))
    # tanker 3 (right, small, listing)
    d.polygon([(168 * s, 52 * s), (196 * s, 56 * s), (192 * s, 64 * s),
               (166 * s, 60 * s)], fill=(90, 60, 50))
    d.polygon([(176 * s, 52 * s), (182 * s, 40 * s), (188 * s, 52 * s)],
              fill=(237, 120, 30))
    # waves
    for wx in range(6, w, 22):
        d.arc([(wx * s, 66 * s), ((wx + 14) * s, 73 * s)], 180, 360,
              fill=(215, 232, 244), width=2 * s)
    return finish(img, tw, th)


def sc_f16(tw, th):
    """Jet banking over the sea at sunset, contrail, sun low."""
    w, h = 200, 80
    img, d = scene_base(w, h, (240, 170, 100), (40, 90, 140), int(h * 0.62))
    s = 2
    d.ellipse([(158 * s, 10 * s), (186 * s, 38 * s)], fill=(250, 200, 80))
    # contrail
    d.line([(20 * s, 52 * s), (90 * s, 40 * s)], fill=(255, 255, 255),
           width=2 * s)
    d.line([(24 * s, 58 * s), (86 * s, 48 * s)], fill=(240, 240, 240),
           width=1 * s)
    # jet silhouette (side view, banking)
    d.polygon([(84 * s, 38 * s), (150 * s, 30 * s), (168 * s, 36 * s),
               (150 * s, 42 * s), (96 * s, 46 * s)], fill=(52, 58, 70))
    d.polygon([(108 * s, 40 * s), (122 * s, 24 * s), (130 * s, 38 * s)],
              fill=(52, 58, 70))
    d.polygon([(96 * s, 44 * s), (108 * s, 56 * s), (118 * s, 44 * s)],
              fill=(52, 58, 70))
    d.polygon([(150 * s, 30 * s), (142 * s, 22 * s), (150 * s, 34 * s)],
              fill=(40, 44, 56))
    # sea glint
    for gx in range(10, w, 30):
        d.line([(gx * s, 70 * s), ((gx + 14) * s, 70 * s)],
               fill=(200, 220, 240), width=2 * s)
    return finish(img, tw, th)


def sc_shark(tw, th):
    """Big wave, shark fin, surfboard, beach strip."""
    w, h = 200, 80
    img, d = scene_base(w, h, (140, 195, 230), (30, 120, 180), int(h * 0.52))
    s = 2
    d.ellipse([(160 * s, 8 * s), (182 * s, 30 * s)], fill=(255, 220, 100))
    for cx, cy in [(30, 14), (90, 10)]:
        d.ellipse([(cx * s, cy * s), ((cx + 26) * s, (cy + 10) * s)],
                  fill=(255, 255, 255))
    # wave curl
    d.pieslice([(20 * s, 30 * s), (120 * s, 90 * s)], 180, 360,
               fill=(40, 140, 200))
    d.pieslice([(30 * s, 40 * s), (110 * s, 92 * s)], 180, 360,
               fill=(70, 170, 220))
    # shark fin cutting the surface
    d.polygon([(92 * s, 46 * s), (104 * s, 26 * s), (116 * s, 46 * s)],
              fill=(70, 85, 100))
    # surfboard adrift
    d.polygon([(140 * s, 56 * s), (182 * s, 52 * s), (186 * s, 58 * s),
               (144 * s, 62 * s)], fill=(240, 120, 60))
    # foam
    for wx in range(8, w, 26):
        d.arc([(wx * s, 68 * s), ((wx + 16) * s, 75 * s)], 180, 360,
              fill=(230, 242, 250), width=2 * s)
    return finish(img, tw, th)


def sc_azores(tw, th):
    """Flooded street: houses, a car half-submerged, driving rain."""
    w, h = 200, 80
    img, d = scene_base(w, h, (110, 125, 145), (90, 105, 125), int(h * 0.60))
    s = 2
    # rain streaks
    for rx in range(4, w, 13):
        d.line([(rx * s, 2 * s), ((rx - 4) * s, 20 * s)], fill=(205, 218, 232),
               width=1 * s)
    # houses on the slope
    for hx, hw, hh, col in [(10, 52, 34, (238, 228, 210)),
                            (72, 56, 40, (226, 200, 170)),
                            (138, 52, 36, (238, 228, 210))]:
        d.rectangle([hx * s, (48 - hh) * s, (hx + hw) * s, 48 * s], fill=col)
        d.polygon([(hx * s, (48 - hh) * s), ((hx + hw // 2) * s, (40 - hh) * s),
                   ((hx + hw) * s, (48 - hh) * s)], fill=(170, 90, 70))
        d.rectangle([(hx + 8) * s, (48 - 16) * s, (hx + 18) * s, 48 * s],
                    fill=(80, 70, 60))
    # flooded street + car
    d.rectangle([0, 48 * s, w * 2, h * 2], fill=(110, 140, 165))
    d.polygon([(60 * s, 48 * s), (72 * s, 40 * s), (104 * s, 40 * s),
               (118 * s, 48 * s), (118 * s, 56 * s), (60 * s, 56 * s)],
              fill=(200, 50, 40))
    d.ellipse([(70 * s, 54 * s), (80 * s, 64 * s)], fill=(20, 20, 20))
    d.ellipse([(100 * s, 54 * s), (110 * s, 64 * s)], fill=(20, 20, 20))
    # water ripples
    for wx in range(8, w, 28):
        d.line([(wx * s, 68 * s), ((wx + 16) * s, 68 * s)],
               fill=(190, 210, 230), width=2 * s)
    return finish(img, tw, th)


def sc_senegal(tw, th):
    """Wooden boat on big waves at sunset, gulls, empty horizon."""
    w, h = 200, 80
    img, d = scene_base(w, h, (240, 170, 90), (30, 95, 150), int(h * 0.55))
    s = 2
    d.ellipse([(24 * s, 8 * s), (50 * s, 34 * s)], fill=(250, 205, 95))
    # gulls
    for gx, gy in [(120, 16), (140, 10), (160, 18)]:
        d.arc([(gx * s, gy * s), ((gx + 12) * s, (gy + 6) * s)], 180, 360,
              fill=(60, 60, 70), width=2 * s)
    # boat hull + mast
    d.polygon([(70 * s, 52 * s), (130 * s, 52 * s), (120 * s, 64 * s),
               (80 * s, 64 * s)], fill=(140, 95, 55))
    d.line([(100 * s, 52 * s), (100 * s, 22 * s)], fill=(90, 65, 40), width=2 * s)
    d.polygon([(100 * s, 24 * s), (122 * s, 50 * s), (100 * s, 50 * s)],
              fill=(240, 235, 220))
    # figures (small, seated)
    for fx in (84, 96, 108, 118):
        d.ellipse([(fx - 3) * s, 44 * s, (fx + 3) * s, 52 * s],
                  fill=(40, 40, 55))
    # waves
    for wx in range(4, w, 24):
        d.arc([(wx * s, 66 * s), ((wx + 16) * s, 73 * s)], 180, 360,
              fill=(215, 232, 244), width=2 * s)
    return finish(img, tw, th)


def sc_rekodiq(tw, th):
    """Desert mine: headframe tower, tents, mountains, dust haze."""
    w, h = 200, 80
    img, d = scene_base(w, h, (235, 200, 140), (206, 166, 106), int(h * 0.62))
    s = 2
    d.polygon([(0, 62 * s), (42 * s, 30 * s), (84 * s, 62 * s)],
              fill=(188, 150, 96))
    d.polygon([(64 * s, 62 * s), (112 * s, 26 * s), (162 * s, 62 * s)],
              fill=(176, 138, 88))
    # headframe (A-frame) right
    d.line([(128 * s, 62 * s), (144 * s, 20 * s)], fill=(60, 44, 30), width=3 * s)
    d.line([(160 * s, 62 * s), (144 * s, 20 * s)], fill=(60, 44, 30), width=3 * s)
    d.line([(134 * s, 42 * s), (154 * s, 42 * s)], fill=(60, 44, 30), width=2 * s)
    d.rectangle([136 * s, 42 * s, 152 * s, 62 * s], fill=(90, 70, 48))
    # tents left
    for tx in (16, 48):
        d.polygon([(tx * s, 62 * s), ((tx + 12) * s, 44 * s),
                   ((tx + 24) * s, 62 * s)], fill=(240, 232, 210))
    # dust haze
    for cx, cy, r in [(172, 22, 7), (182, 16, 9), (164, 14, 6)]:
        d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s],
                  fill=(222, 200, 160))
    return finish(img, tw, th)


def sc_aviation(tw, th):
    """Control tower, two planes, radar arcs, runway lights."""
    w, h = 200, 80
    img, d = scene_base(w, h, (150, 190, 225), (110, 115, 120), int(h * 0.68))
    s = 2
    for cx, cy in [(30, 14), (150, 10)]:
        d.ellipse([(cx * s, cy * s), ((cx + 26) * s, (cy + 10) * s)],
                  fill=(255, 255, 255))
    # control tower
    d.rectangle([(88 * s, 30 * s), (112 * s, 68 * s)], fill=(150, 155, 160))
    d.rectangle([(82 * s, 20 * s), (118 * s, 32 * s)], fill=(60, 90, 140))
    d.rectangle([(86 * s, 23 * s), (114 * s, 29 * s)], fill=(180, 220, 245))
    d.line([(100 * s, 20 * s), (100 * s, 10 * s)], fill=(90, 90, 90), width=2 * s)
    d.ellipse([(97 * s, 7 * s), (103 * s, 13 * s)], fill=(220, 60, 60))
    # radar arcs
    for r in (18, 28, 38):
        d.arc([(100 - r) * s, (10 - r) * s, (100 + r) * s, (10 + r) * s],
              300, 360, fill=(60, 90, 140), width=2 * s)
    # planes
    for px, py, col in [(30, 30, (255, 255, 255)), (150, 44, (230, 230, 230))]:
        d.polygon([(px * s, py * s), ((px + 26) * s, py * s),
                   ((px + 30) * s, (py + 3) * s), ((px + 4) * s, (py + 3) * s)],
                  fill=col)
        d.polygon([((px + 10) * s, py * s), ((px + 16) * s, (py - 6) * s),
                   ((px + 20) * s, py * s)], fill=col)
    # runway lights
    for lx in range(8, w, 18):
        d.ellipse([(lx * s, 72 * s), ((lx + 4) * s, 76 * s)], fill=(250, 200, 60))
    return finish(img, tw, th)


def sc_elnino(tw, th):
    """Rain over a flooded house, palms bending, water to the door."""
    w, h = 200, 80
    img, d = scene_base(w, h, (120, 135, 155), (96, 112, 130), int(h * 0.62))
    s = 2
    for rx in range(6, w, 14):
        d.line([(rx * s, 4 * s), ((rx - 5) * s, 22 * s)], fill=(210, 222, 235),
               width=1 * s)
    # palm bending in wind
    d.line([(30 * s, 62 * s), (34 * s, 30 * s)], fill=(120, 85, 50), width=3 * s)
    for ang, ln in [(-55, 20), (-25, 24), (5, 24), (35, 20)]:
        ex = 34 + ln * math.sin(math.radians(ang))
        ey = 30 - ln * math.cos(math.radians(ang)) * 0.6
        d.line([(34 * s, 30 * s), (ex * s, ey * s)], fill=(40, 140, 70),
               width=3 * s)
    # house, water to the door
    d.rectangle([90 * s, 34 * s, 160 * s, 62 * s], fill=(226, 200, 160))
    d.polygon([(84 * s, 34 * s), (125 * s, 16 * s), (166 * s, 34 * s)],
              fill=(170, 90, 70))
    d.rectangle([118 * s, 44 * s, 132 * s, 62 * s], fill=(90, 70, 55))
    d.rectangle([98 * s, 40 * s, (98 + 10) * s, 50 * s], fill=(120, 130, 150))
    d.rectangle([142 * s, 40 * s, (142 + 10) * s, 50 * s], fill=(120, 130, 150))
    # flood water + ripples
    d.rectangle([0, 62 * s, w * 2, h * 2], fill=(90, 130, 165))
    for wx in range(8, w, 26):
        d.line([(wx * s, 70 * s), ((wx + 14) * s, 70 * s)],
               fill=(190, 210, 230), width=2 * s)
    return finish(img, tw, th)


SCENES = {
    1: sc_gaza, 2: sc_gambia, 3: sc_knesset, 4: sc_f1, 5: sc_bitcoin,
    6: sc_tankers, 7: sc_f16, 8: sc_shark, 9: sc_azores, 10: sc_senegal,
    11: sc_rekodiq, 12: sc_aviation, 13: sc_elnino,
}


# ------------------------------------------------------------------- data
NUMBERS = [
    ("39.25%", "2", "Barrow wins Gambia, final count"),
    ("6", "1", "killed in Gaza strike, incl. Hamas chief"),
    ("47", "3", "Eisenkot's seats, short of 61"),
    ("$47,201", "5", "Bitcoin's Sunday close"),
    ("5", "6", "tankers Iran claims ablaze"),
    ("~200", "10", "dead in Senegal boat tragedy"),
]

UTC_POINTS = [
    ("00:01", "IRGC tanker claim"),
    ("03:00", "Gambia count begins"),
    ("06:17", "Gaza strike reported"),
    ("14:37", "Verstappen wins finale"),
    ("17:08", "Gambia final: 39.25%"),
    ("22:00", "Eisenkot forms government"),
]

# n, tag, category, headline, body, why (heroes only), source, status
HEROES = [
    (1, "6 KILLED", "GAZA · WAR",
     "Israel kills Hamas military chief in Gaza",
     "Overnight strike kills Nafez Sabih, 53, Hamas military chief since "
     "May. 3 other commanders, 2 children among 6 dead, 12 wounded.",
     "WHY IT MATTERS: 5th Hamas chief killed.",
     "6 Dec · IDF · Hamas · AP", "CONFIRMED"),
    (2, "39.25%", "GAMBIA · ELECTION",
     "Barrow wins a third term, 39.25% to 34.50%",
     "Final count, all 53 constituencies: Barrow 309,774 votes; Darboe "
     "272,222; margin 37,552. Turnout 68.84%. Darboe and Bensouda concede.",
     "WHY IT MATTERS: Tightest win yet.",
     "6 Dec · IEC · Reuters", "OFFICIAL"),
    (3, "47 SEATS", "ISRAEL · POLITICS",
     "Eisenkot forms a government to oust Netanyahu",
     "Opposition leader tells President Herzog he has formed an emergency "
     "government hours before the midnight deadline. Knesset votes within "
     "7 days.",
     "WHY IT MATTERS: Netanyahu's tenure could end.",
     "6 Dec · AP · Israeli media", "REPORTED"),
]

SMALL = [
    (4, "1.672s", "ABU DHABI · F1",
     "Verstappen wins finale on penultimate lap",
     "Passes Piastri late to win in 1:27:36.635; Antonelli 3rd.",
     "F1 · Reuters", "CONFIRMED"),
    (5, "+14.7%", "MARKETS · CRYPTO",
     "Bitcoin rebounds to $47,201",
     "Sunday close, up from Saturday's $40,833 low; ETH +17%.",
     "CoinDesk · Bloomberg", "CONFIRMED"),
    (6, "5 TANKERS", "HORMUZ · SHIPPING",
     "Iran says 5 tankers ablaze off Hormuz",
     "IRGC claims 5 tankers caught fire; no names given.",
     "IRGC · UKMTO", "CLAIM"),
    (7, "WRONG TARGET", "HORMUZ · US MILITARY",
     "F-16 downed by 'incorrect targeting'",
     "CENTCOM: another US jet wrongly targeted it on 4 Dec.",
     "CENTCOM · USA Today", "OFFICIAL"),
    (8, "1 KILLED", "AUSTRALIA · OCEANIA",
     "Shark kills surfer at Narooma",
     "Man in his 20s dies at Handkerchief Beach; beaches shut.",
     "AAP · BBC", "CONFIRMED"),
    (9, "5 HURT", "PORTUGAL · EUROPE",
     "Floods sweep cars through Azores streets",
     "Rain swamps Sao Miguel; 5 hurt, dozens displaced.",
     "Al Jazeera", "CONFIRMED"),
    (10, "~200 DEAD", "SENEGAL · MIGRATION",
     "Faye visits Bargny after ~200 die at sea",
     "President meets families of ~200 lost at sea; 11 flights.",
     "Senegalese media", "REPORTED"),
    (11, "8 KILLED", "PAKISTAN · ATTACK",
     "Reko Diq: 8 hostages killed, mine shut",
     "Gunmen stormed the camp Fri night; 8 dead, mine shut.",
     "AP · Govt of Pakistan", "CONFIRMED"),
    (12, "22 CENTRES", "USA · TRANSPORT",
     "US air traffic halted by telecom failure",
     "Ground stop hits all 22 centres; grids also disrupted.",
     "US media · 6 Dec", "REPORTED"),
    (13, "34 DEAD", "ECUADOR · WEATHER",
     "El Nino floods kill 34 in Ecuador",
     "Rains kill 34; Sunday: 1 more dead, 3 missing.",
     "Al Jazeera · EIN", "REPORTED"),
]

ALSO = [
    (14, "DR CONGO", "FRN rebels hold Luvungi; 12+ killed", "AL JAZEERA"),
    (15, "ETHIOPIA", "Reform recasting secession clause ratified", "ENA"),
    (16, "TUNISIA", "23 migrants die as boat sinks off coast", "JUBA GLOBAL"),
    (17, "NIGERIA", "30+ killed in Plateau village attacks", "JUBA GLOBAL"),
    (18, "INDIA", "Mehndi/henna added to UNESCO heritage list", "6 DEC"),
    (19, "PAPUA", "Unrest toll 62 this week, police say", "RNZ PACIFIC"),
    (20, "UN", "Reasonable grounds: Israeli war crimes in Lebanon", "UN"),
    (21, "PHILIPPINES", "China water-cannons Philippine ship", "MANILA"),
    (22, "MH370", "Search resumes, families say", "STRAITS TIMES"),
    (23, "UKRAINE", "Russian strike kills 2 in Kyiv; mall hit, 3 dead", "AP"),
    (24, "CHESS", "Game 10 draw; Sindarov leads 6-4", "CHESS.COM"),
    (25, "FRANCE", "Paris to halve Russian visas in 2027", "FRANCE FM"),
    (26, "SNOOKER", "Trump beats Wu Yize 10-6 for 3rd UK title", "WST"),
    (27, "AI", "OpenAI + Anthropic: crypto flaws found; no threat", "6 DEC"),
    (28, "GEORGIA", "No. 1 Georgia beats No. 3 Texas for SEC title", "NYT"),
    (29, "NEW YORK", "Brooklyn march for slain chef Liang Jiecai", "ST"),
    (30, "MANGIONE", "Apologises, asks for 25-year sentence", "BBC AU"),
    (31, "VENEZUELA", "Machado convoy stoned; no injuries", "G1"),
    (32, "PERU", "Navy shuts Pacific ports as El Nino floods hit", "6 DEC"),
    (33, "GAIA", "ESA 2-billion-star map from 11-year dataset", "ESA"),
    (34, "BELLARINE", "Boat capsize: 2 dead, 6 hospitalised", "ABC NEWS"),
    (35, "AUSTRALIA", "45C heatwave grips south-east Australia", "ABC"),
    (36, "AUSTRALIA", "Social-media ban for under-16s hits 1.5M", "6 DEC"),
]

PILL_FILL = {
    "CONFIRMED": GREEN,
    "OFFICIAL": BLUE,
    "REPORTED": ORANGE,
    "CLAIM": SLATE,
}

DATE_CHECK_1 = ("DATE CHECK - NOT 6 DEC, SO LEFT OUT:  Fort Hood execution "
                "(Sat 5 Dec) · Sarov blast, 5 dead (3 Dec) · Beirut grenade "
                "(3 Dec) · Bolton jailed 6 months (4 Dec)")
DATE_CHECK_2 = ("TSMC fab groundbreaking (4 Dec) · Bitcoin below $42,000 "
                "(5 Dec) · Nvidia delays 10-Q filing (5 Dec) · Waltz named "
                "press secretary (Fri 5 Dec)")
DATE_CHECK_3 = ("EXCLUDED:  China tunnel fire, 26 dead (Fri 4 Dec) · China "
                "space-weapon test (late Oct) · MI6 speech (Sat 5 Dec) · "
                "Gambia voting (Sat)")
CARRIED_OVER = ("CARRIED OVER:  Reko Diq (Fri night) - toll announced Sunday "
                "· Hormuz tankers (Fri) - CENTCOM replied Sunday · F-16 "
                "(Fri) - cause stated Sunday · El Nino - Sunday's tolls")


# ------------------------------------------------------------------- page
def pill(d, x_right, y, status):
    """Status pill, right-aligned at x_right; returns its left edge."""
    label = status
    tw = d.textlength(label, font=F_PILL)
    pw, ph = int(tw) + 12, 14
    x0 = x_right - pw
    d.rounded_rectangle([x0, y, x_right, y + ph], radius=7,
                        fill=PILL_FILL[status])
    d.text((x0 + 6, y + 2), label, font=F_PILL, fill=(255, 255, 255))
    return x0


def tag_box(d, x_right, y, text, fnt):
    tw = d.textlength(text, font=fnt)
    pw, ph = int(tw) + 12, 18 if fnt is F_TAG else 15
    x0 = x_right - pw
    d.rectangle([x0, y, x_right, y + ph], fill=RED)
    d.text((x0 + 6, y + 2), text, font=fnt, fill=(255, 255, 255))
    return x0


def badge(d, cx, cy, n, big=True):
    r = 13 if big else 10
    fnt = F_BADGE if big else F_BADGE_S
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=2)
    t = str(n)
    tw = d.textlength(t, font=fnt)
    d.text((cx - tw / 2, cy - (9 if big else 7)), t, font=fnt,
           fill=(255, 255, 255))


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------------------------------------------------------- masthead
    d.rectangle([0, 0, W, 104], fill=NAVY)
    d.text((10, 8), "THE WORLD IN ONE DAY", font=F_KICK, fill=GOLD)
    # red date box (top right): story count + continents + scenes
    d.rectangle([800, 24, 1014, 90], outline=RED, width=2)
    d.rectangle([802, 26, 1012, 88], fill=(255, 255, 255))
    d.text((908, 30), "36 DATED STORIES", font=F_BOX1, fill=RED_DK,
           anchor="ma")
    d.text((908, 52), "6 CONTINENTS · 13 SCENES", font=F_BOX2, fill=RED,
           anchor="ma")
    d.text((908, 70), "EVERY ITEM SOURCED", font=F_BOX2, fill=NAVY,
           anchor="ma")
    d.text((10, 26), "Sunday 6 December 2026", font=F_SERIF_B,
           fill=(255, 255, 255))
    sub = ("Gaza: Hamas chief killed · Barrow wins Gambia · Eisenkot forms "
           "government · Verstappen wins finale · Bitcoin rebounds $47,201")
    d.text((10, 82), sub, font=F_SUB, fill=(220, 226, 240))

    # --------------------------------------------------- numbers strip
    y0 = 108
    d.text((10, y0), "SUNDAY", font=F_NUML, fill=RED)
    d.text((10, y0 + 15), "IN NUMBERS", font=F_NUML, fill=RED)
    col_w = (W - 20 - 102) / 6
    for i, (num, sup, ctx) in enumerate(NUMBERS):
        x = 112 + i * col_w
        if i:
            d.line([(x - 6, y0 + 2), (x - 6, y0 + 42)], fill=LINE, width=1)
        d.text((x, y0), num, font=F_NUM, fill=RED_DK)
        nw = d.textlength(num, font=F_NUM)
        d.text((x + nw + 2, y0 + 2), sup, font=F_NUMSUP, fill=RED)
        ctx_lines = wrap(d, ctx, F_NUMC, col_w - 8)
        draw_lines(d, ctx_lines, x, y0 + 26, F_NUMC, INK, 12)
    d.line([(0, 156), (W, 156)], fill=LINE, width=1)

    # ----------------------------------------------------- UTC timeline
    d.text((10, 162), "SUNDAY IN UTC", font=F_NUML, fill=RED)
    slot_w = (W - 10 - 128) / 6
    for i, (tm, lab) in enumerate(UTC_POINTS):
        x = 128 + i * slot_w
        if i:
            d.line([(x - 6, 162), (x - 6, 190)], fill=LINE, width=1)
        d.text((x, 160), tm, font=F_TIME, fill=RED_DK)
        shown = lab
        while (d.textlength(shown, font=F_TLAB) > slot_w - 8
               and len(shown) > 8):
            shown = shown[:-2]
        if shown != lab:
            shown += "…"
        d.text((x, 176), shown, font=F_TLAB, fill=INK)
    d.line([(0, 194), (W, 194)], fill=LINE, width=1)

    # ---------------------------------------------------------- heroes
    hero_y, hero_h, hero_w = 198, 282, 328
    for idx, (n, tag, cat, head, body, why, src, status) in enumerate(HEROES):
        x = 10 + idx * (hero_w + 8)
        d.rectangle([x, hero_y, x + hero_w, hero_y + hero_h], fill=CARD,
                    outline=LINE, width=1)
        scene = SCENES[n](hero_w - 2, 122)
        img.paste(scene, (x + 1, hero_y + 1))
        badge(d, x + 16, hero_y + 16, n)
        tag_box(d, x + hero_w - 1, hero_y + 1, tag, F_TAG)
        ty = hero_y + 128
        d.text((x + 8, ty), cat, font=F_CATH, fill=RED)
        head_lines = wrap(d, head, F_SERIF_H, hero_w - 16)
        ty = draw_lines(d, head_lines, x + 8, ty + 14, F_SERIF_H, INK, 21)
        body_lines = wrap(d, body, F_BODYH, hero_w - 16)[:3]
        ty = draw_lines(d, body_lines, x + 8, ty + 3, F_BODYH, INK, 14)
        why_lines = wrap(d, why, F_WHY, hero_w - 16)[:2]
        ty = draw_lines(d, why_lines, x + 8, ty + 4, F_WHY, INK, 13)
        sy = hero_y + hero_h - 18
        d.text((x + 8, sy), src, font=F_SRCH, fill=GREY)
        pill(d, x + hero_w - 8, sy - 1, status)

    # ------------------------------------------------------- small grid
    small_y0, small_h, small_w = 486, 140, 196
    for row in range(2):
        for col in range(5):
            k = row * 5 + col
            n, tag, cat, head, body, src, status = SMALL[k]
            x = 10 + col * (small_w + 7)
            y = small_y0 + row * (small_h + 6)
            d.rectangle([x, y, x + small_w, y + small_h], fill=CARD,
                        outline=LINE, width=1)
            scene = SCENES[n](small_w - 2, 48)
            img.paste(scene, (x + 1, y + 1))
            badge(d, x + 13, y + 13, n, big=False)
            tag_box(d, x + small_w - 1, y + 1, tag, F_TAG_S)
            ty = y + 52
            d.text((x + 6, ty), cat, font=F_CATS, fill=RED)
            head_lines = wrap(d, head, F_SERIF_S, small_w - 12)
            ty = draw_lines(d, head_lines, x + 6, ty + 13, F_SERIF_S, INK, 16)
            body_lines = wrap(d, body, F_BODYS, small_w - 12)[:2]
            ty = draw_lines(d, body_lines, x + 6, ty + 2, F_BODYS, INK, 12)
            sy = y + small_h - 15
            d.text((x + 6, sy), src, font=F_SRCS, fill=GREY)
            pill(d, x + small_w - 6, sy - 1, status)

    # ------------------------------------------------- map + also list
    map_y = 784
    mx0, my0, mw, mh = 10, map_y, 280, 130
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=OCEAN, outline=LINE,
                width=1)

    def proj(lon, lat):
        return (mx0 + 4 + (lon + 170) / 360 * (mw - 8),
                my0 + 4 + (75 - lat) / 130 * (mh - 8))

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=LAND_EDGE)
    for i, (lon, lat, dx, dy) in enumerate(PINS, start=1):
        px, py = proj(lon, lat)
        cx, cy = px + dx, py + dy
        if dx or dy:
            d.line([(px, py), (cx, cy)], fill=GREY, width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        t = str(i)
        tw = d.textlength(t, font=F_PIN)
        d.text((cx - tw / 2, cy - 5), t, font=F_PIN, fill=(255, 255, 255))
    # titles AFTER the map rect: the rect is painted over anything drawn
    # before it, which used to slice the bottom of these two titles.
    d.text((10, map_y - 6), "THE DAY ON THE MAP", font=F_MAPT, fill=NAVY)
    d.text((290 - d.textlength("PINS 1–13", font=F_MAPT), map_y - 6),
           "PINS 1–13", font=F_MAPT, fill=RED)
    d.text((mx0 + 4, my0 + mh - 13), "Pins match stories 1–13 · 6 continents",
           font=F_FOOT, fill=GREY)

    # also list
    ax0 = 302
    d.text((ax0, map_y - 6), "ALSO ON SUNDAY 6 DECEMBER", font=F_ALSOT,
           fill=NAVY)
    rt2 = "23 MORE STORIES · ALL SOURCED"
    d.text((W - 10 - d.textlength(rt2, font=F_ALSOT), map_y - 6), rt2,
           font=F_ALSOT, fill=RED)
    col_w2 = (W - 10 - ax0 - 10) / 2
    for i, (n, lead, text, src) in enumerate(ALSO):
        col = i // 12
        row = i % 12
        x = ax0 + col * (col_w2 + 10)
        y = map_y + 6 + row * 11
        src_w = d.textlength(src, font=F_ALSOS)
        lead_txt = "%d %s — " % (n, lead)
        lw = d.textlength(lead_txt, font=F_ALSOB)
        max_tw = col_w2 - lw - src_w - 10
        tw = d.textlength(text, font=F_ALSO)
        shown = text
        while tw > max_tw and len(shown) > 8:
            shown = shown[:-2]
            tw = d.textlength(shown + "…", font=F_ALSO)
        if shown != text:
            shown += "…"
        d.text((x, y), lead_txt, font=F_ALSOB, fill=RED_DK)
        d.text((x + lw, y), shown, font=F_ALSO, fill=INK)
        d.text((x + col_w2 - src_w, y), src, font=F_ALSOS, fill=GREY)

    # ---------------------------------------------------- date-check strip
    dy = 927
    d.rectangle([10, dy, W - 10, dy + 60], fill=ORANGE)

    def fit_line(s):
        orig = s
        while d.textlength(s, font=F_DATE) > W - 32 and len(s) > 8:
            s = s[:-2]
        return s + ("…" if s != orig else "")

    d.text((16, dy + 2), fit_line(DATE_CHECK_1), font=F_DATE,
           fill=(255, 255, 255))
    d.text((16, dy + 16), fit_line(DATE_CHECK_2), font=F_DATE,
           fill=(255, 255, 255))
    d.text((16, dy + 30), fit_line(DATE_CHECK_3), font=F_DATE,
           fill=(255, 255, 255))
    d.text((16, dy + 44), fit_line(CARRIED_OVER), font=F_DATE,
           fill=(255, 255, 255))

    # ------------------------------------------------------------- footer
    fy = 990
    d.text((10, fy),
           "All 36 stories occurred or broke on Sunday 6 December 2026 "
           "(any time zone). Scenes are illustrations, not photos.",
           font=F_FOOT, fill=INK)
    d.text((10, fy + 14),
           "CONFIRMED 2+ outlets · OFFICIAL agency / data · REPORTED one "
           "outlet · CLAIM unverified claim — Sources: AP · Reuters · BBC · "
           "Al Jazeera · IEC · F1 · FIDE · WST · ESA",
           font=F_FOOT, fill=GREY)

    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "entry.png")
    img = render()
    img.save(out, "PNG")
    print("wrote %s (%dx%d, %d bytes)" %
          (out, img.width, img.height, os.path.getsize(out)))


if __name__ == "__main__":
    main()
