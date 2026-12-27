// Host test for plaits/scale_quantizer.h.
#include <cmath>
#include <cstdio>
#include "plaits/scale_quantizer.h"

using namespace plaits;

static int failures = 0;
#define CHECK(c, ...) do { if (!(c)) { ++failures; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

static float Q(int scale, float note) {
  NoteQuantizer q;
  q.Init();
  return q.Process(note, scale);
}

#define EXPECT_Q(scale, in, out) do { float r = Q(scale, in); \
  CHECK(r == (out), "scale %d: %.2f -> %.2f, expected %.2f", scale, (float)(in), r, (float)(out)); } while (0)
#define EXPECT_D(scale, deg, out) do { int r = ScaleDegreeToSemitone(scale, deg); \
  CHECK(r == (out), "scale %d degree %d -> %d, expected %d", scale, deg, r, out); } while (0)

int main() {
  // Off = the sequencer's original Hungarian minor, note for note.
  static const int kOld[7] = { 0, 2, 3, 6, 7, 8, 11 };
  for (int n = 0; n < 14; ++n) {
    EXPECT_D(SCALE_OFF, n, n < 7 ? kOld[n] - 12 : kOld[n - 7]);
  }
  EXPECT_D(SCALE_MINOR, 7, 0);
  EXPECT_D(SCALE_MINOR, 8, 2);
  EXPECT_D(SCALE_MINOR, 6, -2);
  EXPECT_D(SCALE_MINOR, 0, -12);
  EXPECT_D(SCALE_MINOR, 13, 10);
  EXPECT_D(SCALE_MINOR_PENTATONIC, 7, 0);
  EXPECT_D(SCALE_MINOR_PENTATONIC, 12, 12);
  EXPECT_D(SCALE_MINOR_PENTATONIC, 2, -12);
  EXPECT_D(SCALE_MINOR_PENTATONIC, 0, -17);

  EXPECT_Q(SCALE_MINOR, 0.0f, 0.0f);
  EXPECT_Q(SCALE_MINOR, 0.9f, 0.0f);
  EXPECT_Q(SCALE_MINOR, 1.0f, 0.0f);   // midway: the lower note
  EXPECT_Q(SCALE_MINOR, 1.2f, 2.0f);
  EXPECT_Q(SCALE_MINOR, 4.0f, 3.0f);
  EXPECT_Q(SCALE_MINOR, -1.4f, -2.0f);
  EXPECT_Q(SCALE_MINOR, -13.0f, -14.0f);
  EXPECT_Q(SCALE_MINOR, 12.4f, 12.0f);
  EXPECT_Q(SCALE_MINOR, -48.3f, -48.0f);
  EXPECT_Q(SCALE_MINOR, 47.0f, 46.0f);
  EXPECT_Q(SCALE_MINOR_PENTATONIC, 1.4f, 0.0f);
  EXPECT_Q(SCALE_MINOR_PENTATONIC, 1.6f, 3.0f);
  EXPECT_Q(SCALE_MINOR_PENTATONIC, -1.2f, -2.0f);
  EXPECT_Q(SCALE_DORIAN, 8.6f, 9.0f);
  EXPECT_Q(SCALE_HARMONIC_MINOR, 10.6f, 11.0f);
  EXPECT_Q(SCALE_MINOR_SEVENTH, 5.2f, 7.0f);
  EXPECT_Q(SCALE_CHROMATIC, 5.6f, 6.0f);
  EXPECT_Q(SCALE_PHRYGIAN, 0.6f, 1.0f);
  EXPECT_Q(SCALE_OFF, 3.3f, 3.3f);

  // Every output of a sweep lies in the scale, and is the nearest note.
  for (int s = SCALE_PHRYGIAN; s < SCALE_LAST; ++s) {
    for (float x = -30.0f; x < 30.0f; x += 0.037f) {
      const float r = Q(s, x);
      int pc = ((int)r % 12 + 12) % 12;
      bool in = false;
      for (int i = 0; i < kScaleSize[s]; ++i) in = in || kScaleNotes[s][i] == pc;
      CHECK(in && r == floorf(r), "scale %d: %.3f -> %.3f not in scale", s, x, r);
      // Largest gap: four semitones in the minor seventh chord, else three.
      CHECK(fabsf(r - x) <= (s == SCALE_MINOR_SEVENTH ? 2.0f : 1.5f), "scale %d: %.3f -> %.3f too far", s, x, r);
    }
  }

  // Hysteresis: a pitch near a boundary does not flutter.
  {
    NoteQuantizer q;
    q.Init();
    float r;
    r = q.Process(1.2f, SCALE_MINOR);  CHECK(r == 2.0f, "hyst 1.2 -> %.2f", r);
    r = q.Process(0.95f, SCALE_MINOR); CHECK(r == 2.0f, "hyst 0.95 -> %.2f", r);
    r = q.Process(0.85f, SCALE_MINOR); CHECK(r == 0.0f, "hyst 0.85 -> %.2f", r);
    r = q.Process(1.05f, SCALE_MINOR); CHECK(r == 0.0f, "hyst 1.05 -> %.2f", r);
    r = q.Process(1.15f, SCALE_MINOR); CHECK(r == 2.0f, "hyst 1.15 -> %.2f", r);
    // A scale change re-snaps at once.
    r = q.Process(1.15f, SCALE_PHRYGIAN); CHECK(r == 1.0f, "scale change -> %.2f", r);
    // Off passes through and forgets the note.
    r = q.Process(1.15f, SCALE_OFF); CHECK(r == 1.15f, "off -> %.2f", r);
  }

  if (failures) {
    printf("%d failures\n", failures);
    return 1;
  }
  printf("quant_test: all passed\n");
  return 0;
}
