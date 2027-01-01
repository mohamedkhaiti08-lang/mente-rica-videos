# Teórico B día 4 (02/01/2027): "Rotondas en 15 segundos" dibujado con tiza en una pizarra verde.
# Vista cenital de la glorieta dibujada trazo a trazo, coches de tiza que se mueven, borrador,
# cronómetro de tiza de 15 s, tiza que sigue cada trazo y polvo de tiza. 1080x1920, 60 fps.
# uso: python3 pizarra.py INICIO FIN salida.mp4   (fotogramas)   |  python3 pizarra.py prueba t1 t2 ...
import sys, math, json, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *

W, H = 1080, 1920
M = 100
WW, WH = W + 2 * M, H + 2 * M
GF = '/usr/share/fonts/truetype/google-fonts/ofl/'
F_SK = os.path.expanduser('~/fonts/CabinSketch-Bold.ttf')
F_HD = os.path.expanduser('~/fonts/GochiHand-Regular.ttf')
WHITE = (240, 241, 233); PINK = (248, 158, 192); MINT = (146, 230, 206)
RED = (243, 112, 100); AMBER = (255, 196, 112)
COLS = {'w': WHITE, 'p': PINK, 'm': MINT, 'r': RED, 'a': AMBER}
rng = np.random.default_rng(20270102)
EV = []  # eventos para el sonido


def ss(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def eio(x):
    x = min(1.0, max(0.0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)


def wpt(p):
    return (p[0] + M, p[1] + M)

# ---------------------------------------------------------------- pizarra base
def pizarra():
    yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    b = np.zeros((WH, WW, 3), np.float32)
    base = np.array([34, 52, 45], np.float32)
    luz = np.exp(-(((xx - WW * 0.25) / (WW * 0.9)) ** 2 + ((yy - WH * 0.18) / (WH * 0.8)) ** 2))
    b[:] = base
    b += (luz[..., None] * np.array([16, 20, 17], np.float32))
    def ruido(s, blur):
        n = Image.fromarray((rng.random((WH // s + 2, WW // s + 2)) * 255).astype(np.uint8)).resize((WW, WH), Image.BICUBIC)
        if blur: n = n.filter(ImageFilter.GaussianBlur(blur))
        a = np.asarray(n, np.float32) / 255.0; return (a - a.mean()) / (a.std() + 1e-6)
    b += ruido(60, 30)[..., None] * 3.0
    b += ruido(8, 2)[..., None] * 1.6
    b += (rng.standard_normal((WH, WW)).astype(np.float32) * 2.2)[..., None]
    # restos de tiza borrada (manchas y palabras viejas)
    g = Image.new('L', (WW, WH), 0); d = ImageDraw.Draw(g)
    for _ in range(26):
        x, y = rng.uniform(0, WW), rng.uniform(0, WH); rx = rng.uniform(80, 420); ry = rng.uniform(30, 120)
        d.arc([x - rx, y - ry, x + rx, y + ry], rng.uniform(0, 360), rng.uniform(0, 360), fill=255, width=int(rng.uniform(30, 90)))
    g = g.filter(ImageFilter.GaussianBlur(38))
    f = ImageFont.truetype(F_HD, 90)
    t = Image.new('L', (WW, WH), 0); dt = ImageDraw.Draw(t)
    for s in ['x = 2', 'ceda', 'STOP', '50', 'carril', 'señal', '→', 'km/h', 'paso']:
        dt.text((rng.uniform(0, WW - 300), rng.uniform(0, WH - 100)), s, font=f, fill=255)
    t = t.filter(ImageFilter.GaussianBlur(4))
    gg = np.asarray(g, np.float32) / 255 * 0.07 + np.asarray(t, np.float32) / 255 * 0.05
    b = b * (1 - gg[..., None]) + np.array(WHITE, np.float32) * gg[..., None]
    return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))


def grano():
    n1 = Image.fromarray((rng.random((WH, WW)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    a = np.asarray(n1, np.float32) / 255; a = (a - a.mean()) / a.std()
    n2 = Image.fromarray((rng.random((WH // 2, WW // 14)) * 255).astype(np.uint8)).resize((WW, WH), Image.BICUBIC)
    c = np.asarray(n2, np.float32) / 255; c = (c - c.mean()) / c.std()
    g = 0.80 + 0.22 * a + 0.10 * c
    g = np.where(a < -1.3, g * 0.35, g)
    return Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8))

# ---------------------------------------------------------------- elementos de tiza
class El:
    def __init__(s, kind, col, t0, dur, t_end=None, grp=0, **kw):
        s.kind, s.col, s.t0, s.dur, s.t_end, s.grp = kind, col, t0, dur, t_end, grp
        s.__dict__.update(kw); s.full = None; s.prep()

    def prep(s):
        if s.kind == 'stroke':
            p = np.array([wpt(q) for q in s.pts], np.float32)
            seg = np.sqrt(((p[1:] - p[:-1]) ** 2).sum(1)); s.cum = np.concatenate([[0], np.cumsum(seg)]); s.L = s.cum[-1]
            s.P = p; pad = s.w + 4
            x0, y0 = np.floor(p.min(0) - pad).astype(int); x1, y1 = np.ceil(p.max(0) + pad).astype(int)
            s.box = (max(0, x0), max(0, y0), min(WW, x1), min(WH, y1))
            if s.dur is None: s.dur = max(0.12, s.L / s.vel)
        else:  # texto
            f = ImageFont.truetype(s.font, s.size)
            bb = f.getbbox(s.txt); tw, th = bb[2] - bb[0], bb[3] - bb[1]
            x, y = wpt(s.pos)
            if s.anchor == 'c': x -= tw / 2
            img = Image.new('L', (tw + 24, th + 24), 0); d = ImageDraw.Draw(img)
            d.text((12 - bb[0], 12 - bb[1]), s.txt, font=f, fill=255)
            if getattr(s, 'rot', 0): img = img.rotate(s.rot, Image.BICUBIC, expand=True)
            x0, y0 = int(x - 12 - (img.width - tw - 24) / 2), int(y - 12 - (img.height - th - 24) / 2)
            s.img = img; s.box = (x0, y0, x0 + img.width, y0 + img.height)
            s.tw = img.width

    def draw_upto(s, f):
        x0, y0, x1, y1 = s.box
        if s.kind == 'stroke':
            L = s.L * f; k = int(np.searchsorted(s.cum, L))
            pts = [tuple(q) for q in s.P[:max(1, k)]]
            if 0 < k < len(s.P):
                a = (L - s.cum[k - 1]) / max(1e-6, s.cum[k] - s.cum[k - 1]); q = s.P[k - 1] + (s.P[k] - s.P[k - 1]) * a; pts.append(tuple(q))
            img = Image.new('L', (x1 - x0, y1 - y0), 0); d = ImageDraw.Draw(img)
            pts = [(a - x0, b - y0) for a, b in pts]
            if len(pts) > 1: d.line(pts, fill=255, width=s.w, joint='curve')
            r = s.w / 2
            for q in (pts[0], pts[-1]): d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=255)
            return img.filter(ImageFilter.GaussianBlur(0.7))
        else:
            if f >= 1: return s.img
            ramp = np.clip((np.arange(s.img.width) - f * (s.img.width + 40) + 40) / -40.0, 0, 1)
            m = Image.fromarray((np.repeat(ramp[None, :], s.img.height, 0) * 255).astype(np.uint8))
            return ImageChops.multiply(s.img, m)

    def prog(s, t):
        return eio((t - s.t0) / s.dur) if s.kind == 'stroke' else min(1, max(0, (t - s.t0) / s.dur))

    def tip(s, t):
        f = s.prog(t)
        if s.kind == 'stroke':
            L = s.L * f; k = min(len(s.P) - 1, max(1, int(np.searchsorted(s.cum, L))))
            a = (L - s.cum[k - 1]) / max(1e-6, s.cum[k] - s.cum[k - 1]); q = s.P[k - 1] + (s.P[k] - s.P[k - 1]) * min(1, max(0, a))
            return float(q[0]), float(q[1])
        x0, y0, x1, y1 = s.box
        x = x0 + 12 + f * (s.tw - 24)
        return x, y0 + (y1 - y0) * (0.45 + 0.3 * math.sin(t * 38))

    def alpha(s, t):
        if t < s.t0: return 0
        if s.t_end is not None and t > s.t_end: return max(0.0, 1 - (t - s.t_end) / 0.22)
        return 1.0

    def mask(s, t):
        f = s.prog(t)
        if f >= 1:
            if s.full is None: s.full = s.draw_upto(1)
            return s.full
        return s.draw_upto(f)


ELS = []


def jit(pts, a=1.1):
    p = np.array(pts, np.float32)
    seg = np.sqrt(((p[1:] - p[:-1]) ** 2).sum(1)); cum = np.concatenate([[0], np.cumsum(seg)])
    n = max(6, int(cum[-1] / 10) + 1); u = np.linspace(0, cum[-1], n)
    pts = np.stack([np.interp(u, cum, p[:, 0]), np.interp(u, cum, p[:, 1])], 1).astype(np.float32)
    off = rng.standard_normal((n, 2)).astype(np.float32)
    k = np.ones(5) / 5
    for j in range(2): off[:, j] = np.convolve(off[:, j], k, mode='same')
    return [tuple(q) for q in pts + off * a]


def stroke(col, pts, t0, w=7, vel=2600, dur=None, t_end=None, grp=0, j=1.0, snd=True):
    e = El('stroke', col, t0, dur, t_end, grp, pts=jit(pts, j), w=w, vel=vel); ELS.append(e)
    if snd: EV.append(['tiza', round(e.t0, 3), round(e.dur, 3), min(1.0, w / 9)])
    return e


def arc(cx, cy, r, a0, a1, n=None):  # grados matemáticos (y hacia arriba)
    n = n or max(8, int(abs(a1 - a0) / 3))
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))), cy - r * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1)))) for i in range(n)]


def text(col, txt, pos, t0, size=70, font=F_HD, dur=None, anchor='c', t_end=None, grp=0, rot=0, snd=True):
    e = El('text', col, t0, 1, t_end, grp, txt=txt, pos=pos, size=size, font=font, anchor=anchor, rot=rot)
    e.dur = dur or max(0.2, len(txt) * 0.035); ELS.append(e)
    if snd: EV.append(['escribe', round(t0, 3), round(e.dur, 3), min(1.0, size / 110)])
    return e


def dashed(col, pts, t0, w=5, on=22, off=16, vel=3000, grp=0, t_end=None):
    p = np.array(pts, np.float32); seg = np.sqrt(((p[1:] - p[:-1]) ** 2).sum(1)); cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1]; s = 0; t = t0; out = []
    while s < L:
        e = min(L, s + on); ss_ = np.linspace(s, e, 4)
        q = [tuple(np.array([np.interp(v, cum, p[:, 0]), np.interp(v, cum, p[:, 1])])) for v in ss_]
        out.append(stroke(col, q, t, w=w, dur=(e - s) / vel + 0.02, grp=grp, t_end=t_end, j=0.4, snd=False)); t += (on + off) / vel; s += on + off
    EV.append(['tiza', round(t0, 3), round(t - t0, 3), 0.5])
    return out

# ---------------------------------------------------------------- geometría
CX, CY = 540, 840


def glorieta(t0, grp, RO, RI, carriles, t_end=None, rapido=1.0, cx=CX, cy=CY, brazo=80, largo=(1290, 450, 1060, 20)):
    """Dibuja la glorieta (vista cenital). Devuelve el tiempo al acabar."""
    t = t0; v = 3200 * rapido
    hg = math.degrees(math.asin(brazo / RO))
    for a0 in (hg, 90 + hg, 180 + hg, 270 + hg):
        e = stroke('w', arc(cx, cy, RO, a0, a0 + 90 - 2 * hg), t, w=8, vel=v, grp=grp, t_end=t_end); t += e.dur * 0.75
    e = stroke('w', arc(cx, cy, RI, 90, 450, 60), t, w=8, vel=v, grp=grp, t_end=t_end); t += e.dur * 0.8
    # rayado de la isleta
    for i in range(-4, 5):
        y = cy + i * RI * 0.2; hw = math.sqrt(max(0, (RI * 0.86) ** 2 - (i * RI * 0.2) ** 2))
        if hw > 10:
            stroke('w', [(cx - hw, y + hw * 0.35), (cx + hw, y - hw * 0.35)], t, w=4, vel=9000, grp=grp, t_end=t_end, snd=False); t += 0.02
    EV.append(['tiza', round(t - 0.2, 3), 0.2, 0.35])
    c = RO * math.cos(math.radians(hg))
    sS, sN, sE, sW = largo
    # brazos: bordes
    for sx in (-brazo, brazo):
        e = stroke('w', [(cx + sx, cy + c), (cx + sx, sS)], t, w=8, vel=v, grp=grp, t_end=t_end); t += e.dur * 0.6
        e = stroke('w', [(cx + sx, cy - c), (cx + sx, sN)], t, w=8, vel=v, grp=grp, t_end=t_end); t += e.dur * 0.6
    for sy in (-brazo, brazo):
        e = stroke('w', [(cx + c, cy + sy), (sE, cy + sy)], t, w=8, vel=v, grp=grp, t_end=t_end); t += e.dur * 0.6
        e = stroke('w', [(cx - c, cy + sy), (sW, cy + sy)], t, w=8, vel=v, grp=grp, t_end=t_end); t += e.dur * 0.6
    # líneas centrales discontinuas de los brazos
    dashed('w', [(cx, cy + RO + 8), (cx, sS)], t, w=4, grp=grp, t_end=t_end, vel=6000)
    dashed('w', [(cx, cy - RO - 8), (cx, sN)], t, w=4, grp=grp, t_end=t_end, vel=6000)
    dashed('w', [(cx + RO + 8, cy), (sE, cy)], t, w=4, grp=grp, t_end=t_end, vel=6000)
    dashed('w', [(cx - RO - 8, cy), (sW, cy)], t, w=4, grp=grp, t_end=t_end, vel=6000)
    t += 0.12
    if carriles == 2:
        dashed('w', arc(cx, cy, (RO + RI) / 2, 0, 360, 120), t, w=4, on=26, off=20, grp=grp, t_end=t_end, vel=5200)
        t += 0.2
    return t

# ---------------------------------------------------------------- coches (sprites)
def coche(col, lab):
    s = 3; w, h = 60 * s, 104 * s
    img = Image.new('L', (w + 40 * s, h + 40 * s), 0); d = ImageDraw.Draw(img)
    o = 20 * s
    d.rounded_rectangle([o, o, o + w, o + h], radius=22 * s, outline=255, width=6 * s)
    d.polygon([(o + 10 * s, o + 30 * s), (o + w - 10 * s, o + 30 * s), (o + w - 16 * s, o + 48 * s), (o + 16 * s, o + 48 * s)], outline=255, width=4 * s)
    d.rounded_rectangle([o + 14 * s, o + 84 * s, o + w - 14 * s, o + 96 * s], radius=4 * s, outline=255, width=4 * s)
    for i in range(-3, 10):  # rayado del relleno
        y = o + 52 * s + i * 7 * s
        d.line([(o + 8 * s, y + 10 * s), (o + w - 8 * s, y - 8 * s)], fill=150, width=2 * s)
    m = Image.new('L', img.size, 0); ImageDraw.Draw(m).rounded_rectangle([o + 4 * s, o + 50 * s, o + w - 4 * s, o + 82 * s], radius=4 * s, fill=255)
    hatch = ImageChops.multiply(img.point(lambda v: 150 if v == 150 else 0), m)
    img = ImageChops.lighter(img.point(lambda v: 255 if v == 255 else 0), hatch)
    for yy in (o + 18 * s, o + h - 22 * s):  # ruedas asomando
        for xx in (o - 4 * s, o + w - 2 * s):
            d2 = ImageDraw.Draw(img); d2.line([(xx, yy - 10 * s), (xx, yy + 10 * s)], fill=255, width=6 * s)
    img = img.resize((img.width // s, img.height // s), Image.LANCZOS)
    g = np.asarray(img, np.float32) / 255
    n = rng.random(g.shape).astype(np.float32)
    g = g * np.where(n < 0.16, 0.35, 0.95 + 0.05 * n)
    a = Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    rgba = Image.new('RGBA', a.size, COLS[col] + (0,)); rgba.putalpha(a)
    return rgba


CARS = {'rosa': coche('p', ''), 'blanco': coche('w', ''), 'menta': coche('m', '')}


def sello(col, kind, size=90):
    img = Image.new('L', (size * 2, size * 2), 0); d = ImageDraw.Draw(img)
    if kind == 'tick':
        d.line([(size * .45, size * 1.05), (size * .85, size * 1.45), (size * 1.6, size * .5)], fill=255, width=int(size * .16), joint='curve')
    else:
        d.line([(size * .5, size * .5), (size * 1.5, size * 1.5)], fill=255, width=int(size * .16))
        d.line([(size * 1.5, size * .5), (size * .5, size * 1.5)], fill=255, width=int(size * .16))
    g = np.asarray(img.filter(ImageFilter.GaussianBlur(1)), np.float32) / 255
    g = g * np.where(rng.random(g.shape) < 0.15, 0.4, 1.0)
    a = Image.fromarray((g * 255).astype(np.uint8)); r = Image.new('RGBA', a.size, COLS[col] + (0,)); r.putalpha(a); return r


TICK_M = sello('m', 'tick', 80); TICK_W = sello('m', 'tick', 70)


def ring(r, th):
    return (CX + r * math.cos(math.radians(th)), CY - r * math.sin(math.radians(th)))


def lerp(a, b, x): return a + (b - a) * x


def tramo(t, keys):
    """keys: lista (t, valor). interpolación suave entre claves."""
    if t <= keys[0][0]: return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t <= tb: return lerp(va, vb, eio((t - ta) / (tb - ta)))
    return keys[-1][1]


def tramo_lin(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t <= tb: return lerp(va, vb, (t - ta) / (tb - ta))
    return keys[-1][1]

# posiciones de coches: función t -> (x, y) en coordenadas de pantalla neutra
R1O, R1I = 290, 165; L1 = 228
R2O, R2I = 300, 140; IN2, OUT2 = 172, 266


def pos_rosa(t):
    if t < 7.0:  # escena 1: espera en la entrada sur y luego entra
        if t < 5.35: return (CX + 40, 1195 - 30 * ss((t - 0.9) / 0.9) + 0 * t)
        # entrada: curva hasta el anillo y sigue en sentido antihorario
        u = (t - 5.35) / 1.6
        th = lerp(-78, -20, eio(u)); r = lerp(L1 + 60, L1, ss(u * 1.6))
        p0 = (CX + 40, 1165); p1 = ring(r, th)
        k = ss(u * 2.2)
        return (lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k))
    if t < 15.75:  # escena 2
        th = tramo(t, [(8.2, -150), (11.15, -62), (13.9, -62), (15.6, 30)])
        return ring(IN2, th)
    if t < 18.3:  # truco: se pone por fuera antes y sale
        u = t
        th = tramo_lin(u, [(16.0, -175), (16.1, -172), (17.6, -20), (17.75, -12)])
        r = tramo(u, [(16.0, IN2), (16.35, IN2), (17.0, OUT2), (18.3, OUT2)])
        if u > 17.75:
            # ya en el brazo de salida: recto hacia el este
            k = (u - 17.75) / 0.5
            p = ring(OUT2, -12); return (p[0] + 380 * k, lerp(p[1], CY + 40, ss(k * 1.5)))
        return ring(r, th)
    # otra vuelta (por dentro, sin poder salir)
    th = tramo(t, [(18.45, -70), (20.55, 290)])
    return ring(IN2, th)


def pos_blanco(t):  # escena 1: dentro de la glorieta
    th = tramo_lin(t, [(0.0, -175), (4.6, -95), (6.3, -10)])
    if t < 4.6: th = lerp(-175, -95, ss(t / 4.6) * 0.3 + (t / 4.6) * 0.7)
    return ring(L1, th)


def pos_menta(t):
    if t < 15.75:
        th = tramo(t, [(8.2, -172), (11.15, -86), (12.9, -86), (15.2, 75), (15.75, 95)])
        return ring(OUT2, th)
    th = tramo(t, [(18.45, -76), (20.55, 95)])
    return ring(OUT2, th)


def rumbo(fn, t):
    a = fn(t - 0.02); b = fn(t + 0.02)
    dx, dy = b[0] - a[0], b[1] - a[1]
    if abs(dx) + abs(dy) < 0.05: return None
    return math.degrees(math.atan2(-dx, -dy))  # 0 = hacia arriba (rotación PIL antihoraria)


def vis_coche(nombre, t):
    if nombre == 'rosa':
        tr = [(0.75, 1.05, 6.55, 6.9), (8.0, 8.3, 15.55, 15.8), (15.85, 16.05, 18.0, 18.26), (18.3, 18.45, 20.55, 20.75)]
    elif nombre == 'blanco':
        tr = [(0.9, 1.2, 6.55, 6.9)]
    else:
        tr = [(8.05, 8.35, 15.35, 15.7), (18.3, 18.45, 20.4, 20.7)]
    for a, b, c, d in tr:
        if a <= t <= d: return ss((t - a) / (b - a)) * (1 - ss((t - c) / (d - c)))
    return 0.0


ULT = {}


def dibuja_coche(fr, nombre, fn, t, etiqueta=None, col_et='w', interm=False):
    v = vis_coche(nombre, t)
    if v <= 0.01: return
    x, y = fn(t); h = rumbo(fn, t)
    if h is None: h = ULT.get(nombre, 0)
    else:
        # suaviza el rumbo
        h0 = ULT.get(nombre, h); dh = (h - h0 + 180) % 360 - 180; h = h0 + dh * 0.5
    ULT[nombre] = h
    spr = CARS[nombre].rotate(h, Image.BICUBIC, expand=True)
    # estela de tiza (frotado) detrás
    for k, a in ((0.06, 0.18), (0.12, 0.08)):
        xx, yy = fn(t - k)
        if abs(xx - x) + abs(yy - y) > 3:
            s2 = spr.copy(); s2.putalpha(s2.getchannel('A').point(lambda q: int(q * a * v)))
            fr.alpha_composite(s2, (int(xx + M - s2.width / 2), int(yy + M - s2.height / 2)))
    s = spr if v > 0.99 else spr.copy()
    if v <= 0.99: s.putalpha(s.getchannel('A').point(lambda q: int(q * v)))
    fr.alpha_composite(s, (int(x + M - s.width / 2), int(y + M - s.height / 2)))
    if interm and (int(t * 3.2) % 2 == 0):  # intermitente derecho (tiza ámbar)
        hr = math.radians(h)
        fx, fy = -math.sin(hr), -math.cos(hr)  # hacia delante en pantalla
        rx, ry = math.cos(hr), -math.sin(hr)  # derecha del coche
        rx, ry = -ry * 0 + (-fy), fx  # derecha = girar delante 90° horario
        d = ImageDraw.Draw(fr)
        for sgn in (1, -1):
            px, py = x + M + fx * 52 * sgn + rx * 30, y + M + fy * 52 * sgn + ry * 30
            for k in range(3):
                ang = math.atan2(ry, rx) + (k - 1) * 0.5
                d.line([(px + math.cos(ang) * 10, py + math.sin(ang) * 10), (px + math.cos(ang) * 24, py + math.sin(ang) * 24)], fill=AMBER + (int(230 * v),), width=5)
    if etiqueta:
        f = FONT_ET; d = ImageDraw.Draw(fr)
        tw = f.getlength(etiqueta)
        d.text((x + M - tw / 2, y + M - 122), etiqueta, font=f, fill=COLS[col_et] + (int(255 * v),))


FONT_ET = ImageFont.truetype(F_SK, 46)

# ---------------------------------------------------------------- guion visual
def construye():
    # cabecera y cronómetro (ya en marcha en el primer fotograma)
    text('w', 'ROTONDAS', (84, 120), -0.22, size=112, font=F_SK, anchor='l', dur=0.62)
    text('p', 'en 15 segundos', (92, 250), 0.42, size=62, anchor='l', dur=0.45)
    stroke('w', arc(905, 210, 80, 90, 450, 70), -0.1, w=7, vel=2600)
    stroke('w', [(905, 118), (905, 100)], 0.25, w=7, vel=1500)
    stroke('w', [(890, 98), (920, 98)], 0.3, w=7, vel=1500)
    # escena 1: glorieta de un carril
    t = glorieta(-0.15, 1, R1O, R1I, 1, rapido=1.0)
    dashed('w', [(CX + 4, 1128), (CX + 76, 1128)], 1.35, w=6, on=14, off=10, grp=1)
    stroke('w', [(CX + 18, 1238), (CX + 62, 1238), (CX + 40, 1272), (CX + 18, 1238)], 1.45, w=5, vel=1400, grp=1)
    # flechas del sentido de giro
    stroke('w', arc(CX, CY, L1, 125, 158, 14), 2.0, w=5, vel=1800, grp=1)
    stroke('w', [ring(L1, 158), (ring(L1, 158)[0] - 4, ring(L1, 158)[1] - 24)], 2.2, w=5, vel=1500, grp=1)
    stroke('w', [ring(L1, 158), (ring(L1, 158)[0] + 20, ring(L1, 158)[1] - 8)], 2.25, w=5, vel=1500, grp=1)
    text('p', 'quiere entrar', (CX + 190, 1235), 2.15, size=56, grp=1, t_end=5.2)
    text('w', 'ya está dentro', (215, 1100), 3.35, size=56, grp=1, t_end=5.2)
    stroke('w', [(230, 1060), (262, 1010)], 3.75, w=5, vel=1200, grp=1, t_end=5.2)
    # escena 2: dos carriles (tras el borrador)
    t = glorieta(7.15, 2, R2O, R2I, 2, rapido=1.5)
    text('p', 'TU SALIDA', (880, 690), 8.35, size=48, font=F_SK, grp=2)
    stroke('p', [(880, 720), (880, 800)], 8.75, w=6, vel=1200, grp=2)
    stroke('p', [(862, 776), (880, 806), (898, 776)], 8.85, w=6, vel=1200, grp=2)
    # trayectorias que se cruzan
    tr_p = [ring(lerp(IN2, OUT2, ss((a + 62) / 45)), a) for a in np.linspace(-62, -14, 22)] + [(ring(OUT2, -12)[0] + 30, CY + 40), (1000, CY + 40)]
    dashed('p', tr_p, 9.4, w=6, grp=2, vel=1500, t_end=15.7)
    dashed('m', arc(CX, CY, OUT2, -80, 35, 40), 9.9, w=6, grp=2, vel=1500, t_end=15.7)
    cxp = ring(OUT2 - 8, -30)
    stroke('r', arc(cxp[0], cxp[1], 46, 100, 470, 50), 11.05, w=7, vel=900, grp=2, t_end=15.7)
    text('r', '!', (cxp[0] + 62, cxp[1] - 90), 11.45, size=90, font=F_SK, grp=2, t_end=15.7)
    # respuesta
    stroke('r', [(cxp[0] - 30, cxp[1] - 30), (cxp[0] + 30, cxp[1] + 30)], T_WRONG, w=10, vel=900, grp=2, t_end=15.7)
    stroke('r', [(cxp[0] + 30, cxp[1] - 30), (cxp[0] - 30, cxp[1] + 30)], T_WRONG + 0.12, w=10, vel=900, grp=2, t_end=15.7)
    text('m', 'ÉL PASA', (255, 1060), 12.95, size=66, font=F_SK, grp=2, t_end=15.2)
    text('r', 'TÚ CEDES', (255, 1160), 13.45, size=66, font=F_SK, grp=2, t_end=15.2)
    stroke('r', [(110, 1205), (400, 1198)], 13.95, w=6, vel=1400, grp=2, t_end=15.2)
    # ¡TIEMPO!
    text('r', '¡TIEMPO!', (470, 330), T_BELL, size=112, font=F_SK, dur=0.16, rot=4, t_end=16.0, snd=False)
    # truco
    buena = [ring(IN2, a) for a in np.linspace(-175, -140, 8)] + [ring(lerp(IN2, OUT2, ss((a + 140) / 45)), a) for a in np.linspace(-140, -95, 14)] + \
            [ring(OUT2, a) for a in np.linspace(-95, -14, 24)] + [(ring(OUT2, -12)[0] + 30, CY + 40), (1000, CY + 40)]
    dashed('m', buena, 16.0, w=6, grp=2, vel=2600, t_end=18.25)
    text('m', 'antes', (235, 1125), 16.45, size=62, font=F_SK, grp=2, t_end=18.25)
    stroke('m', [(300, 1075), (380, 1010)], 16.8, w=6, vel=1200, grp=2, t_end=18.25)
    # otra vuelta
    text('p', '+1 VUELTA', (235, 565), 18.75, size=60, font=F_SK, grp=2)
    stroke('p', arc(CX, CY, IN2, -70, 255, 100), 18.5, w=5, vel=1, dur=2.05, grp=2)
    text('w', 'sin drama :)', (255, 1120), 19.6, size=56, grp=2)
    # pregunta final (tras el segundo borrado): mini glorieta con salidas numeradas
    fx, fy = CX, 860
    glorieta(21.25, 3, 230, 100, 2, rapido=2.2, cx=fx, cy=fy, brazo=70, largo=(1120, 560, 900, 180))
    for n, (px, py) in zip('123', [(955, fy), (fx + 125, 585), (125, fy)]):
        stroke('p' if n == '3' else 'w', arc(px, py, 40, 90, 450, 40), 21.75 + int(n) * 0.12, w=6, vel=2400)
        text('p' if n == '3' else 'w', n, (px, py - 30), 21.85 + int(n) * 0.12, size=56, font=F_SK, dur=0.12)
    text('p', 'VAS A LA 3ª SALIDA', (CX, 395), 21.35, size=84, font=F_SK, dur=0.55)
    stroke('p', [(fx + 30, 1100), (fx + 30, 1000)] + arc(fx, fy, 165, -80, 172, 50) + [(200, fy - 35)], 22.2, w=7, vel=1, dur=1.2)
    text('w', '¿Tú por qué carril entras?', (CX, 1200), 22.95, size=74, dur=0.6)
    text('w', 'DENTRO', (300, 1322), 23.7, size=92, font=F_SK, dur=0.3)
    text('w', 'o', (CX, 1330), 23.95, size=70, dur=0.08)
    text('m', 'FUERA', (790, 1320), 24.05, size=92, font=F_SK, dur=0.3)
    stroke('w', [(125, 1300), (475, 1300), (475, 1432), (125, 1432), (125, 1300)], 23.75, w=5, vel=3000)
    stroke('m', [(645, 1300), (935, 1300), (935, 1432), (645, 1432), (645, 1300)], 24.1, w=5, vel=3000)
    text('w', 'te leo en comentarios', (CX, 1490), 24.45, size=52, dur=0.45)
    # subtítulos escritos en la zona baja
    for k, (t0, s) in VOZ.items():
        if k in ('l8', 'l11'): continue
        nxt = [v[0] for kk, v in VOZ.items() if v[0] > t0]
        te = min(nxt) - 0.12 if nxt else DUR
        if k == 'l10': te = T_ERASE2[0]
        lines = envuelve(s, 70, 920)
        for i, ln in enumerate(lines):
            text('w', ln, (CX, 1380 + i * 82), t0 + i * 0.22, size=70, dur=min(0.35, 0.02 * len(ln) + 0.1), t_end=te, snd=False)


def envuelve(s, size, wmax):
    f = ImageFont.truetype(F_HD, size); pal = s.split(); out = []; cur = ''
    for p in pal:
        c = (cur + ' ' + p).strip()
        if f.getlength(c) > wmax and cur: out.append(cur); cur = p
        else: cur = c
    out.append(cur); return out

# ---------------------------------------------------------------- borrador
BORR = None


def borrador_img():
    w, h = 150, 340
    img = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([20, 20, 20 + w, 20 + h], radius=16, fill=(150, 104, 62, 255))
    d.rounded_rectangle([20, 20, 20 + w * 0.34, 20 + h], radius=14, fill=(70, 66, 74, 255))
    for i in range(0, h, 9): d.line([(30, 24 + i), (20 + w * 0.32, 24 + i)], fill=(86, 80, 90, 255), width=2)
    for i in range(6): d.line([(20 + w * 0.5 + i * 11, 30), (20 + w * 0.5 + i * 11, h + 10)], fill=(170, 122, 78, 255), width=2)
    d.rounded_rectangle([20, 20, 20 + w, 20 + h], radius=16, outline=(90, 60, 34, 255), width=3)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([20, 20, 20 + w, 20 + h], radius=16, fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    out = Image.new('RGBA', (img.width + 30, img.height + 30), (0, 0, 0, 0)); out.alpha_composite(sh, (22, 26)); out.alpha_composite(img, (0, 0))
    return out


def ruta_borrador(t, T):
    a, b = T; u = (t - a) / (b - a)
    if u < 0 or u > 1: return None
    n = 4; k = min(n - 1, int(u * n)); f = eio(u * n - k)
    y = 470 + k * 330
    x = lerp(-120, 1200, f) if k % 2 == 0 else lerp(1200, -120, f)
    return x, y + 30 * math.sin(f * math.pi * 2)


def mascara_borrado(t, T):
    """zona ya barrida por el borrador hasta t (en coordenadas de mundo)."""
    a, b = T; m = Image.new('L', (WW, WH), 0); d = ImageDraw.Draw(m)
    tt = a
    while tt <= min(t, b):
        p = ruta_borrador(tt, T)
        if p: d.rectangle([p[0] + M - 85, p[1] + M - 180, p[0] + M + 85, p[1] + M + 180], fill=255)
        tt += 1 / 240
    return m.filter(ImageFilter.GaussianBlur(14))

# ---------------------------------------------------------------- tiza en la mano y polvo
def tiza_img():
    w, h = 26, 120
    img = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i in range(w):
        s = 0.62 + 0.38 * math.sin(math.pi * (i + 0.5) / w)
        c = tuple(int(v * s) for v in (246, 246, 238))
        d.line([(4 + i, 10), (4 + i, 4 + h)], fill=c + (255,))
    d.ellipse([4, 4, 4 + w, 18], fill=(230, 230, 222, 255))
    img = img.rotate(-38, Image.BICUBIC, expand=True)
    return img


TIZA = tiza_img()


def pista_tiza():
    """posición suavizada de la punta de la tiza en cada fotograma + partículas."""
    N = int(DUR * FPS) + 1
    act = [e for e in ELS if (e.kind == 'stroke' and e.dur > 0.1) or (e.kind == 'text' and e.dur > 0.15)]
    pos = np.zeros((N, 2)); al = np.zeros(N); drawing = np.zeros(N, bool)
    e0 = min(act, key=lambda e: e.t0); cur = np.array(e0.tip(max(0, e0.t0))); a = 0.0
    for i in range(N):
        t = i / FPS
        ac = [e for e in act if e.t0 <= t <= e.t0 + e.dur]
        if ac:
            e = max(ac, key=lambda e: e.t0); tgt = np.array(e.tip(t)); drawing[i] = True
            cur = cur + (tgt - cur) * (0.85 if np.linalg.norm(tgt - cur) < 200 else 0.35); a = min(1, a + 0.25)
        else:
            nx = [e for e in act if 0 < e.t0 - t < 0.3]
            if nx:
                tgt = np.array(min(nx, key=lambda e: e.t0).tip(min(nx, key=lambda e: e.t0).t0)); cur = cur + (tgt - cur) * 0.25; a = min(1, a + 0.12)
            else:
                cur = cur + (np.array([cur[0] + 40, cur[1] + 60]) - cur) * 0.1; a = max(0, a - 0.09)
        pos[i] = cur; al[i] = a
    # partículas de polvo
    P = []
    prng = np.random.default_rng(7)
    for i in range(N):
        if drawing[i]:
            for _ in range(2):
                P.append((i, pos[i][0] + prng.normal(0, 3), pos[i][1] + prng.normal(0, 3), prng.normal(0, 40), prng.uniform(-40, 30), prng.uniform(0.5, 1.2), prng.uniform(1.0, 2.6)))
        for T in (T_ERASE1, T_ERASE2):
            p = ruta_borrador(i / FPS, T)
            if p:
                for _ in range(14):
                    P.append((i, p[0] + prng.normal(0, 60), p[1] + prng.normal(0, 150), prng.normal(0, 90), prng.uniform(-60, 40), prng.uniform(0.6, 1.6), prng.uniform(1.0, 3.2)))
    return pos, al, P


# ---------------------------------------------------------------- cámara
def camara(t):
    z = tramo(t, [(0, 1.04), (6.4, 1.0), (8.3, 1.02), (11.0, 1.03), (11.7, 1.06), (12.9, 1.06), (13.5, 1.03), (15.2, 1.04), (15.35, 1.05), (15.9, 1.03), (18.4, 1.04), (20.6, 1.02), (21.3, 1.0), (DUR, 1.07)])
    fx = tramo(t, [(0, 540), (6.4, 540), (11.0, 560), (11.7, 585), (12.9, 585), (13.6, 580), (21.3, 540)])
    fy = tramo(t, [(0, 900), (6.4, 960), (11.0, 930), (11.7, 880), (12.9, 880), (13.6, 930), (21.3, 930), (DUR, 900)])
    z += 0.006 * math.sin(t * 0.9)
    fx += 6 * math.sin(t * 0.53); fy += 5 * math.sin(t * 0.71 + 1)
    # sacudida de la campana
    if T_BELL <= t < T_BELL + 0.5:
        k = (1 - (t - T_BELL) / 0.5) ** 2; fx += 9 * k * math.sin(t * 90); fy += 7 * k * math.cos(t * 77)
    # no salir de la pizarra
    hw, hh = W / 2 / z, H / 2 / z
    fx = min(max(fx, hw - M + 2), W + M - hw - 2); fy = min(max(fy, hh - M + 2), H + M - hh - 2)
    return z, fx, fy

# ---------------------------------------------------------------- repisa (fija en pantalla, paralaje)
def repisa():
    h = 150
    img = Image.new('RGBA', (W + 200, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    a = np.zeros((h, W + 200, 4), np.uint8)
    yy = np.arange(h)[:, None]; xx = np.arange(W + 200)[None, :]
    veta = np.sin(xx / 37.0 + np.sin(xx / 211.0) * 3 + yy / 9.0) * 0.5 + 0.5
    base = np.array([112, 74, 44]); col = base[None, None, :] * (0.82 + 0.18 * veta[..., None])
    col[:22] *= 1.25; col[22:30] *= 0.6
    a[..., :3] = np.clip(col, 0, 255); a[..., 3] = 255
    a[:6, :, 3] = (np.linspace(0, 255, 6)[:, None]).astype(np.uint8)
    img = Image.fromarray(a, 'RGBA')
    d = ImageDraw.Draw(img)
    for x0, l, c in ((180, 70, (240, 240, 232)), (300, 46, PINK), (960, 58, MINT), (1040, 38, (240, 240, 232))):
        d.rounded_rectangle([x0, 4, x0 + l, 22], radius=9, fill=c + (255,))
        d.line([(x0 + 4, 8), (x0 + l - 4, 8)], fill=(255, 255, 255, 120), width=2)
    sh = Image.new('RGBA', (W + 200, 60), (0, 0, 0, 0))
    g = np.zeros((60, W + 200, 4), np.uint8); g[..., 3] = (np.linspace(0, 110, 60)[:, None]).astype(np.uint8); sh = Image.fromarray(g, 'RGBA')
    return img, sh


REP, REP_SH = repisa()


def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = ((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.62)) ** 2
    v = 1 - 0.32 * np.clip(r - 0.35, 0, 1.2)
    return v[..., None]


VIG = vignette()
NOISE = [(np.random.default_rng(100 + i).standard_normal((H // 2, W // 2)).astype(np.float32)) for i in range(6)]

# ---------------------------------------------------------------- render
def prepara():
    global BASE, GR, TIP, TIPA, PART, BORR
    construye()
    BASE = pizarra(); GR = grano(); BORR = borrador_img()
    TIP, TIPA, PART = pista_tiza()
    # eventos de sonido extra
    for T in (T_ERASE1, T_ERASE2):
        for k in range(4): EV.append(['borra', round(T[0] + (T[1] - T[0]) * k / 4, 3), round((T[1] - T[0]) / 4, 3), 1.0])
    for s in range(15): EV.append(['tic', round(T_TIMER0 + s + 1, 3), 0, 1.0 if s >= 10 else 0.7])
    EV.append(['campana', T_BELL, 0, 1]); EV.append(['bien', T_CORRECT, 0, 1]); EV.append(['mal', T_WRONG, 0, 1])
    EV.append(['bien', 4.9, 0, 0.7]); EV.append(['bien', 17.9, 0, 0.7])
    for a, b in ((1.0, 1.4), (5.4, 6.6), (8.2, 11.1), (12.9, 15.5), (16.0, 18.2), (18.45, 20.6)): EV.append(['coche', a, b - a, 0.6])
    for t0 in (15.85,): EV.append(['puff', t0, 0, 1])
    json.dump(EV, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eventos.json'), 'w'))


_cache = {}


def capa_color(col, t):
    """máscara combinada (tamaño mundo) de todos los elementos de un color en t."""
    es = [e for e in ELS if e.col == col and e.alpha(t) > 0]
    fijos = tuple(sorted(id(e) for e in es if e.prog(t) >= 1 and e.alpha(t) >= 1 and e.grp == 0)) if False else None
    m = Image.new('L', (WW, WH), 0)
    g1, g2 = T_ERASE1, T_ERASE2
    for e in es:
        a = e.alpha(t)
        mk = e.mask(t)
        if a < 1: mk = mk.point(lambda q, a=a: int(q * a))
        x0, y0, x1, y1 = e.box
        reg = m.crop((x0, y0, x1, y1)); m.paste(ImageChops.lighter(reg, mk.crop((0, 0, x1 - x0, y1 - y0))), (x0, y0))
    return m


def grupo_vivo(e, t):
    if e.grp == 1 and t >= T_ERASE1[1]: return False
    if e.grp == 2 and t >= T_ERASE2[1]: return False
    return True


FANTASMA = {}


def fantasma(grp):
    if grp in FANTASMA: return FANTASMA[grp]
    tend = T_ERASE1[0] - 0.01 if grp == 1 else T_ERASE2[0] - 0.01
    m = Image.new('L', (WW, WH), 0)
    for e in ELS:
        if e.grp == grp and e.alpha(tend) > 0 and e.t0 < tend:
            x0, y0, x1, y1 = e.box; mk = e.mask(tend)
            reg = m.crop((x0, y0, x1, y1)); m.paste(ImageChops.lighter(reg, mk.crop((0, 0, x1 - x0, y1 - y0))), (x0, y0))
    FANTASMA[grp] = m.filter(ImageFilter.GaussianBlur(5)).point(lambda q: int(q * 0.09))
    return FANTASMA[grp]


def frame(i):
    t = i / FPS
    fr = BASE.copy()
    # restos de lo borrado
    for grp, T in ((1, T_ERASE1), (2, T_ERASE2)):
        if t >= T[0]:
            E = mascara_borrado(t, T) if t < T[1] else None
            g = fantasma(grp)
            if E is not None: g = ImageChops.multiply(g, E)
            fr.paste(WHITE, mask=g)
    for cname, col in COLS.items():
        es = [e for e in ELS if e.col == cname and e.alpha(t) > 0 and grupo_vivo(e, t)]
        if not es: continue
        m = Image.new('L', (WW, WH), 0)
        for e in es:
            a = e.alpha(t); mk = e.mask(t)
            if a < 1: mk = mk.point(lambda q, a=a: int(q * a))
            x0, y0, x1, y1 = e.box
            cx0, cy0 = max(0, x0), max(0, y0)
            mk = mk.crop((cx0 - x0, cy0 - y0, min(WW, x1) - x0, min(WH, y1) - y0))
            reg = m.crop((cx0, cy0, cx0 + mk.width, cy0 + mk.height)); m.paste(ImageChops.lighter(reg, mk), (cx0, cy0))
        # borrado en curso
        for grp, T in ((1, T_ERASE1), (2, T_ERASE2)):
            if T[0] <= t < T[1] and any(e.grp == grp for e in es):
                E = mascara_borrado(t, T)
                sub = Image.new('L', (WW, WH), 0)
                for e in es:
                    if e.grp != grp: continue
                    x0, y0, x1, y1 = e.box; mk = e.mask(t)
                    reg = sub.crop((x0, y0, x1, y1)); sub.paste(ImageChops.lighter(reg, mk.crop((0, 0, x1 - x0, y1 - y0))), (x0, y0))
                m = ImageChops.subtract(m, ImageChops.multiply(sub, E))
        glow = m.filter(ImageFilter.BoxBlur(6)).point(lambda q: int(q * 0.22))
        mm = ImageChops.add(ImageChops.multiply(m, GR), glow)
        fr.paste(col, mask=mm)
    fr = fr.convert('RGBA')
    # coches
    if t < 7.0:
        dibuja_coche(fr, 'blanco', pos_blanco, t)
        dibuja_coche(fr, 'rosa', pos_rosa, t)
        if 4.9 <= t < 6.6:
            k = ss((t - 4.9) / 0.18) * (1 - ss((t - 6.3) / 0.3)); x, y = pos_blanco(t)
            tk = TICK_W.copy(); tk.putalpha(tk.getchannel('A').point(lambda q: int(q * k)))
            fr.alpha_composite(tk, (int(x + M - 70), int(y + M - 190)))
    else:
        inter = (16.2 <= t <= 17.0) or (17.35 <= t <= 17.95)
        et = 'TÚ' if 8.0 < t else None
        dibuja_coche(fr, 'menta', pos_menta, t, etiqueta='ÉL' if 8.0 < t < 15.8 else None, col_et='m')
        dibuja_coche(fr, 'rosa', pos_rosa, t, etiqueta=et, col_et='p', interm=inter)
        if T_CORRECT <= t < 15.6:
            k = ss((t - T_CORRECT) / 0.18) * (1 - ss((t - 15.3) / 0.3)); x, y = pos_menta(t)
            tk = TICK_M.copy(); tk.putalpha(tk.getchannel('A').point(lambda q: int(q * k)))
            fr.alpha_composite(tk, (int(x + M + 20), int(y + M - 200)))
        if 17.85 <= t < 18.3:
            k = ss((t - 17.85) / 0.15) * (1 - ss((t - 18.1) / 0.2))
            tk = TICK_M.copy(); tk.putalpha(tk.getchannel('A').point(lambda q: int(q * k)))
            fr.alpha_composite(tk, (900 + M - 80, CY + M - 230))
    # cronómetro: número y arco restante
    d = ImageDraw.Draw(fr)
    rest = max(0.0, 15 - max(0.0, t - T_TIMER0))
    num = int(math.ceil(rest - 1e-6)) if t >= T_TIMER0 else 15
    fnum = FONT_NUM
    tw = fnum.getlength(str(num))
    shake = 0
    if T_BELL <= t < T_BELL + 0.6: shake = 8 * (1 - (t - T_BELL) / 0.6) * math.sin(t * 80)
    col_num = WHITE if num > 5 else (PINK if num > 0 else RED)
    fr_sec = (rest % 1.0)
    al = 255 if t >= T_TIMER0 else int(255 * ss((t + 0.1) / 0.35))
    d.text((905 + M - tw / 2 + shake, 160 + M), str(num), font=fnum, fill=col_num + (al,))
    if rest > 0:
        a0 = 90; a1 = 90 + 360 * rest / 15
        pts = arc(905 + M, 210 + M, 97, a0, a1, max(3, int(rest * 8)))
        d.line(pts, fill=PINK + (230,), width=9, joint='curve')
    # borrador
    for T in (T_ERASE1, T_ERASE2):
        p = ruta_borrador(t, T)
        if p:
            for k, a in ((0.012, 0.35), (0.0, 1.0)):
                q = ruta_borrador(t - k, T) or p
                b = BORR if a >= 1 else BORR.copy()
                if a < 1: b.putalpha(b.getchannel('A').point(lambda v, a=a: int(v * a)))
                fr.alpha_composite(b, (int(q[0] + M - b.width / 2), int(q[1] + M - b.height / 2)))
    # polvo
    dd = ImageDraw.Draw(fr)
    for (i0, x, y, vx, vy, life, sz) in PART:
        age = t - i0 / FPS
        if 0 <= age < life:
            px = x + vx * age + M; py = y + vy * age + 160 * age * age + M
            a = int(150 * (1 - age / life))
            dd.ellipse([px - sz, py - sz, px + sz, py + sz], fill=(235, 236, 228, a))
    # tiza
    if TIPA[i] > 0.02:
        x, y = TIP[i]
        s = TIZA.copy()
        sh = Image.new('RGBA', s.size, (0, 0, 0, 0)); sh.putalpha(s.getchannel('A').point(lambda v: int(v * 0.35 * TIPA[i])))
        sh = sh.filter(ImageFilter.GaussianBlur(5))
        lift = (1 - TIPA[i]) * 40
        fr.alpha_composite(sh, (int(x + M - 6 + 14), int(y + M - s.height + 8 + 18)))
        if TIPA[i] < 1: s.putalpha(s.getchannel('A').point(lambda v: int(v * TIPA[i])))
        fr.alpha_composite(s, (int(x + M - 6 + lift), int(y + M - s.height + 8 - lift)))
    # cámara
    z, fx, fy = camara(t)
    cx, cy = fx + M, fy + M
    out = fr.convert('RGB').transform((W, H), Image.AFFINE, (1 / z, 0, cx - (W / 2) / z, 0, 1 / z, cy - (H / 2) / z), Image.BILINEAR)
    # repisa con paralaje
    ox = int(-100 - (fx - 540) * 0.35); oy = int(H - 118 + (fy - 930) * 0.08)
    o = out.convert('RGBA'); o.alpha_composite(REP_SH, (ox, oy - 60)); o.alpha_composite(REP, (ox, oy))
    a = np.asarray(o.convert('RGB'), np.float32)
    n = NOISE[i % 6]; n = np.repeat(np.repeat(n, 2, 0), 2, 1)[..., None]
    a = a * VIG + n * 3.2
    return np.clip(a, 0, 255).astype(np.uint8)


FONT_NUM = ImageFont.truetype(F_SK, 92)

if __name__ == '__main__':
    prepara()
    if sys.argv[1] == 'prueba':
        for s in sys.argv[2:]:
            t = float(s); Image.fromarray(frame(int(round(t * FPS)))).save(f'/home/claude/w4t/f/p_{s}.png'); print(s, flush=True)
    else:
        a, b, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', outp], stdin=subprocess.PIPE)
        for i in range(a, b):
            for e in ELS: pass
            p.stdin.write(frame(i).tobytes())
            if i % 60 == 0: print(i, flush=True)
        p.stdin.close(); p.wait()
