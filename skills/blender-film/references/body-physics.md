# Bodies, hands, cars and water: what looks fake and why

People say "it looks buggy". They do not know the word, so nobody waits for one. **These checks run without being asked**, in every film with figures, vehicles, rain or shiny ground. The numbers behind them are in [science.md](science.md).

## What you see, what it is, what repairs it

| What you see | Term | Cause | Found by | Repair |
|---|---|---|---|---|
| White dots on a wet road, car or dashboard | Specular aliasing | Bumps smaller than a pixel on something shiny | 94 | `blocks.calm(material)`. Grain fades early, rain rings stay near the camera |
| Dotted skin, dots at the edge of shadows | Shadow noise | Too few samples for soft light | 94 | `blocks.quiet_noise()` |
| Wheel in torn pieces | Stepped motion blur | One straight smear for a turn of 60 degrees or more | 82 | `blocks.smooth_spin(frames)`. Backwards wheels: change the speed a little (wagon wheel effect) |
| Foot in the ground, other foot in the air | Ground penetration, floating | The recorded walk does not know this ground | 41, 42 | `character.walk` on this ground |
| Glides without steps | Root motion without a walk | Only the object was moved | 40 | `character.walk_instead` |
| Stands like a statue | Frozen pose | No movement for 1.5 s | 110 | `character.alive` |
| Only the hand moves, body stiff | Broken kinetic chain, no weight shift | The arm was animated alone | 45 | `motion.follow` |
| Hand in the wall, in the body, in the mouth | Self-intersection, no contact solving | The hand has a target and no surface | 37, 43 | `hands.keep_out` |
| Cup or box inside the body | Prop clipping | The held thing was forgotten | 37, 43 | `hands.keep_out` counts it as part of the hand |
| Hands beside the steering wheel | No grip | Fixed hand, turning wheel | 43 | `hands.steer(rig, wheel, first, last)` |
| Eating goes through the face | Missed target | Aimed at the head, not at the lips | 43 | `hands.eat(rig, side, bowl, times)` |
| Figure goes into the car that hits it | Interpenetration | Animation goes on after the hit | 37 | `character.hit(rig, [car], ground, frame, last)`: from the hit on physics moves the body |
| Car glides on, turns sideways, stops at once | Wheel slip, wrong braking | Two keys and a soft curve | 65 | `world.drive`, then `motion.car` says what is left |
| The car comes from where no road is | Path continuity | Only the picture was built, not the way | 65 | `world.road` from outside the picture |
| Red or clear balls hang in the air | No gravity on drops | Placed by hand | 59 | `motion.throw(drops, at, first, last)` |
| Shadows of some lamps vanish | Shadow buffer full | Many lamps, small store | 90 | `blocks.shadow_room()` |

## Order of work

1. **Say what the body does**, with numbers: a walk at 1.3 m/s, stops in 0.8 s, reaches for the door, turns the handle.
2. **Feet first.** `walk` or `alive` when it stands.
3. **Then the hands**, with a surface to touch: `hands.reach(rig, [dict(side='r', first=40, last=70, to=handle, on=door)], avoid=[wall])`.
4. **Then the whole body**: `motion.follow(rig, first, last)`. Hips lead, back and shoulder follow, the arm ends, the weight goes over one foot.
5. **Then the face and eyes.** Eyes, head, body, in this order.
6. **Then what the body does to the world**: splash, print, dust, a door that swings, a shadow.
7. **Check**: `motion.person(rig, frames)`, `character.check`, `hands.clash`. Then look at the film at half speed.

```python
import character as ch, hands, motion, blocks, world
ch.walk(rig, path, [terrain, road], 1, 96); motion.follow(rig, 1, 96)
hands.steer(driver, steering_wheel, 1, 120)
ch.hit(zombie, [car], ground, frame=48, last=120)
print(motion.person(rig, range(1, 97)), motion.car(car, range(1, 121), roads=[road], wet=True))
```

## A hit by a car

Four things in the same moment: the body takes the speed of the car, bends at the height of the bumper and rolls over the bonnet. The car dips at the front and loses only about 5% of its speed by the hit itself. The rest is braking: 19 m from 50 km/h on a wet road. Wheels leave a wet trace, the lamps shake, the sound is dull and short. The camera shakes after the hit, never before. Show it for a second at most or cut at the hit: often stronger and always safer.

## People are not zombies

| | Person | Zombie |
|---|---|---|
| Speed | 0.8 to 1.9 m/s | 0.2 to 1.0 m/s |
| Steps | Even | Uneven, one leg drags |
| Back and head | Upright, head steady | Leans, head hangs and swings late |
| Reaction | 0.2 to 0.3 s | 0.5 s or more, whole body at once |
| Still | Breathes, blinks, shifts weight | Sways, twitches, no blink |
| The same | Weight, contact, balance, bones | Weight, contact, balance, bones |

In a crowd no two start on the same foot, walk at the same speed or lean the same way.

## Measured

| Repair | Before | After |
|---|---|---|
| Dots on a wet night road | 2.4% of the picture | 0.6%, rings near the camera kept |
| Wheel turning 100 degrees in a picture | Torn | Round with 9 steps |
| Figure hit by a car | 825 to 1,224 crossing faces | 0 |
| Legs of our own made walk | Jumped 164 degrees in one picture | 20 at most |
| Free zombie whose standing foot hung in the air | On the ground in 38% of the pictures | In all |

**Not covered:** fingers that close around small things one by one, cloth that is pulled by a hand, faces. Look at those in close-up or keep them small.
