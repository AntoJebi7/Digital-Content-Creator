"""Hands that touch and never go through: on a wall, a steering wheel, a door, a cup, the own mouth. Things in the hand that stay out of the body.

    import hands
    hands.reach(rig, [dict(side='r', to=(1, 0, 1.2), on=wall, first=20, last=40)])      a point in the world, on a surface
    hands.steer(rig, steering_wheel, 1, 120)                                            both hands on the rim, they follow when it turns
    hands.eat(rig, 'r', bowl, [30, 70, 110])                                            to the bowl, to the lips and not into them, back
    hands.keep_out(rig, [wall], 1, 120)                                                 an existing movement: arms, hands and what they hold move out of body and things
    hands.clash(rig, range(1, 121), [wall])                                             what goes into what, how deep, in which picture

    blender -b --factory-startup -P hands.py -- --test

All of it is geometry: the skin is worked out for each picture and pushed out where it is inside. Things need closed or outward facing surfaces."""
import bpy, argparse, math, os, sys
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import character as ch


class Skin:
    """The skin of a figure as numbers, so a pose can be tried without Blender working out the whole scene."""
    def __init__(self, rig):
        self.rig = rig; self.k = k = ch.skeleton(rig); self.arm = {}; B = rig.data.bones; self.R = ch.rest(rig); part = {b.name: 'body' for b in B}; self.H = k['height'] * rig.matrix_world.to_scale().z
        for l in k['legs']: part.update({b.name: 'leg' for n in l[:1] for b in [B[n], *B[n].children_recursive]})
        for s, a in zip('rl', k.get('arms') or []):
            a = a[1:4] if len(a) > 3 else a
            if len(a) < 3: continue
            self.arm[s] = a; part.update({b.name: 'upper_' + s for b in [B[a[0]], *B[a[0]].children_recursive]}); part.update({b.name: 'hand_' + s for b in [B[a[1]], *B[a[1]].children_recursive]})
        names = list(self.R); at = {n: i for i, n in enumerate(names)}; V, I, X, F, base = [], [], [], [], 0; self.names = names
        for o in ch.meshes(rig):
            G = {g.index: g.name for g in o.vertex_groups}; M = rig.matrix_world.inverted() @ o.matrix_world
            for v in o.data.vertices:
                w = sorted(((e.weight, at[G[e.group]]) for e in v.groups if G.get(e.group) in at and e.weight > 0), reverse=True)[:4] or [(1.0, 0)]; t = sum(q for q, _ in w); w += [(0.0, 0)] * (4 - len(w)); V.append((*(M @ v.co), 1)); I.append([i for _, i in w]); X.append([q / t for q, _ in w])
            F += [[base + i for i in p.vertices] for p in o.data.polygons]; base = len(V)
        self.V, self.I, self.X, self.F = np.array(V), np.array(I), np.array(X), F; self.inv = np.array([np.array(self.R[n].inverted()) for n in names]); self.part = np.array([part[names[i]] for i in self.I[:, 0]]); self.bone = np.array([names[i] for i in self.I[:, 0]])
        self.body = [f for f in F if all(self.part[i] in ('body', 'leg') for i in f)]
    def at(self, P):
        M = np.einsum('nij,njk->nik', np.array([np.array(P[n]) for n in self.names]), self.inv); return np.einsum('vk,vkij,vj->vi', self.X, M[self.I], self.V)[:, :3]
    def tree(self, v): return BVHTree.FromPolygons([tuple(q) for q in v], self.body) if self.body else None


def solid(o, rig):
    """An object as a search tree in the space of the figure."""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); M = rig.matrix_world.inverted() @ o.matrix_world; t = BVHTree.FromPolygons([M @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return t


def deepest(points, tree, far):
    """How deep the worst point is inside, and the way out."""
    best = (0.0, None)
    if tree:
        for p in points:
            c, n, i, d = tree.find_nearest(Vector(p), far)
            if c is not None and d > best[0] and (Vector(p) - c).dot(n) < -.5 * d: best = (d, (c - Vector(p)) / max(d, 1e-9))
    return best


def few(a, n=260): return a[::max(1, len(a) // n)]


def carried(rig, sk):
    """Things that hang on a hand or an arm: they count as part of it."""
    out = {'r': [], 'l': []}; B = rig.data.bones
    for s, a in sk.arm.items():
        own = {b.name for b in [B[a[0]], *B[a[0]].children_recursive]}
        for o in bpy.context.scene.objects:
            if o.type == 'MESH' and not o.hide_render and o.parent == rig and o.parent_type == 'BONE' and o.parent_bone in own: out[s].append(o)
    return out


class Arm:
    """One arm in one picture: skin points of forearm, hand and what it holds."""
    def __init__(self, sk, s, props):
        self.sk, self.s, self.l = sk, s, sk.arm[s]; B = sk.rig.data.bones; self.fingers = [[c, *c.children_recursive] for c in B[self.l[2]].children]; self.idx = few(np.where(sk.part == 'hand_' + s)[0]); self.hand = np.where(np.isin(sk.bone, [b.name for b in [B[self.l[2]], *B[self.l[2]].children_recursive]]))[0]
        self.own = []                                                            # corners and points of things in the hand, tied to the bone
        for o in props: M = (sk.rig.matrix_world @ sk.rig.pose.bones[o.parent_bone].matrix).inverted() @ o.matrix_world; self.own += [(o.parent_bone, M @ o.data.vertices[i].co) for i in range(0, len(o.data.vertices), max(1, len(o.data.vertices) // 200))]
    def held(self, P): return [P[b] @ c for b, c in self.own]
    def out(self, P, trees, body, gap, tries=10):
        """Moves the wrist until nothing is inside. Gives the depth that is left."""
        far = .16 * self.sk.H; left = 0
        for _ in range(tries):
            v = self.sk.at(P); pts = v[self.idx]; own = self.held(P); w = [deepest(pts, body, far), deepest(own, body, far * 2)] + [deepest(pts, t, far) for t in trees]; d, n = max(w, key=lambda q: q[0]); left = d
            if d <= gap: break
            ch.bend(P, self.sk.rig, self.l, P[self.l[2]].to_translation() + n * (d + gap))
        return left
    def palm(self, P): v = self.sk.at(P)[self.hand]; return Vector(v.mean(0)) if len(v) else P[self.l[2]].to_translation()
    def close(self, P, tree, most=80):
        """Fingers bend until they touch."""
        if tree is None: return
        R = self.sk.rig
        for f in self.fingers:
            pts = np.where(np.isin(self.sk.bone, [b.name for b in f]))[0]
            if not len(pts): continue
            for b in f:
                h = P[b.name].to_translation(); d = (P[b.name].to_3x3() @ Vector((0, 1, 0))).normalized(); c = tree.find_nearest(h)[0]
                if c is None: break
                ax = d.cross(c - h)
                if ax.length < 1e-6: continue
                ax.normalize()
                for _ in range(most // 8):
                    old = {x.name: P[x.name].copy() for x in [b, *b.children_recursive]}; ch.turn(P, R, b.name, Quaternion(ax, math.radians(8)))
                    if deepest(self.sk.at(P)[pts], tree, .05 * self.sk.H)[0] > .002: P.update(old); break


def reach(rig, jobs, blend=8, gap=.003, avoid=(), grip=True):
    """jobs: dicts with side, first, last, to and on. to: a point in the world, or on the surface of the object `on`, which it then follows."""
    s = bpy.context.scene; F = list(range(s.frame_start, s.frame_end + 1)); sk = Skin(rig); hold = carried(rig, sk); A = {j['side']: Arm(sk, j['side'], hold[j['side']]) for j in jobs}; moved = bool(rig.animation_data and rig.animation_data.action); P, W = [], []; miss = {}; s.frame_set(jobs[0]['first'])
    for j in jobs: j['local'] = j['on'].matrix_world.inverted() @ Vector(j['to']) if j.get('on') else None
    for f in F: s.frame_set(f); P.append({p.name: p.matrix.copy() for p in rig.pose.bones}); W.append(rig.matrix_world.copy())
    for f, p, w in zip(F, P, W):
        now = [j for j in jobs if j['first'] - blend < f < j['last'] + blend]
        if not now: continue
        s.frame_set(f); body = sk.tree(sk.at(p)); things = {o: solid(o, rig) for o in {*avoid, *(j['on'] for j in now if j.get('on'))}}
        for side in {j['side'] for j in now}:
            a = A[side]; x0 = p[a.l[2]].to_translation(); goal = x0.copy(); total = 0
            for j in [j for j in now if j['side'] == side]:
                t = ch.ease(min(1, max(0, 1 - max(j['first'] - f, f - j['last'], 0) / blend))); q = j['on'].matrix_world @ j['local'] if j.get('on') else Vector(j['to']); goal += ((w.inverted() @ q) - (a.palm(p) - x0) - x0) * t; total = max(total, t)
            ch.bend(p, rig, a.l, goal); a.out(p, list(things.values()), body, gap); J = max((j for j in now if j['side'] == side), key=lambda j: -max(j['first'] - f, f - j['last'], 0))
            if grip and J.get('on') and J['first'] <= f <= J['last']: a.close(p, things[J['on']]); d = min((things[J['on']].find_nearest(Vector(v))[3] for v in few(sk.at(p)[a.hand], 120)), default=9); miss[side] = max(miss.get(side, 0), d)
    ch.write(rig, P, F, 'reach', W if moved else None); s.frame_set(F[0]); return {'gap_m': {k: round(v, 3) for k, v in miss.items()}, 'problems': clash(rig, F, [o for o in {*avoid, *(j['on'] for j in jobs if j.get('on'))}])['problems'] + [f'hand {k} does not reach, {v:.2f} m are missing' for k, v in miss.items() if v > .03]}


def keep_out(rig, things=(), first=None, last=None, gap=.003):
    """Repairs an existing movement. The push is spread over the pictures before and after, so nothing jumps."""
    s = bpy.context.scene; first, last = first or s.frame_start, last or s.frame_end; F = list(range(first, last + 1)); sk = Skin(rig); hold = carried(rig, sk); moved = bool(rig.animation_data and rig.animation_data.action); P, W, T = [], [], []; A = {}
    for f in F:
        s.frame_set(f); bpy.context.view_layer.update(); P.append({p.name: p.matrix.copy() for p in rig.pose.bones}); W.append(rig.matrix_world.copy()); T.append([solid(o, rig) for o in things])
        if not A: A = {q: Arm(sk, q, hold[q]) for q in sk.arm}
    for q, a in A.items():
        D = np.zeros((len(F), 3))
        for i, p in enumerate(P): t = {n: m.copy() for n, m in p.items()}; a.out(t, T[i], sk.tree(sk.at(t)), gap); D[i] = t[a.l[2]].to_translation() - p[a.l[2]].to_translation()
        if np.abs(D).max() < 1e-6: continue
        g = np.exp(-.5 * (np.arange(-6, 7) / 2.5) ** 2); g /= g.sum(); E = np.stack([np.convolve(np.pad(D[:, c], 6, 'edge'), g, 'valid') for c in range(3)], 1)
        for i, p in enumerate(P): ch.bend(p, rig, a.l, p[a.l[2]].to_translation() + Vector(E[i])); a.out(p, T[i], sk.tree(sk.at(p)), gap)
    ch.write(rig, P, F, 'kept out', W if moved else None); return clash(rig, F, things)


def clash(rig, frames, things=(), allow=.012):
    """Hands, arms and held things that are inside the own body, the face or a thing. allow: share of the height, about 2 cm, for soft clothes."""
    s = bpy.context.scene; sk = Skin(rig); hold = carried(rig, sk); worst = {}; A = None
    for f in frames:
        s.frame_set(f); p = {b.name: b.matrix.copy() for b in rig.pose.bones}; A = A or {q: Arm(sk, q, hold[q]) for q in sk.arm}; v = sk.at(p); body = sk.tree(v); far = .16 * sk.H; T = [(o.name, solid(o, rig)) for o in things]
        for q, a in A.items():
            side = {'r': 'right', 'l': 'left'}[q]
            for t, d in [(f'the {side} hand or arm goes into the own body', deepest(v[a.idx], body, far)[0]), (f"{', '.join(o.name for o in hold[q])} in the {side} hand goes into the body", deepest(a.held(p), body, far * 2)[0])] + [(f'the {side} hand goes into {n}', deepest(v[a.idx], t, far)[0]) for n, t in T]:
                if d > worst.get(t, (0,))[0]: worst[t] = (d, f)
    return {'worst': {t: (round(d, 3), f) for t, (d, f) in worst.items()}, 'problems': [f'{t}, {d * 100:.0f} cm deep at frame {f}' for t, (d, f) in worst.items() if d > allow * sk.H]}


def steer(rig, wheel, first, last, at=(100, -100), avoid=()):
    """Both hands on the rim. at: angle from the top for the left and the right hand of the driver, 90 is the middle."""
    s = bpy.context.scene; s.frame_set(first); V = np.array([tuple(wheel.matrix_world @ v.co) for v in wheel.data.vertices]); c = V.mean(0); n = np.linalg.svd(V - c, full_matrices=False)[2][2]; r = np.linalg.norm(V - c, axis=1); n = Vector(n); chest = rig.matrix_world @ rig.pose.bones[ch.names(rig)['chest']].matrix.to_translation(); n = n if n.dot(chest - Vector(c)) > 0 else -n
    up = (Vector((0, 0, 1)) - n * n.z).normalized(); left = up.cross(n) * -1; left = left if left.dot((rig.matrix_world @ rig.pose.bones[ch.names(rig)['hand_l']].matrix.to_translation()) - (rig.matrix_world @ rig.pose.bones[ch.names(rig)['hand_r']].matrix.to_translation())) > 0 else -left; R = float(np.percentile(r, 97)); J = []
    for side, a in zip('lr', at): a = math.radians(a); d = up * math.cos(a) + left * math.sin(a); J.append(dict(side=side, to=Vector(c) + d * R * .96 + n * .02, on=wheel, first=first, last=last))
    return reach(rig, J, avoid=avoid)


def mouth(rig):
    """A point just in front of the lips: the front of the head, one third up."""
    sk = Skin(rig); k = ch.skeleton(rig); P = {p.name: p.matrix.copy() for p in rig.pose.bones}; h = ch.names(rig)['head']; B = rig.data.bones; own = {b.name for b in [B[h], *B[h].children_recursive]}; v = sk.at(P)[np.isin(sk.bone, list(own))]; W = rig.matrix_world; v = np.array([tuple(W @ Vector(q)) for q in v]); a = ch.facing(rig, k); f = np.array(tuple(a)); z = v[:, 2].min() + .33 * np.ptp(v[:, 2]); q = v[np.abs(v[:, 2] - z) < .12 * np.ptp(v[:, 2])]; return Vector(q[np.argmax(q @ f)] + f * .01)


def eat(rig, side, bowl, times, rest=12):
    """Hand to the bowl, to the lips, back. times: the pictures in which the hand is at the lips."""
    s = bpy.context.scene; J = []
    for t in times: s.frame_set(t); m = mouth(rig); s.frame_set(max(s.frame_start, t - rest)); V = [bowl.matrix_world @ v.co for v in bowl.data.vertices]; top = max(v.z for v in V); c = sum(V, Vector()) / len(V); J += [dict(side=side, to=(c.x, c.y, top + .01), first=t - rest, last=t - rest + 1), dict(side=side, to=m, first=t, last=t + 2)]
    return reach(rig, J, blend=max(3, rest - 2), avoid=[bowl])


def test():
    bad = []
    def say(n, ok, t): print(f"{'ok    ' if ok else 'FAILED'} {n}: {t}", flush=True); ok or bad.append(n)
    def person(): ch.fresh(); o = ch.body(); r = ch.rig_human(o); s = bpy.context.scene; s.frame_start, s.frame_end = 1, 40; return o, r
    def cube(name, size, at): bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.data.transform(Matrix.Diagonal((*size, 1))); o.location = at; bpy.context.view_layer.update(); return o
    def pose(r, turns): bpy.context.scene.frame_set(1); P = {p.name: p.matrix.copy() for p in r.pose.bones}; n = ch.names(r); [ch.turn(P, r, n[b], q) for b, q in turns]; ch.write(r, [P, P], [1, 40], 'pose')
    o, r = person(); face = Vector((0, -1, 0)); say('clean figure', not clash(r, [1, 40])['problems'], clash(r, [1])['worst'])
    wall = cube('wall', (3, .2, 3), (0, -.45, 1.4)); q = reach(r, [dict(side='r', to=(-.2, -.45, 1.35), on=wall, first=15, last=40)]); say('hand on a wall, not in it', not q['problems'], q)
    o, r = person(); pose(r, [('arm_r', Quaternion((0, 0, 1), math.radians(80))), ('forearm_r', Quaternion((0, 0, 1), math.radians(20)))]); wall = cube('wall', (3, .2, 3), (0, -.45, 1.4)); a = clash(r, [1, 40], [wall]); b = keep_out(r, [wall]); say('arm in a wall is found and repaired', a['problems'] and not b['problems'], f"{a['problems']} then {b['problems']}")
    o, r = person(); pose(r, [('arm_l', Quaternion((0, 1, 0), math.radians(55))), ('forearm_l', Quaternion((0, 1, 0), math.radians(105)))]); a = clash(r, [1, 40]); b = keep_out(r); say('hand in the own body is found and repaired', a['problems'] and not b['problems'], f"{a['problems']} then {b['problems']}")
    o, r = person(); P = {p.name: p.matrix.copy() for p in r.pose.bones}; ch.bend(P, r, ['arm_l', 'forearm_l', 'hand_l'], Vector((.1, -.3, 1.1))); ch.write(r, [P, P], [1, 40], 'holds'); bpy.context.scene.frame_set(1); box = cube('popcorn', (.18, .18, .24), (.02, -.17, 1.12)); ch.attach(box, r, 'hand_l'); a = clash(r, [1, 40]); b = keep_out(r); say('box in the hand comes out of the body', any('popcorn' in x for x in a['problems']) and not b['problems'], f"{a['problems']} then {b['problems']}")
    o, r = person(); bowl = cube('bowl', (.2, .2, .1), (-.1, -.42, 1.05)); q = eat(r, 'r', bowl, [20]); s = bpy.context.scene; s.frame_set(20); m = mouth(r); sk = Skin(r); d = min((r.matrix_world @ Vector(v) - m).length for v in sk.at({p.name: p.matrix.copy() for p in r.pose.bones})[sk.part == 'hand_r']); say('eating: at the lips and not in them', not q['problems'] and d < .06, f"{d * 100:.1f} cm from the lips, {q['problems']}")
    o, r = person(); bpy.ops.mesh.primitive_torus_add(major_radius=.18, minor_radius=.015, major_segments=48, minor_segments=12); w = bpy.context.object; w.name = 'steering wheel'; w.rotation_mode = 'QUATERNION'; tilt = Quaternion((1, 0, 0), math.radians(65)); w.location = (0, -.42, 1.12)
    for f, a in ((1, 0), (20, 25), (40, -25)): w.rotation_quaternion = tilt @ Quaternion((0, 0, 1), math.radians(a)); w.keyframe_insert('rotation_quaternion', frame=f)
    q = steer(r, w, 1, 40); say('both hands on a wheel that turns', not q['problems'] and len(q['gap_m']) == 2, q)
    print(f'{len(bad)} failed'); return bad


if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('--test', action='store_true'); A = A.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    if A.test: sys.exit(1 if test() else 0)
    print(__doc__)
