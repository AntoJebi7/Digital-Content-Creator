"""Brings a found model in, looks for faults and repairs them.

    blender -b --factory-startup -P model.py -- car.glb --size 4.4 [--most 60000] [--out car.blend]
    blender -b --factory-startup -P model.py -- --test

In your own scene script:  import model;  objs = model.load('car.glb');  print(model.inspect(objs));  model.repair(objs, size=4.4)
size is the largest real measure in metres. Without it a guess from the name is used, otherwise the size stays and is reported."""
import bpy, bmesh, argparse, json, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import assets
REAL = {'car': (3.4, 5.4), 'van': (4.4, 7), 'truck': (5, 18), 'bus': (8, 18), 'bicycle': (1.5, 2), 'motorcycle': (1.8, 2.5), 'person': (1.4, 2.05), 'man': (1.5, 2.05), 'woman': (1.45, 1.95), 'zombie': (1.4, 2.05), 'child': (.8, 1.5), 'door': (1.9, 2.4), 'chair': (.7, 1.2), 'table': (.7, 2.6), 'sofa': (1.4, 3), 'bed': (1.8, 2.3), 'barrel': (.7, 1.1), 'bottle': (.15, .4), 'cup': (.07, .15), 'phone': (.13, .18), 'laptop': (.28, .42), 'house': (6, 20), 'cabin': (4, 12), 'tree': (3, 30), 'dog': (.4, 1.4), 'cat': (.4, .9), 'horse': (2, 3)}
def expected(name):
    import re
    n = re.sub(r'([a-z])([A-Z])', r'\1 \2', name).lower().replace('_', ' '); return next((v for k, v in REAL.items() if re.search(rf'(?<![a-z]){k}s?(?![a-z])', n)), None)


def load(path):
    """Any usual format, by what the file is and not by its ending. Everything lands in one collection with the name of the file."""
    s = bpy.context.scene; old = set(bpy.data.objects); k = assets.kind(path); assert k in ('glb', 'gltf', 'fbx', 'obj', 'usdc', 'usda', 'usdz', 'blend'), f'{path}: format not known'
    if k in ('glb', 'gltf'): bpy.ops.import_scene.gltf(filepath=path)
    elif k == 'fbx': bpy.ops.import_scene.fbx(filepath=path)
    elif k == 'obj': bpy.ops.wm.obj_import(filepath=path)
    elif k.startswith('usd'): bpy.ops.wm.usd_import(filepath=path)
    else:
        with bpy.data.libraries.load(path) as (a, b): b.objects = a.objects
        [s.collection.objects.link(o) for o in b.objects if o]
    new = [o for o in bpy.data.objects if o not in old]; shown = {q.custom_shape for o in new if o.type == 'ARMATURE' for q in o.pose.bones if q.custom_shape}
    for o in [o for o in new if o in shown or o.type in ('CAMERA', 'LIGHT')]: new.remove(o); bpy.data.objects.remove(o)
    c = bpy.data.collections.new(os.path.splitext(os.path.basename(path))[0]); s.collection.children.link(c)
    for o in new: [q.objects.unlink(o) for q in list(o.users_collection)]; c.objects.link(o)
    bpy.context.view_layer.update(); return new
def box(objs):
    P = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]; return Vector(map(min, zip(*P))), Vector(map(max, zip(*P)))
def pictures(objs): return {n.image for o in objs for m in o.material_slots if m.material and m.material.node_tree for n in m.material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}
def inside_out(bm):
    """Faces that look the wrong way, part by part: turning exactly these makes the part right. Works on a welded copy, because seams split a skin into pieces."""
    c = bm.copy(); c.faces.ensure_lookup_table(); tag = c.faces.layers.int.new('from'); L = []; seen = set()
    for i, f in enumerate(c.faces): f[tag] = i
    size = max((max(v.co[k] for v in c.verts) - min(v.co[k] for v in c.verts) for k in range(3)), default=0) if c.verts else 0; bmesh.ops.remove_doubles(c, verts=c.verts, dist=1e-5 * size)
    for f in c.faces:
        if f in seen: continue
        st, part = [f], []; seen.add(f)
        while st:
            x = st.pop(); part.append(x)
            for e in x.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        E = {e for x in part for e in x.edges}; edge = sum(len(e.link_faces) == 1 for e in E) / len(E); mixed = sum(len(e.link_faces) == 2 and not e.is_contiguous for e in E); m = sum((x.calc_center_median() for x in part), Vector()) / len(part); v = sum((x.calc_center_median() - m).dot(x.normal) * x.calc_area() for x in part)
        if mixed or edge < .15 and len(part) > 3 and v < 0:                               # let Blender agree on one side, then flip only what differs. A skin that cannot agree (a strip with a twist) stays
            old = {x: x.normal.copy() for x in part}; bmesh.ops.recalc_face_normals(c, faces=part); turned = [x for x in part if x.normal.dot(old[x]) < 0]
            if edge >= .15 and sum(x.calc_area() for x in turned) > .5 * sum(x.calc_area() for x in part): k = set(turned); turned = [x for x in part if x not in k]
            if turned: L.append(([x[tag] for x in turned], False))
    c.free(); return L
def inspect(objs, name=None):
    M = [o for o in objs if o.type == 'MESH']; assert M, 'no mesh in this file'; lo, hi = box(M); d = hi - lo; R = {'objects': len(M), 'triangles': 0, 'size_m': [round(x, 3) for x in d], 'bottom_m': round(lo.z, 3), 'skeleton': any(o.type == 'ARMATURE' for o in objs), 'movements': [a.name for a in bpy.data.actions]}; P = []
    for o in M:
        o.data.calc_loop_triangles(); R['triangles'] += len(o.data.loop_triangles); bm = bmesh.new(); bm.from_mesh(o.data); loose = sum(not v.link_faces for v in bm.verts); thin = sum(f.calc_area() < 1e-12 for f in bm.faces); wild = sum(len(e.link_faces) > 2 for e in bm.edges); wrong = len(inside_out(bm)) if len(bm.faces) < 400000 else 0; q = {tuple(round(x, 6) for x in v.co) for v in bm.verts}; twice = len(bm.verts) - len(q)
        for n, t in ((loose, 'loose points'), (thin, 'faces without area'), (wild, 'edges with three or more faces'), (wrong, 'parts with faces turned the wrong way')):
            if n: P.append(f'{o.name}: {n} {t}')
        if twice > .02 * len(bm.verts) and not o.data.uv_layers: P.append(f'{o.name}: {twice} points lie on others')
        uv = o.data.uv_layers.active
        if not uv: P.append(f'{o.name}: no UV map')
        else:
            a = np.empty(len(uv.data) * 2, np.float32); uv.data.foreach_get('uv', a)
            if not np.isfinite(a).all() or np.ptp(a) < 1e-6: P.append(f'{o.name}: UV map is empty')
        if not any(m.material for m in o.material_slots): P.append(f'{o.name}: no material')
        if o.matrix_world.determinant() < 0: P.append(f'{o.name}: mirrored by a negative scale')
        bm.free()
    for i in pictures(M):
        if i.source == 'FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath)): P.append(f'picture missing: {os.path.basename(i.filepath)}')
        elif max(i.size) > 4096: P.append(f'{i.name}: {max(i.size)} pixels, more than a film picture needs')
    e = expected(name or (M[0].users_collection[0].name if M[0].users_collection else M[0].name)); big = max(d)
    if e and not e[0] * .8 <= big <= e[1] * 1.25: P.append(f'wrong size: {big:.3g} m, such a thing measures {e[0]} to {e[1]} m')
    if abs(lo.z) > .02 * big: P.append(f'does not stand on zero, its lowest point is at {lo.z:.3g} m')
    c = (lo + hi) / 2
    if max(abs(c.x), abs(c.y)) > .1 * big: P.append('its middle is not at zero')
    R['problems'] = P; return R
def find_pictures(objs, places):
    """Looks for lost pictures by name in the folders given, also below them."""
    F = {}; done = []
    for p in places:
        for r, _, fs in os.walk(p): [F.setdefault(f.lower(), os.path.join(r, f)) for f in fs]
    for i in pictures(objs):
        if i.source == 'FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath)):
            n = os.path.basename(i.filepath.replace('\\', '/')).lower(); stem = os.path.splitext(n)[0]; h = F.get(n) or next((v for k, v in F.items() if os.path.splitext(k)[0] == stem), None)
            if h: i.filepath = h; i.reload(); done.append(n)
    return done
def unfold(o):
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); o.data.uv_layers or o.data.uv_layers.new(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.01); bpy.ops.object.mode_set(mode='OBJECT')
def repair(objs, size=None, places=(), most=None, up=None):
    """Puts right what can be put right without changing the look. up='Y' stands a model up that lies on its back. Returns what was done."""
    M = [o for o in objs if o.type == 'MESH']; done = []; moving = any(o.type == 'ARMATURE' for o in objs); f = find_pictures(objs, places)
    if f: done.append(f'{len(f)} pictures found again')
    for o in M:
        bm = bmesh.new(); bm.from_mesh(o.data); n = len(bm.verts), len(bm.faces)
        if not o.data.shape_keys: bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        if not o.data.shape_keys: bmesh.ops.dissolve_degenerate(bm, dist=1e-7, edges=bm.edges)
        if not o.data.uv_layers and not o.data.shape_keys: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6 * max(o.dimensions) if max(o.dimensions) else 1e-6)
        W = inside_out(bm)
        bm.faces.ensure_lookup_table()
        for part, mixed in W: (bmesh.ops.recalc_face_normals if mixed else bmesh.ops.reverse_faces)(bm, faces=[bm.faces[i] for i in part])
        bm.to_mesh(o.data)
        if W: done.append(f'{o.name}: {len(W)} parts turned right side out')
        if len(bm.verts) != n[0]: done.append(f'{o.name}: {n[0] - len(bm.verts)} useless points gone')
        bm.free(); o.data.update()
        if not o.data.uv_layers: unfold(o); done.append(f'{o.name}: UV map made')
    top = [o for o in objs if o.parent not in objs]; T = lambda m: ([setattr(o, 'matrix_world', m @ o.matrix_world) for o in top], bpy.context.view_layer.update())
    if up == 'Y': T(Matrix.Rotation(math.pi / 2, 4, 'X')); done.append('stood up')
    bpy.context.view_layer.update()
    lo, hi = box(M); big = max(hi - lo); e = expected(M[0].users_collection[0].name) if M[0].users_collection else None
    if not size and e and not e[0] * .8 <= big <= e[1] * 1.25: r = next((x for x in (.01, 100, .0254, .3048, .001, 1000) if e[0] * .8 <= big * x <= e[1] * 1.25), None); size = big * r if r else sum(e) / 2
    if size and abs(size / big - 1) > .01: T(Matrix.Scale(size / big, 4)); done.append(f'size from {big:.3g} to {size:.3g} m')
    lo, hi = box(M); c = (lo + hi) / 2
    if max(abs(c.x), abs(c.y), abs(lo.z)) > 1e-4 * max(hi - lo): T(Matrix.Translation((-c.x, -c.y, -lo.z))); done.append('stands on zero, middle at zero')
    n = sum(len(p.vertices) - 2 for o in M for p in o.data.polygons)
    if most and n > most and not moving:
        for o in M: m = o.modifiers.new('fewer', 'DECIMATE'); m.ratio = most / n
        done.append(f'{n} triangles to about {most}, as a modifier that can be taken off')
    return done
def overlap(a, b):
    """How many faces of two objects cut each other."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    def t(o): m = o.evaluated_get(dg).to_mesh(); return BVHTree.FromPolygons([o.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons])
    return len(t(a).overlap(t(b)))


def test():
    import tempfile, shutil
    with tempfile.TemporaryDirectory() as d:
        assets.get('polyhaven:Barrel_01', d); f = os.path.join(d, 'Barrel_01', 'Barrel_01_1k.gltf'); bpy.ops.wm.read_factory_settings(use_empty=True); L = load(f); a = inspect(L); print('as it comes:', a, flush=True); assert not [p for p in a['problems'] if 'missing' in p or 'size' in p]
        # now break it on purpose
        o = next(x for x in L if x.type == 'MESH'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.reverse_faces(bm, faces=bm.faces); [bm.verts.new((x, 0, 0)) for x in range(5)]; bm.to_mesh(o.data); bm.free(); top = [x for x in L if x.parent not in L]
        for x in top: x.matrix_world = Matrix.Translation((300, 0, 50)) @ Matrix.Scale(100, 4) @ x.matrix_world
        bpy.context.view_layer.update(); away = os.path.join(d, 'elsewhere', 'deep'); shutil.move(os.path.join(d, 'Barrel_01', 'textures'), away)
        for i in pictures(L):
            if i.packed_file: i.unpack(method='REMOVE')
            i.filepath = os.path.join(d, 'Barrel_01', 'textures', os.path.basename(i.filepath))
        b = inspect(L); print('broken:', b['problems']); assert sum(any(k in p for p in b['problems']) for k in ('loose', 'wrong way', 'missing', 'wrong size', 'stand on zero', 'middle')) == 6, b['problems']; print('done:', repair(L, places=[d])); c = inspect(L); print('after:', c); assert not [p for p in c['problems'] if 'three or more' not in p] and abs(max(c['size_m']) - max(a['size_m'])) < .01; print('ok     six faults found and repaired, original size back')
        bpy.ops.mesh.primitive_monkey_add(size=1.5); m = bpy.context.object
        while m.data.uv_layers: m.data.uv_layers.remove(m.data.uv_layers[0])
        r = repair([m], most=300); assert m.data.uv_layers and m.modifiers; print('ok     UV map and fewer faces:', r)
        for n, e in (('glb', bpy.ops.export_scene.gltf), ('fbx', bpy.ops.export_scene.fbx), ('obj', bpy.ops.wm.obj_export), ('usdc', bpy.ops.wm.usd_export)):
            p = os.path.join(d, 'x.' + n); e(filepath=p); bpy.ops.wm.read_factory_settings(use_empty=True) if n != 'glb' else None; q = load(p); assert any(o.type == 'MESH' for o in q); print('ok     reads', n)


if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('file', nargs='?'); A.add_argument('--test', action='store_true'); A.add_argument('--size', type=float); A.add_argument('--most', type=int); A.add_argument('--up'); A.add_argument('--out'); A = A.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    if A.test: test()
    elif A.file:
        bpy.ops.wm.read_factory_settings(use_empty=True); L = load(os.path.abspath(A.file)); print('BEFORE', json.dumps(inspect(L), indent=1)); print('DONE', repair(L, A.size, [os.path.dirname(os.path.abspath(A.file))], A.most, A.up)); r = inspect(L); print('AFTER', json.dumps(r, indent=1))
        if A.out: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.out))
