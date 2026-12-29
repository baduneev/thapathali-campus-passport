// Compares the picture with and without the visibility lists at random walkable spots. Squares that hide something visible
// are written to seen-<key>.skip.json. build.py then leaves them out, so everything is drawn there.
//   node tools/seen_check.js <key> [first seed] [browsers]      about a minute
const http = require('node:http'), fs = require('node:fs'), path = require('node:path');
const ROOT = path.join(__dirname, '../dist/campus-passport'), [, , key, seed = '7', many = '3'] = process.argv;
const SKIP = path.join(__dirname, `../assets/visibility/seen-${key}.skip.json`);
if (!/^[0-9a-f]{12}$/.test(key || '')) throw Error('Give the key of the survey');
const LOOK = `
  window.compare = async (seed, ms) => {
    alive = false; cancelAnimationFrame(ambientTimer);
    const W = 960, H = 540, A = new Uint8Array(W * H * 4), B = new Uint8Array(W * H * 4), keep = [...squares], pts = world.places.map(p => [...p.at]).concat([[430, 868], [1100, 890], [480, 890]]);
    const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, bad = {}, end = performance.now() + ms; let views = 0, mapped = 0;
    const shoot = b => { lastView = null; quality = 1; draw(); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, null); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, b); };
    overview = false; flight = null;
    while (performance.now() < end) {
      let q = [...pts[Math.floor(rnd() * pts.length)]];
      for (let k = 0; k < 50; k++) { const a = rnd() * 6.283; q = walker.move(q, Math.cos(a) * 8, Math.sin(a) * 8); }
      at = q; yaw = rnd() * 6.283; pitch = (rnd() - .45) * .5; high = world.eye + walker.floor(at); shot = standing();
      shoot(A); views++; if (known === null) continue;
      mapped++; squares.clear(); shoot(B); for (const [k, v] of keep) squares.set(k, v);
      let n = 0; for (let i = 0; i < A.length; i += 4) if (Math.abs(A[i] - B[i]) + Math.abs(A[i + 1] - B[i + 1]) + Math.abs(A[i + 2] - B[i + 2]) > 36) n++;
      if (n > 12) { const k = Math.floor(at[0] / 16) * 256 + Math.floor(at[1] / 16); bad[k] = Math.max(bad[k] || 0, n); }
      if (views % 8 === 0) await new Promise(r => setTimeout(r));
    }
    return {views, mapped, bad};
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
  const {launch} = require('../tests/browser.js'), b = await launch();
  try {
    const all = await Promise.all([...Array(Number(many)).keys()].map(async i => { const p = await b.page('?at=1', {calm: true, w: 960, h: 540}); await p.until('alive && window.compare', 40000); return p.run(`compare(${Number(seed) + i * 101}, 45000)`); }));
    const bad = Object.assign({}, ...all.map(r => r.bad)), skip = new Set(fs.existsSync(SKIP) ? JSON.parse(fs.readFileSync(SKIP, 'utf8')) : []);
    // Neighbours share the same narrow view, so they are left out as well.
    for (const k of Object.keys(bad).map(Number)) for (const dx of [-256, 0, 256]) for (const dz of [-1, 0, 1]) skip.add(k + dx + dz);
    if (Object.keys(bad).length) fs.writeFileSync(SKIP, JSON.stringify([...skip].sort((a, b) => a - b)));
    console.log(`${all.reduce((n, r) => n + r.views, 0)} views, ${all.reduce((n, r) => n + r.mapped, 0)} using the lists, ${Object.keys(bad).length} squares hid something`, bad, `${skip.size} squares now draw everything`);
  } catch (e) { console.error(e); process.exitCode = 1; }
  await b.close(); server.close(); process.exit();
});
