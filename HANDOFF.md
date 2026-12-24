# HANDOFF - KLEBSTOFF (and the shared part of the D4WN COLLECTION)

The collection: twenty insert effects, one look, four packs (1 dynamics/amber, 2 EQ/cyan, 3 dirt+bass/red, 4 space+movement/pink).

## State (22.12.2026, evening)
- All twenty are released as 1.0 (Windows, Mac, Linux), on the homepage (#collection), with manuals; one Discord post for all.
- Changes from now on: a normal PR, notes under `## Unreleased`; `test` + `hold` for a version to listen to. Parameter ids and ranges are fixed.
- `fx/` is the master for all twenty and must be identical everywhere: FxCore.h (Spec, Engine, tools, Over4, Split, Guard),
  FxStft.h (spectrum), FxProcessor, FxEditor (knobs, steps, bulbs, presets, PRO), FxCanvas.h (display), FxLayout.h (the one grid).
- A change in fx/: here first, then `design/fxkit/stamp.py <slug> ...` writes it into the other clones (/home/claude/<slug>),
  run their tests, push. `ship.sh` opens the first PR of a new one, `shot.sh`/`pics.sh` make the pictures without building JUCE again.
- The traced pictures: `design/fxkit/assets` (cases L1 - L5, knobs), made by `scene_assets.py`.

## First listening round (22.12.2026), all fixed
- Clicks when an effect is switched: `Turn` (20 ms) between effect and delayed input in FxProcessor::run; a host that stops calling
  is noticed (reset, fade in over the input). D4WN itself switched hard: its tools/engine_patch.cmake crossfades every insert.
- `Clock` (FxCore.h): the host's position without jitter; engines count with `h.ppq + i * h.beats(sr)`, never with h.bpm alone.
- `Rest` (FxCore.h): song stopped = the steps run while something is heard, rest after a bar of silence, begin on step 1 with the first
  sound. In KLEBSTOFF, TUERSTEHER, LUFTPUMPE, SCHLUCKAUF; since 24.12.2026 in the shared part of all twenty.
- Tests that were missing: `pad()` (a held, wide chord - drums hide clicks and grit) and jitter in `run()`; `switching` in tools/snapshot.cpp.
- BREITWAND never narrows by itself; GLANZSTUECK has no wave shaper any more; LUFTPUMPE has sixteen points; SCHLUCKAUF cuts with
  crossfades that end on the beat; WACHHUND has a level control instead of a clipper; TIEFGARAGE's sines are pulled more softly.

## Common change of 24.12.2026 (branch common/ring-on in all twenty)
- `Engine::tail()` (1 s; BANDSALAT 9, TIEFGARAGE and SCHLUCKAUF 10), checked in tests/engine_tests.cpp; PRO follows a loaded state (`built`); `~FxKnob` closes its gesture;
  `Keys` in FxProcessor.h. `Rest` is now in all twenty.

## Open
- The fixes above are measured, not yet heard by ear.
- The independent final check (plugin-pruefer) was skipped for 1.0.
- P0RT4L: one button that installs the whole collection.
- D4WN: SCHATTENMANN also as a FOLLOW switch in the channel EQ; FETTNAPF next to the channel assistant.
- Homepage manuals: tools/manuals/collection.py there (json, pictures, card).
