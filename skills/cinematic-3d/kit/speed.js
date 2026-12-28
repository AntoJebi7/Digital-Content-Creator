// Lighter scenes: fewer draw calls, fewer triangles, less memory. Read references/faster-scenes.md first.
// Every helper returns something new or a list, so the same still can be drawn with and without it.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// Draw call batching. Joins all still meshes that share a material into one mesh each.
// Only for things that never move alone. Meshes with different attributes stay apart.
export function batch(root) {
  root.updateMatrixWorld(true);
  const groups = new Map(), out = new THREE.Group(), back = root.matrixWorld.clone().invert();
  root.traverse((o) => {
    if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || Array.isArray(o.material)) return;
    const key = [o.material.uuid, o.castShadow, o.receiveShadow, !!o.geometry.index, Object.keys(o.geometry.attributes).sort()].join();
    if (!groups.has(key)) groups.set(key, { from: o, list: [] });
    groups.get(key).list.push(o.geometry.clone().applyMatrix4(back.clone().multiply(o.matrixWorld)));
  });
  for (const { from, list } of groups.values()) {
    const m = new THREE.Mesh(mergeGeometries(list), from.material);
    m.castShadow = from.castShadow; m.receiveShadow = from.receiveShadow; list.forEach((g) => g.dispose()); out.add(m);
  }
  return out;
}

// Frustum culling for copies. An InstancedMesh is drawn whole or not at all, so split it into squares on the ground.
export function cells(inst, size) {
  const map = new Map(), m = new THREE.Matrix4(), out = new THREE.Group();
  for (let i = 0; i < inst.count; i++) {
    inst.getMatrixAt(i, m); const k = Math.floor(m.elements[12] / size) + ',' + Math.floor(m.elements[14] / size);
    if (!map.has(k)) map.set(k, []); map.get(k).push(m.clone());
  }
  for (const list of map.values()) {
    const o = new THREE.InstancedMesh(inst.geometry, inst.material, list.length); list.forEach((x, i) => o.setMatrixAt(i, x));
    o.castShadow = inst.castShadow; o.receiveShadow = inst.receiveShadow; o.computeBoundingSphere(); out.add(o);
  }
  return out;
}

// Occlusion culling for a planned camera. Paints every mesh in its own flat colour at the given times and
// returns the meshes that never show a pixel. eye(t) -> { pos, at, fov }, the same as in engine.js.
export function unseen(gl, scene, camera, eye, times, w = 960, h = 540) {
  const list = [], old = [], hidden = [], rt = new THREE.WebGLRenderTarget(w, h), px = new Uint8Array(w * h * 4), seen = new Set();
  const bg = scene.background, tone = gl.toneMapping, auto = gl.autoClear, shadow = gl.shadowMap.enabled, col = new THREE.Color(), a = gl.getClearAlpha(); gl.getClearColor(col);
  scene.traverse((o) => {
    if (!o.isMesh) { if (o.isPoints || o.isLine || o.isSprite) hidden.push([o, o.visible]); return; }
    const mats = [].concat(o.material);
    if (mats.some((m) => m.transparent || m.alphaTest || m.transmission)) { hidden.push([o, o.visible]); return; }   // see-through things hide nothing
    list.push(o); old.push(o.material); const n = list.length;
    const c = new THREE.Color().setRGB((n & 255) / 255, (n >> 8 & 255) / 255, (n >> 16 & 255) / 255, THREE.LinearSRGBColorSpace);
    o.material = new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide, fog: false, toneMapped: false });
  });
  hidden.forEach(([o]) => (o.visible = false));
  scene.background = null; gl.toneMapping = THREE.NoToneMapping; gl.autoClear = true; gl.shadowMap.enabled = false; gl.setClearColor(0, 0); gl.setRenderTarget(rt);
  camera.clearViewOffset();                                       // engine.js leaves its last lens offset on the camera
  for (const t of times) {
    const v = eye(t); camera.fov = v.fov; camera.position.set(...v.pos); camera.lookAt(...v.at); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    gl.render(scene, camera); gl.readRenderTargetPixels(rt, 0, 0, w, h, px);
    for (let i = 0; i < px.length; i += 4) seen.add(px[i] | px[i + 1] << 8 | px[i + 2] << 16);
  }
  gl.setRenderTarget(null); gl.setClearColor(col, a); gl.toneMapping = tone; gl.autoClear = auto; gl.shadowMap.enabled = shadow; scene.background = bg; rt.dispose();
  hidden.forEach(([o, v]) => (o.visible = v)); list.forEach((o, i) => { o.material.dispose(); o.material = old[i]; });
  return list.filter((o, i) => !seen.has(i + 1));
}

// Level of detail. Height in pixels of a thing of `size` metres at `dist` metres, and the level that fits.
// levels: [[minPixels, geometry], ...] from fine to rough. For a film use the NEAREST distance of the whole shot.
export const pixels = (size, dist, fov, H) => size / (2 * dist * Math.tan(fov * Math.PI / 360)) * H;
export const level = (levels, px) => (levels.find(([min]) => px >= min) || levels[levels.length - 1])[1];

// Billboard imposters. Photographs an object from `views` sides into one picture and draws a flat card at each spot.
// spots: [x, y, z, scale, turn]. The light is baked in, so `turns` versions are photographed under the same light:
// turning a finished card would turn its light too. The object stands on 0, 0, 0. Cards cast no shadow.
export function imposters(gl, object, lights, spots, { views = 16, turns = 4, res = 256 } = {}) {
  const box = new THREE.Box3().setFromObject(object), c = new THREE.Vector3(0, (box.min.y + box.max.y) / 2, 0), wide = Math.hypot(Math.max(-box.min.x, box.max.x), Math.max(-box.min.z, box.max.z)), half = Math.max(wide, (box.max.y - box.min.y) / 2) * 1.04, was = object.rotation.y;
  const rt = new THREE.WebGLRenderTarget(res * views, res * turns, { type: THREE.HalfFloatType, samples: 4, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  const sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-half, half, half, -half, .01, half * 8), home = object.parent, auto = gl.autoClear, col = new THREE.Color(), a = gl.getClearAlpha(); gl.getClearColor(col);
  sc.add(object, ...lights); gl.setRenderTarget(rt); gl.setClearColor(0, 0); gl.clear(); gl.autoClear = false;
  for (let j = 0; j < turns; j++) for (let i = 0; i < views; i++) {
    object.rotation.y = was + j / turns * Math.PI * 2; const r = i / views * Math.PI * 2; cam.position.set(Math.sin(r) * half * 4, c.y, Math.cos(r) * half * 4); cam.lookAt(c);
    rt.viewport.set(i * res, j * res, res, res); rt.scissor.set(i * res, j * res, res, res); rt.scissorTest = true; gl.setRenderTarget(rt); gl.render(sc, cam);
  }
  object.rotation.y = was; rt.scissorTest = false; rt.viewport.set(0, 0, res * views, res * turns); gl.setRenderTarget(null); gl.autoClear = auto; gl.setClearColor(col, a);
  if (home) home.add(object); else sc.remove(object);
  const mat = new THREE.ShaderMaterial({
    uniforms: { map: { value: rt.texture }, n: { value: views }, m: { value: turns } }, side: THREE.DoubleSide,
    vertexShader: `uniform float n,m;varying vec2 u;void main(){vec3 p=instanceMatrix[3].xyz;float s=length(instanceMatrix[1].xyz);
vec2 d=normalize((inverse(modelMatrix)*vec4(cameraPosition,1.)).xz-p.xz);float turn=atan(-instanceMatrix[0].z,instanceMatrix[0].x);
float k=mod(floor(atan(d.x,d.y)/6.2831853*n+.5),n),j=mod(floor(turn/6.2831853*m+.5),m);u=(clamp(uv,.004,.996)+vec2(k,j))/vec2(n,m);
vec3 q=p+(vec3(d.y,0.,-d.x)*position.x+vec3(0.,position.y,0.))*s;gl_Position=projectionMatrix*modelViewMatrix*vec4(q,1.);}`,
    fragmentShader: `uniform sampler2D map;varying vec2 u;void main(){vec4 c=texture2D(map,u);if(c.a<.5)discard;gl_FragColor=vec4(c.rgb/c.a,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`,
  });
  const g = new THREE.PlaneGeometry(half * 2, half * 2).translate(0, c.y, 0), out = new THREE.InstancedMesh(g, mat, spots.length), o = new THREE.Object3D();
  spots.forEach(([x, y, z, k = 1, turn = 0], i) => { o.position.set(x, y, z); o.rotation.y = turn; o.scale.setScalar(k); o.updateMatrix(); out.setMatrixAt(i, o.matrix); });
  out.computeBoundingSphere(); return out;
}

// Object pooling. Makes n things once. show(count, place) places the first ones and hides the rest, from the time alone.
export function pool(n, make) {
  const all = Array.from({ length: n }, (_, i) => make(i)), root = new THREE.Group(); root.add(...all);
  return { root, all, show(count, place) { if (count > n) throw new Error(`pool too small: ${count} of ${n}`); all.forEach((o, i) => { o.visible = i < count; if (o.visible) place(o, i); }); } };
}

// Mesh quantization. Points as 16 bit, normals as 8 bit. Returns a new geometry and the matrix that restores its size.
export function quantize(geo) {
  const g = geo.clone(), p = g.attributes.position, n = g.attributes.normal; g.computeBoundingBox();
  const c = g.boundingBox.getCenter(new THREE.Vector3()), s = g.boundingBox.getSize(new THREE.Vector3()), k = Math.max(s.x, s.y, s.z) / 2 || 1, a = new Int16Array(p.count * 4);
  for (let i = 0; i < p.count; i++) { a[i * 4] = Math.round((p.getX(i) - c.x) / k * 32767); a[i * 4 + 1] = Math.round((p.getY(i) - c.y) / k * 32767); a[i * 4 + 2] = Math.round((p.getZ(i) - c.z) / k * 32767); }
  g.setAttribute('position', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(a, 4), 3, 0, true));
  if (n) { const b = new Int8Array(n.count * 4); for (let i = 0; i < n.count; i++) { b[i * 4] = Math.round(n.getX(i) * 127); b[i * 4 + 1] = Math.round(n.getY(i) * 127); b[i * 4 + 2] = Math.round(n.getZ(i) * 127); } g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(b, 4), 3, 0, true)); }
  g.computeBoundingBox(); g.computeBoundingSphere();
  return { geometry: g, matrix: new THREE.Matrix4().makeScale(k, k, k).setPosition(c) };
}
export const bytes = (g) => { let n = g.index ? g.index.array.byteLength : 0; for (const k in g.attributes) n += (g.attributes[k].data || g.attributes[k]).array.byteLength; return n; };

// Trim sheet. Moves the texture coordinates of a part to one strip of a shared picture. u may repeat, v stays in the strip.
// Strip 0 is at the bottom. `edge` keeps a little away from the neighbours, because small mip levels mix them.
export function trim(geo, strip, strips, repeat = 1, edge = .06) {
  const g = geo.clone(), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * repeat, (strip + edge + uv.getY(i) * (1 - 2 * edge)) / strips); return g;
}
