"""Building blocks for films in Blender 5.3, each with its own quick test.

    blender -b --factory-startup -P blocks.py -- --test all          # every block, tiny pictures, about a minute
    blender -b --factory-startup -P blocks.py -- --test cloth,ik     # only these

In your own script:  import sys; sys.path.append('<skill>/scripts'); import blocks as B
Units are metres. Everything depends on the frame number or a seed, so each picture can be drawn alone."""
import bpy, math, os, random, sys, tempfile, time
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

D = bpy.data


# ---------- small helpers ----------
def empty_scene(fps=24, frames=48, size=(320, 180)):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    s.render.fps, s.frame_start, s.frame_end = fps, 1, frames; s.render.resolution_x, s.render.resolution_y = size
    s.world = D.worlds.new('sky'); s.render.engine = 'BLENDER_EEVEE'; return s


def link(o):
    bpy.context.scene.collection.objects.link(o); return o


def shape(kind, at=(0, 0, 0), size=1.0, mat=None, name=None, **kw):
    add = getattr(bpy.ops.mesh, f'primitive_{kind}_add'); add(location=at, **({'radius': size / 2} if kind in ('uv_sphere', 'ico_sphere', 'cylinder', 'cone') and 'radius1' not in kw and kind != 'cone' else {'size': size} if kind in ('cube', 'plane', 'grid') else {}), **kw)
    o = bpy.context.object; o.name = name or kind
    if mat: o.data.materials.append(mat)
    return o


def shaped(o):
    """The mesh as it is on this frame, with all modifiers, in world space."""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); pts = [e.matrix_world @ v.co for v in m.vertices]; e.to_mesh_clear(); return pts


def curves_of(o):
    """The F-curves of an object. Since Blender 5 an action has layers, strips and slots."""
    a = o.animation_data; return [f for l in a.action.layers for st in l.strips for f in st.channelbag(a.action_slot).fcurves] if a and a.action else []


def picture(path):
    s = bpy.context.scene; s.render.filepath = path; s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
    i = D.images.load(path, check_existing=False); import numpy as np; w, h = i.size; a = np.empty(w * h * 4, dtype=np.float32); i.pixels.foreach_get(a); D.images.remove(i); return a.reshape(h, w, 4)[::-1]


# ---------- materials ----------
def pbr(name, color=(.5, .5, .5), rough=.5, metal=0.0, coat=0.0, aniso=0.0, sss=0.0, maps=None, scale=1.0, triplanar=False):
    """maps: {'color': file, 'rough': file, 'normal': file, 'height': file}. Only the colour picture is colour, the rest is data."""
    m = D.materials.new(name); t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); i = b.inputs
    i['Base Color'].default_value = (*color, 1); i['Roughness'].default_value = rough; i['Metallic'].default_value = metal; i['Coat Weight'].default_value = coat; i['Anisotropic'].default_value = aniso; i['Subsurface Weight'].default_value = sss
    if maps:
        co = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; t.links.new(co.outputs['Object' if triplanar else 'UV'], mp.inputs[0])
        for k, f in maps.items():
            x = t.nodes.new('ShaderNodeTexImage'); x.image = D.images.load(f, check_existing=True); x.projection = 'BOX' if triplanar else 'FLAT'; x.projection_blend = .3; t.links.new(mp.outputs[0], x.inputs[0])
            if k != 'color': x.image.colorspace_settings.name = 'Non-Color'
            if k == 'color': t.links.new(x.outputs[0], i['Base Color'])
            elif k == 'rough': t.links.new(x.outputs[0], i['Roughness'])
            elif k == 'normal': n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(x.outputs[0], n.inputs['Color']); t.links.new(n.outputs[0], i['Normal'])
            elif k == 'height': n = t.nodes.new('ShaderNodeDisplacement'); n.inputs['Scale'].default_value = .02; t.links.new(x.outputs[0], n.inputs['Height']); t.links.new(n.outputs[0], next(o for o in t.nodes if o.type == 'OUTPUT_MATERIAL').inputs['Displacement']); m.displacement_method = 'BOTH'
    return m


def texel(o, n):
    """Size in metres of four pixels of the picture behind a normal map, as it lies on this object."""
    i = next((l.from_node for l in n.inputs['Color'].links if l.from_node.type == 'TEX_IMAGE' and l.from_node.image), None)
    if not i or not i.image.size[0] or o.type != 'MESH' or not o.data.uv_layers.active: return None
    me = o.data; uv = me.uv_layers.active.data; A = B = 0.0; k = next((float(l.from_node.inputs['Scale'].default_value[0]) for l in i.inputs['Vector'].links if l.from_node.type == 'MAPPING'), 1.0); z = o.matrix_world.to_scale()
    for p in me.polygons[:][::max(1, len(me.polygons) // 400)]: q = [uv[j].uv for j in p.loop_indices]; B += abs(sum(q[a].x * q[a - 1].y - q[a - 1].x * q[a].y for a in range(len(q)))) / 2; A += p.area * abs(z.x * z.y * z.z) ** (2 / 3)
    return 4 * math.sqrt(A / B) / i.image.size[0] / max(abs(k), 1e-6) if B > 1e-12 else None


def layers(m, o=None):
    """Each pattern that makes bumps, with the link it runs through, its middle value and the size in metres of its smallest detail.
    A sine behind a pattern, as in rain rings, makes finer lines than the pattern itself: 180 degrees are one line."""
    out = []
    for b in [n for n in m.node_tree.nodes if n.type in ('BUMP', 'NORMAL_MAP')] if m.node_tree else []:
        if b.type == 'NORMAL_MAP':
            if o and (x := texel(o, b)): out.append((None, 0, x))
            continue
        todo, seen = [(l, 1.0, None) for l in b.inputs['Height'].links], set()
        while todo:
            l, k, wave = todo.pop(); n = l.from_node
            if (l.from_socket, wave) in seen: continue
            seen.add((l.from_socket, wave)); op = n.operation if n.type == 'MATH' else ''
            if n.type in ('TEX_NOISE', 'TEX_VORONOI', 'TEX_WAVE', 'TEX_CHECKER', 'TEX_BRICK') and not n.inputs['Scale'].is_linked and n.inputs['Scale'].default_value:
                z = abs(n.inputs['Scale'].default_value); out.append((wave, 0, math.pi / (k * z)) if wave else (l, .5, .5 / z)); continue
            if op in ('SINE', 'COSINE'): wave, k = l, 1.0
            elif wave and op == 'MULTIPLY': k *= next((abs(q.default_value) for q in n.inputs[:2] if not q.is_linked), 1.0) or 1.0
            todo += [(q, k, wave) for i in n.inputs for q in i.links]
    return out


def finest(m, o=None):
    """Size in metres of the smallest bump in a material. None when there is no bump."""
    return min((x for *_, x in layers(m, o)), default=None)


def pixel(cam=None, scene=None):
    """Width of one pixel in metres at 1 m distance."""
    s = scene or bpy.context.scene; c = (cam or s.camera).data; return c.sensor_width / c.lens / (s.render.resolution_x * s.render.resolution_percentage / 100)


def calm(m, size=None, px=None):
    """Against white dots on wet or shiny ground. Bumps smaller than a pixel turn into single glaring points that jump. Here each pattern fades
    out only where its own details become too small, by distance and by angle: the grain of the stone goes early, the rings of the rain stay near
    the camera. What is lost becomes a softer shine on dull places, as with the eye. Water stays a mirror."""
    t = m.node_tree; px = px or pixel(); N = t.nodes.new; bumps = [n for n in t.nodes if n.type in ('BUMP', 'NORMAL_MAP') and not n.label.startswith('calm')]; L = [] if size else layers(m); size = size or min((x for *_, x in L), default=None) or m.get('finest')
    if not size or not bumps: return False
    def op(kind, a, b=None, c=None, clamp=False):
        n = N('ShaderNodeMath'); n.operation = kind; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is not None: t.links.new(v, n.inputs[i]) if hasattr(v, 'node') else setattr(n.inputs[i], 'default_value', v)
        return n.outputs[0]
    cam, geo, dot = N('ShaderNodeCameraData'), N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; t.links.new(geo.outputs['Incoming'], dot.inputs[0]); t.links.new(geo.outputs['True Normal'], dot.inputs[1])
    foot = op('DIVIDE', op('MULTIPLY', cam.outputs['View Distance'], px), op('MAXIMUM', op('ABSOLUTE', dot.outputs['Value']), .04)); fade = lambda x: op('MULTIPLY', op('SUBTRACT', op('DIVIDE', x, foot), 1.0), .4, clamp=True)
    parts = {}
    for l, mid, x in L:
        if l: k = (l.from_socket, l.to_socket); parts[k] = (mid, min(x, parts.get(k, (0, x))[1]))
    for (a, b), (mid, x) in parts.items(): t.links.new(op('MULTIPLY_ADD', op('SUBTRACT', a, mid), fade(x), mid), b)
    for b in bumps:
        if b.type == 'NORMAL_MAP' or not parts: i = b.inputs['Strength']; old = i.links[0].from_socket if i.links else i.default_value; t.links.new(op('MULTIPLY', fade(m.get('finest', size) if b.type == 'NORMAL_MAP' else size), old), i)
        b.label = 'calm ' + (b.label or b.name)
    keep = fade(size)
    for p in [n for n in t.nodes if n.type == 'BSDF_PRINCIPLED']: i = p.inputs['Roughness']; old = i.links[0].from_socket if i.links else i.default_value; t.links.new(op('ADD', old, op('MULTIPLY', op('MULTIPLY', op('SUBTRACT', 1.0, keep), .12), op('MULTIPLY', old, 4.0, clamp=True))), i)
    return True


def spin(frames):
    """Fastest turning thing that is seen: degrees in one picture, name, frame. For wheels, fans, propellers, tumbling bodies."""
    s = bpy.context.scene; F = list(frames); best = (0.0, '', F[0]); last = {}
    V = [o for o in s.objects if o.type == 'MESH' and not o.hide_render and (o.animation_data or o.parent or o.rigid_body or o.constraints)]; at = set(F[::max(1, len(F) // 24)]); near = {}
    for f in sorted(at | {f + 1 for f in at}):
        s.frame_set(f)
        for o in V:
            q = o.matrix_world.to_quaternion()
            if o.name in last and last[o.name][0] == f - 1:
                a = math.degrees(last[o.name][1].rotation_difference(q).angle); a = min(a, 360 - a); a > best[0] and (best := (a, o.name, f))
            last[o.name] = (f, q)
    return best


def smooth_spin(frames, most=6.0):
    """Against torn wheels. EEVEE smears each picture in straight lines, so a turning wheel falls apart into hatched pieces. Enough steps in
    each picture, at most 6 degrees apart, make it round. Cycles needs curved motion instead. Gives degrees, name, steps."""
    s = bpy.context.scene; a, n, f = spin(frames); r = s.render; r.use_motion_blur = r.use_motion_blur or a > 15; k = max(1, min(64, math.ceil(a * r.motion_blur_shutter / most)))
    s.eevee.motion_blur_steps = max(k, s.eevee.motion_blur_steps)
    if r.engine == 'CYCLES' and n:
        for o in s.objects:
            if o.type == 'MESH' and (o.name == n or o.parent): o.cycles.use_motion_blur = True; o.cycles.motion_steps = min(7, max(o.cycles.motion_steps, math.ceil(math.log2(max(2, k)))))
    return {'degrees': round(a, 1), 'what': n, 'frame': f, 'steps': s.eevee.motion_blur_steps}


def noise(a, b):
    """Grain of picture a against its cleaner version b: share of small tiles with visible dots, in the lit and in the dark parts."""
    d = (a - b)[:, :, :3].mean(2); m = b[:, :, :3].mean(2); d = d - (np.roll(d, 1, 0) + np.roll(d, -1, 0) + np.roll(d, 1, 1) + np.roll(d, -1, 1)) / 4; h, w = d.shape; t = 16; q = lambda x: x[:h // t * t, :w // t * t].reshape(h // t, t, w // t, t); return float((np.sqrt((q(d) ** 2).mean((1, 3))) > .012 + .03 * q(m).mean((1, 3))).mean())


def shadow_room():
    """EEVEE keeps all shadows in one store. When it is full, shadows vanish without a word in the picture. Many lamps need the large store."""
    s = bpy.context.scene; n = sum(o.type == 'LIGHT' and not o.hide_render and o.data.use_shadow for o in s.objects); need = '1024' if n >= 6 else '512'
    if int(s.eevee.shadow_pool_size) < int(need): s.eevee.shadow_pool_size = need; return True
    return False


def quiet_noise(frame=None, most=512, scale=34, limit=.01, change=True):
    """Against dots in soft shadows, on skin, walls and roofs, the look of a bad signal. The same picture is made with twice the samples: what
    differs in fine dots is noise. Then the samples go up until it is gone. Each picture is used twice, so it stays quick."""
    import tempfile; s = bpy.context.scene; e = s.eevee; r = s.render; cyc = r.engine == 'CYCLES'; frame and s.frame_set(frame); keep = r.filepath, r.resolution_percentage, r.image_settings.file_format, r.use_motion_blur; f = os.path.join(tempfile.mkdtemp(), 'n.png')
    get = lambda: s.cycles.samples if cyc else e.taa_render_samples
    def put(n): setattr(s.cycles, 'samples', n) if cyc else setattr(e, 'taa_render_samples', n)
    def shot(n):
        put(n); r.filepath = f; r.image_settings.file_format = 'PNG'; r.resolution_percentage = scale; r.use_motion_blur = False; bpy.ops.render.render(write_still=True); i = D.images.load(f, check_existing=False); a = np.empty(len(i.pixels), np.float32); i.pixels.foreach_get(a); a = a.reshape(i.size[1], i.size[0], -1); D.images.remove(i); return a
    first = n = get(); L = []; a = shot(n)
    while True:
        b = shot(2 * n); x = noise(a, b); L.append((n, round(x, 4)))
        if x <= limit or n >= most: break
        n = 2 * n; a = b
    put(n if change else first); r.filepath, r.resolution_percentage, r.image_settings.file_format, r.use_motion_blur = keep; return {'before': L[0], 'after': L[-1], 'samples': n, 'steps': L, 'clean': L[-1][1] <= limit}


def glitter(rays=(40, 22)):
    """Materials whose bumps are smaller than a pixel in this picture, with the share of the picture they fill."""
    s = bpy.context.scene; c = s.camera; dg = bpy.context.evaluated_depsgraph_get(); out = {}
    if not c or c.data.type != 'PERSP': return {}
    px = pixel()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import world; M = c.matrix_world; f = c.data.view_frame(scene=s); xs, ys = [v.x for v in f], [v.y for v in f]; z = f[0].z; size = {}; O = M.translation
    for i in range(rays[0]):
        for j in range(rays[1]):
            d = (M.to_3x3() @ Vector((min(xs) + (max(xs) - min(xs)) * (i + .5) / rays[0], min(ys) + (max(ys) - min(ys)) * (j + .5) / rays[1], z))).normalized(); p = O + d * c.data.clip_start
            for _ in range(8):
                ok, at, n, k, o, _m = s.ray_cast(dg, p, d)
                if not ok or not world.air(o) and not o.hide_render: break
                p = at + d * 1e-3
            if not ok or o.type != 'MESH' or not o.data.materials: continue
            e = o.evaluated_get(dg).data; m = o.material_slots[min(e.polygons[k].material_index, len(o.material_slots) - 1)].material if k < len(e.polygons) else None
            if not m or not m.node_tree or any(q.type in ('BUMP', 'NORMAL_MAP') and q.label.startswith('calm') for q in m.node_tree.nodes): continue
            if m not in size: b = next((q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), None); size[m] = finest(m, o) if b and (b.inputs['Roughness'].is_linked or b.inputs['Roughness'].default_value < .5) else None
            if size[m]: m['finest'] = min(size[m], m.get('finest', 9e9))
            if size[m] and size[m] < 1.5 * (at - O).length * px / max(.04, abs(n.dot(d))): out[m] = out.get(m, 0) + 1 / (rays[0] * rays[1])
    return out


# ---------- light and camera chosen from the subject ----------
def bounds(objs):
    p = [q for o in objs for q in shaped(o)]; lo, hi = Vector(map(min, zip(*p))), Vector(map(max, zip(*p))); return (lo + hi) / 2, (hi - lo).length / 2


def three_point(objs, power=1.0, warm=True):
    """Key, fill and rim, sized and placed from the subject. Power grows with the square of the distance."""
    c, r = bounds(objs); out = []
    for name, d, k, size, col in (('key', (-1.4, -1.6, 1.5), 1, 1.2, (1, .93, .84) if warm else (1, 1, 1)), ('fill', (1.8, -1.3, .5), .22, 2.4, (.85, .92, 1)), ('rim', (.9, 1.8, 1.5), .9, .8, (1, 1, 1))):
        l = D.lights.new(name, 'AREA'); l.shape = 'DISK'; l.size = r * size; l.color = col; v = Vector(d) * r * 2; l.energy = 26 * power * k * v.length_squared; o = link(D.objects.new(name, l)); o.location = c + v; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); out.append(o)
    return out


def camera(objs, angle=25, height=12, lens=50, fill=.7, thirds=0, name='camera'):
    """Stands where the subject fills `fill` of the picture. thirds: -1 puts it on the left third, 1 on the right, 0 in the middle."""
    s = bpy.context.scene; c, r = bounds(objs); d = D.cameras.new(name); d.lens = lens; o = link(D.objects.new(name, d)); s.camera = o; a, h = math.radians(angle), math.radians(height)
    v = Vector((math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h))); o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); pts = [q for x in objs for q in shaped(x)]; near, far = r * .5, r * 200
    d.shift_x = 0; w, hh = s.render.resolution_x, s.render.resolution_y; d.clip_end = max(1000, far * 2)
    for _ in range(40):
        dist = (near * far) ** .5; o.location = c + v * dist; bpy.context.view_layer.update(); q = [world_to_camera_view(s, o, p) for p in pts]; big = max(max(abs(p.x - .5) for p in q), max(abs(p.y - .5) for p in q)) * 2 if all(p.z > 0 for p in q) else 9
        near, far = (dist, far) if big > fill else (near, dist)
    d.shift_x = -thirds / 6 * min(1, w / hh) if w < hh else -thirds / 6; d.dof.use_dof = True; d.dof.focus_distance = (o.location - c).length; d.dof.aperture_fstop = 4; bpy.context.view_layer.update(); return o


def dolly_zoom(cam, target, f0, f1, lens0, lens1):
    """The subject keeps its size while the background grows or shrinks."""
    way = (cam.location - target).normalized(); d0 = (cam.location - target).length
    for f in range(f0, f1 + 1):
        k = (f - f0) / (f1 - f0); k = k * k * (3 - 2 * k); lens = lens0 + (lens1 - lens0) * k; cam.data.lens = lens; cam.location = target + way * d0 * lens / lens0; cam.data.dof.focus_distance = d0 * lens / lens0
        cam.data.keyframe_insert('lens', frame=f); cam.keyframe_insert('location', frame=f); cam.data.keyframe_insert('dof.focus_distance', frame=f)


def on_path(o, points, f0, f1, look=None):
    """Tracking shot or orbit: o travels along a smooth curve and looks at an object."""
    c = D.curves.new('path', 'CURVE'); c.dimensions = '3D'; c.use_path = True; sp = c.splines.new('NURBS'); sp.points.add(len(points) - 1); sp.use_endpoint_u = True; sp.order_u = 4
    for p, q in zip(sp.points, points): p.co = (*q, 1)
    path = link(D.objects.new('path', c)); o.location = (0, 0, 0); k = o.constraints.new('FOLLOW_PATH'); k.target = path; k.use_fixed_location = True
    for f, v in ((f0, 0.0), (f1, 1.0)): k.offset_factor = v; k.keyframe_insert('offset_factor', frame=f)
    if look: t = o.constraints.new('TRACK_TO'); t.target = look; t.track_axis, t.up_axis = 'TRACK_NEGATIVE_Z', 'UP_Y'
    return path


def shake(cam, amount=.006, speed=1.0, seed=1):
    """Hand held camera: the picture drifts a little by slow noise. It moves the lens shift, so Track To and paths still work."""
    d, r = cam.data, random.Random(seed)
    for k in ('shift_x', 'shift_y'): d.keyframe_insert(k, frame=1)
    for f in curves_of(d):
        if f.data_path.startswith('shift'): n = f.modifiers.new('NOISE'); n.strength = amount * 2; n.scale = 14 / speed; n.phase = r.random() * 100


# ---------- geometry nodes ----------
def scatter(ground, thing, per_m2=20, seed=1, small=.6, big=1.3, upright=True):
    """Copies on a surface. They are instances, so thousands cost little memory."""
    g = D.node_groups.new('scatter', 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links
    a, z, p, i, ob, j = (N.new(x) for x in ('NodeGroupInput', 'NodeGroupOutput', 'GeometryNodeDistributePointsOnFaces', 'GeometryNodeInstanceOnPoints', 'GeometryNodeObjectInfo', 'GeometryNodeJoinGeometry')); p.distribute_method = 'POISSON'
    p.inputs['Density Max'].default_value = per_m2; p.inputs['Distance Min'].default_value = .5 / math.sqrt(per_m2); p.inputs['Seed'].default_value = seed; ob.inputs['Object'].default_value = thing; ob.inputs['As Instance'].default_value = True
    s, r = N.new('FunctionNodeRandomValue'), N.new('FunctionNodeRandomValue'); s.data_type = 'FLOAT'; r.data_type = 'FLOAT_VECTOR'
    fl = [x for x in s.inputs if x.type == 'VALUE']; fl[0].default_value, fl[1].default_value = small, big; ve = [x for x in r.inputs if x.type == 'VECTOR']; ve[0].default_value = (0, 0, 0); ve[1].default_value = (0, 0, math.tau) if upright else (math.tau,) * 3
    for n, q in ((s, 7), (r, 13)): n.inputs['Seed'].default_value = seed + q
    L.new(a.outputs[0], p.inputs['Mesh']); L.new(p.outputs['Points'], i.inputs['Points']); L.new(ob.outputs['Geometry'], i.inputs['Instance']); L.new(next(x for x in r.outputs if x.type == 'VECTOR'), i.inputs['Rotation']); L.new(next(x for x in s.outputs if x.type == 'VALUE'), i.inputs['Scale']); L.new(a.outputs[0], j.inputs[0]); L.new(i.outputs[0], j.inputs[0]); L.new(j.outputs[0], z.inputs[0])
    m = ground.modifiers.new('scatter', 'NODES'); m.node_group = g; thing.hide_render = True; thing.hide_set(True); return m


def copies(o):
    return sum(1 for i in bpy.context.evaluated_depsgraph_get().object_instances if i.is_instance and i.parent and i.parent.original == o)


# ---------- bones ----------
def limb(points, target, pole=None, name='limb'):
    """A chain of bones through the points, whose tip follows `target`. Bend the chain a little, or IK cannot tell the direction."""
    a = D.armatures.new(name); o = link(D.objects.new(name, a)); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); last = None
    for n, (p, q) in enumerate(zip(points, points[1:])):
        b = a.edit_bones.new(f'{name}.{n}'); b.head, b.tail, b.parent, b.use_connect = p, q, last, bool(last); last = b
    tip = last.name; bpy.ops.object.mode_set(mode='POSE'); k = o.pose.bones[tip].constraints.new('IK'); k.target = target; k.chain_count = len(points) - 1; k.pole_target = pole; bpy.ops.object.mode_set(mode='OBJECT'); return o


def tip(rig):
    return rig.matrix_world @ rig.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones[-1].tail


# ---------- physics. Always walk through the frames once in order, or save the cache ----------
def rigid(o, still=False, mass=1.0, bounce=.1, friction=.6, form='CONVEX_HULL'):
    s = bpy.context.scene
    if not s.rigidbody_world: bpy.ops.rigidbody.world_add()
    s.rigidbody_world.substeps_per_frame = 20; s.rigidbody_world.solver_iterations = 20; s.rigidbody_world.point_cache.frame_end = s.frame_end
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(type='PASSIVE' if still else 'ACTIVE'); b = o.rigid_body; b.mass, b.restitution, b.friction, b.collision_shape = mass, bounce, friction, form; b.use_margin = True; b.collision_margin = .001; return b


def cloth(o, on=(), pin=None, stiff=15, weight=.3, quality=8):
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality, s.mass = quality, weight; s.tension_stiffness = s.compression_stiffness = stiff; s.bending_stiffness = .5; m.point_cache.frame_end = bpy.context.scene.frame_end; m.collision_settings.distance_min = .01
    if pin: s.vertex_group_mass = pin
    for c in on: k = c.modifiers.new('hit', 'COLLISION'); c.collision.thickness_outer = .01
    return m


def run(to=None):
    s = bpy.context.scene
    for f in range(s.frame_start, (to or s.frame_end) + 1): s.frame_set(f)


def fluid(kind, source, box, folder, detail=32, frames=24):
    """kind: LIQUID, SMOKE, FIRE. box is the domain: a cube around everything. Saves its cache in `folder` and must be baked."""
    d = box.modifiers.new('fluid', 'FLUID'); d.fluid_type = 'DOMAIN'; s = d.domain_settings; s.domain_type = 'LIQUID' if kind == 'LIQUID' else 'GAS'; s.resolution_max = detail; s.cache_directory = folder; s.cache_type = 'ALL'; s.cache_frame_start, s.cache_frame_end = 1, frames
    if kind == 'LIQUID': s.use_mesh = True
    f = source.modifiers.new('fluid', 'FLUID'); f.fluid_type = 'FLOW'; w = f.flow_settings; w.flow_type = kind; w.flow_behavior = 'GEOMETRY' if kind == 'LIQUID' else 'INFLOW'
    bpy.ops.object.select_all(action='DESELECT'); box.select_set(True); bpy.context.view_layer.objects.active = box; bpy.ops.fluid.bake_all(); return s


# ---------- picture layers ----------
def comp():
    """An empty compositor. Returns nodes, links, the render layers node and a function that sets the final picture."""
    s = bpy.context.scene; g = D.node_groups.new('comp', 'CompositorNodeTree'); g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); s.compositing_node_group = g; s.render.use_compositing = True
    r, z = g.nodes.new('CompositorNodeRLayers'), g.nodes.new('NodeGroupOutput'); r.scene = s; return g.nodes, g.links, r, lambda out: g.links.new(out, z.inputs[0])


def object_mask(names):
    """Cryptomatte: a clean mask for objects by name, also through blur and hair. Render samples must be more than a few."""
    v = bpy.context.view_layer; v.use_pass_cryptomatte_object = True; N, L, r, end = comp(); c = N.new('CompositorNodeCryptomatteV2'); c.source = 'RENDER'; c.scene = bpy.context.scene; c.layer_name = v.name + '.CryptoObject'; c.matte_id = ','.join(names); return N, L, r, c, end


# ---------- film that follows a sound ----------
def loudness(wav, fps, frames, low=20, high=250):
    """One number from 0 to 1 per frame for a part of the sound. 20 to 250 Hz is the bass."""
    import numpy as np, wave
    w = wave.open(wav); sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels(); a = np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1, ch).mean(1) / 32768; out = []
    for f in range(frames): x = a[int(f / fps * sr):int(f / fps * sr) + 2048]; x = np.pad(x, (0, 2048 - len(x))); q = np.abs(np.fft.rfft(x * np.hanning(2048))); k = np.fft.rfftfreq(2048, 1 / sr); out.append(q[(k >= low) & (k < high)].sum())
    m = max(max(out), 1e-9); y, last = [], 0
    for v in out: last = max(v / m, last * .82); y.append(float(last))
    return y


# ---------- camera tracking ----------
def solve(clip, frames, auto=True):
    """Blender looks for the best two pictures to start from. Now and then it finds none: then try fixed pairs and keep the best."""
    st, ob, rec = clip.tracking.settings, clip.tracking.objects[0], clip.tracking.reconstruction; st.use_keyframe_selection = auto
    if auto:
        try:
            bpy.ops.clip.solve_camera()
            if rec.is_valid and rec.average_error < 2: return rec.average_error
        except RuntimeError: pass
    st.use_keyframe_selection = False; best = None
    def pair(q):
        ob.keyframe_a, ob.keyframe_b = q
        try: bpy.ops.clip.solve_camera(); return rec.average_error if rec.is_valid else 99
        except RuntimeError: return 99
    P = [(max(1, round(frames * a)), max(2, round(frames * b))) for a, b in ((.03, 1), (.03, .6), (.2, .8), (.4, 1), (.03, .35))]; e, best = min((pair(q), q) for q in P)
    if e >= 99: raise RuntimeError('no camera found: the clip needs a camera that moves sideways and enough still points')
    return pair(best)
def track(clip_file, frames, focal=None, sensor=36, auto=True):
    """Finds the camera of a filmed clip. Returns the error in pixels: under 0.5 is good, over 1 needs other points."""
    s = bpy.context.scene; clip = D.movieclips.load(clip_file); w = bpy.context.window; area = w.screen.areas[0]; old = area.type; area.type = 'CLIP_EDITOR'; area.spaces.active.clip = clip; area.spaces.active.mode = 'TRACKING'; region = next(r for r in area.regions if r.type == 'WINDOW')
    cam = clip.tracking.camera; cam.sensor_width = sensor
    if focal: cam.focal_length = focal
    with bpy.context.temp_override(window=w, area=area, region=region):
        s.frame_set(1); bpy.ops.clip.detect_features(placement='FRAME', margin=12, threshold=.05, min_distance=24); st = clip.tracking.settings; bpy.ops.clip.select_all(action='SELECT')
        for t in clip.tracking.tracks: t.motion_model = 'Loc'; t.correlation_min = .8
        bpy.ops.clip.track_markers(backwards=False, sequence=True)
        bpy.ops.clip.clean_tracks(frames=max(8, frames // 3), error=0, action='DELETE_TRACK')      # short ones only disturb
        st.refine_intrinsics_focal_length = not focal; solve(clip, frames, auto)
        for limit in (3, 1.5, .8):                                    # throw away the worst points and solve again
            K = clip.tracking.tracks; stay = sum(t.has_bundle and t.average_error <= limit for t in K)
            if stay < max(12, .5 * len(K)): break                     # a poor solution must not delete the good points
            bpy.ops.clip.clean_tracks(frames=8, error=limit, action='DELETE_TRACK'); solve(clip, frames, auto)
        good = clip.tracking.reconstruction; err = good.average_error if good.is_valid else 99
    area.type = old; return clip, err


# ================= tests =================
T = {}
def test(f): T[f.__name__[2:]] = f; return f
@test
def t_texel():                                                                 # a plane of 2 m with a 64 pixel picture: four pixels are 12.5 cm, whatever the number of faces
    bpy.ops.mesh.primitive_grid_add(size=2, x_subdivisions=40, y_subdivisions=40); o = bpy.context.object; m = D.materials.new('texel'); m.use_nodes = True; t = m.node_tree; i = t.nodes.new('ShaderNodeTexImage'); i.image = D.images.new('texel', 64, 64); n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(i.outputs[0], n.inputs['Color'])
    t.links.new(n.outputs[0], next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Normal']); o.data.materials.append(m); x = texel(o, n); assert x and abs(x - .125) < .002, x; assert abs(finest(m, o) - .125) < .002, finest(m, o); return f'{x * 100:.1f} cm for four pixels'
TMP = os.path.join(tempfile.gettempdir(), 'blender-blocks'); os.makedirs(TMP, exist_ok=True)


@test
def t_scatter():
    empty_scene(); g = shape('plane', size=4); s = shape('ico_sphere', size=.1, name='stone'); scatter(g, s, 20, seed=3); a = copies(g); assert 60 < a < 400, a; D.node_groups['scatter'].nodes['Distribute Points on Faces'].inputs['Seed'].default_value = 4; return f'{a} copies on 16 m2, another seed gives {copies(g)}'


@test
def t_ik():
    s = empty_scene(); t = link(D.objects.new('hand', None)); t.location = (0, 0, 2); t.keyframe_insert('location', frame=1); t.location = (1, -.2, 1); t.keyframe_insert('location', frame=24); r = limb([(0, 0, 0), (0, -.1, 1), (0, 0, 2)], t); s.frame_set(24); bpy.context.view_layer.update(); e = (tip(r) - t.matrix_world.translation).length; assert e < .01, e; return f'the tip is {e * 1000:.2f} mm from its target'


@test
def t_rigid():
    s = empty_scene(frames=60); g = shape('cube', (0, 0, -.5), 1); g.scale = (10, 10, 1); bpy.ops.object.transform_apply(location=False, scale=True); rigid(g, True, form='BOX'); b = [shape('cube', (random.Random(i).uniform(-.15, .15), 0, .6 + i * 1.15), 1, name=f'box{i}') for i in range(4)]
    for o in b: rigid(o)
    run(); z = [o.matrix_world.translation.z for o in b]; before = z[:]; s.frame_set(59); m = max(abs(o.matrix_world.translation.z - q) for o, q in zip(b, before)); assert all(q > .45 for q in z) and m < .01, (z, m); return f'4 boxes stand at {", ".join(f"{q:.2f}" for q in z)} m, last movement {m * 1000:.1f} mm'


@test
def t_cloth():
    s = empty_scene(frames=40); b = shape('uv_sphere', (0, 0, 1), 1.2); c = shape('grid', (0, 0, 1.9), 3, x_subdivisions=36, y_subdivisions=36); cloth(c, [b]); run(); p = shaped(c); inside = sum((q - Vector((0, 0, 1))).length < .59 for q in p); low = min(q.z for q in p); assert low < 1.2 and inside == 0, (low, inside); return f'edge hangs down to {low:.2f} m, points inside the ball: {inside}'


@test
def t_liquid():
    empty_scene(frames=16); box = shape('cube', (0, 0, 1), 2, name='box'); f = shape('cube', (0, 0, 1.4), .8); s = fluid('LIQUID', f, box, os.path.join(TMP, 'liquid'), 32, 16); f.hide_render = True; bpy.context.scene.frame_set(16); p = shaped(box); assert len(p) > 200, len(p); return f'surface of {len(p)} points, lowest {min(q.z for q in p):.2f} m, top {max(q.z for q in p):.2f} m'


@test
def t_fire():
    empty_scene(frames=12); box = shape('cube', (0, 0, 1), 2, name='box'); f = shape('uv_sphere', (0, 0, .4), .5); fluid('FIRE', f, box, os.path.join(TMP, 'fire'), 32, 12); bpy.context.scene.frame_set(12); d = box.evaluated_get(bpy.context.evaluated_depsgraph_get()).modifiers['fluid'].domain_settings; n = max(d.flame_grid); assert n > 0, n; return f'flame up to {n:.2f}'


@test
def t_camera():
    s = empty_scene(size=(180, 320)); o = shape('cube', (3, 2, 1), 1.4); out = []
    for size in ((180, 320), (320, 180), (200, 200)):
        s.render.resolution_x, s.render.resolution_y = size; c = camera([o], fill=.7); q = [world_to_camera_view(s, c, p) for p in shaped(o)]; big = max(max(abs(p.x - .5), abs(p.y - .5)) for p in q) * 2; assert abs(big - .7) < .02, big; out.append(f'{big:.2f}')
    s.render.resolution_x, s.render.resolution_y = 320, 180; c = camera([o], fill=.4, thirds=1); x = world_to_camera_view(s, c, bounds([o])[0]).x; assert abs(x - .667) < .03, x; return f'fills {", ".join(out)} in tall, wide and square. Right third at {x:.2f}'


@test
def t_dolly():
    s = empty_scene(); o = shape('cube', (0, 0, 0), 1); c = camera([o], angle=0, height=0, lens=30, fill=.4); dolly_zoom(c, Vector((0, 0, 0)), 1, 24, 30, 80); r = []
    for f in (1, 12, 24): s.frame_set(f); a, b = (world_to_camera_view(s, c, Vector((x, 0, 0))).x for x in (-.5, .5)); r.append(b - a)
    assert max(r) - min(r) < .003, r; return f'width of the subject stays at {r[0]:.3f}, {r[1]:.3f}, {r[2]:.3f} of the picture'


@test
def t_path():
    s = empty_scene(); o = shape('cube', (0, 0, 0), 1); c = camera([o]); on_path(c, [(6 * math.sin(a), -6 * math.cos(a), 2) for a in (-1, -.4, .3, 1)], 1, 48, o); shake(c); w = []
    for f in (1, 24, 48): s.frame_set(f); q = world_to_camera_view(s, c, Vector((0, 0, 0))); w.append(max(abs(q.x - .5), abs(q.y - .5)))
    assert .001 < max(w) < .03, w; return f'subject never more than {max(w) * 100:.1f}% from the middle, with hand shake'


@test
def t_light():
    s = empty_scene(); o = shape('uv_sphere', (0, 0, 0), 1, pbr('clay', (.6, .6, .6), .8)); camera([o], angle=0); three_point([o]); a = picture(os.path.join(TMP, 'light.png')); h, w = a.shape[:2]; l, r = a[h // 2, int(w * .40), :3].mean(), a[h // 2, int(w * .60), :3].mean(); assert .25 < l < .97 and l > r, (l, r); return f'key side {l:.2f}, shadow side {r:.2f} of full brightness'


@test
def t_bounce():
    s = empty_scene(size=(160, 90)); shape('plane', (0, 0, 0), 6, pbr('white', (.8, .8, .8), 1)); shape('cube', (-1.6, 0, 1), 2, pbr('red', (.8, .03, .02), 1)); l = link(D.objects.new('sun', D.lights.new('sun', 'SUN'))); l.rotation_euler = (0, .9, 0); l.data.energy = 3; c = link(D.objects.new('c', D.cameras.new('c'))); c.location = (1, -5, 4); c.rotation_euler = (Vector((-.2, 0, 0)) - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c; s.render.engine = 'CYCLES'; s.cycles.samples = 48; out = {}
    p = world_to_camera_view(s, c, Vector((-.42, 0, 0))) if bpy.context.view_layer.update() is None else None
    for n in (0, 4): s.cycles.max_bounces = n; a = picture(os.path.join(TMP, f'bounce{n}.png')); y, x = int((1 - p.y) * 90), int(p.x * 160); q = a[y - 2:y + 3, x - 1:x + 4, :3].mean((0, 1)); out[n] = q[0] / max(q[2], 1e-3)
    assert out[4] > out[0] * 1.05, out; return f'red to blue on the white floor beside the red block: {out[0]:.2f} without and {out[4]:.2f} with bounced light'


@test
def t_noise():
    s = empty_scene(frames=4, size=(480, 270)); s.render.engine = 'BLENDER_EEVEE'; g = shape('plane', (0, 0, 0), 12); g.data.materials.append(pbr('wall', (.6, .6, .6), .9)); b = shape('cube', (0, 0, .5), 1); b.data.materials.append(g.data.materials[0]); l = link(D.objects.new('lamp', D.lights.new('lamp', 'AREA'))); l.location = (2, -1, 3); l.rotation_euler = (-Vector(l.location)).to_track_quat('-Z', 'Y').to_euler(); l.data.size = 2; l.data.energy = 200; camera([b]); s.eevee.taa_render_samples = 2; q = quiet_noise(scale=100); assert q['before'][1] > .02 and q['clean'] and q['samples'] > 2, q; return f"dots in {q['before'][1]:.0%} of the picture with 2 samples, {q['after'][1]:.1%} with {q['samples']}"


@test
def t_wheel():
    s = empty_scene(frames=12); s.render.engine = 'BLENDER_EEVEE'; w = shape('cylinder', (0, 0, .35), .7); w.rotation_mode = 'XYZ'
    for f in range(1, 13): w.rotation_euler = (math.pi / 2, 1.76 * f, 0); w.keyframe_insert('rotation_euler', frame=f)
    s.render.use_motion_blur = True; s.eevee.motion_blur_steps = 1; q = smooth_spin(range(1, 13)); assert 95 < q['degrees'] < 106 and 8 <= q['steps'] <= 32, q; return f"{q['degrees']} degrees in one picture get {q['steps']} steps"


@test
def t_calm():
    s = empty_scene(size=(480, 270)); s.render.engine = 'BLENDER_EEVEE'; g = shape('plane', (0, 0, 0), 60); m = pbr('wet', (.05, .05, .055), .06); t = m.node_tree; p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); n, b, c = (t.nodes.new(x) for x in ('ShaderNodeTexNoise', 'ShaderNodeBump', 'ShaderNodeNewGeometry')); n.inputs['Scale'].default_value = 60; b.inputs['Distance'].default_value = .02; t.links.new(c.outputs['Position'], n.inputs['Vector']); t.links.new(n.outputs[0], b.inputs['Height']); t.links.new(b.outputs[0], p.inputs['Normal']); g.data.materials.append(m)
    k = link(D.objects.new('camera', D.cameras.new('c'))); s.camera = k; k.location = (0, -14, 1.2); k.rotation_euler = (math.radians(84), 0, 0); [setattr(l := link(D.objects.new('lamp', D.lights.new('lamp', 'POINT'))), 'location', (x, 4, 3)) or setattr(l.data, 'energy', 900) for x in (-4, 0, 4)]; D.objects['road'].name if 'road' in D.objects else None; bpy.context.view_layer.update()
    before = glitter(); assert before.get(m, 0) > .1, before; assert calm(m); after = glitter(); assert not after, after; return f"bumps smaller than a pixel in {before[m]:.0%} of the picture, then none"


@test
def t_mask():
    s = empty_scene(); a = shape('uv_sphere', (-.8, 0, 0), 1, pbr('a', (.5, .5, .5)), 'ball'); b = shape('cube', (.8, 0, 0), 1, pbr('b', (.5, .5, .5)), 'box'); camera([a, b], angle=0); three_point([a, b]); s.eevee.taa_render_samples = 16; N, L, r, c, end = object_mask(['ball']); end(c.outputs['Matte']); p = picture(os.path.join(TMP, 'mask.png')); h, w = p.shape[:2]; l, q = p[:, :w // 2, 0].mean(), p[:, w // 2:, 0].mean(); assert l > .08 and q < .005, (l, q); return f'mask covers {l:.0%} of the left half and {q:.1%} of the right half'


@test
def t_passes():
    s = empty_scene(); o = shape('uv_sphere', (0, 0, 0), 1, pbr('p', (.7, .2, .1), .3)); camera([o]); three_point([o]); s.render.engine = 'CYCLES'; s.cycles.samples = 16; v = bpy.context.view_layer; flags = [f'use_pass_{k}_{x}' for k in ('diffuse', 'glossy') for x in ('direct', 'indirect', 'color')]
    for f in flags + ['use_pass_environment']: setattr(v, f, True)
    s.view_settings.view_transform = 'Standard'; whole = picture(os.path.join(TMP, 'whole.png')); N, L, r, end = comp(); parts = []
    def mix(op, x, y): n = N.new('ShaderNodeMix'); n.data_type, n.blend_type, n.clamp_result = 'RGBA', op, False; f = [i for i in n.inputs if i.type == 'VALUE'][0]; f.default_value = 1; q = [i for i in n.inputs if i.type == 'RGBA']; L.new(x, q[0]); L.new(y, q[1]); return next(i for i in n.outputs if i.type == 'RGBA')
    for k in ('Diffuse', 'Glossy'): parts.append(mix('MULTIPLY', mix('ADD', r.outputs[f'{k} Direct'], r.outputs[f'{k} Indirect']), r.outputs[f'{k} Color']))
    end(mix('ADD', mix('ADD', *parts), r.outputs['Environment'])); again = picture(os.path.join(TMP, 'again.png')); e = abs(whole[..., :3] - again[..., :3]).mean(); assert e < .02, e; return f'light parts put together again differ by {e:.4f} from the finished picture'


@test
def t_sound():
    import numpy as np, wave; f = os.path.join(TMP, 'beat.wav'); sr = 48000; t = np.arange(sr * 2) / sr; y = sum(np.where((t >= b) & (t < b + .15), np.sin(2 * np.pi * 60 * t), 0) for b in (0, .5, 1, 1.5)); w = wave.open(f, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 30000).astype(np.int16).tobytes()); w.close()
    v = loudness(f, 24, 48); up = [i for i in range(1, 48) if v[i] > v[i - 1] + .1 and v[i] > .5]; assert all(any(abs(i - k) <= 1 for i in up) for k in (12, 24, 36)), up; return f'beats at 0.5, 1 and 1.5 s found on frames {up}'


@test
def t_tracking():
    s = empty_scene(frames=30, size=(640, 360)); r = random.Random(5); mats = [pbr(f'm{i}', c, 1) for i, c in enumerate([(.9, .9, .9), (.02, .02, .02), (.8, .1, .1), (.1, .3, .8)])]; shape('plane', (0, 6, 0), 40, pbr('floor', (.35, .35, .35), 1))
    for i in range(130): q = shape('cube', (r.uniform(-4, 4), r.uniform(-1, 9), r.uniform(0, 2.6)), r.uniform(.12, .3), mats[i % 4]); q.rotation_euler = [r.random() * 3 for _ in range(3)]
    s.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); s.eevee.taa_render_samples = 8; c = link(D.objects.new('c', D.cameras.new('c'))); s.camera = c; c.data.lens = 35; folder = os.path.join(TMP, 'clip'); os.makedirs(folder, exist_ok=True)
    for f, x in ((1, -1.4), (30, 1.4)): c.location = (x, -6, 1.6 + x * .1); c.rotation_euler = (math.radians(86), 0, x * .06); c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
    s.render.image_settings.file_format = 'PNG'; s.render.filepath = os.path.join(folder, 'f_'); bpy.ops.render.render(animation=True); clip, e = track(os.path.join(folder, 'f_0001.png'), 30, 35); n = len(clip.tracking.tracks); assert e < .6, (e, n); clip2, e2 = track(os.path.join(folder, 'f_0001.png'), 30, 35, auto=False); assert e2 < .6, f'fixed pairs: {e2}'; return f'{n} points followed over 30 frames, error {e:.2f} pixels, {e2:.2f} with fixed start pictures'


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; want = argv[argv.index('--test') + 1] if '--test' in argv else 'all'; bad = 0
    for n in (T if want == 'all' else want.split(',')):
        t = time.time()
        try: r = 'ok    ' + T[n]()
        except Exception as e: bad += 1; r = f'FAILED {type(e).__name__}: {e} (line {e.__traceback__.tb_next.tb_lineno if e.__traceback__.tb_next else "?"})'
        print(f'TEST {n:9s} {r}  [{time.time() - t:.1f} s]', flush=True)
    print(f'TEST done, {bad} failed'); sys.exit(1 if bad else 0)
