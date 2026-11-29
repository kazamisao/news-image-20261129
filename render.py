#!/usr/bin/env python3
"""Draw the news-image-20261129 entry: "The Day in Five Frames".

A 1024x1024 front-page strip for Sunday 29 November 2026: a banner with
the date, then five flat-illustrated story bands (two tall, three thin),
then a sources footer. Rendered at 3x and downscaled with LANCZOS so
the text stays crisp when the judge reads it at ~300px.

Stories (all first reported / happened on 29 Nov 2026):
  1. Taiwan referendum votes YES to nuclear power (7.43m yes, 62%)
  2. Spain votes in a snap general election (350 seats; result pending
     at build time - first results due 21:00 CET)
  3. Netanyahu offers Eisenkot the first turn as PM
  4. Saudi intercepts a missile; Houthis CLAIM a Riyadh attack
  5. Alcaraz sends Spain to the Davis Cup final

Deliberately NOT shown (27-28 Nov news, wrong day): LA quake, Kunar
school blast, Hormuz tanker claim, Cloud One hack.

Run:  python3 render.py   (writes entry.png next to this file)
Deterministic: fixed seed, no timestamps, no network.
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

SS = 3                      # supersample factor
W, H = 1024, 1024           # final size
S = SS                      # shorthand: multiply 1x coords by S

BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

# ---- palette (newsprint cream + flat band colours) ----
INK = (22, 26, 30)
PAPER = (245, 239, 227)
CREAM = (255, 248, 231)
GOLD = (201, 162, 39)
MUTED = (176, 168, 152)

TEAL = (14, 90, 76)         # Taiwan
TEAL_DK = (9, 66, 55)
CRIMSON = (166, 30, 40)     # Spain
CRIMSON_DK = (122, 20, 30)
YELLOW_ES = (242, 194, 0)
NAVY = (30, 58, 95)         # Israel
NAVY_DK = (20, 40, 68)
NIGHT = (14, 21, 38)        # Riyadh
ORANGE = (245, 130, 32)
GREEN = (39, 99, 46)        # Davis Cup
GREEN_DK = (27, 72, 33)
BALL_YELLOW = (235, 220, 60)

rng = random.Random(29)


def font(path, size_1x):
    return ImageFont.truetype(path, int(size_1x * S))


def fit_font(path, text, max_w_1x, start_1x, min_1x=18):
    """Largest bold size (1x px) whose text fits max_w_1x."""
    size = start_1x
    while size > min_1x:
        f = font(path, size)
        if f.getlength(text) <= max_w_1x * S:
            return f
        size -= 1
    return font(path, min_1x)


def text(draw, xy, s, fnt, fill, anchor="la", spacing=0):
    """Draw text; spacing>0 adds letter-spacing in 1x px."""
    x, y = xy[0] * S, xy[1] * S
    if spacing == 0:
        draw.text((x, y), s, font=fnt, fill=fill, anchor=anchor)
        return
    # manual letter-spacing, left-anchored only
    cx = x
    for ch in s:
        draw.text((cx, y), ch, font=fnt, fill=fill, anchor="la")
        cx += fnt.getlength(ch) + spacing * S
    if anchor in ("ma", "mm"):
        total = cx - x - spacing * S
        # re-draw centred (cheap: draw once more shifted)
        draw.text((x - total // 2, y), "", font=fnt, fill=fill)


def text_centred(draw, cx_1x, y_1x, s, fnt, fill, spacing=0):
    x = cx_1x * S
    if spacing == 0:
        draw.text((x, y_1x * S), s, font=fnt, fill=fill, anchor="ma")
        return
    total = sum(fnt.getlength(ch) for ch in s) + spacing * S * max(len(s) - 1, 0)
    cx = x - total // 2
    for ch in s:
        draw.text((cx, y_1x * S), ch, font=fnt, fill=fill, anchor="la")
        cx += fnt.getlength(ch) + spacing * S


def rr(draw, box_1x, r_1x, **kw):
    draw.rounded_rectangle([v * S for v in box_1x], radius=r_1x * S, **kw)


# ---- illustration helpers (all coords 1x) ----
def ballot_box(draw, cx, cy, w, h, body, slot_c, paper_c, check_c):
    """A ballot box with a paper going in and a big check badge."""
    x0, x1 = cx - w // 2, cx + w // 2
    y0, y1 = cy - h // 2, cy + h // 2
    # paper sticking out of the slot, tilted
    paper = [(cx - 26, y0 - 46), (cx + 26, y0 - 46), (cx + 18, y0 + 6), (cx - 34, y0 + 6)]
    draw.polygon([(x * S, y * S) for x, y in paper], fill=paper_c)
    draw.line([((cx - 18) * S, (y0 - 34) * S), ((cx + 18) * S, (y0 - 34) * S)], fill=INK, width=2 * S)
    # box body + lid
    draw.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], fill=body)
    draw.rectangle([x0 * S, y0 * S, x1 * S, (y0 + 12) * S], fill=slot_c)
    draw.rectangle([(cx - 34) * S, (y0 + 4) * S, (cx + 34) * S, (y0 + 9) * S], fill=INK)
    # check badge overlapping the box corner
    bx, by, br = x1 - 6, y1 - 6, 34
    draw.ellipse([(bx - br) * S, (by - br) * S, (bx + br) * S, (by + br) * S],
                 fill=check_c, outline=CREAM, width=4 * S)
    draw.line([((bx - 18) * S, by * S), ((bx - 5) * S, (by + 13) * S), ((bx + 20) * S, (by - 14) * S)],
              fill=CREAM, width=7 * S, joint="curve")


def cooling_tower(draw, x, y, w, h, fill):
    """A nuclear cooling tower silhouette."""
    top_w, bot_w = w * 0.62, w
    pts = [(x - top_w / 2, y), (x + top_w / 2, y),
           (x + bot_w / 2, y + h), (x - bot_w / 2, y + h)]
    draw.polygon([(px * S, py * S) for px, py in pts], fill=fill)
    draw.ellipse([(x - top_w / 2 - 4) * S, (y - 8) * S,
                  (x + top_w / 2 + 4) * S, (y + 8) * S], fill=fill)
    # steam puffs
    for i, (sx, sy, sr) in enumerate([(x - 8, y - 26, 9), (x + 10, y - 40, 11), (x - 2, y - 56, 8)]):
        draw.ellipse([(sx - sr) * S, (sy - sr) * S, (sx + sr) * S, (sy + sr) * S],
                     fill=(255, 255, 255, 90))


def voter(draw, x, y, s, head_c, body_c):
    draw.ellipse([(x - 11) * S, (y - 34) * S, (x + 11) * S, (y - 12) * S], fill=head_c)
    draw.rounded_rectangle([(x - 15) * S, (y - 10) * S, (x + 15) * S, (y + 30) * S],
                           radius=8 * S, fill=body_c)


def handshake_figures(draw, cx, cy, s):
    """Two facing figures shaking hands, drawn flat."""
    # left figure (dark suit), right figure (lighter suit)
    for sign, suit, shirt in ((-1, (24, 32, 44), CREAM), (1, (58, 74, 96), GOLD)):
        hx = cx + sign * 52
        draw.ellipse([(hx - 15) * S, (cy - 44) * S, (hx + 15) * S, (cy - 14) * S],
                     fill=(232, 196, 160))
        draw.rounded_rectangle([(hx - 22) * S, (cy - 12) * S, (hx + 22) * S, (cy + 44) * S],
                               radius=9 * S, fill=suit)
        draw.polygon([(hx * S, (cy - 12) * S), ((hx - 9) * S, (cy + 4) * S),
                      (hx * S, (cy + 26) * S), ((hx + 9) * S, (cy + 4) * S)],
                     fill=shirt)
    # joined hands + spark at the centre
    draw.line([((cx - 52) * S, (cy + 18) * S), (cx * S, (cy + 26) * S), ((cx + 52) * S, (cy + 18) * S)],
              fill=(232, 196, 160), width=9 * S, joint="curve")
    for ang in range(0, 360, 45):
        import math
        r1, r2 = 10, 20
        a = math.radians(ang)
        draw.line([(cx + r1 * math.cos(a)) * S, (cy + 26 + r1 * math.sin(a)) * S,
                   (cx + r2 * math.cos(a)) * S, (cy + 26 + r2 * math.sin(a)) * S],
                  fill=GOLD, width=3 * S)


def missile_scene(draw, x0, y0, x1, y1):
    """Night sky, stars, an intercept burst and a city skyline."""
    for _ in range(26):
        sx = rng.uniform(x0 + 8, x1 - 8)
        sy = rng.uniform(y0 + 8, y1 - 46)
        r = rng.choice([1.5, 2, 2.5])
        draw.ellipse([(sx - r) * S, (sy - r) * S, (sx + r) * S, (sy + r) * S],
                     fill=(255, 255, 255))
    # missile trail arcing up to the burst
    bx, by = x1 - 70, y0 + 34
    draw.line([((x0 + 16) * S, (y1 - 40) * S), ((bx - 46) * S, (by + 26) * S), ((bx - 8) * S, (by + 4) * S)],
              fill=(255, 255, 255, 160), width=3 * S, joint="curve")
    # intercept burst
    import math
    for r_in, r_out, col in ((6, 26, ORANGE), (2, 14, (255, 214, 120))):
        pts = []
        for i in range(16):
            ang = math.radians(i * 22.5)
            r = r_out if i % 2 == 0 else r_in
            pts.append(((bx + r * math.cos(ang)) * S, (by + r * math.sin(ang)) * S))
        draw.polygon(pts, fill=col)
    draw.ellipse([(bx - 5) * S, (by - 5) * S, (bx + 5) * S, (by + 5) * S], fill=(255, 255, 255))
    # skyline
    base = y1
    x = x0 + 10
    while x < x1 - 14:
        bw = rng.choice([18, 24, 30])
        bh = rng.choice([18, 26, 34, 44])
        draw.rectangle([x * S, (base - bh) * S, (x + bw) * S, base * S], fill=(8, 12, 24))
        for wy in range(base - bh + 6, base - 6, 10):
            for wx in range(x + 5, x + bw - 4, 9):
                if rng.random() < 0.5:
                    draw.rectangle([wx * S, wy * S, (wx + 3) * S, (wy + 4) * S],
                                   fill=(255, 214, 120))
        x += bw + 6


def tennis_racket(draw, cx, cy, s, tilt_deg=-28):
    """A tilted racket (ellipse + strings + handle) with a ball."""
    import math
    a = math.radians(tilt_deg)
    ca, sa = math.cos(a), math.sin(a)

    def rot(px, py):
        return (cx + px * ca - py * sa, cy + px * sa + py * ca)

    hw, hh = 46, 62  # head half-width/height
    # strings, clipped to the ellipse: each chord's half-length from the
    # ellipse equation, so no string pokes past the rim
    for gx in range(-36, 37, 12):
        half = hh * math.sqrt(max(0.0, 1 - (gx / hw) ** 2))
        p1, p2 = rot(gx, -half + 4), rot(gx, half - 4)
        draw.line([p1[0] * S, p1[1] * S, p2[0] * S, p2[1] * S], fill=(255, 255, 255, 170), width=2 * S)
    for gy in range(-48, 49, 12):
        half = hw * math.sqrt(max(0.0, 1 - (gy / hh) ** 2))
        p1, p2 = rot(-half + 4, gy), rot(half - 4, gy)
        draw.line([p1[0] * S, p1[1] * S, p2[0] * S, p2[1] * S], fill=(255, 255, 255, 170), width=2 * S)
    # rim
    rim = []
    for i in range(49):
        ang = math.radians(i * 360 / 48)
        rim.append(rot(hw * math.cos(ang), hh * math.sin(ang)))
    draw.line([(px * S, py * S) for px, py in rim] + [(rim[0][0] * S, rim[0][1] * S)],
              fill=CREAM, width=7 * S, joint="curve")
    # handle
    h1, h2 = rot(-8, hh + 2), rot(8, hh + 2)
    h3, h4 = rot(10, hh + 62), rot(-10, hh + 62)
    draw.polygon([(px * S, py * S) for px, py in (h1, h2, h4, h3)], fill=(120, 72, 30))
    # ball
    bx, by, br = cx + 78, cy - 42, 20
    draw.ellipse([(bx - br) * S, (by - br) * S, (bx + br) * S, (by + br) * S],
                 fill=BALL_YELLOW, outline=CREAM, width=3 * S)
    draw.arc([(bx - br) * S, (by - br) * S, (bx + br) * S, (by + br) * S],
             start=200, end=340, fill=CREAM, width=4 * S)


def number_chip(draw, cx, cy, n, bg, fg):
    draw.ellipse([(cx - 20) * S, (cy - 20) * S, (cx + 20) * S, (cy + 20) * S],
                 fill=bg, outline=fg, width=2 * S)
    f = font(BOLD, 24)
    draw.text((cx * S, cy * S), str(n), font=f, fill=fg, anchor="mm")


def draw_image():
    img = Image.new("RGB", (W * S, H * S), PAPER)
    d = ImageDraw.Draw(img, "RGBA")

    # ---------- banner: date ----------
    d.rectangle([0, 0, W * S, 88 * S], fill=INK)
    f_title = fit_font(BOLD, "SUNDAY · 29 NOVEMBER 2026", 940, 46)
    text_centred(d, 512, 12, "SUNDAY · 29 NOVEMBER 2026", f_title, CREAM, spacing=2)
    f_sub = fit_font(BOLD, "FIVE STORIES THAT DEFINED THE DAY", 940, 19)
    text_centred(d, 512, 58, "FIVE STORIES THAT DEFINED THE DAY", f_sub, GOLD, spacing=3)
    d.rectangle([0, 88 * S, W * S, 91 * S], fill=GOLD)

    # ---------- frame 1: Taiwan (tall) ----------
    y0, y1 = 91, 346
    d.rectangle([0, y0 * S, W * S, y1 * S], fill=TEAL)
    cooling_tower(d, 250, 150, 92, 150, TEAL_DK)
    ballot_box(d, 130, 250, 120, 96, INK, GOLD, CREAM, (46, 160, 90))
    f1a = fit_font(BOLD, "TAIWAN VOTES YES", 600, 62)
    d.text((380 * S, 150 * S), "TAIWAN VOTES YES", font=f1a, fill=CREAM, anchor="la")
    f1b = fit_font(BOLD, "TO NUCLEAR POWER · 7.43m, 62%", 600, 36)
    d.text((380 * S, 224 * S), "TO NUCLEAR POWER · 7.43m, 62%", font=f1b, fill=GOLD, anchor="la")
    d.rectangle([0, y1 * S, W * S, (y1 + 2) * S], fill=CREAM)

    # ---------- frame 2: Spain (tall) ----------
    y0, y1 = 348, 604
    d.rectangle([0, y0 * S, W * S, y1 * S], fill=CRIMSON)
    f2a = fit_font(BOLD, "SPAIN VOTES · 350 SEATS", 600, 54)
    d.text((44 * S, 402 * S), "SPAIN VOTES · 350 SEATS", font=f2a, fill=CREAM, anchor="la")
    f2b = fit_font(BOLD, "RESULT PENDING — DUE 21:00 CET", 600, 32)
    d.text((44 * S, 478 * S), "RESULT PENDING — DUE 21:00 CET", font=f2b, fill=YELLOW_ES, anchor="la")
    # red-yellow ballot box + voter queue on the right
    voter(d, 700, 540, 1, (232, 196, 160), (30, 30, 34))
    voter(d, 760, 548, 1, (210, 170, 140), (52, 52, 58))
    voter(d, 820, 540, 1, (232, 196, 160), (30, 30, 34))
    ballot_box(d, 920, 500, 110, 88, YELLOW_ES, CRIMSON_DK, CREAM, INK)
    d.rectangle([0, y1 * S, W * S, (y1 + 2) * S], fill=CREAM)

    # ---------- frame 3: Israel (thin) ----------
    y0, y1 = 606, 736
    d.rectangle([0, y0 * S, W * S, y1 * S], fill=NAVY)
    number_chip(d, 56, (y0 + y1) // 2, 3, GOLD, INK)
    handshake_figures(d, 210, (y0 + y1) // 2 - 6, 1)
    f3 = fit_font(BOLD, "NETANYAHU OFFERS EISENKOT", 640, 38)
    d.text((330 * S, 632 * S), "NETANYAHU OFFERS EISENKOT", font=f3, fill=CREAM, anchor="la")
    d.text((330 * S, 678 * S), "FIRST TURN AS PM", font=f3, fill=GOLD, anchor="la")
    d.rectangle([0, y1 * S, W * S, (y1 + 2) * S], fill=CREAM)

    # ---------- frame 4: Riyadh (thin) ----------
    y0, y1 = 738, 868
    d.rectangle([0, y0 * S, W * S, y1 * S], fill=NIGHT)
    f4 = fit_font(BOLD, "SAUDI INTERCEPTS MISSILE", 600, 38)
    d.text((44 * S, 764 * S), "SAUDI INTERCEPTS MISSILE", font=f4, fill=CREAM, anchor="la")
    d.text((44 * S, 810 * S), "HOUTHIS CLAIM RIYADH ATTACK", font=f4, fill=ORANGE, anchor="la")
    missile_scene(d, 700, y0 + 6, 1000, y1 - 4)

    # ---------- frame 5: Davis Cup (thin) ----------
    y0, y1 = 868, 1000
    d.rectangle([0, y0 * S, W * S, y1 * S], fill=GREEN)
    number_chip(d, 56, (y0 + y1) // 2, 5, BALL_YELLOW, INK)
    tennis_racket(d, 200, (y0 + y1) // 2 + 6, 1)
    f5 = fit_font(BOLD, "ALCARAZ SENDS SPAIN", 640, 38)
    d.text((330 * S, 894 * S), "ALCARAZ SENDS SPAIN", font=f5, fill=CREAM, anchor="la")
    d.text((330 * S, 940 * S), "TO DAVIS CUP FINAL", font=f5, fill=BALL_YELLOW, anchor="la")

    # ---------- footer: sources ----------
    d.rectangle([0, 1000 * S, W * S, H * S], fill=INK)
    f_f = font(REG, 14)
    text_centred(d, 512, 1006, "SOURCES: TAIWAN CEC · NYT · BBC · THE HINDU · ATP", f_f, MUTED)

    img = img.resize((W, H), Image.LANCZOS)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    draw_image()
