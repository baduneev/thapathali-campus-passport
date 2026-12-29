// Drives a page in a separate headless Chrome or Edge with real key, mouse and touch events. No packages needed.
// Set CHROME to the browser's path if it is not found. PAGE holds the address to open.
const {spawn} = require('node:child_process'), fs = require('node:fs'), os = require('node:os'), path = require('node:path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const chrome = process.env.CHROME || ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find(p => fs.existsSync(p));

async function launch(extra = []) {
  if (!chrome) throw Error('Set CHROME to a Chrome or Edge executable');
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'walk-qa-'));
  const child = spawn(chrome, ['--headless=new', '--remote-debugging-port=0', '--no-first-run', '--no-default-browser-check',
    '--window-size=1280,720',
    '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--user-data-dir=' + profile, ...extra, 'about:blank'], {stdio: ['ignore', 'ignore', 'pipe']});
  const url = await new Promise((ok, no) => {
    let text = ''; const timer = setTimeout(() => no(Error('Chrome did not start')), 20000);
    child.stderr.on('data', d => { text += d; const m = text.match(/ws:\/\/\S+/); if (m) { clearTimeout(timer); ok(m[0]); } });
  });
  const ws = new WebSocket(url), calls = new Map(), pages = new Map(); let id = 0;
  await new Promise(r => ws.onopen = r);
  ws.onmessage = e => {
    const m = JSON.parse(e.data);
    if (m.id) { const [ok, no] = calls.get(m.id); calls.delete(m.id); m.error ? no(Error(m.error.message)) : ok(m.result); }
    else pages.get(m.sessionId)?.(m);
  };
  const send = (method, params = {}, sessionId) => new Promise((ok, no) => { calls.set(++id, [ok, no]); ws.send(JSON.stringify({id, method, params, sessionId})); });
  return {
    async page(search = '', {w = 1280, h = 720, mobile = false, calm = false} = {}) {
      const {targetId} = await send('Target.createTarget', {url: 'about:blank', newWindow: true});
      const {sessionId} = await send('Target.attachToTarget', {targetId, flatten: true});
      const errors = [], cmd = (m, p) => send(m, p, sessionId);
      pages.set(sessionId, m => {
        if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
        if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map(a => a.description || a.value).join(' '));
      });
      await cmd('Runtime.enable'); await cmd('Page.enable');
      await cmd('Emulation.setDeviceMetricsOverride', {width: w, height: h, deviceScaleFactor: 1, mobile});
      await cmd('Emulation.setFocusEmulationEnabled', {enabled: true});
      if (mobile) await cmd('Emulation.setTouchEmulationEnabled', {enabled: true, maxTouchPoints: 5});
      if (calm) await cmd('Emulation.setEmulatedMedia', {features: [{name: 'prefers-reduced-motion', value: 'reduce'}]});
      await cmd('Page.navigate', {url: process.env.PAGE + search});
      const run = async expression => {
        const r = await cmd('Runtime.evaluate', {expression, returnByValue: true, awaitPromise: true});
        if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
        return r.result.value;
      };
      const until = async (test, ms = 15000) => { for (const end = Date.now() + ms; Date.now() < end; await sleep(60)) if (await run(test).catch(() => false)) return; throw Error('Timed out: ' + test); };
      await until(`typeof near !== 'undefined' && near.textContent !== 'Loading…'`);
      const key = (type, code) => cmd('Input.dispatchKeyEvent', {type, code, key: code === 'Escape' ? 'Escape' : code, windowsVirtualKeyCode: {Escape: 27, Enter: 13, Tab: 9}[code] || 0});
      return {cmd, run, close: () => send('Target.closeTarget', {targetId}), until, errors,
        press: async (code, ms = 40) => { await key('keyDown', code); await sleep(ms); await key('keyUp', code); },
        down: code => key('keyDown', code), up: code => key('keyUp', code),
        shot: async file => fs.writeFileSync(file, Buffer.from((await cmd('Page.captureScreenshot', {format: 'png'})).data, 'base64'))};
    },
    async close() { await Promise.race([send('Browser.close').catch(() => {}),sleep(800)]); await new Promise(r => child.exitCode === null ? child.once('exit', r) : r());
      child.stderr.destroy(); await sleep(300); try { fs.rmSync(profile, {recursive: true, force: true, maxRetries: 5}); } catch {} }};
}

module.exports = {launch, sleep};
