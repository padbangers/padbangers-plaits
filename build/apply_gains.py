#!/usr/bin/env python3
"""Setzt die gemessenen, angeglichenen Pegel (build/gains.json) in die von
Palette erzeugte engine_config.h ein. Aufruf: apply_gains.py gains.json config.h

Pro Modell zwei Werte: OUT, AUX. Negativ = mit Limiter (Voice::Init in
voice.cc). Modelle, die in der Tabelle fehlen, behalten den Katalogwert.
"""
import json
import re
import sys

table = json.load(open(sys.argv[1]))["gains"]
text = open(sys.argv[2]).read()
missing = []


def replace(match):
    name = match.group(1)
    if name not in table:
        missing.append(name)
        return match.group(0)
    out, aux = table[name]
    return "RegisterInstance(&%s_, %s, %.3ff, %.3ff)" % (
        name, match.group(2), out, aux)


text, count = re.subn(
    r"RegisterInstance\(&(\w+)_, (\w+), -?[\d.]+f, -?[\d.]+f\)", replace, text)
if not count:
    sys.exit("apply_gains: keine Modelle in %s gefunden" % sys.argv[2])
open(sys.argv[2], "w").write(text)
print("Pegel angeglichen: %d Modelle, ohne Messwert: %s" % (
    count - len(missing), ", ".join(missing) or "keine"))
