{
  // ---------- Pen Plot: a drawing machine inks one object, then red ink shows how it works. ----------
  const cl = H.clamp, lerp = H.lerp, seg = (t, a, b) => cl((t - a) / (b - a)), io = H.ease.inOut, D = 11;
  const PAPER = '#dfe7ea', GRID = 'rgba(28,62,92,0.13)', INK = '#14324d', HOT = '#d8321f';
  const TL = 300, TR = 780, TOP = 700, DECK = 1230, FOOT = 1500;
  const cable = (X) => X < TL ? lerp(DECK - 60, TOP, Math.pow(X / TL, 1.5)) : X > TR ? lerp(TOP, DECK - 60, 1 - Math.pow((W0 - X) / (W0 - TR), 1.5)) : TOP + 400 * (1 - Math.pow((X - 540) / 240, 2));
  const W0 = 1080, curve = (a, b, f, n = 60) => Array.from({ length: n + 1 }, (_, i) => { const X = lerp(a, b, i / n); return [X, f(X)]; });
  const box = (x, y, w, h) => [[x, y], [x + w, y], [x + w, y + h], [x, y + h], [x, y]];
  const HANG = []; for (let X = 60; X < 1080; X += 60) if (X !== TL && X !== TR) HANG.push(X);
  // [points, width, time share]; drawn in this order by one pen
  const JOBS = [], add = (t0, t1, list) => { const len = list.map((p) => p.reduce((s, q, i) => i ? s + Math.hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]) : 0, 0)), sum = len.reduce((a, b) => a + b, 0) + list.length * 60; let c = t0; list.forEach((p, i) => { const d = (t1 - t0) * (len[i] + 60) / sum; JOBS.push({ p, len: len[i], a: c, b: c + d * len[i] / (len[i] + 60), next: c + d }); c += d; }); };
  add(0.5, 1.9, [TL, TR].flatMap((X) => [box(X - 26, TOP - 20, 52, FOOT - TOP + 20), [[X - 26, 860], [X + 26, 940]], [[X + 26, 860], [X - 26, 940]], box(X - 70, FOOT, 140, 70)]));
  add(1.95, 2.9, [curve(0, W0, cable, 160)]);
  add(2.95, 4.0, HANG.map((X) => [[X, cable(X)], [X, DECK]]));
  add(4.05, 4.7, [[[0, DECK], [W0, DECK]], [[W0, DECK + 34], [0, DECK + 34]], ...[0, 1, 2].map((i) => curve(70 + i * 330, 350 + i * 330, (X) => 1625 + 9 * Math.sin(X / 22), 40))]);
  const LINES = [[0.5, 4.75, 'How does', 'a road hang', 'in the air?'], [4.85, 6.75, 'Steel ropes', 'hold the', 'road up.'], [6.75, 8.7, 'One cable', 'carries', 'every rope.'], [8.7, 11, 'Two towers', 'press it into', 'the ground.']];

  function poly(x, p, len, s0, s1, col, w) { x.strokeStyle = col; x.lineWidth = w; x.lineCap = 'round'; x.lineJoin = 'round'; x.beginPath(); let c = 0, on = false, tip = p[0]; for (let i = 1; i < p.length; i++) { const L = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]), a = cl((s0 - c) / L), b = cl((s1 - c) / L); if (b > a) { const A = [lerp(p[i - 1][0], p[i][0], a), lerp(p[i - 1][1], p[i][1], a)], B = [lerp(p[i - 1][0], p[i][0], b), lerp(p[i - 1][1], p[i][1], b)]; if (!on) x.moveTo(...A); x.lineTo(...B); on = true; tip = B; } c += L; } x.stroke(); return tip; }
  function gantry(x, Hh, X, Y, down, a) { x.save(); x.globalAlpha = a; x.shadowColor = 'rgba(10,30,45,0.35)'; x.shadowBlur = 22; x.shadowOffsetX = 14; x.shadowOffsetY = 10; x.fillStyle = '#f7f9fa'; x.fillRect(X + 34, 0, 46, Hh); x.shadowColor = 'transparent'; x.fillStyle = '#b9c5cb'; x.fillRect(X + 54, 0, 5, Hh);
    x.shadowColor = 'rgba(10,30,45,0.4)'; const y = Y - (down ? 0 : 12); x.fillStyle = '#22292d'; x.beginPath(); x.roundRect(X + 18, y - 64, 82, 128, 12); x.fill(); x.shadowColor = 'transparent'; x.fillStyle = '#c9d2d6'; x.beginPath(); x.arc(X + 59, y - 34, 9, 0, 7); x.arc(X + 59, y + 34, 9, 0, 7); x.fill(); x.fillStyle = INK; x.beginPath(); x.moveTo(X, y); x.lineTo(X + 34, y - 15); x.lineTo(X + 34, y + 15); x.closePath(); x.fill(); x.restore(); }
  function truck(x, X) { x.save(); x.translate(X, DECK - 6); x.fillStyle = HOT; x.beginPath(); x.roundRect(-92, -84, 122, 68, 6); x.roundRect(36, -62, 52, 46, [6, 16, 4, 4]); x.fill(); x.fillStyle = PAPER; x.fillRect(56, -52, 20, 18); x.fillStyle = INK; [-60, -14, 60].forEach((q) => { x.beginPath(); x.arc(q, -12, 13, 0, 7); x.fill(); }); x.restore(); }

  function explainer(x, W, Hh, t) {
    x.fillStyle = PAPER; x.fillRect(0, 0, W, Hh); x.strokeStyle = GRID; for (let i = 0; i <= 48; i++) { x.lineWidth = i % 4 ? 1 : 2.4; x.beginPath(); if (i <= 27) { x.moveTo(i * 40, 0); x.lineTo(i * 40, Hh); } x.moveTo(0, i * 40); x.lineTo(W, i * 40); x.stroke(); }
    let pen = [120, 640], down = false; for (let i = 0; i < JOBS.length; i++) { const j = JOBS[i]; if (t < j.a) break; const u = seg(t, j.a, j.b); pen = poly(x, j.p, j.len, 0, j.len * u, INK, 6); down = u < 1; if (u >= 1 && t < j.next && JOBS[i + 1]) { const n = JOBS[i + 1].p[0], v = io(seg(t, j.b, j.next)); pen = [lerp(pen[0], n[0], v), lerp(pen[1], n[1], v)]; } }
    const X = lerp(-120, 1200, seg(t, 4.95, 10.2)), on = seg(t, 5.05, 5.4), c1 = seg(t, 6.75, 7.2), c2 = seg(t, 8.7, 9.2);
    if (on) { HANG.forEach((h) => { const k = Math.exp(-Math.pow((h - X) / 95, 2)) * on; if (k > 0.04) { x.globalAlpha = cl(k * 1.4); poly(x, [[h, cable(h)], [h, DECK]], 1e4, 0, 1e4, HOT, 5 + 9 * k); x.globalAlpha = 1; } }); }
    const flow = (p, a, w) => { if (!a) return; x.save(); x.globalAlpha = a; x.setLineDash([34, 22]); x.lineDashOffset = -t * 170; poly(x, p, 1e4, 0, 1e4, HOT, w); x.restore(); };
    if (c1) { const m = cl(X, 1, W - 1); if (m > TL) flow(curve(Math.min(m, TR), TL, cable), c1, 13); if (m < TR) flow(curve(Math.max(m, TL), TR, cable), c1, 13); if (m < TL) flow(curve(m, TL, cable), c1, 13); if (m > TR) flow(curve(m, TR, cable), c1, 13); }
    if (c2) [TL, TR].forEach((q) => { flow([[q, TOP], [q, FOOT + 30]], c2, 18); x.globalAlpha = c2; x.fillStyle = HOT; x.beginPath(); x.moveTo(q - 40, FOOT + 84); x.lineTo(q + 40, FOOT + 84); x.lineTo(q, FOOT + 134); x.closePath(); x.fill(); x.globalAlpha = 1; });
    if (t > 4.9) truck(x, X);
    const out = io(seg(t, 4.7, 5.3)); if (out < 1) gantry(x, Hh, pen[0] + out * 1300, pen[1], down, 1);
    LINES.forEach(([a, b, ...ls], i) => { if (t < a || t >= b) return; const u = i ? 1 : io(seg(t, 0.0, 0.5)); x.fillStyle = INK; x.font = '900 100px "Archivo"'; x.letterSpacing = '-3px'; x.textAlign = 'left'; const y = 382 + 26 * (1 - H.ease.out(seg(t, a, a + 0.25))); x.globalAlpha = i ? seg(t, a, a + 0.12) : 1; ls.forEach((l, k) => x.fillText(l, 122, y + k * 104)); x.globalAlpha = 1; x.letterSpacing = '0px'; });
  }
  registerStyle({ id: 'pen-plot', name: 'Pen Plot', fonts: ['900 64px "Archivo"', '500 32px "Archivo"'], canvas: { w: 1080, h: 1920 }, frameT: 7.6, draw: explainer, explainer, explainerDuration: D,
    explainerSound(k) { JOBS.forEach((j, i) => { const d = Math.max(0.05, j.b - j.a); k.tone(j.a, { f: [[0, 150 + (i % 5) * 26], [d, 190 + (i % 3) * 40]], type: 'triangle', dur: d, gain: 0.09, a: 0.01, hold: d * 0.7, filter: 'lowpass', f2: 900 }); k.noise(j.a, { dur: d, filter: 'bandpass', f: 3400, q: 1.2, gain: 0.05, a: 0.01, hold: d * 0.7 }); k.play('tick', j.a, { gain: 0.5, f: 2600 }); });
      k.play('whoosh', 4.72, { dur: 0.5, gain: 0.7, pan: 0.4 }); k.noise(5.0, { dur: 5.2, color: 'brown', filter: 'lowpass', f: 240, gain: 0.5, a: 0.8, hold: 3.6 }); HANG.forEach((h) => { const c = 4.95 + (h + 120) / 1320 * 5.25; k.tone(c, { f: 130 + (1230 - cable(h)) * 0.28, type: 'triangle', dur: 0.7, gain: 0.16, a: 0.004, verb: 0.3 }); });
      k.play('thud', 6.75, { gain: 0.7 }); k.play('impact', 8.7, { gain: 0.9 }); k.tone(8.7, { f: [[0, 82], [1.6, 55]], dur: 2.1, gain: 0.45, a: 0.02 }); } });
}
