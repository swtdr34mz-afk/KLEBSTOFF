# FX series: panel design

One look for all 20 insert effects, taken from D4WN (Blade Runner / vintage cyberpunk). Rendered in 3D, so the parts can
be cut into sprites the way HEULSUSE does it.

- `spec.py`: one line per plugin (layout, light colour, metal, knobs, controls)
- `win.py`: the picture behind the glass of each plugin (cairo), then the CRT pass
- `scene.py <slug> <samples> <percent>`: the panel (Blender as a Python module, Cycles)
- `post.py [slug]`: glow, ? and Ko-fi buttons, maker's tag
- `panels/`: the approved-for-review pictures

Run in this folder: `pip install bpy cairocffi opencv-python-headless scipy`, install `fonts/` for the user,
`mkdir win out; python3 win.py; python3 scene.py klebstoff 28 72; python3 post.py klebstoff`. About a minute a panel on 2 cores.

Light colours: dynamics amber (ffa726), EQ and harmonics cyan (2fe0ff), dirt and bass red (ff4128), space and movement
pink (ff3fb4). One light colour per plugin. Names in Chakra Petch, one letter as a neon tube.
