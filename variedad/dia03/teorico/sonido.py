# Sonido Teórico B día 3 (cámara de salpicadero): motor y rodadura según la velocidad de la grabación, botes del balón,
# frenazo, pasos del niño, pájaros de mañana de invierno; pausa de cinta, latido, opciones, cuenta atrás, acierto,
# rebobinado y golpe final. Voces con la cadena de voz_pro.sh y el ambiente bajando cuando se habla.
import sys, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *
SR = 44100; N = int((DUR + 0.3) * SR)
rng = np.random.default_rng(7)
fx = np.zeros(N); amb = np.zeros(N); voz = np.zeros(N)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def put(x, t, g=1.0, dst=None):
    dst = fx if dst is None else dst
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n > 0: dst[i:i + n] += g * x[:n]
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def ruido(s): return rng.normal(0, 1, int(s * SR))
def tono(f, d, dec, a=.002):
    n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * f * t) * env(n, a, dec)
def S(*xs):
    n = max(len(x) for x in xs); return sum(np.pad(x, (0, n - len(x))) for x in xs)
def sm(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
T = np.arange(N) / SR
TAU = np.array([tau(x) for x in T[::64]]).repeat(64)[:N]
# velocidad (km/h) igual que el OSD
def kmh(t):
    return np.where(t < 3.9, 30.0, np.where(t < 4.5, 30 - 3.4 * sm((t - 3.9) / 0.6), np.maximum(0, 26.6 - 25.2 * (t - 4.5))))
V = kmh(TAU)
graba = ((T < T_PAUSA) | ((T >= T_RES) & (T < T_REW))).astype(float)
graba = lp(graba, 30)                                                          # sin clics al cortar
# motor (4 cilindros, 2.ª marcha) y rodadura
rpm = 800 + V * 52; f0 = rpm / 60 * 2
ph = 2 * np.pi * np.cumsum(f0) / SR
mot = np.sin(ph) + .45 * np.sin(2 * ph + .3) + .2 * np.sin(3 * ph + 1) + .12 * np.sin(.5 * ph)
mot = lp(mot * (1 + .12 * lp(rng.normal(0, 1, N), 8) * 4), 400) * (.05 + .05 * V / 30)
rod = lp(bp(rng.normal(0, 1, N), 60, 900), 700) * (V / 30) ** 1.3 * .12
vie = hp(lp(rng.normal(0, 1, N), 3000), 500) * (V / 30) ** 2 * .02
amb += (mot + rod + vie) * graba
# calle: pájaros (gorriones) y tráfico lejano
for t0 in np.sort(rng.uniform(0, DUR, 34)):
    for k in range(rng.integers(2, 5)):
        n = int(.06 * SR); tt = np.arange(n) / SR; f = rng.uniform(3800, 5200) * (1 + .25 * np.sin(2 * np.pi * 30 * tt))
        put(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .005, .025), t0 + k * .09, .02 * rng.uniform(.4, 1), amb)
amb += lp(bp(rng.normal(0, 1, N), 70, 500), 300) * .03 * (1 + .4 * np.sin(2 * np.pi * .09 * T))
# en la pausa: ambiente apagado; en la pregunta final, casi nada
amb *= np.clip(graba + .25, 0, 1) * np.where(T >= T_FIN, .25, 1)
def Tde(tau_):            # instante de vídeo en que se ve un tau del tramo grabado
    return tau_ if tau_ < T_PAUSA else T_RES + (tau_ - FREEZE)
# botes del balón
for tb in (0.32, 0.74, 1.16, 1.58, 2.0):
    t_ = 3.45 + tb; g = np.exp(-tb * 1.6)
    if 4.40 <= t_ < 4.43: continue
    th = S(tono(95, .25, .05) * .8, lp(ruido(.08), 900) * env(int(.08 * SR), .001, .012) * .5, tono(240, .2, .03) * .3)
    put(th, Tde(t_), .55 * g)
# frenazo: chirrido + ABS, golpe de suspensión al pararse
t0, t1 = Tde(4.5), Tde(5.57); n = int((t1 - t0) * SR); tt = np.arange(n) / SR
ch = (np.sin(2 * np.pi * (1650 + 120 * np.sin(2 * np.pi * 7 * tt)) * tt) * .5 + bp(rng.normal(0, 1, n), 1200, 3800)) * np.minimum(1, tt / .05) * np.clip((t1 - t0 - tt) / .15, 0, 1)
abs_ = (np.sin(2 * np.pi * 16 * tt) > .2) * .6 + .4
put(ch * abs_ * .12, t0); put(lp(ruido(.5), 200) * env(int(.5 * SR), .01, .12) * .6, t1 - .02); put(tono(60, .5, .15) * .5, t1)
# pitidos del sensor de impacto
for k in range(2): put(tono(2400, .09, .05) * .25, Tde(4.62) + k * .14)
# pasos del niño
k = 0; t_ = 7.15
while t_ < 9.9:
    put(bp(ruido(.05), 300, 2500) * env(int(.05 * SR), .001, .012), Tde(t_), .22); t_ += 1 / 2.6; k += 1
# --- capa de concurso ---
put(tono(1800, .08, .04) * .2, 0.05); put(tono(2700, .08, .04) * .2, 0.15)          # pitido de grabación
# pausa: parada de cinta + chasquido + latido
n = int(.45 * SR); tt = np.arange(n) / SR; f = 180 * (1 - tt / .45) ** 2 + 20
put(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - tt / .45) * .35 + lp(rng.normal(0, 1, n), 600) * (1 - tt / .45) * .2, T_PAUSA)
put(hp(ruido(.02), 2000) * env(int(.02 * SR), .0005, .004) * .6, T_PAUSA)
lat = []
t_ = T_PAUSA + .55; per = .62
while t_ < T_RES - .1:
    for dt, g in ((0, 1), (.16, .6)): put(lp(tono(52, .3, .09), 150) * g * .55, t_ + dt)
    t_ += per
    if t_ > CUENTA[0]: per = max(.36, per * .9)
put(lp(np.sin(2 * np.pi * 41 * T[:int((T_RES - T_PAUSA) * SR)]) * .05, 200) * sm(np.arange(int((T_RES - T_PAUSA) * SR)) / SR / .5), T_PAUSA)
def whoosh(d, lo=300, hi=3000, g=.3):
    n = int(d * SR); x = rng.normal(0, 1, n); out = np.zeros(n); seg = 256
    for i in range(0, n, seg):
        u = i / n; fc = lo + (hi - lo) * u
        out[i:i + seg] = bp(x[i:i + seg], fc * .7, min(fc * 1.4, 18000), 1)
    return out * np.sin(np.pi * np.arange(n) / n) ** 2 * g
put(whoosh(.35, 400, 4000), T_PAUSA + .12, .9)
for t0 in OPC: put(whoosh(.28, 600, 5000, .35), t0 - .05); put(tono(880, .12, .05) * .15, t0 + .2)
for k, t0 in enumerate(CUENTA): put(S(tono(1000 + 250 * k, .18, .07) * .45, tono(500 + 125 * k, .18, .07) * .2), t0)
put(whoosh(.5, 5000, 300, .5), T_RES - .3)                                                  # vuelta a la grabación
for f, dt in ((880, 0), (1320, .11)): put(S(tono(f, .6, .25) * .3, tono(f * 2, .4, .12) * .08), T_B + dt)   # acierto
# rebobinado
n = int((T_PISTA - T_REW) * SR); tt = np.arange(n) / SR
rw = bp(rng.normal(0, 1, n), 1500, 6000) * .12 + np.sin(2 * np.pi * np.cumsum(600 + 900 * tt / tt[-1] + 200 * np.sin(2 * np.pi * 11 * tt)) / SR) * .08
put(rw * np.minimum(1, tt / .05) * np.clip((tt[-1] - tt) / .05, 0, 1), T_REW)
put(hp(ruido(.02), 2000) * env(int(.02 * SR), .0005, .004) * .6, T_PISTA)
put(lp(tono(70, .8, .25), 300) * .5, T_PISTA)
put(whoosh(.3, 500, 4000, .3), T_PISTA + .3); put(whoosh(.25, 800, 6000, .25), T_PISTA + 1.15)
put(lp(np.sin(2 * np.pi * 49 * T[:int((T_FIN - T_PISTA) * SR)]), 200) * .035, T_PISTA)
# final: golpe grave y acorde suave
put(S(lp(tono(48, 1.6, .5), 200) * .9, lp(ruido(.3), 400) * env(int(.3 * SR), .002, .06) * .4), T_FIN)
n = int((DUR - T_FIN) * SR); tt = np.arange(n) / SR
pad = sum(np.sin(2 * np.pi * f * tt) for f in (220, 277.2, 329.6, 440)) * .02 * np.minimum(1, tt / .8) * np.clip((tt[-1] - tt) / .4, 0, 1)
put(lp(pad, 2500), T_FIN)
# --- voces ---
os.makedirs('/home/claude/w3t/vp', exist_ok=True)
for k, t0 in VOZ.items():
    src = V_ = '/home/claude/w3t/v/' + k + '.wav'; dst = '/home/claude/w3t/vp/' + k + '.wav'
    subprocess.run(['bash', '/home/claude/mente-rica-videos/variedad/dia01/voz_pro.sh', src, dst], check=True)
    x, sr = sf.read(dst); assert sr == SR
    x = x / (np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)) + 1e-9) * .16
    if k.startswith('d'): x = lp(x, 6500) * .95                     # el conductor, dentro del coche
    put(x, t0, 1.0, voz)
duck = lp((np.abs(voz) > .01).astype(float), 3)
duck = 1 - .55 * np.clip(duck * 3, 0, 1)
mix = voz + (amb + fx * .9) * duck + fx * .1
sf.write('/home/claude/w3t/mezcla_cruda.wav', mix / max(1e-9, np.abs(mix).max()) * .7, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/home/claude/w3t/mezcla_cruda.wav', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '44100', '/home/claude/w3t/mezcla.wav'], check=True)
print('ok', DUR)
