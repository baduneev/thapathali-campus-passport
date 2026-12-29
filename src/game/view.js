  // Pieces from build.py: [first index, indices, centre x y z, half size x y z, kind]. Kinds: 0 solid, 1 leafy, 2 leaf cluster, -1 flat ground.
  // survey.js worked out which pieces can be seen from each square of walkable ground. Everything else is skipped there.
  const count = packed.pieces.length, box = new Float32Array(count * 6), wall = new Float32Array(5 * 3), bytes = count + 7 >> 3;
  packed.pieces.forEach((c, i) => box.set(c.slice(2, 8), i * 6));
  const squares = new Map((packed.squares || []).map((k, i) => [k, i * bytes]));
  // Reuse the command arrays. Draw in the original order to preserve overlapping decals.
  const multi = gl.getExtension('WEBGL_multi_draw');
  const runs = [0, 1].map(() => ({offsets:new Int32Array(count), sizes:new Int32Array(count), n:0}));
  // Expand the current square once as the walker crosses its edge, never on a turn.
  const candidates = new Uint32Array(count);
  let lastRow = -1, activeCount = 0;
  let lastView = null;
  let known = null;
  function inView(right, up, ahead, focal) {
    const [ex, ey, ez] = shot.eye;
    // Idle cloud and foliage frames share the same visibility bounds.
    const key = [ex,ey,ez,shot.yaw,shot.pitch,...focal,!!flight,overview];
    if (lastView && key.every((v,i)=>v===lastView[i])) return runs;
    lastView = key;
    for (let k = 0; k < 3; k++) {
      wall[k] = ahead[k]; wall[3 + k] = ahead[k] + focal[0] * right[k]; wall[6 + k] = ahead[k] - focal[0] * right[k];
      wall[9 + k] = ahead[k] + focal[1] * up[k]; wall[12 + k] = ahead[k] - focal[1] * up[k];
    }
    const row = seenFrom && !flight && !overview && ey < 17.5 ? squares.get(Math.floor(ex / 16) * 256 + Math.floor(ez / 16)) : undefined;
    known = row === undefined ? null : row;
    if (row !== lastRow) {
      activeCount = 0;
      for (let i=0;i<count;i++) {
        if (row === undefined || (seenFrom[row+(i>>3)] & (1<<(i&7)))) candidates[activeCount++]=i;
      }
      lastRow=row;
    }
    runs[0].n = runs[1].n = 0;
    next: for (let index = 0; index < activeCount; index++) {
      const i=candidates[index], o=i*6;
      const x = box[o] - ex, y = box[o + 1] - ey, z = box[o + 2] - ez, w = box[o + 3], h = box[o + 4], d = box[o + 5];
      for (let k = 0; k < 15; k += 3) {
        const a = wall[k], b = wall[k + 1], c = wall[k + 2];
        if (a * x + b * y + c * z + Math.abs(a) * w + Math.abs(b) * h + Math.abs(c) * d < 0) continue next;
      }
      const p = packed.pieces[i];
      if (p[8] === 2) {
        const dx=Math.max(0,Math.abs(x)-w), dy=Math.max(0,Math.abs(y)-h), dz=Math.max(0,Math.abs(z)-d);
        if (dx*dx+dy*dy+dz*dz > 520*520) continue;
      }      // the shader discards these
      const list = runs[p[8] > 0 ? 1 : 0], n = list.n, offset = p[0]*4;
      if (n && list.offsets[n-1]+list.sizes[n-1]*4===offset) list.sizes[n-1]+=p[1];
      else { list.offsets[n]=offset; list.sizes[n]=p[1]; list.n++; }
    }
    return runs;
  }
  function drawRuns({sizes,offsets,n}) {
    if (multi && n>1) multi.multiDrawElementsWEBGL(gl.TRIANGLES,sizes,0,gl.UNSIGNED_INT,offsets,0,n);
    else for (let i=0;i<n;i++) gl.drawElements(gl.TRIANGLES,sizes[i],gl.UNSIGNED_INT,offsets[i]);
  }
  const depthOnly = build(`layout(location=0) in vec3 position; uniform vec3 eye,rightAxis,upAxis,ahead; uniform vec2 focal;
    void main(){vec3 p=position*665.+vec3(759.,0.,512.); vec3 rel=p-eye; float d=dot(rel,ahead);
      gl_Position=vec4(focal*vec2(dot(rel,rightAxis),dot(rel,upAxis)),(d*${(FAR + NEAR).toFixed(1)}-${(2 * FAR * NEAR).toFixed(1)})/${(FAR - NEAR).toFixed(1)},d);}`,
    'precision mediump float; void main(){}');
  // Whether a building hides a place's name changes slowly, so each is checked every eighth frame.
  let turn = 0;
  const veil = world.places.map(() => null);
  let veilX = Infinity, veilZ = Infinity;
  function veiled(p, i) {
    // On a jump or at rest, refresh occlusion immediately. Cache across turns.
    const x=shot.eye[0], z=shot.eye[2];
    if (Math.abs(x-veilX)+Math.abs(z-veilZ)>8) {
      veil.fill(null); veilX=x; veilZ=z;
    }
    if (veil[i] === null || (turn + i) % 8 === 0 || !last) veil[i] = walker.hidden([shot.eye[0], shot.eye[2]], [p.anchor[0], p.anchor[2]], p.site);
    return veil[i];
  }
