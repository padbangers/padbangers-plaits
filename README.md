# Padbangers Plaits: alternative firmware for Mutable Instruments Plaits

**Padbangers Plaits** is a free, open-source **alternative firmware for the Mutable Instruments Plaits**
Eurorack macro oscillator. It is built on [Plaits Palette](https://github.com/lylepmills/eurorack) by Rubato Audio
and installs like an official Plaits update, over audio, with no programmer needed.

It adds the following to Plaits:
- two sequencers: a generative step sequencer and a Turing Machine
- a quantizer with seven scales
- filters in place of the low-pass gate
- 32 models in four banks, matched in loudness
- a sub-oscillator, a gate mode and an octave mode that keeps Plaits in tune

It comes in three **sound sets**: **Original**, **Alt Sounds** and **Techno**. They have the same functions and controls
and share one manual. Only the models differ.

**[Download the latest release](../../releases/latest)** · Project page, model list and manuals:
**https://padbangers.com/plaits.html**

## Features

- **32 models in four colour-coded banks** (orange → green → red → yellow). Every bank remembers its last model.
- **Normalized sounds**: the loudness of all models is measured and matched, so the level jumps far less when you
  change models.
- **Generative 16-step sequencer**: Plaits plays itself, on its internal clock or clocked through TRIG. The TIMBRE,
  FM and MORPH attenuverters set density, length and speed directly. A click gives a new pattern.
- **Turing Machine**: a shift register that keeps inventing notes until you lock it into a loop of 1 to 8 steps (16 at
  double length), over up to three octaves. Options menu LED 6 picks the sequencer.
- **Quantizer with seven scales**: Phrygian, Dorian, Minor, Minor Pentatonic, Harmonic Minor, minor seventh chord and
  Chromatic. FREQUENCY picks the root in semitones, and both sequencers play in the scale. Hold the right button to
  switch it on and off.
- **V/OCT plays along**: with the quantizer on, it transposes both sequencers in semitones. With it off, it plays the
  steps in random order or moves the lock of the Turing Machine.
- **Filters instead of the LPG**: ladder, 303-style, high-pass, LP↔HP and comb, each with resonance. The cutoff can
  be controlled by CV through LEVEL or MODEL.
- **Hidden parameters on the attenuverters**: LPG colour (or filter cutoff), decay, resonance and pitch range. The
  four big knobs stay playable the whole time.
- **Options menu**:
  - sub-oscillator on AUX (square or sine, −1 or −2 octaves)
  - gate mode for held notes
  - TWIST (a fourth sound parameter) or cutoff over MODEL CV
  - LPG decay over LEVEL CV
  - Drift or Step randomness on the unpatched attenuverters
  - filter type and quantizer scale
- **Octave mode and fine tuning**: FREQUENCY switches clean octaves around a tuned root, even after power-off.

## What's new in 2.0

- **One firmware, three sound sets.** Original, Alt Sounds and Techno now have the same functions. Techno replaces the
  Techno Edition.
- **Step sequencer and Turing Machine in every set**, chosen on options menu LED 6 (green / yellow). Each keeps its own
  settings.
- **FREQUENCY picks the root** in semitones while the quantizer is on. Fine tuning is stored separately and applies to
  every root.
- **V/OCT for the sequencers**, see above.
- **Seven scales everywhere.** Lydian is gone; Hungarian minor is what the step sequencer plays with the quantizer off.
- AUX and sub-oscillator share options menu LED 1.

## Controls at a glance

| Gesture | Function |
|---|---|
| Left / right double-click | Next bank / next model |
| Left click | LPG mode: TIMBRE attenuverter = LPG colour or cutoff, MORPH = decay, FM = resonance |
| Right click | Pitch range: FM attenuverter = range (LFO, C0–C7, octave mode, fine tuning, full) |
| Hold left 1 s | Sequencer on / back into its view / (in the view) off |
| Hold right 1 s | Quantizer on / off (outside the Turing view) |
| Both buttons | Options menu |
| Sequencer view: left click | Leave the view (keeps playing) |
| Step view: TIMBRE / FM / MORPH attenuverter | Density / length / speed |
| Step view: right click | New pattern |
| Turing view: TIMBRE attenuverter | Length, 1–8 steps |
| Turing view: FM attenuverter | Lock: right = frozen loop, centre = random, left = frozen at double length |
| Turing view: MORPH attenuverter | Range, 0–3 octaves |
| Turing view: right click / hold right | Write a 1 / write 0s |

## Download and install

Get the firmware from the [releases](../../releases) and pick a sound set. You can switch at any time.

| | Original | Alt Sounds | Techno |
|---|---|---|---|
| Models | 23 of the 24 original models (all but Speech) + Toy, plus an orange bank with basic waveforms and wavetables | Pads, experimental voices, bass/lead and percussion | Chosen for techno: industrial noise, raw oscillators, acid and stabs |
| File | `padbangers-plaits-2.0.zip` | `padbangers-plaits-alt_sounds-2.0.zip` | `padbangers-plaits-techno-2.0.zip` |
| Recipe | [`build/recipe.json`](build/recipe.json) | [`build/recipe-alt_sounds.json`](build/recipe-alt_sounds.json) | [`build/recipe-techno.json`](build/recipe-techno.json) |

All models are listed on the [project page](https://padbangers.com/plaits.html#models) and described in the manual.

To install, follow the same steps as an official Plaits update:
1. Patch the audio out into the **MODEL** input.
2. Set FREQUENCY to 12 o'clock.
3. Power up while holding the **left** button.
4. Play the `.wav`.

Details are in the manual (English and German).

- **Calibration:** Your calibration is kept.
- **Options menu:** Resets to its defaults after every update.
- **Going back:** To return to the original firmware, install the official
  [Plaits 1.2 firmware](https://pichenettes.github.io/mutable-instruments-documentation/modules/plaits/firmware/)
  the same way.

## Building

`build/build.sh` builds the firmware reproducibly. It does the following:
- clones Plaits Palette at a fixed commit
- applies [`patches/palette-padbangers.patch`](patches/palette-padbangers.patch), the same for all three sound sets
- generates the engine configuration from a recipe and inserts the matched levels from
  [`build/gains.json`](build/gains.json)
- compiles with ARM GCC 4.8 in Docker (`build/Dockerfile`, linux/amd64)

```sh
build/build.sh              # Original
build/build.sh alt_sounds   # Alt Sounds
build/build.sh techno       # Techno
build/build.sh alle         # all three
```

Requirements: git, python3, and Docker. On Apple Silicon you can use Colima for Docker; the work folder must be
under `$HOME`. The result is `firmware/<name>-<version>.wav`. Palette's own post-link checks verify that the
firmware fits in flash and RAM.

Other files:

- `build/test/`: host tests for the step sequencer, the quantizer, the output filters, the Turing Machine and the user interface. Build
  them with `clang++ -std=gnu++98`; the quantizer, filter and Turing Machine tests need `-DTEST`.
- `build/tools/qpsk_decode.py`: decodes a Plaits firmware `.wav` back into a `.bin`.
- `manual/`: manual sources (HTML, rendered to PDF with Chrome) and `make_figures.py` for the sequencer figures.
  `make_web_graphics.py` draws the graphics of the project page.

## Credits

- Plaits: Émilie Gillet (Mutable Instruments)
- Plaits Palette: Lyle Mills (Rubato Audio)
- Braids models: Émilie Gillet
- Braids Renaissance models: Tom Burns
- Rubato Lab models: Lyle Mills
- Further models: Dylan Bolink (with parts of Open303 by Robin Schmidt) and Dirk Hoppmann
- Shakers: after the STK by Perry R. Cook and Gary P. Scavone
- Step sequencer: follows [DUB STAB PLAITS](https://github.com/Narti-Live/dub-base-Plaits) by Narti Live
- Turing Machine: after an idea by Tom Whitwell (Music Thing Modular), written independently

Full copyright notices are in [`CREDITS-LICENSES.txt`](CREDITS-LICENSES.txt).

All parts, including the Padbangers changes, are released under the [MIT license](LICENSE).
Not affiliated with Mutable Instruments. Flashing firmware is at your own risk.
