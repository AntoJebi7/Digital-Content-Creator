// The clean white set for all scenes: matt ground, one large soft lamp, soft shadows. Uses the picture engine of cinematic-3d.
import * as THREE from 'three';
import { W, H, gl, draw, look, sky, sun, shadows, cl, ease } from '../../cinematic-3d/kit/engine.js';
import { softboxes } from '../../cinematic-3d/kit/air.js';
export { W, H, ease, cl };
export const TALL = H > W * 1.15, SQUARE = !TALL && H > W * .75, ACCENT = window.ACCENT || '#1f55d8', INK = '#17191c';
export const matt = (color, o = {}) => { const m = new THREE.MeshPhysicalMaterial({ color, roughness: .62, envMapIntensity: .3, ...o }); m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.a=0.;'); }; return m; };   // alpha 0: never glows
// size: how far the shadow reaches from `middle`
export function studio({ ground = '#e9ebed', size = 12, middle = [0, 0, 0] } = {}) {
  const scene = new THREE.Scene(), root = new THREE.Group(), camera = new THREE.PerspectiveCamera(30, W / H, .5, 400), g = new THREE.Color(ground); scene.add(root, sun, sun.target, sky, sky.target);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(400, 400).rotateX(-Math.PI / 2), matt(ground, { roughness: .9 })); floor.receiveShadow = true; root.add(floor);
  const m = new THREE.Vector3(...middle); for (const l of [sun, sky]) shadows(l, size, 2048, m, 40); sun.color.setRGB(1, .975, .94); sun.intensity = 2; sky.intensity = 1.55;
  scene.background = g.clone().multiplyScalar(1.16); scene.fog = new THREE.Fog(scene.background, 30, 90);
  softboxes(gl, scene, [[-5, 6.5, 5, 6, 4.2, 6], [7, 3, 2, 1.4, 6, 3]], .7, [.4, .41, .42]);
  look.vig.value = .1; look.bl.value = 0; look.con.value = .12; look.ex.value = 1; look.sat.value = 1.05;
  const st = { scene, camera, sunDir: [-.55, .9, .5], sunSoft: .09, skyTint: () => [.96, .98, 1], n: 32, update() {}, text() {} };
  const solid = (geometry, material) => { const o = new THREE.Mesh(geometry, material); o.castShadow = o.receiveShadow = true; root.add(o); return o; };
  return { scene, root, camera, floor, st, solid };
}
// A line of words in the lower or upper part, inside the safe area, at a size that fits the picture
export function line(ctx, text, t, from, { y = TALL ? .74 : .88, size = TALL ? 76 : 64, color = INK, to = 1e9 } = {}) {
  const S = W / (window.SIZE || [1920, 1080])[0], w = W / S, h = H / S, a = ease(t, from, from + .45) * (1 - ease(t, to, to + .3)); if (a <= 0) return;
  let px = size; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic'; do { ctx.font = `800 ${px}px Letters`; } while (ctx.measureText(text).width > w * .84 && (px -= 2) > 20);
  ctx.globalAlpha = a; ctx.fillStyle = color; ctx.fillText(text, w / 2, h * y + (1 - a) * 14); ctx.globalAlpha = 1; ctx.textAlign = 'left';
}
// Starts the page: seek(t) for the renderer, HITS for the sound
export async function film({ st, rec, time, seconds, font }) {
  const f = new FontFace('Letters', font.buffer.slice(font.byteOffset, font.byteOffset + font.byteLength)); document.fonts.add(await f.load());
  const own = st.update; st.update = (s) => { rec.show(time.at(s)); own(s); };
  const eye = st.eye; st.eye = (t) => { const v = eye(t); st.scene.fog.near = v.focus * 1.35; st.scene.fog.far = v.focus * 4; return v; };   // haze starts behind the subject at any distance
  window.DURATION = seconds; window.CANVAS_SIZE = { w: W, h: H }; window.HITS = time.heard(rec.hits); window.CHECK = { rest: rec.rest, sum: rec.sum, hits: window.HITS.length, last: window.LAST };
  window.seek = (t) => draw(t, st); window.seek(0); window.READY = true;
}
