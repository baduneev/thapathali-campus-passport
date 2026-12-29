// Works out which pieces of the campus can be seen from each 16-unit square of walkable ground, by looking.
//   node tools/survey.js <key printed by build.py>      about two minutes, once per change of the model
const http = require('node:http'), fs = require('node:fs'), path = require('node:path');
const ROOT = path.join(__dirname, '../dist/campus-passport'), OUT = path.join(__dirname, '../assets/visibility/seen-' + process.argv[2]);
if (!/^[0-9a-f]{12}$/.test(process.argv[2] || '')) throw Error('Give the key printed by build.py');
const LOOK = `
  window.survey = async (part, parts, limit) => {
    const G = 8, N = 1024, buffer = gl.createFramebuffer(), depth = gl.createRenderbuffer(), color = gl.createRenderbuffer();
    // Ground reachable on foot from the gate.
    const key = (i, j) => i * 4096 + j, seen = new Set(), spots = [], first = world.spawn.map(v => Math.round(v / G)), todo = [[...first, ...world.spawn]];
    seen.add(key(...first));
    while (todo.length) {
      const [i, j, x, z] = todo.pop(); spots.push([x, z]);
      for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const k = key(i + a, j + b); if (seen.has(k) || i + a < 18 || i + a > 176 || j + b < 14 || j + b > 118) continue;
        const goal = [(i + a) * G, (j + b) * G], m = walker.move([x, z], goal[0] - x, goal[1] - z);
        if (Math.hypot(m[0] - goal[0], m[1] - goal[1]) > 5) continue;
        seen.add(k); todo.push([i + a, j + b, ...m]);
      }
    }
    const mine = spots.filter((_, i) => i % parts === part).slice(0, limit || 1e9), P = packed.pieces, bytes = P.length + 7 >> 3;
    gl.bindFramebuffer(gl.FRAMEBUFFER, buffer);
    gl.bindRenderbuffer(gl.RENDERBUFFER, depth); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, N, N); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, depth);
    gl.bindRenderbuffer(gl.RENDERBUFFER, color); gl.renderbufferStorage(gl.RENDERBUFFER, gl.RGBA8, N, N); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, color);
    alive = false;      // stop the game's own drawing
    const found = mine.map(() => new Uint8Array(bytes)), spare = [], open = [], yieldNow = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); });
    const collect = async least => { while (open.length > least) { const q = open[0]; if (!gl.getQueryParameter(q[0], gl.QUERY_RESULT_AVAILABLE)) { gl.flush(); await yieldNow(); continue; }
      if (gl.getQueryParameter(q[0], gl.QUERY_RESULT)) found[q[1]][q[2] >> 3] |= 1 << (q[2] & 7); spare.push(q[0]); open.shift(); } };
    const faces6 = [[[1,0,0],[0,1,0],[0,0,-1]], [[-1,0,0],[0,1,0],[0,0,1]], [[0,0,1],[0,1,0],[1,0,0]], [[0,0,-1],[0,1,0],[-1,0,0]], [[1,0,0],[0,0,1],[0,1,0]], [[1,0,0],[0,0,-1],[0,-1,0]]];
    gl.useProgram(depthOnly.program); gl.bindVertexArray(mesh); gl.viewport(0, 0, N, N); gl.colorMask(false, false, false, false); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    for (let s = 0; s < mine.length; s++) {
      const eye = [mine[s][0], world.eye + walker.floor(mine[s]), mine[s][1]]; gl.uniform3fv(depthOnly.at('eye'), eye);
      for (const [right, up, ahead] of faces6) {
        const flat = [ahead, ...[right, up].flatMap(a => [1, -1].map(k => ahead.map((v, i) => v + k * a[i])))];
        const near = P.map((c, i) => i).filter(i => flat.every(n => { const c = P[i]; return n[0]*(c[2]-eye[0]) + n[1]*(c[3]-eye[1]) + n[2]*(c[4]-eye[2]) + Math.abs(n[0])*c[5] + Math.abs(n[1])*c[6] + Math.abs(n[2])*c[7] >= 0; }));
        gl.uniform3fv(depthOnly.at('rightAxis'), right); gl.uniform3fv(depthOnly.at('upAxis'), up); gl.uniform3fv(depthOnly.at('ahead'), ahead); gl.uniform2f(depthOnly.at('focal'), 1, 1);
        gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT);
        for (let a = 0; a < near.length;) { let i = near[a]; if (P[i][8] > 0) { a++; continue; } let from = P[i][0], n = 0; while (a < near.length && P[near[a]][8] <= 0 && P[near[a]][0] === from + n) n += P[near[a++]][1]; gl.drawElements(gl.TRIANGLES, n, gl.UNSIGNED_INT, from * 4); }
        gl.depthMask(false);
        for (const i of near) {
          if (P[i][8] < 0) { found[s][i >> 3] |= 1 << (i & 7); continue; }
          if (found[s][i >> 3] >> (i & 7) & 1) continue;
          const q = spare.pop() || gl.createQuery(); gl.beginQuery(gl.ANY_SAMPLES_PASSED, q); gl.drawElements(gl.TRIANGLES, P[i][1], gl.UNSIGNED_INT, P[i][0] * 4); gl.endQuery(gl.ANY_SAMPLES_PASSED); open.push([q, s, i]);
        }
      }
      window.surveyed = s + 1; await collect(4000);
    }
    await collect(0);
    let t = ''; for (const f of found) t += String.fromCharCode(...f);
    return {spots: mine, total: spots.length, bytes, bits: btoa(t)};
  };
`;
const types = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.jpg': 'image/jpeg'};
const server = http.createServer((q, a) => {
  const name = q.url.split('?')[0], file = path.join(ROOT, name === '/' ? 'index.html' : name);
  if (!file.startsWith(ROOT) || !fs.existsSync(file)) { a.writeHead(404); return a.end(); }
  a.writeHead(200, {'content-type': types[path.extname(file)] || 'application/octet-stream'});
  if (/app\..*\.js$/.test(file)) { const js = fs.readFileSync(file, 'utf8'), end = js.lastIndexOf('  wake();\n}\nfunction wake() {}'); if (end < 0) throw Error('The page changed'); return a.end(js.slice(0, end) + LOOK + js.slice(end)); }
  fs.createReadStream(file).pipe(a);
});
server.listen(0, '127.0.0.1', async () => {
  process.env.PAGE = `http://127.0.0.1:${server.address().port}/`;
  const {launch} = require('../tests/browser.js'), b = await launch(), began = Date.now();
  try {
    const parts = 2, limit = Number(process.env.LIMIT) || 0;
    const all = await Promise.all([...Array(parts).keys()].map(async i => { const p = await b.page('?at=1', {calm: true, w: 640, h: 360}); await p.until('alive && window.survey', 40000); return p.run(`survey(${i}, ${parts}, ${limit})`); }));
    const bytes = all[0].bytes, squares = new Map();
    // A square keeps what is seen from every spot inside it or within one step of its edge.
    for (const {spots, bits} of all) { const raw = Buffer.from(bits, 'base64');
      spots.forEach(([x, z], s) => { const done = new Set(); for (const dx of [-9, 0, 9]) for (const dz of [-9, 0, 9]) { const k = Math.floor((x + dx) / 16) * 256 + Math.floor((z + dz) / 16); if (done.has(k)) continue; done.add(k);
        if (!squares.has(k)) squares.set(k, Buffer.alloc(bytes)); const t = squares.get(k); for (let i = 0; i < bytes; i++) t[i] |= raw[s * bytes + i]; } }); }
    const keys = [...squares.keys()].sort((a, b) => a - b), body = Buffer.concat(keys.map(k => squares.get(k)));
    let ones = 0; for (const v of body) for (let k = v; k; k &= k - 1) ones++;
    console.log(`${all.reduce((n, a) => n + a.spots.length, 0)} of ${all[0].total} spots, ${keys.length} squares, ${(ones / keys.length).toFixed(0)} of ${bytes * 8} pieces seen on average, ${Math.round((Date.now() - began) / 1000)} s`);
    if (!limit) { fs.writeFileSync(OUT + '.bin', body); fs.writeFileSync(OUT + '.json', JSON.stringify(keys)); }
  } catch (e) { console.error(e); process.exitCode = 1; }
  await b.close(); server.close(); process.exit();
});
