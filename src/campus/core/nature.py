"""Rounded shapes for plants, shared with the vehicles.

Round marigold heads, broad-leaved pot plants, clipped oval conifers, and ridged trunks that split into
branches. Leaf and branch positions are invented.
Obstacles are separate: P.core marks what stops a walker and draws nothing.
"""
from math import cos, sin, pi
import numpy as np
from campus.core import primitives as P

# Surface codes shared with walk/materials.py
PLAIN, LEAVES, GLASS, GLOSS, BARK, PETAL = 0, 6, 7, 9, 13, 14


def seeded(x, z):
    """Same plant in the same place on every build, whatever is drawn before it."""
    return np.random.default_rng([int(round(x * 10)) & 0xffff, int(round(z * 10)) & 0xffff])


def loft(rings, tint, surface=PLAIN, closed=True, caps=True, move=None):
    """Smooth skin over a list of equal rings of points."""
    rings = np.asarray(rings, float)
    m, n = rings.shape[:2]
    faces = []
    for i in range(m - 1):
        for j in range(n if closed else n - 1):
            a, b = i * n + j, i * n + (j + 1) % n
            faces += [[a, b, b + n], [a, b + n, a + n]]
    pts = rings.reshape(-1, 3)
    if caps:
        pts = np.vstack([pts, rings[0].mean(0), rings[-1].mean(0)])
        for j in range(n if closed else n - 1):
            k = (j + 1) % n
            faces += [[m * n, k, j], [m * n + 1, (m - 1) * n + j, (m - 1) * n + k]]
    P.curved(pts if move is None else move(pts), faces, tint, surface)


def tube(path, radii, tint, surface=PLAIN, n=6, caps=True, move=None, rough=0, rng=None):
    path = np.asarray(path, float)
    radii = np.broadcast_to(radii, len(path))
    along = np.gradient(path, axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    side = np.cross(along[0], [0, 1, 0] if abs(along[0][1]) < .9 else [1, 0, 0])
    rings = []
    for p, d, r in zip(path, along, radii):
        side = side - d * side.dot(d)
        side /= np.linalg.norm(side)
        up = np.cross(d, side)
        q = r * (1 + (rng.uniform(-rough, rough, n) if rough else np.zeros(n)))
        a = np.arange(n) * 2 * pi / n
        rings.append(p + side * (np.cos(a) * q)[:, None] + up * (np.sin(a) * q)[:, None])
    loft(rings, tint, surface, True, caps, move)


def lathe(x, z, y, outline, tint, surface=PLAIN, n=12, rough=0, rng=None):
    """Turn an outline of (radius, height) pairs around an upright axis."""
    a = np.arange(n) * 2 * pi / n
    rings = []
    for r, h in outline:
        q = r * (1 + (rng.uniform(-rough, rough, n) if rough else np.zeros(n)))
        rings.append(np.column_stack([x + np.cos(a) * q, np.full(n, y + h), z + np.sin(a) * q]))
    loft(rings, tint, surface)


def blob(centre, size, tint, surface=LEAVES, rng=None, rows=4, n=8, rough=0, move=None):
    a = np.arange(n) * 2 * pi / n
    rings = []
    for i in range(rows):
        t = pi * (i + 1) / (rows + 1) - pi / 2
        q = cos(t) * (1 + (rng.uniform(-rough, rough, n) if rough else np.zeros(n)))
        rings.append(np.column_stack([np.cos(a) * q, np.full(n, sin(t)), np.sin(a) * q]))
    pts = np.vstack(rings + [[[0, -1, 0]], [[0, 1, 0]]]) * size + centre
    faces = []
    for i in range(rows - 1):
        for j in range(n):
            p, q = i * n + j, i * n + (j + 1) % n
            faces += [[p, p + n, q], [q, p + n, q + n]]
    for j in range(n):
        k = (j + 1) % n
        faces += [[rows * n, j, k], [rows * n + 1, (rows - 1) * n + k, (rows - 1) * n + j]]
    P.curved(pts if move is None else move(pts), faces, tint, surface)


def trunk(x, z, y, h, r, tint='665444', lean=(0, 0), bands=(), rng=None, top=.6):
    """Tapered trunk with a flared foot. bands holds (from, to, colour) in height above the foot."""
    rng = rng or seeded(x, z)
    bend = rng.uniform(-.35, .35, 2) * r

    def at(t):
        s = sin(t * pi)
        return [x + lean[0] * t + bend[0] * s, y + h * t, z + lean[1] * t + bend[1] * s]
    wide = lambda t: r * (1.32 - .32 * min(1, t * h / (2.2 * r)) - (1 - top) * t)
    ts = np.unique(np.r_[0, min(.5, .7 * r / h), min(.6, 2.2 * r / h), np.linspace(0, 1, 6)[1:]])
    tube([at(t) for t in ts], [wide(t) for t in ts], tint, BARK, 9, rough=.07, rng=rng)
    for low, high, colour in bands:
        s = np.linspace(low / h, high / h, 3)
        tube([at(t) for t in s], [wide(t) * 1.06 for t in s], colour, BARK, 9, caps=False)
    return at


def crown(x, z, y, r, tall, tones, rng, start, lobes=6, limb='5e4d3d', reach=None):
    """Leafy lobes on visible branches. start is where the branches leave the trunk."""
    reach = reach or r * .13
    turn = rng.uniform(0, 6.28)
    for j in range(lobes + 1):
        a = turn + j * 2 * pi / lobes + rng.uniform(-.25, .25)
        if j == lobes:
            c, s = np.array([x, y + tall * .72, z]), r * .56
        else:
            q = r * rng.uniform(.46, .6)
            c, s = np.array([x + q * cos(a), y + tall * rng.uniform(.2, .55), z + q * sin(a)]), r * rng.uniform(.44, .56)
        joint = np.asarray(start(rng.uniform(.62, .97)))
        middle = (joint + c) / 2 + [0, -.07 * r, 0]
        tube([joint, middle, c], [reach, reach * .7, reach * .3], limb, BARK, 5, caps=False)
        blob(c, [s, s * rng.uniform(.62, .78), s], str(tones[j % len(tones)]), LEAVES, rng, 4, 8, .17)


def tree(x, z, y, h, r, wide, tall, tones, bands=(), lean=(0, 0), lobes=6, tint='665444'):
    rng = seeded(x, z)
    at = trunk(x, z, y, h, r, tint, lean, bands, rng)
    crown(x + lean[0], z + lean[1], y + h * .82, wide, tall, tones, rng, at, lobes, reach=r * .42)


def shrub(x, z, y, r, h, tones, lobes=4, stem=0):
    """Loose bush of overlapping lobes sitting on y."""
    rng = seeded(x, z)
    if stem:
        tube([(x, y - stem, z), (x, y + h * .3, z)], [r * .12, r * .08], '634528', BARK, 5)
    for j in range(lobes):
        a = j * 2 * pi / lobes + rng.uniform(-.3, .3)
        blob([x + r * .42 * cos(a), y + h * rng.uniform(.38, .5), z + r * .42 * sin(a)], [r * .62, h * .42, r * .62],
             tones[j % len(tones)], LEAVES, rng, 3, 7, .15)
    blob([x, y + h * .64, z], [r * .6, h * .37, r * .6], tones[-1], LEAVES, rng, 3, 7, .15)


def conifer(x, z, y, r, h, tones=('3f6535', '4a7239')):
    """Clipped conifer: a full egg shape with a soft point."""
    rng = seeded(x, z)
    outline = [(.42, .02), (.82, .1), (1, .27), (.97, .45), (.78, .64), (.5, .82), (.2, .95)]
    lathe(x, z, y, [(r * a, h * b) for a, b in outline], tones[int(rng.integers(len(tones)))], LEAVES, 10, .09, rng)


MARIGOLD = ('f39a12', 'f7a71c', 'ee8a0e', 'f5b52c')


def marigolds(x, z, y, rng):
    """One clump: a low leafy mound with round, ruffled heads."""
    blob([x, y + .5, z], [1.12, .78, 1.12], str(rng.choice(['45602f', '516d34', '3f5a2e'])), LEAVES, rng, 3, 7, .16)
    for i in range(6):
        a, q = i * 2.4 + x, .3 + .15 * i
        s = rng.uniform(.27, .42)
        c = [x + q * cos(a), y + 1.62 - q * .38 + rng.uniform(-.12, .22), z + q * sin(a)]
        blob(c, [s, s * .72, s], str(rng.choice(MARIGOLD)), PETAL, rng, 3, 8, .07)


def pot_plant(x, z, y, rng):
    """Clay pot with a broad-leaved green plant"""
    lathe(x, z, y, [(.86, 0), (.95, .3), (1.2, 1.6)], 'b8533b', n=14)
    lathe(x, z, y + 1.55, [(1.3, 0), (1.36, .1), (1.36, .5), (1.24, .55), (1.18, .42)], 'c25c42', n=14)
    lathe(x, z, y + 1.9, [(1.15, 0), (.6, .08)], '594331', n=8)
    blob([x, y + 3.1, z], [1.05, 1.05, 1.05], '557a34', LEAVES, rng, 3, 7, .15)
    for i in range(26):
        a, q = i * 2.4, .35 + 1.35 * ((i * 7) % 26) / 26
        c = np.array([x + q * cos(a), y + 4.75 - q * 1.05 + rng.uniform(-.15, .2), z + q * sin(a)])
        out = np.array([cos(a), .15, sin(a)])
        side = np.array([-sin(a), 0, cos(a)])
        s = rng.uniform(.34, .5)
        t = np.arange(7) * 2 * pi / 7
        rim = c + out * (np.cos(t) * s)[:, None] + side * (np.sin(t) * s)[:, None] + [0, .13, 0]
        rim[:, 1] -= .3 * np.cos(t) * s
        P.curved(np.vstack([rim, c]), [[j, (j + 1) % 7, 7] for j in range(7)], str(rng.choice(['7ea246', '8db350', '6f9440'])), PLAIN)
