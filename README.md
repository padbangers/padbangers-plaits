# Padbangers Plaits

Alternative firmware for **Mutable Instruments Plaits**, built on
[Plaits Palette](https://github.com/lylepmills/eurorack) by Rubato Audio.

- **32 models in four colour-coded banks** (orange → green → red → yellow), each bank remembers its last model
- **Generative 16-step sequencer** in Hungarian minor, internal clock or clocked through TRIG
- **LPG colour, decay and pitch range on the attenuverters**, so the four big knobs stay playable
- **Filters instead of the LPG** (new in 1.3): ladder, 303-style, high-pass, LP↔HP and comb, with resonance; cutoff by CV through LEVEL or MODEL
- **Options menu:** sub-oscillator on AUX, gate mode, TWIST or cutoff via MODEL CV, LPG decay via LEVEL CV, Drift/Step for unpatched attenuverters, filter type
- **Octave mode and fine tuning** that keep Plaits in tune

Two model sets share the same firmware:

| | Standard | alt_sounds |
|---|---|---|
| Content | 23 of the 24 original models (all but Speech) + Toy, plus an orange bank with basic waveforms and wavetables | Pads, experimental voices, bass/lead and percussion |
| Recipe | [`build/recipe.json`](build/recipe.json) | [`build/recipe-alt_sounds.json`](build/recipe-alt_sounds.json) |

Project page, model list and manuals: **https://padbangers.com/plaits.html**

## Download and install

Get the firmware from the [releases](../../releases). Install it like an official Plaits update: audio out into
the **MODEL** input, FREQUENCY at 12 o'clock, power up while holding the **left** button, play the `.wav`.
Details are in the manual (English and German). Your calibration is kept. To go back, install the official
[Plaits 1.2 firmware](https://pichenettes.github.io/mutable-instruments-documentation/modules/plaits/firmware/).

## Building

`build/build.sh` builds the firmware reproducibly: it clones Plaits Palette at a fixed commit, applies
[`patches/palette-padbangers.patch`](patches/palette-padbangers.patch), generates the engine configuration from a
recipe and compiles with ARM GCC 4.8 in Docker (`build/Dockerfile`, linux/amd64).

```sh
build/build.sh                                                              # standard set
RECIPE=recipe-alt_sounds.json NAME=padbangers-plaits-alt_sounds build/build.sh   # alt_sounds
```

Requirements: git, python3, Docker (on Apple Silicon e.g. Colima; the work folder must be under `$HOME`).
The result is `firmware/<name>-<version>.wav`. Flash and RAM are checked with Palette's own post-link checks.

Other files:

- `build/test/` – host tests for the step sequencer and the output filters (`clang++ -std=gnu++98`, filters with `-DTEST`)
- `build/tools/qpsk_decode.py` – decodes a Plaits firmware `.wav` back into a `.bin`
- `manual/` – manual sources (HTML, rendered to PDF with Chrome) and `make_figures.py` for the sequencer figures

## Credits

Plaits by Émilie Gillet (Mutable Instruments), Plaits Palette by Lyle Mills (Rubato Audio), Braids models by
Émilie Gillet, Braids Renaissance models by Tom Burns, Rubato Lab models by Lyle Mills, models by Dylan Bolink
(with parts of Open303 by Robin Schmidt) and Dirk Hoppmann, Shakers after the STK by Perry R. Cook and Gary P.
Scavone. The step sequencer follows [DUB STAB PLAITS](https://github.com/Narti-Live/dub-base-Plaits) by Narti Live.
Full copyright notices: [`CREDITS-LICENSES.txt`](CREDITS-LICENSES.txt).

All parts, including the Padbangers changes, are released under the [MIT license](LICENSE).
Not affiliated with Mutable Instruments. Flashing firmware is at your own risk.
