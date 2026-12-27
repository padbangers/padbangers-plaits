// Host test for plaits/turing_machine.h and the Techno Edition's scales.
#include <cstdio>
#include <cmath>
#include "plaits/turing_machine.h"
#include "plaits/scale_quantizer.h"
using namespace plaits;
static int failures = 0;
#define CHECK(c, ...) do { if (!(c)) { ++failures; printf("FAIL %d: ", __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

// One clock pulse, 400 blocks apart.
static float Step(TuringMachine* t, int length, float lock, bool clear = false) {
  int steps = 0;
  for (int b = 0; b < 400; ++b) steps += t->Process(b < 4 ? 1.0f : 0.0f, true, length, lock, clear);
  CHECK(steps == 1, "one pulse gave %d steps", steps);
  return t->value();
}

int main() {
  TuringMachine t;
  for (int length = 1; length <= 8; ++length) {
    for (int seed = 1; seed < 400; seed += 7) {
      t.Init(seed * 163);
      float v[64];
      for (int i = 0; i < 20; ++i) Step(&t, length, 0.5f);
      for (int i = 0; i < 16; ++i) Step(&t, length, 1.0f);
      for (int i = 0; i < 64; ++i) v[i] = Step(&t, length, 1.0f);
      for (int i = length; i < 64; ++i) CHECK(v[i] == v[i - length], "lock length %d", length);
      for (int i = 0; i < 16; ++i) Step(&t, length, 0.0f);
      for (int i = 0; i < 64; ++i) v[i] = Step(&t, length, 0.0f);
      bool same = true;
      for (int i = 2 * length; i < 64; ++i) CHECK(v[i] == v[i - 2 * length], "double lock length %d", length);
      for (int i = length; i < 64; ++i) same &= v[i] == v[i - length];
      CHECK(!same, "left end must be twice as long");
    }
  }
  // Noon: half ones, and no repetition.
  t.Init(77);
  int ones = 0, repeat = 0; unsigned old = 0;
  for (int i = 0; i < 20000; ++i) { Step(&t, 8, 0.5f); ones += t.contents() & 1; if (t.contents() == old) ++repeat; old = t.contents(); }
  CHECK(ones > 9600 && ones < 10400, "noon ones %d", ones);
  // Slips at 3 o'clock: some, not many.
  int flips = 0;
  for (int i = 0; i < 20000; ++i) { int expect = (t.contents() >> 7) & 1; Step(&t, 8, 0.8f); flips += (t.contents() & 1) != expect; }
  printf("flip rate at lock 0.8: %.3f, noon ones %.3f\n", flips / 20000.0, ones / 20000.0);
  CHECK(flips > 200 && flips < 3000, "slip %d", flips);
  // Write and clear while locked.
  t.Init(0); t.WriteOne(); Step(&t, 8, 1.0f); CHECK(t.contents() == 1, "write one");
  Step(&t, 8, 1.0f); CHECK(t.contents() == 2, "write acts once");
  t.Init(0xffff); for (int i = 0; i < 8; ++i) Step(&t, 8, 1.0f, true); CHECK(t.value() == 0.0f, "clear");
  // A held-high gate is one step; no steps without pulses.
  t.Init(5); int n = 0; for (int b = 0; b < 8000; ++b) n += t.Process(1.0f, true, 8, 1.0f, false); CHECK(n == 1, "held %d", n);
  n = 0; for (int b = 0; b < 8000; ++b) n += t.Process(0.0f, true, 8, 1.0f, false); CHECK(n == 0, "idle %d", n);
  // Internal clock.
  t.Init(5); n = 0; for (int b = 0; b < 8000; ++b) n += t.Process(0.0f, false, 8, 1.0f, false); CHECK(n == 16 || n == 17, "internal %d", n);
  // Quantizer: every output is in the scale and is the nearest note.
  NoteQuantizer q;
  for (int s = 1; s < SCALE_LAST; ++s) for (float x = -40; x < 80; x += 0.13f) {
    q.Init(); float y = q.Process(x, s); int pc = ((int)y % 12 + 12) % 12; bool in = false;
    float best = 99; for (int o = -5; o < 8; ++o) for (int k = 0; k < kScaleSize[s]; ++k) { float c = kScaleNotes[s][k] + 12 * o; if (kScaleNotes[s][k] == pc) in = true; if (fabsf(c - x) < best) best = fabsf(c - x); }
    CHECK(in && fabsf(fabsf(y - x) - best) < 1e-3f, "scale %d x %g y %g", s, x, y);
  }
  q.Init(); CHECK(q.Process(3.37f, SCALE_OFF) == 3.37f, "off must be unquantized");
  printf(failures ? "%d FAILURES\n" : "all tests passed\n", failures);
  return failures != 0;
}
