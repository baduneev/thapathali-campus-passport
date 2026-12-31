# Thapathali Campus Passport

[![Checks](https://github.com/baduneev/thapathali-campus-passport/actions/workflows/checks.yml/badge.svg)](https://github.com/baduneev/thapathali-campus-passport/actions/workflows/checks.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-1c514b.svg)](LICENSE)

Walk through a 3D model of Thapathali Campus in Kathmandu, find ten places and collect a stamp at each one. It runs in a web browser, with nothing to install.

**[Play the game](https://thapathali-campus-exp-nb.vercel.app)**

![The campus gate in the game](src/game/preview.jpg)

> This is an unofficial student project. The campus did not make or endorse it. Sizes and details are approximate, and the insides of buildings are not shown.

## What it does

- Lets you walk, run and look around with a keyboard and mouse, or by touch.
- Has a passport of ten places, each with a clue and a question you can answer by looking around.
- Has a map with directions and a view from above.
- Changes the light from morning to night.
- Draws everything with plain WebGL 2. The page loads no libraries, sets no cookies and sends nothing about the visitor. Stamps are saved only in the visitor's own browser.

| Action | Keyboard and mouse | Touch |
|---|---|---|
| Walk | `W` `A` `S` `D` or arrow keys | Left pad |
| Look | Drag | Drag the scene |
| Run | Hold `Shift` | Push the pad to its edge |
| Jump over a planter | `Space` | Jump button |
| Places and map | `M` | Places button |
| Passport | `P` | Passport button |

## Build it yourself

You need [Python](https://www.python.org/downloads/) 3.11 and [Node.js](https://nodejs.org) 22 or newer.

```sh
git clone https://github.com/baduneev/thapathali-campus-passport.git
cd thapathali-campus-passport
python -m pip install -r requirements.txt
python build.py
node tools/serve.js
```

Then open <http://127.0.0.1:8000>. The build takes about a minute.

A [virtual environment](https://docs.python.org/3/library/venv.html) keeps these packages apart from your other projects. On Linux, install the sign fonts first: `sudo apt install fonts-liberation fonts-noto-core libfribidi0`.

## How the project is arranged

| Folder | What is in it |
|---|---|
| [`src/campus`](src/campus) | The 3D model, written in Python: `buildings`, `grounds`, `art` and shared `core` tools |
| [`src/walk`](src/walk) | Walking, walls, light and materials |
| [`src/game`](src/game) | The passport game and its page |
| [`assets`](assets) | Surface pictures and visibility lists |
| [`tests`](tests) | Checks for walking, the page and the game |
| [`tools`](tools) | Local server, privacy check and speed tools |
| [`docs`](docs) | [How it works](docs/ARCHITECTURE.md), [changing the model](docs/MODELLING.md) and [publishing](docs/PUBLISHING.md) |

## Help improve it

Corrections from people who know the campus are especially useful, and you don't need to write code to [report one](https://github.com/baduneev/thapathali-campus-passport/issues/new/choose). [CONTRIBUTING.md](CONTRIBUTING.md) explains how to report a mistake, set up the project and send a change.

Please don't attach recordings, or photos that show people or number plates.

## Known limits

- Distances come from a campus plan and photos, not from a survey. One plan unit is taken as about 0.16 m.
- Every door is an entrance only. You can't go inside the buildings.
- Tested in Chrome and Edge on Windows, and at phone and tablet sizes with simulated touch. Firefox, Safari and real phones still need testing.

## Licence

The code and the model are under the [MIT licence](LICENSE). The campus name, emblem, statues and wall paintings belong to others and are not covered. See [NOTICE.md](NOTICE.md).
