// Prints the pattern of a seed as JSON, straight from plaits/step_sequencer.cc.
// Used by manual/make_figures.py so the manual's figures show real data.
// Build: P=~/Library/Caches/plaits-build/palette
//        clang++ -std=gnu++98 -w -I$P build/test/seq_json.cc $P/plaits/step_sequencer.cc -o /tmp/seq_json
// Usage: /tmp/seq_json [seed]
#include <cstdio>
#include <cstdlib>
#include "plaits/step_sequencer.h"

using namespace plaits;

int main(int argc, char** argv) {
  const int seed = argc > 1 ? atoi(argv[1]) : 0;
  float note[16];
  int accent[16];
  int from_density[16];
  for (int i = 0; i < 16; ++i) from_density[i] = 0;
  StepSequencer s;
  // Density d plays exactly the steps whose rank is below d, so the lowest
  // density at which a step sounds is its rank + 1.
  for (int d = 16; d >= 1; --d) {
    s.Init(seed);
    for (int b = 0; b < 16 * 500; ++b) {
      if (s.Process(0.0f, false, d, 16, 4)) {
        const int step = (b / 500) % 16;
        from_density[step] = d;
        note[step] = s.note();
        accent[step] = s.accent();
      }
    }
  }
  printf("{\"seed\": %d, \"steps\": [", seed);
  for (int i = 0; i < 16; ++i) {
    printf("%s{\"note\": %d, \"accent\": %s, \"from_density\": %d}",
           i ? ", " : "", (int)note[i], accent[i] ? "true" : "false",
           from_density[i]);
  }
  printf("]}\n");
  return 0;
}
