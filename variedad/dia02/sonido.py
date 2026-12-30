# Sonido del vídeo halal día 2: sin música. Ambiente de estudio de papel, efectos sincronizados y campanitas suaves al final.
import sys, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *
SR = 44100; N = int(DUR * SR) + SR // 2
rng = np.random.default_rng(7)
mix = np.zeros(N, np.float32); amb = np.zeros(N, np.float32)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def put(x, t, g=1.0, dst=None):
    dst = mix if dst is None else dst
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n > 0: dst[i:i + n] += g * x[:n].astype(np.float32)
def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def ruido(s): return rng.normal(0, 1, int(s * SR))

def golpe(f=62, d=0.22):
    n = int(0.6 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (f + 40 * np.exp(-t * 30)) * t) * np.exp(-t / d)
def salpicon():
    x = bp(ruido(0.6), 300, 3500) * env(int(.6 * SR), .002, .07)
    return 0.8 * x + 0.9 * golpe(70, .12)
def plink(f=1400):
    n = int(.35 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (f * (1 + 0.6 * (1 - np.exp(-t * 40)))) * t) * np.exp(-t / .06)
    return 0.6 * s + 0.35 * bp(ruido(.35), 800, 5000) * env(n, .001, .03)
def whoosh(d=0.35):
    n = int(d * SR); x = ruido(d); t = np.linspace(0, 1, n)
    e = np.sin(np.pi * t) ** 2
    y = np.zeros(n); seg = 1024
    for i in range(0, n, seg):
        f = 400 + 3000 * t[min(i, n - 1)]
        y[i:i + seg] = bp(x[i:i + seg], f * .6, f * 1.6, 1)
    return y * e
def sello(): return 0.7 * golpe(110, .05) + 0.4 * bp(ruido(.6), 1500, 4000) * env(int(.6 * SR), .001, .015)
def tic(): return bp(ruido(.03), 2500, 7000) * env(int(.03 * SR), .0005, .004)
def campana(f, d=2.2, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for r, a, dd in [(1, 1, 1), (2.76, .35, .45), (5.40, .15, .25), (8.93, .06, .15)]:
        y += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d * dd / 2.2 * .9))
    return g * y * np.minimum(1, t / .004)

# ambiente: sala silenciosa + papel
a = lp(rng.normal(0, 1, N), 900) * 0.05 + hp(lp(rng.normal(0, 1, N), 5000), 2500) * 0.004
amb += a.astype(np.float32)

put(salpicon(), SPLAT1, 0.55)
for k, t0 in CARD.items():
    put(whoosh(.32), t0 - .30, .30); put(golpe(55, .25), t0, .65); put(bp(ruido(.15), 900, 3000) * env(int(.15 * SR), .001, .02), t0, .25)
    hold = {3: t0 + 1.25, 2: t0 + 1.15, 1: t0 + 2.55}[k]
    put(whoosh(.4), hold, .14)
for j, ti in enumerate(GOTAS):
    put(plink([1300, 1550, 1200, 1700, 1450][j]), ti, .42); put(bp(ruido(.4), 500, 4000) * env(int(.4 * SR), .002, .09), ti, .18)
    put(sello(), ti + 0.08, .25)
# dolor: dos sellos que desmoronan la tinta
for tj in DOLOR:
    put(sello(), tj + 0.05, .45); put(lp(ruido(.5), 700) * env(int(.5 * SR), .01, .15), tj, .35)
# la espina: pinchazo y onda
put(plink(2600) * .6, PINCHO, .5); put(golpe(48, .35), PINCHO + .05, .45)
d = ONDA[1] - ONDA[0] + .5; n = int(d * SR); tt = np.linspace(0, 1, n)
put(lp(ruido(d), 1200) * np.sin(np.pi * tt) ** 1.2 * (1 - tt) ** .5, ONDA[0], .55)
# tensión antes del número 1
n = int(1.1 * SR); t = np.arange(n) / SR
put(np.sin(2 * np.pi * 42 * t) * (t / 1.1) * np.exp(-((t - 1.0) / .3) ** 2 * 0), CARD[1] - 1.1, .0)
put(lp(ruido(1.2), 160) * np.linspace(0, 1, int(1.2 * SR)), CARD[1] - 1.2, .5)
# mancha 2
put(salpicon(), SPLAT2, .45)
# pincel
d = BRUSH[1] - BRUSH[0]; x = bp(ruido(d), 1500, 6000) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** .6
put(x * (0.7 + 0.3 * np.sin(np.linspace(0, 40, len(x)))), BRUSH[0], .16)
# flor: campanitas pentatónicas
for k, f in enumerate([784, 880, 1047, 1175, 1319, 1568]):
    put(campana(f, 2.0, .16), BLOOM + 0.09 * k + 0.05)
put(whoosh(.4), FINAL - .2, .16)
for k, f in enumerate([523, 659, 784, 1047]):
    put(campana(f, 3.0, .17), FINAL + 0.25 + 0.32 * k)
put(campana(1319, 3.0, .10), 26.0)

# voz
voz = np.zeros(N, np.float32)
for k, s, _ in VOZ:
    x, sr = sf.read(VZ + k + '.wav', dtype='float32'); assert sr == SR
    put(x, s, 1.0, voz)
# ducking del ambiente y efectos bajo la voz
e = np.abs(voz); e = lp(e, 8, 1); e = np.clip(e / (e.max() * .25), 0, 1)
amb *= (1 - 0.6 * e); mixf = mix * (1 - 0.35 * e)
fin = np.clip(1 - (np.arange(N) / SR - (DUR - .5)) / .5, 0, 1)
out = (voz * 1.0 + mixf + amb) * fin
out = np.stack([out, out], 1)
sf.write('/home/claude/w2/mezcla_raw.wav', out[:int(DUR * SR)], SR)
print('ok', np.abs(out).max())
