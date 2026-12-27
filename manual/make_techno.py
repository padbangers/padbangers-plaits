#!/usr/bin/env python3
"""Erzeugt das Handbuch der Techno Edition (DE + EN) aus dem Haupthandbuch.

Aufruf: python3 manual/make_techno.py
Ergebnis: manual/manual-techno.html, manual/manual-techno-en.html

Kapitel 1-7 kommen aus manual.html / manual-en.html, mit den Ersetzungen aus
EDITS. Jede Ersetzung muss genau passen, sonst bricht das Skript ab: Dann
wurde das Haupthandbuch geändert und EDITS muss nachgezogen werden. Die
Kapitel 8-11 stehen hier; Modelle, die es auch in der normalen Firmware gibt,
werden aus deren Kapitel 9 übernommen.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSION = '1.0'
MAIN = '1.5'
DATE = {'de': '27. Dezember 2026', 'en': '27 December 2026'}
SRC = {'de': 'manual.html', 'en': 'manual-en.html'}
OUT = {'de': 'manual-techno.html', 'en': 'manual-techno-en.html'}
ROWS = ('HARMONICS', 'TIMBRE', 'MORPH', 'TWIST', 'TRIG', 'OUT / AUX')

BANKS = [
    ('or', {'de': 'Orange', 'en': 'Orange'}, {'de': 'Industrial', 'en': 'Industrial'},
     ['Loopback', 'Saw Comb', 'Ring Mod', 'Modal Resonator', 'Filtered Noise',
      'Particle Noise', 'Pulsar', 'Helix']),
    ('g', {'de': 'Grün', 'en': 'Green'}, {'de': 'Druck', 'en': 'Pressure'},
     ['Saw Square', 'Virtual Analog', '2-Op FM', 'Sub Osc', 'CSaw', 'Morph',
      'Triple', 'Waveshaping']),
    ('r', {'de': 'Rot', 'en': 'Red'}, {'de': 'Bass & Acid', 'en': 'Bass & acid'},
     ['Acid', 'VA + VCF', 'Undertow', 'Phase Distortion', 'Fold', 'Dual Sync',
      'Saw Swarm', 'Raw FM']),
    ('y', {'de': 'Gelb', 'en': 'Yellow'}, {'de': 'Stabs & Melodic', 'en': 'Stabs & melodic'},
     ['Chords', 'Supersaw Chords', 'Wave Paraphonic', 'Wavetable Diatonic Chord',
      'String Machine', 'Swarm', 'Wavetable', 'Struck Bell']),
]

RESTART = {
    'de': 'Startet die Phasen neu, jede Note beginnt gleich.',
    'en': 'Restarts the phases, so every note begins alike.',
}

# Name: {lang: (Beschreibung, HARMONICS, TIMBRE, MORPH, TWIST, TRIG, OUT/AUX)}
NEW = {
    'Triple': {
        'de': ('Drei Oszillatoren mit zwei stufenlos einstellbaren Intervallen, aus Braids.',
               'Intervall der zweiten Stimme, von eng verstimmt bis zu musikalischen Intervallen.',
               'Intervall der dritten Stimme, unabhängig von der zweiten.',
               'Wellenform aller drei Stimmen: Rechteck, Sägezahn, Dreieck, Sinus.',
               'Unter der Mitte werden Pulsbreite und Flanke aller drei Stimmen schmaler.',
               RESTART['de'],
               'OUT: Mischung der drei Stimmen · AUX: nur die unverstimmte Grundstimme.'),
        'en': ('Three oscillators with two freely swept intervals, from Braids.',
               'Interval of the second voice, from close detuning to musical intervals.',
               'Interval of the third voice, independent of the second.',
               'Waveform of all three voices: square, saw, triangle, sine.',
               'Below the centre, narrows the pulse width and slope of all three voices.',
               RESTART['en'],
               'OUT: mix of the three voices · AUX: the undetuned root voice alone.')},
    'Acid': {
        'de': ('Bassline-Stimme im Stil der silbernen Kiste: ein Oszillator durch ein 4-Pol-Ladder-Filter, danach ein Verzerrer.',
               'Resonanz: vom einfachen Tiefpass bis zur Selbstoszillation. Bei geschlossenem Filter nimmt sie ab.',
               'Verzerrung hinter dem Filter. Ein Akzent an LEVEL treibt sie stärker an.',
               'Cutoff, von etwa 26 Hz bis 4,2 kHz. Ohne Kabel an MORPH regelt dessen Abschwächer die Hüllkurventiefe (ENV MOD).',
               'Wellenform: schmaler Puls, Sägezahn in der Mitte, Rechteck.',
               'Startet die Hüllkurve und den Akzent-Sweep. Ohne Kabel läuft der Ton dauerhaft.',
               'OUT: Filter mit Verzerrer · AUX: sauberes Filtersignal vor dem Verzerrer.'),
        'en': ('A bassline voice in the style of the silver box: one oscillator through a four-pole ladder filter, then a clipper.',
               'Resonance: from a plain low-pass to self-oscillation. It drops as the filter closes.',
               'Drive after the filter. An accent at LEVEL pushes it harder.',
               'Cutoff, from about 26 Hz to 4.2 kHz. With nothing in MORPH, its attenuverter becomes the envelope amount (ENV MOD).',
               'Waveform: narrow pulse, saw in the centre, square.',
               'Fires the envelope and the accent sweep. Without a cable the voice drones.',
               'OUT: filter with drive · AUX: clean filter signal before the clipper.')},
    'Undertow': {
        'de': ('Sechs Untertöne unter der gespielten Note, wie eine Reihe von Frequenzteilern.',
               'Blendet durch fünf Registrierungen der Untertöne.',
               'Wellenform der Teilerstimmen: Dreieck, Sägezahn, Puls.',
               'Balance zwischen Grundton und Untertönen.',
               'Zieht die tiefsten Teilerverhältnisse zusammen oder auseinander.',
               'Richtet die Phasen aller Teilerstimmen aus.',
               'OUT: Mischung der Untertöne · AUX: hohle Variante ohne Grundton.'),
        'en': ('Six undertones below the played note, like a chain of frequency dividers.',
               'Moves through five registrations of the undertones.',
               'Waveform of the divider voices: triangle, saw, pulse.',
               'Balance between the root and the undertones.',
               'Contracts or expands the deepest divider ratios.',
               'Aligns the phases of all divider voices.',
               'OUT: mix of the undertones · AUX: hollow variant without the root.')},
    'Fold': {
        'de': ('Die beiden Wavefolder aus Braids, ineinander überblendbar.',
               'Überblendung vom Sinus-Folder (sättigt) zum Dreieck-Folder (faltet immer weiter).',
               'Stärke der Faltung, von kaum verbogen bis zur vollen Tiefe.',
               'Verschiebt die Welle in eine Hälfte des Folders und bringt gerade Obertöne dazu.',
               'Weniger oder mehr Faltung als im Original möglich.',
               RESTART['de'],
               'OUT: Mischung der beiden Folder · AUX: die umgekehrte Mischung.'),
        'en': ('The two wavefolders from Braids, crossfaded against each other.',
               'Crossfades from the sine folder (saturates) to the triangle folder (keeps folding).',
               'Folding amount, from barely bent to full depth.',
               'Offsets the wave into one half of the folder and adds even harmonics.',
               'Holds the folders below, or pushes them past, the depth of the original.',
               RESTART['en'],
               'OUT: mix of the two folders · AUX: the opposite mix.')},
    'Dual Sync': {
        'de': ('Hard Sync aus Braids: Ein Oszillator zwingt einen zweiten, höheren zum Neustart.',
               'Überblendung vom führenden zum synchronisierten Oszillator.',
               'Abstand des synchronisierten Oszillators, von unisono bis knapp 64 Halbtöne darüber.',
               'Wellenform, von Rechteck bis Sägezahn.',
               'Stelle im Zyklus, an der der synchronisierte Oszillator neu startet.',
               RESTART['de'],
               'OUT: Mischung beider Oszillatoren · AUX: die umgekehrte Mischung.'),
        'en': ('Hard sync from Braids: one oscillator forces a second, higher one to restart.',
               'Crossfades from the master to the synced oscillator.',
               'Distance of the synced oscillator, from unison to just under 64 semitones above.',
               'Waveform, from square to saw.',
               'Where in its cycle the synced oscillator restarts.',
               RESTART['en'],
               'OUT: mix of both oscillators · AUX: the opposite mix.')},
    'Saw Swarm': {
        'de': ('Sieben verstimmte Sägezähne durch ein resonantes Filter, aus Braids. Roh und breit.',
               'Cutoff des Filters, folgt der Tonhöhe.',
               'Verstimmung der sieben Sägezähne, von unisono bis zu einem breiten, schwebenden Chor.',
               'Filtertyp: Tiefpass, Hochpass in der Mitte, Bandpass.',
               'Resonanz des Filters, in der Mitte wie im Original.',
               'Würfelt die Phasen aller sieben Oszillatoren neu.',
               'OUT: gefilterter Schwarm · AUX: derselbe Schwarm mit gespiegelter Filterstellung.'),
        'en': ('Seven detuned saws through a resonant filter, from Braids. Raw and wide.',
               'Filter cutoff, follows the pitch.',
               'Detuning of the seven saws, from unison to a wide, wavering chorus.',
               'Filter type: low-pass, high-pass in the centre, band-pass.',
               'Filter resonance, as on the original in the centre.',
               'Randomizes the phases of all seven oscillators.',
               'OUT: filtered swarm · AUX: the same swarm with a mirrored filter position.')},
    'Raw FM': {
        'de': ('Die FM-Modelle aus Braids auf einer Achse: rauer als 2-Op FM.',
               'Verhältnis des Modulators, in gestimmten Stufen.',
               'FM-Index: vom reinen Träger bis zu vollen Seitenbändern.',
               'Von Selbst-Rückkopplung über einfache FM bis zu chaotischer Rückkopplung. Dabei sinkt der Modulator um eine Oktave.',
               'Stärke der Rückkopplung um den Originalwert.',
               'Startet die Phasen neu und leert die Rückkopplung.',
               'OUT: Träger · AUX: Modulator.'),
        'en': ('The FM models from Braids on one axis: rougher than 2-op FM.',
               'Modulator ratio, in tuned steps.',
               'FM index: from the pure carrier to full sidebands.',
               'From self-feedback through plain FM to chaotic feedback, which drops the modulator by an octave.',
               'Depth of the feedback around the original value.',
               'Restarts the phases and clears the feedback.',
               'OUT: carrier · AUX: modulator.')},
    'Supersaw Chords': {
        'de': ('Akkorde aus verstimmten Sägezahn-Stapeln, mit Sättigung. Der klassische Techno-Stab.',
               'Wählt den Akkord, wie bei Chords.',
               'Sättigung: mehr Obertöne und Dichte, nicht mehr Pegel.',
               'Verstimmung innerhalb der Akkordtöne, von eng bis zur breiten Supersaw.',
               'Oszillatoren pro Akkordton, einer bis drei.',
               'Startet alle Sägezähne mit derselben Phasenverteilung. Ohne Kabel läuft der Akkord dauerhaft.',
               'OUT: ganzer Akkord · AUX: verstärkte Grundstimme.'),
        'en': ('Chords from detuned saw stacks, with saturation. The classic techno stab.',
               'Selects the chord, as with Chords.',
               'Saturation: more harmonics and density, not more level.',
               'Detuning inside each chord tone, from tight to a wide supersaw.',
               'Oscillators per chord tone, one to three.',
               'Restarts all saws from the same spread of phases. Without a cable the chord drones.',
               'OUT: whole chord · AUX: boosted root voice.')},
    'Struck Bell': {
        'de': ('Glocke aus elf unharmonischen Teiltönen, aus Braids. Hat eine eigene Hüllkurve.',
               'Verstimmt die Teiltöne abwechselnd nach oben und unten.',
               'Ausklingzeit, von kurz bis lang. Ganz rechts klingt die Glocke endlos.',
               'Anschlag: weicher Schlägel links, Original in der Mitte, hart rechts.',
               'Wie viel schneller hohe Teiltöne ausklingen: gleichmäßig, Original in der Mitte, übertrieben.',
               'Schlägt die Glocke an.',
               'OUT: alle elf Teiltöne · AUX: nur die fünf höchsten, hell und kurz.'),
        'en': ('A bell of eleven inharmonic partials, from Braids. It has its own envelope.',
               'Detunes the partials alternately up and down.',
               'Decay time, from short to long. Fully right, the bell rings forever.',
               'Strike: soft mallet to the left, original in the centre, hard to the right.',
               'How much faster high partials decay: evenly, original in the centre, exaggerated.',
               'Strikes the bell.',
               'OUT: all eleven partials · AUX: only the five highest, bright and short.')},
    'Loopback': {
        'de': ('Eine Rückkopplungsschleife mit Amplitudenmodulation. Raue Seitenbänder, die nicht aus dem Ruder laufen.',
               'Modulationsverhältnis der Rückkopplung.',
               'Tiefe der Rückkopplung.',
               'Verzögerung und Aufbau der Schleife.',
               'Symmetrie der Rückkopplung: negativ, bipolar, positiv.',
               'Leert die Schleife und startet ihre Phase neu.',
               'OUT: Grundklang mit Rückkopplung · AUX: nur die Seitenbänder.'),
        'en': ('A feedback loop with amplitude modulation. Rough sidebands that never run away.',
               'Modulation ratio of the feedback.',
               'Feedback depth.',
               'Delay and topology of the loop.',
               'Symmetry of the feedback: negative, bipolar, positive.',
               'Clears the loop and restarts its phase.',
               'OUT: body with feedback · AUX: the sidebands alone.')},
    'Saw Comb': {
        'de': ('Ein Sägezahn durch einen Kammfilter, dessen Tonhöhe sich von der Note lösen lässt. Aus Braids.',
               'Rückkopplung: invertiert, einfaches Echo, bis zur klingenden Resonanz.',
               'Verstimmt den Kammfilter um bis zu 64 Halbtöne nach unten oder oben.',
               'Anregung, vom hellen Sägezahn bis zum schmalen Puls.',
               'Dämpft die Rückkopplung unter der Mitte, hellt sie darüber auf.',
               'Ohne Wirkung auf das Modell, der Kammfilter klingt weiter. Der LPG formt die Note.',
               'OUT: Kammfilter · AUX: zweiter Abgriff, eine Quinte tiefer.'),
        'en': ('A saw through a comb filter whose pitch can leave the played note. From Braids.',
               'Feedback: inverted, a single echo, up to a ringing resonance.',
               'Detunes the comb by up to 64 semitones down or up.',
               'Exciter, from a bright saw to a narrow pulse.',
               'Damps the feedback below the centre, brightens it above.',
               'No effect on the model itself, the comb keeps ringing. The LPG shapes the note.',
               'OUT: comb filter · AUX: second tap, a fifth lower.')},
    'Ring Mod': {
        'de': ('Ein Träger, ringmoduliert von zwei getrennt verstimmbaren Sinuswellen, danach Sättigung.',
               'Verstimmt den ersten Modulator, von harmonisch bis scheppernd.',
               'Verstimmt den zweiten Modulator und verdichtet die Seitenbänder.',
               'Vom reinen Träger bis zur vollen Ringmodulation.',
               'Sättigung am Ausgang, von sauber bis hart.',
               RESTART['de'],
               'OUT: volle Ringmodulation · AUX: nur der erste Modulator.'),
        'en': ('A carrier ring-modulated by two separately detuned sines, then saturated.',
               'Detunes the first modulator, from harmonic to clangorous.',
               'Detunes the second modulator and thickens the sidebands.',
               'From the bare carrier to full ring modulation.',
               'Output saturation, from clean to hard.',
               RESTART['en'],
               'OUT: full ring modulation · AUX: the first modulator alone.')},
    'Pulsar': {
        'de': ('Kurze Tonimpulse in Fenstern, von einzelnen Knacksern bis zu dichten Formant-Rhythmen.',
               'Formant, vom Grundton bis zu hohen, dicht liegenden Obertönen.',
               'Fensterlänge, vom kurzen Impuls bis zum breiten Stoß.',
               'Zahl der Impulsgruppen pro Zyklus.',
               'Verschiebt die Impulsspitzen von OUT und AUX gegenläufig: früh gezupft bis spät anschwellend.',
               'Startet den Pulsar-Zyklus neu.',
               'OUT: Haupt-Impulsfolge · AUX: ergänzende, versetzte Impulsfolge.'),
        'en': ('Short windowed tone bursts, from single clicks to dense formant rhythms.',
               'Formant, from the fundamental to high, tightly packed partials.',
               'Window length, from a short impulse to a broad burst.',
               'Number of pulse clusters per cycle.',
               'Moves the pulse peaks of OUT and AUX in opposite directions: early pluck to late swell.',
               'Restarts the pulsar cycle.',
               'OUT: main pulse train · AUX: complementary, offset pulse train.')},
    'Helix': {
        'de': ('Ein Akkord über viele Oktaven, der endlos steigt oder fällt (Shepard-Effekt). Ideal für Spannungsaufbau.',
               'Wählt den Akkord.',
               'Gleiten: Mitte = Stillstand, nach beiden Seiten endlos fallend bzw. steigend.',
               'Wavefolding der Summe, von sauber bis hart gefaltet.',
               'Hörbarer Ausschnitt, vom engen Akkord bis zur breiten Oktavwolke.',
               'Löst den LPG aus, das Gleiten läuft darunter weiter.',
               'OUT: gefalteter Akkord · AUX: ungefalteter Akkord.'),
        'en': ('A chord across many octaves that rises or falls endlessly (Shepard effect). Ideal for building tension.',
               'Selects the chord.',
               'Glide: still in the centre, endlessly moving to either side.',
               'Wavefolding of the sum, from clean to hard.',
               'How much of it you hear, from a tight chord to a wide cloud of octaves.',
               'Pings the LPG while the glide carries on underneath.',
               'OUT: folded chord · AUX: unfolded chord.')},
}

DOT = '<span class="dot %s"></span> '
SCALES = {
    'de': [('r', 'Rot', 'aus', '–', 'Stufenlos, keine Quantisierung.'),
           ('g', 'Grün', 'Phrygian', 'C D♭ E♭ F G A♭ B', 'Moll mit kleiner Sekunde, düster.'),
           ('y', 'Gelb', 'Dorian', 'C D E♭ F G A B', 'Moll mit großer Sexte, etwas heller.'),
           ('r blink', 'Rot blinkend', 'Minor', 'C D E♭ F G A♭ B', 'Natürliches Moll.'),
           ('g blink', 'Grün blinkend', 'Minor Pentatonic', 'C E♭ F G B', 'Fünf Töne, nichts klingt schief.'),
           ('y blink', 'Gelb blinkend', 'Harmonic Minor', 'C D E♭ F G A♭ H', 'Moll mit Leitton, dramatisch.'),
           ('r blink', 'Rot <b>schnell</b> blinkend', 'Moll-Septakkord', 'C E♭ G B', 'Nur Akkordtöne, ideal für Basslines.'),
           ('g blink', 'Grün <b>schnell</b> blinkend', 'Chromatic', 'alle 12 Töne', 'Halbtöne, atonal.')],
    'en': [('r', 'Red', 'off', '–', 'Continuous, no quantizing.'),
           ('g', 'Green', 'Phrygian', 'C D♭ E♭ F G A♭ B♭', 'Minor with a flat second, gloomy.'),
           ('y', 'Yellow', 'Dorian', 'C D E♭ F G A B♭', 'Minor with a major sixth, a little brighter.'),
           ('r blink', 'Red blinking', 'Minor', 'C D E♭ F G A♭ B♭', 'Natural minor.'),
           ('g blink', 'Green blinking', 'Minor Pentatonic', 'C E♭ F G B♭', 'Five notes, nothing sounds wrong.'),
           ('y blink', 'Yellow blinking', 'Harmonic Minor', 'C D E♭ F G A♭ B', 'Minor with a leading note, dramatic.'),
           ('r blink', 'Red blinking <b>fast</b>', 'Minor seventh chord', 'C E♭ G B♭', 'Chord tones only, ideal for basslines.'),
           ('g blink', 'Green blinking <b>fast</b>', 'Chromatic', 'all 12 notes', 'Semitones, atonal.')],
}

COVER = {
    'de': '''<section class="cover">
  <div class="brandband"><img src="padbangers-logo.png" alt="Padbangers"></div>
  <h1>Padbangers Plaits<br><span class="ver">Techno Edition 1.0</span></h1>
  <div class="sub">Handbuch zur Padbangers-Firmware für Mutable Instruments Plaits</div>
  <p>Die Techno Edition ist eine eigene Ausgabe der Padbangers-Firmware, auf Basis von <b>Plaits Palette</b> von Rubato Audio und der Original-Firmware von Émilie Gillet (Mutable Instruments). Bedienung, Filter und Optionsmenü entsprechen Padbangers Plaits %(main)s. Anders sind drei Dinge:</p>
  <ul>
    <li><b>Turing Machine</b> statt Step-Sequencer: ein Zufalls-Sequencer, den du per Regler zu einem Loop einfrierst, mit interner Clock oder getaktet über TRIG (Kapitel 8).</li>
    <li><b>Sieben Skalen</b> für den Quantizer: Phrygian, Dorian, Minor, Minor Pentatonic, Harmonic Minor, Moll-Septakkord und Chromatic (Kapitel 6).</li>
    <li><b>32 Modelle für Techno</b> in vier Bänken: Druck, Bass &amp; Acid, Stabs &amp; Melodic und Industrial (Kapitel 9). Drum-Modelle sind bewusst nicht dabei.</li>
  </ul>
  <p>Ebenfalls an Bord: fünf Filter statt LPG, Sub-Oszillator, Gate-Modus, TWIST, Drift und Step für die Abschwächer, Oktav-Modus und Feinstimmung. Die Lautstärken der Modelle sind aneinander angeglichen.</p>
  <div class="meta">
    Firmware-Datei: <span class="k">padbangers-plaits-techno-1.0.wav</span><br>
    Version: 1.0 · Stand: %(date)s · padbangers.com<br>
    Grundlage: Plaits Palette (github.com/lylepmills/eurorack, Commit 83f86ae), MIT-Lizenz<br>
    Turing Machine nach einer Idee von Tom Whitwell (Music Thing Modular), eigenständig programmiert
  </div>
  <h3 style="margin-top:12pt">Inhalt</h3>
  <ol class="toc">
    <li>Installation</li><li>Bedienelemente und Grundbedienung</li><li>Modelle auswählen</li>
    <li>Versteckte Parameter (Klick)</li><li>Tonhöhenbereiche</li><li>Das Optionsmenü</li>
    <li>TWIST – der vierte Klangparameter</li><li>Die Turing Machine</li><li>Die 32 Modelle im Detail</li>
    <li>Anwendungsbeispiele</li><li>Kurzreferenz</li>
  </ol>
</section>
''',
    'en': '''<section class="cover">
  <div class="brandband"><img src="padbangers-logo.png" alt="Padbangers"></div>
  <h1>Padbangers Plaits<br><span class="ver">Techno Edition 1.0</span></h1>
  <div class="sub">Manual for the Padbangers firmware for Mutable Instruments Plaits</div>
  <p>The Techno Edition is a separate edition of the Padbangers firmware, based on <b>Plaits Palette</b> by Rubato Audio and the original firmware by Émilie Gillet (Mutable Instruments). Controls, filters and options menu are those of Padbangers Plaits %(main)s. Three things are different:</p>
  <ul>
    <li><b>Turing Machine</b> instead of the step sequencer: a random sequencer that you freeze into a loop with one knob, on its internal clock or clocked through TRIG (chapter 8).</li>
    <li><b>Seven scales</b> for the quantizer: Phrygian, Dorian, Minor, Minor Pentatonic, Harmonic Minor, minor seventh chord and Chromatic (chapter 6).</li>
    <li><b>32 models for techno</b> in four banks: pressure, bass &amp; acid, stabs &amp; melodic, and industrial (chapter 9). There are no drum models, on purpose.</li>
  </ul>
  <p>Also on board: five filters instead of the LPG, sub-oscillator, gate mode, TWIST, Drift and Step for the attenuverters, octave mode and fine tuning. The levels of the models are matched to each other.</p>
  <div class="meta">
    Firmware file: <span class="k">padbangers-plaits-techno-1.0.wav</span><br>
    Version: 1.0 · %(date)s · padbangers.com<br>
    Based on: Plaits Palette (github.com/lylepmills/eurorack, commit 83f86ae), MIT license<br>
    Turing Machine after an idea by Tom Whitwell (Music Thing Modular), written independently
  </div>
  <h3 style="margin-top:12pt">Contents</h3>
  <ol class="toc">
    <li>Installation</li><li>Controls and basic operation</li><li>Selecting models</li>
    <li>Hidden parameters (click)</li><li>Pitch ranges</li><li>The options menu</li>
    <li>TWIST – the fourth sound parameter</li><li>The Turing Machine</li><li>The 32 models in detail</li>
    <li>Application examples</li><li>Quick reference</li>
  </ol>
</section>
''',
}

# Ersetzungen in Kapitel 1-7: (alt, neu), jede genau einmal.
EDITS = {
    'de': [
        ('padbangers-plaits-%s.wav' % MAIN, 'padbangers-plaits-techno-1.0.wav'),
        (' Das Start-Modell ist Virtual Analog (grüne Bank, LED 1).', ''),
        (re.compile(r'    <li><b>Kommst du von einer älteren Version.*?</li>\n    <li><b>Kommst du von 1\.0 oder 1\.1:</b>.*?</li>\n', re.S),
         '    <li><b>Kommst du von einer anderen Padbangers-Firmware</b> (oder wechselst dorthin zurück), bleiben LPG-Einstellungen und Stimmung erhalten. Bank und LED bleiben ebenfalls gleich, dort liegt aber ein anderes Modell. Die <b>Menü-Optionen</b> und die Einstellungen der Turing Machine beginnen nach jedem Update bei ihren Startwerten.</li>\n'),
        ('1 s halten: Sequencer ein/aus bzw. zurück in den Sequencer-Modus (Kapitel 8).', '1 s halten: Turing Machine ein/aus bzw. zurück in die Turing-Ansicht (Kapitel 8).'),
        ('beim Ausschalten rot (Kapitel 6, LED 8).', 'beim Ausschalten rot (Kapitel 6, LED 8). In der Turing-Ansicht schreibt er Bits (Kapitel 8).'),
        ('Im Sequencer-Modus stellen sie Dichte, Länge und Tempo ein (Kapitel 8).', 'In der Turing-Ansicht stellen sie Länge, Lock und Tonumfang ein (Kapitel 8).'),
        ('Bei laufendem Sequencer ist TRIG sein Clock-Eingang (Kapitel 8).', 'Bei laufender Turing Machine ist TRIG ihr Clock-Eingang (Kapitel 8).'),
        ('<td>Tonhöhe, 1 V pro Oktave.</td>', '<td>Tonhöhe, 1 V pro Oktave. Bei laufender Turing Machine steuert V/OCT stattdessen den Lock (Kapitel 8).</td>'),
        ('Inharmonic String, Modal Resonator und die drei Drums (rote Bank, LED 4–8) haben ihre eigene Hüllkurve und umgehen den LPG.', 'Modal Resonator (Orange 4) und Struck Bell (Gelb 8) haben ihre eigene Hüllkurve und umgehen den LPG.'),
        ('<b>Sequencer an:</b> Der Sequencer löst den LPG bei jedem Step selbst aus, wie ein Kabel an TRIG.', '<b>Turing Machine an:</b> Sie löst den LPG bei jedem Schritt selbst aus, wie ein Kabel an TRIG.'),
        ('TRIG, Gate-Modus, Decay und Sequencer wirken wie gewohnt', 'TRIG, Gate-Modus, Decay und Turing Machine wirken wie gewohnt'),
        ('(oder Sequencer an)', '(oder Turing Machine an)'),
        ('(Inharmonic String, Modal Resonator, die Drums)', '(Modal Resonator, Struck Bell)'),
        ('Der Step-Sequencer spielt in derselben Skala.', 'Die Turing Machine spielt in derselben Skala.'),
        ('Punkte mit mehr als drei Werten (LED 7) zeigen die Farben erst ruhig und dann blinkend.', 'Punkte mit mehr als drei Werten (LED 7 und 8) zeigen die Farben erst ruhig, dann blinkend und zuletzt schnell blinkend.'),
        (re.compile(r'  <li><b>Mit dem Sequencer:</b>.*?</li>\n'), '  <li><b>Mit der Turing Machine:</b> Sie spielt in der gewählten Skala. Steht der Quantizer auf „aus“, sind ihre Töne stufenlos.</li>\n'),
        ('schaltet <b>rechts 1 s halten</b> den Quantizer ein und aus, auch im Sequencer-Modus.', 'schaltet <b>rechts 1 s halten</b> den Quantizer ein und aus. In der Turing-Ansicht geht das nicht, verlasse sie vorher mit einem Klick links.'),
        ('(beim allerersten Mal Moll)', '(beim allerersten Mal Phrygian)'),
        ('bei den im Menü blinkenden Skalen zweimal.', 'bei blinkenden Skalen zweimal, bei schnell blinkenden dreimal.'),
        ('Steht FREQUENCY auf A, quantisiert der Quantizer auf A-Moll, A-Lydisch usw.', 'Steht FREQUENCY auf A, quantisiert der Quantizer auf A-Moll, A-Phrygisch usw.'),
    ],
    'en': [
        ('padbangers-plaits-%s.wav' % MAIN, 'padbangers-plaits-techno-1.0.wav'),
        (' The start model is Virtual Analog (green bank, LED 1).', ''),
        (re.compile(r'    <li><b>Coming from an older version.*?</li>\n    <li><b>Coming from 1\.0 or 1\.1:</b>.*?</li>\n', re.S),
         '    <li><b>Coming from another Padbangers firmware</b> (or going back to one), LPG settings and tuning are kept. Bank and LED stay the same too, but a different model lives there. The <b>menu options</b> and the Turing Machine settings start from their default values after every update.</li>\n'),
        ('Hold 1 s: sequencer on/off, or back into sequencer mode (chapter 8).', 'Hold 1 s: Turing Machine on/off, or back into the Turing view (chapter 8).'),
        ('red when it turns off (chapter 6, LED 8).', 'red when it turns off (chapter 6, LED 8). In the Turing view it writes bits (chapter 8).'),
        ('In sequencer mode they set density, length and speed (chapter 8).', 'In the Turing view they set length, lock and range (chapter 8).'),
        ('While the sequencer runs, TRIG is its clock input (chapter 8).', 'While the Turing Machine runs, TRIG is its clock input (chapter 8).'),
        ('<td>Pitch, 1 V per octave.</td>', '<td>Pitch, 1 V per octave. While the Turing Machine runs, V/OCT controls the lock instead (chapter 8).</td>'),
        ('Inharmonic String, Modal Resonator and the three drums (red bank, LED 4–8) have their own envelope and bypass the LPG.', 'Modal Resonator (orange 4) and Struck Bell (yellow 8) have their own envelope and bypass the LPG.'),
        ('<b>Sequencer on:</b> the sequencer pings the LPG itself on every step, as if a cable were patched into TRIG.', '<b>Turing Machine on:</b> it pings the LPG itself on every step, as if a cable were patched into TRIG.'),
        ('TRIG, gate mode, decay and the sequencer work as usual', 'TRIG, gate mode, decay and the Turing Machine work as usual'),
        ('(or sequencer on)', '(or Turing Machine on)'),
        ('(Inharmonic String, Modal Resonator, the drums)', '(Modal Resonator, Struck Bell)'),
        ('The step sequencer plays in the same scale.', 'The Turing Machine plays in the same scale.'),
        (re.compile(r'(Items? with more than three values[^.]*\.)'), 'Items with more than three values (LEDs 7 and 8) show the colours steady first, then blinking and finally blinking fast.'),
        (re.compile(r'  <li><b>With the sequencer:</b>.*?</li>\n'), '  <li><b>With the Turing Machine:</b> it plays in the chosen scale. With the quantizer off, its notes are continuous.</li>\n'),
        ('turns the quantizer on and off, in sequencer mode too.', 'turns the quantizer on and off. This does not work in the Turing view; leave it with a left click first.'),
        ('(minor the very first time)', '(Phrygian the very first time)'),
        ('twice for the scales that blink in the menu.', 'twice for blinking scales and three times for fast-blinking ones.'),
        ('the quantizer snaps to A minor, A Lydian and so on.', 'the quantizer snaps to A minor, A Phrygian and so on.'),
    ],
}

CH8 = {
    'de': '''<h2 class="pb">8. Die Turing Machine</h2>
<p>Die Turing Machine ist ein Zufalls-Sequencer. Sie erfindet laufend neue Töne, bis dir etwas gefällt. Dann frierst du die Tonfolge mit einem Regler als Loop ein, und sie wiederholt sich. Jeder Takt spielt einen Ton mit dem gewählten Modell.</p>

<h3>8.1 In einer Minute zum Loop</h3>
<ol>
  <li>Eine Skala wählen: beide Taster, LED 8, zum Beispiel <span class="dot g"></span> Phrygian, beide Taster. Sonst sind die Töne stufenlos.</li>
  <li><b>Links 1 s halten.</b> Die Turing Machine läuft, die LEDs zeigen rote Bits.</li>
  <li>Clock (zum Beispiel 16tel) an <b>TRIG</b>. Ohne Kabel läuft sie intern mit 16teln bei 120 BPM.</li>
  <li><b>FM-Abschwächer</b> in die Mitte: Jeder Durchlauf klingt anders.</li>
  <li>Gefällt dir eine Folge, den <b>FM-Abschwächer ganz nach rechts</b> drehen. Alle LEDs leuchten kurz grün: Der Loop ist eingefroren.</li>
  <li><b>Links klicken</b>, um die Ansicht zu verlassen. Der Loop läuft weiter, Taster und Abschwächer arbeiten wieder normal.</li>
</ol>

<h3>8.2 Bedienung in der Turing-Ansicht</h3>
<table>
  <tr><th style="width:30%%">Element</th><th>Wirkung</th><th style="width:33%%">Anzeige (1,5 s nach dem Drehen)</th></tr>
  <tr><td>TIMBRE-Abschwächer</td><td><b>Länge</b> des Loops, 1–8 Schritte</td><td>grüner Balken, eine LED pro Schritt</td></tr>
  <tr><td>FM-Abschwächer</td><td><b>Lock:</b> rechts eingefroren, Mitte zufällig, links eingefroren mit doppelter Länge. Dazwischen ändert sich der Loop nach und nach.</td><td>rechts alle LEDs grün, links alle grün blinkend, dazwischen gelber Balken ab der Mitte</td></tr>
  <tr><td>MORPH-Abschwächer</td><td><b>Tonumfang</b>, 0 bis 3 Oktaven über dem Grundton</td><td>gelber Balken von oben</td></tr>
  <tr><td>Rechts Klick</td><td>schreibt beim nächsten Schritt eine <b>1</b>, auch in einen eingefrorenen Loop</td><td>rotes Bit an LED 1</td></tr>
  <tr><td>Rechts halten</td><td>schreibt bei jedem Schritt eine <b>0</b>, solange du hältst. Nach einem Durchlauf ist der Loop leer.</td><td>rote Bits verschwinden</td></tr>
  <tr><td>Rechts / links doppelt</td><td>nächstes Modell / nächste Bank, der Loop läuft weiter</td><td>–</td></tr>
  <tr><td>Links Klick</td><td>Ansicht verlassen, die Turing Machine <b>läuft weiter</b></td><td>wieder das Modell</td></tr>
  <tr><td>Links 1 s halten</td><td>Turing Machine <b>aus</b>. Außerhalb der Ansicht: zurück in die Ansicht.</td><td>–</td></tr>
</table>
<ul>
  <li>Ein Wert ändert sich erst, wenn du seinen Abschwächer etwas bewegst.</li>
  <li>Der Klick rechts wirkt nach etwa 0,3 s, so lange wartet Plaits auf einen Doppelklick.</li>
  <li>CV an TIMBRE, FM oder MORPH wirkt weiter, mit der Stärke von vor der Turing-Ansicht.</li>
</ul>

<h3>8.3 So entstehen die Töne</h3>
<p>Im Inneren läuft ein Schieberegister, eine Kette aus Nullen und Einsen. Bei jedem Takt rückt sie eine Stelle weiter, und das Bit am Ende des Loops kommt vorne wieder herein. Der <b>Lock</b> bestimmt, wie oft es dabei umgedreht wird:</p>
<table>
  <tr><th style="width:26%%">FM-Abschwächer</th><th style="width:26%%">Bit wird umgedreht</th><th>Ergebnis</th></tr>
  <tr><td>ganz rechts</td><td>nie</td><td>Der Loop wiederholt sich unverändert.</td></tr>
  <tr><td>rechts der Mitte</td><td>selten</td><td>Der Loop bleibt erkennbar und wandelt sich langsam.</td></tr>
  <tr><td>Mitte</td><td>in der Hälfte der Fälle</td><td>reiner Zufall</td></tr>
  <tr><td>ganz links</td><td>immer</td><td>Loop mit doppelter Länge, die zweite Hälfte ist das Gegenstück der ersten. Aus 8 Schritten werden 16.</td></tr>
</table>
<p>Die acht neuesten Bits ergeben zusammen die Tonhöhe. Die LEDs zeigen genau diese Bits: LED 1 ist das neueste, mit jedem Schritt wandern sie eine LED nach unten. Der Tonumfang legt fest, wie weit sich die Töne verteilen, der Quantizer rückt sie in die Skala.</p>

<h3>8.4 Eingänge</h3>
<ul>
  <li><b>TRIG:</b> Clock. Jede steigende Flanke ist ein Schritt mit einem Ton. Stoppt die Clock, ist Ruhe, und der Loop macht danach an derselben Stelle weiter.</li>
  <li><b>V/OCT:</b> verschiebt den Lock, <b>nicht</b> die Tonhöhe. 5 V entsprechen dem ganzen Reglerweg. So löst eine Hüllkurve oder ein Gate den Loop kurz auf und friert ihn wieder ein.</li>
  <li><b>FREQUENCY:</b> Grundton. Im Oktav-Modus (Kapitel 5) transponierst du sauber in Oktaven.</li>
  <li><b>Gate-Modus</b> (Menü LED 2): Jeder Ton wird einen halben Schritt gehalten.</li>
</ul>

<h3>8.5 Speichern</h3>
<p>Loop, Länge, Lock und Tonumfang bleiben nach dem Ausschalten erhalten. Gespeichert wird, sobald du einen Wert änderst, die Ansicht verlässt oder die Turing Machine ausschaltest. Nach dem Einschalten des Racks ist sie immer aus: Links 1 s halten holt den Loop zurück. Nach einem Firmware-Update gelten wieder Länge 8, Lock Mitte und zwei Oktaven.</p>
<p class="small">Die Idee stammt vom Turing Machine Random Looping Sequencer von Tom Whitwell (Music Thing Modular). Diese Umsetzung ist eigenständig programmiert und verwendet weder Code noch Schaltung des Originals.</p>
''',
    'en': '''<h2 class="pb">8. The Turing Machine</h2>
<p>The Turing Machine is a random sequencer. It keeps inventing new notes until you hear something you like. Then you freeze the notes into a loop with one knob, and it repeats. Every clock plays one note with the selected model.</p>

<h3>8.1 A loop in one minute</h3>
<ol>
  <li>Choose a scale: both buttons, LED 8, for example <span class="dot g"></span> Phrygian, both buttons. Otherwise the notes are continuous.</li>
  <li><b>Hold left for 1 s.</b> The Turing Machine runs, and the LEDs show red bits.</li>
  <li>Patch a clock (for example 16ths) into <b>TRIG</b>. Without a cable it plays 16ths at 120 BPM.</li>
  <li><b>FM attenuverter</b> to the centre: every pass sounds different.</li>
  <li>When you like what you hear, turn the <b>FM attenuverter fully right</b>. All LEDs light green for a moment: the loop is frozen.</li>
  <li><b>Click left</b> to leave the view. The loop keeps running, and buttons and attenuverters work as usual again.</li>
</ol>

<h3>8.2 Controls in the Turing view</h3>
<table>
  <tr><th style="width:30%%">Control</th><th>Effect</th><th style="width:33%%">Display (1.5 s after turning)</th></tr>
  <tr><td>TIMBRE attenuverter</td><td><b>Length</b> of the loop, 1–8 steps</td><td>green bar, one LED per step</td></tr>
  <tr><td>FM attenuverter</td><td><b>Lock:</b> frozen to the right, random in the centre, frozen at double length to the left. In between, the loop changes little by little.</td><td>right: all LEDs green, left: all blinking green, in between: yellow bar from the middle</td></tr>
  <tr><td>MORPH attenuverter</td><td><b>Range</b>, 0 to 3 octaves above the root</td><td>yellow bar from the top</td></tr>
  <tr><td>Right click</td><td>writes a <b>1</b> on the next step, into a frozen loop too</td><td>red bit on LED 1</td></tr>
  <tr><td>Hold right</td><td>writes a <b>0</b> on every step while you hold. After one pass the loop is empty.</td><td>red bits disappear</td></tr>
  <tr><td>Right / left double-click</td><td>next model / next bank, the loop keeps running</td><td>–</td></tr>
  <tr><td>Left click</td><td>leave the view, the Turing Machine <b>keeps running</b></td><td>the model again</td></tr>
  <tr><td>Hold left 1 s</td><td>Turing Machine <b>off</b>. Outside the view: back into the view.</td><td>–</td></tr>
</table>
<ul>
  <li>A value only changes once you move its attenuverter a little.</li>
  <li>The right click acts after about 0.3 s, which is how long Plaits waits for a double-click.</li>
  <li>CV at TIMBRE, FM or MORPH still works, with the amount set before you entered the view.</li>
</ul>

<h3>8.3 Where the notes come from</h3>
<p>Inside runs a shift register, a chain of zeros and ones. On every clock it moves on by one place, and the bit at the end of the loop comes back in at the start. The <b>lock</b> sets how often that bit is flipped:</p>
<table>
  <tr><th style="width:26%%">FM attenuverter</th><th style="width:26%%">Bit is flipped</th><th>Result</th></tr>
  <tr><td>fully right</td><td>never</td><td>The loop repeats unchanged.</td></tr>
  <tr><td>right of centre</td><td>rarely</td><td>The loop stays recognizable and slowly evolves.</td></tr>
  <tr><td>centre</td><td>half of the time</td><td>pure chance</td></tr>
  <tr><td>fully left</td><td>always</td><td>A loop of double length whose second half is the inverse of the first. 8 steps become 16.</td></tr>
</table>
<p>The eight newest bits together make the pitch. The LEDs show exactly these bits: LED 1 is the newest, and with every step they move down by one LED. The range sets how far the notes spread, and the quantizer moves them into the scale.</p>

<h3>8.4 Inputs</h3>
<ul>
  <li><b>TRIG:</b> clock. Every rising edge is one step with one note. When the clock stops, there is silence, and the loop then carries on from the same place.</li>
  <li><b>V/OCT:</b> moves the lock, <b>not</b> the pitch. 5 V cover the whole knob travel. An envelope or a gate can loosen the loop for a moment and freeze it again.</li>
  <li><b>FREQUENCY:</b> root note. In octave mode (chapter 5) you transpose in clean octaves.</li>
  <li><b>Gate mode</b> (menu LED 2): every note is held for half a step.</li>
</ul>

<h3>8.5 Saving</h3>
<p>Loop, length, lock and range are kept after power-off. They are saved as soon as you change a value, leave the view or switch the Turing Machine off. After power-up it is always off: hold left for 1 s to bring the loop back. After a firmware update it starts again with length 8, lock in the centre and two octaves.</p>
<p class="small">The idea comes from the Turing Machine Random Looping Sequencer by Tom Whitwell (Music Thing Modular). This version is written independently and uses neither code nor circuit of the original.</p>
''',
}

CH10 = {
    'de': '''<h2 class="pb">10. Anwendungsbeispiele</h2>
<h3>10.1 Acid-Line aus dem Zufall</h3>
<ol>
  <li><b>Rot 1 Acid</b> wählen, Tonhöhe tief. Klick links, MORPH-Abschwächer: kurzes Decay. Ein Taster beendet die Einstellung.</li>
  <li>Skala <span class="dot g"></span> Phrygian (Menü LED 8), 16tel-Clock an TRIG.</li>
  <li>Links 1 s halten, Länge 8, Tonumfang etwa eine Oktave, Lock Mitte. Bei einer guten Folge ganz nach rechts.</li>
  <li>Links klicken und am Filter schrauben: MORPH = Cutoff, HARMONICS = Resonanz.</li>
</ol>
<h3>10.2 Rollender Bass</h3>
<ol>
  <li><b>Grün 4 Sub Osc</b> oder <b>Rot 3 Undertow</b>, Skala Moll-Septakkord (<span class="dot r blink"></span> Rot schnell blinkend).</li>
  <li>Turing Machine mit Länge 3 oder 5 gegen einen geraden 4/4-Beat: Der Loop verschiebt sich gegen die Kick.</li>
  <li>Tonumfang klein halten. Menü LED 7 auf <span class="dot g"></span> Ladder für den Druck.</li>
</ol>
<h3>10.3 Dub-Stab</h3>
<ol>
  <li><b>Gelb 2 Supersaw Chords</b> oder <b>Gelb 1 Chords</b>, HARMONICS auf einen Moll-Akkord.</li>
  <li>Filter 303 oder Ladder (Menü LED 7), Klick links: Cutoff mittig, mittleres Decay.</li>
  <li>Trigger auf den Offbeat an TRIG, OUT in ein Delay.</li>
</ol>
<h3>10.4 Loop, der sich zum Break öffnet</h3>
<ol>
  <li>Loop einfrieren (Lock ganz rechts).</li>
  <li>Negative Spannung an <b>V/OCT</b>, zum Beispiel ein invertiertes Gate: Bei etwa −2,5 V steht der Lock in der Mitte und der Loop wird neu gewürfelt.</li>
  <li>Fällt die Spannung weg, ist die neue Folge eingefroren.</li>
</ol>
<h3>10.5 Endloser Riser</h3>
<p><b>Orange 8 Helix</b> ohne Kabel an TRIG, TIMBRE leicht aus der Mitte: Der Akkord gleitet endlos in eine Richtung. MORPH langsam aufdrehen für mehr Härte.</p>
<h3>10.6 Industrial-Textur</h3>
<p><b>Orange 1 Loopback</b> oder <b>Orange 3 Ring Mod</b>, Menü LED 5 auf <span class="dot g"></span> Step, TIMBRE- und MORPH-Abschwächer leicht aus der Mitte. Jeder Schritt der Turing Machine klingt anders.</p>
''',
    'en': '''<h2 class="pb">10. Application examples</h2>
<h3>10.1 An acid line by chance</h3>
<ol>
  <li>Select <b>red 1 Acid</b> with a low pitch. Click left, MORPH attenuverter: short decay. Either button ends the edit.</li>
  <li>Scale <span class="dot g"></span> Phrygian (menu LED 8), 16th clock into TRIG.</li>
  <li>Hold left for 1 s, length 8, range about one octave, lock in the centre. When the notes are good, turn it fully right.</li>
  <li>Click left and play the filter: MORPH = cutoff, HARMONICS = resonance.</li>
</ol>
<h3>10.2 Rolling bass</h3>
<ol>
  <li><b>Green 4 Sub Osc</b> or <b>red 3 Undertow</b>, scale minor seventh chord (<span class="dot r blink"></span> red blinking fast).</li>
  <li>Turing Machine with length 3 or 5 against a straight 4/4 beat: the loop shifts against the kick.</li>
  <li>Keep the range small. Menu LED 7 on <span class="dot g"></span> ladder for weight.</li>
</ol>
<h3>10.3 Dub stab</h3>
<ol>
  <li><b>Yellow 2 Supersaw Chords</b> or <b>yellow 1 Chords</b>, HARMONICS on a minor chord.</li>
  <li>303 or ladder filter (menu LED 7), click left: cutoff in the middle, medium decay.</li>
  <li>Trigger on the off-beat into TRIG, OUT into a delay.</li>
</ol>
<h3>10.4 A loop that opens up in the break</h3>
<ol>
  <li>Freeze a loop (lock fully right).</li>
  <li>Send a negative voltage to <b>V/OCT</b>, for example an inverted gate: at about −2.5 V the lock sits in the centre and the loop is rolled anew.</li>
  <li>When the voltage goes away, the new notes are frozen.</li>
</ol>
<h3>10.5 Endless riser</h3>
<p><b>Orange 8 Helix</b> with nothing in TRIG, TIMBRE slightly off centre: the chord glides endlessly in one direction. Slowly turn up MORPH for more bite.</p>
<h3>10.6 Industrial texture</h3>
<p><b>Orange 1 Loopback</b> or <b>orange 3 Ring Mod</b>, menu LED 5 on <span class="dot g"></span> Step, TIMBRE and MORPH attenuverters slightly off centre. Every step of the Turing Machine sounds different.</p>
''',
}

# Kapitel 11: Zeilen der Gesten-Tabelle, die ersetzt werden.
QUICK = {
    'de': [('Rechts 1 s halten', 'Quantizer ein/aus mit der zuletzt gewählten Skala (LEDs blinken abwechselnd in der Skalenfarbe, rot = aus), nur außerhalb der Turing-Ansicht'),
           ('Links 1 s halten', 'Turing Machine an (Turing-Ansicht); läuft sie schon: zurück in die Ansicht'),
           ('Turing-Ansicht: Abschwächer TIMBRE / FM / MORPH', 'Länge 1–8 / Lock / Tonumfang 0–3 Oktaven'),
           ('Turing-Ansicht: rechts Klick / halten', '1 schreiben / 0 schreiben (Loop leeren)'),
           ('Turing-Ansicht: rechts / links doppelt', 'Nächstes Modell / nächste Bank'),
           ('Turing-Ansicht: links Klick', 'Ansicht verlassen, Turing Machine läuft weiter'),
           ('Turing-Ansicht: links 1 s halten', 'Turing Machine aus')],
    'en': [('Hold right 1 s', 'Quantizer on/off with the last scale chosen (LEDs blink in turn in the scale colour, red = off), outside the Turing view only'),
           ('Hold left 1 s', 'Turing Machine on (Turing view); if it already runs: back into the view'),
           ('Turing view: attenuverters TIMBRE / FM / MORPH', 'Length 1–8 / lock / range 0–3 octaves'),
           ('Turing view: right click / hold', 'Write a 1 / write 0s (empty the loop)'),
           ('Turing view: right / left double-click', 'Next model / next bank'),
           ('Turing view: left click', 'Leave the view, the Turing Machine keeps running'),
           ('Turing view: hold left 1 s', 'Turing Machine off')],
}
QUICK_SCALE = {
    'de': '<tr><td>8</td><td>Quantizer</td><td><span class="dot r"></span> aus<br><i>blinkend: Minor<br>schnell: Moll-Septakkord</i></td><td><span class="dot g"></span> Phrygian<br><i>blinkend: Minor Pentatonic<br>schnell: Chromatic</i></td><td><span class="dot y"></span> Dorian<br><i>blinkend: Harmonic Minor</i></td></tr>',
    'en': '<tr><td>8</td><td>Quantizer</td><td><span class="dot r"></span> off<br><i>blinking: Minor<br>fast: minor seventh chord</i></td><td><span class="dot g"></span> Phrygian<br><i>blinking: Minor Pentatonic<br>fast: Chromatic</i></td><td><span class="dot y"></span> Dorian<br><i>blinking: Harmonic Minor</i></td></tr>',
}
CREDIT = {
    'de': 'Plaits ist ein Produkt von Mutable Instruments (Émilie Gillet). Plaits Palette stammt von Rubato Audio. Die Turing Machine folgt einer Idee von Tom Whitwell (Music Thing Modular). Saw Square, Sub Osc, CSaw, Morph, Triple, Fold, Dual Sync, Saw Swarm, Raw FM, Wave Paraphonic, Struck Bell, Saw Comb und Ring Mod stammen aus Braids (Émilie Gillet), Wavetable Diatonic Chord aus Braids Renaissance (Tom Burns), Undertow, Loopback, Pulsar und Helix von Lyle Mills (Rubato Lab), Acid von Dylan Bolink (mit Teilen aus Open303 von Robin Schmidt), Supersaw Chords von Dirk Hoppmann. Alle Teile stehen unter der MIT-Lizenz; die vollständigen Copyright-Hinweise liegen der Firmware als CREDITS-LICENSES.txt bei. Diese angepasste Version ist eine private, nicht offizielle Variante und wird ohne Gewähr bereitgestellt.',
    'en': 'Plaits is a product of Mutable Instruments (Émilie Gillet). Plaits Palette is by Rubato Audio. The Turing Machine follows an idea by Tom Whitwell (Music Thing Modular). Saw Square, Sub Osc, CSaw, Morph, Triple, Fold, Dual Sync, Saw Swarm, Raw FM, Wave Paraphonic, Struck Bell, Saw Comb and Ring Mod come from Braids (Émilie Gillet), Wavetable Diatonic Chord from Braids Renaissance (Tom Burns), Undertow, Loopback, Pulsar and Helix are by Lyle Mills (Rubato Lab), Acid by Dylan Bolink (with parts of Open303 by Robin Schmidt), Supersaw Chords by Dirk Hoppmann. All parts are MIT licensed; the full copyright notices come with the firmware as CREDITS-LICENSES.txt. This modified version is a private, unofficial variant and is provided without warranty.',
}
WORDS = {
    'de': dict(led='Menü LED 8', scale='Skala', notes='Töne (ab C)', sound='Klang', bank='Bank', content='Inhalt',
               ch9='9. Die 32 Modelle im Detail', bankword='%se Bank',
               intro='Pro Modell findest du: Beschreibung, die Wirkung von HARMONICS, TIMBRE, MORPH und TWIST, das Verhalten an TRIG sowie die Signale an OUT und AUX. Ist im Menü der Sub-Oszillator aktiv (LED 1), liefert AUX stattdessen den Sub-Oszillator.'),
    'en': dict(led='Menu LED 8', scale='Scale', notes='Notes (from C)', sound='Sound', bank='Bank', content='Contents',
               ch9='9. The 32 models in detail', bankword='%s bank',
               intro='For each model you find a description, the effect of HARMONICS, TIMBRE, MORPH and TWIST, its behaviour at TRIG and the signals at OUT and AUX. If the sub-oscillator is active in the menu (LED 1), AUX delivers the sub-oscillator instead.'),
}


def replace_once(text, old, new):
    if hasattr(old, 'subn'):
        text, n = old.subn(lambda m: new, text)
    else:
        n = text.count(old)
        text = text.replace(old, new)
    if n != 1:
        raise SystemExit('Ersetzung passt %d-mal: %r' % (n, getattr(old, 'pattern', old)[:90]))
    return text


def model_name(name, lang):
    return name.replace('2-Op', '2-op') if lang == 'en' else name


def label(b, lang):
    return '<span class="bank %s">%s</span>' % (b[0], b[1][lang])


def main():
    for lang in ('de', 'en'):
        src = (HERE / SRC[lang]).read_text(encoding='utf-8')
        w = WORDS[lang]
        h2 = [m.start() for m in re.finditer(r'<h2', src)]
        assert len(h2) == 11
        head = src[:src.index('<section class="cover">')]
        head = replace_once(head, 'Padbangers Plaits ' + MAIN, 'Padbangers Plaits Techno Edition ' + VERSION)
        body = src[h2[0]:h2[7]]  # Kapitel 1-7
        body = body[:body.rindex('<!-- =')]
        body = re.sub(r' ?<span class="new">[^<]*</span> ?', ' ', body)
        for old, new in EDITS[lang]:
            body = replace_once(body, old, new)

        # Banktabelle in Kapitel 3
        rows = ''.join('  <tr><td>%s</td><td><b>%s:</b> %s</td></tr>\n' % (
            label(b, lang), b[2][lang].replace('&', '&amp;'),
            ', '.join(model_name(n, lang) for n in b[3])) for b in BANKS)
        body = replace_once(body, re.compile(
            r'  <tr><td><span class="bank y">.*?</td></tr>\n(?=</table>)', re.S), rows)

        # Skalen: Menütabelle und Quantizer-Abschnitt in Kapitel 6
        menu = '<br>'.join((DOT % s[0]) + s[2] + (
            ' <span class="small">(%s)</span>' % {'de': 'schnell', 'en': 'fast'}[lang]
            if '<b>' in s[1] else '') for s in SCALES[lang])
        body = replace_once(body, re.compile(
            r'(?<=<tr><td><b>8</b></td><td>Quantizer </td><td>).*?(?=<br><span class="small">)'), menu)
        table = ''.join('  <tr><td>%s%s</td><td>%s</td><td>%s</td><td>%s</td></tr>\n' % (
            (DOT % s[0],) + s[1:]) for s in SCALES[lang])
        body = replace_once(body, re.compile(
            r'(?<=<th>%s</th></tr>\n)  <tr><td><span class="dot r"></span> (?:Rot|Red)</td><td>(?:aus|off)</td>.*?(?=</table>)' % w['sound'], re.S), table)

        # Kapitel 9
        stock = {}
        for m in re.finditer(r'<div class="model"><h4>[^·<]*· ([^<]*)</h4>(.*?)</table></div>', src, re.S):
            stock[m.group(1).lower()] = m.group(2)
        ch9 = '<h2 class="pb">%s</h2>\n<p>%s</p>\n' % (w['ch9'], w['intro'])
        for b in BANKS:
            color = b[1][lang]
            title = {'Orange': 'Orange Bank'}.get(color, w['bankword'] % color) if lang == 'de' else w['bankword'] % color
            ch9 += '\n<h3><span class="bank %s">%s</span> &nbsp;%s</h3>\n' % (b[0], title, b[2][lang].replace('&', '&amp;'))
            for i, name in enumerate(b[3]):
                if name in NEW:
                    t = NEW[name][lang]
                    inner = '<div class="desc">%s</div>\n<table>\n%s' % (t[0], ''.join(
                        '<tr><td>%s</td><td>%s</td></tr>\n' % r for r in zip(ROWS, t[1:])))
                else:
                    inner = stock[name.lower()]
                ch9 += '\n<div class="model"><h4>%s %d · %s</h4>%s</table></div>\n' % (
                    color, i + 1, model_name(name, lang), inner)

        # Kapitel 11
        ch11 = src[h2[10]:]
        first = {'de': '<tr><td>Rechts 1 s halten</td>', 'en': '<tr><td>Hold right 1 s</td>'}[lang]
        ch11 = replace_once(ch11, re.compile(r'  ' + re.escape(first) + r'.*?</tr>\n'), '')
        first = {'de': '<tr><td>Links 1 s halten</td>', 'en': '<tr><td>Hold left 1 s</td>'}[lang]
        last = {'de': 'Sequencer-Modus: links 1 s halten', 'en': 'Sequencer mode: hold left 1 s'}[lang]
        ch11 = replace_once(ch11, re.compile(
            r'  ' + re.escape(first) + r'.*?<tr><td>' + last + r'</td>.*?</tr>\n', re.S),
            ''.join('  <tr><td>%s</td><td>%s</td></tr>\n' % r for r in QUICK[lang]))
        ch11 = replace_once(ch11, re.compile(r'<tr><td>8</td><td>Quantizer</td>.*?</tr>'), QUICK_SCALE[lang])
        order = [BANKS[3], BANKS[1], BANKS[2], BANKS[0]]  # wie im Haupthandbuch
        over = ''.join('  <tr><td>%d</td>%s</tr>\n' % (i + 1, ''.join(
            '<td>%s</td>' % model_name(b[3][i], lang).replace('Wavetable Diatonic', 'WT Diatonic')
            for b in order)) for i in range(8))
        ch11 = replace_once(ch11, re.compile(r'  <tr><td>1</td><td>VA \+ VCF</td>.*?(?=</table>)', re.S), over)
        ch11 = replace_once(ch11, re.compile(r'(?<=margin-top:14pt">).*?(?=</p>)', re.S), CREDIT[lang])

        html = (head + COVER[lang] % dict(main=MAIN, date=DATE[lang]) + '\n' + body + '\n' +
                CH8[lang].replace('%%', '%') + '\n' + ch9 + '\n' + CH10[lang] + '\n' + ch11)
        (HERE / OUT[lang]).write_text(html, encoding='utf-8')
        for m in re.finditer(r'[^.>]*(?:[Ss]equencer|Lydi|Hungarian|Ungarisch|Hi-Hat|Speech|Inharmonic)[^.<]*', html):
            print(lang, 'prüfen:', m.group(0).strip()[:150])
        print('OK:', OUT[lang], len(html))


if __name__ == '__main__':
    main()
