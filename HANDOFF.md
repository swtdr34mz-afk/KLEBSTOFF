# HANDOFF - KLEBSTOFF (and the shared part of the D4WN COLLECTION)

The collection: twenty insert effects, one look, four packs (1 dynamics/amber, 2 EQ/cyan, 3 dirt+bass/red, 4 space+movement/pink).
Each pack gets ONE Discord post ("D4WN COLLECTION 1/4" ...), its own section on the homepage and an "install all" in P0RT4L.

## State
- v1 is in the first PR (labels hold + test: Windows build to listen to). Release when the sound is approved: take `hold`
  and `test` off, set `mac`.
- `fx/` is the master for all twenty: FxCore.h (Spec, Engine, tools, Guard), FxProcessor, FxEditor, FxCanvas.h (display),
  FxLayout.h (the one grid). `design/fxkit/stamp.py <slug>` writes the shared part, the workflows and the pictures into a repo.
- The traced pictures: `design/fxkit/scene_assets.py` (needs the design workshop of HEULSUSE), knobs turn by 6/8 pictures.

## Open
- Not tried in a real DAW, on Windows or the Mac by hand; no real mixes listened to yet.
- Homepage card, manual, P0RT4L entry, D4WN: with the pack's release.
