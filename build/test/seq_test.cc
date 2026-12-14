// Host test for plaits/step_sequencer.cc (block = 0.25 ms).
#include <cstdio>
#include <cstdlib>
#include "plaits/step_sequencer.h"

using namespace plaits;

static int failures = 0;
#define CHECK(c, ...) do { if (!(c)) { ++failures; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

// Runs n blocks, returns the number of played steps; optional clock.
static int Run(StepSequencer* s, int blocks, bool patched, int clock_period,
               int density, int length, int speed, int* first = NULL) {
  int count = 0;
  for (int b = 0; b < blocks; ++b) {
    float trig = 0.0f;
    if (patched && clock_period > 0 && (b % clock_period) < 4) trig = 1.0f;
    if (s->Process(trig, patched, density, length, speed)) {
      if (first && *first < 0) *first = b;
      ++count;
    }
  }
  return count;
}

int main() {
  StepSequencer s;

  // Determinism: same seed, same notes.
  {
    StepSequencer a, b;
    a.Init(1234); b.Init(1234);
    bool same = true;
    for (int i = 0; i < 16 * 500; ++i) {
      bool fa = a.Process(0, false, 16, 16, 4), fb = b.Process(0, false, 16, 16, 4);
      if (fa != fb || a.note() != b.note() || a.accent() != b.accent()) same = false;
    }
    CHECK(same, "seed not deterministic");
  }

  // Internal clock, density 16: one step every 500 blocks (16th at 120 BPM).
  s.Init(7);
  int first = -1;
  int n = Run(&s, 8000, false, 0, 16, 16, 4, &first);
  CHECK(first == 0, "first internal step at %d", first);
  CHECK(n == 16, "internal 1/16: %d steps in 2 s", n);
  CHECK(s.step_blocks() == 500, "step_blocks %d", (int)s.step_blocks());

  // Speeds on the internal clock over 2 s (expected steps).
  const int expect[8] = { 2, 4, 8, 12, 16, 24, 32, 48 };
  for (int sp = 0; sp < 8; ++sp) {
    s.Init(7);
    n = Run(&s, 8000, false, 0, 16, 16, sp);
    CHECK(abs(n - expect[sp]) <= 1, "speed %d: %d steps, want %d", sp, n, expect[sp]);
  }

  // Density: steps played per 16 grows with density and equals it.
  for (int d = 1; d <= 16; ++d) {
    s.Init(99);
    n = Run(&s, 8000, false, 0, d, 16, 4);
    CHECK(n == d, "density %d played %d", d, n);
  }

  // Length 5: notes repeat every 5 steps.
  {
    s.Init(5);
    float notes[40]; int k = 0;
    for (int b = 0; b < 40 * 500 && k < 40; ++b) {
      if (s.Process(0, false, 16, 5, 4)) notes[k++] = s.note();
    }
    bool rep = true;
    for (int i = 5; i < 40; ++i) if (notes[i] != notes[i - 5]) rep = false;
    CHECK(rep, "length 5 does not repeat");
  }

  // Notes stay within one octave below / above.
  {
    bool ok = true;
    for (int seed = 0; seed < 2000; ++seed) {
      s.Init(seed);
      for (int b = 0; b < 16 * 500; ++b) {
        if (s.Process(0, false, 16, 16, 4) && (s.note() < -12 || s.note() > 12)) ok = false;
      }
    }
    CHECK(ok, "note out of range");
  }

  // Scale off: exactly the notes of the original Hungarian minor sequencer.
  {
    static const int kRef[16] = { -10, -10, -12, -10, -12, -10, -6, -9,
                                  -12, -10, -9, -5, -5, -5, 7, 11 };
    s.Init(1234);
    int n = 0;
    for (int b = 0; b < 16 * 500 && n < 16; ++b) {
      if (s.Process(0, false, 16, 16, 4)) {
        CHECK(s.note() == kRef[n], "step %d: %d, expected %d", n, (int)s.note(), kRef[n]);
        ++n;
      }
    }
    CHECK(n == 16, "only %d steps", n);
  }

  // Other scales: every note in the scale, pentatonic spans -17..15.
  {
    static const int kScales[3] = { SCALE_LYDIAN, SCALE_MINOR_PENTATONIC, SCALE_PHRYGIAN };
    for (int k = 0; k < 3; ++k) {
      const int sc = kScales[k];
      bool ok = true;
      for (int seed = 0; seed < 500; ++seed) {
        s.Init(seed);
        s.set_scale(sc);
        for (int b = 0; b < 16 * 500; ++b) {
          if (!s.Process(0, false, 16, 16, 4)) continue;
          const int note = (int)s.note();
          const int pc = (note % 12 + 12) % 12;
          bool in = false;
          for (int i = 0; i < kScaleSize[sc]; ++i) in = in || kScaleNotes[sc][i] == pc;
          if (!in || note < -17 || note > 15) ok = false;
        }
      }
      CHECK(ok, "scale %d: note outside scale or range", sc);
    }
  }

  // Changing the scale while running: the next step uses the new one.
  {
    s.Init(77);
    s.set_scale(SCALE_MINOR);
    int played = 0;
    bool ok = true;
    for (int b = 0; b < 32 * 500; ++b) {
      if (!s.Process(0, false, 16, 16, 4)) continue;
      if (++played == 4) s.set_scale(SCALE_PHRYGIAN);
      if (played > 4) {
        const int pc = ((int)s.note() % 12 + 12) % 12;
        bool in = false;
        for (int i = 0; i < 7; ++i) in = in || kScaleNotes[SCALE_PHRYGIAN][i] == pc;
        if (!in) ok = false;
      }
    }
    CHECK(ok && played > 8, "scale change not applied");
  }

  // External clock, 1/16: one step per pulse; first pulse plays at once.
  s.Init(3);
  Run(&s, 10, true, 0, 16, 16, 4);       // patched, no pulse yet: waits
  first = -1;
  n = Run(&s, 400 * 16, true, 400, 16, 16, 4, &first);
  CHECK(first == 0, "first clocked step at %d", first);
  CHECK(n == 16, "clocked 1/16: %d", n);

  // External clock 1/32T (3 steps per pulse) after the period is known.
  s.Init(3);
  n = Run(&s, 400 * 16, true, 400, 16, 16, 7);
  CHECK(abs(n - 48) <= 3, "clocked 1/32T: %d", n);

  // External clock 1/4: one step every 4 pulses.
  s.Init(3);
  n = Run(&s, 400 * 16, true, 400, 16, 16, 1);
  CHECK(n == 4, "clocked 1/4: %d", n);

  // Clock stops: after the timeout the sequencer restarts on step 1.
  {
    StepSequencer ref; ref.Init(11);
    float first_note = 0; bool got = false;
    for (int b = 0; b < 500 && !got; ++b) if (ref.Process(0, false, 16, 16, 4)) { first_note = ref.note(); got = true; }
    s.Init(11);
    Run(&s, 400 * 5 + 1, true, 400, 16, 16, 4);       // 6 steps
    Run(&s, 3000, true, 0, 16, 16, 4);                // silence > 4 periods (1600)
    float note = 99; int b0 = -1;
    for (int b = 0; b < 10; ++b) {
      float trig = b < 4 ? 1.0f : 0.0f;
      if (s.Process(trig, true, 16, 16, 4)) { note = s.note(); b0 = b; break; }
    }
    CHECK(b0 == 0 && note == first_note, "restart: b0 %d note %g want %g", b0, note, first_note);
  }

  // A short hiccup (2 periods) does not reset.
  {
    s.Init(11);
    Run(&s, 400 * 5 + 1, true, 400, 16, 16, 4);
    Run(&s, 800, true, 0, 16, 16, 4);
    StepSequencer ref; ref.Init(11);
    float notes[8]; int k = 0;
    for (int b = 0; k < 8; ++b) if (ref.Process(0, false, 16, 16, 4)) notes[k++] = ref.note();
    bool fired = false; float note = 0;
    for (int b = 0; b < 10 && !fired; ++b) {
      if (s.Process(b < 4 ? 1.0f : 0.0f, true, 16, 16, 4)) { fired = true; note = s.note(); }
    }
    CHECK(fired && note == notes[6], "hiccup: note %g want step 7 %g", note, notes[6]);
  }

  // Ranking: the dub off-beats (steps 3, 7, 11, 15) come first most often.
  {
    int offbeat_first = 0;
    for (int seed = 0; seed < 1000; ++seed) {
      s.Init(seed);
      int k = 0, played = -1;
      for (int b = 0; b < 16 * 500; ++b) {
        if (s.Process(0, false, 16, 16, 4)) {}
      }
      // density 1: which step plays?
      s.Init(seed);
      for (int b = 0; b < 16 * 500; ++b) {
        if (s.Process(0, false, 1, 16, 4)) { played = (b / 500) % 16; ++k; }
      }
      if (played % 4 == 2) ++offbeat_first;
    }
    CHECK(offbeat_first > 600, "off-beat first only %d / 1000", offbeat_first);
    printf("density 1 lands on an off-beat in %d of 1000 patterns\n", offbeat_first);
  }

  printf(failures ? "%d FAILURES\n" : "all tests passed\n", failures);
  return failures != 0;
}
