"""Turn short inscriptions into flat meshes, so signs need no font files at run time."""
from functools import lru_cache
from pathlib import Path

import cv2
import mapbox_earcut
import numpy as np
from PIL import Image, ImageDraw, ImageFont, features


# The first font found is used. The published game was built on Windows, so other systems give slightly different letters.
FOLDERS = [Path(p).expanduser() for p in ('C:/Windows/Fonts', '/System/Library/Fonts', '/Library/Fonts', '/usr/share/fonts', '~/.local/share/fonts')]
FONTS = {
    'serif': [('timesbd.ttf', 0), ('Times New Roman Bold.ttf', 0), ('LiberationSerif-Bold.ttf', 0), ('DejaVuSerif-Bold.ttf', 0)],
    'sans': [('arialbd.ttf', 0), ('Arial Bold.ttf', 0), ('LiberationSans-Bold.ttf', 0), ('DejaVuSans-Bold.ttf', 0)],
    'nepali': [('Nirmala.ttc', 1), ('NirmalaB.ttf', 0), ('Kohinoor.ttc', 0), ('NotoSansDevanagari-Bold.ttf', 0), ('Lohit-Devanagari.ttf', 0)],
}


@lru_cache(None)
def find(font):
    for name, index in FONTS[font]:
        for folder in FOLDERS:
            if folder.is_dir():
                for path in sorted(folder.rglob(name)):
                    return str(path), index
    raise RuntimeError(f"No {font} font found. Install one of: {', '.join(n for n, _ in FONTS[font])}")


@lru_cache(maxsize=20)
def _outline(text, font):
    """Shape whole lines before tracing so conjuncts and vowel marks stay together."""
    filename, index = find(font)
    if font == 'nepali' and not features.check('raqm'):
        raise RuntimeError('Nepali lettering needs Pillow with RAQM. On Linux install libfribidi0')
    face = ImageFont.truetype(filename, 112, index=index)
    x0, y0, x1, y1 = face.getbbox(text)
    img = Image.new('L', (x1 - x0 + 8, y1 - y0 + 8))
    ImageDraw.Draw(img).text((4 - x0, 4 - y0), text, fill=255, font=face)
    mask = cv2.threshold(np.asarray(img), 127, 255, cv2.THRESH_BINARY)[1]
    contours, tree = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if tree is None:
        raise ValueError('Empty gate inscription')
    # Each outer contour forms one polygon. Its immediate children are holes such
    # as the counters of B. Islands inside holes are separate outer contours.
    rings = [cv2.approxPolyDP(c, 1.35, True).reshape(-1, 2) for c in contours]
    vertices, triangles, offset = [], [], 0
    for outer, (_, _, child, parent) in enumerate(tree[0]):
        if parent >= 0 or len(rings[outer]) < 3:
            continue
        parts = [rings[outer]]
        while child >= 0:
            if len(rings[child]) >= 3:
                parts.append(rings[child])
            child = tree[0, child, 0]
        xy = np.vstack(parts).astype(np.float64)
        xy[:, 1] *= -1
        ends = np.cumsum([len(r) for r in parts], dtype=np.uint32)
        ids = mapbox_earcut.triangulate_float64(xy, ends).reshape(-1, 3)
        vertices.append(xy)
        triangles.append(ids.astype(np.int32) + offset)
        offset += len(xy)
    v = np.vstack(vertices)
    return (v - v.min(axis=0)) / np.ptp(v, axis=0) - .5, np.vstack(triangles)


def text_mesh(text, cx, cy, width, height, font='serif'):
    """Return XY vertices (+Y up) and CCW faces fitted to a centred rectangle."""
    vertices, faces = _outline(text, font)
    return vertices * [width, height] + [cx, cy], faces.copy()
