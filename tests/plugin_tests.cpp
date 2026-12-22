/* KLEBSTOFF's own checks: it compresses as its scale says, keeps the picture, attack and release run in their times */
#include "fxtest.h"
enum { PUMP, THRESHOLD, RATIO, ATTACK, RELEASE, LOWCUT, MAKEUP, MIX };
static float grAt(std::vector<float> v, double dB, double hz = 1000)
{
    auto e = fxMakeEngine(); e->prepare(48000, 256); run(v, sine(48000, 3, hz, dB), 48000, 256, e.get()); return e->m[0];
}
void pluginTests()
{
    auto v = values(); v[RELEASE] = 2; v[THRESHOLD] = -20; v[LOWCUT] = 20;
    for (int r = 0; r < 3; r++) { v[RATIO] = (float)r; const float ratio[] = {2, 4, 10}; const float g = grAt(v, -4), want = 16 * (1 - 1 / ratio[r]);
        std::printf("  ratio %.0f:1, 16 dB over: %.1f dB (curve %.1f)\n", (double)ratio[r], (double)g, (double)want); CHECK(std::fabs(g - want) < 2.0f, "ratio %d: %.1f dB", r, (double)g); }
    CHECK(grAt(v, -40) < 0.01f, "works below the threshold");
    v[RATIO] = 1; v[LOWCUT] = 150; CHECK(grAt(v, -6, 40) < 0.5f * grAt(v, -6, 1000), "LOW CUT does not keep the bass out of the detector");
    /* the picture stays: left alone and both sides get the same gain */
    { v = values(); auto t = sine(48000, 1, 500, -3); for (auto &x : t.R) x *= 0.25f; auto o = run(v, t, 48000); CHECK(std::fabs((rms(o.L, 24000) - rms(o.R, 24000)) - 12.04) < 0.3, "the stereo picture moves"); }
    /* release times: a loud second, then quiet; when is 63 % back? */
    for (int r = 0; r < 5; r++) { v = values(); v[RELEASE] = (float)r; v[THRESHOLD] = -30; auto e = fxMakeEngine(); e->prepare(48000, 48); run(v, sine(48000, 1, 1000, -3), 48000, 48, e.get()); const float g0 = e->m[0]; int ms = 0;
        auto z = sine(48000, 0.001, 1000, -80); while (e->m[0] > g0 * 0.368f && ms < 9000) { run(v, z, 48000, 48, e.get()); ms++; } std::printf("  release %d: %d ms\n", r, ms); CHECK(ms > 20 && ms < 5000, "release %d takes %d ms", r, ms); }
    /* clean: the third harmonic of a tone below the threshold stays under -60 dB, no aliasing above that */
    { v = values(); auto o = run(v, sine(48000, 2, 1000, -20), 48000); const double h1 = toneDb(o.L, 1000, 48000, 48000), h3 = toneDb(o.L, 3000, 48000, 48000); std::printf("  third harmonic %.0f dB\n", h3 - h1); CHECK(h3 - h1 < -60, "too dirty");
      v[THRESHOLD] = -10; o = run(v, sine(48000, 2, 11000, -3), 48000); std::printf("  alias of 11 kHz at 15 kHz: %.0f dB\n", toneDb(o.L, 15000, 48000, 48000)); CHECK(toneDb(o.L, 15000, 48000, 48000) < -45, "aliasing"); }
}
