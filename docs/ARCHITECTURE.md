# How it works

`python build.py` runs four stages. Each one reads files made by the stage before it.

```mermaid
flowchart LR
  A[src/campus<br>model] -->|build/model| B[src/walk/world.py<br>walls and places]
  B -->|build/walk/world.json| C[src/walk/build.py<br>offline walk]
  B -->|build/walk/world.json| D[src/game/build.py<br>public game]
  A -->|build/model| C
  A -->|build/model| D
  E[assets] --> C
  E --> D
  D --> F[dist/campus-passport]
```

| Stage | Command | Result |
|---|---|---|
| Model | `python build.py model` | `build/model/display.npz` with points, triangles and colours |
| World | `python build.py world` | `build/walk/world.json` with solid shapes, steps, places and doors |
| Walk | `python build.py walk` | `build/walk/index.html`, one offline page for checking the model |
| Game | `python build.py game` | `dist/campus-passport`, the public game |
| Export | `python build.py glb` | `build/model/campus.glb` for Blender and other 3D programs. Not part of the normal build |

## The model: `src/campus`

- `build.py` places every building and calls the modules that draw it.
- `core/primitives.py` has the drawing calls, such as `box`, `disk`, `line`, `surface` and `block`. They add shapes to one shared list.
- `core/settle.py` moves overlapping surfaces apart by a hair, so they don't flicker.
- `core/lettering.py` turns sign text into flat shapes.
- `buildings`, `grounds` and `art` hold one module per place.

Positions are in **plan units**: `x` runs right on the campus plan, `z` runs down, and `y` is up. One unit is about 0.16 m, which nobody has measured on site. In the saved files, a position is `([x, y, z] - [759, 0, 512]) / 665`.

## Walking: `src/walk`

- `world.py` draws the model again and records the calls. Anything tall enough becomes a solid shape. It then proves that each listed place can be reached on foot.
- `core.js` moves the walker, slides along walls, climbs steps and stops at doors. It has no browser code, so Node can test it.
- `look.js` draws the realistic picture: light, shadows, sky and surface patterns.
- `materials.py` picks a surface for each point from its group and colour. Group names matter here.
- `walk.html` is the page itself.

## The game: `src/game`

`build.py` takes the offline walk and changes it into the game. It replaces exact pieces of `walk.html` and `look.js`, and stops with a message if a piece is no longer there. When that happens after your edit, update the matching `swap` or `cut` line.

- `game.js` has the ten stops, stamps, questions and timer.
- `load.js` fetches the model while the title screen shows.
- `view.js` and `draw.js` skip whatever can't be seen.
- `pace.js` lowers the resolution for a moment when the graphics chip falls behind.
- `return.js` brings the visitor back to the same spot when a phone stops the page's graphics.
- `screen.js` handles the picture buffers.

The build also refuses to publish certain words, such as restroom labels and maintenance notes.

### Visibility lists

Buildings hide most of the campus. `assets/visibility` lists what can be seen from each square of ground, so the game draws only that. The lists fit one exact model. If the model changes, the build says so and the game draws everything: it looks right, but runs slower. See [publishing](PUBLISHING.md) for how to make new lists.

Signs are traced from the fonts on your computer, so a build on another system can differ slightly from the published one. That also counts as a changed model.
