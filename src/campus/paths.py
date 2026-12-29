"""Where the build reads and writes."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXTURES = ROOT / 'assets/textures'          # surface patches, picture sheet and statue
VISIBILITY = ROOT / 'assets/visibility'      # what can be seen from each square of ground, made by tools/survey.js
MODEL = ROOT / 'build/model'                 # the campus geometry
WALK = ROOT / 'build/walk'                   # collision data and the offline walk
GAME = ROOT / 'dist/campus-passport'         # the public game
