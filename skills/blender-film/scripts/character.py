"""Characters that walk ON the ground: rig, weights, retargeting, foot contact, repair and checks.

    blender -b --factory-startup -P character.py -- --test                     made figure and made ground, about a minute
    blender -b --factory-startup -P character.py -- --test --models folder     also with every .glb and .fbx in the folder

In your own scene script:
    sys.path.append('.../blender-film/scripts'); import character as ch
    ch.walk(rig, path=[(0,0),(4,1),(8,0)], ground=[road, terrain], start=1, end=120)      walks the path, feet locked, legs bent to fit
    ch.walk(rig, path, ground, 1, 120, zombie=True)                                       leaning, one leg drags, arms in front
    print(ch.check(rig, ground, 1, 120))                                                  sinking, sliding, floating, knees, jitter
    ch.rig_human(mesh); ch.retarget(from_rig, to_rig, 1, 48); ch.fix_weights(mesh); ch.attach(sword, rig, 'hand_r')
The action it was made from is kept, the result is a new action."""
import bpy, json, math, os, sys, argparse, time
import numpy as np
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree
UP = Vector((0, 0, 1))


# ---------- skeleton ----------
def meshes(rig): return [o for o in bpy.context.scene.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' and m.object == rig for m in o.modifiers)]
def skeleton(rig):
    """Finds legs, arms, hips and head by shape, so names do not matter. Two legs: human. Four: animal."""
    if 'skeleton' in rig: return json.loads(rig['skeleton'])
    B = rig.data.bones; W = rig.matrix_world; at = {b.name: W @ b.head_local for b in B}; z = [p.z for p in at.values()]; lo, hi = min(z), max(z); H = hi - lo; wide = max(max(p[i] for p in at.values()) - min(p[i] for p in at.values()) for i in (0, 1)); assert H > .35 * wide, 'the figure lies down: import it again with other axes (axis_forward, axis_up), or turn it upright'; mid = float(np.median([p.x for p in at.values()])); side = lambda n: 0 if abs(at[n].x - mid) < .015 * H else 1 if at[n].x > mid else -1; legs, arms = [], []
    for b in B:
        if b.children and any(side(c.name) for c in b.children) or not side(b.name): continue
        c = [b]
        while c[-1].parent and side(c[-1].parent.name) == side(b.name): c.append(c[-1].parent)
        n = [x.name for x in reversed(c)]
        if len(n) < 3: continue
        (legs if at[n[-1]].z < lo + .12 * H and at[n[0]].z > lo + .3 * H else arms).append(n)
    def best(L):
        D = {}
        for n in L:
            if n[0] not in D or len(n) > len(D[n[0]]): D[n[0]] = n
        return list(D.values())
    legs = best(legs); arms = [a for a in best(arms) if a[0] not in {l[0] for l in legs}]; assert len(legs) >= 2, 'no legs found: is the figure upright, Z up, in its rest pose?'
    up = lambda n: [n] + (up(B[n].parent.name) if B[n].parent else []); common = [n for n in up(legs[0][0]) if all(n in up(l[0]) for l in legs)]; hips = common[0]; centre = [b.name for b in B if not side(b.name)]; spine = sorted([n for n in centre if hips in up(n) and n != hips and at[n].z > at[hips].z], key=lambda n: len(up(n)))
    k = {'kind': 'human' if len(legs) == 2 else 'animal' if len(legs) == 4 else f'{len(legs)} legs', 'hips': hips, 'spine': spine, 'legs': sorted(legs, key=lambda l: (at[l[0]].x, at[l[0]].y)), 'arms': sorted(arms, key=lambda l: at[l[0]].x), 'height': H}; rig['skeleton'] = json.dumps(k); return k
def loose_feet(rig):
    """Feet that hang on the root and not on the leg, as in many game models: {foot: lower leg}."""
    B = rig.data.bones; W = rig.matrix_world; at = {b.name: W @ b.head_local for b in B}; z = [p.z for p in at.values()]; lo, H = min(z), max(z) - min(z); mid = float(np.median([p.x for p in at.values()])); side = lambda b: b is not None and (0 if abs(at[b.name].x - mid) < .015 * H else 1 if at[b.name].x > mid else -1); out = {}
    legs = [b for b in B if side(b) and b.parent and side(b.parent) == side(b) and lo + .15 * H < at[b.name].z < at[b.parent.name].z - .1 * H and at[b.parent.name].z > lo + .3 * H and not any(at[c.name].z < lo + .12 * H for c in b.children_recursive)]
    for f in B:
        if not side(f) or at[f.name].z > lo + .12 * H or f.parent and side(f.parent): continue
        near = [b for b in legs if side(b) == side(f) and (at[b.name].xy - at[f.name].xy).length < .12 * H]
        if near: out[f.name] = min(near, key=lambda b: (at[b.name] - at[f.name]).length).name
    return out
def join_feet(rig):
    """Hangs loose feet on their legs. The movement stays the same: it is written again as a new action. The old one is kept."""
    J = loose_feet(rig)
    if not J: return J
    a = rig.animation_data and rig.animation_data.action; F = list(range(round(a.frame_range[0]), round(a.frame_range[1]) + 1)) if a else []; P = sample(rig, F); old = bpy.context.view_layer.objects.active; bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for f, l in J.items(): e = rig.data.edit_bones; e[f].use_connect = False; e[f].parent = e[l]
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.context.view_layer.objects.active = old
    if 'skeleton' in rig: del rig['skeleton']
    if a: write(rig, P, F, a.name + ' joined')
    return J
def names(rig):
    """One shared set of names for both skeletons, needed for retargeting."""
    k = skeleton(rig); m = {'hips': k['hips']}
    if k['kind'] != 'human': return m
    sp = k['spine']
    if sp: m['chest'] = sp[len(sp) // 2 - (len(sp) > 3)] if len(sp) > 2 else sp[0]; m['head'] = sp[-1]
    for s, l, a in zip('rl', k['legs'], k['arms'] + [[]] * 2):
        for q, n in zip(('thigh', 'shin', 'foot', 'toe'), l): m[f'{q}_{s}'] = n
        if a: a = a if len(a) == 3 else a[-3:] if len(a) < 3 else a[1:4] if len(a) > 3 else a
        for q, n in zip(('arm', 'forearm', 'hand'), a): m[f'{q}_{s}'] = n
    return m


# ---------- poses as numbers ----------
def rest(rig): return {b.name: b.matrix_local.copy() for b in rig.data.bones}
def order(rig):
    L = []; go = lambda b: (L.append(b), [go(c) for c in b.children]); [go(b) for b in rig.data.bones if not b.parent]; return L
def sample(rig, frames):
    s = bpy.context.scene; out = []
    for f in frames: s.frame_set(int(math.floor(f)), subframe=f % 1); out.append({p.name: p.matrix.copy() for p in rig.pose.bones})
    return out
def mix(a, b, t): return {n: Matrix.LocRotScale(a[n].to_translation().lerp(b[n].to_translation(), t), a[n].to_quaternion().slerp(b[n].to_quaternion(), t), a[n].to_scale().lerp(b[n].to_scale(), t)) for n in a}
def turn(P, rig, name, q, about=None):
    """Turns a bone and everything below it, in the space of the skeleton."""
    c = about or P[name].to_translation(); M = Matrix.Translation(c) @ q.to_matrix().to_4x4() @ Matrix.Translation(-c)
    for b in [rig.data.bones[name]] + list(rig.data.bones[name].children_recursive): P[b.name] = M @ P[b.name]
def write(rig, poses, frames, name, places=None):
    """Poses become a new action. places: world matrix of the figure for each frame."""
    ad = rig.animation_data or rig.animation_data_create(); ad.action = bpy.data.actions.new(name); R = rest(rig); L = order(rig); rig.rotation_mode = 'QUATERNION'; last = {}
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    for i, f in enumerate(frames):
        for b in L:
            P = poses[i]; m = b.convert_local_to_pose(P[b.name], b.matrix_local, parent_matrix=P[b.parent.name], parent_matrix_local=R[b.parent.name], invert=True) if b.parent else b.convert_local_to_pose(P[b.name], b.matrix_local, invert=True)
            p = rig.pose.bones[b.name]; l, q, z = m.decompose(); q = -q if b.name in last and last[b.name].dot(q) < 0 else q; last[b.name] = q; p.location, p.rotation_quaternion, p.scale = l, q, z
            for c in ('location', 'rotation_quaternion', 'scale'): p.keyframe_insert(c, frame=f)
        if places:
            l, q, z = places[i].decompose(); q = -q if '' in last and last[''].dot(q) < 0 else q; last[''] = q; rig.location, rig.rotation_quaternion, rig.scale = l, q, z
            for c in ('location', 'rotation_quaternion'): rig.keyframe_insert(c, frame=f)
    return ad.action


# ---------- ground ----------
class Ground:
    """Height and slope under a point. Give every object that can be stepped on: road, terrain, stairs."""
    def __init__(self, objs):
        V, F = [], []; dg = bpy.context.evaluated_depsgraph_get()
        for o in objs if isinstance(objs, (list, tuple)) else [objs]:
            e = o.evaluated_get(dg); m = e.to_mesh(); k = len(V); V += [o.matrix_world @ v.co for v in m.vertices]; F += [[k + i for i in p.vertices] for p in m.polygons]; e.to_mesh_clear()
        self.t = BVHTree.FromPolygons(V, F); self.top = max(v.z for v in V) + 10
    def at(self, x, y, below=None):
        h = self.t.ray_cast(Vector((x, y, self.top if below is None else below)), -UP)
        return (h[0].z, h[1] if h[1].z > 0 else -h[1]) if h[0] else (None, UP)
    def deep(self, p):
        """How far a point is inside the ground, by the shortest way out: a toe that touches the front of a step is not as deep as the step is high."""
        d = self.z(p[0], p[1], -1e9) - p[2]; return min(d, self.t.find_nearest(Vector(p))[3]) if d > 0 else 0.0
    def z(self, x, y, other=0.0): h = self.at(x, y)[0]; return other if h is None else h
def soles(rig, k, high=.02):
    """The lowest points of each foot, tied to the bone that moves them. From the mesh, or from the joints when there is none."""
    R = rest(rig); W = rig.matrix_world; out = []
    for l in k['legs']:
        own = {b.name for b in [rig.data.bones[l[2]]] + list(rig.data.bones[l[2]].children_recursive)}; P = []
        for o in meshes(rig):
            g = {v.index: v.name for v in o.vertex_groups if v.name in own}
            for v in o.data.vertices:
                w = max(((e.weight, g[e.group]) for e in v.groups if e.group in g), default=(0, ''))
                if w[0] > .5: P.append((o.matrix_world @ v.co, w[1]))
        if P: lo = min(p.z for p, _ in P); P = [q for q in P if q[0].z < lo + high * k['height']]
        else: P = [(W @ R[n].to_translation(), n) for n in l[2:]]
        if len(P) > 40: P = P[::len(P) // 40 + 1]
        out.append([(R[n].inverted() @ (W.inverted() @ p), n) for p, n in P])
    return out


# ---------- walking ----------
def free(rig):
    if rig.parent: w = rig.matrix_world.copy(); rig.parent = None; rig.matrix_world = w; bpy.context.view_layer.update()
def clip(rig, a, b, k, S):
    """Reads a walk: takes its own travel out, finds which way it faces and how fast the feet say it goes."""
    n = int(round(b - a)); P = sample(rig, [a + i for i in range(n + 1)]); W = rig.matrix_world.to_3x3().to_4x4(); hip = [W @ p[k['hips']].to_translation() for p in P]; drift = (hip[-1] - hip[0]) / n; drift.z = 0; own = drift.length * n > .25 * k['height']
    if own:
        for i, p in enumerate(P): M = Matrix.Translation(W.inverted() @ (-drift * i)); P[i] = {q: M @ m for q, m in p.items()}
    pts = [np.array([[tuple(W @ (P[i][m] @ c)) for c, m in s] for i in range(n + 1)]) for s in S]; low = [q[:, :, 2].min(1) for q in pts]; floor = min(np.percentile(q, 8) for q in low); leg = legs_long(rig, k); V = []
    for q, h in zip(pts, low):
        f0 = np.percentile(h, 8); t = (q[1:, :, 2] + q[:-1, :, 2]).argmin(1); i = np.arange(n); d = (q[1:] - q[:-1])[i, t, :2]; V += list(d[(h[1:] < f0 + .03 * leg) & (h[:-1] < f0 + .03 * leg)])
    v = np.median(np.array(V), axis=0) if V else np.zeros(2); speed = float(np.hypot(*v)); face = math.atan2(-v[1], -v[0]) if speed > .002 * leg else math.atan2(drift.y, drift.x) if own else -math.pi / 2
    stance, level = None, None
    if k['kind'] == 'human' and n > 7:                                           # some hand made walks dip the swinging toe below the standing foot: then the foot that travels back is the one that stands
        e = np.array(tuple(facing(rig, k)))[:2]; G = [q.mean(1)[:, :2] @ e for q in pts]; B = [np.convolve(np.pad(np.diff(g), 1, 'wrap'), [.25, .5, .25], 'valid') for g in G]; T = []
        for v_ in B:
            on = v_ < .35 * np.percentile(v_, 10); w_ = np.concatenate([on, on]); r_ = max(runs(w_), key=lambda x: x[1] - x[0], default=(0, 0)); t_ = np.zeros(n, bool); t_[[i % n for i in range(r_[0], min(r_[1], r_[0] + n - 1) + 1)]] = True; T.append(t_)
        for _ in range(n):                                                       # one foot always stands: runs grow until they meet
            gap = ~(T[0] | T[1])
            if not gap.any(): break
            T = [t_ | (gap & (np.roll(t_, 1) | np.roll(t_, -1))) for t_ in T]
        flat = [float(np.median(h[:-1][t_])) for h, t_ in zip(low, T)]; seen_ = [float((h[:-1][t_] < f0_ + .07 * leg).mean()) for h, t_, f0_ in zip(low, T, [np.percentile(h, 5) for h in low])]
        if min(seen_) < .5 and all(.25 < t_.mean() < .85 for t_ in T): stance, level = T, flat; speed = float(-np.median(np.concatenate([v_[t_] for v_, t_ in zip(B, T)]))); face = math.atan2(e[1], e[0]); floor = min(flat)
    return {'poses': P[:-1], 'n': n, 'speed': speed, 'face': face, 'floor': floor, 'leg': leg, 'travel': own, 'stance': stance, 'level': level}
def balls(P, s): Q = [P[m] @ c for c, m in s]; return sum(Q, Vector()) / len(Q)
def legs_long(rig, k): W = rig.matrix_world; R = rest(rig); l = [W @ R[n].to_translation() for n in k['legs'][0][:3]]; return (l[1] - l[0]).length + (l[2] - l[1]).length
def bend(P, rig, leg, goal, reach=.995, pole=None):
    """Two bone IK by calculation. The knee keeps its own side. pole: where a knee must point. Without it a straight leg can fold backwards for one picture. goal: place of the ankle in the space of the skeleton."""
    h, k, a = (P[n].to_translation() for n in leg[:3]); l1, l2 = (k - h).length, (a - k).length; d = goal - h; D = max(abs(l1 - l2) * 1.02, min(d.length, (l1 + l2) * reach)); u = d.normalized(); side = (k - h) - u * (k - h).dot(u); foot = P[leg[2]].to_3x3()
    if side.length < 1e-3 * l1: side = (k - h) - (a - h).normalized() * (k - h).dot((a - h).normalized())
    side = side.normalized() * min(1, side.length / l1) if side.length > 1e-9 else Vector()
    if pole is not None:
        q = pole - u * pole.dot(u)
        if q.length > 1e-3: q.normalize(); side = side - q * min(0, side.dot(q)) * 2 + q * .35
    side = side.normalized() if side.length > 1e-9 else u.orthogonal().normalized(); x = (l1 * l1 - l2 * l2 + D * D) / (2 * D); y = math.sqrt(max(0, l1 * l1 - x * x)); k2 = h + u * x + side * y; a2 = h + u * D
    turn(P, rig, leg[0], (k - h).rotation_difference(k2 - h)); a1 = P[leg[2]].to_translation(); turn(P, rig, leg[1], (a1 - k2).rotation_difference(a2 - k2)); q = foot.to_quaternion() @ P[leg[2]].to_quaternion().inverted(); turn(P, rig, leg[2], q); return (goal - a2).length
def along(path, ds=.02):
    """A soft line through the points, with its length."""
    p = [Vector((*q[:2], 0)) for q in path]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; L = []
    for i in range(1, len(p) - 2):
        for j in range(60): t = j / 60; a, b, c, d = p[i - 1:i + 3]; L.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    L.append(p[-2]); s = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(L, L[1:])])]); X = np.array([q[:2] for q in L])
    def at(d): d = min(max(d, 0), s[-1]); x, y = np.interp(d, s, X[:, 0]), np.interp(d, s, X[:, 1]); e = .15; q = [np.array([np.interp(v, s, X[:, 0]), np.interp(v, s, X[:, 1])]) for v in (max(0, d - e), min(s[-1], d + e))]; return x, y, math.atan2(*(q[1] - q[0])[::-1])
    return at, float(s[-1])
def soft(x, w):
    if w < 1: return np.array(x, float)
    k = np.exp(-.5 * (np.arange(-3 * w, 3 * w + 1) / w) ** 2); k /= k.sum(); return np.convolve(np.pad(np.array(x, float), 3 * w, 'edge'), k, 'valid')
def ease(t): return t * t * (3 - 2 * t)
def runs(m):
    L, i = [], 0
    while i < len(m):
        if m[i]:
            j = i
            while j + 1 < len(m) and m[j + 1]: j += 1
            L.append((i, j)); i = j
        i += 1
    return L
def walk(rig, path, ground, start, end, speed=None, cycle=None, zombie=False, name='walk on ground', lock=True):
    """Uses the walk the figure already has. speed in metres a second: the steps play faster or slower with it, so feet never skate.
    cycle=(first, last) picks the frames of one full loop of two steps. lock=False only moves it along, to compare."""
    free(rig); join_feet(rig); s = bpy.context.scene; fps = s.render.fps / s.render.fps_base; g = ground if isinstance(ground, Ground) else Ground(ground); k = skeleton(rig); S = soles(rig, k); HULL = soles(rig, k, .06); act = rig.animation_data and rig.animation_data.action; assert act or cycle, 'the figure has no walk: give it one with retarget() or gait()'; a, b = cycle or act.frame_range; c = clip(rig, round(a), round(b), k, S); assert c['speed'] > 0, 'no step found in this action'
    at, long = along(path); frames = list(range(start, end + 1)); own = c['speed'] * fps; rate = (speed or own) / own; W0 = rig.matrix_world.to_3x3().to_4x4(); N = c['n']; leg = c['leg']; poses, place, dist = [], [], []
    if zombie: rate *= .75
    for i, f in enumerate(frames):
        d = c['speed'] * rate * i; x, y, h = at(d); t = (i * rate) % N; i0 = int(t); P = mix(c['poses'][i0], c['poses'][(i0 + 1) % N], t - i0); dist.append(d)
        if zombie: undead(P, rig, k, W0, c['face'], i / fps)
        poses.append(P); place.append([x, y, 0.0, h - c['face']])
    if dist[-1] > long + .01: print(f'NOTE the path is {long:.1f} m, the walk needs {dist[-1]:.1f} m. It stops at the end: make the path longer or the shot shorter')
    base = [g.z(p[0], p[1]) for p in place]; w = max(1, round(.3 * N / max(rate, .1) / 2)) if lock else 0; base = soft(base, w)
    for p, z in zip(place, base): p[2] = z - c['floor']
    M = lambda i, z=0.0: Matrix.Translation((place[i][0], place[i][1], place[i][2] + z)) @ Matrix.Rotation(place[i][3], 4, 'Z') @ W0
    pitch = np.zeros(len(frames))
    if lock and k['kind'] == 'animal':
        far = max((W0 @ (c['poses'][0][l[0]].to_translation())).xy.length for l in k['legs']); pitch = soft([math.atan2(g.z(p[0] + math.cos(p[3] + c['face']) * far, p[1] + math.sin(p[3] + c['face']) * far, b_) - g.z(p[0] - math.cos(p[3] + c['face']) * far, p[1] - math.sin(p[3] + c['face']) * far, b_), 2 * far) for p, b_ in zip(place, base)], 2 * w)
    def Mt(i, z=0.0): h = place[i][3] + c['face']; o = Vector(place[i][:3]) + UP * z; return Matrix.Translation(o) @ Matrix.Rotation(-pitch[i], 4, Vector((-math.sin(h), math.cos(h), 0))) @ Matrix.Translation(-o) @ M(i, z)
    if lock:
        n = len(frames); near = []
        for j, Sj in enumerate(S):
            A_ = np.array([[tuple(M(i) @ (poses[i][m] @ v)) for v, m in Sj] for i in range(n)]); q = A_.mean(1); low = A_[:, :, 2].min(1) - base; low = low - np.percentile(low, 5); t = (A_[1:, :, 2] + A_[:-1, :, 2]).argmin(1); step = (A_[1:] - A_[:-1])[np.arange(n - 1), t, :2]; sp = np.hypot(*step.T); ok_ = (sp < .55 * c['speed'] * rate) & (low[1:] < .07 * leg) & (low[:-1] < .07 * leg); on = np.append(ok_, False) | np.insert(ok_, 0, False)
            if c['stance']: low = A_[:, :, 2].min(1) - base; on = np.array([c['stance'][j][int(round(i * rate)) % N] for i in range(n)])
            R = [r for r in runs(on) if r[1] - r[0] >= 2]; off = np.zeros((n, 2)); foot = max((poses[0][m] @ v - poses[0][m2] @ v2).length for v, m in HULL[j] for v2, m2 in HULL[j]) * W0.to_scale().x if len(Sj) > 1 else .1 * leg; known = np.zeros(n, bool)
            for r0, r1 in R:
                spot = q[r0:r1 + 1, :2].mean(0); h = place[(r0 + r1) // 2][3] + c['face']; e = np.array([math.cos(h), math.sin(h)]); best = min((v for v in np.linspace(-.5, .5, 11) * foot), key=lambda v: (round(np.ptp([g.z(*(spot + e * (v + u * foot))) for u in (-.6, -.3, 0, .3, .6, .75)]) / (.04 * leg)), abs(v))); spot = spot + e * best; roll = np.concatenate([np.zeros((1, 2)), -np.cumsum(step[r0:r1], 0)]); off[r0:r1 + 1] = roll - roll.mean(0) + spot - q[r0:r1 + 1, :2].mean(0); known[r0:r1 + 1] = True
            ix = np.flatnonzero(known)
            if len(ix):
                off[:ix[0]] = off[ix[0]]; off[ix[-1]:] = off[ix[-1]]
                for u, v in zip(ix, ix[1:]):
                    for i in range(u + 1, v): off[i] = off[u] + (off[v] - off[u]) * ease((i - u) / (v - u))
            H = np.array([g.z(*(q[i, :2] + off[i]), base[i]) for i in range(n)]); near.append((off, H, low, known))
        # feet: place, slope, then up until nothing is under the ground
        F = []; room = []
        for j, Sj in enumerate(S):
            off, H, low, known = near[j]; lift = np.zeros(n); low_pts = []; tilt = []; Hs = H.copy(); 
            for r0, r1 in runs(known): Hs[r0:r1 + 1] = np.median(H[r0:r1 + 1])
            ix = np.flatnonzero(known)
            for u, v in zip(ix, ix[1:]):
                for i in range(u + 1, v): Hs[i] = Hs[u] + (Hs[v] - Hs[u]) * ease((i - u) / (v - u))
            sink = np.where(known, low, 0.0)
            for r0, r1 in runs(known):
                for u in range(1, 5):
                    for i, e in ((r0 - u, r0), (r1 + u, r1)):
                        if 0 <= i < n and not known[i]: sink[i] = max(sink[i], low[e] * (1 - ease(u / 5)))
            Hs = Hs - sink
            for i in range(n):
                near_ = max(0.0, 1 - low[i] / (.12 * leg)); x, y = (M(i) @ balls(poses[i], Sj)).xy; nrm = g.at(x + off[i, 0], y + off[i, 1])[1]; q = UP.rotation_difference(nrm); ax, an = q.to_axis_angle(); tilt.append(Quaternion(ax, min(an, math.radians(35)) * min(1, near_)))
            T = np.array([tuple(q) for q in tilt]); T = np.stack([soft(T[:, u], 1) for u in range(4)], 1); tilt = [Quaternion(u).normalized() for u in T]
            for i in range(n):
                m = M(i); c0 = m @ balls(poses[i], Sj); pts = [c0 + tilt[i] @ (m @ (poses[i][b_] @ v) - c0) + Vector((*off[i], Hs[i] - base[i])) for v, b_ in HULL[j]]; low_pts.append(pts); lift[i] = max(max(g.z(p.x, p.y, -1e9) - p.z for p in pts) + (0 if known[i] else .025 * leg), 0)
            need = lift.copy(); free_ = np.array([min(p.z - g.z(p.x, p.y, -1e9) for p in q) for q in low_pts]); lift = np.maximum(need, soft(np.array([need[max(0, i - 2):i + 3].max() for i in range(n)]), 1)); lift[known] = need[known]; room.append(np.where(known, 0, np.maximum(0, free_ + lift - .03 * leg))); F.append([(tilt[i], Vector((*off[i], Hs[i] - base[i] + lift[i]))) for i in range(n)])
        # hips go down until every leg reaches
        drop = np.zeros(n); up = np.zeros(n); most = np.full(n, 9e9)
        for i in range(n):
            m = M(i); cap = 9e9
            for l, Fj, Sj in zip(k['legs'], F, S):
                hip = Mt(i) @ poses[i][l[0]].to_translation(); an = m @ poses[i][l[2]].to_translation(); c0 = m @ balls(poses[i], Sj); t = c0 + Fj[i][0] @ (an - c0) + Fj[i][1]; L = (Mt(i) @ poses[i][l[1]].to_translation() - hip).length + (an - m @ poses[i][l[1]].to_translation()).length; flat = min(L * .985, max((an - hip).length, L * .9)); h2 = (t - hip).xy.length; cap = min(cap, t.z + math.sqrt(max(0, flat * flat - h2 * h2)) - hip.z); most[i] = min(most[i], t.z + math.sqrt(max(0, (L * .985) ** 2 - h2 * h2)) - hip.z); fold = L * .6; up[i] = max(up[i], t.z + math.sqrt(max(0, fold * fold - h2 * h2)) - hip.z)
            drop[i] = min(cap, 0)
        r = max(2, w); low_ = lambda x: soft(np.array([x[max(0, i - 2 * r):i + 2 * r + 1].min() for i in range(n)]), r); drop = np.minimum(drop, low_(drop)); rise = soft(np.array([up[max(0, i - r):i + r + 1].max() for i in range(n)]), r); drop = np.minimum(np.maximum(drop, rise), np.maximum(drop, low_(np.minimum(most, .4 * leg)))); drop = soft(drop, 1); short = 0
        ease_ = []
        for l, Fj, Sj, ro in zip(k['legs'], F, S, room):
            e = np.zeros(n)
            for i in range(n):
                m = Mt(i, drop[i]); h, kn, a_ = (m @ poses[i][x].to_translation() for x in l[:3]); a0 = M(i) @ poses[i][l[2]].to_translation(); c0 = M(i) @ balls(poses[i], Sj); t = c0 + Fj[i][0] @ (a0 - c0) + Fj[i][1]; want = .55 * ((kn - h).length + (a_ - kn).length); h2 = (t - h).xy.length
                if (t - h).length < want: e[i] = max(0, t.z - (h.z - math.sqrt(max(0, want * want - h2 * h2))))
            ease_.append(np.minimum(soft(np.array([e[max(0, i - 1):i + 2].max() for i in range(n)]), 1), ro))
        ahead = (W0.inverted().to_3x3() @ Vector((math.cos(c['face']), math.sin(c['face']), 0))).normalized() if k['kind'] == 'human' else None
        for i in range(n):
            m0 = M(i); m1 = Mt(i, drop[i]); I = m1.inverted()
            for l, Fj, Sj, ea in zip(k['legs'], F, S, ease_):
                an = m0 @ poses[i][l[2]].to_translation(); c0 = m0 @ balls(poses[i], Sj); t = c0 + Fj[i][0] @ (an - c0) + Fj[i][1] - UP * float(ea[i]); short = max(short, bend(poses[i], rig, l, I @ t, pole=ahead) * W0.to_scale().x); q = I.to_quaternion() @ Fj[i][0] @ m0.to_quaternion(); turn(poses[i], rig, l[2], q)
        if short > .02 * leg: print(f'NOTE a leg was {short:.2f} m too short: the ground is too steep or the steps too high for this figure')
    else: drop = np.zeros(len(frames))
    fall = np.zeros(len(frames))
    if lock:                                                                     # gravity: in a walk one foot always stands, so the body sinks until it does
        for i in range(len(frames)): m = Mt(i, drop[i]); fall[i] = max(0.0, min((q := m @ (poses[i][b_] @ v)).z - g.z(q.x, q.y, -1e9) for Sj in HULL for v, b_ in Sj))
        fall = np.minimum(fall, .3 * leg); fall = np.minimum(fall + .002, soft(fall, 1)); drop = drop - fall
    A = write(rig, poses, frames, name, [Mt(i, drop[i]) for i in range(len(frames))]); s.frame_set(start); return {'action': A.name, 'kind': k['kind'], 'speed': round(own * rate, 2), 'metres': round(min(dist[-1], long), 2), 'hips_down': round(float(-(drop + fall).min()), 3), 'gravity_m': round(float(fall.max()), 3)}
def undead(P, rig, k, W, face, t):
    """A tired body: leans, sways, head to the side, arms half up in front. Drags the first leg."""
    f = W.inverted().to_3x3() @ Vector((math.cos(face), math.sin(face), 0)); f.normalize(); u = (W.inverted().to_3x3() @ UP).normalized(); r = f.cross(u); sp = k['spine']
    if sp: turn(P, rig, sp[0], Quaternion(r, math.radians(-14 + 3 * math.sin(2.1 * t))) @ Quaternion(f, math.radians(5 * math.sin(1.3 * t)))); turn(P, rig, sp[-1], Quaternion(f, math.radians(16 + 4 * math.sin(.9 * t))))
    for i, a in enumerate(k['arms'] if k['kind'] == 'human' else []):
        a = a[1:] if len(a) > 3 else a; A, B, C = (P[n].to_translation() for n in a[:3]); d = f * math.cos(.3 + .25 * i + .08 * math.sin(1.7 * t + i)) - u * math.sin(.3 + .25 * i + .08 * math.sin(1.7 * t + i)); turn(P, rig, a[0], (B - A).rotation_difference(d)); B, C = P[a[1]].to_translation(), P[a[2]].to_translation(); turn(P, rig, a[1], (C - B).rotation_difference((d + u * .25).normalized()))
    l = k['legs'][0]; h, an = P[l[0]].to_translation(), P[l[2]].to_translation(); low = min(P[q[2]].to_translation().dot(u) for q in k['legs']); bend(P, rig, l, an - u * .55 * max(0, an.dot(u) - low), pole=f if k['kind'] == 'human' else None)


# ---------- a walk without any recording ----------
def gait(rig, frames=26, step=.9, name='made walk'):
    """A plain walk calculated from the length of the legs, for a human figure that has no recording. A recording looks better."""
    k = skeleton(rig); assert k['kind'] == 'human', 'only for two legs'; R = rest(rig); W = rig.matrix_world; I = W.inverted(); L = legs_long(rig, k); f = facing(rig, k); u = UP; r = f.cross(u); P = []; q3 = I.to_3x3().normalized(); X = lambda v: (q3 @ v).normalized(); s0 = 1 if (W @ R[k['legs'][0][0]].to_translation() - W @ R[k['legs'][1][0]].to_translation()).dot(r) > 0 else -1; m_ = names(rig); c_, h_ = m_.get('chest'), m_.get('head')
    for i in range(frames + 1):
        t = i / frames; p = {n: m.copy() for n, m in R.items()}; hip = Vector((0, 0, -.035 * L - .02 * L * math.cos(4 * math.pi * t))); T = Matrix.Translation(I.to_3x3() @ hip); p = {n: T @ m for n, m in p.items()}
        # the whole body walks: the weight goes over the standing leg, the hips turn with the front leg, the chest turns the other way
        Z = Matrix.Translation(I.to_3x3() @ (r * s0 * .045 * L * math.cos(2 * math.pi * (t - .3)))); p = {n: Z @ m for n, m in p.items()}; y = s0 * math.cos(2 * math.pi * t); turn(p, rig, k['hips'], Quaternion(X(u), math.radians(5 * y)) @ Quaternion(X(f), math.radians(s0 * 2.5 * math.cos(2 * math.pi * (t - .3)))))
        if c_: turn(p, rig, c_, Quaternion(X(u), math.radians(-11 * y)) @ Quaternion(X(r), math.radians(-3)))
        if h_ and h_ != c_: turn(p, rig, h_, Quaternion(X(u), math.radians(6 * y)))
        for j, l in enumerate(k['legs']):
            h = (t + .5 * j) % 1; A = W @ R[l[2]].to_translation()
            if h < .6: x = .5 - h / .6; z = 0; pitch = 18 * max(0, 1 - h / .1) - 28 * max(0, (h - .42) / .18)
            else: v = (h - .6) / .4; x = -.5 + ease(v); z = .16 * L * math.sin(math.pi * v); pitch = -28 + 46 * ease(v)
            up = .1 * L * max(0, -pitch) / 28 if h >= .4 else 0; bend(p, rig, l, I @ (A + f * x * step * L + u * (max(z, 0) + up)), pole=X(f)); turn(p, rig, l[2], Quaternion(X(r), math.radians(pitch)))
        for j, a in enumerate(k['arms']):
            a = a[1:] if len(a) > 3 else a; A, B = p[a[0]].to_translation(), p[a[1]].to_translation(); s = math.sin(2 * math.pi * (t + .5 * j)); out = X(W.to_3x3() @ (B - A)); o = r * (1 if (W.to_3x3() @ (B - A)).dot(r) > 0 else -1); turn(p, rig, a[0], (B - A).rotation_difference(q3 @ (-u + o * .16 + f * .32 * s))); B, C = p[a[1]].to_translation(), p[a[2]].to_translation(); turn(p, rig, a[1], (C - B).rotation_difference(q3 @ (-u + o * .06 + f * (.32 * s + .3))))
        P.append(p)
    return write(rig, P, list(range(1, frames + 2)), name)
def facing(rig, k):
    """Toes point forward."""
    W = rig.matrix_world; R = rest(rig); d = Vector()
    for l, s in zip(k['legs'], soles(rig, k)): d += (W @ balls(R, s)) - (W @ R[l[2]].to_translation())
    d.z = 0; return d.normalized() if d.length > .01 * k['height'] else Vector((0, -1, 0))


# ---------- rig, weights, retargeting ----------
def rig_human(o, bones=True):
    """A skeleton for an upright human mesh with arms out (T or A pose), facing -Y, then automatic weights."""
    V = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]); lo, hi = V.min(0), V.max(0); H = hi[2] - lo[2]; cx = (lo[0] + hi[0]) / 2
    def cut(z, s=0, w=.03): m = np.abs(V[:, 2] - lo[2] - z * H) < w * H; m &= (V[:, 0] - cx) * s > 0 if s else np.abs(V[:, 0] - cx) < .12 * H; q = V[m]; return (q.min(0) + q.max(0)) / 2 if len(q) else np.array([cx + s * .06 * H, (lo[1] + hi[1]) / 2, 0])
    J = {}; c = lambda z: Vector((cx, cut(z)[1], lo[2] + z * H)); J['hips'] = (c(.53), c(.6), None); J['spine'] = (c(.6), c(.71), 'hips'); J['chest'] = (c(.71), c(.82), 'spine'); J['neck'] = (c(.82), c(.87), 'chest'); J['head'] = (c(.87), Vector((cx, c(.87).y, hi[2])), 'neck')
    for n, s in (('r', -1), ('l', 1)):
        leg = lambda z, w=.02: (lambda q: Vector((q[0], q[1], lo[2] + z * H)))(cut(z, s, w)); an, kn = leg(.05), leg(.28); hp = Vector((cx + s * max(.05 * H, abs(kn.x - cx) * .9), c(.5).y, lo[2] + .5 * H)); kn.y = (hp.y + an.y) / 2 - .012 * H; ft = V[(V[:, 2] < lo[2] + .04 * H) & ((V[:, 0] - cx) * s > 0)]; toe = Vector((an.x, ft[:, 1].min(), lo[2] + .015 * H)); ball = an.lerp(toe, .6); ball.z = lo[2] + .02 * H
        J[f'thigh_{n}'] = (hp, kn, 'hips'); J[f'shin_{n}'] = (kn, an, f'thigh_{n}'); J[f'foot_{n}'] = (an, ball, f'shin_{n}'); J[f'toe_{n}'] = (ball, toe, f'foot_{n}'); A = V[(V[:, 0] - cx) * s > .1 * H]; tip = A[np.argsort((A[:, 0] - cx) * s)[-max(3, len(A) // 60):]].mean(0); sh = Vector((cx + s * .095 * H, c(.8).y, lo[2] + .8 * H)); tip = Vector(tip); wr = sh.lerp(tip, .8); el = sh.lerp(tip, .42); near = lambda p: (lambda q: Vector((p.x, *(q[:, 1:].min(0) + q[:, 1:].max(0)) / 2)) if len(q) else p)(A[np.abs(A[:, 0] - p.x) < .02 * H])
        el, wr = near(el), near(wr); el.y += .008 * H; J[f'arm_{n}'] = (sh, el, 'chest'); J[f'forearm_{n}'] = (el, wr, f'arm_{n}'); J[f'hand_{n}'] = (wr, tip, f'forearm_{n}')
    d = bpy.data.armatures.new('skeleton'); r = bpy.data.objects.new(o.name + ' rig', d); bpy.context.scene.collection.objects.link(r); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = r; r.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n, (a, b, p) in J.items():
        e = d.edit_bones.new(n); e.head, e.tail = a, b if (b - a).length > 1e-4 else a + UP * .02 * H
        if p: e.parent = d.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(True); bpy.context.view_layer.objects.active = r; bpy.ops.object.parent_set(type='ARMATURE_AUTO'); fix_weights(o); return r
def fix_weights(o, most=4):
    """At most four bones for each point, sum 1, points without a bone take the weights of the nearest point that has them."""
    from mathutils.kdtree import KDTree
    names_ = {b.name for m in o.modifiers if m.type == 'ARMATURE' and m.object for b in m.object.data.bones}; G = {g.index: g for g in o.vertex_groups if g.name in names_}; W = [sorted(((e.weight, e.group) for e in v.groups if e.group in G and e.weight > 1e-4), reverse=True)[:most] for v in o.data.vertices]; good = [i for i, w in enumerate(W) if w]; lost = [i for i, w in enumerate(W) if not w]; assert good, 'no weights at all: run rig_human or parent with automatic weights'
    if lost:
        t = KDTree(len(good)); [t.insert(o.data.vertices[i].co, i) for i in good]; t.balance()
        for i in lost: W[i] = W[t.find(o.data.vertices[i].co)[1]]
    changed = 0
    for i, w in enumerate(W):
        s = sum(x for x, _ in w); now = {e.group: e.weight for e in o.data.vertices[i].groups if e.group in G}; want = {g: x / s for x, g in w}
        if len(now) != len(want) or any(abs(now.get(g, 0) - x) > 1e-5 for g, x in want.items()):
            changed += 1
            for g in now:
                if g not in want: G[g].remove([i])
            for g, x in want.items(): G[g].add([i], x, 'REPLACE')
    return {'points': len(W), 'without_bone': len(lost), 'changed': changed}
def copy_weights(a, b, rig):
    """Weights of the body for clothes or a new version of the mesh lying at the same place."""
    for g in a.vertex_groups: b.vertex_groups.get(g.name) or b.vertex_groups.new(name=g.name)
    m = b.modifiers.new('w', 'DATA_TRANSFER'); m.object = a; m.use_vert_data = True; m.data_types_verts = {'VGROUP_WEIGHTS'}; m.vert_mapping = 'POLYINTERP_NEAREST'; m.layers_vgroup_select_src = 'ALL'; m.layers_vgroup_select_dst = 'NAME'; bpy.context.view_layer.objects.active = b
    with bpy.context.temp_override(object=b, active_object=b): bpy.ops.object.modifier_apply(modifier='w')
    q = b.modifiers.new('Armature', 'ARMATURE'); q.object = rig; b.parent = rig; b.matrix_parent_inverse = rig.matrix_world.inverted(); return fix_weights(b)
def retarget(a, b, first, last, name='retargeted'):
    """Movement of figure a for figure b with another skeleton. T and A pose may differ: limbs are lined up first, travel is scaled by leg length."""
    na, nb = names(a), names(b); both = [n for n in na if n in nb]; Ra, Rb = rest(a), rest(b); Wa, Wb = a.matrix_world.to_quaternion(), b.matrix_world.to_quaternion(); nxt = {'thigh': 'shin', 'shin': 'foot', 'arm': 'forearm', 'forearm': 'hand'}; back = {nb[n]: n for n in both}; ka, kb = skeleton(a), skeleton(b); size = legs_long(b, kb) / legs_long(a, ka); fa, fb = facing(a, ka), facing(b, kb); spin = fa.rotation_difference(fb) if fa.dot(fb) > -.999 else Quaternion(UP, math.pi); D = {}
    for n in both:
        p, _, s = n.partition('_'); q = Quaternion()
        if p in nxt and f'{nxt[p]}_{s}' in both: e = f'{nxt[p]}_{s}'; da = spin @ (Wa @ (Ra[na[e]].to_translation() - Ra[na[n]].to_translation())); db = Wb @ (Rb[nb[e]].to_translation() - Rb[nb[n]].to_translation()); q = db.rotation_difference(da)
        D[n] = q
    F = list(range(first, last + 1)); S_ = sample(a, F); out = []; h0 = a.matrix_world @ Ra[na['hips']].to_translation(); H0 = b.matrix_world @ Rb[nb['hips']].to_translation(); B3 = b.matrix_world.inverted()
    for p in S_:
        P = {}
        for bone in order(b):
            m = P[bone.parent.name] @ Rb[bone.parent.name].inverted() @ Rb[bone.name] if bone.parent else Rb[bone.name].copy(); n = back.get(bone.name)
            if n:
                turnq = spin @ (Wa @ p[na[n]].to_quaternion()) @ (Wa @ Ra[na[n]].to_quaternion()).inverted() @ spin.inverted(); q = Wb.inverted() @ turnq @ D[n] @ Wb @ Rb[bone.name].to_quaternion(); loc = m.to_translation()
                if n == 'hips': loc = B3 @ (H0 + spin @ ((a.matrix_world @ p[na['hips']].to_translation() - h0) * size))
                m = Matrix.LocRotScale(loc, q, m.to_scale())
            P[bone.name] = m
        out.append(P)
    write(b, out, F, name); return {'matched': both, 'only_in_a': [n for n in na if n not in nb], 'only_in_b': [n for n in nb if n not in na], 'size': round(size, 3)}
def attach(thing, rig, bone, offset=None):
    """A tool, weapon, hat or bag follows a bone. bone: its own name or a shared one such as hand_r."""
    b = bone if bone in rig.pose.bones else names(rig)[bone]; w = thing.matrix_world.copy(); thing.parent = rig; thing.parent_type = 'BONE'; thing.parent_bone = b; bpy.context.view_layer.update(); thing.matrix_world = rig.matrix_world @ rig.pose.bones[b].matrix @ offset if offset is not None else w; return b
def smooth(rig, first, last, w=1, bones=None):
    """Takes trembling out of recorded movement. Do this before walk(), afterwards the feet would slip again."""
    F = list(range(first, last + 1)); P = sample(rig, F); out = [dict(p) for p in P]
    for n in bones or [b.name for b in rig.data.bones]:
        Q = [p[n].to_quaternion() for p in P]
        for i in range(1, len(Q)): Q[i] = -Q[i] if Q[i].dot(Q[i - 1]) < 0 else Q[i]
        q = np.stack([soft([v[c] for v in Q], w) for c in range(4)], 1); l = np.stack([soft([p[n].to_translation()[c] for p in P], w) for c in range(3)], 1)
        for i in range(len(P)): out[i][n] = Matrix.LocRotScale(Vector(l[i]), Quaternion(q[i]).normalized(), P[i][n].to_scale())
    return write(rig, out, F, 'smoothed').name
def loop(rig, first, last, blend=6, name='loop'):
    """The end flows into the start: the last pictures are mixed towards the first pose."""
    P = sample(rig, range(first, last + 1)); n = len(P); h = names(rig)['hips']
    for i in range(blend): t = ease((i + 1) / blend); P[n - blend + i] = mix(P[n - blend + i], P[0], t)
    return write(rig, P, list(range(first, last + 1)), name).name
def join(rig, a, b, blend=8, name='joined'):
    """Movement b after movement a, joined where the two poses are most alike. a, b: (action, first, last)."""
    rig.animation_data.action = a[0]; A = sample(rig, range(a[1], a[2] + 1)); rig.animation_data.action = b[0]; B = sample(rig, range(b[1], b[2] + 1)); far = lambda p, q: sum(p[n].to_quaternion().rotation_difference(q[n].to_quaternion()).angle for n in p); m = min(len(A), len(B)) - blend; assert m > 0, 'movements too short for this blend'; i, j = min(((i, j) for i in range(max(0, len(A) - blend - 12), len(A) - blend + 1) for j in range(0, min(12, len(B) - blend))), key=lambda q: far(A[q[0]], B[q[1]])); out = A[:i] + [mix(A[min(i + t, len(A) - 1)], B[j + t], ease(t / blend)) for t in range(blend)] + B[j + blend:]; write(rig, out, list(range(1, len(out) + 1)), name); return {'frames': len(out), 'joined_at': i + 1, 'pose_difference': round(far(A[i], B[j]), 2)}


# ---------- checks ----------
def check(rig, ground, first, last, step=1):
    """Looks at the finished figure picture by picture. Lengths in metres, frames of the worst place."""
    s = bpy.context.scene; g = ground if isinstance(ground, Ground) else Ground(ground); k = skeleton(rig); S = soles(rig, k); leg = legs_long(rig, k); body = meshes(rig); L = [[] for _ in S]; low = [[] for _ in S]; knee = []; deep = []; head = []; stretch = 0; F = list(range(first, last + 1, step)); edges = []
    for o in body: V = np.array([tuple(v.co) for v in o.data.vertices]); E = np.array([tuple(e.vertices) for e in o.data.edges]); edges.append((o, E, np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)))
    for f in F:
        s.frame_set(f); W = rig.matrix_world; P = {p.name: p.matrix for p in rig.pose.bones}; dg = bpy.context.evaluated_depsgraph_get()
        for j, sj in enumerate(S): pts = [W @ (P[n] @ c) for c, n in sj]; L[j].append([tuple(p) for p in pts]); low[j].append([p.z - g.z(p.x, p.y, -1e9) for p in pts])
        for l in k['legs']: h, n, a = (W @ P[x].to_translation() for x in l[:3]); knee.append((n - h).angle(a - n, 0))
        w = 0
        for o, E, r in edges:
            e = o.evaluated_get(dg); m = e.to_mesh(); co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
            if len(co) == len(o.data.vertices): d = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1); u = r > np.median(r) * .3; stretch = max(stretch, float(np.percentile(d[u] / r[u], 99.5)))
            e.to_mesh_clear(); M = np.array(o.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]; z = co[co[:, 2] < co[:, 2].min() + .25 * leg]; z = z[::max(1, len(z) // 400)]; w = min(w, -max((g.deep([float(q) for q in c]) for c in z), default=0))
        deep.append(-w); head.append(tuple(W @ P[k['hips']].to_translation()))
    slide = 0; steps = 0
    for q, h in zip(L, low):
        q, h = np.array(q), np.array(h); on = h < .012 * leg
        for a, b in runs(on.any(1)):
            if b - a < 2: continue
            steps += 1; slip = 0
            for i in range(a, b): both = on[i] & on[i + 1]; slip += float(np.linalg.norm(q[i + 1][both][:, :2] - q[i][both][:, :2], axis=1).min()) if both.any() else 0
            slide = max(slide, slip)
    air = np.min([np.min(np.array(h), axis=1) for h in low], axis=0); lost = float((air > .03 * leg).mean()); hang = float(np.percentile(np.maximum(air, 0), 90)); H = np.array(head); acc = np.linalg.norm(np.diff(H, 2, axis=0), axis=1) if len(H) > 3 else np.zeros(1); i = int(np.argmax(deep)); r = {'kind': k['kind'], 'deepest_m': round(max(deep), 4), 'deepest_frame': F[i], 'slide_m': round(slide, 4), 'steps': steps, 'floating_m': round(float(np.median(np.maximum(air, 0))), 4), 'knee_most_bent': round(math.degrees(max(knee))), 'hips_jerk_m': round(float(acc.max()), 4), 'skin_stretch': round(stretch, 2)}
    bad = [t for t, y in ((f"sinks {r['deepest_m']} m into the ground at frame {F[i]}", max(deep) > .02 * leg), (f"a foot slides {r['slide_m']} m while it stands", slide > .05 * leg), ('no foot ever stands on the ground', steps == 0), (f'no foot touches the ground in {lost:.0%} of the pictures', steps and lost > .1), (f'a foot hangs {hang:.3f} m above the ground while it should stand', steps and hang > .03 * leg), (f"floats {r['floating_m']} m", r['floating_m'] > .04 * leg), ('a knee is bent too far', r['knee_most_bent'] > 155), ('the hips jump', r['hips_jerk_m'] > .06 * leg), ('the skin tears or stretches', stretch > 4)) if y]; r['problems'] = bad; return r
def life(rig, first, last):
    """Does the figure live? Finds gliding (it travels and the legs do not swing) and statues (no bone moves for 1.5 s). Needs no ground."""
    s = bpy.context.scene; k = skeleton(rig); leg = legs_long(rig, k); step = max(1, round(s.render.fps / 8)); F = list(range(first, last + 1, step)); up = {b.name: b.parent.name for b in rig.data.bones if b.parent}; Q = []; H = []; T = []
    for f in F:
        s.frame_set(f); W = rig.matrix_world.copy(); P = {p.name: p.matrix.copy() for p in rig.pose.bones}; Q.append(np.array([tuple((P[u].inverted() @ P[n]).to_quaternion() if (u := up.get(n)) else P[n].to_quaternion()) for n in P])); H.append((W @ P[k['hips']].to_translation()).to_2d())
        T.append([math.degrees((W @ P[l[2]].to_translation() - W @ P[l[0]].to_translation()).angle(-UP, 0)) * (1 if (W @ P[l[2]].to_translation() - W @ P[l[0]].to_translation()).dot(W.to_3x3() @ Vector((0, 1, 0))) > 0 else -1) for l in k['legs']])
    H = np.array([tuple(h) for h in H]); go = float(np.linalg.norm(H[-1] - H[0])) if len(H) > 1 else 0.0; go = max(go, float(np.linalg.norm(np.diff(H, axis=0), axis=1).sum())) if len(H) > 1 else 0.0; Q = np.array(Q); n = round(1.5 * s.render.fps / step); swing = float(np.ptp(np.array(T), axis=0).max()); still = 0; least = None
    for i in range(0, len(F) - n):
        a = np.degrees(2 * np.arccos(np.clip(np.abs((Q[i:i + n + 1] * Q[i][None]).sum(2)), 0, 1))).max(); least = a if least is None else min(least, a); still += a < 1
    bad = []
    if go > .5 * leg and swing < 10: bad.append(f'glides {go:.1f} m and the legs swing only {swing:.0f} degrees')
    if still: bad.append(f'stands like a statue: no part moves for 1.5 s, at {still} of {len(F) - n} places')
    return {'travel_m': round(go, 2), 'leg_swing': round(swing), 'least_moved': None if least is None else round(float(least), 1), 'problems': bad}
def alive(rig, first, last, seed=0, zombie=False):
    """A standing figure breathes, shifts its weight and looks around. A zombie also sways and reaches. The feet stay where they are."""
    s = bpy.context.scene; F = list(range(first, last + 1)); moved = rig.animation_data and rig.animation_data.action; W = []; P = []
    for f in F: s.frame_set(f); W.append(rig.matrix_world.copy()); P.append({p.name: p.matrix.copy() for p in rig.pose.bones})
    k = skeleton(rig); sp = k['spine']; a = 2.2 if zombie else 1; face = facing(rig, k)
    for p, w, f in zip(P, W, F):
        t = f / s.render.fps + seed * 3.7; i = w.inverted().to_3x3(); u = (i @ UP).normalized(); x = (i @ face).normalized(); r = x.cross(u)
        if sp: turn(p, rig, sp[0], Quaternion(r, math.radians(a * 1.6 * math.sin(1.9 * t))) @ Quaternion(x, math.radians(a * 1.8 * math.sin(.83 * t + 1)))); turn(p, rig, sp[-1], Quaternion(u, math.radians(a * 5 * math.sin(.61 * t + seed))) @ Quaternion(r, math.radians(a * 2.5 * math.sin(1.13 * t))))
        for j, q in enumerate(k.get('arms') or []):
            q = q[1:] if len(q) > 3 else q
            if q: turn(p, rig, q[0], Quaternion(r, math.radians(a * 2.5 * math.sin(1.31 * t + 2 * j))))
            if len(q) > 1: turn(p, rig, q[1], Quaternion(r, math.radians(a * 3 * math.sin(1.7 * t + j))))
    write(rig, P, F, 'alive', W if moved else None); return life(rig, first, last)
def walk_instead(rig, ground, first, last):
    """A figure that glides gets a real walk along the same way at the same speed."""
    s = bpy.context.scene; k = skeleton(rig); L = []
    for f in range(first, last + 1): s.frame_set(f); L.append(tuple((rig.matrix_world @ rig.pose.bones[k['hips']].matrix.to_translation()).to_2d()))
    d = float(np.linalg.norm(np.diff(np.array(L), axis=0), axis=1).sum()); way = [L[0]] + [q for i, q in enumerate(L[1:], 1) if math.dist(q, L[0]) > .05][::6] + [L[-1]]; way = [q for i, q in enumerate(way) if not i or math.dist(q, way[i - 1]) > .02]; a, b = Vector(way[-2]), Vector(way[-1]); way.append(tuple(b + (b - a).normalized() * 1.0))
    s.frame_set(first); m = rig.matrix_world.copy(); ad = rig.animation_data; ad and setattr(ad, 'action', None); rig.matrix_world = m; bpy.context.view_layer.update(); gait(rig); walk(rig, way, ground, first, last, speed=d / max(1e-6, (last - first) / s.render.fps)); return life(rig, first, last)
def hit(rig, things, ground, frame, last, mass=75.0, first=None):
    """A car or another moving thing hits the figure. Until the frame before, the animation holds. Then the body is a ragdoll and physics moves it, so nothing goes into anything.
    things: the moving object, with its children. Gives how far the body flew and how many faces still cross."""
    import blocks
    s = bpy.context.scene; first = first or s.frame_start; things = [things] if isinstance(things, bpy.types.Object) else list(things); F = list(range(first, last + 1)); W, P = [], []
    for f in F: s.frame_set(f); W.append(rig.matrix_world.copy()); P.append({p.name: p.matrix.copy() for p in rig.pose.bones})
    k = skeleton(rig); at = frame - 1; i0 = at - first; s.frame_set(at); bpy.context.view_layer.update(); sp = [n for n in k['spine'] if n != k['hips']]; parts = {k['hips']: None}
    if sp: c = sp[len(sp) // 2 - (len(sp) > 3)] if len(sp) > 1 else sp[0]; parts[c] = k['hips']; h = names(rig).get('head'); h and h != c and parts.__setitem__(h, c)
    top = list(parts)[1] if len(parts) > 1 else k['hips']
    for l in k['legs']: parts[l[0]] = k['hips']; parts[l[1]] = l[0]
    for a in k.get('arms') or []: a = a[1:] if len(a) > 3 else a; len(a) > 1 and (parts.__setitem__(a[0], top), parts.__setitem__(a[1], a[0]))
    B = rig.data.bones; own = {}
    for b in B:
        q = b
        while q and q.name not in parts: q = q.parent
        own[b.name] = q.name if q else k['hips']
    pts = {n: [] for n in parts}; dg = bpy.context.evaluated_depsgraph_get()
    for o in meshes(rig):
        e = o.evaluated_get(dg); m = e.to_mesh(); G = {g.index: g.name for g in o.vertex_groups}
        if len(m.vertices) == len(o.data.vertices):
            for v, r in zip(m.vertices, o.data.vertices):
                g = max(r.groups, key=lambda g: g.weight if G.get(g.group) in own else -1, default=None)
                if g and G.get(g.group) in own: pts[own[G[g.group]]].append(o.matrix_world @ v.co)
        e.to_mesh_clear()
    made = []; body = {}; w = s.rigidbody_world; w and bpy.ops.rigidbody.world_remove(); inv = {n: (W[i0] @ P[i0][n]) for n in parts}
    def solid(name, V, still, m=1.0, form='CONVEX_HULL', M=None):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], []) if form == 'CONVEX_HULL' else None; o = bpy.data.objects.new('ragdoll ' + name, me); s.collection.objects.link(o); o.matrix_world = M or Matrix(); o.hide_render = True; made.append(o); bpy.context.view_layer.update()
        blocks.rigid(o, still, m, .05, .55, form); o.rigid_body.collision_margin = .004; return o
    vol = {}
    for n in parts:
        v = np.array([tuple(inv[n].inverted() @ p) for p in pts[n]]) if len(pts[n]) > 3 else np.array([(x, y, z) for x in (-.04, .04) for y in (0, .15) for z in (-.04, .04)]); a, b = np.percentile(v, 1, 0), np.percentile(v, 99, 0); vol[n] = float(np.prod(np.maximum(b - a, .02))); pts[n] = [Vector((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    for n in parts:
        l, q, z = inv[n].decompose(); M = Matrix.LocRotScale(l, q, None); o = solid(n, [M.inverted() @ (inv[n] @ p) for p in pts[n]], False, max(1.0, mass * vol[n] / sum(vol.values())), M=M); body[n] = (o, M.inverted() @ inv[n]); r = o.rigid_body; r.linear_damping, r.angular_damping = .05, .35; r.use_deactivation = False
        for f in range(max(first, at - 4), at + 1):
            l, q, z = (W[f - first] @ P[f - first][n]).decompose(); o.location = l; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
        r.kinematic = True; r.keyframe_insert('kinematic', frame=at); r.kinematic = False; r.keyframe_insert('kinematic', frame=frame)
    for n, up in parts.items():
        if not up: continue
        e = bpy.data.objects.new('ragdoll joint', None); s.collection.objects.link(e); made.append(e); e.matrix_world = Matrix.LocRotScale((W[i0] @ P[i0][n]).to_translation(), inv[n].to_quaternion(), None); bpy.context.view_layer.update()
        with bpy.context.temp_override(object=e, active_object=e, selected_objects=[e], selected_editable_objects=[e]): bpy.ops.rigidbody.constraint_add(type='GENERIC')
        c = e.rigid_body_constraint; c.object1, c.object2 = body[up][0], body[n][0]; c.disable_collisions = True; wide = .5 if up == k['hips'] and n == top else 1.0
        for x in 'xyz':
            setattr(c, f'use_limit_lin_{x}', True); setattr(c, f'limit_lin_{x}_lower', 0); setattr(c, f'limit_lin_{x}_upper', 0); setattr(c, f'use_limit_ang_{x}', True); g = .25 if x == 'y' else wide; setattr(c, f'limit_ang_{x}_lower', -g); setattr(c, f'limit_ang_{x}_upper', g)
    for t in things:                                                            # the thing in slices, each one a solid block that follows it: hood, glass and roof keep their form
        R = t.matrix_world.copy(); V = []; dg = bpy.context.evaluated_depsgraph_get()
        for o in [t, *t.children_recursive]:
            if o.type == 'MESH' and not o.hide_render: e = o.evaluated_get(dg); m = e.to_mesh(); V += [tuple(R.inverted() @ (o.matrix_world @ v.co)) for v in m.vertices]; e.to_mesh_clear()
        V = np.array(V); ax = int(np.argmax(np.ptp(V, axis=0) * np.array(R.to_scale()))); lo, hi = V[:, ax].min(), V[:, ax].max(); n = 16; d = (hi - lo) / n
        for i in range(n):
            v = V[(V[:, ax] >= lo + (i - .15) * d) & (V[:, ax] <= lo + (i + 1.15) * d)]
            if len(v) < 4 or np.ptp(v, axis=0).min() < 1e-5: continue
            z = np.array([v[np.argmax(v @ q)] for q in np.random.default_rng(1).normal(size=(160, 3)) / np.ptp(v, axis=0)]); z = np.unique(z, axis=0); o = solid(f'slice {i}', z, True, M=R)
            c = o.constraints.new('COPY_TRANSFORMS'); c.target = t; o.rigid_body.kinematic = True
    for g in ground: blocks.rigid(g, True, 1, .05, .7, 'MESH')
    w = s.rigidbody_world; w.substeps_per_frame, w.solver_iterations = max(40, round(2000 / s.render.fps)), 60; w.point_cache.frame_start, w.point_cache.frame_end = max(1, at - 4), last
    for f in range(max(1, at - 4), last + 1):
        s.frame_set(f)
        if f < frame: continue
        now = {n: W[i0].inverted() @ (Matrix.LocRotScale(o.matrix_world.to_translation(), o.matrix_world.to_quaternion(), None) @ L) for n, (o, L) in body.items()}; W[f - first] = W[i0].copy(); P[f - first] = {b: now[own[b]] @ P[i0][own[b]].inverted() @ P[i0][b] for b in P[i0]}
    bpy.ops.rigidbody.world_remove(); [g.rigid_body and blocks_remove(g) for g in ground]
    for o in made: bpy.data.objects.remove(o)
    write(rig, P, F, 'hit', W); M = [o for t in things for o in [t, *t.children_recursive] if o.type == 'MESH' and not o.hide_render]; c = {f: n for f in range(frame, last + 1) if (n := sum(touches(rig, M, f).values()))}
    s.frame_set(last); return {'flew_m': round((rig.matrix_world @ P[-1][k['hips']].to_translation() - W[i0] @ P[i0][k['hips']].to_translation()).length, 2), 'crossing': c}
def blocks_remove(o):
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]): bpy.ops.rigidbody.object_remove()
def touches(rig, things, frame):
    """Body parts that go through walls, cars or furniture at this frame."""
    bpy.context.scene.frame_set(frame); dg = bpy.context.evaluated_depsgraph_get()
    def tree(o): m = o.evaluated_get(dg).to_mesh(); return BVHTree.FromPolygons([o.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons])
    T = [tree(o) for o in meshes(rig)]; return {o.name: n for o in things if (n := sum(len(t.overlap(tree(o))) for t in T))}


# ---------- test ----------
def body(name='figure'):
    """A plain made person, 1.75 m, arms out, facing -Y."""
    J = {'a': (0, 0, .95, .13), 'b': (0, 0, 1.2, .14), 'c': (0, 0, 1.42, .13), 'd': (0, 0, 1.52, .055), 'e': (0, -.01, 1.65, .1)}; E = [('a', 'b'), ('b', 'c'), ('c', 'd'), ('d', 'e')]
    for q, x in (('r', -1), ('l', 1)): J |= {'h' + q: (.1 * x, 0, .88, .085), 'k' + q: (.1 * x, -.01, .5, .06), 'n' + q: (.1 * x, .02, .09, .045), 't' + q: (.1 * x, -.15, .035, .035), 's' + q: (.18 * x, 0, 1.42, .06), 'o' + q: (.46 * x, .01, 1.42, .045), 'w' + q: (.72 * x, 0, 1.42, .035), 'f' + q: (.86 * x, 0, 1.42, .03)}; E += [('a', 'h' + q), ('h' + q, 'k' + q), ('k' + q, 'n' + q), ('n' + q, 't' + q), ('c', 's' + q), ('s' + q, 'o' + q), ('o' + q, 'w' + q), ('w' + q, 'f' + q)]
    I = list(J); m = bpy.data.meshes.new(name); m.from_pydata([J[i][:3] for i in I], [(I.index(a), I.index(b)) for a, b in E], []); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); o.modifiers.new('skin', 'SKIN'); u = o.modifiers.new('sub', 'SUBSURF'); u.levels = 2
    for v, i in zip(m.skin_vertices[0].data, I): v.radius = (J[i][3],) * 2; v.use_root = i == 'a'
    for x in ('skin', 'sub'): bpy.ops.object.modifier_apply(modifier=x)
    z = min(v.co.z for v in o.data.vertices)
    for v in o.data.vertices: v.co.z -= z
    return o
def terrain(kind='rough'):
    from mathutils import noise
    n, w = 150, 40; f = {'flat': lambda x, y: 0, 'slope': lambda x, y: .2 * x, 'rough': lambda x, y: .4 * noise.noise(Vector((x * .5, y * .5, 1))) + .05 * noise.noise(Vector((x * 2.2, y * 2.2, 3))), 'stairs': lambda x, y: .16 * max(0, min(9, math.floor((x - 2) / .32) + 1))}[kind]; X = [-6 + 22 * i / n for i in range(n + 1)]
    if kind == 'stairs': X = sorted([-6, 16] + [2 + .32 * i + e for i in range(9) for e in (-1e-4, 1e-4)])
    V = [(x, -3 + 6 * j / w, f(x, 0 if kind == 'stairs' else -3 + 6 * j / w)) for x in X for j in range(w + 1)]; F = [(i * (w + 1) + j, (i + 1) * (w + 1) + j, (i + 1) * (w + 1) + j + 1, i * (w + 1) + j + 1) for i in range(len(X) - 1) for j in range(w)]; m = bpy.data.meshes.new(kind); m.from_pydata(V, [], F); m.update(); o = bpy.data.objects.new(kind, m); bpy.context.scene.collection.objects.link(o); return o
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 24
def test(folder=None):
    bad = []; path = [(0, 0), (3, .3), (7, 0), (14, 0)]
    def say(n, ok, t): print(f"{'ok    ' if ok else 'FAILED'} {n}: {t}", flush=True); ok or bad.append(n)
    def person(): fresh(); o = body(); return o, rig_human(o)
    o, r = person(); k = skeleton(r); n = names(r); say('rig', k['kind'] == 'human' and len(n) == 17 and all(n[q] == q for q in ('thigh_r', 'shin_l', 'foot_r', 'forearm_l', 'hand_r')), f'{len(r.data.bones)} bones, {len(n)} known parts')
    for v in list(o.data.vertices)[::9]: [g.remove([v.index]) for g in o.vertex_groups]
    w = fix_weights(o); s = [sum(e.weight for e in v.groups) for v in o.data.vertices]; say('weights', w['without_bone'] > 0 and min(s) > .999 and max(s) < 1.001 and max(len(v.groups) for v in o.data.vertices) <= 4, w)
    c = o.copy(); c.data = o.data.copy(); c.modifiers.clear(); c.vertex_groups.clear(); bpy.context.scene.collection.objects.link(c); q = copy_weights(o, c, r); say('clothes take weights', q['without_bone'] == 0, q); bpy.data.objects.remove(c)
    for kind in ('flat', 'slope', 'rough', 'stairs'):
        res = []
        for lock in (False, True): o, r = person(); gait(r); g = terrain(kind); bpy.context.view_layer.update(); walk(r, path, g, 1, 96, lock=lock); res.append(check(r, g, 1, 96))
        a, b = res; say(f'walk on {kind}', not b['problems'] and b['slide_m'] <= max(.02, a['slide_m'] * .4), f"sinks {a['deepest_m']} to {b['deepest_m']} m, slides {a['slide_m']} to {b['slide_m']} m, knee {b['knee_most_bent']} degrees {b['problems']}")
    o, r = person(); gait(r); g = terrain('rough'); bpy.context.view_layer.update(); walk(r, path, g, 1, 72, zombie=True); b = check(r, g, 1, 72); say('zombie', not b['problems'], b)
    o, r = person(); gait(r); bpy.context.view_layer.objects.active = r; P0 = sample(r, range(1, 29)); bpy.ops.object.mode_set(mode='EDIT'); e = r.data.edit_bones; root = e.new('root'); root.head, root.tail = (0, 0, 0), (0, .1, 0); e['hips'].parent = root
    for q in ('foot_l', 'foot_r'): e[q].use_connect = False; e[q].parent = root
    bpy.ops.object.mode_set(mode='OBJECT'); [r.pop(q) for q in ('skeleton',) if q in r]; [p.update({'root': r.data.bones['root'].matrix_local.copy()}) for p in P0]; write(r, P0, range(1, 29), 'loose'); J = loose_feet(r); g = terrain('rough'); bpy.context.view_layer.update(); walk(r, path, g, 1, 72); b = check(r, g, 1, 72); say('feet that hang on the root', J == {'foot_l': 'shin_l', 'foot_r': 'shin_r'} and not b['problems'], f"{J}, then {b['problems']}")
    o, r = person(); gait(r); g = terrain('rough'); bpy.context.view_layer.update(); walk(r, path, g, 1, 72, zombie=True)
    bpy.ops.mesh.primitive_cube_add(size=.1); box = bpy.context.object; bone = attach(box, r, 'hand_r', Matrix()); D = []
    for f in (1, 30, 72): bpy.context.scene.frame_set(f); D.append((box.matrix_world.translation - r.matrix_world @ r.pose.bones[bone].head).length)
    say('thing in the hand', max(D) < 1e-3, f'{max(D):.5f} m away from the hand'); bpy.context.scene.frame_set(40); bpy.ops.mesh.primitive_cube_add(size=.5, location=r.location + UP); wall = bpy.context.object; bpy.ops.mesh.primitive_cube_add(size=.5, location=r.location + UP * 9); t = touches(r, [wall, bpy.context.object], 40); say('goes through things', list(t) == [wall.name], t)
    o, r = person(); gait(r, 24); a = r.animation_data.action.name; e = join(r, (bpy.data.actions[a], 1, 24), (bpy.data.actions[a], 7, 24)); say('join', e['pose_difference'] < 1.5, e); loop(r, 1, 20); P = sample(r, (1, 20)); d = max(P[0][x].to_quaternion().rotation_difference(P[1][x].to_quaternion()).angle for x in P[0]); say('loop', d < .02, f'first and last pose differ by {math.degrees(d):.2f} degrees')
    rng = np.random.default_rng(1); o, r = person(); gait(r, 24); P = sample(r, range(1, 25))
    for p in P:
        for l in ('arm_r', 'arm_l'): turn(p, r, l, Quaternion((1, 0, 0), rng.normal(0, .05)))
    jer = lambda: float(np.abs(np.diff([sample(r, [f])[0]['hand_r'].to_translation().y for f in range(1, 25)], 2)).mean()); write(r, P, list(range(1, 25)), 'shaky'); x = jer(); smooth(r, 1, 24, 2); y = jer(); say('smooth', y < x * .5, f'trembling {x:.4f} to {y:.4f}')
    # retarget: same movement on a figure 60 percent as tall that stands with its arms down in an A
    o, r = person(); gait(r); A = r; o2 = body('small'); q = [0, 0]
    for v in o2.data.vertices:
        x = abs(v.co.x) - .16
        if v.co.z > 1.2 and x > 0: v.co.z -= x * .6; v.co.x *= .93
        v.co *= .6
    o2.data.update(); B = rig_human(o2); m = retarget(A, B, 1, 28); S = []
    for f in range(1, 28, 3):
        bpy.context.scene.frame_set(f)
        for u, v in (('thigh_r', 'shin_r'), ('shin_r', 'foot_r'), ('arm_l', 'forearm_l')): S.append(math.degrees((A.pose.bones[v].head - A.pose.bones[u].head).angle(B.pose.bones[v].head - B.pose.bones[u].head)))
    say('retarget', max(S) < 3 and .55 < m['size'] < .65, f"{len(m['matched'])} parts, limbs differ by at most {max(S):.1f} degrees, size {m['size']}")
    import tempfile
    with tempfile.TemporaryDirectory() as d:   # a BVH file, as motion capture libraries give it, on another figure and then on bumps
        o, r = person(); gait(r); p = os.path.join(d, 'walk.bvh'); bpy.ops.export_anim.bvh(filepath=p, frame_start=1, frame_end=28); fresh(); bpy.ops.import_anim.bvh(filepath=p, axis_forward='Y', axis_up='Z'); A = bpy.context.object; bpy.context.view_layer.update(); o = body(); B = rig_human(o); m = retarget(A, B, 1, 28); g = terrain('rough'); bpy.context.view_layer.update(); walk(B, path, g, 1, 72); b = check(B, g, 1, 72); say('BVH file to figure to ground', len(m['matched']) >= 15 and not b['problems'], f"{len(m['matched'])} parts, slides {b['slide_m']} m, sinks {b['deepest_m']} m {b['problems']}")
    for f in sorted(os.listdir(folder)) if folder else []:
        if not f.lower().endswith(('.glb', '.fbx')): continue
        for kind in ('rough', 'stairs'):
            fresh(); p = os.path.join(folder, f); bpy.ops.import_scene.gltf(filepath=p) if f.lower().endswith('.glb') else bpy.ops.import_scene.fbx(filepath=p); r = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('Icosphere')]
            if 'Walk' in bpy.data.actions: r.animation_data.action = bpy.data.actions['Walk']
            bpy.context.view_layer.update(); tall = max(o.dimensions.z for o in meshes(r))
            if tall > 5: r.scale = r.scale * .01; bpy.context.view_layer.update()
            g = terrain(kind); bpy.context.view_layer.update(); walk(r, path, g, 1, 72); b = check(r, g, 1, 72); print(f"{'ok    ' if not b['problems'] else 'look  '} {f} on {kind}: slides {b['slide_m']} m, sinks {b['deepest_m']} m {b['problems']}", flush=True)
    print(f'{len(bad)} failed'); return bad


if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('--test', action='store_true'); A.add_argument('--models'); A = A.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    if A.test: sys.exit(1 if test(A.models) else 0)
    print(__doc__)
