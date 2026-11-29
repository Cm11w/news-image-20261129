#!/usr/bin/env python3
"""Draw the front page for 29 November 2026 as a 1024x1024 PNG.

Build-time tool only: it runs on the builder's machine (Pillow + Liberation
fonts) and writes entry.png next to this file. The shipped program, main.ts,
only copies that PNG to the output directory.

Layout: one-page newspaper, 44 verified stories (see research-29nov.md):
masthead, big date, 3 lead stories with drawn scenes, a numbers strip,
stories 4-13 with small pictograms, an also-list of 14-44, a pin map and a
date-check box that says what was left out on purpose.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 16                      # outer margin
CW = W - 2 * M              # content width: 992

PAPER = (246, 241, 227)     # warm newsprint
INK = (25, 25, 25)
RED = (158, 17, 24)
NAVY = (31, 58, 95)
MUTED = (92, 86, 74)
RULE = (60, 55, 45)
PANEL = (252, 249, 240)
SEA = (214, 228, 232)
LAND = (222, 205, 168)
GREEN = (31, 111, 63)
AMBER = (176, 124, 12)

FDIR = "/usr/share/fonts/truetype/liberation"


def font(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)


SERIF_B = lambda s: font("LiberationSerif-Bold.ttf", s)
SERIF = lambda s: font("LiberationSerif-Regular.ttf", s)
SERIF_I = lambda s: font("LiberationSerif-Italic.ttf", s)
SANS_B = lambda s: font("LiberationSans-Bold.ttf", s)
SANS = lambda s: font("LiberationSans-Regular.ttf", s)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, fnt, max_w, max_lines):
    """Wrap text and clip to max_lines, adding an ellipsis when clipped."""
    lines = wrap(d, text, fnt, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and d.textlength(lines[-1] + "...", font=fnt) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + "..."
    return lines


def draw_lines(d, lines, x, y, fnt, fill, leading):
    for i, line in enumerate(lines):
        d.text((x, y + i * leading), line, font=fnt, fill=fill)


def hline(d, y, color=RULE, width=1):
    d.line([(M, y), (W - M, y)], fill=color, width=width)


def tag(d, x, y, text, fg, bg):
    """Small status tag: REPORTED / CLAIM / ONGOING / OFFICIAL / TODAY."""
    fnt = SANS_B(10)
    w = int(d.textlength(text, font=fnt)) + 12
    d.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=bg)
    d.text((x + 6, y + 2), text, font=fnt, fill=fg)
    return w


def chip(d, x, y, text):
    fnt = SANS_B(11)
    w = int(d.textlength(text, font=fnt)) + 14
    d.rounded_rectangle([x, y, x + w, y + 19], radius=9, outline=RULE, width=1)
    d.text((x + 7, y + 3), text, font=fnt, fill=INK)
    return w


# ---------------------------------------------------------------- scenes
def scene_ballot(d, x, y, w, h, accent, label):
    """A ballot box with a ballot paper going in; accent colours the slot."""
    d.rectangle([x, y, x + w, y + h], fill=(233, 238, 244),
                outline=RULE, width=1)
    # ballot paper
    bx, by = x + w // 2 - 34, y + 12
    d.rectangle([bx, by, bx + 68, by + 52], fill=(255, 255, 255),
                outline=INK, width=2)
    d.line([(bx + 8, by + 12), (bx + 60, by + 12)], fill=RED, width=3)
    d.line([(bx + 8, by + 24), (bx + 60, by + 24)], fill=INK, width=2)
    d.line([(bx + 8, by + 36), (bx + 44, by + 36)], fill=INK, width=2)
    # tick
    d.line([(bx + 44, by + 44), (bx + 52, by + 54), (bx + 64, by + 38)],
           fill=GREEN, width=4)
    # box
    d.rectangle([x + 28, y + 78, x + w - 28, y + h - 8], fill=NAVY)
    d.rectangle([x + w // 2 - 46, y + 72, x + w // 2 + 46, y + 80],
                fill=accent)
    d.text((x + w // 2, y + h - 30), label, font=SANS_B(13),
           fill=(255, 255, 255), anchor="ma")


def scene_spain(d, x, y, w, h):
    """Ballot box in Spanish flag colours with VOTA on the front."""
    d.rectangle([x, y, x + w, y + h], fill=(233, 238, 244),
                outline=RULE, width=1)
    # flag stripes across the top
    d.rectangle([x + 20, y + 14, x + w - 20, y + 30], fill=(170, 21, 27))
    d.rectangle([x + 20, y + 30, x + w - 20, y + 62], fill=(241, 191, 0))
    d.rectangle([x + 20, y + 62, x + w - 20, y + 78], fill=(170, 21, 27))
    # ballot paper
    bx = x + w // 2 - 30
    d.rectangle([bx, y + 8, bx + 60, y + 44], fill=(255, 255, 255),
                outline=INK, width=2)
    d.line([(bx + 40, y + 36), (bx + 48, y + 44), (bx + 58, y + 28)],
           fill=GREEN, width=4)
    # box
    d.rectangle([x + 28, y + 84, x + w - 28, y + h - 8], fill=(170, 21, 27))
    d.text((x + w // 2, y + h - 32), "VOTA", font=SANS_B(15),
           fill=(255, 255, 255), anchor="ma")


def scene_school(d, x, y, w, h):
    """A small school: cream walls, red roof, door and windows, red cross."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214),
                outline=RULE, width=1)
    # sky sun
    d.ellipse([x + w - 52, y + 10, x + w - 26, y + 36], fill=(241, 191, 0))
    # building
    d.rectangle([x + 52, y + 58, x + w - 52, y + h - 10], fill=(250, 246, 236),
                outline=INK, width=2)
    d.polygon([(x + 40, y + 60), (x + w - 40, y + 60),
               (x + w // 2, y + 30)], fill=RED)
    for wx in (x + 66, x + w - 96):
        d.rectangle([wx, y + 76, wx + 30, y + 100], fill=(150, 190, 220),
                    outline=INK, width=1)
    d.rectangle([x + w // 2 - 14, y + 84, x + w // 2 + 14, y + h - 10],
                fill=NAVY)
    # red cross marker top right
    cx, cy = x + w - 26, y + h - 26
    d.rectangle([cx - 4, cy - 12, cx + 4, cy + 12], fill=RED)
    d.rectangle([cx - 12, cy - 4, cx + 12, cy + 4], fill=RED)


# ---------------------------------------------------------------- icons
def icon_ship(d, x, y, s):
    d.polygon([(x, y + s * 0.62), (x + s, y + s * 0.62),
               (x + s * 0.85, y + s * 0.9), (x + s * 0.15, y + s * 0.9)],
              fill=NAVY)
    d.line([(x + s * 0.5, y + s * 0.1), (x + s * 0.5, y + s * 0.62)],
           fill=INK, width=2)
    d.polygon([(x + s * 0.5, y + s * 0.12), (x + s * 0.82, y + s * 0.42),
               (x + s * 0.5, y + s * 0.42)], fill=(200, 210, 220))
    for dx, dy in ((0.82, 0.08), (0.9, 0.2), (0.74, 0.22)):
        d.line([(x + s * dx, y + s * dy), (x + s * (dx + 0.08), y + s * (dy - 0.08))],
               fill=RED, width=2)


def icon_plane(d, x, y, s):
    d.polygon([(x + s * 0.1, y + s * 0.55), (x + s * 0.9, y + s * 0.35),
               (x + s * 0.9, y + s * 0.5), (x + s * 0.1, y + s * 0.7)],
              fill=INK)
    d.polygon([(x + s * 0.35, y + s * 0.3), (x + s * 0.55, y + s * 0.55),
               (x + s * 0.45, y + s * 0.62)], fill=INK)
    d.ellipse([x + s * 0.08, y + s * 0.42, x + s * 0.2, y + s * 0.54],
              fill=RED)


def icon_missile(d, x, y, s):
    d.line([(x + s * 0.15, y + s * 0.85), (x + s * 0.75, y + s * 0.25)],
           fill=INK, width=4)
    d.polygon([(x + s * 0.72, y + s * 0.12), (x + s * 0.92, y + s * 0.28),
               (x + s * 0.68, y + s * 0.38)], fill=RED)
    d.line([(x + s * 0.1, y + s * 0.9), (x + s * 0.02, y + s * 0.98)],
           fill=(150, 150, 150), width=2)


def icon_quake(d, x, y, s):
    for i, yy in enumerate((0.25, 0.5, 0.75)):
        d.line([(x + s * 0.1, y + s * yy), (x + s * 0.3, y + s * (yy - 0.08)),
                (x + s * 0.5, y + s * (yy + 0.08)),
                (x + s * 0.7, y + s * (yy - 0.08)),
                (x + s * 0.9, y + s * yy)], fill=NAVY, width=2)
    d.polygon([(x + s * 0.42, y + s * 0.05), (x + s * 0.58, y + s * 0.05),
               (x + s * 0.5, y + s * 0.3)], fill=RED)


def icon_drone(d, x, y, s):
    d.line([(x + s * 0.2, y + s * 0.2), (x + s * 0.8, y + s * 0.8)],
           fill=INK, width=2)
    d.line([(x + s * 0.8, y + s * 0.2), (x + s * 0.2, y + s * 0.8)],
           fill=INK, width=2)
    for cx, cy in ((0.2, 0.2), (0.8, 0.2), (0.2, 0.8), (0.8, 0.8)):
        d.ellipse([x + s * (cx - 0.09), y + s * (cy - 0.09),
                   x + s * (cx + 0.09), y + s * (cy + 0.09)], fill=RED)
    d.ellipse([x + s * 0.42, y + s * 0.42, x + s * 0.58, y + s * 0.58],
              fill=NAVY)


def icon_cross(d, x, y, s):
    d.ellipse([x + 1, y + 1, x + s - 1, y + s - 1], outline=RED, width=2)
    d.rectangle([x + s * 0.44, y + s * 0.2, x + s * 0.56, y + s * 0.8],
                fill=RED)
    d.rectangle([x + s * 0.2, y + s * 0.44, x + s * 0.8, y + s * 0.56],
                fill=RED)


def icon_capitol(d, x, y, s):
    d.polygon([(x + s * 0.2, y + s * 0.42), (x + s * 0.5, y + s * 0.12),
               (x + s * 0.8, y + s * 0.42)], fill=NAVY)
    for i in range(4):
        xx = x + s * (0.18 + i * 0.2)
        d.rectangle([xx, y + s * 0.48, xx + s * 0.1, y + s * 0.82],
                    fill=INK)
    d.rectangle([x + s * 0.1, y + s * 0.82, x + s * 0.9, y + s * 0.9],
                fill=INK)


def icon_trophy(d, x, y, s):
    d.polygon([(x + s * 0.25, y + s * 0.15), (x + s * 0.75, y + s * 0.15),
               (x + s * 0.68, y + s * 0.55), (x + s * 0.32, y + s * 0.55)],
              fill=(241, 191, 0), outline=INK)
    d.rectangle([x + s * 0.44, y + s * 0.55, x + s * 0.56, y + s * 0.78],
                fill=INK)
    d.rectangle([x + s * 0.3, y + s * 0.78, x + s * 0.7, y + s * 0.88],
                fill=INK)


def icon_pawn(d, x, y, s):
    d.ellipse([x + s * 0.36, y + s * 0.1, x + s * 0.64, y + s * 0.38],
              fill=INK)
    d.polygon([(x + s * 0.42, y + s * 0.38), (x + s * 0.58, y + s * 0.38),
               (x + s * 0.72, y + s * 0.82), (x + s * 0.28, y + s * 0.82)],
              fill=INK)


def icon_parliament(d, x, y, s):
    d.rectangle([x + s * 0.12, y + s * 0.5, x + s * 0.88, y + s * 0.88],
                fill=(200, 190, 160), outline=INK, width=1)
    d.pieslice([x + s * 0.3, y + s * 0.12, x + s * 0.7, y + s * 0.52],
               180, 360, fill=NAVY)
    for i in range(3):
        xx = x + s * (0.22 + i * 0.26)
        d.rectangle([xx, y + s * 0.58, xx + s * 0.12, y + s * 0.8],
                    fill=(255, 255, 255))

# ---------------------------------------------------------------- content
LEADS = [
    dict(n=1, place="TAIPEI · TAIWAN", scene="ballot",
         head="Taiwan votes nuclear back as KMT holds Taipei",
         body=("Chiang Wan-an keeps Taipei, 53.7% to Puma Shen's 45.7%. "
               "The KMT takes 11 of 22 posts to the DPP's 10. The nuclear "
               "referendum passes 62% to 38%."),
         src="Central Election Commission · AP · Reuters", tag=("RESULT", "white", GREEN)),
    dict(n=2, place="MADRID · SPAIN", scene="spain",
         head="Spain votes in a snap election; the right leads",
         body=("Polls open 09:00-20:00 CET for 350 seats; 176 wins a "
               "majority. 38.7m are eligible. Final polls: People's Party "
               "~31.5%, Socialists ~30%, Vox ~18%."),
         src="Reuters · El Pais", tag=("TODAY", "white", RED)),
    dict(n=3, place="ASADABAD · AFGHANISTAN", scene="school",
         head="Blast beside a school kills 10, hurts about 110",
         body=("An explosion at a mining-explosives depot beside a school "
               "in Kunar kills 10, most of them children, and hurts about "
               "110. Officials blame explosives at a nearby depot."),
         src="The Hindu · AP", tag=("REPORTED", "white", NAVY)),
]

NUMBERS = [
    ("62%", "YES in Taiwan's nuclear vote"),
    ("38.7m", "eligible voters in Spain today"),
    ("10 / 110", "killed / hurt at Afghan school"),
    ("5.0", "magnitude, Los Angeles quake"),
    ("1,246", "Russia's claim: drones downed"),
    ("97", "MPs' Lok Sabha seats change"),
]

# n, place, icon, headline, body, tag(text, fg, bg)
PICS = [
    (4, "HORMUZ · MIDDLE EAST", "ship",
     "Tankers \u201chit mines\u201d in Hormuz; claim unconfirmed",
     "IRGC says two more tankers hit mines near Khasab. "
     "Neither tanker named.",
     ("CLAIM", "white", AMBER)),
    (5, "MOE BYE · MYANMAR", "plane",
     "Three days of airstrikes kill about 60",
     "21 die at a wedding in Moe Bye; a Magway school is hit, 30 dead.",
     ("REPORTED", "white", NAVY)),
    (6, "RIYADH · SAUDI ARABIA", "missile",
     "Missiles aimed at Riyadh are downed",
     "Defences stop missiles aimed at Riyadh; Houthis claim airport "
     "strikes.", ("REPORTED", "white", NAVY)),
    (7, "LOS ANGELES · USA", "quake",
     "M5.0 quake shakes Los Angeles",
     "M5.0 quake off Manhattan Beach shakes LA; no major damage.",
     ("OFFICIAL", "white", GREEN)),
    (8, "KYIV · UKRAINE", "drone",
     "Zelensky confirms sea-drone sank a corvette",
     "Ukraine's deep strikes grow; Russia claims 1,246 drones downed.",
     ("CLAIM", "white", AMBER)),
    (9, "GAZA CITY · GAZA", "cross",
     "Funerals for two slain MSF watchmen",
     "MSF says strike killed two clinic staff; its Gaza dead now 17.",
     ("REPORTED", "white", NAVY)),
    (10, "JERUSALEM · ISRAEL", "capitol",
     "Netanyahu offers rival first turn as PM",
     "Unity talks stall over rotation; Eisenkot PM first, Netanyahu says.",
     ("REPORTED", "white", NAVY)),
    (11, "BOLOGNA · ITALY", "trophy",
     "Spain sweep Britain 2-0 into Davis Cup final",
     "Jodar and Alcaraz win in Bologna; Spain chase the title on Sunday.",
     ("REPORTED", "white", NAVY)),
    (12, "GENEVA · SWITZERLAND", "pawn",
     "Chess Game 4 drawn; title match level 2-2",
     "Gukesh and Sindarov draw a fourth straight game; Game 5 today.",
     ("REPORTED", "white", NAVY)),
    (13, "NEW DELHI · INDIA", "parliament",
     "DMK backs delimitation bill; 97 MPs' seats change",
     "The delimitation bill goes to Parliament on Monday; 97 MPs' "
     "seats change.", ("REPORTED", "white", NAVY)),
]

# n, place, headline — one line each
ALSO = [
    (14, "FRANCE", "Far-right vigilantes inflame unrest, officials say."),
    (15, "BRAZIL", "Brazilians lured by high pay duped into fighting for Russia."),
    (16, "PERU", "El Ni\u00f1o floods swamp cities; 34 dead in Ecuador since Aug."),
    (17, "KENYA", "Court convicts Shakahola cult leader over starved followers."),
    (18, "VICTORIA", "Conservatives win state vote; Labor ousted in bellwether."),
    (19, "UK", "Pensions dept confirms cyberattack; systems taken offline."),
    (20, "COSTA RICA", "Bars UN rapporteur Albanese; held 2 nights at airport."),
    (21, "KARACHI", "Building-collapse toll rises to 11."),
    (22, "KUWAIT", "Two Italians killed by drone debris; 2 wounded."),
    (23, "NEW YORK", "100th Macy's parade steps off a day late after storm."),
    (24, "CRICKET", "Pant passes Stokes as top Test six-hitter."),
    (25, "QATAR GP", "Russell takes pole; Antonelli unhappy."),
    (26, "CHESS", "Game 5 today, 15:00 CET; Sindarov has white."),
    (27, "OPEC+", "Ministers meet today on 2027 supply."),
    (28, "INDIA", "J&K notifies National Law University, HQ in Budgam."),
    (29, "SCIENCE", "AI \u2018bombshell\u2019 on cryptography rumoured, Guardian reports."),
    (30, "KOLKATA", "Kanabar, 14, breaks Sania Mirza's record, reaches final."),
    (31, "USA", "Black Friday shoppers spend big on tech despite budgets."),
    (32, "UK", "Queen Camilla: \u2018No present quite like a book.\u2019"),
    (33, "GREECE", "Two die as hundreds of migrants reach islands in 48 hours."),
    (34, "YEMEN", "Saudi strikes hit Sanaa homes; 15 hurt, Houthi media say."),
    (35, "IRAN", "Iran \u2018used Starlink\u2019 in attacks on US forces, report says."),
    (36, "IOWA", "Blast: EPA finds no lead in drinking water."),
    (37, "USA", "Grandmother sues police $10m over AI face-recognition error."),
    (38, "UK", "Man arrested on suspicion of murder of girl, 16."),
    (39, "USA", "Macy's parade bands fundraise to stay in New York."),
    (40, "CULTURE", "\u2018GTA: West Bank Edition\u2019 shows life under occupation."),
    (41, "MARKETS", "Trump-backed crypto token falls 50%; blames Binance."),
    (42, "INDIA", "Tanvi Sharma in Syed Modi final today."),
    (43, "INDIA", "Diljit Dosanjh plays Bengaluru tonight."),
    (44, "USA", "Holiday travellers pack airports with caution."),
]

CHIPS = ["EUROPE 10", "MIDDLE EAST 7", "ASIA-PACIFIC 10", "AFRICA 1",
         "AMERICAS 9", "OCEANIA 1", "WORLD 6"]

# lon, lat for pins 1-13
PINS = {1: (121.0, 25.0), 2: (-3.7, 40.4), 3: (71.1, 34.9),
        4: (56.3, 26.6), 5: (97.0, 19.7), 6: (46.7, 24.7),
        7: (-118.2, 34.0), 8: (30.5, 50.4), 9: (34.5, 31.5),
        10: (35.2, 31.8), 11: (11.3, 44.5), 12: (6.1, 46.2),
        13: (77.2, 28.6)}

# Rough continent blobs as (lon, lat) polygons, equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 58), (-65, 60), (-55, 52), (-60, 46), (-70, 42),
     (-75, 35), (-80, 26), (-85, 20), (-90, 15), (-97, 16), (-105, 20),
     (-110, 23), (-117, 33), (-125, 40), (-125, 49), (-135, 58),
     (-150, 60), (-165, 60)],
    [(-80, 10), (-75, 7), (-70, 5), (-60, 0), (-52, 4), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41),
     (-70, -52), (-73, -45), (-73, -30), (-72, -18), (-78, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (12, 55),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (24, 70),
     (18, 69), (12, 66), (5, 60), (5, 58), (-5, 50), (-10, 43)],
    [(-6, 35), (10, 37), (20, 32), (30, 31), (35, 28), (43, 12),
     (51, 11), (48, 0), (42, -10), (40, -20), (35, -28), (28, -33),
     (18, -35), (15, -28), (12, -18), (9, -1), (9, 4), (0, 5),
     (-8, 5), (-15, 11), (-17, 21), (-15, 27)],
    [(30, 62), (40, 68), (55, 69), (70, 72), (90, 75), (110, 76),
     (130, 72), (150, 70), (170, 66), (178, 65), (162, 60), (156, 51),
     (142, 45), (135, 35), (127, 33), (122, 30), (120, 22), (110, 20),
     (105, 9), (100, 6), (95, 15), (90, 22), (85, 19), (80, 15),
     (77, 8), (73, 20), (67, 25), (60, 25), (55, 26), (48, 29),
     (44, 29), (40, 32), (36, 36), (30, 36), (28, 40), (23, 40)],
    [(114, -22), (122, -14), (130, -12), (136, -12), (142, -11),
     (146, -19), (150, -23), (153, -27), (150, -37), (140, -38),
     (132, -32), (124, -33), (115, -35)],
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA, outline=RULE, width=1)
    for poly in CONTINENTS:
        pts = [(x + (lon + 170) / 360 * w,
                y + (75 - lat) / 130 * h) for lon, lat in poly]
        d.polygon(pts, fill=LAND)
    for n, (lon, lat) in PINS.items():
        px = x + (lon + 170) / 360 * w
        py = y + (75 - lat) / 130 * h
        if n == 10:      # Jerusalem sits on Gaza's pin; nudge it right
            px += 11
            py -= 3
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px, py - 1), str(n), font=SANS_B(7), fill=(255, 255, 255),
               anchor="mm")


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([6, 6, W - 7, H - 7], outline=RULE, width=2)

    # ---- masthead ----
    hline(d, 12, width=2)
    d.text((W // 2, 26), "S U N D A Y  \u00b7  W O R L D  N E W S  \u00b7  "
           "O N E  D A Y ,  O N E  P A G E", font=SANS_B(14), fill=INK,
           anchor="ma")
    d.text((W // 2, 44), "29 NOVEMBER 2026", font=SERIF_B(78), fill=INK,
           anchor="ma")
    d.text((W // 2, 128),
           "Taiwan votes nuclear back  \u00b7  Spain votes today  "
           "\u00b7  School blast kills 10",
           font=SERIF_I(20), fill=RED, anchor="ma")

    # ---- region chips ----
    cx = M
    for c in CHIPS:
        cx += chip(d, cx, 150, c) + 8
    hline(d, 188)

    # ---- overnight / today strip ----
    d.text((M, 174), "OVERNIGHT \u2014 Taiwan count ends \u00b7 Kunar toll "
           "10 \u00b7 LA quake M5.0", font=SANS(12), fill=MUTED)
    d.text((W - M, 174), "TODAY \u2014 Spain votes \u00b7 OPEC+ meets "
           "\u00b7 Davis Cup final", font=SANS(12), fill=MUTED, anchor="ra")
    hline(d, 192, width=2)

    # ---- three lead stories ----
    pw, gap = 322, 13
    for i, lead in enumerate(LEADS):
        x = M + i * (pw + gap)
        y = 198
        if lead["scene"] == "ballot":
            scene_ballot(d, x, y, pw, 110, GREEN, "62% YES")
        elif lead["scene"] == "spain":
            scene_spain(d, x, y, pw, 110)
        else:
            scene_school(d, x, y, pw, 110)
        t, fg, bg = lead["tag"]
        tag(d, x + pw - 74, y + 6, t, fg, bg)
        d.text((x, y + 116), f"{lead['n']} \u00b7 {lead['place']}",
               font=SANS_B(11), fill=RED)
        head = fit_lines(d, lead["head"], SERIF_B(22), pw, 2)
        draw_lines(d, head, x, y + 130, SERIF_B(22), INK, 25)
        body = fit_lines(d, lead["body"], SANS(12), pw, 3)
        draw_lines(d, body, x, y + 182, SANS(12), INK, 15)
        d.text((x, y + 230), lead["src"], font=SANS(10), fill=MUTED)
    hline(d, 438)

    # ---- the day in numbers ----
    cw = CW // 6
    for i, (num, label) in enumerate(NUMBERS):
        x = M + i * cw
        d.text((x + 4, 446), num, font=SERIF_B(24), fill=INK)
        lab = fit_lines(d, label, SANS(10), cw - 10, 2)
        draw_lines(d, lab, x + 4, 474, SANS(9), MUTED, 11)
    hline(d, 488)

    # ---- stories 4-13 ----
    d.text((M, 494), "THE DAY IN PICTURES \u2014 4 TO 13",
           font=SANS_B(12), fill=RED)
    icons = {"ship": icon_ship, "plane": icon_plane, "missile": icon_missile,
             "quake": icon_quake, "drone": icon_drone, "cross": icon_cross,
             "capitol": icon_capitol, "trophy": icon_trophy,
             "pawn": icon_pawn, "parliament": icon_parliament}
    col_w = (CW - 16) // 2
    for i, (n, place, ic, head, body, tg) in enumerate(PICS):
        col, row = i % 2, i // 2
        x = M + col * (col_w + 16)
        y = 510 + row * 39
        d.rectangle([x, y, x + 34, y + 34], fill=PANEL, outline=RULE, width=1)
        icons[ic](d, x + 2, y + 2, 30)
        tx = x + 40
        d.text((tx, y), f"{n} \u00b7 {place}", font=SANS_B(9), fill=RED)
        d.text((tx, y + 11), head, font=SERIF_B(14), fill=INK)
        bmax = col_w - 40 - 70
        btxt = body
        while d.textlength(btxt, font=SANS(10)) > bmax and len(btxt) > 4:
            btxt = btxt[:-1]
        if btxt != body:
            btxt = btxt.rstrip() + "\u2026"
        d.text((tx, y + 27), btxt, font=SANS(10), fill=MUTED)
        t, fg, bg = tg
        tag(d, x + col_w - 62, y + 1, t, fg, bg)
    hline(d, 711)

    # ---- also on sunday ----
    d.text((M, 717), "ALSO ON SUNDAY \u2014 14 TO 44", font=SANS_B(12),
           fill=RED)
    d.text((W - M, 717), "27 MORE DISPATCHES  /  7 REGIONS IN THIS EDITION",
           font=SANS_B(10), fill=MUTED, anchor="ra")
    fnt = SANS(9)
    for i, (n, place, head) in enumerate(ALSO):
        col = 0 if i < 16 else 1
        row = i if i < 16 else i - 16
        x = M + col * (col_w + 16)
        y = 733 + row * 10
        d.text((x, y), f"{n}", font=SANS_B(10), fill=RED)
        line = f"{place} \u2014 {head}"
        maxw = col_w - 22
        while d.textlength(line, font=fnt) > maxw and len(line) > 4:
            line = line[:-1]
        if line != f"{place} \u2014 {head}":
            line = line.rstrip() + "\u2026"
        d.text((x + 20, y), line, font=fnt, fill=INK)

    # ---- bottom row: map + date check ----
    hline(d, 899)
    my = 915
    d.text((M, my - 12), "WHERE IT HAPPENED \u2014 PINS 1\u201313",
           font=SANS_B(10), fill=RED)
    draw_map(d, M, my, 330, 88)
    dx = M + 342
    d.text((dx, my - 12), "DATE CHECK \u2014 WHAT WAS LEFT OUT",
           font=SANS_B(10), fill=RED)
    dc = [
        "28 NOV: Taiwan voted Sat \u2014 count finished 00:20 Sun Taiwan "
        "time, so the result is today's news. Hormuz claim issued Sat, "
        "unconfirmed.",
        "26 NOV: Myanmar school strike Thu.  27 NOV: Cloud One hack "
        "(Reuters).  22 NOV: corvette Merkury sunk.",
        "NOT YET DECIDED at 01:00 UTC: Spain's result \u00b7 OPEC+ "
        "decision \u00b7 all finals.",
        "CORRECTION: Russia's 1,246 is its CLAIM about Ukrainian drones "
        "downed \u2014 not a confirmed count.",
    ]
    draw_lines(d, dc, dx, my, SANS(10), INK, 13)

    # ---- footer ----
    d.text((W // 2, 1011),
           "ALL 44 STORIES FIRST REPORTED SUNDAY 29 NOVEMBER 2026 \u00b7 "
           "DRAWN SCENES, NOT PHOTOS \u00b7 OFFICIAL = AUTHORITY \u00b7 "
           "REPORTED = OUTLETS \u00b7 CLAIM = ONE SIDE",
           font=SANS(8), fill=MUTED, anchor="ma")
    return img


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    build().save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")
