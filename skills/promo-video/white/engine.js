// White studio engine. Every frame is worked out from the time alone, so any frame can be drawn in any order.
// In tall videos the film is laid out inside the part no app covers. BX and BY are where that part starts. LOW is how far the frame goes on below it.
const [BX, BY, W, H] = JOB.box || [0, 0, ...JOB.size], LOW = JOB.size[1] - BY - H, U = Math.min(W, H) / 1080, SNUG = H / U < 1700, WIDE = W / H > 1.2, TALL = H / W > 1.15, B = JOB.brand;
const stage = document.createElement('div'), cues = [];
stage.style.cssText = `position:absolute;left:${BX}px;top:${BY}px;width:${W}px;height:${H}px`; document.getElementById('stage').appendChild(stage);
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, seg = (t, a, b) => cl((t - a) / (b - a));
// A spring from 0 to 1. `d` is how long it feels, `b` is bounce from 0 to 0.4.
function spr(t, d = .6, b = 0) {
  if (t <= 0) return 0; const w = 2 * Math.PI / d, z = 1 - b;
  if (z >= .999) return 1 - Math.exp(-w * t) * (1 + w * t);
  const q = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(q * t) + z * w / q * Math.sin(q * t));
}
function curve(x1, y1, x2, y2) { return (x) => { x = cl(x); let a = 0, b = 1, m = x; for (let i = 0; i < 22; i++) { m = (a + b) / 2; const v = 3 * m * (1 - m) ** 2 * x1 + 3 * m * m * (1 - m) * x2 + m ** 3; v < x ? a = m : b = m; } return 3 * m * (1 - m) ** 2 * y1 + 3 * m * m * (1 - m) * y2 + m ** 3; }; }
const arrive = curve(.2, .3, .1, 1), travel = curve(.45, 0, .25, 1), leave = curve(.6, 0, .8, .6);
function el(css = '', parent = stage, html = '') { const e = document.createElement('div'); e.style.cssText = 'position:absolute;box-sizing:border-box;' + css; e.innerHTML = html; parent.appendChild(e); return e; }
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
// Place the centre of an element.
function put(e, x, y, o = {}) { const { s = 1, r = 0, a = 1, w, h, rad } = o; if (w != null) e.style.width = w + 'px'; if (h != null) e.style.height = h + 'px'; if (rad != null) e.style.borderRadius = rad + 'px'; e.style.left = '0'; e.style.top = '0'; e.style.opacity = a; e.style.visibility = a <= .001 || s <= .001 ? 'hidden' : 'visible'; e.style.transform = `translate(${x}px,${y}px) translate(-50%,-50%) rotate(${r}deg) scale(${s})`; }
const CARD = `background:#fff;border-radius:${28 * U}px;box-shadow:0 0 0 ${Math.max(1, 1.2 * U)}px rgba(20,20,40,.07),0 ${3 * U}px ${8 * U}px rgba(20,20,40,.05),0 ${26 * U}px ${60 * U}px rgba(20,20,40,.10);`;
// Lines of large type. Each word rises out of its own baseline. Returns draw(t, in, out).
function type(text, o = {}) {
  const { size = 120, x = W / 2, y = H / 2, width = W * .86, align = 'center', color = B.ink, weight = 600, parent = stage, lead = 1.06, max = 3 } = o;
  const box = el(`width:${width}px;text-align:${align};color:${color};font-weight:${weight};line-height:${lead};letter-spacing:-.035em;text-wrap:balance;`, parent), inner = [];
  text.split(/\s+/).forEach((w, i) => { const hot = /^\*.*\*[.?!]?$/.test(w), s = document.createElement('span'), k = document.createElement('span'); s.style.cssText = 'display:inline-block;overflow:hidden;padding:.06em .05em .16em;margin:-.06em -.05em -.16em;vertical-align:top'; k.style.cssText = 'display:inline-block;' + (hot ? `color:${B.accent}` : ''); k.textContent = w.replace(/\*/g, ''); s.appendChild(k); if (i) box.append(' '); box.append(s); inner.push(k); });
  let px = size * U; do { box.style.fontSize = px + 'px'; px *= .95; } while ((box.offsetHeight > lead * px / .95 * (max + .3) || inner.some((k) => k.offsetWidth > width)) && px > 12);
  const ax = align === 'left' ? '0%' : '-50%'; box.style.left = '0'; box.style.top = '0'; box.style.transform = `translate(${x}px,${y}px) translate(${ax},-50%)`;
  const draw = (t, a, z = 1e9, dy = 0) => { box.style.visibility = t < a || t > z + .5 ? 'hidden' : 'visible'; box.style.transform = `translate(${x}px,${y + dy}px) translate(${ax},-50%) scale(${1 + .011 * cl(t - a, 0, 4)})`; inner.forEach((k, i) => { const p = spr(t - a - i * .05, .62), q = leave(seg(t, z + i * .015, z + .3 + i * .015)); k.style.transform = `translateY(${(1 - p) * 120 - q * 130}%)`; }); };
  return { draw, box, px: px / .95 };
}
function logo(size, parent = stage) {
  const e = el(`display:flex;align-items:center;gap:${size * .32}px;font-weight:700;font-size:${size}px;letter-spacing:-.035em;color:${B.ink};white-space:nowrap;line-height:1`, parent);
  if (B.logo) e.innerHTML = `<img src="${B.logo}" style="height:${size * 1.25}px">${B.logo_has_name ? '' : esc(B.name)}`;
  else e.innerHTML = `<span style="width:${size * 1.08}px;height:${size * 1.08}px;border-radius:${size * .27}px;background:${B.accent};display:grid;place-items:center">${tick(size * .66, '#fff')}</span>${esc(B.name)}`;
  return e;
}
const tick = (s, c) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path pathLength="1" d="M5 12.8l4.6 4.6L19.5 7"/></svg>`;
function pointer(name, color) { const e = el('transform-origin:0 0;filter:drop-shadow(0 4px 8px rgba(20,20,40,.22))', stage, `<svg width="${46 * U}" height="${46 * U}" viewBox="0 0 24 24"><path d="M3 2.5l17.2 8.3-7.4 2.2-3.2 7.2z" fill="${color}" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>${name ? `<span style="position:absolute;left:${34 * U}px;top:${40 * U}px;background:${color};color:#fff;font-weight:600;font-size:${22 * U}px;padding:${7 * U}px ${14 * U}px;border-radius:${8 * U}px;white-space:nowrap">${esc(name)}</span>` : ''}`); e.style.zIndex = 90; e.dataset.fit = 'off'; return (x, y, a = 1, down = 0) => { e.style.opacity = a; e.style.transform = `translate(${x}px,${y}px) scale(${1 - .14 * down})`; }; }
// Part of a real screenshot, shown at any size.
function piece(i, box, w, parent = stage, extra = '') { const s = JOB.screens[i], b = box || [0, 0, s.w, s.h], k = w / b[2]; return el(`${CARD}overflow:hidden;width:${w}px;height:${b[3] * k}px;${extra}`, parent, `<img src="${s.src}" style="position:absolute;width:${s.w * k}px;left:${-b[0] * k}px;top:${-b[1] * k}px;max-width:none">`); }
const hit = (t, name, o) => cues.push([t, name, o || {}]);
// The last card, the same in every film: logo, line and link.
function ending(t0) {
  const l = logo(96 * U), line = type(JOB.ending || JOB.headline, { size: 52, y: H / 2 + 98 * U, weight: 500, color: B.soft, max: 2 }), link = JOB.link ? type(JOB.link, { size: 42, y: H / 2 + 184 * U, color: B.accent, max: 1 }) : null;
  hit(t0 + .05, 'success', { gain: .5 });
  return (t) => { const p = spr(t - t0, .6, .16); put(l, W / 2, H / 2 - 18 * U, { s: mix(.7, 1, p) * (1 + .011 * cl(t - t0, 0, 4)), a: seg(t, t0, t0 + .12) }); line.draw(t, t0 + .28); link && link.draw(t, t0 + .5); };
}
