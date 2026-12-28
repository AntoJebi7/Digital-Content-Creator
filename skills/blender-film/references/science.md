# The real world: physics, chemistry, biology, maths

Nobody will say "the momentum is wrong". They say "it looks fake". So look it up before you build, for the exact thing in this film. A dream, a cartoon or slow motion may break a rule on purpose. Then write it in the plan.

## Before the first object: a fact sheet

Ten lines in the plan, for everything that appears:

1. **What is it really?** Size, weight, material, age.
2. **How does it move?** Speed, how it starts, how it stops, what it cannot do.
3. **What pushes it?** Nothing moves by itself. Name the force.
4. **What does it touch?** Every contact changes both sides.
5. **What does it do to its surroundings?** Splash, dust, print, shadow, reflection, sound, warmth.
6. **What is it made of?** What water, fire, cold and time do to it.
7. **Is it alive?** Then it breathes, blinks, looks, balances and gets tired.
8. **Where and when?** Place, season, hour, weather. All shots must agree.
9. **Do the numbers fit?** Speed times time is the way. Is the road that long?
10. **What do we break on purpose?**

Not sure about a number? Search for it. Do not guess.

## Physics

| Point | Usual value | Looks wrong when | Found by |
|---|---|---|---|
| Falling | 9.81 m/s². From 1 m 0.45 s, 5 m 1.0 s, 20 m 2.0 s. Moon 1.62, Mars 3.7 | It sinks at an even speed | `motion.falls` |
| Weight | Heavy things start late and stop late | Starts and stops at once | `motion.person`, `motion.car` |
| Momentum | A car of 1,500 kg hits a body of 75 kg: the car loses about 5% of its speed, the body gets almost all of the car's | The car stops or the body stands | `character.hit`, eyes |
| Solid bodies | Two things are never in the same place | Hand in the wall, body in the car | `hands.clash`, `qa.py` 37, 43, 70 |
| Friction | Standing feet and rolling tyres do not slide | Skating, drifting | `character.check`, `motion.car` |
| Balance | The centre of the body is above the feet or the body falls | Leans and does not fall | `motion.person` |
| Wheels | Turns = way / (6.28 x radius). A car wheel turns about once in 2 m | Wheel stands, spins or tears | `motion.car`, `blocks.smooth_spin` |
| Braking | 8 m/s² dry, 5 wet. From 50 km/h 12 m dry, 19 m wet, without the time to react | Stops on the spot, glides on | `motion.car` |
| Bends | Speed² / radius below 7 m/s² dry, 4.5 wet. The car leans outwards | Turns like on rails | eyes |
| Size and time | Twice as tall swings and falls 1.4 times as slow | Giant moves like a mouse | eyes |
| Pendulum | 1 m long: 2.0 s there and back | Sign swings nervously | eyes |
| Rain and snow | Drops 4 to 9 m/s, snow 1 to 2 m/s. Wind tilts all of them alike | Rain falls slowly, each drop its own way | eyes |
| Water | Finds the lowest place, lies flat, rings run outwards. Drops form threads and balls, not eggs that hang | Red or blue blobs in the air | eyes |
| Cloth and hair | Follow late, swing over, come to rest | Move as one with the body | eyes |
| Sound | 343 m/s: thunder comes 3 s later for each kilometre | Bang and flash together, far away | `qa_frames --hits` |

## Light

| Point | Usual value | Looks wrong when |
|---|---|---|
| Distance | Twice as far, a quarter of the light | A lamp lights a whole street evenly |
| Colour | Candle 1,900 K, bulb 2,700, noon sun 5,500, shade 7,500 | Blue candle, orange noon |
| Shadow length | Height / tan(sun height). At 45 degrees as long as the thing is tall | Low sun and short shadow |
| Edge of shadows | Small or far lamp hard, large or near lamp soft. Sharp at the foot, softer further away | The same edge everywhere |
| Bending of light | Water 1.33, glass 1.5, diamond 2.42 | Glass like air |
| Mirror | Same angle in and out. Flat angle: even dull ground shines | Wet road shows another lamp |
| Moon | The lit side points to the sun, about half a degree wide, as is the sun | Huge moon at a wrong angle |
| Haze | Far things paler and bluer | Mountains as sharp as the hand |

## Chemistry

| Point | True | Looks wrong when |
|---|---|---|
| Fire | Needs fuel, air and heat. Wood burns yellow to orange, clean gas blue. Flames flicker up and become smoke | Fire on bare stone, under water, without smoke or glow on its surroundings |
| After the fire | Wood turns black, then grey ash. Paper curls. Metal glows from dark red to yellow | Clean wood beside flames |
| Smoke and steam | Soot is dark. Steam is white, gone after a short way. Both rise while warm | Grey steam from tea |
| Explosion | Flash, then pressure and pieces, then smoke that rises, then dust that falls | Only a ball of fire |
| Water | Boils at 100, freezes at 0 degrees. Ice floats, one tenth looks out | Ice on the bottom |
| Breath | Seen only in cold and damp air | Breath clouds on a summer day |
| Rust and age | Iron rusts brown where water stays. Copper turns green. Silver goes black. Gold and glass stay | Rusty aluminium, dirt spread evenly |
| Oil and water | Oil floats, in thin colours on wet roads | They mix |
| Wet things | Stone, soil and cloth get darker and shine more | Rain and dry ground |
| Blood | Red when fresh, brown when dry. Runs down, soaks into cloth | Bright red after an hour |

## Biology

| Point | Usual value | Looks wrong when | Found by |
|---|---|---|---|
| Breath | 12 to 20 a minute, 40 after running | Statue | `character.life`, `character.alive` |
| Eyes | Blink 15 to 20 times a minute, 0.1 to 0.4 s. The eyes go first, then the head, then the body | Stares, turns like a turret | eyes |
| Reaction | 0.2 to 0.3 s after something happens | Ducks before the bang | eyes |
| Joints | Knees and elbows bend one way, up to about 140 degrees | Knee folds backwards | `character.check`, `qa.py` 35, 44 |
| Whole body | A reach starts in the feet and hips, then back, shoulder, arm, hand | Only the arm moves | `motion.person`, `motion.follow` |
| Walk | 1.2 to 1.5 m/s, about 110 steps a minute, the arm swings with the other leg | Glides, robot | `character.life`, `motion.person` |
| Proportion | Adult 7.5 heads tall, small child 5 | Child as a small adult | eyes |
| Four legs | Walk: left hind, left front, right hind, right front | Both front legs together | eyes |
| Age and state | Old, hurt, tired, afraid: shorter steps, other rhythm | All move alike | eyes |
| Zombie | A dead body with weak control: slow, uneven, one leg drags, late reactions, no blinking. Still heavy and still touching the ground | Floats, stands, copies of one another | `character.walk(zombie=True)`, `character.check` |
| Plants | Grow to the light, thicker near water, right for place and season. Leaves move first, trunks last | Palm in a pine wood, whole tree bends | eyes |

## Maths

| Point | Rule | Looks wrong when | Found by |
|---|---|---|---|
| Way, speed, time | Way = speed x time. A drive of 8 s at 10 m/s needs 80 m of road | The road ends | `motion.car`, `world.road` |
| Real sizes | Door 2.0 m, step 17 cm, table 75 cm, car 4.5 m, road lane 3 to 3.5 m | House like a toy | `qa.py` 74, 68 |
| Loop | First and last picture meet in place, direction and speed | A jerk | `qa_frames --loop` |
| Blur | Half of the time of one picture. Turning things need steps of at most 6 degrees | Torn wheel | `qa.py` 82 |
| Chance | Nature never repeats at an even distance: change size, turn and gap | Trees in rows, twins | eyes |
| Numbers on screen | Parts add up to 100%, bars start at zero, clock and date agree in all shots | Chart that lies | eyes |
| Perspective | All level lines meet on the height of the eye | Text or picture that does not sit on its wall | eyes |
| Gears and belts | Half as many teeth, twice as fast, the other way round | Wheels fight each other | eyes |

## Order of cause and effect

Look at each cut and ask: what happened just before and what must be different now? The door was open. The ground was wet. He held the cup in the left hand. The car came from the right, so there is a road on the right.

*Found by eyes* is not a weaker word for "skip". Go through those lines with the still pictures, one by one. The values are common rounded values for planning a film, not for building a bridge.
