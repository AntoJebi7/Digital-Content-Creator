"""Planted faults for qa.py. Each one must be found, must be gone after a repair if it can be repaired, and a clean scene must stay quiet.
Run by: blender -b --factory-startup -P qa.py -- --test mesh"""
import bpy, bmesh, math, os, struct, tempfile, types, wave
import numpy as np
from mathutils import Vector, Matrix
import blocks, character as ch, qa

BAD = []


def say(ok, t): print(('ok     ' if ok else 'FAILED ') + t, flush=True); ok or BAD.append(t)
def args(**k): return types.SimpleNamespace(**{**dict(span=list(range(1, 25)), cut=[], ground=[], moving=[], stairs=[], walk=[], door=[], subject='', also='', loop=False), **k})
def new(frames=24): blocks.empty_scene(24, frames, (320, 180)); bpy.context.scene.frame_start = 1


def box(name, size=(1, 1, 1), at=(0, 0, 0)):
    m = bpy.data.meshes.new(name); b = bmesh.new(); bmesh.ops.create_cube(b, size=1); b.transform(Matrix.Diagonal((*size, 1))); b.to_mesh(m); b.free(); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); o.location = at; m.materials.append(plain()); bpy.context.view_layer.update(); return o


def plain(name='grey'): return bpy.data.materials.get(name) or blocks.pbr(name)
def work(o, f): b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); b.faces.ensure_lookup_table(); f(b); b.to_mesh(o.data); b.free(); o.data.update(); bpy.context.view_layer.update()


def expect(kind, A, want, mend=(), t=''):
    """want: numbers that must be reported. mend: those that must be gone after the repair."""
    R = {r['n'] for r in qa.run(A, [kind])}; say(set(want) <= R, f'{t or kind}: found {sorted(set(want) & R)}' + (f', missed {sorted(set(want) - R)}' if set(want) - R else ''))
    if mend: _, left, done, _ = qa.repair(A, [kind]); n = {r['n'] for r in left}; say(not set(mend) & n, f'{t or kind}: mended {sorted(set(mend) - n)}' + (f', still there {sorted(set(mend) & n)}' if set(mend) & n else ''))


def quiet(kind, A, t='a clean scene'): R = [r for r in qa.run(A, [kind]) if r['level'] == 'REPAIR' or r['n'] not in (147, 136)]; say(not R, f'{kind}: {t} stays quiet' + ''.join(f"; {r['n']} {r['where']} {r['what']}" for r in R))


def t_mesh():
    new(); box('table', (1.4, .8, .1), (0, 0, .7)); box('cup', (.1, .1, .12), (0, 0, .811 + .02)); quiet('mesh', args())
    new(); o = box('a'); work(o, lambda b: (b.faces.new([b.verts.new((0, 0, 0)), b.verts.new((1, 0, 0)), b.verts.new((.5, 0, 0))]), b.verts.new((0, 3, 0)))); expect('mesh', args(), [3, 10], [3, 10], 'dead face, loose point')
    new(); o = box('a'); work(o, lambda b: (bmesh.ops.split_edges(b, edges=b.edges))); expect('mesh', args(), [4], [4], 'points on others')
    new(); o = box('a'); work(o, lambda b: b.faces.new([b.verts.new(v.co) for v in b.faces[0].verts])); expect('mesh', args(), [5], [5], 'face twice')
    new(); o = box('a'); work(o, lambda b: bmesh.ops.reverse_faces(b, faces=b.faces)); expect('mesh', args(), [6], [6], 'inside out')
    new(); o = box('a'); work(o, lambda b: (e := b.edges[:][0], v := b.verts.new((2, 2, 2)), b.faces.new([e.verts[0], e.verts[1], v]))); expect('mesh', args(), [1], t='three faces on an edge')
    new(); o = box('a'); work(o, lambda b: b.faces.new([b.verts.new(v) for v in ((1, 1, 1), (1, 1, 1 + 1e-9), (2, 1, 1), (2, 2, 1))])); expect('mesh', args(), [2], t='edge without length')
    new(); o = box('a'); work(o, lambda b: bmesh.ops.create_cube(b, size=1, matrix=Matrix.Translation((.5, .3, .2)))); expect('mesh', args(), [7], t='crosses itself')
    new(); o = box('a'); work(o, lambda b: (bmesh.ops.subdivide_edges(b, edges=b.edges, cuts=4, use_grid_fill=True), bmesh.ops.create_cube(b, size=.1, matrix=Matrix.Translation((9, 0, 0))))); expect('mesh', args(), [11], t='lost piece')
    new(); box('a'); box('b', at=(.3, .2, .1)); expect('mesh', args(), [8], t='one in the other')
    new(); box('a'); box('b', (.5, .5, 1), (.1, .1, 0)); expect('mesh', args(), [9], t='same surface'); new(); box('a'); box('b', (.5, .5, .6), (.2, 0, -.2)); R = [r for r in qa.run(args(), ['mesh']) if r['n'] == 9]; say(len(R) == 1 and R[0]['level'] == 'NOTE', 'mesh: 9, undersides that meet are only a note')
    new(); o = box('a'); o.scale = (1, 1, -1); p = box('b', at=(5, 0, 0)); p.scale = (1, 2, 1); bpy.context.view_layer.update(); expect('mesh', args(), [14, 15], [14, 15], 'negative and uneven scale')


def picture(name, rgb, size=16, d=None):
    i = bpy.data.images.new(name, size, size); i.pixels.foreach_set(np.tile(np.array([*rgb, 1], np.float32), size * size)); p = os.path.join(d or tempfile.mkdtemp(), name + '.png'); i.filepath_raw = p; i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i); return bpy.data.images.load(p)


def t_material():
    def put(image, to, space='sRGB', via=None):
        new(); o = box('a'); m = blocks.pbr('paint'); o.data.materials.clear(); o.data.materials.append(m); t = m.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = image(); n.image.colorspace_settings.name = space; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED')
        if via: k = t.nodes.new(via); t.links.new(n.outputs[0], k.inputs['Color']); t.links.new(k.outputs[0], b.inputs[to])
        else: t.links.new(n.outputs[0], b.inputs[to])
        qa.model.unfold(o); return o, m, n
    red, blue = lambda: picture('red', (.8, .2, .1)), lambda: picture('bumps', (.5, .5, 1))
    put(red, 'Base Color'); quiet('material', args()); put(blue, 'Normal', 'Non-Color', 'ShaderNodeNormalMap'); quiet('material', args(), 'a right normal map')
    put(red, 'Roughness'); expect('material', args(), [24], [24], 'values read as colour'); put(red, 'Base Color', 'Non-Color'); expect('material', args(), [24], [24], 'colour read as values')
    put(blue, 'Normal', 'Non-Color'); expect('material', args(), [23], [23], 'normal map without its node'); put(red, 'Normal', 'Non-Color', 'ShaderNodeNormalMap'); expect('material', args(), [23], t='wrong picture as normal map')
    o, m, n = put(red, 'Base Color'); n.image.filepath = 'C:/nowhere/red.png'; expect('material', args(), [16], t='picture missing')
    o, m, n = put(red, 'Base Color'); o.data.uv_layers.remove(o.data.uv_layers[0]); expect('material', args(), [19], [19], 'no UV map')
    o, m, n = put(red, 'Base Color'); [setattr(l, 'uv', (.1 + .8 * (k // 4 % 3) / 3, .5)) for k, l in enumerate(o.data.uv_layers.active.data)]; quiet('material', args(), 'a palette picture, one colour for each face')
    o, m, n = put(red, 'Base Color'); work(o, lambda b: [setattr(l[b.loops.layers.uv.active], 'uv', l[b.loops.layers.uv.active].uv * .1) for f in b.faces[:2] for l in f.loops]); expect('material', args(), [20], t='stretched picture')
    o, m, n = put(red, 'Base Color'); p = box('wall', (40, 40, 40), (90, 0, 0)); p.data.materials.clear(); p.data.materials.append(m); qa.model.unfold(p); q = box('c', at=(5, 0, 0)); q.data.materials.clear(); q.data.materials.append(m); qa.model.unfold(q); expect('material', args(), [22], t='coarse picture on a wall')
    o, m, n = put(red, 'Base Color'); m.node_tree.links.remove(next(x for x in m.node_tree.nodes if x.type == 'OUTPUT_MATERIAL').inputs['Surface'].links[0]); expect('material', args(), [18], [18], 'wire missing')
    new(); o = box('a'); o.data.materials.clear(); o.data.materials.append(None); expect('material', args(), [17], t='empty slot')
    new(); a, b = box('a'), box('b', at=(3, 0, 0)); a.data.materials.clear(); b.data.materials.clear(); a.data.materials.append(blocks.pbr('steel', rough=.2)); b.data.materials.append(blocks.pbr('steel', rough=.8)); expect('material', args(), [29], t='two looks, one name')
    new(); o = box('a'); m = o.data.materials[0]; next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL').target = 'CYCLES'; bpy.context.scene.render.engine = 'BLENDER_EEVEE'; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'].default_value = .5; m.surface_render_method = 'BLENDED'; expect('material', args(), [25, 26], [25, 26], 'other engine, layers')


def t_rig():
    def man(floor=True): new(48); o = ch.body(); o.data.materials.append(plain()); r = ch.rig_human(o); floor and box('ground', (8, 8, .1), (0, 0, -.05)); return o, r
    o, r = man(); quiet('rig', args())
    [g.remove([0, 1, 2, 3, 4, 5]) for g in o.vertex_groups]; expect('rig', args(), [30], [30], 'points without a bone')
    o, r = man(); k = ch.names(r); g = o.vertex_groups; top = [v.index for v in o.data.vertices if v.co.z > 1.6]; [x.remove(top) for x in g]; g[k['foot_l']].add(top, 1, 'REPLACE'); expect('rig', args(), [31], t='head hangs on the foot')
    o, r = man(); o.vertex_groups.new(name='Wing').add([1, 2, 3], .5, 'ADD'); expect('rig', args(), [36], t='bone that does not exist')
    o, r = man(); p = r.pose.bones[k['arm_l']]; p.rotation_mode = 'XYZ'; L = [(1, 0), (12, .1), (13, 1.6), (24, 1.7)]; [(setattr(p, 'rotation_euler', (0, 0, a)), p.keyframe_insert('rotation_euler', frame=f)) for f, a in L]; expect('rig', args(), [44], t='pose jumps')
    p.scale = (1.3,) * 3; p.keyframe_insert('scale', frame=1); expect('rig', args(), [33], t='bone grows')
    o, r = man(); g = box('ground', (8, 8, .1), (0, 0, .25)); expect('rig', args(ground=[g]), [41], t='feet in the ground')
    o, r = man(); g = box('ground', (8, 8, .1), (0, 0, -.6)); expect('rig', args(ground=[g]), [42], t='feet in the air')
    o, r = man(); g = box('ground', (8, 8, .1), (0, 0, -.05)); box('wall', (.1, 3, 3), (.4, 0, 1.4)); expect('rig', args(ground=[g]), [37], t='arm in the wall')
    h = k['hand_l']; tip = r.matrix_world @ r.pose.bones[h].tail; c = box('cup', (.08,) * 3, tip); say(not qa.grip(r, h, c, 1, 3)['problems'], 'hand at the cup is right'); c.location.x += .4; bpy.context.view_layer.update(); say(bool(qa.grip(r, h, c, 1, 3)['problems']), 'rig: 43, hand away from the cup is found')
    new(72); o = box('face'); o.shape_key_add(name='Basis'); s = o.shape_key_add(name='open'); w = os.path.join(tempfile.mkdtemp(), 'v.wav'); rng = np.random.default_rng(2); on = np.repeat(rng.random(24) > .5, 3).astype(float); x = np.repeat(on, 2000) * np.sin(np.arange(72 * 2000) * 2 * math.pi * 150 / 48000) * .8
    with wave.open(w, 'wb') as q: q.setnchannels(1); q.setsampwidth(2); q.setframerate(48000); q.writeframes((x * 32000).astype('<i2').tobytes())
    for late, t in ((0, 'in time'), (6, 'six pictures late')):
        for f in range(1, 73): s.value = on[max(0, f - 1 - late)]; s.keyframe_insert('value', frame=f)
        q = qa.lips(o, 'open', w, 1, 72); say(bool(q['problems']) == bool(late) and abs(q['late_frames'] - late) <= 1, f'rig: 39, mouth {t}: {q}')


def t_life():
    """What the owner of this repo saw in a finished film: gliding, statues, a foot in the air, a stiff body, hands in things."""
    def man(name='zombie', last=48): new(last); o = ch.body(name); o.data.materials.append(plain()); r = ch.rig_human(o); g = box('ground', (30, 30, .1), (0, 0, -.05)); return o, r, g
    A = lambda g, n=48: args(ground=[g], span=list(range(1, n + 1)))
    o, r, g = man(); expect('rig', A(g), [110], [110], 'statue')
    o, r, g = man(); [(setattr(r, 'location', (0, -.045 * f, 0)), r.keyframe_insert('location', frame=f)) for f in (1, 48)]; [setattr(k, 'interpolation', 'LINEAR') for c in blocks.curves_of(r) for k in c.keyframe_points]; expect('rig', A(g), [40], [40, 110], 'glides without steps')
    o, r, g = man(); ch.gait(r); ch.walk(r, [(0, 0), (6, 0)], [g], 1, 48); quiet('rig', A(g), 'a zombie that walks')
    r.location.z += 0; [setattr(k, 'co', (k.co[0], k.co[1] + .07)) for c in blocks.curves_of(r) if c.data_path == 'location' and c.array_index == 2 for k in c.keyframe_points]; expect('rig', A(g), [42], t='feet in the air while walking')
    new(48); o = ch.body('zombie'); [(setattr(o, 'location', (0, -.05 * f, 0)), o.keyframe_insert('location', frame=f)) for f in (1, 48)]; expect('rig', args(span=list(range(1, 49))), [40], t='zombie without bones that slides')
    new(48); o = ch.body('zombie'); expect('rig', args(span=list(range(1, 49))), [110], t='zombie without bones that stands')
    o, r, g = man(); ch.gait(r); ch.walk(r, [(0, 0), (6, 0)], [g], 1, 48); bpy.context.scene.frame_set(24); p = r.matrix_world @ r.pose.bones[ch.names(r)['chest']].matrix.to_translation(); box('car', (1.6, 1.8, 1.2), (p.x, p.y, .7)); expect('rig', A(g), [37], t='body in a car')


def t_light():
    new(4); S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = 480, 270; S.render.engine = 'BLENDER_EEVEE'; g = box('wall', (12, 12, .1), (0, 0, -.05)); b = box('b', (1, 1, 1), (0, 0, .5)); l = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'AREA')); S.collection.objects.link(l); l.location = (2, -1, 3); l.rotation_euler = (-Vector(l.location)).to_track_quat('-Z', 'Y').to_euler(); l.data.size = 2; l.data.energy = 200; blocks.camera([b]); S.eevee.taa_render_samples = 2; expect('light', args(span=[1, 2, 3]), [94], [94], 'dots in soft shadows'); quiet('light', args(span=[1, 2, 3]), 'enough samples')


def t_physics():
    def fall(**k): new(40); g = box('floor', (6, 6, k.get('thick', .4)), (0, 0, -k.get('thick', .4) / 2)); blocks.rigid(g, True, form='BOX'); o = box('ball', (.4,) * 3, (0, 0, k.get('z', .8))); blocks.rigid(o, form='BOX'); return g, o
    A = args(span=list(range(1, 41))); fall(); quiet('physics', A)
    g, o = fall(z=-.05); g.rigid_body.collision_collections = [False] + [True] + [False] * 18; expect('physics', A, [46], t='overlap at the start')
    g, o = fall(z=2); g.rigid_body.collision_collections = [False] + [True] + [False] * 18; expect('physics', A, [47], t='falls through the floor')
    fall(); w = bpy.context.scene.rigidbody_world.point_cache; w.frame_end = 20
    with bpy.context.temp_override(scene=bpy.context.scene, point_cache=w): bpy.ops.ptcache.bake(bake=True)
    expect('physics', A, [58], t='baked for half the film')
    fall(); bpy.context.scene.gravity = (0, 0, -40); expect('physics', A, [59], [59], 'wrong gravity')
    new(12); b = box('body', (1, 1, 1)); b.modifiers.new('c', 'COLLISION'); bpy.ops.mesh.primitive_grid_add(x_subdivisions=12, y_subdivisions=12, size=2); c = bpy.context.object; m = c.modifiers.new('cloth', 'CLOTH'); m.settings.effector_weights.gravity = 0; expect('physics', args(span=list(range(1, 4))), [50], t='cloth in the body')
    new(12); v = [(x, y, 0) for x in range(6) for y in range(6)]; f = [(i * 6 + j, i * 6 + 6 + j, i * 6 + 7 + j, i * 6 + 1 + j) for i in range(5) for j in range(5)]; m = bpy.data.meshes.new('n'); P = [(x if x < 3 else 5.3 - x, y * .9 + x * .1, .3 * math.sin(x * 2.2) if x < 3 else .3 * math.sin(x * 2.2 + 2)) for x, y, z in v]; m.from_pydata(P, [], f); o = bpy.data.objects.new('cloth', m); bpy.context.scene.collection.objects.link(o); q = o.modifiers.new('cloth', 'CLOTH'); q.settings.effector_weights.gravity = 0; expect('physics', args(span=[1, 2]), [51], t='cloth in itself')
    new(12); b = box('stone', (2, 2, 2)); b.modifiers.new('c', 'COLLISION'); e = box('spray', (.5, .5, .5)); p = e.modifiers.new('p', 'PARTICLE_SYSTEM').particle_system.settings; p.count = 60; p.frame_end = 3; p.normal_factor = 0; p.effector_weights.gravity = 0; expect('physics', args(span=list(range(1, 9))), [55], t='particles in a stone')
    say(qa.leak([(1, 1), (9, .98), (20, .5)]) is not None and qa.leak([(1, .2), (9, 1), (20, .97)]) is None, 'physics: 53, loss of liquid from its volumes')
    new(); h = box('head', (1, 1, 1)); d = bpy.data.hair_curves.new('hair'); d.add_curves([4] * 20); d.surface = h; z = np.array([(-.4 + .04 * i, 0, .5 - .1 * j) for i in range(20) for j in range(4)], np.float32); d.points.foreach_set('position', z.ravel()); o = bpy.data.objects.new('hair', d); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); expect('physics', args(), [52], t='hair in the head')
    z[:, 2] = .5 + (np.arange(80) % 4) * .1; d.points.foreach_set('position', z.ravel()); d.update_tag(); bpy.context.view_layer.update(); quiet('physics', args(), 'hair outside the head')


def t_place():
    def land(): new(); return box('ground', (20, 20, .2), (0, 0, -.1))
    land(); c = box('van', (2, 1, 1), (0, 0, .6)); f = box('InteriorFloor', (1, .5, .1)); f.parent = c; [(setattr(c, 'location', (x, 0, .6)), c.keyframe_insert('location', frame=t)) for t, x in ((1, 0), (24, 4))]; A = qa.ask([]); say([o.name for o in A.ground] == ['ground'], f'place: the floor inside a car is no ground, ground is {[o.name for o in A.ground]}')
    g = land(); box('crate', (1, 1, 1), (3, 0, .5)); A = args(ground=[g], span=[1], walk=[((-5, 0), (8, 0))], door=[(-3, 3)]); quiet('place', A)
    g = land(); box('crate', (1, 1, 1), (3, 0, 1.4)); expect('place', args(ground=[g], span=[1]), [61], [61], 'floats')
    g = land(); box('crate', (1, 1, 1), (3, 0, -.2)); expect('place', args(ground=[g], span=[1]), [62], [62], 'too deep')
    g = land(); w = box('wall', (.2, 20, 2), (2, 0, 1)); B = args(ground=[g], span=[1], walk=[((-5, 0), (8, 0))]); expect('place', B, [64], t='a wall without a door')
    w.location.y = 2; bpy.context.view_layer.update(); r = qa.walk_to([g], [w], (-5, 0), (8, 0)); say(r['ok'] and r['metres'] > 18, f"place: 64, way round the wall, {r.get('metres')} m")
    g = land(); box('bin', (.5, .5, .8), (0, 1, .4)); expect('place', args(ground=[g], span=[1], door=[(0, 1)]), [67], t='bin at the door'); expect('place', args(ground=[g], span=[1], door=[(30, 1)]), [66], t='door without ground')
    g = land(); a, b = box('road a', (6, 3, .04), (-5, 0, .02)), box('road b', (6, 3, .04), (5, 0, .02)); expect('place', args(ground=[g, a, b], span=[1]), [63], t='road with a gap')
    g = land(); a, b = box('road a', (3, 18, .04), (0, 0, .02)), box('road line', (.1, 1, .004), (0, 2, .042)); f = box('rain', (9, 9, 5), (0, 0, 2.6)); h, w = box('house', (4, 4, 5), (6, 0, 2.5)), box('frame', (.12, 1, 1.4), (3.98, 0, 2)); R = [r for r in qa.run(args(ground=[g, a, b], span=[1], door=[(-3, 3)]), ['place', 'mesh']) if r['level'] == 'REPAIR']; say(not R, f'place: painted line, rain and a window frame in a wall are right {[(r["n"], r["where"]) for r in R]}')
    g = land(); box('crate', (1, 1, 1), (3, 0, .5)); box('barrel', (.9, .9, 1), (3.5, 0, .5)); expect('place', args(ground=[g], span=[1]), [70], t='two crates in each other')
    g = land(); box('blood drop', (.04,) * 3, (0, 0, 1.5)); expect('place', args(ground=[g]), [59], t='drop that hangs in the air')
    g = land(); a = box('road a', (6, 3, .04), (0, 0, -.2)); expect('place', args(ground=[g, a], span=[1]), [69], t='ground over the road')
    for h, bad in (([.17] * 5, False), ([.17, .17, .25, .17, .17], True), ([.34] * 4, True)):
        g = land(); z = 0; o = box('stairs', (1, .3, h[0]), (0, 0, h[0] / 2))
        for i, x in enumerate(h[1:], 1): z = sum(h[:i + 1]); work(o, lambda b: bmesh.ops.create_cube(b, size=1, matrix=Matrix.Translation((0, .3 * i, z / 2 - h[0] / 2)) @ Matrix.Diagonal((1, .3, z, 1))))
        r = qa.stairs(o); say(bool(r['problems']) == bad and r['steps'] == len(h), f'place: 68, stairs {h[:3]}: {r}')
    g = land(); box('chair', (4, 4, 5), (0, 0, 2.5)); expect('place', args(ground=[g], span=[1]), [74], t='chair of five metres')


def t_camera():
    def set_(): new(); o = box('cup', (.4,) * 3, (0, 0, .5)); box('ground', (20, 20, .2), (0, 0, -.1)); c = blocks.camera([o]); blocks.three_point([o]); bpy.context.scene.camera = c; bpy.context.view_layer.update(); return o, c
    A = args(subject='cup'); o, c = set_(); quiet('camera', A)
    o, c = set_(); box('box', (1, 1, 1), c.matrix_world.translation); expect('camera', A, [76], t='camera in a box')
    o, c = set_(); p = c.location.copy(); f = (Vector((0, 0, .5)) - p).normalized(); s = f.cross(Vector((0, 0, 1))).normalized(); w = box('post', (.1, .1, 3), p + s * .5); [(setattr(c, 'location', p + s * x), c.keyframe_insert('location', frame=q)) for q, x in ((1, 0), (24, 1))]; expect('camera', A, [84], t='camera flies through a post')
    o, c = set_(); c.data.clip_start = (c.location - o.location).length + .05; expect('camera', A, [77], [77], 'hole in the cup')
    o, c = set_(); c.rotation_euler.y += 1; c.rotation_euler.z += 1.2; expect('camera', A, [78], t='cup outside')
    o, c = set_(); box('door', (.8, .8, .8), o.location.lerp(c.location, .5)); expect('camera', A, [79], t='cup hidden')
    o, c = set_(); c.data.dof.use_dof = True; c.data.dof.focus_object = None; c.data.dof.focus_distance = 30; expect('camera', A, [80], t='out of focus')
    o, c = set_(); o.scale = (3.2, 1, 1); bpy.context.view_layer.update(); expect('camera', args(subject='cup', also='360x1280'), [86], t='tall size cuts it')
    o, c = set_(); S = bpy.context.scene; S.render.use_motion_blur = True; S.render.motion_blur_shutter = 2; next(x for x in S.objects if x.type == 'LIGHT').data.use_shadow = False; S.view_settings.view_transform = 'Raw'; expect('camera', A, [82, 91, 103], [82], 'blur, shadow, raw colours')


def t_time():
    def move(K, prop='location', ip='LINEAR'):
        new(); o = box('a', (.5,) * 3)
        for f, v in K: setattr(o, prop, v); o.keyframe_insert(prop, frame=f)
        for c in blocks.curves_of(o):
            for k in c.keyframe_points: k.interpolation = ip
        return o
    A = args(); smooth = [(f, (.1 * f, 0, 0)) for f in range(1, 25)]; move(smooth); quiet('time', A); move([(1, (0, 0, 0)), (24, (3, 0, 0))], ip='BEZIER'); quiet('time', A, 'an eased move')
    J = [(f, (.02 * f + (.3 if f > 12 else 0), 0, 0)) for f in range(1, 25)]; move(J); expect('time', A, [106], t='jump'); quiet('time', args(cut=[13]), 'the same jump at a cut'); bpy.context.scene.render.use_motion_blur = True; expect('time', args(cut=[13]), [116], t='blur over the cut')
    move([(f, (.02 * f + (4 if f > 12 else 0), 0, 0)) for f in range(1, 25)]); expect('time', A, [108], t='teleport')
    move([(f, (0, 0, .02 * f + (1.5 if f > 12 else 0))) for f in range(1, 25)], 'rotation_euler'); expect('time', A, [107], t='turn jumps')
    move([(f, (.1 * (f // 2 * 2), 0, 0)) for f in range(1, 25)]); R = qa.run(A, ['time']); say(any(r['n'] == 109 for r in R), 'time: 109, stands still in every second picture')
    move([(f, (.05 * (f % 2), 0, 0)) for f in range(1, 25)]); expect('time', A, [48], t='trembles')
    o = move(smooth); [setattr(c, 'mute', True) for c in blocks.curves_of(o)]; expect('time', A, [110], [110], 'muted curve')
    o = move([(1, (0, 0, 0)), (12, (1, 0, 0)), (24, (1, 0, 0))], ip='BEZIER')
    for c in blocks.curves_of(o):
        for k in c.keyframe_points: k.handle_left_type = k.handle_right_type = 'FREE'; k.handle_right = (k.co.x + 4, k.co.y + .5); k.handle_left = (k.co.x - 4, k.co.y - .5)
    expect('time', A, [115], [115], 'swings past its key')
    o = move(smooth); [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=f)) for f, h in ((1, False), (12, True))]; bpy.context.scene.frame_set(1); expect('time', A, [117], t='goes in one picture')
    move(smooth); expect('time', args(loop=True), [114], t='loop does not close'); move([(f, (math.cos(f * math.pi / 12), math.sin(f * math.pi / 12), 0)) for f in range(1, 25)]); quiet('time', args(loop=True), 'a round loop')


def t_project():
    new(); box('a'); quiet('project', args())
    new(); o = box('a'); d = tempfile.mkdtemp(); i = picture('red', (1, 0, 0), d=d); i.use_fake_user = True; expect('project', args(), [136, 147], [136, 147], 'fixed path, not packed')
    new(); a, b = box('a'), box('b', at=(3, 0, 0)); a.modifiers.new('cut', 'BOOLEAN'); c = b.constraints.new('COPY_LOCATION'); expect('project', args(), [34, 146], t='cut and constraint without target')
    new(); o = box('a'); m = o.modifiers.new('mask', 'MASK'); o.vertex_groups.new(name='none'); m.vertex_group = 'none'; expect('project', args(), [146], t='nothing left')
    new(); o = box('a'); x = o.driver_add('location', 0).driver; x.expression = 'random.random()'; expect('project', args(), [150], t='random driver')
    new(); o = box('a'); x = o.driver_add('location', 0).driver; x.expression = 'nothing_here + 1'; bpy.context.view_layer.update(); bpy.context.scene.frame_set(2); expect('project', args(), [34], t='broken driver')
    new(); o = box('a'); count = [0]; h = lambda s, *_: (count.__setitem__(0, count[0] + 1), setattr(o, 'location', (count[0], 0, 0))); bpy.app.handlers.frame_change_pre.append(h); expect('project', args(), [145], t='place that counts'); bpy.app.handlers.frame_change_pre.clear()
    import random, subprocess, sys
    def build(seed): new(); random.seed(seed); [box(f'b{k}', (.2,) * 3, (random.random() * 5, random.random() * 5, 0)) for k in range(12)]; return qa.state([1, 12])
    a, b, c = build(4), build(4), build(5); say(a == b != c, 'project: 150, same seed same scene, other seed other scene')
    build(4); d = tempfile.mkdtemp(); p, q = os.path.join(d, 'a.blend'), os.path.join(d, 'b.blend'); o = box('mirrored', at=(9, 0, 0)); o.scale = (1, 1, -1); bpy.ops.wm.save_as_mainfile(filepath=p); before = open(p, 'rb').read()
    r = subprocess.run([bpy.app.binary_path, '-b', p, '-P', os.path.join(qa.HERE, 'qa.py'), '--', '--only', 'mesh', '--fix', q], capture_output=True, text=True, errors='replace').stdout; say('MENDED  14' in r and 'opened again: everything' in r and 'QA 0 to repair' in r and open(p, 'rb').read() == before, 'project: 148 and 149, repaired copy saved, opened again, original untouched' + ('' if 'opened again' in r else r[-900:]))


def run(kind):
    import traceback
    for k in (kind.split(',') if kind != 'all' else qa.KINDS):
        try: globals()['t_' + k]()
        except Exception: traceback.print_exc(); say(False, f'{k}: stopped by an error')
    print(f'{len(BAD)} failed'); return bool(BAD)
