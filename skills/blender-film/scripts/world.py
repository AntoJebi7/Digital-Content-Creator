"""Scenes that make sense: roads that reach the door, cars that roll, nothing floats, looked at from all sides.

    blender film.blend -b -P world.py -- --look [--frames 1,60,120] [--out look]     faults and a sheet of pictures from 6 sides
    blender -b --factory-startup -P world.py -- --test
    blender -b --factory-startup -P world.py -- --cars folder                         tries your own vehicles

In your own scene script:  import world
    r = world.road(terrain, start=(-40, -5), end=(12, 8), width=4.5, keep=[house], clear=trees, park=(7, 9))
    world.drive(car, r, start=1, end=200, speed=8, wheels=[...], front='-Y')
    print(world.check(ground=[terrain, r['road']], moving=[car], frames=[1, 100, 200]))
terrain must be a fine grid mesh. trees that stand on the road are taken away, the ground is levelled below the road."""
import bpy, argparse, heapq, json, math, os, re, sys
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import character as ch, model


def air(o):
    """Fog, rain, smoke: seen but not solid, so nothing can bump into it."""
    if re.search(r'\b(rain|snow|fog|mist|smoke|sparks|drizzle)\b', o.name, re.I): return True
    m = [q.material for q in o.material_slots if q.material and q.material.node_tree]; outs = [n for q in m for n in q.node_tree.nodes if n.type == 'OUTPUT_MATERIAL']
    return bool(outs) and all(n.inputs['Volume'].is_linked and not n.inputs['Surface'].is_linked for n in outs)
def foot(o):
    P = [o.matrix_world @ Vector(c) for c in o.bound_box]; return Vector(map(min, zip(*P))), Vector(map(max, zip(*P)))
def exact(o):
    """Box around the real points as they are at this frame. A turned wheel is not as large as its turned box."""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', a); e.to_mesh_clear(); M = np.array(o.matrix_world); a = a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; return Vector(a.min(0).tolist()), Vector(a.max(0).tolist())
def road(terrain, start, end, width=4.5, keep=(), clear=(), park=None, bend=8.0, steep=.12, mat=None, name='road'):
    """Finds a way that is not too steep and goes round what must stay, levels the ground, builds the road and a place to park."""
    g = ch.Ground(terrain); lo, hi = foot(terrain); step = max(.5, min(2.0, (Vector(start) - Vector(end)).length / 60)); nx, ny = int((hi.x - lo.x) / step), int((hi.y - lo.y) / step); X = lambda i, j: (lo.x + (i + .5) * step, lo.y + (j + .5) * step); Z = np.array([[g.z(*X(i, j), 1e9) for j in range(ny)] for i in range(nx)]); wall = np.zeros((nx, ny), bool)
    for o in keep:
        a, b = foot(o)
        for i in range(nx):
            for j in range(ny): x, y = X(i, j); m = width / 2 + .8; wall[i, j] |= a.x - m < x < b.x + m and a.y - m < y < b.y + m
    cell = lambda p: (min(nx - 1, max(0, int((p[0] - lo.x) / step))), min(ny - 1, max(0, int((p[1] - lo.y) / step)))); A, B = cell(start), cell(end); assert not wall[B], 'the road ends inside something: choose a point in front of the house'; best, came, Q = {A: 0}, {}, [(0, A)]; N = [(i, j) for i in range(-2, 3) for j in range(-2, 3) if (i or j) and math.gcd(i, j) == 1]
    while Q:
        _, c = heapq.heappop(Q)
        if c == B: break
        for i, j in N:
            n = (c[0] + i, c[1] + j)
            if not (0 <= n[0] < nx and 0 <= n[1] < ny) or wall[n] or Z[n] > 1e8: continue
            d = math.hypot(i, j) * step; k = best[c] + d * (1 + (abs(Z[n] - Z[c]) / d / steep) ** 2)
            if k < best.get(n, 1e18): best[n] = k; came[n] = c; heapq.heappush(Q, (k + math.dist(X(*n), X(*B)), n))
    assert B in came or A == B, 'no way through: something blocks every path'
    L = [B]
    while L[-1] != A: L.append(came[L[-1]])
    P = np.array([start] + [X(*c) for c in L[::-1]][1:-1] + [end], float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = max(8, int(s[-1] / .5)); t = np.linspace(0, s[-1], n); C = np.stack([np.interp(t, s, P[:, k]) for k in (0, 1)], 1); radius = 0
    for w in (4, 7, 11, 16, 24, 36, 50):   # softer and softer until a car can take every bend
        D = np.stack([ch.soft(C[:, k], w) for k in (0, 1)], 1); u = np.linspace(0, 1, n); D += np.outer(1 - u, C[0] - D[0]) + np.outer(u, C[-1] - D[-1]); d1 = np.gradient(D, axis=0); d2 = np.gradient(d1, axis=0); k = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / np.maximum(np.hypot(*d1.T) ** 3, 1e-9); radius = 1 / max(k.max(), 1e-6)
        if radius >= bend: break
    C = D; hit = [o.name for o in keep if any(foot(o)[0].x - width / 2 < x < foot(o)[1].x + width / 2 and foot(o)[0].y - width / 2 < y < foot(o)[1].y + width / 2 for x, y in C)]; h = ch.soft([g.z(*p) for p in C], 8)
    if park: e_ = np.hypot(*(C - C[-1]).T) - max(park) / 2 - .5; t_ = np.clip(e_ / 12, 0, 1); h = h[-1] + (h - h[-1]) * t_ * t_ * (3 - 2 * t_)
    dd = np.gradient(C, axis=0); dd /= np.hypot(*dd.T)[:, None]; side = np.stack([-dd[:, 1], dd[:, 0]], 1); grade = float(np.abs(np.gradient(h) / np.hypot(*np.gradient(C, axis=0).T)).max())
    # level the ground: flat below the road, soft at the shoulders
    m = terrain.data; W = terrain.matrix_world; I = W.inverted(); half = width / 2; shoulder = max(2.5, half); pad = (np.array(C[-1]), max(park) / 2 + .5) if park else None
    for v in m.vertices:
        p = W @ v.co; d = np.hypot(C[:, 0] - p.x, C[:, 1] - p.y); i = int(d.argmin()); e = d[i] - half
        if pad: e = min(e, np.hypot(*(pad[0] - (p.x, p.y))) - pad[1]); i = i if d[i] - half <= e + 1e-9 else n - 1
        if e < shoulder: t_ = 1 - ch.ease(min(1, max(0, (e - .4) / (shoulder - .4)))); v.co = I @ Vector((p.x, p.y, p.z + (h[i] - .06 - p.z) * t_))
    m.update(); q = 5; V = [(*(C[i] + side[i] * half * (2 * j / (q - 1) - 1)), h[i] + .03 * (1 - (2 * j / (q - 1) - 1) ** 2)) for i in range(n) for j in range(q)]; F = [(i * q + j, (i + 1) * q + j, (i + 1) * q + j + 1, i * q + j + 1) for i in range(n - 1) for j in range(q - 1)]; F = [f[::-1] for f in F]
    if park: k = len(V); a, b = dd[-1] * park[1] / 2, side[-1] * park[0] / 2; V += [(*(C[-1] + sx * a + sy * b), h[-1] + .012) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F.append((k, k + 1, k + 2, k + 3))
    rm = bpy.data.meshes.new(name); rm.from_pydata(V, [], F); rm.update(); o = bpy.data.objects.new(name, rm); bpy.context.scene.collection.objects.link(o); gone = []
    if mat: rm.materials.append(mat)
    uv = rm.uv_layers.new(); [setattr(uv.data[l], 'uv', (V[rm.loops[l].vertex_index][0] / width, V[rm.loops[l].vertex_index][1] / width)) for l in range(len(rm.loops))]
    for t_ in clear:
        x, y = t_.matrix_world.translation.xy; lo_, hi_ = foot(t_); r = min(hi_.x - lo_.x, hi_.y - lo_.y) / 2
        if np.hypot(C[:, 0] - x, C[:, 1] - y).min() < half + max(.6, r * .6) or pad and np.hypot(*(pad[0] - (x, y))) < pad[1] + r * .6: t_.hide_render = True; t_.hide_viewport = True; gone.append(t_.name)
        else: bpy.context.view_layer.update()
    note = [x for x, y in ((f'steepest part {grade:.0%}, more than {steep:.0%}', grade > steep * 1.25), (f'tightest bend {radius:.1f} m, a car needs about 6', radius < 6), ('runs through ' + ', '.join(hit), hit)) if y]
    return {'road': o, 'line': [(float(x), float(y), float(z)) for (x, y), z in zip(C, h)], 'metres': round(float(np.hypot(*np.diff(C, axis=0).T).sum()), 1), 'steepest': round(grade, 3), 'tightest_bend_m': round(float(radius), 1), 'trees_gone': len(gone), 'problems': note}
def settle(objs, ground, sink=.02):
    """Trees, stones, houses: down or up until they stand on the ground, a little inside it."""
    g = ch.Ground(ground)
    for o in objs:
        lo, hi = foot(o); c = o.matrix_world.translation; r = .15; z = min(g.z(c.x + a * (hi.x - lo.x) * r, c.y + b * (hi.y - lo.y) * r, lo.z) for a in (-1, 0, 1) for b in (-1, 0, 1)); o.matrix_world = Matrix.Translation((0, 0, z - lo.z - sink * (hi.z - lo.z) * .5)) @ o.matrix_world
    bpy.context.view_layer.update()
def whole(o):
    """Box of an object with everything that hangs on it."""
    P = [q for x in [o, *o.children_recursive] if x.type == 'MESH' for q in exact(x)]; return Vector(map(min, zip(*P))), Vector(map(max, zip(*P)))
def find_wheels(car):
    """Parts called wheel, tyre or tire that touch the ground, not the steering wheel and not the spare one. A whole axle in one part is fine."""
    import re
    like = lambda o: re.search(r'wheel|tyre|tire', o.name, re.I) and not re.search(r'steer|spare|well|arch|house', o.name, re.I); L = [o for o in car.children_recursive if like(o) and not (o.parent and o.parent != car and like(o.parent)) and any(x.type == 'MESH' for x in [o, *o.children_recursive])]; lo, hi = whole(car); L = [o for o in L if whole(o)[0].z < lo.z + .08 * (hi.z - lo.z)]; return L
def drive(car, way, start, end, speed=8.0, wheels=None, front='-Y', stop=True, name='drive', arrive=False):
    """Follows the road: the wheels turn exactly as far as the car rolls, the front ones steer, the body follows the slope, it brakes at the end.
    car: the object everything hangs on. wheels: single objects or whole axles, found by name when not given. front: where the nose points in the model.
    arrive=True shows the last stretch: the car comes into the picture on the road and stops at its end."""
    s = bpy.context.scene; fps = s.render.fps; L = np.array(way['line'] if isinstance(way, dict) else way); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); at = lambda x: Vector([np.interp(x, d, L[:, k]) for k in range(3)]); bpy.context.view_layer.update(); wheels = find_wheels(car) if wheels is None else list(wheels)
    for o in [car, *wheels]: o.animation_data_clear()
    for o in [car, *wheels]:                                                     # driven before: back to the pose it had then, or a steered wheel becomes the new straight on
        if 'before_drive' in o: z = o.scale.copy(); o.matrix_basis = Matrix([o['before_drive'][k:k + 4] for k in (0, 4, 8, 12)]); o.scale = z
    for w in wheels:
        if w.parent != car: m = w.matrix_world.copy(); w.parent = car; w.matrix_parent_inverse = car.matrix_world.inverted(); w.matrix_world = m
    for o in [car, *wheels]: o['before_drive'] = [x for r_ in o.matrix_basis for x in r_]
    bpy.context.view_layer.update(); hub = {w: sum(whole(w), Vector()) / 2 for w in wheels}; W0 = car.matrix_world.copy(); face = {'-Y': -math.pi / 2, 'Y': math.pi / 2, 'X': 0, '-X': math.pi}[front]; f = Vector((math.cos(face), math.sin(face), 0)); w0 = {w: (W0.inverted() @ w.matrix_world).copy() for w in wheels}; own = {w: W0.inverted() @ hub[w] for w in wheels}; along = {w: (hub[w] - W0.translation).dot(f) for w in wheels}; rad = {w: (whole(w)[1].z - whole(w)[0].z) / 2 for w in wheels}; low = min([whole(w)[0].z for w in wheels] or [min(foot(o)[0].z for o in [car, *car.children_recursive] if o.type == 'MESH')]) - W0.translation.z
    if len(wheels) > 1:
        X_, Y_ = (max(h[k] for h in hub.values()) - min(h[k] for h in hub.values()) for k in (0, 1)); long = max(along.values()) - min(along.values()); assert long > .5 * max(X_, Y_) and long > 2 * min(rad.values()), f"front='{front}' cannot be right: the axles lie {'Y' if Y_ > X_ else 'X'} apart. Look at the model from the side"
    fa, ba = (max(along.values()), min(along.values())) if wheels else (max((c - W0.translation).dot(f) for o in [car, *car.children_recursive] if o.type == 'MESH' for c in foot(o)) * .6,) * 2
    if not wheels: ba = -fa
    base = fa - ba; lift = .031; n = end - start + 1; free = d[-1] - base - .3; run = min((n - 1) / fps * speed, free)
    x = .8; X = []; brake = 0
    if stop:                                                                     # 2.5 m/s2 is a calm stop. Braking needs twice the time of the same way at full speed, so the way gets shorter
        sec = max(.2, (n - 1) / fps - .6); brake = min(speed ** 2 / 5, speed * sec * .4); run = min(speed * sec - brake, free); brake = min(brake, run * .6)
    off = max(0.0, free - run) if arrive else 0.0
    for i in range(n):
        X.append(min(x, run)); left = run - x; sp = speed if left > brake else math.sqrt(max(0, 2 * (speed ** 2 / (2 * brake)) * left)) if brake else speed; x += max(sp, .02) / fps
    for o in [car, *wheels]: o.rotation_mode = 'QUATERNION'
    Z0 = Matrix.Rotation(-face, 4, 'Z') @ W0.to_3x3().to_4x4(); last = {}; turned = {w: 0.0 for w in wheels}; was = {}
    for i in range(n):
        B, A = at(off + X[i]), at(off + X[i] + base); u = (A - B).normalized(); r = u.cross(Vector((0, 0, 1))).normalized(); up = r.cross(u); R = Matrix((u, -r, up)).transposed().to_4x4(); M = Matrix.Translation(B + up * (lift - low) - u * ba) @ R @ Z0; l, q, z = M.decompose(); q = -q if car in last and last[car].dot(q) < 0 else q; last[car] = q; car.matrix_world = M; car.rotation_quaternion = car.rotation_quaternion if car.parent else q; ahead = at(off + X[i] + base + 1.0) - at(off + X[i] + base); steer = u.xy.angle_signed(ahead.xy, 0) if ahead.length > 1e-6 else 0; steer = max(-.6, min(.6, -steer))
        for c in ('location', 'rotation_quaternion'): car.keyframe_insert(c, frame=start + i)
        for w in wheels:
            ax = (Vector((0, 0, 1)).cross(f)).normalized(); I = W0.to_3x3().inverted(); c = M @ own[w]; turned[w] += (c - was.get(w, c)).dot(u) / rad[w]; was[w] = c; roll = Matrix.Rotation(turned[w], 4, (I @ ax).normalized()); st = Matrix.Rotation(steer if along[w] > (fa + ba) / 2 else 0, 4, (I @ Vector((0, 0, 1))).normalized()); m = w0[w]; p = Matrix.Translation(own[w]); local = p @ st @ roll @ p.inverted() @ m; lm = local if w.parent == car else None; assert lm is not None, f'{w.name} must hang on {car.name}'; b = w.matrix_parent_inverse.inverted() @ local; l, q, z = b.decompose(); q = -q if w in last and last[w].dot(q) < 0 else q; last[w] = q; w.location, w.rotation_quaternion = l, q
            for c in ('location', 'rotation_quaternion'): w.keyframe_insert(c, frame=start + i)
    return {'metres': round(float(X[-1] - X[0]), 1), 'wheels': [w.name for w in wheels], 'stops': bool(X[-1] >= run - .05), 'wheel_turns': round(float(X[-1] / (2 * math.pi * min(rad.values()))), 1) if rad else None}


# ---------- checks ----------
PLANT = re.compile(r'(?<![a-z])(tree|fir|pine|birch|oak|palm|bush|hedge|shrub|plant|grass|fern|leaf|leaves|ivy|flower|reed)s?(?![a-z])', re.I)


def check(ground, moving=(), frames=(1,), ignore=(), doors=()):
    """The whole scene: floating, buried, cutting into each other, same surface twice, wrong size, driving through things.
    doors: points people or cars must be able to reach, checked against the road."""
    s = bpy.context.scene; ground = list(ground); mv = {o for m in moving for o in [m, *m.children_recursive]}; bad = []; s.frame_set(frames[0]); g = ch.Ground(ground); M = [o for o in s.objects if o.type == 'MESH' and not o.hide_render and o not in ground and o.name not in ignore and not o.name.startswith('look ') and not air(o)]; B = {o: foot(o) for o in M}; near = lambda a, b, e=0: all(B[a][0][k] - e < B[b][1][k] and B[b][0][k] - e < B[a][1][k] for k in range(3)); tops = lambda o: o if not o.parent else tops(o.parent)
    for o in M:
        if tops(o) is not o or o in mv: continue
        group = [o] + [c for c in o.children_recursive if c in B]; lo = min(B[x][0].z for x in group); hi = max(B[x][1].z for x in group); a, b = B[o]; H = max(hi - lo, 1e-6); P = [(a.x + (b.x - a.x) * i / 4, a.y + (b.y - a.y) * j / 4) for i in range(5) for j in range(5)]; z = [g.z(x, y, None) for x, y in P]; z = [q for q in z if q is not None]
        if z:
            gap = lo - max(z); deep = min(z) - lo
            if gap > .03 * H + .01 and not any(x is not o and x not in group and near(o, x, .02) for x in M): bad.append(f'{o.name} floats {gap:.2f} m above the ground')
            if deep > .35 * H: bad.append(f'{o.name} is {deep:.2f} m deep in the ground')
        big = max(b - a); e = model.expected(o.name)
        if e and not e[0] * .7 <= big <= e[1] * 1.4: bad.append(f'{o.name} measures {big:.2f} m, such a thing has {e[0]} to {e[1]} m')
    still = [o for o in M if o not in mv]
    for i, a in enumerate(still):
        for b in still[i + 1:]:
            if tops(a) is tops(b) or not near(a, b): continue
            if a.data == b.data and (a.matrix_world.translation - b.matrix_world.translation).length < 1e-3: bad.append(f'{a.name} lies exactly on {b.name}: flicker'); continue
            if PLANT.search(a.name) and PLANT.search(b.name):                    # branches of neighbours touch in every wood, trunks do not
                if (a.matrix_world.translation - b.matrix_world.translation).xy.length > .12 * max(B[a][1].x - B[a][0].x, B[b][1].x - B[b][0].x): continue
            n = model.overlap(a, b)
            if n > min(8, .5 * min(len(a.data.polygons), len(b.data.polygons))): bad.append(f'{a.name} cuts into {b.name}')
            elif same_plane(a, b) is True: bad.append(f'{a.name} and {b.name} share a surface: flicker')
    hit = {}
    for f in frames:
        s.frame_set(f)
        for m in mv:
            if m.type != 'MESH': continue
            B[m] = exact(m)
            for o in still:
                if near(m, o) and model.overlap(m, o): hit.setdefault((tops(m).name, o.name), f)
        for t in moving:
            P = [B[x] for x in [t, *t.children_recursive] if x in B]
            if P:
                lo = min(p[0].z for p in P); c = sum(((p[0] + p[1]) / 2 for p in P), Vector()) / len(P); z = g.z(c.x, c.y, None)
                if z is None: bad.append(f'{t.name} is beside the ground at frame {f}')
                elif abs(lo - z) > .25: bad.append(f'{t.name} is {lo - z:+.2f} m off the ground at frame {f}')
    bad += [f'{a} goes through {b} at frame {f}' for (a, b), f in hit.items()]
    for n, p in enumerate(doors):
        r = [o for o in ground if 'road' in o.name.lower() or 'path' in o.name.lower()]; d = min(((o.matrix_world @ v.co).xy - Vector(p[:2])).length for o in r for v in o.data.vertices) if r else 9e9
        if d > 12: bad.append(f'door {n + 1} has no road or path' + ('' if d > 1e9 else f' within {d:.0f} m'))
    return list(dict.fromkeys(bad))
def same_plane(a, b, eps=.0015):
    """Faces of two objects in the same place: they flicker. Gives 'below' when only their undersides meet, which nobody sees from above."""
    from mathutils.bvhtree import BVHTree
    if len(a.data.polygons) > len(b.data.polygons): a, b = b, a
    t = BVHTree.FromPolygons([b.matrix_world @ v.co for v in b.data.vertices], [tuple(p.vertices) for p in b.data.polygons]); N = a.matrix_world.to_3x3().inverted().transposed()
    low = False; solid = min(a.dimensions) > 1e-4 and min(b.dimensions) > 1e-4         # two bodies that stand against each other hide the faces between them
    for p in list(a.data.polygons)[:3000]:
        c = a.matrix_world @ p.center; h = t.find_nearest(c, eps)
        if h[0] and abs((N @ p.normal).normalized().dot(h[1])) > .999 and p.area > 1e-4:
            if solid and (N @ p.normal).normalized().dot(h[1]) < 0: continue
            if (N @ p.normal).normalized().z > -.99: return True
            low = 'below'
    return low
def look(out, frames=(1,), size=(480, 270)):
    """The scene from above, from four sides and through the camera, one row for each frame. Quick grey pictures."""
    s = bpy.context.scene; os.makedirs(out, exist_ok=True); r = s.render; old = s.camera, r.engine, r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath, r.image_settings.media_type, r.image_settings.file_format; V = [o for o in s.objects if o.type == 'MESH' and not o.hide_render]; P = [f for o in V for f in foot(o)]; lo, hi = Vector(map(min, zip(*P))), Vector(map(max, zip(*P))); c = (lo + hi) / 2; R = (hi - lo).length / 2; cam = bpy.data.objects.new('look camera', bpy.data.cameras.new('look')); s.collection.objects.link(cam); cam.data.clip_end = R * 10; row = []
    try:
        r.engine = 'BLENDER_WORKBENCH'; r.resolution_x, r.resolution_y, r.resolution_percentage = *size, 100; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'PNG'; s.display.shading.show_shadows = True; s.display.shading.show_cavity = True; s.display.shading.color_type = 'RANDOM'
        for f in frames:
            s.frame_set(f); cells = []
            for n, d in (('top', (0, -.01, 1)), ('front', (0, -1, .45)), ('right', (1, 0, .45)), ('back', (0, 1, .45)), ('left', (-1, 0, .45)), ('film', None)):
                if d: v = Vector(d).normalized(); cam.location = c + v * R * 2.1; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); s.camera = cam
                elif old[0]: s.camera = old[0]
                else: continue
                p = os.path.join(out, f'{n}-{f:04d}.png'); r.filepath = p; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(p); a = np.empty(size[0] * size[1] * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); cells.append(a.reshape(size[1], size[0], 4))
            while len(cells) < 6: cells.append(np.ones_like(cells[0]))
            row.insert(0, np.concatenate([np.concatenate(cells[3:], 1), np.concatenate(cells[:3], 1)], 0))
        a = np.concatenate(row, 0); i = bpy.data.images.new('sheet', a.shape[1], a.shape[0]); i.pixels.foreach_set(a.ravel()); i.filepath_raw = os.path.abspath(os.path.join(out, 'sheet.png')); i.file_format = 'PNG'; i.save()
    finally: s.camera, r.engine, r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath, r.image_settings.media_type, r.image_settings.file_format = old; bpy.data.objects.remove(cam)
    return os.path.join(out, 'sheet.png')


def test_cars(folder):
    """Vehicles from other makers on a road with a bend."""
    for name in sorted(x for x in os.listdir(folder) if x.lower().endswith(('.glb', '.fbx'))):
        bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24; s.frame_end = 72; bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=60, size=60); ter = bpy.context.object; ter.name = 'terrain'; r = road(ter, (-26, -6), (24, 8), 5); L = model.load(os.path.join(folder, name)); M = [o for o in L if o.type == 'MESH']; size = max(whole_of(M)[1] - whole_of(M)[0]); car = next((o for o in L if o.parent not in L), None); a = find_wheels(car)
        if len(a) < 2: print('look  ', name, 'no wheels as single parts: it can only stand or slide in the background'); continue
        h = [sum(whole(w), Vector()) / 2 for w in a]; d = max(h, key=lambda p: p.y).y - min(h, key=lambda p: p.y).y; e = max(p.x for p in h) - min(p.x for p in h); d = drive(car, r, 1, 72, 8, front='-Y' if d > e else 'X'); g = ch.Ground([ter, r['road']]); gap = []; slip = []; was = None; V = [bpy.data.objects[q] for q in d['wheels']]
        for w, f in ((w, f) for w in V for f in range(1, 73, 3)):
            if f == 1: R = was = None
            s.frame_set(f); A = w.matrix_world.to_3x3().normalized(); lo, hi = whole(w); c = (lo + hi) / 2
            gap.append(lo.z - g.z(c.x, c.y))
            R = R or (hi.z - lo.z) / 2
            if was and (c - was[1]).length > .05: t_ = (c - was[1]).length / R % (2 * math.pi); t_ = min(t_, 2 * math.pi - t_); a_ = (A @ was[0].inverted()).to_quaternion().angle; a_ = min(a_, 2 * math.pi - a_); slip.append(abs(a_ - t_) * R / (c - was[1]).length)
            was = A, c
        ok = max(map(abs, gap)) < .06 and max(slip) < .1; print('ok    ' if ok else 'FAILED', name, f'{size:.1f} m,', d, f'wheels {min(gap):+.3f} to {max(gap):+.3f} m from the road, turning differs by at most {max(slip):.1%}', flush=True)
def whole_of(M): P = [q for o in M for q in exact(o)]; return Vector(map(min, zip(*P))), Vector(map(max, zip(*P)))
def test(out):
    from mathutils import noise
    import random
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24; s.frame_end = 260; random.seed(3); link = s.collection.objects.link; n = 160; V = [(-50 + 100 * i / n, -40 + 80 * j / n, 3 * noise.noise(Vector((i / n * 4, j / n * 3, 2))) + 6 * math.exp(-(((-50 + 100 * i / n) + 12) ** 2 + (-40 + 80 * j / n) ** 2) / 90)) for i in range(n + 1) for j in range(n + 1)]; m = bpy.data.meshes.new('terrain'); m.from_pydata(V, [], [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]); m.update(); ter = bpy.data.objects.new('terrain', m); link(ter)
    def cube(name, size, at, parent=None): bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.data.transform(Matrix.Diagonal((*size, 1))); o.location = at; o.parent = parent; return o
    house = cube('house', (9, 7, 5), (28, 10, 0)); bpy.context.view_layer.update(); g = ch.Ground(ter); house.location.z = g.z(28, 10) + 2.3; T = []; bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.6, depth=7); t0 = bpy.context.object; t0.data.transform(Matrix.Translation((0, 0, 3.5))); t0.name = 'tree'
    for i in range(260):
        x, y = random.uniform(-48, 48), random.uniform(-38, 38)
        if abs(x - 28) < 8 and abs(y - 10) < 7 or any((o.location.xy - Vector((x, y))).length < 3.6 for o in T): continue
        o = t0.copy(); o.location = (x, y, g.z(x, y)); link(o); T.append(o)
    bpy.data.objects.remove(t0); body = cube('car', (1.8, 4.3, .9), (0, 0, .85)); W = []; bpy.context.view_layer.update()
    for x in (-.85, .85):
        for y in (-1.35, 1.35): bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.33, depth=.22); w = bpy.context.object; w.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Y')); w.name = 'wheel'; w.parent = body; w.location = (x, y, -.52); W.append(w)
    bpy.context.view_layer.update(); a = check([ter], [], (1,), ignore=[body.name] + [w.name for w in W], doors=[(28, 6)]); assert any('no road' in x for x in a), a; print('ok     a house without a road is noticed')
    r = road(ter, (-48, -6), (28, 1), 4.5, keep=[house], clear=T, park=(7, 8)); print('road:', {k: v for k, v in r.items() if k not in ('road', 'line')}, flush=True); assert not r['problems']; line = np.array(r['line'])[:, :2]; bpy.context.view_layer.update(); live = [o for o in T if not o.hide_render]; settle(live, ter); near = min(np.hypot(*(line - np.array(o.location.xy)).T).min() for o in live); assert near > 2.25 + .6; g2 = ch.Ground(ter); above = min(z - g2.z(x, y) for x, y, z in r['line']); assert above > 0, above; print(f"ok     road goes round the hill, {r['trees_gone']} trees gone, nearest tree {near:.1f} m from its middle, ground never above it")
    d = drive(body, r, 1, 260, 11, W); assert d['stops']; print('drive:', d); slip = []; h = []
    place = lambda f: (s.frame_set(f), body.matrix_world.translation.copy())[1]; drive(body, r, 1, 100, 11, W, arrive=True); end = Vector(r['line'][-1]); left = (place(100) - end).length; still_ = (place(100) - place(97)).length; quick = (place(10) - place(9)).length * 24; assert left < 4.5 and still_ < .05 and quick > 9, (left, still_, quick); print(f'ok     arrives: {quick:.0f} m/s at first, then stands {left:.1f} m from the end of the road'); drive(body, r, 1, 260, 11, W)
    ground = ch.Ground([ter, r['road']])
    for f in range(1, 261, 10):
        s.frame_set(f)
        for w in W: c = w.matrix_world.translation; h.append(c.z - .33 - ground.z(c.x, c.y))
    w = W[0]; p = []
    for f in range(20, 60): s.frame_set(f); p.append((w.matrix_world.copy(), w.matrix_world.translation.copy()))
    for (A, a), (B, b) in zip(p, p[1:]): q = (B.to_3x3() @ A.to_3x3().inverted()).to_quaternion(); slip.append(abs(q.angle * .33 / (b - a).length - 1))
    print(f'ok     wheels {min(h):+.3f} to {max(h):+.3f} m from the ground, turning differs from rolling by at most {max(slip):.1%}'); assert min(h) > -.08 and max(h) < .08 and max(slip) < .05
    F = [1, 60, 120, 260]; a = check([ter, r['road']], [body], F, doors=[(28, 6)]); print('check:', a); assert not a
    # faults on purpose
    x = cube('chair', (.5, .5, 9), (0, 30, 40)); y = house.copy(); y.name = 'cabin'; y.location += Vector((3, 2, .7)); link(y); z = live[0]; z.location = (*r['line'][60][:2], r['line'][60][2]); bpy.context.view_layer.update(); a = check([ter, r['road']], [body], range(1, 200, 4)); print('broken:', a); assert all(any(k in q for q in a) for k in ('floats', 'measures', 'cuts into', 'goes through')) and not any('off the ground' in q for q in a); print('ok     floating, wrong size, cutting and driving through a tree are found')
    for o in (x, y): bpy.data.objects.remove(o)
    z.hide_render = True; s.frame_set(120); cam = bpy.data.objects.new('camera', bpy.data.cameras.new('c')); link(cam); cam.location = (46, -22, 16); cam.rotation_euler = (Vector((20, 2, 2)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = cam; print('ok     pictures:', look(out, (60, 260)))


if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('--test', action='store_true'); A.add_argument('--cars'); A.add_argument('--look', action='store_true'); A.add_argument('--frames', default='1'); A.add_argument('--ground', default=''); A.add_argument('--moving', default=''); A.add_argument('--out', default='look'); A = A.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    if A.cars: test_cars(A.cars)
    elif A.test: test(A.out)
    elif A.look:
        F = [int(x) for x in A.frames.split(',')]; pick = lambda t: [bpy.data.objects[n] for n in t.split(',') if n]; G = pick(A.ground) or [o for o in bpy.context.scene.objects if o.type == 'MESH' and any(k in o.name.lower() for k in ('ground', 'terrain', 'floor', 'road', 'path', 'street'))]; assert G, 'say what the ground is: --ground name,name'; b = check(G, pick(A.moving), F); [print('REPAIR', x) for x in b]; print('WORLD', 'must be repaired' if b else 'ok', look(A.out, F))
