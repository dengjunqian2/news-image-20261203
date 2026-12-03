#!/usr/bin/env python3
"""Build entry.png: a 1024x1024 newspaper front page summing up the world
news of Thursday 3 December 2026.

All headlines were verified against live reporting on 3 December 2026
(Reuters, AP, AFP, CNN, Berkshire Hathaway, The Manila Times).
Nothing here is invented: dates and numbers come from those reports.

Run: python3 tools/build_image.py   (writes entry.png next to this repo root)
Requires Pillow at BUILD time only. The submitted main.py is stdlib-only:
it copies the finished entry.png, so grading needs no fonts and no Pillow.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 30
CONTENT = W - 2 * MARGIN  # 964

PAPER = (247, 243, 234)
INK = (20, 20, 20)
GREY = (110, 105, 95)
RED = (179, 38, 30)
NAVY = (18, 50, 79)
GOLD = (197, 160, 90)
CARD = (255, 255, 255)
CARD_LINE = (205, 198, 186)
BODY_GREY = (60, 58, 52)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit in width px."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def fit_size(draw, text, name, start, width, minimum=10):
    """Largest font size (<= start) at which text fits on one line."""
    size = start
    while size > minimum:
        fnt = font(name, size)
        if draw.textlength(text, font=fnt) <= width:
            return fnt
        size -= 1
    return font(name, minimum)


def fit_one_line(draw, text, name, start, width):
    """Shrink, then truncate with an ellipsis, until it fits one line."""
    size = start
    while size > 10:
        fnt = font(name, size)
        if draw.textlength(text, font=fnt) <= width:
            return fnt, text
        size -= 1
    fnt = font(name, 10)
    while draw.textlength(text + "\u2026", font=fnt) > width and " " in text:
        text = text.rsplit(" ", 1)[0]
    return fnt, text + "\u2026"


def rule(draw, x0, y, x1, width=1, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN

    # ---- Masthead -------------------------------------------------------
    rule(d, x0, 26, x1, 2)
    mast = fit_size(d, "THE WORLD", SERIF_B, 92, 560)
    d.text((x0, 34), "THE WORLD", font=mast, fill=INK)
    right = font(SANS_B, 25)
    d.text((x1, 44), "THURSDAY", font=right, fill=INK, anchor="ra")
    d.text((x1, 76), "3 DECEMBER 2026", font=right, fill=INK, anchor="ra")
    d.text((x1, 108), "ONE DAY  \u00b7  ONE IMAGE", font=font(SANS, 15),
           fill=GREY, anchor="ra")
    rule(d, x0, 132, x1, 3)
    rule(d, x0, 138, x1, 1)

    # ---- Lead story: Buffett (154..432) ---------------------------------
    y = 154
    d.text((x0, y), "OBITUARY  \u00b7  THE ORACLE OF OMAHA",
           font=font(SANS_B, 18), fill=RED)
    y += 30
    head = fit_size(d, "BUFFETT DIES AT 96", SERIF_B, 68, 640)
    d.text((x0, y), "BUFFETT DIES AT 96", font=head, fill=INK)
    y += 80
    deck = wrap(d, "He built Berkshire Hathaway from a textile mill into "
                   "an empire \u2014 then gave most of it away.",
                font(SANS, 23), 640)
    assert len(deck) <= 2, deck
    y = draw_lines(d, deck, x0, y, font(SANS, 23), INK, 31)
    y += 8
    body = wrap(d, "Berkshire said its chairman emeritus \u201cpassed away "
                   "peacefully\u201d on 1 December, aged 96. Tributes poured "
                   "in worldwide.",
                font(SANS, 19), 640)
    assert len(body) <= 2, body
    y = draw_lines(d, body, x0, y, font(SANS, 19), BODY_GREY, 26)
    y += 10
    d.text((x0, y), "\u201cKindness \u2014 offered when it is not owed.\u201d",
           font=font(SERIF, 21), fill=NAVY)

    # Lead graphic: navy box with the big 96
    bx0, by0, bx1, by1 = 700, 154, x1, 432
    d.rectangle([bx0, by0, bx1, by1], fill=NAVY)
    d.text(((bx0 + bx1) // 2, by0 + 18), "96",
           font=font(SERIF_B, 140), fill=(255, 255, 255), anchor="ma")
    d.text(((bx0 + bx1) // 2, by0 + 172), "1930 \u2013 2026",
           font=font(SANS_B, 26), fill=GOLD, anchor="ma")
    rule(d, bx0 + 40, by0 + 210, bx1 - 40, 1, fill=GOLD)
    d.text(((bx0 + bx1) // 2, by0 + 222), "NET WORTH $160bn",
           font=font(SANS_B, 20), fill=(255, 255, 255), anchor="ma")
    d.text(((bx0 + bx1) // 2, by0 + 250), "ORACLE OF OMAHA",
           font=font(SANS, 15), fill=(200, 210, 220), anchor="ma")

    # ---- Ukraine (448..640) ----------------------------------------------
    rule(d, x0, 448, x1, 1, fill=CARD_LINE)
    y = 462
    d.text((x0, y), "WAR IN UKRAINE", font=font(SANS_B, 17), fill=RED)
    y += 26
    uhead = fit_size(d, "RUSSIAN STRIKES KILL 24 ACROSS UKRAINE",
                     SERIF_B, 42, CONTENT)
    d.text((x0, y), "RUSSIAN STRIKES KILL 24 ACROSS UKRAINE",
           font=uhead, fill=INK)
    y += 54
    udeck = wrap(d, "Missiles and drones hit Kyiv and Kharkiv; the German "
                    "embassy in Kyiv is damaged. NATO allies are split over "
                    "shooting down Russian missiles \u2014 the US warns the "
                    "war could spread into NATO territory.",
                 font(SANS, 22), CONTENT)
    assert len(udeck) <= 3, udeck
    draw_lines(d, udeck, x0, y, font(SANS, 22), INK, 29)

    # ---- Four-card grid (654..914) ----------------------------------------
    rule(d, x0, 654, x1, 1, fill=CARD_LINE)
    cards = [
        ("CHINA  \u00b7  NORTH KOREA", "XI AND KIM DRAW CLOSER",
         "Beijing and Pyongyang agree to deepen ties; Xi offers Kim "
         "China's \u201csteadfast support\u201d."),
        ("UNITED STATES", "SENATE PASSES EPSTEIN FILES BILL",
         "States and victims may sue for the files. The bill now goes "
         "to President Trump."),
        ("MIDDLE EAST", "US CLEARS MILITARY AID TO SYRIA",
         "Trump authorises aid as ties normalise. The UN urges an end "
         "to Israel's presence in Palestine."),
        ("BUSINESS & TECH", "FORD RECALLS 704,000 VEHICLES",
         "Carbon-monoxide leak risk in the cabin. Nvidia's "
         "chief faces Congress over AI chips in China."),
    ]
    cw = (CONTENT - 20) // 2
    ch, gap = 122, 20
    gy = 668
    for i, (kick, title, text) in enumerate(cards):
        cx = x0 + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (ch + 14)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD,
                    outline=CARD_LINE, width=1)
        d.text((cx + 16, cy + 12), kick, font=font(SANS_B, 15), fill=RED)
        tfnt = fit_size(d, title, SERIF_B, 25, cw - 32)
        d.text((cx + 16, cy + 34), title, font=tfnt, fill=INK)
        lines = wrap(d, text, font(SANS, 17), cw - 32)
        assert len(lines) <= 2, (title, lines)
        draw_lines(d, lines, cx + 16, cy + 66, font(SANS, 17),
                   BODY_GREY, 22)

    # ---- Also ticker (928..972) --------------------------------------------
    ty = 928
    d.rectangle([x0, ty, x1, ty + 44], fill=NAVY)
    ticker = ("ALSO  \u00b7  PNG rejects Bougainville bid  \u00b7  112 "
              "bodies found in Cape Town probe  \u00b7  Gaza tents flood  "
              "\u00b7  500 on trial in El Salvador")
    tfnt, ticker = fit_one_line(d, ticker, SANS_B, 17, CONTENT - 24)
    assert not ticker.endswith("\u2026"), ticker
    print("ticker font size:", tfnt.size)
    d.text(((x0 + x1) // 2, ty + 22), ticker, font=tfnt,
           fill=(255, 255, 255), anchor="mm")

    # ---- Footer ------------------------------------------------------------
    d.text(((x0 + x1) // 2, 986),
           "Headlines of Thursday 3 December 2026  \u00b7  Sources: Reuters, "
           "AP, AFP, CNN, Berkshire Hathaway  \u00b7  Made for make.fun "
           "\u2014 news-image-20261203",
           font=font(SANS, 14), fill=GREY, anchor="ma")

    out = os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
