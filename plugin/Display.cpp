/* SPDX-License-Identifier: MPL-2.0
 * Copyright (C) 2026 swtdr34mz (KLEBSTOFF) */
/* Threads of glue between two plates: the gain reduction pulls the plates apart, the threads get thinner, and the
 * weakest ones snap. Below them the scale with the marker. */
#include "FxCanvas.h"

namespace
{
struct Glue : FxDisplay {
    struct Thread { float x, w, waist, bend; };
    std::vector<Thread> th;
    float gr = 0, peak = 0, held = 0, shownA = -1;
    int still = 0;
    bool advance(const fx::View &v) override
    {
        const float want = juce::jlimit(0.0f, 24.0f, v.meter(0));
        gr += (want - gr) * (want > gr ? 0.55f : 0.28f);
        if (gr > peak) { peak = gr; held = 0; }
        else if ((held += v.dt) > 1.2f) peak += (gr - peak) * 0.1f;
        const float s = gr + peak * 0.1f;
        still = std::abs(s - shownA) < 0.01f ? still + 1 : 0;
        shownA = s;
        return still < 3;
    }
    void draw(const fx::View &, const fx::Layer &layer) override
    {
        layer([this](fx::Canvas &c) {
            if (th.empty()) {
                juce::Random r(4);
                static const float ws[] = {0.9f, 1.3f, 2, 3.4f, 5.5f, 7};
                for (int i = 0; i < 24; i++) th.push_back({5 + (c.A - 10) * (float)i / 23 + r.nextFloat() * 8 - 4, ws[r.nextInt(6)], 0.10f + 0.28f * r.nextFloat(), r.nextFloat() * 6 - 3});
            }
            const float pull = juce::jmin(1.0f, gr / 16.0f), T = 31 - 9 * pull, B = 63 + 9 * pull, M = (T + B) * 0.5f, H = (B - T) * 0.5f;
            const auto deep = c.a.interpolatedWith(juce::Colour(0xff591f00), 0.3f);
            for (auto &t : th) {
                const float w = t.w, n = w * juce::jmax(0.02f, t.waist * (1.75f - 1.6f * pull)), d = t.bend;
                const bool snapped = w * t.waist < 0.42f * (gr - 9.0f) / 6.0f;
                juce::Path p;
                if (snapped) {   /* two drops left hanging */
                    const float k = 0.42f * H;
                    p.startNewSubPath(t.x - w * 1.9f, T); p.cubicTo(t.x - w * 0.6f, T + k * 0.4f, t.x - 0.2f, T + k * 0.7f, t.x + d * 0.4f, T + k); p.cubicTo(t.x + 0.2f, T + k * 0.7f, t.x + w * 0.6f, T + k * 0.4f, t.x + w * 1.9f, T); p.closeSubPath();
                    p.startNewSubPath(t.x - w * 1.9f, B); p.cubicTo(t.x - w * 0.6f, B - k * 0.4f, t.x - 0.2f, B - k * 0.7f, t.x + d * 0.4f, B - k); p.cubicTo(t.x + 0.2f, B - k * 0.7f, t.x + w * 0.6f, B - k * 0.4f, t.x + w * 1.9f, B); p.closeSubPath();
                } else {
                    p.startNewSubPath(t.x - w * 1.9f, T);
                    p.cubicTo(t.x - w * 0.6f, T + H * 0.32f, t.x - n + d, T + H * 0.6f, t.x - n + d, M);
                    p.cubicTo(t.x - n + d, B - H * 0.6f, t.x - w * 0.6f, B - H * 0.32f, t.x - w * 1.9f, B);
                    p.lineTo(t.x + w * 1.9f, B);
                    p.cubicTo(t.x + w * 0.6f, B - H * 0.32f, t.x + n + d, B - H * 0.6f, t.x + n + d, M);
                    p.cubicTo(t.x + n + d, T + H * 0.6f, t.x + w * 0.6f, T + H * 0.32f, t.x + w * 1.9f, T);
                    p.closeSubPath();
                }
                juce::ColourGradient g(deep, 0, T, deep, 0, B, false);
                g.addColour(0.5, c.a.interpolatedWith(c.hi, 0.35f));
                c.g.setGradientFill(g);
                c.g.fillPath(p);
            }
            c.rect(0, T - 3, c.A, 3.6f, c.a);
            c.rect(0, B - 0.6f, c.A, 3.6f, c.a);
        }, 0.55f);
        layer([this](fx::Canvas &c) {
            c.text("GAIN REDUCTION", 7, 14, 7.4f, c.a);
            c.text((gr < 0.05f ? juce::String("0.0") : juce::String(-gr, 1)) + " dB", c.A - 7, 15, 10.5f, c.hi, 1);
            const auto X = [&c](float dB) { return 8 + (c.A - 16) * dB / 20; };
            for (int i = 0; i <= 40; i++) {
                const float x = X((float)i * 0.5f); const bool big = i % 8 == 0;
                c.line(x, 78, x, big ? 83.0f : 80.5f, 0.6f, c.a.withAlpha(big ? 0.9f : 0.45f));
                if (big) c.text(juce::String(i / 2), x, 92, 7.4f, c.a, 0.5f);
            }
            const float x = X(juce::jmin(20.0f, gr)), q = X(juce::jmin(20.0f, peak));
            juce::Path p; p.addTriangle(x, 77.6f, x - 2.6f, 73.2f, x + 2.6f, 73.2f);
            c.fill(p, c.hi);
            c.rect(q - 0.35f, 73.4f, 0.7f, 4.4f, c.hi.withAlpha(0.8f));
        }, 0.6f);
    }
};
} // namespace
std::unique_ptr<FxDisplay> fxMakeDisplay() { return std::make_unique<Glue>(); }
