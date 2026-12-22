# The steps of a rebuilt screen

```json
{
  "app": "my-ui",
  "headline": "A booking in *three* *taps*",
  "camera": "auto",
  "brand": { "name": "Slotted", "accent": "#F0532D" },
  "content": {
    "page": "booking.html",
    "steps": [
      { "do": "tap", "part": "day-11", "at": 1.4 },
      { "do": "show", "part": "times", "at": 1.65 }
    ]
  }
}
```

`part` is a name from the page, a list of names or a name with a star: `bar-*` means every bar, one after the other. `gap` is the time between them. `at` is the second it starts and `for` is how long it takes.

| do | What happens | Extra |
|---|---|---|
| `tap` | A finger or the mouse goes there and presses. The part gives a little | |
| `show` | The part is hidden until then | `how`: `rise`, `fade`, `pop`, `side` |
| `hide` | The part is there from the start and leaves. Use it for the state before, such as an empty list. Give it `display:none` in the page | |
| `change` | The part looks different before this moment, then turns into the look of the screenshot | `before`: css, such as `{ "background-color": "#fff" }` |
| `type` | The words are typed with a cursor | |
| `count` | The number runs up to its real value | `from` |
| `grow` | A bar rises from the ground or fills to the right | `way`: `right` |
| `draw` | A line in an svg is drawn | |
| `scroll` | A long part moves up | `by`: points |
| `read` | Nothing moves. The camera goes there | |

## Notes

- The camera follows taps, typing and `read` by itself with `"camera": "auto"`. Leave it out for a still screen. See the [camera guide](../../app-screens/references/camera.md).
- A screen wider than it is tall sits in a window. A tall one sits in a phone. `"frame": "phone"` or `"window"` in content changes that.
- Any size works: `--format 16:9`, `9:16`, `1:1`, `4:5`, `1200x628`. `--bare` gives only the screen, to place in another film.
- Fonts and pictures in the page are packed into the film. Scripts in the page are left out on purpose.
- To show a second screen, rebuild it as another page and cut between the two films on a tap.
