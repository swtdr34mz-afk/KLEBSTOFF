"""CHANGES.md and HANDOFF.md of a new plugin"""
import sys
N={
'blutdruck':('a fast FET compressor',['The needle of a pressure gauge shows the gain reduction, a heartbeat beats with the hits','INPUT drives the sound into it, ratios from 4:1 to 20:1 and ALL IN, attack from 0.02 ms','GRIT: the dirt of the transistors, without aliasing']),
'schlafwagen':('a slow opto compressor with a tube',['One knob, PEAK REDUCTION, and a city passing by the train window','The light cell forgets in two steps and remembers how long it was bright: MEMORY sets how long','COMP or LIMIT, EMPHASIS for sharp voices, TUBE for warmth']),
'gewaltenteilung':('a three-band compressor',['Three pillars: loud parts go down, quiet parts come up, in every band','DEPTH scales the gain instead of mixing in the dry sound, so nothing is cancelled between the bands','Never lifts the noise floor']),
'faustschlag':('a transient designer',['PUNCH for the hit, SUSTAIN for the tail, at any level and without a threshold','FOCUS: it only listens above a frequency you choose','CLIP catches the new peaks']),
'endstation':('a true peak limiter with a clipper and a loudness meter',['A departure board shows the loudness (LUFS) and the true peak, the train is the level','Nothing passes the ceiling, not even between the samples','CLIP before the limiter, LOOKAHEAD, LINK and DITHER for the last bounce']),
'hellseher':('an equalizer that listens',['Forty bands watch each other: RECOVER lifts what is buried, TAME takes back what sticks out','A crystal ball shows what it hears and what it changes right now','The loudness stays the same while it works']),
'zahnarzt':('a resonance suppressor with a de-esser',['Drills come down on the peaks that hurt and take exactly them off','FOCUS LOW and HIGH protect the rest, SHARPNESS decides what counts as a peak','DE-ESS measures the s against the voice below it']),
'schattenmann':('an EQ band that follows the note',['It hears the pitch itself, or takes it from MIDI','HARMONIC: the fundamental or its 2nd to 6th harmonic','When it is not sure, the band stays put and fades out instead of jumping around']),
'glanzstueck':('an exciter',['New harmonics for warmth, presence and air, a diamond that sparkles the more you add','Every band is measured against its own level: quiet parts shine as much as loud ones','The original signal itself is never changed']),
'fettnapf':('an input channel that makes everything bigger',['Two tubes glow with the load; FAT drives tube, iron, low bump and air together','The lowest octave never touches the tube: a sub stays a sub','CUT in front of everything']),
'bandsalat':('a tape machine on its last legs',['WOW, FLUTTER and DROPOUTS: the tangle on the display is what you hear','AGE makes it dull and thin, CRUNCH drives it','HISS stops when the music stops']),
'wachhund':('a resonant filter bank that follows the sound',['Three filters side by side, the teeth on the display are longest where they are tuned to','FOLLOW moves them with the level, up or down; the eyes open with it','BITE: resonance and dirt together']),
'tiefgarage':('a sub generator',['Clean sines one and two octaves below the note, locked to it without clicks','DRIVE makes the sub heard on small speakers, DECAY lets it ring','MONO BELOW keeps the low end in the middle']),
'tuersteher':('a gate with a rhythm',['Sixteen steps in time with the song open the door; the bouncer lets in only what is loud enough','Click the steps or paint over them, SWING and RATE from 1/4 to 1/32','FLOOR: what is still heard through the closed door']),
'breitwand':('stereo width for four bands',['The bands on a cinema screen, as wide as they are heard','Above 100 % even a mono sound gets sides, and they cancel exactly in mono','LOW starts at 0 %: the bass stays in the middle']),
'doppelgaenger':('an ensemble chorus',['DOUBLE brings in up to four more players on each side','Every player wavers in his own way, DRIFT makes them human','LOW CUT keeps the bass firm']),
'karussell':('a phaser and a flanger on one merry-go-round',['Each with its own speed and depth, both can run at once','The middle of the display shows the notches they cut at this moment','FEEDBACK from hollow to metallic']),
'luftpumpe':('a volume shaper',['The pump of a sidechain without a sidechain: draw the curve on the display','In time with the song, or started by MIDI notes','LOW ONLY: just the low end ducks']),
'schluckauf':('stutter, reverse and tape stop in time with the song',['CHANCE decides at every slice, the same place in the song always the same way','Repeats that climb or fall with PITCH','TRICK picks one kind, or all of them']),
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
