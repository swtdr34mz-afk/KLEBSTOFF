import sys
def D(slug,NAME,doc,body):
    open(f'/home/claude/{slug}/plugin/Display.cpp','w').write(f'''/* SPDX-License-Identifier: MPL-2.0
 * Copyright (C) 2026 swtdr34mz ({NAME}) */
/* {doc} */
#include "FxCanvas.h"
using juce::Colour;

namespace
{{
{body.strip()}
}} // namespace
std::unique_ptr<FxDisplay> fxMakeDisplay() {{ return std::make_unique<Pic>(); }}
''')
def T(slug,tips,man):
    q=lambda s:'u8"'+s.replace('"','\\"')+'"'
    t='\n'.join('    { "%s", %s },'%(a,q(b)) for a,b in tips+[('PRESET','Click: the list, save and folder. The arrows: the one before, the next.'),('PRO','Every control. The same sound, only more knobs.')])
    m='\n'.join("    { '%s', %s, %s },"%(k,q(a),q(b)) for k,a,b in man+[('H','Good to know',''),('P','Right-click a knob for MIDI Learn. Double-click: back to the default. Cmd/Ctrl-click: type a value. Shift while turning: fine.','')])
    open(f'/home/claude/{slug}/plugin/Texts.h','w').write(f'/* the tooltips and the short offline manual */\n#pragma once\n#include "SwtdHelp.h"\nstatic const swtd::TipText kTips[] = {{\n{t}\n}};\nstatic const swtd::ManLine kManual[] = {{\n{m}\n    {{ 0, nullptr, nullptr }},\n}};\n')
