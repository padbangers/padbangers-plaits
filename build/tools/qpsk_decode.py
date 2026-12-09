"""Decode a Mutable Instruments stm_audio_bootloader QPSK WAV back to a .bin.
Params (plaits): sr 48000, carrier 6000, bitrate 12000, packet 256, scrambled, page 2048.
"""
import sys, wave, array, math, zlib

src, dst = sys.argv[1], sys.argv[2]
w = wave.open(src, 'rb')
assert w.getframerate() == 48000 and w.getsampwidth() == 2 and w.getnchannels() == 1
raw = array.array('h', w.readframes(w.getnframes()))
n = len(raw)
SPS = 8
sinv = [math.sin(2 * math.pi * k / 8) for k in range(8)]
cosv = [math.cos(2 * math.pi * k / 8) for k in range(8)]

# try all 8 alignments, pick one with best energy separation
def demod(off):
    syms = []
    for s in range(off, n - 8, 8):
        q = sum(raw[s + k] * sinv[(s + k) % 8] for k in range(8))
        i = sum(raw[s + k] * cosv[(s + k) % 8] for k in range(8))
        syms.append((1 if q > 0 else 0) | ((1 if i > 0 else 0) << 1))
    return syms

syms = demod(0)
# bytes per symbol position: search preamble 0x99*4 0xcc*4
def b2s(b):
    return [(b >> 6) & 3, (b >> 4) & 3, (b >> 2) & 3, b & 3]
pre = []
for b in [0x99] * 4 + [0xcc] * 4:
    pre += b2s(b)
pre = tuple(pre)

state = 0
def descramble(data):
    global state
    out = bytearray(len(data))
    for k, b in enumerate(data):
        out[k] = b ^ (state >> 24)
        state = (state * 1664525 + 1013904223) & 0xffffffff
    return bytes(out)

out = bytearray()
pos = 0
L = len(syms)
npk = bad = 0
plen = 260 * 4
while pos < L - len(pre):
    if tuple(syms[pos:pos + len(pre)]) == pre:
        st = pos + len(pre)
        body = syms[st:st + plen]
        if len(body) < plen:
            break
        bs = bytearray()
        for j in range(0, plen, 4):
            bs.append((body[j] << 6) | (body[j+1] << 4) | (body[j+2] << 2) | body[j+3])
        data, crc = bytes(bs[:256]), int.from_bytes(bs[256:], 'big')
        if zlib.crc32(data) & 0xffffffff != crc:
            bad += 1
        out += descramble(data)
        npk += 1
        pos = st + plen
    else:
        pos += 1
open(dst, 'wb').write(out)
print('packets', npk, 'bad crc', bad, 'bytes', len(out))
