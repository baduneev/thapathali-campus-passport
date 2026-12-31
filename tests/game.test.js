// Plays the public game in headless Chrome.   node tests/game.test.js [address] [folder for screenshots]
// Without an address it serves dist/campus-passport on this computer only.
const http = require('node:http'), fs = require('node:fs'), path = require('node:path'), assert = require('node:assert');
const ROOT = path.join(__dirname, '../dist/campus-passport'), [, , given, shots] = process.argv;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const types = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml'};
const server = http.createServer((q, a) => {
  const file = path.join(ROOT, q.url.split('?')[0] === '/' ? 'index.html' : decodeURIComponent(q.url.split('?')[0]));
  if (!file.startsWith(ROOT) || !fs.existsSync(file) || (q.headers.referer?.includes('broken') && file.includes('faces.'))) { a.writeHead(404); return a.end(); }
  if (q.headers.referer?.includes('slowgpu') && path.basename(file).startsWith('app.')) {
    a.writeHead(200, {'content-type':'text/javascript'});
    return a.end(fs.readFileSync(file,'utf8').replace('const chip = readClock();','const chip = 75;'));
  }
  if (q.headers.referer?.includes('noworker') && path.basename(file).startsWith('app.')) {
    a.writeHead(200, {'content-type':'text/javascript'});
    return a.end(fs.readFileSync(file,'utf8').replace('worker = new Worker(', "throw Error('Workers unavailable');worker = new Worker("));
  }
  if (q.headers.referer?.includes('nochip') && path.basename(file).startsWith('app.')) {
    a.writeHead(200, {'content-type':'text/javascript'});
    return a.end(fs.readFileSync(file,'utf8').replace('const chip = readClock();','const chip = 0;'));
  }
  a.writeHead(200, {'content-type': types[path.extname(file)] || 'application/octet-stream'}); fs.createReadStream(file).pipe(a);
});
(async () => {
  const local = !given || given === 'local';
  if (local) await new Promise(r => server.listen(0, '127.0.0.1', r));
  process.env.PAGE = local ? `http://127.0.0.1:${server.address().port}/` : given;
  const {launch} = require('./browser.js');
  const shot = async (p, name) => { if (shots) { await sleep(700); const r = await p.cmd('Page.captureScreenshot', {format: 'png'}); fs.writeFileSync(path.join(shots, name + '.png'), Buffer.from(r.data, 'base64')); } };
  const phones = sizes => async b => {
      for (const [w, h] of sizes) {
        const p = await b.page('', {w, h, mobile: true}); await p.until('typeof game === "object"'); await p.run('game.done.clear()'); await p.cmd('Page.reload'); await sleep(400); await p.until('alive && !play.hidden', 40000);
        assert(await p.run('welcome.getBoundingClientRect().height <= innerHeight && welcome.scrollHeight <= welcome.clientHeight + 1 && welcome.getBoundingClientRect().left >= 0'), 'welcome ' + w); await shot(p, 'phone-welcome-' + w);
        await p.run('play.click()'); await p.until('!flight && !overview && !quest.hidden');         await shot(p, 'phone-play-' + w);
        const layout = () => p.run(`['where','map','bar','stick','quest','guide','help'].map(i=>[i,$(i).getBoundingClientRect()]).flatMap(([i,a],k,all)=>[
          ...($(i).checkVisibility()&&(a.left<0||a.top<0||a.right>innerWidth||a.bottom>innerHeight)?[i+' off screen']:[]),
          ...all.slice(k+1).filter(([,b])=>a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom).map(([j])=>i+' over '+j)])`);
        assert.deepEqual(await layout(), [], w + '×' + h);
        assert.deepEqual(await p.run(`[...document.querySelectorAll('button,select')].filter(e=>e.checkVisibility()&&e.getBoundingClientRect().height<44).map(e=>e.id||e.textContent)`), [], 'small buttons ' + w);
        await p.run('answers.children[0].click()'); await sleep(200); await shot(p, 'phone-stamp-' + w);
        assert(await p.run(`(()=>{const s=$('stamped'),r=quest.getBoundingClientRect(),x=s.offsetLeft,y=s.offsetTop;return x+s.offsetWidth<=r.left||y+s.offsetHeight<=r.top||x>=r.right})()`), 'the stamp covers the answer ' + w);
        await p.run('answers.firstElementChild.click()'); await sleep(200); assert(await p.run('help.checkVisibility() && guide.checkVisibility()')); assert.deepEqual(await layout(), [], 'walking ' + w + '×' + h);
        await p.run('passport.click()'); assert(await p.run('book.open && book.getBoundingClientRect().right <= innerWidth && pages.scrollWidth <= pages.clientWidth')); await shot(p, 'phone-book-' + w);
        assert.deepEqual(p.errors, []); await p.close();
      }
    };
  const checks = {
    'phone upright: fits and nothing overlaps': phones([[375, 812], [360, 640], [320, 568]]),
    'phone sideways and tablet: fits and nothing overlaps': phones([[812, 375], [740, 360], [915, 412], [768, 1024], [1180, 820]]),
    async 'whole game: welcome, ten stamps, finish, saved, start again'(b) {
      const p = await b.page(); await p.until('alive && !play.hidden', 40000);
      assert(await p.run('welcome.open && realistic && photosUsed')); await shot(p, 'welcome');
      await p.run('play.click()'); await p.until('!flight && !overview && !quest.hidden'); await shot(p, 'first');
      assert.equal(await p.run('questName.textContent'), 'Main gate');
      await p.press('Digit2'); assert(await p.run('answers.children[1].disabled && game.done.size === 0'), 'a wrong answer must not stamp');
      await p.press('Digit1'); assert.equal(await p.run('game.done.size'), 1); await shot(p, 'stamped');
      await p.press('Digit1'); assert(await p.run('quest.hidden && target.id === "emblem" && !guide.hidden'));
      for (let i = 1; i < 10; i++) {
        await p.run(`{const s=STOPS[${i}],d=[s.anchor[0]-s.at[0],s.anchor[2]-s.at[1]];at=[...s.at];yaw=Math.atan2(d[0],-d[1]);pitch=s.pitch??.04;high=world.eye+walker.floor(at);wake()}`);
        await p.until(`!quest.hidden && questName.textContent === STOPS[${i}].name`); await shot(p, 'stop-' + i);
        await p.run(`answers.children[STOPS[${i}].right].click()`); assert.equal(await p.run('game.done.size'), i + 1);
        await p.run('answers.firstElementChild.click()');
      }
      await p.until('book.open'); assert.equal(await p.run('bookTitle.textContent'), 'Passport complete'); await shot(p, 'finish');
      await p.cmd('Page.reload'); await sleep(500); await p.until('typeof game !== "undefined" && alive && !play.hidden', 40000);
      assert.equal(await p.run('game.done.size'), 10); assert.equal(await p.run('play.textContent'), 'Walk again');
      await p.run('play.click()'); await p.until('!flight && !overview'); await p.press('KeyP'); await p.until('book.open');
      await p.run('again.click()'); assert.equal(await p.run('game.done.size'), 10, 'must ask first');
      await p.run('again.click()'); assert.equal(await p.run('game.done.size'), 0); assert.deepEqual(p.errors, []); await p.close();
    },
    async 'every stop can be walked to from the gate, and none is inside a wall'(b) {
      const p = await b.page('?at=1');
      const lost = await p.run(`(()=>{const S=6,seen=new Set(),key=(x,z)=>Math.round(x/S)+','+Math.round(z/S),todo=[[...world.spawn]];seen.add(key(...world.spawn));
        const found=new Set();while(todo.length){const a=todo.pop();for(const s of STOPS)if(Math.hypot(a[0]-s.at[0],a[1]-s.at[1])<REACH)found.add(s.id);
        for(const [x,z] of [[S,0],[-S,0],[0,S],[0,-S]]){const n=[a[0]+x,a[1]+z],k=key(...n);if(seen.has(k)||n[0]<150||n[0]>1390||n[1]<130||n[1]>930)continue;
          const m=walker.move(a,x,z);if(Math.hypot(m[0]-n[0],m[1]-n[1])>1.500)continue;seen.add(k);todo.push(m);}}
        return STOPS.filter(s=>!found.has(s.id)||walker.clear(s.at)<=0).map(s=>s.id)})()`);
      assert.deepEqual(lost, []); await p.close();
    },
    async 'every triangle belongs to one piece, and standing still is always at full sharpness'(b) {
      const js = fs.readFileSync(path.join(ROOT, 'data', fs.readdirSync(path.join(ROOT, 'data')).find(f => /^app\..*js$/.test(f))), 'utf8');
      const pack = JSON.parse(js.match(/const packed = (\{.*\});/)[1]); let next = 0;
      for (const [start, count] of pack.pieces) { assert.equal(start, next); next += count; }
      assert.equal(next, pack.leaves[0] + pack.leaves[1]);
      const p = await b.page('?at=1'); await p.until('alive'); await sleep(600); const full = await p.run('view.width'); assert.equal(full, 1280);
      await p.down('KeyS'); await sleep(1500); await p.up('KeyS'); await p.until('sharpness === 1'); assert.equal(await p.run('view.width'), full); assert(await p.run('realistic')); assert.deepEqual(p.errors, []); await p.close();
    },
    async 'walk in with real keys and get the first stamp prompt again after leaving'(b) {
      const p = await b.page('?at=1', {calm: true}); await p.until('!quest.hidden');
      await p.down('KeyS'); await sleep(600); await p.up('KeyS'); const z = await p.run('at[1]'); assert(z > 902, 'S did not walk back');
      await p.press('KeyP'); await p.until('book.open'); await p.press('Escape'); await p.until('!book.open');
      await p.press('KeyM'); await p.until('sheet.open'); assert(!(await p.run('list.textContent')).toLowerCase().includes('toilet')); assert.deepEqual(p.errors, []); await p.close();
    },
  };
  if (local) checks['Night keeps Realistic through sustained slow frames and manual switching'] = async b => {
    const p = await b.page('?at=1&light=night&slowgpu',{calm:true,w:800,h:520});
    await p.until("alive && realistic && lighting.value==='night'");
    // Simulate a sustained 12.5 fps while turning, even on a fast test GPU.
    await p.run(`window.realRAF = window.requestAnimationFrame.bind(window);
      window.slowFrames=0; window.testStart=performance.now();
      window.requestAnimationFrame=cb=>realRAF(()=>cb(testStart + 80*(++slowFrames)));0`);
    await p.down('ArrowRight');
    try { await p.until('slowFrames>=125',40000); assert(await p.run('sharpness<=.61'), 'Did not exercise the slowest motion setting'); }
    finally { await p.up('ArrowRight'); }
    await p.until('!queued && sharpness===1');
    await p.run('window.requestAnimationFrame=realRAF;0');
    assert(await p.run("realistic && !lighting.disabled && lighting.value==='night' && $('look').getAttribute('aria-pressed')==='true'"),'Slow frames forced Night out of Realistic');
    await p.run("$('look').click()");
    assert(await p.run('!realistic && lighting.disabled'));
    await p.run("$('look').click()");
    await p.until("realistic && !lighting.disabled && lighting.value==='night' && !queued");
    assert.equal(await p.run("view.getContext('webgl2').getError()"),0);
    assert.deepEqual(p.errors,[]);await p.close();
  };
  if (local) checks['texture fallback works without workers'] = async b => {
    const p=await b.page('?at=1&noworker',{calm:true});
    await p.until('alive && realistic && photosUsed');
    assert.equal(await p.run("view.getContext('webgl2').getError()"),0);
    assert.deepEqual(p.errors,[]); await p.close();
  };
  if (local) checks['weak phones draw fewer pixels, phones limited to 30 frames keep full sharpness'] = async b => {
    // The pretend clock gives each frame a length that depends on how sharp the last one was.
    for (const [name, cost, right] of [['limited', '1000/30', 's => s === 1'], ['weak', 'sharpness > .5 ? 50 : 1000/30', 's => s < .5'], ['very weak', '400', 's => s < .5']]) {
      const p = await b.page('?at=1&nochip', {w: 360, h: 640, mobile: true, calm: true}); await p.until('alive && !quest.hidden');
      await p.run(`window.realRAF = requestAnimationFrame.bind(window); window.n = 0; window.t = performance.now(); window.requestAnimationFrame = cb => realRAF(() => { n++; t += ${cost}; cb(t); }); keys.add('tr'); wake(); 0`);
      await p.until('n >= 260', 30000); const sharp = await p.run('sharpness'); assert(eval(right)(sharp), name + ' ended at ' + sharp); assert.deepEqual(p.errors, []); await p.close();
    }
  };
  checks['losing the graphics brings the visitor back to the same spot, but never in a loop'] = async b => {
    const lose = () => p.run("setTimeout(() => view.getContext('webgl2').getExtension('WEBGL_lose_context').loseContext(), 50); window.old = true; 0");
    const p = await b.page('', {w: 390, h: 844, mobile: true}); await p.until('alive && !play.hidden', 40000); await p.run('play.click()'); await p.until('!flight && !overview');
    await p.run("lighting.value = 'golden'; at = [716.5, 859.1]; yaw = .5; wake()"); await sleep(300); await lose();
    await p.until('typeof game === "object" && !window.old && alive', 40000);
    assert(await p.run("!welcome.open && game.playing && at[0] === 716.5 && at[1] === 859.1 && yaw === .5 && lighting.value === 'golden'"));
    await lose(); await p.until(`!$('fail').hidden`); assert.deepEqual(p.errors, []); await p.close();
  };
  checks['two thumbs walk and look together, and buttons clear a notch'] = async b => {
    const p = await b.page('?at=1', {w: 844, h: 390, mobile: true}); await p.until('alive');
    await p.cmd('Emulation.setSafeAreaInsetsOverride', {insets: {top: 0, left: 47, right: 47, bottom: 21}}); await sleep(200);
    assert(await p.run(`['where','map','bar','stick'].every(i => { const r = $(i).getBoundingClientRect(); return r.left >= 47 && innerWidth - r.right >= 47 && innerHeight - r.bottom >= 21; })`));
    const [x, y] = await p.run(`(() => { const r = $('stick').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`);
    const finger = (type, ...points) => p.cmd('Input.dispatchTouchEvent', {type, touchPoints: points.map(([id, x, y]) => ({id, x, y}))});
    await finger('touchStart', [1, x, y]); await finger('touchMove', [1, x, y + 50]); await sleep(300); await finger('touchStart', [1, x, y + 50], [2, 500, 150]);
    for (let i = 1; i <= 8; i++) { await finger('touchMove', [1, x, y + 50], [2, 500 - i * 8, 150]); await sleep(20); }
    assert(await p.run('at[1] > 905 && yaw > .2')); await finger('touchEnd'); await sleep(600);
    const still = await p.run('at'); await sleep(200); assert.deepEqual(await p.run('at'), still); assert.deepEqual(p.errors, []); await p.close();
  };
  checks['worker textures, idle overview and return to walking'] = async b => {
    const p=await b.page('?at=1');
    await p.until('alive && realistic && photosUsed');
    assert(await p.run("performance.getEntriesByType('resource').some(e=>e.name.includes('/layers.'))"));
    await p.run("sky.click()");
    await p.until('overview && !flight && sharpness===1 && !queued');
    await p.run("window.idleDraws=0; const ctx=view.getContext('webgl2');const paint=ctx.clear.bind(ctx);ctx.clear=(...args)=>{window.idleDraws++;return paint(...args)};0");
    await sleep(550);
    assert.equal(await p.run('window.idleDraws'),0);
    await p.run("lighting.value='golden';lighting.onchange()");
    await p.until('window.idleDraws>0');
    await p.run("sky.click()");
    await p.until('!overview && !flight');
    assert.equal(await p.run("view.getContext('webgl2').getError()"),0);
    assert.deepEqual(p.errors,[]);await p.close();
  };
  checks['exploring asks nothing until a stamp is chosen from the passport'] = async b => {
    const p = await b.page('', {calm: true}); await p.until('alive && !play.hidden', 40000);
    await p.run('roam.click()'); await p.until('!flight && !overview'); await sleep(500);
    assert(await p.run('quest.hidden && !game.playing')); await p.press('Digit1'); assert.equal(await p.run('game.done.size'), 0);
    await p.press('KeyP'); await p.until('book.open'); await p.run('pages.children[0].firstChild.click()'); await p.until('!book.open && !quest.hidden');
    assert(await p.run('game.playing && target.id === "gate"')); assert.deepEqual(p.errors, []); await p.close();
  };
  checks['questions wait in the overview, held keys keep the fact on screen, the clock counts walking only'] = async b => {
    const time = () => p.run("dispatchEvent(new Event('pagehide')), JSON.parse(localStorage.getItem(SAVE)).seconds");
    const p = await b.page('?at=1'); await p.until('alive && !quest.hidden', 40000);
    await sleep(2500); assert.equal(await time(), 0, 'standing still was counted');
    await p.run('sky.click()'); await p.until('overview && !flight'); assert(await p.run('quest.hidden')); await p.press('Digit1'); assert.equal(await p.run('game.done.size'), 0);
    await p.run('sky.click()'); await p.until('!overview && !flight && !quest.hidden');
    await p.run("for (let i = 0; i < 6; i++) dispatchEvent(new KeyboardEvent('keydown', {code: 'Digit1', repeat: i > 0, bubbles: true}))");
    assert(await p.run('game.done.size === 1 && !quest.hidden && questText.textContent === STOPS[0].fact'), 'the fact was skipped');
    await p.down('KeyS'); await sleep(2600); await p.up('KeyS'); const walked = await time(); assert(walked >= 1 && walked <= 3, 'walking counted ' + walked + ' s');
    await p.run('STOPS.slice(1, 9).forEach(s => game.done.add(s.id)); at = [...STOPS[9].at]; high = world.eye + walker.floor(at); wake()'); await p.until('!quest.hidden && questName.textContent === STOPS[9].name');
    await p.run('answers.children[STOPS[9].right].click()'); const end = await time(); await p.down('KeyS'); await sleep(2200); await p.up('KeyS');
    assert.equal(await time(), end, 'the clock ran on after the last stamp'); assert.deepEqual(p.errors, []); await p.close();
  };
  checks['Space and the Jump button clear a planter, and walking does not'] = async b => {
    const [x, z, d, c, s] = [1111, 550, 5, .4430712, -.8964864], out = d + 8;
    const place = p => p.run(`at = [${x} + ${s} * ${out}, ${z} - ${c} * ${out}]; yaw = Math.atan2(${-s}, ${-c}); pitch = -.1; velocity = [0, 0]; high = world.eye + walker.floor(at); wake()`);
    const across = p => p.run(`(at[0] - ${x}) * ${-s} + (at[1] - ${z}) * ${c}`);
    const p = await b.page('?at=1', {calm: true}); await p.until('alive'); await place(p); await sleep(200);
    await p.down('KeyW'); await sleep(1200); assert(await across(p) < -d, 'walked through the planter');
    await p.press('Space'); await p.until(`(at[0] - ${x}) * ${-s} + (at[1] - ${z}) * ${c} > ${d + 3}`, 6000); await p.up('KeyW');
    await p.until('!airborne && !queued'); assert(await p.run('feet < 2 && Math.abs(high - world.eye - feet) < .02'), 'did not land');
    // On the spot: up and back down, once for a held key.
    await p.run(`window.peak = 0; const real = walker.floor; walker.floor = (...a) => { peak = Math.max(peak, feet); return real(...a); }; 0`);
    await p.run("for (let i = 0; i < 5; i++) view.dispatchEvent(new KeyboardEvent('keydown', {code: 'Space', repeat: i > 0, bubbles: true}))");
    await p.until('airborne'); await p.until('!airborne'); await sleep(300); const peak = await p.run('peak'), still = await p.run('airborne');
    assert(peak > 4.5 && peak < 6 && !still, 'jump height ' + peak); assert.deepEqual(p.errors, []); await p.close();
    const t = await b.page('?at=1', {w: 375, h: 812, mobile: true, calm: true}); await t.until('alive');
    const [bx, by] = await t.run(`(() => { const r = $('hop').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`);
    await t.cmd('Input.dispatchTouchEvent', {type: 'touchStart', touchPoints: [{x: bx, y: by}]}); assert(await t.run('airborne'), 'the Jump button does nothing');
    await t.cmd('Input.dispatchTouchEvent', {type: 'touchEnd', touchPoints: []}); await t.until('!airborne'); assert.deepEqual(t.errors, []); await t.close();
  };
  checks['jumping to a place while running lands exactly there'] = async b => {
    const p = await b.page('?at=1', {calm: true}); await p.until('alive');
    await p.down('ShiftLeft'); await p.down('KeyS'); await sleep(400); await p.press('KeyM'); await p.until('sheet.open'); await p.up('KeyS'); await p.up('ShiftLeft');
    await p.run('rows[0].click(); jump.click()'); await sleep(600); assert.deepEqual(await p.run('at'), await p.run('world.places[0].at')); await p.close();
  };
  checks['pressing Start does not freeze the picture'] = async first => {
    let worst = 1e9;      // the better of two tries, because other programs can also hold up a frame. Each needs a fresh browser, like a new visitor.
    for (let k = 0; k < 2 && worst > 90; k++) {
      const b = k ? await launch() : first, p = await b.page(); await p.until('alive && !play.hidden', 40000); await sleep(1200);
      worst = Math.min(worst, await p.run(`(async () => { let last = performance.now(), max = 0, n = 0; play.click(); await new Promise(r => { const f = () => { const t = performance.now(); max = Math.max(max, t - last); last = t; ++n < 60 ? requestAnimationFrame(f) : r(); }; requestAnimationFrame(f); }); return max; })()`));
      await p.close(); if (k) await b.close();
    }
    assert(worst <= 90, 'longest gap ' + Math.round(worst) + ' ms');
  };
  if (local) checks['a failed download explains itself'] = async b => {
    const p = await b.page('?broken'); await p.until(`!$('fail').hidden`);
    assert(await p.run(`!welcome.open && $('fail').textContent.includes('did not load')`)); await p.close();
  };
  let ok = true;
  // Each check has its own browser, so saved stamps never leak between them.
  const run = async ([n, f]) => { const b = await launch(); try { await f(b); console.log('PASS', n); } catch (e) { ok = false; console.log('FAIL', n, e.stack); } finally { await b.close(); } };
  const queue = Object.entries(checks).filter(([name])=>(!process.env.NIGHT_ONLY || name.startsWith('Night ')) && (!process.env.CHECK || name.startsWith(process.env.CHECK)));      // three browsers at a time, so the computer is not overloaded
  await Promise.all([1, 2, 3].map(async () => { while (queue.length) await run(queue.shift()); }));
  server.close(); process.exitCode = ok ? 0 : 1;
})().catch(e => { console.error(e); process.exit(1); });
