#!/usr/bin/env python3
"""Deny Everything: a golden retriever sits proudly in the middle of
an exploded sofa cushion, white fluff everywhere, wearing the calm of
a dog who is certain nothing happened.

Editorial cartoon drawn procedurally with Pillow at 2x, downscaled to
1024x1024. Writes entry.png to $MAKEFUN_OUTPUT_DIR (default /output).
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2
W = H = 1024

INK = (58, 38, 28)
WALL_TOP = (250, 238, 214)
WALL_BOT = (243, 219, 178)
FLOOR = (196, 141, 96)
FLOOR_D = (170, 117, 76)
SOFA = (24, 116, 120)
SOFA_D = (16, 88, 94)
SOFA_L = (42, 142, 146)
CUSHION = (32, 132, 136)
FLUFF = (255, 253, 248)
FLUFF_SH = (232, 226, 214)
GOLD = (232, 168, 74)
GOLD_D = (198, 128, 46)
GOLD_L = (247, 199, 112)
CREAM = (252, 231, 188)
NOSE = (52, 34, 30)
TONGUE = (238, 130, 140)


def sc(v):
    return v * S


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ellipse(d, cx, cy, rx, ry, fill, outline=None, width=0):
    d.ellipse([sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)],
              fill=fill, outline=outline, width=int(sc(width)) if width else 1)


def rrect(d, x0, y0, x1, y1, r, fill, outline=None, width=0):
    d.rounded_rectangle([sc(x0), sc(y0), sc(x1), sc(y1)], radius=sc(r),
                        fill=fill, outline=outline,
                        width=int(sc(width)) if width else 1)


def poly(d, seq, fill, outline=None, width=0):
    d.polygon(pts(seq), fill=fill)
    if outline:
        d.line(pts(seq + [seq[0]]), fill=outline, width=int(sc(width)),
               joint="curve")


def line(d, seq, fill, width):
    d.line(pts(seq), fill=fill, width=int(sc(width)), joint="curve")


def arc(d, cx, cy, rx, ry, a0, a1, fill, width):
    d.arc([sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)], a0, a1,
          fill=fill, width=int(sc(width)))


def blob_pts(cx, cy, rx, ry, seed, wobble=0.16, n=26):
    rnd = random.Random(seed)
    out = []
    phase = rnd.uniform(0, 6.28)
    for i in range(n):
        a = 2 * math.pi * i / n
        w = 1 + wobble * math.sin(3 * a + phase) + rnd.uniform(-0.05, 0.05)
        out.append((cx + rx * w * math.cos(a), cy + ry * w * math.sin(a)))
    return out


def fluff_cloud(d, cx, cy, rx, ry, seed, outline=True):
    """A puffy cloud of cushion stuffing: overlapping lobes."""
    rnd = random.Random(seed)
    lobes = [(0, 0, 1.0), (-0.55, 0.18, 0.62), (0.55, 0.15, 0.66),
             (-0.3, -0.32, 0.6), (0.32, -0.3, 0.58), (0, 0.34, 0.7)]
    for dx, dy, k in lobes:
        ellipse(d, cx + dx * rx, cy + dy * ry, rx * 0.52 * k + 14,
                ry * 0.62 * k + 10, FLUFF)
    if outline:
        poly(d, blob_pts(cx, cy, rx, ry, seed, 0.10), None)
        # scalloped bottom edge hints
        for i in range(4):
            x = cx - rx * 0.62 + i * rx * 0.42
            arc(d, x, cy + ry * 0.5, rx * 0.17, ry * 0.3, 25, 155,
                FLUFF_SH, 4)
    # soft inner shading arcs
    for i in range(2):
        x = cx + rnd.uniform(-0.45, 0.45) * rx
        y = cy + rnd.uniform(-0.25, 0.25) * ry
        arc(d, x, y, rx * 0.16, ry * 0.24, 210, 330, FLUFF_SH, 4)


def torn_flap(d, base, tip, width, fill):
    """A jagged triangle of ripped cushion fabric."""
    bx, by = base
    tx, ty = tip
    mx, my = (bx + tx) / 2, (by + ty) / 2
    dx, dy = tx - bx, ty - by
    ln = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / ln, dx / ln
    seq = [(bx + nx * width, by + ny * width),
           (mx + nx * width * 0.55, my + ny * width * 0.55),
           (mx + dx * 0.12, my + dy * 0.12),
           (tx, ty),
           (mx - dx * 0.1, my - dy * 0.1),
           (mx - nx * width * 0.55, my - ny * width * 0.55),
           (bx - nx * width, by - ny * width)]
    poly(d, seq, fill, INK, 5)
    # stitching along the flap
    for t in (0.25, 0.5, 0.75):
        x = bx + dx * t
        y = by + dy * t
        line(d, [(x - nx * 9, y - ny * 9), (x + nx * 9, y + ny * 9)],
             (250, 240, 210), 4)


def draw():
    img = Image.new("RGB", (W * S, H * S), WALL_TOP)
    d = ImageDraw.Draw(img)

    # --- room -------------------------------------------------------
    for y in range(0, 800, 4):
        d.rectangle([0, sc(y), sc(W), sc(y + 4)],
                    fill=lerp(WALL_TOP, WALL_BOT, y / 800))
    d.rectangle([0, sc(800), sc(W), sc(H)], fill=FLOOR)
    for i in range(6):
        y = 826 + i * 36
        line(d, [(0, y), (W, y - 8)], FLOOR_D, 3)
    # crooked picture frame on the wall: collateral damage
    poly(d, [(96, 120), (252, 96), (268, 232), (112, 256)], (255, 251, 240),
         INK, 6)
    poly(d, [(116, 138), (236, 120), (248, 216), (128, 234)], (190, 220, 224))
    ellipse(d, 182, 158, 26, 26, (244, 190, 80))
    poly(d, [(128, 234), (182, 182), (214, 210), (248, 216)], (120, 170, 130))

    # --- sofa -------------------------------------------------------
    # backrest
    rrect(d, 108, 330, 916, 700, 70, SOFA, INK, 7)
    rrect(d, 140, 362, 884, 660, 54, SOFA_L)
    # back cushions (left/right intact-ish, centre hidden by dog)
    rrect(d, 158, 378, 400, 620, 42, CUSHION, SOFA_D, 5)
    rrect(d, 624, 378, 866, 620, 42, CUSHION, SOFA_D, 5)
    for cx in (279, 745):  # buttons
        ellipse(d, cx, 499, 13, 13, SOFA_D)
    # seat base
    rrect(d, 96, 648, 928, 806, 46, SOFA, INK, 7)
    # intact side seat cushions
    rrect(d, 150, 622, 392, 712, 34, CUSHION, SOFA_D, 5)
    rrect(d, 632, 622, 874, 712, 34, CUSHION, SOFA_D, 5)
    # arms
    rrect(d, 64, 500, 196, 800, 58, SOFA, INK, 7)
    rrect(d, 828, 500, 960, 800, 58, SOFA, INK, 7)
    ellipse(d, 130, 512, 66, 40, SOFA_L, INK, 6)
    ellipse(d, 894, 512, 66, 40, SOFA_L, INK, 6)
    # little legs
    for x in (150, 850):
        poly(d, [(x, 800), (x + 34, 800), (x + 26, 852), (x + 8, 852)],
             (96, 62, 40), INK, 5)

    # --- the exploded centre cushion --------------------------------
    # torn fabric shell the dog sits in
    poly(d, [(330, 716), (352, 612), (420, 660), (470, 596), (540, 652),
             (596, 592), (650, 656), (694, 616), (700, 716), (620, 756),
             (420, 756)], SOFA_D, INK, 6)
    # ripped flaps bursting outward
    # burst seam: dashed stitching sprung open along the shell rim
    for i in range(11):
        x = 356 + i * 32
        y = 700 - 26 * math.sin(i / 10 * math.pi)
        line(d, [(x - 8, y), (x + 8, y - 6)], (250, 240, 210), 5)
    # a spring escaping
    spring = [(706 + 16 * math.sin(t * 2.4), 700 - t * 26) for t in
              [i * 0.55 for i in range(9)]]
    line(d, spring, (120, 124, 132), 6)

    # fluff mound behind/around where the dog will sit
    # stuffing bursting out behind the dog, haloing the torso
    fluff_cloud(d, 316, 560, 104, 88, 14)
    fluff_cloud(d, 708, 556, 104, 88, 15)
    fluff_cloud(d, 512, 500, 150, 70, 16)
    fluff_cloud(d, 330, 668, 130, 74, 11)
    fluff_cloud(d, 694, 668, 130, 74, 12)
    fluff_cloud(d, 512, 716, 210, 84, 13)
    # ripped fabric flaps fly out over the stuffing, tips clear of it
    torn_flap(d, (380, 656), (196, 566), 46, CUSHION)
    torn_flap(d, (648, 652), (836, 556), 46, CUSHION)
    torn_flap(d, (404, 616), (300, 452), 34, SOFA_L)
    torn_flap(d, (626, 612), (734, 446), 34, SOFA_L)
    torn_flap(d, (356, 700), (222, 716), 30, SOFA_D)
    torn_flap(d, (676, 700), (812, 722), 30, SOFA_D)

    # --- the dog ------------------------------------------------------
    # tail thumping out to the right, wag arcs
    poly(d, blob_pts(756, 716, 104, 52, 21, 0.22), GOLD, INK, 6)
    poly(d, blob_pts(822, 678, 62, 44, 22, 0.22), GOLD_L, INK, 5)
    poly(d, blob_pts(846, 646, 36, 30, 23, 0.2), CREAM)
    for r in (52, 82):
        arc(d, 838, 640, r, r * 0.8, -58, 6, INK, 5)

    # haunches spread proudly in the fluff
    ellipse(d, 392, 700, 108, 96, GOLD, INK, 7)
    ellipse(d, 632, 700, 108, 96, GOLD, INK, 7)
    # hind paws poking out front
    ellipse(d, 356, 788, 62, 34, GOLD_L, INK, 6)
    ellipse(d, 668, 788, 62, 34, GOLD_L, INK, 6)
    for px in (356, 668):
        for dx in (-22, 0, 22):
            line(d, [(px + dx, 772), (px + dx, 792)], GOLD_D, 5)

    # torso: chest out, sitting tall
    poly(d, blob_pts(512, 586, 138, 168, 31, 0.05), GOLD, INK, 7)
    poly(d, blob_pts(512, 616, 92, 128, 32, 0.08), CREAM)
    # chest feathering zigzags
    for i, y in enumerate((560, 606, 652)):
        zig = [(452 + j * 24, y + (14 if j % 2 else 0)) for j in range(6)]
        line(d, zig, (233, 205, 160), 5)

    # front legs planted straight, paws side by side on the fluff
    for lx in (446, 578):
        rrect(d, lx - 34, 640, lx + 34, 796, 30, GOLD, INK, 6)
        ellipse(d, lx, 800, 46, 28, GOLD_L, INK, 6)
        for dx in (-16, 16):
            line(d, [(lx + dx, 786), (lx + dx, 806)], GOLD_D, 5)

    # ears: one up-ish, one flopped flat (the tell)
    poly(d, blob_pts(392, 392, 56, 118, 41, 0.14), GOLD_D, INK, 7)
    poly(d, blob_pts(636, 404, 58, 104, 42, 0.14), GOLD_D, INK, 7)
    poly(d, blob_pts(398, 410, 32, 82, 43, 0.14), GOLD)
    poly(d, blob_pts(630, 420, 32, 70, 44, 0.14), GOLD)

    # head held high
    poly(d, blob_pts(512, 366, 132, 122, 51, 0.045), GOLD, INK, 7)
    # forehead blaze + cheek fluff
    poly(d, blob_pts(512, 300, 52, 58, 52, 0.1), GOLD_L)
    poly(d, blob_pts(414, 448, 44, 40, 53, 0.16), GOLD_L)
    poly(d, blob_pts(610, 448, 44, 40, 54, 0.16), GOLD_L)

    # muzzle
    ellipse(d, 512, 442, 76, 56, CREAM, INK, 6)
    ellipse(d, 512, 414, 34, 24, NOSE)
    ellipse(d, 500, 406, 11, 7, (120, 96, 90))
    # flat, innocent mouth: a tiny straight line, chin up
    line(d, [(512, 436), (512, 458)], INK, 6)
    line(d, [(478, 466), (546, 464)], INK, 7)
    # one speck of fluff stuck to the chin
    fluff_cloud(d, 556, 478, 30, 20, 61, outline=False)

    # eyes: heavy-lidded side-eye, glancing away from the wreckage
    for ex in (452, 572):
        ellipse(d, ex, 356, 30, 26, (255, 255, 255), INK, 5)
        ellipse(d, ex + 13, 360, 13, 15, NOSE)          # pupils slid right
        ellipse(d, ex + 17, 354, 4, 5, (255, 255, 255))
        # lowered lid: unimpressed
        poly(d, [(ex - 31, 340), (ex + 31, 336), (ex + 31, 352),
                 (ex - 31, 356)], GOLD)
        line(d, [(ex - 31, 354), (ex + 31, 350)], INK, 6)
    # raised brows: "who, me?"
    arc(d, 452, 318, 36, 20, 195, 330, INK, 7)
    arc(d, 572, 314, 36, 20, 210, 345, INK, 7)
    # fluff tuft perched on top of the head, unnoticed
    fluff_cloud(d, 512, 238, 62, 36, 71, outline=False)

    # --- fluff everywhere -------------------------------------------
    # drifts on the floor
    fluff_cloud(d, 196, 892, 150, 56, 81)
    fluff_cloud(d, 512, 928, 190, 58, 82)
    fluff_cloud(d, 836, 888, 146, 54, 83)
    fluff_cloud(d, 356, 856, 96, 40, 84)
    fluff_cloud(d, 676, 852, 100, 42, 85)
    # on the sofa arms and back
    fluff_cloud(d, 128, 492, 74, 40, 86, outline=False)
    fluff_cloud(d, 900, 488, 70, 38, 87, outline=False)
    fluff_cloud(d, 262, 356, 84, 40, 88, outline=False)
    fluff_cloud(d, 768, 350, 88, 42, 89, outline=False)
    # airborne tufts drifting down
    rnd = random.Random(99)
    for i in range(26):
        x = rnd.uniform(50, 974)
        y = rnd.uniform(60, 640)
        if 360 < x < 664 and 210 < y < 560:
            continue  # keep the face clear
        r = rnd.uniform(12, 30)
        fluff_cloud(d, x, y, r, r * 0.66, 100 + i, outline=False)
    # a few loose threads from the burst seam
    for (x0, y0, x1, y1) in ((330, 600, 282, 548), (696, 596, 748, 540),
                             (452, 566, 428, 500)):
        line(d, [(x0, y0), ((x0 + x1) / 2 + 14, (y0 + y1) / 2), (x1, y1)],
             (250, 240, 210), 4)

    # deadpan denial, editorial-cartoon style
    poly(d, [(648, 176), (596, 268), (700, 188)], (255, 255, 255), INK, 6)
    rrect(d, 556, 48, 986, 196, 44, (255, 255, 255), INK, 7)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sc(38))
    except Exception:
        font = ImageFont.load_default(size=sc(38))
    d.multiline_text((sc(771), sc(122)), "It was like that\nwhen I got here.",
                     font=font, fill=INK, anchor="mm", align="center",
                     spacing=sc(8))

    img = img.resize((W, H), Image.LANCZOS)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    draw().save(path, "PNG", optimize=True)
    os.chmod(path, 0o644)
    print(path)


if __name__ == "__main__":
    main()
