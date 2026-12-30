# Sonido Teórico B día 2: interior de coche parado de noche (motor al ralentí, lluvia fina en el cristal),
# sonidos de chat propios (enviar / recibir), teclas, latido, sellos, claxon, vibración y bloqueo. Sin música.
import sys, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *
SR = 44100; N = int(DUR * SR) + SR // 2
rng = np.random.default_rng(11)
mix = np.zeros(N); amb = np.zeros(N); voz = np.zeros(N)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def put(x, t, g=1.0, dst=None):
    dst = mix if dst is None else dst
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n > 0: dst[i:i + n] += g * x[:n]
def S(*xs):
    n = max(len(x) for x in xs); return sum(np.pad(x, (0, n - len(x))) for x in xs)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def ruido(s): return rng.normal(0, 1, int(s * SR))
def tono(f, d, dec, a=.002):
    n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * f * t) * env(n, a, dec)

# ambiente: motor al ralentí + cabina + lluvia fina
t = np.arange(N) / SR
idle = 28 + 0.6 * np.sin(2 * np.pi * .3 * t)
ph = 2 * np.pi * np.cumsum(idle) / SR
motor = (np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(3 * ph)) * (1 + .15 * np.sin(2 * np.pi * 1.7 * t))
amb += lp(motor, 180) * .05 + lp(rng.normal(0, 1, N), 300) * .03
gotas = np.zeros(N)
for k in rng.integers(0, N - 2000, 900):
    gotas[k:k + 600] += bp(rng.normal(0, 1, 600), 2000, 7000) * env(600, .0005, .003) * rng.uniform(.2, 1)
amb += gotas * .05 + hp(lp(rng.normal(0, 1, N), 6000), 1500) * .004
# tráfico lejano
amb += lp(bp(rng.normal(0, 1, N), 80, 600), 400) * .02 * (1 + .5 * np.sin(2 * np.pi * .07 * t))
# al principio (plano cerrado del móvil) el ambiente llega más apagado
g_amb = np.clip((t - PULL[0]) / (PULL[1] - PULL[0]), 0, 1) * .5 + .5
amb *= g_amb

def enviar():  # barrido corto ascendente
    d = .16; n = int(d * SR); tt = np.arange(n) / SR
    f = 500 + 1800 * (tt / d) ** 1.5; s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2
    return s * .5 + bp(ruido(d), 1500, 6000) * np.sin(np.pi * tt / d) * .15
def recibir():  # dos notas de marimba
    a = np.concatenate([tono(988, .4, .07) * .6, np.zeros(int(.075 * SR))]); b = np.concatenate([np.zeros(int(.075 * SR)), tono(1319, .4, .09) * .55]); return a + b
def tecla(): return S(bp(ruido(.03), 1800, 6000) * env(int(.03 * SR), .0003, .004), tono(180, .03, .004) * .3)
def golpe(f=60, d=.25):
    n = int(.7 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (f + 60 * np.exp(-tt * 28)) * tt) * np.exp(-tt / d)
def sello(): return S(golpe(70, .16) * .9, bp(ruido(.2), 700, 4000) * env(int(.2 * SR), .001, .02) * .5)
def caja():  # campanilla metálica para los 200 €
    s = np.zeros(int(1.0 * SR))
    for f, a in [(2093, .5), (2637, .35), (3136, .25), (4186, .15)]: s += tono(f, 1.0, .22) * a
    return s
def latido():
    a = golpe(48, .09) * .9; b = np.concatenate([np.zeros(int(.16 * SR)), golpe(42, .11) * .7]); a = np.pad(a, (0, len(b) - len(a))); return a + b
def claxon(d=.32):
    n = int(d * SR); tt = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 410 * tt)) * .5 + np.sign(np.sin(2 * np.pi * 495 * tt)) * .5
    s = lp(s, 2200) * np.minimum(1, tt / .01) * np.minimum(1, (d - tt) / .03)
    return s + .35 * np.concatenate([np.zeros(int(.06 * SR)), s[:-int(.06 * SR)]])  # reflejo en la calle
def vibra(d=.55):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 150 * tt) + .4 * np.sin(2 * np.pi * 300 * tt)) * (np.sin(2 * np.pi * 9 * tt) > -.3) * np.minimum(1, (d - tt) / .05)
def whoosh(d=.5, f0=300, f1=2500):
    n = int(d * SR); x = ruido(d); tt = np.linspace(0, 1, n); y = np.zeros(n)
    for i in range(0, n, 1024):
        f = f0 + (f1 - f0) * tt[i]; y[i:i + 1024] = bp(x[i:i + 1024], f * .6, f * 1.6, 1)
    return y * np.sin(np.pi * tt) ** 2

# eventos
for k, who, t0, _, _ in VOZ:
    if k == 'q': continue
    if who == 'A': put(enviar(), t0 - .02, .30)
    else: put(recibir(), t0 - .03, .28)
for k, (a, b) in CAJA.items():
    for tt_ in np.arange(max(0, a), b - .03, .075): put(tecla(), tt_ + rng.uniform(-.01, .01), .18)
put(vibra(.45), 0.0, .10)                          # primer fotograma: el móvil vibra en la mano
put(whoosh(.9, 200, 1200), PULL[0] - .1, .16)      # la cámara se aleja: aparece el coche
for b in np.arange(LATIDO[0], LATIDO[1] - .2, .82): put(latido(), b, .55)
put(lp(ruido(1.8), 120) * np.linspace(0, 1, int(1.8 * SR)), LATIDO[0], .18)
put(sello(), B6, .75); put(golpe(52, .3), B6, .4)
put(caja(), B200, .32); put(sello(), B200, .5)
put(tono(1800, .05, .01) * .5 + bp(ruido(.05), 1000, 4000) * env(int(.05 * SR), .0005, .008), VERDE, .25)  # cambio del semáforo
for c in CLAX: put(claxon(.30 if c == CLAX[0] else .45), c, .32)
put(whoosh(.35, 600, 3000), BADGE_OUT - .05, .16)
put(vibra(.6), INI['t5'] - .05, .30); put(golpe(55, .2), INI['t5'], .35)
put(S(tono(2400, .06, .01) * .6, golpe(120, .03) * .5), APAGA, .35)   # clic de bloqueo
put(tono(1568, 1.2, .35) * .5, NOTI, .22); put(tono(2093, 1.1, .3) * .4, NOTI + .1, .22)
put(whoosh(.6, 300, 1500), NOTI - .2, .08)

# voces
for k, who, t0, _, _ in VOZ:
    x, sr = sf.read(VZ + k + '.wav'); x = x if x.ndim == 1 else x.mean(1)
    put(x, t0, 1.0, voz)
# el ambiente baja mientras se habla
ve = lp(np.abs(voz), 4); duck = 1 - .45 * np.clip(ve / (ve.max() * .25 + 1e-9), 0, 1)
out = mix + amb * duck + voz * 1.0
out = out / (np.abs(out).max() + 1e-9) * .9
sf.write('/home/claude/w2t/mezcla.wav', np.stack([out, out], 1).astype(np.float32), SR)
print('ok', round(len(out) / SR, 2))
