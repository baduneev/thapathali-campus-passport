'use strict';
// Walking rules shared by the page and the Node test. Positions are plan-space board units.
// Solids are [x, z, half width, half depth, cos, sin].
function makeWalker(world) {
  const R = world.radius;
  // Boxes a jump can clear, with the height of their tops. Feet at or above the top pass over, or stand on it.
  const tops = new Map((world.low || []).map(([i, top]) => [world.boxes[i], top]));
  const under = (b, feet) => tops.has(b) && tops.get(b) <= feet;
  // Solids within REACH of each map square, so a step does not test the whole campus.
  const SIZE = 32, REACH = 24, squares = new Map();
  // Fill the same proximity sets in advance, in source order. First visits
  // to a new street then cost one lookup instead of a campus-wide scan.
  const empty = {boxes:[],discs:[],floors:[]};
  for (const group of ['boxes','discs','floors']) {
    for (const shape of world[group]) {
      const [x,z,w,d] = shape;
      const radius = group === 'discs' ? w : Math.hypot(w,d);
      const reach = group === 'floors' ? 0 : REACH;
      const bound = radius + SIZE*.7072 + reach;
      for (let i=Math.floor((x-bound)/SIZE); i<=Math.floor((x+bound)/SIZE); i++)
        for (let j=Math.floor((z-bound)/SIZE); j<=Math.floor((z+bound)/SIZE); j++) {
          if (Math.hypot(x-(i+.5)*SIZE,z-(j+.5)*SIZE)-SIZE*.7072-reach > radius) continue;
          const key=i*4096+j;
          if (!squares.has(key)) squares.set(key, {boxes:[],discs:[],floors:[]});
          squares.get(key)[group].push(shape);
        }
    }
  }
  function near([x,z]) {
    return squares.get(Math.floor(x/SIZE)*4096 + Math.floor(z/SIZE)) || empty;
  }
  function push(p, x, z, w, d, c, s) {
    const dx = p[0] - x, dz = p[1] - z;
    const u = dx * c + dz * s, v = -dx * s + dz * c;
    if (Math.abs(u) >= w + R || Math.abs(v) >= d + R) return false;
    const qu = Math.min(Math.max(u, -w), w), qv = Math.min(Math.max(v, -d), d);
    let nu = u - qu, nv = v - qv;
    const gap = Math.hypot(nu, nv);
    if (gap >= R) return false;
    if (gap > 1e-6) { nu = qu + nu / gap * R; nv = qv + nv / gap * R; }
    else if (w - Math.abs(u) < d - Math.abs(v)) { nu = (u < 0 ? -1 : 1) * (w + R); nv = v; }
    else { nu = u; nv = (v < 0 ? -1 : 1) * (d + R); }
    p[0] = x + nu * c - nv * s;
    p[1] = z + nu * s + nv * c;
    return true;
  }
  function settle(p, feet) {
    const solids = near(p);
    for (let pass = 0; pass < 6; pass++) {
      let hit = false;
      for (const b of solids.boxes) if (!under(b, feet)) hit = push(p, ...b) || hit;
      for (const [x, z, r] of solids.discs) {
        const dx = p[0] - x, dz = p[1] - z, gap = Math.hypot(dx, dz);
        if (gap >= r + R) continue;
        const k = (r + R) / (gap || 1);
        p[0] = x + (gap ? dx : 1) * k; p[1] = z + dz * k;
        hit = true;
      }
      if (!hit) return true;
    }
    return clear(p, feet) > -.05;
  }
  function clear(p, feet = 0) {
    const best = gapTo(p, near(p), feet);
    return (best < REACH ? best : gapTo(p, world, feet)) - R;
  }
  function gapTo(p, {boxes, discs}, feet) {
    let best = Infinity;
    for (const b of boxes) {
      if (under(b, feet)) continue;
      const [x, z, w, d, c, s] = b;
      const dx = p[0] - x, dz = p[1] - z;
      const u = Math.abs(dx * c + dz * s) - w, v = Math.abs(-dx * s + dz * c) - d;
      best = Math.min(best, Math.hypot(Math.max(u, 0), Math.max(v, 0)) + Math.min(Math.max(u, v), 0));
    }
    for (const [x, z, r] of discs) best = Math.min(best, Math.hypot(p[0] - x, p[1] - z) - r);
    return best;
  }
  return {
    clear,
    // Small substeps stop a slow frame from jumping through a thin fence.
    move(from, dx, dz, feet = 0) {
      const n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / (R / 2)));
      let at = [...from];
      for (let i = 0; i < n; i++) {
        const next = [at[0] + dx / n, at[1] + dz / n];
        if (!settle(next, feet)) break;
        at = next;
      }
      return at;
    },
    // Ground height. Feet above a planter also stand on its top, up to the point where the walker's side leaves it.
    floor([x, z], feet = 0) {
      const within = path => {
        let inside = false;
        for (let i = 0, j = path.length - 1; i < path.length; j = i++) {
          const [ax, az] = path[i], [bx, bz] = path[j];
          if ((az > z) !== (bz > z) && x < (bx - ax) * (z - az) / (bz - az) + ax) inside = !inside;
        }
        return inside;
      };
      let y = .7;
      for (const { path, top } of world.sunk || []) if (within(path)) y = top;
      for (const [bx, bz, w, d, c, s, top] of near([x,z]).floors) {
        const dx = x - bx, dz = z - bz;
        if (Math.abs(dx * c + dz * s) <= w && Math.abs(-dx * s + dz * c) <= d) y = Math.max(y, top);
      }
      for (const { path, top } of world.lawns || []) {
        if (within(path)) y = Math.max(y, top);
      }
      for (const b of near([x,z]).boxes) if (under(b, feet) && gapTo([x,z], {boxes: [b], discs: []}, 0) < R) y = Math.max(y, tops.get(b));
      return y;
    },
    // Depth past the wall line when standing in an entrance recess, otherwise null.
    door([x, z]) {
      for (const e of world.doors) {
        const dx = x - e.x, dz = z - e.z, out = dx * e.nx + dz * e.nz;
        if (out < 3 && out > -9 && Math.abs(-dx * e.nz + dz * e.nx) < e.half) return e;
      }
      return null;
    },
    // True when a building other than skip stands between two points.
    hidden(a, b, skip) {
      return world.sites.some(([x, z, w, d, c, s], i) => {
        if (i === skip) return false;
        const f = ([px, pz]) => [(px - x) * c + (pz - z) * s, -(px - x) * s + (pz - z) * c];
        const p = f(a), q = f(b);
        let t0 = 0, t1 = 1;
        for (const [k, h] of [[0, w], [1, d]]) {
          const v = q[k] - p[k];
          if (Math.abs(v) < 1e-9) { if (Math.abs(p[k]) > h) return false; continue; }
          const m = (-h - p[k]) / v, n = (h - p[k]) / v;
          t0 = Math.max(t0, Math.min(m, n)); t1 = Math.min(t1, Math.max(m, n));
        }
        return t0 < t1;
      });
    },
  };
}
if (typeof module !== 'undefined') module.exports = {makeWalker};
