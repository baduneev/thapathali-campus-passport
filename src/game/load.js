  const total = [...Object.values(packed.files), ...packed.photos.map(p => p.file)].reduce((n, [, size]) => n + size, 0);
  let arrived = 0, percent = -1;
  async function get([file, size]) {
    const reply = await fetch(file);
    if (!reply.ok) throw Error('Part of the campus did not load. Check your connection, then reload this page.');
    const bytes = new Uint8Array(size), reader = reply.body.getReader();
    for (let n = 0; ;) {
      const {done, value} = await reader.read();
      if (done) { if (n !== size) throw Error('Part of the campus did not load. Reload this page.'); return bytes; }
      if (n + value.length > size) throw Error('Part of the campus did not load. Reload this page.');
      bytes.set(value, n); n += value.length; arrived += value.length; const next = Math.floor(100 * arrived / total);
      if (next !== percent) { percent = next; game.progress(arrived / total); }
    }
  }
  async function unpack(key, Type) {
    const raw = new Uint8Array(await new Response(new Blob([await get(packed.files[key])]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    if (Type === Uint8Array) return raw;
    // Undo the byte grouping and running differences written by build.py.
    const whole = (from, n) => {
      const out = new Int32Array(n);
      for (let i = 0, last = 0; i < n; i++) out[i] = last = (last + (raw[from + i] | raw[from + n + i] << 8 | raw[from + 2 * n + i] << 16 | raw[from + 3 * n + i] << 24)) | 0;
      return out;
    };
    if (Type === Uint32Array) return new Uint32Array(whole(0, raw.length / 4).buffer);
    const n = packed.points, out = new Float32Array(n * 3);
    for (let k = 0; k < 3; k++) { const line = whole(k * n * 4, n); for (let i = 0; i < n; i++) out[i * 3 + k] = line[i] / packed.step; }
    return out;
  }
