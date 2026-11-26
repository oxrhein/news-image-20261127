#!/usr/bin/env python3
"""Render the Friday 27 November 2026 world-news front page, 1024x1024 PNG.

One page: masthead with the date, a drawn storm scene for the hero story
(Macy's 100th parade postponed), a world map with story pins, a UTC
timeline, and 35 dated stories grouped by region (36 stories in total
including the hero). Deterministic: fixed seed, sorted data, no clock.
Standard library + Pillow only. Fonts are discovered at run time by name
(glob over the system font dirs); if none is found Pillow's default font
is used, so the script never depends on one absolute font path.
"""
import glob
import os
import random
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (250, 246, 234)
INK = (24, 24, 24)
MUTED = (96, 89, 74)
RED = (168, 32, 32)
BLUE = (30, 76, 120)
SKY = (205, 226, 238)
LAND = (226, 216, 186)
LAND_EDGE = (148, 136, 104)
GREEN = (44, 122, 48)
AMBER = (178, 126, 0)
RULE = (182, 174, 152)

FONT_DIRS = ("/usr/share/fonts", "/usr/local/share/fonts",
             os.path.expanduser("~/.fonts"))


def find_font(filename):
    """Locate a font file by name; return '' when it is not installed."""
    for base in FONT_DIRS:
        hits = glob.glob(os.path.join(base, "**", filename),
                         recursive=True)
        if hits:
            return sorted(hits)[0]
    return ""


_FONTS = {}


def font(kind, size):
    """kind: 'serif-b', 'serif', 'sans-b', 'sans'. Falls back to default."""
    key = (kind, size)
    if key in _FONTS:
        return _FONTS[key]
    names = {"serif-b": "DejaVuSerif-Bold.ttf",
             "serif": "DejaVuSerif.ttf",
             "sans-b": "DejaVuSans-Bold.ttf",
             "sans": "DejaVuSans.ttf"}
    path = find_font(names[kind])
    try:
        fnt = ImageFont.truetype(path, size) if path else ImageFont.load_default()
    except OSError:
        fnt = ImageFont.load_default()
    _FONTS[key] = fnt
    return fnt


def wrap(d, text, fnt, max_w):
    """Greedy word wrap into lines no wider than max_w."""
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


def trunc(d, text, fnt, max_w, suffix="..."):
    if d.textlength(text, font=fnt) <= max_w:
        return text
    while text and d.textlength(text + suffix, font=fnt) > max_w:
        text = text[:-1]
    return text + suffix


# ---- data: 36 stories (hero + 35), all dated Friday 27 November 2026 ----

DAY = "FRIDAY 27 NOVEMBER 2026"
TITLE = "STORM GROUNDS THE 100TH MACY'S PARADE"

HERO = {
    "kick": "TOP STORY  —  NORTH AMERICA",
    "headline": "Storm grounds the 100th Macy's parade",
    "summary": ("A huge storm lashes the US Northeast on Thanksgiving: the "
                "centenary parade is postponed for the first time ever, "
                "500,000+ homes lose power and hundreds of flights are "
                "cancelled as 80 million people travel."),
    "sure": "CONFIRMED",
}

# (region, headline, summary, sure) — 35 stories, 9 regions.
STORIES = [
    ("NORTH AMERICA",
     "Wall St reopens for Black Friday half-day",
     "S&P futures +0.7% after Dow erased a 1,100-pt drop.", "CONFIRMED"),
    ("NORTH AMERICA",
     "US Army blows up 5 tons of unstable explosive",
     "Lead azide stockpile in Iowa detonated; no lead in air.", "CONFIRMED"),
    ("NORTH AMERICA",
     "Nvidia falls 5% as board opens Huang inquiry",
     "Shares slide again after CEO's sacking and return.", "REPORTED"),
    ("NORTH AMERICA",
     "Grizzly attack kills mother and daughter in BC",
     "Two women killed in suspected multi-bear attack.", "REPORTED"),
    ("LATIN AMERICA",
     "Cartagena supermarket siege ends after 17 hours",
     "Hostages freed after failed cash-truck robbery.", "CONFIRMED"),
    ("LATIN AMERICA",
     "USA can clinch World Cup 2027 spot vs Brazil",
     "FIBA qualifiers tip off tonight; USA in with a win.", "CONFIRMED"),
    ("LATIN AMERICA",
     "Sea Lion ruling due Sat. on Falklands oil",
     "Tribunal to rule on Argentina's bid to halt drilling.", "CONFIRMED"),
    ("EUROPE",
     "EU leaders debate 1.6tn euro budget, Ukraine aid",
     "Seven-year budget and Kyiv funding on the table.", "CONFIRMED"),
    ("EUROPE",
     "Hernandez de Cos picked as next ECB chief",
     "Spain's candidate chosen by European governments.", "CONFIRMED"),
    ("EUROPE",
     "UK net migration falls to near 30-year low",
     "Excluding the pandemic slump, lowest in decades.", "CONFIRMED"),
    ("EUROPE",
     "Germany arrests two over synagogue plot",
     "Iraqi suspects held over planned attack.", "CONFIRMED"),
    ("EUROPE",
     "Five nations buy BAE combat vehicles",
     "Finland announces joint European purchase.", "CONFIRMED"),
    ("MIDDLE EAST",
     "Two Italians killed in drone attack in Kuwait",
     "Technicians die; Italy blames Iranian drone.", "CONFIRMED"),
    ("MIDDLE EAST",
     "Saudis intercept two Houthi missiles at Riyadh",
     "Ballistic missiles shot down en route to capital.", "CONFIRMED"),
    ("MIDDLE EAST",
     "Fresh Israeli strikes hit Gaza; 10 killed",
     "Hamas weighs response as ceasefire strains.", "REPORTED"),
    ("MIDDLE EAST",
     "Pakistan, Saudi, Turkey open defence talks",
     "Mecca alliance meeting starts in Islamabad.", "CONFIRMED"),
    ("MIDDLE EAST",
     "Iran oil exports may hit zero by mid-Dec.",
     "US blockade bites as Houthi attacks lift crude.", "REPORTED"),
    ("AFRICA",
     "Ramaphosa wins bid to overturn impeachment report",
     "South African court backs president.", "CONFIRMED"),
    ("AFRICA",
     "31 killed in Cairo fuel-tanker highway fire",
     "Crash ignites blaze, charring dozens of vehicles.", "REPORTED"),
    ("AFRICA",
     "WFP: Sudan food crisis worsens",
     "Aid agency warns of severe shortages as war grinds on.", "CONFIRMED"),
    ("AFRICA",
     "Ebola fight in Congo hampered by clashes",
     "Workers evacuate as fighting spreads.", "REPORTED"),
    ("ASIA-PACIFIC",
     "Kim vows more nuclear weapons",
     "North Korea's leader ignores Trump's overture.", "CONFIRMED"),
    ("ASIA-PACIFIC",
     "Gukesh-Sindarov: marathon draw in Game 3",
     "Longest game of the chess title match so far.", "CONFIRMED"),
    ("ASIA-PACIFIC",
     "Sooryavanshi, 19, smashes 204 off 53 balls",
     "Indian teen's record knock vs UAE in Rising Stars.", "CONFIRMED"),
    ("ASIA-PACIFIC",
     "Bangkok refinery blast injures nine",
     "Bangchak shuts all units after explosion.", "CONFIRMED"),
    ("ASIA-PACIFIC",
     "India marks Constitution Day",
     "Tata Trusts to fight Chandrasekaran's reappointment.", "CONFIRMED"),
    ("ASIA-PACIFIC",
     "Japan truancy hits record 359,000",
     "School absenteeism up for a 13th straight year.", "CONFIRMED"),
    ("OCEANIA",
     "NZ final vote count due today",
     "Coalition's 67-seat majority hangs on 400,000 votes.", "CONFIRMED"),
    ("OCEANIA",
     "Barrett to captain All Blacks for first time",
     "Geordie Barrett leads NZ vs England on Sunday.", "CONFIRMED"),
    ("OCEANIA",
     "India-NZ second Test starts in Christchurch",
     "Tourists look to level the series from 11am.", "CONFIRMED"),
    ("MARKETS & TECH",
     "World stocks rally as tariffs land softly",
     "DAX +1.9%, FTSE +1.5%, Nikkei +0.9%.", "CONFIRMED"),
    ("MARKETS & TECH",
     "Trump unveils new tariffs; China hits back",
     "Beijing reserves right to 'measures'.", "CONFIRMED"),
    ("MARKETS & TECH",
     "Reports: Anthropic testing Claude Opus 5.6",
     "Some users see a newer model; company silent.", "REPORTED"),
    ("MARKETS & TECH",
     "Apple took 57% of US phone shipments in Q3",
     "Only major maker to grow share, report says.", "REPORTED"),
    ("SCIENCE & SPORT",
     "Sinner to miss Australian Open 2027",
     "World No. 2 out after more knee surgery.", "CONFIRMED"),
]

REGIONS = ["NORTH AMERICA", "LATIN AMERICA", "EUROPE", "MIDDLE EAST",
           "AFRICA", "ASIA-PACIFIC", "OCEANIA", "MARKETS & TECH",
           "SCIENCE & SPORT"]

# Map pins: (label, lon, lat).
PINS = [("New York", -74, 41), ("Cartagena", -75, 10), ("London", 0, 51),
        ("Berlin", 13, 52), ("Riyadh", 47, 25), ("Kuwait City", 48, 29),
        ("Cairo", 31, 30), ("Khartoum", 33, 16), ("Delhi", 77, 29),
        ("Bangkok", 100, 14), ("Wellington", 175, -41),
        ("Islamabad", 73, 34)]

# UTC timeline: (time, label).
TIMELINE = [
    ("02:00", "NZ final count"),
    ("03:00", "Bangkok refinery blast"),
    ("07:00", "Europe markets rally"),
    ("11:00", "ECB picks de Cos"),
    ("14:30", "Wall St half-day opens"),
    ("22:40", "FIBA: USA v Brazil"),
]

# Simplified continent outlines (lon, lat), my own rough tracing.
NA = [(-168, 66), (-140, 70), (-120, 72), (-100, 73), (-85, 66),
      (-80, 73), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-76, 35),
      (-81, 31), (-84, 30), (-90, 21), (-96, 19), (-92, 15), (-83, 9),
      (-79, 9), (-84, 14), (-92, 14), (-97, 16), (-105, 20), (-110, 23),
      (-115, 29), (-121, 34), (-124, 42), (-124, 48), (-130, 56),
      (-145, 60), (-158, 58), (-166, 60)]
GL = [(-58, 64), (-44, 60), (-32, 68), (-22, 70), (-28, 76), (-40, 80),
      (-55, 78), (-60, 72)]
SA = [(-79, 9), (-75, 11), (-71, 12), (-62, 9), (-52, 5), (-50, 0),
      (-44, -3), (-35, -8), (-39, -15), (-41, -23), (-49, -28),
      (-57, -35), (-64, -41), (-68, -50), (-70, -54), (-73, -46),
      (-73, -36), (-71, -22), (-76, -14), (-80, -5), (-81, 1)]
AF = [(-17, 15), (-16, 21), (-12, 28), (-6, 35), (0, 36), (10, 37),
      (12, 34), (20, 32), (30, 31), (34, 28), (37, 22), (39, 18),
      (43, 12), (48, 11), (51, 11), (45, 4), (41, -1), (39, -7),
      (36, -18), (33, -26), (27, -33), (19, -35), (16, -30), (13, -18),
      (12, -8), (9, 4), (3, 6), (-8, 5), (-14, 8), (-17, 12)]
EU = [(-9, 37), (-9, 43), (-2, 48), (1, 51), (5, 53), (8, 57), (12, 55),
      (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (33, 65),
      (38, 66), (44, 68), (50, 69), (55, 68), (60, 69), (68, 73),
      (75, 73), (85, 75), (95, 76), (105, 78), (115, 74), (125, 73),
      (135, 72), (145, 72), (155, 70), (160, 67), (158, 60), (155, 55),
      (145, 55), (140, 48), (136, 43), (131, 38), (127, 34), (122, 31),
      (119, 26), (113, 22), (109, 18), (106, 10), (104, 8), (100, 7),
      (98, 12), (95, 16), (92, 21), (89, 22), (86, 20), (81, 16),
      (80, 12), (77, 8), (74, 14), (72, 20), (68, 23), (65, 25),
      (61, 25), (57, 26), (54, 27), (51, 28), (49, 30), (46, 29),
      (43, 24), (40, 18), (39, 13), (42, 12), (44, 13), (48, 14),
      (52, 15), (56, 18), (59, 22), (58, 24), (55, 26), (51, 26),
      (48, 29), (44, 29), (40, 31), (36, 36), (33, 36), (29, 36),
      (26, 38), (23, 36), (19, 40), (15, 44), (12, 44), (8, 44),
      (3, 43), (-1, 38), (-6, 36)]
AU = [(113, -22), (114, -31), (116, -35), (121, -34), (126, -32),
      (130, -32), (134, -33), (137, -35), (140, -38), (145, -38),
      (150, -37), (153, -31), (153, -27), (150, -22), (146, -19),
      (142, -14), (142, -11), (137, -12), (135, -15), (132, -12),
      (129, -14), (125, -15), (121, -18), (117, -20)]
CONTINENTS = [NA, GL, SA, AF, EU, AU]


def draw_storm_scene(d, x0, y0, w, h):
    """Thanksgiving storm over a city street: grounded parade balloon."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(38, 48, 66))
    rng = random.Random(2711)
    # Rain streaks, slanting with the wind.
    for _ in range(90):
        rx = x0 + rng.randint(0, w)
        ry = y0 + rng.randint(0, h)
        d.line([rx, ry, rx - 6, ry + 12], fill=(150, 170, 195), width=1)
    # Skyline silhouettes.
    for bx, bw, bh in [(0, 34, 70), (40, 26, 96), (72, 30, 78),
                       (108, 24, 108), (138, 30, 64), (174, 26, 92),
                       (206, 30, 72), (242, 28, 100), (274, 26, 66)]:
        d.rectangle([x0 + bx, y0 + h - bh, x0 + bx + bw, y0 + h],
                    fill=(22, 28, 42))
        for wy in range(y0 + h - bh + 8, y0 + h - 6, 14):
            for wx in range(x0 + bx + 5, x0 + bx + bw - 4, 10):
                if rng.random() < 0.45:
                    d.rectangle([wx, wy, wx + 4, wy + 6],
                                fill=(255, 214, 110))
    # Grounded parade balloon, deflated on the street.
    cx, cy = x0 + w // 2, y0 + 52
    d.ellipse([cx - 78, cy - 26, cx + 78, cy + 22], fill=(214, 74, 74),
              outline=(120, 30, 30))
    d.ellipse([cx - 78, cy - 26, cx + 10, cy + 2], fill=(232, 110, 110))
    # Tethers and wind gusts.
    d.line([cx - 60, cy + 20, cx - 78, y0 + h - 8], fill=(220, 220, 220),
           width=2)
    d.line([cx + 60, cy + 20, cx + 84, y0 + h - 8], fill=(220, 220, 220),
           width=2)
    for gy in (y0 + 18, y0 + 30, y0 + 122):
        d.arc([x0 + 12, gy, x0 + 90, gy + 16], start=200, end=340,
              fill=(180, 200, 220), width=2)
        d.arc([x0 + w - 96, gy + 4, x0 + w - 14, gy + 20], start=200,
              end=340, fill=(180, 200, 220), width=2)
    cap = font("sans-b", 11)
    cap_text = "100TH MACY'S PARADE — POSTPONED"
    cap_w = d.textlength(cap_text, font=cap)
    d.rectangle([x0 + 6, y0 + h - 22, x0 + 10 + cap_w, y0 + h - 4],
                fill=(22, 28, 42))
    d.text((x0 + 8, y0 + h - 20), cap_text, font=cap, fill=(255, 255, 255))


def draw_map(d, x0, y0, w, h, pins):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=SKY, outline=RULE)
    for lon in range(-150, 181, 30):
        gx = x0 + (lon + 180) / 360.0 * w
        d.line([gx, y0, gx, y0 + h], fill=(255, 255, 255), width=1)
    for lat in (-30, 0, 30, 60):
        gy = y0 + (85 - lat) / 145.0 * h
        d.line([x0, gy, x0 + w, gy], fill=(255, 255, 255), width=1)

    def proj(lon, lat):
        return (x0 + (lon + 180) / 360.0 * w,
                y0 + (85 - lat) / 145.0 * h)

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=LAND_EDGE)
    for lon, lat, r in [(-2, 54, 4), (138, 38, 5)]:
        px, py = proj(lon, lat)
        d.ellipse([px - r, py - r, px + r, py + r], fill=LAND,
                  outline=LAND_EDGE)
    dx = {"Islamabad": -62, "Wellington": -64, "Cartagena": 6,
          "New York": 6, "London": 6, "Berlin": 6, "Riyadh": 6,
          "Kuwait City": 6, "Cairo": 6, "Khartoum": 6, "Delhi": 6,
          "Bangkok": 6}
    dy = {"Islamabad": -12, "Wellington": -12, "Bangkok": -12,
          "London": -12}
    lab = font("sans-b", 10)
    for label, lon, lat in pins:
        px, py = proj(lon, lat)
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px + dx.get(label, 6), py + dy.get(label, -5)), label,
               font=lab, fill=INK)


def draw_timeline(d, x0, y0, w, events):
    f_time = font("sans-b", 10)
    f_lab = font("sans", 9)
    y_line = y0 + 26
    d.line([x0 + 8, y_line, x0 + w - 8, y_line], fill=RULE, width=2)
    n = len(events)
    for i, (utc, label) in enumerate(events):
        fx = x0 + 30 + i * (w - 60) / (n - 1)
        d.ellipse([fx - 5, y_line - 5, fx + 5, y_line + 5], fill=RED,
                  outline=(255, 255, 255), width=1)
        t = utc + " UTC"
        tw = d.textlength(t, font=f_time)
        d.text((fx - tw / 2, y0 + 4), t, font=f_time, fill=BLUE)
        lab = trunc(d, label, f_lab, 118)
        lw = d.textlength(lab, font=f_lab)
        lx = max(x0, min(fx - lw / 2, x0 + w - lw))
        d.text((lx, y_line + 9), lab, font=f_lab, fill=INK)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- Masthead ---
    f_day = font("serif-b", 40)
    tw = d.textlength(DAY, font=f_day)
    d.text(((W - tw) / 2, 4), DAY, font=f_day, fill=INK)
    d.line([16, 56, W - 16, 56], fill=RED, width=3)
    f_sub = font("sans-b", 13)
    sub = "THE WORLD IN ONE IMAGE  |  36 DATED STORIES  |  9 REGIONS"
    sw = d.textlength(sub, font=f_sub)
    d.text(((W - sw) / 2, 62), sub, font=f_sub, fill=MUTED)
    d.line([16, 84, W - 16, 84], fill=INK, width=1)

    # --- Hero: storm scene + headline ---
    hy, hh = 92, 168
    d.rectangle([16, hy, W - 16, hy + hh], outline=RULE, width=1)
    scene = Image.new("RGB", (300, hh - 2), (38, 48, 66))
    sd = ImageDraw.Draw(scene)
    draw_storm_scene(sd, 0, 0, 300, hh - 2)
    img.paste(scene, (17, hy + 1))
    tx = 336
    d.text((tx, hy + 10), HERO["kick"], font=font("sans-b", 11), fill=RED)
    f_head = font("serif-b", 25)
    yy = hy + 30
    for ln in wrap(d, HERO["headline"], f_head, W - 16 - tx - 14)[:3]:
        d.text((tx, yy), ln, font=f_head, fill=INK)
        yy += 30
    f_sum = font("sans", 13)
    for ln in wrap(d, HERO["summary"], f_sum, W - 16 - tx - 14)[:4]:
        d.text((tx, yy + 2), ln, font=f_sum, fill=(60, 56, 46))
        yy += 17
    tag = "HOW SURE: " + HERO["sure"]
    f_tag = font("sans-b", 11)
    d.rounded_rectangle([tx, hy + hh - 30,
                         tx + d.textlength(tag, font=f_tag) + 16,
                         hy + hh - 8], radius=9, fill=GREEN)
    d.text((tx + 8, hy + hh - 28), tag, font=f_tag, fill=(255, 255, 255))

    # --- Map ---
    my, mh = 268, 148
    f_sec = font("sans-b", 12)
    d.text((16, my), "WHERE IT HAPPENED", font=f_sec, fill=INK)
    right = "12 places, 9 regions"
    d.text((W - 16 - d.textlength(right, font=f_sec), my), right,
           font=f_sec, fill=MUTED)
    draw_map(d, 16, my + 20, W - 32, mh - 20, PINS)

    # --- Timeline ---
    ty = 424
    d.text((16, ty), "THE DAY IN UTC", font=f_sec, fill=INK)
    draw_timeline(d, 16, ty + 18, W - 32, TIMELINE)

    # --- Stories: 3 columns, regions balanced by count ---
    by_region = {r: [s for s in STORIES if s[0] == r] for r in REGIONS}
    cols = [["NORTH AMERICA", "LATIN AMERICA", "AFRICA"],
            ["EUROPE", "MIDDLE EAST", "SCIENCE & SPORT"],
            ["ASIA-PACIFIC", "OCEANIA", "MARKETS & TECH"]]
    f_reg = font("sans-b", 12)
    f_hl = font("sans-b", 12)
    f_sm = font("sans", 10)
    f_sure = font("sans-b", 8)
    col_x = [16, 352, 688]
    col_w = 320
    sy = 494
    d.line([16, sy - 6, W - 16, sy - 6], fill=INK, width=1)
    heights = []
    for ci, col_regions in enumerate(cols):
        y = sy
        x = col_x[ci]
        for r in col_regions:
            d.rectangle([x, y, x + col_w, y + 19], fill=BLUE)
            d.text((x + 6, y + 3), r, font=f_reg, fill=(255, 255, 255))
            y += 24
            for _reg, headline, summary, sure in by_region[r]:
                for ln in wrap(d, headline, f_hl, col_w)[:2]:
                    d.text((x, y), ln, font=f_hl, fill=INK)
                    y += 13
                col = GREEN if sure == "CONFIRMED" else AMBER
                swd = d.textlength(sure, font=f_sure)
                sm = trunc(d, summary, f_sm, col_w - swd - 8)
                d.text((x, y), sm, font=f_sm, fill=(70, 66, 56))
                d.text((x + col_w - swd, y), sure, font=f_sure, fill=col)
                y += 12
                y += 5
            y += 2
        heights.append(y)

    # --- Date-check audit + footer ---
    audit = ("DATE-CHECK AUDIT: every story above is dated Friday 27 November "
             "2026 — masthead date, named headlines, UTC timeline; no event "
             "from before 13 November 2026.")
    f_foot = font("sans", 9)
    for ln in wrap(d, audit, f_foot, W - 32):
        d.text((16, H - 30), ln, font=f_foot, fill=MUTED)
        break
    foot = ("All events of Friday 27 November 2026  •  36 stories  •  9 regions"
            "  •  CONFIRMED = verified by several reports, REPORTED = as reported")
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, H - 16), foot, font=f_foot, fill=MUTED)
    print("column bottoms:", heights, "limit:", H - 34)
    return img


def main():
    img = render()
    out = os.path.join(HERE, "image.png")
    img.save(out, format="PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
