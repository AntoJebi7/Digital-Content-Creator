"""One scene in eight steps, each with its own switch. Made for Blender 5, tested on 5.3.1.

  blender -b --factory-startup -P steps.py -- --out shots --steps 1-8 --looks wire,solid,final
  blender -b --factory-startup -P steps.py -- --out shots --upto 8 --skip fog --looks final
  blender -b --factory-startup -P steps.py -- --out film --upto 8 --frames 1-48 --looks final

1 model  2 color  3 texture  4 shading  5 light  6 fog  7 rain  8 post
Copy this file into the project and replace model() with your own scene. Keep the names of the steps.
"""
import argparse, math, os, random, sys, time
import bpy
from mathutils import Vector

NAMES = ["model", "color", "texture", "shading", "light", "fog", "rain", "post"]
COL = {"stone": (.30, .27, .23), "floor": (.20, .19, .18), "hero": (.55, .07, .06), "metal": (.83, .55, .20), "lamp": (.9, .8, .6)}
ROUGH = {"stone": .85, "floor": .6, "hero": .35, "metal": .28, "lamp": .5}


# ---------- small helpers ----------
def node(tree, kind, at=(0, 0), **kw):
    n = tree.nodes.new(kind)
    n.location = at
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def math_node(tree, op, a, b=None):
    """a and b are numbers or sockets. Returns the output socket."""
    n = node(tree, "ShaderNodeMath", operation=op)
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if hasattr(v, "links"):
            tree.links.new(v, n.inputs[i])
        else:
            n.inputs[i].default_value = v
    return n.outputs[0]


def clock(tree, fps):
    """Seconds as a socket. A driver, so every frame can be rendered alone and in any order."""
    n = node(tree, "ShaderNodeValue")
    n.outputs[0].driver_add("default_value").driver.expression = f"frame/{fps}"
    return n.outputs[0]


def box(name, size, at, mat, bevel=.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    o = bpy.context.object
    o.name, o.scale = name, size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, mat, bevel)


def finish(o, mat, bevel):
    o.data.materials.append(mat)
    if bevel:                                   # no real edge is perfectly sharp
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width, m.segments, m.limit_method = bevel, 3, "ANGLE"
    return o


# ---------- 2 to 4: one material, built up by the switches ----------
def material(name, on, fps):
    m = bpy.data.materials.new(name)
    base = COL[name] if "color" in on else (.5, .5, .5)
    m.diffuse_color = (*base, 1)                # what the solid viewport shows
    t = m.node_tree
    p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*base, 1)
    p.inputs["Roughness"].default_value = 1.0
    p.inputs["Specular IOR Level"].default_value = 0.0
    height = None

    if name == "lamp" and "light" in on:          # above 1, or nothing will bloom
        p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (1, .55, .22, 1), 14
    if "texture" in on and name not in ("metal", "lamp"):
        pos = node(t, "ShaderNodeNewGeometry").outputs["Position"]
        tones = []
        for scale, detail in ((.9, 3), (5, 6), (38, 4)):         # large, middle, small
            n = node(t, "ShaderNodeTexNoise")
            n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
            t.links.new(pos, n.inputs["Vector"])
            tones.append(n.outputs[0])
        mix = math_node(t, "ADD", math_node(t, "MULTIPLY", tones[0], .5),
                        math_node(t, "ADD", math_node(t, "MULTIPLY", tones[1], .35),
                                  math_node(t, "MULTIPLY", tones[2], .15)))
        ramp = node(t, "ShaderNodeValToRGB")
        spread = .15 if name == "hero" else .38
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .32, .68
        ramp.color_ramp.elements[0].color = (*[c * (1 - spread) for c in base], 1)
        ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + spread)) for c in base], 1)
        t.links.new(mix, ramp.inputs[0])
        color = ramp.outputs[0]
        height = math_node(t, "MULTIPLY", mix, .10 if name != "hero" else .02)
        if name == "floor":                                      # slabs: a dark joint is also a deep one
            axes, gap = node(t, "ShaderNodeSeparateXYZ"), None
            t.links.new(pos, axes.inputs[0])
            for i in (0, 1):
                near = math_node(t, "PINGPONG", math_node(t, "ADD", axes.outputs[i], 100.6), .6)
                near = math_node(t, "MINIMUM", 1, math_node(t, "MULTIPLY", near, 45))
                gap = near if gap is None else math_node(t, "MINIMUM", gap, near)
            height = math_node(t, "ADD", height, math_node(t, "MULTIPLY", gap, .05))
            line = node(t, "ShaderNodeMix", data_type="RGBA")
            line.inputs[6].default_value = (*[c * .18 for c in base], 1)
            t.links.new(gap, line.inputs[0])
            t.links.new(color, line.inputs[7])
            color = line.outputs[2]
        t.links.new(color, p.inputs["Base Color"])
        if "shading" in on:                                      # wear breaks up the shine
            r = math_node(t, "ADD", ROUGH[name] - .18, math_node(t, "MULTIPLY", tones[1], .36))
            t.links.new(r, p.inputs["Roughness"])

    if "shading" in on:
        p.inputs["Specular IOR Level"].default_value = .5
        if not p.inputs["Roughness"].links:
            p.inputs["Roughness"].default_value = ROUGH[name]
        p.inputs["Metallic"].default_value = 1.0 if name == "metal" else 0.0
        if name == "hero":
            p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = .6, .12

    if "rain" in on and name == "floor":
        height = wet(t, p, height, fps)
    if height is not None:
        b = node(t, "ShaderNodeBump")
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = .8, .25
        t.links.new(height, b.inputs["Height"])
        t.links.new(b.outputs[0], p.inputs["Normal"])
    return m


def wet(t, p, height, fps):
    """Water darkens stone, lowers its roughness and lies in the low places. Rings start where drops land."""
    pos = node(t, "ShaderNodeNewGeometry").outputs["Position"]
    n = node(t, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = .55
    t.links.new(pos, n.inputs["Vector"])
    pool = node(t, "ShaderNodeMapRange")
    pool.inputs["From Min"].default_value, pool.inputs["From Max"].default_value = .44, .54
    t.links.new(n.outputs[0], pool.inputs["Value"])
    pool = pool.outputs[0]                                       # 0 damp stone, 1 standing water
    dry = math_node(t, "SUBTRACT", 1, pool)
    p.inputs["IOR"].default_value = 1.33
    t.links.new(math_node(t, "ADD", .03, math_node(t, "MULTIPLY", dry, .32)), p.inputs["Roughness"])
    dark = node(t, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    dark.inputs[0].default_value = 1
    dark.inputs[7].default_value = (.42, .42, .45, 1)
    src = p.inputs["Base Color"]
    if src.links:
        t.links.new(src.links[0].from_socket, dark.inputs[6])
    else:
        dark.inputs[6].default_value = src.default_value
    t.links.new(dark.outputs[2], src)
    rings, now = None, clock(t, fps)
    for scale, speed, shift in ((2.3, 1.5, 0), (3.1, 1.9, 7.3)):
        move = node(t, "ShaderNodeVectorMath", operation="ADD")
        move.inputs[1].default_value = (shift, shift, 0)
        t.links.new(pos, move.inputs[0])
        cell = node(t, "ShaderNodeTexVoronoi", voronoi_dimensions="2D")
        cell.inputs["Scale"].default_value = scale
        t.links.new(move.outputs[0], cell.inputs["Vector"])
        own = node(t, "ShaderNodeSeparateColor")
        t.links.new(cell.outputs["Color"], own.inputs[0])
        age = math_node(t, "FRACT", math_node(t, "ADD", math_node(t, "MULTIPLY", now, speed), own.outputs[0]))
        gap = math_node(t, "SUBTRACT", cell.outputs["Distance"], math_node(t, "MULTIPLY", age, .42))
        near = math_node(t, "MAXIMUM", 0, math_node(t, "SUBTRACT", 1, math_node(t, "MULTIPLY", math_node(t, "ABSOLUTE", gap), 11)))
        wave = math_node(t, "MULTIPLY", math_node(t, "SINE", math_node(t, "MULTIPLY", gap, 42)), near)
        fade = math_node(t, "MULTIPLY", math_node(t, "SUBTRACT", 1, age), math_node(t, "MINIMUM", 1, math_node(t, "MULTIPLY", age, 8)))
        ring = math_node(t, "MULTIPLY", wave, fade)
        rings = ring if rings is None else math_node(t, "ADD", rings, ring)
    far = math_node(t, "SUBTRACT", 1.4, math_node(t, "MULTIPLY", node(t, "ShaderNodeCameraData").outputs["View Distance"], .1))
    far = math_node(t, "MINIMUM", 1, math_node(t, "MAXIMUM", 0, far))                  # rings end at 14 m: smaller than a pixel they are only white dots
    rings = math_node(t, "MULTIPLY", math_node(t, "MULTIPLY", rings, far), .006)
    flat = math_node(t, "MULTIPLY", height, dry) if height is not None else 0   # water hides the stone below it
    return math_node(t, "ADD", flat, rings)


# ---------- 1: shapes ----------
def model(mats):
    """Replace this with your own scene. Real sizes in metres."""
    box("Floor", (14, 26, .3), (0, 5, -.15), mats["floor"], 0)
    shaft = None
    for i in range(6):
        for side in (-1, 1):
            x, y = side * 2.7, i * 2.6 - 1
            if shaft is None:
                bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.42, depth=5, location=(x, y, 2.8))
                shaft = finish(bpy.context.object, mats["stone"], .03)
                shaft.name = "Pillar"
                bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
                foot = box("Foot", (1.15, 1.15, .3), (x, y, .15), mats["stone"], .04)
                head = box("Head", (1.2, 1.2, .35), (x, y, 5.45), mats["stone"], .04)
            else:                                # linked copies share one mesh: that is instancing
                for part, z in ((shaft, 2.8), (foot, .15), (head, 5.45)):
                    c = part.copy()
                    c.location = (x, y, z)
                    bpy.context.collection.objects.link(c)
    for side in (-1, 1):
        box("Beam", (1.1, 17, .6), (side * 2.7, 5.5, 5.92), mats["stone"], .05)
    for i in range(4):
        box("Step", (4.4 - i * .7, 2.6 - i * .5, .22), (0, 9.6 + i * .2, .11 + i * .22), mats["stone"], .025)
    box("Back", (9, .6, 7), (0, 14.5, 3.5), mats["stone"], .05)
    hero = box("Hero", (1.1, 1.1, 1.1), (0, 10.1, 1.43 + .06), mats["hero"], .05)
    hero.rotation_euler.z = math.radians(28)
    for side in (-1, 1):
        box("Bowl", (.5, .5, .12), (side * 1.75, 8.6, .74), mats["metal"], .02)
        box("Post", (.14, .14, .7), (side * 1.75, 8.6, .35), mats["metal"], .01)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=.17, location=(side * 1.75, 8.6, .93))
        bpy.ops.object.shade_smooth()
        finish(bpy.context.object, mats["lamp"], 0).name = "Lamp"
    box("Tray", (1.7, 1.7, .06), (0, 10.1, .91), mats["metal"], .02)
    return hero


# ---------- 5 to 8 ----------
def lamp(name, kind, power, color, at=(0, 0, 0), aim=(0, 0, 0), air=1.0, **kw):
    """A light at one place that looks at another. For a sun only the direction counts."""
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color, d.volume_factor = power, color, air
    for k, v in kw.items():
        setattr(d, k, v)
    o = bpy.data.objects.new(name, d)
    o.location = at
    o.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


def light(on):
    s = bpy.context.scene
    w = bpy.data.worlds.new("Sky")
    s.world = w
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    if "light" not in on:                        # one plain work light. Bumps and shine need a side to show
        bg.inputs[0].default_value, bg.inputs[1].default_value = (1, 1, 1, 1), .35
        lamp("Work", "SUN", 2.2, (1, 1, 1), (4, -5, 7), angle=math.radians(12))
        return
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.30, .45, .75, 1), .13
    lamp("Sun", "SUN", 7, (1, .72, .44), (9, -1.6, 7.4), air=2.2, angle=math.radians(1))       # from the side, so the air shows beams
    # helpers light the subject but not the air, or a bright ball hangs in the fog
    lamp("Fill", "AREA", 75, (.62, .76, 1), (-2, 5.6, 3.2), (0, 10.1, 1.4), 0, shape="RECTANGLE", size=2.5, size_y=2.5)
    for side in (-1, 1):
        lamp("Glow", "POINT", 28, (1, .52, .22), (side * 1.75, 8.6, 1.25), air=.3, shadow_soft_size=.17)


def fog():
    """Thin air, thicker near the ground. A box with a volume, not a grey layer over the picture."""
    m = bpy.data.materials.new("Air")
    t = m.node_tree
    t.nodes.clear()
    out, v = node(t, "ShaderNodeOutputMaterial"), node(t, "ShaderNodeVolumePrincipled")
    pos = node(t, "ShaderNodeSeparateXYZ")
    t.links.new(node(t, "ShaderNodeNewGeometry").outputs["Position"], pos.inputs[0])
    low = math_node(t, "EXPONENT", math_node(t, "MULTIPLY", pos.outputs[2], -.45))
    t.links.new(math_node(t, "ADD", .006, math_node(t, "MULTIPLY", low, .022)), v.inputs["Density"])
    v.inputs["Anisotropy"].default_value = .55   # brighter towards the light
    t.links.new(v.outputs[0], out.inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 5, 4))
    o = bpy.context.object
    o.name, o.scale = "Air", (13, 25, 8.4)
    o.data.materials.append(m)
    o.display_type = "WIRE"
    o.hide_render = False
    return o


def rain(fps, count=3200, area=(7, 15, 9), speed=8.5, near=-.4):
    """Falling streaks as geometry nodes. No simulation, so nothing to bake and any frame renders alone.
    near: where the rain begins. Keep it 3 m or more from the lens, or drops look like sticks."""
    m = bpy.data.materials.new("Drop")
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (.8, .88, 1, 1)
    p.inputs["Roughness"].default_value = .1
    p.inputs["Alpha"].default_value = .32
    m.surface_render_method = "BLENDED"
    g = bpy.data.node_groups.new("Rain", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    out, pts, pos = node(g, "NodeGroupOutput"), node(g, "GeometryNodePoints"), node(g, "FunctionNodeRandomValue")
    pts.inputs["Count"].default_value = count
    pos.data_type = "FLOAT_VECTOR"
    lo = next(i for i in pos.inputs if i.name == "Min" and i.enabled)
    hi = next(i for i in pos.inputs if i.name == "Max" and i.enabled)
    lo.default_value, hi.default_value = (-area[0] / 2, near, 0), (area[0] / 2, near + area[1], area[2])
    xyz, back = node(g, "ShaderNodeSeparateXYZ"), node(g, "ShaderNodeCombineXYZ")
    g.links.new(next(o for o in pos.outputs if o.enabled), xyz.inputs[0])
    sec = node(g, "GeometryNodeInputSceneTime").outputs["Seconds"]
    fall = math_node(g, "FLOORED_MODULO", math_node(g, "SUBTRACT", xyz.outputs[2], math_node(g, "MULTIPLY", sec, speed)), area[2])
    g.links.new(math_node(g, "ADD", xyz.outputs[0], math_node(g, "MULTIPLY", fall, .06)), back.inputs[0])   # wind
    g.links.new(xyz.outputs[1], back.inputs[1])
    g.links.new(fall, back.inputs[2])
    g.links.new(back.outputs[0], pts.inputs["Position"])
    streak, inst, setm = node(g, "GeometryNodeMeshCylinder"), node(g, "GeometryNodeInstanceOnPoints"), node(g, "GeometryNodeSetMaterial")
    streak.inputs["Vertices"].default_value, streak.inputs["Radius"].default_value, streak.inputs["Depth"].default_value = 5, .0022, .26
    inst.inputs["Rotation"].default_value = (0, math.atan(.06), 0)
    setm.inputs["Material"].default_value = m
    g.links.new(pts.outputs[0], inst.inputs["Points"])
    g.links.new(streak.outputs[0], inst.inputs["Instance"])
    g.links.new(inst.outputs[0], setm.inputs[0])
    g.links.new(setm.outputs[0], out.inputs[0])
    o = bpy.data.objects.new("Rain", bpy.data.meshes.new("Rain"))
    bpy.context.collection.objects.link(o)
    o.modifiers.new("Rain", "NODES").node_group = g
    o.visible_shadow = False
    return o


def post(cam, hero):
    """Lens first, then glow, then grade. In Blender 5 the compositor is a node group with an output."""
    s = bpy.context.scene
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object, cam.data.dof.aperture_fstop = hero, 1.4
    s.render.use_motion_blur, s.render.motion_blur_shutter = True, .5
    g = bpy.data.node_groups.new("Post", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    s.compositing_node_group = g
    src, glow, cb, out = (node(g, k) for k in ("CompositorNodeRLayers", "CompositorNodeGlare", "CompositorNodeColorBalance", "NodeGroupOutput"))
    glow.inputs["Type"].default_value = "Bloom"
    glow.inputs["Threshold"].default_value, glow.inputs["Strength"].default_value, glow.inputs["Size"].default_value = 1.1, .35, .55
    lift, gain = [i for i in cb.inputs if i.name == "Lift" and i.type == "RGBA"][0], [i for i in cb.inputs if i.name == "Gain" and i.type == "RGBA"][0]
    lift.default_value, gain.default_value = (.985, .995, 1.02, 1), (1.05, 1.0, .95, 1)     # cool shadows, warm light
    mask, soft, vig = node(g, "CompositorNodeEllipseMask"), node(g, "CompositorNodeBlur"), node(g, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mask.inputs["Size"].default_value = (.95, .95)
    soft.inputs["Size"].default_value = (s.render.resolution_x * .22,) * 2
    lighter = node(g, "ShaderNodeMapRange")
    lighter.inputs["To Min"].default_value = .55
    vig.inputs[0].default_value = 1
    g.links.new(src.outputs["Image"], glow.inputs["Image"])
    g.links.new(glow.outputs["Image"], cb.inputs["Image"])
    g.links.new(cb.outputs["Image"], vig.inputs[6])
    g.links.new(mask.outputs[0], soft.inputs["Image"])
    g.links.new(soft.outputs[0], lighter.inputs["Value"])
    g.links.new(lighter.outputs[0], vig.inputs[7])
    g.links.new(vig.outputs[2], out.inputs[0])


# ---------- scene, looks and render ----------
def build(on, size, fps, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7)
    s = bpy.context.scene
    r = s.render
    r.resolution_x, r.resolution_y, r.fps = *size, fps
    mats = {k: material(k, on, fps) for k in COL}
    hero = model(mats)
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.lens, cam.data.sensor_fit = 34, "VERTICAL"
    cam.rotation_euler = (math.radians(91), 0, 0)
    for f, y in ((1, -5.2), (96, -3.6)):
        cam.location = (0, y, 1.75)
        cam.keyframe_insert("location", frame=f)
    light(on)
    if "fog" in on:
        fog()
    if "rain" in on:
        rain(fps)
    if "post" in on:
        post(cam, hero)
    e = s.eevee
    e.taa_render_samples = samples
    e.use_raytracing, e.ray_tracing_method = True, "SCREEN"
    e.use_volumetric_shadows, e.volumetric_tile_size, e.volumetric_samples = True, "4", 96
    e.volumetric_start, e.volumetric_end = .5, 24
    s.view_settings.view_transform = "AgX" if "light" in on else "Standard"
    if "post" in on:
        s.view_settings.look = "AgX - Medium High Contrast"
    return s


def look(s, kind):
    """solid is Blender's own viewport drawing through the same camera. wire shows every edge as a thin bar.
    For the true window with its grid and buttons use viewport.py."""
    for n in ("Air", "Rain"):
        if n in s.objects:
            s.objects[n].hide_render = kind != "final" if n == "Air" else False
    if kind == "final":
        s.render.engine = "BLENDER_EEVEE"
        s.render.use_compositing = True
        return
    s.render.engine = "BLENDER_WORKBENCH"
    s.render.use_compositing = False
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    d = s.display.shading
    d.type = "SOLID"
    d.light, d.color_type = "STUDIO", "MATERIAL"
    d.show_cavity, d.show_object_outline = True, True
    if kind == "wire":                           # without a window Blender draws outlines only, so the edges become thin bars
        d.light, d.color_type, d.single_color = "FLAT", "SINGLE", (.62, .66, .72)
        d.show_cavity = d.show_object_outline = False
        for o in s.objects:
            if o.type == "MESH" and o.name != "Rain":
                near = min((o.matrix_world @ Vector(c) - s.camera.location).length for c in o.bound_box)
                m = o.modifiers.new("Edges", "WIREFRAME")
                m.thickness, m.use_even_offset = .0009 * max(3, near), False
    d.background_type, d.background_color = "VIEWPORT", (.0467, .0467, .0467)


def layers(s, folder, tag):
    """The picture split into its parts, one file each, to show or to correct in an editor."""
    v = s.view_layers[0]
    want = {"use_pass_diffuse_color": "Diffuse Color", "use_pass_diffuse_direct": "Diffuse Direct", "use_pass_glossy_direct": "Glossy Direct",
            "use_pass_ambient_occlusion": "Ambient Occlusion", "use_pass_shadow": "Shadow", "use_pass_normal": "Normal", "use_pass_emit": "Emission", "use_pass_mist": "Mist"}
    for k in want:
        setattr(v, k, True)
    v.eevee.use_pass_volume_direct = True
    g = s.compositing_node_group
    if g is None:
        g = s.compositing_node_group = bpy.data.node_groups.new("Layers", "CompositorNodeTree")
        g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        g.links.new(node(g, "CompositorNodeRLayers").outputs["Image"], node(g, "NodeGroupOutput").inputs[0])
    src = next(n for n in g.nodes if n.type == "R_LAYERS")
    f = node(g, "CompositorNodeOutputFile")
    f.directory, f.file_name = os.path.abspath(folder), tag
    f.format.media_type, f.format.file_format = "IMAGE", "PNG"
    names = [n for n in (*want.values(), "Volume Direct") if n in src.outputs and src.outputs[n].enabled]
    for n in names:
        f.file_output_items.new("RGBA", n.replace(" ", "-").lower())
        g.links.new(src.outputs[n], f.inputs[n.replace(" ", "-").lower()])
    print("LAYERS", names)


def unfold(o, first, last):
    """Opens a mesh flat along its UV map and keys it between two frames: how a texture is wrapped, seen."""
    old = o.data
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    if not old.uv_layers:
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(island_margin=.02)
        bpy.ops.object.mode_set(mode="OBJECT")
    uv, size = old.uv_layers.active.data, max(o.dimensions) * 2.6
    pts, flat, faces = [], [], []
    for face in old.polygons:                    # every face gets its own corners, so it can come loose
        faces.append(range(len(pts), len(pts) + face.loop_total))
        for i in face.loop_indices:
            pts.append(old.vertices[old.loops[i].vertex_index].co.copy())
            u, v = uv[i].uv
            flat.append(((u - .5) * size, 0, (v - .5) * size))
    new = bpy.data.meshes.new(o.name + " flat")
    new.from_pydata(pts, [], [list(f) for f in faces])
    for m in old.materials:
        new.materials.append(m)
    o.modifiers.clear()                          # a bevel would round the loose faces
    o.data = new
    o.shape_key_add(name="Solid")
    k = o.shape_key_add(name="Flat")
    for i, co in enumerate(flat):
        k.data[i].co = co
    for f, v in ((first, 0), (last, 1)):
        k.value = v
        k.keyframe_insert("value", frame=f)


def spans(text):
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="shots")
    ap.add_argument("--steps", help="one picture after each of these steps, such as 1-8")
    ap.add_argument("--upto", type=int, default=8)
    ap.add_argument("--skip", default="", help="switch steps off by name, such as fog,rain")
    ap.add_argument("--looks", default="final", help="wire,solid,final")
    ap.add_argument("--frames", default="40")
    ap.add_argument("--size", default="540x960")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--layers", action="store_true", help="also write colour, light, shine, shadow and more as own pictures")
    ap.add_argument("--unfold", action="store_true", help="the subject opens along its UV map from frame 1 to 40")
    ap.add_argument("--save", help="also write the last scene as a .blend file")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    size, skip = tuple(int(v) for v in a.size.split("x")), set(filter(None, a.skip.split(",")))
    if skip - set(NAMES):
        sys.exit(f"Unknown step: {skip - set(NAMES)}. Use {NAMES}")
    os.makedirs(a.out, exist_ok=True)
    for upto in (spans(a.steps) if a.steps else [a.upto]):
        on = set(NAMES[:upto]) - skip
        for kind in a.looks.split(","):
            s = build(on, size, a.fps, a.samples)
            look(s, kind)
            if a.unfold:
                unfold(s.objects["Hero"], 1, 40)
            if a.layers and kind == "final":
                layers(s, a.out, f"{upto}-{NAMES[upto - 1]}-")
            for f in spans(a.frames):
                s.frame_set(f)
                s.render.filepath = os.path.abspath(os.path.join(a.out, f"{upto}-{NAMES[upto - 1]}-{kind}-{f:04d}.png"))
                t = time.time()
                bpy.ops.render.render(write_still=True)
                print(f"DONE {os.path.basename(s.render.filepath)} {time.time() - t:.1f}s", flush=True)
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
