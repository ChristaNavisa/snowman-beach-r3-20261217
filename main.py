"""Snowman ice-cream seller: the crab customer scoops it himself.

Draws one original 1024x1024 picture to /output/entry.png.
Pure Pillow shapes, fully deterministic, no network, no randomness.
"""
import os

from PIL import Image, ImageDraw

S = 2  # supersample factor, downscaled at the end for smooth edges
W = 1024 * S
INK = (43, 52, 84)
WHITE = (255, 255, 255)
SNOW = (250, 253, 255)
SNOW_SHADE = (205, 230, 248)
RED = (238, 84, 84)
TEAL = (32, 178, 190)
GOLD = (255, 196, 64)
ORANGE = (245, 130, 44)


def sc(box):
    return [v * S for v in box]


def ell(d, box, fill, outline=None, width=0):
    d.ellipse(sc(box), fill=fill, outline=outline, width=width * S)


def line(d, pts, fill, width):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=width * S,
           joint="curve")


def poly(d, pts, fill, outline=None, width=0):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)
    if outline:
        line(d, pts + [pts[0]], outline, width)


def rrect(d, box, radius, fill, outline=None, width=0):
    d.rounded_rectangle(sc(box), radius=radius * S, fill=fill,
                        outline=outline, width=width * S)


def drip(d, x, y, length, width, fill=SNOW):
    """A melting drip: rounded stem with a bulb at the bottom."""
    rrect(d, [x - width / 2, y, x + width / 2, y + length], width / 2, fill)
    ell(d, [x - width * 0.72, y + length - width * 0.7,
            x + width * 0.72, y + length + width * 0.75], fill)


def cloud(d, cx, cy, scale):
    for dx, dy, r in [(-70, 12, 42), (-25, -14, 56), (30, -8, 50), (72, 14, 38)]:
        ell(d, [cx + (dx - r) * scale, cy + (dy - r * 0.72) * scale,
                cx + (dx + r) * scale, cy + (dy + r * 0.72) * scale], WHITE)


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -90 + i * 36
        rad = r if i % 2 == 0 else r * 0.45
        import math
        pts.append((cx + rad * math.cos(math.radians(ang)),
                    cy + rad * math.sin(math.radians(ang))))
    poly(d, pts, fill)


def main():
    img = Image.new("RGB", (W, W), (140, 210, 250))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- sky gradient -------------------------------------------------
    top, bot = (86, 183, 244), (219, 245, 255)
    for y in range(0, 560 * S):
        t = y / (560 * S)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)

    # ---- sun with rays (top right, the villain) -----------------------
    import math
    sx, sy = 862, 148
    for i in range(12):
        a = math.radians(i * 30 + 8)
        x1, y1 = sx + 108 * math.cos(a), sy + 108 * math.sin(a)
        x2, y2 = sx + 152 * math.cos(a), sy + 152 * math.sin(a)
        line(d, [(x1, y1), (x2, y2)], (255, 205, 66), 17)
    ell(d, [sx - 96, sy - 96, sx + 96, sy + 96], (255, 214, 74), INK, 5)
    ell(d, [sx - 70, sy - 74, sx + 40, sy + 30], (255, 230, 130))

    cloud(d, 190, 128, 1.0)
    cloud(d, 520, 84, 0.72)
    # gulls
    for gx, gy, gs in [(330, 210, 26), (420, 168, 20), (120, 300, 18)]:
        d.arc(sc([gx - gs, gy - gs * 0.55, gx, gy + gs * 0.55]),
              200, 340, fill=INK, width=5 * S)
        d.arc(sc([gx, gy - gs * 0.55, gx + gs, gy + gs * 0.55]),
              200, 340, fill=INK, width=5 * S)

    # ---- sea ----------------------------------------------------------
    d.rectangle(sc([0, 492, 1024, 676]), fill=(38, 186, 196))
    d.rectangle(sc([0, 492, 1024, 524]), fill=(96, 214, 218))
    for i in range(9):
        wx = 40 + i * 118
        wy = 552 + (i % 3) * 38
        d.arc(sc([wx, wy, wx + 74, wy + 30]), 180, 360,
              fill=(225, 250, 252), width=6 * S)
    # sailboat far left
    poly(d, [(96, 500), (96, 438), (140, 500)], WHITE, INK, 4)
    poly(d, [(88, 500), (88, 452), (58, 500)], (255, 226, 150), INK, 4)
    poly(d, [(44, 506), (152, 506), (132, 530), (62, 530)], RED, INK, 4)

    # ---- sand ---------------------------------------------------------
    d.rectangle(sc([0, 664, 1024, 1024]), fill=(252, 222, 158))
    ell(d, [-160, 620, 520, 760], (252, 222, 158))
    ell(d, [560, 628, 1180, 768], (252, 222, 158))
    for i in range(46):
        px = (i * 173) % 1000 + 12
        py = 700 + (i * 97) % 300
        ell(d, [px, py, px + 9, py + 5], (238, 198, 124))
    # starfish + shells
    star(d, 118, 952, 34, (250, 150, 96))
    star(d, 930, 884, 26, (244, 120, 140))
    ell(d, [196, 896, 248, 928], (255, 183, 197), INK, 4)
    line(d, [(222, 898), (222, 926)], INK, 3)
    line(d, [(206, 902), (212, 926)], INK, 3)
    line(d, [(238, 902), (232, 926)], INK, 3)

    # ---- ice-cream cart (left, establishes the job) -------------------
    # awning poles + striped canopy
    line(d, [(66, 470), (66, 742)], INK, 9)
    line(d, [(318, 470), (318, 742)], INK, 9)
    for i in range(6):
        x0 = 34 + i * 54
        col = RED if i % 2 == 0 else WHITE
        poly(d, [(x0 + 16, 402), (x0 + 38, 402), (x0 + 54, 462), (x0, 462)],
             col)
        ell(d, [x0, 440, x0 + 54, 484], col)
    line(d, [(50, 402), (334, 402)], INK, 5)
    line(d, [(34, 462), (50, 402)], INK, 5)
    line(d, [(358, 462), (334, 402)], INK, 5)
    for i in range(7):
        x0 = 34 + i * 54
        d.arc(sc([x0, 440, x0 + 54, 484]), 0, 180, fill=INK, width=4 * S)
    # cart body
    rrect(d, [52, 700, 332, 884], 26, (255, 246, 230), INK, 6)
    rrect(d, [52, 700, 332, 762], 26, TEAL, INK, 6)
    d.rectangle(sc([52, 736, 332, 762]), fill=TEAL)
    line(d, [(52, 762), (332, 762)], INK, 6)
    # tubs on top
    for i, col in enumerate([(255, 150, 178), (168, 230, 180), (255, 222, 130)]):
        tx = 78 + i * 84
        ell(d, [tx, 664, tx + 68, 712], col, INK, 5)
        ell(d, [tx + 12, 656, tx + 42, 684], WHITE)
    # cone sign on the cart front (icon only, no text)
    poly(d, [(168, 800), (216, 800), (192, 866)], (232, 168, 96), INK, 5)
    line(d, [(176, 818), (208, 818)], (190, 120, 60), 4)
    line(d, [(184, 838), (200, 838)], (190, 120, 60), 4)
    ell(d, [160, 752, 224, 812], (255, 150, 178), INK, 5)
    ell(d, [176, 760, 202, 784], (255, 196, 214))
    # wheels
    for wx in (104, 280):
        ell(d, [wx - 34, 866, wx + 34, 934], INK)
        ell(d, [wx - 15, 885, wx + 15, 915], (255, 246, 230))

    # ---- melt puddle under the snowman --------------------------------
    ell(d, [356, 902, 760, 972], (168, 220, 248), INK, 5)
    ell(d, [420, 922, 620, 956], (205, 238, 252))

    # ---- snowman body --------------------------------------------------
    bx, by = 548, 668          # belly centre
    ell(d, [bx - 196, by - 196, bx + 196, by + 250], SNOW, INK, 7)
    ell(d, [bx - 150, by - 170, bx + 30, by + 40], WHITE)
    # coal buttons (one sliding down, melting)
    ell(d, [bx - 62, by - 96, bx - 30, by - 64], INK)
    ell(d, [bx - 58, by - 6, bx - 26, by + 26], INK)
    # drip from the belly bottom
    drip(d, bx - 120, by + 196, 58, 30)

    # scoop crater on the right side of the belly: where the crab digs.
    # Drawn as a shaded concave bowl with a bright rim.
    ell(d, [bx + 96, by - 66, bx + 216, by + 66], (196, 228, 248), INK, 6)
    ell(d, [bx + 118, by - 44, bx + 200, by + 44], (226, 244, 253))
    ell(d, [bx + 128, by - 34, bx + 172, by + 2], WHITE)

    # ---- arms ----------------------------------------------------------
    # left twig arm raised, holding the coin tray up proudly
    line(d, [(bx - 168, by - 84), (bx - 252, by - 262)], (122, 82, 48), 17)
    line(d, [(bx - 252, by - 262), (bx - 284, by - 306)], (122, 82, 48), 11)
    line(d, [(bx - 252, by - 262), (bx - 214, by - 304)], (122, 82, 48), 11)
    # tray + gold coin
    ell(d, [bx - 342, by - 352, bx - 162, by - 300], (190, 205, 220), INK, 6)
    ell(d, [bx - 288, by - 398, bx - 216, by - 326], GOLD, INK, 6)
    ell(d, [bx - 274, by - 384, bx - 230, by - 340], (255, 222, 120), INK, 4)
    star(d, bx - 252, by - 362, 15, (214, 150, 40))
    # right twig arm: cheerful wave toward the customer
    line(d, [(bx + 150, by - 150), (bx + 252, by - 262)], (122, 82, 48), 17)
    line(d, [(bx + 252, by - 262), (bx + 292, by - 308)], (122, 82, 48), 11)
    line(d, [(bx + 252, by - 262), (bx + 218, by - 314)], (122, 82, 48), 11)
    line(d, [(bx + 252, by - 262), (bx + 262, by - 322)], (122, 82, 48), 11)

    # ---- head ----------------------------------------------------------
    hx, hy, hr = 540, 356, 158
    ell(d, [hx - hr, hy - hr, hx + hr, hy + hr], SNOW, INK, 7)
    ell(d, [hx - 118, hy - 128, hx + 6, hy - 10], WHITE)
    drip(d, hx - 142, hy - 70, 96, 34)
    drip(d, hx + 128, hy - 40, 66, 26)
    # vendor cap, tilted, red with white band
    poly(d, [(hx - 104, hy - 126), (hx + 52, hy - 158),
             (hx + 74, hy - 112), (hx - 82, hy - 82)], RED, INK, 6)
    poly(d, [(hx - 82, hy - 82), (hx + 74, hy - 112),
             (hx + 78, hy - 90), (hx - 78, hy - 60)], WHITE, INK, 5)
    ell(d, [hx - 32, hy - 172, hx + 4, hy - 140], GOLD, INK, 5)

    # face: brave grin, one eye squeezed shut with effort, rosy cheeks
    ell(d, [hx - 104, hy + 34, hx - 40, hy + 84], (255, 170, 170))
    ell(d, [hx + 62, hy + 30, hx + 126, hy + 80], (255, 170, 170))
    ell(d, [hx - 78, hy - 52, hx - 42, hy - 8], INK)          # open eye
    ell(d, [hx - 68, hy - 46, hx - 52, hy - 28], WHITE)
    d.arc(sc([hx + 34, hy - 58, hx + 92, hy - 6]), 20, 160,
          fill=INK, width=9 * S)                              # winking eye
    # one raised brave brow over the open eye
    d.arc(sc([hx - 94, hy - 84, hx - 26, hy - 34]), 195, 325,
          fill=INK, width=8 * S)
    # carrot nose, drooping a little in the heat
    poly(d, [(hx - 6, hy - 6), (hx + 128, hy + 34), (hx + 2, hy + 40)],
         ORANGE, INK, 5)
    line(d, [(hx + 44, hy + 12), (hx + 40, hy + 30)], (196, 96, 30), 5)
    line(d, [(hx + 78, hy + 22), (hx + 76, hy + 34)], (196, 96, 30), 5)
    # big grin with one drip escaping the corner
    d.arc(sc([hx - 88, hy + 6, hx + 76, hy + 132]), 18, 158,
          fill=INK, width=10 * S)
    drip(d, hx + 66, hy + 84, 44, 20)
    # sweat / melt drops flying off
    for dx, dy in [(-196, -70), (-178, 6), (196, -96), (210, -16)]:
        poly(d, [(hx + dx, hy + dy - 26), (hx + dx - 14, hy + dy + 8),
                 (hx + dx + 14, hy + dy + 8)], (110, 200, 248))
        ell(d, [hx + dx - 14, hy + dy - 4, hx + dx + 14, hy + dy + 24],
            (110, 200, 248))

    # bow tie at the neck
    poly(d, [(hx - 8, 506), (hx - 86, 472), (hx - 86, 542)], RED, INK, 5)
    poly(d, [(hx + 8, 506), (hx + 86, 472), (hx + 86, 542)], RED, INK, 5)
    ell(d, [hx - 22, 484, hx + 22, 528], (204, 52, 64), INK, 5)

    # ---- crab customer on a bucket, scooping the belly himself --------
    # bucket stool
    poly(d, [(806, 820), (946, 820), (922, 952), (830, 952)],
         (64, 160, 220), INK, 6)
    rrect(d, [796, 792, 956, 838], 16, (96, 196, 240), INK, 6)
    line(d, [(820, 862), (932, 862)], (40, 120, 180), 7)
    # crab body
    cx, cy = 842, 716
    ell(d, [cx - 96, cy - 66, cx + 96, cy + 70], (250, 110, 84), INK, 7)
    ell(d, [cx - 70, cy - 8, cx + 70, cy + 62], (255, 168, 138))
    # legs
    for i, lx in enumerate([cx - 84, cx - 58, cx + 58, cx + 84]):
        bend = -26 if lx < cx else 26
        line(d, [(lx, cy + 44), (lx + bend, cy + 88), (lx + bend * 1.4, cy + 118)],
             (224, 84, 62), 13)
    # eye stalks, delighted
    line(d, [(cx - 34, cy - 58), (cx - 44, cy - 112)], (224, 84, 62), 12)
    line(d, [(cx + 34, cy - 58), (cx + 44, cy - 112)], (224, 84, 62), 12)
    ell(d, [cx - 72, cy - 146, cx - 16, cy - 92], WHITE, INK, 5)
    ell(d, [cx + 16, cy - 146, cx + 72, cy - 92], WHITE, INK, 5)
    ell(d, [cx - 56, cy - 128, cx - 30, cy - 102], INK)
    ell(d, [cx + 30, cy - 128, cx + 56, cy - 102], INK)
    ell(d, [cx - 50, cy - 124, cx - 40, cy - 114], WHITE)
    ell(d, [cx + 36, cy - 124, cx + 46, cy - 114], WHITE)
    # open happy mouth + cheeks
    d.pieslice(sc([cx - 34, cy - 26, cx + 34, cy + 42]), 0, 180,
               fill=(140, 44, 44), outline=INK, width=5 * S)
    ell(d, [cx - 88, cy - 6, cx - 52, cy + 24], (255, 150, 140))
    ell(d, [cx + 52, cy - 6, cx + 88, cy + 24], (255, 150, 140))
    # far claw holding his cone, already filled with snowman
    line(d, [(cx + 82, cy - 18), (cx + 132, cy - 74)], (224, 84, 62), 16)
    poly(d, [(cx + 104, cy - 150), (cx + 162, cy - 150), (cx + 133, cy - 70)],
         (232, 168, 96), INK, 5)
    line(d, [(cx + 116, cy - 122), (cx + 150, cy - 122)], (190, 120, 60), 4)
    line(d, [(cx + 124, cy - 100), (cx + 142, cy - 100)], (190, 120, 60), 4)
    ell(d, [cx + 96, cy - 206, cx + 170, cy - 136], SNOW, INK, 6)
    ell(d, [cx + 112, cy - 196, cx + 146, cy - 164], WHITE)
    drip(d, cx + 158, cy - 150, 34, 16)
    ell(d, [cx + 104, cy - 96, cx + 158, cy - 44], (250, 110, 84), INK, 6)
    poly(d, [(cx + 118, cy - 92), (cx + 150, cy - 116), (cx + 146, cy - 72)],
         (250, 110, 84), INK, 5)
    # near claw with the scoop, dug into the belly crater: metal cup and a
    # fresh white ball sit inside the crater, handle runs to the claw.
    line(d, [(cx - 82, cy - 22), (cx - 118, cy - 44)], (224, 84, 62), 16)
    line(d, [(cx - 112, cy - 42), (bx + 188, by - 6)], (150, 160, 175), 14)
    d.pieslice(sc([bx + 128, by - 58, bx + 216, by + 30]), 0, 180,
               fill=(190, 205, 220), outline=INK, width=6 * S)
    ell(d, [bx + 140, by - 86, bx + 204, by - 24], SNOW, INK, 6)
    ell(d, [bx + 154, by - 78, bx + 182, by - 52], WHITE)
    ell(d, [cx - 152, cy - 80, cx - 88, cy - 16], (250, 110, 84), INK, 6)
    poly(d, [(cx - 140, cy - 76), (cx - 172, cy - 108), (cx - 106, cy - 96)],
         (250, 110, 84), INK, 5)

    # sparkles around the scoop action
    for px, py, pr in [(742, 560, 20), (706, 668, 15), (772, 646, 13),
                       (300, 300, 16), (664, 238, 14)]:
        star(d, px, py, pr, GOLD)

    img = img.resize((1024, 1024), Image.LANCZOS)
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out, "PNG", optimize=True)


if __name__ == "__main__":
    main()
