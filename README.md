# Padbangers Plaits: alternative firmware for Mutable Instruments Plaits

**Padbangers Plaits** is a free, open-source **alternative firmware for the Mutable Instruments Plaits**
Eurorack macro oscillator. It is built on [Plaits Palette](https://github.com/lylepmills/eurorack) by Rubato Audio
and installs like an official Plaits update, over audio, with no programmer needed.

It adds the following to Plaits:
- 32 models in four banks
- a generative step sequencer
- a quantizer with five scales
- filters in place of the low-pass gate
- a sub-oscillator
- a gate mode
- an octave mode that keeps Plaits in tune

The **Techno Edition** is a separate build with a Turing Machine instead of the step sequencer, seven scales and 32
models picked for techno.

**[Download the latest release](../../releases/latest)** · Project page, model list and manuals:
**https://padbangers.com/plaits.html**

## Features

- **32 models in four colour-coded banks** (orange → green → red → yellow). Every bank remembers its last model.
  The models are 23 of the 24 original Plaits models (all but Speech), plus Toy and an orange bank of basic
  waveforms and wavetables.
- **Generative 16-step sequencer**: Plaits plays itself, on its internal clock or clocked through TRIG. The TIMBRE,
  FM and MORPH attenuverters set density, length and speed directly. A click gives a new pattern.
- **Quantizer with five scales**: minor, Hungarian minor, minor pentatonic, Lydian and Phrygian.
  V/OCT snaps to the scale, and the sequencer plays in it. Hold the right button to switch it on and off.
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

## What's new in 1.5

- **Matched levels.** The volume jumps less when you change models. In the standard set, the gap between the loudest
  and the quietest model on OUT shrinks from about 21 dB to 11 dB, in alt_sounds from 21 dB to 15 dB (calculated from
  the DSP code, with triggered notes). Everything else is the same as in 1.4.
- **New: Techno Edition 1.0**, see below.

## Techno Edition

Same controls, filters and options menu as the standard firmware, with three differences:

- **Turing Machine** in place of the step sequencer: a shift register that keeps inventing notes until you lock it
  into a loop. It runs on its internal clock or clocked through TRIG.
- **Seven scales**: Phrygian, Dorian, Minor, Minor Pentatonic, Harmonic Minor, minor seventh chord, Chromatic.
- **32 models without drums**, in four banks:

| LED | Orange: industrial | Green: pressure | Red: bass & acid | Yellow: stabs & melodic |
|---|---|---|---|---|
| 1 | Loopback | Saw Square | Acid | Chords |
| 2 | Saw Comb | Virtual Analog | VA + VCF | Supersaw Chords |
| 3 | Ring Mod | 2-op FM | Undertow | Wave Paraphonic |
| 4 | Modal Resonator | Sub Osc | Phase Distortion | Wavetable Diatonic Chord |
| 5 | Filtered Noise | CSaw | Fold | String Machine |
| 6 | Particle Noise | Morph | Dual Sync | Swarm |
| 7 | Pulsar | Triple | Saw Swarm | Wavetable |
| 8 | Helix | Waveshaping | Raw FM | Struck Bell |

| Gesture | Turing Machine |
|---|---|
| Hold left 1 s | On / back into the Turing view / (in the view) off |
| TIMBRE attenuverter | Length, 1–8 steps |
| FM attenuverter | Lock: right = frozen loop, centre = random, left = frozen at double length |
| MORPH attenuverter | Range, 0–3 octaves |
| Right click / hold right | Write a 1 / write 0s |
| Left click | Leave the view (keeps playing) |
| V/OCT | Moves the lock while the Turing Machine runs (not the pitch) |

Hold right for 1 s outside the Turing view to switch the quantizer on and off. The Techno Edition has its own manual
(English and German).

## Controls at a glance (standard and alt_sounds)

| Gesture | Function |
|---|---|
| Left / right double-click | Next bank / next model |
| Left click | LPG mode: TIMBRE attenuverter = LPG colour or cutoff, MORPH = decay, FM = resonance |
| Right click | Pitch range: FM attenuverter = range (LFO, C0–C7, octave mode, fine tuning, full) |
| Hold left 1 s | Sequencer on / back into sequencer mode / (in sequencer mode) off |
| Hold right 1 s | Quantizer on / off |
| Sequencer mode: TIMBRE / FM / MORPH attenuverter | Density / length / speed |
| Sequencer mode: right click / left click | New pattern / leave the mode (keeps playing) |
| Both buttons | Options menu |

## Download and install

Get the firmware from the [releases](../../releases). There are three editions. Standard and alt_sounds have identical controls:

| | Standard | alt_sounds | Techno Edition |
|---|---|---|---|
| Models | 23 of the 24 original models (all but Speech) + Toy, plus an orange bank with basic waveforms and wavetables | Pads, experimental voices, bass/lead and percussion | Bass, acid, stabs and industrial, no drums |
| Recipe | [`build/recipe.json`](build/recipe.json) | [`build/recipe-alt_sounds.json`](build/recipe-alt_sounds.json) | [`build/recipe-techno.json`](build/recipe-techno.json) |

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
- applies [`patches/palette-padbangers.patch`](patches/palette-padbangers.patch), and
  [`patches/techno-edition.patch`](patches/techno-edition.patch) on top for the Techno Edition
- generates the engine configuration from a recipe and inserts the matched levels from
  [`build/gains.json`](build/gains.json)
- compiles with ARM GCC 4.8 in Docker (`build/Dockerfile`, linux/amd64)

```sh
build/build.sh              # standard set
build/build.sh alt_sounds   # alt_sounds
build/build.sh techno       # Techno Edition
build/build.sh alle         # all three
```

Requirements: git, python3, and Docker. On Apple Silicon you can use Colima for Docker; the work folder must be
under `$HOME`. The result is `firmware/<name>-<version>.wav`. Palette's own post-link checks verify that the
firmware fits in flash and RAM.

Other files:

- `build/test/`: host tests for the step sequencer, the quantizer, the output filters and the Turing Machine. Build
  them with `clang++ -std=gnu++98`; the quantizer, filter and Turing Machine tests need `-DTEST`.
- `build/tools/qpsk_decode.py`: decodes a Plaits firmware `.wav` back into a `.bin`.
- `manual/`: manual sources (HTML, rendered to PDF with Chrome) and `make_figures.py` for the sequencer figures.
  `make_techno.py` builds the Techno Edition manual from the main one.

## Credits

- Plaits: Émilie Gillet (Mutable Instruments)
- Plaits Palette: Lyle Mills (Rubato Audio)
- Braids models: Émilie Gillet
- Braids Renaissance models: Tom Burns
- Rubato Lab models: Lyle Mills
- Further models: Dylan Bolink (with parts of Open303 by Robin Schmidt) and Dirk Hoppmann
- Shakers: after the STK by Perry R. Cook and Gary P. Scavone
- Step sequencer: follows [DUB STAB PLAITS](https://github.com/Narti-Live/dub-base-Plaits) by Narti Live
- Turing Machine (Techno Edition): after an idea by Tom Whitwell (Music Thing Modular), written independently

Full copyright notices are in [`CREDITS-LICENSES.txt`](CREDITS-LICENSES.txt).

All parts, including the Padbangers changes, are released under the [MIT license](LICENSE).
Not affiliated with Mutable Instruments. Flashing firmware is at your own risk.
