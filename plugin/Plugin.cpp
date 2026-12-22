/* SPDX-License-Identifier: MPL-2.0
 * Copyright (C) 2026 swtdr34mz (KLEBSTOFF) */
/* KLEBSTOFF: a bus compressor in the manner of the big consoles. The detector takes the louder side (the picture stays
 * where it is), a curve in dB makes the wanted gain reduction, and that - not the signal - runs through attack and
 * release, as in the original's control voltage. AUTO releases in two stages: short peaks let go at once, a dense mix
 * is held. HOLD > PUMP turns one behaviour into the other: soft knee, long hold and a light hand on the left; a hard
 * knee, a lower threshold and a release that breathes on the right. */
#include "FxCore.h"
using namespace fx;

enum { PUMP, THRESHOLD, RATIO, ATTACK, RELEASE, LOWCUT, MAKEUP, MIX, NP };
static const char *const kRatio[] = {"2:1", "4:1", "10:1"};
static const char *const kAttack[] = {"0.1 ms", "0.3 ms", "1 ms", "3 ms", "10 ms", "30 ms"};
static const char *const kRelease[] = {"0.1 s", "0.3 s", "0.6 s", "1.2 s", "AUTO"};

const Spec &fxSpec()
{
    static const Spec s{
        "KLEBSTOFF", "KLEBSTOFF", "klebstoff", "BUS COMPRESSOR", 0xffffa726u, 4, Lay::L2,
        {{"pump", "Hold > Pump", 0, 1, 0.35f},
         {"threshold", "Threshold", -40, 0, -18, Unit::Db},
         {"ratio", "Ratio", 0, 2, 1, Unit::Choice, 0, kRatio},
         {"attack", "Attack", 0, 5, 4, Unit::Choice, 0, kAttack},
         {"release", "Release", 0, 4, 4, Unit::Choice, 0, kRelease},
         {"lowcut", "Low Cut", 20, 300, 80, Unit::Hz, 90, nullptr, "OFF"},
         {"makeup", "Makeup", -12, 12, 0, Unit::Db},
         {"mix", "Mix", 0, 1, 1}},
        PUMP, "HOLD > PUMP",
        {THRESHOLD, ATTACK, RELEASE, MIX},
        {THRESHOLD, RATIO, ATTACK, RELEASE, LOWCUT, MAKEUP, MIX},
        {{"INIT", {}},
         {"MIX GLUE", {{PUMP, 0.2f}, {THRESHOLD, -16}, {RATIO, 0}, {ATTACK, 5}, {LOWCUT, 100}}},
         {"DRUM BUS", {{PUMP, 0.55f}, {THRESHOLD, -22}, {RATIO, 1}, {ATTACK, 4}, {RELEASE, 0}, {LOWCUT, 60}, {MIX, 0.85f}}},
         {"FOUR ON THE FLOOR", {{PUMP, 1}, {THRESHOLD, -30}, {RATIO, 2}, {ATTACK, 1}, {RELEASE, 1}, {LOWCUT, 20}, {MAKEUP, 5}, {MIX, 0.8f}}}}};
    return s;
}

namespace
{
struct Glue : Engine {
    double sr = 48000;
    Biquad hp[2][2];
    float fast = 0, slow = 0, hold = 0, lastCut = -1;
    Smooth sThr, sGain, sMix, sPump;

    void prepare(double r, int) override { sr = r; sThr.prepare(sr, 30); sGain.prepare(sr, 30); sMix.prepare(sr); sPump.prepare(sr, 40); reset(); }
    void reset() override
    {
        for (auto &c : hp) for (auto &b : c) b.reset();
        fast = slow = hold = 0; lastCut = -1;
        sThr.first = sGain.first = sMix.first = sPump.first = true;
    }
    static float curve(float over, float slope, float knee)
    {
        if (over <= -knee * 0.5f) return 0;
        if (over < knee * 0.5f) { const float t = over + knee * 0.5f; return slope * t * t / (2 * knee); }
        return slope * over;
    }
    void process(float *L, float *R, int n, const float *p, const Host &) override
    {
        static const float at[] = {0.1f, 0.3f, 1, 3, 10, 30}, re[] = {100, 300, 600, 1200}, ra[] = {2, 4, 10};
        const int ir = (int)(p[RATIO] + 0.5f), ia = (int)(p[ATTACK] + 0.5f), il = (int)(p[RELEASE] + 0.5f);
        const float slope = 1 - 1 / ra[ir];
        const float kA = coef(at[ia], sr);
        const bool automatic = il == 4;
        if (p[LOWCUT] != lastCut) {   /* (12 dB per octave, only for the detector) */
            lastCut = p[LOWCUT];
            for (auto &c : hp) c[0].hp(lastCut, 0.7071, sr);
        }
        const bool cut = lastCut > 21;
        float grMax = 0, inPk = 0, outPk = 0;
        for (int i = 0; i < n; i++) {
            const float c = sPump(p[PUMP]);
            const float thr = sThr(p[THRESHOLD]) - 8 * std::max(0.0f, c - 0.35f) / 0.65f, knee = fx::mix(14, 2, c);
            float l = L[i], r = R[i];
            const float dl = cut ? hp[0][0](l) : l, dr = cut ? hp[1][0](r) : r;
            const float lev = lin2db(std::max(std::fabs(dl), std::fabs(dr)));
            const float want = curve(lev - thr, slope, knee);
            /* the control voltage: up with the attack, down with the release */
            const float stretch = std::exp2(1.0f - 2.6f * c);   /* 2 x the time on the left, a third on the right */
            float gr;
            if (automatic) {
                const float rf = 1 - 1000.0f / (90 * stretch * (float)sr), rs = 1 - 1000.0f / (1400 * stretch * (float)sr);
                fast = want > fast ? want + kA * (fast - want) : want + rf * (fast - want);
                const float aim = want * 0.72f, ks = 1 - 1000.0f / (180.0f * (float)sr);
                slow = aim > slow ? aim + ks * (slow - aim) : aim + rs * (slow - aim);
                gr = std::max(fast, slow);
            } else {
                const float rf = 1 - 1000.0f / (re[il] * 0.95f * stretch * (float)sr);
                fast = want > fast ? want + kA * (fast - want) : want + rf * (fast - want);
                slow = 0;
                gr = fast;
            }
            /* the level match: fixed for a setting (never following the music): half of what a mix at -8 dBFS would lose */
            const float match = 0.5f * curve(-8 - thr, slope, knee);
            const float g = db2lin(sGain(p[MAKEUP] + match) - gr);
            /* the VCA: a trace of the third and second harmonic, more when it works */
            const float amt = 0.010f + 0.0035f * std::min(gr, 12.0f);
            auto vca = [amt](float x) { const float y = clamp(x, -1.5f, 1.5f); return x - amt * (y * y * y * 0.5f - 0.10f * y * y); };
            const float w = sMix(p[MIX]);
            const float wl = vca(l * g), wr = vca(r * g);
            inPk = std::max(inPk, std::max(std::fabs(l), std::fabs(r)));
            L[i] = l + w * (wl - l); R[i] = r + w * (wr - r);
            outPk = std::max(outPk, std::max(std::fabs(L[i]), std::fabs(R[i])));
            grMax = std::max(grMax, gr);
        }
        m[0] = grMax; m[1] = inPk; m[2] = outPk;
    }
};
} // namespace
std::unique_ptr<Engine> fxMakeEngine() { return std::make_unique<Glue>(); }
