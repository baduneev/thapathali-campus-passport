// Checks the offline walk, build/walk/index.html, in a real browser.
//   node tests/walk.test.js           functional checks, run side by side
//   node tests/walk.test.js bench     60-second benchmark on this computer, run alone
const fs = require('node:fs'), os = require('node:os'), path = require('node:path'), assert = require('node:assert'), {pathToFileURL} = require('node:url');
process.env.PAGE = pathToFileURL(path.join(__dirname, '../build/walk/index.html')).href;
const {launch, sleep} = require('./browser.js'), mode = process.argv[2] || 'check';

const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
// Places are looked up by name, so adding one does not move the others.
const PLACES = JSON.parse(fs.readFileSync(path.join(__dirname, '../build/walk/world.json'), 'utf8')).places.map(p => p.name);
const place = name => { const i = PLACES.indexOf(name); assert(i >= 0, 'No place called ' + name); return i + 1; };
const checks = {
  async 'street view, gate evidence and pedestrian crossing'(b) {
    const p = await b.page('?at=1', {calm: true});
    await p.until('!flight && alive');
    assert(await p.run('realistic && !document.getElementById("look").disabled'), 'The realistic look did not start');
    assert(await p.run('photosUsed'), 'The photo textures did not load');
    await p.run('document.getElementById("look").click()');
    await p.until('!realistic');
    await p.run('document.getElementById("look").click()');
    await p.until('realistic');
    await p.run('document.getElementById("evidence").click()');
    await p.until('evidence');
    await p.run('document.getElementById("evidence").click()');
    await p.until('!evidence');
    await p.down('KeyW'); await p.until('at[1] < 859.2'); await p.up('KeyW');
    assert(await p.run('at[1] > 858'), 'vehicle gate let walker through');
    // The opening is four units wide. Let go on the exact frame, since polling from here overshoots on a busy computer.
    await p.run(`window.stopped = new Promise(ok => { const f = () => at[0] >= 732.55 ? (dispatchEvent(new KeyboardEvent('keyup', {code: 'KeyD', key: 'd'})), ok(1)) : requestAnimationFrame(f); f(); }); 1`);
    await p.down('KeyD'); await p.run('stopped'); await p.up('KeyD');
    assert(await p.run('at[0] < 736.5'), 'sidestep overshot the opening');
    await p.down('KeyW'); await p.until('at[1] < 840'); await p.up('KeyW');
    await p.down('KeyS'); await p.until('at[1] > 869'); await p.up('KeyS');
    assert.deepEqual(p.errors, []); await p.close();
  },
  async 'walk into each entrance and back out'(b) {
    for (const i of ["Teacher & staff canteen · entrance", "Robotics and Automation Center · entrance", "B Block · Courtyard wing · entrance", "B Block · Men's toilet", "B Block · Women's toilet", "D Block · entrance 1", "D Block · entrance 2", "E Block · entrance", "Materials lab · entrance 2", "Materials lab · entrance 1, Makerspace sign", "Canteen · entrance 1", "Canteen · entrance 2"].map(place)) {
      const p = await b.page('?at=' + i), from = await p.run('at');
      await p.down('KeyW'); await p.until('walker.door(at)');
      // Still holding W, the position must stay fixed across ten drawn frames, inside the recess.
      await p.until(`(async()=>{const a=[...at];for(let i=0;i<10;i++)await new Promise(requestAnimationFrame);return keys.has('f')&&Math.hypot(a[0]-at[0],a[1]-at[1])<.01&&!!walker.door(at)})()`);
      await p.up('KeyW');
      await p.until(`note.textContent.startsWith('Entrance only')`);
      assert(await p.run('high') > 12.5, 'did not step up');
      await p.down('KeyS'); await p.until('!walker.door(at)', 6000); await p.up('KeyS'); assert(dist(from, await p.run('at')) < 60);
      assert.deepEqual(p.errors, []); await p.close();
    }
  },
  async 'run at walls, turn and look with the mouse'(b) {
    const p = await b.page('?at=' + place("B Block · Civil")); const y = await p.run('yaw');
    await p.down('ArrowRight'); await p.until(`yaw > ${y + .3}`); await p.up('ArrowRight');
    await p.down('ShiftLeft'); await p.down('KeyW'); await sleep(2500); assert(await p.run('walker.clear(at)') > -.06);
    // Losing focus must not leave the walker running.
    await p.run(`dispatchEvent(new Event('blur'))`); const a = await p.run('at'); await sleep(300); assert.deepEqual(await p.run('at'), a);
    const v = await p.run('[yaw,pitch]');
    for (const [type, x] of [['mousePressed', 600], ['mouseMoved', 700], ['mouseReleased', 700]]) await p.cmd('Input.dispatchMouseEvent', {type, x, y: 360, button: 'left', buttons: 1, clickCount: 1});
    assert.notDeepEqual(await p.run('[yaw,pitch]'), v); assert.deepEqual(p.errors, []);
  },
  async 'keyboard-only place list, jump, pointer and overview'(b) {
    const p = await b.page('?at=1');
    await p.press('KeyM'); await p.until('sheet.open'); assert.equal(await p.run('document.activeElement === rows[0]'), true);
    await p.press('Escape'); await p.until('!sheet.open'); assert.equal(await p.run('document.activeElement.id'), 'view');
    for (let i = 0; i < await p.run('rows.length'); i++) {
      await p.run(`openPlaces(); rows[${i}].click(); jump.click()`); await sleep(120);
      assert(await p.run('walker.clear(at) > 0 && !sheet.open'));
    }
    await p.run(`openPlaces(); rows[${place('Library') - 1}].click(); aim.click()`); await p.until(`!guide.hidden && aimName.textContent === 'Library' && aimFar.textContent.includes('straight line')`);
    await p.run(`$('stop').click()`); assert(await p.run('guide.hidden'));
    await p.run('sky.click()'); await p.until('overview && !flight'); await p.press('KeyW', 200); await p.until('!overview && !flight'); assert.deepEqual(p.errors, []);
  },
  async 'opening flight can be skipped, reduced motion has none'(b) {
    const [p, q] = await Promise.all([b.page(), b.page('', {calm: true})]);
    assert.equal(await q.run('flight'), null);
    await p.press('KeyW', 100); assert.equal(await p.run('flight'), null); assert.deepEqual([...p.errors, ...q.errors], []);
  },
  async 'touch pad walks, a cancelled touch stops, layout fits'(b) {
    for (const [w, h] of [[375, 812], [812, 375]]) {
      const p = await b.page('?at=' + place("D Block · entrance 1"), {w, h, mobile: true}), r = await p.run(`(r=>[r.x+r.width/2,r.y+r.height/2])($('stick').getBoundingClientRect())`), from = await p.run('at');
      const finger = y => [{x: r[0], y}];
      await p.cmd('Input.dispatchTouchEvent', {type: 'touchStart', touchPoints: finger(r[1])});
      await p.cmd('Input.dispatchTouchEvent', {type: 'touchMove', touchPoints: finger(r[1] - 50)}); 
      await p.until(`Math.hypot(at[0] - ${from[0]}, at[1] - ${from[1]}) > 4`);
      await p.cmd('Input.dispatchTouchEvent', {type: 'touchCancel', touchPoints: []}); await sleep(100);
      const a = await p.run('at'); await sleep(300); assert.deepEqual(await p.run('at'), a, 'kept walking after cancel');
      const bad = await p.run(`['where','map','bar','stick'].map(i=>[i,$(i).getBoundingClientRect()]).flatMap(([i,a],k,all)=>[
        ...(a.left<0||a.top<0||a.right>innerWidth||a.bottom>innerHeight?[i+' off screen']:[]),
        ...all.slice(k+1).filter(([,b])=>a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom).map(([j])=>i+' over '+j)])`);
      assert.deepEqual(bad, []);
      await p.run('openPlaces()'); assert(await p.run('sheet.getBoundingClientRect().right <= innerWidth')); assert.deepEqual(p.errors, []); await p.close();
    }
  },
  async 'lost graphics context keeps the map and list'(b) {
    const p = await b.page('?at=1');
    await p.run(`view.getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()`); await p.until(`!$('fail').hidden`);
    await p.run(`$('fail').lastChild.click()`);
    assert(await p.run("sheet.open && jump.disabled && rows.length === world.places.length && world.places.at(-1).name === 'Badminton court' && world.places[25].name === 'Study shelter' && world.places[26].name === 'Bike parking' && world.places[27].name === 'Car parking' && world.places[28].name === 'E Block · back yard' && world.places[29].name === 'Gold statue and pool' && world.places[31].name === 'Bamboo shelter' && world.places[32].name === 'Brick pavilion' && world.places[33].name === 'Saraswati Temple' && world.places[35].name === 'Wall paintings · engineers'"));
  },
};
(async () => {
  const jobs = [];
  if (mode === 'bench') jobs.push(async () => {
    const b = await launch();
    try {
      const p = await b.page('?bench'); await p.until('$("bench").dataset.done', 80000);
      const r = JSON.parse(await p.run('$("bench").dataset.done')); console.log(os.cpus()[0].model.trim(), Math.round(os.totalmem() / 2 ** 30) + ' GB RAM', r);
    } finally { await b.close(); }
  });
  else {
    jobs.push(async () => {
      const b = await launch();
      try {
        const done = await Promise.allSettled(Object.entries(checks).map(([, f]) => f(b)));
        Object.keys(checks).forEach((n, i) => { console.log(done[i].status === 'fulfilled' ? 'PASS' : 'FAIL', n, done[i].reason?.stack || ''); if (done[i].reason) process.exitCode = 1; });
      } finally { await b.close(); }
    });
    jobs.push(async () => {
      const b = await launch(['--disable-3d-apis']);
      try { const p = await b.page(); assert.equal(await p.run('near.textContent'), '3D view unavailable'); await p.run(`$('fail').lastChild.click()`); assert(await p.run('sheet.open')); console.log('PASS no WebGL still offers the map and list'); }
      catch (e) { console.log('FAIL no WebGL', e.stack); process.exitCode = 1; } finally { await b.close(); }
    });
  }
  await Promise.all(jobs.map(j => j()));
})().catch(e => { console.error(e); process.exitCode = 1; });
