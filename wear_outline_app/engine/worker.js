/* Finds the outline of the flank wear land in one photograph. Runs in a web worker, or in Node for the tests.

   The steps are the same as in the Python code of the project (hidden_boundary/):
     1. silhouette + fitCurve   the cutting edge as a smooth curve, by image processing only   (strip.py)
     2. straighten              the flank as a strip: columns along the edge, rows are depth    (strip.py)
     3. network                 row of the lower wear border and "can I see it" per column      (data.py, train.py)
   Extra steps, because people will upload any photograph: other scales, other orientations, clicked edges, refusal. */
'use strict';

const UM = 2, PAD = 16, ROWS = 256;        // micrometres per strip pixel, strip rows outside the edge, all strip rows
const NATIVE = 0.99055, NATIVE_WIDTH = 2048;   // photograph pixels per micrometre in the 150x view, and its width
/* When to refuse or warn. Set on 90 photographs of ExtraDrey inserts (never CT002, CT011, CT012) against 95 unrelated
   pictures. See README.md. score = inlier share x share of the edge with more texture on the tool side x length.
   blur = rows between the 5 and 95 percent points of the network's border, median over the columns. */
const LIMITS = { score: [0.2, 0.5], seen: [0.5, 0.7], blur: [75, 20], surface: 1 };   // [refuse, doubtful]
const TOL = 10;                            // an outline point this close to the curve (pixels) counts as on the edge
let session = null, runtime = null;        // (the runtime's own script claims the name "ort")

// ---------------------------------------------------------------- small helpers

/** Repeatable random numbers, so the same photograph always gives the same outline. */
function random(seed) {
  return () => {
    seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const mean = a => a.reduce((s, v) => s + v, 0) / a.length;
function quantile(values, q) {
  const s = Float64Array.from(values).sort(), i = (s.length - 1) * q, j = Math.floor(i);
  return s.length ? s[j] + (s[Math.min(j + 1, s.length - 1)] - s[j]) * (i - j) : NaN;
}

/** Index with mirrored borders (dcb|abcd|cba), the default of OpenCV filters. */
function mirror(i, n) {
  if (n === 1) return 0;
  while (i < 0 || i >= n) i = i < 0 ? -i : 2 * n - 2 - i;
  return i;
}

/** Gaussian blur of one float channel. */
function blur(src, w, h, sigma, reach) {
  const k = new Float32Array(reach + 1);
  let sum = 0;
  for (let i = 0; i <= reach; i++) { k[i] = Math.exp(-i * i / (2 * sigma * sigma)); sum += i ? 2 * k[i] : k[i]; }
  for (let i = 0; i <= reach; i++) k[i] /= sum;
  const tmp = new Float32Array(w * h), out = new Float32Array(w * h), row = new Float32Array(w + 2 * reach);
  for (let y = 0; y < h; y++) {
    for (let x = -reach; x < w + reach; x++) row[x + reach] = src[y * w + (x >= 0 && x < w ? x : mirror(x, w))];
    for (let x = 0, o = y * w; x < w; x++, o++) {
      const c = x + reach;
      let s = k[0] * row[c];
      for (let i = 1; i <= reach; i++) s += k[i] * (row[c - i] + row[c + i]);
      tmp[o] = s;
    }
  }
  for (let y = 0; y < h; y++) {
    const o = y * w;
    for (let x = 0; x < w; x++) out[o + x] = k[0] * tmp[o + x];
    for (let i = 1; i <= reach; i++) {
      const a = mirror(y - i, h) * w, b = mirror(y + i, h) * w, f = k[i];
      for (let x = 0; x < w; x++) out[o + x] += f * (tmp[a + x] + tmp[b + x]);
    }
  }
  return out;
}

/** Binary dilation (grow = true) or erosion with a (2r+1) square. Pixels outside the photograph are ignored. */
function morph(m, w, h, r, grow) {
  const tmp = new Uint8Array(w * h), out = new Uint8Array(w * h), count = new Int32Array(w);
  for (let y = 0; y < h; y++) {
    let c = 0;
    const o = y * w;
    for (let x = 0; x < Math.min(r, w); x++) c += m[o + x];
    for (let x = 0; x < w; x++) {
      if (x + r < w) c += m[o + x + r];
      if (x - r - 1 >= 0) c -= m[o + x - r - 1];
      tmp[o + x] = grow ? (c > 0 ? 1 : 0) : (c === Math.min(w - 1, x + r) - Math.max(0, x - r) + 1 ? 1 : 0);
    }
  }
  for (let y = 0; y < Math.min(r, h); y++) for (let x = 0; x < w; x++) count[x] += tmp[y * w + x];
  for (let y = 0; y < h; y++) {
    if (y + r < h) for (let x = 0, o = (y + r) * w; x < w; x++) count[x] += tmp[o + x];
    if (y - r - 1 >= 0) for (let x = 0, o = (y - r - 1) * w; x < w; x++) count[x] -= tmp[o + x];
    const all = Math.min(h - 1, y + r) - Math.max(0, y - r) + 1;
    for (let x = 0, o = y * w; x < w; x++) out[o + x] = grow ? (count[x] > 0 ? 1 : 0) : (count[x] === all ? 1 : 0);
  }
  return out;
}

/** Mask of the largest connected region where m equals `value`, or null. */
function largest(m, w, h, value) {
  const label = new Int32Array(w * h), stack = new Int32Array(w * h);
  let n = 0, best = 0, size = 0;
  for (let s = 0; s < m.length; s++) {
    if (m[s] !== value || label[s]) continue;
    let top = 0, area = 0;
    label[s] = ++n;
    stack[top++] = s;
    while (top) {
      const p = stack[--top], x = p % w, y = (p - x) / w;
      area++;
      for (let v = Math.max(0, y - 1); v <= Math.min(h - 1, y + 1); v++)
        for (let u = Math.max(0, x - 1); u <= Math.min(w - 1, x + 1); u++) {
          const q = v * w + u;
          if (m[q] === value && !label[q]) { label[q] = n; stack[top++] = q; }
        }
    }
    if (area > size) { size = area; best = n; }
  }
  return best ? { mask: label.map(l => (l === best ? 1 : 0)), size } : null;
}

// ---------------------------------------------------------------- the photograph at a scale the constants were made for

/** Resize so that one micrometre covers 0.66 to 0.99 pixels. The pixel sizes below were set on such photographs. */
function rescale(img, pxPerUm) {
  const p = pxPerUm > 0 ? pxPerUm : NATIVE * img.width / NATIVE_WIDTH;
  let s = p > 1.1 ? NATIVE / p : p < 0.6 ? 0.66124 / p : 1;
  s = Math.min(s, Math.sqrt(9e6 / (img.width * img.height)));      // very large pictures: keep the time bounded
  if (s > 0.99 && s < 1.01) return { img, s: 1, p };
  const w = Math.max(1, Math.round(img.width * s)), h = Math.max(1, Math.round(img.height * s));
  return { img: resize(img, w, h), s, p: p * s };
}

/** Area average when shrinking, linear interpolation when enlarging. Weights per output pixel, one axis at a time. */
function resize(img, w, h) {
  const axis = (n, m) => {
    const r = n / m, reach = Math.max(1, r), out = [];
    for (let i = 0; i < m; i++) {
      const c = (i + 0.5) * r - 0.5, from = Math.ceil(c - reach), a = [];
      let sum = 0;
      for (let j = from; j <= c + reach; j++) { const f = Math.max(0, 1 - Math.abs(j - c) / reach); a.push([clamp(j, 0, n - 1), f]); sum += f; }
      out.push(a.filter(q => q[1] > 0).map(q => [q[0], q[1] / sum]));
    }
    return out;
  };
  const X = axis(img.width, w), Y = axis(img.height, h), W = img.width, D = img.data;
  const tmp = new Float32Array(w * img.height * 3), data = new Uint8ClampedArray(w * h * 4);
  for (let x = 0; x < w; x++) for (const [j, f] of X[x])
    for (let y = 0; y < img.height; y++) {
      const a = (y * W + j) * 4, b = (y * w + x) * 3;
      tmp[b] += f * D[a]; tmp[b + 1] += f * D[a + 1]; tmp[b + 2] += f * D[a + 2];
    }
  const line = new Float32Array(w * 3);
  for (let y = 0; y < h; y++) {
    line.fill(0);
    for (const [j, f] of Y[y]) for (let i = 0, o = j * w * 3; i < line.length; i++) line[i] += f * tmp[o + i];
    for (let x = 0; x < w; x++) for (let c = 0; c < 4; c++) data[(y * w + x) * 4 + c] = c < 3 ? line[x * 3 + c] : 255;
  }
  return { width: w, height: h, data };
}

// ---------------------------------------------------------------- 1. the cutting edge

/** The burned-in scale bar and its label occupy this bottom right corner. */
const labelZone = (w, h) => [Math.floor(0.9 * w), Math.floor(0.9 * h)];

/** Fine texture. The tool in focus has it, the background behind the edge is out of focus. */
function texture(img) {
  const { width: w, height: h, data: d } = img, g = new Float32Array(w * h);
  for (let i = 0, j = 0; i < g.length; i++, j += 4) g[i] = Math.max(d[j], d[j + 1], d[j + 2]);
  const a = blur(g, w, h, 1, 4), b = blur(g, w, h, 4, 16);
  for (let i = 0; i < a.length; i++) a[i] = Math.abs(a[i] - b[i]);
  const e = blur(a, w, h, 5, 20), [x0, y0] = labelZone(w, h);
  for (let y = y0; y < h; y++) e.fill(0, y * w + x0, (y + 1) * w);
  return e;
}

/** Outline points between tool and background. `corner` [right, bottom] says which corner shows only background. */
function silhouette(e, w, h, corner) {
  const [x0, y0] = labelZone(w, h), n = Math.min(200, w, h), patch = [];
  const sx = corner[0] ? w - n : 0, sy = corner[1] ? h - n : 0;
  // the corner with the scale bar is blank, so its patch is taken just above
  const up = corner[0] && corner[1] ? Math.min(sy, h - y0) : 0;
  for (let y = sy - up; y < sy - up + n; y++) for (let x = sx; x < sx + n; x++) patch.push(e[y * w + x]);
  const limit = quantile(patch, 0.5) + 2;
  let m = new Uint8Array(w * h);
  for (let i = 0; i < m.length; i++) m[i] = e[i] > limit ? 1 : 0;
  m = morph(morph(m, w, h, 12, true), w, h, 12, false);            // close gaps in the tool
  m = morph(morph(m, w, h, 7, false), w, h, 7, true);              // drop specks in the background
  const part = largest(m, w, h, 1);
  // background = largest region that is not tool, so holes inside the tool are ignored
  const back = part && largest(part.mask, w, h, 0);
  if (!back) return null;
  const b = back.mask, pts = [];
  let sum = 0, cx = 0, cy = 0;
  for (let y = 0; y < h; y += 16) for (let x = 0; x < w; x += 16) if (!b[y * w + x]) { sum++; cx += x; cy += y; }
  for (let y = 7; y < h - 7; y++) for (let x = 7; x < w - 7; x++) {
    const i = y * w + x;
    if (b[i] || !(b[i - 1] || b[i + 1] || b[i - w] || b[i + w])) continue;
    if (!(y > y0 - 12 && x > x0 - 12)) pts.push([x, y]);
  }
  return { pts, centre: [cx / sum, cy / sum] };
}

/** Least squares v = c0 u^2 + c1 u + c2. */
function parabola(u, v, use) {
  let m = [0, 0, 0, 0, 0], r = [0, 0, 0], L = 1;
  for (let i = 0; i < u.length; i++) if (use[i]) L = Math.max(L, Math.abs(u[i]));
  for (let i = 0; i < u.length; i++) {
    if (!use[i]) continue;
    const x = u[i] / L;
    for (let k = 0, q = 1; k < 5; k++, q *= x) { m[k] += q; if (k < 3) r[k] += q * v[i]; }
  }
  const det = (a, b, c, d, e, f, g, h, i) => a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g);
  const [s0, s1, s2, s3, s4] = m, D = det(s4, s3, s2, s3, s2, s1, s2, s1, s0);
  if (Math.abs(D) < 1e-12) return null;
  return [det(r[2], s3, s2, r[1], s2, s1, r[0], s1, s0) / D / (L * L), det(s4, r[2], s2, s3, r[1], s1, s2, r[0], s0) / D / L,
    det(s4, s3, r[2], s3, s2, r[1], s2, s1, r[0]) / D];
}
const at = (c, u) => (c[0] * u + c[1]) * u + c[2];

/** Robust quadratic through the outline points. `steep` = the edge runs top to bottom rather than left to right. */
function fitCurve(outline, steep) {
  const all = outline.pts;
  if (all.length < 400) return null;
  const rnd = random(1), pick = n => Math.floor(rnd() * n);
  const p = all.slice();
  for (let i = 0; i < Math.min(600, p.length); i++) { const j = i + pick(p.length - i); [p[i], p[j]] = [p[j], p[i]]; }
  p.length = Math.min(600, p.length);
  // direction from the best straight line, then a quadratic about it
  let best = -1, q, t;
  for (let k = 0; k < 600; k++) {
    const a = p[pick(p.length)], b = p[pick(p.length)], dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy);
    if (L <= 200 || Math.abs(steep ? dy : dx) <= 0.35 * L) continue;
    let n = 0;
    for (const c of p) if (Math.abs((c[1] - a[1]) * dx - (c[0] - a[0]) * dy) < 2 * TOL * L) n++;
    if (n > best) { best = n; q = a; t = [dx / L, dy / L]; }
  }
  if (best < 0) return null;
  const near = P => P.filter(c => Math.abs((c[1] - q[1]) * t[0] - (c[0] - q[0]) * t[1]) < 150);
  const s = near(p), o = [mean(s.map(c => c[0])), mean(s.map(c => c[1]))];
  if ((outline.centre[1] - o[1]) * t[0] - (outline.centre[0] - o[0]) * t[1] < 0) t = [-t[0], -t[1]];   // normal points into the tool
  const local = P => [P.map(c => (c[0] - o[0]) * t[0] + (c[1] - o[1]) * t[1]), P.map(c => (c[1] - o[1]) * t[0] - (c[0] - o[0]) * t[1])];
  const [u, v] = local(s), a = Math.min(...u), b = Math.max(...u), L = b - a;
  let c = null;
  best = 0;
  for (let k = 0; k < 500; k++) {
    const i = [pick(u.length), pick(u.length), pick(u.length)].sort((x, y) => u[x] - u[y]), [A, B, C] = i.map(j => u[j]);
    if (B - A < 0.15 * L || C - B < 0.15 * L) continue;
    const s1 = (v[i[1]] - v[i[0]]) / (B - A), s2 = (v[i[2]] - v[i[1]]) / (C - B), c0 = (s2 - s1) / (C - A);
    if (Math.abs(c0) * L * L / 4 > 0.03 * L) continue;             // more bent than a cutting edge
    const c1 = s1 - c0 * (A + B), f = [c0, c1, v[i[0]] - (c0 * A + c1) * A];
    let n = 0;
    for (let j = 0; j < u.length; j++) if (Math.abs(at(f, u[j]) - v[j]) < TOL) n++;
    if (n > best) { best = n; c = f; }
  }
  if (!c) return null;
  // refine on every outline point, not only the sample: less random scatter than 600 points give
  const [U, V] = local(near(all));
  let use = U.map((x, i) => Math.abs(at(c, x) - V[i]) < TOL);
  for (let k = 0; k < 3; k++) { c = parabola(U, V, use) || c; use = U.map((x, i) => Math.abs(at(c, x) - V[i]) < TOL); }
  return { o, t, c, a, b, inlier: use.filter(Boolean).length / use.length };
}

/** Curve through clicked points: a line for two, a quadratic for more. */
function clickedCurve(pts, side, e, w, h) {
  let far = [pts[0], pts[1]], L = 0;
  for (const p of pts) for (const q of pts) { const d = Math.hypot(p[0] - q[0], p[1] - q[1]); if (d > L) { L = d; far = [p, q]; } }
  if (L < 1) return null;
  const o = [mean(pts.map(p => p[0])), mean(pts.map(p => p[1]))];
  let t = [(far[1][0] - far[0][0]) / L, (far[1][1] - far[0][1]) / L];
  const make = () => {
    const u = pts.map(p => (p[0] - o[0]) * t[0] + (p[1] - o[1]) * t[1]), v = pts.map(p => (p[1] - o[1]) * t[0] - (p[0] - o[0]) * t[1]);
    let c = pts.length > 2 ? parabola(u, v, u.map(() => true)) : null;
    if (!c) {                                                       // two points, or several at only two places
      const n = u.length, su = mean(u), sv = mean(v), k = u.reduce((s, x, i) => s + (x - su) * (v[i] - sv), 0) / u.reduce((s, x) => s + (x - su) ** 2, 0);
      c = [0, k, sv - k * su];
    }
    return { o, t, c, a: Math.min(...u), b: Math.max(...u), inlier: 1 };
  };
  let curve = make(), sign;
  if (side) {
    const u = clamp((side[0] - o[0]) * t[0] + (side[1] - o[1]) * t[1], curve.a, curve.b);
    sign = (side[1] - o[1]) * t[0] - (side[0] - o[0]) * t[1] - at(curve.c, u);
  } else {
    const s = sides(curve, e, w, h);
    sign = s.inside - s.outside;
  }
  if (sign < 0) { t = [-t[0], -t[1]]; curve = make(); }
  return curve;
}

/** Point at distance d (pixels, positive into the tool) from the curve at station u, and the unit normal there. */
function station(curve, u) {
  const { o, t, c } = curve, s = 2 * c[0] * u + c[1], r = Math.hypot(1, s), v = at(c, u);
  return { x: o[0] + u * t[0] - v * t[1], y: o[1] + u * t[1] + v * t[0], nx: (-s * t[0] - t[1]) / r, ny: (-s * t[1] + t[0]) / r };
}

/** Texture on both sides of the curve, 20 to 150 pixels away. */
function sides(curve, e, w, h) {
  const inside = [], outside = [], better = [], deep = [];
  for (let k = 0; k < 64; k++) {
    const q = station(curve, curve.a + (curve.b - curve.a) * (k + 0.5) / 64), one = [0, 0], n = [0, 0];
    for (let d = 20; d <= 150; d += 10) for (let j = 0; j < 2; j++) {
      const x = Math.round(q.x + (j ? -d : d) * q.nx), y = Math.round(q.y + (j ? -d : d) * q.ny);
      if (x >= 0 && y >= 0 && x < w && y < h) { one[j] += e[y * w + x]; n[j]++; }
    }
    for (let d = 60; d <= 200; d += 20) {
      const x = Math.round(q.x + d * q.nx), y = Math.round(q.y + d * q.ny);
      if (x >= 0 && y >= 0 && x < w && y < h) deep.push(e[y * w + x]);
    }
    if (n[0]) inside.push(one[0] / n[0]);
    if (n[1]) outside.push(one[1] / n[1]);
    if (n[0] && n[1]) better.push(one[0] / n[0] > one[1] / n[1] + 1 ? 1 : 0);
  }
  const m = a => (a.length ? quantile(a, 0.5) : 0);
  return { inside: m(inside), outside: m(outside), share: better.length ? mean(better) : 0, deep: m(deep) };
}

/** Try the photograph as it is, then turned by 90, 180 and 270 degrees. Turning only moves the background corner. */
function findEdge(e, w, h) {
  let best = null;
  for (const [corner, steep] of [[[1, 0], true], [[0, 1], true], [[0, 0], false], [[1, 1], false]]) {
    const s = silhouette(e, w, h, corner), c = s && fitCurve(s, steep);
    if (!c) continue;
    c.sides = sides(c, e, w, h);
    c.reach = (c.b - c.a) / Math.min(w, h);
    c.score = c.inlier * c.sides.share * Math.min(1, c.reach);
    if (!best || c.score > best.score) best = c;
    if (best.score > 0.45) break;                                   // plainly an edge, no need to turn the picture
  }
  return best;
}

// ---------------------------------------------------------------- 2. the strip

function straighten(img, curve, pxPerUm) {
  const { width: w, height: h } = img, k = pxPerUm * UM, W = Math.max(1, Math.ceil((curve.b - curve.a) / k));
  const st = Array.from({ length: W }, (_, i) => station(curve, curve.a + i * k));
  // smooth only the part of the photograph that the strip covers
  const xs = st.flatMap(q => [q.x - PAD * k * q.nx, q.x + (ROWS - PAD) * k * q.nx]), ys = st.flatMap(q => [q.y - PAD * k * q.ny, q.y + (ROWS - PAD) * k * q.ny]);
  const lo = (a, n) => clamp(Math.floor(a.reduce((p, v) => Math.min(p, v), 1e9)) - 6, 0, n - 1), hi = (a, n) => clamp(Math.ceil(a.reduce((p, v) => Math.max(p, v), -1e9)) + 7, 1, n);
  const bx = lo(xs, w), by = lo(ys, h), bw = Math.max(1, hi(xs, w) - bx), bh = Math.max(1, hi(ys, h) - by);
  const sigma = Math.max(0.4, 0.4 * k), reach = Math.round(sigma * 6 + 1) >> 1;
  const soft = [0, 1, 2].map(c => {
    const a = new Float32Array(bw * bh);
    for (let y = 0; y < bh; y++) for (let x = 0; x < bw; x++) a[y * bw + x] = img.data[((y + by) * w + x + bx) * 4 + c];
    return blur(a, bw, bh, sigma, Math.max(1, reach));
  });
  const [x0, y0] = labelZone(w, h), data = new Uint8ClampedArray(W * ROWS * 4), valid = new Uint8Array(W * ROWS);
  for (let r = 0; r < ROWS; r++) for (let i = 0; i < W; i++) {
    const q = st[i], d = (r - PAD) * k, X = q.x + d * q.nx, Y = q.y + d * q.ny, o = r * W + i;
    data[o * 4 + 3] = 255;
    if (!(X >= 0 && X < w - 1 && Y >= 0 && Y < h - 1) || (Y > y0 && X > x0)) continue;
    valid[o] = 1;
    const u = Math.floor(X), v = Math.floor(Y), fx = X - u, fy = Y - v, j = clamp(v - by, 0, bh - 2) * bw + clamp(u - bx, 0, bw - 2);
    for (let c = 0; c < 3; c++) {
      const s = soft[c];
      data[o * 4 + c] = (s[j] * (1 - fx) + s[j + 1] * fx) * (1 - fy) + (s[j + bw] * (1 - fx) + s[j + bw + 1] * fx) * fy;
    }
  }
  return { width: W, height: ROWS, data, valid, stations: st, k };
}

// ---------------------------------------------------------------- 3. the network

/** One run. `guess` holds a border row for the columns that need one, NaN elsewhere. */
async function run(strip, guess) {
  const W = strip.width, P = Math.ceil(W / 32) * 32, n = ROWS * P, x = new Float32Array(5 * n);
  const mu = [0.485, 0.456, 0.406], sd = [0.229, 0.224, 0.225];
  for (let r = 0; r < ROWS; r++) for (let i = 0; i < P; i++) {
    const o = r * P + i;
    for (let c = 0; c < 3; c++) x[c * n + o] = ((i < W ? strip.data[(r * W + i) * 4 + c] : 0) / 255 - mu[c]) / sd[c];
    x[3 * n + o] = (r - PAD) / 120 - 1;
    if (guess && guess[i] === guess[i]) x[4 * n + o] = Math.exp(-((r - guess[i]) ** 2) / 18);
  }
  const out = await session.run({ x: new runtime.Tensor('float32', x, [1, 5, ROWS, P]) });
  const a = out.depth.data, row = new Float64Array(P), spread = new Float64Array(P), p = new Float64Array(ROWS);
  for (let i = 0; i < P; i++) {
    let top = -Infinity, sum = 0;
    for (let r = 0; r < ROWS; r++) top = Math.max(top, a[r * P + i]);
    for (let r = 0; r < ROWS; r++) sum += p[r] = Math.exp(a[r * P + i] - top);
    // median of the distribution, read between rows, and its 5 to 95 percent width
    const cut = [0.05, 0.5, 0.95].map(q => {
      let c = 0, r = 0;
      while (r < ROWS - 1 && c + p[r] < q * sum) c += p[r++];
      return r - 0.5 + (q * sum - c) / p[r];
    });
    row[i] = clamp(cut[1], 0, ROWS - 1);
    spread[i] = cut[2] - cut[0];
  }
  return { row, spread, seen: Float64Array.from(out.vis.data) };
}

/** Straight line between the seen ends of each gap (median of five columns), constant beyond the last. */
function linear(y, seen) {
  const i = [], out = Float64Array.from(y);
  for (let x = 0; x < y.length; x++) if (seen[x]) i.push(x);
  const med = (a, b) => quantile(i.slice(Math.max(0, a), b).map(x => y[x]), 0.5);
  const first = med(0, 5), last = med(i.length - 5, i.length);
  for (let x = 0; x < y.length; x++) if (x <= i[0]) out[x] = first; else if (x >= i[i.length - 1]) out[x] = last;
  for (let j = 0; j + 1 < i.length; j++) {
    if (i[j + 1] - i[j] === 1) continue;
    const a = med(j - 4, j + 1), b = med(j + 1, j + 6);
    for (let x = i[j] + 1; x < i[j + 1]; x++) out[x] = a + (b - a) * (x - i[j]) / (i[j + 1] - i[j]);
  }
  return out;
}

/** First pass reads the border that shows. The second starts from a line across the hidden columns. */
async function network(strip) {
  const one = await run(strip, null), W = strip.width, D = strip.data, bright = i => { const o = (26 * W + i) * 4; return D[o] + D[o + 1] + D[o + 2] > 0; };
  const seen = Array.from(one.row, (_, i) => i < W && one.seen[i] > 0 && bright(i));
  const n = seen.filter(Boolean).length, inPhoto = i => i < W && strip.valid[(PAD + 10) * W + i];
  let row = one.row, spread = one.spread;
  // the second pass only fills hidden columns, so it is skipped when no column in the photograph is hidden
  if (n > 20 && seen.some((s, i) => !s && inPhoto(i))) {
    const line = linear(one.row, seen);
    const two = await run(strip, line.map((v, i) => (seen[i] ? NaN : v)));
    row = two.row;
    spread = two.spread;
  }
  return { row, spread, see: Array.from({ length: W }, (_, i) => one.seen[i] > 0 && !!inPhoto(i)) };
}

// ---------------------------------------------------------------- all steps

const EMPTY = { edge: [], border: [], seen: [], widthUm: null, strip: { width: 0, height: ROWS, data: new Uint8ClampedArray(0) }, stripBorderRow: [] };

async function analyse(photo, { pxPerUm = null, edge = null, toolSide = null } = {}, onStage = () => {}) {
  const t0 = performance.now(), ms = { edge: 0, strip: 0, network: 0, total: 0 }, known = pxPerUm > 0, reasons = [];
  const stats = { meanUm: null, maxUm: null, maxIndex: null, seenShare: 0, lengthUm: null, inlier: null };
  const done = (status, more) => { ms.total = performance.now() - t0; return { status, reasons, autoEdge: !edge, ...EMPTY, stats, ms, ...more }; };
  onStage('edge');
  if (!(photo.width >= 64 && photo.height >= 64)) { reasons.push('too_small'); return done('refused'); }
  const { img, s, p } = rescale(photo, pxPerUm), { width: w, height: h } = img;
  const toWork = q => [(q[0] + 0.5) * s - 0.5, (q[1] + 0.5) * s - 0.5], toPhoto = (x, y) => [(x + 0.5) / s - 0.5, (y + 0.5) / s - 0.5];
  let curve;
  if (edge) {
    const pts = edge.map(toWork);
    curve = pts.length > 1 ? clickedCurve(pts, toolSide && toWork(toolSide), toolSide ? null : texture(img), w, h) : null;
  } else curve = findEdge(texture(img), w, h);
  ms.edge = performance.now() - t0;
  if (!curve) { reasons.push('edge_not_found'); return done('refused'); }
  stats.inlier = curve.inlier;
  if (known) stats.lengthUm = (curve.b - curve.a) / p;

  onStage('strip');
  let t = performance.now();
  const strip = straighten(img, curve, p), W = strip.width;
  ms.strip = performance.now() - t;

  onStage('network');
  t = performance.now();
  const net = await network(strip);
  ms.network = performance.now() - t;

  onStage('outline');
  const row = Array.from(net.row.subarray(0, W)), k = strip.k;
  const seen = row.map((r, i) => net.see[i] && !!strip.valid[clamp(Math.round(r), 0, ROWS - 1) * W + i]);
  const width = row.map(r => (r - PAD) * UM), idx = seen.flatMap((q, i) => (q ? [i] : []));
  stats.seenShare = idx.length / W;
  if (known && idx.length) {
    stats.meanUm = mean(idx.map(i => width[i]));
    stats.maxIndex = idx.reduce((m, i) => (width[i] > width[m] ? i : m), idx[0]);
    stats.maxUm = width[stats.maxIndex];
  } else if (idx.length) stats.maxIndex = idx.reduce((m, i) => (width[i] > width[m] ? i : m), idx[0]);
  return done(judge(curve, !edge, stats.seenShare, quantile(net.spread.subarray(0, W), 0.5), s, reasons), {
    edge: strip.stations.map(q => toPhoto(q.x, q.y)),
    border: strip.stations.map((q, i) => toPhoto(q.x + (row[i] - PAD) * k * q.nx, q.y + (row[i] - PAD) * k * q.ny)),
    seen, widthUm: known ? width : null,
    strip: { width: W, height: ROWS, data: strip.data }, stripBorderRow: row,
    debug: { score: curve.score, reach: curve.reach, sides: curve.sides, spread: Array.from(net.spread.subarray(0, W)), vis: net.see },
  });
}

/** Honest answer: adds the reasons and returns the status. Edge rules apply only to an edge the engine found itself. */
function judge(curve, auto, seenShare, blurRows, upscaled, reasons) {
  let refuse = false;
  const rule = (bad, warn, code) => { if (bad || warn) reasons.push(code); refuse = refuse || bad; };
  if (auto) {
    const no = curve.score < LIMITS.score[0] || curve.sides.deep < LIMITS.surface;   // no edge, or a line with a blank surface behind it
    rule(no, curve.score < LIMITS.score[1], no ? 'edge_not_found' : 'edge_weak');
  }
  rule(seenShare < LIMITS.seen[0], seenShare < LIMITS.seen[1], 'border_mostly_unseen');
  rule(blurRows > LIMITS.blur[0], blurRows > LIMITS.blur[1], 'unlike_training');
  rule(false, upscaled > 3, 'too_small');
  return refuse ? 'refused' : reasons.length ? 'doubtful' : 'good';
}

/** Start the runtime. `mjs` is the address of its loader script, `wasm` and `model` are bytes. */
async function start(ort, mjs, wasm, model) {
  runtime = ort;
  ort.env.wasm.numThreads = 1;                                      // more threads need special server headers
  ort.env.wasm.wasmPaths = { mjs };
  ort.env.wasm.wasmBinary = wasm;
  session = await ort.InferenceSession.create(new Uint8Array(model), { executionProviders: ['wasm'], graphOptimizationLevel: 'all' });
}

if (typeof importScripts === 'function') {
  self.onmessage = async ({ data: m }) => {
    try {
      if (m.type === 'load') {
        importScripts(m.ort);
        await start(self.ort, m.mjs, m.wasm, m.model);
        self.postMessage({ id: m.id, result: true });
      } else {
        const result = await analyse(m.photo, m.options, stage => self.postMessage({ id: m.id, stage }));
        self.postMessage({ id: m.id, result }, [result.strip.data.buffer]);
      }
    } catch (error) {
      self.postMessage({ id: m.id, error: String((error && error.stack) || error) });
    }
  };
} else if (typeof module !== 'undefined') module.exports = { start, analyse, texture, silhouette, fitCurve, findEdge, straighten };
