"""Turn the walk into the public game in dist/campus-passport."""
import gzip, hashlib, json, re, shutil
from pathlib import Path
import numpy as np

from campus.paths import GAME, MODEL, ROOT, TEXTURES, VISIBILITY, WALK
from walk import materials

HERE = Path(__file__).parent
PAGE = HERE.parent / 'walk'
STEP = 2 ** 20          # positions are stored as whole steps, about a thousandth of a plan unit


def planes(a):
    """Group equal bytes together, which compresses far better."""
    a = np.ascontiguousarray(a)
    return np.frombuffer(a.tobytes(), 'u1').reshape(-1, a.itemsize).T.tobytes()


def differences(a):
    return planes(np.diff(a.astype('<i4'), prepend=np.int32(0)).astype('<i4'))


def pieces(vertices, faces, codes, groups, buildings, cell=56, wide=90):
    """Sort triangles into small neighbourhoods, so the page can skip what is out of view. Returns the order and the pieces."""
    p = vertices[faces].astype(float) * 665 + [759, 0, 512]
    lo, hi = p.min(1), p.max(1)
    kind = np.where((codes[faces] == materials.CARD).any(1), 2, np.where((codes[faces] == materials.FOLIAGE).any(1), 1, 0))
    size = hi - lo
    kind[(kind == 0) & (size[:, [0, 2]].max(1) > wide) & (size[:, 1] < 2)] = -1       # flat ground hides nothing, so it goes last
    # The simple look casts shadows from the buildings and the entry arch, so each stays in one run.
    run = np.where(kind > 0, 2 + kind, 2)
    cursor, names = 0, {(b[0], b[1]) for b in buildings}
    for name, start, count, size in groups:
        if (start, count) in names or name == 'Entry arch · approximate':
            part = slice(cursor, cursor + size)
            run[part] = 0 if (start, count) in names else 1
        cursor += size
    mid = ((lo + hi) / 2 // cell).astype(int)
    key = np.column_stack([run, kind, np.where(kind < 0, 0, mid[:, 0]), np.where(kind < 0, 0, mid[:, 2])])
    order = np.lexsort(key.T[::-1])
    key = key[order]
    edges = np.flatnonzero(np.r_[True, (key[1:] != key[:-1]).any(1), True])
    out = []
    for a, z in zip(edges, edges[1:]):
        t = order[a:z]
        low, high = lo[t].min(0) - .5, hi[t].max(0) + .5          # leaves sway by less than this
        out.append([int(a) * 3, int(z - a) * 3, *np.round((low + high) / 2, 2).tolist(), *np.round((high - low) / 2 + .01, 2).tolist(), int(key[a, 1])])
    spans = [[int(np.flatnonzero(key[:, 0] == i)[0]) * 3, int((key[:, 0] == i).sum()) * 3] for i in (0, 1)]
    return order, out, spans


def public_world():
    world = json.loads((WALK / 'world.json').read_text(encoding='utf-8'))
    world.pop('buildings')
    world['places'] = [p for p in world['places'] if 'toilet' not in p['name']]
    for p in world['places']:
        p['note'] = 'Entrance only, the inside is not shown' if 'entrance' in p['name'] else ''
    for d in world['doors']:
        if 'toilet' in d['name']:
            d['name'] = 'B Block'
    return world


def geometry(save):
    groups = json.loads((MODEL / 'groups.json').read_text())
    world = json.loads((WALK / 'world.json').read_text(encoding='utf-8'))
    with np.load(MODEL / 'display.npz', allow_pickle=False) as d:
        v, f, c = d['vertices'], d['faces'], d['colors']
        s = materials.assign(v, f, c, d['kind'], groups, d['smooth'])
        for (start, count), w in zip(d['print_at'], np.split(d['print_weight'], np.cumsum(d['print_at'][:, 1])[:-1])):
            s[start:start + count, 1] = w
        points, tint, index, info = materials.leaves(v, f, c, s)
        vertices, faces = np.vstack([v, points]), np.vstack([f, index])
        assert faces.max() < len(vertices)
        colors, surface = np.vstack([c, tint]).astype('u1'), np.vstack([s, info]).astype('u1')
        order, parts, (cast, arch) = pieces(vertices, faces, surface[:, 0], groups, world['buildings'])
        faces = faces[order]
        # Store points in the order they are drawn, which the graphics chip reads faster.
        used, first = np.unique(faces, return_index=True)
        used = used[np.argsort(first)]
        renumber = np.zeros(len(vertices), 'i8')
        renumber[used] = np.arange(len(used))
        vertices, colors, surface, faces = vertices[used], colors[used], surface[used], renumber[faces]
        whole = np.round(vertices.astype(float) * STEP).astype('<i4')
        pack = {'files': {
            'vertices': save('vertices', b''.join(differences(whole[:, i]) for i in range(3))),
            'faces': save('faces', differences(faces.ravel())),
            'colors': save('colors', colors.tobytes()),
            'surface': save('surface', surface.tobytes())},
            'points': len(vertices), 'step': STEP, 'leaves': [int(f.size), int(index.size)], 'normalIndices': int(f.size),
            'cast': cast, 'gateShadow': arch, 'pieces': parts}
    return pack


def swap(page, old, new, times=1):
    assert page.count(old) == times, f'{page.count(old)} × {old[:70]}'
    return page.replace(old, new)


def cut(page, start, end, new=''):
    assert page.count(start) == 1, start
    a = page.index(start)
    return page[:a] + new + page[page.index(end, a):]


def two_shaders(look):
    """Add a copy of the shading without discard. The graphics chip can then skip hidden solid pixels early."""
    look = swap(look, 'const scene = build(`', 'const shading = [`')
    look = swap(look, 'haze)),1.);\n    }`);\n  gl.useProgram(scene.program);', """haze)),1.);\n    }`], scene = build(...shading), solid = build(shading[0], shading[1].replaceAll('discard;', ';'));
  for (const p of [solid, scene]) { gl.useProgram(p.program); ['tiles', 'shade', 'heights', 'pictures', 'pools'].forEach((k, i) => gl.uniform1i(p.at(k), i)); }
  gl.useProgram(scene.program);""")
    look = swap(look, 'for(const p of [back,scene]){', 'for(const p of [back,scene,solid]){')
    look = swap(look, "    ['fx','fy','fz'].forEach((k,i)=>gl.uniform4fv(scene.at(k),frame[i]));", "    for(const p of [solid,scene]){gl.useProgram(p.program);['fx','fy','fz'].forEach((k,i)=>gl.uniform4fv(p.at(k),frame[i]));}")
    look = swap(look, 'float direct=lit(m==10?spot+SUN*2.6:spot+n*.55),sunny=', 'float direct=dot(n,SUN)>0.||m==5||m==6||m==7||m==9||m==10||metal>0.?lit(m==10?spot+SUN*2.6:spot+n*.55):0.,sunny=')
    return swap(look, 'return {back, scene, real,', 'return {back, scene, solid, real,')


def main():
    shutil.rmtree(GAME / 'data', ignore_errors=True)
    (GAME / 'data').mkdir(parents=True, exist_ok=True)

    def save(name, raw, suffix='.gz'):
        if suffix == '.gz':
            raw = gzip.compress(raw, 9, mtime=0)
        path = GAME / 'data' / f'{name}.{hashlib.sha256(raw).hexdigest()[:10]}{suffix}'
        path.write_bytes(raw)
        return ['data/' + path.name, len(raw)]

    pack = geometry(save)
    patches = json.loads((TEXTURES / 'textures.json').read_text())['patches']
    pack['photos'] = [dict(units=p['units'], mean=p['mean'], file=save(k, (TEXTURES / f'{k}.jpg').read_bytes(), '.jpg')) for k, p in patches.items()]
    pack['photos'].append(dict(units=[1, 1], mean=[1, 1, 1], spots=json.loads((MODEL / 'prints.json').read_text()),
                               file=save('pictures', (TEXTURES / 'prints.jpg').read_bytes(), '.jpg')))
    # What can be seen from each square of ground, made by survey.js for exactly this model.
    key = hashlib.sha256((pack['files']['vertices'][0] + pack['files']['faces'][0] + json.dumps(pack['pieces'])).encode()).hexdigest()[:12]
    found = VISIBILITY / f'seen-{key}'
    if found.with_suffix('.json').exists():
        squares, rows = json.loads(found.with_suffix('.json').read_text()), found.with_suffix('.bin').read_bytes()
        wide = len(rows) // len(squares)
        # seen_check.js lists squares where the survey missed a narrow view. Everything is drawn there.
        skip = found.with_name(found.name + '.skip.json')
        skip = set(json.loads(skip.read_text())) if skip.exists() else set()
        kept = [i for i, k in enumerate(squares) if k not in skip]
        pack['squares'] = [squares[i] for i in kept]
        pack['files']['seen'] = save('seen', b''.join(rows[i * wide:(i + 1) * wide] for i in kept))
    else:
        print(f'No visibility survey for this model yet. Run: node tools/survey.js {key}, then build again.')
    text = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
    page = (PAGE / 'walk.html').read_text(encoding='utf-8')

    # Page
    page = swap(page, "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'", "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; worker-src 'self'")
    page = swap(page, '<title>Thapathali Campus · Walk</title>', (HERE / 'head.html').read_text(encoding='utf-8').strip())
    page = swap(page, '<canvas id="view"', '<body class="title">\n<canvas id="view"')
    page = swap(page, 'Approximate model · scale unverified</small>', 'Unofficial student model</small>')
    page = cut(page, '<div id="legend"', '<div id="stick"')
    page = swap(page, '  <button id="evidence" aria-pressed="false">Evidence</button>\n', '')
    page = swap(page, '<button id="places" class="go">Places</button>', '<button id="places">Places</button>\n  <button id="passport" class="go">Passport<span id="stamps">0/10</span></button>')
    page = swap(page, '<div id="fail"', (HERE / 'game.html').read_text(encoding='utf-8') + '<div id="fail"')

    # Behaviour
    page = swap(page, '__CORE__', (PAGE / 'core.js').read_text(encoding='utf-8'))
    # Share the exact procedural generator with the worker and its synchronous fallback.
    look = two_shaders((PAGE / 'look.js').read_text(encoding='utf-8'))
    a, b = look.index('  // Repeatable value noise'), look.index('  const tiles =')
    generator = 'function makeLayers(N) {\n' + look[a:b] + '  return layers;\n}\n'
    worker = generator + 'const layers=makeLayers(512); postMessage(layers,layers.map(a=>a.buffer));'
    worker_url = save('layers', worker.encode(), '.js')[0]
    look = generator + look[:a] + '  const layers = prepared || makeLayers(N);\n' + look[b:]
    look = swap(look, 'FAR, photos = [])', 'FAR, photos = [], prepared = null)')
    page = swap(page, "__LOOK__", look + '\n' + (HERE / 'game.js').read_text(encoding='utf-8'))
    page = swap(page, '  const packed = __GEOMETRY__;', """  const layerTask = new Promise(resolve => {
    let worker, timer;
    const finish = layers => { clearTimeout(timer); worker?.terminate(); resolve(layers); };
    try {
      worker = new Worker('""" + worker_url + """');
      worker.onmessage = event => finish(event.data);
      worker.onerror = e => { e.preventDefault(); finish(null); };
      timer = setTimeout(() => finish(null), 6000);
    } catch { finish(null); }
  });
  const packed = __GEOMETRY__;""")
    page = swap(page, 'NEAR, FAR, photos); photosUsed', 'NEAR, FAR, photos, await layerTask); photosUsed')
    # Stop blocking after each single shader compilation. Link checks still report compiler errors.
    page = swap(page, '      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));', '')
    page = swap(page, 'if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));',
                "if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program) + gl.getAttachedShaders(program).map(s=>gl.getShaderInfoLog(s)).join(' '));")
    page = swap(page, "const $ = id =>", "const dialogs = [...document.querySelectorAll('dialog')], dialogOpen = () => dialogs.some(d => d.open);\nconst $ = id =>")
    page = page.replace("$('sheet').open", 'dialogOpen()')
    page = cut(page, "$('evidence').onclick", '// ---- Camera moves')
    page = swap(page, "'light', 'evidence', 'sky'", "'light', 'sky'")
    page = swap(page, "'names', 'guide', 'legend'", "'names', 'guide'")
    page = swap(page, "  alive = false; $('fail').hidden = false;", "  alive = false; game.failed(); $('fail').hidden = false;")
    page = swap(page, "· M for places'", "· M for places · P for passport'")
    page = swap(page, "const known = {", "$('keys').textContent = touch ? 'Left pad walks, push further to run. Drag the scene to look.' : 'Walk with W A S D or the arrow keys. Drag to look, hold Shift to run, press Space to jump.';\nif (!query.has('at') && !benchmark && !resumed) $('welcome').showModal(); else document.body.classList.remove('title');\nconst known = {")
    page = swap(page, 'function setOverview(on) {', 'function setOverview(on, time = 1400) {')
    page = swap(page, 'standing(), 1400);', 'standing(), time);')
    page = swap(page, 'let shot = standing();', 'const WELCOME = innerWidth < 1000 ? {eye: [735, 420, 1150], yaw: 0, pitch: -.95} : {eye: [600, 250, 1120], yaw: .1, pitch: -.5};\nlet shot = standing();')
    page = swap(page, 'const goal = overview ? ABOVE : standing();', "const goal = document.body.classList.contains('title') ? WELCOME : overview ? ABOVE : standing();")
    page = swap(page, 'const packed = __GEOMETRY__;', 'const packed = ' + text(pack) + ';')
    page = cut(page, '  async function unpack(', '  function build(', (HERE / 'load.js').read_text(encoding='utf-8'))
    page = swap(page, "['kind', Uint8Array], ", '')
    page = swap(page, '[faces, vertices, colors, kinds, surface]', '[faces, vertices, colors, surface]')
    page = swap(page, ', [kinds, 1, gl.UNSIGNED_BYTE, false]]', ']')
    page = swap(page, "new Blob([Uint8Array.from(atob(p.jpeg), c => c.charCodeAt(0))], {type: 'image/jpeg'})", "new Blob([await get(p.file)], {type: 'image/jpeg'})")
    page = swap(page, "else if (!benchmark && !calm) { shot = {eye: [715, 520, 1330], yaw: 0, pitch: -.62}; fly(standing, 4200); }", "else if (resumed) { ({at, yaw, pitch} = resumed); high = world.eye + walker.floor(at); shot = standing(); lighting.value = resumed.light; }\n  else if (!benchmark) { overview = true; shot = WELCOME; }")
    # Phones often stop a page's graphics when another app is opened. Come back to the same spot instead of ending the game.
    page = swap(page, "benchmark = query.has('bench');", "benchmark = query.has('bench');\n" + (HERE / 'return.js').read_text(encoding='utf-8').rstrip())
    page = swap(page, "e.preventDefault(); fail('The graphics driver stopped the 3D view. Close other 3D tabs, then reload this page.');",
                "e.preventDefault(); if (!comeBack()) fail('The graphics driver stopped the 3D view. Close other 3D tabs, then reload this page.');")
    page = swap(page, '  if (!gl) throw', "  if (!window.DecompressionStream) throw Error('This browser is too old for the 3D walk. Update it, then try again. The map and place list still work.');\n  if (!gl) throw")
    page = swap(page, 'Left pad walks. Drag the scene to look around.', 'Left pad walks, push further to run. Drag the scene to look.')
    # Rehearse the first moving frames behind the loading screen. The graphics chip prepares them there, not after Start is pressed.
    a = page.rindex('  wake();\n}')
    page = page[:a] + """  if (!benchmark) {
    const from = shot, above = overview;
    for (const [seen, aloft] of [[standing(), false], [from, above]]) for (const share of [.72, 1]) { shot = seen; overview = aloft; quality = share; draw(); }
  }
  game.ready(query.has('at') || benchmark || resumed);
""" + page[a:]
    page = cut(page, '    const real = realistic && rich && !evidence, first', '    updateTap(real,ahead);', (HERE / 'draw.js').read_text(encoding='utf-8') + '''    if (!real) {
      gl.enable(gl.STENCIL_TEST); gl.enable(gl.BLEND); gl.depthMask(false); gl.uniform1i(scene.at('shadow'), 1);
      gl.drawElements(gl.TRIANGLES, castN, gl.UNSIGNED_INT, cast0 * 4);
      gl.drawElements(gl.TRIANGLES, packed.gateShadow[1], gl.UNSIGNED_INT, packed.gateShadow[0] * 4);
      gl.depthMask(true); gl.disable(gl.STENCIL_TEST); gl.disable(gl.BLEND);
    }
''')
    page = cut(page, '    // Lower the drawing resolution when frames stay slow', '    draw(); if (!busy) hud', (HERE / 'pace.js').read_text(encoding='utf-8'))
    page = swap(page, 'let quality = 1, last = 0,', 'let motion = Math.min(1, Math.sqrt(1400000 / (view.clientWidth * view.clientHeight * Math.min(devicePixelRatio || 1, 1.5) ** 2))), patience = 240, movedAt = -1e9, facing = [0, 0], resting = touch ? 3 : 2;      // phones save their battery while the visitor stands still\n  const LOWEST = touch ? .45 : .6;\n  let average = 16, settle = 0, trial = 0, trialGap = 0, capped = 0;\n  let quality = 1, last = 0,')
    page = swap(page, "!walker.hidden([shot.eye[0], shot.eye[2]], [p.anchor[0], p.anchor[2]], p.site)", '!veiled(p, i)')
    # Start geometry, optional visibility data and JPEG decoding in the same network wave.
    a = page.index('    photos = await Promise.all(')
    b = page.index('  } catch (err)', a)
    photos = page[a:b].strip().removeprefix('photos = await ').rstrip(';')
    page = page[:a] + '    photos = await photoTask;\n' + page[b:]
    page = swap(page, '  const [faces, vertices, colors, surface] = ', """  const photoTask = """ + photos + """.catch(err => { console.warn('Generated textures only: ' + err.message); return []; });
  const visibilityTask = packed.files.seen ? unpack('seen', Uint8Array).catch(() => null) : null;
  const [faces, vertices, colors, surface] = """)
    page = swap(page, '  const [cast0, castN]', '  const seenFrom = await visibilityTask;\n  const [cast0, castN]')
    page = swap(page, 'antialias: true, stencil: true', 'antialias: false, depth: false')
    page = swap(page, 'Math.sqrt(2400000 / (w * h))) * quality;', 'Math.sqrt(2400000 / (w * h)));')
    page = swap(page, '    gl.viewport(0, 0, W, H); gl.clear(gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);', '    const drawW = Math.round(W * quality), drawH = Math.round(H * quality);\n    openFrame(W, H, drawW, drawH);')
    page = swap(page, 'focal,H,clockS,running);', 'focal,drawH,clockS,running);\n    closeFrame(W, H, drawW, drawH);')
    # Trees and clouds keep moving evenly while the visitor stands still.
    # Overview is above all swaying leaves and looks below the horizon.
    page = swap(page, 'else if(!benchmark && !calm && realistic', 'else if(!overview && !benchmark && !calm && realistic')
    page = swap(page, 'clearTimeout(ambientTimer);', 'cancelAnimationFrame(ambientTimer);')
    page = swap(page, 'ambientTimer=setTimeout(wake,running?32:83);', '{ let n = resting - 1; const pause = () => { if (--n > 0) ambientTimer=requestAnimationFrame(pause); else wake(); }; ambientTimer=requestAnimationFrame(pause); }')
    # Steps ease in and out instead of jumping to full speed.
    page = cut(page, '    if (n > .08 && !overview) {', '    const ground = walker.floor(at, reach);', '''    const going = n > .08 && !overview, full = keys.has('run') || Math.hypot(...stick) > .97, speed = going ? (full ? RUN : WALK) * Math.min(1, n) / n : 0;
    const wish = [(Math.sin(yaw) * f + Math.cos(yaw) * r) * speed, (-Math.cos(yaw) * f + Math.sin(yaw) * r) * speed], ease = 1 - Math.exp(-15 * dt);
    velocity = velocity.map((v, i) => v + (wish[i] - v) * ease);
    if (Math.hypot(...velocity) > .4) at = walker.move(at, velocity[0] * dt, velocity[1] * dt, reach); else if (!going) velocity = [0, 0];
''')
    page = swap(page, 'return keys.size > 0 || n > .08 || airborne || high !== goal;', 'return keys.size > 0 || n > .08 || airborne || velocity[0] !== 0 || velocity[1] !== 0 || high !== goal;')
    page = swap(page, 'let at = [...world.spawn],', 'let velocity = [0, 0];      // current walking speed along the plan\nlet at = [...world.spawn],')
    page = swap(page, 'function release() { keys.clear();', 'function release() { velocity = [0, 0]; keys.clear();')
    page = swap(page, '  function draw() {', (HERE / 'screen.js').read_text(encoding='utf-8') + (HERE / 'view.js').read_text(encoding='utf-8') + '  function draw() {')
    page = swap(page, "  function info(now) {", "  let lastTarget, lastOverview, lastAt, lastYaw, overlayState;\n  const marker = (w, h, right, up, ahead, focal) => game.mark(p => {\n    const v = p.map((c, k) => c - shot.eye[k]), dot = a => a[0] * v[0] + a[1] * v[1] + a[2] * v[2], z = dot(ahead);\n    return [(1 + focal[0] * dot(right) / z) * w / 2, (1 - focal[1] * dot(up) / z) * h / 2, z, Math.hypot(...v)];\n  });\n  function info(now) {")
    page = swap(page, "    label(w, h, right, up, ahead, focal);", """    // Clouds, leaves and tap animation do not move the DOM labels.
    const state = [w,h,...shot.eye,shot.yaw,shot.pitch,overview,!!flight,target,
                   game.playing,game.done.size,dialogOpen(),widths];
    if (!overlayState || state.some((v,i)=>v!==overlayState[i])) {
      overlayState=state;
      label(w,h,right,up,ahead,focal);
      marker(w,h,right,up,ahead,focal);
    }""")
    page = swap(page, "draw(); if (!busy) hud = 0; info(now);", "game.tick(dt); startClock(); draw(); stopClock(); if (busy || last || !hud || lastTarget !== target || lastOverview !== overview || lastAt !== at || lastYaw !== yaw) { if (!busy) hud = 0; info(now); lastTarget = target; lastOverview = overview; lastAt = at; lastYaw = yaw; }")
    page = swap(page, "'Entrance only · the inside is not modeled'", "'Entrance only, the inside is not shown'")
    page = swap(page, "'Approximate model · scale unverified'", "'Unofficial student model'")
    page = swap(page, '__WORLD__', text(public_world()))

    style = re.search(r'<style>\n(.*?)</style>\n', page, re.S)
    scripts = re.findall(r'<script>\n(.*?)</script>\n', page, re.S)
    page = page.replace(style[0], '<link rel="stylesheet" href="STYLE">\n')
    page = re.sub(r'<script>\n.*</script>\n', lambda _: '<script src="APP"></script>\n', page, flags=re.S)
    # Start the two largest geometry transfers before parsing the game.
    hints = ''.join(f'<link rel="preload" as="fetch" crossorigin href="{pack["files"][name][0]}">\n'
                    for name in ('vertices', 'faces'))
    page = swap(page, '<title>', hints + '<title>')
    page = page.replace('STYLE', save('style', (style[1] + (HERE / 'game.css').read_text(encoding='utf-8')).encode(), '.css')[0])
    page = page.replace('APP', save('app', '\n'.join(scripts).encode(), '.js')[0])
    (GAME / 'index.html').write_text(page, encoding='utf-8')
    for name in ('vercel.json', 'favicon.svg', 'preview.jpg'):
        if (HERE / name).exists():
            shutil.copy(HERE / name, GAME / name)

    # Maintenance notes belong to the offline walk, not to the public page.
    shown = page + '\n'.join(scripts)
    for word in ('recording', 'student photo', 'arked by', 'toilet', 'C:\\', 'reports/', '.mp4', 'IMG_', '__'):
        assert word not in shown, f'{word!r} is in the public page: ' + shown[max(0, shown.index(word) - 80):][:200]
    files = [p for p in GAME.rglob('*') if p.is_file() and '.vercel' not in p.parts]
    print(f'{GAME.relative_to(ROOT)} · {len(files)} files · {sum(p.stat().st_size for p in files):,} bytes')


if __name__ == '__main__':
    main()
