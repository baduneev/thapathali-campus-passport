"""Rounded generic cars, motorcycles and scooters.

No make, badge or plate text is copied.
Local x runs forward, y up and z to the side. The parked positions and obstacle boxes are set elsewhere.
"""
from math import cos, sin, pi
import numpy as np
from campus.core import primitives as P
from campus.core.nature import loft, tube, blob, PLAIN, GLASS, GLOSS

RUBBER, SILVER, DARK = '1f2125', 'b9c0c4', '22262b'


def placer(x, z, angle, ground, stretch=(1, 1, 1)):
    turn = P.axis(angle)
    return lambda pts: (np.asarray(pts, float) * stretch) @ turn + [x, ground, z]


def wheel(move, u, v, radius, width, n, spokes, out=0, spoke_tint=SILVER):
    """Round tyre with a bright rim. out is the visible side, or 0 for both sides of a motorcycle wheel."""
    a = np.arange(n) * 2 * pi / n
    ring = lambda r, w: np.column_stack([u + np.cos(a) * r, radius + np.sin(a) * r, np.full(n, v + w)])
    inner = .68 * radius if out else .78 * radius
    h = width / 2
    loft([ring(inner, -h * .9), ring(radius * .93, -h), ring(radius, -h * .55), ring(radius, h * .55), ring(radius * .93, h), ring(inner, h * .9)],
         RUBBER, PLAIN, True, False, move)
    if out:
        face = v + out * h * .72
        disc = lambda r, w: np.column_stack([u + np.cos(a) * r, radius + np.sin(a) * r, np.full(n, w)])
        loft([disc(inner, v + out * h * .9), disc(inner * .9, face)], SILVER, GLOSS, True, False, move)
        P.push(move(np.vstack([disc(inner * .92, face - out * .1), [[u, radius, face - out * .1]]])), [[i, (i + 1) % n, n] for i in range(n)], DARK, 3)
        for k in range(spokes):
            t = k * 2 * pi / spokes + pi / 2
            d, s = np.array([cos(t), sin(t)]), np.array([-sin(t), cos(t)])
            pts = [(*(np.array([u, radius]) + d * r + s * w), face) for r, w in ((.2, -.2), (inner * .93, -.17), (inner * .93, .17), (.2, .2))]
            P.push(move(pts), [[0, 1, 2], [0, 2, 3]], spoke_tint, 3)
        blob([u, radius, face], [.36, .36, .12], SILVER, GLOSS, None, 2, 8, move=move)
    else:
        loft([ring(inner * 1.02, -.13), ring(inner * .9, -.13), ring(inner * .9, .13), ring(inner * 1.02, .13)], spoke_tint, GLOSS, True, False, move)
        for k in range(spokes):
            t = k * 2 * pi / spokes + .3
            tube([(u, radius, v), (u + cos(t) * inner * .93, radius + sin(t) * inner * .93, v)], .09, spoke_tint, PLAIN, 4, False, move)
        blob([u, radius, v], [.3, .3, .42], '8d949a', GLOSS, None, 2, 8, move=move)


def curve(x, points):
    return np.interp(x, *zip(*points))


def car(x, z, angle, paint, style):
    suv, sedan = style == 'suv', style == 'sedan'
    length = 27.6 if suv or sedan else 24.6
    move = placer(x, z, angle, .69, (length / 26, 1, (11.3 if suv else 10.6) / 11))
    lift = .55 if suv else 0

    def flat(u, y, v, l, h, w, tint):
        P.push(move(P.cube * [l, h, w] + [u, y, v]), P.ct, tint, 3)
    # Lower body, from the rear bumper to the nose. Each station is a smooth half section, mirrored.
    stations = [-13, -12.75, -12.2, -11, -9.4, -7, -4, -1, 2, 4.6, 6.6, 8.6, 10.4, 11.7, 12.5, 12.9, 13.05]
    wide = [(-13, 4.85), (-12.75, 5.1), (-12.2, 5.3), (-11, 5.42), (-7, 5.5), (6.6, 5.5), (9.5, 5.46), (11, 5.36), (12, 5.15), (12.5, 4.95), (12.9, 4.6), (13.05, 4.35)]
    sill = [(-13, 2.4), (-12.4, 1.8), (-11, 1.55), (11, 1.5), (12.4, 1.75), (13.05, 2.3)]
    if sedan:
        deck = [(-13, 4.6), (-12.75, 5.3), (-12.2, 5.75), (-9.4, 6.05), (4.6, 6.1), (6.6, 6), (8.6, 5.85), (10.4, 5.65), (11.7, 5.4), (12.5, 5.1), (12.9, 4.75), (13.05, 4.4)]
    else:
        deck = [(-13, 4.8), (-12.75, 5.7), (-12.2, 6.1), (-9.4, 6.25), (4.6, 6.3), (6.6, 6.22), (8.6, 6.1), (10.4, 5.92), (11.7, 5.68), (12.5, 5.35), (12.9, 4.95), (13.05, 4.6)]

    def mirrored(u, half):
        return [(u, y, -v) for v, y in half] + [(u, y, v) for v, y in half[-2::-1]]
    body, skirt = [], []
    for u in stations:
        w, b, t = curve(u, wide), curve(u, sill), curve(u, deck) + lift
        s = t - .75
        body.append(mirrored(u, [(w * .97, b), (w, b + .5), (w * 1.012, b + (s - b) * .5), (w * 1.0, s - .3), (w * .975, s + .2), (w * .9, t - .12), (w * .72, t + .02), (w * .4, t + .1), (0, t + .14)]))
        skirt.append(mirrored(u * 1.014, [(w * 1.02, b - .1), (w * 1.045, b + .2), (w * 1.045, b + .8), (w * .98, b + .95), (0, b + .95)]))
    loft(body, paint, GLOSS, False, False, move)
    for ring in (body[0], body[-1]):                  # flat ends keep a crisp edge at the bumpers
        P.push(move(ring), [[0, i, i + 1] for i in range(1, len(ring) - 1)], paint, 3)
    loft(skirt, DARK, PLAIN, False, True, move)
    # Glasshouse: one curved dark-glass shell under a painted roof.
    base = 5.95 + lift
    if sedan:
        roof = [(-9.2, 6.1), (-8, 7.2), (-6.7, 8.2), (-5.2, 8.95), (-3, 9.35), (0, 9.4), (2, 9.1), (3.6, 8.3), (5.2, 7.2), (6.9, 6.1)]
        a0, a1 = -5.7, 2.2
    else:
        roof = [(-12.2, 6.2), (-11.8, 7.4), (-11.2, 8.6), (-10.2, 9.35), (-7.5, 9.85), (-4, 10), (-.5, 9.9), (1.8, 9.5), (3.4, 8.6), (5.1, 7.4), (6.9, 6.2)]
        a0, a1 = -10.7, 2.1
    top = lambda u: curve(u, roof) + lift

    def side(u, y):
        """Half width of the glass at a height: it leans inward."""
        ends = 1 - .1 * max(0, abs(u + 2.6) / 9.4 - .55) / .45
        return (5.0 - 1.05 * (y - base) / (3.9 + 0 * lift)) * ends
    shell, lid = [], []
    for u in [q[0] for q in roof]:
        t = top(u)
        rise = max(.12, t - base)
        shell.append(mirrored(u, [(side(u, base), base), (side(u, base + rise * .5), base + rise * .5), (side(u, t) + .05, t - min(.35, rise * .3)), (side(u, t) - .5, t), (0, t + .13)]))
    loft(shell, '27353d', GLASS, False, True, move)
    for u in np.r_[np.linspace(a0, a1, 7)]:
        t = top(u)
        lid.append(mirrored(u, [(side(u, t) + .13, t - .55), (side(u, t) + .1, t - .22), (side(u, t) - .42, t + .1), (0, t + .25)]))
    loft(lid, paint, GLOSS, False, False, move)
    for s in (-1, 1):
        def edge(u, y, out=.05):
            return (u, y, s * (side(u, y) + out))
        front = [q for q in np.linspace(6.7, a1, 5)]
        tube([edge(u, top(u) - .12, -.03) for u in front], .2, paint, GLOSS, 5, False, move)
        back = np.linspace(roof[0][0] + .25, a0, 4)
        tube([edge(u, top(u) - .15, -.06) for u in back], .3, paint, GLOSS, 5, False, move)
        tube([edge(-2.3, base), edge(-2.3, top(-2.3) - .5)], .17, DARK, PLAIN, 4, False, move)
        if not sedan:
            tube([edge(-8.4, base), edge(-8.9, top(-8.9) - .5)], .24, paint if suv else DARK, PLAIN, 4, False, move)
        # Door gaps, handles and a waist strip.
        for u in (4.4, -2, -7.2):
            w = curve(u, wide)
            tube([(u, 2.5, s * w * 1.012), (u, 4, s * (w * 1.014 + .01)), (u, 5.4 + lift, s * (w * .985 + .01))], .035, '17191c', PLAIN, 3, False, move)
        for u in (-1, -6.2):
            blob([u, 5 + lift, s * 5.47], [.62, .12, .14], SILVER if suv else paint, GLOSS, None, 2, 6, move=move)
        tube([edge(6.4, base + .08, .03), edge(0, base + .05, .03), edge(roof[0][0] + .6, base + .08, .03)], .06, '14171a', PLAIN, 4, False, move)
        blob([5.1, 6.75 + lift, s * 5.75], [.4, .46, .62], paint, GLOSS, None, 3, 7, move=move)
        # Lamps wrap round the corners.
        blob([12.35, 4.66 + lift * .8, s * 3.95], [.84, .4, 1.05], '4b565d', GLOSS, None, 3, 10, move=move)
        blob([12.6, 4.66 + lift * .8, s * 3.65], [.7, .25, .44], 'eef2ee', GLOSS, None, 3, 8, move=move)
        blob([12.75, 2.7, s * 3.3], [.25, .3, .45], 'd8dcd6', GLOSS, None, 2, 7, move=move)
        blob([-12.35, (5.2 if sedan else 5.6) + lift * .8, s * 4.35], [.5, .52 if sedan else 1.05, .72], 'a3201c', GLOSS, None, 3, 7, move=move)
        for u in (-8.15, 8.15):
            # Dark arch over each wheel.
            t = np.linspace(-.12 * pi, 1.12 * pi, 13)
            w = curve(u, wide)
            arch = [(u + 2.72 * cos(q), 2.3 + 2.62 * sin(q), s * (w * 1.024 + .03)) for q in t]
            P.push(move(np.vstack([arch, [(u, 1.8, s * (w * 1.024 + .03))]])), [[i, i + 1, 13] for i in range(12)], '141619', 3)
            wheel(move, u, s * 5.05, 2.28, 1.36, 18, 5, s)
        if suv:
            tube([(-9, 10 + lift, s * 3.95), (-8.4, 10.55 + lift, s * 3.9), (.2, 10.5 + lift, s * 3.85), (.8, 9.9 + lift, s * 3.85)], .13, 'a9afb3', GLOSS, 5, True, move)
    # Grille, lower intake, blank plates and rear glass wiper area.
    blob([12.9, 4.05 + lift * .7, 0], [.36, .48, 2.75], '15181b', GLOSS, None, 3, 10, move=move)
    for k in (-1, 0, 1):
        tube([(13.15, 4.05 + lift * .7 + k * .25, -2.05), (13.26, 4.05 + lift * .7 + k * .25, 0), (13.15, 4.05 + lift * .7 + k * .25, 2.05)], .05, 'a4abaf', GLOSS, 4, False, move)
    blob([13.1, 2.5, 0], [.28, .34, 2.9], '15181b', PLAIN, None, 2, 8, move=move)
    flat(13.42, 2.95, 0, .12, .72, 2.3, 'c9c6bb')
    flat(-13.05, 3.7 if not sedan else 3.4, 0, .12, .72, 2.3, 'c9c6bb')
    flat(0, .03, 0, 25, .02, 10.6, '5c6160')
    flat(0, 1.6, 0, 22, .7, 9.4, '16181a')
    return (x, z, length, (11.3 if suv else 10.6) + .48, angle)


def oval(move, stations, tint, surface=GLOSS, n=10):
    """Smooth body from (forward, height, half height, half width) stations."""
    a = np.arange(n) * 2 * pi / n
    loft([np.column_stack([np.full(n, u), y + np.sin(a) * h, np.cos(a) * w]) for u, y, h, w in stations], tint, surface, True, True, move)


def guard(move, u, r, a0, a1, half, tint, surface=GLOSS):
    """Curved mudguard strip over a wheel."""
    rings = []
    for t in np.linspace(a0, a1, 7):
        d = np.array([cos(t), sin(t)])
        rings.append([(u + d[0] * q, 1.87 + d[1] * q, v) for q, v in ((r, -half), (r + .14, -half * .5), (r + .16, half * .5), (r, half))])
    loft(rings, tint, surface, False, False, move)


def two_wheeler(x, z, angle, paint, scooter, helmet):
    move = placer(x, z, angle, .67)
    pipe = lambda path, r, tint, surface=PLAIN, n=5: tube(path, r, tint, surface, n, True, move)
    r = 1.55 if scooter else 1.87
    for u in (-4, 4):
        wheel(move, u, 0, r, .78, 14, 5, 0, SILVER if scooter else '3a3f45')
    for s in (-1, 1):
        pipe([(4, r, s * .56), (3.35, 3.8, s * .56), (2.55, 6.2, s * .5)], [.17, .17, .13], SILVER, GLOSS)
        pipe([(2.5, 6.45, s * .3), (2.35, 6.85, s * 1.3), (1.75, 6.75, s * 2.2)], .1, '2a2d31')
        pipe([(1.9, 6.78, s * 1.7), (1.55, 6.72, s * 2.4)], .17, '17191b')
        pipe([(2.3, 6.9, s * 1.5), (2.5, 7.9, s * 1.95)], .05, '2a2d31', n=4)
        blob([2.45, 8.05, s * 2.05], [.1, .34, .48], '56646d', GLOSS, None, 3, 8, move=move)
        pipe([(-4, r, s * .62), (-3, 4.1, s * .62)], .16, '9b2a26' if not scooter else '555b60')
    if scooter:
        oval(move, [(-5.7, 4.3, .2, .3), (-5.1, 4.2, .6, .85), (-3.6, 3.7, 1.05, 1.2), (-1.8, 3.3, 1.2, 1.12), (-.7, 2.8, .9, .7)], paint)
        blob([.7, 1.75, 0], [1.9, .2, 1.05], '25282c', PLAIN, None, 2, 8, move=move)
        oval(move, [(1.5, 1.7, .25, .5), (1.95, 2.4, .8, 1.12), (2.5, 3.8, 1, 1.25), (2.95, 5.2, .8, .85), (2.9, 6, .3, .4)], paint)
        guard(move, 4, 1.7, .25, 2.5, .62, paint)
        oval(move, [(1.85, 6.5, .2, .4), (2.4, 6.55, .52, .95), (3.1, 6.35, .5, .75), (3.4, 6.2, .2, .35)], paint)
        blob([3.25, 6.25, 0], [.3, .34, .5], 'e4e8e2', GLOSS, None, 3, 8, move=move)
        pipe([(-4.9, 1.6, .95), (-2.4, 1.5, .95)], [.36, .26], '6e7479', GLOSS, 7)
    else:
        # Frame, engine with fins, exhaust, chain guard and side stand.
        pipe([(2.6, 5.7, 0), (1.9, 3, 0), (1, 1.75, 0), (-1.2, 1.7, 0), (-1.9, 3.8, 0)], .15, DARK)
        pipe([(2.4, 5.4, 0), (-1.6, 4.3, 0), (-5, 4.8, 0)], .15, DARK)
        for s in (-1, 1):
            pipe([(-1.3, 2, s * .5), (-4, r, s * .55)], .15, DARK)
        blob([-.35, 2.3, 0], [1.35, .8, .95], '7b8287', GLOSS, None, 3, 9, move=move)
        for k in range(5):
            q = move(P.cube * [1.35, .1, 1.35] + [.75, 2.85 + k * .24, 0])
            P.push(q, P.ct, '4d5358', 3)
        P.push(move(P.cube * [1.0, 1.4, 1.0] + [.75, 3.3, 0]), P.ct, '3a3f44', 3)
        pipe([(1.35, 3.2, .3), (1.9, 2.2, .7), (.6, 1.3, .95), (-1.8, 1.45, 1.05)], .16, 'a5abae', GLOSS)
        pipe([(-1.7, 1.45, 1.08), (-2.3, 1.55, 1.1), (-5, 2.35, 1.15)], [.2, .36, .33], '3f4448', GLOSS, 8)
        pipe([(-.9, 1.6, -.6), (-1.4, .05, -1.15)], .08, DARK, n=4)
        # Tank, side panels, seat and tail.
        oval(move, [(-.75, 4.55, .25, .5), (-.3, 4.8, .62, .8), (.6, 5.1, .85, 1.08), (1.6, 5.2, .82, 1.02), (2.35, 5.15, .5, .6), (2.6, 5.1, .15, .25)], paint)
        blob([.6, 5.96, 0], [.32, .07, .32], SILVER, GLOSS, None, 2, 8, move=move)
        oval(move, [(-2.7, 3.7, .2, .5), (-1.8, 3.65, .6, .82), (-.8, 3.6, .45, .75)], paint)
        oval(move, [(-5.75, 5.05, .12, .2), (-5, 4.85, .36, .62), (-3.8, 4.55, .42, .78), (-2.6, 4.35, .3, .7)], paint)
        guard(move, 4, 2.06, .3, 2.5, .48, paint)
        guard(move, -4, 2.1, .9, 3.0, .5, DARK, PLAIN)
        blob([3.05, 6.05, 0], [.5, .56, .56], '2c3034', GLOSS, None, 3, 9, move=move)
        blob([3.35, 6.05, 0], [.26, .48, .48], 'e4e8e2', GLOSS, None, 3, 9, move=move)
        for s in (-.35, .35):
            blob([2.55, 6.72, s], [.16, .26, .3], '14171a', GLOSS, None, 3, 8, move=move)
    oval(move, [(-5.2, 5.25, .16, .45), (-4.4, 5.2, .32, .8), (-3, 5, .34, .86), (-1.6, 4.72, .32, .78), (-.6, 4.7, .16, .4)], '1c1e21', PLAIN)
    pipe([(-3.4, 5.1, .85), (-5.2, 5.75, .8), (-5.6, 5.8, 0), (-5.2, 5.75, -.8), (-3.4, 5.1, -.85)], .09, '6a7075', GLOSS)
    blob([-5.75, 4.75, 0], [.2, .25, .5], 'b3231f', GLOSS, None, 2, 8, move=move)
    P.push(move(P.cube * [.1, .72, 1.15] + [-5.75, 3.75, 0]), P.ct, '9c2731', 3)          # blank plate
    for u in (-5.3, 3.3):
        for s in (-1, 1):
            blob([u, 4.9 if u < 0 else 5.6, s * .95], [.2, .14, .24], 'd9791f', GLOSS, None, 2, 6, move=move)
    if helmet:
        blob([-3.3, 6.05, 0], [.98, .92, .88], helmet, GLOSS, None, 5, 11, move=move)
        blob([-2.62, 6.05, 0], [.42, .36, .72], '1b2227', GLOSS, None, 3, 9, move=move)
    P.push(move([(-5.9, -.002, -.9), (-5.9, -.002, .9), (5.9, -.002, .9), (5.9, -.002, -.9)]), [[0, 1, 2], [0, 2, 3]], '666964', 3)
