// Four finished scenes. window.SCENE picks one, window.WORDS changes the words, window.ACCENT the colour.
import * as THREE from 'three';
import { world, word, clock, rnd } from '../kit/physics.js';
import { studio, matt, film, line, TALL, SQUARE, ACCENT, INK, W, H, ease } from '../kit/studio.js';
import font from '../kit/letters.ttf';
const SEED = window.SEED;   // another number, another heap
const mix = (a, b, k) => a + (b - a) * k, words = (...d) => d.map((x, i) => window.WORDS?.[i] ?? x);

const SCENES = {
  // Letters lie in a heap and gather into a word. The physics runs forwards: a blow scatters the word. The film plays it backwards, so it always ends readable.
  async letters() {
    const [title, sub] = words('Together', 'Every part finds its place.'), s = studio({ size: 13 }), w = await world(), r = rnd(SEED ?? 4), L = word(title, 3, .8), k = L.wide, black = matt(INK), blue = matt(ACCENT);
    w.add({ box: [400, 1, 400], at: [0, -.5, 0], still: true, stuff: 'card' });
    const all = L.map((l, i) => w.add({ mesh: s.solid(l.geometry, i ? black : blue), hulls: l.hulls, at: [l.x, l.size.y / 2 + (l.y - l.size.y / 2 < 0 ? 0 : l.y - l.size.y / 2) + .01, 0], stuff: 'plastic', drag: .1, spinDrag: .4 }));
    let done = false; const rec = w.record(3, (t) => { if (done || t < .1) return; done = true; for (const o of all) { const p = o.body.translation(); o.body.setLinvel({ x: -p.x * .25 + (r() - .5) * 5, y: 15 + r() * 9, z: (r() - .3) * 11 }, true); o.body.setAngvel({ x: (r() - .5) * 14, y: (r() - .5) * 10, z: (r() - .5) * 14 }, true); } });
    const time = clock([[0, 1.3], [.3, 1.12], [2.1, .1], [2.11, .1], [5, .1]]), far = Math.max(k * (TALL ? 1.22 : 1.32) / (W / H), 8) / .536;
    s.st.eye = (t) => { const e = ease(t, 0, 2.6), d = far * mix(1.12, 1, e); return { pos: [mix(-.22, 0, e) * d, mix(.42, .16, e) * d, d], at: [0, mix(.6, TALL ? .3 : .9, e), 0], fov: 30, lens: .05, focus: d }; };
    s.st.text = (g, t) => line(g, sub, t, 2.6); return { ...s, rec, time, seconds: 4.5 };
  },
  // A small push travels along a row and brings down the big one at the end
  async dominoes() {
    const [a, b] = words('One small step', 'starts everything.'), s = studio({ size: 15, middle: [0, 0, 0] }), w = await world({ rate: 480 }), white = matt('#fbfbfa'), blue = matt(ACCENT), n = 27; w.add({ box: [400, 1, 400], at: [0, -.5, 0], still: true, stuff: 'wood' });
    const P = (k) => TALL ? [Math.sin(k * 5.2) * 3.2, 0, mix(8.5, -8, k)] : [mix(-11, 10.5, k), 0, Math.sin(k * 5.6) * 2.6]; let first, k = 0, last = P(0);
    const at = [0]; { let len = 0; const cum = [0], N = 2000; for (let i = 1; i <= N; i++) { const q = P(i / N); len += Math.hypot(q[0] - last[0], q[2] - last[2]); last = q; cum.push(len); } for (let i = 1; i < n; i++) { while (cum[k] < len * i / (n - 1)) k++; at.push(k / N); } }
    at.forEach((q, i) => { const h = mix(1.5, 3, (i / (n - 1)) ** 2), g = [h * .5, h, .24 + h * .05], p = P(q), p2 = P(Math.min(1, q + .004)), p1 = P(Math.max(0, q - .004)), yaw = Math.atan2(p2[0] - p1[0], p2[2] - p1[2]), end = i === n - 1; const o = w.add({ mesh: s.solid(new THREE.BoxGeometry(...g), end ? blue : white), box: g, at: [p[0], h / 2 + .002, p[2]], turn: [0, yaw, 0], stuff: 'wood' }); if (!i) first = { o, yaw }; });
    let done = false; const rec = w.record(4, (t) => { if (!done && t >= .25) { done = true; const { o, yaw } = first, v = 6; o.body.setAngvel({ x: Math.cos(yaw) * v, y: 0, z: -Math.sin(yaw) * v }, true); o.body.setLinvel({ x: Math.sin(yaw) * v * .75, y: 0, z: Math.cos(yaw) * v * .75 }, true); } });
    const fall = rec.hits.length ? rec.hits[rec.hits.length - 1].t : 3, time = clock([[0, 0], [.5, .25], [3.7, fall], [5.5, fall + 1]]);
    s.st.eye = (t) => { const e = ease(t, .2, 3.8), d = TALL ? 41 : SQUARE ? 56 : 32; return { pos: [mix(-5, 3, e), d * (TALL ? .72 : .5), d * .86], at: [TALL ? 0 : mix(0, 1.3, e), 0, TALL ? 4.2 : 1.6], fov: 30, lens: .07, focus: d * 1.02 }; };
    s.st.text = (g, t) => { line(g, a, t, .3, { to: 2.7 }); line(g, b, t, 3.1, { color: ACCENT }); }; return { ...s, rec, time, seconds: 5 };
  },
  // Parcels fall and pile up. The last one is the one in colour
  async parcels() {
    const [a, b] = words('Orders from everywhere', 'One place for all of them.'), s = studio({ size: 11, middle: [0, 2, 0] }), w = await world(), r = rnd(SEED ?? 5), card = ['#c9a67c', '#bf9a6e', '#d3b38c'].map((c) => matt(c, { roughness: .85 })), tape = matt('#e9dcc4', { roughness: .5 }), blue = matt(ACCENT), n = 46; w.add({ box: [400, 1, 400], at: [0, -.5, 0], still: true, stuff: 'card' });
    for (let i = 0; i < n; i++) { const end = i === n - 1, g = end ? [2, 1.5, 2] : [1.1 + r() * 1.1, .7 + r() * .8, 1.1 + r() * .8], m = s.solid(new THREE.BoxGeometry(...g), end ? blue : card[Math.floor(r() * 3)]), t = new THREE.Mesh(new THREE.BoxGeometry(g[0] + .012, g[1] + .012, .22), end ? matt('#ffffff') : tape); t.receiveShadow = true; m.add(t); const q = r() * 6.283, R = end ? 0 : Math.sqrt(r()) * 1.9; w.add({ mesh: m, box: g, at: [Math.cos(q) * R, 13 + (end ? 1 : r() * 2), Math.sin(q) * R], turn: end ? [.12, .5, .08] : [r() * .7, r() * 6.283, r() * .7], from: end ? 3.15 : .05 + i * .056, stuff: 'card', push: [0, -8, 0], spinDrag: .6 }); }
    const rec = w.record(5.5), time = clock([[0, .5], [5, 5.5]]), d = TALL ? 51 : SQUARE ? 38 : 27;
    s.st.eye = (t) => { const e = ease(t, 0, 4.4), q = mix(-.35, .12, e); return { pos: [Math.sin(q) * d, mix(7, 6, e), Math.cos(q) * d], at: [0, TALL ? .8 : 1.3, 0], fov: 30, lens: .05, focus: d }; };
    s.st.text = (g, t) => { line(g, a, t, .2, { to: 2.9 }); line(g, b, t, 3.3); }; window.LAST = rec.end(rec.list[rec.list.length - 1]); return { ...s, rec, time, seconds: 5 };
  },
  // A sign on two cords is let go at the side and swings to rest
  async sign() {
    const [name, sub] = words('Open', 'Come in from Monday.'), s = studio({ size: 9, middle: [0, 3, 0] }), w = await world(), g = [7.4, 3.5, .28], top = 9.6, tilt = TALL ? -.3 : -.5, hook = w.add({ box: [.2, .2, .2], at: [0, top, 0], still: true, stuff: 'metal' }), plate = s.solid(new THREE.BoxGeometry(...g), matt(ACCENT));
    const L = word(name, 1.75, .12), fit = Math.min(1, 6 / L.wide); L.forEach((l) => { const m = new THREE.Mesh(l.geometry, matt('#ffffff')); m.scale.setScalar(fit); m.position.set(l.x * fit, (l.y - .64) * fit, .19); m.castShadow = m.receiveShadow = true; plate.add(m); });
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(400, 200), matt('#e9ebed', { roughness: .9 })); wall.position.set(0, 0, -2.6); wall.receiveShadow = true; s.root.add(wall); w.add({ box: [400, 200, 1], at: [0, 0, -3.1], still: true, stuff: 'stone' });
    const o = w.add({ mesh: plate, box: g, at: [Math.sin(tilt) * 6.35, top - Math.cos(tilt) * 6.35, .5], turn: [0, .25, tilt], stuff: 'wood', drag: 1, spinDrag: 1.6 }), ends = [[-2.9, 1.75, 0], [2.9, 1.75, 0]], len = Math.hypot(2.9, 4.6); ends.forEach((e) => w.rope(hook, o, len, [0, 0, 0], e));
    const cord = ends.map(() => s.solid(new THREE.CylinderGeometry(.045, .045, 1, 12), matt('#34383d'))), pin = s.solid(new THREE.CylinderGeometry(.16, .16, 2.6, 32).rotateX(Math.PI / 2), matt('#34383d')); pin.position.set(0, top, -1.2);
    const rec = w.record(6), time = clock([[0, 0], [6, 6]]), A = new THREE.Vector3(0, top, 0), B = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), D = new THREE.Vector3();
    // A slack cord hangs in a bow in real life. Ours is always drawn straight, so keep it tight
    s.st.update = () => { plate.updateMatrixWorld(); ends.forEach((e, i) => { B.set(...e).applyMatrix4(plate.matrixWorld); D.subVectors(B, A); cord[i].position.copy(A).addScaledVector(D, .5); cord[i].scale.set(1, D.length(), 1); cord[i].quaternion.setFromUnitVectors(up, D.normalize()); }); };
    const d = TALL ? 43 : SQUARE ? 32 : 23; s.st.eye = (t) => { const e = ease(t, 0, 4.5); return { pos: [mix(-4, 1.2, e), 4.4, d], at: [0, TALL ? 3.4 : 4.2, 0], fov: 30, lens: .05, focus: d }; }; s.st.text = (c, t) => line(c, sub, t, 2.4, { y: TALL ? .74 : .92 }); return { ...s, rec, time, seconds: 5.5 };
  },
};
SCENES[window.SCENE]().then((x) => film({ ...x, font })).catch((e) => { console.error(e); setTimeout(() => { throw e; }); });
