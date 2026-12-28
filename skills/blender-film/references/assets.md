# Finding and preparing 3D models

Look for a good free model before building one. [assets.py](../scripts/assets.py) finds it and keeps the proof, [model.py](../scripts/model.py) brings it in and repairs it.

```bash
python scripts/assets.py search "wooden barrel" --most 40000
python scripts/assets.py get polyhaven:Barrel_01 --to assets
python scripts/assets.py add downloaded.fbx --to assets --source PAGE_ADDRESS --licence CC-BY-4.0 --author "Name"
python scripts/assets.py credits assets
blender -b --factory-startup -P scripts/model.py -- assets/Barrel_01/Barrel_01_1k.gltf --out barrel.blend
```

## Where from

| Library | Licence | How |
|---|---|---|
| [Poly Haven](https://polyhaven.com/license) | CC0 | Found and downloaded by the script, no account. Its [API page](https://polyhaven.com/our-api) and its other pages differ on commercial use of the API, so for a product built on the API ask them. The models themselves are CC0 |
| [BlenderKit](https://www.blenderkit.com/docs/licenses/) | CC0 or royalty free | Searched here, free ones only. Download with their add-on and the user's account |
| [Sketchfab](https://sketchfab.com/developers/download-api/guidelines) | Differs for each model | Searched here for CC0 and CC BY. Download on the page with the user's account. Show the name and licence |
| [Mixamo](https://www.mixamo.com) | Free in films according to Adobe's answers in its forum. Raw files may not be passed on or used to train AI | No public way in for scripts. The user downloads the FBX, then `add`. We could not open Adobe's own licence page, so let the user read it |
| [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox) | MIT | 115 people with skeletons, on GitHub |

No account is a must. Never buy, never go round a login, never run a program that came with a model.

## Choosing

Not the one that only looks right. Check in this order: **licence, purpose, parts, size, faces, look.** A car that drives needs four wheels as single objects, a car in the background does not. A person who walks needs a skeleton or arms held away from the body. Faces: up to 100,000 for the main thing, 5,000 for things far away. All models of a film share one look: do not mix scanned and simple ones.

## All steps

| Concept | How | State |
|---|---|---|
| 3D Asset Discovery | `search` asks three libraries at once | Tested |
| Sketchfab Integration | Search. Download by the user | Search tested |
| BlenderKit Integration | Search. Download with their add-on | Search tested |
| Poly Haven Integration | Search and download, sums compared | Tested |
| Mixamo Asset Integration | File from the user, `add`, `load`, bones found by shape | Not tested with a Mixamo file |
| Automated Model Search | Whole words only, so a car is not found in cardboard | Tested |
| Intelligent Asset Selection | Points for words, licence, faces, movement. The last choice is yours, with the picture on the page | Tested in part |
| Asset Format Detection | By the first bytes of the file, not by its name | Tested |
| FBX / OBJ / GLTF / GLB / USD Import | `model.load` | Tested with files written by Blender, and one glTF from Poly Haven |
| Asset License Verification | Refuses NC, ND, share alike, editorial and unknown | Tested |
| Asset Provenance Tracking | `asset.json` with source, author, licence, date and a sum for each file | Tested |
| Missing Texture Detection | `inspect` | Tested |
| Automatic Texture Relinking | Looks by name in the folders you give | Tested |
| Automatic Asset Organization | One folder for each asset, one collection in Blender | Tested |
| Mesh Validation | Loose points, faces without area, edges with three faces, size, place, UV, pictures | Tested |
| Mesh Cleanup | `repair` | Tested |
| Automatic Normal Correction | Finds parts turned inside out, also across seams | Tested |
| Topology Optimization | For a film only what bends needs clean loops. Leave the rest | Knowledge |
| Retopology | Quadriflow or voxel remesh in Blender, then bake the detail | Not tested |
| Mesh Decimation | `most=`, as a modifier that can be taken off. Not on figures with a skeleton | Tested |
| Automatic UV Unwrapping | Only when there is no map | Tested |
| UV Map Validation | Missing or empty | Tested. Overlaps are not reported |
| Texture Coordinate Mapping | UV for models, object coordinates for ground and walls | Knowledge |
| PBR Texture Assignment | `pbr(maps=...)` in [blocks.py](../scripts/blocks.py) | Not tested with picture maps |
| Texture Resolution Optimization | Says when a picture is over 4096. 1k for far, 2k for middle, 4k for close | Size check only |
| Material Reconstruction | Pictures lost for good: a new material from the same colours, never a guess at a logo | Knowledge |
| Texture Baking | [bake.py](../../cinematic-3d/blender/bake.py) | Tested there |
| Automatic Scale Normalization | From the name of the thing or `size=` in metres | Tested |
| Origin and Pivot Correction | Middle at zero, lowest point on the ground | Tested |
| Axis Orientation Correction | Importers do it. `up='Y'` when a model still lies on its back | Written, not tested |
| Mesh Separation and Joining | Wheels, doors and lids must be single objects with their middle in the axis | By hand |
| Geometry Intersection Detection | `model.overlap(a, b)` and [world.py](../scripts/world.py) | Tested |
