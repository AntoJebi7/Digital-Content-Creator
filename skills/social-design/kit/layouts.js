// Layouts. Every one takes a size and returns HTML with absolute positions, so nothing depends on scrolling or defaults.
const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;');
const box = (x, y, w, h, s, inner = '') => `<div style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;${s}">${inner}</div>`;
// headline that grows until it fills its box. Lines come from "\n", never from chance.
const head = (t, x, y, w, h, col, v = 'start', al = 'left', max = 9999) => box(x, y, w, h, `color:${col};display:flex;flex-direction:column;justify-content:${v};text-align:${al}`,
  `<div class="fit" data-max="${max}">${esc(t).split('\n').map((l) => `<span>${l}</span>`).join('')}</div>`);
// text that sits right under the headline before it
const under = (t, x, w, size, col) => `<div class="under" style="position:absolute;left:${x}px;width:${w}px;font:500 ${size}px/1.32 var(--body);color:${col};text-wrap:pretty">${esc(t).replace(/\n/g, '<br>')}</div>`;
const small = (t, x, y, w, size, col, o = '') => box(x, y, w, 'auto', `font:500 ${size}px/1.32 var(--body);color:${col};text-wrap:pretty;${o}`, esc(t));

let uid = 0;
function art(b, x, y, s, turn = 0, crop = null) {      // cut-out, or a scene in a frame [w, h]
  const p = b.p, id = 'k' + uid++, src = b.photo ? `<img src="${b.photo}" style="width:100%;height:100%;object-fit:cover">` : null;
  if (crop) return box(x, y, crop[0], crop[1], 'overflow:hidden', src || `<svg viewBox="${crop[2] || '0 0 1000 1000'}" preserveAspectRatio="xMidYMid slice" style="width:100%;height:100%;display:block">${ART[b.art](p).replace(/\b(ac|pt)\b(?=")|#(ac|pt)\b/g, (m) => m + id)}</svg>`);
  return box(x - s / 2, y - s / 2, s, s, `transform:rotate(${turn}deg)`, src ? `<div style="width:100%;height:100%;border-radius:50%;overflow:hidden">${src}</div>` : `<svg viewBox="0 0 1000 1000" style="width:100%;height:100%;display:block;overflow:visible">${ART[b.art](p).replace(/\b(ac|pt)\b(?=")|#(ac|pt)\b/g, (m) => m + id)}</svg>`);
}
const foot = (b, W, H, col, right) => { const s = W * .03; return box(W * .07, H - W * .1, W * .86, s * 1.4, `display:flex;justify-content:space-between;align-items:baseline;font:600 ${s}px/1.3 var(--body);color:${col}`, `<span>${esc(b.name)}</span><span>${esc(right || '')}</span>`); };
const page = (W, H, bg, inner, cls = '') => `<section class="${cls}" style="position:relative;overflow:hidden;width:${W}px;height:${H}px;background:${bg}">${inner}</section>`;

const PIECE = {
  // 1280 x 720. Up to four words. Bottom right stays empty for YouTube's time label.
  thumb(b, W = 1280, H = 720) {
    const p = b.p, t = b.words.thumb;
    if (SCENE.has(b.art)) return page(W, H, p.bg, art(b, W * .5, 0, 0, 0, [W * .5, H]) + head(t, W * .045, H * .09, W * .425, H * .82, b.on.bg, 'center'));
    return page(W, H, p.bg, art(b, W * .81, H * .54, H * 1.1, -8) + head(t, W * .045, H * .09, W * .43, H * .82, b.on.bg, 'center'));
  },
  // 1080 x 1350 feed post
  post(b, W = 1080, H = 1350) {
    const p = b.p, w = b.words;
    if (SCENE.has(b.art)) return page(W, H, p.bg, art(b, 0, 0, 0, 0, [W, H * .55]) + head(w.head, W * .07, H * .59, W * .86, H * .19, b.on.bg, 'start', 'left', 150) + under(w.sub, W * .07, W * .8, 38, b.on.bg) + foot(b, W, H, b.on.bg, w.where));
    return page(W, H, p.bg, art(b, W * .6, H * .4 + W * .52, W * 1.04, 10) + box(0, H - W * .135, W, W * .135, `background:${p.bg}`) + head(w.head, W * .07, W * .075, W * .86, H * .215, b.on.bg) + under(w.sub, W * .07, W * .8, 38, b.on.bg) + foot(b, W, H, b.on.bg, w.where));
  },
  // 1080 x 1440 poster on the accent colour, picture first
  poster(b, W = 1080, H = 1440) {
    const p = b.p, w = b.words, g = b.posterBg || p.a, on = b.on.poster, q = { ...b, p: b.posterP || p };
    const facts = (y) => w.facts.map((f, i) => box(W * .07 + i * W * .29, y, W * .27, 'auto', `border-top:5px solid ${on};padding-top:16px;font:600 32px/1.3 var(--body);color:${on}`, esc(f).replace(/\n/g, '<br>'))).join('');
    if (SCENE.has(b.art)) return page(W, H, g, head(w.head, W * .07, W * .07, W * .86, H * .2, on) + art(q, W * .07, H * .275, 0, 0, [W * .86, H * .55]) + facts(H * .865));
    return page(W, H, g, art(q, W * .5, H * .27, W * 1.14, 24) + box(0, H * .565, W, H * .435, `background:${g}`) + head(w.head, W * .07, H * .595, W * .86, H * .245, on, 'end') + facts(H * .87));
  },
  // four 1080 x 1350 slides cut from one wide picture, so the drawing runs across the swipe
  carousel(b, W = 1080, H = 1350) {
    const p = b.p, w = b.words, on = b.on.bg, [s2, s3, s4] = w.slides, M = W * .07;
    const pic = SCENE.has(b.art)
      ? art(b, W * .07, H * .5, 0, 0, [W * 1.5, H * .5]) + art(b, W * 2.43, H * .5, 0, 0, [W * 1.5, H * .5, '0 300 1000 700'])
      : art(b, W * 1.02, H * .45 + W * .52, W * 1.04, 0) + art(b, W * 3.0, H * .45 + W * .52, W * 1.04, 70);
    const s = (i, t, d) => head(t, i * W + M, W * .075, W * .86, H * .2, on, 'start', 'left', 118) + under(d + (i === 3 ? `\n${b.name}` : ''), i * W + M, W * .8, 44, on);
    return page(W * 4, H, p.bg, pic + head(w.head, M, W * .075, W * .86, H * .2, on) + under(w.sub, M, W * .8, 42, on) + s(1, ...s2) + s(2, ...s3) + s(3, ...s4), 'strip');
  },
};
const SIZE = { thumb: [1280, 720], post: [1080, 1350], poster: [1080, 1440], carousel: [4320, 1350] };

const lum = (h) => { const v = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((x) => x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + .05) / (y + .05); };
async function draw(b, kind) {
  b.on = {}; const best = (g) => ratio(b.p.ink, g) >= ratio(b.p.paper, g) ? b.p.ink : b.p.paper;
  if (!b.posterBg) {      // darken the accent only as far as its text needs
    let g = b.p.a; for (let i = 0; i < 12 && ratio(best(g), g) < 4.5; i++) g = '#' + [1, 3, 5].map((k) => Math.round(parseInt(g.slice(k, k + 2), 16) * .96).toString(16).padStart(2, '0')).join(''); b.posterBg = g;
  }
  b.on.bg = best(b.p.bg); b.on.poster = best(b.posterBg || b.p.a);
  document.body.innerHTML = `<style>:root{--head:"${b.font[0]}";--body:"${b.font[2] || 'Hanken Grotesk'}"}.fit{font-family:var(--head),sans-serif;font-weight:${b.font[1]};line-height:${b.leading || .94};letter-spacing:${b.track ?? -.025}em}.fit span{display:block;white-space:nowrap;width:max-content}svg text{font-family:var(--head)}*{box-sizing:border-box}</style>` + PIECE[kind](b);
  await Promise.all([document.fonts.load(`${b.font[1]} 90px "${b.font[0]}"`), document.fonts.load(`500 30px "${b.font[2] || 'Hanken Grotesk'}"`), document.fonts.load(`600 30px "${b.font[2] || 'Hanken Grotesk'}"`)]);
  await Promise.all([...document.images].map((i) => i.decode().catch(() => {})));
  const warn = [];
  for (const el of document.querySelectorAll('.fit')) {
    const P = el.parentElement, fits = (s) => { el.style.fontSize = s + 'px'; return Math.max(...[...el.children].map((c) => c.offsetWidth)) <= P.clientWidth && el.offsetHeight <= P.clientHeight; };
    let lo = 10, hi = Math.min(+el.dataset.max, 700); while (hi - lo > 1) { const m = (lo + hi) / 2; fits(m) ? lo = m : hi = m; } fits(Math.floor(lo));
    if (lo < SIZE[kind][1] * (kind === 'thumb' ? .15 : .05)) warn.push(`${kind}: headline is only ${Math.floor(lo)} px, use fewer words or more lines`);
  }
  for (const u of document.querySelectorAll('.under')) { const f = u.previousElementSibling, h = f.firstElementChild; u.style.top = f.offsetTop + h.offsetHeight + SIZE[kind][1] * .022 + 'px'; }
  if (kind === 'thumb' && b.words.thumb.split(/\s+/).length > 4) warn.push('thumb: more than four words');
  for (const [n, c, g] of [kind === 'poster' ? ['poster text', b.on.poster, b.posterBg] : [kind, b.on.bg, b.p.bg]]) if (ratio(c, g) < 4.5) warn.push(`${n}: contrast ${ratio(c, g).toFixed(1)} is under 4.5`);
  return warn;
}
