"""Walking data for the campus: solid shapes, low steps, place list and a benchmark route.

Everything stays in plan units. Buildings use one simple solid each, split around the marked doors,
because the visible sills and posts would snag a walker. Other obstacles come from the drawing calls of the model.
"""
from concurrent.futures import ThreadPoolExecutor
import heapq, json, math
import numpy as np

from campus.paths import MODEL, WALK
from campus.core import primitives as P

RADIUS = 2.5          # walker radius
EYE = 10              # eye height. The court markings and door height both suggest about 0.16 m per unit.
STEP = 3.15           # anything with a lower top can be stepped on
HEAD = 10.5           # anything starting above this is overhead
PLANTERS = {'Campus paths', 'Garden borders and lanes'}      # long, low planters beside the paths. A jump clears these and nothing else.
RECESS = 8            # matches primitives.block
MARGIN = 1.6          # keeps the camera clear of sills and posts
SPAWN = (712, 902)
CLEARANCE = [(494.562, 436.711, 79.844, 11.072, -88.0), (1141.082, 280.16, 55.628, 7.886, 26.0)]      # x, z, width, depth, degrees
FRONTS = {16, 'gate', 5, 14}          # buildings whose +z side is known to be the front

calls = []
drawn = dict(box=P.box, disk=P.disk, line=P.line, surface=P.surface, core=P.core)
depth = 0


def record(name):
    """Log top-level drawing calls. line() draws boxes itself, so nested calls are skipped."""
    def wrapped(*a, **k):
        global depth
        if depth == 0:
            calls.append(('disk' if name == 'core' else name, P.object_name, a))
        depth += 1
        try:
            return drawn[name](*a, **k)
        finally:
            depth -= 1
    return wrapped


for _name in drawn:
    setattr(P, _name, record(_name))
from campus import build as campus  # noqa: E402  imported after the wrappers so it picks them up
from campus.grounds import gate
from campus.buildings import library_back
from campus.buildings import map_fronts


def solid(x, z, w, d, deg=0):
    a = math.radians(deg)
    # Three decimals on the angle would make a visitor creep along a long wall.
    return [round(float(v), n) for v, n in ((x, 3), (z, 3), (w / 2, 3), (d / 2, 3), (math.cos(a), 7), (math.sin(a), 7))]


def building(site, openings):
    """Solid boxes for one building. A door leaves a recess that ends at its back wall."""
    X, Z, W, D, deg, _ = site
    out, start = [], -W / 2 - MARGIN

    def part(x0, x1, z0, z1):
        out.append(solid(*P.local(site, (x0 + x1) / 2, (z0 + z1) / 2), x1 - x0, z1 - z0, deg))
    lo, hi = -D / 2 - MARGIN, D / 2 + MARGIN
    for o in sorted(openings, key=lambda o: door_x(W, o)[0]):
        x, half = door_x(W, o)
        part(start, x - half, lo, hi)
        if o['wall'] == '+z':
            part(x - half, x + half, lo, D / 2 - RECESS + .6)
        else:
            part(x - half, x + half, -D / 2 + RECESS - .6, hi)
        start = x + half
    part(start, W / 2 + MARGIN, lo, hi)
    return out


def clear_of(site, x, z, gap=3):
    """True when a part of a building is centred outside its walls."""
    u, _, v = P.axis(site[4]) @ [x - site[0], 0, z - site[1]]
    return abs(u) > site[2] / 2 + gap or abs(v) > site[3] / 2 + gap


def door_x(W, o):
    if 'x' in o:
        return o['x'], o['w'] / 2
    span = (W - 6) / o['of']
    return -W / 2 + 3 + span * (o['bay'] - .5), span * .71 / 2


def clearance(px, pz, boxes, discs):
    """Distance from points to the nearest solid, negative inside."""
    best = np.full(np.shape(px), 1e9)
    for x, z, w, d, c, s in boxes:
        dx, dz = px - x, pz - z
        u, v = np.abs(dx * c + dz * s) - w, np.abs(-dx * s + dz * c) - d
        best = np.minimum(best, np.hypot(np.maximum(u, 0), np.maximum(v, 0)) + np.minimum(np.maximum(u, v), 0))
    for x, z, r in discs:
        best = np.minimum(best, np.hypot(px - x, pz - z) - r)
    return best


class Grid:
    """Two-unit grid used to prove that each destination can be reached on foot."""
    def __init__(self, boxes, discs, size=2):
        self.size, self.x0, self.z0 = size, 160, 140
        xs, zs = np.arange(160, 1360, size), np.arange(140, 926, size)
        px, pz = np.meshgrid(xs, zs)
        # NumPy frees the interpreter lock, so four threads share the solids. The minimum is the same in any order.
        with ThreadPoolExecutor(4) as pool:
            self.clear = np.minimum.reduce(list(pool.map(lambda k: clearance(px, pz, boxes[k::4], discs[k::4]), range(4))))
        self.boxes, self.discs = boxes, discs
        free = self.clear > RADIUS + .2
        self.seen = np.zeros_like(free)
        todo = [self.cell(*SPAWN)]
        self.seen[todo[0]] = True
        while todo:
            i, j = todo.pop()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < free.shape[0] and 0 <= b < free.shape[1] and free[a, b] and not self.seen[a, b]:
                    self.seen[a, b] = True
                    todo.append((a, b))

    def cell(self, x, z):
        return round((z - self.z0) / self.size), round((x - self.x0) / self.size)

    def reach(self, x, z):
        i, j = self.cell(x, z)
        return 0 <= i < self.seen.shape[0] and 0 <= j < self.seen.shape[1] and bool(self.seen[i, j])

    def open_line(self, a, b, room, boxes=None):
        t = np.linspace(0, 1, max(2, int(math.dist(a, b))))
        boxes = self.boxes if boxes is None else boxes
        # Solids too far from the line to matter are skipped. The answer stays the same.
        mx, mz, span = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.dist(a, b) / 2 + room + 1
        boxes = [q for q in boxes if math.hypot(q[0] - mx, q[1] - mz) <= span + math.hypot(q[2], q[3])]
        discs = [q for q in self.discs if math.hypot(q[0] - mx, q[1] - mz) <= span + q[2]]
        return clearance(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, boxes, discs).min() > room

    def route(self, a, b):
        start, goal = self.cell(*a), self.cell(*b)
        cost, back, heap = {start: 0}, {}, [(0, start)]
        while heap:
            _, at = heapq.heappop(heap)
            if at == goal:
                break
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    n = at[0] + di, at[1] + dj
                    if (di or dj) and 0 <= n[0] < self.seen.shape[0] and 0 <= n[1] < self.seen.shape[1] and self.seen[n]:
                        c = cost[at] + math.hypot(di, dj) * (1 + 8 / max(1, self.clear[n]))
                        if c < cost.get(n, 1e9):
                            cost[n], back[n] = c, at
                            heapq.heappush(heap, (c + math.dist(n, goal), n))
        path = [goal]
        while path[-1] != start:
            path.append(back[path[-1]])
        pts = [(self.x0 + j * self.size, self.z0 + i * self.size) for i, j in reversed(path)]
        out, k = [pts[0]], 0
        while k < len(pts) - 1:
            n = next((m for m in range(len(pts) - 1, k + 1, -1) if self.open_line(pts[k], pts[m], RADIUS + .3)), k + 1)
            out.append(pts[n])
            k = n
        return out


NAMES = {'09 · Robotics and Automation Center': 'Robotics and Automation Center',
         'A · Workshop': 'A Block · Workshop', 'C · Administration': 'C Block · Administration',
         'F · Drawing': 'F Block · Drawing', 'B · Civil': 'B Block · Civil', 'H · Research': 'H Block · Research',
         '15 · Materials lab': 'Materials lab', 'G · Makerspace': 'Makerspace · Block G'}
# Both doors lead to the Materials lab.
LAB = {6: 'Teacher & staff canteen · entrance', 9: 'Robotics and Automation Center · entrance', '15a': 'Materials lab · entrance 1, Makerspace sign', 15: 'Materials lab · entrance 2'}
STATUS = {'student confirmed': 'Name confirmed by student', 'strong': 'Name supported by signs',
          'likely': 'Name likely', 'probable': 'Name probable', 'board label': 'Name from the campus board',
          'provisional': 'Name unconfirmed'}


def heading(a, b):
    """Zero looks toward the top of the plan and turns clockwise."""
    return round(math.atan2(b[0] - a[0], a[1] - b[1]), 4)


def make():
    campus.draw()
    # The recorded calls must describe the saved model, not a later edit.
    with np.load(MODEL / 'display.npz') as d:
        if P.stamp(P.norm(np.vstack(P.V))) != str(d['drawn']):
            raise SystemExit('The model on disk is out of date. Run build.py again.')

    sites = json.loads((MODEL / 'placement.json').read_text())['sites']
    own = {f"{s['id']} {s['name']}": s['box'] for s in sites}
    boxes, discs, floors, low_boxes = [], [], [], []
    for s in sites:
        boxes += building(s['box'], s.get('entrances', {}).get('bays', []))
    boxes.extend(solid(*bounds) for bounds in campus.bike_bounds)
    boxes.extend(solid(*bounds) for bounds in campus.carpark_bounds)
    outline = list(campus.OUTLINE)
    # A short street-side approach, separate from the original board boundary.
    # It continues along the footpath past the painted walls. The walls themselves are solid boxes.
    i = outline.index((791, 852.5))
    outline = outline[:i] + [(1080.9, 907.9), (793, 868), (790, 890), (760, 891), (760, 916), (662, 916),
                             (662, 891), (625, 889), (625, 868.4), (410.6, 875.6)] + outline[i+1:]
    for l,r,back,front in gate.SOLIDS:
        boxes.append(solid((l+r)/2,(back+front)/2,r-l,front-back))
    # E Block's landing is entered from the stair ends only. The steel stair is shown but not climbable.
    e, shop = campus.sites[13], campus.sites[1]
    raised, rails, foot = map_fronts.e_walk(e)
    for site, x, z, w, dd in [(e, *q) for q in rails] + [(shop, *map_fronts.STEEL)]:
        boxes.append(solid(*P.local(site, x, z), w, dd, site[4]))
    for x, z, w, dd, top in raised:
        floors.append(solid(*P.local(e, x, z), w, dd, e[4]) + [round(top, 3)])
    # The Library's back stair is climbable to the first floor. The spiral to the roof is shown only.
    lib = campus.sites[14]
    spot = lambda x, out: P.local(lib, x, -(lib[3] / 2 + out))
    raised, rails, climb = library_back.walk()
    for x, out, w, dd, top in raised:
        floors.append(solid(*spot(x, out), w, dd, lib[4]) + [round(top, 3)])
    for x, out, w, dd in rails:
        boxes.append(solid(*spot(x, out), w, dd, lib[4]))
    x, out, r = library_back.SPIRAL
    discs.append([round(float(v), 3) for v in (*spot(x, out), r)])
    climb = {k: [[round(float(v), 2) for v in spot(*q)] for q in pts] for k, pts in climb.items()}
    roads = [dict(width=w, path=q[::3].round(1).tolist() + [q[-1].round(1).tolist()]) for w, q in campus.roads.MAP]
    from campus.grounds import verge
    u, out, w, dd, top = verge.PLATFORM
    floors.append(solid(*verge.point(u, out), w, dd, verge.SITE[4] + 90) + [top])
    from campus.grounds import bike_parking
    rx0, rx1, low_z, high_z, rise = bike_parking.RAMP      # walkable up to the closed green gate
    boxes.append(solid(rx1 + .65, (low_z + 857) / 2, 1.3, 857 - low_z))
    for i in range(24):
        a = low_z + (high_z - low_z) * i / 24
        floors.append(solid((rx0 + rx1) / 2, (a + 858) / 2, rx1 - rx0, 858 - a) + [round(.7 + (rise - .7) * (i + 1) / 24, 3)])
    for name, g, a in calls:
        if g in (gate.GATE, 'E Block entrance stair', 'Library back stairs'):
            continue
        if name not in ('box', 'disk'):
            continue
        y, h = (a[4], a[5]) if name == 'box' else (a[3], a[4])
        top = y + h
        low = verge.base(a[0], a[1])      # things on the sunken lawn are judged from the lawn
        if name == 'box' and 1.5 < top - low <= STEP and y - low < 1.5:
            floors.append(solid(a[0], a[1], a[2], a[3], a[7] if len(a) > 7 else 0) + [round(top, 3)])
        if top - low <= STEP or y - low >= HEAD:
            continue
        # Walls are already solid. Only hedges, porch posts and stairs standing clear of them are added.
        if g in own and not clear_of(own[g], a[0], a[1]):
            continue
        if name == 'box':
            if g in PLANTERS and top - low < STEP + .5:
                low_boxes.append([len(boxes), round(top, 3)])
            boxes.append(solid(a[0], a[1], a[2], a[3], a[7] if len(a) > 7 else 0))
        else:
            discs.append([round(float(v), 3) for v in a[:3]])
    # Keep the walker a step away from the Library and C Block fronts.
    for x, z, ww, dd, deg in CLEARANCE:
        boxes.append(solid(x, z, ww, dd, deg))
    groups = json.loads((MODEL / 'groups.json').read_text())
    for a, b in zip(outline, outline[1:] + outline[:1]):
        boxes.append(solid((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.dist(a, b), 1,
                           math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))))

    grid = Grid(boxes, discs)
    places, doors = [dict(name='Main gate', note='Use the small opening on the right', at=SPAWN, look=0,
                          pitch=.19, anchor=[712, 48, 856], site=None)], []
    shown = {m[0]: m[1] for m in P.marks}
    for index, s in enumerate(sites):
        W, D, H = s['box'][2], s['box'][3], s['box'][5]
        openings = s.get('entrances', {}).get('bays', [])
        title = 'B Block · Courtyard wing' if s['id'] == '11c' else NAMES.get(s['name'], s['name'])
        for k, o in enumerate(openings):
            sign = 1 if o['wall'] == '+z' else -1
            x, half = door_x(W, o)
            up = s['entrances'].get('sill', 3) > 3
            if up:  # start at the foot of the stair; the doorway floor is raised too
                floors.append(solid(*P.local(s['box'], x, sign * (D / 2 - RECESS / 2 + 1)), half * 2, RECESS + 2, s['box'][4]) + [map_fronts.SILL])
            spot = P.local(s['box'], *foot) if up else next(p for p in (P.local(s['box'], x, sign * (D / 2 + r)) for r in (34, 26, 18, 12))
                        if grid.reach(*p) and grid.open_line(p, P.local(s['box'], x, sign * (D / 2 - 3)), RADIUS + .2))
            assert grid.reach(*spot), title
            face = P.local(s['box'], x, sign * D / 2)
            out = P.local(s['box'], x, sign * (D / 2 + 1))
            # From a stair foot, aim into the recess so walking straight on turns in at the door.
            aim = P.local(s['box'], x + 5, sign * (D / 2 - 11)) if up else face
            plain = sum('name' not in q for q in openings)
            label = LAB[s['id']] if s['id'] in LAB else 'B Block · ' + o['name'] if s['id'] == '11c' and 'name' in o else title if 'name' in o else title + (' · entrance' if plain == 1 else f' · entrance {k + 1}')
            places.append(dict(name=label, note=('Entrance shown in a photo' if s['id'] == 7 else 'Door shown in recording' if s['id'] in (6, 9) else 'Use confirmed by student' if s['id'] in LAB else 'Entrance marked by student') + (' · up the steps' if up else '') + ' · inside not modeled'
                               + (' · block name unconfirmed' if s['identity'] == 'provisional' and '?' in s['name'] else ''), at=spot,
                               look=heading(spot, aim), anchor=[face[0], 32 if up else 24, face[1]], site=index))
            doors.append(dict(name=label, x=face[0], z=face[1], nx=round(out[0] - face[0], 5), nz=round(out[1] - face[1], 5), half=round(half, 3),
                              start=6 if up else 11, sill=map_fronts.SILL if up else 3))
        if openings or s['name'] not in shown:
            continue
        options = []
        for ux, uz, half in ((0, 1, D / 2), (0, -1, D / 2), (1, 0, W / 2), (-1, 0, W / 2)):
            front = uz > 0 and s['id'] in FRONTS
            # Porches and trees can block the middle of a wall, so also try to either side.
            # The first pass wants a wide clear view. The second accepts any spot a walker can stand in.
            tries = [(7, 16, r, k) for r in (48, 38, 30, 24, 18) for k in (0, .2, -.2, .35, -.35)]
            tries += [(RADIUS, 10, r, k) for r in (48, 38, 30, 24, 18, 12) for k in (0, .2, -.2, .35, -.35)]
            for room, end, r, k in tries:
                side = k * (W if uz else D)
                def spot_at(out):
                    return P.local(s['box'], ux * (half + out) + side * abs(uz), uz * (half + out) + side * abs(ux))
                p = spot_at(r)
                on_court = 300 < p[0] < 422 and 352 < p[1] < 544
                if not on_court and grid.reach(*p) and grid.open_line(p, spot_at(end), room) \
                        and (room == RADIUS or grid.open_line(p, spot_at(0), room, [])):  # no tree against the wall
                    # Prefer a known front, then a long wall.
                    options.append((r + (200 if front else 6 if uz else 0) + (100 if room > RADIUS else 0), p, spot_at(0)))
                    break
        if not options:
            raise SystemExit(f"No reachable view of {s['name']}")
        _, spot, face = max(options)
        if s['id'] == 14:
            # Look down the gap in the car row directly at the Library steps.
            spot, face = P.local(s['box'], -10, 66), P.local(s['box'], -10, 35)
            assert grid.reach(*spot) and grid.open_line(spot, face, RADIUS+.2)
        if s['id'] == 11:  # trees in planters stand close to the front, so look over them from the lane
            spot, face = P.local(s['box'], 6, D / 2 + 36), P.local(s['box'], 6, D / 2)
            assert grid.reach(*spot)
        places.append(dict(name=title, note=STATUS[s['identity']], at=spot, look=heading(spot, face),
                           anchor=shown[s['name']], site=index))
    court = (361, 500)
    assert grid.reach(*court)
    places.append(dict(name='Basketball court', note='Position traced from the board', at=court, look=0,
                       anchor=[361, 30, 447], site=None))
    door = (747, 835.5)
    post = next(p for p in ((x, 832) for x in (722, 718, 726)) if grid.reach(*p))
    places.append(dict(name='Guard post', note='Shown in recordings · inside not modeled', at=post,
                       look=heading(post, door), anchor=shown['Guard post'], site=None))
    spot = next(p for p in ((x, z) for x in (479, 476, 482) for z in (562, 556, 568)) if grid.reach(*p))
    places.append(dict(name='Table tennis', note='Two covered tables · sizes estimated', at=spot,
                       look=heading(spot, (449, 583)), anchor=shown['Table tennis'], site=None))
    foot, gate_in = climb['up'][:2]
    # The inner flight is narrower than the grid can see, so both routes are checked leg by leg.
    legs = [leg for path in climb.values() for leg in zip(path, path[1:])]
    assert grid.reach(*foot) and all(grid.open_line(*leg, RADIUS + .2) for leg in legs), 'Library back stairs cannot be climbed'
    places.append(dict(name='Library · back stairs', note='Climb to the first-floor doors · spiral to the roof is shown only', at=foot,
                       look=heading(foot, gate_in), anchor=[gate_in[0], 34, gate_in[1]], site=None))
    from campus.grounds import study
    start, target = study.point(-52,24), study.point(20,15)
    assert grid.reach(*start)
    assert grid.open_line(study.point(-48,20), study.point(30,20), RADIUS+.1)
    places.append(dict(name='Study shelter', note='Beside F Block · dimensions estimated from video',
                       at=start, look=heading(start,target), anchor=shown['Study shelter'], site=None))
    entry = (651,828)
    assert grid.reach(*entry) and grid.open_line((442,827),entry,RADIUS+.2)
    places.append(dict(name='Bike parking', note='Beside B Block · approximate layout and occupancy',
                       at=entry, look=heading(entry,(536,827)), anchor=shown['Bike parking'], site=None))
    entry = (542,514)
    assert grid.reach(*entry) and grid.open_line(entry,(542,381),RADIUS+.2)
    places.append(dict(name='Car parking', note='Library to the left · rear of D Block to the right',
                       at=entry, look=0, anchor=shown['Car parking'], site=None))
    entry = (766,272)
    assert grid.reach(*entry) and grid.open_line(entry,(754.9,285.5),RADIUS+.2)
    places.append(dict(name='E Block · back yard', note='Benches and corner gates on the river side · spacing approximate',
                       at=entry, look=heading(entry,(751.5,292.2)), anchor=[751.5,6,292.2], site=None))
    # Smaller places.
    shop, draw = campus.sites[1], campus.sites[8]
    for name, note, entry, target, high in (
            ('Gold statue and pool', 'Beside the workshop · position approximate', P.local(shop,-shop[2]/2-33,72.8), P.local(shop,-shop[2]/2-15,72.8), 12),
            ('Painted wall · study area', 'Simplified from recording', study.point(-34,18), study.point(-33,2), 14),
            ('Bamboo shelter', 'Two clay seats beside F Block · size estimated', P.local(draw,40,36), P.local(draw,57,35), 16)):
        assert grid.reach(*entry), name
        places.append(dict(name=name, note=note, at=entry, look=heading(entry,target), anchor=[target[0],high,target[1]], site=None))
    entry = (927,247)
    assert grid.reach(*entry) and grid.open_line(entry,(916,232),RADIUS+.2)
    places.append(dict(name='Brick pavilion', note='A quiet place to sit beside E Block · position and size approximate',
                       at=entry, look=heading(entry,(912,214)), anchor=shown['Brick pavilion'], site=None))
    entry = (997,226)
    assert grid.reach(*entry)
    places.append(dict(name='Saraswati Temple', note='Named by student and campus map · position and size approximate',
                       at=entry, look=heading(entry,(1003,198)), anchor=shown['Saraswati Temple'], site=None))
    for name, note, entry, target in (
            ('Wall paintings · campus history', 'Street side, left of the gate · simplified from recording', (486,867), (486,857.4)),
            ('Wall paintings · engineers', 'Street side, right of the gate · simplified from recording', (821,867.6), (822.3,858.5))):
        assert grid.reach(*entry)
        places.append(dict(name=name, note=note, at=entry, look=heading(entry,target), anchor=[target[0],14,target[1]], site=None))
    arch = campus.sites[2]
    entry, target = (P.local(arch, -arch[2]/2 - 13, z) for z in (-8, 34))
    assert grid.reach(*entry), 'Workshop passage'
    places.append(dict(name='A Block · Workshop · entrance by Architecture', note='Folding grille, closed in recording',
                       at=entry, look=heading(entry,target), anchor=[target[0],22,target[1]], site=None))
    spot, net = (300, 382), (253, 374)
    assert grid.reach(*spot)
    places.append(dict(name='Badminton court', note='Placed by student · standard lines and net, not filmed', at=spot,
                       look=heading(spot, net), anchor=[253, 22, 374], site=None))
    for p in places:
        p['at'] = [round(float(v), 2) for v in p['at']]
        p['anchor'] = [round(float(v), 2) for v in p['anchor']]
    find = {p['name']: p['at'] for p in places}
    stops = ['Main gate', 'D Block · entrance 1', 'Library', 'Basketball court', 'E Block · entrance',
             'C Block · Administration', 'Canteen · entrance 1', 'Canteen · entrance 2', 'Robotics and Automation Center · entrance', 'Main gate']
    route = [find[stops[0]]]
    for a, b in zip(stops, stops[1:]):
        route += grid.route(find[a], find[b])[1:]
    assert grid.reach(*P.local(e, 10, e[3] / 2 + 5.8)), 'E Block landing cannot be reached'
    from campus.grounds import garden
    lawns = [dict(path=garden.LAWN, top=garden.LIFT + .32), dict(path=garden.TERRACE, top=garden.LIFT + .84),
             dict(path=garden.PAVED, top=garden.LIFT + .84)]
    world = dict(lawns=lawns, sunk=[dict(path=verge.HOLE, top=verge.LAWN + .2)], radius=RADIUS, eye=EYE, spawn=SPAWN, boxes=boxes, low=low_boxes, discs=discs, floors=floors, outline=outline,
                 roads=roads, places=places, doors=doors, climb=climb, route=route,
                 sites=[solid(*s['box'][:5]) for s in sites],
                 buildings=[g[1:] for g in groups if g[0] in own])
    WALK.mkdir(parents=True, exist_ok=True)
    (WALK / 'world.json').write_text(json.dumps(world, ensure_ascii=False, default=float), encoding='utf-8')
    length = sum(math.dist(a, b) for a, b in zip(route, route[1:]))
    print(f'{len(boxes)} boxes, {len(low_boxes)} of them low enough to jump, {len(discs)} discs, {len(floors)} steps, {len(places)} places, {len(doors)} doors')
    print(f'reachable cells {int(grid.seen.sum()):,}, benchmark route {length:.0f} units')
    for p in places:
        print(f"  {p['name']:<40} {p['at']} {math.degrees(p['look']):.0f}")


if __name__ == '__main__':
    make()
