#!/usr/bin/env python3
"""One Image: Santa's Reindeer Caught Napping on the Job.

A wordless holiday-card scene drawn procedurally with Pillow:
a red-nosed reindeer sprawled asleep in the snow on Christmas Eve,
harness half on, alarm clock ringing ignored, while Santa waits in
the sleigh holding out a steaming mug of coffee and a pocket watch.

Rendered at 3x supersample, downscaled to 1024x1024 entry.png.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

S = 3                 # supersample factor
W = 1024              # final size
img = Image.new("RGB", (W * S, W * S), (16, 28, 66))
d = ImageDraw.Draw(img, "RGBA")


def P(x, y):
    return (x * S, y * S)


def ell(cx, cy, rx, ry, fill, outline=None, width=1):
    d.ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)],
              fill=fill, outline=outline, width=int(width * S))


def circ(cx, cy, r, fill, outline=None, width=1):
    ell(cx, cy, r, r, fill, outline, width)


def line(pts, w, fill, joint=True):
    """Thick polyline with round caps/joints, coords in 1024 space."""
    sp = [P(x, y) for x, y in pts]
    d.line(sp, fill=fill, width=max(1, int(w * S)), joint="curve")
    if joint:
        for x, y in pts:
            circ(x, y, w / 2, fill)


def poly(pts, fill, outline=None, width=1):
    d.polygon([P(x, y) for x, y in pts], fill=fill,
              outline=outline, width=int(width * S))


def rrect(x0, y0, x1, y1, r, fill, outline=None, width=1):
    d.rounded_rectangle([P(x0, y0), P(x1, y1)], radius=r * S,
                        fill=fill, outline=outline, width=int(width * S))


def arc(cx, cy, rx, ry, a0, a1, w, fill):
    d.arc([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], a0, a1,
          fill=fill, width=max(1, int(w * S)))


def bez(p0, p1, p2, n=40):
    """Quadratic bezier sample points."""
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def rot_ell(cx, cy, rx, ry, deg, fill):
    a = math.radians(deg)
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    poly(pts, fill)


def glow(cx, cy, r, color, alpha):
    """Soft radial glow composited under current drawing."""
    layer = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([P(cx - r, cy - r), P(cx + r, cy + r)],
               fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(28 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"),
              (0, 0))
    global d
    d = ImageDraw.Draw(img, "RGBA")


rng = random.Random(20261220)

# ---------------------------------------------------------------- sky
for y in range(W):
    t = y / W
    top = (13, 24, 60)
    mid = (27, 45, 96)
    if t < 0.65:
        k = t / 0.65
        c = tuple(int(top[i] + (mid[i] - top[i]) * k) for i in range(3))
    else:
        c = mid
    d.line([P(0, y), P(W, y)], fill=c, width=S)

# stars
for _ in range(260):
    x, y = rng.uniform(0, W), rng.uniform(0, 640)
    r = rng.choice([1.2, 1.6, 2.0, 2.6])
    a = rng.randint(90, 230)
    circ(x, y, r, (235, 240, 255, a))
for _ in range(26):  # sparkle crosses
    x, y = rng.uniform(20, W - 20), rng.uniform(20, 560)
    s = rng.uniform(5, 9)
    line([(x - s, y), (x + s, y)], 2, (240, 244, 255, 200))
    line([(x, y - s), (x, y + s)], 2, (240, 244, 255, 200))

# moon, top-left
glow(148, 148, 120, (250, 240, 200), 70)
circ(148, 148, 68, (246, 236, 198))
circ(126, 128, 13, (232, 218, 175))
circ(172, 168, 10, (232, 218, 175))
circ(160, 116, 7, (236, 224, 186))
arc(148, 148, 52, 52, 60, 200, 4, (226, 210, 166))

# ---------------------------------------------------------------- distant pines + house
def pine(cx, base, h, color):
    w = h * 0.34
    for i, frac in enumerate([1.0, 0.74, 0.48]):
        yb = base - h * 0.30 * i
        yt = base - h * (0.52 + 0.24 * i)
        poly([(cx - w * frac, yb), (cx + w * frac, yb), (cx, yt)], color)
    poly([(cx - w * 0.30, base - h * 0.86), (cx + w * 0.30, base - h * 0.86),
          (cx, base - h)], (196, 216, 238))  # snowy tip


pine(28, 668, 300, (14, 44, 52))
pine(968, 668, 330, (14, 44, 52))
pine(566, 662, 150, (18, 52, 62))
pine(640, 664, 110, (18, 52, 62))

# little house, far left, warm windows
rrect(38, 556, 152, 664, 4, (62, 40, 48))
poly([(24, 562), (166, 562), (95, 500)], (44, 30, 40))
poly([(24, 562), (166, 562), (95, 500)], None)
line([(30, 558), (95, 502), (160, 558)], 10, (238, 244, 252))  # snow on roof
rrect(122, 506, 142, 548, 3, (74, 48, 44))                    # chimney
for i, (sx, sy, sr) in enumerate([(132, 492, 9), (140, 470, 12), (152, 444, 15)]):
    circ(sx, sy, sr, (200, 212, 232, 120 - i * 25))           # smoke puffs
for wx in (56, 108):
    rrect(wx, 588, wx + 28, 626, 3, (255, 196, 92))
    line([(wx + 14, 588), (wx + 14, 626)], 3, (120, 72, 40))
    line([(wx, 607), (wx + 28, 607)], 3, (120, 72, 40))
glow(95, 606, 66, (255, 190, 90), 46)

# ---------------------------------------------------------------- snow ground
ground = [(0, 656)]
for x in range(0, W + 64, 64):
    ground.append((x, 646 + 16 * math.sin(x / 190.0)))
ground += [(W, W), (0, W)]
poly(ground, (226, 236, 250))
# drift shading
for cx, cy, rx, ry, a in [(210, 920, 300, 46, 90), (760, 940, 330, 52, 80),
                           (470, 1010, 420, 60, 70), (120, 760, 190, 30, 60),
                           (880, 730, 210, 30, 55)]:
    ell(cx, cy, rx, ry, (178, 198, 228, a))
# warm light pool under the sleigh
ell(798, 796, 238, 58, (255, 214, 150, 105))
ell(798, 792, 168, 40, (255, 226, 178, 110))
# soft shadow under reindeer
ell(370, 878, 300, 40, (160, 182, 218, 110))

# ---------------------------------------------------------------- gift pillow (under his chin)
rrect(104, 736, 238, 838, 10, (24, 122, 74))
rrect(104, 736, 238, 838, 10, None, outline=(16, 92, 56), width=3)
line([(104, 786), (238, 786)], 16, (206, 38, 52))
line([(171, 736), (171, 838)], 16, (206, 38, 52))
ell(171, 736, 30, 12, (240, 244, 252))  # snow dusting on top

# ---------------------------------------------------------------- reindeer legs (folded, behind body bottom)
BROWN = (138, 84, 38)
DARK = (110, 64, 28)
HOOF = (52, 36, 30)
line([(250, 800), (150, 838)], 52, BROWN)          # front leg folded forward
rot_ell(128, 842, 34, 22, -8, HOOF)
line([(520, 806), (548, 850)], 56, BROWN)          # hind leg tucked
rot_ell(534, 862, 36, 22, 6, HOOF)

# ---------------------------------------------------------------- reindeer body
ell(392, 702, 238, 132, BROWN)
ell(392, 702, 238, 132, None, outline=DARK, width=3)
ell(408, 764, 178, 74, (248, 232, 200))            # cream belly
# fluffy tail at the rear
for tx, ty, tr in [(612, 668, 26), (628, 692, 22), (606, 700, 20)]:
    circ(tx, ty, tr, (250, 240, 222))
circ(618, 684, 18, BROWN)
# snow settled on his back
ell(414, 584, 108, 30, (244, 248, 253))
ell(360, 576, 56, 22, (250, 252, 255))

# saddle blanket, half-slipped toward the rear
blanket = [(468, 606), (584, 622), (566, 736), (452, 712)]
poly(blanket, (26, 128, 78))
poly([(468, 606), (584, 622), (578, 668), (462, 650)], (206, 38, 52))
for gx, gy in [(492, 686), (532, 694), (512, 656), (556, 648)]:
    circ(gx, gy, 9, (246, 196, 84))

# harness straps buckled on: collar + chest strap with gold bells
line(bez((318, 588), (296, 700), (322, 816)), 26, (206, 38, 52))
line(bez((452, 596), (436, 706), (458, 822)), 26, (206, 38, 52))
for bx, by in [(306, 688), (444, 640), (440, 700), (448, 760)]:
    circ(bx, by, 17, (250, 202, 88))
    circ(bx - 5, by - 6, 5, (255, 236, 170))
    line([(bx - 9, by + 8), (bx + 9, by + 8)], 4, (176, 128, 40))

# the other strap: unbuckled, dangling loose in the snow
line(bez((492, 748), (560, 838), (636, 852)), 22, (206, 38, 52))
rrect(628, 830, 672, 872, 8, None, outline=(246, 196, 84), width=9)
line([(650, 834), (650, 868)], 7, (246, 196, 84))

# slack reins drooping in a deep sag to the sleigh front
line(bez((466, 632), (560, 760), (656, 646)), 8, (104, 62, 34))
line(bez((470, 668), (566, 786), (652, 676)), 8, (88, 50, 28))

# ---------------------------------------------------------------- antlers (behind head)
ANTLER = (196, 148, 96)
def antler(base, lean):
    bx, by = base
    main = [(bx, by), (bx - 14 + lean, by - 90), (bx - 26 + lean, by - 180),
            (bx - 18 + lean, by - 252)]
    line(main, 17, ANTLER)
    line([(bx - 12 + lean, by - 84), (bx - 62 + lean, by - 150)], 12, ANTLER)
    line([(bx - 22 + lean, by - 168), (bx - 66 + lean, by - 228)], 11, ANTLER)
    line([(bx - 20 + lean, by - 210), (bx + 26 + lean, by - 268)], 11, ANTLER)
    return main


antler((238, 592), -16)
right_main = antler((292, 586), 34)

# tiny robin asleep on the right antler
rbx, rby = 334, 336
rot_ell(rbx, rby, 30, 24, -18, (122, 96, 84))
ell(rbx - 12, rby + 8, 16, 15, (216, 84, 52))       # red breast
circ(rbx + 20, rby - 14, 15, (122, 96, 84))         # head
poly([(rbx + 32, rby - 16), (rbx + 48, rby - 11), (rbx + 32, rby - 6)],
     (246, 168, 60))                                # beak
arc(rbx + 22, rby - 15, 6, 6, 20, 160, 3, (40, 30, 26))  # closed eye
line([(rbx - 4, rby + 22), (rbx - 4, rby + 32)], 3, (90, 64, 40))
line([(rbx + 8, rby + 22), (rbx + 8, rby + 32)], 3, (90, 64, 40))

# ---------------------------------------------------------------- reindeer head
rot_ell(300, 584, 46, 26, 28, BROWN)                # ear flopped back
rot_ell(302, 586, 28, 15, 28, (240, 178, 168))
ell(212, 664, 112, 92, BROWN)                       # head
ell(212, 664, 112, 92, None, outline=DARK, width=3)
circ(252, 592, 30, DARK)                            # tuft
circ(222, 584, 24, DARK)
ell(148, 688, 62, 48, (248, 232, 200))              # muzzle
glow(102, 668, 58, (255, 70, 60), 80)               # nose glow
circ(102, 668, 36, (232, 40, 48))                   # the red nose
circ(90, 654, 11, (255, 150, 140))
# closed eye with lashes
arc(228, 648, 26, 20, 15, 165, 7, (52, 36, 30))
for lx, ly, dx, dy in [(206, 656, -8, 10), (228, 664, 0, 12), (250, 656, 8, 10)]:
    line([(lx, ly), (lx + dx, ly + dy)], 5, (52, 36, 30))
circ(258, 692, 17, (240, 160, 150, 170))            # cheek blush
# contented mouth + tongue lolling out
arc(158, 706, 34, 24, 20, 150, 6, (120, 66, 44))
rrect(146, 716, 182, 764, 17, (244, 138, 160))
line([(164, 726), (164, 752)], 4, (216, 104, 130))

# collar strap around the neck with a bell
line(bez((300, 606), (282, 690), (306, 772)), 22, (206, 38, 52))
circ(292, 706, 15, (250, 202, 88))
circ(287, 700, 4, (255, 236, 170))

# ---------------------------------------------------------------- Zzz rising from his head
def zee(cx, cy, s, color):
    line([(cx - s, cy - s), (cx + s, cy - s), (cx - s, cy + s),
          (cx + s, cy + s)], s * 0.42, color)


zee(180, 534, 15, (206, 226, 250))
zee(92, 452, 26, (220, 236, 255))
zee(112, 344, 40, (236, 244, 255))
zee(398, 316, 10, (220, 236, 255))                  # robin's tiny z

# ---------------------------------------------------------------- alarm clock, ringing ignored
acx, acy = 336, 852
for sgn in (-1, 1):                                  # motion arcs
    arc(acx, acy - 6, 66, 66, 200 if sgn < 0 else 290,
        250 if sgn < 0 else 340, 6, (250, 202, 88))
    arc(acx, acy - 6, 84, 84, 205 if sgn < 0 else 295,
        245 if sgn < 0 else 335, 5, (250, 202, 88, 170))
line([(acx - 26, acy + 34), (acx - 36, acy + 56)], 7, (90, 60, 40))  # feet
line([(acx + 26, acy + 34), (acx + 36, acy + 56)], 7, (90, 60, 40))
for sgn in (-1, 1):                                  # bells on top
    line([(acx + sgn * 18, acy - 38), (acx + sgn * 34, acy - 56)], 6, (90, 60, 40))
    rot_ell(acx + sgn * 40, acy - 60, 20, 13, sgn * 32, (250, 202, 88))
circ(acx, acy, 46, (206, 38, 52))
circ(acx, acy, 37, (255, 250, 238))
for k in range(12):
    a = math.radians(k * 30)
    r0 = 28 if k % 3 == 0 else 31
    line([(acx + r0 * math.sin(a), acy - r0 * math.cos(a)),
          (acx + 34 * math.sin(a), acy - 34 * math.cos(a))],
         4 if k % 3 == 0 else 2.5, (70, 52, 44))
line([(acx, acy), (acx + 3, acy - 28)], 6, (52, 36, 30))    # minute hand ~12
line([(acx, acy), (acx - 11, acy - 17)], 7, (52, 36, 30))   # hour hand near 12
circ(acx, acy, 5, (206, 38, 52))

# ---------------------------------------------------------------- sleigh + gifts behind Santa
# gifts piled at the back of the sleigh
rrect(896, 428, 992, 540, 8, (24, 122, 74))
line([(944, 428), (944, 540)], 15, (246, 196, 84))
line([(896, 484), (992, 484)], 15, (246, 196, 84))
for sgn in (-1, 1):
    arc(944 + sgn * 14, 424, 15, 11, 0, 360, 6, (246, 196, 84))
rrect(916, 524, 996, 600, 8, (128, 66, 168))
line([(956, 524), (956, 600)], 13, (246, 196, 84))
line([(916, 562), (996, 562)], 13, (246, 196, 84))

# runners + struts
line(bez((622, 742), (800, 786), (962, 742)), 10, (216, 164, 72))
line([(962, 742), (978, 726)], 10, (216, 164, 72))
for sx in (700, 812, 908):
    line([(sx, 712), (sx - 4, 758)], 9, (216, 164, 72))

# sleigh body: curved red hull with a scroll at the front
hull = bez((646, 612), (660, 724), (800, 736), 30) + \
       bez((800, 736), (930, 736), (958, 622), 30) + \
       [(958, 596), (700, 584), (646, 612)]
poly(hull, (198, 32, 44))
line(bez((664, 648), (800, 700), (946, 636)), 7, (246, 196, 84))  # gold trim
arc(700, 656, 26, 26, 90, 430, 9, (246, 196, 84))                  # front scroll
arc(700, 656, 13, 13, 90, 400, 7, (246, 196, 84))
for hx, hy in [(742, 640), (762, 648)]:                            # holly leaves
    rot_ell(hx, hy, 15, 8, 24, (30, 140, 80))
circ(752, 636, 7, (232, 40, 48))

# lantern glowing at the front of the sleigh
glow(648, 622, 62, (255, 196, 92), 95)
line([(648, 578), (648, 596)], 5, (70, 48, 34))
rrect(628, 596, 668, 650, 7, (70, 48, 34))
rrect(636, 606, 660, 642, 5, (255, 214, 120))
circ(648, 624, 9, (255, 240, 190))

# ---------------------------------------------------------------- Santa, waiting
# arm reaching out with the mug (behind belly edge)
line(bez((762, 520), (712, 548), (692, 566)), 40, (198, 32, 44))
circ(690, 568, 17, (255, 255, 255))                  # cuff
# round belly
ell(832, 530, 108, 104, (206, 38, 52))
ell(832, 530, 108, 104, None, outline=(164, 26, 40), width=3)
line([(832, 452), (832, 640)], 17, (255, 255, 255))  # white trim
rrect(742, 556, 922, 598, 8, (52, 36, 30))           # belt
rrect(806, 560, 858, 594, 6, None, outline=(246, 196, 84), width=9)
# other arm + hand holding the pocket watch chain
line(bez((916, 528), (946, 566), (928, 596)), 38, (198, 32, 44))
circ(926, 600, 16, (255, 255, 255))
circ(918, 612, 14, (248, 206, 178))
line(bez((918, 618), (906, 652), (890, 668)), 4, (246, 196, 84))  # chain
circ(886, 684, 24, (246, 196, 84))                   # pocket watch
circ(886, 684, 18, (255, 250, 238))
line([(886, 684), (886, 671)], 4, (52, 36, 30))
line([(886, 684), (897, 690)], 4, (52, 36, 30))
circ(886, 656, 6, None, outline=(246, 196, 84), width=4)

# beard + face
ell(832, 452, 76, 84, (252, 252, 252))
circ(776, 424, 30, (252, 252, 252))
circ(888, 424, 30, (252, 252, 252))
ell(832, 404, 58, 50, (248, 206, 178))               # face
circ(832, 426, 15, (240, 150, 130))                  # nose
circ(786, 426, 13, (244, 170, 160, 190))             # cheeks
circ(878, 426, 13, (244, 170, 160, 190))
# eyes glancing sideways toward the reindeer (to the left)
for ex in (806, 856):
    ell(ex, 398, 11, 12, (255, 255, 255))
    circ(ex - 6, 400, 5.5, (40, 30, 26))
arc(806, 380, 15, 9, 200, 340, 7, (205, 208, 216))   # brow, flat
arc(856, 370, 15, 10, 200, 340, 7, (205, 208, 216))  # brow raised
line([(814, 456), (850, 456)], 6, (150, 84, 70))     # flat unimpressed mouth
ell(832, 444, 30, 12, (252, 252, 252))               # moustache over mouth top
line([(814, 458), (850, 458)], 6, (150, 84, 70))
# hat
poly(bez((764, 372), (790, 296), (866, 300), 24) +
     bez((866, 300), (912, 306), (900, 372), 24) + [(764, 372)],
     (206, 38, 52))
rrect(756, 356, 908, 388, 16, (255, 255, 255))       # brim
circ(912, 350, 21, (255, 255, 255))
circ(912, 350, 21, None, outline=(214, 222, 236), width=3)                  # pompom

# steaming mug of coffee held out toward the reindeer
for sx in (664, 686):
    line(bez((sx, 528), (sx - 9, 504), (sx + 2, 478), 24), 5,
         (240, 246, 255, 210))
rrect(640, 534, 700, 592, 10, (28, 128, 140))
arc(702, 563, 15, 17, -80, 80, 8, (28, 128, 140))   # handle
ell(670, 536, 30, 8, (92, 56, 34))                   # coffee surface
circ(670, 564, 11, (240, 248, 250))                  # mug spot
circ(700, 576, 13, (248, 206, 178))                  # fingers on handle

# ---------------------------------------------------------------- foreground bits
# dropped carrot
poly([(512, 946), (596, 906), (606, 922), (528, 960)], (244, 128, 48))
for dx, dy in [(14, -16), (24, -6), (10, 4)]:
    line([(600, 914), (600 + dx, 914 + dy)], 6, (44, 160, 84))
line([(548, 928), (558, 940)], 4, (214, 100, 34))
# fallen gift in the snow
rot_ell(0, 0, 1, 1, 0, (0, 0, 0, 0))
gx, gy, ga = 884, 920, math.radians(-9)
def rot_pt(x, y):
    return (gx + x * math.cos(ga) - y * math.sin(ga),
            gy + x * math.sin(ga) + y * math.cos(ga))
poly([rot_pt(-52, -36), rot_pt(52, -36), rot_pt(52, 36), rot_pt(-52, 36)],
     (40, 76, 168))
line([rot_pt(0, -36), rot_pt(0, 36)], 15, (246, 196, 84))
line([rot_pt(-52, 0), rot_pt(52, 0)], 15, (246, 196, 84))
for sgn in (-1, 1):
    bx, by = rot_pt(sgn * 15, -44)
    arc(bx, by, 14, 10, 0, 360, 6, (246, 196, 84))
ell(884, 962, 74, 14, (178, 198, 228, 90))

# gentle falling snow over everything
for _ in range(150):
    x, y = rng.uniform(0, W), rng.uniform(0, W)
    circ(x, y, rng.choice([2.0, 2.8, 3.6]), (255, 255, 255, rng.randint(70, 170)))

out = img.resize((W, W), Image.LANCZOS)
out.save("entry.png", optimize=True)
print("wrote entry.png", out.size)
