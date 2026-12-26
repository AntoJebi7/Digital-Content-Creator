"""Pictures of the real Blender window, for a film that shows how a scene was made. Tested on Blender 5.3.1.

  blender scene.blend -P viewport.py -- --out view --frames 1-48 --looks wire,solid,material,rendered
  blender scene.blend -P viewport.py -- --out view --frames 40 --looks solid --window

Opens a Blender window for a moment and closes it again, so it needs a screen. Do not cover or touch the window.
Without --window: the 3D view through the camera at the render size. With --window: the whole window with all buttons.
"""
import argparse, os, sys, traceback
import bpy

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="view")
ap.add_argument("--frames", default="1")
ap.add_argument("--looks", default="solid")
ap.add_argument("--window", action="store_true")
ap.add_argument("--no-overlays", action="store_true")
ap.add_argument("--wait", type=float, default=12, help="seconds before the first material or rendered picture")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
KIND = {"wire": "WIREFRAME", "solid": "SOLID", "material": "MATERIAL", "rendered": "RENDERED"}
jobs = []
for look in a.looks.split(","):
    for part in a.frames.split(","):
        x, _, y = part.partition("-")
        jobs += [(look, f) for f in range(int(x), int(y or x) + 1)]
os.makedirs(a.out, exist_ok=True)
bpy.context.preferences.view.show_splash = False     # the welcome picture would cover the view


def view():
    w = bpy.context.window_manager.windows[0]
    area = max((q for q in w.screen.areas if q.type == "VIEW_3D"), key=lambda q: q.width * q.height)
    return w, area, next(r for r in area.regions if r.type == "WINDOW"), area.spaces.active


def put(look, frame):
    w, area, region, space = view()
    w.scene.render.engine = "BLENDER_EEVEE"      # the material view does not exist in the workbench engine
    for o in w.scene.objects:
        o.select_set(False)
    space.region_3d.view_perspective = "CAMERA"
    with bpy.context.temp_override(window=w, area=area, region=region):
        bpy.ops.view3d.view_center_camera()      # fit the whole frame into the window
    space.shading.type = KIND[look]
    space.shading.color_type = "MATERIAL"
    space.overlay.show_overlays = not a.no_overlays
    w.scene.frame_set(frame)
    area.tag_redraw()


def shoot(look, frame):
    w, area, region, space = view()
    path = os.path.abspath(os.path.join(a.out, f"{look}-{frame:04d}.png"))
    with bpy.context.temp_override(window=w, area=area, region=region):
        if a.window:
            bpy.ops.screen.screenshot(filepath=path)
        else:
            w.scene.render.filepath = path
            bpy.ops.render.opengl(write_still=True, view_context=True)
    print("DONE", os.path.basename(path), flush=True)


seen = set()
state = {"i": 0, "ready": False}


def tick():
    try:
        if state["i"] >= len(jobs):
            bpy.ops.wm.quit_blender()
            return None
        if not state["ready"]:                   # set the view, let the window draw it, then take the picture
            put(*jobs[state["i"]])
            state["ready"] = True
            first = jobs[state["i"]][0] not in seen
            seen.add(jobs[state["i"]][0])
            if first and jobs[state["i"]][0] in ("material", "rendered"):
                return a.wait                    # shaders are prepared the first time. Too early gives a grey picture
            return .6 if a.window else .05
        shoot(*jobs[state["i"]])
        state.update(i=state["i"] + 1, ready=False)
        return .01
    except Exception:
        traceback.print_exc()
        os._exit(1)


bpy.app.timers.register(tick, first_interval=1.5)
