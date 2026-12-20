"""Render entry.png: Santa's reindeer caught napping on Christmas Eve.

Wordless picture-book scene drawn procedurally with Pillow at 3x and
downscaled to 1024x1024. The gag, readable at a glance: a big red-nosed
reindeer sprawled asleep in the snow, head pillowed on a gift box, harness
half on (one strap buckled with bells, the other dangling loose in the
snow), reins slack to the loaded sleigh waiting behind him, an alarm clock
ringing ignored beside his ear, and Santa leaning out of the sleigh with a
pocket watch and a mug of coffee, one eyebrow up.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 3
W = H = 1024
img = Image.new("RGB", (W * S, H * S), (16, 27, 64))
d = ImageDraw.Draw(img, "RGBA")


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def ell(x0, y0, x1, y1, fill, outline=None, width=1):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=int(sc(width)) if outline else 1)


def circ(cx, cy, r, fill, outline=None, width=1):
    ell(cx - r, cy - r, cx + r, cy + r, fill, outline, width)


def poly(pts, fill, outline=None, width=1):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=int(sc(width)), joint="curve")


def line(pts, fill, width=4):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.line(p, fill=fill, width=int(sc(width)), joint="curve")
    for x, y in (pts[0], pts[-1]):
        circ(x, y, width / 2, fill)


def bez(p0, p1, p2, p3=None, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        if p3 is None:
            x = (1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0]
            y = (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]
        else:
            x = (1-t)**3*p0[0] + 3*(1-t)**2*t*p1[0] + 3*(1-t)*t*t*p2[0] + t**3*p3[0]
            y = (1-t)**3*p0[1] + 3*(1-t)**2*t*p1[1] + 3*(1-t)*t*t*p2[1] + t**3*p3[1]
        pts.append((x, y))
    return pts


def rrect(x0, y0, x1, y1, r, fill, outline=None, width=1):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                        outline=outline, width=int(sc(width)) if outline else 1)


def arc(x0, y0, x1, y1, a0, a1, fill, width=4):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=int(sc(width)))


def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, int(sc(size)))
        except Exception:
            pass
    return ImageFont.load_default()


def text(x, y, s, size, fill, anchor="mm", stroke=0, stroke_fill=None):
    d.text((sc(x), sc(y)), s, font=font(size), fill=fill, anchor=anchor,
           stroke_width=int(sc(stroke)), stroke_fill=stroke_fill)


# ---------------------------------------------------------------- sky
for y in range(H * S):
    t = y / (H * S)
    if t < 0.62:
        r = int(13 + 38 * (t / 0.62)); g = int(22 + 44 * (t / 0.62)); b = int(58 + 62 * (t / 0.62))
    else:
        r, g, b = 51, 66, 120
    d.line([(0, y), (W * S, y)], fill=(r, g, b))

rng = random.Random(25)
for _ in range(170):
    x, y = rng.uniform(8, 1016), rng.uniform(8, 560)
    r = rng.uniform(1.2, 3.2)
    a = rng.randint(90, 255)
    circ(x, y, r, (255, 248, 220, a))
for _ in range(12):  # sparkle stars
    x, y = rng.uniform(30, 990), rng.uniform(30, 430)
    L = rng.uniform(5, 9)
    line([(x - L, y), (x + L, y)], (255, 244, 200, 190), 2.2)
    line([(x, y - L), (x, y + L)], (255, 244, 200, 190), 2.2)

# moon with warm halo, top-left (direction of travel)
for r, a in ((118, 10), (92, 16)):
    circ(148, 138, r, (255, 238, 190, a))
circ(148, 138, 68, (255, 243, 205))
circ(124, 118, 13, (238, 220, 175))
circ(172, 162, 10, (238, 220, 175))
circ(158, 104, 8, (240, 224, 182))
arc(96, 92, 200, 184, 100, 255, (226, 205, 160), 5)  # crescent shading hint

# distant pines
def pine(cx, base, h, col):
    w = h * 0.42
    poly([(cx, base - h), (cx - w * 0.55, base - h * 0.42), (cx + w * 0.55, base - h * 0.42)], col)
    poly([(cx, base - h * 0.78), (cx - w * 0.72, base - h * 0.18), (cx + w * 0.72, base - h * 0.18)], col)
    poly([(cx, base - h * 0.52), (cx - w * 0.88, base), (cx + w * 0.88, base)], col)
    # snow dusting
    poly([(cx, base - h), (cx - w * 0.22, base - h * 0.76), (cx + w * 0.22, base - h * 0.76)],
         (220, 235, 255, 200))

for cx, base, h in ((36, 690, 300), (96, 700, 210), (962, 700, 330), (1004, 705, 230), (902, 692, 190)):
    pine(cx, base, h, (18, 52, 62))
for cx, base, h in ((560, 668, 130), (620, 672, 100)):
    pine(cx, base, h, (24, 62, 74))

# little house, far left, warm windows
rrect(28, 560, 150, 668, 6, (74, 48, 58))
poly([(16, 566), (89, 500), (162, 566)], (52, 34, 48))
poly([(16, 566), (89, 500), (162, 566), (146, 566), (89, 516), (32, 566)], (235, 244, 255))
rrect(118, 512, 140, 552, 3, (90, 60, 60))
for i, (cx, cy, r) in enumerate(((132, 492, 11), (142, 468, 15), (156, 440, 19))):
    circ(cx, cy, r, (235, 240, 250, 150 - i * 35))
for wx in (48, 104):
    rrect(wx, 592, wx + 28, 632, 4, (255, 196, 96))
    line([(wx + 14, 592), (wx + 14, 632)], (120, 70, 40), 3)
    line([(wx, 612), (wx + 28, 612)], (120, 70, 40), 3)
    circ(wx + 14, 612, 34, (255, 190, 90, 36))

# ---------------------------------------------------------------- snow ground
poly(bez((-20, 672), (260, 628), (620, 650), (1044, 636)) +
     [(1044, 1044), (-20, 1044)], (232, 240, 252))
poly(bez((-20, 760), (300, 716), (700, 742), (1044, 726)) +
     [(1044, 1044), (-20, 1044)], (243, 248, 255))
# soft blue shadow drifts
for (x0, y0, x1, y1) in ((60, 880, 420, 930), (560, 900, 980, 952), (180, 790, 560, 824)):
    ell(x0, y0, x1, y1, (198, 216, 242, 120))
# sleigh tracks trailing in from the right, stopping dead
for dy in (0, 26):
    line(bez((1020, 742 + dy), (900, 726 + dy), (800, 734 + dy), (716, 728 + dy)),
         (190, 208, 236), 6)
# hoofprints that wander, then stop
for (x, y, a) in ((700, 800, 20), (652, 824, -15), (606, 806, 25), (560, 832, -10)):
    ell(x - 13, y - 8, x + 13, y + 8, (196, 214, 240))

# warm light pool under the sleigh lantern
ell(560, 690, 1010, 860, (255, 196, 110, 42))
ell(620, 710, 960, 830, (255, 205, 125, 42))

# ---------------------------------------------------------------- sleigh (right, waiting)
# runners
line(bez((636, 726), (700, 756), (900, 756), (962, 726)), (212, 160, 60), 11)
line(bez((636, 726), (612, 706), (612, 676), (640, 662)), (212, 160, 60), 11)
circ(643, 660, 10, (212, 160, 60))
for x in (700, 830, 930):
    line([(x, 706), (x - 6, 742)], (180, 132, 48), 9)
# sleigh body: curved red hull
poly(bez((636, 592), (640, 682), (720, 716), (830, 712)) +
     bez((830, 712), (930, 708), (972, 660), (968, 576)) +
     bez((968, 576), (880, 606), (720, 612), (636, 592)), (178, 34, 44))
poly(bez((636, 592), (720, 612), (880, 606), (968, 576)) +
     bez((968, 576), (966, 606), (900, 640), (800, 642)) +
     bez((800, 642), (700, 640), (644, 622), (636, 592)), (205, 48, 56))
line(bez((648, 640), (760, 672), (900, 664), (956, 616)), (240, 190, 80), 7)
# gold scroll on the hull + holly
arc(756, 622, 816, 682, 40, 330, (240, 190, 80), 7)
circ(786, 652, 9, (240, 190, 80))
for dx, dy in ((-16, -8), (16, -8), (0, 14)):
    circ(700 + dx, 648 + dy, 8, (216, 48, 58))
ell(672, 628, 700, 646, (44, 130, 74))
ell(700, 628, 728, 646, (44, 130, 74))
# front curl of sleigh
arc(606, 548, 686, 628, 90, 360, (178, 34, 44), 20)
circ(646, 552, 15, (240, 190, 80))
# lantern hanging at the front, glowing
line([(646, 560), (646, 592)], (120, 84, 40), 5)
circ(646, 622, 52, (255, 200, 100, 60))
rrect(628, 592, 664, 650, 8, (70, 52, 40))
rrect(634, 600, 658, 642, 6, (255, 214, 120))
circ(646, 621, 11, (255, 246, 200))
poly([(624, 594), (646, 578), (668, 594)], (70, 52, 40))

# gifts piled in the sleigh (behind Santa)
def gift(x, y, w, h, body, ribbon, tilt=0):
    layer = Image.new("RGBA", (int(sc(w + 30)), int(sc(h + 30))), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle([sc(15), sc(15), sc(15 + w), sc(15 + h)], radius=sc(8), fill=body)
    ld.rectangle([sc(15 + w / 2 - 8), sc(15), sc(15 + w / 2 + 8), sc(15 + h)], fill=ribbon)
    ld.rectangle([sc(15), sc(15 + h / 2 - 7), sc(15 + w), sc(15 + h / 2 + 7)], fill=ribbon)
    ld.ellipse([sc(15 + w / 2 - 22), sc(2), sc(15 + w / 2 - 2), sc(20)], outline=ribbon, width=int(sc(6)))
    ld.ellipse([sc(15 + w / 2 + 2), sc(2), sc(15 + w / 2 + 22), sc(20)], outline=ribbon, width=int(sc(6)))
    if tilt:
        layer = layer.rotate(tilt, expand=True, resample=Image.BICUBIC)
    img.paste(layer, (int(sc(x)), int(sc(y))), layer)

gift(884, 408, 96, 84, (38, 128, 84), (240, 200, 90), -7)
gift(700, 438, 84, 72, (52, 92, 168), (240, 120, 130), 6)
gift(908, 492, 78, 62, (140, 62, 150), (250, 220, 120), 4)
# sack
ell(724, 478, 806, 576, (150, 96, 58))
ell(748, 462, 784, 500, (170, 112, 70))
line([(748, 492), (784, 492)], (110, 66, 36), 7)

# ---------------------------------------------------------------- Santa, waiting
# body behind sleigh hull
ell(742, 430, 918, 640, (196, 40, 48))
ell(786, 470, 874, 620, (214, 54, 60))          # belly
line([(830, 470), (830, 600)], (250, 246, 238), 16)  # fur trim
rrect(772, 548, 888, 584, 10, (52, 36, 34))     # belt
rrect(812, 552, 850, 580, 6, None, outline=(240, 196, 84), width=7)
# arm toward the reindeer (viewer left), extended, holding coffee out in vain
line(bez((764, 482), (716, 484), (696, 508), (696, 534)), (196, 40, 48), 40)
circ(696, 536, 17, (250, 246, 238))             # cuff
circ(694, 540, 13, (246, 196, 160))             # hand
# mug of coffee, steaming, offered toward the sleeper
rrect(654, 528, 712, 584, 10, (44, 130, 140))
arc(700, 538, 738, 576, 300, 80, (44, 130, 140), 9)
ell(659, 524, 707, 540, (92, 54, 34))
for dx in (-11, 9):
    line(bez((683 + dx, 518), (674 + dx, 496), (692 + dx, 478), (683 + dx, 456)),
         (240, 246, 252, 215), 5)
circ(683, 557, 10, (250, 246, 238))             # snowflake dot on mug
# other arm akimbo (hand on hip, viewer right)
line(bez((896, 482), (946, 516), (942, 566), (892, 584)), (196, 40, 48), 40)
circ(888, 586, 17, (250, 246, 238))
circ(886, 588, 13, (246, 196, 160))
# pocket watch dangling on its chain in front of the sleigh hull
line(bez((856, 566), (884, 600), (890, 624), (888, 648)), (240, 196, 84), 4)
circ(888, 666, 25, (240, 196, 84))
circ(888, 666, 19, (252, 248, 236))
line([(888, 666), (888, 653)], (70, 52, 40), 4)
line([(888, 666), (899, 670)], (70, 52, 40), 4)
circ(888, 666, 3.5, (70, 52, 40))
# head
circ(830, 392, 56, (246, 196, 160))
# beard: big white cloud
for (cx, cy, r) in ((788, 420, 34), (830, 448, 42), (872, 420, 34), (806, 452, 32), (854, 452, 32)):
    circ(cx, cy, r, (250, 248, 244))
ell(792, 396, 868, 446, (250, 248, 244))
circ(830, 414, 13, (240, 160, 140))             # nose
# moustache + flat, unimpressed mouth
ell(796, 424, 830, 442, (255, 255, 252))
ell(830, 424, 864, 442, (255, 255, 252))
line([(816, 452), (844, 452)], (150, 84, 74), 5)
# eyes looking sideways toward the reindeer (left), one brow raised
circ(806, 392, 10, (255, 255, 255)); circ(802, 393, 5, (40, 32, 36))
circ(848, 392, 10, (255, 255, 255)); circ(844, 393, 5, (40, 32, 36))
line([(792, 372), (818, 364)], (250, 248, 244), 8)   # raised brow
line([(836, 378), (862, 380)], (250, 248, 244), 8)
circ(782, 408, 11, (244, 150, 140, 170))        # cheeks
circ(878, 408, 11, (244, 150, 140, 170))
# hat, flopped
poly(bez((778, 366), (800, 300), (862, 282), (906, 318)) +
     bez((906, 318), (930, 340), (918, 376), (884, 378)) +
     [(778, 378)], (196, 40, 48))
rrect(770, 356, 890, 390, 16, (250, 248, 244))
circ(902, 372, 19, (250, 248, 244))

# (slack reins are drawn after the reindeer so they stay visible)

# ---------------------------------------------------------------- gift-box pillow
gift(96, 712, 216, 104, (38, 128, 84), (216, 48, 58), 3)

# ---------------------------------------------------------------- reindeer, sprawled asleep
BROWN = (154, 94, 54); DARK = (122, 70, 40); CREAM = (246, 224, 190)
# tail, fluffy, at rear (right side of body)
for (cx, cy, r) in ((592, 644, 30), (610, 672, 26), (584, 680, 24)):
    circ(cx, cy, r, CREAM)
# far legs (darker), folded under
line(bez((500, 800), (452, 842), (398, 852), (348, 844)), DARK, 38)
ell(310, 826, 364, 862, (66, 46, 40))           # hoof
# body: big rounded loaf, ending clear of the sleigh so reins can sag
ell(190, 580, 616, 840, BROWN)
ell(190, 580, 616, 776, (166, 104, 62))
# cream belly, lower and smaller so the brown body reads first
ell(272, 716, 540, 842, CREAM)
ell(312, 740, 500, 840, (252, 236, 208))
# near hind leg: thigh over the belly, cannon flopped up, hoof in the air
ell(452, 700, 580, 812, BROWN)
line(bez((540, 780), (566, 816), (560, 846), (530, 858)), BROWN, 40)
ell(488, 838, 548, 876, (66, 46, 40))           # hind hoof flopped on the snow
line([(516, 842), (518, 872)], (40, 28, 24), 5)
# near front leg stretched out in front of the pillow, hoof flopped
line(bez((302, 782), (244, 824), (192, 840), (144, 836)), BROWN, 44)
ell(100, 814, 162, 858, (66, 46, 40))
line([(128, 818), (132, 854)], (40, 28, 24), 5)
# second front leg tucked beside it
line(bez((330, 806), (292, 842), (252, 856), (216, 852)), DARK, 36)
ell(182, 834, 236, 870, (66, 46, 40))
# half-slipped saddle blanket on the back, sliding off the rear
poly([(414, 590), (552, 598), (586, 696), (500, 720), (438, 672)], (44, 130, 74))
poly([(414, 590), (552, 598), (566, 644), (432, 638)], (216, 48, 58))
for x in (456, 500, 540):
    circ(x, 672, 9, (240, 200, 90))
line([(438, 672), (500, 720)], (240, 200, 90), 6)
# snow settled on his back (he has been out a while)
ell(300, 566, 500, 606, (240, 247, 255))
ell(340, 556, 452, 592, (250, 252, 255))

# neck into head resting on the pillow
line(bez((300, 660), (262, 646), (238, 640), (214, 646)), BROWN, 92)
# antlers first (behind head): big branching, snow on top
ANT = (202, 156, 108)
def antler(base, lean):
    """One clean branching antler sweeping up and outward, tines up."""
    bx, by = base
    main = bez((bx, by), (bx + 10 * lean, by - 96),
               (bx + 44 * lean, by - 176), (bx + 96 * lean, by - 228))
    line(main, ANT, 16)
    for t, ln in ((0.30, 66), (0.52, 80), (0.74, 68)):
        i = int(t * (len(main) - 1)); px, py = main[i]
        tip = (px - 26 * lean, py - ln)
        line(bez((px, py), (px - 20 * lean, py - ln * 0.55), tip), ANT, 11)
    # brow tine forward over the face
    line(bez((bx, by - 14), (bx - 38 * lean, by - 40), (bx - 54 * lean, by - 88)), ANT, 11)

antler((282, 578), 1)     # far antler, sweeping back over the body
antler((232, 582), -1)    # near antler, sweeping forward
# tiny robin asleep on the far antler's top tine, its own tiny z
circ(352, 402, 21, (120, 96, 84))
circ(342, 414, 15, (216, 84, 62))
circ(370, 390, 13, (120, 96, 84))
poly([(382, 388), (396, 394), (382, 400)], (240, 170, 60))
arc(362, 384, 380, 398, 20, 160, (52, 40, 36), 3.5)
line([(348, 422), (348, 434)], (90, 64, 44), 4)
line([(360, 422), (360, 434)], (90, 64, 44), 4)
text(404, 360, "z", 30, (210, 228, 255), stroke=2, stroke_fill=(40, 60, 110))

# head, sideways on the pillow
ell(118, 566, 330, 730, BROWN)
ell(118, 566, 300, 680, (166, 104, 62))
# muzzle, cream, pointing left-down
ell(84, 624, 224, 724, CREAM)
ell(96, 640, 196, 714, (252, 236, 208))
# big glowing red nose
circ(112, 662, 34, (226, 44, 52))
circ(112, 662, 52, (255, 90, 90, 46))
circ(100, 650, 11, (255, 170, 160))
# mouth: slack smile, tongue lolling out sideways onto the pillow
arc(118, 664, 200, 726, 5, 140, (90, 52, 36), 6)
ell(148, 698, 184, 742, (244, 130, 150))
line([(166, 706), (166, 734)], (216, 96, 120), 4)
circ(150, 676, 6, (120, 76, 52))                # nostril
# closed eye: big peaceful curve + lashes, cheek blush
arc(192, 602, 262, 654, 12, 168, (52, 34, 26), 8)
for dx in (204, 227, 250):
    line([(dx, 642), (dx - 5, 656)], (52, 34, 26), 5)
circ(240, 672, 17, (244, 150, 140, 150))
# ear flopped back, clear of the eye
ell(254, 532, 344, 604, DARK)
ell(278, 552, 324, 588, (226, 160, 150))
# forelock tuft
for (cx, cy, r) in ((238, 566, 20), (266, 574, 17), (214, 578, 15)):
    circ(cx, cy, r, DARK)
# breath puff from nostril
for (cx, cy, r, a) in ((66, 690, 12, 170), (46, 706, 17, 120), (24, 726, 22, 80)):
    circ(cx, cy, r, (240, 246, 252, a))

# ---------------------------------------------------------------- harness, half on
# buckled chest strap with bells (the half that made it on)
line(bez((452, 600), (430, 680), (428, 760), (452, 824)), (196, 40, 48), 30)
line(bez((452, 600), (430, 680), (428, 760), (452, 824)), (216, 56, 64), 18)
for (cx, cy) in ((444, 648), (436, 706), (440, 764)):
    circ(cx, cy, 17, (240, 196, 84))
    arc(cx - 12, cy - 4, cx + 12, cy + 14, 20, 160, (160, 112, 40), 4)
    circ(cx, cy + 8, 4, (120, 84, 32))
# collar strap around neck, twisted
line(bez((318, 612), (300, 676), (306, 738), (336, 782)), (196, 40, 48), 24)
circ(310, 700, 15, (240, 196, 84))
arc(298, 696, 322, 714, 20, 160, (160, 112, 40), 4)
# the other strap: unbuckled, dangling loose into the snow with its buckle
line(bez((486, 736), (520, 800), (566, 842), (626, 848)), (196, 40, 48), 20)
line(bez((486, 736), (520, 800), (566, 842), (626, 848)), (216, 56, 64), 11)
rrect(618, 826, 662, 866, 8, None, outline=(240, 196, 84), width=9)
line([(640, 826), (640, 866)], (240, 196, 84), 6)
# loose strap end flopped on snow near front leg
line(bez((336, 782), (300, 830), (252, 852), (206, 850)), (196, 40, 48), 16)
# slack reins: from the harness, drooping in a deep sag to the sleigh front
line(bez((466, 612), (540, 706), (600, 720), (648, 624)), (122, 74, 44), 8)
line(bez((458, 644), (530, 742), (596, 752), (646, 652)), (104, 62, 38), 7)
circ(466, 612, 9, (240, 196, 84))
circ(648, 624, 9, (240, 196, 84))

# ---------------------------------------------------------------- alarm clock, ringing, ignored
for r in (58, 78):
    arc(330 - r, 838 - r, 330 + r, 838 + r, 200, 290, (255, 214, 120, 200), 6)
    arc(330 - r, 838 - r, 330 + r, 838 + r, 250, 340, (255, 214, 120, 200), 6)
circ(330, 838, 44, (216, 48, 58))
circ(330, 838, 36, (252, 248, 236))
for ang in range(0, 360, 30):
    x1 = 330 + 29 * math.sin(math.radians(ang)); y1 = 838 - 29 * math.cos(math.radians(ang))
    x2 = 330 + 33 * math.sin(math.radians(ang)); y2 = 838 - 33 * math.cos(math.radians(ang))
    line([(x1, y1), (x2, y2)], (90, 64, 52), 3.5)
line([(330, 838), (330, 814)], (52, 40, 36), 6)      # hour hand at 12: go time
line([(330, 838), (350, 848)], (52, 40, 36), 5)
circ(330, 838, 5, (216, 48, 58))
ell(288, 788, 322, 812, (240, 196, 84))              # bells
ell(338, 788, 372, 812, (240, 196, 84))
line([(306, 800), (318, 818)], (160, 112, 40), 6)
line([(354, 800), (342, 818)], (160, 112, 40), 6)
line([(306, 876), (296, 894)], (120, 84, 52), 7)     # feet in snow
line([(354, 876), (364, 894)], (120, 84, 52), 7)
ell(282, 886, 378, 906, (240, 247, 255))

# ---------------------------------------------------------------- Zzz, rising big, clear of the antlers
text(62, 522, "Z", 48, (214, 232, 255), stroke=3, stroke_fill=(38, 58, 108))
text(84, 436, "Z", 74, (226, 240, 255), stroke=4, stroke_fill=(38, 58, 108))
text(122, 326, "Z", 108, (240, 248, 255), stroke=5, stroke_fill=(38, 58, 108))

# foreground: drifts, a dropped carrot, a fallen gift, hoofprints to nowhere
ell(-90, 930, 330, 1060, (226, 237, 250))
ell(700, 946, 1120, 1070, (226, 237, 250))
poly([(478, 958), (552, 924), (566, 940), (500, 972)], (238, 128, 52))   # carrot
for (x, y) in ((580, 918), (588, 934), (574, 946)):
    line([(560, 934), (x, y)], (58, 150, 84), 6)
gift(806, 872, 92, 70, (52, 92, 168), (240, 200, 90), 9)
for (x, y) in ((640, 884), (596, 912), (548, 890)):
    ell(x - 14, y - 8, x + 14, y + 8, (196, 214, 240))

# falling snow, foreground
for _ in range(130):
    x, y = rng.uniform(6, 1018), rng.uniform(6, 1018)
    circ(x, y, rng.uniform(2, 5), (255, 255, 255, rng.randint(90, 210)))

# vignette warmth
vig = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
vd = ImageDraw.Draw(vig)
vd.ellipse(box(-260, -260, 1284, 1284), outline=(10, 16, 44, 120), width=int(sc(220)))
vig = vig.filter(ImageFilter.GaussianBlur(sc(60)))
img.paste(Image.alpha_composite(img.convert("RGBA"), vig).convert("RGB"), (0, 0))

out = img.resize((W, H), Image.LANCZOS)
out.save("entry.png", optimize=True)
print("wrote entry.png")
