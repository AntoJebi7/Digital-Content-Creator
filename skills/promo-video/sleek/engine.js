// Sleek UI engine. Buttons, cards, pills and lines are smooth shapes in real 3D, so one can become another.
// Every picture is worked out from the time alone. Units are pixels of the frame, y goes down. The guide is ../references/sleek-ui.md.
import * as THREE from 'three';
export const { w: W, h: H } = window.SIZE, DIST = Math.max(W, H) * 1.35;
THREE.ColorManagement.enabled = false;
export const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, seg = (t, a, b) => cl((t - a) / (b - a));
export function spr(t, d = .6, b = 0) { // a spring from 0 to 1. d is how long it feels, b is bounce
  if (t <= 0) return 0; const w = 2 * Math.PI / d, z = 1 - b;
  if (z >= .999) return 1 - Math.exp(-w * t) * (1 + w * t);
  const q = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(q * t) + z * w / q * Math.sin(q * t));
}
export function curve(x1, y1, x2, y2) { return (x) => { x = cl(x); let a = 0, b = 1, m = x; for (let i = 0; i < 24; i++) { m = (a + b) / 2; const v = 3 * m * (1 - m) ** 2 * x1 + 3 * m * m * (1 - m) * x2 + m ** 3; v < x ? a = m : b = m; } return 3 * m * (1 - m) ** 2 * y1 + 3 * m * m * (1 - m) * y2 + m ** 3; }; }
export const arrive = curve(.2, .3, .1, 1), travel = curve(.6, 0, .15, 1), leave = curve(.6, 0, .8, .6);
export const go = (t, a, b, f = travel) => f(seg(t, a, b));
const HEX = new Map(); export const rgb = (h) => { if (Array.isArray(h)) return h; if (!HEX.has(h)) HEX.set(h, [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255)); return HEX.get(h); };
export const blend = (a, b, k) => { a = rgb(a); b = rgb(b); return a.map((v, i) => mix(v, b[i], cl(k))); };

const canvas = document.getElementById('c'), R = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
R.setPixelRatio(1); R.setSize(W, H, false); R.outputColorSpace = THREE.LinearSRGBColorSpace; R.autoClear = false;
const scene = new THREE.Scene(), cam3 = new THREE.PerspectiveCamera(2 * Math.atan(H / 2 / DIST) * 180 / Math.PI, W / H, 50, DIST * 4); cam3.position.z = DIST;
const world = new THREE.Group(), look = new THREE.Group(), hud = new THREE.Group(); scene.add(world, hud); world.add(look);
const quad = new THREE.PlaneGeometry(1, 1, 40, 1), all = []; let order = 0;
const PRE = `precision highp float; varying vec2 p;`, BLENDING = { transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
const VERT = `varying vec2 p; uniform vec2 size; uniform float pad, bend; void main(){ vec2 s=size+2.*pad; p=position.xy*s; vec3 q=vec3(p,0.); q.z+=bend*(position.x*position.x*4.-.33); gl_Position=projectionMatrix*modelViewMatrix*vec4(q,1.); }`;
const U = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, { value: v }]));
const v2 = () => new THREE.Vector2(), v3 = () => new THREE.Vector3();
const blankTex = new THREE.DataTexture(new Uint8Array([0, 0, 0, 0]), 1, 1); blankTex.needsUpdate = true;

const RECT = PRE + `uniform vec2 size; uniform float pad,rad,alpha,grad,rim,sw,sa,glow,glowR,shade,shadeY,shadeR,edge,edgeU,edgeL,add,mapA,mapBlur,ghost; uniform vec3 c1,c2,sc,gc,ec; uniform sampler2D map;
float sd(vec2 q,vec2 b,float r){ r=min(r,min(b.x,b.y)); vec2 d=abs(q)-b+r; return min(max(d.x,d.y),0.)+length(max(d,0.))-r; }
float per(vec2 q,vec2 b){ vec2 n=q/b; float L=4.*(b.x+b.y),s; if(abs(n.x)*1.>abs(n.y)&&true){ s=n.x>0.?2.*b.x+(1.-n.y)*b.y:4.*b.x+2.*b.y+(1.+n.y)*b.y; } else { s=n.y>0.?(1.+n.x)*b.x:2.*b.x+2.*b.y+(1.-n.x)*b.x; } return s/L; }
void over(inout vec4 o,vec3 c,float a){ o=vec4(c*a+o.rgb*(1.-a),a+o.a*(1.-a)); }
void main(){ vec2 b=size*.5; float d=sd(p,b,rad), w=max(fwidth(d),.0001)*.75; vec4 o=vec4(0.);
 if(shade>0.){ float s=sd(p+vec2(0.,shadeY),b-shadeR*.25,rad+shadeR*.2); float a=1.-smoothstep(-shadeR,shadeR,s); over(o,vec3(.09,.05,.03),a*a*shade); }
 if(glow>0.){ float a=exp(-max(d,0.)/glowR*2.6)*glow; a*=smoothstep(pad,pad*.6,d); over(o,gc,cl01(a)); }
 float f=1.-smoothstep(-w,w,d); float g=clamp((cos(grad)*p.x/size.x+sin(grad)*p.y/size.y)+.5,0.,1.); vec3 c=mix(c1,c2,g);
 c+=rim*exp(-abs(d+1.6)/1.3)*(.35+.65*clamp(p.y/size.y+.5,0.,1.));
 over(o,c,f*(1.-ghost));
 if(mapA>0.){ vec2 u=p/size+.5; vec4 m=vec4(0.); if(mapBlur>.3){ for(int i=0;i<16;i++){ float a=float(i)*2.4,r=sqrt(float(i)+.5)*.25*mapBlur; m+=texture2D(map,u+vec2(cos(a),sin(a))*r/size); } m/=16.; } else m=texture2D(map,u); float a=m.a*f*mapA; o=vec4(m.rgb*f*mapA+o.rgb*(1.-a),a+o.a*(1.-a)); }
 if(sw>0.){ float a=(1.-smoothstep(sw*.5-w,sw*.5+w,abs(d+sw*.5)))*sa; over(o,sc,a); }
 if(edge>0.){ float k=fract(edgeU-per(p,b)); float t=k<edgeL?pow(1.-k/edgeL,1.6):0.; float fr=1.-k; if(fr<.02) t=max(t,1.-fr/.02); float core=exp(-d*d/7.),halo=exp(-abs(d)/(d<0.?5.:16.))*.5; float a=clamp((core+halo)*t*edge,0.,1.); o.rgb=o.rgb*(1.-a*(1.-add))+mix(ec,vec3(1.,.93,.82),core*.55)*a; o.a=max(o.a,o.a*(1.-a)+a*(1.-add*.4)); }
 gl_FragColor=o*alpha; }`.replace('void over', 'float cl01(float x){return clamp(x,0.,1.);}\nvoid over');
export const N = 48;
const PATH = PRE + `uniform vec2 pt[${N}]; uniform float lw,alpha,glow,glowR,from,to,add; uniform vec3 c1,c2,gc; 
void main(){ float d=1e5,s=0.; float a=from*float(${N - 1}),b=to*float(${N - 1}); for(int i=0;i<${N - 1};i++){ float fi=float(i); if(fi+1.<=a||fi>=b) continue; vec2 A=pt[i],B=pt[i+1],D=B-A; vec2 A2=A+D*clamp(a-fi,0.,1.),B2=A+D*clamp(b-fi,0.,1.); vec2 e=B2-A2,q=p-A2; float h=clamp(dot(q,e)/max(dot(e,e),1e-5),0.,1.); float k=length(q-e*h); if(k<d){d=k;s=(fi+h)/float(${N - 1});} }
 d-=lw*.5; float w=max(fwidth(d),.0001)*.75; w=min(w,2.); float f=1.-smoothstep(-w,w,d); vec3 c=mix(c1,c2,s); c=mix(c,vec3(1.,.86,.74),add*.38*exp(-pow(max(-d,0.)-lw*.5,2.)/max(lw*lw*.12,2.))); float g=clamp(exp(-max(d,0.)/glowR*2.6)*glow,0.,1.)*(1.-f); gl_FragColor=(vec4(c*f,f)+vec4(gc*g,g*(1.-add)))*alpha; }`;
const GLYPH = PRE + `uniform vec2 size; uniform float alpha,blur; uniform vec3 c1; uniform sampler2D map; void main(){ vec2 u=p/size+.5; float a=0.; if(blur>.4){ for(int i=0;i<20;i++){ float t=float(i)*2.4,r=sqrt((float(i)+.5)/20.)*blur; a+=texture2D(map,u+vec2(cos(t),sin(t))*r/size,1.).a; } a/=20.; } else a=texture2D(map,u).a; gl_FragColor=vec4(c1*a,a)*alpha; }`;
const BACK = PRE + `uniform vec2 size; uniform vec3 a,b,g1,g2; uniform vec4 b1,b2; uniform vec3 w; uniform float soft; void main(){ vec2 q=vec2(p.x+size.x*.5,size.y*.5-p.y); float k=w.z<=0.?0.:1.-smoothstep(w.z-soft,w.z+soft,length(q-w.xy)); vec3 c=mix(a,b,k); float e=exp(-dot(q-b1.xy,q-b1.xy)/(b1.z*b1.z)); c=mix(c,g1,e*b1.w); e=exp(-dot(q-b2.xy,q-b2.xy)/(b2.z*b2.z)); c=mix(c,g2,e*b2.w); gl_FragColor=vec4(c,1.); }`;

function mesh(frag, uniforms, parent = look) { const m = new THREE.Mesh(quad, new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: frag, uniforms: U({ size: v2(), pad: 0, bend: 0, ...uniforms }), ...BLENDING })); m.frustumCulled = false; m.renderOrder = ++order; parent.add(m); all.push(m); return m; }
const place = (m, o) => { m.visible = true; const inside = m.parent !== look && m.parent !== hud; m.position.set(inside ? o.x || 0 : (o.x ?? W / 2) - W / 2, inside ? -(o.y || 0) : H / 2 - (o.y ?? H / 2), o.z || 0); m.rotation.set(o.rx || 0, o.ry || 0, -(o.r || 0)); m.scale.set((o.s ?? 1) * (o.sx ?? 1), (o.s ?? 1) * (o.sy ?? 1), o.s ?? 1); };
const col = (u, h) => { const c = rgb(h); u.value.set(c[0], c[1], c[2]); };

// A holder with depth. Children sit around its centre.
export function group(parent = look) { const g = new THREE.Group(); parent.add(g); all.push(g); g.show = (o) => place(g, o); return g; }
// A box with round corners. Everything about it can change: size, corner, colour, edge light, glow, shadow, picture inside.
export function box(parent) { const m = mesh(RECT, { rad: 20, alpha: 1, grad: 0, rim: 0, sw: 0, sa: 1, glow: 0, glowR: 60, shade: 0, shadeY: 30, shadeR: 60, edge: 0, edgeU: 0, edgeL: .3, add: 0, mapA: 0, mapBlur: 0, ghost: 0, c1: v3(), c2: v3(), sc: v3(), gc: v3(), ec: v3(), map: blankTex }, parent), u = m.material.uniforms;
  m.show = (o) => { const a = o.a ?? 1; if (a <= .002 || o.w <= .2 || o.h <= .2) return; place(m, o); u.size.value.set(o.w, o.h); u.rad.value = o.rad ?? 20; u.alpha.value = a; u.bend.value = o.bend || 0; col(u.c1, o.c || '#ffffff'); col(u.c2, o.c2 || o.c || '#ffffff'); u.grad.value = o.grad ?? -1.57;
    u.rim.value = o.rim || 0; u.sw.value = o.sw || 0; u.sa.value = o.sa ?? 1; col(u.sc, o.sc || '#000000'); u.glow.value = o.glow || 0; u.glowR.value = o.glowR || 70; col(u.gc, o.gc || '#2F5BFF'); u.shade.value = o.shade || 0; u.shadeY.value = o.shadeY ?? 34; u.shadeR.value = o.shadeR ?? 70;
    u.edge.value = o.edge || 0; u.edgeU.value = o.edgeU || 0; u.edgeL.value = o.edgeL ?? .3; col(u.ec, o.ec || '#2F5BFF'); u.add.value = o.add || 0; u.map.value = o.map || blankTex; u.mapA.value = o.map ? o.mapA ?? 1 : 0; u.mapBlur.value = o.mapBlur || 0; u.ghost.value = o.ghost || 0;
    u.pad.value = Math.max(4, o.glow ? (o.glowR || 70) * 2.4 : 0, o.shade ? (o.shadeR ?? 70) * 1.3 + (o.shadeY ?? 34) : 0, o.edge ? 90 : 0); m.track = [o.w, o.h]; }; return m; }
// A line through 48 points in the frame. Any shape can become any other.
export function line(parent) { const m = mesh(PATH, { pt: Array.from({ length: N }, v2), lw: 8, alpha: 1, glow: 0, glowR: 40, from: 0, to: 1, add: 0, c1: v3(), c2: v3(), gc: v3() }, parent), u = m.material.uniforms;
  m.show = (pts, o = {}) => { if ((o.a ?? 1) <= .002) return; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const [x, y] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    place(m, { x: cx, y: cy, z: o.z, s: 1 }); u.size.value.set(x1 - x0, y1 - y0); u.lw.value = o.w ?? 8; u.pad.value = (o.w ?? 8) + 4 + (o.glow ? (o.glowR || 40) * 2.2 : 0); pts.forEach(([x, y], i) => u.pt.value[i].set(x - cx, cy - y)); u.alpha.value = o.a ?? 1; u.glow.value = o.glow || 0; u.glowR.value = o.glowR || 40; u.from.value = o.from || 0; u.to.value = o.to ?? 1; u.add.value = o.add || 0; col(u.c1, o.c || '#2F5BFF'); col(u.c2, o.c2 || o.c || '#2F5BFF'); col(u.gc, o.gc || o.c || '#2F5BFF'); m.track = [x1 - x0, y1 - y0]; m.pts = pts; }; return m; }
export const back = mesh(BACK, { a: v3(), b: v3(), g1: v3(), g2: v3(), b1: new THREE.Vector4(), b2: new THREE.Vector4(), w: v3(), soft: 1.2 }, hud); back.renderOrder = -1;
back.show = (o) => { const u = back.material.uniforms; place(back, {}); u.size.value.set(W, H); col(u.a, o.a); col(u.b, o.b || o.a); u.w.value.set(...(o.wipe || [0, 0, 0])); u.soft.value = o.soft || 1.5; const g = (n, k) => { const b = o[n] || [0, 0, 1, 0, '#000000']; u[k].value.set(b[0], b[1], b[2], b[3]); col(u[n], b[4]); }; g('g1', 'b1'); g('g2', 'b2'); };

// Pictures drawn once on a canvas.
export function picture(w, h, draw, k = 2) { const c = document.createElement('canvas'); c.width = Math.ceil(w * k); c.height = Math.ceil(h * k); const g = c.getContext('2d'); g.scale(k, k); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.premultiplyAlpha = true; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8; t.colorSpace = THREE.NoColorSpace; return t; }
const GLY = new Map(), probe = document.createElement('canvas').getContext('2d');
function glyph(ch, font, px) { const key = font + ch; if (GLY.has(key)) return GLY.get(key); const f = font.replace('$', px); probe.font = f; const w = probe.measureText(ch).width, pad = px * .45, bw = w + pad * 2, bh = px * 1.5 + pad * 2; const g = { w, bw, bh, tex: picture(bw, bh, (c) => { c.font = f; c.textBaseline = 'alphabetic'; c.fillStyle = '#fff'; c.fillText(ch, pad, pad + px * 1.1); }, 1) }; GLY.set(key, g); return g; }
// A line of type. Each letter is its own piece, so words can arrive and leave letter by letter.
export const HEAD = '400 $px Head', UI = '500 $px UI', UIB = '600 $px UI', HEADB = '600 $px Head';
export function type(str, { font = HEAD, track = -.018, parent } = {}) { const PX = 200, f = font.replace('$', PX), chars = [...str]; probe.font = f; probe.letterSpacing = '0px'; const xs = chars.map((_, i) => probe.measureText(chars.slice(0, i).join('')).width + i * track * PX), total = probe.measureText(str).width + (chars.length - 1) * track * PX;
  const ms = chars.map((ch) => ch === ' ' ? null : Object.assign(mesh(GLYPH, { alpha: 1, blur: 0, c1: v3(), map: blankTex }, parent), { g: glyph(ch, font, PX) }));
  return { n: chars.length, width: (size) => total * size / PX, at: (i, size) => (i >= chars.length ? total : xs[i]) * size / PX,
    // o: x y size align c, per(i) gives {a, dx, dy, blur, s, r, c, z} for one letter
    show(o, per = () => ({})) { const k = o.size / PX, left = (o.align === 'left' ? 0 : -total * k / 2); ms.forEach((m, i) => { if (!m) return; const q = per(i, chars.length), a = (q.a ?? 1) * (o.a ?? 1); if (a <= .003) return; const g = m.g, u = m.material.uniforms; place(m, { x: (o.x ?? (m.parent === look || m.parent === hud ? W / 2 : 0)) + left + (xs[i] + g.w / 2) * k + (q.dx || 0), y: (o.y || 0) - o.size * .02 + (q.dy || 0), z: (o.z || 0) + (q.z || 0), s: k * (q.s ?? 1), r: q.r, rx: q.rx, ry: q.ry }); u.size.value.set(g.bw, g.bh); u.map.value = g.tex; u.blur.value = (q.blur || 0) / k; u.alpha.value = a; col(u.c1, q.c || o.c || '#141413'); m.track = [g.w * k, o.size]; }); } }; }
// The usual way in and out for words: from blur to sharp, letter after letter. Out goes faster than in.
export const words = (t, a, z = 1e9, { step = .022, d = .5, dy = 46, out = -60, from } = {}) => (i, n) => { const p = spr(t - a - i * step, d, .06), q = leave(seg(t, z + i * .006, z + .2 + i * .006)); return { a: cl(p * 1.6) * (1 - q), dy: (1 - p) * dy + q * out, blur: Math.max((1 - p) * 26, q * 24), c: from && p < .999 ? blend(from[0], from[1], p) : undefined }; };

// Shapes as 48 points at even distances
export function even(pts, closed = false) { if (closed) pts = [...pts, pts[0]]; const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); const T = L.at(-1) || 1, out = []; let j = 1; for (let i = 0; i < N; i++) { const s = T * i / (N - 1); while (j < pts.length - 1 && L[j] < s) j++; const k = (s - L[j - 1]) / (L[j] - L[j - 1] || 1); out.push([mix(pts[j - 1][0], pts[j][0], k), mix(pts[j - 1][1], pts[j][1], k)]); } return out; }
export const straight = (x1, y1, x2, y2) => even([[x1, y1], [x2, y2]]);
export function frame(x, y, w, h, r) { const o = [], A = (cx, cy, a) => { for (let i = 0; i <= 10; i++) { const t = a + i / 10 * Math.PI / 2; o.push([cx + Math.cos(t) * r, cy + Math.sin(t) * r]); } }; const l = x - w / 2, t = y - h / 2; o.push([x, t]); A(l + w - r, t + r, -Math.PI / 2); A(l + w - r, t + h - r, 0); A(l + r, t + h - r, Math.PI / 2); A(l + r, t + r, Math.PI); o.push([l + r, t], [x - 1, t], [x, t]); return o; }
// A frame pressed flat into a line, so a line can open into it. dir 'x' lies down, 'y' stands up.
export const pressed = (f, dir, x, y, len) => { const v = f.map((p) => p[dir === 'x' ? 0 : 1]), a = Math.min(...v), b = Math.max(...v); return f.map((p, i) => { const k = ((v[i] - a) / (b - a) - .5) * len; return dir === 'x' ? [x + k, y] : [x, y + k]; }); };
export const morph = (a, b, k, turn = 0) => a.map(([x, y], i) => { const X = mix(x, b[i][0], k), Y = mix(y, b[i][1], k); if (!turn) return [X, Y]; return [X, Y + Math.sin(k * Math.PI) * turn * Math.sin(i / (N - 1) * Math.PI)]; });

export function camera({ x = W / 2, y = H / 2, z = 1, rx = 0, ry = 0, r = 0 } = {}) { world.rotation.set(rx, ry, -r); world.scale.setScalar(z); look.position.set(-(x - W / 2), -(H / 2 - y), 0); }

// Motion blur: many moments of the open shutter are added up in light, as a camera does. Fast pictures get more of them.
const RT = (type) => new THREE.WebGLRenderTarget(W, H, { type, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), one = RT(THREE.HalfFloatType), sum = RT(THREE.FloatType);
const flat = new THREE.OrthographicCamera(-.5, .5, .5, -.5, 0, 1), FV = `varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy*2.,0.,1.); }`;
const addM = new THREE.ShaderMaterial({ vertexShader: FV, fragmentShader: `varying vec2 v; uniform sampler2D m; uniform float k; void main(){ gl_FragColor=vec4(pow(max(texture2D(m,v).rgb,0.),vec3(2.2))*k,1.); }`, uniforms: U({ m: one.texture, k: 1 }), blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false });
const endM = new THREE.ShaderMaterial({ vertexShader: FV, fragmentShader: `varying vec2 v; uniform sampler2D m; uniform float seed; float h(vec2 q){ return fract(sin(dot(q,vec2(12.9898,78.233))+seed)*43758.5453); } void main(){ vec3 c=pow(max(texture2D(m,v).rgb,0.),vec3(1./2.2)); float dark=1.-smoothstep(.6,.9,c.g); vec3 n=vec3(h(gl_FragCoord.xy),h(gl_FragCoord.xy+17.3),h(gl_FragCoord.xy+41.7))-.5; gl_FragColor=vec4(c+n*mix(1.,5.,dark)/255.,1.); }`, uniforms: U({ m: sum.texture, seed: 0 }), depthTest: false });
const S1 = new THREE.Scene(), S2 = new THREE.Scene(); S1.add(new THREE.Mesh(new THREE.PlaneGeometry(1, 1), addM)); S2.add(new THREE.Mesh(new THREE.PlaneGeometry(1, 1), endM)); for (const s of [S1, S2]) s.children[0].frustumCulled = false;
const V = new THREE.Vector3();
function pose(film, t) { for (const m of all) m.visible = false; camera(); film(t); scene.updateMatrixWorld(); }
function spots() { const o = new Map(); all.forEach((m, i) => { if (!m.visible || !m.track || m === back) return; for (let g = m.parent; g; g = g.parent) if (!g.visible) return; const a = m.pts ? null : m.track, c = a ? [[0, 0], [-a[0] / 2, -a[1] / 2], [a[0] / 2, a[1] / 2]] : [0, 16, 32, 47].map((j) => { const u = m.material.uniforms.pt.value[j]; return [u.x, u.y]; }); o.set(i, c.map(([x, y]) => { V.set(m.isMesh && !m.pts && m.g ? x / m.scale.x : x, m.isMesh && !m.pts && m.g ? y / m.scale.y : y, 0).applyMatrix4(m.matrixWorld).project(cam3); return [V.x * W / 2, V.y * H / 2]; })); }); return o; }
export let used = 1;
export function draw(film, t, { fps = 60, shutter = .5, most = 40 } = {}) { const open = shutter / fps; pose(film, t); const a = spots(), w0 = back.material.uniforms.w.value.z; pose(film, t + open); const b = spots(), w1 = back.material.uniforms.w.value.z; let far = w0 > 0 && w0 < Math.hypot(W, H) ? Math.abs(w1 - w0) : 0; for (const [k, p] of a) { const q = b.get(k); if (q) p.forEach((c, i) => { if (Math.abs(c[0]) < W * .8 && Math.abs(c[1]) < H * .7) far = Math.max(far, Math.hypot(c[0] - q[i][0], c[1] - q[i][1])); }); }
  const n = used = Math.round(cl(far / 2.2, 1, most)); R.setRenderTarget(sum); R.setClearColor(0, 1); R.clear(); addM.uniforms.k.value = 1 / n;
  for (let i = 0; i < n; i++) { pose(film, t + open * (i + .5) / n); R.setRenderTarget(one); R.clear(); R.render(scene, cam3); R.setRenderTarget(sum); R.render(S1, flat); }
  endM.uniforms.seed.value = t % 7; R.setRenderTarget(null); R.render(S2, flat); return n; }

// Start the film: fonts first, then the page is ready for the renderer.
export function start(film, seconds, blur = {}) { window.CANVAS_SIZE = { w: W, h: H }; window.DURATION = seconds; window.seek = (t) => draw(film, Math.min(t, seconds - 1e-4), blur); Promise.all(['400 40px Head', '600 40px Head', '500 40px UI', '600 40px UI'].map((f) => document.fonts.load(f))).then(() => { window.seek(0); window.READY = true; }); }
