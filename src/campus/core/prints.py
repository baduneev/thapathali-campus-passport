"""Pictures laid on modelled shapes: the two statues and four wall tiles.

Each picture is projected flat along the direction it was filmed from. Other sides keep plain colours.
assets/textures/prints.jpg is the finished sheet. ITEMS says where each picture sits on it.
"""
import json
import numpy as np
from campus.core import primitives as P
from campus.paths import MODEL, TEXTURES

SHEET = TEXTURES / 'prints.jpg'
CODE = 16                                        # surface codes from here on are pictures
# name: place in the 1024 sheet (x, y, w, h)
ITEMS = {
    'saraswati': (0, 0, 600, 829),
    'shiva': (606, 0, 418, 599),
    'ganesh_tile': (606, 605, 206, 309),
    'temple_ganesh': (818, 605, 206, 326),
    'temple_lakshmi': (0, 835, 128, 188),
    'temple_saraswati': (134, 835, 124, 188),
}
placed = {}; spans = []


def lay(name, origin, across, down, size, points, faces, tint, weight=None):
    """Draw a shape under a picture. origin is the picture's top left in the plan, across and down its full edges."""
    o, a, d = (np.asarray(q, float) for q in (origin, across, down))
    if not SHEET.exists(): return P.curved(points, faces, tint, 0)
    x, y, w, h = ITEMS[name]
    code = list(ITEMS).index(name)
    placed[name] = dict(o=(o - a * x / w - d * y / h).tolist(), u=(a / (a @ a) * w / 1024).tolist(), v=(d / (d @ d) * h / 1024).tolist())
    weight = np.full(len(points), 255) if weight is None else np.asarray(weight)
    spans.append((P.count, weight.astype('u1')))
    P.curved(points, faces, tint, CODE + code)


def tile(name, corner, across, down, tint='e6e0d2'):
    """A flat picture on a wall."""
    c, a, d = (np.asarray(q, float) for q in (corner, across, down))
    lay(name, c, a, d, None, [c, c + a, c + a + d, c + d], [[0, 2, 1], [0, 3, 2]], tint)


def save():
    (MODEL / 'prints.json').write_text(json.dumps([placed.get(n) for n in ITEMS] if len(placed) == len(ITEMS) else []))
    return np.array([(s, len(w)) for s, w in spans], '<i4').reshape(-1, 2), np.concatenate([w for _, w in spans] or [np.zeros(0, 'u1')])
