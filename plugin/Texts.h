/* KLEBSTOFF's tooltips and its short offline manual */
#pragma once
#include "SwtdHelp.h"
static const swtd::TipText kTips[] = {
    { "HOLD > PUMP", u8"Left: holds the mix together and stays out of the way. Right: grabs hard and breathes with the beat." },
    { "THRESHOLD", u8"Where it starts to work. Lower: more glue. The level is matched for you." },
    { "RATIO", u8"2:1 for a mix, 4:1 for a bus, 10:1 to squash." },
    { "ATTACK", u8"Slow lets the punch through, fast flattens it." },
    { "RELEASE", u8"How fast it lets go. AUTO: short peaks at once, a dense mix slowly." },
    { "LOW CUT", u8"The detector hears no bass below this, so the kick does not duck the mix. The sound itself keeps its bass." },
    { "MAKEUP", u8"Extra level after the automatic match." },
    { "MIX", u8"Less than 100 %: the untouched signal beside the squashed one." },
    { "DISPLAY", u8"The gain reduction. The more it pulls, the thinner the glue." },
    { "PRESET", u8"Click: the list, save and folder. The arrows: the one before, the next." },
    { "PRO", u8"Every control. The same sound, only more knobs." },
};
static const swtd::ManLine kManual[] = {
    { 'P', "A bus compressor: it makes separate tracks sound like one record. Put it on the mix or the drum bus.", "" },
    { 'H', "Glue in 10 seconds", "" },
    { 'R', "STEP 1", "Load it on a bus (maker swtdr34mz)." },
    { 'R', "STEP 2", "Turn THRESHOLD down until the display shows 2 to 4 dB." },
    { 'R', "STEP 3", "Turn HOLD > PUMP to taste. Left holds, right breathes with the beat." },
    { 'H', "How it works", "" },
    { 'P', "Both sides always get the same gain, so the stereo picture stays put. The level is matched to the setting, not to the music: what you hear is the sound, not the volume. ATTACK 10 or 30 ms keeps the punch.", "" },
    { 'H', "PRO", "" },
    { 'P', "Shows RATIO, LOW CUT and MAKEUP as well. LOW CUT keeps the bass out of the detector.", "" },
    { 'H', "Good to know", "" },
    { 'P', "Right-click a knob for MIDI Learn. Double-click: back to the default. Cmd/Ctrl-click: type a value. Shift while turning: fine.", "" },
    { 0, nullptr, nullptr },
};
