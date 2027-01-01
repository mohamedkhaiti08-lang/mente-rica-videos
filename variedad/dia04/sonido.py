# Sonido del halal día 4 (cristal empañado, lluvia de noche). Sin voz y sin música:
# lluvia contra el cristal, gotas, dedo que chirría sobre el vidrio, aliento que empaña, coche por calle mojada,
# trueno lejano, chorros de agua y campanitas suaves al final. Salida estéreo 44,1 kHz.
import sys, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *
SR = 44100; N = int((DUR + .3) * SR)
rng = np.random.default_rng(44)
L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def put(x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n <= 0: return
    gl, gr = g * np.sqrt((1 - pan) / 2), g * np.sqrt((1 + pan) / 2)
    L[i:i + n] += gl * np.asarray(x[:n], np.float32); R[i:i + n] += gr * np.asarray(x[:n], np.float32)
def ruido(s): return rng.normal(0, 1, int(s * SR))
T = np.arange(N) / SR

# 1. lluvia: dos capas estéreo (lejana grave y cercana en el cristal) con rachas lentas
for ch, sd in ((L, 1), (R, 2)):
    r = np.random.default_rng(sd)
    x = r.normal(0, 1, N)
    lejos = lp(bp(x, 250, 5000), 2500) * .09
    cerca = hp(r.normal(0, 1, N), 2500) * .035
    racha = 1 + .25 * np.sin(2 * np.pi * T / 7.3 + sd) + .12 * np.sin(2 * np.pi * T / 2.9 + sd * 2)
    ch += ((lejos + cerca) * racha).astype(np.float32)
# gotas sueltas golpeando el cristal
def tic(f):
    n = int(.05 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * .5 + bp(rng.normal(0, 1, n), 2000, 9000)) * np.exp(-t / .006)
for _ in range(int(DUR * 11)):
    put(tic(rng.uniform(1800, 4200)), rng.uniform(0, DUR), rng.uniform(.03, .11), rng.uniform(-.9, .9))
# habitación (zumbido grave muy suave)
put(lp(ruido(DUR + .3), 120) * .05, 0, 1.0)

# 2. dedo que escribe sobre el vidrio: chirrido tonal con fricción, a golpes de trazo
def chirrido(d, f0):
    n = int(d * SR); t = np.arange(n) / SR
    trazo = np.clip(np.sin(2 * np.pi * t * rng.uniform(4.5, 6.5) + rng.uniform(0, 6)), 0, 1) ** .6
    f = f0 * (1 + .08 * np.sin(2 * np.pi * t * 3.1) + .03 * rng.normal(0, 1, n).cumsum() / np.sqrt(n))
    tono = np.sin(2 * np.pi * np.cumsum(f) / SR) + .35 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    fric = bp(rng.normal(0, 1, n), 900, 4500) * .8
    e = np.minimum(1, t / .03) * np.clip((d - t) / .06, 0, 1)
    return (tono * .35 + fric) * trazo * e
for e in E:
    if e['k'] == 'dedo':
        a = max(0, e['a']); d = e['a'] + e['d'] - a
        put(chirrido(d, rng.uniform(950, 1350)), a, .085 if e['sz'] > 200 else .06, rng.uniform(-.2, .2))
# 3. gotitas que se condensan formando letras: chispitas agudas
for e in E:
    if e['k'] == 'gotas':
        for _ in range(int(e['d'] * 38)):
            q = rng.uniform(0, e['d'])
            n = int(.03 * SR); t = np.arange(n) / SR
            put(np.sin(2 * np.pi * rng.uniform(5000, 8000) * t) * np.exp(-t / .004), e['a'] + q, rng.uniform(.015, .04), rng.uniform(-.6, .6))
        put(hp(ruido(e['d']), 6000) * np.hanning(int(e['d'] * SR) + 0)[:int(e['d'] * SR)] * .03, e['a'], 1.0)
# 4. aliento que vuelve a empañar el cristal
def aliento(d=.9):
    n = int(d * SR); t = np.arange(n) / SR; e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    return (bp(rng.normal(0, 1, n), 300, 2200) * .9 + lp(rng.normal(0, 1, n), 300) * .5) * e
for v in VAHOS:
    put(aliento(), v - .15, .16, 0)
# 5. coche por la calle mojada (de izquierda a derecha)
a, b = COCHE; d = b - a + 1.2; n = int(d * SR); t = np.arange(n) / SR
k = np.clip((t - .4) / (b - a), 0, 1); cerca = np.exp(-((k - .5) / .28) ** 2)
siseo = bp(rng.normal(0, 1, n), 700, 6000) * .6; motor = lp(rng.normal(0, 1, n), 160) * 1.2 + .3 * np.sin(2 * np.pi * 48 * t)
coche = (siseo + motor) * cerca
for i0 in range(0, n, 2048):   # paneo que sigue al coche
    p = -1 + 2 * k[i0]; seg = coche[i0:i0 + 2048]
    put(seg, a - .4 + i0 / SR, .22, float(np.clip(p, -.95, .95)))
# 6. relámpago y trueno lejano (frío) con "no cree en Mí"
n = int(4.0 * SR); t = np.arange(n) / SR
trueno = lp(rng.normal(0, 1, n), 180, 3) * (np.minimum(1, t / .35) * np.exp(-t / 1.3)) * (1 + .5 * np.sin(2 * np.pi * 1.7 * t) ** 2)
put(trueno, TRUENO + .25, .9, -.2); put(trueno[::-1][:int(.02 * SR)] * 0, 0)
put(hp(ruido(.12), 3000) * np.exp(-np.arange(int(.12 * SR)) / SR / .02), TRUENO, .12, .3)   # chasquido del rayo
# 7. chorros de agua que lavan la frase de la estrella
for i in range(8):
    n = int(1.2 * SR); t = np.arange(n) / SR
    y = bp(rng.normal(0, 1, n), 400, 2400) * (np.sin(2 * np.pi * rng.uniform(9, 14) * t) * .5 + .5) * np.exp(-t / .7) * np.minimum(1, t / .05)
    put(y, LAVA + i * .13, .09, -.8 + i * .22)
# 8. campanitas suaves al final (no es música: tres toques sueltos)
def campana(f, d=3.0):
    n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for r, a_, dd in [(1, 1, 1), (2.76, .3, .4), (5.40, .12, .22)]:
        y += a_ * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d * dd * .45))
    return y * np.minimum(1, t / .004)
ti = [e for e in E if e['id'] == 'tu'][0]['a']
for j, (f, dt) in enumerate([(1318.5, 0), (1760, .45), (1568, 1.9)]):
    put(campana(f), ti + dt, .07, [-.3, .3, 0][j])

st = np.stack([L, R], 1)
st /= np.abs(st).max() / .9
sf.write('/home/claude/w4/sonido_crudo.wav', st, SR)
print('ok', st.shape[0] / SR)
