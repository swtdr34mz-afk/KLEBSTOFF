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

## First listening round (22.12.2026), all fixed
- Clicks when an effect is switched: `Turn` (20 ms) between effect and delayed input in FxProcessor::run; a host that stops calling
  is noticed (reset, fade in over the input). D4WN itself switched hard: its tools/engine_patch.cmake crossfades every insert.
- `Clock` (FxCore.h): the host's position without jitter; engines count with `h.ppq + i * h.beats(sr)`, never with h.bpm alone.
- Tests that were missing: `pad()` (a held, wide chord - drums hide clicks and grit) and jitter in `run()`; `switching` in tools/snapshot.cpp.
- BREITWAND never narrows by itself; GLANZSTUECK has no wave shaper any more; LUFTPUMPE has sixteen points; SCHLUCKAUF cuts with
  crossfades that end on the beat; WACHHUND has a level control instead of a clipper; TIEFGARAGE's sines are pulled more softly.

## Open
- The fixes above are measured, not yet heard by ear.
- Independent final check (plugin-pruefer) before each pack's release.
- With each pack: homepage section D4WN COLLECTION + cards, manuals, P0RT4L (install all), one Discord post per pack.
- D4WN: offer them as insert effects; SCHATTENMANN also as a FOLLOW switch in the channel EQ; FETTNAPF next to spec/channel-assistant.
