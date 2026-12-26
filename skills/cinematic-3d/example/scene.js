// Two small scenes that use the whole kit. window.LOOK picks one: 'night' (wet floor, work lamp, steam, haze) or 'studio' (softbox).
import * as THREE from 'three';
import { W, H, gl, draw, look, sky, sun, shadows, rnd, mix, ease, seg } from '../kit/engine.js';
import { SWAY, puffs, skyEnv, softboxes, foliage, scatter } from '../kit/air.js';
import { surf, env, wind, wetU, ripples, wet } from '../kit/surface.js';
const C = (h) => new THREE.Color(h), V = THREE.Vector3, scene = new THREE.Scene(), root = new THREE.Group(), camera = new THREE.PerspectiveCamera(30, W / H, .1, 2600); scene.add(root, sun, sun.target, sky, sky.target);
const st = { scene, camera, update() {}, skyTint: () => [1, 1, 1], n: 64, text() {} };
const cup = (mat, liquid) => { const c = new THREE.Mesh(new THREE.LatheGeometry([[0, 0], [.03, 0], [.033, .004], [.041, .096], [.04, .1], [.037, .097], [.036, .084]].map((q) => new THREE.Vector2(...q)), 64), mat), l = new THREE.Mesh(new THREE.CircleGeometry(.0365, 40), liquid); l.rotation.x = -Math.PI / 2; l.position.y = .086; c.castShadow = c.receiveShadow = true; c.add(l); root.add(c); return c; };
const tea = new THREE.MeshPhysicalMaterial({ color: C('#7a4a26'), roughness: .1 });
const words = (a, col) => (g, t) => { g.font = '500 64px system-ui, sans-serif'; g.fillStyle = col; g.globalAlpha = seg(t, .4, 1.1); g.fillText(a, 1080, 860); g.globalAlpha = 1; };
const LOOKS = {
  night() {
    const con = surf({ color: C('#5d5a56'), roughness: .9 }, { amp: .3, f: 1.6, bump: .2, bf: 34, uni: wetU, map: ripples(.36, .52), out: wet(1.3) }), dry = surf({ color: C('#6b6761'), roughness: .9 }, { amp: .4, f: 5, bump: .2, bf: 60 });
    const f = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), con); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; root.add(f); cup(surf({ color: C('#a7abb0'), roughness: .3, metalness: .8 }, { amp: .06, f: 60, bump: .01, bf: 300, rv: .5 }), tea);
    root.add(scatter(260, [-1, 1.2, -1.4, .5], (x, z) => Math.hypot(x, z) > .09, dry, rnd(5), .009), foliage([[.42, 0, -.42, .05, 50, .16], [-.5, 0, -.7, .06, 60, .2]], surf({ color: C('#5d6b2c'), roughness: .6, side: THREE.DoubleSide }, { amp: .5, f: 24, bump: .02, vert: SWAY }), rnd(8)));
    const lampAt = [-.3, .37, -.72], g = new THREE.Mesh(new THREE.PlaneGeometry(.14, .09), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })); g.material.color.setRGB(14, 9, 5); g.position.set(...lampAt); g.lookAt(0, .1, 0); root.add(g); const pole = new THREE.Mesh(new THREE.CylinderGeometry(.005, .005, .36, 16), dry); pole.position.set(-.303, .18, -.727); pole.castShadow = true; root.add(pole);
    for (const l of [sun, sky]) shadows(l, 1.6, 2048, new V(0, 0, 0), 12); st.sunDir = lampAt; st.sunSoft = .04; sun.color.setRGB(1, .62, .3); sun.intensity = 4.4; sky.intensity = .4; st.skyTint = () => [.35, .55, 1]; scene.background = new THREE.Color(.02, .025, .04);
    env.soft = '.2'; skyEnv(gl, scene, root, 1.4, [.02, .015, .01]); st.air = { d: .02, y0: 0, fall: .5, g: .45, fog: [.03, .04, .066], sun: [.5, .29, .12], far: 0, reach: 6, steam: [0, .088, 0, 6], steamCol: [.8, .55, .35] };
    st.mist = new THREE.Scene(); const r = rnd(3); st.mist.add(puffs(Array.from({ length: 22 }, () => [r() * 3 - 1.5, .05 + r() * .15, -1.8 + r() * 1.2, .5 + r() * .5, r()]), { col: [.2, .17, .15], alpha: .14, soft: .25, near: .8, drift: [.05, .005, .01] }));
    st.wet = { root, hide: [f], u: wetU.js }; st.update = (t) => { wetU.ft.value = wind.value = t; }; st.eye = (t) => { const k = ease(t, -1, 5); return { pos: [mix(.42, .3, k), mix(.3, .25, k), mix(1.15, .98, k)], at: [.16, .12, 0], fov: 30, lens: .006, focus: mix(1.2, 1.02, k) }; }; st.text = words('Light first.', '#fff'); look.bl.value = .08; look.con.value = .25; look.lift.value.set(0, .004, .014);
  },
  studio() {
    const g = surf({ color: C('#e4e6e8'), roughness: .75 }, { amp: .01, f: 1, bump: 0 }), f = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), g); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; root.add(f); cup(surf({ color: C('#d8430f'), roughness: .28, clearcoat: .6, clearcoatRoughness: .15 }, { amp: .04, f: 20, bump: .008, bf: 200, rv: .3 }), tea);
    for (const l of [sun, sky]) shadows(l, .5, 2048, new V(0, 0, 0), 6); st.sunDir = [-.5, .8, .5]; st.sunSoft = .1; st.softbox = [.5, .35]; sun.intensity = 1.9; sky.intensity = 1.5; scene.background = new THREE.Color(.8, .82, .84); scene.fog = new THREE.Fog(new THREE.Color(.8, .82, .84), 1.4, 5);
    env.soft = '.35'; softboxes(gl, scene, [[-5, 6.5, 5, 6, 4.2, 9], [7, 3, 2, 1.4, 6, 4.5], [-3, 3.5, -7, 7, 1.2, 5]], .8, [.32, .33, .34]); st.eye = (t) => { const a = mix(.6, .2, ease(t, -1, 5)); return { pos: [Math.sin(a) * .75 + .08, .24, Math.cos(a) * .75], at: [.08, .045, 0], fov: 27, lens: .004, focus: .74 }; }; st.text = words('Softbox.', '#15171a'); look.vig.value = .12; look.bl.value = .02; look.con.value = .15; look.ex.value = .95;
  },
};
window.DURATION = 4; window.CANVAS_SIZE = { w: W, h: H }; LOOKS[window.LOOK](); window.seek = (t) => draw(t, st); window.seek(0); window.READY = true;
