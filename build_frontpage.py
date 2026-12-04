#!/usr/bin/env python3
"""Compose the front-page image for make.fun news-image-20261204.

Builds a 1024x1024 newspaper front page from four generated editorial
illustrations, with all text drawn crisply by PIL (no AI-rendered text).

Layout: navy masthead naming the day, a 2x2 grid of picture stories, and
a two-line ticker of further stories from Friday 4 December 2026.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")

W, H = 1024, 1024
PAPER = (246, 241, 231)
NAVY = (22, 35, 63)
GOLD = (217, 164, 65)
RED = (178, 34, 34)
INK = (24, 24, 24)
GREY = (74, 74, 74)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap, returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def tracked_width(draw, text, fnt, tracking=4):
    """Total width of text drawn with letter tracking, without drawing."""
    return sum(draw.textlength(ch, font=fnt) + tracking for ch in text) - tracking


def tracked(draw, xy, text, fnt, fill, tracking=4):
    """Draw text with letter tracking."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking


def panel_image(name, w, h):
    im = Image.open(os.path.join(ASSETS, name)).convert("RGB")
    return ImageOps.fit(im, (w, h), Image.LANCZOS)


def main():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)

    # ---- Masthead ----
    d.rectangle([0, 0, W, 116], fill=NAVY)
    title_f = font(SERIF_BOLD, 52)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=title_f)
    d.text(((W - tw) / 2, 14), title, font=title_f, fill=(250, 247, 240))
    date_f = font(SANS_BOLD, 26)
    date = "FRIDAY  \u00b7  4 DECEMBER 2026"
    dw = tracked_width(d, date, date_f, tracking=4)
    tracked(d, ((W - dw) / 2, 76), date, date_f, fill=GOLD, tracking=4)
    d.rectangle([0, 116, W, 120], fill=GOLD)

    # ---- Story grid ----
    panels = [
        ("media-generation-hormuz-panel-0-161342b8-261b-4288-bb07-ac0ffc9a9eaa.webp",
         "STANDOFF \u00b7 STRAIT OF HORMUZ",
         "Iran vows to break US oil blockade",
         "Tehran defies the naval blockade on its oil exports as the January protest anniversary nears."),
        ("media-generation-kyiv-panel-0-a04ab934-7600-478c-ad30-dc5e5112c8dd.webp",
         "WAR \u00b7 UKRAINE",
         "Russian strike hits Kyiv mall; four dead",
         "Moscow claims 900+ drones downed as Estonia shuts its Russian border over sabotage plots."),
        ("media-generation-beijing-panel-0-7740bc94-fdc7-4f9f-94f7-08e649048940.webp",
         "DIPLOMACY \u00b7 BEIJING",
         "Kim ends state visit to China",
         "Xi and Kim pledge closer ties; Trump and Xi set to meet at the G20 on 14\u201315 December."),
        ("media-generation-senate-panel-0-d2d9e179-94cd-4066-b21a-06e76d78bdeb.webp",
         "TECH \u00b7 WASHINGTON",
         "Nvidia chief grilled by US Senate",
         "Jensen Huang testifies on China chip-export rules as Ressa testifies at Duterte\u2019s Hague trial."),
    ]
    PX, PY, PW, PH, IMG_H = 16, 130, 490, 392, 246
    GAP = 12
    kick_f = font(SANS_BOLD, 19)
    head_f = font(SANS_BOLD, 30)
    sub_f = font(SANS, 18)

    for i, (img_name, kicker, headline, sub) in enumerate(panels):
        x = PX + (i % 2) * (PW + GAP)
        y = PY + (i // 2) * (PH + GAP)
        # picture
        page.paste(panel_image(img_name, PW, IMG_H), (x, y))
        d.rectangle([x, y, x + PW - 1, y + IMG_H - 1], outline=(120, 110, 95), width=2)
        # kicker
        d.text((x + 4, y + IMG_H + 8), kicker, font=kick_f, fill=RED)
        # headline (max 2 lines)
        lines = wrap(d, headline, head_f, PW - 8)[:2]
        hy = y + IMG_H + 34
        for ln in lines:
            d.text((x + 4, hy), ln, font=head_f, fill=INK)
            hy += 33
        # sub (max 2 lines)
        slines = wrap(d, sub, sub_f, PW - 8)[:2]
        sy = y + IMG_H + 34 + 2 * 33 + 4
        for ln in slines:
            d.text((x + 4, sy), ln, font=sub_f, fill=GREY)
            sy += 22

    # ---- Ticker ----
    d.rectangle([0, 938, W, H], fill=NAVY)
    tick_f = font(SANS_BOLD, 17)
    tick1 = "ALSO:  INDIA PASSES WOMEN\u2019S RESERVATION BILLS   \u00b7   UN SEEKS $2.8BN FOR AFRICA"
    tick2 = "UAE QUITS SUDAN QUAD   \u00b7   5.5 QUAKE IN TURKEY   \u00b7   GUKESH DRAWS GAME 7"
    for j, t in enumerate((tick1, tick2)):
        tw = d.textlength(t, font=tick_f)
        d.text(((W - tw) / 2, 948 + j * 27), t, font=tick_f, fill=(250, 247, 240))

    out = os.path.join(BASE, "entry.png")
    page.save(out, "JPEG", quality=90)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
