"""Pipes, cables, lamps, roof masts and chipped paint on the outside walls.

Exact runs, sizes and each chip or crack are estimates. Nothing here stops a walker.
"""
from math import cos, sin, pi, hypot
import numpy as np
from campus.core import primitives as P
from campus.core.nature import tube, blob, loft, PLAIN, GLOSS

BAYS = 6         # window bays along E Block's front
GREY, WHITE, RUST, BLACK = '8b9291', 'dcdbd3', '6f3a34', '1d2023'


class Face:
    """One wall of a site. u runs along it, out points away from it."""
    def __init__(self, site, face):
        self.site, self.s, self.z = site, 1 if face[0] == '+' else -1, face[1] == 'z'
        self.length = site[2] if self.z else site[3]

    def at(self, u, out, y):
        W, D = self.site[2:4]
        x, z = (u, self.s * (D / 2 + out)) if self.z else (self.s * (W / 2 + out), u)
        a, b = P.local(self.site, x, z)
        return np.array([a, y, b])

    def line(self, points, r, tint, n=6, surface=PLAIN):
        tube([self.at(*p) for p in points], r, tint, surface, n)

    def block(self, u, out, y, w, d, h, tint):
        """Small box without a collider."""
        pts = np.array([self.at(u + i * w / 2, out + j * d / 2, y + k * h) for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        quads = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        corners, faces = [], []
        for q in quads:                       # separate corners keep the box edges crisp
            c = pts[list(q)]
            if np.cross(c[1] - c[0], c[2] - c[0]).dot(c.mean(0) - pts.mean(0)) < 0:
                c = c[::-1]
            i = len(corners)
            corners += list(c)
            faces += [[i, i + 1, i + 2], [i, i + 2, i + 3]]
        P.push(corners, faces, tint, 1)

    def pipe(self, u, y0, y1, out=.6, r=.42, tint=GREY, foot=1.6, head=0, clips=11):
        """Rain pipe with a turned foot, joints and wall clips. head bends it in under the eave."""
        path = [(u, out + foot, y0), (u, out + foot * .35, y0 + .25), (u, out, y0 + 1.1)] if foot else [(u, out, y0)]
        path += [(u, out, y) for y in np.linspace(y0 + 2.5, y1 - 1.5, max(2, int((y1 - y0) / 22)))]
        path += [(u, out + head * .25, y1 - .5), (u, out + head, y1)] if head else [(u, out, y1)]
        self.line(path, r, tint, 8)
        for y in np.arange(y0 + 4, y1 - 2, clips):
            self.line([(u, out, y), (u, out, y + .5)], r * 1.3, tint, 8)
            self.block(u, out / 2, y + .1, r * 3, out, .22, 'b4b5ae' if tint == WHITE else '6c706f')

    def cable(self, points, r=.09, sag=.25, tint=BLACK, n=4):
        """Loose cable hung between fixing points (u, out, y)."""
        path = []
        for a, b in zip(points, points[1:]):
            a, b = np.array(a, float), np.array(b, float)
            for t in np.arange(n) / n:
                path.append(a + (b - a) * t - [0, 0, sag * 4 * t * (1 - t)])
        self.line(path + [np.array(points[-1], float)], r, tint, 4)

    def run(self, u0, u1, y, out, step=9, sag=.25, r=.09, tint=BLACK):
        """Cable clipped along a wall. The fixings wander a little."""
        rng = np.random.default_rng(int(abs(u0 * 7 + y * 31)))
        us = np.linspace(u0, u1, max(2, int(abs(u1 - u0) / step) + 1))
        self.cable([(u, out, y + rng.uniform(-.12, .12)) for u in us], r, sag, tint, 3)

    def lamp(self, u, out, y):
        """Small floodlight on a bracket."""
        self.block(u, out / 2, y + .3, .25, out, .25, '4a4f52')
        self.block(u, out + .35, y - .25, 1.5, .5, 1.1, '2b2f32')
        self.block(u, out + .63, y - .1, 1.2, .08, .8, 'd9dcd2')

    def chips(self, u0, u1, y, out, step, size, tint='948e82', skip=(), drop=.45):
        """Paint broken away along an edge, showing cement. Irregular flat patches."""
        rng = np.random.default_rng(int(abs(u0 * 13 + y * 57 + out * 91)) + 5)
        u = u0 + rng.uniform(0, step)
        while u < u1:
            w, h = size * rng.uniform(.5, 1.9), size * rng.uniform(.25, .75)
            if not any(a - w < u < b + w for a, b in skip):
                a = np.sort(rng.uniform(0, 2 * pi, 8))
                q = rng.uniform(.6, 1.1, 8)
                rim = [self.at(u + cos(t) * k * w, out, y + sin(t) * k * h * (1 if sin(t) < 0 else drop)) for t, k in zip(a, q)]
                f = [[i, (i + 1) % 8, 8] for i in range(8)]
                P.push(rim + [self.at(u, out, y)], f + [t[::-1] for t in f], tint, 1)
            u += step * rng.uniform(.35, 1.8)

    def crack(self, u, y0, y1, out, tint='5d584f'):
        """Thin jagged crack."""
        rng = np.random.default_rng(int(abs(u * 17 + y0 * 5)) + 9)
        ys = np.linspace(y0, y1, 9)
        us = u + np.cumsum(rng.uniform(-.55, .55, 9))
        w = np.linspace(.11, .03, 9)
        pts = [self.at(a + s * b, out, y) for a, b, y in zip(us, w, ys) for s in (-1, 1)]
        f = [t for i in range(8) for t in ([2 * i, 2 * i + 1, 2 * i + 3], [2 * i, 2 * i + 3, 2 * i + 2])]
        P.push(pts, f + [t[::-1] for t in f], tint, 1)


def toward(site, x, z, axis='xz'):
    """The wall of a site whose centre is nearest to a map point."""
    faces = [Face(site, s + a) for a in axis for s in '+-']
    return min(faces, key=lambda f: hypot(*(f.at(0, 0, 0)[[0, 2]] - (x, z))))


def rim(put, u, y, w, h, frame):
    """Raised window frame, sash line and sill, so the window has depth."""
    for e in (-1, 1):
        put(u + e * (w / 2 + .12), .86, .46, .62, y - .2, h + .4, frame)
    put(u, .86, w + .7, .62, y + h - .05, .42, frame)
    put(u, 1.02, w + 1.1, 1.3, y - .62, .42, 'cfcbc0')
    put(u, .84, w - .3, .06, y + .12, .16, '23292c')


# ---------------------------------------------------------------- Buildings

def e_block(sites):
    e, wing = sites[13], sites['13a']
    H, sill, level = e[5], 10, (e[5] - 10) / 4
    end = toward(e, 912, 214)                     # end wall facing the brick pavilion
    front = Face(e, '+z')
    back = Face(e, '-z')
    river = toward(wing, 690, 225)
    other = toward(wing, 660, 340, 'x' if river.z else 'z')
    L = end.length
    # Two grey rain pipes in the recess beside the pier, and one long pipe under the ledge.
    for u in (-13.8, -11.9):
        end.pipe(u, 1, H - 3, out=3.4, r=.45, foot=0, clips=9.6)
    end.line([(-13.8, 2.4, 8.2), (-6, 2.4, 7.8), (L / 2 - 4, 2.4, 7.2), (L / 2 - 2.8, 2.4, 6.4), (L / 2 - 2.8, 2.4, .9)], .52, GREY, 8)
    for u in np.arange(-10, L / 2 - 4, 8):
        end.line([(u, 2.4, 8 - (u + 14) * .018), (u + .6, 2.4, 8 - (u + 14.6) * .018)], .68, GREY, 8)
    # Black cables along the white ledge and first band of the river side
    for f, a, b in ((river, -river.length / 2 + 1, river.length / 2 - 3), (other, -other.length / 2 + 1, other.length / 2 - 1), (back, -14, back.length / 2 - 1)):
        f.run(a, b, sill + .25, 1.95, 11, .35, .1)
        f.run(a, b, sill + level + .5, 2.95, 13, .5, .08)
        f.run(a, b, sill - .75, 1.95, 15, .7, .07, '34383a')
    back.pipe(back.length / 2 - 8.6, 1, H - 3, out=3.2, foot=0, clips=9.6)
    back.cable([(back.length / 2 - 11, 2.95, sill + level + .5), (back.length / 2 - 11, 2.6, sill + 9), (back.length / 2 - 11.4, 1.95, sill + .3)], .08, 0)
    # Lamps under the front canopy
    door = -e[2] / 2 + 3 + (e[2] - 6) / BAYS * 3.5          # entrance is the fourth bay
    for j, out in ((1, 6), (2, 4)):
        for u in (door - 6, door + 6):
            c = front.at(u, out, sill + level * j - 1.6)
            blob(c, [.55, .5, .55], 'c9ccc4', GLOSS, None, 3, 8)
    # Paint broken off the white ledge and the lower bands.
    for f in (end, front, back, river, other):
        half = f.length / 2 + 1
        stop = ((door - 24, door + 24),) if f is front else ()
        f.chips(-half, half, sill + .5, 1.72, 7, .8, '9d8d7d', stop)
        f.chips(-half, half, sill - .45, 1.72, 11, .6, 'a9a496', stop)
        f.chips(-half, half, sill + level - 1.35, 2.76, 15, .8, 'a39c8f')
        f.chips(-half, half, 1.6, 1.58, 9, 1.0, '66696a', stop, 1)


def power_line(sites):
    """Twin steel pole behind the pavilion with two cross-arms. The far single pole is assumed, to carry the wires on."""
    steel = '5b3d38'
    foot, along = np.array([893., 0, 196.]), np.array([.977, 0, -.214])
    far, H = np.array([560., 0, 281.]), 58
    for s in (-1, 1):
        tube([foot + along * 3 * s, foot + along * 3 * s + [0, H, 0]], [.55, .42], steel, PLAIN, 6)
    for y in (22, 34):
        for s in (-1, 1):
            tube([foot + along * 3 * s + [0, y, 0], foot - along * 3 * s + [0, y + 9, 0]], .16, steel, PLAIN, 4)
    tube([far, far + [0, H - 6, 0]], [.75, .45], '8d8f8a', PLAIN, 7)
    for k, y in enumerate((H - 10, H - 5, H - 1)):
        tube([foot - along * 6.5 + [0, y, 0], foot + along * 6.5 + [0, y, 0]], .3, steel, PLAIN, 4)
        if k < 2:
            tube([far - along * 4 + [0, y - 6, 0], far + along * 4 + [0, y - 6, 0]], .24, steel, PLAIN, 4)
        for s in (-1, 1):
            q = foot + along * 6.2 * s + [0, y, 0]
            for dy in (.5, 1.0):
                blob(q + [0, dy, 0], [.52, .22, .52], '3a2a28', GLOSS, None, 2, 7)
            if k < 2:
                blob(far + along * 3.7 * s + [0, y - 5.5, 0], [.45, .4, .45], '3a2a28', GLOSS, None, 2, 7)
                hang(q + [0, 1.2, 0], far + along * 3.7 * s + [0, y - 5, 0], 7)
    # Service wires to E Block's end wall, with a small bracket.
    end = toward(sites[13], 912, 214)
    for k in range(3):
        a = end.at(-10 + k * .8, 3.2, 64 - k * 1.6)
        hang(foot + along * (k - 1) * 2 + [0, H - 10, 0], a, 4)
    end.line([(-10.6, 3.2, 59.5), (-10.6, 3.2, 65)], .2, steel, 5)


def hang(a, b, sag, r=.085, n=14):
    t = np.linspace(0, 1, n)[:, None]
    tube(a + (b - a) * t - np.array([0, 4 * sag, 0]) * t * (1 - t), r, '25282a', PLAIN, 4, False)


def library(sites):
    lib = sites[14]
    f = toward(lib, 545, 420)
    L = f.length / 2
    # The two pale pipes were already drawn. Cable under the lower eave, corner floodlight, chipped green foot
    f.run(-L + 2, L - 24, 22.1, 1.75, 10, .3, .08)
    f.lamp(-L + 2.6, 3.4, 41)
    f.chips(-L, L, 4.7, 1.0, 9, .8, '8d8a7c', ((-20, 0),))
    f.chips(-L, L, 1.6, 1.0, 8, .9, '8d8a7c', ((-20, 0),), 1)


def d_block(sites):
    d = sites[12]
    span, at = (d[2] - 6) / 9, lambda i: -d[2] / 2 + 3 + (d[2] - 6) / 9 * (i + .5)
    f, gate = Face(d, '+z'), Face(d, '-x')
    doors = [(at(i) - span * .4, at(i) + span * .4) for i in (3, 7)]
    # Loop of cable feeding the message board
    x = -d[2] / 2 + 3 + span * 6 + 5.6
    f.cable([(x, 1.2, 24), (x + 2, 1.3, 25), (x + 2.6, 1.2, 23.4), (x + 1.4, 1.0, 22)], .13, .2)
    # End of the lane wall by the taps: thin wire to a floodlight and a white pipe down from the tank
    w = d[2] / 2
    f.cable([(w - 20.6, 1, 13.7), (w - 18.4, .9, 13.3), (w - 16, .9, 12.8)], .07, .2)
    f.lamp(w - 16, .9, 12.6)
    f.pipe(w - 11.8, 5, 26.5, out=1.0, r=.26, tint=WHITE, foot=0, clips=7)
    for g in (f, gate):
        half = g.length / 2
        g.chips(-half, half, 3.15, 1.24, 9, .75, 'b7b09d', doors if g is f else ())
        g.chips(-half, half, 1.4, 1.24, 8, .8, '4c5f50', doors if g is f else (), 1)


def workshop(sites):
    a = sites[1]
    lane, garden = Face(a, '-z'), Face(a, '+z')
    half = a[2] / 2
    # Loose loop hanging at the fascia. Chipped foot on both long sides.
    for f in (lane, garden):
        f.chips(-half, half, 3.0, 1.0 if f is lane else .9, 13, .9, 'a8987c', ())
    lane.cable([(-half + 30, 2.8, a[5] - 7), (-half + 31, 2.9, a[5] - 12), (-half + 32.6, 2.9, a[5] - 11), (-half + 33.4, 2.8, a[5] - 7)], .13, .6)
    # Slim mast with guy wires on the roof.
    foot = np.array([*P.local(a, -half * .35, -a[3] / 2 + 22)])
    base = np.array([foot[0], a[5] + 3, foot[1]])
    tip = base + [0, 24, 0]
    tube([base, tip], [.28, .16], 'b4b8b8', PLAIN, 6)
    for k in range(3):
        t = k * 2 * pi / 3
        tube([tip - [0, 5, 0], base + [9 * cos(t), .5, 9 * sin(t)]], .06, '3a3d3f', PLAIN, 3, False)
    for y in (20, 22):
        tube([base + [-2, y, 0], base + [2, y, 0]], .1, 'b4b8b8', PLAIN, 4)


def others(sites):
    # Architecture: white pipe bending in under the roof at the canteen corner
    arch = Face(sites[2], '+x')
    arch.pipe(-sites[2][3] / 2 + 2, 37, 53.5, out=.9, r=.42, tint=WHITE, foot=0, head=2.4)
    half = arch.length / 2
    arch.chips(-half, half, 1.5, 1.05, 8, 1, '9a8478', ((-1, 9.5),), 1)
    # C Block: conduit and short drain spouts along the balcony
    c = Face(sites[5], '+z')
    w = sites[5][2] / 2
    c.line([(-w + 2, .5, 16.6), (w - 2, .5, 16.6)], .13, 'cfc8ae', 5)
    for u in np.linspace(-w + 16, w - 6, 5):
        c.line([(u, .5, 16.6), (u, .5, 15.4)], .13, 'cfc8ae', 5)
        c.line([(u, 10.2, 17.3), (u, 11.7, 17)], .22, 'c9c9c2', 6)
    c.chips(-w, w, 17, 10.4, 13, .8, 'b3a98c')
    # B Block: wire from the department sign to the door hood
    b = Face(sites[11], '+x')
    half = b.length / 2
    b.cable([(-20, 1, 22), (-24, .8, 19.5), (-28, .8, 18.6), (-32, .8, 20)], .08, .3)
    b.chips(-half, half, 2.9, 1.14, 9, 1, 'a59c8a', ((-23, -9), (-half, -half + 9)))
    front = Face(sites[11], '+z')
    half = front.length / 2
    front.chips(-half, half, 2.9, 1.64, 9, .9, 'a59c8a')
    # F Block: leaning rust-red pipe by the steps, chipped pale foot
    f = Face(sites[8], '+z')
    half = f.length / 2
    f.line([(4.4, 7, .9), (5.6, 3.4, 19.4)], .42, RUST, 8)
    f.chips(-half, half, 3.6, .74, 5, .8, '9a8f80', ((6, 38),))
    f.chips(-half, half, 1.5, .74, 6, .9, '7f7a6d', ((6, 38),), 1)
    for u in (-70, -20):
        f.crack(u + 4, 4, 9, .16)


def draw(sites):
    P.group('Building details · pipes, cables and worn paint')
    e_block(sites)
    power_line(sites)
    library(sites)
    d_block(sites)
    workshop(sites)
    others(sites)
