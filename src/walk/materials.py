"""Give every model vertex a surface material and a wall direction for the realistic look.

Materials are read from the model's own groups and colours, so the geometry stays untouched.
"""
import colorsys
import numpy as np

PLAIN, PLASTER, BRICK, ASPHALT, CONCRETE, GRASS, FOLIAGE, GLASS, ROOF, GLOSS, CARD, STONE, SLATE, BARK, PETAL = range(15)
WATER = 255          # 15 is vehicle glass, and the wall pictures count up from 16
BRICKS = {'b0563f', 'b25b43', 'a75241', '96402f', '9c4c39', 'a84c39', '9a4034', 'a4603f', 'b8674c', 'cc8064', '7c4430'}
ROADS = {'777f7c', '848781', '9c9f99', '6f7673'}
METAL_ROOFS = {'c3c8bc', 'e4e3d5', '87949c', '8a8781', '6f8fa8', '4d86bb', '6f9cc4', '7896ad'}
SLABS = {'8b8980', 'b7b6b0', 'b4b5b3', 'bcb9ae', 'b1b2ac', 'c1bfb8'}          # garden terrace and straight path
YARD = {'c7c1b6', 'ccc7bf', 'd8d0c3', 'd0cabe', 'bdb8ae', 'a59e92'}                  # paving by the study shelter
DRAINS = {('Road edges and drains', '4b5a55'), ('Workshop lawn and roadside drain', '4b5a55')}      # group and colour of the water
GREEN = ('Schematic planting', 'Workshop · shaded seating', 'Bike parking · steel canopy')
PAINTED = ('Wall paintings', 'Boundary wall', 'Entry arch', 'Guard post', 'Wash basin', 'Saraswati', 'Study shelter',
           'Workshop entrance', 'Generator shelter', 'Street edge', 'Library back stairs', 'Covered table tennis')


def assign(vertices, faces, colors, kind, groups, smooth=()):
    v = vertices.astype(float) * 665
    n = np.cross(v[faces[:, 1]] - v[faces[:, 0]], v[faces[:, 2]] - v[faces[:, 0]])
    area = np.linalg.norm(n, axis=1) + 1e-12
    # Wall direction, repeated every quarter turn, averaged over the faces that share a vertex.
    flat = np.hypot(n[:, 0], n[:, 2])
    turn = np.exp(4j * np.arctan2(n[:, 2], n[:, 0])) * np.where(flat > .02 * area, flat, 0)
    total, level, weight = np.zeros(len(v), complex), np.zeros(len(v)), np.zeros(len(v))
    for i in range(3):
        np.add.at(total, faces[:, i], turn)
        np.add.at(level, faces[:, i], abs(n[:, 1]))
        np.add.at(weight, faces[:, i], area)
    level /= np.maximum(weight, 1e-12)
    angle = np.round((np.angle(total) / 4 % (np.pi / 2)) / (np.pi / 2) * 256).astype(int) % 256

    out = np.zeros(len(v), 'uint8')
    for name, start, count, _ in groups:
        if kind[start] == 2:
            continue
        s = slice(start, start + count)
        codes = colors[s, 0].astype(int) << 16 | colors[s, 1].astype(int) << 8 | colors[s, 2]
        building = name[:1].isdigit()
        for code in np.unique(codes):
            pick = codes == code
            hexa = f'{code:06x}'
            h, sat, val = colorsys.rgb_to_hsv(*(int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)))
            h *= 360
            lie = level[s][pick]
            m = np.zeros(pick.sum(), 'uint8')
            red = (h < 24 or h > 350) and sat > .4
            leafy = 58 <= h <= (172 if name in GREEN[:1] else 135) and sat > .2 and .2 < val < .8
            if name.startswith(('Car parking', 'Bike parking · parked')) and hexa not in ('8c9980', '777f7c'):
                m[:] = GLASS if 165 <= h <= 218 and .15 < val < .5 else GLOSS if val > .3 else PLAIN
            elif hexa in ROADS:
                m[:] = ASPHALT
            elif hexa in BRICKS and (name[:2] in ('13', '14', '16') or name.startswith('Brick pavilion')):
                m[:] = BRICK
            elif leafy and not building:
                m[:] = np.where((lie > .6) | name.startswith('Lawn sign'), GRASS, FOLIAGE)
            elif building:
                glass = 165 <= h <= 218 and sat > .18 and .17 < val < .5
                m[:] = PLASTER if val > .3 else PLAIN
                if glass:
                    m[lie < .5] = GLASS
                if (red and val > .55) or hexa in METAL_ROOFS:
                    m[lie > .82] = ROOF
                elif sat < .3 and not glass:
                    m[lie > .7] = CONCRETE
            elif name.startswith(PAINTED) and val > .72 and sat < .42:
                m[:] = np.where(lie > .7, CONCRETE, PLASTER)
            elif sat < .26 and .38 < val < .9:
                m[:] = CONCRETE
            if name.startswith('Boundary wall') and (hexa == '6f6a60' or (code >> 16) - (code >> 8 & 255) == 8 and (code >> 8 & 255) - (code & 255) == 14):
                m[lie < .5] = STONE
            if name.startswith('Lawn sign') and hexa == '8c8579':
                m[lie < .5] = STONE
            if name.startswith('Gate garden') and hexa in SLABS or name.startswith(('Study shelter', '7 Canteen')) and hexa in YARD:
                m[lie > (.7 if name.startswith('Gate') else -1)] = SLATE      # small slabs share corners with their edges
            if (name, hexa) in DRAINS:
                m[:] = WATER
            out[np.arange(start, start + count)[pick]] = m
    # Rounded shapes carry a shared normal per vertex, packed into two bytes. Zero means flat.
    normal = np.zeros((len(v), 3))
    for i in range(3):
        np.add.at(normal, faces[:, i], n)
    normal /= np.abs(normal).sum(1)[:, None] + 1e-12
    x, y, z = normal.T
    fold = lambda a, b: (1 - abs(b)) * np.where(a < 0, -1, 1)
    packed = np.column_stack([np.where(y < 0, fold(x, z), x), np.where(y < 0, fold(z, x), z)])
    packed = (np.round((packed * .5 + .5) * 254) + 1).astype('uint8')
    round_ = np.zeros((len(v), 2), 'uint8')
    for start, count, code in smooth:
        s = slice(start, start + count)
        round_[s], angle[s] = packed[s], 0
        if code >= 0:
            out[s] = code
    # Preserve the original glazing shader for vehicles, even on smoothly shaded parts.
    for name, start, count, _ in groups:
        if name.startswith(('Car parking', 'Bike parking')):
            part = out[start:start+count]
            part[part == GLASS] = 15
    # A connected pane gets one room-light choice. Store the seed instead of
    # a rounded normal, since the glass shader uses flat facade normals.
    pane = np.flatnonzero(out == GLASS)
    tri = faces[(out[faces] == GLASS).all(axis=1)]
    if len(pane):
        ids = np.searchsorted(pane, tri)
        label = np.arange(len(pane))
        while len(ids):
            old = label.copy()
            np.minimum.at(label, ids, old[ids].min(axis=1)[:,None])
            label = label[label]
            if np.array_equal(old,label):
                break
        pos = v[pane[label]]
        seed = np.sin(pos @ np.array([.75,1.28,.98])) * 3257.19
        round_[pane,0] = ((seed % 1) * 255).astype('uint8')
        round_[pane,1] = 0
    return np.column_stack([out, angle.astype('uint8'), round_])


def leaves(vertices, faces, colors, surface, every=5.5, limit=26000):
    """Small leaf clusters on the outside of trees and shrubs, for the realistic look only.

    They soften the outline of the simplified crowns. They are decoration, not recorded foliage.
    """
    rng = np.random.default_rng(6)
    v = vertices.astype(float) * 665
    f = faces[(surface[faces, 0] == FOLIAGE).all(axis=1)]
    a, b, c = (v[f[:, i]] for i in range(3))
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2
    f, a, b, c, n, area = (q[area > .02] for q in (f, a, b, c, n, area))
    n /= np.linalg.norm(n, axis=1)[:, None]
    total = min(limit, int(area.sum() / every))
    pick = np.sort(rng.choice(len(f), total, p=area / area.sum()))
    r, s = np.sqrt(rng.random(total)), rng.random(total)
    at = a[pick] * (1 - r)[:, None] + b[pick] * (r * (1 - s))[:, None] + c[pick] * (r * s)[:, None]
    # Small shrubs get small clusters, large crowns larger ones.
    size = np.clip(np.sqrt(area[pick]) * .5, .8, 3.4) * rng.uniform(.75, 1.25, total)
    way = n[pick] * .55 + rng.normal(0, .55, (total, 3))
    way /= np.linalg.norm(way, axis=1)[:, None]
    u = np.cross(way, rng.normal(0, 1, (total, 3)))
    u /= np.linalg.norm(u, axis=1)[:, None]
    w = np.cross(way, u)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    points = np.stack([at + (u * i + w * j) * size[:, None] for i, j in corners], 1).reshape(-1, 3) / 665
    tint = np.clip(colors[f[pick, 0], :3] * rng.uniform(.8, 1.2, (total, 1)), 0, 255).astype('uint8')
    spin = rng.integers(0, 256, total)
    info = np.stack([np.column_stack([np.full(total, CARD), spin, np.full(total, 255 * (i > 0)), np.full(total, 255 * (j > 0))])
                     for i, j in corners], 1).reshape(-1, 4).astype('uint8')
    first = len(vertices) + np.arange(total)[:, None] * 4
    index = np.concatenate([first + [0, 1, 2], first + [0, 2, 3]], 1).reshape(-1, 3)
    return points.astype('<f4'), np.repeat(tint, 4, 0), index.astype('<u4'), info
