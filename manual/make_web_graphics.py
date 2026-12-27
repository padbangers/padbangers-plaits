#!/usr/bin/env python3
"""Grafiken der Website-Seite /plaits.html (SVG): Hauptgrafik, Filter, Turing Machine, Skalen.
Aufruf: python3 make_web_graphics.py ZIELORDNER

Die Noten stammen aus einer Nachbildung von plaits/turing_machine.h und
plaits/scale_quantizer.h, LED-Anzeigen folgen Ui::UpdateSequencerLeds().
"""
import math
import sys
from pathlib import Path

RED, GREEN, YELLOW, ORANGE, CYAN = '#ff3b30', '#34c759', '#ffcc00', '#ff8c1a', '#1ec8e6'
DIM, WHITE, CELL = '#a8a8a3', '#ffffff', '#1f1f1e'
SCALES = [
    ('Phrygian', GREEN, 0, [0, 1, 3, 5, 7, 8, 10]),
    ('Dorian', YELLOW, 0, [0, 2, 3, 5, 7, 9, 10]),
    ('Minor', RED, 1, [0, 2, 3, 5, 7, 8, 10]),
    ('Minor Pentatonic', GREEN, 1, [0, 3, 5, 7, 10]),
    ('Harmonic Minor', YELLOW, 1, [0, 2, 3, 5, 7, 8, 11]),
    ('Minor 7th chord', RED, 2, [0, 3, 7, 10]),
    ('Chromatic', GREEN, 2, list(range(12))),
]
PHRYGIAN = SCALES[0][3]


class Turing:
    def __init__(self, contents, entropy=0):
        self.reg = contents
        self.rnd = (contents * 2654435761 + 0x9e3779b9 ^ entropy) & 0xffffffff

    @staticmethod
    def flip(lock):
        x = 2 * lock - 1
        inv, x = x < 0, abs(x)
        x = min(1.0, max(0.0, (x - 0.08) / 0.84))
        p = 0.5 * (1 - x) ** 2
        return 1 - p if inv else p

    def step(self, length, lock, write=None):
        self.rnd = (self.rnd * 1664525 + 1013904223) & 0xffffffff
        bit = (self.reg >> (length - 1)) & 1
        if (self.rnd >> 8) / 16777216.0 < self.flip(lock):
            bit ^= 1
        if write is not None:
            bit = write
        self.reg = ((self.reg << 1) | bit) & 0xffff
        return self.reg

    def note(self, octaves, scale=PHRYGIAN):
        p = (self.reg & 0xff) / 255.0 * octaves * 12
        cand = [o * 12 + s for o in range(-1, 5) for s in scale]
        return min(cand, key=lambda n: (abs(n - p), n))


class Svg:
    def __init__(self, w, h, title):
        self.w, self.h, self.title, self.o = w, h, title, []

    def add(self, s):
        self.o.append('  ' + s)

    def rect(self, x, y, w, h, fill, r=6, extra=''):
        self.add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" %s/>' % (x, y, w, h, r, fill, extra))

    def text(self, x, y, s, size=22, fill=WHITE, anchor='start', weight=400):
        s = str(s).replace('&', '&amp;').replace('<', '&lt;')
        self.add('<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s">%s</text>' % (x, y, size, fill, anchor, weight, s))

    def led(self, x, y, color=None, r=7, blink=False):
        if color and blink:
            self.add('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s" fill-opacity="0.25" stroke="%s" stroke-width="2.5"/>' % (x, y, r, color, color))
        elif color:
            self.add('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s" filter="url(#glow)"/>' % (x, y, r, color))
        else:
            self.add('<circle cx="%.1f" cy="%.1f" r="%s" fill="#1c1c1b" stroke="#3a3a38" stroke-width="1.5"/>' % (x, y, r))

    def line(self, pts, color, w=3, arrow=False, dash=''):
        d = 'M' + ' L'.join('%.1f %.1f' % p for p in pts)
        self.add('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round"%s%s/>' % (
            d, color, w, ' marker-end="url(#a%s)"' % color[1:] if arrow else '', ' stroke-dasharray="%s"' % dash if dash else ''))

    def knob(self, x, y, v, color, r=26):
        a = math.radians(-150 + 300 * v)
        self.add('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="3"/>' % (x, y, r + 8, color))
        self.add('<circle cx="%s" cy="%s" r="%s" fill="#3a3a38" stroke="#0d0d0d" stroke-width="2"/>' % (x, y, r))
        self.line([(x, y), (x + math.sin(a) * (r - 5), y - math.cos(a) * (r - 5))], WHITE, 4)

    def leds(self, x, y, states, gap=18, r=6, blink=False):
        for i, c in enumerate(states):
            self.led(x, y + i * gap, c, r, blink and bool(c))

    def notes(self, x, y, w, h, notes, top, colors, group=None):
        n = len(notes)
        cw = w / n
        if group:
            for g in range(0, n, group):
                k = min(group, n - g)
                self.rect(x + g * cw + 1.5, y, k * cw - 3, h, CELL, 6)
        else:
            self.rect(x, y, w, h, CELL, 6)
        for i, v in enumerate(notes):
            self.rect(x + i * cw + 3, y + h - 15 - (h - 22) * v / top, cw - 6, 9, colors[i], 3)

    def save(self, folder, name):
        arrows = ''.join('<marker id="a%s" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="%s"/></marker>' % (c[1:], c) for c in (CYAN, ORANGE, DIM, RED))
        (Path(folder) / name).write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" role="img">\n'
            '  <title>%s</title>\n  <defs>\n    <linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2a2a"/><stop offset="1" stop-color="#141414"/></linearGradient>\n'
            '    <filter id="glow" x="-80%%" y="-80%%" width="260%%" height="260%%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>\n    %s\n  </defs>\n'
            '  <rect width="%d" height="%d" rx="20" fill="url(#panel)"/>\n%s\n</svg>\n' % (
                self.w, self.h, self.w, self.h, self.title, arrows, self.w, self.h, '\n'.join(self.o)), encoding='utf-8')


def run(seed, steps, length, lock, octaves=2, entropy=0):
    t, out = Turing(seed, entropy), []
    for i in range(steps):
        t.step(length, lock(i) if callable(lock) else lock)
        out.append(t.note(octaves))
    return out


def settled(length, seed):
    """Register, das schon einen vollen Loop dieser Laenge enthaelt."""
    t = Turing(seed)
    for _ in range(16):
        t.step(length, 1.0)
    return t.reg


def db(h):
    return 20 * math.log10(max(abs(h), 1e-6))


def lowpass(poles, k, fc):
    """Kaskade aus Einpolern mit Rueckkopplung k, wie Ladder und 303."""
    return lambda u: db((1 + k) / ((1 + 1j * 2 ** ((u - fc) * 8)) ** poles + k))


def svf(r, fc, high=False):
    def f(u):
        w = 2 ** ((u - fc) * 8)
        return db((-w * w if high else 1) / (1 - w * w + 1j * r * w))
    return f


# Name, Zusatz, LED-Farbe, blinkend, Kurve, zweite Kurve (gestrichelt)
FILTERS = [
    ('Ladder', '24 dB low-pass', GREEN, False, lowpass(4, 2.7, 0.52), None),
    ('303', 'acid low-pass', YELLOW, False, lowpass(3, 4.6, 0.46), None),
    ('High-pass', 'thins out the low end', RED, True, svf(0.3, 0.5, True), None),
    ('LP ↔ HP', 'DJ filter on one knob', GREEN, True, svf(1.3, 0.62), svf(1.3, 0.38, True)),
    ('Comb', 'metallic and tuned', YELLOW, True,
     lambda u: db(0.36 / (1 - 0.8 * complex(math.cos(u * 10 * math.pi), math.sin(u * 10 * math.pi)))) - 1, None),
    ('LPG', 'the original', RED, False, svf(1.8, 0.45), None),
]


def curve(s, x, y, w, h, f, color, width, dash=''):
    """Frequenzgang -30...+15 dB im Rechteck, durchgezogen mit Flaeche."""
    pts = []
    for k in range(161):
        v = min(15.0, f(k / 160.0))
        if v >= -30:
            pts.append((x + w * k / 160.0, y + h * (15 - v) / 45.0))
    if not dash:
        s.add('<path d="M%.1f %.1f L%s L%.1f %.1f Z" fill="%s" fill-opacity="0.18"/>' % (
            pts[0][0], y + h, ' L'.join('%.1f %.1f' % q for q in pts), pts[-1][0], y + h, color))
    s.line(pts, color, width, dash=dash)


def main(folder):
    seed = 0x5a93  # Start-Pattern der Firmware

    # Hauptgrafik: vier Felder
    s = Svg(1200, 760, 'Padbangers Plaits: step sequencer, Turing Machine, quantizer and filters')
    def tile(col, row, title, sub):
        x, y = 24 + col * 584, 24 + row * 364
        s.rect(x, y, 568, 348, '#262625', 16, 'stroke="#3a3a38" stroke-width="2"')
        s.text(x + 28, y + 50, title, 36, WHITE, weight=700)
        s.text(x + 28, y + 84, sub, 25, DIM)
        return x, y

    # Step-Sequencer: Start-Pattern der Firmware (Seed 0) bei Dichte 8
    x, y = tile(0, 0, 'Step sequencer', '16 steps, new patterns in a click')
    steps = [-12, -10, -12, -9, -9, -9, -6, 0, 7, 8, 11, 8, -12, -12, -10, -9]
    plays, accents, now = {0, 2, 3, 6, 10, 11, 14, 15}, {7, 15}, 6
    for k, v in enumerate(steps):
        cx = x + 28 + k * 32
        s.rect(cx, y + 108, 28, 174, '#34342f' if k == now else CELL, 5)
        ny = y + 256 - (v + 12) * 6
        if k in plays:
            s.rect(cx + 1, ny, 26, 16, GREEN if k == now else ORANGE if k in accents else CYAN, 4,
                   'filter="url(#glow)"' if k == now else '')
        else:
            s.rect(cx + 2, ny + 1, 24, 14, 'none', 4, 'stroke="#55554f" stroke-width="2"')
        s.led(cx + 14, y + 310, GREEN if k == now else None, 8)

    # Turing Machine: das Register als Ring, daneben der eingefrorene Loop
    x, y = tile(1, 0, 'Turing Machine', 'random notes, locked into a loop')
    cx, cy, rad = x + 138, y + 216, 88
    s.add('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="#4a4a47" stroke-width="4"/>' % (cx, cy, rad))
    reg = settled(8, seed)
    for k in range(8):
        a = math.radians(-90 + k * 45)
        s.led(cx + rad * math.cos(a), cy + rad * math.sin(a), YELLOW if (reg >> k) & 1 else None, 17)
    s.knob(cx, cy - 8, 1.0, CYAN, 27)
    s.text(cx, cy + 50, 'LOCK', 20, WHITE, 'middle', 700)
    n = run(reg, 16, 8, 1.0)
    for k in range(2):
        s.rect(x + 268 + k * 138, y + 108, 134, 216, CELL, 6)
    for k, v in enumerate(n):
        s.rect(x + 272 + k * 16 + k // 8 * 10, y + 300 - 184 * v / max(n), 14, 16, ORANGE if k > 7 else CYAN, 4)

    # Quantizer: gleitende Spannung, daraus Toene in Phrygisch
    x, y = tile(0, 1, 'Quantizer', '7 scales, always in key')
    x0, y0, w, h = x + 28, y + 108, 512, 216
    s.rect(x0, y0, w, h, CELL, 6)
    cv = lambda u: 6 + 5.4 * math.sin(u * 6.6 - 1.1) * (0.55 + 0.45 * u)
    ypos = lambda v: y0 + h - 14 - (h - 28) * v / 12.0
    for v in PHRYGIAN + [12]:
        s.line([(x0 + 8, ypos(v)), (x0 + w - 8, ypos(v))], '#3a3a38', 2)
    pts = [(x0 + 10 + (w - 20) * k / 120.0, ypos(cv(k / 120.0))) for k in range(121)]
    cols, out = 16, []
    for k in range(cols):
        v = min(PHRYGIAN + [12], key=lambda q: abs(q - cv((k + 0.5) / cols)))
        out += [(x0 + 10 + (w - 20) * k / cols, ypos(v)), (x0 + 10 + (w - 20) * (k + 1) / cols, ypos(v))]
    s.line(pts, '#8a8a86', 3, dash='3 9')
    s.line(out, CYAN, 7)

    # Filter: fuenf Typen und das Low-Pass Gate
    x, y = tile(1, 1, 'Filters', '5 types with resonance, plus the LPG')
    for k, (name, _, c, _, f, f2) in enumerate(FILTERS):
        cx, cy = x + 28 + (k % 3) * 173, y + 104 + (k // 3) * 112
        s.rect(cx, cy, 166, 106, CELL, 8)
        s.text(cx + 12, cy + 27, name, 23, WHITE, weight=700)
        if f2:
            curve(s, cx + 10, cy + 32, 146, 66, f2, c, 3, '3 7')
        curve(s, cx + 10, cy + 32, 146, 66, f, c, 5)
    s.save(folder, 'plaits-banks.svg')

    # Feature Filter: 2 x 3 Frequenzgaenge, LED-Farben wie im Menue (LED 7)
    s = Svg(800, 600, 'Frequency responses of the six filter settings')
    for k, (name, sub, c, blink, f, f2) in enumerate(FILTERS):
        x, y = 20 + (k % 3) * 256, 20 + (k // 3) * 284
        s.rect(x, y, 248, 276, CELL, 12)
        s.led(x + 28, y + 34, c, 10, blink)
        s.text(x + 50, y + 43, name, 27, WHITE, weight=700)
        s.text(x + 18, y + 76, sub, 21, DIM)
        if f2:
            curve(s, x + 16, y + 92, 216, 168, f2, c, 4, '3 9')
        curve(s, x + 16, y + 92, 216, 168, f, c, 6)
    s.save(folder, 'plaits-filters.svg')

    # Feature Turing Machine: erst Zufall, dann Lock
    s = Svg(800, 420, 'Random notes, then locked into a loop')
    cx, cy, rad = 142, 196, 98
    s.add('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="#4a4a47" stroke-width="4"/>' % (cx, cy, rad))
    n, reg = max(((lambda t: ([(t.step(8, 0.5 if k < 16 else 1.0), t.note(2))[1] for k in range(32)], t.reg))(
        Turing(settled(8, seed), e * 7919)) for e in range(1, 400)),
        key=lambda r: (len(set(r[0][16:24])) + sum(a != b for a, b in zip(r[0][:8], r[0][8:16])), max(r[0][16:24]) - min(r[0][16:24])))
    assert n[16:24] == n[24:32] and n[:8] != n[8:16]
    for k in range(8):
        a = math.radians(-90 + k * 45)
        s.led(cx + rad * math.cos(a), cy + rad * math.sin(a), YELLOW if (reg >> k) & 1 else None, 18)
    s.knob(cx, cy - 8, 1.0, CYAN, 30)
    s.text(cx, cy + 54, 'LOCK', 21, WHITE, 'middle', 700)
    s.text(cx, 366, 'eight bits', 24, WHITE, 'middle', 700)
    s.text(cx, 394, 'on the LEDs', 21, DIM, 'middle')
    for k in range(4):
        x = 284 + k * 124
        s.rect(x, 40, 120, 296, CELL, 6)
        for m, v in enumerate(n[k * 8:k * 8 + 8]):
            s.rect(x + 5 + m * 14, 312 - 256 * v / 24.0, 12, 15, YELLOW if k < 2 else CYAN, 4)
    s.line([(530, 28), (530, 350)], WHITE, 3, dash='2 8')
    s.text(406, 366, 'random', 24, YELLOW, 'middle', 700)
    s.text(406, 394, 'new notes every time', 21, DIM, 'middle')
    s.text(654, 366, 'locked', 24, CYAN, 'middle', 700)
    s.text(654, 394, 'the loop repeats', 21, DIM, 'middle')
    s.save(folder, 'plaits-turing.svg')

    # Feature Quantizer: Spannung rein, Toene der Skala raus
    s = Svg(800, 420, 'The quantizer snaps a voltage to the notes of a scale')
    x0, y0, w, h = 236, 40, 540, 296
    s.rect(x0, y0, w, h, CELL, 6)
    cv = lambda u: 6 + 5.4 * math.sin(u * 6.6 - 1.1) * (0.55 + 0.45 * u)
    ypos = lambda v: y0 + h - 18 - (h - 36) * v / 12.0
    for v in PHRYGIAN + [12]:
        root = v % 12 == 0
        s.line([(x0 + 8, ypos(v)), (x0 + w - 8, ypos(v))], '#7a4a1c' if root else '#3a3a38', 2)
        s.text(x0 - 12, ypos(v) + 7, ['C', 'D♭', 'D', 'E♭', 'E', 'F', 'G♭', 'G', 'A♭', 'A', 'B♭', 'B'][v % 12], 20, ORANGE if root else DIM, 'end', 700 if root else 400)
    s.line([(x0 + 10 + (w - 20) * k / 120.0, ypos(cv(k / 120.0))) for k in range(121)], '#a8a8a3', 3, dash='3 9')
    out = []
    for k in range(16):
        v = min(PHRYGIAN + [12], key=lambda q: abs(q - cv((k + 0.5) / 16)))
        out += [(x0 + 10 + (w - 20) * k / 16, ypos(v)), (x0 + 10 + (w - 20) * (k + 1) / 16, ypos(v))]
    s.line(out, CYAN, 7)
    s.knob(100, 150, 0.5, ORANGE, 44)
    s.text(100, 236, 'FREQUENCY', 21, WHITE, 'middle', 700)
    s.text(100, 264, 'picks the root', 21, DIM, 'middle')
    s.line([(270, 376), (310, 376)], '#a8a8a3', 3, dash='3 9')
    s.text(322, 383, 'V/OCT in', 21, DIM)
    s.line([(470, 376), (510, 376)], CYAN, 7)
    s.text(526, 383, 'notes out, here Phrygian', 21, DIM)
    s.save(folder, 'plaits-quantizer.svg')

    # Feature V/OCT: mit Quantizer transponieren, ohne Quantizer Zufall
    s = Svg(800, 420, 'V/OCT transposes the line, or shuffles the steps')
    cols = [CYAN, ORANGE, GREEN]
    s.text(24, 48, 'Quantizer on', 25, WHITE, weight=700)
    s.text(24, 78, 'the whole line moves', 21, DIM)
    s.text(416, 48, 'Quantizer off', 25, WHITE, weight=700)
    s.text(416, 78, 'the steps play at random', 21, DIM)
    line, moves = [0, 7, 3, 8], [0, 3, 7]           # Halbtoene; Grundton C, E♭, G
    s.rect(24, 98, 360, 82, CELL, 6)
    cv = []
    for k, m in enumerate(moves):
        x = 24 + k * 120
        cv += [(x + 6, 164 - m * 7), (x + 114, 164 - m * 7)]
        s.rect(x + 1, 192, 118, 168, CELL, 6)
        for i, v in enumerate(line):
            s.rect(x + 9 + i * 26, 336 - (v + m) * 9.2, 22, 15, cols[k], 4)
        s.text(x + 60, 392, 'root ' + ['C', 'E♭', 'G'][k], 22, cols[k], 'middle', 700)
    s.line(cv, WHITE, 4)
    s.text(34, 124, 'V/OCT', 19, DIM)
    s.rect(416, 98, 360, 82, CELL, 6)
    s.line([(422, 164), (536, 164), (536, 114), (656, 114), (656, 164), (770, 164)], WHITE, 4)
    s.text(426, 124, 'V/OCT', 19, DIM)
    s.text(596, 142, '5 V', 21, WHITE, 'middle', 700)
    pattern = [0, 2, 0, 3, 5, 3, 7, 10, 8, 12, 8, 7]
    order = [0, 1, 2, 3, 9, 2, 7, 4, 8, 9, 10, 11]
    s.rect(416, 192, 360, 168, CELL, 6)
    for k, st in enumerate(order):
        x, c = 420 + k * 29.5, YELLOW if 4 <= k < 8 else CYAN
        s.rect(x + 2, 296 - pattern[st] * 7.5, 24, 15, c, 4)
        s.text(x + 14, 346, st + 1, 19, c, 'middle', 700)
    for k, (lab, c) in enumerate((('in order', CYAN), ('random', YELLOW), ('back in time', CYAN))):
        s.text(476 + k * 120, 392, lab, 20, c, 'middle', 700)
    s.save(folder, 'plaits-voct.svg')

    # Schieberegister
    s = Svg(1200, 560, 'How the shift register makes notes')
    bits = [1, 0, 1, 1, 0, 0, 1, 0]
    value = sum(b << i for i, b in enumerate(bits))
    raw = value / 255 * 24
    q = min(PHRYGIAN, key=lambda k: abs(k - raw))
    names = ['C', 'D♭', 'D', 'E♭', 'E', 'F', 'G♭', 'G', 'A♭', 'A', 'B♭', 'B']
    pills = [('8 bits', '%d of 255' % value), ('Range: 2 octaves', '%.1f semitones' % raw), ('Scale', 'Phrygian'), ('Note', names[q])]
    for i, (a, b) in enumerate(pills):
        x = 100 + i * 262
        s.rect(x, 40, 214, 84, '#262625', 12, 'stroke="%s" stroke-width="2"' % (ORANGE if i == 3 else '#4a4a47'))
        s.text(x + 107, 73, a, 20, DIM, 'middle')
        s.text(x + 107, 106, b, 25, ORANGE if i == 3 else WHITE, 'middle', 700)
        if i < 3:
            s.line([(x + 218, 82), (x + 254, 82)], DIM, 3, True)
    s.line([(207, 196), (207, 134)], DIM, 3, True)
    s.line([(140, 210), (140, 196), (1060, 196), (1060, 210)], DIM, 2)
    for i, b in enumerate(bits):
        x = 140 + i * 118
        s.rect(x, 224, 94, 94, '#3a3000' if b else CELL, 12, 'stroke="%s" stroke-width="3"' % (YELLOW if b else '#4a4a47'))
        s.text(x + 47, 288, b, 46, WHITE if b else '#8a8a86', 'middle', 700)
        s.text(x + 47, 350, 'LED %d' % (i + 1), 19, DIM, 'middle')
        if i < 7:
            s.line([(x + 97, 271), (x + 112, 271)], CYAN, 3, True)
    s.line([(1060, 271), (1120, 271), (1120, 450), (786, 450)], CYAN, 4, True)
    s.line([(414, 450), (70, 450), (70, 271), (130, 271)], CYAN, 4, True)
    s.rect(420, 400, 360, 100, '#262625', 14, 'stroke="%s" stroke-width="3"' % CYAN)
    s.knob(478, 450, 1.0, CYAN, 24)
    s.text(530, 442, 'LOCK', 28, WHITE, weight=700)
    s.text(530, 474, 'flip the bit or not?', 22, DIM)
    s.text(140, 415, 'newest bit', 20, DIM)
    s.text(1060, 415, 'oldest bit', 20, DIM, 'end')
    s.text(600, 538, 'Every clock pulse moves all bits one place to the right', 22, DIM, 'middle')
    s.save(folder, 'turing-register.svg')

    # Lock
    s = Svg(800, 640, 'The lock knob: frozen, random, double length')
    start = settled(8, seed)
    rows = [('Right', 'frozen loop', 1.0, [GREEN] * 8, False, 'AAA'),
            ('Centre', 'random', 0.5, [None, None, None, RED] + [None] * 4, False, 'ABC'),
            ('Left', 'double length', 0.0, [GREEN] * 8, True, 'ABA')]
    for r, (a, b, lock, leds, blink, seq) in enumerate(rows):
        y = 28 + r * 204
        s.knob(66, y + 58, lock, CYAN)
        s.text(24, y + 126, a, 24, WHITE, weight=700)
        s.text(24, y + 152, b, 20, DIM)
        s.leds(186, y + 10, leds, 18, 6, blink)
        n = run(start, 24, 8, lock)
        col = [{'A': CYAN, 'B': ORANGE, 'C': YELLOW}[seq[i // 8]] for i in range(24)]
        s.notes(212, y, 564, 146, n, 24, col, 8)
        for k in range(3):
            s.text(212 + 94 + k * 188, y + 172, {'AAA': ['pass 1', 'the same', 'the same'], 'ABC': ['pass 1', 'new', 'new again'], 'ABA': ['pass 1', 'inverted', 'pass 1 again']}[seq][k], 20, DIM, 'middle')
    s.save(folder, 'turing-lock.svg')

    # Laenge
    s = Svg(800, 560, 'Loop length 3, 5 and 8')
    for r, length in enumerate((3, 5, 8)):
        y = 28 + r * 176
        s.knob(66, y + 50, (length - 0.5) / 8, GREEN)
        s.text(24, y + 124, '%d steps' % length, 24, WHITE, weight=700)
        s.leds(186, y + 10, [GREEN if i < length else None for i in range(8)], 18, 6)
        n = run(settled(length, 0x5a96), 24, length, 1.0)
        s.notes(212, y, 564, 146, n, 24, [CYAN if (i // length) % 2 == 0 else ORANGE for i in range(24)], length)
    s.save(folder, 'turing-length.svg')

    # Tonumfang
    s = Svg(800, 440, 'Range of one, two and three octaves')
    for k, octv in enumerate((1, 2, 3)):
        x = 24 + k * 258
        s.rect(x, 24, 196, 290, CELL, 8)
        for o in range(1, 3):
            yy = 24 + 290 - 11 - 268 * o / 3
            s.line([(x + 6, yy), (x + 190, yy)], '#3a3a38', 1.5, dash='4 5')
        n = run(start, 8, 8, 1.0, octv)
        for i, v in enumerate(n):
            s.rect(x + 6 + i * 23, 24 + 290 - 16 - 268 * v / 36, 19, 10, CYAN, 3)
        lit = octv / 3 * 8 - 0.25
        s.leds(x + 216, 46, [RED if i < lit else None for i in range(8)], 34, 8)
        s.knob(x + 44, 374, octv / 3, RED, 24)
        s.text(x + 90, 383, '%d octave%s' % (octv, 's' if octv > 1 else ''), 24, WHITE, weight=700)
    s.save(folder, 'turing-range.svg')

    # Bits schreiben
    s = Svg(800, 470, 'Writing ones and zeros with the right button')
    def bitgrid(x0, title, sub, reg, writes, mark, color):
        t = Turing(reg)
        s.text(x0, 48, title, 26, WHITE, weight=700)
        s.text(x0, 78, sub, 20, DIM)
        s.rect(x0, 130, 350, 296, CELL, 8)
        for c in range(10):
            t.step(8, 1.0, writes.get(c))
            cx = x0 + 22 + c * 34
            if c in mark:
                s.line([(cx, 98), (cx, 120)], color, 4, True)
            for i in range(8):
                on = (t.reg >> i) & 1
                s.led(cx, 152 + i * 36, YELLOW if on else None, 9)
        s.text(x0 + 175, 454, 'time →', 20, DIM, 'middle')
    bitgrid(24, 'Click: write a 1', 'it moves down and comes back', 0, {0: 1, 3: 1}, {0, 3}, CYAN)
    bitgrid(426, 'Hold: write 0s', 'after one pass the loop is empty', 0xb5b5, {c: 0 for c in range(1, 10)}, set(range(1, 10)), CYAN)
    s.save(folder, 'turing-bits.svg')

    # CV
    s = Svg(800, 470, 'A gate at V/OCT opens the loop')
    x0, w = 24, 752
    cw = w / 32
    s.text(x0, 42, 'V/OCT', 22, WHITE, weight=700)
    s.text(x0 + 8 * cw + 8, 118, '−2.5 V: random', 20, ORANGE)
    s.line([(x0, 64), (x0 + 8 * cw, 64), (x0 + 8 * cw, 128), (x0 + 16 * cw, 128), (x0 + 16 * cw, 64), (x0 + w, 64)], ORANGE, 4)
    s.text(x0 + w, 42, '0 V: locked', 20, DIM, 'end')
    s.text(x0, 172, 'TRIG', 22, WHITE, weight=700)
    pts = []
    for i in range(32):
        a = x0 + i * cw
        pts += [(a, 212), (a, 186), (a + cw * .4, 186), (a + cw * .4, 212)]
    s.line(pts + [(x0 + w, 212)], GREEN, 2.5)
    # Die Firmware mischt Entropie in den Zufall (Stir); hier ein Verlauf, in
    # dem man die Aenderung gut sieht und der neue Loop abwechslungsreich ist.
    def readable(n):
        old, roll, new = n[:8], n[8:16], n[16:24]
        diff = lambda a, b: sum(x != y for x, y in zip(a, b))
        return (diff(old, roll) + diff(old, new) + len(set(new)), max(new) - min(new))
    n = max((run(start, 32, 8, lambda i: 0.5 if 8 <= i < 16 else 1.0, entropy=e * 7919)
             for e in range(1, 2000)), key=readable)
    s.notes(x0, 236, w, 170, n, 24, [CYAN] * 8 + [YELLOW] * 8 + [ORANGE] * 16, 8)
    for k, lab in enumerate(('loop', 'new notes', 'new loop', 'the same')):
        s.text(x0 + (k + .5) * w / 4, 438, lab, 20, DIM, 'middle')
    s.save(folder, 'turing-cv.svg')
    assert n[16:24] == n[24:32] and n[:8] != n[16:24]

    # Skalen
    s = Svg(800, 500, 'The seven scales and their LED colours')
    for i, nme in enumerate(names):
        s.text(318 + i * 39.5, 46, nme, 20, DIM, 'middle')
    for r, (name, color, blink, notes) in enumerate(SCALES):
        y = 66 + r * 59
        s.led(40, y + 21, color, 10, blink > 0)
        s.text(64, y + (18 if blink else 28), name, 22, WHITE, weight=700)
        if blink:
            s.text(64, y + 40, 'blinking' if blink == 1 else 'blinking fast', 17, DIM)
        for i in range(12):
            s.rect(301 + i * 39.5, y, 34, 42, (ORANGE if i == 0 else CYAN) if i in notes else CELL, 6)
    s.save(folder, 'plaits-scales.svg')


if __name__ == '__main__':
    main(sys.argv[1])
