# Action films in Blender: fights, cars, people

Lessons from a two minute film with a night drive, a house, a phone, a computer and a fight with six people. Rendered with EEVEE in Blender 5.3 on a GTX 1650 with 4 GB.

## Plan before building

- **Write who wants what in one line per shot.** A picture without a reason goes.
- **Put every cut and every hit on the beat first.** Keep the times in one JSON file that the scenes, the screens and the sound all read. Then a change happens in one place.
- **Do not start or stop suddenly.** Open with a quiet place and small credits. End on the strongest picture, then black.
- **Spread the messages.** One message at a time, at least two seconds each, where it changes what the viewer expects. Five messages at once are noise.
- **A twist needs a clue.** Show the clue earlier in a corner, then the camera goes close to it.
- **Ask who stands where and why.** Equal people stand in one flat row at the same distance and size. One in front with others behind looks like a boss with guards.

## Camera

| Need | Do this |
|---|---|
| A hit nobody could follow | Slow the clock for about half a second around the hit. Full speed before and after |
| A hit without weight | Silence of .05 s before it, a low thump on it, the camera shakes only after it |
| A small thing that matters, such as a number plate, a message or a finger | Its own close shot, at least 1.2 s after the camera has settled |
| A face that must stay hidden | Camera behind the shoulder, the head turned to the enemy, nothing that reflects in front. Check every shot at full size |
| A kill for each person | Same length for each: ready, strike, result. Another angle and another light colour for each |
| Speed | A low camera, close things passing, long blur on the road. The car itself stays sharp |

Never let motion blur run over a cut. Render each shot in its own run or switch the blur off for the first and last frame.

## People that do not look like robots

- Use scanned or modelled people with **recorded movement** and change only the arms. Microsoft Rocketbox has 115 people with an MIT licence and motion files. Check the licence of anything else on its own page.
- Place the weapon first, then reach for it: wrist to the grip, elbow slightly out, fingers closed around the handle. Bend all three finger joints and turn the thumb the other way.
- Give each person another stance, lean, delay and breathing. Two people that move in the same frame look copied.
- When you pose the same bones again and again, set their scale back to 1 each time. It grows without any warning until something huge covers the scene.
- Cloth: roughness above .9 and almost no shine. The default looks like plastic.
- Never put the face of a real person on an armed figure without their clear yes.

## Car at night

- Head lights: a narrow bright beam, a wide weak one and a visible lamp. Slightly blue white, 5500 to 6500 K.
- Light in the fog gets a **low** volume value (about .08). A high one shows a pattern close to the lamp.
- Tail lamps glow and also light the road behind. Brake lights are about three times as bright.
- The plate needs its own small lamp. Raised metal letters on a dark plate read well. A flat white plate looks pasted on.
- Exhaust fire: two short cones that change length every frame, a weak orange light with almost no shine on the paint, only when the driver pushes the pedal, together with a pop in the sound.
- Wet roads mirror every lamp you add. White balls or patches on the road mean the light itself is mirrored: set its specular to 0 and let the glass of the lamp model make the reflection.
- A hard edge on the pool of light comes from a lamp that is too small. A radius of .3 to .4 m gives a soft edge.
- A dark person in head lights is a black shape. Add a cool light from behind and a weak warm one from the front, both outside the picture.

## Letters

Small, wide spacing, one plain narrow typeface. A title about half as wide as the picture is large enough. Letters in the scene must be lit from the front: gold on dark is not readable.

## Rendering through the night

1. Test two or three stills of every shot at a small size. Look at each one.
2. Compare 6, 8 and 12 samples on your own scene. In this film 6 looked the same as 12 and took half the time.
3. Render at 960x540 and enlarge at the end if the card is small. Fog, rain and blur hide it. Text and screens are added at full size.
4. **One render at a time.** A second Blender on the same card gives black pictures or missing shadows and no clear error.
5. Skip pictures that exist, so the run goes on after a stop. Afterwards look for bad ones:

   ```bash
   python <skill>/blender/check_frames.py film/out --from 1 --to 720 --delete
   ```

6. Start the shots that others need first, such as a clip that is shown on a screen in the room.

The script only finds black or broken pictures. It does not see a notebook that lies on the phone, a lamp mirrored over a face or a body part that is only half there. So:

- After **every** change to a set, render one picture of each shot in that set again, also the close-ups you had already approved.
- Look at each finished shot at the start, the middle and the end before the next one is done. A repair is cheap the same hour.
- Test a repair in one or two pictures before you render the whole shot. The first guess about the cause can be wrong.
- Screens in a room: set the specular of the glass to 0, or a lamp sits on the text.

Measure which light costs the time before you lower the quality. Moon shadows took about half of each frame here. Keep shadows only for the lights where the shadow is seen in that shot.

## Sound of a fight

Every weapon has three sounds: the start (bolt, blade out, swing), the strike on the exact frame and the result (body, fall). Put a low thump under the strike. Lower the music by about 3 dB for .2 s. Free recordings are in [sound-and-assets](../../sound-and-assets/SKILL.md).
