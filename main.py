#!/usr/bin/env python3
"""Caption-free cartoon: a frantic one-man-band alarm clock vs a blissfully
sleeping orange cat. Drawn entirely with Pillow at 3x and downscaled."""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

SS = 3
W = H = 1024
INK = (51, 36, 61)
CREAM = (255, 243, 214)
GOLD = (255, 201, 60)
GOLD_D = (232, 154, 32)
RED = (232, 72, 63)
RED_D = (190, 44, 44)
ORANGE = (245, 154, 60)
ORANGE_D = (217, 111, 30)
ORANGE_L = (255, 190, 105)
TEAL = (47, 168, 160)
TEAL_D = (31, 128, 124)
YELLOW = (255, 217, 77)

img = Image.new("RGB", (W * SS, H * SS), (39, 53, 94))
d = ImageDraw.Draw(img, "RGBA")


def s(v):
    return v * SS


def box(x0, y0, x1, y1):
    return [s(x0), s(y0), s(x1), s(y1)]


def E(x0, y0, x1, y1, fill, outline=INK, width=7):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=s(width) if outline else 1)


def C(cx, cy, r, fill, outline=INK, width=7):
    E(cx - r, cy - r, cx + r, cy + r, fill, outline, width)


def L(pts, fill=INK, width=8):
    d.line([(s(x), s(y)) for x, y in pts], fill=fill, width=s(width), joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def P(pts, fill, outline=INK, width=7):
    d.polygon([(s(x), s(y)) for x, y in pts], fill=fill)
    if outline:
        L(pts + [pts[0]], outline, width)


def RR(x0, y0, x1, y1, rad, fill, outline=INK, width=7):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=s(rad), fill=fill,
                        outline=outline, width=s(width) if outline else 1)


def ARC(x0, y0, x1, y1, a0, a1, fill=INK, width=8):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=s(width))


def PIE(x0, y0, x1, y1, a0, a1, fill, outline=INK, width=7):
    d.pieslice(box(x0, y0, x1, y1), a0, a1, fill=fill,
               outline=outline, width=s(width) if outline else 1)


def rot_ellipse(cx, cy, rx, ry, angle, fill, outline=INK, width=7):
    pad = int(max(rx, ry) + width + 4)
    layer = Image.new("RGBA", (pad * 2 * SS, pad * 2 * SS), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(pad - rx, pad - ry, pad + rx, pad + ry), fill=fill,
               outline=outline, width=s(width) if outline else 1)
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    img.paste(layer, (s(cx - pad), s(cy - pad)), layer)


def star(cx, cy, r, fill, outline=None, width=4, rot=-90):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = math.radians(rot + i * 36)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    P(pts, fill, outline, width)


def moon(cx, cy, r, fill, bg):
    C(cx, cy, r, fill, None)
    C(cx + r * 0.45, cy - r * 0.25, r * 0.85, bg, None)


def drop(cx, cy, r, fill=(110, 200, 255), angle=0):
    pts = []
    for i in range(25):
        t = i / 24 * 2 * math.pi
        # teardrop: narrow at top
        x = math.sin(t) * r * (0.55 + 0.45 * (1 - math.cos(t)) / 2)
        y = -math.cos(t) * r * 1.35
        ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    P(pts, fill, INK, 5)
    C(cx - r * 0.3, cy + r * 0.35, r * 0.22, (255, 255, 255, 200), None)


def shadow(cx, cy, rx, ry, alpha=70):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=(20, 14, 40, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(s(10)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))


# ---------------------------------------------------------------- background
# wall gradient: deep night blue at top warming toward the floor
for y in range(H):
    t = y / H
    col = (int(38 + 34 * t), int(50 + 30 * t), int(96 + 26 * t))
    d.line([(0, s(y)), (s(W), s(y))], fill=col, width=s(1) + 1)
# wallpaper dots
for row, yy in enumerate(range(46, 800, 74)):
    for xx in range(40 + (37 if row % 2 else 0), 1024, 74):
        C(xx, yy, 5, (255, 255, 255, 26), None)
# floor
d.rectangle(box(0, 818, 1024, 1024), fill=(138, 90, 59))
d.rectangle(box(0, 818, 1024, 836), fill=(104, 64, 40))
for yy in range(862, 1024, 44):
    L([(0, yy), (1024, yy)], (110, 68, 42), 4)
for xx in range(60, 1024, 170):
    L([(xx, 836), (xx - 46, 1024)], (110, 68, 42), 4)
# rug with rings
for i, col in enumerate([(122, 62, 96), (160, 84, 110), (196, 116, 128), (226, 156, 150)]):
    E(120 + i * 46, 862 + i * 20, 980 - i * 46, 1012 - i * 20, col, None)

# window with sunrise, centre-top
RR(408, 52, 668, 316, 26, (255, 214, 150), INK, 9)
for y in range(64, 306):
    t = (y - 64) / 242
    col = (int(255 - 30 * t), int(196 - 66 * t), int(120 - 20 * t))
    d.line([(s(420), s(y)), (s(656), s(y))], fill=col, width=s(1) + 1)
C(538, 268, 62, (255, 240, 190), None)          # rising sun
for a in range(0, 360, 30):                      # sun rays
    x0 = 538 + 76 * math.cos(math.radians(a)); y0 = 268 + 76 * math.sin(math.radians(a))
    x1 = 538 + 96 * math.cos(math.radians(a)); y1 = 268 + 96 * math.sin(math.radians(a))
    if y1 < 312:
        L([(x0, y0), (x1, y1)], (255, 240, 190), 7)
E(420, 238, 560, 330, (94, 84, 130), None)       # hills
E(540, 226, 680, 330, (74, 66, 112), None)
RR(408, 52, 668, 316, 26, None, INK, 9)
L([(538, 56), (538, 312)], INK, 8)
L([(412, 184), (664, 184)], INK, 8)
# curtains
for x0, flip in ((384, 1), (692, -1)):
    pts = [(x0, 40), (x0 + 58 * flip, 40), (x0 + 40 * flip, 190),
           (x0 + 52 * flip, 330), (x0 + 6 * flip, 330), (x0 + 16 * flip, 180)]
    P(pts, (196, 70, 92), INK, 7)
    for k in range(3):
        L([(x0 + (14 + k * 14) * flip, 56), (x0 + (10 + k * 12) * flip, 316)],
          (160, 48, 72), 5)
L([(372, 40), (704, 40)], GOLD_D, 10)
C(372, 40, 13, GOLD, INK, 5); C(704, 40, 13, GOLD, INK, 5)

# crooked picture (shaken by the racket), top-left
pic = Image.new("RGBA", (s(210), s(190)), (0, 0, 0, 0))
pd = ImageDraw.Draw(pic)
pd.rounded_rectangle(box(6, 6, 204, 184), radius=s(10), fill=(255, 246, 224),
                     outline=INK, width=s(9))
pd.ellipse(box(66, 34, 144, 112), fill=GOLD, outline=INK, width=s(6))
for a in range(0, 360, 45):
    pd.line([(s(105 + 52 * math.cos(math.radians(a))), s(73 + 52 * math.sin(math.radians(a)))),
             (s(105 + 68 * math.cos(math.radians(a))), s(73 + 68 * math.sin(math.radians(a))))],
            fill=GOLD_D, width=s(7))
pd.polygon([(s(18), s(172)), (s(80), s(112)), (s(126), s(150)), (s(162), s(120)),
            (s(192), s(172))], fill=TEAL)
pic = pic.rotate(9, resample=Image.BICUBIC, expand=True)
img.paste(pic, (s(38), s(46)), pic)

# stars still fading top-right + sleepy moon
for (x, y, r) in [(806, 96, 17), (884, 66, 13), (946, 140, 19), (764, 178, 11), (962, 240, 12)]:
    star(x, y, r, (255, 238, 170))
moon(872, 196, 40, (255, 238, 170), (52, 66, 116))
ARC(848, 196, 880, 222, 20, 160, INK, 5)  # moon's closed eye

shadow(720, 916, 300, 42, 80)
shadow(272, 916, 210, 36, 80)

# ---------------------------------------------------------------- cat bed
# headboard + mattress
RR(872, 470, 996, 876, 34, (122, 76, 52), INK, 8)
for xx in (902, 936, 968):
    L([(xx, 500), (xx, 850)], (96, 56, 36), 6)
C(934, 462, 26, (150, 98, 64), INK, 7)
RR(428, 726, 994, 884, 42, (250, 240, 226), INK, 8)     # mattress
RR(428, 726, 994, 786, 42, (255, 250, 240), None)
L([(440, 838), (982, 838)], (214, 196, 172), 5)
for xx in range(492, 980, 62):                          # mattress buttons
    C(xx, 806, 6, (214, 196, 172), None)
# big pillow behind the cat's head
rot_ellipse(806, 548, 196, 128, -14, (196, 178, 232), INK, 8)
rot_ellipse(806, 548, 158, 96, -14, (214, 198, 242), None)
for (x, y) in [(700, 500), (880, 470), (920, 580), (730, 610)]:
    star(x, y, 13, (255, 255, 255, 160))

# ---------------------------------------------------------------- the cat
# tail curling round the front of the bed, striped
tail_pts = [(560 + 300 * math.sin(t), 856 + 34 * math.cos(t * 1.6))
            for t in [i / 40 * 1.9 for i in range(41)]]
L(tail_pts, ORANGE, 42)
for i in range(4, 40, 7):
    x, y = tail_pts[i]
    L([(x - 7, y - 18), (x + 9, y + 18)], ORANGE_D, 9)
C(tail_pts[-1][0], tail_pts[-1][1], 24, ORANGE_L, INK, 6)

# body: a huge loaf sunk into the mattress
E(498, 540, 972, 848, ORANGE, INK, 9)
E(540, 596, 920, 830, ORANGE_L, None)                    # belly light
for (x, y, a) in [(600, 590, -30), (676, 562, -18), (756, 552, -6),
                  (838, 562, 10), (906, 596, 26)]:       # back stripes
    L([(x, y), (x + 26 * math.sin(math.radians(a)), y + 52)], ORANGE_D, 17)
# blanket pulled up over the lower body, moon-and-star pattern
blanket = [(512, 700), (640, 664), (790, 660), (918, 692), (962, 760),
           (950, 846), (560, 846), (508, 780)]
P(blanket, TEAL, INK, 8)
L([(512, 700), (640, 664), (790, 660), (918, 692)], TEAL_D, 20)
for (x, y) in [(596, 748), (700, 796), (812, 736), (896, 792), (650, 716), (770, 812)]:
    star(x, y, 15, (255, 238, 170))
moon(726, 742, 20, (255, 238, 170), TEAL)
moon(862, 716, 16, (255, 238, 170), TEAL)
for (x, y) in [(560, 800), (660, 764), (842, 822), (918, 740)]:
    C(x, y, 7, (255, 255, 255, 170), None)

# head: enormous, blissful, turned three-quarters toward the clock
# ears first (behind head)
P([(596, 452), (566, 322), (692, 392)], ORANGE, INK, 8)
P([(604, 424), (590, 356), (658, 398)], (255, 170, 170), None)
P([(838, 400), (916, 300), (934, 446)], ORANGE, INK, 8)
P([(856, 398), (902, 340), (912, 424)], (255, 170, 170), None)
C(756, 540, 178, ORANGE, INK, 9)
# forehead stripes
for (x, tilt) in [(690, -14), (742, -4), (796, 8)]:
    L([(x, 392), (x + tilt, 448)], ORANGE_D, 16)
# cheek stripes
for (x, y, dx) in [(592, 540, -34), (600, 588, -30), (916, 528, 32), (910, 578, 28)]:
    L([(x, y), (x + dx, y + 12)], ORANGE_D, 13)
# muzzle
E(646, 566, 856, 692, (255, 227, 186), None)
# closed eyes: deep happy arcs with lashes
ARC(622, 486, 712, 552, 15, 165, INK, 11)
ARC(788, 486, 878, 552, 15, 165, INK, 11)
for (x, y, dx) in [(630, 528, -16), (870, 528, 16)]:
    L([(x, y), (x + dx, y + 14)], INK, 8)
# brows raised in contentment
ARC(630, 452, 706, 500, 200, 330, ORANGE_D, 9)
ARC(796, 452, 872, 500, 210, 340, ORANGE_D, 9)
# nose + mouth + drool of deep sleep
P([(726, 578), (776, 578), (751, 606)], (240, 110, 130), INK, 6)
ARC(700, 588, 752, 640, 10, 150, INK, 8)
ARC(750, 588, 802, 640, 30, 170, INK, 8)
drop(792, 662, 13, (150, 215, 255))
# whiskers, drooping with sleep
for (x0, y0, x1, y1) in [(648, 596, 540, 578), (648, 620, 544, 632),
                         (646, 644, 560, 682), (856, 596, 956, 574),
                         (856, 620, 952, 630), (854, 644, 940, 680)]:
    L([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 + 12), (x1, y1)], (255, 250, 240), 6)
# blush
E(606, 584, 668, 624, (255, 150, 140, 150), None)
E(840, 584, 902, 624, (255, 150, 140, 150), None)
# sleep bubble swelling from the nose, clear of the closed eye
C(704, 602, 14, (190, 230, 255, 110), (255, 255, 255), 4)
C(668, 582, 21, (190, 230, 255, 90), (255, 255, 255), 4)
C(660, 574, 6, (255, 255, 255, 220), None)
# one paw draped over its own ear, the other hugging a fish plush
rot_ellipse(606, 428, 96, 44, 38, ORANGE, INK, 8)
for k in range(3):
    ARC(548 + k * 26, 392 + k * 8, 584 + k * 26, 428 + k * 8, 300, 80, ORANGE_D, 7)
# fish plush tucked under the chin, scales and tail fin readable
P([(928, 688), (984, 640), (980, 724), (936, 736)], (90, 160, 220), INK, 7)
rot_ellipse(862, 712, 92, 48, -18, (120, 190, 240), INK, 7)
for (x, y) in [(856, 692), (888, 700), (856, 722), (888, 730), (824, 706)]:
    ARC(x - 18, y - 18, x + 18, y + 18, 300, 80, (70, 140, 205), 6)
P([(862, 668), (896, 640), (906, 676)], (90, 160, 220), INK, 6)   # dorsal fin
C(806, 696, 10, INK, None)                                        # fish eye
C(809, 692, 3, (255, 255, 255), None)
ARC(776, 700, 806, 728, 300, 90, INK, 6)                          # fish mouth
rot_ellipse(812, 740, 78, 40, 18, ORANGE, INK, 8)  # paw hugging it
for k in range(3):
    L([(756 + k * 24, 720 + k * 4), (750 + k * 24, 746 + k * 4)], ORANGE_D, 7)
# paw dangling off the mattress edge, utterly limp
rot_ellipse(556, 812, 40, 84, 12, ORANGE, INK, 8)
for k in range(3):
    L([(532 + k * 24, 872), (530 + k * 24, 892)], ORANGE_D, 7)

# ---------------------------------------------------------------- the clock
CX, CY, CR = 272, 552, 178
# vibration ghosts: the whole body is rattling
for off, alpha in ((-22, 90), (22, 90), (-40, 45), (40, 45)):
    ARC(CX - CR + off, CY - CR, CX + CR + off, CY + CR, 110, 250,
        (232, 72, 63, alpha), 10)
    ARC(CX - CR + off, CY - CR, CX + CR + off, CY + CR, -70, 70,
        (232, 72, 63, alpha), 10)

# legs: one stamping an air horn, one kicking toward the bed
L([(206, 700), (168, 806), (158, 880)], INK, 30)
L([(206, 700), (168, 806), (158, 880)], RED_D, 18)
L([(348, 692), (416, 796), (466, 812)], INK, 30)
L([(348, 692), (416, 796), (466, 812)], RED_D, 18)
rot_ellipse(150, 892, 58, 26, -6, (52, 64, 120), INK, 7)   # shoe on the horn
rot_ellipse(494, 816, 56, 25, -14, (52, 64, 120), INK, 7)  # kicking the bed frame
L([(456, 806), (530, 800)], (255, 255, 255), 7)
L([(112, 884), (190, 878)], (255, 255, 255), 8)
# air horn being stamped flat
P([(84, 922), (196, 898), (200, 946), (92, 958)], (240, 90, 90), INK, 7)
E(70, 914, 104, 962, GOLD, INK, 7)
C(214, 922, 20, (90, 160, 220), INK, 6)
for (x, y, r) in [(66, 884, 12), (44, 922, 9), (70, 962, 10)]:
    ARC(x - r, y - r, x + r, y + r, 90, 270, YELLOW, 7)

# left arm raised outside the silhouette, crashing a cymbal on its own bell
L([(116, 556), (52, 452), (62, 368)], INK, 30)
L([(116, 556), (52, 452), (62, 368)], RED_D, 18)
C(64, 360, 24, CREAM, INK, 7)                              # glove hand
rot_ellipse(66, 308, 80, 30, 38, GOLD, INK, 7)             # cymbal
rot_ellipse(66, 308, 48, 17, 38, (255, 224, 130), None)
C(66, 308, 13, GOLD_D, INK, 5)
for r in (106, 134):
    ARC(66 - r, 308 - r, 66 + r, 308 + r, 150, 245, YELLOW, 8)


def bell(cx, cy, angle):
    """A proper alarm bell: dome with a flat rim, tilted outward."""
    pad = 120
    layer = Image.new("RGBA", (pad * 2 * SS, pad * 2 * SS), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.pieslice(box(pad - 86, pad - 78, pad + 86, pad + 78), 180, 360,
                fill=GOLD, outline=INK, width=s(8))
    ld.rounded_rectangle(box(pad - 92, pad - 14, pad + 92, pad + 16),
                         radius=s(14), fill=GOLD_D, outline=INK, width=s(7))
    ld.arc(box(pad - 62, pad - 58, pad + 30, pad + 30), 190, 300,
           fill=(255, 240, 190), width=s(13))
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    img.paste(layer, (s(cx - pad), s(cy - pad)), layer)


# bells + hammer, ringing themselves ragged
for bx, ang in ((164, 32), (380, -32)):
    bell(bx, 356, ang)
    for r in (104, 132):
        ARC(bx - r, 356 - r, bx + r, 356 + r,
            180, 300, YELLOW, 8) if bx < CX else ARC(
            bx - r, 356 - r, bx + r, 356 + r, 240, 360, YELLOW, 8)
L([(CX, 396), (CX - 34, 322)], INK, 12)                    # hammer stalk
C(CX - 40, 312, 24, RED_D, INK, 7)                         # hammer ball
L([(196, 404), (164, 372)], INK, 14)                       # bell struts
L([(348, 404), (380, 372)], INK, 14)
C(CX, 392, 17, GOLD_D, INK, 6)                             # top knob

# body + face
C(CX, CY, CR, RED, INK, 10)
ARC(CX - CR + 16, CY - CR + 16, CX + CR - 16, CY + CR - 16, 96, 196,
    (255, 140, 120), 16)                                   # rim light
C(CX, CY, 146, CREAM, INK, 8)
for i in range(12):                                        # hour ticks
    a = math.radians(i * 30)
    r0 = 118 if i % 3 == 0 else 126
    L([(CX + r0 * math.sin(a), CY - r0 * math.cos(a)),
       (CX + 138 * math.sin(a), CY - 138 * math.cos(a))], INK,
      11 if i % 3 == 0 else 6)
# clock hands straining past seven, between the eyes
L([(CX, CY - 4), (CX + 6, CY - 112)], INK, 13)
L([(CX, CY - 4), (CX - 62, CY + 40)], INK, 15)
C(CX, CY - 4, 14, GOLD, INK, 6)

# face: bulging eyes locked on the cat, brows knotted, mouth wide open
for ex in (CX - 66, CX + 66):
    E(ex - 42, CY - 92, ex + 42, CY - 6, (255, 255, 255), INK, 7)
    C(ex + 20, CY - 56, 17, INK, None)                     # pupils straining right
    C(ex + 26, CY - 63, 6, (255, 255, 255), None)
    ARC(ex - 42, CY - 92, ex + 42, CY - 6, 180, 330, INK, 6)
L([(CX - 108, CY - 116), (CX - 30, CY - 92)], INK, 13)     # desperate brows
L([(CX + 108, CY - 116), (CX + 30, CY - 92)], INK, 13)
# popping vein of effort on the forehead
L([(CX - 128, CY - 66), (CX - 112, CY - 48), (CX - 126, CY - 34),
   (CX - 108, CY - 20)], RED_D, 7)
E(CX - 136, CY + 26, CX - 84, CY + 62, (255, 130, 120, 170), None)
E(CX + 84, CY + 26, CX + 136, CY + 62, (255, 130, 120, 170), None)
# shouting mouth
E(CX - 64, CY + 44, CX + 64, CY + 138, (110, 26, 40), INK, 8)
PIE(CX - 64, CY + 44, CX + 64, CY + 138, 0, 180, (110, 26, 40), None)
E(CX - 40, CY + 96, CX + 40, CY + 136, (245, 120, 140), None)   # tongue
RR(CX - 44, CY + 46, CX + 44, CY + 72, 10, (255, 255, 255), INK, 5)  # teeth
L([(CX, CY + 48), (CX, CY + 70)], INK, 5)

# sweat flying off in every direction
for (x, y, r, a) in [(96, 428, 15, -50), (66, 540, 13, -80), (120, 660, 12, -110),
                     (448, 420, 14, 50), (462, 640, 12, 95), (272, 252, 13, 0),
                     (176, 268, 11, -30), (372, 262, 11, 30)]:
    drop(x, y, r, (140, 210, 255), a)

# right arm thrusting a megaphone at the cat's covered ear
L([(424, 612), (492, 556), (512, 512)], INK, 30)
L([(424, 612), (492, 556), (512, 512)], RED_D, 18)
C(514, 508, 23, CREAM, INK, 7)
# megaphone cone, narrow end at the clock, bell aimed at the paw over the ear
P([(446, 486), (588, 372), (622, 486), (486, 540)], (255, 176, 66), INK, 8)
P([(446, 486), (588, 372), (600, 420), (470, 512)], (255, 205, 110), None)
rot_ellipse(606, 430, 30, 66, -18, (240, 120, 60), INK, 8)
rot_ellipse(606, 430, 17, 46, -18, (150, 60, 50), None)
RR(430, 478, 472, 522, 12, (52, 64, 120), INK, 7)          # mouthpiece
L([(500, 528), (516, 574)], INK, 14)                       # handle
L([(492, 470), (566, 402)], (255, 255, 255, 160), 10)      # cone shine

# sound blasting out — and bouncing uselessly off the cat's paw
for r, a0, a1 in ((58, -58, 58), (92, -50, 50), (126, -42, 42)):
    ARC(606 - r, 430 - r, 606 + r, 430 + r, a0, a1, YELLOW, 11)
star(646, 392, 30, YELLOW, INK, 5)                         # impact burst on paw
star(700, 330, 20, YELLOW, INK, 4)
for r in (40, 66):                                         # deflected waves
    ARC(660 - r, 330 - r, 660 + r, 330 + r, 190, 300, (160, 220, 255), 8)
    ARC(724 - r, 268 - r, 724 + r, 268 + r, 200, 310, (160, 220, 255), 7)

# the cat's paw pressed over its ear, muffling the megaphone blast
rot_ellipse(640, 412, 68, 44, 42, ORANGE, INK, 8)
for k in range(3):
    L([(596 + k * 22, 382 + k * 14), (610 + k * 22, 402 + k * 14)], ORANGE_D, 7)
star(692, 356, 22, YELLOW, INK, 4)

# failed props on the floor: spilled coffee, a snapped drumstick, a feather
E(436, 946, 604, 986, (96, 58, 34, 200), None)
P([(462, 892), (534, 892), (524, 958), (472, 958)], (240, 240, 248), INK, 7)
E(458, 878, 538, 906, (96, 58, 34), INK, 6)                # coffee surface
ARC(528, 900, 578, 948, 300, 120, INK, 8)                  # mug handle
L([(618, 950), (690, 972)], (180, 130, 80), 11)
L([(690, 972), (712, 958)], (180, 130, 80), 11)
C(614, 948, 13, (220, 180, 130), INK, 5)
# tickling feather, ignored: a wide pink vane lying on the rug
feather = [(410, 960), (366, 922), (330, 884), (312, 852), (322, 838),
           (348, 852), (382, 886), (408, 924), (420, 950)]
P(feather, (255, 205, 225), INK, 6)
L([(414, 956), (326, 850)], (220, 140, 175), 7)
for k in range(4):
    L([(392 - k * 17, 930 - k * 21), (362 - k * 15, 916 - k * 21)],
      (220, 140, 175), 5)
    L([(392 - k * 17, 930 - k * 21), (404 - k * 15, 906 - k * 21)],
      (220, 140, 175), 5)

# soft vignette to seat the scene
vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
vd = ImageDraw.Draw(vig)
vd.ellipse(box(-260, -260, 1284, 1284), fill=(0, 0, 0, 0))
vd.rectangle(box(0, 0, 1024, 1024), fill=(16, 10, 36, 90))
vd.ellipse(box(-200, -220, 1224, 1224), fill=(0, 0, 0, 0))
vig = vig.filter(ImageFilter.GaussianBlur(s(60)))
img = Image.alpha_composite(img.convert("RGBA"), vig).convert("RGB")

out_img = img.resize((W, H), Image.LANCZOS)
try:
    os.makedirs("/output", exist_ok=True)
    path = "/output/entry.png"
    out_img.save(path, optimize=True)
except OSError:
    path = os.path.join(os.getcwd(), "entry.png")
    out_img.save(path, optimize=True)
print(path, out_img.size, os.path.getsize(path))
