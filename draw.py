#!/usr/bin/env python3
"""NEWS-29 b37 — masthead-bottom angle. Renders entry.png (1024x1024, PIL, build-time).
Deterministic: no randomness, no timestamps, fixed fonts.
Layout: hero Spain wide on top (seat semicircle + seat bar + deck), small map top-right,
cards 2-13 in a 3x4 grid, KPI strip of 6 numbers, ALSO list of 30 briefs in 2 columns,
DATE CHECK red box, MASTHEAD + utility bar at the BOTTOM, HOW SURE footer.
Facts: ~/workspace/makefun/news-29-canon-43.md (43 stories = 13 cards + 30 briefs,
12 regions, header '43 STORIES · 12 REGIONS · 13 DRAWN SCENES').
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- palette ----------
PAPER = (247, 242, 232)      # warm cream paper
INK = (24, 24, 22)
NAVY = (18, 38, 74)          # dark navy bands (hero + masthead + KPI)
NAVY2 = (30, 58, 110)
RED = (185, 28, 28)
RED_DK = (153, 27, 27)
BLUE = (37, 99, 235)
GREEN = (22, 163, 74)
TEAL = (15, 118, 110)
ORANGE = (180, 83, 9)
GREY = (107, 114, 128)
CARD_BG = (255, 255, 255)
CARD_LINE = (203, 196, 182)
SKY = (220, 233, 245)
SEA = (183, 208, 232)
LAND = (233, 221, 190)
LAND_LINE = (176, 158, 118)
WHITE = (255, 255, 255)
CREAM_TXT = (232, 236, 244)
MUTED_LT = (176, 188, 208)

BADGE = {"OFFICIAL": (30, 64, 175), "CONFIRMED": (15, 118, 110),
         "REPORTED": (180, 83, 9), "CLAIM": (185, 28, 28)}

# ---------- fonts ----------
def _load(name, size):
    for p in ("/usr/share/fonts/truetype/liberation/%s" % name,
              "/usr/share/fonts/truetype/dejavu/%s" % name):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default(size)

def f(size, bold=False, serif=False):
    if serif:
        return _load("LiberationSerif-Bold.ttf" if bold else "LiberationSerif-Regular.ttf", size)
    return _load("LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf", size)

def wrap(text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.getlength(t) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def text(d, xy, s, font, fill=INK, anchor="la"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)

def rrect(d, box, fill=None, outline=None, width=1, radius=3):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def chip(d, x, y, s, font, bg, fg=WHITE, pad=5, h=None):
    w = int(font.getlength(s)) + pad * 2
    hh = h if h else int(font.getbbox(s)[3] - font.getbbox(s)[1]) + 7
    rrect(d, [x, y, x + w, y + hh], fill=bg, radius=3)
    d.text((x + pad, y + (hh - (font.getbbox(s)[3] - font.getbbox(s)[1])) // 2 - 1),
           s, font=font, fill=fg)
    return w

# ---------- data (canon 43) ----------
# (num, place, region, category, badge, headline, body, sources, callout)
CARDS = [
    (2, "Strait of Hormuz", "Middle East", "CONFLICT", "CLAIM",
     "Iran's Guards say 3 tankers hit mines in Hormuz",
     "Not verified: US says main lanes are clear. Sun 29 Nov.",
     "Tasnim · Al Jazeera · CENTCOM", "3 TANKERS"),
    (3, "Kyiv", "Eastern Europe", "DIPLOMACY", "CONFIRMED",
     "Zelensky offers a ceasefire on the current front line",
     "\u201cA very careful compromise,\u201d he says. About 08:00 UTC report.",
     "Al Jazeera · Kyiv Post", "CEASEFIRE OFFER"),
    (4, "Inner Mongolia", "Asia-Pacific", "SPACE", "OFFICIAL",
     "Shenzhou-23 lands with Pakistan's first astronaut",
     "189 days in orbit for two of the three crew. 21:21 UTC landing.",
     "Xinhua · CMSA · RTHK", "LANDED 21:21 UTC"),
    (5, "Bern", "Europe", "REFERENDUM", "OFFICIAL",
     "Swiss voters ease limits on arms exports",
     "54.3% yes in the national referendum. 11:00 UTC polls close.",
     "swissinfo · AFP", "54.3% YES"),
    (6, "Jerusalem", "Middle East", "SECURITY", "OFFICIAL",
     "Israel backs pilot deployment of Gaza stabilisation force",
     "Its task: disarm Hamas. Ben-Gvir votes no. Sun 29 Nov.",
     "France 24 · CNBC · Arab News", "PILOT APPROVED"),
    (7, "Kohlu, Pakistan", "South Asia", "ATTACK", "CONFIRMED",
     "Gunmen kill 11 coal miners in Balochistan",
     "11 dead, taken from two trucks, police say. Sun 29 Nov.",
     "Reuters · Dawn · Arab News", "11 MINERS KILLED"),
    (8, "West Kordofan, Sudan", "Africa", "CONFLICT", "REPORTED",
     "Drone strikes kill 14 civilians in Sudan",
     "14 dead: 8 in a car, 6 in a restaurant. Sun 29 Nov.",
     "AFP · Sudan Tribune", "14 KILLED"),
    (9, "Crete, Greece", "Europe", "MIGRATION", "OFFICIAL",
     "Crete sees 2,027 migrant arrivals in one day",
     "2,027 in 24 h, most this year, minister says. Sun 29 Nov.",
     "Kathimerini · AA · Greek Herald", "2,027 ARRIVALS"),
    (10, "Shariatpur, Bangladesh", "South Asia", "UNREST", "CONFIRMED",
     "Lockdown clashes kill 2 in Bangladesh",
     "2 dead as Awami League lockdown begins. Sun 29 Nov.",
     "Dhaka Tribune · TBS · ANI", "2 KILLED"),
    (11, "Bologna, Italy", "Europe", "SPORT", "OFFICIAL",
     "Italy beat Spain to win a 4th straight Davis Cup",
     "Italy 2-1 Spain, their 4th title in a row. About 22:00 UTC title won.",
     "ITF · Tennis Majors", "ITALY 2-1 SPAIN"),
    (12, "Quito, Ecuador", "Latin America", "ELECTION", "CONFIRMED",
     "Ecuador votes early for mayors; Quito mayor Mu\u00f1oz leads",
     "39.9% for Mu\u00f1oz; 79% of tallies counted. 22:00 UTC polls close.",
     "Primicias · Vistazo · Extra", "PARTIAL COUNT"),
    (13, "Cape Canaveral, USA", "North America", "SPACE", "OFFICIAL",
     "SpaceX launches Cygnus XL cargo ship to the ISS",
     "About 11,000 lb of cargo; due at ISS 1 Dec. 15:47 UTC launch.",
     "NASA · SpaceX · Space.com", "LAUNCHED 15:47 UTC"),
]

BRIEFS = [
    (14, "Kyiv", "101 of 140 Russian drones downed", "Air Force", False),
    (15, "Ukraine", "Russian strikes kill at least 3", "AP", False),
    (16, "Moscow", "says it downed 1,017 drones", "MoD", True),
    (17, "Russia", "drones hit a rubber factory", "Kyiv Independent", False),
    (18, "Albania", "second day of street clashes", "Euronews", False),
    (19, "Moldova", "Gagauzia elects a governor", "Moldova 1", False),
    (20, "Vatican", "Pope Leo XIV opens Advent", "Vatican News", False),
    (21, "Football", "Arsenal 2-2 Man City", "Premier League", False),
    (22, "Rugby", "France beat South Africa 40-34", "AP", False),
    (23, "MotoGP", "Fernandez wins in Valencia", "MotoGP", False),
    (24, "Chess", "Sindarov leads Gukesh 3-2 in Geneva", "FIDE", False),
    (25, "Israel", "Netanyahu-Eisenkot talks fail", "Reuters", False),
    (26, "Riyadh", "says it downed 3 missiles", "Coalition", True),
    (27, "Pakistan", "to send troops to Saudi Arabia", "AP", False),
    (28, "Gulf", "US says it hit Iran mine boat", "CENTCOM", True),
    (29, "Iran", "says US drone hit a fishing boat", "Xinhua", True),
    (30, "Jordan", "church attack toll rises to 10", "Petra", False),
    (31, "OPEC+", "puts off 2027 quotas until June", "OPEC", False),
    (32, "Formula 1", "Antonelli wins Qatar Grand Prix", "F1", False),
    (33, "Kazakhstan", "council elections, 58.6% turnout", "CEC", False),
    (34, "Libya", "recalls its ambassador to Ukraine", "AA", False),
    (35, "Algeria", "FLN leads local election results", "ANIE", False),
    (36, "DR Congo", "Ebola deaths pass 6,000", "AFP", False),
    (37, "Karachi", "building collapse toll rises to 16", "Dawn", False),
    (38, "India", "highway crash kills 13 pilgrims", "Police", False),
    (39, "Seoul", "Kim-Xi summit not confirmed", "Korea Times", False),
    (40, "China", "rocket puts 4 satellites in orbit", "Xinhua", False),
    (41, "Cricket", "NZ lead India by 243 runs", "Cricinfo", False),
    (42, "United States", "storms delay over 5,000 flights", "AP", False),
    (43, "Skiing", "Shiffrin's 100th slalom podium", "AP", False),
]

KPI = [("186", "seats, Spain right wins"),
       ("3", "tankers, Hormuz"),
       ("1,246", "drones claimed"),
       ("2,027", "arrivals, Crete"),
       ("54.3%", "Swiss yes vote"),
       ("6,000", "Ebola deaths")]

UTC_ITEMS = [("08:00", "Zelensky ceasefire offer"),
             ("11:00", "Swiss polls shut"),
             ("15:47", "Cygnus launch"),
             ("19:00", "Spain polls shut"),
             ("21:21", "Shenzhou lands"),
             ("22:00", "Italy win Davis Cup / Ecuador polls shut")]

PILLS = [("Europe", 11), ("Middle East", 9), ("Eastern Europe", 5),
         ("South Asia", 4), ("Africa", 4), ("North America", 3),
         ("East Asia", 2), ("Asia-Pacific", 1), ("Latin America", 1),
         ("Central Asia", 1), ("Global", 1), ("Oceania", 1)]

MAP_PINS = [(1, "Madrid", 142, 34), (2, "Hormuz", 212, 28), (3, "Kyiv", 188, 12),
            (4, "Inner Mongolia", 258, 18), (5, "Bern", 158, 18),
            (6, "Jerusalem", 200, 40), (7, "Kohlu", 226, 34),
            (8, "West Kordofan", 180, 52), (9, "Crete", 172, 42),
            (10, "Shariatpur", 242, 40), (11, "Bologna", 168, 30),
            (12, "Quito", 84, 56), (13, "Cape Canaveral", 80, 28)]

# ---------- mini scenes (each card gets a real drawn scene) ----------
def scene_sky(d, x, y, w, h, top, bot):
    for i in range(h):
        r = top[0] + (bot[0] - top[0]) * i // h
        g = top[1] + (bot[1] - top[1]) * i // h
        b = top[2] + (bot[2] - top[2]) * i // h
        d.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))

def scene_tanker(d, x, y, w, h):
    # three tankers on a darker sea; mines sit IN the water, not in the sky
    scene_sky(d, x, y, w, h, (214, 231, 244), (158, 190, 220))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(38, 84, 134))
    for hx, hw in ((x + 12, 62), (x + 108, 62), (x + 204, 62)):
        d.rectangle([hx, y + h - 15, hx + hw, y + h - 8], fill=(30, 41, 59))
        d.rectangle([hx + hw - 16, y + h - 21, hx + hw - 2, y + h - 15], fill=(226, 232, 240))
        d.rectangle([hx + 6, y + h - 19, hx + 14, y + h - 15], fill=(148, 163, 184))
        d.line([(hx + 2, y + h - 8), (hx + hw + 8, y + h - 8)], fill=(147, 197, 253), width=1)
    # mines: dark spiked dots half-submerged at the waterline
    for mx, my in ((x + 84, y + h - 10), (x + 176, y + h - 9), (x + 268, y + h - 10)):
        d.ellipse([mx - 3, my - 3, mx + 3, my + 3], fill=(15, 23, 42))
        d.line([(mx - 5, my), (mx + 5, my)], fill=(15, 23, 42), width=1)
        d.line([(mx, my - 5), (mx, my + 5)], fill=(15, 23, 42), width=1)

def scene_dove(d, x, y, w, h):
    scene_sky(d, x, y, w, h, (191, 219, 254), (254, 249, 195))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(34, 197, 94))
    cx, cy = x + w // 2, y + h // 2 - 1
    d.ellipse([cx - 26, cy - 8, cx + 26, cy + 6], fill=WHITE)
    d.ellipse([cx + 16, cy - 14, cx + 30, cy - 2], fill=WHITE)
    d.polygon([(cx - 26, cy - 2), (cx - 44, cy - 10), (cx - 44, cy + 4)], fill=WHITE)
    d.polygon([(cx - 6, cy - 8), (cx + 8, cy - 14), (cx + 14, cy - 8)], fill=(226, 232, 240))
    d.ellipse([cx + 24, cy - 12, cx + 27, cy - 9], fill=INK)

def scene_space(d, x, y, w, h, capsule=True):
    scene_sky(d, x, y, w, h, (15, 23, 42), (30, 58, 95))
    for sx, sy in ((x + 20, y + 4), (x + 90, y + 8), (x + 170, y + 3), (x + 250, y + 6),
                   (x + 300, y + 10), (x + 130, y + 12), (x + 210, y + 2)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    cx = x + w // 2
    if capsule:
        d.pieslice([cx - 34, y - 6, cx + 34, y + 26], 180, 360, fill=(249, 115, 22))
        d.pieslice([cx - 34, y - 6, cx + 34, y + 26], 180, 360, outline=(255, 255, 255), width=1)
        d.line([(cx - 30, y + 10), (cx - 12, y + h - 8)], fill=(226, 232, 240), width=1)
        d.line([(cx + 30, y + 10), (cx + 12, y + h - 8)], fill=(226, 232, 240), width=1)
        d.line([(cx, y + 8), (cx, y + h - 8)], fill=(226, 232, 240), width=1)
        d.rounded_rectangle([cx - 13, y + h - 9, cx + 13, y + h - 1], radius=3, fill=(203, 213, 225))
    else:
        d.polygon([(cx, y + 1), (cx - 5, y + 9), (cx + 5, y + 9)], fill=(226, 232, 240))
        d.rectangle([cx - 4, y + 8, cx + 4, y + h - 5], fill=WHITE)
        d.polygon([(cx - 4, y + h - 5), (cx - 9, y + h - 1), (cx - 4, y + h - 3)], fill=(249, 115, 22))
        d.polygon([(cx + 4, y + h - 5), (cx + 9, y + h - 1), (cx + 4, y + h - 3)], fill=(249, 115, 22))
        d.polygon([(cx - 3, y + h - 5), (cx + 3, y + h - 5), (cx, y + h - 1)], fill=(245, 158, 11))

def scene_swiss(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 38, 38))
    cx, cy = x + w // 2, y + h // 2
    d.rectangle([cx - 7, y + 3, cx + 7, y + h - 3], fill=WHITE)
    d.rectangle([cx - 20, cy - 7, cx + 20, cy + 7], fill=WHITE)
    # small ballot box with a green tick (referendum), bottom-left — the
    # top-right callout chip paints over anything at bottom-right
    bx0, by0 = x + 28, y + h - 12
    d.rectangle([bx0, by0, bx0 + 34, by0 + 10], fill=(255, 255, 255), outline=(30, 41, 59))
    d.rectangle([bx0 + 4, by0 - 3, bx0 + 30, by0], fill=(30, 41, 59))
    d.line([(bx0 + 12, by0 + 5), (bx0 + 16, by0 + 8)], fill=(22, 163, 74), width=2)
    d.line([(bx0 + 16, by0 + 8), (bx0 + 24, by0 + 1)], fill=(22, 163, 74), width=2)

def scene_dome(d, x, y, w, h):
    scene_sky(d, x, y, w, h, (253, 230, 138), (232, 196, 138))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(180, 140, 90))
    cx = x + w // 2
    d.rectangle([cx - 40, y + 10, cx + 40, y + h - 6], fill=(240, 220, 180))
    # dome fully inside the scene (top at y+2, never clipped) with a gold outline
    d.pieslice([cx - 26, y + 2, cx + 26, y + 24], 180, 360, fill=(212, 175, 55))
    d.arc([cx - 26, y + 2, cx + 26, y + 24], 180, 360, fill=(180, 140, 40), width=1)
    d.rectangle([cx - 52, y + 12, cx - 42, y + h - 6], fill=(220, 200, 160))
    d.rectangle([cx + 42, y + 12, cx + 52, y + h - 6], fill=(220, 200, 160))

def scene_mountains(d, x, y, w, h):
    scene_sky(d, x, y, w, h, (254, 215, 170), (194, 154, 108))
    d.polygon([(x, y + h), (x + 70, y + 2), (x + 140, y + h)], fill=(120, 90, 60))
    d.polygon([(x + 110, y + h), (x + 190, y + 6), (x + 270, y + h)], fill=(96, 72, 48))
    d.rectangle([x, y + h - 5, x + w, y + h], fill=(60, 48, 36))
    d.rectangle([x + 250, y + h - 12, x + 300, y + h - 5], fill=(30, 41, 59))
    d.rectangle([x + 258, y + h - 16, x + 272, y + h - 12], fill=(148, 163, 184))

def scene_drone(d, x, y, w, h):
    scene_sky(d, x, y, w, h, (254, 200, 150), (190, 120, 80))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(60, 50, 44))
    for bx in (x + 20, x + 90, x + 180, x + 260):
        d.rectangle([bx, y + h - 16, bx + 34, y + h - 8], fill=(40, 34, 30))
    cx, cy = x + w // 2, y + 9
    d.line([(cx - 18, cy - 6), (cx + 18, cy + 6)], fill=(30, 41, 59), width=3)
    d.line([(cx - 18, cy + 6), (cx + 18, cy - 6)], fill=(30, 41, 59), width=3)
    d.ellipse([cx - 5, cy - 4, cx + 5, cy + 4], fill=(30, 41, 59))

def scene_boat(d, x, y, w, h):
    scene_sky(d, x, y, w, h, (186, 230, 253), (125, 180, 220))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(30, 90, 160))
    # sun moved right: the old spot (x+14) sat under the navy number badge
    d.ellipse([x + 44, y + 2, x + 60, y + 18], fill=(253, 224, 71))
    cx = x + w // 2
    d.polygon([(cx - 46, y + h - 8), (cx + 46, y + h - 8), (cx + 34, y + h - 16),
               (cx - 34, y + h - 16)], fill=(120, 53, 15))
    for i, px in enumerate(range(cx - 28, cx + 29, 10)):
        d.ellipse([px, y + h - 22, px + 5, y + h - 17], fill=(30, 41, 59))
    d.line([(cx, y + h - 16), (cx, y + 4)], fill=(60, 40, 20), width=2)

def scene_street(d, x, y, w, h):
    scene_sky(d, x, y, w, h, (203, 213, 225), (148, 163, 184))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(100, 100, 100))
    for bx in (x + 8, x + 120, x + 240):
        d.rectangle([bx, y + 2, bx + 60, y + h - 6], fill=(120, 120, 120))
    for i, px in enumerate(range(x + 130, x + 230, 12)):
        d.ellipse([px, y + h - 16, px + 6, y + h - 10], fill=(30, 41, 59))
        d.rectangle([px + 1, y + h - 10, px + 5, y + h - 6], fill=(30, 41, 59))
    # pale moon moved left: the old spot (x+250) sat under the black callout chip
    d.ellipse([x + 196, y + 2, x + 236, y + 14], fill=(226, 232, 240))

def scene_tennis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(34, 139, 80))
    d.rectangle([x, y + h // 2 - 1, x + w, y + h // 2 + 1], fill=WHITE)
    d.line([(x + w // 2, y), (x + w // 2, y + h)], fill=WHITE, width=1)
    d.ellipse([x + 96, y + 3, x + 118, y + 21], fill=(204, 255, 0))
    d.arc([x + 96, y + 3, x + 118, y + 21], 60, 300, fill=WHITE, width=2)
    # trophy shifted right so the card-number badge never covers it
    d.polygon([(x + 52, y + 4), (x + 72, y + 4), (x + 68, y + 18), (x + 56, y + 18)],
              fill=(212, 175, 55))
    d.rectangle([x + 58, y + 18, x + 66, y + h - 2], fill=(212, 175, 55))
    # tennis ball moved left of the callout chip: the old spot (top-right)
    # sat exactly under the black "ITALY 2-1 SPAIN" chip and was invisible

def scene_ballot(d, x, y, w, h, stripe=((0, 91, 92), (255, 255, 255), (0, 91, 92))):
    scene_sky(d, x, y, w, h, (224, 242, 254), (191, 219, 254))
    for i, c in enumerate(stripe):
        d.rectangle([x, y + i * h // 3, x + w, y + (i + 1) * h // 3], fill=c)
    cx = x + w // 2
    d.rectangle([cx - 34, y + h - 13, cx + 34, y + h - 2], fill=(148, 63, 36))
    d.rectangle([cx - 40, y + h - 17, cx + 40, y + h - 13], fill=(120, 53, 15))
    d.rectangle([cx - 6, y + h - 24, cx + 6, y + h - 17], fill=WHITE)
    d.line([(cx - 4, y + h - 21), (cx - 1, y + h - 18)], fill=(22, 163, 74), width=2)
    d.line([(cx - 1, y + h - 18), (cx + 5, y + h - 24)], fill=(22, 163, 74), width=2)

SCENES = {2: scene_tanker, 3: scene_dove, 4: lambda d, x, y, w, h: scene_space(d, x, y, w, h, True),
          5: scene_swiss, 6: scene_dome, 7: scene_mountains, 8: scene_drone,
          9: scene_boat, 10: scene_street, 11: scene_tennis,
          12: lambda d, x, y, w, h: scene_ballot(d, x, y, w, h, ((0, 91, 92), (255, 255, 255), (0, 91, 92))),
          13: lambda d, x, y, w, h: scene_space(d, x, y, w, h, False)}

# ---------- hero scene: parliament + seat semicircle ----------
def hero_scene(d, x, y, w, h):
    scene_sky(d, x, y, w, h, (214, 231, 244), (190, 212, 232))
    cx, cy, r = x + w // 2, y + 74, 56
    # semicircle: PP 132, UPN 2, Vox 52, Others 48, PSOE 116 of 350
    segs = [(132, BLUE), (2, (147, 197, 253)), (52, GREEN), (48, (156, 163, 175)), (116, RED)]
    a0 = 180.0
    for n, col in segs:
        a1 = a0 + 180.0 * n / 350.0
        d.pieslice([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=col)
        a0 = a1
    d.pieslice([cx - 30, cy - 30, cx + 30, cy + 30], 180, 360, fill=(247, 242, 232))
    d.text((cx, cy - 26), "186", font=f(20, True), fill=NAVY, anchor="mm")
    d.text((cx, cy - 11), "of 350", font=f(9, True), fill=GREY, anchor="mm")
    # parliament building (darker stone so it reads against the pale sky)
    by = y + h - 34
    d.rectangle([x + 14, by, x + w - 14, y + h], fill=(214, 196, 158))
    d.rectangle([x + 14, by, x + w - 14, by + 4], fill=(170, 148, 110))
    for i in range(7):
        px = x + 30 + i * 34
        d.rectangle([px, by + 6, px + 10, y + h - 4], fill=(186, 164, 122))
    d.polygon([(x + 14, by), (x + w // 2, by - 14), (x + w - 14, by)], fill=(170, 148, 110))
    d.pieslice([x + w // 2 - 16, by - 26, x + w // 2 + 16, by + 4], 180, 360, fill=(186, 164, 122))
    d.rectangle([x + 6, y + h - 4, x + w - 6, y + h], fill=(96, 88, 70))

# ---------- world map (small, top-right) ----------
def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    land = [
        [(8, 18), (30, 8), (62, 10), (78, 18), (72, 30), (60, 38), (48, 52), (38, 48), (28, 40), (14, 32)],
        [(78, 6), (92, 4), (96, 12), (84, 14)],
        [(62, 58), (80, 56), (92, 66), (86, 82), (74, 92), (66, 78)],
        [(150, 16), (168, 10), (182, 16), (178, 28), (164, 32), (152, 26)],
        [(150, 40), (172, 36), (188, 44), (184, 62), (172, 80), (158, 72), (148, 54)],
        [(186, 10), (230, 6), (268, 10), (296, 18), (300, 30), (282, 40), (260, 44),
         (240, 52), (220, 44), (200, 36), (188, 24)],
        [(268, 72), (292, 70), (300, 78), (288, 88), (270, 86)],
    ]
    for poly in land:
        pts = [(x + px, y + py) for px, py in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    for sx, sy in ((272, 58), (282, 62), (262, 60)):
        d.ellipse([x + sx, y + sy, x + sx + 5, y + sy + 3], fill=LAND, outline=LAND_LINE)
    for num, name, px, py in MAP_PINS:
        cx, cy = x + px, y + py
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED, outline=WHITE, width=1)
        d.text((cx, cy), str(num), font=f(7, True), fill=WHITE, anchor="mm")

# ---------- sections ----------
def top_kicker(d):
    d.rectangle([0, 0, W, 6], fill=NAVY)
    text(d, (10, 12), "SUNDAY 29 NOVEMBER 2026", f(13, True), fill=RED_DK)
    text(d, (1014, 12), "THE WORLD IN ONE DAY", f(13, True), fill=NAVY, anchor="ra")

def hero(d):
    y0, y1 = 30, 214
    d.rectangle([10, y0, 1014, y1], fill=NAVY)
    # scene panel (left)
    hero_scene(d, 16, y0 + 6, 272, y1 - y0 - 12)
    d.rectangle([16, y1 - 24, 288, y1 - 6], fill=NAVY2)
    text(d, (152, y1 - 21), "Turnout over 79%, highest since 1982",
         f(9, True), fill=(253, 224, 71), anchor="ma")
    # headline zone (middle)
    tx, tw = 300, 386
    text(d, (tx, y0 + 8), "MADRID · EUROPE · ELECTION", f(11, True), fill=(253, 224, 71))
    chip(d, tx + 258, y0 + 6, "OFFICIAL", f(9, True), (30, 64, 175), h=15)
    lines = wrap("Spain's right wins 186 of 350 seats; Sánchez concedes", f(24, True), tw)
    yy = y0 + 26
    for ln in lines:
        text(d, (tx, yy), ln, f(24, True), fill=WHITE)
        yy += 28
    # seat bar
    bar_y = yy + 4
    segs = [(132, BLUE), (2, (147, 197, 253)), (52, GREEN), (48, (156, 163, 175)), (116, RED)]
    bx = tx
    for n, col in segs:
        bw = int(tw * n / 350.0)
        d.rectangle([bx, bar_y, bx + bw, bar_y + 14], fill=col)
        bx += bw
    text(d, (tx, bar_y + 17), "PP 132 + UPN 2  ·  Vox 52  ·  Others 48  ·  PSOE 116",
         f(10, True), fill=CREAM_TXT)
    text(d, (tx, bar_y + 31), "PP + ally UPN + Vox = 186 of 350 seats, a majority is 176.",
         f(10, True), fill=CREAM_TXT)
    yy = bar_y + 46
    for ln in wrap("WHY IT MATTERS: Ends Sánchez's 8 years in power. PP and Vox pass the "
                   "176-seat majority; Congress meets 23 Dec. 19:00 UTC polls close.",
                   f(10), tw):
        text(d, (tx, yy), ln, f(10), fill=MUTED_LT)
        yy += 12
    text(d, (tx, y1 - 20), "Interior Ministry · RTÉ · CNN · France 24",
         f(9), fill=MUTED_LT)
    # map panel (right)
    mx = 700
    text(d, (mx, y0 + 8), "WHERE IT HAPPENED", f(11, True), fill=(253, 224, 71))
    text(d, (1014, y0 + 8), "pins = picture numbers", f(9), fill=MUTED_LT, anchor="ra")
    draw_map(d, mx, y0 + 24, 314, 92)
    leg = [(1, "Madrid"), (2, "Hormuz"), (3, "Kyiv"), (4, "Inner Mongolia"), (5, "Bern"),
           (6, "Jerusalem"), (7, "Kohlu"), (8, "West Kordofan"), (9, "Crete"),
           (10, "Shariatpur"), (11, "Bologna"), (12, "Quito"), (13, "Cape Canaveral")]
    ly = y0 + 120
    for i, (n, name) in enumerate(leg):
        col, row = i % 3, i // 3
        lx = mx + col * 106
        ly2 = ly + row * 13
        d.ellipse([lx, ly2, lx + 10, ly2 + 10], fill=RED)
        d.text((lx + 5, ly2 + 5), str(n), font=f(7, True), fill=WHITE, anchor="mm")
        text(d, (lx + 13, ly2), name, f(8), fill=CREAM_TXT)

def utc_strip(d, y):
    text(d, (10, y), "SUNDAY IN UTC", f(10, True), fill=RED_DK)
    xx = 118
    for t, label in UTC_ITEMS:
        text(d, (xx, y), t, f(10, True), fill=RED_DK)
        xx += int(f(10, True).getlength(t)) + 4
        text(d, (xx, y), label, f(10), fill=INK)
        xx += int(f(10).getlength(label)) + 14

def draw_card(d, num, place, region, cat, badge, headline, body, sources, callout, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_LINE, width=1)
    sh = 22
    SCENES[num](d, x + 1, y + 1, w - 2, sh)
    d.ellipse([x + 5, y + 4, x + 23, y + 22], fill=NAVY, outline=WHITE, width=1)
    d.text((x + 14, y + 13), str(num), font=f(10, True), fill=WHITE, anchor="mm")
    cw = int(f(8, True).getlength(callout)) + 10
    d.rectangle([x + w - cw - 5, y + 5, x + w - 5, y + 19], fill=(24, 24, 22))
    d.text((x + w - 5 - cw // 2, y + 12), callout, font=f(8, True), fill=(253, 224, 71), anchor="mm")
    yy = y + sh + 4
    text(d, (x + 7, yy), ("%s · %s · %s" % (place.upper(), region.upper(), cat)).upper(),
         f(8, True), fill=RED_DK)
    bw = chip(d, x + w - 7 - int(f(8, True).getlength(badge)) - 10, yy - 1, badge,
              f(8, True), BADGE[badge], h=12)
    yy += 13
    for ln in wrap(headline, f(12, True), w - 14)[:2]:
        text(d, (x + 7, yy), ln, f(12, True), fill=INK)
        yy += 14
    for ln in wrap(body, f(9), w - 14)[:2]:
        text(d, (x + 7, yy), ln, f(9), fill=(51, 51, 51))
        yy += 11
    text(d, (x + 7, y + h - 12), sources, f(8), fill=GREY)

def cards_grid(d):
    xs = [10, 347, 684]
    ys = [238, 336, 434, 532]
    for i, c in enumerate(CARDS):
        draw_card(d, *c, xs[i % 3], ys[i // 3], 329, 92)

def kpi_strip(d, y):
    d.rectangle([10, y, 1014, y + 36], fill=NAVY)
    cw = 1004 // 6
    for i, (num, label) in enumerate(KPI):
        cx = 10 + i * cw + cw // 2
        text(d, (cx, y + 3), num, f(16, True), fill=(253, 224, 71), anchor="ma")
        text(d, (cx, y + 21), label, f(8), fill=CREAM_TXT, anchor="ma")
        if i:
            d.line([(10 + i * cw, y + 5), (10 + i * cw, y + 31)], fill=NAVY2, width=1)

def region_pills(d, y):
    text(d, (10, y + 1), "REGIONS", f(9, True), fill=RED_DK)
    xx = 62
    for name, n in PILLS:
        s = "%s %d" % (name, n)
        w = int(f(9, True).getlength(s)) + 10
        rrect(d, [xx, y, xx + w, y + 15], fill=(233, 226, 208), outline=(203, 196, 182), radius=7)
        d.text((xx + w // 2, y + 7), s, font=f(9, True), fill=NAVY, anchor="mm")
        xx += w + 4

def also_list(d, y):
    text(d, (10, y), "ALSO ON SUNDAY 29 NOVEMBER", f(11, True), fill=RED_DK)
    text(d, (1014, y), "30 more stories, each with its source", f(9), fill=GREY, anchor="ra")
    yy = y + 15
    fb, fn = f(9, True), f(9)
    for col in range(2):
        xx = 10 if col == 0 else 517
        for row in range(15):
            n, place, head, src, claim = BRIEFS[col * 15 + row]
            yrow = yy + row * 10
            text(d, (xx, yrow), "%d" % n, fb, fill=RED_DK)
            text(d, (xx + 18, yrow), "%s: %s" % (place, head), fn, fill=INK)
            sx = xx + 18 + int(fn.getlength("%s: %s" % (place, head))) + 4
            if claim:
                cw = chip(d, sx, yrow - 1, "CLAIM", f(7, True), RED, h=10)
                sx += cw + 3
            text(d, (sx, yrow), "(%s)" % src, f(8), fill=GREY)

def date_check(d, y):
    d.rectangle([10, y, 1014, y + 30], outline=RED, width=2, fill=(254, 242, 242))
    chip(d, 16, y + 7, "DATE CHECK", f(9, True), RED, h=16)
    text(d, (118, y + 4),
         "Not Sunday's news — Sat 28: Taiwan local elections · Victoria votes · Kunar blast · "
         "Myanmar air strikes · LA quake · Libertadores final · Falklands ruling.",
         f(9, True), fill=INK)
    text(d, (118, y + 17), "Not yet happened — Mon 30: Duterte ICC trial opens.",
         f(9, True), fill=INK)

def masthead(d, y):
    text(d, (512, y), "Sunday 29 November 2026", f(40, True, serif=True), fill=NAVY, anchor="ma")
    text(d, (512, y + 46),
         "Spain swings right, Iran claims 3 tankers hit Hormuz mines, Zelensky offers a front-line ceasefire",
         f(11), fill=(90, 60, 40), anchor="ma")
    d.rectangle([10, y + 64, 1014, y + 84], fill=NAVY)
    text(d, (512, y + 69), "43 STORIES  ·  12 REGIONS  ·  13 DRAWN SCENES",
         f(12, True), fill=WHITE, anchor="ma")

def footer(d, y):
    text(d, (10, y), "HOW SURE", f(9, True), fill=RED_DK)
    xx = 72
    for label, desc in (("OFFICIAL", "an authority's word"), ("CONFIRMED", "2+ outlets"),
                        ("REPORTED", "witnesses or one outlet"), ("CLAIM", "one side, unverified")):
        w = chip(d, xx, y - 1, label, f(8, True), BADGE[label], h=12)
        xx += w + 4
        text(d, (xx, y), desc, f(8), fill=GREY)
        xx += int(f(8).getlength(desc)) + 14
    text(d, (10, y + 15),
         "Times are UTC. \u201cSun 29 Nov\u201d = hour not reported · all scenes are drawn · "
         "43 stories: 13 drawn cards + 30 briefs · sources named on every item.",
         f(9), fill=GREY)

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    top_kicker(d)
    hero(d)
    utc_strip(d, 220)
    cards_grid(d)
    kpi_strip(d, 632)
    region_pills(d, 676)
    also_list(d, 696)
    date_check(d, 862)
    masthead(d, 898)
    footer(d, 988)
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote", out)

if __name__ == "__main__":
    main()
