# Blender in eight steps

Model, base color, texture, shading, lighting, fog, rain, post processing. This is the real order of work, so it is also a clear order for a film that shows how a picture is made. Tested on Blender 5.3.1 with a GTX 1650. For what each single effect does and where it belongs read [fourteen-words.md](fourteen-words.md).

```bash
blender -b --factory-startup -P steps.py -- --out shots --steps 1-8 --looks wire,solid,final   # every step, three looks
blender -b --factory-startup -P steps.py -- --out shots --upto 8 --skip fog                    # the same picture without one step
blender -b --factory-startup -P steps.py -- --out shots --upto 8 --layers                      # colour, light, shine, shadow, air as own files
blender -b --factory-startup -P steps.py -- --out film --upto 8 --frames 1-48 --size 1080x1920
blender scene.blend -P viewport.py -- --out view --frames 40 --looks wire,solid,material,rendered --window
```

Copy [steps.py](../blender/steps.py) into the project and replace `model()`. `--save scene.blend` writes a file for [viewport.py](../blender/viewport.py).

## Before step 1

- **Camera first.** Size, lens, height and move decide everything after it. Frame for the final ratio and leave room for words.
- **Real sizes in metres.** Light, fog, blur and physics are wrong when a car is 40 m long. Check every downloaded model.
- **One subject.** Everything else exists to make it readable.

## The steps

| Step | What it means | In Blender | Wrong when | Check |
|---|---|---|---|---|
| **1 Model** | Shape and size | Simple shapes, bevel on every edge, linked copies for repeats | Razor edges, equal copies side by side | Outline reads in plain grey |
| **2 Base color** | The colour without light or shine | Base Color. No shadow painted in, no pure black or white | Colours fight with the subject | Subject found in one second |
| **3 Texture** | Detail across the surface | Noise in three sizes or pictures on a UV map. Bump for small relief, moved points for large relief | Stretched, repeated, cloudy | A dark crack is also a deep crack |
| **4 Shading** | How a surface answers light | Roughness, Metallic, Coat, Subsurface, Transmission. Metallic is 0 or 1, not between | One roughness for all: plastic | Each material is named without its colour |
| **5 Lighting** | Direction, time and mood | One main light with a reason, a weak sky, small helpers | Two suns, flat front light | Point at the light from the shadows alone |
| **6 Fog** | Air with depth | A box with a volume, thicker near the ground. Side or back light makes beams | A grey layer over all | Subject keeps its black |
| **7 Rain** | Drops, wet ground, rings and reflections together | Falling streaks by geometry nodes, dark and smooth floor, rings in the bump | Drops alone over a dry floor. Sticks near the lens | Rain seen against dark, reflection of the subject on the ground |
| **8 Post processing** | Lens, glow and grade | Depth of field, motion blur, bloom, colour balance, vignette | Used to repair weak light | Compare with it off. It should be a small step |

## Easily forgotten

- **UV unwrapping** lies between 1 and 3: the surface is cut open and laid flat so a picture fits. Needed for pictures, labels and downloaded textures. Noise by position does not need it. `--unfold` shows it, which makes a good transition into texture.
- **Something to mirror.** Metal and wet floor are black without surroundings: lamps, a sky or an HDR picture.
- **A work light.** Steps 1 to 4 need one plain light from the side, or bump and shine do not show. The script has one until step 5.
- **Color management.** AgX for real light, Standard for the viewport look and for exact brand colours. Changing it late changes everything.
- **Movement.** Weight, start and stop, small irregularity. Nothing in nature moves at one speed.
- **Sound.** Each visible contact has one: tyre, door, step, drop.

## Facts that changed in Blender 5

Older tutorials and older answers from any AI are wrong here:

| Before | Now |
|---|---|
| Engine `BLENDER_EEVEE_NEXT` | `BLENDER_EEVEE` |
| `scene.node_tree` and a Composite node | A node group in `scene.compositing_node_group` with a Group Output. 5.3 already warns that this name goes away in 6.0, where `scene.compositor_effects` looks like the follower. Not tested |
| Bloom checkbox in EEVEE | Glare node, type Bloom, settings are inputs |
| File Output node with slots | `directory`, `file_name` and `file_output_items` |

Not sure if something exists? Ask Blender itself before writing: `print([p.identifier for p in thing.bl_rna.properties])`.

## Viewport beside final

- Same file, same camera and same frame for both, so a line can pass over the picture without a jump.
- `solid` is Blender's own viewport drawing and needs no window. `wire` in `steps.py` turns edges into thin bars, because without a window Blender draws only outlines.
- For the true window with grid, menus and buttons use `viewport.py`. It opens Blender for a moment and must not be covered. The first material or rendered view needs time to prepare: raise `--wait` when it comes out grey.
- Never draw a fake Blender window when the real one can be photographed.

## No flicker

- Everything that moves is calculated from the frame number. No simulation that must run from the start, or bake it before rendering.
- Render one frame alone and compare it with the same frame from the row. In our test they differed by 1 of 255 steps.
- Bumps far away become smaller. More samples only after that.
- Save pictures, not a video file, so a stopped render continues and one bad picture is drawn alone.

## Models from the web

- Read the licence on the page of each model. Free to download is not free to use. On Free3D the free models checked on 26 Dec 2026 all said "Personal Use License" and the "Royalty Free License" ones cost money.
- [Poly Haven](https://polyhaven.com/license) gives everything as CC0. CC BY needs the maker's name in the post. Note file, maker, licence and link in the project.
- Open an unknown `.blend` with scripts off (`--disable-autoexec`). Then check size in metres, number of points, missing pictures and whether it has bones.
- Bring all models to one look: same light, same roughness range, same amount of dirt. Mixed quality is what looks cheap.

## Time

At 540x960 one finished frame took 1.6 to 3 seconds with 32 samples and the first one longer, because materials are prepared. 1080x1920 has four times the pixels. Always time three real frames of the heaviest shot before promising a length.

## Prompt

```text
Build [scene] in Blender 5 as one Python script with eight switches: model, color, texture, shading, light, fog, rain, post.
Real sizes in metres. Frame [ratio], camera [move] over [seconds]. The subject is [thing].
Start with only the model switch and show me wireframe and solid. After my yes add one switch at a time and keep everything else the same.
Everything that moves must depend only on the frame number.
```
