"""Look for mistakes in a scene before any long render. No picture is rendered.

    blender film.blend -b -P check_scene.py -- --subject Cup,Hand [--shots 1-48,49-120] [--json report.json]

Subject is what the viewer must see. Exit code 1 when something must be repaired. Notes are only worth a look."""
import bpy, argparse, json, os, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
A = argparse.ArgumentParser(); A.add_argument('--subject', default=''); A.add_argument('--shots', default=''); A.add_argument('--json')
A = A.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []); S = bpy.context.scene; bad, note = [], []
shots = [tuple(map(int, x.split('-'))) for x in A.shots.split(',')] if A.shots else [(S.frame_start, S.frame_end)]
seen = [o for o in S.objects if not o.hide_render]; mesh = [o for o in seen if o.type in ('MESH', 'CURVE', 'FONT', 'CURVES')]

# files and settings
for i in bpy.data.images:
    if i.source in ('FILE', 'SEQUENCE', 'MOVIE') and not i.packed_file and i.filepath and i.users and not os.path.exists(bpy.path.abspath(i.filepath)): bad.append(f'picture missing: {i.filepath}')
for l in bpy.data.libraries:
    if not os.path.exists(bpy.path.abspath(l.filepath)): bad.append(f'linked file missing: {l.filepath}')
if S.camera is None: bad.append('no camera')
glow = any(n.type == 'EMISSION' or (n.type == 'BSDF_PRINCIPLED' and n.inputs['Emission Strength'].default_value > 0) for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes)
if not any(o.type == 'LIGHT' for o in seen) and not glow and not (S.world and S.world.node_tree): bad.append('no light, no glowing thing and no sky')
if S.render.resolution_percentage != 100: note.append(f'size is at {S.render.resolution_percentage}%')
if any(x % 2 for x in (S.render.resolution_x, S.render.resolution_y)): bad.append('width and height must be even numbers for MP4')
if S.render.use_border: bad.append('a render region is on, so only a part is drawn')
if not mesh: bad.append('nothing to see: no visible object')

# single objects
for o in mesh:
    if not o.material_slots or not any(s.material for s in o.material_slots): note.append(f'{o.name}: no material, so it is plain grey')
    if min(abs(x) for x in o.matrix_world.to_scale()) < 1e-5: bad.append(f'{o.name}: size 0 in one direction')
    if o.type == 'MESH' and not o.data.vertices and not o.modifiers: bad.append(f'{o.name}: empty')
    if o.rigid_body and max(abs(x - 1) for x in o.matrix_world.to_scale()) > .01 and o.rigid_body.collision_shape in ('MESH', 'CONVEX_HULL'): note.append(f'{o.name}: apply the scale before physics')
for o in S.objects:
    for m in o.modifiers:
        if m.type == 'NODES' and m.node_group is None: bad.append(f'{o.name}: geometry nodes without a node group')
        c = getattr(m, 'point_cache', None)
        if m.type in ('CLOTH', 'SOFT_BODY') and c and not c.is_baked: note.append(f'{o.name}: {m.type.lower()} is not baked. Bake it, or single frames come out wrong')
        if m.type == 'FLUID' and m.fluid_type == 'DOMAIN' and not (m.domain_settings.has_cache_baked_data or m.domain_settings.has_cache_baked_any): bad.append(f'{o.name}: fluid is not baked')
    for k in o.constraints:
        if hasattr(k, 'target') and k.target is None and k.type != 'ARMATURE': bad.append(f'{o.name}: {k.name} has no target')
if S.rigidbody_world and S.rigidbody_world.collection and S.rigidbody_world.collection.objects and not S.rigidbody_world.point_cache.is_baked: note.append('rigid bodies are not baked. Bake them, or single frames come out wrong')
names = {}
for o in mesh:
    k = (o.data.name if o.data else o.name, tuple(round(x, 3) for r in o.matrix_world for x in r))
    if k in names: note.append(f'{o.name} lies exactly on {names[k]}: flicker')
    names[k] = o.name

# what the camera sees, at the start, middle and end of each shot
subject = [bpy.data.objects.get(n) for n in A.subject.split(',') if n]
if None in subject: bad.append('subject not found: ' + ', '.join(n for n in A.subject.split(',') if n and not bpy.data.objects.get(n)))
subject = [o for o in subject if o]
if not subject: note.append('no --subject given, so nobody checked if it is in the picture')
last = {}
for a, b in shots:
    for f in sorted({a, (a + b) // 2, b}):
        S.frame_set(f); cam = S.camera
        if not cam: break
        dg = bpy.context.evaluated_depsgraph_get(); eye = cam.evaluated_get(dg).matrix_world.translation
        for o in subject:
            e = o.evaluated_get(dg); pts = [e.matrix_world @ Vector(c) for c in e.bound_box]; mid = sum(pts, Vector()) / 8; q = [world_to_camera_view(S, cam, p) for p in pts]; m = world_to_camera_view(S, cam, mid)
            if any(x != x for x in mid): bad.append(f'frame {f}: {o.name} has no valid place, the physics blew up'); continue
            if m.z <= 0 or not (0 < m.x < 1 and 0 < m.y < 1): bad.append(f'frame {f}: {o.name} is outside the picture'); continue
            wide = max(p.x for p in q) - min(p.x for p in q); high = max(p.y for p in q) - min(p.y for p in q)
            if max(wide, high) < .06: note.append(f'frame {f}: {o.name} is tiny, {max(wide, high):.0%} of the picture')
            if min(min(p.x, p.y) for p in q) < 0 or max(max(p.x, p.y) for p in q) > 1: note.append(f'frame {f}: {o.name} touches or crosses the edge')
            free = 0; test = [mid] + [mid.lerp(p, .6) for p in pts]
            for p in test: d = p - eye; hit, _, _, _, h, _ = S.ray_cast(dg, eye, d.normalized(), distance=d.length + 1e-3); free += not hit or (h and h.original in subject)
            if free / len(test) < .35: bad.append(f'frame {f}: {o.name} is hidden behind something, {free} of {len(test)} points visible')
            if cam.data.dof.use_dof and not cam.data.dof.focus_object and abs((mid - eye).length - cam.data.dof.focus_distance) > .35 * (mid - eye).length: note.append(f'frame {f}: focus is not on {o.name}')
tri = sum(len(i.object.data.loop_triangles) if i.object.type == 'MESH' and (i.object.data.calc_loop_triangles() or True) else 0 for i in bpy.context.evaluated_depsgraph_get().object_instances)
bad, note = list(dict.fromkeys(bad)), list(dict.fromkeys(note))
print(f'SCENE {len(mesh)} visible objects, {tri:,} triangles, {S.render.resolution_x}x{S.render.resolution_y}, {S.render.fps} frames a second, {S.render.engine}')
for x in bad: print('REPAIR', x)
for x in note[:30]: print('NOTE  ', x)
print('SCENE', 'must be repaired' if bad else 'ok')
if A.json: json.dump({'repair': bad, 'note': note, 'triangles': tri}, open(A.json, 'w', encoding='utf8'), indent=1)
sys.exit(1 if bad else 0)
