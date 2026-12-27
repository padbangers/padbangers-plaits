#!/usr/bin/env python3
"""Grafiken der Website-Seite /plaits.html (SVG): Banner, Turing Machine, Skalen.
Aufruf: python3 make_techno_web.py ZIELORDNER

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


def main(folder):
    seed = 0x5a93  # Start-Pattern der Firmware

    # Banner
    s = Svg(1200, 560, 'Padbangers Plaits 2.0')
    s.text(70, 120, 'Padbangers Plaits', 58, WHITE, weight=700)
    s.text(620, 120, '2.0', 58, '#ff7a00', weight=700)
    s.text(70, 170, 'Alternative firmware for Mutable Instruments Plaits', 26, DIM)
    for k, (name, c) in enumerate((('Orange', ORANGE), ('Green', GREEN), ('Red', RED), ('Yellow', YELLOW))):
        x = 190 + k * 273
        s.add('<circle cx="%d" cy="310" r="50" fill="%s" filter="url(#glow)"/>' % (x, c))
        s.text(x, 410, name, 28, c, 'middle', 700)
    s.text(600, 482, 'Original · Alt Sounds · Techno', 28, WHITE, 'middle', 700)
    s.text(600, 522, 'step sequencer · Turing Machine · quantizer · filters', 24, DIM, 'middle')
    s.save(folder, 'plaits-banks.svg')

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
        s.rect(x, 224, 94, 94, '#3d2208' if b else CELL, 12, 'stroke="%s" stroke-width="3"' % (ORANGE if b else '#4a4a47'))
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
                s.led(cx, 152 + i * 36, ORANGE if on else None, 9)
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
