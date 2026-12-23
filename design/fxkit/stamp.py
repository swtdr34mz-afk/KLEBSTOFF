#!/usr/bin/env python3
"""The parts every plugin of the D4WN COLLECTION shares, written into its repo:  stamp.py <slug> [...]
   master: KLEBSTOFF (fx/, tests/, tools/, packaging/, CMakeLists.txt); per plugin: plugin/, tests/plugin_tests.cpp"""
import os, re, shutil, subprocess, sys, json
H='/home/claude'; K=f'{H}/klebstoff'; D=f'{H}/DRECKSCHLEUDER'
A,C,R,P='#ffa726','#2fe0ff','#ff4128','#ff3fb4'
T={ # slug: file, code, VST3 kind, layout, colour, icon, one line, credit
'klebstoff':('KLEBSTOFF','Kleb','Fx Dynamics','L2',A,'KLBSTFF','A bus compressor that glues a mix together, in the manner of the big consoles: HOLD > PUMP goes from invisible to breathing.','SSL is a trademark of its owner'),
'blutdruck':('BLUTDRUCK','Blut','Fx Dynamics','L3',A,'BLTDRCK','A fast FET compressor for drums, bass and voices: from a firm hand to all buttons in.',''),
'schlafwagen':('SCHLAFWAGEN','Schl','Fx Dynamics','L1',A,'SCHLFWGN','A slow opto compressor with a tube behind it: turn one knob and it all calms down.',''),
'gewaltenteilung':('GEWALTENTEILUNG','Gewt','Fx Dynamics','L1',A,'GWLTN','A three-band compressor that pushes loud parts down and lifts quiet ones up.',''),
'faustschlag':('FAUSTSCHLAG','Faus','Fx Dynamics','L4',A,'FSTSCHLG','A transient designer: more or less attack and sustain, at any level.',''),
'endstation':('ENDSTATION','Ends','Fx Mastering','L1',A,'NDSTTN','A true-peak limiter with a clipper in front and a LUFS meter.',''),
'hellseher':('HELLSEHER','Hell','Fx EQ','L3',C,'HLLSHR','An equalizer that listens: it recovers what is hidden and tames what sticks out, all the time.',''),
'zahnarzt':('ZAHNARZT','Zahn','Fx EQ','L1',C,'ZHNRZT','Finds the resonances that hurt and drills them out, with a de-esser on top.',''),
'schattenmann':('SCHATTENMANN','Scha','Fx EQ','L4',C,'SCHTTNMNN','An equalizer band that follows the note being played, or one of its harmonics.',''),
'glanzstueck':('GLANZSTUECK','Glnz','Fx Distortion','L2',C,'GLNZSTCK','An exciter that stays clean: warmth, presence and air without distortion or hiss.',''),
'fettnapf':('FETTNAPF','Fett','Fx Distortion','L4',R,'FTTNPF','An input channel that makes everything bigger: a tube, a transformer and one knob called FAT.',''),
'bandsalat':('BANDSALAT','Bnds','Fx Modulation','L1',R,'BNDSLT','A broken tape machine: wow, dropouts, hiss and age.',''),
'wachhund':('WACHHUND','Wach','Fx Filter','L2',R,'WCHHND','A resonant filter bank with teeth that follows the signal and never bites too hard.',''),
'tiefgarage':('TIEFGARAGE','Tief','Fx','L5',R,'TFGRG','Adds an octave below what is playing, tuned and tight.',''),
'tuersteher':('TUERSTEHER','Tuer','Fx Dynamics','L5',P,'TRSTHR','A gate with a rhythm: sixteen steps decide who gets in.',''),
'breitwand':('BREITWAND','Brei','Fx Spatial','L1',P,'BRTWND','Stereo width for each of four bands, safe in mono.',''),
'doppelgaenger':('DOPPELGAENGER','Dopp','Fx Modulation','L2',P,'DPPLGNGR','An ensemble chorus: one voice becomes a crowd.',''),
'karussell':('KARUSSELL','Karu','Fx Modulation','L3',P,'KRSSLL','A phaser and a flanger on one merry-go-round.',''),
'luftpumpe':('LUFTPUMPE','Luft','Fx Dynamics','L4',P,'LFTPMP','A volume shaper: the pump of a sidechain without a sidechain.',''),
'schluckauf':('SCHLUCKAUF','Schk','Fx','L1',P,'SCHLCKF','Stutter, reverse and tape stop, in time with the song.',''),
}
def w(p,s):
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(s)
def build_yml(file,code):
    s=open(f'{D}/.github/workflows/build.yml').read()
    s=s.replace('Dreckschleuder_artefacts','Plugin_artefacts').replace('auval -v aumf Drck','auval -v aumf '+code).replace('the code Drck','the code '+code).replace('DRECKSCHLEUDER',file)
    # a package server that hangs held up a release for 20 minutes (23.12.2026): give up after 4 minutes and ask again
    s=s.replace("run: sudo apt-get update -qq && sudo apt-get install -y -qq $LINUX_DEPS","run: for i in 1 2 3; do sudo timeout 240 sh -c \"apt-get update -qq && apt-get install -y -qq $LINUX_DEPS\" && exit 0; sleep 5; done; exit 1",1)
    # a version to listen to: Windows alone
    s=s.replace("""        run: |
          # a private repo builds no Mac""","""          # a version to listen to (label 'test', with 'hold'): Windows alone, whatever else is set; take it off for the full build
          TEST_ONLY: ${{ contains(github.event.pull_request.labels.*.name, 'test') && 'true' || 'false' }}
        run: |
          # a private repo builds no Mac""",1)
    s=s.replace("""          if [ "$ONLY_MAC" = true ]; then m=""","""          if [ "$TEST_ONLY" = true ]; then WANT_MAC=false; m='[{"os": "windows-latest", "name": "Windows"}]'
          elif [ "$ONLY_MAC" = true ]; then m=""",1)
    s=s.replace("""        run: build-tests/engine_tests
""","""        run: build-tests/engine_tests
      - name: the panel (a picture, and its checks)
        run: |
          sudo apt-get update -qq && sudo apt-get install -y -qq $LINUX_DEPS xvfb ninja-build
          cmake -G Ninja -B build-shot -DCMAKE_BUILD_TYPE=Release -DFX_SNAPSHOT=ON && cmake --build build-shot --target FxShot
          for i in 0 1; do xvfb-run -a build-shot/FxShot_artefacts/Release/FxShot panel$i.png 1 1 $i; done
      - uses: actions/upload-artifact@v4
        with:
          name: panel
          path: panel*.png
""",1)
    assert 'TEST_ONLY" = true' in s and 'build-shot' in s
    return s
def stamp(slug):
    file,code,kind,lay,col,icon,line,_=T[slug]; r=f'{H}/{slug}'; os.makedirs(r,exist_ok=True)
    if slug!='klebstoff':
        for d in ('fx','fonts','packaging'): shutil.rmtree(f'{r}/{d}',ignore_errors=True); shutil.copytree(f'{K}/{d}',f'{r}/{d}')
        os.makedirs(f'{r}/tests',exist_ok=True); os.makedirs(f'{r}/tools',exist_ok=True); os.makedirs(f'{r}/res',exist_ok=True)
        for f in ('tests/fxtest.h','tests/engine_tests.cpp','tests/CMakeLists.txt','tools/snapshot.cpp','res/tag.png','.gitignore','LICENSE'): shutil.copy(f'{K}/{f}',f'{r}/{f}')
        s=open(f'{K}/CMakeLists.txt').read()
        s=s.replace('"KLEBSTOFF"',f'"{file}"').replace('"klebstoff"',f'"{slug}"').replace('"Kleb"',f'"{code}"').replace('"Fx Dynamics"',f'"{kind}"').replace('# KLEBSTOFF:',f'# {file}:'); w(f'{r}/CMakeLists.txt',s)
    subprocess.run(['python3',f'{H}/gui/toassets.py',lay,r],check=True)
    subprocess.run(['python3',f'{H}/swtd-common/tools/icon/make_icon.py',icon,col,f'{r}/res/icon.png'],check=True)
    w(f'{r}/.github/workflows/build.yml',build_yml(file,code))
    for f in ('automerge','auto-release','strip-standalone'): shutil.copy(f'{D}/.github/workflows/{f}.yml',f'{r}/.github/workflows/{f}.yml')
    w(f'{r}/.github/FUNDING.yml','ko_fi: swtdr34mz\n')
    if not os.path.exists(f'{r}/VERSION'): w(f'{r}/VERSION','0.0.0\n')
    if not os.path.exists(f'{r}/CHANGES.md'): w(f'{r}/CHANGES.md',f'# Changes\n\n## Unreleased\n')
    w(f'{r}/README.md',f'''# {file}

{line}

Part of the D4WN COLLECTION: twenty effects made for D4WN, each one also on its own in any DAW.

- Windows: VST3 - copy it to `C:\\Program Files\\Common Files\\VST3`
- Mac: VST3, AU, Standalone - open the installer (.pkg)
- Linux: VST3, LV2, Standalone

The panel shows the few controls you need; PRO shows all of them. Right-click a knob: MIDI Learn. Double-click: its default.

Download and manual: https://swtdr34mz-afk.github.io

Build: `cmake -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build --config Release`

By swtdr34mz. MPL-2.0. The lettering is Chakra Petch (SIL Open Font License 1.1).
''')
    w(f'{r}/CLAUDE.md',f'''# Notes for working on {file}

- Start with HANDOFF.md. List the open PRs first; if one covers the topic, build on its branch.
- Notes only under `## Unreleased` in CHANGES.md, never touch VERSION. Open the PR and stop: `automerge` does the rest.
  `hold` keeps a PR from merging, `test` builds Windows only (a version to listen to).
- `fx/` is the shared part of the D4WN COLLECTION and must be the same in all twenty repos; its master is KLEBSTOFF's.
  This plugin's own: `plugin/Plugin.cpp` (parameters, presets, DSP), `plugin/Display.cpp`, `plugin/Texts.h`, `tests/plugin_tests.cpp`.
- Tests: `cmake -S tests -B build-tests && cmake --build build-tests && build-tests/engine_tests`.
  The panel: `cmake -B build -DFX_SNAPSHOT=ON`, target `FxShot`, `xvfb-run FxShot out.png [scale] [program] [pro 0/1]`.
- Never change parameter ids or ranges after a release. No personal names in public texts.
''')
    print(slug,'ok')
if __name__=='__main__':
    for s in sys.argv[1:]: stamp(s)
