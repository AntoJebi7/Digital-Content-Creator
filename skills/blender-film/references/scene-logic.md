# Scenes that make sense

Never build a scene by only placing attractive models together. Think like an architect, an environment designer, an animator and a VFX supervisor. Every thing suits the scene, has a purpose and can be reached.

## Five mandatory rules

1. **Automatically Discover and Use Suitable Assets.** Search free libraries first, keep the licence, check format and pictures. No purchase, no way round a login, no unknown program. [assets.md](assets.md)
2. **Select Models Intelligently.** Purpose, proportions, size, faces, materials, skeleton, movement. A car that drives needs wheels that turn.
3. **Understand Real-World Scene Logic.** Ask of everything: who uses it, how did they get there, what does it stand on?
4. **Automatically Detect and Fix 3D Bugs.** Look, repair, look again. What cannot be repaired is replaced.
5. **Validate Complete Scene Behaviour.** The whole scene, from several sides and at several frames, before the long render.

Real sizes, forces, light, fire, bodies and numbers: [science.md](science.md).

## Ask before building

| The user says | It also needs |
|---|---|
| A house in the forest and a car drives there | A road from the edge of the forest to the door, wide enough, with soft bends, no trees on it, level ground, a place to park, a path to the door |
| A shop street | Pavement, kerb, doors at pavement height, lamps every 20 to 30 m, signs that face the people, bins, crossings |
| A kitchen | Worktop 90 cm, room to open doors, sink near water, a lamp over the table |
| A bridge | Two banks it rests on, a road on both sides, something below it |
| An office | Desk 74 cm, chair that fits under it, cables, a way to the door 90 cm wide |
| A harbour | Water level below the quay, ropes on the ships, a road for trucks |
| A zombie on a road | Road and ground as one surface for the feet, things it walks around, a reason why it is there |

Sizes: door 2 to 2.1 m, storey 2.7 to 3 m, step 17 cm high and 29 cm deep, one lane 3 to 3.5 m, small private road 3.5 to 4.5 m, parking place 2.5 by 5 m, bend for a car at least 6 m, better 8.

## Building it

```python
import world, character as ch
r = world.road(terrain, start=(-48, -6), end=(28, 1), width=4.5, keep=[house], clear=trees, park=(7, 8))
world.settle(trees, terrain)
world.drive(car, r, 1, 260, speed=11, front='-Y')            # arrive=True for a short shot: only the last stretch, then it stops at the house
print(r['problems'], world.check(ground=[terrain, r['road']], moving=[car], frames=range(1, 260, 10), doors=[(28, 6)]))
world.look('look', frames=(60, 260))
```

`road` looks for a way that is not steep and goes round what must stay, makes the bends soft enough for a car, levels the ground, takes trees off the road and says when it could not. `drive` finds the wheels and their hubs, turns each one as far as it really rolls, steers, follows the slope and brakes. `check` finds what floats, sinks, cuts, flickers, has a wrong size or is driven through. `look` draws the scene from above, four sides and the camera.

**Tested** with a forest of 260 simple trees, a hill, a house and a car made of boxes: 91 m of road, steepest part 10%, tightest bend 9.4 m, 13 trees taken away, wheels never more than 1.5 cm from the road, no slipping above 0.8%. A floating chair of 9 m, a second house inside the first and a tree on the road were found. **Two real models** from the [Khronos collection](https://github.com/KhronosGroup/glTF-Sample-Assets) drove round a bend as well: CarConcept (Darmstadt Graphics Group, CC BY 4.0) with four wheels and Cesium Milk Truck (Cesium, CC BY 4.0) with two axles. Wheels at most 1 cm from the road, at most 0.4% slip. Try your own with `world.py -- --cars folder`. A wrong `front` is refused, but whether nose or tail goes first you must see in a still. **Not tested:** cars without single wheels, crossings, bridges, traffic, rooms.

## Faults and who finds them

| Fault | Found by | Repair |
|---|---|---|
| Missing pictures, wrong size, turned faces | `model.inspect` | `model.repair` |
| Floating or sunk things | `world.check` | `world.settle` |
| Things cut into each other | `world.check` | Move, or one goes |
| Two faces in one place (Z-fighting) | `world.check`, `check_scene.py` | Move one by 2 mm or delete it |
| Feet sink, slide, float | `character.check` | `character.walk` |
| A body goes through a wall | `character.touches` | Move the path |
| Black, flickering or broken pictures | [check_film.py](../scripts/check_film.py) | Render these again |
| Wrong shadows | By eye in the stills: contact shadow under everything, one direction from the sun | Lamp size, sun angle |

Things on a shelf, birds and lamps on a ceiling float on purpose: give their names in `ignore`.
