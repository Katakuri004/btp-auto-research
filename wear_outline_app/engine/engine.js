/* window.WearEngine: loads the network and runs it in a worker, so the page stays responsive.
   Nothing is sent anywhere. The photograph goes to the worker inside this browser tab. */
(function () {
  'use strict';
  const FILES = { ort: 'vendor/ort.wasm.min.js', mjs: 'vendor/ort-wasm-simd-threaded.mjs', wasm: 'vendor/ort-wasm-simd-threaded.wasm', model: 'model/wear.onnx' };

  /**
   * base        folder of the engine, relative to the page
   * onProgress  called with { loaded, total } in bytes while the runtime and the network load
   * assets      optional { path: Blob or ArrayBuffer }, used instead of fetching. For a page that is one offline file.
   */
  async function load({ base = 'engine/', onProgress = () => {}, assets = null } = {}) {
    const urls = [];
    const held = path => assets && (assets[base + path] || assets[path]);
    const blobUrl = (data, type) => { const u = URL.createObjectURL(new Blob([data], { type })); urls.push(u); return u; };
    const address = path => (held(path) ? blobUrl(held(path), 'text/javascript') : new URL(base + path, document.baseURI).href);

    async function bytes(path, tick) {
      const data = held(path);
      if (data) {
        const b = data instanceof Blob ? await data.arrayBuffer() : data.slice(0);
        tick(b.byteLength);
        return b;
      }
      const r = await fetch(new URL(base + path, document.baseURI));
      if (!r.ok) throw new Error(`Could not load ${path}: ${r.status}`);
      const parts = [], reader = r.body.getReader();
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        parts.push(value);
        tick(value.length);
      }
      return new Blob(parts).arrayBuffer();
    }

    // sizes are listed in the manifest, because a server that compresses files reports other sizes
    const list = JSON.parse(new TextDecoder().decode(await bytes('model/manifest.json', () => {}))).files;
    const big = list.filter(f => f.path === FILES.wasm || f.path === FILES.model);
    const total = big.reduce((s, f) => s + f.bytes, 0);
    let loaded = 0;
    const tick = n => { loaded += n; onProgress({ loaded: Math.min(loaded, total), total }); };
    const [wasm, model] = await Promise.all([bytes(FILES.wasm, tick), bytes(FILES.model, tick)]);

    const worker = new Worker(address('worker.js')), open = new Map();
    let next = 0;
    const ask = (message, transfer = [], onStage = null) => new Promise((resolve, reject) => {
      open.set(++next, { resolve, reject, onStage });
      worker.postMessage({ ...message, id: next }, transfer);
    });
    const failAll = text => { for (const w of open.values()) w.reject(new Error(text)); open.clear(); };
    worker.onmessage = ({ data: m }) => {
      const w = open.get(m.id);
      if (!w) return;
      if (m.stage) return void (w.onStage && w.onStage(m.stage));
      open.delete(m.id);
      if (m.error) w.reject(new Error(m.error)); else w.resolve(m.result);
    };
    worker.onerror = e => failAll(e.message || 'The worker could not start');

    await ask({ type: 'load', ort: address(FILES.ort), mjs: address(FILES.mjs), wasm, model }, [wasm, model]);
    urls.forEach(u => URL.revokeObjectURL(u));

    return {
      analyse(imageData, { pxPerUm = null, edge = null, toolSide = null, onStage = null } = {}) {
        const { width, height, data } = imageData;                  // copied, so the page keeps its own picture
        return ask({ type: 'analyse', photo: { width, height, data }, options: { pxPerUm, edge, toolSide } }, [], onStage);
      },
      dispose() { worker.terminate(); failAll('The engine was closed'); },
    };
  }
  window.WearEngine = { load };
})();
