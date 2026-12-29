/* Runs the page's own engine/worker.js in Node. One job per message on stdin: 4 bytes length, JSON header, then RGBA bytes.
   Answers with one JSON line per job. Started by tests/run_engine.py. */
'use strict';
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url');
const E = path.join(__dirname, '..', 'engine'), ort = require(path.join(E, 'vendor', 'ort.wasm.min.js')), W = require(path.join(E, 'worker.js'));
const cut = b => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), r1 = v => Math.round(v * 100) / 100;
function read(n) {
  const b = Buffer.allocUnsafe(n);
  for (let o = 0; o < n;) { const k = fs.readSync(0, b, o, n - o, null); if (!k) process.exit(0); o += k; }
  return b;
}
(async () => {
  await W.start(ort, pathToFileURL(path.join(E, 'vendor', 'ort-wasm-simd-threaded.mjs')).href, cut(fs.readFileSync(path.join(E, 'vendor', 'ort-wasm-simd-threaded.wasm'))), cut(fs.readFileSync(path.join(E, 'model', 'wear.onnx'))));
  for (;;) {
    const j = JSON.parse(read(read(4).readUInt32LE(0)).toString()), d = read(j.width * j.height * 4);
    let out;
    try {
      const r = await W.analyse({ width: j.width, height: j.height, data: new Uint8ClampedArray(cut(d)) }, j.options);
      const pt = a => a.map(p => [r1(p[0]), r1(p[1])]);
      out = { name: j.name, status: r.status, reasons: r.reasons, autoEdge: r.autoEdge, stats: r.stats, ms: r.ms, edge: pt(r.edge), border: pt(r.border),
        seen: r.seen.map(Number), widthUm: r.widthUm && r.widthUm.map(r1), stripBorderRow: r.stripBorderRow.map(r1), strip: [r.strip.width, r.strip.height, r.strip.data.length],
        keys: Object.keys(r), debug: r.debug && { ...r.debug, spread: undefined, vis: undefined } };
    } catch (e) { out = { name: j.name, error: String(e && e.stack || e) }; }
    process.stdout.write(JSON.stringify(out) + '\n');
  }
})().catch(e => { process.stdout.write(JSON.stringify({ fatal: String(e && e.stack || e) }) + '\n'); process.exit(1); });
