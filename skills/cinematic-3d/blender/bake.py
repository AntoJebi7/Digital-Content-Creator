"""Bake the light of a still scene into one picture per object, then compare it with the real render.

    blender scene.blend -b -P bake.py -- --out baked --size 1024 --samples 128
    blender -b --factory-startup -P bake.py -- --out baked --demo      # a small room, to see that it works

Writes <object>.png, baked.blend (lights off, pictures on), before.png, after.png and the times.
Only for things that stand still under light that stands still. Shine depends on the camera, so only soft light is baked."""
import bpy, argparse, os, re, sys, time
A = argparse.ArgumentParser(); A.add_argument('--out', default='baked'); A.add_argument('--size', type=int, default=1024); A.add_argument('--samples', type=int, default=128); A.add_argument('--demo', action='store_true')
A = A.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []); OUT = os.path.abspath(A.out); os.makedirs(OUT, exist_ok=True); S = bpy.context.scene


def demo():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
    def mat(name, c):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; return m
    def box(name, at, size, m):
        bpy.ops.mesh.primitive_cube_add(size=1, location=at); o = bpy.context.object; o.name = name; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    wall, red = mat('wall', (.75, .72, .66)), mat('red', (.7, .12, .05))
    box('floor', (0, 0, -.05), (6, 6, .1), wall); box('back', (0, 3, 1.5), (6, .1, 3), wall); box('side', (-3, 0, 1.5), (.1, 6, 3), red); box('table', (.3, .8, .4), (1.6, .9, .8), wall)
    bpy.ops.object.light_add(type='AREA', location=(1.5, -.5, 2.9)); bpy.context.object.data.energy = 130; bpy.context.object.data.size = 1
    bpy.ops.object.camera_add(location=(2.4, -5.2, 1.9), rotation=(1.40, 0, .35)); S.camera = bpy.context.object; S.render.resolution_x, S.render.resolution_y = 960, 540


def shot(name):
    S.render.filepath = os.path.join(OUT, name); t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t


if A.demo: demo()
S.render.engine = 'CYCLES'; S.cycles.samples = A.samples; S.cycles.use_denoising = True; S.render.image_settings.file_format = 'PNG'
if S.camera is None: sys.exit('The scene has no camera')
before = shot('before.png'); t = time.time(); done = []
for o in [o for o in S.objects if o.type == 'MESH' and not o.hide_render]:
    if o.data.users > 1: o.data = o.data.copy()                      # each copy has its own light, so it needs its own map
    if not o.material_slots: o.data.materials.append(bpy.data.materials.new(o.name))
    uv = o.data.uv_layers.new(name='bake') if 'bake' not in o.data.uv_layers else o.data.uv_layers['bake']
    first = next((u for u in o.data.uv_layers if u.active_render), uv); uv.active = True
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(island_margin=.02); bpy.ops.object.mode_set(mode='OBJECT')
    first.active_render = True                                       # pictures already on the object keep their own map
    img = bpy.data.images.new(o.name + '-light', A.size, A.size, float_buffer=False)
    for s in o.material_slots:
        s.material = s.material.copy() if s.material else bpy.data.materials.new(o.name); s.material.use_nodes = True
        n = s.material.node_tree.nodes; x = n.new('ShaderNodeTexImage'); x.image = img; n.active = x
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT', 'COLOR'}, margin=8)
    img.filepath_raw = os.path.join(OUT, re.sub(r'\W+', '-', o.name) + '.png'); img.file_format = 'PNG'; img.save(); done.append((o, img))
baking = time.time() - t
for o, img in done:                                                 # only now, or later objects would be lit by finished ones
    m = bpy.data.materials.new(o.name + '-baked'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    u, x, e, end = n.new('ShaderNodeUVMap'), n.new('ShaderNodeTexImage'), n.new('ShaderNodeEmission'), n.new('ShaderNodeOutputMaterial')
    u.uv_map = 'bake'; x.image = img; l.new(u.outputs[0], x.inputs[0]); l.new(x.outputs[0], e.inputs[0]); l.new(e.outputs[0], end.inputs[0]); o.data.materials.clear(); o.data.materials.append(m)
for o in S.objects:
    if o.type == 'LIGHT': o.hide_render = True
if S.world: S.world = None
S.render.engine = 'BLENDER_EEVEE'; after = shot('after.png'); second = shot('after.png'); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'baked.blend'))
print(f'BAKE {len(done)} objects in {baking:.1f} s. A picture took {before:.1f} s before, {after:.1f} s the first time and {second:.1f} s after that')
