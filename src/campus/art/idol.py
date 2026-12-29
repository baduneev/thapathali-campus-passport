"""The Saraswati statue, sculpted on the outline of one video frame.

x and y are pixels of that frame, so shape and colour line up. Depth is estimated, because only the front was filmed.
The frame itself is not published. The finished mesh, with its colours, is in assets/textures/saraswati_mesh.npz.
"""
import numpy as np
from campus.paths import TEXTURES

FOOT, CENTRE, TALL = 281, 104, 271


def model():
    """Points in frame pixels, triangles, 8-bit colours, and how far each point may show the picture."""
    with np.load(TEXTURES / 'saraswati_mesh.npz') as d:
        return d['points'], d['faces'], d['colors'], d['show']
