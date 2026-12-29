"""Inside and front of the Saraswati Temple. Sizes are estimates.

Fruit, incense and other loose offerings are left out.
"""
import numpy as np
from campus.core import primitives as P
from campus.core import nature
from campus.art import idol
from campus.core import prints
from campus.grounds.campus_walk import trim
from campus.buildings.photo_fronts import bar, world

SITE = (1003, 198, 17, 15, 14, 0)
W, D = SITE[2:4]
BLUE, PALE = '2f86c9', '4d9fdc'
TILE, JOINT, RED, STONE = 'ecdcbc', 'b9a482', '94172a', 'cdbba2'


def cloth(x, z, y, wide, deep, tall, seed):
    """A draped cover with folds that deepen toward the hem."""
    n = 64; a = np.arange(n) * 2 * np.pi / n; rng = np.random.default_rng(seed); q = rng.uniform(0, 6.28, 3)
    rings = []
    for h, r in ((0, 1), (.08, .97), (.3, .87), (.55, .74), (.78, .56), (.9, .38), (.97, .2)):
        fold = 1 + (1 - h) * (.1 * np.sin(8 * a + q[0] + h) + .06 * np.sin(13 * a + q[1]) + .05 * np.sin(4 * a + q[2]))
        rings.append(world(SITE, [(x + wide * r * f * np.cos(t), y + tall * h, z + deep * r * f * np.sin(t)) for t, f in zip(a, fold)]))
    nature.loft(rings, RED, nature.PLAIN)


def interior():
    P.group('Saraswati Temple · tiled room, altar and cloth · approximate')
    put = trim(SITE); back = -D / 2 + 1.1
    put(0, 0, W - 3, D - 3, 3, .06, '8a4a40')
    put(0, back + .1, W - 3, .2, 3.06, 12.5, TILE)
    for x in np.arange(-7.2, 7.3, 1.8):
        if abs(x) < 7: put(x, back + .22, .05, .04, 3.1, 9.6 if abs(x) < .1 else 12.4, JOINT)
    for y in (4.3, 7.1, 9.9, 12.7): put(0, back + .22, W - 3, .04, y, .05, JOINT)
    for name, x, y in (('temple_lakshmi', -4.5, 9.9), ('temple_ganesh', 0, 12.7), ('temple_saraswati', 4.5, 9.9)):
        put(x, back + .24, 1.8, .07, y, 2.75, 'e6e0d2')
        a, b, c = (np.array(q) for q in world(SITE, [(x - .9, y + 2.75, back + .3), (x + .9, y + 2.75, back + .3), (x - .9, y, back + .3)]))
        prints.tile(name, a, b - a, c - a)
    # Two-tier altar: red-washed marble fronts and worn stone tops.
    put(0, -2.8, 9.2, 6.4, 3.06, 3.7, 'eaae98'); put(0, -2.75, 9.6, 6.7, 6.76, .24, STONE)
    for x in (-2.3, 2.3): put(x, .42, .05, .05, 3.1, 3.6, 'b97c68')
    put(.2, -4.55, 5.9, 2.6, 7, 1.75, 'cf9384'); put(.2, -4.5, 6.2, 2.8, 8.75, .17, 'b8a892')
    cloth(0, -4.6, 8.92, 1.95, 1.15, 4.3, 785)
    cloth(-3.75, -3.4, 7, .85, .75, 2.6, 802)
    # The statue: 271 pixels tall in the frame, about 0.7 m if the model scale holds.
    points, faces, colors, show = idol.model()
    k = 4.4 / idol.TALL
    x, y, z = ((points - [idol.CENTRE, idol.FOOT, 0]) * k).T
    at = lambda px, py: np.array(world(SITE, [((px - idol.CENTRE) * k, 7 - (py - idol.FOOT) * k, 0)])[0])
    prints.lay('saraswati', at(0, 0), at(210, 0) - at(0, 0), at(0, 290) - at(0, 0), None, world(SITE, np.column_stack([x, 7 - y, z - 1.35])), faces, colors, show)
    # Small bell on a chain.
    u, v = P.local(SITE, 1.9, .6)
    nature.lathe(u, v, 12.4, [(.42, 0), (.42, .08), (.33, .16), (.24, .6), (.1, .74), (.05, .84)], '34546c', nature.GLOSS)
    put(1.9, .6, .06, .06, 13.2, 2.4, '3a3f45')


def ring(x, y, z, r, tall=1, a=(0, 360), n=28, thick=.1):
    t = np.radians(np.linspace(*a, n + 1))
    nature.tube(world(SITE, [(x + r * np.cos(q), y + r * tall * np.sin(q), z) for q in t]), thick, PALE, nature.GLOSS, 5)


def grilles():
    """Curved front gate with mesh side panels, and open bar screens above the low side walls."""
    P.group('Saraswati Temple · blue gate and screens · approximate')
    put = trim(SITE); z = D / 2 - 1; cy = 7.6
    for r, tall in ((1.05, 1), (2.05, 1.05), (3.05, 1.3)): ring(0, cy, z, r, tall)
    inside = lambda x, y: abs(x) < 3.95 and 3.4 < y < 13.1
    for a in (18, 36, 54, 72, 90, 108, 126, 144, 162):
        q = np.radians(a); c, s = np.cos(q), np.sin(q); far = next(t for t in np.arange(1.05, 12, .05) if not inside(c * (t + .05), cy + s * (t + .05)))
        bar(SITE, (c * 1.05, cy + s * 1.05, z), (c * far, cy + s * far, z), .1, PALE)
    put(0, z, 7.9, .16, cy - .08, .16, PALE)
    for s in (-1, 1):
        ring(s * 3.95, 3.45, z, 2.1, 1.35, (90, 180) if s > 0 else (0, 90), 10)
        put(s * .1, z, .13, .16, 3.3, 9.8, BLUE)
        for x in np.arange(4.35, 5.5, .28): put(s * x, z, .035, .035, 3.3, 9.8, '7c9cb0')
        for y in np.arange(3.5, 13, .28): put(s * 4.85, z, 1.4, .035, y, .035, '7c9cb0')
    for s in (-1, 1):
        x = s * (W / 2 - 1)
        for j, y in enumerate(np.arange(8.6, 17.2, 1.45)):
            put(x, 0, .12, D - 5.4, y, .12, BLUE)
            for t in np.arange(-4.4 + (j % 2) * 1.2, 4.7, 2.4):
                if y < 16: put(x, t, .12, .12, y, 1.45, BLUE)


def furnish():
    interior(); grilles()
