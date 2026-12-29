"""Gold relief of a seated deity on a tiled seat, in a small pond by the workshop.

The outline follows a flattened photo. Depth is estimated from seven angles. Loose petals on the seat are left out.
"""
import numpy as np
from PIL import Image
from campus.paths import TEXTURES
from campus.core import primitives as P
from campus.core import nature
from campus.core import prints

WIDE, HIGH = 600, 860
SEAT = 5.05                                       # top of the upper step


def soft(a, b, k=9.):
    h = np.clip(.5 + .5 * (a - b) / k, 0, 1)
    return b + (a - b) * h + k * h * (1 - h)


def depth(x, y):
    """Height of the relief above its hollow, in picture units."""
    top = np.interp(x, [55, 100, 215, 330, 440, 520, 556], [225, 190, 135, 97, 130, 175, 215])
    inside = np.minimum.reduce([x - 52, 556 - x, y - top, 846 - y])
    rim = 34 - 34 * np.clip(inside / 12 + .5, 0, 1)
    rope = 7 * np.exp(-((inside + 20) / 9) ** 2) * (1 + .6 * np.sin((x * .6 + y) * .32))
    h = rim + np.where(inside < 0, rope, 0)

    def cap(cx, cy, rx, ry, tall, turn=0, foot=0):
        nonlocal h
        a = np.radians(turn); u, v = x - cx, y - cy
        q = ((u * np.cos(a) + v * np.sin(a)) / rx) ** 2 + ((-u * np.sin(a) + v * np.cos(a)) / ry) ** 2
        h = soft(h, np.where(q < 1, foot + tall * np.sqrt(np.maximum(1 - q, 0)), -20))

    def limb(points, radius, lift):
        nonlocal h
        n = len(points) - 1; r = np.interp(np.arange(n + 1), np.linspace(0, n, len(radius)), radius); z = np.interp(np.arange(n + 1), np.linspace(0, n, len(lift)), lift)
        for i, ((ax, ay), (bx, by)) in enumerate(zip(points, points[1:])):
            t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
            d2 = (x - ax - t * (bx - ax)) ** 2 + (y - ay - t * (by - ay)) ** 2; e = r[i] + (r[i + 1] - r[i]) * t
            h = soft(h, np.where(d2 < e * e, z[i] + (z[i + 1] - z[i]) * t + np.sqrt(np.maximum(e * e - d2, 0)), -20), 6)

    # Rear arms, staff and drum lie lowest.
    limb([(215, 470), (120, 545), (95, 420), (108, 350)], (30, 26, 24), (4, 14)); cap(108, 325, 40, 40, 46)
    limb([(90, 262), (125, 285)], (24, 28), (8, 12))
    limb([(470, 470), (532, 520), (528, 430), (520, 380)], (28, 25), (4, 14)); cap(520, 350, 42, 46, 48); cap(520, 285, 40, 42, 40)
    limb([(92, 232), (190, 185), (300, 150), (385, 140)], (26, 30, 34), (4, 16))
    # Body and crossed legs.
    cap(330, 520, 125, 175, 62); cap(325, 450, 112, 62, 74); cap(318, 640, 82, 58, 56, 0, 8)
    limb([(190, 745), (320, 712), (450, 722)], (46, 42, 36), (18, 26))
    limb([(118, 812), (250, 782), (400, 748), (470, 735)], (40, 42, 34), (30, 44))
    limb([(285, 832), (420, 806), (530, 806)], (30, 36, 34), (30, 42))
    # Front arms: one hand raised at the chest, one resting on the knee.
    limb([(236, 440), (196, 560), (208, 606)], (36, 32, 30), (34, 44)); limb([(208, 606), (282, 588)], (29, 22), (46, 70))
    cap(290, 560, 28, 40, 88); limb([(283, 545), (281, 492)], (10, 8), (74, 74)); limb([(294, 540), (294, 486)], (10, 8), (76, 76)); limb([(304, 545), (305, 494)], (9, 7), (72, 72))
    limb([(436, 440), (456, 575), (490, 690)], (36, 31, 24), (32, 44, 58)); cap(508, 735, 36, 42, 90)
    for i in range(4): limb([(490 + 13 * i, 750), (484 + 17 * i, 782)], (8, 6), (76, 66))
    # Neck, head, hair and jewels.
    limb([(345, 370), (345, 425)], (36, 42), (34, 34)); limb([(292, 285), (276, 345), (250, 400)], (24, 20, 14), (34, 40)); limb([(410, 285), (428, 350), (420, 400)], (20, 17, 12), (34, 40))
    cap(346, 308, 60, 84, 44, 0, 34); cap(350, 226, 62, 40, 46, 0, 32); cap(348, 186, 46, 16, 26, 0, 42); cap(352, 148, 46, 36, 40, 0, 28)
    limb([(346, 288), (346, 326)], (4, 10), (76, 80)); cap(345, 352, 18, 8, 7, 0, 72); cap(420, 362, 15, 19, 62)
    cap(222, 380, 50, 42, 56, 20)
    limb([(292, 395), (330, 432), (372, 425), (405, 396)], (13, 14, 13), (72, 78)); limb([(300, 425), (268, 440), (250, 420)], (12, 10), (70, 70))
    beads = [(385, 440), (378, 520), (350, 600), (318, 636), (290, 610), (262, 585)]
    for a, b in zip(beads, beads[1:]):
        for t in (0, .25, .5, .75): cap(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 8, 8, 12, 0, 74)
    # Uneven ledge under the figure, held to the frame at every edge.
    h = soft(h, np.where(y > 835, 46 + 5 * np.sin(x * .07), -20), 6)
    edge = np.clip(np.minimum.reduce([x, WIDE - x, y, HIGH - y]) / 14, 0, 1)
    return np.maximum(h, 0) * edge + 34 * (1 - edge)


def lettuce(x, z, y, r, rng):
    """One floating rosette of broad ribbed leaves."""
    pts, tri, col = [], [], []
    tones = ('587038', '677d41', '4b6433', '7d8a45', 'a8954a')
    for ring, (n, reach, lift) in enumerate(((6, 1, .32), (4, .62, .8))):
        for i in range(n):
            a = 6.283 * (i + .5 * ring) / n + rng.uniform(-.25, .25); c, s = np.cos(a), np.sin(a); q = r * reach * rng.uniform(.85, 1.1)
            base = len(pts); tone = np.array(list(bytes.fromhex(tones[int(rng.choice(5, p=(.3, .28, .2, .15, .07)))])), float)
            for along, half, up in ((.08, .08, 0), (.55, .34, .75), (1, .3, 1), (1.1, 0, .92)):
                for side in ((-1, 0, 1) if half else (0,)):
                    pts.append((x + c * q * along - s * q * half * side, y + r * lift * up + (.1 * r if side else 0), z + s * q * along + c * q * half * side))
                    col.append(np.clip(tone * (.72 + .35 * along) + (0, 0, 0) if side else tone * .85, 0, 255))
            for k in (0, 3):
                for m in (0, 1): tri += [[base + k + m, base + k + m + 1, base + k + m + 4], [base + k + m, base + k + m + 4, base + k + m + 3]]
            tri += [[base + 6, base + 7, base + 9], [base + 7, base + 8, base + 9]]
    P.curved(pts, tri, np.array(col), nature.PLAIN)


def draw(slab, detail, point, u, d, lift):
    """slab parts stop the walker, detail parts do not. lift is the height of the lawn."""
    def at(a, y, c):
        x, z = point(u + a, d + c); return np.array([x, y + lift, z])
    stone, tile, joint = '8d8a80', 'e0dbd0', 'a69f91'
    # Pond wall, open at the front middle where the plants spill forward.
    for a, c, w, q in ((-6.5, 0, 1.2, 13.4), (6.5, 0, 1.2, 13.4), (0, -6.1, 11.8, 1.2), (-4.2, 6.1, 3.4, 1.2), (4.2, 6.1, 3.4, 1.2)): slab(u + a, d + c, w, q, .5, 2.6, stone)
    slab(u, d + 6.1, 5, 1.16, .5, 1.1, stone)
    slab(u, d, 11.8, 11, .5, .9, '33463a')
    rng = np.random.default_rng(8283)
    for a in np.arange(-5.2, 5.3, 1.12):
        for c in np.arange(-4.9, 5.2, 1.08):
            e, f = a + rng.uniform(-.25, .25), c + rng.uniform(-.25, .25)
            if abs(e) < 3.4 and f < 2.9: continue
            x, y, z = at(e, 1.42, f); lettuce(x, z, y, rng.uniform(.72, 1.02), rng)
    # Weathered block, two tiled steps and the back wall.
    slab(u, d - .8, 5.5, 6, .5, 3.1, '77736a')
    for i in range(26):
        a, y = rng.uniform(-2.5, 2.1), rng.uniform(.9, 3.2)
        detail(u + a, d + 2.21, rng.uniform(.3, .9), .02, y, rng.uniform(.12, .34), str(rng.choice(['7f7b72', '6b675d', '7a6d5b', '716f66', '66655a'])))
    slab(u, d - .75, 5.7, 6.2, 3.6, .15, tile); slab(u, d - 1.75, 5.6, 4.1, 3.75, 1.3, tile)
    back = -3.35; face = back + .46
    slab(u, d + back, 5.6, .9, SEAT, 2.6, tile)
    for a, w in ((-2, 1.75), (1.85, 1.95)): detail(u + a, d + back, w, 1.1, SEAT + 2.6, .13, 'cfcac0')
    for a in (-1.4, 0, 1.4):
        detail(u + a, d + 1.35, .035, 1.96, 3.751, .012, joint); detail(u + a, d - 1.05, .035, 2.66, SEAT + .001, .012, joint); detail(u + a + .5, d + .306, .035, .02, 3.8, 1.2, joint)
    detail(u, d + .308, 5.6, .02, SEAT - .09, .05, '9a6a4c'); detail(u, d + 2.36, 5.7, .02, 3.6, .05, '9a6a4c')
    detail(u - 1.8, d + face, 1.95, .02, SEAT + 1.78, .035, joint); detail(u - 2.43, d + face, .035, .02, SEAT, 1.78, joint)
    detail(u + 1.8, d + face, 1.95, .02, SEAT + .98, .035, joint); detail(u + 2.05, d + face, .035, .02, SEAT + .98, 1.6, joint)
    detail(u + 1.42, d + face + .02, 1.2, .05, SEAT + 1.03, .8, 'a9b0ab')
    corner = at(-2.4, SEAT + 1.76, face + .03)
    detail(u - 1.8, d + face, 1.2, .04, SEAT + .01, 1.75, 'ece8de')
    prints.tile('ganesh_tile', corner, at(-1.2, SEAT + 1.76, face + .03) - corner, at(-2.4, SEAT + .01, face + .03) - corner)
    # The relief stands on the step in front of the wall.
    wide, k = 2.05, 2.05 / WIDE; high = HIGH * k; left, front = -.19 - wide / 2, face + .2
    detail(u - .19, d + face + .08, wide - .02, .3, SEAT, high - .02, '9c7a22')
    gx, gy = np.linspace(0, WIDE, 116), np.linspace(0, HIGH, 166); X, Y = np.meshgrid(gx, gy); H = depth(X, Y)
    o = at(left, SEAT + high, front); across, down = at(left + wide, SEAT + high, front) - o, at(left, SEAT, front) - o
    out = at(0, 0, 1) - at(0, 0, 0)
    pts = o + X.ravel()[:, None] / WIDE * across + Y.ravel()[:, None] / HIGH * down + H.ravel()[:, None] * k * .75 * out
    n = len(gx); i = (np.arange(len(gy) - 1)[:, None] * n + np.arange(n - 1)).ravel()
    faces = np.vstack([np.column_stack([i, i + n, i + 1]), np.column_stack([i + 1, i + n, i + n + 1])])
    a, b, c = pts[faces[0]]
    if np.cross(b - a, c - a) @ out < 0: faces = faces[:, ::-1]
    tint = np.asarray(Image.open(TEXTURES / 'relief_tint.png').convert('RGB')).reshape(-1, 3)
    prints.lay('shiva', o, across, down, None, pts, faces, tint)
    # Iron hook on the step, and the bell on its rusty post.
    nature.tube([at(1.9, SEAT, -1.6), at(1.92, SEAT + .7, -1.6), at(1.88, SEAT + .84, -1.6), at(1.78, SEAT + .92, -1.6), at(1.64, SEAT + .92, -1.6), at(1.42, SEAT + .8, -1.6)], .05, '4a3a34', nature.PLAIN, 6)
    detail(u - 2.92, d + back + .3, .14, .14, .5, SEAT + 1.6, '5c332b'); detail(u - 2.98, d + back + .75, .1, .95, SEAT + 1.95, .1, '5c332b')
    x, y, z = at(-2.98, SEAT + .62, back + 1.12)
    nature.lathe(x, z, y, [(.3, 0), (.31, .05), (.25, .13), (.19, .45), (.13, .62), (.05, .68), (.05, .8)], '4f5452', nature.GLOSS, 14)
    nature.tube([(x, y + .78, z), (x, y + 1.38, z)], .035, '4b4a48', nature.PLAIN, 5); nature.tube([(x, y + .1, z), (x, y - .1, z)], .05, '4b4a48', nature.PLAIN, 5)
