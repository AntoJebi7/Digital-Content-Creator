// UI motion. A screen is written as plain state, the engine works out every movement between two states.
//
//   UI.run({ size, seconds, state, view }, (f) => { f.wait(.5); f.click('save', (s) => { s.saved = true; }); });
//
// view(state, L) gives HTML. A part with the same data-key before and after travels, grows and changes colour on its own way:
// shared elements, sorted lists, folding panels, tabs, filters and new layouts all come from this one rule.
// Everything is a pure function of the time: the same second always gives the same picture.
(() => {
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, p) => a + (b - a) * p;
  const E = {
    move: (p) => { p = clamp(p); return p < .5 ? 16 * p ** 5 : 1 - (-2 * p + 2) ** 5 / 2; },   // long ways
    land: (p) => 1 - (1 - clamp(p)) ** 4,                                                      // things that arrive
    leave: (p) => clamp(p) ** 2,
    spring: (p) => { p = clamp(p); return p === 1 ? 1 : 1 - Math.exp(-7 * p) * Math.cos(9 * p) * (1 - p); },
    hand: (p) => { p = clamp(p); return p * p * p * (10 + p * (6 * p - 15)); },                // least jerk, as a hand moves
    even: (p) => clamp(p),
  };
  const NUM = /-?\d*\.?\d+(?:e-?\d+)?/g, rgba = (s) => s.replace(/rgb\(([^)]+)\)/g, 'rgba($1, 1)');
  const skeleton = (s) => s.replace(NUM, '#');
  function blend(a, b, p) {                                                                    // two CSS or SVG strings of the same build
    if (a === b || p >= 1) return b; if (p <= 0) return a;
    if (skeleton(a) !== skeleton(b)) return p < .5 ? a : b;
    const B = b.match(NUM) || []; let i = 0; return a.replace(NUM, (x) => { const v = mix(+x, +B[i++], p); return Math.abs(v) < 1e-6 ? '0' : String(+v.toFixed(3)); });
  }
  const shadow = (s, o) => { if (s !== 'none') return rgba(s); return o === 'none' ? s : rgba(o).replace(/rgba\((\d+), (\d+), (\d+), [\d.]+\)/g, 'rgba($1, $2, $3, 0)'); };
  function roll(a, b, p) {                                                                     // 1,204 on its way to 3,480 keeps its commas and decimals
    const R = /\d[\d,]*(?:\.\d+)?/g, A = a.match(R) || [], B = b.match(R) || []; if (p >= 1 || A.length !== B.length) return b; let i = 0;
    return b.replace(R, (x) => { const u = +A[i++].replace(/,/g, ''), v = +x.replace(/,/g, ''), d = (x.split('.')[1] || '').length; return mix(u, v, p).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d, useGrouping: x.includes(',') || (v >= 1000 && !/^\d{4}$/.test(x)) || (u >= 1000 && A[i - 1].includes(',')) }); });
  }
  const rng = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

  const ZONE = { reels: [.14, .06, .35, .06], stories: [.14, .06, .2, .06], shorts: [.15, .178, .35, .06], tiktok: [.125, .278, .344, .111], none: null };   // the same as ../fit.js: top, right, bottom, left
  const KEEP = ['backgroundColor', 'backgroundImage', 'color', 'borderTopWidth', 'borderRightWidth', 'borderBottomWidth', 'borderLeftWidth', 'borderTopColor', 'borderRightColor', 'borderBottomColor', 'borderLeftColor', 'borderTopStyle', 'borderRightStyle', 'borderBottomStyle', 'borderLeftStyle', 'borderTopLeftRadius', 'borderTopRightRadius', 'borderBottomLeftRadius', 'borderBottomRightRadius', 'boxShadow', 'fontSize', 'fontWeight', 'fontFamily', 'fontStyle', 'fontVariantNumeric', 'letterSpacing', 'lineHeight', 'textAlign', 'textDecorationLine', 'paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft', 'filter'];
  const css = (k) => k.replace(/[A-Z]/g, (c) => '-' + c.toLowerCase());

  class Film {
    constructor(o) {
      this.o = o; this.size = o.size; this.S = structuredClone(o.state || {}); this.S.$ = { hover: null, down: null, focus: null, drag: null }; this.S.v ||= {}; this.S.scroll ||= {}; this.S.sel ||= {};
      this.T = 0; this.segs = []; this.moves = []; this.cam = []; this.acts = []; this.drags = []; this.touch = !!o.touch; this.r = rng(o.seed || 7); this.calm = !!o.calm; this.pace = o.pace || 1;
      const w = o.size.w, h = o.size.h, tall = w / h < .8, Z = tall ? ZONE[o.zone || 'reels'] : null;      // tall films: words stay clear of the buttons and captions of the app they are shown in
      const x = Z ? Math.round(w * Z[3]) : 0, y = Z ? Math.round(h * Z[0]) : 0, bw = Z ? Math.round(w * (1 - Z[1])) - x : w, bh = Z ? Math.round(h * (1 - Z[2])) - y : h, q = bw / bh;
      this.L = { w: bw, h: bh, kind: q < .8 ? 'tall' : q > 1.25 ? 'wide' : 'square', u: Math.min(bw, bh) / 1080, phone: tall, full: { x, y, w, h } };
      this.model = Object.assign(document.createElement('div'), { id: 'ui-model' }); this.stage = Object.assign(document.createElement('div'), { id: 'ui-stage' }); this.hand = Object.assign(document.createElement('div'), { id: 'ui-hand' });
      const at = `position:absolute;left:0;top:0;width:${w}px;height:${h}px;`; this.model.style.cssText = at + 'opacity:0;pointer-events:none;z-index:-1;overflow:hidden'; this.stage.style.cssText = at + 'transform-origin:0 0'; this.hand.style.cssText = 'position:absolute;left:0;top:0;z-index:99999;pointer-events:none';
      this.model.setAttribute('data-fit', 'off'); this.model.setAttribute('aria-hidden', 'true'); document.body.append(this.model, this.stage); this.stage.append(this.hand); this.pool = new Map();
      this.home = { x: w * .62, y: h * .82 }; this.segs.push({ t0: -9, dur: .001, from: new Map(), to: this.snap(), ease: 'even', why: 'start' });
    }
    // ---- reading a screen ----
    snap() {
      const F = this.L.full; this.model.innerHTML = `<div style="position:absolute;left:${F.x}px;top:${F.y}px;width:${this.L.w}px;height:${this.L.h}px">${this.o.view(this.S, this.L)}</div>`; const out = new Map(); let n = 0; const full = { l: -1e4, t: -1e4, r: 1e5, b: 1e5, rad: [0, 0, 0, 0] };
      const walk = (e, c, i) => {
        const g = getComputedStyle(e); if (g.display === 'none' || g.visibility === 'hidden') return;
        const own = e.dataset?.key || e.dataset?.part, key = own || `${c.key}/${i}`, b = e.getBoundingClientRect(), anc = own ? [...c.anc, own] : c.anc, op = c.op * +g.opacity, z = c.z + (parseInt(g.zIndex) || 0), clip = c.clip;
        if (out.has(key)) throw new Error(`two parts share the key "${key}"`);
        const how = e.dataset?.enter ? { kind: e.dataset.enter, key, x: b.x, y: b.y, w: b.width, h: b.height, d: +(e.dataset.delay || 0) } : e.dataset?.delay ? { ...c.how, d: +e.dataset.delay } : c.how;
        const svg = e.tagName === 'svg', kids = [...e.children], leaf = svg || /^(IMG|CANVAS|VIDEO)$/.test(e.tagName) || !kids.length || (e.textContent.trim() && kids.every((k) => getComputedStyle(k).display === 'inline'));
        const st = {}; for (const k of KEEP) st[k] = /olor$/.test(k) ? rgba(g[k]) : g[k];
        const lh = parseFloat(g.lineHeight) || parseFloat(g.fontSize) * 1.3, inner = b.height - parseFloat(g.paddingTop) - parseFloat(g.paddingBottom), text = leaf && !svg && e.textContent.trim() ? e.textContent.trim() : '';
        let html = ''; if (leaf) { if (svg || e.tagName === 'IMG') { const k = e.cloneNode(true); k.removeAttribute('data-key'); k.setAttribute('style', 'display:block;width:100%;height:100%'); k.removeAttribute('class'); html = k.outerHTML; } else html = e.innerHTML; }
        if (own || leaf || st.backgroundColor.slice(-3) !== ' 0)' || g.backgroundImage !== 'none' || g.boxShadow !== 'none' || parseFloat(g.borderTopWidth) || parseFloat(g.borderBottomWidth))
          out.set(key, { key, own: !!own, anc, up: c.up, x: b.x, y: b.y, w: b.width, h: b.height, op, clip, z, n: n++, st, html, svg, text, roll: e.dataset?.roll !== undefined, flex: /flex/.test(g.display) ? `${g.justifyContent}|${g.alignItems}|${g.columnGap}` : '', one: inner < lh * 1.6, how, role: e.dataset?.role || '', live: e.dataset?.live || '', cur: e.dataset?.cursor || c.cur, fit: e.dataset?.fit || c.fit, dx: 0, dy: 0, sc: 1, ox: 0, oy: 0 });
        if (leaf) return; const up = out.has(key) ? [...c.up, key] : c.up, B = (k) => parseFloat(g[k]) || 0;
        const hid = /hidden|clip/.test(g.overflowX + g.overflowY), x0 = b.left + B('borderLeftWidth'), y0 = b.top + B('borderTopWidth'), x1 = b.right - B('borderRightWidth'), y1 = b.bottom - B('borderBottomWidth'), whole = x0 >= clip.l && y0 >= clip.t && x1 <= clip.r && y1 <= clip.b,
          inside = hid ? { l: Math.max(clip.l, x0), t: Math.max(clip.t, y0), r: Math.min(clip.r, x1), b: Math.min(clip.b, y1), rad: whole ? ['TopLeft', 'TopRight', 'BottomRight', 'BottomLeft'].map((k) => Math.max(0, B(`border${k}Radius`) - B('borderTopWidth'))) : clip.rad } : clip;
        kids.forEach((k, j) => walk(k, { key, anc, up, op, z, clip: inside, how, cur: e.dataset?.cursor || c.cur, fit: e.dataset?.fit || c.fit }, j));
      };
      [...this.model.children[0].children].forEach((e, i) => walk(e, { key: 'root', anc: [], up: [], op: 1, z: 0, clip: full, how: { kind: 'rise', d: 0 }, cur: '' }, i));
      return out;
    }
    // ---- what stands where at a time ----
    at(t) {
      let k = this.segs.length - 1; while (k > 0 && this.segs[k].t0 > t + 1e-9) k--; const g = this.segs[k], out = this.sample(g, t);
      for (const d of this.drags) if (t >= d.t0 && t < d.t1 && k >= d.seg) { const p = this.pointer(t); for (const q of out.values()) if (q.anc.includes(d.key)) { if (q.key.endsWith('~')) { out.delete(q.key); continue; } const b = d.base.get(q.key); if (b) { q.x = b.x; q.y = b.y; q.w = b.w; q.h = b.h; } q.dx = p.x - d.x; q.dy = p.y - d.y; if (b && b.clip.l > -9e3) q.clip = { l: b.clip.l + q.dx, r: b.clip.r + q.dx, t: b.clip.t + q.dy, b: b.clip.b + q.dy, rad: b.clip.rad }; q.carried = true; q.op = b ? b.op : q.op; q.z += 500; } }
      return out;
    }
    sample(g, t) {
      const out = new Map(), e = this.calm ? E.even : E[g.ease], P = e(clamp((t - g.t0) / g.dur)), linear = clamp((t - g.t0) / g.dur); g.swap ??= g.t0 >= 0 && [...g.from].some(([k, a]) => a.text && !g.to.has(k)) ? .32 : 0;   // when words leave, new words wait for them
      const stays = (h) => (h.key && g.from.has(h.key) && g.to.has(h.key) ? { ...h, kind: 'fade' } : h);   // a sheet that is already open does not slide in again with each new word
      for (const [key, b] of g.to) {
        const a = g.from.get(key);
        if (!a) { const over = b.z > 0 && b.how.kind !== 'rise', w = over || g.t0 < 0 ? 0 : this.calm ? .5 * g.dur : Math.max(g.swap, this.crowded(g, b) ? .5 : 0) * g.dur, d = (this.calm ? 0 : b.how.d) + w, p = E.land((t - g.t0 - d) / Math.max(.001, g.dur - w)); if (g.t0 < 0) { out.set(key, { ...b }); continue; } const q = { ...b, how: stays(b.how) }, on = b.up.findLast((k) => g.from.has(k) && g.to.has(k)), A = on && g.to.get(on), B = out.get(on);
          if (A && B && P < 1 && A.w > 1 && A.h > 1) { const fx = (b.x + b.w / 2 - A.x) / A.w, fy = (b.y + b.h / 2 - A.y) / A.h; if (Math.abs(B.w - A.w) + Math.abs(B.h - A.h) + Math.abs(B.x - A.x) + Math.abs(B.y - A.y) > 1) { q.x = B.x + fx * B.w - b.w / 2; q.y = B.y + fy * B.h - b.h / 2; } }   // stay at the same place inside a part that is still moving
          out.set(key, this.arrive(q, p, false)); continue; }
        if (P >= 1) { out.set(key, { ...b, rest: true }); continue; }
        if (this.calm && Math.abs(a.x + a.dx - b.x) + Math.abs(a.y + a.dy - b.y) + Math.abs(a.w - b.w) + Math.abs(a.h - b.h) > 16 * this.L.u) {   // without travel: it fades away here and comes back there
          const o = a.op * (1 - clamp(linear * 2.2)), n = b.op * clamp(linear * 2.2 - 1.2); if (o > .004) out.set(key + '~', { ...a, key: key + '~', op: o, gone: true, rest: false, n: b.n + .4, z: b.z }); out.set(key, { ...b, op: n }); continue; }
        const q = { ...b, st: {} }, fly = this.calm ? 1 : P;
        for (const k of ['x', 'y', 'w', 'h']) q[k] = mix(a[k] + (k === 'x' ? a.dx : k === 'y' ? a.dy : 0), b[k], fly);
        q.op = mix(a.op, b.op, clamp(P)); q.sc = mix(a.sc, 1, fly); q.ox = a.ox; q.oy = a.oy; q.clip = { l: mix(a.clip.l, b.clip.l, fly), t: mix(a.clip.t, b.clip.t, fly), r: mix(a.clip.r, b.clip.r, fly), b: mix(a.clip.b, b.clip.b, fly), rad: a.clip.rad.map((v, i) => mix(v, b.clip.rad[i], fly)) };
        if (Math.hypot(a.x + a.dx - b.x, a.y + a.dy - b.y) > 40 && linear < .9) { q.z = Math.max(a.z, b.z); q.lift = 1; }
        for (const k of KEEP) q.st[k] = k === 'boxShadow' ? blend(shadow(a.st[k], b.st[k]), shadow(b.st[k], a.st[k]), clamp(P)) : blend(a.st[k], b.st[k], /olor|adius|adding|idth|Size/.test(k) ? clamp(P) : linear);
        if (a.html !== b.html) { if (b.roll) { q.html = roll(a.html, b.html, E.land(linear)); } else if (b.svg && skeleton(a.html) === skeleton(b.html)) q.html = blend(a.html, b.html, P); else { q.old = a.html; q.oldOne = a.one; q.p = clamp(linear * 1.6); q.html = b.html; } }
        out.set(key, q);
      }
      for (const [key, a] of g.from) if (!g.to.has(key)) { const p = clamp((t - g.t0) / (g.dur * .42)); if (p < 1) { const q = this.arrive({ ...a, how: stays(a.how), gone: true }, 1 - E.leave(p), true), on = a.up.findLast((k) => g.to.has(k)); if (on) { const now = g.to.get(on); q.n = now.n + .5 + a.n / 1e5; q.z += now.z - (g.from.get(on)?.z ?? now.z); }   // what leaves stays on top of what it belonged to
        if (q.op > .004) out.set(key, q); } }
      const L = [...out.values()].filter((q) => q.lift); if (L.length) for (const q of out.values()) q.z += (q.lift || q.up.some((k) => out.get(k)?.lift)) ? 1 : 0;
      return out;
    }
    crowded(g, b) {                                                                            // a new word waits while its place is still taken or its own part still grows
      g.wait ??= new Map(); if (g.wait.has(b.key)) return g.wait.get(b.key); let r = false; if (b.text) { const on = b.up.findLast((k) => g.from.has(k) && g.to.has(k)); if (on) { const p = g.from.get(on), q = g.to.get(on); r = q.w - p.w > 2 && b.w > p.w * .5; }
        for (const [k, z] of g.to) { if (r) break; const a = g.from.get(k); if (!a || !a.text || a.z !== b.z || Math.abs(a.x - z.x) + Math.abs(a.y - z.y) + Math.abs(a.w - z.w) < 2) continue; r = a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h; } }
      g.wait.set(b.key, r); return r;
    }
    arrive(q, p, out) {                                                                        // a group moves as one: the way in belongs to the part that has data-enter
      const k = this.calm ? 'fade' : q.how.kind, r = 1 - p, g = q.how, o = { ...q };
      o.op = q.op * (k === 'up' || k === 'right' || k === 'left' || k === 'down' ? (p > 0 ? Math.min(1, p * 4) : 0) : clamp(p));
      if (k === 'rise') o.dy += r * (out ? -6 : 14) * this.L.u * 1.4; if (k === 'up') o.dy += r * (g.h + 60); if (k === 'down') o.dy -= r * (g.h + 60); if (k === 'right') o.dx += r * (g.w + 60); if (k === 'left') o.dx -= r * (g.w + 60);
      if (k === 'pop') { o.sc = q.sc * (1 - .06 * r); o.ox = g.x + g.w / 2; o.oy = g.y + g.h / 2; } if (k === 'grow') { o.sc = q.sc * (1 - .4 * r); o.ox = g.x + g.w / 2; o.oy = g.y + g.h / 2; } return o;
    }
    // ---- the pointer ----
    pointer(t) {
      let p = { ...this.home, on: 0, down: 0 }; for (const m of this.moves) { if (t < m.t0) break; const q = m.even ? E.move((t - m.t0) / (m.t1 - m.t0)) : E.hand((t - m.t0) / (m.t1 - m.t0)), n = Math.sin(Math.PI * q) * m.bend, dx = m.b.x - m.a.x, dy = m.b.y - m.a.y; p = { x: mix(m.a.x, m.b.x, q) - dy * n, y: mix(m.a.y, m.b.y, q) + dx * n, on: 1 }; }
      return p;
    }
    rect(key, t = this.T) { const n = this.at(Math.max(t, this.busy())).get(key); if (!n) throw new Error(`no part "${key}" on the screen at ${t.toFixed(2)} s. There are: ${[...this.at(t).values()].filter((q) => q.own).map((q) => q.key).slice(0, 40).join(', ')}`); return n; }
    busy() { const g = this.segs.at(-1); return g.t0 < 0 ? 0 : g.t0 + g.dur; }
    // ---- steps of the film ----
    wait(s) { this.T += s * this.pace; return this; }
    play(name, o = {}) { (this.extra ??= []).push([name, this.T, o]); return this; }                 // a sound of ../sound.js at this moment
    set(fn, { dur = .34, ease = 'move', why = 'set' } = {}) {
      const from = this.at(this.T); fn(this.S); this.segs.push({ t0: this.T, dur: Math.max(dur, 1 / 240), from, to: this.snap(), ease, why }); return this;
    }
    go(key, { quick = 1, spot } = {}) {                                                       // Fitts: far and small takes longer
      if (this.T < this.busy() && this.segs.at(-1).dur > .2) this.T = this.busy();
      const q = this.rect(key), a = this.pointer(this.T), b = { x: q.x + q.w * (spot?.[0] ?? (.5 + (this.r() - .5) * .16)), y: q.y + q.h * (spot?.[1] ?? (.54 + (this.r() - .5) * .14)) }, D = Math.hypot(b.x - a.x, b.y - a.y);
      const sec = this.touch ? .001 : D < 3 ? .02 : clamp(.16 + .115 * Math.log2(D / Math.max(8, Math.min(q.w, q.h)) + 1), .18, 1.0) / quick * this.pace;
      this.moves.push({ t0: this.T, t1: this.T + sec, a, b, bend: D < 60 ? 0 : (this.r() - .5) * .16 }); this.T += sec; this.last = { key, ...b }; return this;
    }
    hover(key, dwell = .5) { this.go(key); if (!this.touch) { this.T -= .05; this.set((s) => { s.$.hover = key; }, { dur: .16, ease: 'land', why: 'hover' }); this.T += .05; } this.acts.push({ kind: 'hover', key, t: this.T, x: this.last.x, y: this.last.y, seg: this.segs.length - 1 }); return this.wait(dwell); }
    click(key, fn = () => {}, { dwell = .2, dur = .38, ease = 'move', focus } = {}) {
      this.hover(key, this.touch ? .02 : dwell); const a = this.acts.pop(), was = this.segs.length - 1; this.set((s) => { s.$.down = key; }, { dur: .07, ease: 'land', why: 'press' }); const t = this.T; this.T += .1;
      this.set((s) => { s.$.down = null; if (focus !== undefined) s.$.focus = focus; else if (s.$.focus !== key) s.$.focus = null; fn(s); if (this.touch) s.$.hover = null; }, { dur, ease, why: 'click' }); this.acts.push({ ...a, kind: this.touch ? 'tap' : 'click', t, up: this.T, before: was, seg: this.segs.length - 1 }); return this;
    }
    type(key, text, { each = .062, change } = {}) {
      if (this.S.$.focus !== key) { this.click(key, () => {}, { focus: key, dur: .2 }); this.wait(.22); } const t = this.T;
      for (const c of text) { this.set((s) => { if (s.sel[key]) { s.v[key] = ''; s.sel[key] = 0; } s.v[key] = (s.v[key] || '') + c; change?.(s, s.v[key]); }, { dur: change ? .16 : .001, ease: 'land', why: 'type' }); this.acts.push({ kind: 'key', key, t: this.T, c, seg: this.segs.length - 1 }); this.T += each * this.pace * (.6 + this.r() * .8) * (/[ .,@]/.test(c) ? 1.7 : 1); }
      this.typed = { key, t }; return this;
    }
    press(name, fn = () => {}, { dur = .34, focus, ease = 'move' } = {}) { const before = this.segs.length - 1; this.set((s) => { if (focus !== undefined) s.$.focus = focus; s.$.key = name; s.$.hover = null; fn(s); }, { dur, ease, why: 'press' }); this.acts.push({ kind: 'press', key: name, focus, t: this.T, before, seg: this.segs.length - 1 }); return this; }
    tab(to) { return this.press('Tab', () => {}, { focus: to, dur: .16, ease: 'land' }); }
    select(key, { sec = .45 } = {}) { const n = (this.S.v[key] || '').length, w = this.at(this.T).has(key + '/value') ? key + '/value' : key, q = this.rect(w); this.go(w, { spot: [.01, .6] }); this.S.$.focus = key; const a = this.pointer(this.T); this.moves.push({ t0: this.T, t1: this.T + sec, a, b: { x: q.x + q.w, y: a.y }, bend: 0, even: true }); for (let i = 1; i <= n; i++) { this.set((s) => { s.sel[key] = i; }, { dur: .001, why: 'select' }); this.T += sec / n; } this.acts.push({ kind: 'select', key, t: this.T, seg: this.segs.length - 1 }); return this; }
    after(fn) { const S = this.S; this.S = structuredClone(S); fn?.(this.S); const m = this.snap(); this.S = S; return m; }   // where things would be: a gap that only opens on the way
    drag(key, to, { over, drop, sec, spot, dur = .36 } = {}) {
      const before = this.segs.length - 1;
      this.go(key); if (!this.touch) this.set((s) => { s.$.hover = key; }, { dur: .12, ease: 'land', why: 'hover' }); this.wait(.16); this.set((s) => { s.$.down = key; s.$.drag = key; }, { dur: .14, ease: 'land', why: 'lift' }); const p = this.pointer(this.T), q = this.at(this.T).get(to) || this.after(over).get(to), b = { x: q.x + q.w * (spot?.[0] ?? .5), y: q.y + q.h * (spot?.[1] ?? .5) }, D = Math.hypot(b.x - p.x, b.y - p.y); this.T += .12; sec ||= clamp(.45 + D / 1500, .5, 1.3); const t0 = this.T, d = { key, base: this.at(this.T), t0, t1: t0 + sec + .12, x: p.x, y: p.y, seg: this.segs.length - 1 };
      this.moves.push({ t0, t1: t0 + sec, a: p, b, bend: .05 }); this.drags.push(d); if (over) { this.T = t0 + sec * .55; this.set(over, { dur: .3, why: 'over' }); } this.T = t0 + sec + .119; this.set((s) => { s.$.down = s.$.drag = null; drop?.(s); }, { dur, ease: 'spring', why: 'drop' }); d.t1 = this.T; this.acts.push({ kind: 'drag', key, to, t: this.T, x: b.x, y: b.y, before, seg: this.segs.length - 1 }); return this;
    }
    swipe(key, dx, fn, { dy = 0, sec = .42 } = {}) { const q = this.rect(key), a = { x: q.x + q.w * (.5 - Math.sign(dx) * .28), y: q.y + q.h * (.6 - Math.sign(dy) * .25) }, before = this.segs.length - 1; this.T = Math.max(this.T, this.busy()); this.moves.push({ t0: this.T, t1: this.T + .001, a, b: a, bend: 0 }, { t0: this.T + .06, t1: this.T + .06 + sec * .7, a, b: { x: a.x + dx, y: a.y + dy }, bend: .03 }); this.T += .1; this.set(fn, { dur: sec + .1, ease: 'land', why: 'swipe' }); this.acts.push({ kind: 'swipe', key, t: this.T, x: a.x, y: a.y, before, seg: this.segs.length - 1, t1: this.T + sec * .7 }); return this; }
    scroll(key, y, { dur = .9 } = {}) { const before = this.segs.length - 1; this.set((s) => { s.scroll[key] = y; s.$.hover = null; }, { dur, why: 'scroll' }); this.acts.push({ kind: 'scroll', key, t: this.T, before, seg: this.segs.length - 1 }); this.T += dur; return this; }
    look(key, scale = 1, { dur = .9 } = {}) { const w = this.size.w, h = this.size.h; let to = { x: 0, y: 0, s: 1 }; if (key) { const q = this.rect(key); to = { s: scale, x: clamp(w / 2 - (q.x + q.w / 2) * scale, w - w * scale, 0), y: clamp(h / 2 - (q.y + q.h / 2) * scale, h - h * scale, 0) }; } this.cam.push({ t0: this.T, dur, from: this.camera(this.T), to }); return this; }
    camera(t) { let c = { x: 0, y: 0, s: 1 }; for (const g of this.cam) if (t >= g.t0) { const p = this.calm ? 1 : E.move((t - g.t0) / g.dur); c = { x: mix(g.from.x, g.to.x, p), y: mix(g.from.y, g.to.y, p), s: mix(g.from.s, g.to.s, p) }; } return c; }
    // ---- drawing ----
    draw(t) {
      const N = this.at(t), seen = new Set(), P = this.pointer(t); let order = [...N.values()].sort((a, b) => a.z - b.z || a.n - b.n), i = 0;
      for (const q of order) {
        let d = this.pool.get(q.key); if (!d) { d = document.createElement('div'); d.innerHTML = '<div></div><div></div>'; if (/\/(selected|value)$/.test(q.key)) d.dataset.fit = 'off'; this.pool.set(q.key, d); this.stage.insertBefore(d, this.hand); } seen.add(q.key); if (q.fit) d.dataset.fit = q.fit; let x = q.x + q.dx, y = q.y + q.dy; const c = q.clip, still = q.rest && !q.carried, W = still ? Math.round(x + q.w) - Math.round(x) : q.w, H = still ? Math.round(y + q.h) - Math.round(y) : q.h; if (still) { x = Math.round(x); y = Math.round(y); } const cut = c.l > -9e3;
        if (cut && !q.gone && (x > c.r || y > c.b || x + q.w < c.l || y + q.h < c.t)) { d.style.display = 'none'; continue; }
        let s = `position:absolute;box-sizing:border-box;left:0;top:0;width:${W.toFixed(2)}px;height:${H.toFixed(2)}px;transform:translate(${x.toFixed(2)}px,${y.toFixed(2)}px)${Math.abs(q.sc - 1) > 1e-4 ? ` scale(${q.sc.toFixed(4)})` : ''};z-index:${i++};opacity:${clamp(q.op).toFixed(3)};`;
        if (Math.abs(q.sc - 1) > 1e-4) s += `transform-origin:${(q.ox - q.x).toFixed(1)}px ${(q.oy - q.y).toFixed(1)}px;`; if (cut) s += `clip-path:inset(${(Math.max(-90, c.t - y)).toFixed(1)}px ${(Math.max(-90, x + q.w - c.r)).toFixed(1)}px ${(Math.max(-90, y + q.h - c.b)).toFixed(1)}px ${(Math.max(-90, c.l - x)).toFixed(1)}px${c.rad.some((v) => v > .5) ? ` round ${c.rad.map((v) => v.toFixed(1) + 'px').join(' ')}` : ''});`;
        for (const k of KEEP) if (!/^padding/.test(k)) s += `${css(k)}:${q.st[k]};`; d.style.cssText = s;
        const lay = (n, html, op, one) => { const e = d.children[n]; if (e.was !== html) { e.innerHTML = html; e.was = html; } const f = q.flex.split('|'); e.style.cssText = html ? `position:absolute;box-sizing:border-box;left:0;top:0;${one || q.svg ? 'width:100%' : `width:${(q.w0 || q.w) + .5}px`};height:100%;opacity:${op.toFixed(3)};padding:${q.st.paddingTop} ${q.st.paddingRight} ${q.st.paddingBottom} ${q.st.paddingLeft};${one && !q.svg ? 'white-space:pre;' : ''}${q.flex ? `display:flex;justify-content:${f[0]};align-items:${f[1]};gap:${f[2]};` : ''}` : 'display:none'; };
        lay(0, q.html, q.old !== undefined ? E.land((q.p - .35) / .65) : 1, q.one); if (q.live) { const e = d.children[0]; if (q.live === 'spin') e.style.transform = `rotate(${((t * 400) % 360).toFixed(1)}deg)`; if (q.live === 'blink') e.parentNode.style.opacity = (this.typed && this.acts.some((a) => a.kind === 'key' && t >= a.t && t < a.t + .35)) || (t % 1.06) < .56 ? q.op : 0; if (q.live === 'pulse') e.parentNode.style.opacity = q.op * (.72 + .28 * Math.cos(t * 5)); }
        lay(1, q.old ?? '', q.old !== undefined ? 1 - clamp(q.p / .5) : 0, q.oldOne);
      }
      for (const [k, d] of this.pool) if (!seen.has(k)) d.style.display = 'none';
      const c = this.camera(t); this.stage.style.transform = `translate(${c.x.toFixed(2)}px,${c.y.toFixed(2)}px) scale(${c.s.toFixed(4)})`; this.pointerDraw(t, P, N, c.s);
    }
    pointerDraw(t, P, N, s) {
      const u = this.L.u * 1.5, h = this.hand; if (this.touch) {
        const a = this.acts.filter((q) => /tap|swipe|drag/.test(q.kind)); let o = 0, k = 1; for (const q of a) { const on = q.kind === 'swipe' ? q.t - .1 : q.t - .08, off = q.kind === 'swipe' ? q.t1 : q.up || q.t; if (t > on - .12 && t < off + .3) { o = Math.max(o, Math.min(clamp((t - on + .12) / .12), 1 - clamp((t - off) / .3))); k = 1 + .5 * clamp((t - off) / .3) - .12 * clamp((t - on) / .08); } }
        h.style.opacity = o; h.style.transform = `translate(${P.x}px,${P.y}px) scale(${k})`; if (!h.finger) { h.finger = 1; h.innerHTML = `<div style="position:absolute;left:${-30 * u}px;top:${-30 * u}px;width:${60 * u}px;height:${60 * u}px;border-radius:50%;background:rgba(20,24,33,.22);border:${2 * u}px solid rgba(255,255,255,.85);box-sizing:border-box;box-shadow:0 ${2 * u}px ${10 * u}px rgba(0,0,0,.18)"></div>`; } return;
      }
      if (!P.on) { h.style.opacity = this.moves.length ? 1 : 0; } else h.style.opacity = this.typed && this.lastKey(t) ? 0 : 1;
      const top = [...N.values()].filter((q) => q.cur && q.op > .5 && P.x >= q.x + q.dx && P.x <= q.x + q.dx + q.w && P.y >= q.y + q.dy && P.y <= q.y + q.dy + q.h).sort((a, b) => b.z - a.z || b.n - a.n)[0], kind = this.drags.some((d) => t >= d.t0 - .2 && t < d.t1) ? 'hand' : top?.cur || 'arrow', down = this.acts.some((q) => /click|drag/.test(q.kind) && t >= q.t && t < q.t + .1);
      if (h.kind !== kind) { h.kind = kind; h.innerHTML = `<svg width="${30 * u}" height="${30 * u}" viewBox="0 0 30 30" style="position:absolute;left:0;top:0;overflow:visible;filter:drop-shadow(0 1.5px 2px rgba(0,0,0,.28))">${CUR[kind] || CUR.arrow}</svg>`; }
      h.style.transform = `translate(${P.x.toFixed(2)}px,${P.y.toFixed(2)}px) scale(${((down ? .9 : 1) / Math.sqrt(s)).toFixed(3)})`; h.style.transformOrigin = '0 0';
    }
    lastKey(t) { return this.acts.some((q) => q.kind === 'key' && t >= q.t && t < q.t + .4); }                       // the pointer hides while somebody types
    end(hold = 1) { this.T = Math.max(this.T, this.busy()) + hold; this.D = this.T; return this; }
  }
  const CUR = {
    arrow: '<path d="M1 1v20.5l5.2-4.8 3.5 8 4-1.7-3.5-7.9 7.1-.5z" fill="#111" stroke="#fff" stroke-width="1.7" stroke-linejoin="round"/>',
    hand: '<g transform="translate(-9 -1)"><path d="M9 2.6c1.5 0 2.4 1 2.4 2.4v7l.3-1.1c.3-1 1.2-1.6 2.2-1.4 1 .2 1.6 1 1.6 2v.6c.3-.9 1.2-1.4 2.1-1.2 1 .2 1.6 1 1.6 2v.8c.4-.7 1.1-1 1.9-.8.9.2 1.4 1 1.4 1.9v5.6c0 4.1-2.700 7.100-6.900 7.100h-1.500c-2.500 0-4.300-.9-5.600-2.900l-5.200-7.800c-.6-1-.4-2.100.500-2.700.9-.6 2-.4 2.800.500l2 2.400V5c0-1.400.9-2.400 2.400-2.400z" fill="#fff" stroke="#111" stroke-width="1.6" stroke-linejoin="round"/></g>',
    text: '<g transform="translate(-6 -11)"><path d="M2 1.500c2 0 4 .5 4 2.500v14c0 2-2 2.500-4 2.500M10 1.500c-2 0-4 .5-4 2.500v14c0 2 2 2.500 4 2.500M4 11h4" fill="none" stroke="#fff" stroke-width="4"/><path d="M2 1.500c2 0 4 .5 4 2.500v14c0 2-2 2.500-4 2.500M10 1.500c-2 0-4 .5-4 2.500v14c0 2 2 2.500 4 2.500M4 11h4" fill="none" stroke="#111" stroke-width="1.700"/></g>',
  };

  window.UI = { E, clamp, mix, blend, roll, Film,
    async run(o, script) {
      const q = new URLSearchParams(location.search), size = window.UI_SIZE || o.size || { w: 1080, h: 1080 }; document.body.style.cssText += `;margin:0;width:${size.w}px;height:${size.h}px;overflow:hidden;position:relative`; window.CANVAS_SIZE = size;
      await Promise.all([...document.fonts].map((f) => f.load().catch(() => 0))); await document.fonts.ready;
      const f = window.FILM = new Film({ ...o, size, calm: window.UI_CALM || q.has('calm') }); document.body.style.background = o.ground || '#fff'; script(f, f.L); if (!f.D) f.end(); window.DURATION = f.D; window.seek = (t) => f.draw(clamp(t, 0, f.D)); window.seek(0);
      window.UI_SOUNDS = f.acts.filter((a) => /click|tap|key|press|drag|swipe/.test(a.kind)).map((a) => ({ at: +a.t.toFixed(3), kind: a.kind === 'key' ? 'key' : a.kind })); window.scoreSound = (k) => { if (o.silent) return; let last = -1; for (const a of f.acts) { if (a.kind === 'key') { if (a.t - last > .05) k.play('key', a.t, { g: .35 }); last = a.t; } else if (a.kind === 'click') k.play(f.touch ? 'tick' : 'click', a.t, { g: .5, f: f.touch ? 1500 : 1900 }); else if (a.kind === 'press') k.play('key', a.t, { g: .5 }); else if (a.kind === 'swipe') k.play('swish', a.t, { g: .22 }); else if (a.kind === 'drag') k.play('tick', a.t, { g: .35, f: 1300 }); } (f.extra || []).forEach(([n, t, q]) => k.play(n, t, { g: .35, ...q })); };
      window.READY = true;
      if (!q.has('render')) { const t0 = performance.now(), go = () => { window.seek(((performance.now() - t0) / 1000) % (f.D + .6)); requestAnimationFrame(go); }; go(); }
    } };
})();
