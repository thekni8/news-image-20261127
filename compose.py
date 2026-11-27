#!/usr/bin/env python3
"""Compose a broadsheet front page summing up Friday 27 November 2026.

Layout (1024x1024): masthead + dateline bar, lead story with illustration,
two mid-page stories, a 2x2 grid of shorter stories, and a footer strip.
All lettering is rendered text; illustrations are flat shapes drawn here.
"""
from PIL import Image, ImageDraw, ImageFont
import math

W = H = 1024
PAPER = (248, 244, 233)
INK = (18, 18, 18)
RED = (155, 27, 27)
RULE = (30, 30, 30)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def fit_font(draw, s, path, start_size, max_w):
    """Largest size at or below start_size whose text fits max_w."""
    size = start_size
    while size > 10 and text_w(draw, s, font(path, size)) > max_w:
        size -= 1
    return font(path, size)


def centered(draw, cx, y, s, f, fill=INK):
    draw.text((cx - text_w(draw, s, f) / 2, y), s, font=f, fill=fill)


def wrap(draw, s, f, max_w):
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, s, f, max_w, leading, fill=INK, align="left"):
    for line in wrap(draw, s, f, max_w):
        tx = x + (max_w - text_w(draw, line, f)) / 2 if align == "center" else x
        draw.text((tx, y), line, font=f, fill=fill)
        y += leading
    return y


def hrule(draw, x0, x1, y, width=2):
    draw.line([(x0, y), (x1, y)], fill=RULE, width=width)


def vrule(draw, x, y0, y1, width=1):
    draw.line([(x, y0), (x, y1)], fill=RULE, width=width)


# ---------- illustrations (flat shapes, no faces, no logos) ----------

def lead_art(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(215, 227, 236), outline=INK, width=2)
    sea_y = y0 + int((y1 - y0) * 0.70)
    draw.rectangle([x0, sea_y, x1, y1], fill=(110, 145, 165))
    draw.rectangle([x0, sea_y - 12, x1, sea_y], fill=(226, 208, 160))
    draw.ellipse([x0 + 24, y0 + 14, x0 + 64, y0 + 54], fill=(232, 184, 96), outline=INK, width=1)
    # low building with a radar dome, kept fully inside the panel
    bx0, bx1 = x0 + 258, x1 - 30
    by1 = sea_y - 10
    by0 = by1 - 38
    draw.rectangle([bx0, by0, bx1, by1], fill=(70, 76, 82), outline=INK, width=2)
    draw.pieslice([bx0 + 26, by0 - 44, bx1 - 26, by0 + 22], 180, 360,
                  fill=(240, 240, 238), outline=INK, width=2)
    draw.line([(bx0 + 26, by0), (bx1 - 26, by0)], fill=INK, width=2)
    cx, cy = (bx0 + bx1) // 2, by0 - 12
    for r in (16, 26):
        draw.arc([cx - r, cy - r, cx + r, cy + r], 205, 335, fill=RED, width=2)
    # drone silhouette
    dx, dy = x0 + 148, y0 + 52
    draw.ellipse([dx - 20, dy - 7, dx + 20, dy + 7], fill=INK)
    for sx, sy in ((-32, -14), (32, -14), (-32, 14), (32, 14)):
        draw.line([(dx, dy), (dx + sx, dy + sy)], fill=INK, width=3)
        draw.ellipse([dx + sx - 13, dy + sy - 4, dx + sx + 13, dy + sy + 4], fill=INK)
    draw.line([(dx, dy + 7), (dx, dy + 16)], fill=INK, width=3)
    for i in range(5):
        xx = x0 + 22 + i * 36
        draw.line([(xx, sea_y + 16), (xx + 18, sea_y + 16)], fill=(235, 240, 244), width=2)


def gaza_art(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(233, 221, 203), outline=INK, width=2)
    heights = [40, 60, 32, 66, 46, 36, 54]
    bw = (x1 - x0) // len(heights)
    for i, hh in enumerate(heights):
        bx = x0 + i * bw + 3
        draw.rectangle([bx, y1 - hh, bx + bw - 6, y1], fill=(52, 52, 52))
        for wy in range(y1 - hh + 7, y1 - 7, 12):
            draw.rectangle([bx + 6, wy, bx + 11, wy + 5], fill=(240, 230, 190))
    for (sx, sy, r) in ((x0 + 150, y0 + 20, 14), (x0 + 174, y0 + 14, 19), (x0 + 200, y0 + 22, 12)):
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(150, 150, 148))


def storm_art(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(58, 74, 92), outline=INK, width=2)
    for (sx, sy, rw, rh) in ((x0 + 70, y0 + 22, 110, 28), (x0 + 185, y0 + 16, 140, 32), (x0 + 305, y0 + 24, 110, 26)):
        draw.ellipse([sx - rw // 2, sy - rh // 2, sx + rw // 2, sy + rh // 2], fill=(32, 42, 54))
    heights = [36, 52, 30, 46, 34, 48]
    bw = (x1 - x0) // len(heights)
    for i, hh in enumerate(heights):
        bx = x0 + i * bw + 3
        draw.rectangle([bx, y1 - hh, bx + bw - 6, y1], fill=(16, 20, 26))
    for i in range(13):
        xx = x0 + 18 + i * 30
        draw.line([(xx, y0 + 36), (xx - 7, y0 + 54)], fill=(190, 210, 228), width=2)
    # deflated parade balloon sagging on the ground, knot at its left end
    draw.ellipse([x1 - 104, y1 - 32, x1 - 24, y1 - 6], fill=(196, 96, 44), outline=INK, width=2)
    draw.polygon([(x1 - 104, y1 - 20), (x1 - 114, y1 - 14), (x1 - 102, y1 - 12)], fill=INK)
    draw.arc([x1 - 92, y1 - 30, x1 - 58, y1 - 8], 200, 330, fill=INK, width=1)
    draw.arc([x1 - 70, y1 - 30, x1 - 36, y1 - 8], 200, 330, fill=INK, width=1)


def icon_eu(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(24, 52, 120), outline=INK, width=2)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    for i in range(12):
        a = 2 * math.pi * i / 12
        sx, sy = cx + 20 * math.cos(a), cy + 20 * math.sin(a)
        draw.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(245, 205, 70))


def icon_missile(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(232, 228, 218), outline=INK, width=2)
    draw.polygon([(x0 + 14, y1 - 14), (x0 + 28, y1 - 28), (x1 - 22, y0 + 20),
                  (x1 - 13, y0 + 11), (x0 + 38, y1 - 38)], fill=INK)
    draw.polygon([(x1 - 13, y0 + 11), (x1 - 6, y0 + 25), (x1 - 22, y0 + 20)], fill=RED)
    draw.line([(x0 + 11, y1 - 9), (x0 + 21, y1 - 21)], fill=RED, width=3)


def icon_chess(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(245, 242, 235), outline=INK, width=2)
    sq = (x1 - x0) // 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                draw.rectangle([x0 + c * sq, y0 + r * sq, x0 + (c + 1) * sq, y0 + (r + 1) * sq],
                               fill=(60, 60, 60))
    cx = (x0 + x1) // 2
    draw.ellipse([cx - 7, y0 + 12, cx + 7, y0 + 26], fill=(250, 250, 250), outline=INK, width=2)
    draw.polygon([(cx - 11, y1 - 12), (cx + 11, y1 - 12), (cx + 4, y0 + 26), (cx - 4, y0 + 26)],
                 fill=(250, 250, 250), outline=INK)


def icon_india(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(238, 232, 216), outline=INK, width=2)
    draw.pieslice([x0 + 14, y0 + 6, x1 - 14, y0 + 38], 180, 360, fill=(120, 84, 48), outline=INK, width=2)
    draw.rectangle([x0 + 9, y0 + 26, x1 - 9, y0 + 33], fill=(120, 84, 48), outline=INK, width=1)
    for i in range(4):
        xx = x0 + 13 + i * 13
        draw.rectangle([xx, y0 + 37, xx + 5, y1 - 11], fill=(90, 90, 90))
    draw.rectangle([x0 + 7, y1 - 11, x1 - 7, y1 - 6], fill=(90, 90, 90))


# ---------- page ----------

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([16, 16, W - 17, H - 17], outline=INK, width=3)
    d.rectangle([23, 23, W - 24, H - 24], outline=INK, width=1)
    L, R = 40, W - 40
    cx = W // 2

    # masthead + dateline
    centered(d, cx, 28, "THE WORLD", font(SERIF_B, 86))
    d.rectangle([L, 124, R, 164], fill=INK)
    centered(d, cx, 130, "FRIDAY 27 NOVEMBER 2026 \u2014 ONE DAY IN ONE IMAGE",
             font(SANS_B, 28), fill=(255, 255, 255))

    # lead story
    d.text((L, 174), "LEAD STORY  \u00b7  GULF", font=font(SANS_B, 20), fill=RED)
    lead_head = "DRONE STRIKE KILLS TWO IN KUWAIT"
    f_lead = fit_font(d, lead_head, SERIF_B, 50, R - L)
    d.text((L, 198), lead_head, font=f_lead, fill=INK)
    lead_art(d, (L, 254, L + 470, 392))
    sx = L + 490
    y = draw_wrapped(d, sx, 260,
                     "Two Italian technicians dead at a Kuwaiti air-defence site. "
                     "Kuwait and Italy blame Iran; Tehran denies it.",
                     font(SANS, 24), R - sx, 31)
    d.text((sx, y + 4), "Blame is disputed.", font=font(SANS_B, 22), fill=RED)
    hrule(d, L, R, 404, width=3)

    # second row: Gaza | US storm
    col_w = (R - L - 20) // 2
    f_kick = font(SANS_B, 19)
    f_h2 = font(SERIF_B, 35)
    f_sub = font(SANS, 23)
    ry = 414
    d.text((L, ry), "GAZA", font=f_kick, fill=RED)
    gaza_art(d, (L, ry + 24, L + col_w, ry + 88))
    d.text((L, ry + 96), "10 KILLED", font=f_h2, fill=INK)
    d.text((L, ry + 134), "IN GAZA", font=f_h2, fill=INK)
    d.text((L, ry + 178), "Hamas weighs response", font=f_sub, fill=INK)
    d.text((L, ry + 206), "as ceasefire strain grows.", font=f_sub, fill=INK)

    gx = L + col_w + 20
    d.text((gx, ry), "UNITED STATES", font=f_kick, fill=RED)
    storm_art(d, (gx, ry + 24, gx + col_w, ry + 88))
    d.text((gx, ry + 96), "STORM DARKENS", font=f_h2, fill=INK)
    d.text((gx, ry + 134), "THANKSGIVING", font=f_h2, fill=INK)
    d.text((gx, ry + 178), "900,000 without power;", font=f_sub, fill=INK)
    d.text((gx, ry + 206), "100th Macy's parade postponed.", font=f_sub, fill=INK)
    vrule(d, L + col_w + 10, ry, ry + 232)
    hrule(d, L, R, 656, width=3)

    # third section: 2 x 2 shorter stories
    f_h3 = font(SERIF_B, 28)
    f_sub3 = font(SANS, 21)
    cell_w = col_w
    cell_h = 114
    top = 666
    cells = [
        ("EUROPE", "EU SPLIT OVER $49BN UKRAINE LOAN",
         "Leaders struggle over the budget.", icon_eu),
        ("NORTH KOREA", "KIM VOWS MORE NUCLEAR WEAPONS",
         "Tactical deployment to expand.", icon_missile),
        ("CHESS \u00b7 GENEVA", "CHESS DEADLOCK AT 1.5\u20131.5",
         "Gukesh\u2013Sindarov: 60-move draw.", icon_chess),
        ("INDIA", "INDIA: PMLA RULING",
         "Judicial member needed; Parliament sits Nov 30.", icon_india),
    ]
    for idx, (kick, head, sub, icon) in enumerate(cells):
        x = L + (idx % 2) * (cell_w + 20)
        yy = top + (idx // 2) * cell_h
        icon(d, (x, yy + 2, x + 64, yy + 66))
        tx = x + 76
        d.text((tx, yy), kick, font=f_kick, fill=RED)
        hy = draw_wrapped(d, tx, yy + 22, head, f_h3, cell_w - 76, 32)
        draw_wrapped(d, tx, hy + 1, sub, f_sub3, cell_w - 76, 24)
    vrule(d, L + cell_w + 10, top, top + cell_h * 2 - 8)
    hrule(d, L, R, top + cell_h - 4, width=1)
    hrule(d, L, R, 902, width=3)

    # footer strip
    centered(d, cx, 910, "ALSO TODAY", font(SANS_B, 19), fill=RED)
    draw_wrapped(d, L, 934,
                 "UK migration lowest since 1997  \u00b7  Bangkok depot fire  \u00b7  "
                 "Ibiza tanker capsizes  \u00b7  NZ final count  \u00b7  Black Friday",
                 font(SANS, 20), R - L, 24, align="center")

    img.save("entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
