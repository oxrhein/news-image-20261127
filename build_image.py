#!/usr/bin/env python3
"""Draw the 27 November 2026 world-news front page as a 1024x1024 PNG.

Everything here is drawn from scratch with Pillow: a masthead, a storm
scene for the hero story, a flat world map with twelve labelled pins, a
six-point UTC timeline, and the day's thirty-five other stories in three
columns grouped by region. The render is deterministic: no clock, no
randomness, and fonts are looked up by name with a built-in fallback.
"""

import glob
import hashlib
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 247, 238)
INK = (26, 30, 36)
BODY = (58, 63, 70)
MUTED = (96, 101, 108)
NAVY = (18, 40, 66)
GOLD = (201, 162, 39)
RED = (178, 34, 34)
GREEN = (30, 122, 52)
AMBER = (178, 106, 0)
OCEAN = (205, 223, 233)
LAND = (222, 214, 177)
LAND_EDGE = (140, 132, 114)
SKY_TOP = (22, 40, 58)
SKY_BOT = (70, 101, 126)
RAIN = (159, 184, 204)
WINDOW_LIT = (255, 215, 106)

DAY = "FRIDAY 27 NOVEMBER 2026"
TITLE = "STORM GROUNDS THE 100TH MACY'S PARADE"

HERO_KICK = "TOP STORY — NORTH AMERICA"
HERO_HEAD = "Storm grounds the 100th Macy's parade"
HERO_SUMMARY = (
    "A huge storm lashes the US Northeast on Thanksgiving: the centenary "
    "parade is postponed for the first time ever, 500,000+ homes lose power "
    "and hundreds of flights are cancelled as 80 million people travel."
)
HERO_SURE = "CONFIRMED"

# (region, headline, summary, how-sure) — 35 stories besides the hero.
STORIES = [
    ("NORTH AMERICA", "Wall St reopens for Black Friday half-day",
     "S&P futures +0.7% after Dow erased a 1,100-pt drop.", "CONFIRMED"),
    ("NORTH AMERICA", "US Army blows up 5 tons of unstable explosive",
     "Lead azide stockpile in Iowa detonated; no lead in air.", "CONFIRMED"),
    ("NORTH AMERICA", "Nvidia falls 5% as board opens Huang inquiry",
     "Shares slide again after CEO's sacking and return.", "REPORTED"),
    ("NORTH AMERICA", "Grizzly attack kills mother and daughter in BC",
     "Two women killed in suspected multi-bear attack.", "REPORTED"),
    ("LATIN AMERICA", "Cartagena supermarket siege ends after 17 hours",
     "Hostages freed after failed cash-truck robbery.", "CONFIRMED"),
    ("LATIN AMERICA", "USA can clinch World Cup 2027 spot vs Brazil",
     "FIBA qualifiers tip off tonight; USA in with a win.", "CONFIRMED"),
    ("LATIN AMERICA", "Sea Lion ruling due Sat. on Falklands oil",
     "Tribunal to rule on Argentina's bid to halt drilling.", "CONFIRMED"),
    ("EUROPE", "EU leaders debate 1.6tn euro budget, Ukraine aid",
     "Seven-year budget and Kyiv funding on the table.", "CONFIRMED"),
    ("EUROPE", "Hernandez de Cos picked as next ECB chief",
     "Spain's candidate chosen by European governments.", "CONFIRMED"),
    ("EUROPE", "UK net migration falls to near 30-year low",
     "Excluding the pandemic slump, lowest in decades.", "CONFIRMED"),
    ("EUROPE", "Germany arrests two over synagogue plot",
     "Iraqi suspects held over planned attack.", "CONFIRMED"),
    ("EUROPE", "Five nations buy BAE combat vehicles",
     "Finland announces joint European purchase.", "CONFIRMED"),
    ("MIDDLE EAST", "Two Italians killed in drone attack in Kuwait",
     "Technicians die; Italy blames Iranian drone.", "CONFIRMED"),
    ("MIDDLE EAST", "Saudis intercept two Houthi missiles at Riyadh",
     "Ballistic missiles shot down en route to capital.", "CONFIRMED"),
    ("MIDDLE EAST", "Fresh Israeli strikes hit Gaza; 10 killed",
     "Hamas weighs response as ceasefire strains.", "REPORTED"),
    ("MIDDLE EAST", "Pakistan, Saudi, Turkey open defence talks",
     "Mecca alliance meeting starts in Islamabad.", "CONFIRMED"),
    ("MIDDLE EAST", "Iran oil exports may hit zero by mid-Dec.",
     "US blockade bites as Houthi attacks lift crude.", "REPORTED"),
    ("AFRICA", "Ramaphosa wins bid to overturn impeachment report",
     "South African court backs president.", "CONFIRMED"),
    ("AFRICA", "31 killed in Cairo fuel-tanker highway fire",
     "Crash ignites blaze, charring dozens of vehicles.", "REPORTED"),
    ("AFRICA", "WFP: Sudan food crisis worsens",
     "Aid agency warns of severe shortages as war grinds on.", "CONFIRMED"),
    ("AFRICA", "Ebola fight in Congo hampered by clashes",
     "Workers evacuate as fighting spreads.", "REPORTED"),
    ("ASIA-PACIFIC", "Kim vows more nuclear weapons",
     "North Korea's leader ignores Trump's overture.", "CONFIRMED"),
    ("ASIA-PACIFIC", "Gukesh-Sindarov: marathon draw in Game 3",
     "Longest game of the chess title match so far.", "CONFIRMED"),
    ("ASIA-PACIFIC", "Sooryavanshi, 19, smashes 204 off 53 balls",
     "Indian teen's record knock vs UAE in Rising Stars.", "CONFIRMED"),
    ("ASIA-PACIFIC", "Bangkok refinery blast injures nine",
     "Bangchak shuts all units after explosion.", "CONFIRMED"),
    ("ASIA-PACIFIC", "India marks Constitution Day",
     "Tata Trusts to fight Chandrasekaran's reappointment.", "CONFIRMED"),
    ("ASIA-PACIFIC", "Japan truancy hits record 359,000",
     "School absenteeism up for a 13th straight year.", "CONFIRMED"),
    ("OCEANIA", "NZ final vote count due today",
     "Coalition's 67-seat majority hangs on 400,000 votes.", "CONFIRMED"),
    ("OCEANIA", "Barrett to captain All Blacks for first time",
     "Geordie Barrett leads NZ vs England on Sunday.", "CONFIRMED"),
    ("OCEANIA", "India-NZ second Test starts in Christchurch",
     "Tourists look to level the series from 11am.", "CONFIRMED"),
    ("MARKETS & TECH", "World stocks rally as tariffs land softly",
     "DAX +1.9%, FTSE +1.5%, Nikkei +0.9%.", "CONFIRMED"),
    ("MARKETS & TECH", "Trump unveils new tariffs; China hits back",
     "Beijing reserves right to 'measures'.", "CONFIRMED"),
    ("MARKETS & TECH", "Reports: Anthropic testing Claude Opus 5.6",
     "Some users see a newer model; company silent.", "REPORTED"),
    ("MARKETS & TECH", "Apple took 57% of US phone shipments in Q3",
     "Only major maker to grow share, report says.", "REPORTED"),
    ("SCIENCE & SPORT", "Sinner to miss Australian Open 2027",
     "World No. 2 out after more knee surgery.", "CONFIRMED"),
]

REGIONS = [
    "NORTH AMERICA", "LATIN AMERICA", "EUROPE", "MIDDLE EAST", "AFRICA",
    "ASIA-PACIFIC", "OCEANIA", "MARKETS & TECH", "SCIENCE & SPORT",
]

REGION_COLORS = {
    "NORTH AMERICA": (31, 78, 121),
    "LATIN AMERICA": (122, 90, 18),
    "EUROPE": (46, 107, 52),
    "MIDDLE EAST": (138, 59, 18),
    "AFRICA": (107, 58, 110),
    "ASIA-PACIFIC": (15, 95, 95),
    "OCEANIA": (49, 83, 122),
    "MARKETS & TECH": (90, 46, 107),
    "SCIENCE & SPORT": (116, 64, 26),
}

# (label, longitude, latitude, label side: "l" left, "r" right, "u" above)
PINS = [
    ("New York", -74, 41, "u"),
    ("Cartagena", -75, 10, "r"),
    ("London", 0, 51, "u"),
    ("Berlin", 13, 52, "r"),
    ("Riyadh", 47, 25, "r"),
    ("Kuwait City", 48, 29, "l"),
    ("Cairo", 31, 30, "u"),
    ("Khartoum", 33, 16, "r"),
    ("Delhi", 77, 29, "r"),
    ("Bangkok", 100, 14, "r"),
    ("Wellington", 175, -41, "l"),
    ("Islamabad", 73, 34, "l"),
]

# (UTC time, what happened)
TIMELINE = [
    ("02:00", "NZ final count"),
    ("03:00", "Bangkok refinery blast"),
    ("07:00", "Europe markets rally"),
    ("11:00", "ECB picks de Cos"),
    ("14:30", "Wall St half-day opens"),
    ("22:40", "FIBA: USA v Brazil"),
]

# Rough continent outlines of my own, as (longitude, latitude) points.
CONTINENTS = [
    [(-168, 65), (-140, 70), (-120, 71), (-100, 68), (-85, 66), (-80, 60),
     (-70, 50), (-65, 44), (-75, 35), (-80, 26), (-85, 20), (-92, 15),
     (-97, 17), (-105, 20), (-112, 27), (-120, 34), (-125, 43),
     (-132, 55), (-150, 58), (-165, 60)],
    [(-79, 9), (-72, 4), (-62, -3), (-52, -5), (-42, -8), (-36, -12),
     (-40, -22), (-48, -28), (-58, -34), (-66, -40), (-70, -52),
     (-73, -42), (-75, -30), (-78, -18), (-80, -8)],
    [(-10, 36), (-8, 43), (-2, 48), (2, 51), (8, 55), (12, 58), (18, 59),
     (24, 61), (28, 65), (32, 68), (28, 70), (20, 70), (14, 66), (10, 62),
     (6, 58), (0, 54), (-4, 49), (-8, 44), (-11, 39)],
    [(-16, 16), (-12, 24), (-6, 30), (2, 33), (10, 33), (20, 32),
     (30, 31), (35, 28), (40, 20), (46, 11), (51, 11), (48, 4),
     (43, -2), (40, -8), (36, -18), (32, -26), (26, -32), (20, -35),
     (16, -30), (13, -22), (10, -12), (8, -4), (4, 4), (-2, 5),
     (-8, 6), (-13, 9)],
    [(32, 68), (40, 68), (48, 70), (58, 71), (68, 72), (78, 72), (88, 74),
     (98, 76), (108, 77), (118, 74), (128, 72), (138, 71), (148, 68),
     (158, 62), (162, 58), (158, 52), (152, 46), (144, 42), (138, 38),
     (132, 34), (127, 36), (122, 32), (118, 26), (112, 20), (108, 14),
     (104, 10), (100, 8), (96, 10), (92, 14), (88, 16), (84, 18),
     (80, 12), (76, 10), (72, 16), (68, 20), (64, 24), (60, 25),
     (56, 26), (52, 28), (48, 30), (44, 32), (40, 36), (36, 38),
     (34, 42), (32, 48), (30, 55), (32, 62)],
    [(114, -22), (120, -16), (128, -13), (136, -12), (142, -11),
     (146, -16), (150, -22), (153, -28), (151, -34), (146, -38),
     (141, -38), (136, -35), (131, -32), (126, -32), (121, -33),
     (116, -34), (113, -26)],
]

MX = 22            # side margin
COL_GAP = 16
COL_W = (W - 2 * MX - 2 * COL_GAP) // 3
STORY_TOP = 454
STORY_BOTTOM = 986
STORY_H = STORY_BOTTOM - STORY_TOP
MAP_BOX = (MX, 240, W - MX, 418)

_FONT_CACHE = {}


def _find_font_file(bold):
    """Find a DejaVu font by file name; never a hard-coded font path."""
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    roots = (
        "/usr/share/fonts",
        "/usr/local/share/fonts",
        os.path.expanduser("~/.local/share/fonts"),
        os.path.expanduser("~/.fonts"),
    )
    for root in roots:
        hits = sorted(glob.glob(os.path.join(root, "**", name), recursive=True))
        if hits:
            return hits[0]
    return None


def font(size, bold=False):
    key = (size, bold)
    if key not in _FONT_CACHE:
        path = _find_font_file(bold)
        if path:
            try:
                _FONT_CACHE[key] = ImageFont.truetype(path, size)
            except OSError:
                _FONT_CACHE[key] = ImageFont.load_default()
        else:
            _FONT_CACHE[key] = ImageFont.load_default()
    return _FONT_CACHE[key]


def wrap(d, text, fnt, max_w):
    """Greedy word wrap measured in pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def by_region():
    grouped = {name: [] for name in REGIONS}
    for region, head, summ, sure in STORIES:
        grouped[region].append((head, summ, sure))
    return grouped


def column_specs():
    """Three columns of region groups; Asia-Pacific splits across two."""
    g = by_region()
    apac = g["ASIA-PACIFIC"]
    return [
        [("NORTH AMERICA", g["NORTH AMERICA"]),
         ("LATIN AMERICA", g["LATIN AMERICA"]),
         ("EUROPE", g["EUROPE"])],
        [("MIDDLE EAST", g["MIDDLE EAST"]),
         ("AFRICA", g["AFRICA"]),
         ("ASIA-PACIFIC", apac[:3])],
        [("ASIA-PACIFIC (CONT.)", apac[3:]),
         ("OCEANIA", g["OCEANIA"]),
         ("MARKETS & TECH", g["MARKETS & TECH"]),
         ("SCIENCE & SPORT", g["SCIENCE & SPORT"])],
    ]


def layout_column(d, col, hf, sf, tf, h_size, s_size):
    """Lay out one column; returns (draw ops, height used)."""
    ops = []
    y = STORY_TOP
    for header, stories in col:
        ops.append(("header", header, y))
        y += 16
        for head, summ, sure in stories:
            hl = wrap(d, head, hf, COL_W)
            sl = wrap(d, summ, sf, COL_W)
            tag = "· " + sure
            fits = d.textlength(sl[-1] + "  " + tag, font=tf) <= COL_W
            ops.append(("story", hl, sl, tag, fits, y))
            y += len(hl) * (h_size + 2) + len(sl) * (s_size + 2)
            if not fits:
                y += 11
            y += 5
    return ops, y - STORY_TOP


def pick_sizes(d):
    """Largest headline/summary sizes whose columns all fit the band."""
    for h_size, s_size in ((12, 10), (11, 9), (10, 9), (10, 8)):
        hf, sf, tf = font(h_size, True), font(s_size), font(9, True)
        if all(layout_column(d, col, hf, sf, tf, h_size, s_size)[1] <= STORY_H
               for col in column_specs()):
            return h_size, s_size
    return 10, 8


def draw_masthead(d):
    d.rectangle([0, 0, W, 46], fill=NAVY)
    d.text((MX, 11), "THE WORLD IN ONE DAY", font=font(21, True), fill=PAPER)
    date_f, sub_f = font(13, True), font(10, True)
    dw = d.textlength(DAY, font=date_f)
    d.text((W - MX - dw, 7), DAY, font=date_f, fill=PAPER)
    sub = "36 DATED STORIES  |  9 REGIONS"
    sw = d.textlength(sub, font=sub_f)
    d.text((W - MX - sw, 25), sub, font=sub_f, fill=GOLD)
    d.rectangle([0, 46, W, 48], fill=GOLD)


def draw_hero_scene(d, img):
    x0, y0, x1, y1 = MX, 48, 500, 238
    w, h = x1 - x0, y1 - y0
    # Storm sky: dark slate gradient in bands.
    for i in range(24):
        t = i / 23
        col = tuple(int(SKY_TOP[c] + (SKY_BOT[c] - SKY_TOP[c]) * t)
                    for c in range(3))
        d.rectangle([x0, y0 + i * h // 24, x1, y0 + (i + 1) * h // 24],
                    fill=col)
    # Low clouds.
    for cx, cy, cw, ch in ((30, 10, 150, 24), (260, 6, 170, 24),
                           (150, 22, 130, 18)):
        d.ellipse([x0 + cx, y0 + cy, x0 + cx + cw, y0 + cy + ch],
                  fill=(15, 30, 45))
    # One lightning bolt.
    bolt = [(x0 + 330, y0 + 30), (x0 + 318, y0 + 70), (x0 + 330, y0 + 70),
            (x0 + 314, y0 + 112), (x0 + 338, y0 + 66), (x0 + 326, y0 + 66),
            (x0 + 342, y0 + 30)]
    d.polygon(bolt, fill=(255, 214, 90))
    # Slanted rain, placed by a fixed arithmetic pattern (no randomness).
    for i in range(80):
        rx = x0 + 8 + (i * 53) % (w - 16)
        ry = y0 + 6 + (i * 37) % (h - 40)
        d.line([(rx, ry), (rx - 7, ry + 15)], fill=RAIN, width=1)
    # City skyline with a few lit windows.
    buildings = [(0, 52, 64), (56, 38, 88), (98, 44, 58), (146, 30, 96),
                 (180, 58, 70), (242, 36, 104), (282, 48, 62),
                 (334, 34, 90), (372, 54, 74), (430, 44, 58)]
    for dx, bw, bh in buildings:
        top = y1 - bh
        d.rectangle([x0 + dx, top, x0 + dx + bw, y1], fill=(11, 21, 32))
        for r in range(bh // 13):
            for c in range(bw // 11):
                if (c * 7 + r * 3 + bh) % 4 == 0:
                    wx, wy = x0 + dx + 5 + c * 11, top + 6 + r * 13
                    d.rectangle([wx, wy, wx + 5, wy + 7], fill=WINDOW_LIT)
    # A parade balloon, drawn on its own layer, tilted as it falls.
    layer = Image.new("RGBA", (220, 140), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([8, 8, 212, 108], fill=(192, 57, 43))
    ld.ellipse([8, 8, 212, 108], outline=(120, 30, 24), width=3)
    ld.line([(60, 18), (60, 98)], fill=(232, 178, 58), width=6)
    ld.line([(160, 18), (160, 98)], fill=(232, 178, 58), width=6)
    # Gold "100" roundel marking the centenary parade.
    ld.ellipse([84, 32, 136, 84], fill=(232, 178, 58),
               outline=(120, 30, 24), width=2)
    num_f = font(20, True)
    num = "100"
    ld.text((110 - ld.textlength(num, font=num_f) / 2, 44), num,
            font=num_f, fill=(120, 30, 24))
    ld.line([(80, 100), (96, 128)], fill=(60, 40, 20), width=2)
    ld.line([(140, 100), (124, 128)], fill=(60, 40, 20), width=2)
    ld.rectangle([92, 122, 128, 138], fill=(96, 64, 32),
                 outline=(60, 40, 20))
    rot = layer.rotate(28, expand=True, resample=Image.BICUBIC)
    img.paste(rot, (x0 + 225, y0 + 52), rot)
    # Motion streaks trailing the balloon.
    for k in range(3):
        d.line([(x0 + 215, y0 + 80 + k * 12), (x0 + 195, y0 + 84 + k * 12)],
               fill=(220, 230, 236), width=2)


def draw_hero_text(d):
    x = 516
    d.text((x, 56), HERO_KICK, font=font(11, True), fill=RED)
    hf = font(25, True)
    y = 76
    for line in wrap(d, HERO_HEAD, hf, 486):
        d.text((x, y), line, font=hf, fill=INK)
        y += 30
    d.line([(x, y + 4), (1002, y + 4)], fill=GOLD, width=2)
    y += 12
    sf = font(12)
    for line in wrap(d, HERO_SUMMARY, sf, 486):
        d.text((x, y), line, font=sf, fill=BODY)
        y += 15
    y += 6
    chip = "HOW SURE: " + HERO_SURE
    cf = font(10, True)
    cw = d.textlength(chip, font=cf)
    d.rounded_rectangle([x, y, x + cw + 18, y + 22], radius=4, fill=GREEN)
    d.text((x + 9, y + 5), chip, font=cf, fill=(255, 255, 255))


def project(lon, lat):
    x0, y0, x1, y1 = MAP_BOX
    return (x0 + (lon + 180.0) / 360.0 * (x1 - x0),
            y0 + (78.0 - lat) / 136.0 * (y1 - y0))


def draw_map(d):
    x0, y0, x1, y1 = MAP_BOX
    d.rectangle([x0, y0, x1, y1], fill=OCEAN)
    for lon in range(-150, 181, 30):
        gx, _ = project(lon, 0)
        d.line([(gx, y0), (gx, y1)], fill=(235, 240, 244), width=1)
    for lat in range(-30, 61, 30):
        _, gy = project(0, lat)
        d.line([(x0, gy), (x1, gy)], fill=(235, 240, 244), width=1)
    for poly in CONTINENTS:
        d.polygon([project(lon, lat) for lon, lat in poly],
                  fill=LAND, outline=LAND_EDGE)
    lf = font(9, True)
    for label, lon, lat, side in PINS:
        px, py = project(lon, lat)
        lw = d.textlength(label, font=lf)
        if side == "r":
            lx, ly = px + 8, py - 4
        elif side == "l":
            lx, ly = px - 8 - lw, py - 4
        else:
            lx, ly = px - lw / 2, py - 17
        d.line([(px, py), (lx + lw / 2, ly + 9)], fill=(90, 100, 110),
               width=1)
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            d.text((lx + ox, ly + oy), label, font=lf, fill=(255, 255, 255))
        d.text((lx, ly), label, font=lf, fill=INK)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED,
                  outline=(255, 255, 255), width=2)
    caption = "THE WORLD AT A GLANCE — 12 PLACES IN THE NEWS"
    d.text((x0 + 6, y1 - 14), caption, font=lf, fill=(70, 84, 96))


def draw_timeline(d):
    y_line = 436
    d.line([(30, y_line), (994, y_line)], fill=(140, 148, 156), width=2)
    tf, lf = font(10, True), font(9)
    for i, (t, label) in enumerate(TIMELINE):
        cx = 30 + (i + 0.5) * (964 / 6)
        tw = d.textlength(t, font=tf)
        d.text((cx - tw / 2, 421), t, font=tf, fill=INK)
        lw = d.textlength(label, font=lf)
        d.text((cx - lw / 2, 441), label, font=lf, fill=MUTED)
        d.ellipse([cx - 4, y_line - 4, cx + 4, y_line + 4], fill=RED,
                  outline=(255, 255, 255), width=1)


def draw_stories(d, h_size, s_size):
    hf, sf, tf = font(h_size, True), font(s_size), font(9, True)
    for ci, col in enumerate(column_specs()):
        x = MX + ci * (COL_W + COL_GAP)
        ops, _ = layout_column(d, col, hf, sf, tf, h_size, s_size)
        for op in ops:
            if op[0] == "header":
                _, text, y = op
                region = text.replace(" (CONT.)", "")
                colr = REGION_COLORS.get(region, INK)
                d.text((x, y), text, font=font(11, True), fill=colr)
                d.line([(x, y + 13), (x + COL_W, y + 13)], fill=colr, width=1)
            else:
                _, hl, sl, tag, fits, y = op
                yy = y
                for line in hl:
                    d.text((x, yy), line, font=hf, fill=INK)
                    yy += h_size + 2
                for li, line in enumerate(sl):
                    d.text((x, yy), line, font=sf, fill=BODY)
                    if li == len(sl) - 1 and fits:
                        tw = d.textlength(line, font=sf)
                        colr = GREEN if tag.endswith("CONFIRMED") else AMBER
                        d.text((x + tw + 4, yy), tag, font=tf, fill=colr)
                    yy += s_size + 2
                if not fits:
                    colr = GREEN if tag.endswith("CONFIRMED") else AMBER
                    d.text((x, yy), tag, font=tf, fill=colr)


def draw_footer(d):
    d.rectangle([0, 988, W, H], fill=NAVY)
    f = font(10, True)
    line = ("DATE CHECK — every story on this page is dated Friday 27 "
            "November 2026   •   36 stories   •   9 regions   •   "
            "12 map pins   •   6-point UTC timeline")
    lw = d.textlength(line, font=f)
    d.text(((W - lw) / 2, 1002), line, font=f, fill=PAPER)


def render(out_path):
    assert len(STORIES) == 35, len(STORIES)
    assert len(REGIONS) == 9, len(REGIONS)
    assert len(PINS) == 12, len(PINS)
    assert len(TIMELINE) == 6, len(TIMELINE)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_hero_scene(d, img)
    draw_hero_text(d)
    draw_map(d)
    draw_timeline(d)
    h_size, s_size = pick_sizes(d)
    draw_stories(d, h_size, s_size)
    draw_footer(d)
    img.save(out_path, format="PNG")
    raw = Path(out_path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    return (f"{out_path}: {len(raw)} bytes, sha256 {digest}, "
            f"{W}x{H}, headline {h_size}px / summary {s_size}px, "
            f"{len(STORIES) + 1} stories, {len(REGIONS)} regions, "
            f"{len(PINS)} pins, {len(TIMELINE)} timeline points")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "image.png"
    print(render(out))


if __name__ == "__main__":
    main()
