#!/usr/bin/env bash
# Baut die Firmware "Padbangers Plaits" (Basis: Plaits Palette) reproduzierbar.
# Ergebnis: firmware/padbangers-plaits-$VERSION.wav (+ .bin, .elf in ~/Library/Caches/plaits-build/out/plaits/)
#
# Voraussetzungen: git, python3, docker + colima (Apple Silicon: amd64-Emulation)
# Aufruf (aus dem Projekt-Root oder von überall):
#   build/build.sh               normale Firmware
#   build/build.sh alt_sounds    Modell-Satz alt_sounds
#   build/build.sh techno        Techno Edition (Turing Machine statt Step-Sequencer)
#   build/build.sh alle          alle drei nacheinander
set -euo pipefail

# 1.1: Step-Sequencer · 1.2: Orange-Bank, Toy statt Speech, LPG/Oktav über Abschwächer
# 1.3: Filter statt LPG (LED 7) · 1.4: Quantizer/Skalen (LED 8) · 1.5: Pegel angeglichen
EDITION="${1:-normal}"
case "$EDITION" in
  normal)     VERSION="1.5"; RECIPE_FILE="recipe.json";            NAME="padbangers-plaits" ;;
  alt_sounds) VERSION="1.5"; RECIPE_FILE="recipe-alt_sounds.json"; NAME="padbangers-plaits-alt_sounds" ;;
  techno)     VERSION="1.0"; RECIPE_FILE="recipe-techno.json";     NAME="padbangers-plaits-techno" ;;
  alle)       for e in normal alt_sounds techno; do bash "$0" "$e"; done; exit 0 ;;
  *)          echo "Unbekannt: $EDITION (normal, alt_sounds, techno, alle)" >&2; exit 1 ;;
esac

PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
RECIPE="$PROJECT/build/$RECIPE_FILE"
# Klon + Build-Ausgabe. Muss unter $HOME liegen: Colima bindet /Volumes/...
# nicht zuverlässig in Docker ein (Build bricht dort bei resources.o ab).
WORK="${PLAITS_WORK:-$HOME/Library/Caches/plaits-build}"
PALETTE="$WORK/palette"
OUT="$WORK/out"
PALETTE_REPO="https://github.com/lylepmills/eurorack.git"
PALETTE_COMMIT="83f86ae77f4078740c6cf64cbee397eeae5931cd"
IMAGE="plaits-builder"

mkdir -p "$WORK"

# 1) Palette-Quellcode auf festem Commit holen und Patch anwenden
if [ ! -d "$PALETTE/.git" ]; then
  git init -q "$PALETTE"
  git -C "$PALETTE" remote add origin "$PALETTE_REPO"
fi
git -C "$PALETTE" fetch -q --depth 1 origin "$PALETTE_COMMIT"
git -C "$PALETTE" checkout -q -f "$PALETTE_COMMIT"
git -C "$PALETTE" submodule update --init -q stmlib stm_audio_bootloader
# Alle Padbangers-Änderungen (UI, Sequencer, Speicher) in einem Patch.
# Neue Dateien des Patches übersteht checkout -f; vorher entfernen.
git -C "$PALETTE" reset -q
rm -f "$PALETTE/plaits/step_sequencer.h" "$PALETTE/plaits/step_sequencer.cc" "$PALETTE/plaits/dsp/fx/output_filter.h" "$PALETTE/plaits/scale_quantizer.h" "$PALETTE/plaits/turing_machine.h"
git -C "$PALETTE" apply "$PROJECT/patches/palette-padbangers.patch"
# Neue Dateien vormerken, damit `git diff` (Patch neu erzeugen) sie enthält.
git -C "$PALETTE" add -N plaits/step_sequencer.h plaits/step_sequencer.cc plaits/dsp/fx/output_filter.h plaits/scale_quantizer.h
# Techno Edition: zweiter Patch auf den ersten (Turing Machine, Bloom-Skalen).
if [ "$EDITION" = techno ]; then
  git -C "$PALETTE" apply "$PROJECT/patches/techno-edition.patch"
  git -C "$PALETTE" add -N plaits/turing_machine.h
fi
# resources.cc liegt fertig im Repo; neuer Zeitstempel verhindert, dass make
# es mit Python 2 + scipy neu erzeugen will.
touch "$PALETTE/plaits/resources.cc" "$PALETTE/plaits/resources.h"

# 2) Konfiguration aus dem Rezept erzeugen (Palette-Generator, Host-Python)
GEN="$PALETTE/alt_firmwares/plaits_lab_builder"
python3 "$GEN/generate_engine_config.py" "$RECIPE" "$WORK/engine_config.h"
# Gemessene, angeglichene Pegel einsetzen
python3 "$PROJECT/build/apply_gains.py" "$PROJECT/build/gains.json" "$WORK/engine_config.h"
( cd "$GEN" && python3 - "$RECIPE" "$WORK" <<'EOF'
import sys, json
from pathlib import Path
sys.path.insert(0, '.')
import container_server as c, generate_engine_config as g
v = g.validate_recipe(json.load(open(sys.argv[1])))
w = Path(sys.argv[2])
(w / 'speech_config.h').write_text(c.render_speech_config(v.speech_banks))
flags = c._stereo_disable_flags(c._recipe_is_stereo(v), v.stereo_engines)
(w / 'stereo_flags.txt').write_text(' '.join(flags))
EOF
)

# 3) Docker (Colima) starten und Build-Image bauen
colima status >/dev/null 2>&1 || colima start
docker image inspect "$IMAGE" >/dev/null 2>&1 || \
  docker build --platform linux/amd64 -t "$IMAGE" "$PROJECT/build"

# 4) Kompilieren + WAV kodieren (ARM GCC 4.8 wie beim gehosteten Palette-Builder)
rm -rf "$OUT"
docker run --rm --platform linux/amd64 \
  -v "$WORK":/work -w /work/palette -e LC_ALL=C -e PYTHONPATH=/work/palette \
  "$IMAGE" bash -c "make -f plaits/makefile BUILD_ROOT=/work/out/ \
    ENGINE_CONFIG=/work/engine_config.h SPEECH_CONFIG=/work/speech_config.h \
    SPEECH_BANKS_ENABLED=0 DEPS= -j8 wav \$(cat /work/stereo_flags.txt) \
    PLAITS_SINE_LUT_IN_RAM=1 PLAITS_SLOW_FLASH_DATA=1 \
    && /usr/local/arm-4.8.3/bin/arm-none-eabi-size /work/out/plaits/plaits.elf"

# 5) Sicherheitsprüfungen des Palette-Builders (Flash <= 224 KB, RAM, Layout)
docker run --rm --platform linux/amd64 -v "$WORK":/work \
  -w /work/palette/alt_firmwares/plaits_lab_builder \
  -e PATH=/usr/local/arm-4.8.3/bin:/usr/bin:/bin "$IMAGE" python3 -c "
import sys; sys.path.insert(0, '.')
import container_server as c
from pathlib import Path
print(c.validate_linked_firmware(Path('/work/out/plaits/plaits.elf'),
      Path('/work/engine_config.h').read_text()))"

cp "$OUT/plaits/plaits.wav" "$PROJECT/firmware/$NAME-$VERSION.wav"
echo "OK: $PROJECT/firmware/$NAME-$VERSION.wav"
