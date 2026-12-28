"""Real physics of what moves: people, zombies, cars, falling things. Measures a scene against it and repairs stiff bodies.

    import motion
    motion.person(rig, range(1, 121))                       stiff body, no weight, too fast, off balance, starts and stops like a machine
    motion.follow(rig, 1, 120)                              an arm movement goes through hips, back and shoulders. Hands and feet stay where they are
    motion.car(car, range(1, 121), [road])                  slides sideways, wheels do not fit the way, no braking, leaves the road
    motion.falls(obj, range(1, 40))                         falls as heavy as it should: 9.81 m/s2 and not a slow drop

    blender -b --factory-startup -P motion.py -- --test

LAW holds usual values in metres and seconds. A dream, slow motion or a cartoon may break them on purpose, then say so in the plan."""
import bpy, argparse, math, os, re, sys
import numpy as np
from mathutils import Matrix, Quaternion, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import character as ch, world
LAW = {
    'person': dict(walk=(.8, 1.9), run=(2.2, 7.0), steps_a_minute=(90, 135), gain=4.0, brake=5.0, turn=300, mass=75),
    'zombie': dict(walk=(.2, 1.0), run=(1.5, 5.0), steps_a_minute=(40, 100), gain=2.0, brake=3.0, turn=120, mass=65),
    'child': dict(walk=(.6, 1.5), run=(1.8, 5.0), steps_a_minute=(110, 170), gain=4.0, brake=5.0, turn=360, mass=30),
    'car': dict(town=(3, 14), country=(14, 28), gain=4.0, brake=8.0, brake_wet=5.0, side=7.0, side_wet=4.5, slip_degrees=8, mass=1500),
    'fall': dict(gravity=9.81, person_floor=.45, rain=(4, 9), snow=(.5, 1.5), leaf=(.8, 2.0)),
}


def poses(rig, F):
    s = bpy.context.scene; P, W = [], []
    for f in F: s.frame_set(f); P.append({p.name: p.matrix.copy() for p in rig.pose.bones}); W.append(rig.matrix_world.copy())
    return P, W


def kind(rig): return 'zombie' if any(w in (rig.name + ' '.join(o.name for o in ch.meshes(rig))).lower() for w in ('zombie', 'undead')) else 'person'


def smoothed(a, w):
    g = np.exp(-.5 * (np.arange(-3 * w, 3 * w + 1) / w) ** 2); g /= g.sum(); a = np.asarray(a, float); a = a[:, None] if a.ndim == 1 else a; return np.stack([np.convolve(np.pad(a[:, c], 3 * w, 'edge'), g, 'valid') for c in range(a.shape[1])], 1)


def person(rig, F, what=None):
    """Numbers and faults of one figure."""
    F = list(F); what = what or kind(rig); law = LAW[what]; fps = bpy.context.scene.render.fps; k = ch.skeleton(rig); n = ch.names(rig); P, W = poses(rig, F); leg = ch.legs_long(rig, k); bad = []; at = lambda b: np.array([tuple(w @ p[b].to_translation()) for p, w in zip(P, W)])
    hip = at(k['hips']); v = np.gradient(smoothed(hip, max(1, fps // 8)), 1 / fps, axis=0) if len(F) > 4 else np.zeros_like(hip); sp = np.linalg.norm(v[:, :2], axis=1); acc = np.abs(np.gradient(sp, 1 / fps)) if len(F) > 4 else sp * 0; r = {'kind': what, 'speed': round(float(np.median(sp)), 2), 'fastest': round(float(sp.max()), 2), 'gain': round(float(acc.max()), 1)}
    if sp.max() > law['run'][1]: bad.append(f'moves at {sp.max():.1f} m/s, a {what} runs at most {law["run"][1]:.0f}')
    if acc.max() > 2 * max(law['gain'], law['brake']): bad.append(f'starts or stops with {acc.max():.0f} m/s2 as if it had no weight, a {what} manages {law["brake"]:.0f}')
    if 'chest' in n and len(F) > 6:                                              # the arm works, the body does not
        c = [p[n['chest']] for p in P]; rel = lambda b: np.array([tuple(m.inverted() @ p[b].to_translation()) for m, p in zip(c, P)]); q0 = c[0].to_quaternion(); h0 = P[0][k['hips']].to_quaternion(); w0 = W[0].to_quaternion()
        for s in 'rl':
            if f'hand_{s}' not in n: continue
            h = rel(n[f'hand_{s}']) * W[0].to_scale().z; m = max(8, fps // 2); a = max(np.linalg.norm(np.ptp(h[i:i + m], axis=0)) for i in range(0, max(1, len(h) - m), 2)); i = max(range(0, max(1, len(h) - m), 2), key=lambda i: np.linalg.norm(np.ptp(h[i:i + m], axis=0)))
            t = max(math.degrees((c[i].to_quaternion()).rotation_difference(c[j].to_quaternion()).angle) for j in range(i, min(len(c), i + m))); b = float(np.linalg.norm(np.ptp(np.array([tuple(p[k['hips']].to_translation()) for p in P[i:i + m]]), axis=0))); r[f'arm_{s}'] = (round(float(a), 2), round(t, 1))
            if a > .45 * leg and t < 2.0: bad.append(f"only the {'right' if s == 'r' else 'left'} arm moves, {a:.1f} m in half a second, and the body stays stiff (frame {F[i]})")
        q = [x.to_quaternion() for x in c]; t = max(math.degrees(q[0].rotation_difference(x).angle) for x in q); r['back_turns'] = round(t, 1)
        if np.median(sp) > .3 and len(F) > fps and t < 1.5: bad.append('walks like a robot: legs move, hips and back stay stiff')
    feet = [at(l[2])[:, :2] for l in k['legs']]; mid = np.mean([at(b) for b in {k['hips'], n.get('chest', k['hips']), n.get('head', k['hips'])}], axis=0)[:, :2]      # rough centre of mass
    if len(feet) == 2:
        a, b = feet; d = b - a; t = np.clip(((mid - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1)[:, None]; off = np.linalg.norm(mid - (a + d * t), axis=1); low = hip[:, 2] - min(at(l[2])[:, 2].min() for l in k['legs']) > .6 * leg; out = (off > .42 * leg) & (sp < .3) & low; run = max([y - x + 1 for x, y in ch.runs(out)] or [0]); r['off_balance_m'] = round(float(off.max()), 2)
        if run > .6 * fps: bad.append(f'leans {off[out].max():.2f} m out of balance for {run / fps:.1f} s and does not fall')
    r['problems'] = bad; return r


def follow(rig, first, last, strength=1.0):
    """Kinetic chain. A person starts a reach in the hips, then the back turns, then the shoulder and the arm at the end. The weight goes to the side
    of the hand. Hands and feet keep their places, so grips and steps stay right."""
    F = list(range(first, last + 1)); fps = bpy.context.scene.render.fps; k = ch.skeleton(rig); n = ch.names(rig); P, W = poses(rig, F); leg = ch.legs_long(rig, k) / W[0].to_scale().z; moved = rig.animation_data and rig.animation_data.action; sp = k['spine']; A = {}
    face = [w.inverted().to_3x3() @ ch.facing(rig, k) for w in W[:1]][0].normalized(); up = (W[0].inverted().to_3x3() @ Vector((0, 0, 1))).normalized(); right = face.cross(up)
    for s in 'rl':
        if f'hand_{s}' in n: A[s] = np.array([tuple(p[n[f'hand_{s}']].to_translation() - p[n[f'arm_{s}']].to_translation()) for p in P])
    reach = sum(a - np.median(a, axis=0) * .5 - a[0] * .5 for a in A.values()); early = lambda a, d: np.roll(a, -d, 0) if d <= 0 else np.concatenate([a[d:], np.repeat(a[-1:], d, 0)]); w = max(1, round(fps / 12)); d1, d2 = round(.16 * fps), round(.08 * fps); R1, R2 = smoothed(early(reach, d1), w), smoothed(early(reach, d2), w); f_, r_, u_ = (np.array(tuple(x)) for x in (face, right, up)); yaw = {}
    for s, a in A.items(): yaw[s] = (a - a[0]) @ f_ * (1 if s == 'r' else -1)
    Y = sum(yaw.values()); Y1, Y2 = smoothed(early(Y[:, None], d1), w)[:, 0], smoothed(early(Y[:, None], d2), w)[:, 0]; lim = lambda x, m: float(m * np.tanh(x / m))
    for i, p in enumerate(P):
        hold = {b: p[b].to_translation() for l in k['legs'] for b in [l[2]]}; hand = {s: p[n[f'hand_{s}']].to_translation() for s in A}; q = strength / leg
        side, fwd, lift = float(R1[i] @ r_), float(R1[i] @ f_), float(R2[i] @ u_); M = Matrix.Translation(right * lim(side * .16, .10 * leg) * strength + face * lim(fwd * .12, .08 * leg) * strength - up * abs(lim(fwd * .05, .03 * leg)) * strength)
        for b in p: p[b] = M @ p[b]
        ch.turn(p, rig, k['hips'], Quaternion(up, math.radians(lim(Y1[i] * q * 12, 10))))
        if sp and n.get('chest'): ch.turn(p, rig, n['chest'], Quaternion(up, math.radians(lim(Y2[i] * q * 22, 18))) @ Quaternion(right, math.radians(-lim(float(R2[i] @ f_) * q * 9, 9) + lim(lift * q * 5, 5))) @ Quaternion(face, math.radians(lim(float(R2[i] @ r_) * q * 8, 8))))
        for l in k['legs']: ch.bend(p, rig, l, hold[l[2]], pole=face)
        for s in A: ch.bend(p, rig, [n[f'arm_{s}'], n[f'forearm_{s}'], n[f'hand_{s}']], hand[s])
    ch.write(rig, P, F, 'whole body', W if moved else None); return person(rig, F)


def car(o, F, roads=(), wet=False):
    """Does the car drive or does it slide? Direction, wheels, braking, road under the wheels."""
    F = list(F); s = bpy.context.scene; fps = s.render.fps; law = LAW['car']; W = world.find_wheels(o); bad = []; X = []; hubs = []; Q = []; g = ch.Ground(list(roads)) if roads else None; off = []; O = []
    for f in F:
        s.frame_set(f); bpy.context.view_layer.update(); O.append(o.matrix_world.to_quaternion()); c = [sum(world.whole(w), Vector()) / 2 for w in W]; X.append(tuple(sum(c, Vector()) / len(c)) if c else tuple(o.matrix_world.translation)); hubs.append([tuple(q) for q in c]); Q.append([w.matrix_world.to_quaternion() for w in W])
        if g: off.append(sum(g.z(q.x, q.y, None) is None for q in (c or [o.matrix_world.translation])))
    X = np.array(X); d = np.diff(X, axis=0); step = np.linalg.norm(d[:, :2], axis=1); v = step * fps; go = float(step.sum()); r = {'metres': round(go, 1), 'fastest': round(float(v.max()), 1) if len(v) else 0, 'wheels': len(W)}
    if go < .3: r['problems'] = []; return r
    if not roads: bad.append('drives where no road is known')
    elif np.mean(np.array(off) > 0) > .03: bad.append(f'leaves the road in {np.mean(np.array(off) > 0):.0%} of the pictures, first at frame {F[int(np.argmax(np.array(off) > 0))]}: there is no road where it drives')
    if len(W) >= 2:
        H = np.array(hubs)[:, :, :2]; far = max(((i, j) for i in range(len(W)) for j in range(i)), key=lambda q: np.linalg.norm(H[0, q[0]] - H[0, q[1]])); own = np.array([tuple((O[0].inverted() @ (Vector(hubs[0][i]) - Vector(X[0])))) for i in range(len(W))]); a = int(np.argmax(np.ptp(own, axis=0))); ax = Vector([float(i == a) for i in range(3)]); h = np.array([tuple(q @ ax) for q in O])[:-1, :2]; u = d[:, :2] / np.maximum(step, 1e-9)[:, None]; c = np.abs((h * u).sum(1)) / np.maximum(np.linalg.norm(h, axis=1), 1e-9); ang = np.degrees(np.arccos(np.clip(c, 0, 1))); m = v > .4
        if m.any() and np.percentile(ang[m], 90) > law['slip_degrees'] + 6: i = int(np.argmax(np.where(m, ang, 0))); bad.append(f'slides sideways: the nose points {ang[i]:.0f} degrees away from the way it goes (frame {F[i]})')
        rad = [(world.whole(w)[1].z - world.whole(w)[0].z) / 2 for w in W]; roll = np.array([[abs((O[i].inverted() @ Q[i][j]).rotation_difference(O[i + 1].inverted() @ Q[i + 1][j]).angle) for j in range(len(W))] for i in range(len(F) - 1)]); roll = np.minimum(roll, 2 * math.pi - roll); e = float((roll * np.array(rad)).mean(1).sum()); r['wheels_roll'] = round(e, 1); fast = float((step / max(min(rad), .05)).max()) > math.pi
        if not fast and e < .6 * go: bad.append(f'the wheels roll {e:.1f} m while the car goes {go:.1f} m: it slides on standing wheels')
        elif not fast and e > 1.6 * go: bad.append(f'the wheels roll {e:.1f} m while the car goes only {go:.1f} m: they spin on the spot')
    sm = smoothed(v, max(1, fps // 8))[:, 0]; acc = np.gradient(sm, 1 / fps) if len(sm) > 3 else sm * 0; r['brake'] = round(float(-acc.min()), 1); most = law['brake_wet'] if wet else law['brake']
    if -acc.min() > 1.5 * most: bad.append(f'stops with {-acc.min():.0f} m/s2 as if against a wall, tyres manage {most:.0f}')
    if acc.max() > 2.5 * law['gain']: bad.append(f'gains speed with {acc.max():.0f} m/s2, a car manages {law["gain"]:.0f}')
    slow = (v < .8) & (v > .02); run = max([y - x + 1 for x, y in ch.runs(slow)] or [0])
    if v.max() > 2 and run > 1.5 * fps: bad.append(f'creeps on for {run / fps:.1f} s and does not come to a stop')
    r['problems'] = bad; return r


def falls(o, F):
    """For something that was moved by hand through the air."""
    s = bpy.context.scene; fps = s.render.fps; z = []
    for f in F: s.frame_set(f); z.append(o.matrix_world.translation.z)
    z = np.array(z); v = np.diff(z) * fps; m = [(a, b) for a, b in ch.runs(v < -.4) if b - a >= 4]; bad = []; g = None
    if m: a, b = max(m, key=lambda q: q[1] - q[0]); g = float(-np.polyfit(np.arange(b - a + 1) / fps, v[a:b + 1], 1)[0]); (g < 6.5 or g > 13) and z[a] - z[b] > .12 and bad.append(f'falls with {g:.1f} m/s2 and not with 9.8: {"too light, like paper" if g < 9 else "pulled down"}')
    return {'gravity': g and round(g, 1), 'problems': bad}


DROP = r'(?<![a-z])(drop|droplet|blood|splash|splatter|spray|crumb|debris|shard|gravel|popcorn piece)s?(?![a-z])'


def hangs(o, F):
    """A drop or a splinter in the air must fly in a curve and come down. Finds those that stand still in the air or float."""
    s = bpy.context.scene; fps = s.render.fps; dg = None; P = []
    for f in F:
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); p = o.matrix_world.translation.copy(); low = min((o.matrix_world @ Vector(c)).z for c in o.bound_box); q = Vector((p.x, p.y, low + .02)); ok = False
        for _ in range(12):                                                      # past itself and its neighbours of the same kind
            ok, at, _n, _i, hit, _m = s.ray_cast(dg, q, Vector((0, 0, -1)))
            if not ok or not re.search(DROP, hit.name, re.I): break
            q = at - Vector((0, 0, 1e-4))
        P.append((tuple(p), ok and low - at.z < .03))
    z = np.array([p[2] for p, _ in P]); air = ~np.array([t for _, t in P]); runs_ = [(a, b) for a, b in ch.runs(air) if b - a >= max(4, fps // 5)]
    for a, b in runs_:
        t = np.arange(b - a + 1) / fps; g = float(-2 * np.polyfit(t, z[a:b + 1], 2)[0])
        if g < 5: return {'gravity': round(g, 1), 'problems': [f'hangs in the air for {(b - a) / fps:.1f} s' if g < 1 else f'floats down with {g:.1f} m/s2']}
    return {'problems': []}


def throw(objs, at, first, last, speed=4.0, to=(0, 0, 1), spread=.6, ground=0.0, seed=1, liquid=True):
    """Drops, crumbs or splinters fly from a place in true curves. Drops stretch along their way and lie flat where they land. at: point in the world."""
    s = bpy.context.scene; fps = s.render.fps; rng = np.random.default_rng(seed); g = LAW['fall']['gravity']; d = Vector(to).normalized(); at = Vector(at)
    for o in objs:
        v = (d + Vector(rng.normal(0, spread, 3))).normalized() * speed * rng.uniform(.5, 1.2); base = np.array(o.scale); o.animation_data_clear(); o.rotation_mode = 'QUATERNION'; h = min(c[2] for c in o.bound_box) * base[2]; land = None
        for f in range(first, last + 1):
            t = (f - first) / fps; p = at + v * t - Vector((0, 0, g * t * t / 2)); w = v - Vector((0, 0, g * t))
            if land is None and p.z + h <= ground and w.z < 0: land = Vector((p.x, p.y, ground + .001 + abs(h) * (.12 if liquid else 1)))
            k = 1 + min(1.5, w.length * .12) if liquid else 1; o.location = land or p; o.rotation_quaternion = Quaternion() if land else w.to_track_quat('Z', 'Y'); o.scale = base * ((1.9, 1.9, .12) if land and liquid else (1, 1, 1) if land else (k ** -.5, k ** -.5, k))
            for c in ('location', 'rotation_quaternion', 'scale'): o.keyframe_insert(c, frame=f)
        for f, x in ((first - 1, True), (first, False)): o.hide_render = x; o.keyframe_insert('hide_render', frame=f)
        o.hide_render = False


def test():
    bad = []; s = None
    def say(n, ok, t): print(f"{'ok    ' if ok else 'FAILED'} {n}: {t}", flush=True); ok or bad.append(n)
    def fresh(last=48): ch.fresh(); s = bpy.context.scene; s.frame_start, s.frame_end = 1, last; return s
    s = fresh(); o = ch.body(); r = ch.rig_human(o); n = ch.names(r); P = [{p.name: p.matrix.copy() for p in r.pose.bones} for _ in range(48)]; feet = {q: P[0][q].to_translation().copy() for q in ('foot_r', 'foot_l')}
    for i, p in enumerate(P): a = math.sin(max(0, min(1, (i - 14) / 10)) * math.pi / 2); ch.bend(p, r, ['arm_r', 'forearm_r', 'hand_r'], Vector((-.3, .1, 1.0)).lerp(Vector((-.1, -.52, 1.45)), a))
    ch.write(r, P, list(range(1, 49)), 'reach'); a = person(r, range(1, 49)); s.frame_set(40); h0 = r.pose.bones['hand_r'].matrix.to_translation().copy(); b = follow(r, 1, 48); s.frame_set(40); d = (r.pose.bones['hand_r'].matrix.to_translation() - h0).length; e = max((r.pose.bones[q].matrix.to_translation() - v).length for q, v in feet.items()); c = person(r, range(1, 49)); say('stiff body behind a moving arm', any('only the' in x for x in a['problems']) and not c['problems'] and d < .02 and e < .01, f"{a['problems']} then {c['problems']}, back turns {c['arm_r'][1]} degrees, hand moved {d * 100:.1f} cm, feet {e * 100:.1f} cm")
    s = fresh(96); o = ch.body(); r = ch.rig_human(o); ch.gait(r); g = ch.terrain('flat'); bpy.context.view_layer.update(); ch.walk(r, [(0, 0), (12, 0)], g, 1, 96); a = person(r, range(1, 97)); say('a walking person is right', not a['problems'], a)
    s = fresh(30); o = ch.body(); r = ch.rig_human(o); [(setattr(r, 'location', (x, 0, 0)), r.keyframe_insert('location', frame=f)) for f, x in ((1, 0), (14, 0), (16, 1.6), (30, 1.6))]; a = person(r, range(1, 31)); say('no weight', any('no weight' in x for x in a['problems']), a['problems'])
    def make(way, turn=0, roll=True, road=True, laid=False):
        s = fresh(72); bpy.ops.mesh.primitive_cube_add(size=1); c = bpy.context.object; c.name = 'car'; c.data.transform(Matrix.Diagonal((4.3, 1.8, .9, 1))); W = []
        for x in (-1.35, 1.35):
            for y in (-.85, .85): bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.33, depth=.22); w = bpy.context.object; w.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X')); w.name = 'wheel'; w.parent = c; w.location = (x, y, -.5); W.append(w)
        bpy.ops.mesh.primitive_cube_add(size=1); t = bpy.context.object; t.name = 'road'; t.data.transform(Matrix.Diagonal((80 if road else 14, 8, .1, 1))); t.location.z = -.05; c.rotation_euler.z = math.radians(turn); R = Matrix.Rotation(math.pi / 2, 4, 'X')
        if laid: c.data.transform(R); c.rotation_euler.x = -math.pi / 2; [setattr(w, 'location', R @ w.location) for w in W]   # as many downloaded cars: the main part lies on its side in the file
        for f in range(1, 73):
            x = way(f); c.location = (x, 0, .83); c.keyframe_insert('location', frame=f)
            for w in W: w.rotation_euler = (0, x / .33 if roll else 0, 0); laid and setattr(w, 'rotation_mode', 'QUATERNION'); laid and setattr(w, 'rotation_quaternion', (R @ Matrix.Rotation(x / .33 if roll else 0, 4, 'Y')).to_quaternion()); w.keyframe_insert('rotation_quaternion' if laid else 'rotation_euler', frame=f)
        bpy.context.view_layer.update(); return c, t
    v0, a0 = 9.0, 5.0; stop = lambda f: (lambda t: v0 * t if t < 1 else v0 + (v0 * min(t - 1, v0 / a0) - .5 * a0 * min(t - 1, v0 / a0) ** 2))((f - 1) / 24) - 8
    for t, k, want in (('car brakes and stops', {}, None), ('car slides sideways', dict(turn=35), 'sideways'), ('car that lies turned in its file', dict(laid=True), None), ('the same car sideways', dict(laid=True, turn=35), 'sideways'), ('standing wheels', dict(roll=False), 'standing wheels'), ('no road', dict(road=False), 'no road')): c, g = make(stop, **k); a = car(c, range(1, 73), [g]); say(t, (not a['problems']) if want is None else any(want in x for x in a['problems']), a)
    c, g = make(lambda f: min(f, 24) * .375 - 8); a = car(c, range(1, 73), [g]); say('stops as against a wall', any('wall' in x for x in a['problems']), a['problems'])
    c, g = make(lambda f: (min(f, 24) * .3 - 8) + max(0, f - 24) * .02); a = car(c, range(1, 73), [g]); say('creeps on', any('creeps' in x for x in a['problems']), a['problems'])
    s = fresh(24); bpy.ops.mesh.primitive_cube_add(size=.2); o = bpy.context.object
    for name, g, ok in (('falls right', 9.81, True), ('falls like paper', 2.5, False)):
        for f in range(1, 14): o.location.z = 5 - .5 * g * ((f - 1) / 24) ** 2; o.keyframe_insert('location', frame=f)
        a = falls(o, range(1, 14)); say(name, (not a['problems']) == ok, a)
    s = fresh(30); bpy.ops.mesh.primitive_plane_add(size=20); D = []
    for i in range(6): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.02, location=(i * .2, 0, 1.5)); D.append(bpy.context.object); D[-1].name = 'blood drop'
    bpy.context.view_layer.update(); a = [hangs(o, range(1, 31))['problems'] for o in D]; throw(D, (0, 0, 1.2), 1, 30); b = [hangs(o, range(1, 31))['problems'] for o in D]; say('drops fly in curves and land', all(a) and not any(b), f'{a[0]} then {b}')
    print(f'{len(bad)} failed'); return bad


if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('--test', action='store_true'); A = A.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    if A.test: sys.exit(1 if test() else 0)
    print(__doc__)
