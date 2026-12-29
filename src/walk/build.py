"""Join the model, walking data and page into one offline file, build/walk/index.html."""
import base64, gzip, json
from pathlib import Path
import numpy as np

from campus.paths import MODEL, ROOT, TEXTURES, WALK
from walk import materials

HERE = Path(__file__).parent
DEST = WALK / 'index.html'


def text(value):
    """JSON that cannot close the surrounding script element."""
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')


def main():
    world = json.loads((WALK / 'world.json').read_text(encoding='utf-8'))
    with np.load(MODEL / 'display.npz', allow_pickle=False) as d:
        assert np.isfinite(d['vertices']).all() and d['faces'].max() < len(d['vertices'])
        surface = materials.assign(*(d[k] for k in ('vertices', 'faces', 'colors', 'kind')), json.loads((MODEL / 'groups.json').read_text()), d['smooth'])
        for (start, n), w in zip(d['print_at'], np.split(d['print_weight'], np.cumsum(d['print_at'][:, 1])[:-1])):
            surface[start:start + n, 1] = w            # how much of the picture each point shows
        points, tint, index, info = materials.leaves(d['vertices'], d['faces'], d['colors'], surface)
        data = dict(vertices=np.vstack([d['vertices'], points]), colors=np.vstack([d['colors'], tint]), faces=np.vstack([d['faces'], index]),
                    kind=np.concatenate([d['kind'], np.full(len(points), 3)]),
                    surface=np.vstack([surface, info]))
        pack = {k: base64.b64encode(gzip.compress(np.ascontiguousarray(data[k], t).tobytes(), 9, mtime=0)).decode()
                for k, t in dict(vertices='<f4', colors='u1', faces='<u4', kind='u1', surface='u1').items()}
        pack['leaves'] = [d['faces'].size, index.size]
        pack['normalIndices'] = int(d['faces'].size)
    # Buildings are stored together, so their ground shadows need a single draw call.
    groups, cursor, spans = json.loads((MODEL / 'groups.json').read_text()), 0, []
    names = {(g[1], g[2]) for g in [(None, *b) for b in world['buildings']]}
    for name, start, n, faces in groups:
        if name == 'Entry arch · approximate':
            pack['gateShadow'] = [cursor * 3, faces * 3]
        if (start, n) in names:
            spans.append((cursor * 3, faces * 3))
        cursor += faces
    assert all(a + n == b for (a, n), (b, _) in zip(spans, spans[1:]))
    pack['cast'] = [spans[0][0], sum(n for _, n in spans)]
    # Surface patches. Without them the page uses generated textures.
    if (TEXTURES / 'textures.json').exists():
        patches = json.loads((TEXTURES / 'textures.json').read_text())['patches']
        pack['photos'] = [dict(units=p['units'], mean=p['mean'], jpeg=base64.b64encode((TEXTURES / f'{k}.jpg').read_bytes()).decode()) for k, p in patches.items()]
    sheet, spots = TEXTURES / 'prints.jpg', json.loads((MODEL / 'prints.json').read_text())
    if spots:
        assert len(pack['photos']) == 7, 'the pictures need the photo patches'
        pack['photos'].append(dict(units=[1, 1], mean=[1, 1, 1], spots=spots, jpeg=base64.b64encode(sheet.read_bytes()).decode()))
    world.pop('buildings')
    page = (HERE / 'walk.html').read_text(encoding='utf-8')
    for key, value in dict(__CORE__=(HERE / 'core.js').read_text(encoding='utf-8'), __LOOK__=(HERE / 'look.js').read_text(encoding='utf-8'), __WORLD__=text(world), __GEOMETRY__=text(pack)).items():
        assert page.count(key) == 1, key
        page = page.replace(key, value)
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(page, encoding='utf-8')
    print(f'{DEST.relative_to(ROOT)} · {DEST.stat().st_size:,} bytes')


if __name__ == '__main__':
    main()
