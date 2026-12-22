"""CHANGES.md and HANDOFF.md of a new plugin"""
import sys
N={
'blutdruck':('a fast FET compressor',['The needle of a pressure gauge shows the gain reduction, a heartbeat beats with the hits','INPUT drives the sound into it, ratios from 4:1 to 20:1 and ALL IN, attack from 0.02 ms','GRIT: the dirt of the transistors, without aliasing']),
'schlafwagen':('a slow opto compressor with a tube',['One knob, PEAK REDUCTION, and a city passing by the train window','The light cell forgets in two steps and remembers how long it was bright: MEMORY sets how long','COMP or LIMIT, EMPHASIS for sharp voices, TUBE for warmth']),
'gewaltenteilung':('a three-band compressor',['Three pillars: loud parts go down, quiet parts come up, in every band','DEPTH scales the gain instead of mixing in the dry sound, so nothing is cancelled between the bands','Never lifts the noise floor']),
'faustschlag':('a transient designer',['PUNCH for the hit, SUSTAIN for the tail, at any level and without a threshold','FOCUS: it only listens above a frequency you choose','CLIP catches the new peaks']),
'endstation':('a true peak limiter with a clipper and a loudness meter',['A departure board shows the loudness (LUFS) and the true peak, the train is the level','Nothing passes the ceiling, not even between the samples','CLIP before the limiter, LOOKAHEAD, LINK and DITHER for the last bounce']),
}
def go(s):
    F=next(l for l in open(f'/home/claude/{s}/CMakeLists.txt') if l.startswith('set(FX_FILE')).split('"')[1]; w,l=N[s]
    open(f'/home/claude/{s}/CHANGES.md','w').write(f'# Changes\n\n## Unreleased\n- The first version of {F}, {w} [major]\n'+''.join(f'- {x}\n' for x in l)+'- PRO shows every control; three SIGNATURE sounds to learn from\n')
    open(f'/home/claude/{s}/HANDOFF.md','w').write(f'''# HANDOFF - {F}

One of the twenty effects of the D4WN COLLECTION. The plan for all of them, the shared code (`fx/`) and the tools: KLEBSTOFF's HANDOFF.md.

## State
- v1 is in the first PR (labels hold + test: Windows build to listen to). When the sound is approved: take `hold` and
  `test` off, set `mac`; the release 1.0 follows by itself.

## Open
- Not tried in a real DAW or on the Mac by hand; only measured with test signals, no real music yet.
- Homepage card, manual, P0RT4L entry, D4WN: with the pack's release.
''')
    return f'{F} 1.0: {w}'
if __name__=='__main__': print(go(sys.argv[1]))
