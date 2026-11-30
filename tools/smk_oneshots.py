#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""LOOM-837's one-shots: five short sounds made from scratch (no recordings), for the SMK-37's kits
(tools/gen_kits.py SMK_KITS) and anyone's tracks. Written as 32 kHz mono WAVs into smk37/sounds/:

  hey      a shouted "hey!" from three voices (formant synthesis)          user 1   (16 kHz in the bank)
  swell    a reverse cymbal: a metallic wash rising to a hard stop         user 2   (16 kHz)
  subdrop  a sine falling from 145 Hz to 35 Hz, slightly driven            user 3   (11 kHz)
  knock    a wood knock: three damped modes and a click                    user 4   (16 kHz)
  paper    a paper hit: a soft thump and a crackle                         user 5   (16 kHz)

  tools/smk_oneshots.py [OUTDIR]      (pure Python; the same bytes every run)
Load them, in this order, with LOOM-8's sounds after (SMK37.md):
  tools/loom_samples.py load smk37/sounds/hey.wav%16k smk37/sounds/swell.wav%16k smk37/sounds/subdrop.wav%11k
      smk37/sounds/knock.wav%16k smk37/sounds/paper.wav%16k"""
import math
import random
import struct
import sys
import wave
from pathlib import Path

FS = 32000
TAU = 2 * math.pi


def write(path, x):
    peak = max(1e-9, max(abs(v) for v in x))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes(b"".join(struct.pack("<h", int(round(v / peak * 0.89 * 32767))) for v in x))


class Reso:
    """a two-pole resonator, its gain near 1 at the centre"""
    def __init__(self, f, bw):
        self.set(f, bw)
        self.y1 = self.y2 = 0.0

    def set(self, f, bw):
        r = math.exp(-math.pi * bw / FS)
        self.a1, self.a2, self.g = 2 * r * math.cos(TAU * f / FS), r * r, 1 - r

    def __call__(self, x):
        y = self.g * x + self.a1 * self.y1 - self.a2 * self.y2
        self.y2, self.y1 = self.y1, y
        return y


def highpass(x, f):
    a = math.exp(-TAU * f / FS)
    out, px, py = [], 0.0, 0.0
    for v in x:
        py = a * (py + v - px)
        px = v
        out.append(py)
    return out


def lowpass(x, f):
    a = math.exp(-TAU * f / FS)
    out, y = [], 0.0
    for v in x:
        y = (1 - a) * v + a * y
        out.append(y)
    return out


def formant_gain(f, formants):
    g = 1.0
    for F, B in formants:
        g /= math.sqrt((1 - (f / F) ** 2) ** 2 + (f * B / (F * F)) ** 2)
    return g


def hey(rng):
    n = int(0.40 * FS)
    out = [0.0] * n
    E = [(560, 90), (1850, 110), (2500, 150)]            # /e/ ...
    I = [(400, 80), (2000, 110), (2600, 150)]            # ... to /I/
    for f0s, lag, fs_, gain in ((1.0, 0.0, 1.0, 1.0), (1.035, 0.009, 1.06, 0.8), (0.965, 0.017, 0.95, 0.8)):
        ph = [0.0] * 40
        h1 = h2 = None
        hres = [Reso(f * fs_, b * 2) for f, b in E]
        for i in range(n):
            t = i / FS - lag
            if t < 0:
                continue
            m = min(1.0, max(0.0, (t - 0.11) / 0.18))
            m = m * m * (3 - 2 * m)
            fm = [((1 - m) * e[0] + m * k[0]) * fs_ for e, k in zip(E, I)]
            form = [(f, b) for f, (_, b) in zip(fm, E)]
            # the /h/: breath through the vowel's shape, then the voice
            asp = math.exp(-((t - 0.035) / 0.03) ** 2) if t < 0.09 else 0.0
            v = 0.0
            if asp > 1e-4:
                for r, f in zip(hres, fm):
                    r.set(f, 220)
                nz = rng.uniform(-1, 1)
                v += asp * 0.15 * sum(r(nz) for r in hres)
            env = min(1.0, max(0.0, (t - 0.045) / 0.02)) * (1.0 if t < 0.25 else math.exp(-(t - 0.25) / 0.05))
            if env > 1e-4:
                f0 = (255 - 45 * min(1.0, t / 0.35)) * f0s * (1 + 0.004 * math.sin(TAU * 5.5 * t))
                if h1 is None or i % 32 == 0:
                    h1 = [0.0] * 40
                    for k in range(1, 40):
                        fk = k * f0
                        if fk < 7500:
                            h1[k] = formant_gain(fk, form) / (k ** 1.1)
                s = 0.0
                for k in range(1, 40):
                    if h1[k]:
                        ph[k] = (ph[k] + TAU * k * f0 / FS) % TAU
                        s += h1[k] * math.sin(ph[k])
                v += env * 0.05 * s
            out[i] += gain * v
    return highpass(out, 90)


def swell(rng):
    n = int(0.80 * FS)
    freqs = (205.3, 304.4, 369.6, 522.7, 540.0, 800.0)   # six square waves, a cymbal's metal
    ph = [rng.random() for _ in freqs]
    x = []
    for i in range(n):
        s = 0.0
        for k, f in enumerate(freqs):
            ph[k] = (ph[k] + f * 1.7 / FS) % 1.0
            s += 1.0 if ph[k] < 0.5 else -1.0
        x.append(s * 0.12 + rng.uniform(-1, 1) * 0.5)
    x = highpass(highpass(x, 1800), 1800)
    sheen = Reso(5200, 2200)
    x = [v + 1.5 * sheen(v) for v in x]
    fwd = [v * math.exp(-i / FS / 0.30) for i, v in enumerate(x)]
    rev = fwd[::-1]
    k = int(0.003 * FS)
    for j in range(k):                                    # (3 ms at the stop: no click)
        rev[n - 1 - j] *= j / k
    return rev


def subdrop(rng):
    n = int(0.55 * FS)
    x, ph = [], 0.0
    for i in range(n):
        t = i / FS
        f = 35 + 110 * math.exp(-t / 0.12)
        ph += TAU * f / FS
        env = min(1.0, t / 0.003) * math.exp(-t / 0.22) * (1.0 if t < 0.5 else (0.55 - t) / 0.05)
        x.append(math.tanh(1.6 * math.sin(ph)) * env)
    return x


def knock(rng):
    n = int(0.15 * FS)
    modes = ((520, 0.045, 1.0), (1380, 0.020, 0.45), (2650, 0.010, 0.25))
    x = []
    for i in range(n):
        t = i / FS
        v = sum(a * math.exp(-t / d) * math.sin(TAU * f * t) for f, d, a in modes)
        if i < int(0.002 * FS):
            v += rng.uniform(-1, 1) * 0.5 * (1 - t / 0.002)
        x.append(v)
    return highpass(x, 120)


def paper(rng):
    n = int(0.22 * FS)
    thump = lowpass([rng.uniform(-1, 1) for _ in range(n)], 900)
    x = [thump[i] * 3.0 * math.exp(-i / FS / 0.018) for i in range(n)]
    bp = Reso(4200, 2600)
    for _ in range(14):                                   # the crackle: short bursts, fewer later
        at = int(abs(rng.gauss(0, 0.07)) * FS)
        ln = int(rng.uniform(0.001, 0.004) * FS)
        a = rng.uniform(0.3, 1.0) * math.exp(-at / FS / 0.09)
        for j in range(ln):
            if at + j < n:
                x[at + j] += a * rng.uniform(-1, 1) * (1 - j / ln)
    y = [v + 2.0 * bp(v) for v in x]
    return highpass(y, 150)


SOUNDS = (("hey", hey), ("swell", swell), ("subdrop", subdrop), ("knock", knock), ("paper", paper))

if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "smk37" / "sounds"
    out.mkdir(parents=True, exist_ok=True)
    for name, make in SOUNDS:
        x = make(random.Random(name))
        write(out / f"{name}.wav", x)
        print(f"{out / name}.wav  {len(x) / FS:.2f} s")
