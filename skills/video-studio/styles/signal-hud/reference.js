{
  // ---------- Signal HUD: black, orange and data. Every keyword gets one picture hit and one sound hit. ----------
  const TAU = Math.PI * 2, cl = H.clamp, lerp = H.lerp;
  const seg = (t, a, b) => cl((t - a) / (b - a));
  const expo = (u) => (u >= 1 ? 1 : 1 - Math.pow(2, -10 * u));
  const io = H.ease.inOut;
  const BLK = '#0b0a09', ORG = '#ff5a26', RED = '#ff3b1f', WHT = '#eceae4';
  const D = 10;
  // the script, one entry per spoken word: [start, word, isKeyword]
  const WORDS = [[0.15, 'STOP', 1], [0.55, 'guessing', 0], [0.95, 'your', 0], [1.15, 'coffee', 1], [1.8, 'one', 0], [2.0, 'number', 1], [2.5, 'decides', 0], [2.95, 'the', 0], [3.1, 'taste', 1],
    [4.0, 'WEIGH', 1], [4.5, 'GRIND', 1], [5.0, 'POUR', 1], [6.75, 'RATIO', 1], [8.35, 'comment', 0], [8.75, 'BREW', 1]];
  const LINES = [[0.15, 0.9, 0, 2], [0.95, 1.7, 2, 4], [1.8, 2.9, 4, 7], [2.95, 3.9, 7, 9]];
  const noise = H.makeNoise(11);

  function rr(x, X, Y, w, h, r) { x.beginPath(); x.roundRect(X, Y, w, h, r); }
  function mono(x, s, X, Y, px, col, al = 'left', wt = 400, sp = 2) { x.font = `${wt} ${px}px "JetBrains Mono"`; x.letterSpacing = sp + 'px'; x.textAlign = al; x.fillStyle = col; x.fillText(s, X, Y); x.letterSpacing = '0px'; }
  function brackets(x, X, Y, w, h, L, col, lw) { x.strokeStyle = col; x.lineWidth = lw; x.beginPath(); for (const [a, b, sx, sy] of [[X, Y, 1, 1], [X + w, Y, -1, 1], [X, Y + h, 1, -1], [X + w, Y + h, -1, -1]]) { x.moveTo(a + sx * L, b); x.lineTo(a, b); x.lineTo(a, b + sy * L); } x.stroke(); }
  // one word at the largest size that fits its box. Letters are never stretched. al: 'c' centred, 'l' from the left edge
  function fit(x, s, cx, cy, w, h, fill, al = 'c') { if (w < 2 || h < 2) return; x.save(); x.font = '400 200px "Anton"'; x.textAlign = 'left'; const m = x.measureText(s), bw = m.actualBoundingBoxRight + m.actualBoundingBoxLeft, bh = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent, k = Math.min(w / bw, h / bh); x.translate(al === 'l' ? cx - w / 2 : cx - bw * k / 2, cy - bh * k / 2); x.scale(k, k); x.fillStyle = fill; x.fillText(s, m.actualBoundingBoxLeft, m.actualBoundingBoxAscent); x.restore(); }

  // app buttons cover the edges of a tall video: draw a group k times as large around the free middle
  const FREE = [505, 690], LOW = 460, zone = (x, k, cy, f, cx = FREE[0]) => { x.save(); x.translate(cx, FREE[1]); x.scale(k, k); x.translate(-540, -cy); f(); x.restore(); };
  function flash(x, W, Hh, t) {
    x.fillStyle = ORG; x.fillRect(0, 0, W, Hh);
    x.save(); x.translate(W / 2, Hh / 2); x.rotate(t * 0.05); x.fillStyle = 'rgba(11,10,9,0.07)';
    for (let i = 0; i < 40; i++) { x.beginPath(); x.moveTo(0, 0); x.arc(0, 0, 1400, i * TAU / 40, i * TAU / 40 + TAU / 95); x.fill(); } x.restore();
    const u = expo(seg(t, 0.1, 0.5)), z = 1 + 0.05 * t;
    x.save(); x.translate(LOW, FREE[1] - 90); x.scale(z * 0.68, z * 0.68); fit(x, 'STOP', 0, 0, 880 * lerp(0.72, 1, u), 760, BLK);
    const v = expo(seg(t, 1.1, 1.45)); if (v > 0) { x.save(); x.beginPath(); x.rect(-440, 400, 880 * v, 130); x.clip(); x.fillStyle = BLK; x.fillRect(-440, 400, 880, 130); fit(x, 'COFFEE', 0, 465, 800, 84, ORG); x.restore(); }
    x.restore();
  }

  // a cup on a scale, seen from above. The brackets lock on and the readout counts to the number in the script
  function core(x, W, Hh, t) {
    const lt = t - 1.75, cx = W / 2, cy = 800, inn = expo(seg(lt, 0, 0.5)), z = 0.92 + 0.08 * inn; x.fillStyle = '#17130f'; x.fillRect(0, 0, W, Hh);
    zone(x, 0.7, 890, () => {
    x.save(); x.translate(cx, cy); x.scale(z, z); x.shadowColor = 'rgba(0,0,0,0.7)'; x.shadowBlur = 70; x.shadowOffsetY = 46; rr(x, -360, -380, 720, 940, 60); x.fillStyle = '#2a2520'; x.fill(); x.shadowColor = 'transparent';
    rr(x, -330, -350, 660, 660, 40); x.fillStyle = '#38322b'; x.fill(); rr(x, -330, 350, 660, 170, 26); x.fillStyle = '#0d0b09'; x.fill();
    x.shadowColor = 'rgba(0,0,0,0.55)'; x.shadowBlur = 40; x.shadowOffsetY = 26; x.fillStyle = WHT; x.beginPath(); x.arc(0, -20, 262, 0, TAU); x.fill(); rr(x, 228, -56, 108, 72, 34); x.fill(); x.shadowColor = 'transparent';
    x.fillStyle = '#c9c4b8'; x.beginPath(); x.arc(0, -20, 232, 0, TAU); x.fill(); const lvl = seg(t, 2.0, 3.2), R = 150 + 70 * io(lvl); x.fillStyle = '#2b1209'; x.beginPath(); x.arc(0, -20, R, 0, TAU); x.fill();
    x.save(); x.beginPath(); x.arc(0, -20, R, 0, TAU); x.clip(); for (let i = 0; i < 26; i++) { const r = H.rng(i * 7 + 1), q = r() * TAU + lt * (0.9 - i * 0.02), d = R * (0.2 + 0.78 * r()); x.strokeStyle = H.rgba(H.mix('#5a2a14', '#c9783c', r()), 0.75); x.lineWidth = 3 + 9 * r(); x.lineCap = 'round'; x.beginPath(); x.arc(0, -20, d, q, q + 0.5 + r() * 1.3); x.stroke(); } x.restore();
    const g = Math.round(288 * io(lvl)); x.font = '700 104px "JetBrains Mono"'; x.textAlign = 'right'; x.fillStyle = ORG; x.fillText(String(g), 120, 472); x.textAlign = 'left'; x.font = '700 52px "JetBrains Mono"'; x.fillText('g', 150, 472); x.restore();
    const lk = expo(seg(t, 2.0, 2.4)); if (lk > 0) { const s = lerp(980, 640, lk); x.globalAlpha = lk; brackets(x, cx - s / 2, cy - 20 - s / 2, s, s, 60, ORG, 6); x.globalAlpha = 1; }
    });
  }

  function verbs(x, W, Hh, t) {
    x.fillStyle = '#f3b8a2'; x.fillRect(0, 0, W, Hh);
    zone(x, 0.6, 930, () => ['WEIGH', 'GRIND', 'POUR'].forEach((s, i) => { const t0 = 4.0 + i * 0.5, u = expo(seg(t, t0, t0 + 0.35)); if (t < t0) return; const now = t < t0 + 0.5 || i === 2; const y = 560 + i * 350;
      x.save(); x.beginPath(); x.rect(0, y - 150, W, 300 * u + 0.01); x.clip(); fit(x, s, W / 2, y, 900, 270, now ? RED : BLK, 'l'); x.restore();
      const st = ['18 g of coffee', 'like coarse sand', '288 g of water'][i]; x.fillStyle = BLK; x.fillRect(90, y + 142, 480 * u, 66); if (u > 0.8) mono(x, st, 106, y + 191, 46, WHT, 'left', 700, 0); }));
  }

  function count(x, W, Hh, t) {
    const n = Math.min(2, Math.floor((t - 5.6) / 0.3)), f = ((t - 5.6) % 0.3) / 0.3, cx = FREE[0], cy = FREE[1]; if (t > 6.5) return; // a breath of nothing before the drop
    x.strokeStyle = 'rgba(236,234,228,0.18)'; x.lineWidth = 3; x.beginPath(); x.arc(cx, cy, 250, 0, TAU); x.stroke();
    x.strokeStyle = ORG; x.lineWidth = 10; x.beginPath(); x.arc(cx, cy, 250, -Math.PI / 2, -Math.PI / 2 + TAU * io(f)); x.stroke();
    fit(x, String(3 - n), cx, cy, 150 * (1 + 0.2 * (1 - expo(f))), 210 * (1 + 0.2 * (1 - expo(f))), WHT);
  }

  // the drop: fly down a shaft of bars while chrome type lands
  function drop(x, W, Hh, t) {
    const lt = t - 6.75, cx = W / 2, cy = 860, r = H.rng(5), kick = Math.exp(-lt * 5); x.fillStyle = '#140805'; x.fillRect(0, 0, W, Hh);
    const bars = []; for (let i = 0; i < 260; i++) bars.push([Math.floor(r() * 4), r.range(-1, 1), r(), r.range(0.03, 0.11), r.range(0.1, 0.5), r()]);
    bars.map((b) => [...b, ((b[2] - lt * 0.42) % 1 + 1) % 1]).sort((a, b) => b[6] - a[6]).forEach(([sd, u, , w, h, c, z]) => {
      const p = (a, d, zz) => { const k = 0.55 / (0.06 + zz * 1.6), v = sd % 2 ? [(sd === 1 ? 1 : -1) * (1 - d), a] : [a, (sd === 0 ? 1 : -1) * (1 - d)]; return [cx + v[0] * k * 480, cy + v[1] * k * 760]; };
      const z1 = z + w * 1.8, q = [p(u, h * 0.4, z), p(u + w, h * 0.4, z), p(u + w, h * 0.4, z1), p(u, h * 0.4, z1)], f0 = cl(1.15 - z * 1.25);
      x.fillStyle = H.rgba(H.mix('#140805', c > 0.86 ? ORG : c > 0.5 ? '#8d4a33' : '#5a2c1e', f0)); x.beginPath(); q.forEach((a, i) => i ? x.lineTo(...a) : x.moveTo(...a)); x.fill(); });
    const g = x.createRadialGradient(cx, cy, 0, cx, cy, 700); g.addColorStop(0, `rgba(255,190,140,${0.35 + kick * 0.6})`); g.addColorStop(1, 'rgba(255,90,38,0)'); x.fillStyle = g; x.fillRect(0, 0, W, Hh);
    const u = expo(seg(lt, 0, 0.45)), z = lerp(1.7, 1, u) * (1 + 0.04 * lt);
    x.save(); x.translate(LOW, FREE[1]); x.scale(z * 0.7, z * 0.7); fit(x, '1:16', 0, -60, 900, 520, WHT); fit(x, 'coffee to water', 0, 310, 760, 110, WHT);
    x.restore(); if (lt < 0.1) { x.fillStyle = `rgba(255,255,255,${0.9 * (1 - lt / 0.1)})`; x.fillRect(0, 0, W, Hh); }
  }

  function reply(x, W, Hh, t) {
    const lt = t - 8.3; x.fillStyle = ORG; x.fillRect(0, 0, W, Hh); x.save(); x.translate(W / 2, 800); x.fillStyle = 'rgba(11,10,9,0.06)'; for (let i = 0; i < 9; i++) { x.beginPath(); x.arc(0, 0, 160 + i * 150 + (lt * 60) % 150, 0, TAU); x.lineWidth = 60; x.strokeStyle = 'rgba(11,10,9,0.05)'; x.stroke(); } x.restore();
    zone(x, 0.74, 900, () => {
    const u = expo(seg(lt, 0, 0.4)); fit(x, 'COMMENT', W / 2, 560, 620 * u + 1, 86, BLK); const v = expo(seg(t, 8.75, 9.1)); if (v > 0) fit(x, 'BREW', W / 2, 860, 900, 380 * v + 1, BLK);
    const b = expo(seg(lt, 0.15, 0.6)), y = 1250 + 60 * (1 - b); x.globalAlpha = b; x.save(); x.shadowColor = 'rgba(80,20,0,0.4)'; x.shadowBlur = 40; x.shadowOffsetY = 18; rr(x, 90, y - 56, 900, 112, 56); x.fillStyle = '#fff'; x.fill(); x.restore();
    x.fillStyle = BLK; x.beginPath(); x.arc(150, y, 34, 0, TAU); x.fill(); x.fillStyle = ORG; x.beginPath(); x.arc(150, y, 12, 0, TAU); x.fill();
    const n = cl(Math.floor((t - 8.8) / 0.11), 0, 4), s = 'BREW'.slice(0, n); x.font = '700 44px "Space Grotesk"'; x.textAlign = 'left'; x.fillStyle = n ? BLK : '#8b857d'; x.fillText(n ? s : 'Add a comment', 210, y + 15);
    if (Math.floor(t * 2.6) % 2 === 0) x.fillRect(214 + (n ? x.measureText(s).width : 0), y - 24, 4, 48); const pr = seg(t, 9.35, 9.45) - seg(t, 9.45, 9.6); x.font = `700 ${36 - 4 * pr}px "Space Grotesk"`; x.textAlign = 'right'; x.fillStyle = RED; x.fillText('Post', 950, y + 13); x.globalAlpha = 1; }, LOW);
  }

  function hud(x, W, Hh, t, dark) {
    const c = dark ? BLK : WHT, dim = dark ? 'rgba(11,10,9,0.7)' : 'rgba(236,234,228,0.62)', hot = dark ? BLK : ORG;
    brackets(x, 44, 44, W - 88, Hh - 88, 44, c, 3); mono(x, 'Brew notes', 122, 318, 30, c, 'left', 700, 0);
    const fr = Math.floor((t % 1) * 30); mono(x, `00:00:${String(Math.floor(t)).padStart(2, '0')}:${String(fr).padStart(2, '0')}`, 888, 318, 30, c, 'right', 700, 2);
    const y = 1185, r = H.rng(9), n = 150; for (let i = 0; i < n; i++) { const tt = i / n * D, near = WORDS.some((w) => tt >= w[0] && tt < w[0] + 0.38), h = (near ? 12 + 34 * r() : 3 + 3 * r()); x.fillStyle = tt <= t ? c : dim; x.globalAlpha = tt <= t ? 1 : 0.45; x.fillRect(122 + i * 766 / n, y - h / 2, 3, h); } x.globalAlpha = 1;
    WORDS.filter((w) => w[2]).forEach((w) => { x.fillStyle = hot; x.fillRect(122 + w[0] / D * 766 - 2, y - 44, 5, 10); }); const ph = 122 + t / D * 766; x.fillStyle = dark ? BLK : RED; x.fillRect(ph - 2, y - 44, 4, 88);
    mono(x, '@yourhandle', 122, 1240, 28, c, 'left', 700, 0);
  }

  function caption(x, W, t, dark) {
    const L = LINES.find((l) => t >= l[0] - 0.04 && t < l[1]); if (!L) return; const ws = WORDS.slice(L[2], L[3]); x.font = '700 50px "Space Grotesk"'; x.textAlign = 'left'; const gap = 16, tot = ws.reduce((a, w) => a + x.measureText(w[1]).width + gap, -gap); let X = 451 - tot / 2; const y = 1110;
    if (!dark) { x.fillStyle = 'rgba(11,10,9,0.72)'; rr(x, X - 26, y - 62, tot + 52, 92, 14); x.fill(); }
    ws.forEach((w) => { x.font = '700 50px "Space Grotesk"'; const ww = x.measureText(w[1]).width, u = expo(seg(t, w[0] - 0.05, w[0] + 0.16)); if (u > 0) { x.globalAlpha = u; x.fillStyle = w[2] && !dark ? ORG : dark ? BLK : WHT; x.fillText(w[1], X, y + 14 * (1 - u)); if (w[2]) { const p = lerp(26, 8, u); brackets(x, X - p, y - 48 - p / 2, ww + p * 2, 66 + p, 12, dark ? BLK : ORG, 3); } x.globalAlpha = 1; } X += ww + gap; });
  }

  function scene(x, W, Hh, t) { x.fillStyle = BLK; x.fillRect(0, 0, W, Hh); if (t < 1.75) flash(x, W, Hh, t); else if (t < 3.95) core(x, W, Hh, t); else if (t < 5.6) verbs(x, W, Hh, t); else if (t < 6.75) count(x, W, Hh, t); else if (t < 8.3) drop(x, W, Hh, t); else reply(x, W, Hh, t); }
  let G = null; const grain = () => { if (G) return G; G = H.layer(540, 960); const c = G.getContext('2d'), im = c.createImageData(540, 960), r = H.rng(4); for (let i = 0; i < im.data.length; i += 4) { const v = r() * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } c.putImageData(im, 0, 0); return G; };
  function explainer(x, W, Hh, t) {
    const L = H.layer(W, Hh), c = L.getContext('2d'); scene(c, W, Hh, t); x.drawImage(L, 0, 0, W, Hh);
    const cuts = [1.75, 3.95, 5.6, 6.75, 8.3], cut = cuts.find((k) => t >= k && t < k + 0.1); if (cut) { const r = H.rng(Math.floor(t * 30)); for (let i = 0; i < 12; i++) { const y = r() * Hh, h = 20 + r() * 110; x.drawImage(L, 0, y, W, h, (r() - 0.5) * 220, y, W, h); } }
    const dark = t < 1.75 || (t >= 3.95 && t < 5.6) || t >= 8.3;
    if (!dark) { x.save(); x.globalCompositeOperation = 'lighter'; x.globalAlpha = 0.1; x.filter = 'blur(22px)'; x.drawImage(L, 0, 0, W, Hh); x.restore(); H.vignette(x, W, Hh, 0.55); }
    hud(x, W, Hh, t, dark); caption(x, W, t, dark); x.save(); x.globalCompositeOperation = 'overlay'; x.globalAlpha = 0.14; const g = Math.floor(t * 30) % 5; x.drawImage(grain(), -g * 31, -g * 47, W + 200, Hh + 260); x.restore();
  }
  registerStyle({ id: 'signal-hud', name: 'Signal HUD', fonts: ['400 64px "Anton"', '700 32px "Space Grotesk"', '400 20px "JetBrains Mono"', '700 20px "JetBrains Mono"'], canvas: { w: 1080, h: 1920 }, frameT: 3.2, draw: explainer, explainer, explainerDuration: D,
    explainerSound(k) {
      k.play('impact', 0.13, { gain: 1 }); k.play('stamp', 1.13, { gain: 0.6 });
      [1.75, 3.95, 8.3].forEach((c) => { k.play('whoosh', c - 0.2, { gain: 0.8, dur: 0.38 }); k.play('glitch', c, { gain: 0.6 }); });
      k.tone(1.75, { f: [[0, 48], [2.1, 62]], dur: 2.15, gain: 0.14, a: 0.3, hold: 1.4 }); ['A5', 'E6'].forEach((n, i) => k.play('blip', 2.0 + i * 0.08, { f: n })); k.play('blip', 3.08, { f: 'C6' });
      [4.0, 4.5, 5.0].forEach((c, i) => { k.play('thud', c, { gain: 1.1, f: 120 - i * 14 }); k.play('stamp', c, { gain: 0.5 }); });
      [5.6, 5.9, 6.2].forEach((c, i) => k.play('tock', c, { f: 600 + i * 140, gain: 1 })); k.play('riser', 5.65, { dur: 0.85, gain: 0.9 });
      k.tone(6.75, { f: [[0, 150], [0.25, 44], [1.4, 34]], dur: 1.5, gain: 0.8 }); k.play('impact', 6.75, { gain: 1.2 }); k.noise(6.75, { dur: 1.3, filter: 'highpass', f: 4200, gain: 0.18, a: 0.002, verb: 0.4 }); k.play('glitch', 7.75, { gain: 0.6 });
      k.play('thud', 8.75, { gain: 1 }); k.play('typing', 8.8, { n: 4, rate: 0.11, gain: 1 }); k.play('click', 9.38, { gain: 1.2 }); k.play('success', 9.45, { gain: 0.5 });
    } });
}
