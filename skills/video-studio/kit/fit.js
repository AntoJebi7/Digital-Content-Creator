// Finds what a viewer would call broken: text cut by the edge or by its box, text on text, text too close to the edge,
// and pictures that are missing, stretched or blurred. Runs inside the page. Returns a list of { kind, what, x, y }.
// Put data-fit="off" on something that is cut or layered on purpose. data-fit="screen" marks an app screen, where lists may scroll out.
// Parts of a tall video that an app covers with its own buttons and text, as shares of the frame: top, right, bottom, left.
// `low` is a wider button column on the right that starts lower down. Sources are in references/safe-areas.md.
window.SAFE = { reels: { t: .14, r: .06, b: .35, l: .06 }, stories: { t: .14, r: .06, b: .2, l: .06 }, shorts: { t: .15, r: .178, b: .35, l: .045 }, tiktok: { t: .125, r: .111, b: .344, l: .111, low: [.4375, .278] }, feeds: { t: .15, r: .178, b: .35, l: .06 }, all: { t: .15, r: .178, b: .35, l: .111, low: [.4375, .278] } };
window.FIT = (W, H, { seams = [], margin = .026, where = '', corner = false } = {}) => {
  const Z = window.SAFE[where];
  const out = [], short = Math.min(W, H), add = (kind, what, r) => out.push({ kind, what: String(what).replace(/\s+/g, ' ').trim().slice(0, 60), x: Math.round(r.l), y: Math.round(r.t) });
  const free = document.createElement('style'); free.textContent = '*{pointer-events:auto!important}'; document.head.appendChild(free);
  const seen = new Map(), info = (e) => { if (!e || e === document.documentElement) return { a: 1, turn: false }; if (seen.has(e)) return seen.get(e); const up = info(e.parentElement), c = getComputedStyle(e), m = c.transform, turn = m.startsWith('matrix3d') || (m.startsWith('matrix(') && Math.abs(+m.slice(7).split(',')[1]) > .02), v = { a: up.a * +c.opacity, turn: up.turn || turn || !!e.closest('textPath'), c }; seen.set(e, v); return v; };
  const box = (r) => ({ l: r.left, t: r.top, r: r.right, b: r.bottom }), solid = (e) => { const c = getComputedStyle(e), m = /rgba?\(([^)]+)\)/.exec(c.backgroundColor), a = m ? +(m[1].split(/[ ,/]+/)[3] ?? 1) : 1; return a > .6 || c.backgroundImage !== 'none' || /^(IMG|VIDEO|CANVAS|rect|path|image)$/.test(e.tagName); };
  const lines = [], walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = walk.nextNode());) {
    const e = n.parentElement, text = n.textContent.trim(); if (!text || /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|TITLE)$/i.test(e.tagName) || e.closest('[data-fit="off"]')) continue;
    const i = info(e), c = i.c; if (!c || i.a < .5 || c.visibility !== 'visible' || c.display === 'none' || c.webkitTextFillColor === 'rgba(0, 0, 0, 0)' && c.backgroundClip !== 'text') continue;
    const range = document.createRange(); range.selectNodeContents(n); const screen = !!e.closest('[data-fit="screen"]');
    for (const q of range.getClientRects()) {
      if (q.width < 2 || q.height < 2) continue; const h = q.height, r = { l: q.left, r: q.right, t: q.top + h * .24, b: q.bottom - h * .22 }; let gone = r.r <= 0 || r.l >= W || r.b <= 0 || r.t >= H, cut = false;
      for (let p = e; p && p !== document.body && !gone; p = p.parentElement) { const s = getComputedStyle(p); if (s.overflowX === 'visible' && s.overflowY === 'visible') continue; const a = p.getBoundingClientRect(), hx = Math.max(a.left - r.l, r.r - a.right), hy = Math.max(a.top - r.t, r.b - a.bottom); if (r.r <= a.left || r.l >= a.right || r.b <= a.top || r.t >= a.bottom) { gone = true; break; } if ((hx > 3 || hy > 3) && s.textOverflow !== 'ellipsis' && !(a.left <= 1 && a.top <= 1 && a.right >= W - 1 && a.bottom >= H - 1)) cut = true; }
      if (gone) continue; const edge = Math.max(-r.l, r.r - W, -r.t, r.b - H); if (edge > 2) { if (!screen) add('cut by the edge', text, r); continue; }
      if (cut) { if (!screen) add('cut by its box', text, r); continue; } if (!screen) { for (const x of seams) if (r.l < x - 2 && r.r > x + 2) add('cut between two slides', text, r); const near = Math.min(r.l, W - r.r, r.t, H - r.b); if (near < short * margin && !i.turn) add('too close to the edge', text, r); else if (Z) { const y = (r.t + r.b) / 2 / H, side = Z.low && y > Z.low[0] ? Z.low[1] : Z.r, k = .004; if (r.t / H < Z.t - k || r.b / H > 1 - Z.b + k || r.l / W < Z.l - k || r.r / W > 1 - side + k) add('under the app buttons', text, r); } if (corner && r.r > W * .87 && r.b > H * .87) add('under the time label', text, r); }
      lines.push({ e, r, text, turn: i.turn, screen });
    }
  }
  for (let i = 0; i < lines.length; i++) for (let j = i + 1; j < lines.length; j++) {
    const a = lines[i], b = lines[j]; if (a.e === b.e || a.turn || b.turn || a.e.contains(b.e) || b.e.contains(a.e)) continue; const w = Math.min(a.r.r, b.r.r) - Math.max(a.r.l, b.r.l), h = Math.min(a.r.b, b.r.b) - Math.max(a.r.t, b.r.t); if (w < 3 || h < 3) continue;
    const size = (q) => (q.r - q.l) * (q.b - q.t); if (w * h < .1 * Math.min(size(a.r), size(b.r)) || h < .3 * Math.min(a.r.b - a.r.t, b.r.b - b.r.t)) continue;
    const x = Math.max(a.r.l, b.r.l) + w / 2, y = Math.max(a.r.t, b.r.t) + h / 2, st = document.elementsFromPoint(x, y), ia = st.indexOf(a.e), ib = st.indexOf(b.e); if (ia < 0 || ib < 0) continue; const low = ia > ib ? a : b, top = Math.min(ia, ib), end = Math.max(ia, ib); if (st.slice(top, end).some((e) => !e.contains(low.e) && solid(e))) continue; add('text on text', `${a.text.slice(0, 28)} / ${b.text.slice(0, 28)}`, a.r);
  }
  for (const m of document.images) { const i = info(m); if (i.a < .5 || m.closest('[data-fit="off"]') || i.c.visibility !== 'visible') continue; const q = m.getBoundingClientRect(); if (q.width < 2 || q.right < 0 || q.left > W || q.bottom < 0 || q.top > H) continue; const name = m.alt || (m.src.startsWith('data:') ? 'picture' : m.src.split('/').pop()); if (m.complete && !m.naturalWidth) { add('picture missing', name, box(q)); continue; } if (/svg/.test(m.src.slice(0, 30)) || i.turn) continue; const k = (m.clientWidth / m.clientHeight) / (m.naturalWidth / m.naturalHeight); if (i.c.objectFit === 'fill' && Math.abs(k - 1) > .03) add('picture stretched', name, box(q)); if (Math.max(q.width / m.naturalWidth, q.height / m.naturalHeight) > 2) add('picture too small, looks blurred', name, box(q)); }
  free.remove(); return out;
};
