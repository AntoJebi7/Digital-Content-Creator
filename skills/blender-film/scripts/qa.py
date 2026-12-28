"""Technical director and tester for a Blender scene: finds faults, names the cause, repairs what is safe, looks again.

    blender film.blend -b -P qa.py -- --subject Cup [--ground Ground,Road] [--moving Car] [--frames 1-120] [--json qa.json]
    blender film.blend -b -P qa.py -- --subject Cup --fix film-fixed.blend        the original is never written
    blender -b --factory-startup -P qa.py -- --test mesh                          mesh, material, rig, physics, place, camera, time, project

More: --only mesh,camera   --cuts 49,97   --loop   --also 1080x1080,1920x1080   --stairs Stairs   --walk "0,0>12,4"   --door "3,1"
REPAIR must be put right, NOTE is worth a look. The numbers are those of references/qa.md. Exit code 1 when a REPAIR is left.
Pictures, films and logs are checked by qa_frames.py. No render happens here."""
import bpy, bmesh, argparse, collections, hashlib, json, math, os, re, runpy, subprocess, sys, tempfile, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import blocks, character as ch, hands, model, motion, world

L = []


def found(n, where, what, cause, fix, level='REPAIR', frame=None, do=None):
    L.append({'n': n, 'where': where, 'what': what, 'cause': cause, 'fix': fix, 'level': level, 'frame': frame, 'do': do})


def scene(): return bpy.context.scene
def seen(kinds=('MESH',)): return [o for o in scene().objects if o.type in kinds and not o.hide_render]
def size_of(o): return max(max(o.dimensions), 1e-6)


def shape(o):
    """Finished form in the world: points and faces."""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); M = np.array(e.matrix_world)
    v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; f = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return v, f


def tree(v, f): return BVHTree.FromPolygons(v.tolist(), f)


def depth(pts, t):
    """How deep the deepest of these points lies inside a closed form."""
    worst = 0.0
    for p in pts:
        p = Vector(p); at, n, i, d = t.find_nearest(p)
        if at is None or d <= worst or (p - at).dot(n) >= 0: continue
        if all(crossings(t, p, x) % 2 for x in (Vector((.3, .2, .93)), Vector((-.5, .8, -.33)))): worst = d
    return worst


def crossings(t, p, way):
    n = 0; p = p.copy(); way = way.normalized()
    while n < 200:
        h = t.ray_cast(p, way)
        if h[0] is None: return n
        n += 1; p = h[0] + way * 1e-5
    return n


def some(v, most=1500): return v[::max(1, len(v) // most)]


def cuts_self(v, f):
    """Faces of one form that cross although they share no point."""
    key = {}; same = [key.setdefault(tuple(np.round(p, 6)), i) for i, p in enumerate(v)]; F = [{same[i] for i in q} for q in f]
    return [(a, b) for a, b in tree(v, f).overlap(tree(v, f)) if a < b and not F[a] & F[b]]


CLEAN = set()


def print_of(o):
    """Short fingerprint of a form: points, faces, pictures, modifiers."""
    m = o.data; v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); f = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', f)
    return hash((v.tobytes(), f.tobytes(), len(m.polygons), len(m.uv_layers), m.users == 1, tuple(round(x, 4) for x in o.dimensions), tuple((q.type, q.show_render) for q in o.modifiers)))


# ---------- 1 to 15: form ----------
def q_mesh(A):
    def form(o):
        me = o.data; bm = bmesh.new(); bm.from_mesh(me); n = o.name; keys = bool(me.shape_keys); one = me.users == 1 and not keys; size = size_of(o)
        if not len(bm.verts): bm.free(); return

        def mend(work, me=me):
            b = bmesh.new(); b.from_mesh(me); work(b); b.to_mesh(me); b.free(); me.update()
        wild = [e for e in bm.edges if len(e.link_faces) > 2]
        if wild: found(1, n, f'{len(wild)} edges with three or more faces', 'faces inside the body, often after joining parts', 'delete the inner faces', 'NOTE')
        area = [f.calc_area() for f in bm.faces]; dead = sum(a < 1e-12 for a in area); short = sum(e.calc_length() < 1e-7 * size for e in bm.edges)
        thin = lambda b: bmesh.ops.dissolve_degenerate(b, dist=1e-7 * size, edges=b.edges)
        if short: found(2, n, f'{short} edges without length', 'points on top of each other', 'dissolve them', do=one and (lambda m=mend, t=thin: m(t)))
        if dead: found(3, n, f'{dead} faces without area', 'collapsed or folded flat', 'dissolve them', do=one and (lambda m=mend, t=thin: m(t)))
        co = [tuple(round(x / size, 6) for x in v.co) for v in bm.verts]; twice = len(co) - len(set(co))
        if twice and not me.uv_layers and not me.has_custom_normals: found(4, n, f'{twice} points lie on others', 'parts were joined but not welded', 'weld by distance', do=one and (lambda m=mend, s=size: m(lambda b: bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6 * s))))
        c = collections.Counter(frozenset(co[v.index] for v in f.verts) for f in bm.faces); double = sum(k - 1 for k in c.values() if k > 1)

        def single(b, size=size):
            s, gone = set(), []
            for f in b.faces:
                k = frozenset(tuple(round(x / size, 6) for x in v.co) for v in f.verts); gone.append(f) if k in s else s.add(k)
            bmesh.ops.delete(b, geom=gone, context='FACES')
        if double: found(5, n, f'{double} faces exist twice', 'copied and never moved. It flickers', 'delete one of each pair', do=one and (lambda m=mend, s=single: m(s)))
        W = model.inside_out(bm) if len(bm.faces) < 300000 else []

        def turn(b):
            for part, mixed in model.inside_out(b): b.faces.ensure_lookup_table(); (bmesh.ops.recalc_face_normals if mixed else bmesh.ops.reverse_faces)(b, faces=[b.faces[i] for i in part])
        if W: found(6, n, f'{len(W)} parts look inward', 'mirrored or made in the wrong order', 'turn them outward', do=one and (lambda m=mend: m(turn)))
        loose = sum(not v.link_faces for v in bm.verts)
        if loose and len(bm.faces): found(10, n, f'{loose} loose points', 'left over from modelling', 'delete them', 'NOTE', do=one and (lambda m=mend: m(lambda b: bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'))))
        # a small part far from the rest
        todo, parts = set(bm.verts), []
        while todo and len(parts) < 400:
            st = [todo.pop()]; p = []
            while st:
                v = st.pop(); p.append(v)
                for e in v.link_edges:
                    w = e.other_vert(v)
                    if w in todo: todo.remove(w); st.append(w)
            if len(p) > 2: parts.append(np.array([v.co[:] for v in p]))
        if 1 < len(parts) < 400:
            big = max(parts, key=len); lo, hi = big.min(0), big.max(0); span = (hi - lo).max()
            far = sum(np.maximum(np.maximum(lo - p.max(0), p.min(0) - hi), 0).max() > .5 * span for p in parts if len(p) < .2 * len(big))
            if far: found(11, n, f'{far} small parts lie far away from the body', 'forgotten pieces', 'delete them or make them their own object', 'NOTE')
        bm.free()
        if 3 < len(me.polygons) < 60000:
            v, f = shape(o); q = cuts_self(v, f) if len(f) < 60000 else []
            if q: found(7, n, f'{len(q)} pairs of faces cross inside one object', 'parts pushed through each other or a bad bend', 'fine for hidden joins. Otherwise join by Boolean or move', 'NOTE')
    known = set()                                                                 # 400 trees from three forms are three forms to check
    for o in seen():
        k = (o.data.name, bool(o.modifiers) and o.name)
        if k not in known:
            known.add(k); sign = (k, print_of(o)); i = len(L)
            if sign not in CLEAN: form(o); len(L) == i and CLEAN.add(sign)       # unchanged since it was found clean: nothing new to see
        n = o.name; m = o.matrix_world; z = m.to_scale()
        if any(x != x or abs(x) > 1e6 for r in m for x in r): found(14, n, 'has no valid place', 'a broken driver or physics', 'reset the transform')
        elif min(map(abs, z)) < 1e-5: found(14, n, 'has size 0 in one direction', 'scale 0', 'set the scale')
        elif m.determinant() < 0: found(14, n, 'mirrored by a negative scale', 'scaled by -1', 'apply the scale and turn the faces', do=plain(o) and (lambda o=o: apply_scale(o)))
        elif max(z) / min(z) > 1.02: found(15, n, 'scale ' + ' x '.join(f'{x:.2f}' for x in z), 'stretched as an object', 'apply the scale. Needed for physics, bevels and pictures on it', 'REPAIR' if o.rigid_body else 'NOTE', do=plain(o) and (lambda o=o: apply_scale(o)))
    M = [o for o in seen() if len(o.data.polygons) < 60000][:150]; B = {o: world.foot(o) for o in M}; kept = {}

    def solid(o):                                                                 # each form is built once, not once for every neighbour
        if o not in kept: v, f = shape(o); kept[o] = (some(v, 300), tree(v, f))
        return kept[o]
    for i, a in enumerate(M):
        for b in M[i + 1:]:
            if any(B[a][0][k] > B[b][1][k] + .002 or B[b][0][k] > B[a][1][k] + .002 for k in range(3)): continue
            if hit := world.same_plane(a, b):
                found(9, f'{a.name}, {b.name}', 'share a surface and will flicker', 'both lie in exactly the same place', 'move one by 2 mm or delete the hidden one' + (', needed only when the camera looks from below' if hit == 'below' else ''), 'NOTE' if hit == 'below' else 'REPAIR')
            elif not family(a, b) and not (a.rigid_body and b.rigid_body) and max(depth(solid(a)[0], solid(b)[1]), depth(solid(b)[0], solid(a)[1])) > .02 * min(size_of(a), size_of(b)): found(8, f'{a.name}, {b.name}', 'stand inside each other', 'placed without looking at the size', 'move one, unless it is meant, such as a post in the ground', 'NOTE')


def family(a, b):
    top = lambda o: top(o.parent) if o.parent else o
    return top(a) is top(b)


def plain(o): return o.data.users == 1 and not o.children and not o.animation_data and not o.modifiers and not o.constraints and not o.parent and not o.data.shape_keys


def apply_scale(o):
    l, r, s = o.matrix_world.decompose(); o.data.transform(Matrix.Diagonal((*s, 1))); neg = s.x * s.y * s.z < 0
    if neg: o.data.flip_normals()
    o.matrix_world = Matrix.LocRotScale(l, r, (1, 1, 1)); o.data.update()


# ---------- 16 to 29: materials ----------
DATA = ('Roughness', 'Metallic', 'Normal', 'Alpha', 'Specular IOR Level', 'Height', 'Strength', 'Transmission Weight')


def goes_to(node, seen_=None):
    """Names of the shader inputs that a picture ends in."""
    out = set(); seen_ = seen_ or set()
    for s in node.outputs:
        for l in s.links:
            if (l.to_node, l.to_socket.name) in seen_: continue
            seen_.add((l.to_node, l.to_socket.name)); t = l.to_node
            if t.type == 'NORMAL_MAP': out.add('NormalMap')
            elif t.type == 'BUMP': out.add('Height')
            elif t.type.startswith('BSDF') or t.type == 'EMISSION': out.add(l.to_socket.name)
            elif t.type == 'DISPLACEMENT': out.add('Height')
            else: out |= goes_to(t, seen_)
    return out


def q_material(A):
    for f in {A.span[0], A.span[len(A.span) // 2], A.span[-1]}:
        scene().frame_set(f)
        for m, x in blocks.glitter().items():
            if x > .02 and not any(r['n'] == 94 and r['where'] == m.name for r in L): found(94, m.name, f'bumps smaller than a pixel on a shiny surface, {x:.0%} of the picture: white dots', 'fine noise seen from far or from a low angle', 'blocks.calm(material)', do=lambda m=m: blocks.calm(m))
    mats = {s.material for o in seen(('MESH', 'CURVE', 'FONT')) for s in o.material_slots if s.material}; E = scene().render.engine
    for i in bpy.data.images:
        if i.source in ('FILE', 'SEQUENCE', 'MOVIE') and not i.packed_file and i.filepath and i.users and not os.path.exists(bpy.path.abspath(i.filepath)): found(16, i.name, f'picture is missing: {os.path.basename(i.filepath)}', 'moved, renamed or never delivered', 'model.repair with places=[folder] looks for it by name')
    for o in seen():
        k = len(o.material_slots); idx = {p.material_index for p in o.data.polygons} if len(o.data.polygons) < 200000 else set()
        if k and any(not s.material for i, s in enumerate(o.material_slots) if i in idx): found(17, o.name, 'an empty material slot is used', 'the material was deleted', 'choose a material for the slot')
        if k and idx and max(idx) >= k: found(17, o.name, f'faces ask for material {max(idx) + 1} of {k}', 'slots were removed', 'give the faces a slot that exists', do=lambda o=o, k=k: [setattr(p, 'material_index', k - 1) for p in o.data.polygons if p.material_index >= k])
        if not k: found(17, o.name, 'has no material', 'forgotten', 'give it one', 'NOTE')
        uv_check(o)
    for m in mats:
        N = m.node_tree.nodes if m.node_tree else []; outs = [n for n in N if n.type == 'OUTPUT_MATERIAL']
        if N and not any(n.inputs['Surface'].links or n.inputs['Volume'].links for n in outs): found(18, m.name, 'nothing is joined to the output', 'a wire is missing', 'join the shader to the output', do=(lambda m=m, n=[x for x in N if x.type.startswith('BSDF')], o=outs: m.node_tree.links.new(n[0].outputs[0], o[0].inputs['Surface'])) if outs and sum(x.type.startswith('BSDF') for x in N) == 1 else None)
        for n in N:
            if n.bl_idname == 'NodeUndefined': found(18, m.name, f'unknown node {n.name}', 'made with an add-on or another version', 'install it or bake the material')
            if n.type == 'GROUP' and not n.node_tree: found(18, m.name, f'empty node group {n.name}', 'the group was not brought along', 'append the group again')
            if n.type == 'SCRIPT' and E != 'CYCLES': found(25, m.name, 'a script node works only in Cycles', 'other render engine', 'use Cycles or rebuild it with nodes')
            if n.type != 'TEX_IMAGE' or not n.image: continue
            to = goes_to(n); space = n.image.colorspace_settings.name; data = to & set(DATA) or 'NormalMap' in to; fix = lambda i, c: lambda: setattr(i.colorspace_settings, 'name', c)
            if data and not to & {'Base Color', 'Emission Color', 'Color'} and space == 'sRGB': found(24, m.name, f'{n.image.name} holds values but is read as colour', 'colour space sRGB', 'set it to Non-Color', do=fix(n.image, 'Non-Color'))
            if 'Base Color' in to and space == 'Non-Color': found(24, m.name, f'{n.image.name} is a colour picture but is read as values', 'colour space Non-Color', 'set it to sRGB', do=fix(n.image, 'sRGB'))
            if 'Normal' in to and 'NormalMap' not in to:
                def wire(m=m, n=n):
                    t = m.node_tree; k = t.nodes.new('ShaderNodeNormalMap')
                    for l in list(n.outputs['Color'].links):
                        if l.to_socket.name == 'Normal': s = l.to_socket; t.links.remove(l); t.links.new(n.outputs['Color'], k.inputs['Color']); t.links.new(k.outputs['Normal'], s)
                found(23, m.name, f'{n.image.name} goes straight into Normal', 'the Normal Map node is missing', 'put that node between', do=wire)
            if 'NormalMap' in to and n.image.has_data and n.image.size[0]:
                px = np.empty(len(n.image.pixels), np.float32); n.image.pixels.foreach_get(px); c = px.reshape(-1, n.image.channels)[:, :3].mean(0)
                if c[2] < .6 or abs(c[0] - .5) > .2 or abs(c[1] - .5) > .2: found(23, m.name, f'{n.image.name} does not look like a normal map', 'wrong file or a height picture', 'use the normal map, or a Bump node for height')
        out = next((n for n in outs if n.is_active_output), None)
        if out and (out.target == 'CYCLES' and E != 'CYCLES' or out.target == 'EEVEE' and E == 'CYCLES'): found(25, m.name, f'its output is only for {out.target.title()}', 'made for another render engine', 'set the output to All', do=lambda n=out: setattr(n, 'target', 'ALL'))
        b = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
        if b and E != 'CYCLES' and getattr(m, 'surface_render_method', '') == 'BLENDED' and (b.inputs['Alpha'].links or b.inputs['Alpha'].default_value < 1): found(26, m.name, 'see-through layers may be drawn in the wrong order', 'Blended mode sorts by object only', 'use Dithered', 'NOTE', do=lambda m=m: setattr(m, 'surface_render_method', 'DITHERED'))
    G = collections.defaultdict(list)
    for m in mats: G[re.sub(r'\.\d{3}$', '', m.name)].append(m)
    look = lambda m: tuple(tuple(round(x, 2) for x in b.inputs[k].default_value) if k == 'Base Color' else round(b.inputs[k].default_value, 2) for b in [next((n for n in (m.node_tree.nodes if m.node_tree else []) if n.type == 'BSDF_PRINCIPLED'), None)] if b for k in ('Base Color', 'Roughness', 'Metallic'))
    for k, v in G.items():
        if len({look(m) for m in v}) > 1: found(29, ', '.join(m.name for m in v), 'the same name but different looks', 'copies were changed one by one', 'decide for one and use it everywhere', 'NOTE')
    D = {}
    for o in seen():
        s = [n.image.size[0] for m in o.material_slots if m.material and m.material.node_tree for n in m.material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.size[0]]
        if s and o.data.uv_layers.active and o.data.polygons:
            u, a = uv_area(o)
            if a.sum() > 0 and u.sum() > 0: D[o.name] = max(s) * math.sqrt(u.sum() / a.sum())
    if len(D) > 1:
        mid = np.median(list(D.values()))
        for k, x in D.items():
            if x < mid / 8: found(22, k, f'{x:.0f} picture points for a metre, others have about {mid:.0f}', 'small picture on a large thing', 'larger picture or repeat it', 'NOTE')


def uv_area(o):
    me = o.data; me.calc_loop_triangles(); T = np.array([t.loops[:] for t in me.loop_triangles]); V = np.array([t.vertices[:] for t in me.loop_triangles]); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); P = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices])
    q = uv[T]; p = P[V]; a, b = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; return np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2, np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2


def flat_uv(o):
    a = np.empty(len(o.data.uv_layers.active.data) * 2, np.float32); o.data.uv_layers.active.data.foreach_get('uv', a); return np.isfinite(a).all() and np.abs(a).max() > 1e-4


def uv_check(o):
    use = any(n.type == 'TEX_IMAGE' for s in o.material_slots if s.material and s.material.node_tree for n in s.material.node_tree.nodes)
    if not use or not o.data.polygons or len(o.data.polygons) > 200000: return
    if not o.data.uv_layers.active: found(19, o.name, 'has a picture but no UV map', 'never unfolded', 'unfold it', do=lambda o=o: model.unfold(o)); return
    u, a = uv_area(o)
    if u.sum() < 1e-9 and flat_uv(o): return                                    # each face takes one colour from a palette picture: right as it is
    if u.sum() < 1e-9: found(19, o.name, 'its UV map is empty', 'never unfolded', 'unfold it', do=lambda o=o: model.unfold(o)); return
    ok = a > 1e-10; r = u[ok] / a[ok]; mid = np.median(r); bad = a[ok][(r > mid * 5) | (r < mid / 5)].sum() / a[ok].sum()
    if bad > .1: found(20, o.name, f'the picture is stretched on {bad:.0%} of the surface', 'uneven UV map', 'unfold again. Anything painted for the old map must be made anew', 'NOTE')


# ---------- 30 to 45: figures ----------
FIGURE = r'(?<![a-z])(zombie|human|person|people|man|woman|girl|boy|child|figure|character|walker|pedestrian|soldier|monster|undead)s?(?![a-z])'


def under(rig, f):
    """What the figure stands over, when nobody named the ground."""
    scene().frame_set(f); own = set(ch.meshes(rig)); p = rig.matrix_world @ rig.pose.bones[ch.skeleton(rig)['hips']].matrix.to_translation(); dg = bpy.context.evaluated_depsgraph_get()
    for _ in range(40):
        ok, at, n, k, o, m = scene().ray_cast(dg, p, Vector((0, 0, -1)))
        if not ok: return []
        if o.original not in own and not world.air(o): return [o.original]
        p = at - Vector((0, 0, 1e-3))


def figures(A):
    """People made as one fixed body: they can only slide or stand."""
    F = A.span; sec = len(F) / scene().render.fps
    for o in seen():
        if not re.search(FIGURE, o.name, re.I) or re.search(r'statue|mannequin|doll|toy|sign|poster', o.name, re.I) or o.find_armature() or (o.parent and o.parent.type == 'ARMATURE') or any(m.type in ('MESH_SEQUENCE_CACHE', 'NODES') for m in o.modifiers) or o.data.shape_keys: continue
        if not .5 < o.dimensions.z < 4 or sec < 1: continue
        P = []
        for f in (F[0], F[len(F) // 2], F[-1]): scene().frame_set(f); P.append(o.matrix_world.translation.copy())
        d = (P[1] - P[0]).length + (P[2] - P[1]).length
        found(40 if d > .3 else 110, o.name, f'glides {d:.1f} m as one fixed body' if d > .3 else 'stands like a statue, it has no bones', 'a figure without a skeleton cannot move', 'character.rig_human, then character.walk or character.alive. For a real statue put statue in its name')


def q_rig(A):
    F = A.span; figures(A)
    for rig in [o for o in scene().objects if o.type == 'ARMATURE' and not o.hide_render]:
        B = rig.data.bones; seg = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in B if b.use_deform}
        for o in ch.meshes(rig):
            H = max(o.dimensions); none = over = wrong = 0; lost = set(); G = {g.index: g.name for g in o.vertex_groups}; far = {}

            def gap(p, n):
                a, b = seg[n]; d = b - a; t = max(0, min(1, (p - a).dot(d) / max(d.length_squared, 1e-12))); return (a + d * t - p).length
            rest_ = rig.data.pose_position; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
            for i, v in enumerate(o.data.vertices):
                w = [(G[g.group], g.weight) for g in v.groups if g.group in G and g.weight > 0]; lost |= {n for n, _ in w if n not in B}; w = [(n, x) for n, x in w if n in seg]
                if sum(x for _, x in w) < .01: none += 1; continue
                over += abs(sum(x for _, x in w) - 1) > .05
                if len(o.data.vertices) < 60000:
                    p = o.matrix_world @ v.co; n = max(w, key=lambda q: q[1])[0]; d = gap(p, n)
                    if d > .3 * H and min(gap(p, k) for k in seg) < .4 * d: wrong += 1
            rig.data.pose_position = rest_; bpy.context.view_layer.update()
            if none: found(30, o.name, f'{none} points follow no bone', 'no weight', 'character.fix_weights', do=lambda o=o: ch.fix_weights(o))
            if over: found(30, o.name, f'{over} points have weights that do not add up to one', 'not normalised', 'character.fix_weights', 'NOTE', do=lambda o=o: ch.fix_weights(o))
            if wrong: found(31, o.name, f'{wrong} points hang on a bone far away', 'painted on the wrong bone', 'copy the weights again: character.copy_weights')
            lost = {n for n in lost if not any(m.type != 'ARMATURE' and getattr(m, 'vertex_group', '') == n for m in o.modifiers)}
            if lost: found(36, o.name, f"weights for bones that do not exist: {', '.join(sorted(lost)[:4])}", 'another skeleton or other names', 'rename the groups or map the names')
        Q = collections.defaultdict(list); Z = {}
        for f in F:
            scene().frame_set(f)
            for p in rig.pose.bones:
                Q[p.name].append(p.matrix_basis.to_quaternion()); z = p.matrix.to_scale()
                if max(abs(x - 1) for x in z) > .03: Z.setdefault(p.name, f)
        if Z: found(33, rig.name, f"{len(Z)} bones change their size, first {next(iter(Z))}", 'scale keys, often from an import', 'delete the scale keys unless it is meant', 'NOTE', next(iter(Z.values())))
        for n, q in Q.items():
            a = np.degrees([x.rotation_difference(y).angle for x, y in zip(q, q[1:])]); a = np.minimum(a, 360 - a)
            for i in jumps(a, 25):
                if F[i + 1] not in A.cut: found(44, f'{rig.name}, {n}', f'turns {a[i]:.0f} degrees in one picture', 'two movements joined without a blend, or a very quick action such as a blink', 'character.join with a blend', 'REPAIR' if a[i] > 72 else 'NOTE', F[i + 1]); break
        if not ch.meshes(rig): continue
        try: q = ch.life(rig, F[0], F[-1]); G_ = A.ground or under(rig, F[0])
        except (AssertionError, IndexError, KeyError): q, G_ = {'problems': []}, A.ground
        dead = re.search('zombie|undead', rig.name + ' '.join(o.name for o in ch.meshes(rig)), re.I) is not None
        for t in q['problems']:
            if 'glides' in t: found(40, rig.name, t, 'only the place is animated and not the legs', 'character.walk on this ground', do=(lambda rig=rig, g=G_: ch.walk_instead(rig, g, F[0], F[-1])) if G_ and ch.skeleton(rig)['kind'] == 'human' else None)
            else: found(110, rig.name, t, 'nobody gave it a movement', 'character.alive, or a real action', do=lambda rig=rig, z=dead: ch.alive(rig, F[0], F[-1], seed=len(rig.name), zombie=z))
        if ch.skeleton(rig)['kind'] == 'human':
            try:
                for t in motion.person(rig, F)['problems']: stiff = 'stiff' in t; found(45, rig.name, t, 'no kinetic chain: hips, back and shoulders do not take part' if stiff else 'the movement ignores weight and balance', 'motion.follow' if stiff else 'softer start and stop, a step, or a real recording', do=(lambda rig=rig: motion.follow(rig, F[0], F[-1])) if stiff else None)
                own = set(ch.meshes(rig)); ps = [world.foot(o) for o in own]; close = []
                for f in F[::max(1, len(F) // 10)]:
                    scene().frame_set(f); ps = [world.foot(o) for o in own]; close += [o for o in seen() if o not in own and o not in close and o.parent != rig and o not in (G_ or []) and not world.air(o) and any(all(a[i] - .1 < d[i] and c[i] < b[i] + .1 for i in range(3)) for c, d in [world.foot(o)] for a, b in ps)]
                for t in hands.clash(rig, F[::max(1, len(F) // 60)], close)['problems']: found(43 if ' goes into ' in t and 'own body' not in t else 37, rig.name, t, 'the hand does not know the surface', 'hands.reach, hands.steer, hands.eat or hands.keep_out', do=lambda rig=rig, c=close: hands.keep_out(rig, c, F[0], F[-1]))
            except (AssertionError, IndexError, KeyError, ValueError) as e: found(36, rig.name, f'movement not checked: {e}', 'unusual build', 'look at it picture by picture', 'NOTE')
        if not G_: found(42, rig.name, 'has no ground below it, so its feet cannot be checked', 'the ground is missing or the figure stands beside it', 'say --ground Name or put a ground below it')
        if G_:
            try: r = ch.check(rig, G_, F[0], F[-1], max(1, len(F) // 120))
            except (AssertionError, IndexError) as e: found(36, rig.name, f'the skeleton was not understood: {e}', 'unusual build', 'check feet by eye', 'NOTE'); continue
            for t in r['problems']:
                n = next(k for w, k in (('sinks', 41), ('slides', 40), ('stands on', 42), ('no foot', 42), ('hangs', 42), ('floats', 42), ('knee', 35), ('hips', 45), ('skin', 32)) if w in t); found(n, rig.name, t, 'the movement does not know this ground' if n != 32 else 'weights or a bad pose', 'character.walk on this ground' if n != 32 else 'character.fix_weights')
            things = [o for o in seen() if o not in G_ and o not in ch.meshes(rig) and size_of(o) > .05 and not world.air(o)]
            for f in F:                                                          # every picture: a car crosses a body in two or three
                scene().frame_set(f); p = [world.foot(o) for o in ch.meshes(rig)]; near = [o for o in things if any(all(a[i] < d[i] and c[i] < b[i] for i in range(3)) for c, d in [world.foot(o)] for a, b in p)]
                h = ch.touches(rig, near, f) if near else {}; big = [o for o, n in h.items() if n > 12 and size_of(bpy.data.objects[o]) > .6 and bpy.data.objects[o].find_armature() is None]
                if h: found(37, rig.name, f"goes through {', '.join(big or list(h)[:3])}", 'nothing tells the body that the thing is solid', 'character.hit when it is struck. Otherwise move the way or the thing', 'REPAIR' if big else 'NOTE', f)
                if big: break


def jumps(d, floor):
    """Steps that stand out from their neighbours."""
    d = np.asarray(d, float); out = []
    for i, x in enumerate(d):
        near = np.r_[d[max(0, i - 6):i], d[i + 1:i + 7]]
        if x > floor and len(near) and x > 4 * np.median(near) + 1e-9 and x > 1.8 * np.max(np.sort(near)[:-1] if len(near) > 1 else near): out.append(i)
    return out


def grip(rig, bone, thing, first, last):
    """Hand and object, 43: distance of the hand to the surface and how much the object slips in it. Metres."""
    d = []; own = []
    for f in range(first, last + 1): scene().frame_set(f); W = rig.matrix_world @ rig.pose.bones[bone].matrix; p = rig.matrix_world @ rig.pose.bones[bone].tail; d.append(tree(*shape(thing)).find_nearest(p)[3]); own.append((W.inverted() @ thing.matrix_world).translation)
    slip = max((a - own[0]).length for a in own); return {'gap_m': round(max(d), 3), 'slip_m': round(slip, 3), 'problems': [t for t, y in ((f'the hand is {max(d):.2f} m away', max(d) > .06), (f'the object slips {slip:.2f} m in the hand', slip > .03)) if y]}


def lips(o, key, wav, first, last):
    """Mouth and voice, 39: how many pictures the mouth is late (+) or early (-)."""
    fps = scene().render.fps; a = []
    for f in range(first, last + 1): scene().frame_set(f); a.append(o.data.shape_keys.key_blocks[key].value)
    b = np.array(blocks.loudness(wav, fps, last - first + 1), float).ravel()[:len(a)]; a = np.array(a)[:len(b)]; a = (a - a.mean()) / (a.std() + 1e-9); b = (b - b.mean()) / (b.std() + 1e-9); r = {k: float(np.mean(a[max(0, k):len(a) + min(0, k)] * b[max(0, -k):len(b) - max(0, k)])) for k in range(-12, 13)}
    k = max(r, key=r.get); return {'late_frames': k, 'fit': round(r[k], 2), 'problems': ['the mouth does not follow the voice'] * (r[k] < .35) or [f'the mouth is {abs(k)} pictures too {"late" if k > 0 else "early"}'] * (abs(k) > 2)}


# ---------- 46 to 60: physics ----------
def q_physics(A):
    S = scene(); R = [o for o in S.objects if o.rigid_body]; C = [o for o in S.objects if any(m.type == 'CLOTH' for m in o.modifiers)]; K = [o for o in S.objects if any(m.type == 'COLLISION' for m in o.modifiers)]; P = [(o, i) for o in S.objects for i in range(len(o.particle_systems))]
    if not (R or C or P or any(m.type == 'FLUID' for o in S.objects for m in o.modifiers)): hair(A); return
    if abs(S.gravity.length - 9.81) > .5 and S.use_gravity: found(59, 'scene', f'gravity is {S.gravity.length:.2f}', 'changed', '9.81, unless it is meant', 'NOTE', do=lambda: setattr(S, 'gravity', (0, 0, -9.81)))
    if abs(S.unit_settings.scale_length - 1) > 1e-3: found(59, 'scene', f'one unit is {S.unit_settings.scale_length} m', 'unit scale', 'set it to 1 and give things their real size', 'NOTE')
    for o in R:
        if o.rigid_body.type == 'ACTIVE' and not .02 < size_of(o) < 60: found(59, o.name, f'measures {size_of(o):.3g} m', 'physics looks wrong at this size', 'real size in metres', 'NOTE')
    for o in S.objects:
        for m in o.modifiers:
            c = getattr(m, 'point_cache', None)
            if c: cache(o.name, c)
            if m.type == 'FLUID' and m.fluid_type == 'DOMAIN':
                d = bpy.path.abspath(m.domain_settings.cache_directory); empty = [f for r, _, fs in os.walk(d) for f in fs if os.path.getsize(os.path.join(r, f)) == 0] if os.path.isdir(d) else None
                if empty is None: found(57, o.name, 'its folder with the simulation is missing', 'moved or not baked', 'bake again')
                elif empty: found(57, o.name, f'{len(empty)} empty files in the simulation', 'the bake was stopped or the disk was full', 'free the data and bake again')
        for q in o.particle_systems: cache(o.name, q.point_cache)
    if S.rigidbody_world: cache('rigid bodies', S.rigidbody_world.point_cache)
    was = {}; T = {}; told = set(); say = lambda k, *a, **b: None if k in told else (told.add(k), found(*a, **b)); vol = collections.defaultdict(list)
    for f in range(S.frame_start, A.span[-1] + 1):
        S.frame_set(f); now = {o: o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy() for o in R}; look = f % max(1, len(A.span) // 24) == 0 or f == A.span[-1]
        for o in R:
            p = now[o].translation
            if any(x != x or abs(x) > 1e5 for x in p): say((49, o), 49, o.name, 'flies away or has no place', 'overlapping start, very different weights or a wrong size', 'more steps, no overlap at the start', frame=f); continue
            if o.rigid_body.type != 'ACTIVE' or o not in was: continue
            v = p - was[o].translation
            if v.length * S.render.fps > 120: say((49, o), 49, o.name, f'moves with {v.length * S.render.fps:.0f} m/s', 'pushed out of something', 'no overlap at the start', frame=f)
            if v.length > 1e-4:
                for q in R:
                    if q is o or q.rigid_body.type != 'PASSIVE': continue
                    if q not in T or q.animation_data: T[q] = tree(*shape(q))
                    if T[q].ray_cast(was[o].translation, v.normalized(), v.length)[0]: say((47, o), 47, o.name, f'passes through {q.name}', 'too fast for the steps or the wall is too thin', 'more steps for each picture, thicker wall', frame=f, do=lambda w=S.rigidbody_world: setattr(w, 'substeps_per_frame', max(40, w.substeps_per_frame)))
        if look:
            B = {o: shape(o) for o in R}
            for i, a in enumerate(R):
                for b in R[i + 1:]:
                    if a.rigid_body.type == b.rigid_body.type == 'PASSIVE' or (now[a].translation - now[b].translation).length > (size_of(a) + size_of(b)) * .9: continue
                    d = max(depth(some(B[a][0], 200), tree(*B[b])), depth(some(B[b][0], 200), tree(*B[a])))
                    if d > .05 * min(size_of(a), size_of(b)) + a.rigid_body.collision_margin: say((60, a, b), 60 if f > S.frame_start else 46, f'{a.name}, {b.name}', f'{d:.3f} m inside each other', 'start overlaps, or the collision form is not the visible form', 'move apart at the start, form Convex Hull or Mesh', frame=f)
            for o in C:
                v, fc = shape(o)
                for q in K:
                    if q is not o:
                        d = depth(some(v), tree(*shape(q)))
                        if d > .004: say((50, o, q), 50, f'{o.name}, {q.name}', f'cloth is {d:.3f} m inside', 'few steps or little distance', 'quality 10 or more, distance 5 mm or more, finer cloth', frame=f)
                n = len(cuts_self(v, fc)) if len(fc) < 40000 else 0
                if n > 4: say((51, o), 51, o.name, f'{n} places where the cloth crosses itself', 'self collision is off or too weak', 'turn self collision on, distance 3 mm or more', 'NOTE', f, do=lambda o=o: setattr(next(m for m in o.modifiers if m.type == 'CLOTH').collision_settings, 'use_self_collision', True))
            for o, i in P:
                pts = [q.location for q in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).particle_systems[i].particles if q.alive_state == 'ALIVE']
                for q in K:
                    if q is not o and pts:
                        t = tree(*shape(q)); n = sum(depth([p], t) > .01 for p in pts[:400])
                        if n: say((55, o, q), 55, f'{o.name}, {q.name}', f'{n} particles are inside', 'born inside or too fast', 'start them outside, more steps', 'NOTE', f)
            for o in S.objects:
                if any(m.type == 'FLUID' and m.fluid_type == 'DOMAIN' and m.domain_settings.domain_type == 'LIQUID' for m in o.modifiers):
                    v, fc = shape(o)
                    if len(fc) > 6: b = bmesh.new(); [b.verts.new(p) for p in v]; b.verts.ensure_lookup_table(); [b.faces.new([b.verts[i] for i in q]) for q in fc]; vol[o].append((f, abs(b.calc_volume()))); b.free()
        was = now
    for o, v in vol.items():
        t = leak(v)
        if t: found(53, o.name, t, 'thin walls or low detail', 'walls at least two cells thick, more detail', 'NOTE')
    hair(A)


def leak(v):
    """Volumes over time. Pictures where more than a quarter of the liquid is gone."""
    top = 0
    for f, x in v:
        top = max(top, x)
        if x < .75 * top: return f'only {x / top:.0%} of the liquid is left at frame {f}'


def cache(name, c):
    if c.is_outdated and (c.is_baked or getattr(c, 'use_disk_cache', False) and bpy.data.filepath): found(58, name, 'the saved simulation is old', 'something was changed after the bake', 'bake again')
    if c.is_baked and c.frame_end < scene().frame_end: found(58, name, f'baked only to frame {c.frame_end}', 'the film became longer', 'bake to the end')


def hair(A):
    for o in seen(('CURVES',)):
        s = o.data.surface
        if not s: continue
        p = np.empty(len(o.data.points) * 3); o.data.points.foreach_get('position', p); M = np.array(o.matrix_world); p = p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; t = tree(*shape(s)); n = sum(depth([q], t) > .002 for q in some(p, 3000))
        if n > .02 * min(len(p), 3000): found(52, o.name, f'{n} of {min(len(p), 3000)} points lie inside {s.name}', 'combed or fallen into the skin', 'comb it outward or add collision', 'NOTE')


# ---------- 61 to 75: place ----------
WAY = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def walk_to(ground, things, a, b, wide=.6, high=1.8, step=.25, cell=.25):
    """Can somebody get from a to b on foot? Pass wide=2, high=1.6, cell=.5 for a car. Gives the way or the nearest place reached."""
    import heapq
    g = ch.Ground(ground); T = [(world.foot(o), tree(*shape(o))) for o in things]; P = {}; hold = {}

    def z(c):
        if c not in hold: hold[c] = g.z(c[0] * cell, c[1] * cell, None)
        return hold[c]

    def free(c):
        if c not in P:
            h = z(c); P[c] = h is not None
            if h is not None:
                x, y = c[0] * cell, c[1] * cell; lo, hi = (x - wide / 2, y - wide / 2, h + step), (x + wide / 2, y + wide / 2, h + high); v = [(p, q, r) for p in (lo[0], hi[0]) for q in (lo[1], hi[1]) for r in (lo[2], hi[2])]; box = None
                for (l, u), t in T:
                    if any(l[k] > hi[k] or u[k] < lo[k] for k in range(3)): continue
                    box = box or BVHTree.FromPolygons(v, [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]); m = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2))
                    if t.overlap(box) or crossings(t, m, Vector((.3, .2, .93))) % 2: P[c] = False; break
        return P[c]
    s, e = [(round(p[0] / cell), round(p[1] / cell)) for p in (a, b)]; far = lambda c: math.hypot(c[0] - e[0], c[1] - e[1]); heap = [(far(s), 0, s)]; came = {s: None}; cost = {s: 0}; best = s
    if not free(s): return {'ok': False, 'why': 'the start itself is blocked', 'at': a}
    while heap and len(came) < 60000:
        _, c0, c = heapq.heappop(heap); best = min(best, c, key=far)
        if far(c) <= 1:
            way = []
            while c: way.append((c[0] * cell, c[1] * cell, z(c))); c = came[c]
            return {'ok': True, 'metres': round(cost[best] * cell, 1), 'way': way[::-1]}
        for d in WAY:
            n = (c[0] + d[0], c[1] + d[1]); k = c0 + math.hypot(*d)
            if k < cost.get(n, 1e9) and free(n) and abs(z(n) - z(c)) <= step: cost[n] = k; came[n] = c; heapq.heappush(heap, (k + far(n), k, n))
    return {'ok': False, 'why': f'no way further than {best[0] * cell:.1f}, {best[1] * cell:.1f}', 'at': (best[0] * cell, best[1] * cell)}


def bulk(o): return float(np.prod([max(x, 1e-4) for x in o.dimensions]))
def thin(o): return min(o.dimensions) < .15 * size_of(o)


def stairs(o):
    """Heights of all flat treads, from below to above."""
    v, f = shape(o); H = collections.Counter()
    for q in f:
        p = v[list(q)]; n = np.cross(p[1] - p[0], p[2] - p[0]); a = np.linalg.norm(n)
        if a > 1e-9 and n[2] / a > .99: H[round(p[:, 2].mean(), 3)] += a / 2
    big = max(H.values()); h = sorted(k for k, a in H.items() if a > .3 * big); base = v[:, 2].min(); h = [x for x in h if x > base + .02]; r = np.diff([base] + h); bad = []
    if len(r) > 1 and r.max() - r.min() > .015: bad.append(f'steps from {r.min() * 100:.0f} to {r.max() * 100:.0f} cm high: people trip')
    if len(r) and not .1 <= np.median(r) <= .21: bad.append(f'steps are {np.median(r) * 100:.0f} cm high, usual is 15 to 19')
    return {'steps': len(r), 'problems': bad}


def q_place(A):
    if A.stairs:
        for o in A.stairs:
            for t in stairs(o)['problems']: found(68, o.name, t, 'built without a rule', '17 cm high and 29 cm deep')
    if not A.ground: found(61, 'scene', 'not checked: the ground is not known', 'no --ground', 'say --ground Name', 'NOTE'); return
    G = A.ground; S = scene(); things = [o for o in seen() if o not in G and not world.air(o) and not any(o == m or o in m.children_recursive for m in A.moving)]
    for t in world.check(G, A.moving, A.span[::max(1, len(A.span) // 20)]):
        n = next((k for w, k in (('floats', 61), ('off the ground', 61), ('deep in', 62), ('measures', 74), ('goes through', 65), ('beside the ground', 65), ('cuts into', 70), ('exactly on', 9), ('share a', 9), ('no road', 66)) if w in t), 73)
        o = bpy.data.objects.get(t.split(' floats')[0].split(' is ')[0]); do = (lambda o=o: world.settle([o], G)) if o and n in (61, 62) and o not in A.moving and not o.animation_data and not o.rigid_body else None
        a, b = (bpy.data.objects.get(x) for x in t.split(' cuts into ')) if n == 70 else (None, None); part = a and b and (min(size_of(a), size_of(b)) < .4 * max(size_of(a), size_of(b)) or thin(a) and thin(b) or min(bulk(a), bulk(b)) < .05 * max(bulk(a), bulk(b)))
        found(n, t.split(' cuts')[0].split(' is ')[0].split(' floats')[0], t, 'a small part set into a large one' if part else 'placed by number and not by contact', 'world.settle' if do else 'fine for a window in a wall. Otherwise move it' if part else 'move it', 'NOTE' if part else 'REPAIR', do=do)
    way = [o for o in G if re.search(r'road|street|drive|parking|yard|garage|bridge|track|asphalt|lane', o.name, re.I)]; wet = any(world.air(o) and 'rain' in o.name.lower() for o in S.objects)
    for m in A.moving:
        if world.find_wheels(m) or re.search(r'(?<![a-z])(car|truck|van|bus|taxi|jeep|suv)(?![a-z])', m.name, re.I):
            for t in motion.car(m, A.span, way, wet)['problems']: found(65, m.name, t, 'the way was drawn by hand' if 'road' not in t else 'nobody built the road first', 'world.road, then world.drive: it steers, rolls the wheels and brakes')
    for o in [o for o in seen() if re.search(motion.DROP, o.name, re.I) and size_of(o) < .4 and not o.rigid_body and not o.modifiers][:80]:
        for t in motion.hangs(o, A.span)['problems']: found(59, o.name, t, 'placed in the air by hand', 'motion.throw: true curves, long in flight, flat on the ground')
    for o in seen():
        if o.animation_data and o not in A.moving and not o.rigid_body and not o.parent and not re.search(r'leaf|feather|paper|snow|balloon|bubble', o.name, re.I):
            for t in motion.falls(o, A.span)['problems']: found(59, o.name, t, 'keys set by hand', 'blocks.rigid, or height = start - 4.9 * seconds squared. Slow motion on purpose is fine', 'NOTE')
    S.frame_set(A.span[0]); roads = [o for o in G if re.search('road|path|street', o.name, re.I)]; land = [o for o in G if o not in roads]
    if len(roads) > 1:
        V = {o: shape(o) for o in roads}; join = {o: {q for q in roads if q is not o and min(tree(*V[q]).find_nearest(Vector(p))[3] for p in some(V[o][0], 800)) < .3} for o in roads}
        for o in roads:
            for q in join[o]: join[q].add(o)                                      # a line painted on a long road is near it, though no corner of the road is near the line
        got = {roads[0]}; st = [roads[0]]
        while st:
            for q in join[st.pop()] - got: got.add(q); st.append(q)
        for o in set(roads) - got: found(63, o.name, 'does not touch any other road', 'a gap between the pieces', 'close the gap or lead it out of the picture')
    if roads and land:
        g = ch.Ground(land)
        for o in roads:
            p = some(shape(o)[0], 2000); over = [d for q in p if (h := g.z(q[0], q[1], None)) is not None and (d := h - q[2]) > .01]
            if len(over) > .01 * len(p): found(69, o.name, f'the ground comes through it, up to {max(over):.2f} m', 'the ground was not levelled', 'world.road levels it, or lift the road')
    for a, b in A.walk:
        r = walk_to(G, things, a, b); why = r.get('why')
        if not r['ok']: found(64, f'{a} to {b}', why, 'something stands in the way, or the ground is too steep', 'free 90 cm for people, 3 m for a car')
    for p in A.door:
        r = ch.Ground(G).z(*p, None); near = [o.name for o in things if r is not None and any(depth_box(o, (p[0], p[1], r), .45))]
        if r is None: found(66, f'door {p}', 'has no ground in front of it', 'the ground ends', 'lead a path to it')
        elif near: found(67, f'door {p}', f"is blocked by {', '.join(near[:3])}", 'a thing stands in front', 'keep 90 cm free')


def depth_box(o, p, r):
    l, h = world.foot(o); return [all(l[k] < p[k] + e and h[k] > p[k] + b for k, b, e in ((0, -r, r), (1, -r, r), (2, .22, 1.9)))]        # a step of up to 22 cm is walked over


# ---------- 76 to 103: camera and light ----------
def q_camera(A):
    S = scene(); V = S.view_settings; last = None; told = set()
    if not S.camera: found(78, 'scene', 'has no camera', 'forgotten', 'blocks.camera'); return
    for f in A.span[::max(1, len(A.span) // 150)] if len(A.span) > 150 else A.span:
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); c = S.camera; W = c.evaluated_get(dg).matrix_world; eye = W.translation.copy(); D = c.data

        def ray(a, d, far=1e6): h = S.ray_cast(dg, a, d, distance=far); return (h[1], h[4].name) if h[0] else None
        say = lambda k, *a, **b: None if k in told else (told.add(k), found(*a, **b))
        # inside a closed thing: more than half of the ways out leave through the back of a face
        back = []
        for d in ((1, .1, .2), (-1, .2, .1), (.1, 1, -.2), (.2, -1, .1), (.1, .2, 1), (.2, .1, -1)):
            h = S.ray_cast(dg, eye, Vector(d).normalized())
            if h[0]: back.append((h[2].dot(Vector(d)) > 0, h[4].name))
        n = collections.Counter(b for a, b in back if a)
        if n and n.most_common(1)[0][1] >= 6 and size_of(bpy.data.objects[n.most_common(1)[0][0]]) < 3: say(76, 76, c.name, f'is inside {n.most_common(1)[0][0]}', 'the way of the camera was not looked at', 'move it out', frame=f)
        if last and f not in A.cut and last[1] == c.name and (eye - last[0]).length > 1e-4:
            h = ray(last[0], (eye - last[0]).normalized(), (eye - last[0]).length)
            if h: say(84, 84, c.name, f'flies through {h[1]}', 'its way crosses it', 'bend the way', frame=f)
        last = eye, c.name; view = D.view_frame(scene=S); mid = (W.to_3x3() @ Vector((0, 0, -1))).normalized(); near = []; far = 0
        for i in range(9):
            for j in range(9):
                p = view[2].lerp(view[1], i / 8).lerp(view[3].lerp(view[0], i / 8), j / 8); d = (W @ p - eye).normalized() if D.type == 'PERSP' else mid; h = ray(eye, d)
                if h: k = (h[0] - eye).dot(mid); near += [h[1]] * (k < D.clip_start); far += k > D.clip_end
        if near: say(77, 77, c.name, f'cuts a hole into {near[0]}', f'near limit {D.clip_start:.2f} m', 'smaller near limit or more distance', frame=f, do=lambda D=D: setattr(D, 'clip_start', .01))
        if far: say('77b', 77, c.name, 'far things are missing', f'far limit {D.clip_end:.0f} m', 'larger far limit', frame=f, do=lambda D=D: setattr(D, 'clip_end', 10000))
    a, n, f = blocks.spin(A.span); k = a * S.render.motion_blur_shutter / (max(1, S.eevee.motion_blur_steps) if S.render.engine != 'CYCLES' else 9)
    if a > 15 and (not S.render.use_motion_blur or k > 8): found(82, n, f'turns {a:.0f} degrees in one picture and is torn' if S.render.use_motion_blur else f'turns {a:.0f} degrees in one picture without blur: it seems to stand or to run backwards', 'EEVEE smears in straight lines' if S.render.use_motion_blur else 'wagon wheel effect', 'blocks.smooth_spin', frame=f, do=lambda: blocks.smooth_spin(A.span))
    if S.render.use_motion_blur and S.render.motion_blur_shutter > 1: found(82, 'scene', f'blur over {S.render.motion_blur_shutter:.1f} pictures', 'shutter above 1', '0.5 looks like film', 'NOTE', do=lambda: setattr(S.render, 'motion_blur_shutter', .5))
    subj = [n for n in A.subject.split(',') if n]; old = S.render.resolution_x, S.render.resolution_y
    for q in [None] + [x for x in A.also.split(',') if x]:
        if q: S.render.resolution_x, S.render.resolution_y = map(int, q.split('x'))
        p = os.path.join(tempfile.mkdtemp(), 'r.json'); keep = sys.argv; c = [A.span[0]] + [x for x in A.cut if A.span[0] < x <= A.span[-1]] + [A.span[-1] + 1]; sys.argv = ['x', '--', '--subject', ','.join(subj), '--shots', ','.join(f'{a}-{b - 1}' for a, b in zip(c, c[1:])), '--json', p]; out = sys.stdout; sys.stdout = open(os.devnull, 'w')
        try: runpy.run_path(os.path.join(HERE, 'check_scene.py'))
        except SystemExit: pass
        finally: sys.stdout.close(); sys.stdout = out; sys.argv = keep
        r = json.load(open(p, encoding='utf8')); w = f' at {q}' if q else ''
        for lv, k in (('REPAIR', 'repair'), ('NOTE', 'note')):
            for t in r[k]:
                m = re.match(r'frame (\d+): (.+)', t); no = next((x for y, x in (('outside the picture', 78), ('edge', 78), ('hidden', 79), ('focus', 80), ('tiny', 85), ('valid place', 49), ('even numbers', 124), ('render region', 124)) if y in t), None)
                if no and (not q or no in (78, 79)): found(86 if q else no, subj[0] if m and subj else 'scene', (m[2] if m else t) + w, 'framed for another size' if q else 'placed without looking through the camera', 'blocks.camera for this size' if q else 'blocks.camera, focus object', lv, m and int(m[1]))
    for o in seen(('LIGHT',)):
        if not o.data.use_shadow: found(91, o.name, 'throws no shadow', 'turned off', 'turn it on, unless it is a fill light', 'NOTE')
    for o in seen():
        if not o.visible_shadow and not world.air(o) and not re.search(r'(?<![a-z])(bulb|lamp|glow|rain|snow|spark|flame|fire|light)', o.name, re.I) and not any(n.type == 'EMISSION' for m in o.data.materials if m and m.node_tree for n in m.node_tree.nodes): found(91, o.name, 'throws no shadow', 'turned off for this object', 'turn it on', 'NOTE', do=lambda o=o: setattr(o, 'visible_shadow', True))
    if V.view_transform == 'Raw': found(103, S.name, 'colours are shown raw', 'view transform Raw', 'AgX or Standard for the whole film')
    if len({(s.view_settings.view_transform, s.view_settings.look, s.display_settings.display_device) for s in bpy.data.scenes}) > 1: found(103, 'all scenes', 'scenes use different colour settings', 'made at different times', 'one setting for the whole film')
    a = S.animation_data and [c for c in blocks.curves_of(S) if 'exposure' in c.data_path]
    for c in a or []:
        v = np.array([c.evaluate(f) for f in A.span])
        if np.ptp(v) > .1: found(87, S.name, f'exposure changes by {np.ptp(v):.1f} stops', 'it has keys', 'fine for a planned change', 'NOTE')


# ---------- 104 to 118: time ----------
def q_time(A):
    S = scene(); F = A.span; O = [o for o in seen(('MESH', 'EMPTY', 'CAMERA', 'FONT', 'CURVE', 'ARMATURE')) if o.type != 'EMPTY' or o.children]; M = {o: [] for o in O}; vis = {o: [] for o in O}; still = {o for o in O}
    for f in F:
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for o in O: M[o].append(o.evaluated_get(dg).matrix_world.copy()); vis[o].append(not o.hide_render and min(map(abs, M[o][-1].to_scale())) > 1e-4)
    for o in O:
        P = np.array([m.translation[:] for m in M[o]]); q = [m.to_quaternion() for m in M[o]]; d = np.linalg.norm(np.diff(P, axis=0), axis=1); r = np.degrees([a.rotation_difference(b).angle for a, b in zip(q, q[1:])]); r = np.minimum(r, 360 - r); size = size_of(o) if o.type != 'CAMERA' else 1.0; hid = [i for i, (a, b) in enumerate(zip(vis[o], vis[o][1:])) if a != b]
        for i in jumps(d, .1 * size):
            f = F[i + 1]
            if i in hid: continue
            if f in A.cut:
                if S.render.use_motion_blur and o.type != 'CAMERA': found(116, o.name, 'jumps at the cut while motion blur is on: a smear in the picture', 'blur mixes the places before and after', 'one scene for each shot, or blur off in that picture', frame=f)
                continue
            found(108 if d[i] > 2 * size and o.type != 'CAMERA' else 83 if o.type == 'CAMERA' else 106, o.name, f'jumps {d[i]:.2f} m in one picture', 'a key is missing, wrong or without blend', 'smooth the curve, or name the cut with --cuts', frame=f)
        for i in jumps(r, 20):
            if F[i + 1] not in A.cut and i not in hid: found(107, o.name, f'turns {r[i]:.0f} degrees in one picture', 'the angle runs the long way round', 'make the angles continuous', frame=F[i + 1])
        go = d > 1e-4 * size; stop = [i for i in range(1, len(d) - 1) if not go[i] and go[i - 1] and go[i + 1]]
        if len(stop) >= 3: found(109, o.name, f'stands still for single pictures, {len(stop)} times', 'keys on every second picture or a rounded value', 'smooth curve', frame=F[stop[0] + 1], level='NOTE')
        v = np.diff(P, axis=0); back = [i for i in range(len(v) - 1) if v[i] @ v[i + 1] < 0 and min(d[i], d[i + 1]) > .002 * size]; run = best = 0
        for i in range(len(v) - 1): run = run + 1 if i in back else 0; best = max(best, run)
        if best >= 5: found(48, o.name, f'trembles for {best + 1} pictures', 'physics that finds no rest, or noise that is too fast', 'more steps, damping 0.1, let it sleep')
        for i in hid:
            if F[i + 1] not in A.cut and o.type != 'CAMERA': found(117, o.name, 'appears or goes from one picture to the next', 'visibility or size has a hard key', 'hide it behind something or at a cut', 'NOTE', F[i + 1])
        C = blocks.curves_of(o)
        for c in C:
            K = c.keyframe_points; w = [k for k in K if F[0] <= k.co.x <= F[-1]]
            if len(w) > 1 and np.ptp([k.co.y for k in w]) > 1e-4 and c.mute: found(110, o.name, f'{c.data_path} has keys but does not move', 'the curve is muted', 'turn it on', do=lambda c=c: setattr(c, 'mute', False))
            top = max((abs(b.co.y - a.co.y) for a, b in zip(K, list(K)[1:])), default=0); worst = 0
            for a, b in zip(K, list(K)[1:]):
                if a.interpolation != 'BEZIER' or b.co.x - a.co.x < 2: continue
                y = [c.evaluate(a.co.x + (b.co.x - a.co.x) * t / 12) for t in range(13)]; worst = max(worst, max(y) - max(a.co.y, b.co.y), min(a.co.y, b.co.y) - min(y))
            if top and worst > .06 * top:
                def calm(c=c):
                    for k in c.keyframe_points: k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
                    c.update()
                found(115, o.name, f'{c.data_path} swings {worst / top:.0%} past its key', 'free curve handles', 'clamped handles, unless the swing is meant', 'NOTE', do=calm)
        if A.loop:
            e = (M[o][-1].translation - M[o][0].translation).length; step = np.median(d) if len(d) else 0
            if e > 3 * step + .005 * size: found(114, o.name, f'is {e:.2f} m away from its start at the end', 'the loop does not close', 'the last picture must be one step before the first')


# ---------- 135 to 150: the file ----------
def state(frames):
    """A short number for where everything is. The same file or seed must give the same number."""
    h = hashlib.sha1(); S = scene()
    for f in frames:
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for o in sorted(S.objects, key=lambda o: o.name):
            h.update(o.name.encode()); h.update(np.round(np.array(o.evaluated_get(dg).matrix_world, float), 3).tobytes())
            if o.type == 'MESH' and len(o.data.vertices) < 200000: v = shape(o)[0]; h.update(np.round(v.mean(0) if len(v) else np.zeros(3), 3).tobytes()); h.update(str(len(v)).encode())
    return h.hexdigest()[:16]


def q_project(A):
    S = scene(); gone = lambda p: not os.path.exists(bpy.path.abspath(p))
    for k, n in ((bpy.data.sounds, 135), (bpy.data.movieclips, 135), (bpy.data.cache_files, 135)):
        for x in k:
            if x.filepath and not getattr(x, 'packed_file', None) and gone(x.filepath): found(n, x.name, f'file is missing: {os.path.basename(x.filepath)}', 'moved or not sent along', 'bring it back or take it out')
    for x in bpy.data.fonts:
        if x.filepath not in ('', '<builtin>') and not x.packed_file and gone(x.filepath): found(137, x.name, 'font is missing', 'not installed here', 'put the font file beside the project and pack it')
    for x in bpy.data.libraries:
        if gone(x.filepath): found(138, x.name, f'linked file is missing: {os.path.basename(x.filepath)}', 'moved', 'link it again or make it local')
    out = [i for i in bpy.data.images if i.source == 'FILE' and i.users and i.filepath and not i.packed_file]
    away = [i.name for i in out if not i.filepath.startswith('//')]
    if away: found(136, ', '.join(away[:3]), f'{len(away)} pictures use a fixed path of this computer', 'absolute paths', 'pack them or make the paths relative', 'NOTE')
    if out: found(147, ', '.join(i.name for i in out[:3]), f'{len(out)} pictures are not inside the file', 'not packed', 'pack before sending it to anyone', 'NOTE', do=lambda o=out: [i.pack() for i in o if not gone(i.filepath)])
    for t in [*bpy.data.node_groups, *[m.node_tree for m in bpy.data.materials if m.node_tree]]:
        for n in t.nodes:
            if n.bl_idname == 'NodeUndefined': found(139, t.name, f'node {n.name} is not known', 'an add-on is missing', 'install it or bake the result')
    v = bpy.data.version
    if tuple(v[:2]) > tuple(bpy.app.version[:2]): found(140, 'file', f"made with Blender {'.'.join(map(str, v))}, this is {bpy.app.version_string}", 'newer file', 'use at least that version')
    elif bpy.data.filepath and v[0] < bpy.app.version[0] - 1: found(140, 'file', f"made with Blender {'.'.join(map(str, v))}", 'old file', 'compare one still with the old picture', 'NOTE')
    need = {'ARRAY': None, 'BOOLEAN': 'object', 'SHRINKWRAP': 'target', 'ARMATURE': 'object', 'LATTICE': 'object', 'CURVE': 'object', 'SURFACE_DEFORM': 'target', 'DATA_TRANSFER': 'object', 'MESH_DEFORM': 'object', 'NODES': 'node_group'}
    for o in seen(('MESH', 'CURVE', 'FONT')):
        for m in o.modifiers:
            k = need.get(m.type)
            if k and m.show_render and getattr(m, k, 1) is None and not (m.type == 'BOOLEAN' and m.operand_type == 'COLLECTION'): found(146, o.name, f'{m.name} has no {k.replace("_", " ")}', 'the thing it needs was deleted', 'choose it again or remove the modifier')
        if o.type == 'MESH' and len(o.data.vertices) and o.modifiers and not len(shape(o)[0]) and not o.particle_systems: found(146, o.name, 'nothing is left after its modifiers', 'a mask, a Boolean or nodes remove all', 'turn them off one by one')
    for o in S.objects:
        for k in list(o.constraints) + [k for p in (o.pose.bones if o.pose else []) for k in p.constraints]:
            if hasattr(k, 'target') and k.type not in ('ARMATURE',) and (k.target is None or not k.is_valid): found(34, o.name, f'{k.name} has no valid target', 'the target was deleted or renamed', 'choose the target again')
    for b in [*bpy.data.objects, *bpy.data.materials, *bpy.data.scenes, *bpy.data.cameras]:
        for d in (b.animation_data.drivers if b.animation_data else []):
            if not d.driver.is_valid: found(34, b.name, f'driver on {d.data_path} is broken', 'a path or a name changed', 'repair the expression')
            if 'random' in d.driver.expression: found(150, b.name, 'a driver uses random()', 'each picture gets another value', 'use noise from the frame number')
    f = A.span; q = [f[0], f[len(f) // 2], f[-1]]; a = [state([x]) for x in q]; b = [state([x]) for x in reversed(q)][::-1]
    if a != b: found(145, 'scene', 'a picture looks different when it is reached another way', 'physics that is not baked, or a handler that counts', 'bake. Values must come from the frame number', 'NOTE')


def q_light(A):
    """Renders the middle picture small, twice: dots in soft shadows can only be seen in a picture."""
    S = scene()
    if not S.camera or S.render.engine not in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'): return
    n = sum(o.type == 'LIGHT' and not o.hide_render and o.data.use_shadow for o in S.objects)
    if n >= 6 and int(S.eevee.shadow_pool_size) < 1024: found(90, 'scene', f'{n} lamps with shadows and a small store of {S.eevee.shadow_pool_size} MB: some shadows vanish', 'shadow buffer full', 'blocks.shadow_room', do=blocks.shadow_room)
    S.frame_set(A.span[len(A.span) // 2]); q = blocks.quiet_noise(change=False)
    if q['before'][1] > .01: found(94, 'light', f"dots in shadows and on surfaces, {q['before'][1]:.0%} of the picture with {q['before'][0]} samples", 'shadow noise: too few samples for the soft light', f"blocks.quiet_noise: {q['samples']} samples" if q['clean'] else 'larger or fewer lights, less fog: more samples alone do not help', 'REPAIR', S.frame_current, do=lambda: blocks.quiet_noise())


# ---------- run ----------
KINDS = {'light': q_light, 'mesh': q_mesh, 'material': q_material, 'rig': q_rig, 'physics': q_physics, 'place': q_place, 'camera': q_camera, 'time': q_time, 'project': q_project}


TOOK = {}


def run(A, only=None):
    L.clear(); f = scene().frame_current
    for k in only or KINDS: t = time.time(); i = len(L); KINDS[k](A); [r.update(kind=k) for r in L[i:]]; TOOK[k] = TOOK.get(k, 0) + time.time() - t
    scene().frame_set(f); return list(L)


def travellers(F):
    """Cars and other things that go somewhere, found by looking. People are checked on their own."""
    T = [o for o in scene().objects if not o.parent and o.type in ('MESH', 'EMPTY') and not o.hide_render and (o.animation_data or o.constraints) and not world.air(o) and not re.search(FIGURE, o.name, re.I) and any(c.type == 'MESH' for c in [o, *o.children_recursive])]; P = {o: [] for o in T}
    for f in (F[0], F[len(F) // 2], F[-1]): scene().frame_set(f); [P[o].append(o.matrix_world.translation.copy()) for o in T]
    return [o for o, p in P.items() if max((p[1] - p[0]).length, (p[2] - p[1]).length) > .5]


def ask(argv):
    p = argparse.ArgumentParser(); a = p.add_argument
    for k in ('subject', 'ground', 'moving', 'frames', 'cuts', 'also', 'stairs', 'walk', 'door', 'only', 'json', 'fix', 'test', 'state'): a('--' + k, default='')
    a('--loop', action='store_true')
    argv = list(argv); i = 0
    while i < len(argv) - 1:                                                    # a place such as -4.6,3 is a value and not an option
        if argv[i].startswith('--') and re.match(r'-[\d.]', argv[i + 1]): argv[i:i + 2] = [argv[i] + '=' + argv[i + 1]]
        i += 1
    A = p.parse_args(argv); S = scene(); pick = lambda t: [bpy.data.objects[n] for n in t.split(',') if n]
    if A.test: return A
    x = [int(v) for v in A.frames.split('-')] if A.frames else [S.frame_start, S.frame_end]; A.span = list(range(x[0], x[-1] + 1)); A.cut = [int(v) for v in A.cuts.split(',') if v] + [m.frame for m in S.timeline_markers if m.camera]
    A.moving = pick(A.moving) or travellers(A.span)                              # first who moves: the floor inside a car is no ground
    A.ground = pick(A.ground) or [o for o in seen() if re.search(r'ground|terrain|floor|road|path|street|pavement|sidewalk|lawn|(?<![a-z])(grass|land|sand|snow|deck)(?![a-z])', o.name, re.I) and not world.air(o) and not any(o == q or o in q.children_recursive for q in A.moving)]; A.stairs = pick(A.stairs) or [o for o in seen() if re.search(r'stair|steps', o.name, re.I)]
    pt = lambda t: tuple(float(v) for v in t.split(',')); A.walk = [tuple(map(pt, w.split('>'))) for w in A.walk.split(';') if w]; A.door = [pt(d) for d in A.door.split(';') if d]; return A


def show(R):
    base = lambda t: re.sub(r'\.\d{3}\b', '', t); G = {}
    for x in R: G.setdefault((x['n'], base(x['where']), re.sub(r'[\d.]+', '#', base(x['what']))), []).append(x)
    R = [{**v[0], 'what': v[0]['what'] + (f' and {len(v) - 1} more like it' if len(v) > 1 else '')} for v in G.values()]
    for r in sorted(R, key=lambda r: (r['level'] != 'REPAIR', r['n'])): print(f"{r['level']:6} {r['n']:3} {r['where']}: {r['what']}" + (f" (frame {r['frame']})" if r['frame'] else '') + f". Cause: {r['cause']}. Do: {r['fix']}" + (' [can be repaired by itself]' if r['do'] else ''))


def repair(A, only=None, rounds=3):
    """Repairs what is safe, looks again, up to three times. Gives what was found, what is left."""
    first = R = run(A, only); key = lambda r: (r['n'], r['where'])
    for _ in range(rounds):
        W = [r for r in R if r['do']]
        if not W: break
        for r in W: r['do']()
        bpy.context.view_layer.update(); again = {r['kind'] for r in W}; again |= {'rig'} if again & {'mesh', 'place'} else set(); again |= {'place', 'time'} if 'rig' in again else set(); again &= set(only or KINDS); R = [r for r in R if r['kind'] not in again] + run(A, [k for k in only or KINDS if k in again])      # only what the repair can have changed
    left = {key(r) for r in R}; return first, R, [r for r in first if key(r) not in left], [r for r in R if key(r) not in {key(x) for x in first}]


def main():
    A = ask(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    if A.test: import qa_test; sys.exit(qa_test.run(A.test))
    if A.state: print('STATE', state([int(x) for x in A.state.split(',')])); return
    only = [k for k in A.only.split(',') if k] or None; done = new = []
    if A.fix:
        out = os.path.abspath(A.fix); assert out != os.path.abspath(bpy.data.filepath), 'write the repaired film to another file'
        first, R, done, new = repair(A, only)
        for r in done: print(f"MENDED {r['n']:3} {r['where']}: {r['what']}")
        for r in new: print(f"NEW    {r['n']:3} {r['where']}: {r['what']}. Came with the repair, look at it")
        f = [A.span[0], A.span[-1]]; mine = state(f); bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=True)
        p = subprocess.run([bpy.app.binary_path, '-b', out, '-P', os.path.abspath(__file__), '--', '--state', ','.join(map(str, f))], capture_output=True, text=True, errors='replace').stdout; m = re.search(r'STATE (\w+)', p)
        if not m: found(149, out, 'the saved file does not open', 'damaged while saving', 'save again, look at the disk'); R = R + [L[-1]]
        elif m[1] != mine: found(149, out, 'looks different after opening it again', 'physics that is not baked or a script that did not run', 'bake, then save', 'NOTE'); R = R + [L[-1]]
        else: print('SAVED ', out, 'and opened again: everything is in its place')
    else: R = run(A, only)
    show(R); bad = sum(r['level'] == 'REPAIR' for r in R); print(f"QA {bad} to repair, {len(R) - bad} notes, {len(done)} mended. {' '.join(f'{k} {v:.0f}s' for k, v in TOOK.items())}. Now look at the stills: light, shadows, sense")
    if A.json: json.dump({'left': [{k: v for k, v in r.items() if k != 'do'} for r in R], 'mended': [{k: v for k, v in r.items() if k != 'do'} for r in done], 'state': state([A.span[0], A.span[-1]])}, open(A.json, 'w', encoding='utf8'), indent=1)
    sys.exit(1 if bad else 0)


if __name__ == '__main__': sys.modules['qa'] = sys.modules['__main__']; main()
