# HANDOFF - KLEBSTOFF (and the shared part of the D4WN COLLECTION)

The collection: twenty insert effects, one look, four packs (1 dynamics/amber, 2 EQ/cyan, 3 dirt+bass/red, 4 space+movement/pink).
Each pack gets ONE Discord post ("D4WN COLLECTION 1/4" ...), its own section on the homepage and an "install all" in P0RT4L.

## State (22.12.2026)
- All twenty are built: each repo has PR #1 (branch v1) with the labels hold + test: a Windows build to listen to.
  Release of a pack: when the sound is approved, take `test` off, then `hold`, set `mac` - merge and release 1.0 follow.
- `fx/` is the master for all twenty and must be identical everywhere: FxCore.h (Spec, Engine, tools, Over4, Split, Guard),
  FxStft.h (spectrum), FxProcessor, FxEditor (knobs, steps, bulbs, presets, PRO), FxCanvas.h (display), FxLayout.h (the one grid).
- A change in fx/: here first, then `design/fxkit/stamp.py <slug> ...` writes it into the other clones (/home/claude/<slug>),
  run their tests, push. `ship.sh` opens the first PR of a new one, `shot.sh`/`pics.sh` make the pictures without building JUCE again.
- The traced pictures: `design/fxkit/assets` (cases L1 - L5, knobs), made by `scene_assets.py`.

## Open
- Only measured with test signals so far: no real music, no real DAW, nothing tried by hand on Windows or the Mac.
- Independent final check (plugin-pruefer) before each pack's release.
- With each pack: homepage section D4WN COLLECTION + cards, manuals, P0RT4L (install all), one Discord post per pack.
- D4WN: offer them as insert effects; SCHATTENMANN also as a FOLLOW switch in the channel EQ; FETTNAPF next to spec/channel-assistant.
