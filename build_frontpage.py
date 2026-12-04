#!/usr/bin/env python3
"""Build the news-image-20261204 front page.

Renders one 1024x1024 newspaper front page for Friday 4 December 2026
from the four editorial panels in assets/ and writes it to entry.png
in this directory. Pure Pillow drawing: masthead, a lead story, two
mid stories, a fourth story row and a news ticker at the foot.
Standard library plus Pillow; no network.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")

PAGE_W, PAGE_H = 1024, 1024
PAPER = (248, 245, 238)
INK = (18, 18, 18)
RULE = (120, 115, 100)
MUTED = (90, 86, 76)

FONTS = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    """Load a DejaVu font, falling back to Pillow's built-in bitmap font."""
    path = os.path.join(FONTS, name)
    try:
        return ImageFont.truetype(path, size)
    except (OSError, IOError):
        return ImageFont.load_default()


TITLE_F = font("DejaVuSerif-Bold.ttf", 56)
DATE_F = font("DejaVuSans.ttf", 21)
KICKER_F = font("DejaVuSans-Bold.ttf", 17)
HEAD_F = font("DejaVuSerif-Bold.ttf", 30)
HEAD_SMALL_F = font("DejaVuSerif-Bold.ttf", 23)
DECK_F = font("DejaVuSerif.ttf", 19)
TICK_F = font("DejaVuSans-Bold.ttf", 18)


def wrap(draw, text, font, width):
    """Greedy word wrap: lines of `text` that fit in `width` pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, font, x, y, fill=INK, gap=6):
    """Draw stacked lines; return the y just below the last one."""
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + gap
    return y


def cover(im, box_w, box_h):
    """Centre-crop `im` to fill a box of (box_w, box_h)."""
    w, h = im.size
    scale = max(box_w / w, box_h / h)
    nw, nh = round(w * scale), round(h * scale)
    im = im.resize((nw, nh), Image.LANCZOS)
    left = (nw - box_w) // 2
    top = (nh - box_h) // 2
    return im.crop((left, top, left + box_w, top + box_h))


def panel(name):
    """Load one editorial panel by its story key."""
    for fn in sorted(os.listdir(ASSETS)):
        if fn.startswith("media-generation-%s-panel" % name) and \
                fn.endswith(".webp"):
            return Image.open(os.path.join(ASSETS, fn)).convert("RGB")
    raise FileNotFoundError("no panel for %s" % name)


def rule(draw, y, x0=24, x1=1000, width=2):
    draw.line([(x0, y), (x1, y)], fill=RULE, width=width)


def masthead(draw):
    title = "THE WORLD IN ONE DAY"
    tw = draw.textlength(title, font=TITLE_F)
    draw.text(((PAGE_W - tw) / 2, 22), title, font=TITLE_F, fill=INK)
    date = "FRIDAY  ·  4 DECEMBER 2026"
    dw = draw.textlength(date, font=DATE_F)
    draw.text(((PAGE_W - dw) / 2, 88), date, font=DATE_F, fill=MUTED)
    rule(draw, 118, width=3)
    rule(draw, 124, width=1)


def lead(draw, page):
    """Lead story: Hormuz panel left, headline and deck right."""
    pic = cover(panel("hormuz"), 620, 330)
    page.paste(pic, (24, 140))
    x = 668
    draw.text((x, 150), "OIL  ·  STRAIT OF HORMUZ", font=KICKER_F,
              fill=(150, 30, 30))
    y = draw_lines(draw, wrap(draw, "Iran vows to break US blockade on its oil",
                               HEAD_F, 332), HEAD_F, x, 182)
    draw_lines(draw, wrap(draw, "Tehran says it will defy the naval "
                            "blockade in the strait as tensions rise over "
                            "oil shipments.", DECK_F, 332), DECK_F, x, y + 6)


def pair(draw, page, y0):
    """Two mid stories side by side: Kyiv left, Beijing right."""
    for x0, key, kicker, head, deck in [
            (24, "kyiv", "UKRAINE",
             "Russian strike hits Kyiv mall; four dead",
             "Rescue teams search the wreckage after the daytime attack."),
            (524, "beijing", "CHINA",
             "Kim ends state visit to China",
             "The North Korean leader wraps up his first state "
             "visit to Beijing in years.")]:
        pic = cover(panel(key), 476, 165)
        page.paste(pic, (x0, y0))
        draw.text((x0, y0 + 175), kicker, font=KICKER_F, fill=(150, 30, 30))
        y = draw_lines(draw, wrap(draw, head, HEAD_SMALL_F, 476),
                       HEAD_SMALL_F, x0, y0 + 202)
        draw_lines(draw, wrap(draw, deck, DECK_F, 476), DECK_F, x0, y + 2)


def fourth(draw, page, y0):
    """Fourth story: Senate panel left, headline and deck right."""
    pic = cover(panel("senate"), 300, 96)
    page.paste(pic, (24, y0))
    x = 348
    draw.text((x, y0), "TECH  ·  WASHINGTON", font=KICKER_F,
              fill=(150, 30, 30))
    y = draw_lines(draw, wrap(draw, "Senate grills Nvidia chief on China chips",
                               HEAD_SMALL_F, 652), HEAD_SMALL_F, x, y0 + 28)
    draw_lines(draw, wrap(draw, "Jensen Huang faces questions over "
                            "chip-export rules.", DECK_F, 652), DECK_F, x, y)


def ticker(draw, y0):
    """Black ticker bar with the day's other stories."""
    draw.rectangle([(0, y0), (PAGE_W, y0 + 78)], fill=INK)
    items = ("INDIA PASSES WOMEN'S RESERVATION BILLS   •   UN SEEKS "
             "$2.8BN FOR AFRICA   •   UAE QUITS SUDAN QUAD   •   "
             "5.5 QUAKE IN TURKEY   •   GUKESH DRAWS GAME 7")
    lines = wrap(draw, items, TICK_F, PAGE_W - 48)
    draw_lines(draw, lines, TICK_F, 24, y0 + 12, fill=(245, 245, 245), gap=4)


def main():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)
    masthead(draw)
    lead(draw, page)
    rule(draw, 492)
    pair(draw, page, 508)
    rule(draw, 826)
    fourth(draw, page, 838)
    ticker(draw, 946)
    out = os.path.join(HERE, "entry.png")
    page.save(out, "PNG")
    size = os.path.getsize(out)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, PAGE_W, PAGE_H))
    assert size <= 1048576, "entry.png over the 1 MiB gate"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
