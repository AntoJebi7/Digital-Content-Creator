# Hardware-aware adaptive rendering

The user does not choose samples or devices. [tune.py](../scripts/tune.py) looks at the computer and the scene, tries one change at a time and keeps only what is faster and still looks the same.

```bash
blender film.blend -b -P scripts/tune.py -- --look              # computer, scene, warnings. Seconds
blender film.blend -b -P scripts/tune.py -- --preview           # quick copy for work: tuned/preview.blend
blender film.blend -b -P scripts/tune.py -- --minutes 30        # tuned/tuned.blend, report.json, compare.png
```

Then render `tuned.blend` with `render_shots.py`. The original file is never changed.

## Five mandatory rules

1. **Detect before rendering.** Processor, graphics card, its memory, RAM, Blender version, devices. Then the scene. Then settings.
2. **Adapt to hardware.** Engine, device, samples, denoising and quality follow from it. Never assume a strong card.
3. **Preserve visual quality.** First remove work that nobody sees. Never lower size, textures or detail without asking.
4. **Benchmark and compare.** Real pictures from the start, middle and end, with their neighbours. Look at detail, shadow, reflection, texture, movement and flicker. What harms is undone.
5. **Smart quality modes.** Quick while working. For the final the best that the computer and the time allow.

**No gain is claimed without a benchmark.** `tune.py` renders the same pictures at full size with the original settings and then with the new ones. It writes `tuned/report.md`: seconds before and after, percent saved, memory and work of the card, RAM, and the difference in shadows, highlights, light and fine detail. When the full size shows a harm that the small test pictures did not, the last change is taken back until it looks the same. Under 3% it says "no gain" and keeps the original settings.

**No loss at all cannot be promised.** The numbers find differences, not taste. Open `compare.png`: original, new and the difference twelve times stronger.

## What it does

| Concept | How | State |
|---|---|---|
| Hardware Detection | `--look`, printed and in the report | Tested on Windows with an NVIDIA card |
| CPU Capability Detection | Name and number of threads | Tested |
| GPU Detection | Asks Cycles which cards it can use | Tested |
| GPU VRAM Detection | `nvidia-smi`. Other makers: not read, so it stays careful | NVIDIA only |
| Available RAM Detection | Total and free | Tested on Windows. Linux and Mac written, not run |
| Automatic Render Device Selection | Each device is timed with the real scene. The fastest wins, not the best name | Tested |
| CUDA / OptiX / HIP / Metal / oneAPI Support | All that Cycles offers here are tried | CUDA and OptiX here. HIP, Metal and oneAPI not run |
| CPU Fallback Rendering | No card, or it fails: the processor stays | Cycles on the processor tested. EEVEE needs a graphics driver |
| Scene Complexity Analysis | Triangles seen and stored, copies, lights, textures, fog, heavy materials, things not baked | Tested |
| Automatic Render Time Estimation | One picture at full size times the number of pictures | One picture is a guess for the film. Take a hard one |
| Adaptive Render Quality | Preview and final are two copies | Final tested, preview written and not tested |
| Adaptive Sampling | Cycles: on, with noise limit .01 | Tested |
| AI Denoising | OpenImageDenoise with colour and normal, exact mode | Tested: 1.7 times as fast, but refused in our scene because fine detail fell to 63% |
| Render Resolution Scaling | Only offered when the time is too long, with the time it would take | Asks first |
| Dynamic Sample Optimization | Half, quarter, eighth, as long as it looks the same | Tested in EEVEE. In Cycles only together with denoising |
| Adaptive Shadow Quality | EEVEE: rays and steps for shadows | Tested: fewer steps were refused, the shadow changed |
| Volumetric Quality Optimization | Half the steps in fog | Tried when there is fog. Not in our test scene |
| Texture Memory Optimization | Sum of all pictures against the card's memory, then a warning. Make far pictures smaller by hand | Warning only |
| Automatic LOD Selection | Triangles for each pixel an object covers | Tested |
| Geometry Simplification | Only on far, still, single objects, as a modifier | Tested |
| Shader Complexity Optimization | Names materials with more than 60 nodes to bake with [bake.py](../../cinematic-3d/blender/bake.py) | Warning only |
| Light Complexity Optimization | Light tree in Cycles, warning for many lamps | Not measured |
| Simulation Baking and Caching | Refuses to tune while something is not baked | Written, seen in `check_scene.py` |
| GPU Memory Management | Estimate of the need. Kept data only when there is room | Rough estimate |
| Render Queue Optimization | [render_shots.py](../scripts/render_shots.py): one shot after another, scene stays loaded | Tested |
| Parallel Frame Rendering | One card, one Blender. Two at once made black pictures here. Several cards or computers: a range of frames for each | Not tested with several |
| Automatic Render Recovery | Broken or missing pictures are made again, later tries free the memory | Tested |
| Shot-Based Render Optimization | Tune each shot file alone. A face and a wide view need other settings | By use |
| Benchmark-Based Optimization | Every change is timed on this computer | Tested |
| Visual Quality Preservation | Three numbers: average, worst place, lost detail. The limit for Cycles is the original's own noise between two seeds | Tested, a harmful change is refused |
| Before-and-After Image Comparison | `compare.png` | Tested |
| Flicker and Artifact Detection | Neighbouring pictures, then `check_film.py` over the whole film | Tested |
| Adaptive Final Rendering | The kept changes in `tuned.blend`, with a time | Tested |

## Measured here

A small test scene at half size on a GTX 1650 with 4 GB. Your scene will give other numbers.

| | Before | After | Kept |
|---|---|---|---|
| Cycles | 3.65 s on the processor | 0.57 s | Graphics card, loaded data kept, fewer points far away, adaptive sampling |
| EEVEE | 0.84 s | 0.29 s | A quarter of the samples |

Most of the Cycles gain is the graphics card. A change that takes the shadows away was put in on purpose: refused and undone both times.

## Which engine

| Scene | Engine |
|---|---|
| Glass, caustics, small rooms lit by bounced light, a product very close | Cycles, if time allows |
| Streets, fog, rain, stylised, long films, a card with 4 GB | EEVEE |
| Not sure | One still in both, side by side. Changing the engine changes the look, so `tune.py` never does it alone |

Shots of one film stay with one engine, and the tuned settings of shots that follow each other should not differ in what the eye can see.

## Sources

Cycles Adaptive Sampling and Denoising, EEVEE Sampling Optimization and Blender Simplify Settings in the Blender manual: [Cycles sampling](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/sampling.html), [EEVEE sampling](https://docs.blender.org/manual/en/latest/render/eevee/render_settings/sampling.html), [Simplify](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/simplify.html).
