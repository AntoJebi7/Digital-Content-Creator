// Real physics for films. The whole movement is calculated once, stored and then played like a recording.
// So any frame can be drawn alone, a stopped render goes on and the film can run slower or backwards.
import RAPIER from '@dimforge/rapier3d-compat';
import * as THREE from 'three';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import letters from './letters.ttf';

export function rnd(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
// What things are made of: bounce, friction, weight for its size (water is 1) and the sound it gets
export const STUFF = {
  card: { bounce: .08, friction: .6, density: .3 }, wood: { bounce: .15, friction: .5, density: .6 }, plastic: { bounce: .3, friction: .4, density: 1 },
  stone: { bounce: .05, friction: .8, density: 2.5 }, metal: { bounce: .2, friction: .3, density: 7.8 }, rubber: { bounce: .75, friction: .9, density: 1.1 },
};
const quat = (r) => { const q = r?.isQuaternion ? r : new THREE.Quaternion().setFromEuler(new THREE.Euler(...(r || [0, 0, 0]))); return { x: q.x, y: q.y, z: q.z, w: q.w }; };
const xyz = (a) => ({ x: a[0], y: a[1], z: a[2] });

// unit: how many metres one unit is. 0.1 suits things on a table. It sets the gravity, so small things fall as fast as they really do.
export async function world({ unit = .1, rate = 240 } = {}) {
  await RAPIER.init();
  const w = new RAPIER.World({ x: 0, y: -9.81 / unit, z: 0 }), list = [], byCollider = new Map(); w.timestep = 1 / rate; w.lengthUnit = .1 / unit;

  // shapes: { box: [w, h, d] }, { ball: r }, { can: [r, h] }, { hulls: [Float32Array, ...] } (parts of a hollow or bent thing)
  // still: never moves. from: second it is let go. push, spin: speed at that moment. drag: air
  function add({ mesh = null, box, ball, can, hulls, at = [0, 0, 0], turn, stuff = 'wood', still = false, from = 0, push, spin, drag = .02, spinDrag = .05 }) {
    const m = STUFF[stuff]; if (!m) throw new Error(`stuff must be one of ${Object.keys(STUFF)}`);
    const d = (still ? RAPIER.RigidBodyDesc.fixed() : RAPIER.RigidBodyDesc.dynamic()).setTranslation(...at).setRotation(quat(turn)).setCcdEnabled(!still).setLinearDamping(drag).setAngularDamping(spinDrag);
    if (from > 0) d.setEnabled(false);
    const body = w.createRigidBody(d), C = RAPIER.ColliderDesc;
    const shapes = box ? [C.cuboid(box[0] / 2, box[1] / 2, box[2] / 2)] : ball ? [C.ball(ball)] : can ? [C.cylinder(can[1] / 2, can[0])] : hulls.map((p) => C.convexHull(p));
    const o = { body, mesh, stuff, from, push, spin, still, on: from <= 0, speed: [0, 0, 0], reach: box ? Math.max(...box) / 2 : ball || (can ? Math.max(can[0], can[1] / 2) : Math.max(...hulls.flatMap((h) => Array.from(h, Math.abs)))), quick: 0, heard: -1 };
    for (const s of shapes) { if (!s) throw new Error('a part is too flat for a hull'); s.setRestitution(m.bounce).setFriction(m.friction).setDensity(m.density).setActiveEvents(RAPIER.ActiveEvents.COLLISION_EVENTS); byCollider.set(w.createCollider(s, body).handle, o); }
    if (o.on) kick(o); list.push(o); if (mesh) { mesh.position.set(...at); mesh.quaternion.copy(quat(turn)); } return o;
  }
  const kick = (o) => { if (o.push) o.body.setLinvel(xyz(o.push), true); if (o.spin) o.body.setAngvel(xyz(o.spin), true); };
  // a, b: places on each thing, counted from its middle
  const rope = (A, B, length, a = [0, 0, 0], b = [0, 0, 0]) => w.createImpulseJoint(RAPIER.JointData.rope(length, xyz(a), xyz(b)), A.body, B.body, true);
  const hinge = (A, B, axis, a = [0, 0, 0], b = [0, 0, 0]) => w.createImpulseJoint(RAPIER.JointData.revolute(xyz(a), xyz(b), xyz(axis)), A.body, B.body, true);
  const ballJoint = (A, B, a = [0, 0, 0], b = [0, 0, 0]) => w.createImpulseJoint(RAPIER.JointData.spherical(xyz(a), xyz(b)), A.body, B.body, true);

  // each(t, list) runs before every step, for wind, magnets or a push at a chosen moment
  function record(seconds, each) {
    const steps = Math.ceil(seconds * rate), move = list.filter((o) => !o.still), q = new RAPIER.EventQueue(true), hits = [], old = new THREE.Vector3(), now = new THREE.Vector3();
    move.forEach((o) => (o.track = new Float32Array((steps + 1) * 7)));
    const save = (n) => move.forEach((o) => { const p = o.body.translation(), r = o.body.rotation(), k = n * 7, T = o.track; T[k] = p.x; T[k + 1] = p.y; T[k + 2] = p.z; T[k + 3] = r.x; T[k + 4] = r.y; T[k + 5] = r.z; T[k + 6] = r.w; });
    save(0);
    for (let n = 1; n <= steps; n++) {
      const t = (n - 1) / rate; for (const o of move) if (!o.on && t >= o.from) { o.on = true; o.body.setEnabled(true); kick(o); }
      if (each) each(t, list); for (const o of move) { const v = o.body.linvel(); o.speed = [v.x, v.y, v.z]; }
      w.step(q); save(n);
      // A thing that tips over touches the ground all the time, so its slap gives no new contact. It shows as a sudden stop
      for (const o of move) { const v = o.body.linvel(), a = o.body.angvel(), now = (Math.hypot(v.x, v.y, v.z) + Math.hypot(a.x, a.y, a.z) * o.reach) * unit, lost = o.quick - now; o.quick = now; if (lost > .3 && n / rate - o.heard > .06) { o.heard = n / rate; hits.push({ t: n / rate, speed: +lost.toFixed(3), mass: +(o.body.mass() * unit ** 3 * 1000).toFixed(4), x: +o.body.translation().x.toFixed(2), stuff: o.stuff }); } }
      q.drainCollisionEvents((h1, h2, started) => {
        const A = byCollider.get(h1), B = byCollider.get(h2); if (!started || !A || !B || A === B) return;
        const force = old.set(...A.speed).distanceTo(now.set(...B.speed)) * unit, mass = Math.min(A.still ? 1e9 : A.body.mass(), B.still ? 1e9 : B.body.mass()), p = (A.still ? B : A).body.translation();
        if (force > .05) hits.push({ t: n / rate, speed: +force.toFixed(3), mass: +(mass * unit ** 3 * 1000).toFixed(4), x: +p.x.toFixed(2), stuff: (A.still ? B : A).stuff });
      });
    }
    // Still moving at the end? Then the film would stop in the middle of a movement
    const rest = Math.max(0, ...move.filter((o) => o.on).map((o) => { const v = o.body.linvel(); return Math.hypot(v.x, v.y, v.z) * unit; }));
    // One number for the whole recording. Two runs must print the same one
    let sum = 2166136261; for (const o of move) for (const b of new Uint8Array(o.track.buffer)) sum = Math.imul(sum ^ b, 16777619);
    const a = new THREE.Quaternion(), b = new THREE.Quaternion(), out = {
      seconds, hits, rest: +rest.toFixed(4), sum: (sum >>> 0).toString(16), list,
      // Where everything is at second t. Between two steps it is blended, so slow motion stays smooth
      show(t) {
        const x = Math.max(0, Math.min(steps, t * rate)), n = Math.min(steps - 1, Math.floor(x)), k = x - n;
        for (const { mesh, track: T } of move) { if (!mesh) continue; const i = n * 7, j = i + 7; mesh.position.set(T[i] + (T[j] - T[i]) * k, T[i + 1] + (T[j + 1] - T[i + 1]) * k, T[i + 2] + (T[j + 2] - T[i + 2]) * k); mesh.quaternion.slerpQuaternions(a.set(T[i + 3], T[i + 4], T[i + 5], T[i + 6]), b.set(T[j + 3], T[j + 4], T[j + 5], T[j + 6]), k); }
      },
      end: (o) => Array.from(o.track.slice(steps * 7, steps * 7 + 3), (v) => +v.toFixed(2)),   // where a thing comes to rest
      height: (o, t) => o.track[Math.max(0, Math.min(steps, Math.round(t * rate))) * 7 + 1],
    };
    w.free(); return out;
  }
  return { add, rope, hinge, ballJoint, record, raw: w };
}

// Film time to physics time. keys: [[film second, physics second], ...]. Falling numbers play backwards, flat steps mean slow motion.
export function clock(keys) {
  const at = (t) => { let i = 0; while (i < keys.length - 2 && t > keys[i + 1][0]) i++; const [a, x] = keys[i], [b, y] = keys[i + 1]; return x + (y - x) * Math.max(0, Math.min(1, (t - a) / (b - a))); };
  // when a hit is heard in the film. A hit can happen twice when the film goes back
  const heard = (hits) => { const out = []; for (const h of hits) for (let i = 0; i < keys.length - 1; i++) { const [a, x] = keys[i], [b, y] = keys[i + 1]; if (x === y || h.t < Math.min(x, y) || h.t >= Math.max(x, y)) continue; out.push({ ...h, t: +(a + (h.t - x) / (y - x) * (b - a)).toFixed(4), back: y < x }); } return out.sort((p, q) => p.t - q.t); };
  return { at, heard };
}

// A word as solid letters. Each letter is a mesh in its own middle plus the parts its physics needs.
// Rounded and hollow letters are cut into wedges along the outline, so an O keeps its hole and a U its gap.
export function word(text, size, depth, font = letters) {
  const F = new Font(new TTFLoader().parse(font.buffer.slice(font.byteOffset, font.byteOffset + font.byteLength))), k = size / F.data.resolution, out = []; let x = 0;
  for (const ch of text) {
    const glyph = F.data.glyphs[ch]; if (!glyph) throw new Error(`the font has no "${ch}"`);
    const wide = glyph.ha * k; if (ch.trim()) {
      const shapes = F.generateShapes(ch, size), g = new THREE.ExtrudeGeometry(shapes, { depth, curveSegments: 10, bevelEnabled: true, bevelThickness: size * .008, bevelSize: size * .006, bevelSegments: 2 }); g.computeBoundingBox(); const c = g.boundingBox.getCenter(new THREE.Vector3()); g.translate(-c.x, -c.y, -c.z);
      const hulls = []; for (const s of shapes) { const { shape, holes } = s.extractPoints(6), all = [...shape, ...holes.flat()]; for (const f of THREE.ShapeUtils.triangulateShape(shape, holes)) { const P = f.map((i) => all[i]), area = Math.abs((P[1].x - P[0].x) * (P[2].y - P[0].y) - (P[2].x - P[0].x) * (P[1].y - P[0].y)) / 2; if (area > size * size * 1e-4) hulls.push(new Float32Array(P.flatMap((p) => [p.x - c.x, p.y - c.y, -depth / 2, p.x - c.x, p.y - c.y, depth / 2]))); } }
      out.push({ ch, geometry: g, hulls, x: x + c.x, y: c.y, size: g.boundingBox.getSize(new THREE.Vector3()) });
    } x += wide;
  }
  out.forEach((l) => (l.x -= x / 2)); out.wide = x; return out;
}
