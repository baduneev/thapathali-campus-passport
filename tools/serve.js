// Shows the built game on this computer only.   node tools/serve.js [port]
const http = require('node:http'), fs = require('node:fs'), path = require('node:path');
const ROOT = path.join(__dirname, '../dist/campus-passport'), port = Number(process.argv[2]) || 8000;
const types = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml'};
if (!fs.existsSync(path.join(ROOT, 'index.html'))) { console.error('No game yet. Run: python build.py'); process.exit(1); }
http.createServer((q, a) => {
  const name = q.url.split('?')[0], file = path.join(ROOT, name === '/' ? 'index.html' : name);
  if (!file.startsWith(ROOT + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) { a.writeHead(404); return a.end('Not found'); }
  a.writeHead(200, {'content-type': types[path.extname(file)] || 'application/octet-stream'}); fs.createReadStream(file).pipe(a);
}).listen(port, '127.0.0.1', () => console.log(`Open http://127.0.0.1:${port}`));
