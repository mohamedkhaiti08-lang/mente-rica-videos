# Sonido del vídeo halal día 3 (papel recortado, la cueva): sin música.
# Mercado (murmullo), viento y pájaros al alba, gotas dentro de la cueva, moneda que gira y tintinea, papel que se desliza.
import sys, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *
import importlib.util
SR = 44100; N = int(DUR * SR) + SR // 4
rng = np.random.default_rng(11)
mix = np.zeros(N, np.float32); amb = np.zeros(N, np.float32)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def put(x, t, g=1.0, dst=None):
    dst = mix if dst is None else dst; i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n > 0: dst[i:i + n] += g * np.asarray(x[:n], np.float32)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def ruido(s): return rng.normal(0, 1, int(s * SR))
def tramo(a, b, fa=.25):
    """Envolvente 0-1 de a a b con fundidos."""
    t = np.arange(N) / SR; return np.clip(np.minimum((t - a) / fa, (b - t) / fa), 0, 1).astype(np.float32)

# tiempos de escena (mismos que la imagen)
E2 = INI['02'] - .45; E3 = INI['03'] - .2; E4 = INI['03'] + DURV['03'] * .55
E5 = INI['05'] - .22; E6 = INI['07'] - .3; E7 = INI['08'] - .35; E8 = INI['09'] - .3

def campana(f, d=2.4, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for r, a, dd in [(1, 1, 1), (2.76, .35, .45), (5.40, .15, .25), (8.93, .06, .15)]:
        y += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d * dd / 2.4 * .9))
    return g * y * np.minimum(1, t / .004)
def metal(f, d, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for r, a in [(1, 1), (2.32, .6), (3.9, .4), (5.6, .25), (7.7, .15)]:
        y += a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * (3 + r * 1.6) / d)
    return g * y * np.minimum(1, t / .0008)
def giro_moneda(d=2.4):
    """Moneda que gira y se asienta: zumbido metálico con modulación que acelera (como un disco de Euler)."""
    n = int(d * SR); t = np.arange(n) / SR
    f_mod = 6 + 40 * (t / d) ** 2; fase = 2 * np.pi * np.cumsum(f_mod) / SR
    am = (0.5 + 0.5 * np.abs(np.sin(fase / 2))) ** 3
    y = sum(a * np.sin(2 * np.pi * f * t + f) for f, a in [(2650, .5), (4100, .35), (5300, .25), (6900, .12)])
    rasp = bp(rng.normal(0, 1, n), 1500, 7000) * .35
    return (y + rasp) * am * np.minimum(1, t / .02) * np.clip((d - t) / .25, 0, 1) * (1 - .5 * t / d)
def whoosh(d=.4, f0=300, f1=3200):
    n = int(d * SR); x = ruido(d); k = np.linspace(0, 1, n); e = np.sin(np.pi * k) ** 2; y = np.zeros(n); seg = 1024
    for i in range(0, n, seg):
        f = f0 + (f1 - f0) * k[min(i, n - 1)]; y[i:i + seg] = bp(x[i:i + seg], f * .6, f * 1.6, 1)
    return y * e
def papel(d=.18):
    x = bp(ruido(d), 1800, 9000) * env(int(d * SR), .004, d / 3)
    return x + .4 * bp(ruido(d), 300, 1200) * env(int(d * SR), .002, .02)
def golpe(f=60, d=.2):
    n = int(.6 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (f + 50 * np.exp(-t * 30)) * t) * np.exp(-t / d)
def gota(f):
    n = int(.25 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * (1 + .8 * np.exp(-t * 60)) * t) * np.exp(-t / .045)
def pajaro(f=3200, n_=4):
    out = []
    for i in range(n_):
        d = .07 + rng.random() * .05; m = int(d * SR); t = np.arange(m) / SR
        ff = f * (1 + .25 * np.sin(np.pi * t / d)) * (1 + rng.random() * .1)
        out.append(np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.sin(np.pi * t / d) ** 2); out.append(np.zeros(int(.04 * SR)))
    return np.concatenate(out)
def reverb(x, rt=1.2, mixr=.35):
    n = int(rt * SR); ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR * 6.9 / rt); ir = lp(ir, 3500)
    w = fftconvolve(x, ir)[:len(x)]; w /= (np.abs(w).max() + 1e-9); return x * (1 - mixr) + w * mixr * np.abs(x).max()

# ---------- ambientes ----------
mur = lp(bp(rng.normal(0, 1, N), 250, 1800), 1500)
mod = lp(rng.normal(0, 1, N), 3); mod = 0.6 + 0.4 * mod / np.abs(mod).max()
mercado = mur * mod * .05
amb += mercado * (tramo(-1, E2 + .3, .3) + tramo(E7 - .1, DUR + 1, .3))
viento = lp(rng.normal(0, 1, N), 500) * (0.6 + .4 * np.sin(np.arange(N) / SR * 0.7)) * .07
amb += viento * tramo(E2, E5 + .1, .35)
amb += lp(rng.normal(0, 1, N), 900) * .035 * tramo(E6, E7, .3)   # brisa de la ciudad
cueva = lp(rng.normal(0, 1, N), 220) * .06
amb += cueva * tramo(E5 - .1, E6 + .1, .25)
for t0 in np.arange(E2 + .6, E4, .9):
    put(pajaro(2800 + rng.random() * 1400, 3 + int(rng.random() * 3)), t0 + rng.random() * .3, .05, amb)
gotas = np.zeros(N, np.float32)
for t0 in np.arange(E5 + .2, E6, .55): put(gota(900 + rng.random() * 700), t0 + rng.random() * .25, .16, gotas)
amb += reverb(gotas, 1.4, .55).astype(np.float32)
# ciudad: campanita lejana y voces lejanas
put(campana(1320, 1.6, .05), E6 + .9, 1, amb)

# ---------- efectos ----------
put(giro_moneda(2.45), 0.0, .16)
put(metal(2650, .8, .10), 2.35)
for t0 in (0.25, palabra('01', 'trescientos') - .1): put(papel(.2), t0, .22)
# subida de las capas del paisaje
put(whoosh(.55, 200, 1800), E2 - .05, .22); put(papel(.35), E2 + .1, .18); put(golpe(50, .25), E2 + .5, .3)
put(papel(.2), palabra('02', 'huyeron') - .1, .18)
put(papel(.2), INI['03'], .16); put(papel(.2), palabra('03', 'sol') - .15, .16)
# time-lapse: barridos cada vez más rápidos
t0 = E4; v = 2.2
while t0 < T309 - .05:
    put(whoosh(.28, 500, 2600), t0, .10); t0 += max(.12, 1 / v); v *= 1.35
for i in range(3):
    ti = T309 + i * .16 + .26; put(golpe(64 - i * 5, .2), ti, .45); put(papel(.12), ti, .25)
put(papel(.2), T309 + .5, .18)
# dentro de la cueva
put(whoosh(.45, 1800, 300), E5 - .25, .18)
put(papel(.25), INI['05'] - .1, .2); put(papel(.25), INI['06'] - .1, .2)
# moneda rodando
n = int((E7 - E6) * SR); t = np.arange(n) / SR
rod = bp(rng.normal(0, 1, n), 600, 3000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 5 * t))) * .5 + lp(rng.normal(0, 1, n), 200) * .8
put(rod * np.clip(np.minimum(t / .2, (E7 - E6 - t) / .2), 0, 1), E6, .07)
for ti in np.arange(E6 + .15, E7 - .2, .21): put(metal(3100 + rng.random() * 400, .15, .03), ti)
put(whoosh(.4, 2000, 400), E6 - .2, .16)
# la moneda cae al mostrador
put(whoosh(.35, 3000, 800), E7 - .05, .14)
tc = E7 + .55; put(metal(2650, 1.3, .16), tc); put(golpe(90, .06), tc, .25); put(metal(2700, .5, .06), tc + .12); put(metal(2700, .3, .04), tc + .22)
put(papel(.2), palabra('08', 'hizo') - .1, .18); put(papel(.2), palabra('08', 'promesa') - .1, .18)
# final: tarjeta y campanitas suaves
put(whoosh(.5, 300, 2400), E8 - .05, .2); put(papel(.35), E8 + .15, .22)
for i, f in enumerate([1568, 1976, 2349]): put(campana(f, 2.6, .05), E8 + .5 + i * .22)
put(papel(.2), E8 + 1.4, .16)

# ---------- voz y mezcla ----------
voz = np.zeros(N, np.float32)
for k in TXT:
    x, sr = sf.read(VZ + k + '.wav', dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    put(x, INI[k], 1.0, voz)
ve = lp(np.abs(voz), 6); ve = ve / (ve.max() + 1e-9)
duck = 1 - .55 * np.clip(ve * 4, 0, 1)
final = voz * 1.0 + (amb * duck + mix * (1 - .3 * np.clip(ve * 4, 0, 1))) * 1.0
final = np.stack([final, final], 1)
# pequeño ensanche estéreo del ambiente
d = int(.012 * SR); a2 = np.roll(amb * duck, d); final[:, 1] += (a2 - amb * duck) * .3
sf.write('/home/claude/w3/mezcla_raw.wav', final, SR)
print('ok', DUR)
