// The camera. It looks at the place that matters, stays still while people read, then moves on.
// JOB.camera: "auto", or { feel, reveal, shots: [{ at, for, to: [x, y] or "typing" or "tap 2", zoom, angle, style }] }.
const ANGLES = { left: [7, 24, -2], right: [7, -24, 2], low: [-20, 0, 0], high: [24, 0, 0], flat: [44, 0, -24], none: [0, 0, 0] };
const FEEL = { subtle: { z: 1.32, d: 1, hold: 1.1 }, balanced: { z: 1.7, d: .8, hold: .8 }, punchy: { z: 2.15, d: .55, hold: .6 } };
function camera(k, rest, len, end) {
  const C = typeof JOB.camera === 'string' ? {} : JOB.camera, F = FEEL[C.feel || 'balanced']; if (!F) throw Error('camera feel is subtle, balanced or punchy');
  const home = { z: 1, x: PW / 2, y: PH / 2, r: [0, 0, 0], ax: rest[0], ay: rest[1] }, seeing = (z) => [W / (k * z), H / (k * z)], NEED = DESK ? { type: 620, tap: 560, read: 700 } : JOB.device === 'tablet' ? { type: 560, tap: 520, read: 640 } : { type: 393, tap: 385, read: 385 };
  // Keep the edge of the screen from sliding into the middle of the picture.
  const aim = (x, y, z, r = [0, 0, 0]) => { z = Math.max(1, z); const [vw, vh] = seeing(z), m = 26, hold = (v, size, see) => see >= size + m * 2 ? size / 2 : cl(v, see / 2 - m, size + m - see / 2); return { z, x: hold(x, PW, vw), y: hold(y, PH, vh), r, ax: W / 2, ay: H * (W / H < .6 ? .44 : .5) }; };
  const most = (kind, h) => Math.min(F.z * { read: .92, tap: 1, type: DESK ? 1.1 : 1.28 }[kind], 1.03 * W / (NEED[kind] * k), h ? .74 * H / (h * k) : 9), keys = [];
  const add = (t1, d, state, style) => { const t0 = Math.max(t1 - d, keys.length ? keys.at(-1).t1 + .05 : 0); keys.push({ t0, t1: Math.max(t1, t0 + .02), state, style }); };
  if (C.shots) C.shots.forEach((s) => { let at = s.at, to = s.to; const m = /^(typing|tap|message) ?(\d*)$/.exec(to || ''); if (m) { const l = looks.filter((q) => q.kind === { typing: 'type', tap: 'tap', message: 'read' }[m[1]])[(+m[2] || 1) - 1]; if (!l) throw Error(`camera: there is no "${to}" in this film`); to = [l.x, l.y]; at ??= l.a; } const r = ANGLES[s.angle || 'none']; if (!r) throw Error('camera angle is ' + Object.keys(ANGLES).join(', ')); const d = { cut: .02, whip: .26 }[s.style] ?? s.move ?? F.d; add(at, d, !to || to === 'whole' ? { ...home, z: s.zoom || 1, r, ax: s.angle ? W / 2 : home.ax } : aim(to[0], to[1], s.zoom || most(m?.[1] === 'typing' ? 'type' : 'tap', 0), r), s.style); if (s.for) add(at + s.for + F.d * 1.2, F.d * 1.2, home); });
  else {
    const rank = { read: 0, tap: 1, type: 2 }, want = looks.filter((l) => l.a > .5).sort((a, b) => a.a - b.a).map((l) => ({ ...l, at: l.a + { type: .3, tap: 0, read: .3 }[l.kind], s: aim(l.x, l.y, most(l.kind, l.h)) })), list = [];
    want.forEach((l) => { const p = list.at(-1); if (p && Math.hypot(p.s.x - l.s.x, p.s.y - l.s.y) < (DESK ? 110 : 60) && Math.abs(p.s.z / l.s.z - 1) < .14) { p.b = Math.max(p.b, l.b); return; } if (p && l.at - F.d - p.at < F.hold) { if (rank[l.kind] <= rank[p.kind] || p.at < 1) { return; } const q = list.at(-2); if (q && l.at - F.d - q.at < F.hold * .5) return; list.pop(); } list.push(l); });
    list.forEach((l, i) => { const p = list[i - 1]; if (p && l.at - F.d - p.b > 2.6 && l.s.z > 1.15) add(p.b + F.d * 1.3 + .3, F.d * 1.3, home); add(l.at, F.d, l.s); });
    const last = list.at(-1); if (last) { const back = Math.max(last.b + .5, Math.min(len - 1, last.b + 1.1)); add(back + F.d * 1.3, F.d * 1.3, home); }
  }
  const reveal = C.reveal === undefined ? (C.feel === 'subtle' ? null : 'left') : C.reveal && ANGLES[C.reveal] ? C.reveal : null;
  return (t) => { let z = Math.log(1), s = { ...home }, blur = 0; const settle = 1 - spr(t + .15, 1.25);
    keys.forEach((q) => { const p = q.style === 'cut' ? +(t >= q.t1) : travel(seg(t, q.t0, q.t1)); if (p <= 0) return; if (q.style === 'whip') blur = Math.max(blur, Math.sin(Math.PI * seg(t, q.t0, q.t1)) * 14 * U); z = mix(z, Math.log(q.state.z), p); for (const n of ['x', 'y', 'ax', 'ay']) s[n] = mix(s[n], q.state[n], p); s.r = s.r.map((v, i) => mix(v, q.state.r[i], p)); });
    if (reveal) s.r = s.r.map((v, i) => v + ANGLES[reveal][i] * settle); s.z = Math.exp(z); s.near = seg(s.z, 1.03, 1.2) || (s.r.some((v) => Math.abs(v) > 3) && t > 1.4 ? 1 : 0); s.blur = blur; return s; };
}
