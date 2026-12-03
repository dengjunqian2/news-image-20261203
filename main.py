#!/usr/bin/env python3
"""News-image v3: one-day world news front page for 3 December 2026.
Draws everything with PIL from data written in this file. No network,
no clock, no randomness: two runs produce byte-identical output.
Writes entry.png (1024x1024, <=1 MiB) to $MAKEFUN_OUTPUT_DIR or /output.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (253, 252, 248)
INK = (17, 17, 17)
RED = (166, 25, 46)
DARKRED = (122, 16, 32)
BLUE = (24, 62, 110)
GREY = (90, 90, 86)
LIGHTGREY = (210, 208, 200)
RULE = (60, 60, 58)
SKY = (16, 32, 64)
SEA = (214, 231, 240)
LAND = (232, 226, 205)
GOLD = (176, 132, 52)

AS_OF = "15:00 UTC"
DATE_LINE = "THURSDAY, 3 DECEMBER 2026"
STORY_COUNT = 45

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        try:
            _font_cache[key] = ImageFont.truetype(path, size)
        except Exception:
            _font_cache[key] = ImageFont.load_default()
    return _font_cache[key]


def serif(size, bold=False):
    return font(SERIF_B if bold else SERIF, size)


def sans(size, bold=False):
    return font(SANS_B if bold else SANS, size)


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w px."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, max_w, text, fnt, fill=INK, leading=None):
    """Draw wrapped paragraph; returns y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.32)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def para_lines(draw, text, fnt, max_w):
    return wrap(draw, text, fnt, max_w)


def hline(draw, x0, x1, y, fill=RULE, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def box_outline(draw, rect, fill=None, outline=RULE, width=1):
    draw.rectangle(rect, fill=fill, outline=outline, width=width)


def kicker(draw, x, y, text, size=13, fill=RED):
    f = sans(size, bold=True)
    draw.text((x, y), text, font=f, fill=fill)
    return f


def fit_check(draw, label, n_lines, max_lines):
    if n_lines > max_lines:
        print("OVERFLOW %s: %d lines > %d allowed" % (label, n_lines, max_lines),
              file=sys.stderr)


# ---------------------------------------------------------------- masthead
def draw_masthead(d):
    name = "THE WORLD IN ONE PAGE"
    f = serif(40, bold=True)
    w = d.textlength(name, font=f)
    d.text(((W - w) / 2, 6), name, font=f, fill=INK)
    # dateline row
    f2 = sans(13, bold=True)
    d.text((20, 58), DATE_LINE, font=f2, fill=INK)
    right = "AS OF %s  ·  %d STORIES" % (AS_OF, STORY_COUNT)
    rw = d.textlength(right, font=f2)
    d.text((W - 20 - rw, 58), right, font=f2, fill=INK)
    # centre motto
    motto = "ONE DAY  ·  EVERY REGION  ·  EVERY FIELD"
    f3 = sans(11)
    mw = d.textlength(motto, font=f3)
    d.text(((W - mw) / 2, 59), motto, font=f3, fill=GREY)
    hline(d, 20, W - 20, 82, fill=INK, width=3)
    hline(d, 20, W - 20, 87, fill=INK, width=1)


# ---------------------------------------------------------------- lead panel
def panel_kyiv(w, h):
    """Kyiv skyline at dawn with smoke column. All art inside the panel."""
    img = Image.new("RGB", (w, h), SKY)
    d = ImageDraw.Draw(img)
    # dawn band
    d.rectangle([0, h - 78, w, h], fill=(58, 48, 66))
    d.rectangle([0, h - 78, w, h - 74], fill=(214, 120, 60))
    # distant towers
    d.rectangle([28, h - 150, 62, h - 78], fill=(30, 44, 78))
    d.rectangle([78, h - 132, 104, h - 78], fill=(26, 40, 72))
    d.rectangle([300, h - 158, 340, h - 78], fill=(28, 42, 76))
    d.rectangle([348, h - 138, 372, h - 78], fill=(24, 38, 70))
    # near blocks
    d.rectangle([0, h - 118, 96, h], fill=(12, 20, 40))
    d.rectangle([120, h - 104, 210, h], fill=(14, 24, 46))
    d.rectangle([232, h - 126, 330, h], fill=(12, 20, 40))
    d.rectangle([352, h - 110, w, h], fill=(14, 24, 46))
    # lit windows
    for (wx, wy) in [(12, h - 108), (34, h - 96), (56, h - 108), (132, h - 94),
                     (156, h - 82), (180, h - 96), (244, h - 116), (268, h - 100),
                     (292, h - 112), (362, h - 100), (386, h - 88)]:
        d.rectangle([wx, wy, wx + 6, wy + 8], fill=(232, 176, 84))
    # fire glow on the mall roof (right of centre), kept inside the panel
    cx, cy = 252, h - 96
    d.ellipse([cx - 46, cy - 16, cx + 46, cy + 10], fill=(214, 90, 40))
    d.ellipse([cx - 32, cy - 10, cx + 32, cy + 8], fill=(232, 130, 50))
    d.ellipse([cx - 18, cy - 6, cx + 18, cy + 6], fill=(246, 176, 70))
    # flame tongues on the roof line
    for fx in (cx - 30, cx - 8, cx + 16):
        d.polygon([(fx - 7, cy + 2), (fx, cy - 14), (fx + 7, cy + 2)],
                  fill=(246, 176, 70))
    d.rectangle([cx - 40, cy - 3, cx + 40, cy + 2], fill=(246, 176, 70))
    # smoke column, top kept at least 10 px below the panel top
    sx = cx + 6
    for (sy, sw) in [(cy - 20, 22), (cy - 36, 28), (cy - 50, 34)]:
        d.ellipse([sx - sw // 2, sy - 10, sx + sw // 2, sy + 10], fill=(120, 118, 114))
    # caption strip inside the panel
    d.rectangle([0, h - 24, w, h], fill=(0, 0, 0))
    d.text((10, h - 21), "KYIV, 06:50 UTC — SMOKE OVER OBOLON",
           font=sans(11, bold=True), fill=(255, 255, 255))
    return img


def draw_lead(d):
    x0, x1 = 20, 600
    y = 96
    kicker(d, x0, y, "UKRAINE — THE DAY'S TOP STORY", size=13)
    y += 22
    head = "KYIV MALL HIT AS 25 DIE ACROSS UKRAINE"
    f = serif(30, bold=True)
    lines = para_lines(d, head, f, x1 - x0)
    for ln in lines:
        d.text((x0, y), ln, font=f, fill=INK)
        y += 38
    y += 2
    deck = ("A missile hits the roof of a shopping centre in Obolon; four "
            "are killed and 26 hurt. Strikes across the country kill at "
            "least 25 and damage the German embassy.")
    y = para(d, x0, y, x1 - x0, deck, serif(13), leading=18)
    y += 6
    hline(d, x0, x1, y, fill=LIGHTGREY, width=1)
    y += 8
    sub1 = "Rubio warns the war risks spreading into NATO territory."
    sub2 = "Dec. 4 declared a day of mourning in Kyiv."
    y = para(d, x0, y, x1 - x0, sub1, sans(12, bold=True), fill=DARKRED, leading=16)
    y = para(d, x0, y, x1 - x0, sub2, sans(12), leading=16)
    # lead panel
    panel = panel_kyiv(392, 200)
    d._image.paste(panel, (612, 96))


# ---------------------------------------------------------------- mini panels
def panel_tanker(w, h):
    """Oil tanker on a grey sea under a pale sky."""
    img = Image.new("RGB", (w, h), (196, 208, 216))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 26], fill=(232, 224, 200))
    d.ellipse([w - 52, 4, w - 26, 30], fill=(240, 196, 90))
    # sea
    d.rectangle([0, 30, w, h], fill=(52, 86, 110))
    for yy in (36, 44, 52):
        d.line([(0, yy), (w, yy)], fill=(86, 124, 148), width=2)
    # hull
    d.polygon([(18, 44), (w - 20, 44), (w - 34, 58), (34, 58)], fill=(24, 24, 26))
    d.rectangle([18, 38, w - 20, 46], fill=(166, 25, 46))
    # superstructure + funnel
    d.rectangle([w - 86, 22, w - 44, 40], fill=(232, 232, 226))
    d.rectangle([w - 66, 12, w - 54, 22], fill=(24, 24, 26))
    for wx in (30, 52, 74, 96, 118, 140, 162, 184):
        d.rectangle([wx, 48, wx + 8, 54], fill=(232, 232, 226))
    d.rectangle([0, h - 16, w, h], fill=(0, 0, 0))
    d.text((8, h - 14), "STRAIT OF HORMUZ — TANKER HIT BY A MINE",
           font=sans(9, bold=True), fill=(255, 255, 255))
    return img


def panel_chart(w, h):
    """Berkshire line chart rising after the death was announced."""
    img = Image.new("RGB", (w, h), (248, 246, 238))
    d = ImageDraw.Draw(img)
    # grid
    for gy in (14, 26, 38, 50):
        d.line([(34, gy), (w - 8, gy)], fill=(222, 218, 206), width=1)
    # axes
    d.line([(34, 8), (34, h - 22)], fill=GREY, width=1)
    d.line([(34, h - 22), (w - 8, h - 22)], fill=GREY, width=1)
    # line: flat, dip, rise
    pts = [(34, 40), (70, 40), (106, 42), (142, 46), (178, 44), (214, 36),
           (250, 30), (286, 24), (w - 8, 18)]
    d.line(pts, fill=DARKRED, width=3, joint="curve")
    for (px, py) in pts[::3]:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=DARKRED)
    d.text((38, h - 20), "MON", font=sans(8), fill=GREY)
    d.text((140, h - 20), "TUE", font=sans(8), fill=GREY)
    d.text((238, h - 20), "WED", font=sans(8), fill=GREY)
    d.text((w - 74, 8), "BRK.B +", font=sans(10, bold=True), fill=DARKRED)
    d.rectangle([0, h - 16, w, h], fill=(0, 0, 0))
    d.text((8, h - 14), "BERKSHIRE STEADIES AFTER BUFFETT, 96",
           font=sans(9, bold=True), fill=(255, 255, 255))
    return img


def panel_nepal(w, h):
    """Himalaya peaks above flood water."""
    img = Image.new("RGB", (w, h), (168, 196, 220))
    d = ImageDraw.Draw(img)
    # sky + sun
    d.ellipse([w - 46, 4, w - 22, 28], fill=(240, 210, 120))
    # far peaks
    d.polygon([(0, 44), (52, 8), (104, 44)], fill=(120, 140, 168))
    d.polygon([(80, 44), (140, 2), (200, 44)], fill=(100, 122, 152))
    d.polygon([(180, 44), (240, 12), (300, 44)], fill=(120, 140, 168))
    # snow caps
    d.polygon([(44, 16), (52, 8), (60, 16), (56, 20), (48, 20)], fill=(255, 255, 255))
    d.polygon([(130, 12), (140, 2), (150, 12), (146, 16), (134, 16)], fill=(255, 255, 255))
    d.polygon([(232, 20), (240, 12), (248, 20), (244, 23), (236, 23)], fill=(255, 255, 255))
    # near ridge
    d.polygon([(0, 46), (90, 26), (180, 46), (260, 28), (w, 46), (w, h), (0, h)],
              fill=(52, 74, 58))
    # flood water band (visible above the caption strip)
    d.rectangle([0, h - 30, w, h - 16], fill=(46, 92, 130))
    d.line([(0, h - 26), (w, h - 26)], fill=(140, 190, 220), width=2)
    d.line([(0, h - 20), (w, h - 20)], fill=(110, 160, 200), width=2)
    d.rectangle([0, h - 16, w, h], fill=(0, 0, 0))
    d.text((8, h - 14), "NEPAL — 3,915 MISSING IN FLOODS DECLARED DEAD",
           font=sans(9, bold=True), fill=(255, 255, 255))
    return img


# ---------------------------------------------------------------- row 2 boxes
def draw_row2_box(d, x0, x1, y, kick, head, body_lines, panel_img, max_body=3):
    """A box with a mini-panel on top, a headline and short body lines."""
    w = x1 - x0
    d._image.paste(panel_img, (x0, y))
    yy = y + panel_img.height + 6
    kicker(d, x0, yy, kick, size=11)
    yy += 16
    f = serif(15, bold=True)
    for ln in para_lines(d, head, f, w):
        d.text((x0, yy), ln, font=f, fill=INK)
        yy += 19
    yy += 2
    fit_check(d, kick, len(body_lines), max_body)
    fb = sans(11)
    for ln in body_lines:
        for sub in para_lines(d, ln, fb, w):
            d.text((x0, yy), sub, font=fb, fill=INK)
            yy += 14
    return yy


def draw_row2(d):
    y = 300
    pw, ph = 328, 60
    draw_row2_box(
        d, 20, 348, y, "IRAN — THE STRAIT",
        "Tanker hits a mine in Hormuz",
        ["Tanker catches fire leaving the strait.",
         "Tehran vows to break the US blockade.",
         "Nvidia chips trained an Iran satellite AI."],
        panel_tanker(pw, ph))
    draw_row2_box(
        d, 356, 684, y, "BUFFETT — 1930–2026",
        "The Oracle dies at 96",
        ["Berkshire: Buffett died peacefully Tuesday.",
         "Tributes pour in; shares rise next day.",
         "Succession settled: Abel runs it, Howard chairs it."],
        panel_chart(pw, ph))
    draw_row2_box(
        d, 692, 1004, y, "NEPAL — AFTER THE FLOODS",
        "3,915 missing declared dead",
        ["Nepal declares 3,915 missing flood dead.",
         "Death toll reaches 5,366, nearly double.",
         "Families can now claim relief at last."],
        panel_nepal(pw, ph))


# ---------------------------------------------------------------- map strip
# Rough continent outlines in (lon, lat). Schematic only.
CONTINENTS = [
    # North America
    [(-168, 66), (-158, 71), (-140, 70), (-130, 58), (-124, 48), (-122, 38),
     (-114, 30), (-106, 24), (-97, 26), (-90, 21), (-86, 16), (-80, 9),
     (-77, 8), (-82, 26), (-76, 34), (-70, 42), (-66, 45), (-60, 47),
     (-55, 52), (-60, 58), (-68, 58), (-78, 62), (-88, 66), (-95, 69),
     (-110, 68), (-125, 70), (-145, 70), (-160, 70), (-168, 66)],
    # South America
    [(-78, 8), (-72, 12), (-64, 11), (-58, 6), (-52, 5), (-50, 0),
     (-44, -3), (-38, -5), (-34, -8), (-38, -16), (-40, -22), (-48, -28),
     (-54, -34), (-58, -38), (-66, -40), (-70, -46), (-72, -52), (-70, -54),
     (-66, -48), (-64, -42), (-70, -30), (-70, -18), (-76, -14), (-80, -6),
     (-80, 0), (-78, 8)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (4, 52), (8, 55), (8, 58),
     (12, 56), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (24, 66),
     (20, 70), (28, 71), (32, 70), (40, 68), (44, 66), (40, 60), (36, 56),
     (30, 52), (28, 46), (24, 44), (20, 40), (16, 38), (12, 44), (8, 44),
     (3, 42), (-1, 38), (-6, 36), (-10, 36)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (12, 34), (20, 32), (30, 31), (32, 28),
     (34, 22), (38, 18), (42, 12), (48, 11), (51, 10), (46, 4), (42, -2),
     (40, -8), (38, -14), (34, -20), (32, -26), (28, -32), (20, -35),
     (16, -32), (14, -24), (12, -16), (10, -8), (8, -2), (4, 4), (-4, 5),
     (-8, 5), (-12, 8), (-16, 12), (-17, 16), (-16, 22), (-14, 28), (-10, 32),
     (-6, 35)],
    # Asia
    [(40, 68), (50, 70), (60, 70), (70, 72), (80, 73), (90, 75), (100, 76),
     (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69),
     (170, 67), (178, 65), (170, 60), (162, 58), (156, 52), (150, 46),
     (142, 42), (140, 38), (135, 34), (128, 34), (122, 32), (120, 28),
     (114, 22), (108, 16), (104, 10), (100, 8), (96, 10), (92, 16),
     (88, 22), (84, 20), (80, 14), (78, 8), (74, 12), (70, 18), (66, 24),
     (62, 25), (58, 26), (54, 26), (50, 28), (48, 30), (44, 30), (40, 32),
     (36, 36), (36, 40), (40, 44), (40, 50), (36, 56), (40, 60), (40, 68)],
    # Oceania
    [(114, -22), (118, -20), (124, -14), (130, -12), (136, -12), (142, -11),
     (146, -14), (150, -20), (152, -26), (150, -32), (146, -38), (142, -38),
     (138, -35), (134, -32), (130, -32), (126, -32), (122, -34), (118, -34),
     (114, -30), (114, -22)],
]

PINS = [
    ("1", 30.5, 50.5, "Kyiv — mall strike"),
    ("2", 56.5, 26.5, "Hormuz — tanker mine"),
    ("3", 85.3, 27.7, "Kathmandu — floods toll"),
    ("4", 34.5, 31.5, "Gaza — tents flooded"),
    ("5", 29.0, 41.0, "Istanbul — freighter ashore"),
    ("6", 18.4, -33.9, "Cape Town — 112 bodies"),
    ("7", 155.0, -6.0, "Bougainville — bid rejected"),
    ("8", -77.0, 38.9, "Washington — Epstein bill"),
]


def panel_ship(w, h):
    """Freighter aground in a storm, tilted on the shore."""
    img = Image.new("RGB", (w, h), (150, 170, 186))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 22], fill=(90, 100, 116))
    # rain streaks
    for rx in range(12, w, 26):
        d.line([(rx, 2), (rx - 6, 20)], fill=(200, 208, 216), width=2)
    # sea
    d.rectangle([0, 22, w, h], fill=(48, 84, 108))
    for yy in (30, 38, 46):
        d.line([(0, yy), (w, yy)], fill=(96, 132, 156), width=2)
    # shore
    d.polygon([(w - 150, h), (w, h - 26), (w, h)], fill=(120, 104, 78))
    # tilted hull
    d.polygon([(60, 40), (w - 90, 30), (w - 78, 48), (76, 54)], fill=(20, 24, 30))
    d.polygon([(60, 40), (w - 90, 30), (w - 86, 36), (66, 44)], fill=(166, 25, 46))
    d.rectangle([w - 150, 14, w - 128, 32], fill=(232, 232, 226))
    d.rectangle([w - 138, 6, w - 132, 14], fill=(20, 24, 30))
    d.rectangle([0, h - 14, w, h], fill=(0, 0, 0))
    d.text((8, h - 12), "ISTANBUL — FREIGHTER DRIVEN ASHORE",
           font=sans(9, bold=True), fill=(255, 255, 255))
    return img


def panel_football(w, h):
    """A football on a striped pitch."""
    img = Image.new("RGB", (w, h), (34, 110, 52))
    d = ImageDraw.Draw(img)
    for i in range(6):
        if i % 2 == 0:
            d.rectangle([i * w // 6, 0, (i + 1) * w // 6, h], fill=(40, 126, 62))
    d.ellipse([w // 2 - 130, -70, w // 2 + 130, 60], outline=(255, 255, 255), width=2)
    d.line([(0, h - 18), (w, h - 18)], fill=(255, 255, 255), width=2)
    # ball
    bx, by, br = w // 2 + 60, h // 2 - 2, 20
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=(250, 250, 244),
              outline=(20, 20, 20), width=2)
    d.polygon([(bx, by - 8), (bx + 8, by - 2), (bx + 5, by + 7), (bx - 5, by + 7),
               (bx - 8, by - 2)], fill=(20, 20, 20))
    d.rectangle([0, h - 14, w, h], fill=(0, 0, 0))
    d.text((8, h - 12), "SPORT — BARNES SINKS UNITED 2–1",
           font=sans(9, bold=True), fill=(255, 255, 255))
    return img


def draw_map_strip(d):
    y = 456
    d.text((20, y), "WHERE IT HAPPENED — 8 PLACES ON THE MAP",
           font=sans(12, bold=True), fill=INK)
    f = sans(9)
    note = "SCHEMATIC MAP — NOT TO SCALE"
    d.text((W - 20 - d.textlength(note, font=f), y + 2), note, font=f, fill=GREY)
    my0, my1 = 478, 566
    mx0, mx1 = 20, 640
    mw, mh = mx1 - mx0, my1 - my0

    def proj(lon, lat):
        px = mx0 + (lon + 180.0) / 360.0 * mw
        py = my0 + (75.0 - lat) / 130.0 * mh
        return (px, py)

    d.rectangle([mx0, my0, mx1, my1], fill=SEA, outline=RULE, width=1)
    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=(160, 150, 120))
    # pins (small offsets separate the Kyiv / Istanbul / Gaza cluster)
    pin_dxdy = {"1": (0, -8), "4": (10, 12), "5": (-12, 8)}
    for num, lon, lat, _label in PINS:
        px, py = proj(lon, lat)
        dx, dy = pin_dxdy.get(num, (0, 0))
        px, py = px + dx, py + dy
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=(255, 255, 255),
                  width=2)
        nf = sans(9, bold=True)
        tw = d.textlength(num, font=nf)
        d.text((px - tw / 2, py - 7), num, font=nf, fill=(255, 255, 255))
    # legend: two lines under the map
    lf = sans(10)
    line1 = "  ".join("%s %s" % (n, lab) for n, _lo, _la, lab in PINS[:4])
    line2 = "  ".join("%s %s" % (n, lab) for n, _lo, _la, lab in PINS[4:])
    d.text((20, 572), line1, font=lf, fill=INK)
    d.text((20, 588), line2, font=lf, fill=INK)
    # right column panels
    d._image.paste(panel_ship(332, 60), (672, 476))
    d._image.paste(panel_football(332, 60), (672, 540))


# ---------------------------------------------------------------- timeline
TIMELINE = [
    ("02:09", "Newcastle 2–1 Man Utd"),
    ("03:19", "Berkshire shares rise"),
    ("06:02", "Arsenal held 1–1"),
    ("06:50", "Kyiv mall blast reported"),
    ("07:14", "Three bodies in rubble"),
    ("08:52", "Mall toll: 4 killed, 26 hurt"),
    ("13:40", "Second Kyiv strike"),
]


def draw_timeline(d):
    y = 612
    d.text((20, y), "THE DAY IN UTC — WHEN THE NEWS BROKE",
           font=sans(12, bold=True), fill=INK)
    ly = y + 34
    hline(d, 40, W - 40, ly, fill=RULE, width=2)
    n = len(TIMELINE)
    xs = [60 + i * (880.0 / (n - 1)) for i in range(n)]
    tf = sans(11, bold=True)
    lf = sans(9)
    for (t, label), cx in zip(TIMELINE, xs):
        d.ellipse([cx - 5, ly - 5, cx + 5, ly + 5], fill=RED,
                  outline=(255, 255, 255), width=2)
        tw = d.textlength(t, font=tf)
        d.text((cx - tw / 2, ly - 26), t, font=tf, fill=DARKRED)
        for j, ln in enumerate(para_lines(d, label, lf, 118)):
            lw = d.textlength(ln, font=lf)
            d.text((cx - lw / 2, ly + 10 + j * 12), ln, font=lf, fill=INK)


# ---------------------------------------------------------------- region boxes
REGIONS = [
    ("MIDDLE EAST", [
        "Houthi debris injures four in Riyadh",
        "Rain floods tents of displaced in Gaza",
        "UN urges end to Israel presence",
        "Eisenkot set to unseat Netanyahu",
        "Syria embassy reopens in Ankara",
    ]),
    ("ASIA-PACIFIC", [
        "Kim ends first state visit to China",
        "China patrols as Japan tensions rise",
        "Pentagon confirms China space test",
        "India expands its legislatures",
        "Freighter ashore off Istanbul",
        "Bougainville bid rejected",
    ]),
    ("AFRICA", [
        "112 bodies in Cape Town warehouse",
        "UN warns of famine in three nations",
        "UAE quits Sudan peace group",
        "S. Sudan parties threaten boycott",
        "Rwanda rolls out HIV jab",
        "Jose Chameleone dies at 47",
    ]),
    ("AMERICAS", [
        "Senate passes Epstein files bill",
        "Court split over assault-weapons bans",
        "100+ feared dead off Mauritania",
        "500+ on trial in El Salvador",
        "Canada systems offline after hack",
    ]),
    ("TECH & MARKETS", [
        "Google launches Gemini 4 Live",
        "Huang faces Senate over chips",
        "Bitcoin falls to two-year low",
        "Salesforce outlook disappoints",
        "US orders patch of server flaw",
    ]),
    ("SPORT & CULTURE", [
        "Barnes double sinks Man Utd 2–1",
        "Arsenal held 1–1 at Brentford",
        "Chelsea stun Palace in stoppage time",
        "Bad Bunny tops Wrapped a 5th time",
        "No police cover for Harry, Meghan",
    ]),
]

TICKER = [
    "39 Ukrainian drones enter Estonia's airspace",
    "Russian spy plane intercepted off Poland",
    "Army review: radars missed Kuwait drone attack",
    "UK bans smart glasses in Parliament",
]


def draw_region_box(d, x0, y0, w, h, title, items):
    box_outline(d, (x0, y0, x0 + w, y0 + h), fill=(255, 255, 255))
    d.rectangle([x0, y0, x0 + w, y0 + 20], fill=BLUE)
    d.text((x0 + 8, y0 + 4), title, font=sans(11, bold=True), fill=(255, 255, 255))
    yy = y0 + 26
    fb = sans(10)
    for item in items:
        lines = para_lines(d, "·  " + item, fb, w - 16)
        fit_check(d, title, len(lines), 2)
        for ln in lines:
            d.text((x0 + 8, yy), ln, font=fb, fill=INK)
            yy += 13
        yy += 2
    return yy


def draw_regions(d):
    y0 = 692
    col_w = 322
    xs = [20, 350, 680]
    row_h = 114
    for row in range(2):
        for col in range(3):
            title, items = REGIONS[row * 3 + col]
            draw_region_box(d, xs[col], y0 + row * (row_h + 8), col_w, row_h,
                            title, items)


# ---------------------------------------------------------------- ticker
def draw_ticker(d):
    y0 = 936
    d.rectangle([20, y0, W - 20, 1000], fill=(0, 0, 0))
    d.text((32, y0 + 8), "TICKER", font=sans(12, bold=True), fill=(232, 60, 90))
    tf = sans(11)
    line1 = "   •   ".join(TICKER[:2])
    line2 = "   •   ".join(TICKER[2:])
    d.text((32, y0 + 26), line1, font=tf, fill=(255, 255, 255))
    d.text((32, y0 + 44), line2, font=tf, fill=(255, 255, 255))


# ---------------------------------------------------------------- main
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_lead(d)
    draw_row2(d)
    draw_map_strip(d)
    draw_timeline(d)
    draw_regions(d)
    draw_ticker(d)
    return img


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    img = build()
    path = os.path.join(outdir, "entry.png")
    img.save(path, format="PNG")
    print("wrote %s (%dx%d)" % (path, img.width, img.height))


if __name__ == "__main__":
    main()
