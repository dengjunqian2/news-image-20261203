#!/usr/bin/env python3
"""Build the v2 front page: one 1024x1024 image summing up 3 December 2026.

Deterministic: fixed text, fixed fonts, no timestamps, no network, no
randomness. Run: python3 tools/build_image.py  (writes entry.png in the
repo root, next to main.py).

Contents: 32 dated stories from 8 regions, a world map with 6 places
marked, a UTC timeline (7 moments, all with real Reuters timestamps),
3 illustrated panels, a 5-item ticker.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 28                      # margin
CW = W - 2 * M              # 968 content width

PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (176, 30, 30)
NAVY = (31, 58, 95)
GOLD = (201, 162, 39)
GRAY = (138, 133, 120)
RULE = (185, 178, 160)
PANEL = (251, 248, 240)
MAP_BG = (237, 241, 244)
LAND = (201, 205, 210)
LAND_LINE = (150, 146, 133)
SKY = (232, 238, 242)
DARK = (70, 74, 80)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def F(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


def serif_b(s):
    return F("DejaVuSerif-Bold.ttf", s)


def serif(s):
    return F("DejaVuSerif.ttf", s)


def sans(s):
    return F("DejaVuSans.ttf", s)


def sans_b(s):
    return F("DejaVuSans-Bold.ttf", s)


def wrap(d, text, font, max_w):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, font, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def fit_font(d, text, start_size, max_w, bold=False):
    """Largest sans size (from start_size down) that fits max_w."""
    size = start_size
    while size >= 9:
        f = sans_b(size) if bold else sans(size)
        if d.textlength(text, font=f) <= max_w:
            return f, size
        size -= 1
    raise ValueError("text cannot fit: %r" % text)


# ---------------------------------------------------------------- map data
# Simplified continent outlines as (lon, lat) polygons.
NORTH_AMERICA = [(-168, 66), (-145, 70), (-130, 71), (-120, 72), (-110, 73),
                 (-100, 72), (-95, 80), (-85, 80), (-80, 73), (-70, 62),
                 (-65, 60), (-55, 47), (-60, 45), (-70, 42), (-75, 35),
                 (-80, 32), (-81, 26), (-84, 30), (-90, 21), (-97, 16),
                 (-94, 17), (-92, 15), (-87, 13), (-83, 9), (-79, 9),
                 (-83, 10), (-90, 14), (-97, 16), (-105, 20), (-110, 23),
                 (-117, 33), (-125, 40), (-124, 48), (-130, 55), (-145, 60),
                 (-158, 58), (-168, 66)]
GREENLAND = [(-58, 64), (-45, 60), (-40, 65), (-30, 68), (-25, 70),
             (-30, 76), (-55, 76), (-60, 74), (-58, 64)]
SOUTH_AMERICA = [(-79, 9), (-72, 12), (-64, 10), (-60, 8), (-52, 5),
                 (-50, 0), (-44, -3), (-35, -8), (-38, -15), (-40, -22),
                 (-48, -28), (-57, -38), (-65, -45), (-68, -52), (-70, -55),
                 (-73, -50), (-73, -40), (-73, -30), (-70, -20), (-75, -15),
                 (-80, -5), (-81, 0), (-79, 9)]
AFRICA = [(-17, 15), (-10, 30), (-5, 35), (10, 37), (20, 32), (32, 31),
          (35, 28), (43, 12), (51, 11), (48, 2), (40, -5), (40, -15),
          (35, -25), (32, -29), (25, -34), (18, -35), (15, -27), (12, -18),
          (13, -10), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 15)]
EURASIA = [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57),
           (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62),
           (40, 68), (50, 68), (60, 69), (70, 72), (80, 73), (90, 75),
           (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
           (158, 69), (162, 66), (170, 66), (178, 65), (178, 62), (170, 60),
           (162, 60), (158, 55), (150, 59), (142, 55), (140, 50), (135, 45),
           (130, 42), (127, 40), (126, 38), (122, 38), (120, 32), (115, 25),
           (110, 20), (108, 18), (105, 10), (103, 8), (100, 8), (98, 10),
           (95, 16), (92, 21), (89, 22), (86, 20), (82, 17), (80, 15),
           (77, 8), (75, 12), (72, 20), (68, 23), (65, 25), (61, 25),
           (57, 26), (52, 28), (50, 30), (48, 30), (44, 29), (40, 28),
           (38, 30), (36, 36), (32, 36), (28, 36), (23, 36), (19, 40),
           (15, 38), (12, 42), (8, 44), (3, 43), (0, 40), (-2, 37),
           (-6, 36), (-9, 37), (-10, 36)]
BORNEO = [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (113, -3),
          (110, -2), (109, 1)]
SUMATRA = [(95, 5), (100, 0), (104, -3), (106, -6), (103, -5), (100, -1),
           (95, 5)]
NEW_GUINEA = [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9),
              (146, -8), (141, -8), (136, -4), (131, -1)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
         (141, 41), (143, 43), (145, 44), (142, 42), (140, 38), (138, 35),
         (136, 33), (133, 34), (131, 32), (130, 31)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-2, 57), (0, 53), (1, 51), (-5, 50)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33),
             (129, -32), (132, -32), (135, -35), (137, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20),
             (113, -22)]
NEW_ZEALAND = [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38),
               (174, -41), (171, -44), (167, -45)]
CONTINENTS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EURASIA,
              BORNEO, SUMATRA, NEW_GUINEA, JAPAN, UK, AUSTRALIA,
              NEW_ZEALAND]

# (number, label, place, lon, lat)
CITIES = [
    (1, "KYIV", "UKRAINE", 30.5, 50.5),
    (2, "BEIJING", "CHINA", 116.4, 39.9),
    (3, "GAZA", "PALESTINE", 34.5, 31.5),
    (4, "CAPE TOWN", "S. AFRICA", 18.4, -33.9),
    (5, "SAN SALVADOR", "EL SALVADOR", -89.2, 13.7),
    (6, "WASHINGTON", "USA", -77.0, 38.9),
]

# UTC timeline: (time, event). All times are real Reuters timestamps, 3 Dec.
TIMELINE = [
    ("00:35", "Japan services growth slows to six-month low"),
    ("02:48", "UAE quits the Sudan Quad group"),
    ("03:42", "Japan on alert after China air patrols"),
    ("05:13", "Indonesia to cut state firms to 70"),
    ("06:36", "Malaysia ex-PM Muhyiddin acquitted"),
    ("07:02", "Ukraine launches hundreds of drones"),
    ("08:07", "Russian strike on Kyiv mall kills four"),
]

# 4 small boxes: (kicker, headline, body)
BOXES = [
    ("CHINA · NORTH KOREA", "XI AND KIM DRAW CLOSER",
     "Beijing and Pyongyang to deepen ties; Xi pledges support."),
    ("UNITED STATES", "EPSTEIN BILL PASSES",
     "States and victims may sue for the files; now to Trump."),
    ("MIDDLE EAST", "US CLEARS SYRIA AID",
     "Trump authorises aid as ties normalise with Damascus."),
    ("BUSINESS & TECH", "FORD RECALLS 704,000",
     "Carbon-monoxide leak risk; Nvidia chief faces Congress."),
]

# 21 one-line briefs: (place tag, text). Left column 11, right column 10.
BRIEFS_L = [
    ("WASHINGTON", "Supreme Court weighs bans on AR-15-style rifles."),
    ("LOS ANGELES", "Record storm floods Southern California."),
    ("TEXAS", "Fort Hood shooter's execution set for December 5."),
    ("SANTA FE", "New Mexico sues Musk, xAI over Grok abuse images."),
    ("SAN SALVADOR", "Mass trial of 500+ Barrio 18 suspects opens."),
    ("MEXICO CITY", "Mexico seeks lower US tariffs on autos, metals."),
    ("BRUSSELS", "Rubio warns Ukraine war could spread into NATO."),
    ("KYIV", "Mall strike kills 4 after two days of deadly attacks."),
    ("TALLINN", "Estonia shuts all road borders with Russia."),
    ("ROME", "Italy services contract for first time in six months."),
    ("PARIS", "French PM moves to pass budget without a vote."),
]
BRIEFS_R = [
    ("RIYADH", "Houthi missile debris injures four in the capital."),
    ("VATICAN", "Pope condemns settler attacks on West Bank churches."),
    ("ABU DHABI", "UAE quits the Quad group working on Sudan."),
    ("KINSHASA", "Congo begins Ebola vaccine trials; 6,000+ dead."),
    ("ATLANTIC", "100+ feared dead on migrant boat off Mauritania."),
    ("TOKYO", "Japan on alert as China flies patrols near Senkaku."),
    ("BEIJING", "China forms a specialty chemicals state firm."),
    ("KUALA LUMPUR", "Ex-PM Muhyiddin acquitted of sedition."),
    ("JAKARTA", "Indonesia to cut state firms from 1,000 to 70."),
    ("JAYAPURA", "Papua unrest leaves at least 10 dead."),
]

TICKER = ("ALSO · PNG rejects Bougainville bid · 112 bodies in Cape Town "
          "probe · Gaza tents flood · $26bn bid for Northern Star · "
          "Hasina defers return")

FOOTER = ("Headlines of Thursday 3 December 2026 · Sources: Reuters, AP, "
          "AFP, CNN, Berkshire Hathaway · 32 stories · 8 regions · "
          "Made for make.fun — news-image-20261203")


def project(lon, lat, x0, y0, mw, mh):
    return (x0 + (lon + 180.0) / 360.0 * mw,
            y0 + (90.0 - lat) / 180.0 * mh)


def draw_map(d, x0, y0, mw, mh):
    d.rectangle([x0, y0, x0 + mw, y0 + mh], fill=MAP_BG)
    # graticule
    for lon in (-120, -60, 0, 60, 120):
        x = x0 + (lon + 180.0) / 360.0 * mw
        d.line([(x, y0), (x, y0 + mh)], fill=(213, 220, 224), width=1)
    for lat in (60, 30, 0, -30):
        y = y0 + (90.0 - lat) / 180.0 * mh
        d.line([(x0, y), (x0 + mw, y)], fill=(213, 220, 224), width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat, x0, y0, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # numbered dots
    num_f = sans_b(10)
    for num, _label, _place, lon, lat in CITIES:
        cx, cy = project(lon, lat, x0, y0, mw, mh)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((cx, cy), str(num), font=num_f, fill=(255, 255, 255),
               anchor="mm")


def draw_buffett(d, x0, y0, x1, y1):
    """Simple navy silhouette portrait."""
    cx = (x0 + x1) // 2
    # The figure is compressed vertically (x0.80 about the base) so the
    # head stays inside the panel: uncompressed, the hair tops out at
    # y1-86, 14px above the panel top edge. A plain downward shift cannot
    # fix it -- the shoulders would run into the caption below.
    def Y(off):
        return y1 - round(off * 0.80)
    d.rectangle([x0, y0, x1, y1], fill=PANEL)
    # shoulders
    d.polygon([(cx - 52, y1), (cx - 34, Y(34)), (cx - 12, Y(42)),
               (cx + 12, Y(42)), (cx + 34, Y(34)), (cx + 52, y1)],
              fill=NAVY)
    # shirt + tie
    d.polygon([(cx - 12, Y(42)), (cx, Y(26)), (cx + 12, Y(42))],
              fill=(255, 255, 255))
    d.polygon([(cx - 4, Y(30)), (cx + 4, Y(30)), (cx, Y(12))],
              fill=RED)
    # neck + head
    d.rectangle([cx - 9, Y(52), cx + 9, Y(40)], fill=NAVY)
    d.ellipse([cx - 17, Y(84), cx + 17, Y(48)], fill=NAVY)
    # hair sweep
    d.arc([cx - 17, Y(86), cx + 17, Y(56)], 180, 360, fill=(255, 255, 255),
          width=2)


def draw_kyiv(d, x0, y0, x1, y1):
    """Skyline with a golden dome, smoke, and two drones."""
    d.rectangle([x0, y0, x1, y1], fill=SKY)
    base = y1
    # buildings, left to right
    heights = [34, 52, 44, 58, 58, 40, 30]
    bw = (x1 - x0) // 7
    for i, h in enumerate(heights):
        bx0 = x0 + i * bw + 3
        bx1 = x0 + (i + 1) * bw - 3
        d.rectangle([bx0, base - h, bx1, base], fill=DARK)
        # windows
        for wy in range(base - h + 6, base - 6, 10):
            for wx in range(bx0 + 4, bx1 - 4, 9):
                d.rectangle([wx, wy, wx + 3, wy + 4], fill=(200, 205, 210))
    # golden dome on the domed building (index 3, tied tallest). The
    # dome sits 8px lower than before so it stays inside the panel:
    # the building top is only 5px below the panel top edge, so the
    # spire is shortened to fit (top at dome_y-12, not dome_y-20).
    cx = x0 + 3 * bw + bw // 2
    dome_y = base - 58
    d.rectangle([cx - 2, dome_y - 13, cx + 2, dome_y], fill=GOLD)
    d.ellipse([cx - 12, dome_y - 12, cx + 12, dome_y + 6], fill=GOLD)
    d.line([(cx, dome_y - 12), (cx, dome_y - 6)], fill=GOLD, width=2)
    # smoke from the building next to the dome; kept inside the panel
    # (top puff must stay below the panel top edge, y0, so it cannot
    # reach the timeline panel above)
    sx = x0 + 4 * bw + bw // 2
    for i, r in enumerate((6, 8, 10)):
        d.ellipse([sx - r, base - 34 - i * 12 - r, sx + r,
                   base - 34 - i * 12 + r], fill=(170, 172, 176))
    # two drones
    for dx, dy in ((x0 + 40, y0 + 16), (x1 - 46, y0 + 26)):
        d.line([(dx - 6, dy), (dx + 6, dy)], fill=INK, width=2)
        d.line([(dx, dy - 6), (dx, dy + 6)], fill=INK, width=2)


def draw_beijing(d, x0, y0, x1, y1):
    """Great Hall silhouette with the Chinese and North Korean flags."""
    d.rectangle([x0, y0, x1, y1], fill=PANEL)
    base = y1
    # hall: red-brown body, gold roof, white columns
    hall_x0, hall_x1 = x0 + 46, x1 - 46
    d.polygon([(hall_x0 - 8, base - 40), (hall_x1 + 8, base - 40),
               (hall_x1 - 6, base - 52), (hall_x0 + 6, base - 52)],
              fill=GOLD)
    d.rectangle([hall_x0, base - 40, hall_x1, base], fill=(122, 32, 28))
    for i in range(6):
        cx = hall_x0 + 12 + i * ((hall_x1 - hall_x0 - 24) // 5)
        d.rectangle([cx - 2, base - 38, cx + 2, base - 2],
                    fill=(240, 235, 220))
    # flag poles
    for fx in (x0 + 22, x1 - 22):
        d.line([(fx, y0 + 12), (fx, base - 6)], fill=INK, width=2)
    # China flag (left): red field, one big + four small gold stars
    fx = x0 + 22
    d.rectangle([fx, y0 + 12, fx + 34, y0 + 30], fill=(222, 41, 16))
    d.ellipse([fx + 4, y0 + 15, fx + 11, y0 + 22], fill=GOLD)
    for sx, sy in ((14, 14), (19, 13), (21, 17), (17, 20)):
        d.ellipse([fx + sx, y0 + sy, fx + sx + 3, y0 + sy + 3], fill=GOLD)
    # North Korea flag (right): blue-white-red-white-blue bands
    fx = x1 - 22 - 34
    d.rectangle([fx, y0 + 12, fx + 34, y0 + 16], fill=(45, 90, 160))
    d.rectangle([fx, y0 + 16, fx + 34, y0 + 19], fill=(255, 255, 255))
    d.rectangle([fx, y0 + 19, fx + 34, y0 + 25], fill=(222, 41, 16))
    d.rectangle([fx, y0 + 25, fx + 34, y0 + 28], fill=(255, 255, 255))
    d.rectangle([fx, y0 + 28, fx + 34, y0 + 30], fill=(45, 90, 160))
    d.ellipse([fx + 4, y0 + 20, fx + 10, y0 + 24], fill=(255, 255, 255))


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    d.line([(M, 8), (W - M, 8)], fill=INK, width=3)
    d.line([(M, 13), (W - M, 13)], fill=INK, width=1)
    d.text((M, 16), "THE WORLD", font=serif_b(56), fill=INK)
    d.text((W - M, 16), "THURSDAY", font=sans_b(19), fill=INK, anchor="ra")
    d.text((W - M, 40), "3 DECEMBER 2026", font=serif_b(23), fill=INK,
           anchor="ra")
    d.text((W - M, 66), "ONE DAY · ONE IMAGE", font=sans(11), fill=GRAY,
           anchor="ra")
    stats = ("Thursday 3 December 2026 — 32 dated stories, 8 regions, "
             "3 illustrated, map, UTC timeline")
    d.text((W // 2, 74), stats, font=sans_b(13), fill=INK, anchor="ma")
    d.line([(M, 96), (W - M, 96)], fill=INK, width=1)

    # ---- lead: Buffett --------------------------------------------------
    d.text((M, 102), "OBITUARY · THE ORACLE OF OMAHA", font=sans_b(13),
           fill=RED)
    d.text((M, 120), "BUFFETT DIES AT 96", font=serif_b(42), fill=INK)
    deck = wrap(d, "He built Berkshire Hathaway from a textile mill into "
                   "an empire — then gave most of it away.",
                serif(17), 620)
    y = draw_lines(d, M, 168, deck, serif(17), INK, 21)
    body = wrap(d, "Berkshire said its chairman emeritus “passed away "
                   "peacefully” on 1 December, aged 96. Tributes poured "
                   "in worldwide.", sans(15), 620)
    y = draw_lines(d, M, y + 6, body, sans(15), INK, 19)
    d.text((M, y + 6), "“Kindness — offered when it is not owed.”",
           font=serif(15), fill=INK)

    # 96 panel
    px0, px1, py0, py1 = 668, W - M, 102, 292
    d.rectangle([px0, py0, px1, py1], fill=NAVY)
    cx = (px0 + px1) // 2
    d.text((cx, 168), "96", font=serif_b(120), fill=(255, 255, 255),
           anchor="mm")
    d.text((cx, 232), "1930 – 2026", font=sans_b(20), fill=GOLD, anchor="ma")
    d.text((cx, 256), "NET WORTH $160bn", font=sans_b(17),
           fill=(255, 255, 255), anchor="ma")
    d.text((cx, 278), "ORACLE OF OMAHA", font=sans(12), fill=(201, 205, 210),
           anchor="ma")

    # ---- Ukraine --------------------------------------------------------
    d.line([(M, 300), (W - M, 300)], fill=RULE, width=1)
    d.text((M, 308), "WAR IN UKRAINE", font=sans_b(13), fill=RED)
    d.text((M, 324), "RUSSIAN STRIKES KILL 24 ACROSS UKRAINE",
           font=serif_b(30), fill=INK)
    ubody = wrap(d, "Missiles and drones hit Kyiv and Kharkiv; the German "
                    "embassy in Kyiv is damaged. NATO allies are split "
                    "over shooting down Russian missiles — the US warns "
                    "the war could spread into NATO territory.",
                 sans(15), CW)
    draw_lines(d, M, 360, ubody, sans(15), INK, 19)

    # ---- 4 small boxes ---------------------------------------------------
    box_w = 236
    gap = 8
    by = 400
    for i, (kicker, head, body_txt) in enumerate(BOXES):
        bx = M + i * (box_w + gap)
        d.line([(bx, by), (bx + box_w, by)], fill=RED, width=2)
        d.text((bx, by + 6), kicker, font=sans_b(11), fill=RED)
        hlines = wrap(d, head, serif_b(14), box_w)
        assert len(hlines) == 1, "box headline wrapped: %r" % head
        hy = draw_lines(d, bx, by + 22, hlines, serif_b(14), INK, 18)
        blines = wrap(d, body_txt, sans(12), box_w)
        draw_lines(d, bx, hy + 2, blines, sans(12), INK, 14)

    # ---- map + timeline --------------------------------------------------
    my = 490
    d.text((M, my), "WHERE IT HAPPENED · 6 PLACES ON THE MAP",
           font=sans_b(12), fill=RED)
    d.text((548, my), "THE DAY IN UTC · AS OF 09:00", font=sans_b(12),
           fill=RED)
    py = 508
    ph = 164
    # map panel
    d.rectangle([M, py, 540, py + ph], outline=RULE, width=1, fill=PANEL)
    map_x, map_y, map_w, map_h = M + 8, py + 8, 300, 148
    draw_map(d, map_x, map_y, map_w, map_h)
    # legend
    lx = map_x + map_w + 12
    ly = py + 10
    leg_f = sans_b(12)
    for num, label, place, _lon, _lat in CITIES:
        d.ellipse([lx, ly + 2, lx + 12, ly + 14], fill=RED)
        d.text((lx + 6, ly + 8), str(num), font=sans_b(9),
               fill=(255, 255, 255), anchor="mm")
        d.text((lx + 20, ly), "%d  %s" % (num, label), font=leg_f, fill=INK)
        d.text((lx + 20, ly + 13), "     %s" % place, font=sans(10),
               fill=GRAY)
        ly += 24
    # timeline panel
    d.rectangle([548, py, W - M, py + ph], outline=RULE, width=1, fill=PANEL)
    ty = py + 10
    for t, ev in TIMELINE:
        d.text((560, ty), t, font=sans_b(12), fill=RED)
        d.text((604, ty), ev, font=sans(12), fill=INK)
        ty += 22

    # ---- illustrations ---------------------------------------------------
    iy = 680
    ih = 92
    panels = [
        (draw_buffett, "THE ORACLE, 1930–2026"),
        (draw_kyiv, "KYIV UNDER FIRE"),
        (draw_beijing, "BEIJING: FIRST STATE VISIT"),
    ]
    pw = 316
    for i, (fn, caption) in enumerate(panels):
        x0 = M + i * (pw + 10)
        x1 = x0 + pw
        d.rectangle([x0, iy, x1, iy + ih], outline=RULE, width=1)
        fn(d, x0 + 1, iy + 1, x1 - 1, iy + ih - 20)
        d.text(((x0 + x1) // 2, iy + ih - 15), caption, font=sans_b(11),
               fill=INK, anchor="ma")

    # ---- briefs -----------------------------------------------------------
    d.text((M, 796), "IN BRIEF — 21 MORE STORIES FROM 8 REGIONS",
           font=sans_b(12), fill=RED)
    col_w = 476
    brief_f, _ = fit_font(d, max(
        ("%s — %s" % (t, s) for t, s in BRIEFS_L + BRIEFS_R),
        key=lambda s: d.textlength(s, font=sans(13))), 13, col_w)
    # re-check every brief at the chosen size with bold tags
    tag_f = sans_b(brief_f.size)
    for tag, txt in BRIEFS_L + BRIEFS_R:
        w = (d.textlength(tag + " — ", font=tag_f)
             + d.textlength(txt, font=brief_f))
        assert w <= col_w, "brief too wide: %s — %s (%.0f)" % (tag, txt, w)
    byy = 814
    for col_x, items in ((M, BRIEFS_L), (520, BRIEFS_R)):
        yy = byy
        for tag, txt in items:
            d.text((col_x, yy), tag + " — ", font=tag_f, fill=RED)
            tx = col_x + d.textlength(tag + " — ", font=tag_f)
            d.text((tx, yy), txt, font=brief_f, fill=INK)
            yy += 15
    brief_bottom = byy + 11 * 15

    # ---- ticker + footer --------------------------------------------------
    ty0 = 986
    d.rectangle([M, ty0, W - M, ty0 + 20], fill=NAVY)
    tick_f, _ = fit_font(d, TICKER, 12, CW - 16)
    d.text((W // 2, ty0 + 10), TICKER, font=tick_f,
           fill=(255, 255, 255), anchor="mm")
    foot_f, _ = fit_font(d, FOOTER, 11, CW)
    d.text((W // 2, 1008), FOOTER, font=foot_f, fill=GRAY, anchor="ma")

    assert brief_bottom <= 982, "briefs overflow: %d" % brief_bottom
    out = Path(__file__).resolve().parent.parent / "entry.png"
    img.save(out, optimize=True)
    print("wrote %s (%d bytes)" % (out, out.stat().st_size))
    print("sections: masthead<=96 lead<=292 ukraine<=392 boxes<=482 "
          "map<=672 illus<=772 briefs<=%d ticker<=1006 footer<=1025"
          % brief_bottom)


if __name__ == "__main__":
    build()
