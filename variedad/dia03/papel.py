# Halal día 3 (01/01/2027) · "Papel recortado: la gente de la cueva" (la moneda de 309 años)
# Técnica: teatrillo de papel recortado en capas, con textura de fibra, borde de corte iluminado,
# sombra proyectada según profundidad, paralaje y cámara continua. Sin personas: solo cueva, sol, moneda, ciudad.
# Uso: python3 papel.py <desde_fotograma> <hasta_fotograma> <salida.mp4>   |   python3 papel.py prueba t1 t2 ...
import sys, os, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *

W, H = 1080, 1920
rng = np.random.default_rng(3)
FC = '/usr/share/fonts/truetype/google-fonts/ofl/cardo/'
FCR = '/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/'
fnt = lambda f, s: ImageFont.truetype(f, s)
F_TIT = FC + 'Cardo-Bold.ttf'
F_IT = FCR + 'CrimsonText-SemiBoldItalic.ttf'
F_SM = FCR + 'CrimsonText-SemiBold.ttf'

CREMA = (241, 229, 206); TERRA = (192, 92, 58); OCRE = (224, 162, 74); SALVIA = (138, 165, 122)
SALVIA_O = (84, 116, 90); CIRUELA = (92, 50, 74); CIRUELA_O = (44, 22, 40); PIEDRA = (184, 138, 104)
PIEDRA_O = (140, 96, 76); MADERA = (128, 78, 50); KRAFT = (196, 160, 118); PLATA = (206, 208, 214)

cl = lambda x: max(0.0, min(1.0, x))
def ramp(t, a, b): return cl((t - a) / (b - a)) if b > a else float(t >= a)
def eo3(x): return 1 - (1 - x) ** 3
def eio(x): return x * x * (3 - 2 * x)
def eio5(x): return x ** 3 * (x * (6 * x - 15) + 10)
def back(x, s=1.7): x = x - 1; return 1 + x * x * ((s + 1) * x + s)
def lerp(a, b, k): return a + (b - a) * k
def mezcla(c1, c2, k): return tuple(int(lerp(a, b, k)) for a, b in zip(c1, c2))

# ---------- textura de papel ----------
def fbm(h, w, oct=5, base=4, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(oct):
        n = base * 2 ** o
        g = r.random((n + 1, int(n * w / h) + 2)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32) / 255; tot += amp; amp *= 0.55
    out /= tot; return (out - out.min()) / (out.max() - out.min() + 1e-6)
TEX = None
def textura(w, h, seed):
    """Fibra de papel: manchas suaves + fibras alargadas. Devuelve factor de luminancia ~1."""
    f1 = fbm(h, w, 5, 5, seed); r = np.random.default_rng(seed + 99)
    fib = Image.fromarray((r.random((max(2, h // 2), max(2, w // 9))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    fib = np.asarray(fib.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
    g = r.normal(0, 1, (h, w)).astype(np.float32)
    return 1 + (f1 - .5) * .10 + (fib - .5) * .07 + g * .018

def capa(w, h, dibuja, color, seed=0, prof=1.0, borde=True, sombra=True, grad=None):
    """Recorte de papel: dibuja(ImageDraw) pinta la máscara en blanco. Devuelve (RGBA, ox, oy) con la sombra incluida."""
    P = int(40 * prof) + 30
    m = Image.new('L', (w + 2 * P, h + 2 * P), 0); d = ImageDraw.Draw(m); dibuja(d, P)
    mk = np.asarray(m, np.float32) / 255
    tx = textura(w + 2 * P, h + 2 * P, seed)
    col = np.array(color, np.float32)[None, None, :] * tx[..., None]
    if grad is not None:   # degradado vertical suave dentro de la pieza (luz de arriba)
        yy = np.linspace(0, 1, h + 2 * P, dtype=np.float32)[:, None, None]
        col = col * (grad[0] + (grad[1] - grad[0]) * yy)
    if borde:   # filo del corte: luz arriba-izquierda, oscuro abajo-derecha
        sh = np.roll(np.roll(mk, 3, 0), 2, 1); sh2 = np.roll(np.roll(mk, -3, 0), -2, 1)
        luz = np.clip(mk - sh, 0, 1); osc = np.clip(mk - sh2, 0, 1)
        col = col + luz[..., None] * 38 - osc[..., None] * 34
    rgba = np.dstack([np.clip(col, 0, 255), mk * 255]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA')
    if sombra:
        dx, dy = int(10 * prof) + 4, int(16 * prof) + 6
        a = m.filter(ImageFilter.GaussianBlur(6 + 10 * prof))
        a = ImageChops.offset(a, dx, dy).point(lambda v: int(v * 0.42))
        s = Image.new('RGBA', m.size, (30, 14, 22, 0)); s.putalpha(a)
        s.alpha_composite(im); im = s
    return im, -P, -P

def pega(base, pieza, x, y):
    im, ox, oy = pieza
    _pega(base, im, x + ox, y + oy)
def _pega(base, im, x, y):
    x, y = int(round(x)), int(round(y))
    bw, bh = base.size; iw, ih = im.size
    if x >= bw or y >= bh or x + iw <= 0 or y + ih <= 0: return
    cx0, cy0 = max(0, -x), max(0, -y); cx1, cy1 = min(iw, bw - x), min(ih, bh - y)
    base.alpha_composite(im.crop((cx0, cy0, cx1, cy1)), (x + cx0, y + cy0))

def degradado(w, h, c1, c2, c3=None):
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    a, b = np.array(c1, np.float32), np.array(c2, np.float32)
    if c3 is None: g = a + (b - a) * yy
    else:
        c = np.array(c3, np.float32); g = np.where(yy < .5, a + (b - a) * yy * 2, b + (c - b) * (yy - .5) * 2)
    g = np.broadcast_to(g, (h, w, 3)) * textura(w, h, 7)[..., None]
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')

# ---------- formas ----------
def cerro(w, h, picos, seed, base_y=None):
    """Silueta de colinas: lista de (x_rel, alto_rel)."""
    def f(d, P):
        pts = [(P, P + h)]
        xs = np.linspace(0, 1, 120)
        ys = np.zeros_like(xs)
        for (px, ph, an) in picos: ys = np.maximum(ys, ph * np.exp(-((xs - px) / an) ** 2))
        r = np.random.default_rng(seed); ys = ys + (r.random(len(xs)) - .5) * .012
        for x, y in zip(xs, ys): pts.append((P + x * w, P + h - y * h))
        pts.append((P + w, P + h)); d.polygon(pts, fill=255)
    return f

def arco_boca(cx, cy, rw, rh):
    pts = []
    for i in range(41):
        a = math.pi * i / 40
        pts.append((cx - rw * math.cos(a) * (1 + .04 * math.sin(i * 1.7)), cy - rh * math.sin(a) * (1 + .03 * math.cos(i * 2.3))))
    pts += [(cx + rw, cy + 10), (cx - rw, cy + 10)]
    return pts

# ---------- piezas (precalculadas) ----------
print('preparando piezas...', flush=True)
# Escena mercado
CIELO_MERC = degradado(W, H, (232, 196, 150), (214, 168, 120))
def toldo(d, P):
    for i in range(9):
        x0 = P + i * 135 - 20
        d.polygon([(x0, P), (x0 + 135, P), (x0 + 135, P + 210), (x0, P + 210)], fill=255)
        d.pieslice([x0, P + 150, x0 + 135, P + 270], 0, 180, fill=255)
TOLDO_A = capa(1200, 280, toldo, CREMA, 11, 1.2)
def toldo_r(d, P):
    for i in range(0, 9, 2):
        x0 = P + i * 135 - 20
        d.polygon([(x0, P), (x0 + 135, P), (x0 + 135, P + 210), (x0, P + 210)], fill=255)
        d.pieslice([x0, P + 150, x0 + 135, P + 270], 0, 180, fill=255)
TOLDO_B = capa(1200, 280, toldo_r, TERRA, 12, 0.3, sombra=False)
def tarros(d, P):
    for i, (x, w_, h_) in enumerate([(40, 150, 260), (230, 120, 200), (390, 170, 300), (640, 130, 230), (820, 160, 280)]):
        d.rounded_rectangle([P + x, P + 320 - h_, P + x + w_, P + 320], 40, fill=255)
        d.rectangle([P + x + w_ * .3, P + 320 - h_ - 40, P + x + w_ * .7, P + 320 - h_ + 10], fill=255)
TARROS = capa(1000, 330, tarros, PIEDRA_O, 13, .8, grad=(1.08, .85))
def mostrador(d, P): d.rectangle([P, P, P + 1300, P + 900], fill=255)
MOSTR = capa(1300, 900, mostrador, MADERA, 14, 1.4, grad=(1.15, .7))
def vetas(d, P):
    r = np.random.default_rng(5)
    for i in range(14):
        y = P + 30 + i * 60 + r.integers(-10, 10)
        pts = [(P + x, y + 8 * math.sin(x / 140 + i)) for x in range(0, 1300, 20)]
        d.line(pts, fill=255, width=5)
VETAS = capa(1300, 900, vetas, (98, 56, 34), 15, .1, borde=False, sombra=False)
# pan y fruta en el mostrador (formas)
def panes(d, P):
    d.ellipse([P, P + 40, P + 260, P + 170], fill=255); d.ellipse([P + 700, P + 20, P + 940, P + 160], fill=255)
PANES = capa(960, 180, panes, OCRE, 16, 1.0, grad=(1.15, .8))
def cortes(d, P):
    for x in (60, 120, 180, 760, 820, 880): d.line([(P + x, P + 70), (P + x + 30, P + 130)], fill=255, width=9)
CORTES = capa(960, 180, cortes, (150, 92, 40), 17, .1, borde=False, sombra=False)

# Moneda (cara y canto)
def hacer_moneda(R=230):
    S = 2 * R + 80
    base = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); c = S / 2
    rr = np.hypot(xx - c, yy - c)
    ang = np.arctan2(yy - c, xx - c)
    # metal: gradiente diagonal + anillo
    lum = 0.82 + 0.25 * np.cos(ang - 2.3) * np.clip(rr / R, 0, 1) + (textura(S, S, 21) - 1) * 1.6
    col = np.array(PLATA, np.float32)[None, None] * lum[..., None]
    col[..., 2] += 6
    ring = (rr > R * .84) & (rr < R * .9)
    col[ring] *= .78
    a = np.clip(R - rr + .5, 0, 1)
    im = Image.fromarray(np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    # estrella de 8 puntas grabada + puntitos del borde + desgaste
    pts = []
    for i in range(16):
        r_ = R * (.55 if i % 2 == 0 else .38); t = math.pi * i / 8 - math.pi / 2
        pts.append((c + r_ * math.cos(t), c + r_ * math.sin(t)))
    d.polygon(pts, outline=(120, 124, 134, 255), width=8)
    d.polygon([(x + 3, y + 3) for x, y in pts], outline=(240, 242, 246, 200), width=3)
    d.ellipse([c - R * .16, c - R * .16, c + R * .16, c + R * .16], outline=(120, 124, 134, 255), width=7)
    for i in range(36):
        t = 2 * math.pi * i / 36; x, y = c + R * .95 * math.cos(t), c + R * .95 * math.sin(t)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(150, 154, 162, 255))
    r = np.random.default_rng(8)
    for i in range(40):
        t = r.random() * 6.28; q = r.random() * R * .8; x, y = c + q * math.cos(t), c + q * math.sin(t)
        d.line([(x, y), (x + r.normal(0, 14), y + r.normal(0, 14))], fill=(150, 150, 156, 120), width=2)
    # mancha de óxido antiguo
    ox = Image.fromarray((np.clip((fbm(S, S, 4, 3, 44) - .62) * 3, 0, 1) * 110 * a).astype(np.uint8))
    oxi = Image.new('RGBA', (S, S), (96, 110, 84, 0)); oxi.putalpha(ox); im.alpha_composite(oxi)
    return im
MONEDA = hacer_moneda()
MON_S = MONEDA.size[0]

# Paisaje de la cueva (escenas 2-4, 6)
CIELO_ALBA = degradado(W, H, (246, 206, 160), (238, 150, 112), (196, 110, 100))
CIELO_DIA = degradado(W, H, (176, 206, 204), (226, 214, 180), (230, 186, 140))
CIELO_NOCHE = degradado(W, H, (54, 40, 72), (92, 56, 82), (130, 74, 84))
MONT_LEJOS = capa(1500, 700, cerro(1500, 700, [(.15, .55, .18), (.45, .8, .2), (.8, .6, .2)], 1), (206, 150, 140), 31, .3, grad=(1.04, .96))
ALDEA = capa(1500, 260, lambda d, P: [d.rectangle([P + x, P + 260 - h_, P + x + 46, P + 260], fill=255) for x, h_ in [(1000, 60), (1060, 80), (1120, 50), (1180, 70)]] and None, (214, 170, 150), 32, .2)
MONT_MED = capa(1500, 760, cerro(1500, 760, [(.05, .5, .2), (.35, .45, .22), (.65, .5, .25), (1.0, .55, .2)], 2), SALVIA, 33, .7, grad=(1.08, .86))
def acantilado(d, P):
    pts = [(P, P + 1500), (P, P + 380)]
    for i in range(30):
        x = i / 29; y = 380 - 300 * math.sin(math.pi * min(1, x * 1.25)) ** .7 + 18 * math.sin(i * 2.1)
        pts.append((P + x * 1300, P + y))
    pts += [(P + 1300, P + 1500)]; d.polygon(pts, fill=255)
ACANT = capa(1300, 1500, acantilado, PIEDRA, 34, 1.0, grad=(1.1, .8))
BOCA_XY = (560, 520)   # centro inferior de la boca, coordenadas de la pieza ACANT
BOCA = capa(1300, 1500, lambda d, P: d.polygon([(x + P, y + P) for x, y in arco_boca(BOCA_XY[0], BOCA_XY[1] + 360, 225, 360)], fill=255), CIRUELA_O, 35, .2, borde=False, sombra=False)
BORDE_BOCA = capa(1300, 1500, lambda d, P: d.polygon([(x + P, y + P) for x, y in arco_boca(BOCA_XY[0], BOCA_XY[1] + 380, 270, 410)], fill=255), PIEDRA_O, 135, .8, grad=(1.1, .85))
def lianas(d, P):
    r = np.random.default_rng(12); cx, top = BOCA_XY[0], BOCA_XY[1] - 40
    for i in range(7):
        x = cx - 230 + i * 75 + r.integers(-15, 15); L_ = r.integers(90, 230)
        d.line([(P + x, P + top + 20 * math.sin(i)), (P + x + 6, P + top + L_)], fill=255, width=6)
        for j in range(0, L_, 34): d.ellipse([P + x - 14 + (j % 68 > 30) * 16, P + top + j, P + x + 6 + (j % 68 > 30) * 16, P + top + j + 20], fill=255)
LIANAS = capa(1300, 1500, lianas, SALVIA_O, 136, .6)
def estratos(d, P):
    """Grietas cortas e irregulares en la roca."""
    r = np.random.default_rng(9)
    for i in range(16):
        x, y = P + 80 + r.random() * 1100, P + 420 + r.random() * 1000
        if abs(x - P - BOCA_XY[0]) < 330 and y - P < BOCA_XY[1] + 420: continue
        pts = [(x, y)]
        for j in range(4): x += r.normal(40, 18); y += r.normal(0, 16); pts.append((x, y))
        d.line(pts, fill=255, width=5)
ESTR = capa(1300, 1500, estratos, PIEDRA_O, 36, .1, borde=False, sombra=False)
def hierba(d, P, n=26, w=1400, h=260, seed=4):
    r = np.random.default_rng(seed); d.rectangle([P, P + h - 70, P + w, P + h], fill=255)
    for i in range(n):
        x = P + i * w / n + r.integers(-10, 10); hh = r.integers(90, 190)
        d.polygon([(x - 28, P + h - 60), (x + r.integers(-30, 30), P + h - 60 - hh), (x + 28, P + h - 60)], fill=255)
HIERBA = capa(1400, 260, hierba, SALVIA_O, 37, 1.6, grad=(1.15, .8))
def arbol(d, P):
    d.polygon([(P + 150, P + 640), (P + 170, P + 300), (P + 190, P + 640)], fill=255)
    d.ellipse([P + 20, P + 60, P + 320, P + 380], fill=255); d.ellipse([P + 60, P, P + 280, P + 220], fill=255)
TRONCO = capa(340, 650, lambda d, P: d.polygon([(P + 148, P + 650), (P + 166, P + 280), (P + 192, P + 650)], fill=255), MADERA, 38, 1.2)
COPA = {k: capa(340, 400, lambda d, P: (d.ellipse([P + 20, P + 60, P + 320, P + 380], fill=255), d.ellipse([P + 60, P, P + 280, P + 220], fill=255)), c, 39 + i, 1.2, grad=(1.12, .85))
        for i, (k, c) in enumerate([('verde', (104, 146, 92)), ('otono', (214, 120, 52)), ('nieve', (236, 236, 240))])}
def sol_f(d, P):
    c = P + 170; d.ellipse([c - 110, c - 110, c + 110, c + 110], fill=255)
    for i in range(12):
        t = 2 * math.pi * i / 12
        d.polygon([(c + 128 * math.cos(t - .12), c + 128 * math.sin(t - .12)), (c + 168 * math.cos(t), c + 168 * math.sin(t)), (c + 128 * math.cos(t + .12), c + 128 * math.sin(t + .12))], fill=255)
SOL = capa(340, 340, sol_f, (250, 214, 120), 41, .5, grad=(1.08, .92))
def luna_f(d, P):
    d.ellipse([P, P, P + 150, P + 150], fill=255)
LUNA = capa(150, 150, luna_f, (240, 232, 214), 42, .4)
# interior de la cueva (escena 5): marco de roca oscuro con la boca recortada
def interior(d, P):
    d.rectangle([P, P, P + 1300, P + 2200], fill=255)
    d.polygon([(x + P, y + P) for x, y in arco_boca(650, 1250, 400, 760)], fill=0)
INTER = capa(1300, 2200, interior, CIRUELA, 51, 1.4, grad=(.9, 1.1))
def interior2(d, P):
    d.rectangle([P, P, P + 1400, P + 2300], fill=255)
    d.polygon([(x + P, y + P) for x, y in arco_boca(700, 1360, 470, 860)], fill=0)
INTER2 = capa(1400, 2300, interior2, CIRUELA_O, 52, 2.0)
def suelo_c(d, P): d.polygon([(P, P + 400), (P + 300, P + 60), (P + 1000, P + 40), (P + 1300, P + 400)], fill=255)
SUELO_C = capa(1300, 400, suelo_c, (120, 72, 80), 53, 1.0, grad=(1.2, .8))
# bocadillos de papel
def bocadillo(w, h, cola_izq, color, seed):
    def f(d, P):
        d.rounded_rectangle([P, P, P + w, P + h], 60, fill=255)
        if cola_izq: d.polygon([(P + 70, P + h - 10), (P + 30, P + h + 90), (P + 190, P + h - 10)], fill=255)
        else: d.polygon([(P + w - 70, P + h - 10), (P + w - 30, P + h + 90), (P + w - 190, P + h - 10)], fill=255)
    return capa(w, h + 100, f, color, seed, 1.3, grad=(1.05, .92))
BOC1 = bocadillo(760, 260, True, CREMA, 61)
BOC2 = bocadillo(760, 260, False, OCRE, 62)
# ciudad cambiada (escena 6)
def ciudad(d, P, seed=70, w=2600, h=900, n=34):
    r = np.random.default_rng(seed)
    for i in range(n):
        x = P + i * w / n + r.integers(-20, 20); bw = r.integers(70, 150); bh = r.integers(220, 760)
        d.rectangle([x, P + h - bh, x + bw, P + h], fill=255)
        k = r.integers(0, 3)
        if k == 0: d.pieslice([x - 10, P + h - bh - bw * .6, x + bw + 10, P + h - bh + bw * .6], 180, 360, fill=255)
        elif k == 1: d.polygon([(x, P + h - bh), (x + bw / 2, P + h - bh - 120), (x + bw, P + h - bh)], fill=255)
        else: d.rectangle([x + bw * .4, P + h - bh - 140, x + bw * .6, P + h - bh], fill=255)
CIUDAD_L = capa(2600, 900, lambda d, P: ciudad(d, P, 71, 2600, 900, 30), (176, 120, 120), 71, .4, grad=(1.05, .9))
CIUDAD_C = capa(2600, 900, lambda d, P: ciudad(d, P, 72, 2600, 900, 22), TERRA, 72, .9, grad=(1.1, .82))
def ventanas(d, P, seed=73):
    r = np.random.default_rng(seed)
    for i in range(160):
        x = P + r.integers(0, 2600); y = P + r.integers(380, 880)
        d.rectangle([x, y, x + 16, y + 26], fill=255)
VENT = capa(2600, 900, ventanas, (255, 216, 130), 74, .05, borde=False, sombra=False)
def camino(d, P):
    pts = [(P, P + 500)]
    for i in range(60):
        x = i / 59; pts.append((P + x * 3400, P + 120 + 360 * x + 40 * math.sin(x * 9)))
    pts += [(P + 3400, P + 900), (P, P + 900)]; d.polygon(pts, fill=255)
CAMINO = capa(3400, 900, camino, KRAFT, 75, 1.3, grad=(1.1, .8))
def camino_y(x):   # altura del borde superior del camino (coordenadas de la pieza)
    k = x / 3400; return 120 + 360 * k + 40 * math.sin(k * 9)
HIERBA_L = capa(3400, 260, lambda d, P: hierba(d, P, 60, 3400, 260, 8), SALVIA_O, 76, 1.8, grad=(1.15, .8))
# hojas y nieve
def hoja_f(c, s):
    return capa(40, 24, lambda d, P: d.ellipse([P, P, P + 40, P + 24], fill=255), c, s, .6)
HOJAS = [hoja_f((214, 120, 52), 80), hoja_f((226, 160, 60), 81), hoja_f((180, 82, 46), 82)]
COPO = capa(18, 18, lambda d, P: d.ellipse([P, P, P + 18, P + 18], fill=255), (248, 248, 250), 83, .3)
# cifras 309 de cartulina
def cifra(ch, color, seed):
    f = fnt(F_TIT, 560); bb = f.getbbox(ch); w, h = bb[2] - bb[0], bb[3] - bb[1]
    return capa(w + 20, h + 20, lambda d, P: d.text((P + 10 - bb[0], P + 10 - bb[1]), ch, font=f, fill=255), color, seed, 1.5, grad=(1.1, .82))
CIF = [cifra('3', TERRA, 91), cifra('0', OCRE, 92), cifra('9', CREMA, 93)]
# tarjeta final
def marco_final(d, P):
    d.rounded_rectangle([P, P, P + 940, P + 1260], 40, fill=255)
    for i in range(5):   # arcos recortados arriba
        x = P + 90 + i * 170; d.pieslice([x, P + 60, x + 120, P + 220], 180, 360, fill=0); d.rectangle([x, P + 140, x + 120, P + 230], fill=0)
FINAL_M = capa(940, 1260, marco_final, CREMA, 95, 1.6, grad=(1.04, .94))
FINAL_B = capa(1000, 1320, lambda d, P: d.rounded_rectangle([P, P, P + 1000, P + 1320], 50, fill=255), TERRA, 96, 1.0)
GRANO = [rng.normal(0, 3.6, (H, W, 1)).astype(np.float32) for _ in range(6)]
YV, XV = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.30 * (((XV - W / 2) / (W * .8)) ** 2 + ((YV - H * .47) / (H * .75)) ** 2))[..., None]
print('piezas listas', flush=True)

# ---------- texto ----------
def texto_papel(img, txt, f, size, cx, cy, color=CIRUELA_O, alfa=1.0, sombra=True, ancho=None, esc=1.0):
    ft = fnt(f, int(size * esc))
    lines = txt.split('\n'); lh = int(size * esc * 1.12)
    capa_t = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa_t)
    y0 = cy - lh * len(lines) / 2
    for i, ln in enumerate(lines):
        w_ = d.textlength(ln, font=ft); x = cx - w_ / 2; y = y0 + i * lh
        if sombra: d.text((x + 4, y + 6), ln, font=ft, fill=(30, 10, 20, int(110 * alfa)))
        d.text((x, y), ln, font=ft, fill=color + (int(255 * alfa),))
    img.alpha_composite(capa_t)

def cartela(img, txt, cx, cy, t0, t, fondo=CREMA, tinta=CIRUELA_O, size=74, f=None):
    """Tira de papel con texto que entra con un pequeño rebote."""
    if t < t0: return
    k = back(ramp(t, t0, t0 + .35)); f = f or F_TIT
    ft = fnt(f, size); lines = txt.split('\n')
    tw = max(ImageDraw.Draw(img).textlength(l, font=ft) for l in lines); lh = int(size * 1.15)
    w_, h_ = int(tw + 80), int(lh * len(lines) + 50)
    tira = Image.new('RGBA', (w_ + 60, h_ + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(tira)
    d.rounded_rectangle([34, 40, 34 + w_, 40 + h_], 14, fill=(30, 10, 20, 90))
    tira = tira.filter(ImageFilter.GaussianBlur(7)); d = ImageDraw.Draw(tira)
    d.rounded_rectangle([24, 26, 24 + w_, 26 + h_], 14, fill=fondo + (255,))
    for i, l in enumerate(lines):
        lw = d.textlength(l, font=ft); d.text((24 + (w_ - lw) / 2, 26 + 22 + i * lh), l, font=ft, fill=tinta + (255,))
    ang = (1 - k) * 8 - 1.2
    tira = tira.rotate(ang, Image.BICUBIC, expand=True)
    s = max(.05, k); tira = tira.resize((max(1, int(tira.width * s)), max(1, int(tira.height * s))), Image.BICUBIC)
    _pega(img, tira, cx - tira.width / 2, cy - tira.height / 2 + (1 - k) * 60)

# ---------- escenas ----------
def moneda_giro(img, cx, cy, escala, giro, inclin=0.0, sombra_y=None):
    """giro: ángulo de rotación sobre eje vertical (0 = de cara)."""
    sx = abs(math.cos(giro)); w_ = max(6, int(MON_S * escala * sx)); h_ = int(MON_S * escala)
    m = MONEDA.resize((w_, h_), Image.BICUBIC)
    if math.cos(giro) < 0: m = m.transpose(Image.FLIP_LEFT_RIGHT)
    # canto: banda gris cuando está de lado
    canto = int(26 * escala * abs(math.sin(giro)))
    if canto > 1:
        e = Image.new('RGBA', (w_ + canto, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(e)
        d.ellipse([canto, 0, canto + w_, h_ - 1], fill=(128, 130, 138, 255)); d.rectangle([canto // 2, int(h_ * .02), canto + w_ // 2, int(h_ * .98)], fill=(0, 0, 0, 0))
        d.ellipse([0, 0, w_, h_ - 1], fill=(150, 152, 160, 255)); e.alpha_composite(m, (0, 0)) if False else None
        e.alpha_composite(m, (canto, 0)) if math.sin(giro) > 0 else e.alpha_composite(m, (0, 0))
        m = e
    if inclin: m = m.rotate(inclin, Image.BICUBIC, expand=True)
    if sombra_y is not None:
        sh = Image.new('RGBA', (int(MON_S * escala * 1.2), int(70 * escala)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0, 0, sh.width - 1, sh.height - 1], fill=(30, 10, 20, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(14 * escala))
        _pega(img, sh, cx - sh.width / 2, sombra_y - sh.height / 2)
    _pega(img, m, cx - m.width / 2, cy - m.height / 2)

def escena_mercado(t, tl0, final=False):
    """Mostrador del mercado. tl0 = tiempo local."""
    img = CIELO_MERC.copy()
    cam = tl0 * 10
    _pega(img, TARROS[0], 40 - cam * .3 + TARROS[1], 640 + TARROS[2])
    pega(img, TOLDO_B, -60 + 8 * math.sin(t * 1.3), -80)
    pega(img, TOLDO_A, -60 + 8 * math.sin(t * 1.3 + .3), -60)
    pega(img, MOSTR, -110, 960)
    pega(img, VETAS, -110, 960)
    pega(img, PANES, 70 - cam * .6, 900); pega(img, CORTES, 70 - cam * .6, 900)
    return img

def paisaje(t, cam_x, cam_y, zoom, cielo, sol=None, copa='verde', hojas=0, nieve=0, aldea=1.0, luz_sol=None):
    """Cerros + acantilado con la cueva. Devuelve imagen 1080x1920 (con zoom de cámara)."""
    Z = zoom; BW, BH = int(W * 1.0), int(H * 1.0)
    img = cielo.copy()
    if sol is not None:
        sx, sy, cuerpo = sol
        pieza = SOL if cuerpo == 'sol' else LUNA
        pega(img, pieza, sx - pieza[0].width / 2 - pieza[1], sy - pieza[0].height / 2 - pieza[2])
    pega(img, MONT_LEJOS, -200 - cam_x * .15, 560 - cam_y * .15)
    if aldea > 0: pega(img, ALDEA, -200 - cam_x * .15, 1000 - cam_y * .15)
    pega(img, MONT_MED, -220 - cam_x * .35, 820 - cam_y * .35)
    ax, ay = -40 - cam_x * .7, 780 - cam_y * .7
    pega(img, ACANT, ax, ay); pega(img, ESTR, ax, ay); pega(img, BORDE_BOCA, ax, ay); pega(img, BOCA, ax, ay); pega(img, LIANAS, ax, ay)
    # árbol junto a la cueva
    tx, ty = ax + 840, ay + 300
    pega(img, TRONCO, tx, ty); pega(img, COPA[copa], tx, ty - 60)
    if luz_sol is not None:   # luz cálida que rodea la boca sin entrar
        lx = luz_sol
        a = np.exp(-((XV - lx) / 360) ** 2) * np.clip((YV - 600) / 600, 0, 1)
        bx, by = ax + BOCA_XY[0], ay + BOCA_XY[1] + 200
        hueco = np.exp(-(((XV - bx) / 230) ** 2 + ((YV - by) / 300) ** 2) ** 1.5)
        a = a * (1 - hueco) * .55
        arr = np.asarray(img, np.float32)
        arr[..., :3] = arr[..., :3] + a[..., None] * np.array([255, 180, 90], np.float32)
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
    for i in range(hojas):
        r = np.random.default_rng(500 + i); x0 = r.random() * W; sp = 200 + r.random() * 300; ph = r.random() * 9
        y = (ty + 100 + ((t * sp + ph * 100) % 1400)) - cam_y * .7; x = x0 + 60 * math.sin(t * 2 + ph)
        h_ = HOJAS[i % 3]; im = h_[0].rotate((t * 160 + ph * 40) % 360, expand=True); _pega(img, im, x, y)
    for i in range(nieve):
        r = np.random.default_rng(900 + i); x0 = r.random() * W; sp = 160 + r.random() * 160; ph = r.random() * 9
        y = (t * sp + ph * 300) % 2000 - 60; x = x0 + 30 * math.sin(t * 1.5 + ph)
        pega(img, COPO, x, y)
    pega(img, HIERBA, -160 - cam_x * 1.2, 1640 - cam_y * 1.2)
    if Z != 1.0:
        cw, ch = W / Z, H / Z; fx, fy = W * .5, H * .5
        img = img.resize((W, H), Image.BICUBIC, box=(fx - cw / 2, fy - ch / 2, fx + cw / 2, fy + ch / 2))
    return img

def sol_pos(k):
    """k 0..1: sale por la derecha, arco por arriba, se pone por la izquierda."""
    a = math.pi * k
    return W / 2 + 560 * math.cos(a), 1150 - 900 * math.sin(a)

# ---------- composición del fotograma ----------
def fotograma(t):
    # 1) Mercado: la moneda gira y se asienta (0 – E2)
    if t < E2 + .5:
        img = escena_mercado(t, t)
        k = ramp(t, 0, 2.3)
        giro = (1 - eo3(k)) * 15.0 + 0.0
        bote = abs(math.sin(t * 9)) * 40 * (1 - k)
        cy = 1000 - bote
        moneda_giro(img, 540, cy, 1.0 + .04 * t, giro, inclin=(1 - k) * 6 * math.sin(t * 7), sombra_y=1250)
        cartela(img, 'Una moneda', 540, 300, 0.25, t, size=92)
        cartela(img, 'de hace 309 años', 540, 450, palabra('01', 'trescientos') - .1, t, fondo=TERRA, tinta=CREMA, size=92)
        if t > E2:   # entrada de las capas del paisaje desde abajo, tapando el mercado
            k2 = eio5(ramp(t, E2, E2 + .5))
            pais = paisaje(t, 0, (1 - k2) * -1500, 1.0, CIELO_ALBA, sol=(sol_pos(.08)[0], sol_pos(.08)[1], 'sol'))
            msk = Image.new('L', (W, H), 0); ImageDraw.Draw(msk).rectangle([0, int(H * (1 - k2)), W, H], fill=255)
            img.paste(pais, (0, 0), msk)
            # sombra del borde que sube
            yb = int(H * (1 - k2)); sh = Image.new('RGBA', (W, 60), (30, 10, 20, 0))
            sh.putalpha(Image.linear_gradient('L').resize((W, 60)).transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: v // 2))
            _pega(img, sh, 0, yb - 60)
        return img
    # 2) Paisaje: la cueva, el sol que se aparta (E2 – E4)
    if t < E4:
        tl0 = t - E2
        z = 1.0 + .14 * eio(ramp(t, E2, E3))
        k = ramp(t, E3, E4 - .1)
        sp = sol_pos(.08 + .84 * eio(k)) if t >= E3 else sol_pos(.08)
        cielo = CIELO_ALBA if k < .5 else CIELO_DIA
        img = paisaje(t, tl0 * 22, -tl0 * 8, z, cielo, sol=(sp[0], sp[1], 'sol'), luz_sol=sp[0] if t >= E3 else None)
        if t >= E3:
            cielo2 = CIELO_DIA if k < .5 else CIELO_ALBA
            # cruce suave alba -> día -> atardecer
            pass
        cartela(img, 'Huyeron por su fe', 540, 290, palabra('02', 'huyeron') - .1, t, size=84) if t < E3 + .1 else None
        if t >= E3 and t < palabra('03', 'sol') - .15:
            cartela(img, 'Allah los durmió', 540, 290, INI['03'], t, size=84)
        if t >= palabra('03', 'sol') - .15:
            cartela(img, 'El sol se apartaba', 540, 290, palabra('03', 'sol') - .1, t, size=84)
            cartela(img, 'de ellos', 540, 420, palabra('03', 'apartaba') + .1, t, fondo=OCRE, tinta=CIRUELA_O, size=84)
        return img
    # 3) Time-lapse: 309 años (E4 – E5)
    if t < E5:
        tl0 = t - E4; k = ramp(t, E4, E5)
        vel = 2.2 + 6 * eio(min(1, k * 1.6))
        fase = (tl0 * vel) % 2.0
        if fase < 1: cuerpo, kk, cielo = 'sol', fase, CIELO_DIA
        else: cuerpo, kk, cielo = 'luna', fase - 1, CIELO_NOCHE
        sp = sol_pos(kk)
        estacion = int(tl0 * 2.6) % 4
        copa = ['verde', 'otono', 'nieve', 'verde'][estacion]
        img = paisaje(t, 40 + tl0 * 20, -20, 1.14 + .06 * k, cielo, sol=(sp[0], sp[1], cuerpo), copa=copa,
                      hojas=16 if estacion == 1 else 0, nieve=60 if estacion == 2 else 0, aldea=0)
        # estela del astro (desenfoque de movimiento)
        # cifras 309 que caen
        t9 = T309
        for i, cf in enumerate(CIF):
            ti = t9 + i * .16
            if t < ti: continue
            kc = back(ramp(t, ti, ti + .32), 2.2)
            ws = [c[0].width + c[1] * 2 for c in CIF]; x = 540 - (sum(ws) - 60) / 2 + sum(ws[:i]) - 30 * i; y = 520 - (1 - kc) * 900
            pega(img, cf, x, y)
        cartela(img, 'años', 540, 1180, T309 + .5, t, fondo=CREMA, size=96)
        return img
    # 4) Dentro de la cueva: despiertan (E5 – E6)
    if t < E6:
        tl0 = t - E5; k = ramp(t, E5, E6)
        img = CIELO_ALBA.copy()
        # exterior visto desde dentro
        pega(img, MONT_LEJOS, -260 + tl0 * 8, 700); pega(img, MONT_MED, -240 + tl0 * 14, 900)
        pega(img, SOL, 600 - tl0 * 10, 520 - tl0 * 30)
        # rayo de luz que entra por el suelo
        arr = np.asarray(img, np.float32)
        pega_int = None
        img2 = img
        z = 1.08 - .05 * eio(k)
        pega(img2, INTER2, -160 - tl0 * 20, -190)
        pega(img2, INTER, -110 - tl0 * 10, -140)
        a = np.clip(1 - np.abs((XV - 540 - (YV - 1500) * .35) / np.maximum(80, 260 + (YV - 900) * .5)), 0, 1) * np.clip((YV - 900) / 700, 0, 1) * (.20 + .15 * eio(ramp(t, E5, E5 + 1.2)))
        ar = np.asarray(img2, np.float32); ar[..., :3] += a[..., None] * np.array([255, 196, 120], np.float32)
        img2 = Image.fromarray(np.clip(ar, 0, 255).astype(np.uint8), 'RGBA')
        # motas de polvo en el rayo
        d = ImageDraw.Draw(img2)
        for i in range(40):
            r = np.random.default_rng(300 + i); x = 380 + r.random() * 380 + 30 * math.sin(t * .8 + i); y = 1000 + r.random() * 600 - (t * 18 * (1 + r.random())) % 300
            d.ellipse([x, y, x + 5, y + 5], fill=(255, 236, 200, 150))
        b1 = INI['05'] - .1; b2 = INI['06'] - .1
        for (bk, b0, x0, txt, col) in [(BOC1, b1, 70, '¿Cuánto tiempo\nhemos dormido?', CIRUELA_O), (BOC2, b2, 250, 'Un día... o\nparte de un día.', CIRUELA_O)]:
            if t < b0: continue
            kb = back(ramp(t, b0, b0 + .38), 1.6)
            y0 = (520 if bk is BOC1 else 900) + (1 - kb) * 140
            tmp = Image.new('RGBA', (bk[0].width, bk[0].height), (0, 0, 0, 0)); tmp.alpha_composite(bk[0])
            texto_papel(tmp, txt, F_TIT, 70, bk[0].width / 2, -bk[2] + 132, color=col, sombra=False)
            s = max(.05, kb); tmp = tmp.resize((int(tmp.width * s), int(tmp.height * s)), Image.BICUBIC)
            _pega(img2, tmp, x0 + bk[1] + (1 - s) * bk[0].width / 2, y0 + bk[2] + (1 - s) * bk[0].height / 2)
        if z != 1:
            cw, ch = W / z, H / z
            img2 = img2.resize((W, H), Image.BICUBIC, box=(W / 2 - cw / 2, H / 2 - ch / 2, W / 2 + cw / 2, H / 2 + ch / 2))
        return img2
    # 5) La moneda rueda cuesta abajo hacia la ciudad cambiada (E6 – E7)
    if t < E7:
        tl0 = t - E6; k = ramp(t, E6, E7)
        img = CIELO_DIA.copy()
        camx = 300 + 1700 * eio(k)
        pega(img, MONT_LEJOS, -200 - camx * .12, 640)
        pega(img, CIUDAD_L, 400 - camx * .3, 820)
        pega(img, CIUDAD_C, 700 - camx * .5, 980); pega(img, VENT, 700 - camx * .5, 980)
        cxp = -200 - camx * 1.0
        pega(img, CAMINO, cxp, 1180)
        # moneda rodando sobre el camino
        mx_world = 600 + camx * 1.0 + 140 * math.sin(k * 3)
        mx = mx_world + cxp
        my = 1180 + camino_y(mx_world) - 150 * .55
        moneda_giro(img, mx, my - 2, .55, .35 + .25 * math.sin(t * 6), inclin=-(mx_world / (115)) * 57.3 % 360)
        pega(img, HIERBA_L, -200 - camx * 1.4, 1660)
        cartela(img, 'Con su moneda de plata', 540, 300, palabra('07', 'moneda') - .2, t, size=80)
        cartela(img, 'todo había cambiado', 540, 440, palabra('07', 'todo') - .1, t, fondo=TERRA, tinta=CREMA, size=80)
        return img
    # 6) De vuelta al mostrador: la moneda cae plana; Allah los dio a conocer (E7 – E8)
    if t < E8:
        tl0 = t - E7
        img = escena_mercado(t, 2.6 + tl0)
        k = ramp(t, E7, E7 + .55)
        y = lerp(-300, 1000, eo3(k) if k < 1 else 1) - (abs(math.sin((t - E7 - .55) * 10)) * 30 * math.exp(-(t - E7 - .55) * 5) if k >= 1 else 0)
        moneda_giro(img, 540, y, 1.02, (1 - k) * 4 + .02 * math.sin(t * 3), sombra_y=1250)
        # brillo suave alrededor de la moneda
        g = ramp(t, E7 + .6, E7 + 1.6) * (.7 + .3 * math.sin(t * 4))
        if g > 0:
            ar = np.asarray(img, np.float32); a = np.exp(-(((XV - 540) / 520) ** 2 + ((YV - 1000) / 520) ** 2)) * g * .32
            ar[..., :3] += a[..., None] * np.array([255, 226, 160], np.float32); img = Image.fromarray(np.clip(ar, 0, 255).astype(np.uint8), 'RGBA')
        cartela(img, 'Allah hizo que\nlos encontraran', 540, 330, palabra('08', 'hizo') - .1, t, size=80)
        cartela(img, 'Su promesa es verdad', 540, 530, palabra('08', 'promesa') - .1, t, fondo=OCRE, tinta=CIRUELA_O, size=80)
        cartela(img, 'Corán 18:21', 540, 1530, palabra('08', 'promesa'), t, fondo=CIRUELA_O, tinta=CREMA, size=58, f=F_SM)
        return img
    # 7) Tarjeta final con la pregunta (E8 – DUR)
    tl0 = t - E8
    img = escena_mercado(t, 4 + tl0)
    moneda_giro(img, 540, 1000, 1.02, 0.02 * math.sin(t * 3), sombra_y=1250)
    k = eio5(ramp(t, E8, E8 + .55))
    oy = (1 - k) * 1700
    pega(img, FINAL_B, 40, 200 + oy); pega(img, FINAL_M, 70, 230 + oy)
    tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for (txt_, f_, sz, cy_, col_, t_) in [('Si despertaras', F_IT, 86, 560, TERRA, INI['09'] - .1),
                                          ('309 años\ndespués...', F_TIT, 150, 790, CIRUELA_O, palabra('09', 'trescientos') - .1),
                                          ('¿qué preguntarías\nprimero?', F_TIT, 100, 1110, CIRUELA_O, palabra('09', 'qué') - .1),
                                          ('Fuente: Corán 18:17-25 (sura Al-Kahf)', F_SM, 42, 1290, (120, 70, 60), palabra('09', 'qué') + .4)]:
        if t < t_: continue
        kq = ramp(t, t_, t_ + .3); e_ = back(kq, 1.4)
        texto_papel(tmp, txt_, f_, sz, 540, cy_ + (1 - kq) * 40, color=col_, alfa=min(1, kq * 1.5), sombra=False, esc=.85 + .15 * e_)
    _pega(img, tmp, 0, oy)
    # moneda pequeña sobre la tarjeta
    if t > E8 + .5:
        kk = back(ramp(t, E8 + .5, E8 + .85))
        moneda_giro(img, 540, 1445 + oy * .5, .24 * kk + .01, (t - E8) * 2.2)
    cartela(img, 'Respóndelo en comentarios', 540, 1548, INI['09'] + DURV['09'] - .3, t, fondo=TERRA, tinta=CREMA, size=52, f=F_SM)
    z = 1 + .035 * eio(ramp(t, E8 + .5, DUR))
    cw, ch = W / z, H / z
    return img.resize((W, H), Image.BICUBIC, box=(W / 2 - cw / 2, 1560 - ch * (1560 / H), W / 2 + cw / 2, 1560 + ch * (1 - 1560 / H)))

# Cortes de escena (s), a partir de la voz
E2 = INI['02'] - .45
E3 = INI['03'] - .2
E4 = INI['03'] + DURV['03'] * .55
E5 = INI['05'] - .22
E6 = INI['07'] - .3
E7 = INI['08'] - .35
E8 = INI['09'] - .3

def final(img, i):
    arr = np.asarray(img.convert('RGB'), np.float32)
    arr = arr * VIG + GRANO[i % 6]
    return np.clip(arr, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    if sys.argv[1] == 'prueba':
        os.makedirs('/home/claude/w3/prueba', exist_ok=True)
        for s in sys.argv[2:]:
            t = float(s); Image.fromarray(final(fotograma(t), int(t * FPS))).save(f'/home/claude/w3/prueba/t{t:05.2f}.png'); print('ok', t, flush=True)
    else:
        a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(a, b):
            p.stdin.write(final(fotograma(i / FPS), i).tobytes())
            if i % 60 == 0: print(i, flush=True)
        p.stdin.close(); p.wait()
