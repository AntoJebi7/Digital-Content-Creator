// A sample film for an invented booking app. One blue shape is the cursor, the box, the button, the day, the tick and the logo.
// 120 beats a minute, so a beat is 0.5 s. Replace the words, colours and scenes. Keep one shape that never leaves.
import * as E from './engine.js';
const { W, H, cl, mix, seg, spr, go, blend, arrive, leave, box, line, type, back, camera, words, even, straight, HEADB, UI, UIB } = E;
const PAPER = '#F7F7F5', INK = '#15161A', NIGHT = '#101218', BLUE = '#2F5BFF', SOFT = '#8B8E99', X = W / 2, Y = H / 2, U = Math.min(W, H) / 1080 * (W > H ? 1.05 : 1), hump = (t, a, d) => Math.sin(cl((t - a) / d) * Math.PI);
const HOURS = [['9 AM', 'Team call'], ['11 AM', 'Design review'], ['2 PM', 'Free'], ['4 PM', 'Dentist']], FREE = 2; let S;
const make = () => ({ card: box(), rows: HOURS.map(() => box()), ask: type('Find a free hour on Friday', { font: UI, track: -.012 }), hero: box(), hrs: HOURS.map((h) => type(h[0], { font: UIB })), what: HOURS.map((h) => type(h[1], { font: UI })), day: type('Friday', { font: HEADB, track: -.03 }), done: type('Booked.', { font: HEADB, track: -.035 }), at: type('Friday, 2 PM', { font: UI, track: -.01 }), tick: line(), name: type('Halden', { font: HEADB, track: -.04 }), end: type('Ask for the hour. Get it.', { font: UI, track: -.01 }) });
function film(t) {
  const s = S ??= make(), px = (v) => v * U;
  // ground: light, then night opens from the button, then light again behind the tick
  const g = { a: PAPER }; if (t > 3.5) { g.b = NIGHT; g.wipe = [X + px(370), Y, go(t, 3.5, 4, arrive) * Math.hypot(W, H)]; } if (t > 8) { g.a = NIGHT; g.b = PAPER; g.wipe = [X, Y - px(60), go(t, 8, 8.5, arrive) * Math.hypot(W, H)]; } if (t > 8.6) { g.a = PAPER; g.wipe = [0, 0, 0]; } back.show(g);
  const near = go(t, 1.05, 1.6) * (1 - go(t, 2.75, 3.3)); camera({ x: X - px(110) * near + px(200) * near * seg(t, 1.3, 2.7), z: 1 + .7 * near + .02 * Math.sin(t * .7), ry: .1 * hump(t, 3.6, 1.6), rx: .1 * hump(t, 3.6, 2.4), r: -.015 * near });
  // the one shape: where it is and what it looks like at each step
  const n = s.ask.n, typed = Math.floor(cl((t - 1.3) / 1.4) * n), size = px(50), left = X - px(400), caretX = left + s.ask.at(typed, size) + px(9), open = spr(t - .55, .55, .12), press = hump(t, 3.38, .24), toBtn = go(t, 2.95, 3.35), toRow = go(t, 3.6, 4.15), pick = spr(t - 5.5, .45, .2), shrink = go(t, 6.6, 7.05), burst = spr(t - 8, .5, .2), logo = go(t, 9.55, 10.1);
  const rowY = (i) => Y - px(150) + i * px(134);
  if (t < 3.75) { s.card.show({ x: X, y: Y, w: mix(px(12), px(940), open), h: mix(px(120), px(150), open), rad: px(46), c: '#ffffff', a: cl(open * 3) * (1 - seg(t, 3.55, 3.72)), shade: .22 * open, shadeR: px(70), shadeY: px(30), edge: seg(t, 1, 1.3), edgeU: t * .42, edgeL: .3, ec: BLUE });
    s.ask.show({ x: left, y: Y, size, align: 'left', c: INK, a: 1 - seg(t, 3.45, 3.62) }, (i) => { const p = spr(t - 1.3 - i * 1.4 / n, .2); return { a: p, dy: (1 - p) * px(16), blur: (1 - p) * px(10) }; }); }
  let h; if (t < 3.6) { const p = go(t, .55, 1), bx = mix(mix(X, caretX, p), X + px(370), toBtn); h = { x: bx, y: Y, w: mix(px(mix(12, 6, p)), px(92), toBtn), h: mix(px(mix(120, 58, p)), px(92), toBtn), rad: mix(px(6), px(30), toBtn), s: 1 - .16 * press, glow: .4, glowR: px(44) }; if (t > 1 && t < 1.3) h.a = .5 + .5 * Math.cos(t * 12); }
  else { const y = mix(Y, rowY(FREE), toRow), g2 = 1 + .06 * hump(t, 6.45, .2); h = { x: mix(X + px(370), X, toRow), y: mix(y, Y - px(60), shrink), w: mix(mix(px(92), px(900), toRow), px(200), shrink) * g2, h: mix(mix(px(92), px(116), toRow), px(200), shrink) * g2, rad: mix(mix(px(30), px(34), toRow), px(100), shrink), z: px(60) * pick * (1 - shrink), r: -.12 * hump(t, 6.6, .5), glow: .45 + .3 * hump(t, 5.4, .6), glowR: px(80), edge: hump(t, 5.3, 1.2), edgeU: t * .9, edgeL: .25, ec: '#B9C8FF', add: 1 }; }
  // the day opens out of it
  const fold = go(t, 6.5, 6.9, leave); if (t > 3.7 && t < 7) { s.day.show({ x: X, y: Y - px(360), size: px(150), c: '#ffffff' }, words(t, 4, 6.4, { step: .03 })); HOURS.forEach((_, i) => { if (i === FREE) return; const p = spr(t - 3.95 - i * .07, .55, .14), d = (i - FREE) * px(60) * (1 - p); s.rows[i].show({ x: X, y: rowY(i) - d - fold * px(120) * Math.sign(FREE - i), z: -fold * px(500), w: px(900) * mix(.9, 1, p), h: px(116), rad: px(34), c: '#1C1F29', c2: '#232733', a: cl(p * 2) * (1 - fold) * (1 - .45 * pick), sw: px(2), sc: '#30343F' }); }); }
  const morphing = t > 9.55; if (morphing) { h.x = mix(X, X - (px(152) + s.name.width(px(132))) / 2 + px(59), logo); h.y = Y - px(60); h.w = h.h = px(mix(230, 118, logo)); h.rad = mix(px(115), px(36), logo); h.glow = 0; h.edge = 0; } else if (t > 8) { h.w = h.h = px(mix(200, 230, burst)); h.rad = px(115); h.glow = .5 * (1 - seg(t, 8, 9)); }
  s.hero.show({ c: BLUE, c2: '#4C74FF', gc: BLUE, ...h });
  if (t > 3.7 && t < 7) HOURS.forEach((_, i) => { const p = seg(t, 4.05 + i * .07, 4.3 + i * .07) * (1 - (i === FREE ? seg(t, 6.5, 6.65) : fold)), dy = i === FREE ? 0 : -fold * px(120) * Math.sign(FREE - i), dim = i === FREE ? 1 : 1 - .45 * pick, z = i === FREE ? px(60) * pick : 0; s.hrs[i].show({ x: X - px(400), y: rowY(i) + dy, z, size: px(42), align: 'left', c: '#ffffff', a: p * dim }); s.what[i].show({ x: X - px(210), y: rowY(i) + dy, z, size: px(42), align: 'left', c: i === FREE ? '#ffffff' : SOFT, a: p * dim }); });
  const nameW = s.name.width(px(132)), lead = (px(118) + px(34) + nameW) / 2;
  // tick, then the mark of the brand
  const cx = h.x, cy = h.y, k = h.w / 200, T = even([[-44, 4], [-12, 36], [48, -32]]).map(([x, y]) => [cx + x * k, cy + y * k]); if (t > 7) s.tick.show(T, { w: 17 * k, c: '#ffffff', to: go(t, 7.05, 7.45, arrive) });
  if (t > 7) { s.done.show({ x: X, y: Y + px(170), size: px(150), c: blend('#ffffff', INK, seg(t, 8, 8.1)) }, words(t, 7.2, 9.4, { step: .025 })); s.at.show({ x: X, y: Y + px(290), size: px(50), c: SOFT }, words(t, 7.4, 9.44, { step: .012 })); }
  s.name.show({ x: X - lead + px(152), y: Y - px(60), size: px(132), align: 'left', c: INK }, words(t, 9.8, 1e9, { step: .03 })); s.end.show({ x: X, y: Y + px(90), size: px(50), c: SOFT }, words(t, 10.3, 1e9, { step: .01 }));
}
E.start(film, 12);
