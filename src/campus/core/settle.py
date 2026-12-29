"""Part surfaces of different colours that share one plane, which would otherwise flicker as the viewer moves.

The later shape wins, as it was drawn on top. It moves out by a hair, far below any modelled detail.
"""
import numpy as np

HAIR, SAME = .006, .003


def overlap(a, b, axis):
    """Do two coplanar triangles share an area? Separating-axis test on n pairs, shape (n, 3, 2) after dropping one axis."""
    keep = np.array([[1, 2], [0, 2], [0, 1]])[axis]
    a, b = (np.take_along_axis(t, keep[:, None, :], 2) for t in (a, b))
    hit = np.ones(len(a), bool)
    for t in (a, b):
        for i in range(3):
            e = t[:, (i + 1) % 3] - t[:, i]
            m = np.column_stack([-e[:, 1], e[:, 0]]) / (np.linalg.norm(e, axis=1)[:, None] + 1e-12)
            p, q = np.einsum('nij,nj->ni', a, m), np.einsum('nij,nj->ni', b, m)
            hit &= (p.max(1) > q.min(1) + .02) & (q.max(1) > p.min(1) + .02)
    return hit


def separate(v, faces, colors, owner):
    """Settle in rounds, because a moved side can land on a neighbour that sat just above it."""
    for _ in range(4):
        v, moved = settle(v, faces, colors, owner)
        if not moved:
            break
    return v


def settle(v, faces, colors, owner):
    """Return moved vertices. owner numbers each face's shape in drawing order."""
    v = v.astype('f8')
    t = v[faces]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    size = np.linalg.norm(n, axis=1)
    under = (n[:, 1] < -.9 * size) & (t[:, :, 1].max(1) < 3.3)
    use = np.flatnonzero((size > .04) & ~under)
    t, n, own, tint = t[use], n[use] / size[use, None], owner[use], colors[faces[use, 0]].astype(int)
    away = np.einsum('ij,ij->i', n, t[:, 0] - [760, 0, 520])
    low, high = t.min(1) - SAME, t.max(1) + SAME
    found = []
    for shift in (0, .5):                       # two roundings, so no pair falls between cells
        key = np.floor(n * 50 + shift).astype(int)
        order = np.lexsort((away, *key.T))
        k, d = key[order], away[order]
        cuts = np.flatnonzero((k[1:] != k[:-1]).any(1) | (np.diff(d) > .05)) + 1
        for g in np.split(order, cuts):
            if len(g) < 2 or (tint[g] == tint[g[0]]).all():
                continue
            wide = (high[g] - low[g]).max(0).argmax()
            g = g[np.argsort(low[g, wide])]
            stop = np.searchsorted(low[g, wide], high[g, wide])
            count = np.maximum(stop - np.arange(len(g)) - 1, 0)
            i = np.repeat(np.arange(len(g)), count)
            j = i + 1 + np.arange(len(i)) - np.repeat(np.cumsum(count) - count, count)
            a, b = g[i], g[j]
            ok = ((low[a] < high[b]) & (low[b] < high[a])).all(1) & (own[a] != own[b]) & (np.abs(tint[a] - tint[b]).max(1) > 2)
            found.append(np.column_stack([a[ok], b[ok]]))
    pair = np.unique(np.sort(np.vstack(found), 1), axis=0)
    a, b = pair.T
    big = np.where(size[use][a] > size[use][b], a, b)
    flat = np.ones(len(pair), bool)
    for s in (a, b):
        flat &= np.abs(np.einsum('nij,nj->ni', t[s] - t[big][:, :1], n[big])).max(1) < SAME
    flat &= np.einsum('ij,ij->i', n[a], n[b]) > .999
    a, b = a[flat], b[flat]
    hit = overlap(t[a], t[b], np.abs(n[a]).argmax(1))
    a, b = a[hit], b[hit]
    a, b = np.where(own[a] < own[b], a, b), np.where(own[a] < own[b], b, a)
    side = lambda f: (own[f], *np.rint(n[f] * 50).astype(int))
    level, lift = {}, {}
    for i in np.argsort(own[b], kind='stable'):
        up = side(b[i])
        level[up] = max(level.get(up, 0), level.get(side(a[i]), 0) + 1)
        lift.setdefault(up, set()).add(b[i])
    # Move every face of the winning side together, so the shape keeps its form.
    member = {}
    for f in np.flatnonzero(np.isin(own, [k[0] for k in level])):
        k = side(f)
        if k in level:
            member.setdefault(k, []).append(f)
    out = v.copy()
    for k, fs in member.items():
        # A thin sheet has one set of points for both sides. Move it one way only, or the two would cancel.
        back = (k[0], *(-q for q in k[1:]))
        if back in member and faces[use[fs[0]], 0] in faces[use[member[back]]] and (level[back], -member[back][0]) > (level[k], -fs[0]):
            continue
        ids = np.unique(faces[use[fs]])
        out[ids] += n[fs[0]] * HAIR * level[k]
    print('flicker: separated', len(a), 'overlaps on', len(member), 'sides, most', round(HAIR * max(level.values(), default=0), 3))
    return out, len(member)
