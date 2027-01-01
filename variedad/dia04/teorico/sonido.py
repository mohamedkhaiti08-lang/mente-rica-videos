# Sonido Teórico B día 4 (pizarra): tiza, borrador, reloj, campana de colegio, pizzicato ligero y voz.
import sys, os, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *
SR = 44100; N = int((DUR + 0.2) * SR)
rng = np.random.default_rng(42)
A = os.path.dirname(os.path.abspath(__file__))
L = np.zeros(N); R = np.zeros(N)


def put(x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    x = x[:N - i]
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    L[i:i + len(x)] += x * g * l * 1.414; R[i:i + len(x)] += x * g * r * 1.414


def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))


def env(n, a=0.005, r=0.05):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e


def tiza(d, k):
    n = int(max(0.06, d) * SR)
    x = bp(rng.standard_normal(n), 1800, 9000)
    am = np.abs(bp(rng.standard_normal(n), 3, 40)); am = am / (am.max() + 1e-9)
    y = x * (0.35 + 0.65 * am) * env(n, 0.01, 0.03)
    click = bp(rng.standard_normal(int(0.012 * SR)), 1500, 7000) * np.exp(-np.linspace(0, 8, int(0.012 * SR)))
    y[:len(click)] += click * 2.5
    return y * 0.05 * (0.5 + k)


def escribe(d, k):
    n = int(max(0.1, d) * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 2000, 8500)
    am = (0.5 + 0.5 * np.sin(2 * np.pi * (11 + 3 * np.sin(t * 5)) * t)) ** 2
    return x * (0.25 + 0.75 * am) * env(n, 0.01, 0.04) * 0.045 * (0.6 + k)


def borra(d):
    n = int(d * SR * 1.3)
    x = np.cumsum(rng.standard_normal(n)); x = bp(x - np.mean(x), 150, 2500); x /= np.abs(x).max() + 1e-9
    e = np.sin(np.linspace(0, np.pi, n)) ** 1.5
    return x * e * 0.22


def tic(k):
    n = int(0.05 * SR); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 2400 * t) * 0.6 + bp(rng.standard_normal(n), 1500, 6000)) * np.exp(-t * 160)
    w = np.sin(2 * np.pi * 900 * t) * np.exp(-t * 90) * 0.5
    return (x + w) * 0.16 * k


def campana():
    n = int(1.5 * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for f, a in ((980, 1), (2650, .5), (4010, .3), (1960, .35), (5300, .15)):
        y += a * np.sin(2 * np.pi * f * t)
    trem = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 24 * t))  # martillo del timbre
    e = np.where(t < 0.75, 1.0, np.exp(-(t - 0.75) * 7))
    return y * trem * e * 0.06


def ding(f1=1318.5, f2=1975.5):
    n = int(0.9 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f1 * t) * np.exp(-t * 6) + 0.8 * np.where(t > 0.09, np.sin(2 * np.pi * f2 * (t - 0.09)) * np.exp(-np.maximum(0, t - 0.09) * 5), 0)
    return y * 0.09


def mal():
    n = int(0.35 * SR); t = np.arange(n) / SR
    y = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.5 + np.sin(2 * np.pi * 104 * t)
    return bp(y, 60, 1500) * np.exp(-t * 7) * 0.07


def coche(d):
    n = int(d * SR)
    x = bp(rng.standard_normal(n), 300, 1800)
    e = np.sin(np.linspace(0, np.pi, n)) ** 0.7
    return x * e * 0.018


def puff():
    n = int(0.4 * SR); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 200, 3000) * np.exp(-t * 12) * 0.12


def pluck(f, d=0.5, g=1.0):  # Karplus-Strong (pizzicato)
    n = int(d * SR); p = int(SR / f)
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out * env(n, 0.002, 0.08) * g


# ---------------------------------------------------------------- eventos de imagen
EV = json.load(open(os.path.join(A, 'eventos.json')))
for k, t0, d, g in EV:
    if t0 < 0: d += t0; t0 = 0
    pan = rng.uniform(-0.3, 0.3)
    if k == 'tiza': put(tiza(d, g), t0, 1, pan)
    elif k == 'escribe': put(escribe(d, g), t0, 1, pan)
    elif k == 'borra': put(borra(d), t0, 1, -0.6 + 1.2 * rng.random())
    elif k == 'tic': put(tic(g), t0, 1, 0.45)
    elif k == 'campana': put(campana(), t0, 1, 0.3)
    elif k == 'bien': put(ding(), t0, g, 0.1)
    elif k == 'mal': put(mal(), t0, 1, 0.1)
    elif k == 'coche': put(coche(d), t0, g, 0)
    elif k == 'puff': put(puff(), t0, 1, 0)
# tic-tac más rápido durante la pausa "¿Quién pasa?"
for j in range(8): put(tic(0.55), 11.95 + j * 0.125, 1, -0.3 if j % 2 else 0.3)

# ---------------------------------------------------------------- música: pizzicato ligero (do mayor, 116 ppm)
bpm = 116; b = 60 / bpm
prog = [(261.63, 329.63, 392.0), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66)]
mus = np.zeros(N)
def mput(x, t):
    i = int(t * SR)
    if 0 <= i < N: x = x[:N - i]; mus[i:i + len(x)] += x
t = 0.0; k = 0
while t < DUR:
    ch = prog[(k // 8) % 4]
    st = k % 8
    nota = [ch[0], ch[2], ch[1], ch[2], ch[0] * 2, ch[2], ch[1], ch[2]][st]
    silencio = (11.0 <= t < 12.9) or (15.25 <= t < 16.0)
    if not silencio:
        mput(pluck(nota, 0.45, 0.5 if st % 2 else 0.75), t)
        if st == 0: mput(pluck(ch[0] / 2, 0.9, 0.9), t)
    t += b / 2; k += 1
# ---------------------------------------------------------------- voz
import tempfile
voz = np.zeros(N)
for kk, (t0, _) in VOZ.items():
    src = os.path.join(A, 'v', kk + '.wav'); dst = os.path.join(A, 'v', kk + '_pro.wav')
    subprocess.run(['bash', '/home/claude/mente-rica-videos/variedad/dia01/voz_pro.sh', src, dst], check=True)
    x, sr = sf.read(dst); assert sr == SR
    if x.ndim > 1: x = x.mean(1)
    i = int(t0 * SR); x = x[:N - i]; voz[i:i + len(x)] += x
# ducking de la música bajo la voz
e = np.abs(voz); w = int(0.08 * SR); e = np.convolve(e, np.ones(w) / w, mode='same')
duck = 1 - 0.55 * np.clip(e / 0.04, 0, 1)
mus *= duck * 0.55
tt = np.arange(N) / SR; mus *= np.where(tt > 21.2, 0.6, 1.0)
# ambiente de aula (muy bajo)
amb = bp(np.cumsum(rng.standard_normal(N)) * 0.02 + rng.standard_normal(N) * 0.3, 80, 3000)
amb = amb / np.abs(amb).max() * 0.006
vz = voz * 1.0
duck2 = 1 - 0.6 * np.clip(e / 0.03, 0, 1)
L *= duck2; R *= duck2
Lm = L + mus * 0.9 + amb + vz; Rm = R + mus * 1.0 + amb + vz
st = np.stack([Lm, Rm], 1)
import pyloudnorm as pyln
meter = pyln.Meter(SR); lu = meter.integrated_loudness(st)
st = st * 10 ** ((-16 - lu) / 20)
pk = np.abs(st).max()
if pk > 0.95: st = np.tanh(st / 0.95 * 1.0) * 0.95
print('LUFS antes', round(lu, 1), 'pico', round(pk, 2), 'final', round(meter.integrated_loudness(st), 1))
sf.write(os.path.join(A, 'mezcla.wav'), st, SR)
sf.write(os.path.join(A, 'solo_voz.wav'), voz, SR)
