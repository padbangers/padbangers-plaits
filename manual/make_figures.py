#!/usr/bin/env python3
"""Draws the step-sequencer figures of the Padbangers Plaits manual (SVG).

The pattern figures use real data from the firmware's own sequencer code:
build/test/seq_json.cc is compiled against plaits/step_sequencer.cc of the
Palette clone and run for seed 0 (the start pattern after flashing).

Each figure is written between markers in the manual sources:
    <!--FIG:name-->  ...generated svg...  <!--/FIG:name-->
Usage: python3 manual/make_figures.py      (updates manual.html and manual-en.html)
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
PALETTE = os.path.expanduser(
    os.environ.get('PLAITS_WORK', '~/Builds/plaits') + '/palette')
SOURCES = {'de': os.path.join(HERE, 'manual.html'),
           'en': os.path.join(HERE, 'manual-en.html')}

# Palette of the manual (Padbangers branding)
TEXT, DIM, PANEL, BG2, EDGE = '#2a2a28', '#5f6061', '#f4f3ef', '#e3e1da', '#c4c2ba'
RED, CYAN, ORANGE, DARK = '#e30613', '#1ec8e6', '#ff7a00', '#232323'
LED_G, LED_R, LED_Y, LED_OFF = '#34c759', '#ff3b30', '#ffcc00', '#ffffff'
FONT = 'Helvetica Neue, Helvetica, Arial, sans-serif'

SCALE = [0, 2, 3, 6, 7, 8, 11]  # Hungarian minor (step_sequencer.cc kScale)
# kDivide / kMultiply of step_sequencer.cc
SPEEDS = [('1/2', 8, 1), ('1/4', 4, 1), ('1/8', 2, 1), ('1/8T', 4, 3),
          ('1/16', 1, 1), ('1/16T', 2, 3), ('1/32', 1, 2), ('1/32T', 1, 3)]

T = {
  'de': dict(
    trig='TRIG', clock='Clock (16tel)', internal='ohne Kabel: 120 BPM intern',
    seq='Step-Sequencer', seq_sub='16 Steps · Pattern aus Seed',
    gate='Gate', pitch='Tonhöhe', accent='Akzent',
    voct='V/OCT', voct_sub='+ FREQUENCY = Grundton', model='Plaits-Modell',
    model_sub='jedes der 32 Modelle', lpg='LPG', out='OUT / AUX',
    knobs='Abschwächer im Sequencer-Modus', dens='Dichte', len='Länge', spd='Tempo',
    step='Step', from_d='ab Dichte', root='Grundton', oct_lo='−1 Oktave',
    oct_hi='+1 Oktave', acc_legend='Akzent', note_legend='Note',
    offbeat='Dub-Offbeat (3. Sechzehntel)', beat='Schlag',
    density='Dichte', plays='spielt', silent='stumm',
    length='Länge', loop='Wiederholung', clockrow='Clock-Pulse (16tel)',
    stop_gap='kein Puls für 4 Perioden', back='zurück auf Step 1',
    first='nächster Puls = Step 1', hiccup='kurzer Aussetzer: läuft weiter',
    menu='Sequencer spielen', on='Draußen LINKS 1 s: zurück in den Sequencer-Modus', off='LINKS Klick: Modus verlassen, Sequencer läuft weiter',
    left_btn='LINKS', left_hold='1 s halten: Sequencer an / aus', right_hold='1 s halten: Quantizer an / aus', pat='RECHTS Klick: neues Pattern',
    right_btn='RECHTS', right_short='kurz: Sequencer an/aus',
    right_long='1 s halten: neues Pattern', disp='Anzeige nach dem Drehen (1,5 s)',
    d_ex='Dichte 8', l_ex='Länge 16', s_ex='Tempo 1/16', t_ex='Tempo 1/16T',
    triplet='Tempo-Balken blinkt bei Triolen', semis='Halbtöne', names=['C', 'D', 'E♭', 'F♯', 'G', 'A♭', 'H'],
    degrees=['1', '2', '♭3', '♯4', '5', '♭6', '7'],
    knob_tim='TIMBRE', knob_fm='FM', knob_mor='MORPH', led='LED',
    tempo_steps='Steps pro Takt', pulses='Clock-Pulse',
  ),
  'en': dict(
    trig='TRIG', clock='clock (16ths)', internal='unpatched: 120 BPM internal',
    seq='Step sequencer', seq_sub='16 steps · pattern from a seed',
    gate='Gate', pitch='Pitch', accent='Accent',
    voct='V/OCT', voct_sub='+ FREQUENCY = root', model='Plaits model',
    model_sub='any of the 32 models', lpg='LPG', out='OUT / AUX',
    knobs='attenuverters in sequencer mode', dens='Density', len='Length', spd='Speed',
    step='Step', from_d='from density', root='root', oct_lo='−1 octave',
    oct_hi='+1 octave', acc_legend='accent', note_legend='note',
    offbeat='dub off-beat (3rd sixteenth)', beat='beat',
    density='Density', plays='plays', silent='silent',
    length='Length', loop='repeat', clockrow='clock pulses (16ths)',
    stop_gap='no pulse for 4 periods', back='back to step 1',
    first='next pulse = step 1', hiccup='short dropout: keeps going',
    menu='Playing the sequencer', on='Outside, LEFT 1 s: back into sequencer mode', off='LEFT click: leave the mode, the sequencer keeps running',
    left_btn='LEFT', left_hold='hold 1 s: sequencer on / off', right_hold='hold 1 s: quantizer on / off', pat='RIGHT click: new pattern',
    right_btn='RIGHT', right_short='short: sequencer on/off',
    right_long='hold 1 s: new pattern', disp='Display after a turn (1.5 s)',
    d_ex='density 8', l_ex='length 16', s_ex='speed 1/16', t_ex='speed 1/16T',
    triplet='speed bar blinks for triplets', semis='semitones', names=['C', 'D', 'E♭', 'F♯', 'G', 'A♭', 'B'],
    degrees=['1', '2', '♭3', '♯4', '5', '♭6', '7'],
    knob_tim='TIMBRE', knob_fm='FM', knob_mor='MORPH', led='LED',
    tempo_steps='steps per bar', pulses='clock pulses',
  ),
}


def pattern(seed=0):
    exe = '/tmp/padbangers_seq_json'
    src = os.path.join(PROJECT, 'build/test/seq_json.cc')
    seq = os.path.join(PALETTE, 'plaits/step_sequencer.cc')
    subprocess.check_call(['clang++', '-std=gnu++98', '-w', '-I' + PALETTE,
                           src, seq, '-o', exe])
    return json.loads(subprocess.check_output([exe, str(seed)]))['steps']


# ---------------------------------------------------------------- svg helpers
def svg(w, h, body, label):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
            'width="100%%" role="img" aria-label="%s" font-family="%s">%s</svg>'
            % (w, h, label, FONT, body))


def text(x, y, s, size=11, fill=TEXT, anchor='start', weight='normal', italic=False):
    st = ' font-style="italic"' if italic else ''
    return ('<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" '
            'font-weight="%s"%s>%s</text>' % (x, y, size, fill, anchor, weight, st, s))


def rect(x, y, w, h, fill=PANEL, stroke=EDGE, sw=1, r=4, extra=''):
    return ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" '
            'stroke="%s" stroke-width="%s"%s/>' % (x, y, w, h, r, fill, stroke, sw, extra))


def line(x1, y1, x2, y2, stroke=DIM, sw=1, dash=None, marker=False):
    d = ' stroke-dasharray="%s"' % dash if dash else ''
    m = ' marker-end="url(#arr)"' if marker else ''
    return ('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" '
            'stroke-width="%s"%s%s/>' % (x1, y1, x2, y2, stroke, sw, d, m))


def circle(x, y, r, fill, stroke='#555', sw=0.8):
    return '<circle cx="%.1f" cy="%.1f" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (
        x, y, r, fill, stroke, sw)


ARROW = ('<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" '
         'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker></defs>' % DIM)


def box(x, y, w, h, title, sub=None, fill=PANEL, stroke=EDGE, tcol=TEXT, scol=DIM):
    b = rect(x, y, w, h, fill, stroke, 1.2, 6)
    if sub:
        b += text(x + w / 2, y + h / 2 - 3, title, 13, tcol, 'middle', 'bold')
        b += text(x + w / 2, y + h / 2 + 13, sub, 10, scol, 'middle')
    else:
        b += text(x + w / 2, y + h / 2 + 4.5, title, 13, tcol, 'middle', 'bold')
    return b


# ---------------------------------------------------------------- figures
def fig_flow(t):
    W, H = 720, 250
    b = ARROW
    # inputs
    b += box(10, 30, 130, 54, t['trig'], t['clock'])
    b += text(75, 100, t['internal'], 9.5, DIM, 'middle', italic=True)
    b += box(10, 160, 130, 54, t['voct'], t['voct_sub'])
    # sequencer
    b += rect(200, 20, 190, 120, '#e8f8fc', CYAN, 1.6, 8)
    b += text(295, 48, t['seq'], 14, TEXT, 'middle', 'bold')
    b += text(295, 65, t['seq_sub'], 10, DIM, 'middle')
    for i in range(16):
        x = 212 + i * 10.6
        col = ORANGE if i in (7, 15) else (CYAN if i % 4 == 2 else '#ffffff')
        b += rect(x, 78, 8.6, 14, col, EDGE, 0.7, 1.5)
    b += text(295, 110, '%s · %s · %s' % (t['dens'], t['len'], t['spd']), 10, DIM, 'middle')
    b += text(295, 126, t['knobs'], 9, DIM, 'middle', italic=True)
    b += line(140, 57, 198, 57, marker=True)
    # outputs of sequencer
    b += line(390, 45, 468, 45, marker=True)
    b += text(398, 39, t['gate'], 10.5, TEXT, 'start', 'bold')
    b += line(390, 80, 468, 80, marker=True)
    b += text(398, 74, t['accent'], 10.5, ORANGE, 'start', 'bold')
    b += line(390, 115, 430, 115)
    b += line(430, 115, 430, 175)
    b += text(398, 109, t['pitch'], 10.5, TEXT, 'start', 'bold')
    # pitch sum
    b += line(140, 187, 418, 187, marker=True)
    b += circle(430, 187, 12, '#ffffff', DIM, 1.2) + text(430, 192, '+', 15, TEXT, 'middle', 'bold')
    b += line(430, 175, 430, 176, marker=True)
    b += line(442, 187, 468, 150, marker=True)
    # voice
    b += rect(470, 25, 120, 150, PANEL, EDGE, 1.4, 8)
    b += text(530, 92, t['model'], 13, TEXT, 'middle', 'bold')
    b += text(530, 108, t['model_sub'], 9.5, DIM, 'middle')
    b += line(590, 100, 618, 100, marker=True)
    b += box(620, 78, 44, 44, t['lpg'])
    b += line(664, 100, 690, 100, marker=True)
    b += text(694, 104, 'OUT', 10.5, TEXT, 'start', 'bold')
    return svg(W, H, b, t['seq'])


def fig_pattern(t, steps):
    W, H = 720, 330
    x0, y0, cw, rh = 70, 24, 36, 9.4  # cell width, row height (per semitone)
    rows = list(range(12, -13, -1))   # semitones top to bottom
    b = ''
    gh = len(rows) * rh
    # off-beat columns
    for i in range(16):
        if i % 4 == 2:
            b += rect(x0 + i * cw, y0, cw, gh, '#e8f8fc', 'none', 0, 0)
    # scale rows
    for k, s in enumerate(rows):
        y = y0 + k * rh
        pc = s % 12
        if pc in SCALE:
            b += line(x0, y + rh / 2, x0 + 16 * cw, y + rh / 2, '#d9d7cf', 0.6)
            name = t['names'][SCALE.index(pc)]
            bold = 'bold' if pc == 0 else 'normal'
            col = RED if s == 0 else DIM
            b += text(x0 - 8, y + rh / 2 + 3.5, name, 9.5, col, 'end', bold)
    # beat lines
    for i in range(17):
        x = x0 + i * cw
        b += line(x, y0, x, y0 + gh, EDGE if i % 4 else DIM, 0.6 if i % 4 else 1.1)
    # octave brackets
    for lo, hi, lab in ((-12, -1, t['oct_lo']), (0, 11, t['root']), (12, 12, t['oct_hi'])):
        ya = y0 + rows.index(hi) * rh + 1
        yb = y0 + rows.index(lo) * rh + rh - 1
        xb = x0 + 16 * cw + 10
        b += line(xb, ya, xb, yb, DIM, 1)
        b += text(xb + 6, (ya + yb) / 2 + 3.5, lab, 9.5, DIM)
    # notes
    for i, st in enumerate(steps):
        y = y0 + rows.index(st['note']) * rh
        col = ORANGE if st['accent'] else TEXT
        b += rect(x0 + i * cw + 4, y + 0.6, cw - 8, rh - 1.2, col, 'none', 0, 2)
    # step numbers and density thresholds
    yb = y0 + gh
    b += text(x0 - 8, yb + 16, t['step'], 9.5, DIM, 'end')
    b += text(x0 - 8, yb + 36, t['from_d'], 9.5, DIM, 'end')
    for i, st in enumerate(steps):
        cx = x0 + i * cw + cw / 2
        b += text(cx, yb + 16, str(i + 1), 10, TEXT, 'middle', 'bold' if i % 4 == 0 else 'normal')
        d = st['from_density']
        fill = CYAN if d <= 4 else ('#9fe3f0' if d <= 8 else BG2)
        b += rect(cx - 11, yb + 23, 22, 18, fill, EDGE, 0.7, 3)
        b += text(cx, yb + 36, str(d), 10, TEXT, 'middle', 'bold' if d <= 4 else 'normal')
    # legend
    ly = yb + 60
    b += rect(x0, ly - 8, 16, 8, TEXT, 'none', 0, 2) + text(x0 + 22, ly, t['note_legend'], 10)
    b += rect(x0 + 80, ly - 8, 16, 8, ORANGE, 'none', 0, 2) + text(x0 + 102, ly, t['acc_legend'], 10)
    b += rect(x0 + 170, ly - 9, 16, 10, '#e8f8fc', CYAN, 0.6, 1) + text(x0 + 192, ly, t['offbeat'], 10)
    return svg(W, H, b, t['seq'])


def fig_density(t, steps):
    W, H = 720, 200
    x0, y0, cw, rh = 110, 22, 34, 24
    dens = [1, 2, 4, 8, 12, 16]
    b = ''
    for i in range(16):
        b += text(x0 + i * cw + cw / 2, y0 - 6, str(i + 1), 9.5, DIM, 'middle',
                  'bold' if i % 4 == 0 else 'normal')
    for r, d in enumerate(dens):
        y = y0 + r * rh
        b += text(x0 - 10, y + rh / 2 + 4, '%s %d' % (t['density'], d), 10.5, TEXT, 'end', 'bold')
        for i, st in enumerate(steps):
            on = st['from_density'] <= d
            new = st['from_density'] == d
            fill = (CYAN if not new else '#0f8fa6') if on else '#ffffff'
            if on and st['accent']:
                fill = ORANGE
            b += rect(x0 + i * cw + 2, y + 3, cw - 4, rh - 6, fill, EDGE, 0.7, 3)
        b += line(x0 + 4 * cw, y + 2, x0 + 4 * cw, y + rh - 2, DIM, 0.8)
    for k in (4, 8, 12):
        b += line(x0 + k * cw, y0, x0 + k * cw, y0 + len(dens) * rh, DIM, 0.9)
    ly = y0 + len(dens) * rh + 18
    b += rect(x0, ly - 9, 16, 11, CYAN, EDGE, 0.6, 2) + text(x0 + 22, ly, t['plays'], 10)
    b += rect(x0 + 90, ly - 9, 16, 11, ORANGE, EDGE, 0.6, 2) + text(x0 + 112, ly, t['acc_legend'], 10)
    b += rect(x0 + 190, ly - 9, 16, 11, '#ffffff', EDGE, 0.6, 2) + text(x0 + 212, ly, t['silent'], 10)
    return svg(W, H, b, t['density'])


def fig_length(t):
    W, H = 720, 130
    x0, y0, cw, rh = 110, 24, 34, 26
    rows = [16, 12, 5]
    shades = [CYAN, '#9fe3f0']
    b = text(x0 - 10, y0 - 7, t['pulses'], 9.5, DIM, 'end')
    for i in range(16):
        b += text(x0 + i * cw + cw / 2, y0 - 7, str(i + 1), 9.5, DIM, 'middle')
    for r, L in enumerate(rows):
        y = y0 + r * rh
        b += text(x0 - 10, y + rh / 2 + 4, '%s %d' % (t['length'], L), 10.5, TEXT, 'end', 'bold')
        for i in range(16):
            loop = i // L
            b += rect(x0 + i * cw + 2, y + 3, cw - 4, rh - 6, shades[loop % 2], EDGE, 0.7, 3)
            b += text(x0 + i * cw + cw / 2, y + rh / 2 + 4, str(i % L + 1), 10, TEXT, 'middle',
                      'bold' if i % L == 0 else 'normal')
    return svg(W, H, b, t['length'])


def fig_speed(t):
    W, H = 720, 262
    x0, y0, rh = 110, 34, 24
    pulses = 16
    pw = (W - x0 - 20) / pulses
    b = text(x0 - 10, y0 + 4, t['clockrow'], 9.5, DIM, 'end')
    for p in range(pulses + 1):
        x = x0 + p * pw
        b += line(x, y0 - 8, x, y0 + 8, TEXT if p % 4 == 0 else DIM, 1.6 if p % 4 == 0 else 1)
        if p < pulses and p % 4 == 0:
            b += text(x + 3, y0 - 12, '%s %d' % (t['beat'], p // 4 + 1), 9, DIM)
    for r, (name, div, mul) in enumerate(SPEEDS):
        y = y0 + 26 + r * rh
        trip = name.endswith('T')
        b += text(x0 - 10, y + 4, name, 11, LED_R if trip else TEXT, 'end', 'bold')
        b += line(x0, y, x0 + pulses * pw, y, '#d9d7cf', 0.8)
        k = 0
        while True:
            tpos = k * div / float(mul)
            if tpos >= pulses - 1e-6:
                break
            b += circle(x0 + tpos * pw, y, 5.2, LED_R if trip else CYAN, '#555', 0.6)
            k += 1
        if name == '1/16':
            b += text(x0 + pulses * pw + 4, y + 4, '←', 10, DIM)
    return svg(W, H, b, t['spd'])


def fig_clockstop(t):
    W, H = 720, 125
    x0, y = 30, 58
    pw = 40
    b = ARROW
    b += text(x0, 20, t['clockrow'], 9.5, DIM)
    seq = [(0, '1'), (1, '2'), (2, '3'), (3, '4'), (4, '5'), (5, '6'),
           (11.2, '1'), (12.2, '2'), (13.2, '3'), (14.2, '4')]
    for p, s in seq:
        x = x0 + p * pw
        b += rect(x - 3, y - 18, 6, 18, TEXT, 'none', 0, 1)
        first = s == '1' and p > 0
        b += rect(x - 12, y + 8, 24, 20, ORANGE if first else CYAN, EDGE, 0.7, 3)
        b += text(x, y + 22, s, 10.5, TEXT, 'middle', 'bold')
    # gap
    gx1, gx2 = x0 + 5 * pw + 12, x0 + 11.2 * pw - 12
    b += rect(gx1, y - 26, gx2 - gx1, 58, '#f7d9dc', RED, 0.8, 4, ' stroke-dasharray="4 3"')
    b += text((gx1 + gx2) / 2, y - 2, t['stop_gap'], 10.5, RED, 'middle', 'bold')
    b += text((gx1 + gx2) / 2, y + 14, '→ ' + t['back'], 10.5, TEXT, 'middle')
    b += text(x0 + 11.2 * pw, y + 48, t['first'], 10, TEXT, 'middle', 'bold')
    return svg(W, H, b, t['stop_gap'])


def led_row(x, y, colors, r=7, gap=19):
    b = ''
    for i, c in enumerate(colors):
        b += circle(x + i * gap, y, r, c)
    return b


def knob(x, y, label, role):
    b = circle(x, y, 17, '#3a3a38', '#1a1a1a', 1)
    b += line(x, y, x, y - 14, '#ffffff', 2.2)
    b += text(x, y + 32, label, 9.5, DIM, 'middle')
    b += text(x, y + 46, role, 11, TEXT, 'middle', 'bold')
    return b


def fig_menu(t):
    W, H = 720, 300
    b = ''
    # left panel: gestures
    b += rect(10, 10, 330, 280, PANEL, EDGE, 1.2, 8)
    b += text(26, 34, t['menu'], 13, TEXT, 'start', 'bold')
    # LEFT: sequencer mode on
    b += rect(26, 46, 60, 28, DARK, '#000', 1, 5) + text(56, 64, t['left_btn'], 10, '#ffffff', 'middle', 'bold')
    b += text(96, 65, t['left_hold'], 10.5, TEXT, 'start', 'bold')
    # RIGHT held + attenuverters
    b += rect(26, 84, 60, 28, DARK, '#000', 1, 5) + text(56, 102, t['right_btn'], 10, '#ffffff', 'middle', 'bold')
    b += text(96, 103, t['right_hold'], 10.5, TEXT, 'start', 'bold')
    b += knob(70, 140, t['knob_tim'], t['dens'])
    b += knob(175, 140, t['knob_fm'], t['len'])
    b += knob(280, 140, t['knob_mor'], t['spd'])
    b += text(70, 202, '1 … 16', 9.5, DIM, 'middle')
    b += text(175, 202, '1 … 16', 9.5, DIM, 'middle')
    b += text(280, 202, '1/2 … 1/32T', 9.5, DIM, 'middle')
    b += line(26, 218, 324, 218, EDGE, 0.8)
    b += text(26, 238, t['pat'], 10, TEXT)
    b += text(26, 256, t['off'], 10, TEXT)
    b += text(26, 274, t['on'], 10, TEXT)
    # right panel: displays
    b += rect(360, 10, 350, 280, PANEL, EDGE, 1.2, 8)
    b += text(376, 34, t['disp'], 13, TEXT, 'start', 'bold')
    ex = [
        (t['d_ex'], [LED_G] * 4 + [LED_OFF] * 4),
        (t['l_ex'], [LED_Y] * 8),
        (t['s_ex'], [LED_R] * 5 + [LED_OFF] * 3),
        (t['t_ex'], [LED_R] * 6 + [LED_OFF] * 2),
    ]
    for k, (lab, colors) in enumerate(ex):
        y = 70 + k * 50
        b += text(376, y + 4, lab, 10.5, TEXT, 'start', 'bold')
        b += led_row(500, y, colors)
        for i in range(8):
            b += text(500 + i * 19, y + 19, str(i + 1), 7.5, DIM, 'middle')
    b += text(376, 274, t['triplet'], 9.5, LED_R, 'start', 'bold')
    return svg(W, H, b, t['menu'])


def fig_scale(t):
    W, H = 720, 170
    x0, y0, ww, wh = 140, 22, 46, 110
    whites = [0, 2, 4, 5, 7, 9, 11, 12]
    blacks = {1: 0, 3: 1, 6: 3, 8: 4, 10: 5}
    b = ''
    def label_for(s):
        pc = s % 12
        return t['names'][SCALE.index(pc)] if pc in SCALE else None
    for k, s in enumerate(whites):
        on = (s % 12) in SCALE
        b += rect(x0 + k * ww, y0, ww, wh, '#bfeef8' if on else '#ffffff', '#555', 1, 2)
        if on:
            idx = SCALE.index(s % 12)
            b += circle(x0 + k * ww + ww / 2, y0 + wh - 22, 11, CYAN if s % 12 else RED, '#555', 0.6)
            b += text(x0 + k * ww + ww / 2, y0 + wh - 18, t['degrees'][idx] if s < 12 else '8', 10, '#ffffff' if s % 12 == 0 else TEXT, 'middle', 'bold')
            b += text(x0 + k * ww + ww / 2, y0 + wh + 16, label_for(s), 11, TEXT, 'middle', 'bold')
    for s, k in blacks.items():
        x = x0 + (k + 1) * ww - 14
        on = s in SCALE
        b += rect(x, y0, 28, 68, CYAN if on else '#2a2a28', '#111', 1, 2)
        if on:
            idx = SCALE.index(s)
            b += text(x + 14, y0 + 58, t['degrees'][idx], 9.5, TEXT, 'middle', 'bold')
            b += text(x + 14, y0 - 6, label_for(s), 10.5, TEXT, 'middle', 'bold')
    # interval steps
    steps = [SCALE[i + 1] - SCALE[i] for i in range(6)] + [12 - SCALE[6]]
    b += text(x0 + 8 * ww + 22, y0 + 40, '%s:' % t['semis'], 10, DIM)
    b += text(x0 + 8 * ww + 22, y0 + 58, ' – '.join(str(s) for s in steps), 12, TEXT, 'start', 'bold')
    return svg(W, H, b, 'scale')


def build(lang, steps):
    t = T[lang]
    return {
        'flow': fig_flow(t),
        'pattern': fig_pattern(t, steps),
        'density': fig_density(t, steps),
        'length': fig_length(t),
        'speed': fig_speed(t),
        'clockstop': fig_clockstop(t),
        'menu': fig_menu(t),
        'scale': fig_scale(t),
    }


def main():
    steps = pattern(0)
    for lang, path in SOURCES.items():
        if not os.path.exists(path):
            print('skip (missing):', path)
            continue
        html = open(path, encoding='utf-8').read()
        figs = build(lang, steps)
        for name, s in figs.items():
            pat = re.compile(r'(<!--FIG:%s-->).*?(<!--/FIG:%s-->)' % (name, name), re.S)
            if not pat.search(html):
                print('%s: marker for %s missing' % (lang, name))
                continue
            html = pat.sub(lambda m: m.group(1) + s + m.group(2), html)
        open(path, 'w', encoding='utf-8').write(html)
        print('updated', path)


if __name__ == '__main__':
    main()
