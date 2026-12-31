# Photoreal things and vehicle films

For a car, a bike, a machine or any hard object that must look filmed. The first part is a list of words with their job. The second part is the order of work. The third part is what went wrong in real films and how to see it early.

**Priority when things collide:** the realism of the subject first, the place second, effects last.

## The seven that change the most

True size, bevels, a real sky picture as light, roughness with flaws, Cycles, AgX and depth of field. Get these right before any other word on this page.

## Words and what they do

| Word | What the viewer gets | Set it like this |
|---|---|---|
| Real scale | Right shadows, blur and depth | Compare the length with the data sheet, apply the scale, tyres exactly at height 0 |
| Bevel, weighted normals | Edges catch a thin line of light | 1 to 3 mm on a car body, harden normals |
| Small asymmetry | It was built by people | Turn, shift or scale repeated parts by 1% |
| Photogrammetry, scans | Rocks, bark, ground with true detail | Free CC0 scans, see [assets.md](assets.md) |
| Adaptive subdivision, displacement | Real depth in ground near the lens | Only close to the camera, bump further away |
| Base colour | Colour without light in it | No painted shadows, no pure black, no pure white |
| Non-Color | Right shine and relief | For roughness, metal and normal pictures, always |
| IOR | Glass and water bend light correctly | Glass 1.45 to 1.52, water 1.33 |
| Coat | Car paint, varnish, wet stone | Coat weight 1, roughness .02 to .06 over a rougher base |
| Flakes | Metallic paint | So weak that you only see them in a close-up |
| Anisotropic | Brushed metal, brake discs | Along the turning direction |
| Thin film | Oil, soap, coated lenses | A hint of colour at flat angles |
| Subsurface scattering | Skin, wax, leaves | Small radius, true size |
| Texel density | No part is sharper than its neighbour | Same picture points per metre on parts seen together |
| Anti-tiling | Ground without a visible pattern | Mix the same picture at two sizes and turns through a soft noise |
| Edge wear, cavity dirt | Age | Dust in the joints, bright metal on the corners, less than you think |
| Smudges, fingerprints, dust | Not plastic any more | In the roughness, not in the colour |
| Decals | Names and numbers on the body | Project from the side and check each gap between parts |
| Blackbody, kelvin | Believable lamp colours | Low sun 3500 to 4600, noon 5500, cloudy 6500 |
| IES | A lamp with its true cone on the wall | Free profile files from lamp makers |
| Area lights for reflections | Long clean lines along the body | Hidden from the camera, never the only light |
| Light linking | A card that only the chrome sees | Receiver collection in Blender 4 and newer |
| Caustics | Bright patterns behind glass and water | Off by default, they cost much and flicker |
| Focal length | Weight and calm | 35 to 85 mm, 24 to 28 only for a camera fixed to the body |
| F-stop | Depth of field like a real lens | 2.8 for details, 4 to 5.6 for the whole car, focus locked on it |
| 180 degree shutter | Natural blur | Shutter .5 at the film's own frame rate |
| Indirect clamp | No white dots | About 10 |
| Bounces | Light inside lamps and glass | 6 is often enough, 12 when many layers of glass lie behind each other |
| 16 or 32 bit EXR | Room for grading | When the grade is strong. For mild work PNG is fine |
| Glare, grain, vignette, lens colour edges | One camera filmed it | Each so weak that you only notice it when it is switched off |

## From what the user sees to the repair

| They say | Look here first |
|---|---|
| Looks like plastic | Roughness has no variation, no flaws, wrong IOR |
| Looks like a toy | Scale is wrong or the blur behind it is too strong |
| Looks flat | No edge light, weak main light |
| It floats | Contact shadow, height above the ground |
| Too sharp, computer made | Bevels with weighted normals |
| The ground repeats | Anti-tiling |
| White dots, shimmer | Clamp, more samples, a moving pattern smaller than a pixel |
| Surfaces flash | Two faces in the same place |
| Black patches | Normals |
| Moves like a robot | Easing, weight, parts that follow a little later |
| Highlights burnt | AgX, lower exposure |
| Empty behind it | Three layers of depth with haze |

**When they name one fault, change only that.** Camera, light and other materials stay as they are. Show the new still. For "make it more real" put the still beside a real photo, list the five things that look most fake in order and repair them one by one.

The same work as prompts to fill in: [blender-realistic-video.md](../../../docs/prompts/blender-realistic-video.md).

## Order of work

0. **Look at the computer.** Blender version, card, its memory, free disk space. Time one picture and tell the total before building something it cannot carry.

1. **Clean the model.** Keep an untouched copy. Fix flipped and double faces, surfaces that lie in each other and missing pictures. Each wheel is its own part with its origin in the hub. **Brake calipers do not turn.** One control moves everything.
2. **Materials.** Tyres dark grey and rough, never black. Carbon with a fine weave under coat. Lamps with lens, reflector and light inside. Then dust, brake dust and smudges.
3. **Place and light.** One sky picture and one sun from the same side. A real contact shadow. No empty horizon and nothing that floats.
4. **Movement.** Wheel turn in radians is the distance divided by the tyre radius. Front wheels steer in bends. A little spring travel, a little roll. The camera never goes through a thing.
5. **Storyboard.** One still for each shot, the whole film on one page. Wait for a yes.
6. **Small preview with the song.** A third of the size, few samples, every picture. Wait for a yes.
7. **Final render** as single pictures with a new seed for each, never straight to MP4. Look at the first, middle and last picture of each shot. Make only the bad ones again.
8. **Say what is not perfect.** List what was checked and what is still weak.

Save a new version of the scene after each step. Keep one file for each place and link the same car into all of them. When a step fails twice, stop and offer two ways. Never swap it quietly for something simpler. Ask before a large download.

## Cut on the song

Measure the tempo. `frames per beat = frame rate x 60 / beats per minute`. A cut lies on `round(beat x frames per beat)`, always counted from the start so the rounding does not add up. Test: 97.5 beats at 30 pictures a second gives 18.46 pictures for one beat, twelve bars end on picture 886.

Everything sudden sits on a beat: cut, click, lamp, flash. Muffle and lower the song before the big moment and open it exactly there.

## Shots that work for vehicles

| Shot | How |
|---|---|
| Grey model with thin lines | Same camera, same pictures as the finished one, so both can be cut into each other |
| A wheel builds itself | Tyre alone, disc and caliper drop in, rim locks on the beat. The car stands on jacks |
| Grey turns real | One value, the distance from the car, drives every material. A glowing edge runs along it and really lights the room. Car first, then floor, then walls |
| Details with whips | One or two beats each, dark, one bright line that slides over the paint. The camera leaves to one side and enters from the same direction |
| Lamps on | Dark front view, light on a beat. The lamps must also light the floor |
| Low front, wheel, body camera, rear | One bar each on the road, all with the car sharp and the world blurred |
| Fixed camera on an empty wet street | Lights far away, the car flies past, leaves and water follow its wind and come down slowly |
| Glitch | 6 to 8 pictures, only in the edit |

Leaves in the wind: calculate each one from the time since the car went by. Then every picture can be made alone and nothing jumps.

## Faults we had and how to see them early

| Seen | Cause | Repair |
|---|---|---|
| The whole car was smeared although the camera drove with it | Camera keys were curved and car keys straight, so both drifted apart inside one picture | Set all keys to linear after the last one is written |
| The car turned back into the grey model after 99 metres | The value for "all real" was a distance and the car drove further | Use a huge number for finished shots. Test the last picture of each shot |
| It drove on the wrong side of the line | Left and right were taken from the picture | Work out the lane from the driving direction |
| The forest stood still while the car drove | It was the sky picture | Near and middle trees must be real. The camera sees plain sky, the picture only gives light |
| Pale pink trees | Mist was also drawn on the clear parts of the leaf cards | Multiply mist by the leaf's own mask |
| Loose twigs stood as trees | A plant file also holds its parts | List names and sizes first, take the whole plant in a light version |
| Forest too dark, then too grey | Only one of sky, mist and brightness was changed at a time by large steps | Clear air, strong sun, weak sky light, then brightness last |
| Number plate looked stuck on | Bright, too large and flat in front of a round bumper | Smaller, dark, bolted on a holder, capitals as on real plates. Almost flat: a strong curve looks bent |
| A car hung in the air with a wheel off | Nobody asked what holds it | Show the jacks |
| Chrome was black | Nothing bright stood in front of it | A large card that only the metal sees |
| Slick tyres on a wet street | Text on the tyre did not fit the weather | Read every word on the model once |

## Time, measured

On a card with 4 GB one wide road picture at 60% of full HD with 40 samples took 30 to 40 seconds with 520 trees as copies. The same shot at 36% with 14 samples took about 5. A closed hall was three times quicker. Measure one picture of each place before you promise a time.
