'use strict';
/* Page of the flank wear outline. The engine (engine/engine.js) does the analysis, this file does everything a person sees. */
{
const $ = id => document.getElementById(id);
const MAX_SIDE = 4096;                                   // longer photographs are reduced to this
const VIEW = { '150x': 0.99055, '100x': 0.66124 };       // photograph pixels per micrometre in an ExtraDrey picture
const VIEW_WIDTHS = [2048, 2880];                        // the dataset has two picture widths with the same pixels per micrometre
const INK = { net: '#7dff4d', tint: '125,255,77', edge: '#ffffff', human: '#4fdcff', dark: 'rgba(13,11,14,.78)', stage: '#0d0b0e', soft: '#b9afbb', rule: '#4a424d' };
const FONT = getComputedStyle(document.documentElement).getPropertyValue('--display');

const S = {
  photo: null,                 // {canvas, w, h, name, from, sample}
  scale: 'unknown', bar: null, // bar: px per µm from the marked scale bar
  marks: null,                 // {edge: [[x,y]..], side: [x,y]}
  result: null, failed: null, stage: '', job: 0,
  outline: true, human: false, held: false,
  at: -1,                      // place along the edge that is pointed at
  mode: null, points: [], side: null, cross: null, drag: -1,
  view: { s: 1, x: 0, y: 0 }, fitted: true, labels: {},
};

/* ---------- files that ship with the page ---------- */
async function asset(path) {
  if (window.WEAR_ASSETS) {
    const blob = window.WEAR_ASSETS[path];
    if (!blob) throw new Error('missing in this file: ' + path);
    return blob;
  }
  const r = await fetch(path);
  if (!r.ok) throw new Error(path + ': ' + r.status);
  return r.blob();
}
const assetJson = async path => JSON.parse(await (await asset(path)).text());

/* ---------- engine ---------- */
let engine = null;
function loadEngine() {
  const mb = b => (b / 1e6).toFixed(1);
  engine = (async () => {
    if (!window.WearEngine) throw new Error('engine/engine.js did not load');
    const options = { base: 'engine/', onProgress: ({ loaded, total }) => {
      if (loaded < total) wait(`Loading the network: ${mb(loaded)} of ${mb(total)} MB`, loaded / total);
      else wait('Starting the network');
    } };
    if (window.WEAR_ASSETS) options.assets = window.WEAR_ASSETS;
    return window.WearEngine.load(options);
  })();
  engine.catch(() => {});
  return engine;
}

function wait(text, share) {
  $('wait').hidden = !text;
  if (!text) return;
  $('waitText').textContent = text;
  if (share === undefined) $('bar').removeAttribute('value'); else $('bar').value = share;
}

/* ---------- bringing a photograph in ---------- */
function notice(text) { $('noticeText').textContent = text || ''; $('notice').hidden = !text; }

async function fileKind(file) {
  const b = new Uint8Array(await file.slice(0, 16).arrayBuffer());
  const t = String.fromCharCode(...b);
  if (t.slice(4, 8) === 'ftyp') return /^(hei|hev|mif|msf)/.test(t.slice(8, 12)) ? 'HEIC' : /^avi/.test(t.slice(8, 12)) ? 'AVIF' : 'video';
  if (t.startsWith('II*\0') || t.startsWith('MM\0*')) return 'TIFF';
  if (t.startsWith('%PDF')) return 'PDF';
  return '';
}
const CANNOT = {
  HEIC: 'This browser cannot open HEIC photographs. Save the photograph as JPEG or PNG and open it again.',
  TIFF: 'This browser cannot open TIFF or camera raw files. Save the photograph as PNG or JPEG in your microscope or picture program and open it again.',
  PDF: 'This is a PDF, not a photograph. Save the picture from it as PNG or JPEG, or paste a screenshot of it here.',
  video: 'This is a video file. Save one frame as PNG or JPEG and open that.',
};

/* The browser turns the picture by its EXIF rotation when it decodes an <img>. */
async function decode(blob) {
  const url = URL.createObjectURL(blob);
  try {
    const img = new Image();
    img.src = url;
    await img.decode();
    const W = img.naturalWidth, H = img.naturalHeight;
    if (!W || !H) throw new Error('empty picture');
    const f = Math.min(1, MAX_SIDE / Math.max(W, H));
    const canvas = document.createElement('canvas');
    canvas.width = Math.max(1, Math.round(W * f));
    canvas.height = Math.max(1, Math.round(H * f));
    const c = canvas.getContext('2d');
    c.fillStyle = '#fff';                                // transparent pictures get a white ground
    c.fillRect(0, 0, canvas.width, canvas.height);
    c.imageSmoothingQuality = 'high';
    c.drawImage(img, 0, 0, canvas.width, canvas.height);
    return { canvas, w: canvas.width, h: canvas.height, from: [W, H] };
  } finally { URL.revokeObjectURL(url); }
}

async function openFile(file) {
  notice('');
  const turn = ++opening;
  let photo;
  try { photo = await decode(file); }
  catch {
    const kind = await fileKind(file).catch(() => '');
    notice(CANNOT[kind] || `This browser cannot open “${file.name || 'this file'}” as a picture. Use a JPEG, PNG, WebP or BMP file.`);
    return;
  }
  if (turn !== opening) return;
  photo.name = file.name || 'Pasted picture';
  show(photo, 'unknown');
  $('stage').scrollIntoView({ block: 'nearest' });
}
let opening = 0;

async function openSample(sample) {
  notice('');
  const turn = ++opening;
  try {
    const photo = await decode(await asset(sample.file));
    if (turn !== opening) return;
    photo.name = sample.title;
    photo.sample = sample;
    show(photo, VIEW[sample.magnification] && sample.pxPerUm ? sample.magnification : 'unknown');
  } catch (e) {
    console.error(e);
    notice('This sample photograph could not be loaded. Check the connection and try again.');
  }
}

function show(photo, scale) {
  S.photo = photo;
  S.scale = scale; S.bar = null; S.marks = null; S.human = false; S.labels = {};
  if (S.mode) stopMarking();
  $('scale').value = scale;
  $('photo').setAttribute('aria-label', 'Photograph: ' + photo.name);
  for (const b of $('samples').querySelectorAll('button')) b.setAttribute('aria-pressed', String(!!photo.sample && b.dataset.id === String(photo.sample.id)));
  caption();
  fit();
  run();
}

function caption() {
  const { sample, name, from, w, h } = S.photo;
  let t;
  if (sample) {
    t = [sample.insert && `Insert ${sample.insert}`, Number.isFinite(sample.time_s) && sample.insert && `after ${sample.time_s} s of cutting`, sample.insert && sample.magnification].filter(Boolean).join(', ');
    t = [t, sample.note && String(sample.note).replace(/\.$/, ''), sample.insert && sample.seenInTraining === false && 'The network never saw this insert in training'].filter(Boolean).join('. ') + '.';
  } else {
    t = `Your photograph: ${name}, ${from[0]} × ${from[1]} px` + (from[0] !== w ? `, reduced to ${w} × ${h} px.` : '.');
  }
  $('caption').textContent = t;
  $('about').hidden = false;
}

/* ---------- analysis ---------- */
function pxPerUm() {
  if (S.scale === 'bar') return S.bar;
  if (!VIEW[S.scale]) return null;
  const s = S.photo.sample;
  if (s && s.pxPerUm && s.magnification === S.scale) return s.pxPerUm;
  const W = S.photo.from[0], whole = VIEW_WIDTHS.includes(W) ? W : VIEW_WIDTHS[0];   // another width: a whole 2048 px picture made smaller or larger
  return VIEW[S.scale] * S.photo.w / whole;
}

let queue = Promise.resolve();
function run() {
  const job = ++S.job;
  S.result = null; S.failed = null; S.at = -1; S.stage = 'wait';
  paint();
  queue = queue.then(async () => {
    if (job !== S.job) return;
    const current = () => job === S.job;
    try {
      const e = await (engine || loadEngine());
      if (!current()) return;
      const { canvas, w, h } = S.photo;
      const names = { edge: 'Finding the cutting edge', strip: 'Straightening the flank', network: 'The network is reading the wear border. This takes a few seconds.', outline: 'Drawing the outline' };
      wait(names.edge);
      const r = await e.analyse(canvas.getContext('2d').getImageData(0, 0, w, h), {
        pxPerUm: pxPerUm(),
        edge: S.marks ? S.marks.edge : null,
        toolSide: S.marks ? S.marks.side : null,
        onStage: name => { if (current() && names[name]) wait(names[name]); },
      });
      if (!current()) return;
      if (r.status === 'good' && r.stats.seenShare < .5) {   // never call an outline good when most of it is a guess
        r.status = 'doubtful';
        r.reasons = [...(r.reasons || []), 'border_mostly_unseen'];
      }
      S.result = r;
    } catch (e) {
      if (!current()) return;
      console.error(e);
      S.failed = e;
    }
    S.stage = '';
    wait('');
    paint();
  });
}

/* What each reason code means and what to do about it. */
const WHY = {
  edge_not_found: ['The page found no cutting edge. It looks for a sharp tool in front of a blurred or dark background.', 'Mark the edge yourself, or use a photograph in which the edge crosses the picture.'],
  edge_weak: ['The cutting edge could be followed only in part.', 'Look at the thin white line. If it leaves the edge, mark the edge yourself.', 'Mark the edge yourself.'],
  border_mostly_unseen: ['The network cannot see the wear border along most of the edge.', 'Use only the solid parts of the green line.', 'Try a sharper photograph, or one with more even light.'],
  too_small: ['There is too little of the edge in this photograph, or the photograph is too small.', 'Use the original file, not a preview or a screenshot, and show more of the edge.'],
  unlike_training: ['This picture does not look like the photographs the network learned from.', 'Do not rely on the outline before you have compared it with the bare photograph.', 'Use a microscope photograph of the flank of a turning insert. If this is one, mark the edge yourself.'],
};

function words() {
  const r = S.result;
  if (S.failed) return ['error', 'The analysis did not run', ['The network could not be loaded or it stopped. Check the connection and reload the page.' + (location.protocol === 'file:' && !window.WEAR_ASSETS ? ' This page must be opened from a web server, or from the single offline file.' : '')]];
  if (S.mode) return ['busy', S.mode === 'bar' ? 'Marking the scale bar' : 'Marking the cutting edge', ['Follow the steps below the photograph.']];
  if (!r) return ['busy', S.stage ? 'Reading the photograph' : 'Starting', ['']];
  const refused = r.status === 'refused';
  const why = (r.reasons || []).map(c => WHY[c] || ['The page is not sure about this photograph.', 'Compare the outline with the bare photograph.', 'Try another photograph.']);
  const what = [...new Set(why.map(w => w[0]))], act = [...new Set(why.map(w => (refused && w[2]) || w[1]))];
  if (refused) return ['refused', 'No outline for this picture', what, act.slice(-1)];
  if (r.status === 'doubtful') return ['doubtful', 'Check this outline', what, act];
  return ['good', 'Outline found', [S.marks ? 'It starts from the edge you marked.' : 'Compare it with the bare photograph: hold the Outline button.']];
}

const usable = () => !!S.result && S.result.status !== 'refused' && S.result.edge.length > 1;
const um = v => v >= 1000 ? [(v / 1000).toFixed(2), 'mm'] : [String(Math.round(v)), 'µm'];

function figure(id, v, unit) {
  $(id).textContent = v;
  const s = document.createElement('small');
  s.textContent = unit;
  $(id).append(s);
}

/* Bring every part of the page in line with the state. */
function paint() {
  const r = S.result, ok = usable(), scaled = ok && !!r.widthUm && Number.isFinite(r.stats.meanUm);
  const [kind, title, text, act = []] = words();
  $('status').dataset.kind = kind;
  $('statusTitle').textContent = title;
  $('statusText').textContent = text.join(' ');
  $('statusDo').textContent = act.join(' ');
  $('mark').disabled = !S.photo || !!S.mode;
  $('mark').textContent = S.marks ? 'Change the marked edge' : 'Mark the edge yourself';
  $('mark').className = kind === 'refused' ? 'main' : '';
  $('auto').hidden = !S.marks;

  const busy = !r && !S.failed;                          // keep the layout still while a new result is on its way
  document.body.classList.toggle('busy', busy);
  if (busy) for (const d of $('figures').querySelectorAll('dd')) d.textContent = '–';
  else {
    $('figures').hidden = !ok;
    $('figures').querySelectorAll('.um').forEach(d => { d.hidden = !scaled; });
    $('needScale').hidden = !ok || !!r.widthUm;
    $('profile').hidden = !scaled;
  }
  if (ok) figure('fSeen', Math.round(r.stats.seenShare * 100), '%');
  if (scaled) {
    figure('fMean', ...um(r.stats.meanUm));
    figure('fMax', ...um(r.stats.maxUm));
    figure('fLen', ...um(r.stats.lengthUm));
  }

  const p = S.photo && pxPerUm();
  $('scaleText').textContent = S.scale === 'unknown' ? '' : p ? `1 µm is ${p.toFixed(2)} px.` + (S.scale === 'bar' || S.photo.sample ? '' : ' This fits whole ExtraDrey pictures. The scale of some inserts in the dataset differs by about 10 %, so marking the scale bar is safer.') : 'Mark the two ends of the bar.';
  $('barAgain').hidden = S.scale !== 'bar' || !!S.mode;
  $('scale').disabled = !S.photo;

  $('tools').hidden = !!S.mode;
  $('marking').hidden = !S.mode;
  $(S.mode ? 'marking' : 'tools').append(document.querySelector('.zoom'));
  $('outline').disabled = !ok;
  $('outline').setAttribute('aria-pressed', String(ok && S.outline && !S.held));
  $('human').hidden = !(S.photo && S.photo.sample && Array.isArray(S.photo.sample.human));
  $('human').setAttribute('aria-pressed', String(S.human));
  $('widest').hidden = !(ok && Number.isInteger(r.stats.maxIndex));

  $('savePng').disabled = !ok;
  $('saveCsv').disabled = !ok;
  $('saveText').textContent = '';
  if (scaled) { along = distances(r, p); $('chart').setAttribute('aria-valuemax', String(r.edge.length - 1)); }
  $('photo').setAttribute('aria-label', S.photo ? `Photograph: ${S.photo.name}. ${title}.` : 'Photograph');
  tellPlace();
  redraw();
}

let along = [];
function distances(r, p) {
  let d = 0;
  return r.edge.map((q, i) => { if (i) d += Math.hypot(q[0] - r.edge[i - 1][0], q[1] - r.edge[i - 1][1]); return d / p; });
}

/* ---------- picture ---------- */
const photo = $('photo'), frame = $('frame'), chart = $('chart');
let queued = false;
function redraw() {
  if (queued) return;
  queued = true;
  const go = () => { queued = false; drawPhoto(); drawChart(); };
  document.hidden ? setTimeout(go) : requestAnimationFrame(go);
}
function size(canvas) {                                  // sharp on every screen
  const r = window.devicePixelRatio || 1, W = canvas.clientWidth, H = canvas.clientHeight;
  if (canvas.width !== Math.round(W * r) || canvas.height !== Math.round(H * r)) { canvas.width = Math.round(W * r); canvas.height = Math.round(H * r); }
  const c = canvas.getContext('2d');
  c.setTransform(r, 0, 0, r, 0, 0);
  return [c, W, H];
}

const fitScale = () => Math.min(frame.clientWidth / S.photo.w, frame.clientHeight / S.photo.h);
function fit() { S.fitted = true; S.view.s = fitScale(); keepIn(); redraw(); }
function keepIn() {
  const v = S.view, W = frame.clientWidth, H = frame.clientHeight, w = S.photo.w * v.s, h = S.photo.h * v.s;
  v.x = w <= W ? (W - w) / 2 : Math.min(0, Math.max(W - w, v.x));
  v.y = h <= H ? (H - h) / 2 : Math.min(0, Math.max(H - h, v.y));
  photo.style.touchAction = S.fitted && !S.mode ? 'pan-y' : 'none';
}
function zoom(f, x = frame.clientWidth / 2, y = frame.clientHeight / 2) {
  if (!S.photo) return;
  const v = S.view, low = fitScale(), s = Math.min(Math.max(v.s * f, low), Math.max(8, low * 4));
  v.x = x - (x - v.x) * s / v.s;
  v.y = y - (y - v.y) * s / v.s;
  v.s = s;
  S.fitted = s <= low * 1.001;
  keepIn(); redraw();
}
function goTo(i) {
  const r = S.result, a = r.edge[i], b = r.border[i], v = S.view, W = frame.clientWidth, H = frame.clientHeight;
  const wide = Math.max(12, Math.hypot(a[0] - b[0], a[1] - b[1]));
  v.s = Math.min(6, Math.max(fitScale() * 1.5, Math.min(W, H) * .22 / wide));
  v.x = W / 2 - (a[0] + b[0]) / 2 * v.s;
  v.y = H / 2 - (a[1] + b[1]) / 2 * v.s;
  S.fitted = false; S.at = i;
  keepIn(); redraw(); tellPlace();
}

/* One line with a dark rim, so that it can be read on bright, coloured and black metal. */
function line(c, pts, colour, width, dash, rim = 2.6) {
  if (pts.length < 2) return;
  const path = () => { c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); };
  c.lineJoin = c.lineCap = 'round';
  c.setLineDash([]);
  c.strokeStyle = INK.dark; c.lineWidth = width + rim; path(); c.stroke();
  if (dash) { c.lineCap = 'butt'; c.setLineDash(dash); }
  c.strokeStyle = colour; c.lineWidth = width; path(); c.stroke();
  c.setLineDash([]);
}
function dot(c, p, colour, r, k) {
  c.beginPath(); c.arc(p[0], p[1], r, 0, 7);
  c.fillStyle = colour; c.fill();
  c.lineWidth = 1.6 * k; c.strokeStyle = INK.stage; c.stroke();
}
/* Runs of columns with the same answer to "seen". */
function runs(seen) {
  const out = [];
  for (let i = 0; i < seen.length; i++) {
    const last = out[out.length - 1];
    if (last && last.seen === !!seen[i]) last.to = i; else out.push({ seen: !!seen[i], from: i, to: i });
  }
  return out;
}

/* Draw the photograph and the lines. v maps photograph to canvas pixels, k scales lines and letters. */
function scene(c, v, W, H, k, o) {
  const { canvas, w, h, sample } = S.photo, r = S.result;
  c.fillStyle = INK.stage;
  c.fillRect(0, 0, W, H);
  c.imageSmoothingEnabled = v.s < 3;
  c.imageSmoothingQuality = 'high';
  c.drawImage(canvas, v.x, v.y, w * v.s, h * v.s);
  const P = p => [p[0] * v.s + v.x, p[1] * v.s + v.y];
  const labels = [], taken = [];
  c.save();
  c.beginPath(); c.rect(v.x, v.y, w * v.s, h * v.s); c.clip();
  if (o.human && sample) {
    const pts = sample.human.map(P), gaps = sample.humanGaps || [];
    [...gaps, pts.length].forEach((g, i) => line(c, pts.slice(i ? gaps[i - 1] : 0, g), INK.human, 2.2 * k, null, 2.4 * k));   // broken before these points
    labels.push({ key: 'human', text: 'Drawn by the authors', colour: INK.human, pts, to: null, prefer: .78 });
    taken.push(...pts);
  }
  if (o.outline) {
    const edge = r.edge.map(P), border = r.border.map(P), n = edge.length, all = runs(r.seen);
    for (const g of all) {                               // the wear land as a light tint
      const to = Math.min(n - 1, g.to + 1);
      c.beginPath();
      for (let i = g.from; i <= to; i++) c.lineTo(edge[i][0], edge[i][1]);
      for (let i = to; i >= g.from; i--) c.lineTo(border[i][0], border[i][1]);
      c.fillStyle = `rgba(${INK.tint},${g.seen ? .16 : .06})`;
      c.fill();
    }
    line(c, edge, INK.edge, 1.5 * k, null, 2 * k);
    line(c, border, 'rgba(0,0,0,0)', 3 * k, null, 2.6 * k);
    for (const g of all) line(c, border.slice(g.from, g.to + 2), INK.net, 3 * k, g.seen ? null : [8 * k, 7 * k], 0);
    const cross = (i, colour) => { line(c, [edge[i], border[i]], colour, 2 * k, null, 2.4 * k); dot(c, edge[i], colour, 3.4 * k, k); dot(c, border[i], colour, 3.4 * k, k); };
    const m = r.stats.maxIndex;
    if (Number.isInteger(m) && r.seen[m]) {
      cross(m, '#fff');
      labels.push({ key: 'max', text: r.widthUm ? `Widest: ${um(r.stats.maxUm).join(' ')}` : 'Widest place', colour: '#fff', pts: [border[m]], to: [edge[m]], prefer: .5 });
    }
    labels.push({ key: 'border', text: W / k < 560 ? 'Wear border' : 'Wear border (network)', colour: INK.net, pts: border, to: edge, prefer: .3 });
    labels.push({ key: 'edge', text: 'Cutting edge' + (W / k < 560 ? '' : r.autoEdge ? ' (image processing)' : ' (marked by you)'), colour: INK.edge, pts: edge, to: border, prefer: .62 });
    taken.push(...edge, ...border);
    if (o.at >= 0 && o.at < n) { cross(o.at, INK.net); }
    if (o.ends) for (const [i, name] of [[0, 'A'], [n - 1, 'B']]) {
      const q = [Math.min(v.x + w * v.s - 14 * k, Math.max(v.x + 14 * k, edge[i][0])), Math.min(v.y + h * v.s - 14 * k, Math.max(v.y + 14 * k, edge[i][1]))];
      dot(c, q, '#fff', 11 * k, k);
      c.fillStyle = INK.stage; c.font = `600 ${14 * k}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(name, q[0], q[1] + .5 * k);
      labels.unshift({ box: [q[0] - 14 * k, q[1] - 14 * k, 28 * k, 28 * k] });
    }
  }
  c.restore();
  place(c, labels, taken, W, H, k, o.keep);
}

/* Put each label beside its own line, clear of the lines and of the other labels. */
function place(c, labels, taken, W, H, k, keep) {
  c.font = `600 ${15 * k}px ${FONT}`;
  c.textAlign = 'left'; c.textBaseline = 'middle';
  const boxes = labels.filter(l => l.box).map(l => l.box);
  const hits = (b, m) => boxes.some(q => b[0] < q[0] + q[2] + m && q[0] < b[0] + b[2] + m && b[1] < q[1] + q[3] + m && q[1] < b[1] + b[3] + m);
  const step = Math.max(1, taken.length >> 9);
  for (const l of labels) {
    if (l.box) continue;
    const bw = c.measureText(l.text).width + 20 * k, bh = 28 * k;
    const shown = l.pts.map((p, i) => i).filter(i => l.pts[i][0] > 0 && l.pts[i][0] < W && l.pts[i][1] > 0 && l.pts[i][1] < H);
    if (!shown.length) continue;
    let best = null;
    const attempt = (f, d) => {
      const i = shown[Math.min(shown.length - 1, Math.floor(f * shown.length))], p = l.pts[i];
      let n = [0, -1];
      if (l.to) { const q = l.to[i], z = Math.hypot(p[0] - q[0], p[1] - q[1]); if (z > .5) n = [(p[0] - q[0]) / z, (p[1] - q[1]) / z]; }
      else { const a = l.pts[Math.max(0, i - 3)], b = l.pts[Math.min(l.pts.length - 1, i + 3)], z = Math.hypot(b[0] - a[0], b[1] - a[1]); if (z) n = [(b[1] - a[1]) / z, -(b[0] - a[0]) / z]; }
      for (const turn of l.to ? [1] : [1, -1]) {
        const far = d * k + Math.abs(n[0]) * bw / 2 + Math.abs(n[1]) * bh / 2;
        const box = [p[0] + n[0] * turn * far - bw / 2, p[1] + n[1] * turn * far - bh / 2, bw, bh];
        const out = Math.max(0, 6 * k - box[0], 6 * k - box[1], box[0] + bw + 6 * k - W, box[1] + bh + 6 * k - H);
        let score = d * .4 + Math.abs(f - l.prefer) * 60 + out * 40 + (hits(box, 4 * k) ? 4000 : 0);
        for (let j = 0; j < taken.length; j += step) if (taken[j][0] > box[0] && taken[j][0] < box[0] + bw && taken[j][1] > box[1] && taken[j][1] < box[1] + bh) score += 150;
        if (!best || score < best.score) best = { score, box, p, f, d };
      }
    };
    const old = keep && S.labels[l.key];
    if (old) attempt(old.f, old.d);
    if (!best || best.score > 130) for (const f of [.1, .2, .3, .4, .5, .62, .7, .8, .9]) for (const d of [22, 40, 64, 96]) attempt(f, d);
    if (keep) S.labels[l.key] = { f: best.f, d: best.d };
    if (best.score > 3000) continue;                     // no room: the line says enough by itself
    const b = best.box;
    b[0] = Math.max(4 * k, Math.min(W - bw - 4 * k, b[0])); b[1] = Math.max(4 * k, Math.min(H - bh - 4 * k, b[1]));
    boxes.push(b);
    line(c, [best.p, [Math.max(b[0], Math.min(b[0] + bw, best.p[0])), Math.max(b[1], Math.min(b[1] + bh, best.p[1]))]], l.colour, 1.3 * k, null, 1.6 * k);
    c.fillStyle = INK.dark;
    c.beginPath(); c.roundRect ? c.roundRect(...b, 4 * k) : c.rect(...b); c.fill();
    c.fillStyle = l.colour;
    c.fillText(l.text, b[0] + 10 * k, b[1] + bh / 2 + .5 * k);
  }
}

function drawPhoto() {
  const [c, W, H] = size(photo);
  if (!S.photo) { c.fillStyle = INK.stage; c.fillRect(0, 0, W, H); return; }
  const on = !S.mode && !S.held;
  scene(c, S.view, W, H, 1, { outline: on && usable() && S.outline, human: on && S.human, at: S.at, ends: !$('profile').hidden, keep: true });
  if (S.mode) drawMarks(c, W, H);
}

/* ---------- chart: the flank straightened out, cutting edge at the bottom ---------- */
const PAD = { l: 46, r: 14, t: 12, b: 34 };
let strip = null;
function stripPicture(r) {
  if (!r.strip || !r.strip.width) return null;
  if (strip && strip.of === r) return strip.canvas;
  const canvas = document.createElement('canvas');
  canvas.width = r.strip.width; canvas.height = r.strip.height;
  canvas.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(r.strip.data), r.strip.width, r.strip.height), 0, 0);
  strip = { of: r, canvas };
  return canvas;
}
function ticks(max, count) {
  const raw = max / count, p = 10 ** Math.floor(Math.log10(raw)), s = [1, 2, 2.5, 5, 10].find(m => m * p >= raw) * p, out = [];
  for (let v = 0; v <= max * 1.0001; v += s) out.push(v);
  return out;
}
function drawChart() {
  if ($('profile').hidden) return;
  const r = S.result, [c, W, H] = size(chart);
  c.clearRect(0, 0, W, H);
  if (!usable() || !r.widthUm) return;
  const n = r.widthUm.length;
  const total = along[n - 1] || 1, top = Math.max(20, r.stats.maxUm * 1.22), ys = ticks(top, 4);
  const X = i => PAD.l + along[i] / total * (W - PAD.l - PAD.r), Y = u => H - PAD.b - Math.max(0, Math.min(top, u)) / top * (H - PAD.t - PAD.b);
  const pic = stripPicture(r);
  if (pic) {                                             // row 16 is the edge, 2 µm for each row
    c.save();
    c.translate(0, H - PAD.b); c.scale(1, -1);
    c.globalAlpha = .5; c.imageSmoothingQuality = 'high';
    c.drawImage(pic, 0, 16, pic.width, Math.min(pic.height - 16, top / 2), PAD.l, 0, W - PAD.l - PAD.r, H - PAD.t - PAD.b);
    c.restore();
  }
  c.font = '13px "Segoe UI", system-ui, sans-serif';
  c.fillStyle = INK.soft; c.lineWidth = 1;
  c.textBaseline = 'middle'; c.textAlign = 'right';
  for (const t of ys) {
    c.strokeStyle = 'rgba(255,255,255,.22)';
    if (t) { c.beginPath(); c.moveTo(PAD.l, Math.round(Y(t)) + .5); c.lineTo(W - PAD.r, Math.round(Y(t)) + .5); c.stroke(); }
    c.fillText(t ? String(t) : '0 µm', PAD.l - 7, Y(t));
  }
  c.textBaseline = 'top';
  const xs = ticks(total / 1000, W < 500 ? 4 : 6), digits = Number.isInteger(+(xs[1] * 10).toFixed(6)) ? 1 : 2;
  for (const t of xs.slice(1)) {
    const x = PAD.l + t * 1000 / total * (W - PAD.l - PAD.r);
    if (x > W - PAD.r - 34) continue;
    c.textAlign = 'center';
    c.fillText(t.toFixed(digits) + ' mm', x, H - PAD.b + 9);
  }
  c.font = `600 15px ${FONT}`; c.fillStyle = '#f4eff3';
  c.textAlign = 'left'; c.fillText('A', PAD.l, H - PAD.b + 8);
  c.textAlign = 'right'; c.fillText('B', W - PAD.r, H - PAD.b + 8);
  line(c, [[PAD.l, H - PAD.b], [W - PAD.r, H - PAD.b]], INK.edge, 1.5);
  const pts = r.widthUm.map((u, i) => [X(i), Y(u)]);
  c.save(); c.beginPath(); c.rect(PAD.l - 2, 0, W, H); c.clip();
  line(c, pts, 'rgba(0,0,0,0)', 2.4, null, 2.4);
  for (const g of runs(r.seen)) line(c, pts.slice(g.from, g.to + 2), INK.net, 2.4, g.seen ? null : [6, 6], 0);
  c.restore();
  const m = r.stats.maxIndex;
  if (Number.isInteger(m)) dot(c, pts[m], '#fff', 4.5, 1);
  if (S.at >= 0 && S.at < n) {
    line(c, [[pts[S.at][0], PAD.t - 6], [pts[S.at][0], H - PAD.b]], '#fff', 1);
    dot(c, pts[S.at], INK.net, 5, 1);
  }
}
function tellPlace() {
  const r = S.result;
  if ($('profile').hidden) return;
  if (!usable()) { $('readout').textContent = ''; return; }
  let t = 'Point at the chart or at the outline to read one place.';
  if (S.at >= 0) t = `${(along[S.at] / 1000).toFixed(2)} mm from A: ` + (r.seen[S.at] ? `${Math.round(r.widthUm[S.at])} µm wide` : 'border not seen here');
  $('readout').textContent = t;
  chart.setAttribute('aria-valuenow', String(Math.max(0, S.at)));
  chart.setAttribute('aria-valuetext', S.at >= 0 ? t : 'no place chosen');
}
function pointAt(i) { if (i !== S.at) { S.at = i; tellPlace(); redraw(); } }

chart.addEventListener('pointermove', e => {
  if (!usable() || !along.length) return;
  const x = (e.offsetX - PAD.l) / (chart.clientWidth - PAD.l - PAD.r) * along[along.length - 1];
  let lo = 0, hi = along.length - 1;
  while (lo < hi) { const mid = (lo + hi) >> 1; if (along[mid] < x) lo = mid + 1; else hi = mid; }
  pointAt(lo);
});
chart.addEventListener('pointerdown', e => chart.dispatchEvent(new PointerEvent('pointermove', e)));
chart.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') pointAt(-1); });
chart.addEventListener('keydown', e => {
  if (!usable()) return;
  const n = S.result.edge.length, step = e.shiftKey ? 25 : 5;
  const to = { ArrowRight: S.at + step, ArrowUp: S.at + step, ArrowLeft: S.at - step, ArrowDown: S.at - step, Home: 0, End: n - 1 }[e.key];
  if (e.key === 'Enter' && S.at >= 0) { goTo(S.at); return; }
  if (to === undefined) return;
  e.preventDefault();
  pointAt(Math.max(0, Math.min(n - 1, to)));
});

/* ---------- pointer, wheel and keys on the photograph ---------- */
const toPhoto = (x, y) => [(x - S.view.x) / S.view.s, (y - S.view.y) / S.view.s];
const toScreen = p => [p[0] * S.view.s + S.view.x, p[1] * S.view.s + S.view.y];
const inside = p => p[0] >= 0 && p[1] >= 0 && p[0] <= S.photo.w && p[1] <= S.photo.h;
const clampIn = p => [Math.max(0, Math.min(S.photo.w, p[0])), Math.max(0, Math.min(S.photo.h, p[1]))];

function nearest(x, y) {                                 // place along the edge under the pointer, or -1
  const r = S.result;
  let best = 26, at = -1;
  for (let i = 0; i < r.edge.length; i++) {
    const a = toScreen(r.edge[i]), b = toScreen(r.border[i]), dx = b[0] - a[0], dy = b[1] - a[1];
    const t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1)));
    const d = Math.hypot(x - a[0] - t * dx, y - a[1] - t * dy);
    if (d < best) { best = d; at = i; }
  }
  return at;
}

const capture = (el, e) => { try { el.setPointerCapture(e.pointerId); } catch { /* the pointer is gone already */ } };
const touches = new Map();
let gesture = null;
photo.addEventListener('pointerdown', e => {
  if (!S.photo || (e.pointerType === 'mouse' && e.button)) return;
  capture(photo, e);
  touches.set(e.pointerId, [e.offsetX, e.offsetY]);
  if (touches.size === 1) {
    gesture = { x: e.offsetX, y: e.offsetY, moved: false };
    S.cross = null;
    if (S.mode) {
      const reach = e.pointerType === 'mouse' ? 14 : 26;
      const all = S.mode === 'side' && S.side ? [...S.points, S.side] : S.points;
      let near = reach;
      S.drag = -1;
      all.forEach((p, i) => { const q = toScreen(p), d = Math.hypot(q[0] - e.offsetX, q[1] - e.offsetY); if (d < near) { near = d; S.drag = i; } });
    }
  } else { S.drag = -1; if (gesture) gesture.moved = true; }
});
photo.addEventListener('pointermove', e => {
  if (!S.photo) return;
  const old = touches.get(e.pointerId);
  if (!old) {
    if (e.pointerType === 'mouse' && usable() && !S.mode && S.outline && !$('profile').hidden) pointAt(nearest(e.offsetX, e.offsetY));
    return;
  }
  const now = [e.offsetX, e.offsetY];
  if (touches.size === 2) {
    const other = [...touches].find(([id]) => id !== e.pointerId)[1];
    const before = Math.hypot(old[0] - other[0], old[1] - other[1]), after = Math.hypot(now[0] - other[0], now[1] - other[1]);
    S.view.x += (now[0] - old[0]) / 2; S.view.y += (now[1] - old[1]) / 2;
    zoom(after / Math.max(20, before), (now[0] + other[0]) / 2, (now[1] + other[1]) / 2);
  } else if (touches.size === 1 && gesture) {
    if (!gesture.moved && Math.hypot(now[0] - gesture.x, now[1] - gesture.y) < 6) return;
    gesture.moved = true;
    if (S.drag >= 0) {
      const p = clampIn(toPhoto(...now));
      if (S.drag < S.points.length) S.points[S.drag] = p; else S.side = p;
    } else {
      S.view.x += now[0] - old[0]; S.view.y += now[1] - old[1];
      photo.classList.add('pan');
      keepIn();
    }
    redraw();
  }
  touches.set(e.pointerId, now);
});
function lift(e) {
  if (!touches.delete(e.pointerId)) return;
  if (!touches.size) {
    photo.classList.remove('pan');
    if (e.type === 'pointerup' && gesture && !gesture.moved) tap(e.offsetX, e.offsetY);
    gesture = null; S.drag = -1;
  }
}
photo.addEventListener('pointerup', lift);
photo.addEventListener('pointercancel', lift);
photo.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse' && !touches.size) pointAt(-1); });

function tap(x, y) {
  if (S.mode) { if (S.drag < 0) placePoint(toPhoto(x, y)); }
  else if (usable() && S.outline && !$('profile').hidden) pointAt(nearest(x, y));
}
photo.addEventListener('wheel', e => {
  if (!S.photo || (S.fitted && e.deltaY > 0)) return;    // at the whole picture, scrolling down moves the page
  e.preventDefault();
  const d = e.deltaY * (e.deltaMode ? 30 : 1);
  zoom(Math.exp(-Math.max(-120, Math.min(120, d)) * (e.ctrlKey ? .01 : .0022)), e.offsetX, e.offsetY);
}, { passive: false });
photo.addEventListener('dblclick', e => { if (!S.mode && S.photo) zoom(2, e.offsetX, e.offsetY); });
photo.addEventListener('keydown', e => {
  if (!S.photo || e.ctrlKey || e.metaKey || e.altKey) return;
  const step = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
  if (step) {
    e.preventDefault();
    if (S.mode) {
      const d = (e.shiftKey ? 40 : 5) / S.view.s, from = S.cross || toPhoto(frame.clientWidth / 2, frame.clientHeight / 2);
      S.cross = clampIn([from[0] + step[0] * d, from[1] + step[1] * d]);
      const q = toScreen(S.cross);                       // keep the cross in sight
      S.view.x += Math.min(0, frame.clientWidth - 20 - q[0]) + Math.max(0, 20 - q[0]);
      S.view.y += Math.min(0, frame.clientHeight - 20 - q[1]) + Math.max(0, 20 - q[1]);
      keepIn();
    } else { S.view.x -= step[0] * 50; S.view.y -= step[1] * 50; keepIn(); }
    redraw();
  }
  else if (e.key === '+' || e.key === '=') zoom(1.4);
  else if (e.key === '-') zoom(1 / 1.4);
  else if (e.key === '0') fit();
  else if (e.key === 'Enter' && S.mode && S.cross) { e.preventDefault(); placePoint(S.cross.slice()); }
  else if (e.key === 'Backspace' && S.mode) { e.preventDefault(); undo(); }
});
$('zoomIn').onclick = () => zoom(1.5);
$('zoomOut').onclick = () => zoom(1 / 1.5);
$('zoomFit').onclick = () => S.photo && fit();
$('widest').onclick = () => goTo(S.result.stats.maxIndex);

/* Outline switch: a short press switches it, a long press hides it only while it is held. */
function hold(on) { if (S.held !== on && !S.mode) { S.held = on; $('outline').setAttribute('aria-pressed', String(usable() && S.outline && !on)); redraw(); } }
{
  const b = $('outline');
  let since = 0;
  b.addEventListener('pointerdown', e => { capture(b, e); since = performance.now(); hold(true); });
  for (const t of ['pointerup', 'pointercancel']) b.addEventListener(t, () => hold(false));
  b.addEventListener('contextmenu', e => e.preventDefault());
  b.addEventListener('click', e => {
    const long = e.detail > 0 && performance.now() - since > 350;
    if (!long) { S.outline = !S.outline; paint(); }
  });
}
$('human').onclick = () => { S.human = !S.human; paint(); };
const typing = e => /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName);
document.addEventListener('keydown', e => {
  if (e.key.toLowerCase() === 'b' && !typing(e) && !e.ctrlKey && !e.metaKey) hold(true);
  if (e.key === 'Escape' && S.mode && !$('hand').open) cancelMarking();
});
document.addEventListener('keyup', e => { if (e.key.toLowerCase() === 'b') hold(false); });
window.addEventListener('blur', () => hold(false));

/* ---------- marking the edge, the tool side and the scale bar ---------- */
let before = 'unknown';                                  // scale to go back to when marking the bar is cancelled
function startMarking(mode) {
  S.mode = mode;
  S.points = mode === 'edge' && S.marks ? S.marks.edge.map(p => p.slice()) : [];
  S.side = null; S.cross = null; S.drag = -1; S.at = -1;
  photo.classList.add('mark');
  paint(); keepIn(); guide();
  photo.focus({ preventScroll: true });
  $('stage').scrollIntoView({ block: 'nearest' });
}
function stopMarking() {
  S.mode = null; S.points = []; S.side = null; S.cross = null;
  photo.classList.remove('mark');
}
function cancelMarking() {
  if (S.mode === 'bar' && !S.bar) { S.scale = before; $('scale').value = before; }
  stopMarking(); paint(); keepIn();
}
function guide() {
  const n = S.points.length, m = S.mode;
  $('markText').textContent =
    m === 'edge' ? (n < 2 ? 'Tap or click along the cutting edge, from one end to the other. Two points are enough for a straight edge.' : `${n} points. Add more where the edge bends, or drag a point to move it.`)
    : m === 'side' ? (S.side ? 'Ready. Drag any point to move it.' : 'Now tap or click once on the tool, a little way in from the edge.')
    : n < 2 ? (n ? 'Now tap or click the other end.' : 'Tap or click one end of the scale bar. Zoom in first for a better reading.') : 'Type the length printed beside the bar.';
  $('barForm').hidden = !(m === 'bar' && n === 2);
  $('markUndo').disabled = !n;
  $('markNext').textContent = m === 'edge' ? 'Next' : m === 'side' ? 'Read the wear border' : 'Use this scale';
  $('markNext').disabled = m === 'side' ? !S.side : n < 2;
}
function placePoint(p) {
  if (!inside(p)) return;
  if (S.mode === 'edge') S.points.push(p);
  else if (S.mode === 'side') S.side = p;
  else if (S.points.length < 2) S.points.push(p);
  guide(); redraw();
}
function undo() {
  if (S.mode === 'side') { if (S.side) S.side = null; else S.mode = 'edge'; }
  else S.points.pop();
  guide(); redraw();
}
function next() {
  if (S.mode === 'edge') { S.mode = 'side'; guide(); redraw(); photo.focus({ preventScroll: true }); return; }
  if (S.mode === 'side') {
    S.marks = { edge: S.points, side: S.side };
    stopMarking(); run(); keepIn();
    return;
  }
  const [a, b] = S.points, len = parseFloat($('barLen').value) * Number($('barUnit').value), px = Math.hypot(a[0] - b[0], a[1] - b[1]);
  if (!(len > 0)) { $('markText').textContent = 'Type the length of the bar as a number above zero.'; $('barLen').focus(); return; }
  if (px < 5) { $('markText').textContent = 'The two points are too close together. Undo and mark both ends of the bar.'; return; }
  S.bar = px / len;
  S.scale = 'bar';
  stopMarking(); run(); keepIn();
}
$('mark').onclick = () => startMarking('edge');
$('auto').onclick = () => { S.marks = null; run(); };
$('markUndo').onclick = undo;
$('markCancel').onclick = cancelMarking;
$('markNext').onclick = next;
$('barForm').onsubmit = e => { e.preventDefault(); next(); };
$('barAgain').onclick = () => { before = 'unknown'; startMarking('bar'); };
$('scale').onchange = () => {
  const to = $('scale').value;
  if (S.mode) stopMarking();
  if (to === 'bar') { before = S.scale; S.bar = null; S.scale = 'bar'; startMarking('bar'); return; }
  S.scale = to; run();
};

function drawMarks(c, W, H) {
  const pts = S.points.map(toScreen), bar = S.mode === 'bar';
  line(c, pts, '#ff8fbd', 2, null, 2.4);
  pts.forEach((p, i) => {
    dot(c, p, '#ff8fbd', bar ? 4 : 7, 1);
    c.beginPath(); c.arc(p[0], p[1], 13, 0, 7); c.strokeStyle = '#ff8fbd'; c.lineWidth = 1.5; c.stroke();
  });
  if (S.side) {
    const p = toScreen(S.side);
    dot(c, p, '#fff', 8, 1);
    place(c, [{ key: 'side', text: 'Tool side', colour: '#fff', pts: [p], to: null, prefer: .5 }], pts, W, H, 1, false);
  }
  if (S.cross) {
    const [x, y] = toScreen(S.cross);
    line(c, [[x - 16, y], [x + 16, y]], '#fff', 1.6); line(c, [[x, y - 16], [x, y + 16]], '#fff', 1.6);
  }
}

/* ---------- saving ---------- */
let saver = null, asked = false;                         // the downloads capability of a claude.ai page, or null
const framed = !!(window.claude && typeof window.claude.use === 'function');
const saverReady = framed ? window.claude.use('downloads').then(d => { saver = d; }, () => {}).then(() => { asked = true; }) : null;

const baseName = () => (S.photo.sample ? String(S.photo.sample.file).split('/').pop() : S.photo.name).replace(/\.[^.]*$/, '').replace(/[^\w.-]+/g, '_').slice(0, 80) || 'photograph';

async function save(filename, blob, byHand) {
  const say = t => { $('saveText').textContent = t; };
  if (!framed) {
    const a = document.createElement('a'), url = URL.createObjectURL(blob);
    a.setAttribute('href', url); a.download = filename;
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
    return say(`Saved as ${filename}.`);
  }
  if (!asked) await Promise.race([saverReady, new Promise(r => setTimeout(r, 2500))]);
  if (!saver) return byHand();
  try {
    await saver.save({ filename, data: blob });
    say(`Saved as ${filename}.`);
  } catch (e) {
    const code = e && e.code;
    if (code === 'declined') say('Not saved.');
    else if (code === 'rate_limited') say('Another save is still open. Finish that one and try again.');
    else byHand();
  }
}

/* When the viewer cannot save files, show the result so that a person can copy it. */
function hand(title, text, fill) {
  $('handTitle').textContent = title; $('handText').textContent = text; $('handSaid').textContent = '';
  $('handImg').hidden = $('handCsv').hidden = true;
  fill();
  $('hand').showModal();
  $('handCsv').scrollTop = 0;
}
$('handClose').onclick = () => $('hand').close();
$('hand').addEventListener('close', () => { const i = $('handImg'); if (i.src) { URL.revokeObjectURL(i.src); i.removeAttribute('src'); } });

$('savePng').onclick = async () => {
  const { w, h } = S.photo, c = document.createElement('canvas');
  c.width = w; c.height = h;
  scene(c.getContext('2d'), { s: 1, x: 0, y: 0 }, w, h, Math.max(1, w / 1100), { outline: true, human: S.human, at: -1, ends: !$('profile').hidden });
  const blob = await new Promise(r => c.toBlob(r, 'image/png'));
  if (!blob) { $('saveText').textContent = 'This browser could not make the picture.'; return; }
  save(baseName() + '-wear-outline.png', blob, () => hand('Save the marked photograph', 'Files cannot be saved from this view. Right-click or long-press the picture to save it, or copy it.', () => {
    $('handImg').hidden = false; $('handImg').src = URL.createObjectURL(blob);
    $('handCopy').onclick = async () => {
      try { await navigator.clipboard.write([new ClipboardItem({ 'image/png': blob })]); $('handSaid').textContent = 'Copied.'; }
      catch { $('handSaid').textContent = 'This browser does not allow copying the picture. Right-click or long-press it instead.'; }
    };
  }));
};
$('saveCsv').onclick = () => {
  const r = S.result, p = pxPerUm(), d = distances(r, p || 1), f = v => v.toFixed(1);
  const head = ['column', 'distance_from_A_px', 'edge_x_px', 'edge_y_px', 'border_x_px', 'border_y_px', 'width_px', 'border_seen'];
  if (p) head.push('distance_from_A_um', 'width_um');
  const rows = r.edge.map((a, i) => {
    const b = r.border[i], row = [i, f(d[i] * (p || 1)), f(a[0]), f(a[1]), f(b[0]), f(b[1]), f(Math.hypot(a[0] - b[0], a[1] - b[1])), r.seen[i] ? 1 : 0];
    if (p) row.push(f(d[i]), r.widthUm ? f(r.widthUm[i]) : '');
    return row.join(',');
  });
  const csv = [head.join(','), ...rows].join('\n') + '\n';
  save(baseName() + '-widths.csv', new Blob([csv], { type: 'text/csv' }), () => hand('Copy the widths', 'Files cannot be saved from this view. Copy the table and paste it into a text file or a spreadsheet.', () => {
    $('handCsv').hidden = false; $('handCsv').value = csv;
    $('handCopy').onclick = async () => {
      try { await navigator.clipboard.writeText(csv); $('handSaid').textContent = 'Copied.'; }
      catch { $('handCsv').select(); $('handSaid').textContent = 'Press Ctrl+C or Cmd+C to copy the selected text.'; }
    };
  }));
};

/* ---------- opening, dropping, pasting ---------- */
$('open').onclick = () => $('file').click();
$('file').onchange = () => { const f = $('file').files[0]; $('file').value = ''; if (f) openFile(f); };
$('noticeClose').onclick = () => notice('');
let over = 0;
const carries = e => e.dataTransfer && [...e.dataTransfer.types].includes('Files');
document.addEventListener('dragenter', e => { if (carries(e)) { over++; $('drop').hidden = false; } });
document.addEventListener('dragleave', e => { if (carries(e) && --over <= 0) { over = 0; $('drop').hidden = true; } });
document.addEventListener('dragover', e => { if (e.dataTransfer) e.preventDefault(); });
document.addEventListener('drop', e => {
  if (typing(e) && !carries(e)) return;
  e.preventDefault();
  over = 0; $('drop').hidden = true;
  const f = e.dataTransfer && e.dataTransfer.files[0];
  if (f) openFile(f); else notice('That was a link or text, not a file. Save the photograph on this computer first, then drop the file here.');
});
document.addEventListener('paste', e => {
  const f = e.clipboardData && [...e.clipboardData.files][0];
  if (f) { e.preventDefault(); openFile(f); }
});

/* ---------- samples and accuracy ---------- */
async function thumbnails(list, canvases) {              // one after the other, once the first photograph is done
  for (let i = 0; i < list.length; i++) {
    try {
      const p = await decode(await asset(list[i].file)), c = canvases[i];
      c.width = 320; c.height = 240;
      const f = Math.max(320 / p.w, 240 / p.h), g = c.getContext('2d');
      g.imageSmoothingQuality = 'high';
      g.drawImage(p.canvas, (320 - p.w * f) / 2, (240 - p.h * f) / 2, p.w * f, p.h * f);
    } catch (e) { console.error(e); }
  }
}
function listSamples(list) {
  const canvases = list.map(s => {
    const li = document.createElement('li'), b = document.createElement('button'), c = document.createElement('canvas'), t = document.createElement('span');
    b.type = 'button'; b.dataset.id = s.id; b.setAttribute('aria-pressed', 'false');
    t.textContent = s.title;
    b.append(c, t);
    b.onclick = () => { openSample(s); $('stage').scrollIntoView({ block: 'nearest' }); };
    li.append(b); $('samples').append(li);
    return c;
  });
  $('tray').hidden = !list.length;
  return canvases;
}
async function accuracy() {
  let a;
  try { a = await assetJson('samples/accuracy.json'); } catch { return; }
  const num = v => typeof v === 'number' && Number.isFinite(v);
  const rows = [
    [a.border_error_um, v => [v.toFixed(0), 'µm'], 'between the network’s border and the one drawn by the dataset’s authors, on average, where the border can be seen'],
    [a.mean_width_error_um, v => [v.toFixed(1), 'µm'], 'error of the mean width, on average'],
    [a.max_width_error_um, v => [v.toFixed(0), 'µm'], 'error of the largest width, on average'],
    [a.edge_found_share, v => [String(Math.round(v * 100)), '%'], 'of the photographs: the cutting edge was found without help'],
    [a.refused_unrelated_share, v => [String(Math.round(v * 100)), '%'], 'of pictures that show no insert were refused'],
  ].filter(r => num(r[0]));
  if (!rows.length) return;
  const names = Array.isArray(a.inserts) ? a.inserts.map(String) : [];
  $('accTitle').textContent = 'Tested on ' + (num(a.photographs) ? `${a.photographs} photographs of ` : '') + (names.length ? `inserts it never saw: ${names.join(', ').replace(/, ([^,]*)$/, ' and $1')}` : 'inserts it never saw');
  for (const [v, format, text] of rows) {
    const d = document.createElement('div'), t = document.createElement('dt'), n = document.createElement('dd'), u = document.createElement('small'), [value, unit] = format(v);
    t.textContent = text; n.textContent = value; u.textContent = unit;
    n.append(u); d.append(t, n); $('accList').append(d);
  }
  $('accNote').textContent = typeof a.note === 'string' ? a.note : '';
  $('accuracy').hidden = false;
}

/* ---------- start ---------- */
const watcher = new ResizeObserver(() => { if (S.photo) { if (S.fitted) S.view.s = fitScale(); keepIn(); } redraw(); });
watcher.observe(frame); watcher.observe(chart);
addEventListener('pagehide', e => { if (engine && !e.persisted) engine.then(e => e.dispose && e.dispose(), () => {}); });

async function start(kept) {
  paint();
  wait('Loading the network');
  const loading = loadEngine();
  accuracy();
  let list = [];
  try { list = await assetJson('samples/samples.json'); } catch (e) { console.error(e); }
  if (!Array.isArray(list)) list = [];
  const canvases = listSamples(list), first = list.find(s => s.id === (kept && kept.sample)) || list[0];
  if (first) await openSample(first);
  else { $('statusTitle').textContent = 'Open a photograph'; $('statusText').textContent = 'The sample photographs could not be loaded.'; }
  await loading.catch(e => { console.error(e); if (!S.photo) { S.failed = e; wait(''); paint(); } });
  if (!S.photo) wait('');
  await queue;
  thumbnails(list, canvases);
}
/* After a new version of the page reloads it, go back to the same sample. */
const hot = window.claude && window.claude.hot;
if (hot && hot.snapshot) hot.snapshot(() => ({ sample: S.photo && S.photo.sample ? S.photo.sample.id : null }));
if (hot && hot.ready) hot.ready(start); else start(hot && hot.data);
}
