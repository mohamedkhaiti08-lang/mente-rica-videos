# Halal día 2 (31/12/2026) · "Cuenta atrás: 3 cosas que borran pecados"
# Técnica: tinta china sobre papel de algodón, cartas de cartulina de color con sombra, flor de acuarela.
# Uso: python3 tinta.py <desde_fotograma> <hasta_fotograma> <salida.mp4>   (o "prueba t1 t2 ..." para PNG)
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *

W, H = 1080, 1920
HW, HH = W // 2, H // 2
rng = np.random.default_rng(31)
F_ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
F_BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
F_XB = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
fnt = lambda f, s: ImageFont.truetype(f, s)

PAPEL = np.array([243, 237, 226], np.float32)
TINTA = (20, 22, 36)
COBALTO = (31, 79, 255); TOMATE = (255, 74, 46); GIRASOL = (255, 196, 48)

# ---------- utilidades de tiempo ----------
cl = lambda x: max(0.0, min(1.0, x))
def ramp(t, a, b): return cl((t - a) / (b - a))
def eo3(x): return 1 - (1 - x) ** 3
def eio(x): return x * x * (3 - 2 * x)
def back(x, s=1.9): x = x - 1; return 1 + x * x * ((s + 1) * x + s)
def ss(e0, e1, x):
    k = np.clip((x - e0) / (e1 - e0), 0, 1); return k * k * (3 - 2 * k)

# ---------- ruido ----------
def fbm(h, w, oct=5, base=4, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(oct):
        n = base * 2 ** o
        g = r.random((n + 1, int(n * w / h) + 2)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32) / 255; tot += amp; amp *= 0.55
    out /= tot; return (out - out.min()) / (out.max() - out.min())

N2 = fbm(HH, HW, 6, 6, 1)          # borde de la tinta
N3 = fbm(HH, HW, 6, 9, 2)          # borde de los agujeros de agua
N4 = fbm(HH, HW, 5, 3, 3)          # lavado interior
YY, XX = np.mgrid[0:HH, 0:HW].astype(np.float32)
XX = XX * 2 + 1; YY = YY * 2 + 1     # coordenadas en píxeles del cuadro final

# ---------- papel ----------
def hacer_papel():
    f1 = fbm(H, W, 7, 10, 11); f2 = fbm(H, W, 4, 3, 12)
    fib = np.asarray(Image.fromarray((rng.random((H // 3, W // 3)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255
    lum = 1 + (f1 - 0.5) * 0.07 + (f2 - 0.5) * 0.06 + (fib - 0.5) * 0.05
    yv, xv = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.20 * (((xv - W / 2) / (W * 0.75)) ** 2 + ((yv - H * 0.48) / (H * 0.7)) ** 2)
    img = PAPEL[None, None, :] * (lum * vig)[..., None]
    img[..., 2] *= 0.985
    return np.clip(img, 0, 255)
PAP = hacer_papel()
GRANO = [(rng.normal(0, 4.2, (H, W)).astype(np.float32)) for _ in range(5)]

# ---------- mancha ----------
def angmod(th, ph):
    return 0.10 * np.sin(3 * th + ph[0]) + 0.07 * np.sin(5 * th + ph[1]) + 0.05 * np.sin(8 * th + ph[2]) + 0.03 * np.sin(13 * th + ph[3])

C1 = np.array([540., 1000.]); C2 = np.array([540., 1020.])
PH1 = rng.random(4) * 6.28; PH2 = rng.random(4) * 6.28
def satelites(n, R, seed):
    r = np.random.default_rng(seed); out = []
    for i in range(n):
        a = r.uniform(0, 2 * math.pi)
        if math.sin(a) > 0.55: a = -a        # nada de salpicaduras sobre los subtítulos
        df = r.uniform(1.08, 1.65)
        if math.sin(a) < -0.4: df = min(df, 1.2)   # ni sobre el título
        out.append((a, df, r.uniform(7, 34) * R / 330, r.uniform(0, .12)))
    return out
SAT1 = satelites(16, 330, 5); SAT2 = satelites(8, 170, 6)
HOYOS = [(np.array([430., 870.]), 108), (np.array([660., 880.]), 112), (np.array([545., 1010.]), 100), (np.array([405., 1120.]), 108), (np.array([690., 1135.]), 112)]
PDOL = [np.array([470., 960.]), np.array([640., 1070.])]
PK = np.array([560., 995.])

def campo_mancha(t, ts, C, R0, ph, sat):
    """devuelve (alfa, distancia con signo al borde) de una mancha que cae en ts."""
    g = back(ramp(t, ts, ts + 0.34), 1.4)
    if g <= 0: return None, None
    R = R0 * g
    dx = XX - C[0]; dy = YY - C[1]
    dist = np.sqrt(dx * dx + dy * dy); th = np.arctan2(dy, dx)
    d = dist - R * (1 + angmod(th, ph)) + 26 * (N2 - 0.5)
    A = ss(3, -3, d)
    for a, df, sz, dl in sat:
        gs = eo3(ramp(t, ts + 0.04 + dl, ts + 0.30 + dl))
        if gs <= 0: continue
        px = C[0] + math.cos(a) * R0 * df * (0.6 + 0.4 * gs); py = C[1] + math.sin(a) * R0 * df * (0.6 + 0.4 * gs)
        ds = np.sqrt((XX - px) ** 2 + (YY - py) ** 2) - sz * gs + 6 * (N2 - 0.5)
        A = np.maximum(A, ss(2.5, -2.5, ds)); d = np.minimum(d, ds)
    return A, d

def capa_tinta(t):
    """RGBA (media resolución) con tinta, agua, espuma, pincel y flor."""
    col = np.zeros((HH, HW, 3), np.float32); al = np.zeros((HH, HW), np.float32)
    def sobre(c, a):
        nonlocal col, al
        a = np.clip(a, 0, 1)[..., None]
        col = col * (1 - a) + np.asarray(c, np.float32) * a
        al[:] = al + (1 - al) * a[..., 0]
    # --- mancha 1 ---
    if t < ONDA[1] + 0.1:
        A, d = campo_mancha(t, SPLAT1, C1, 330, PH1, SAT1)
        if A is not None:
            rim = np.exp(-((d + 8) / 8) ** 2)
            agua = np.zeros_like(A); anillo = np.zeros_like(A)
            for i, (P, Rh) in enumerate(HOYOS):
                ti = GOTAS[i]
                if t < ti: continue
                rh = Rh * eo3(ramp(t, ti, ti + 0.65))
                thh = np.arctan2(YY - P[1], XX - P[0])
                dh = np.sqrt((XX - P[0]) ** 2 + (YY - P[1]) ** 2) - rh * (1 + 0.11 * np.sin(5 * thh + i * 1.7) + 0.06 * np.sin(9 * thh + i)) + 55 * (N3 - 0.5) + 22 * (N2 - 0.5)
                A = A * ss(-5, 5, dh)
                rim = np.maximum(rim, np.exp(-((dh - 9) / 8) ** 2) * (dh > 0))
                fade = 1 - 0.6 * ramp(t, ti + 0.8, ti + 3.5)
                agua = np.maximum(agua, ss(4, -4, dh) * fade)
                anillo = np.maximum(anillo, np.exp(-((dh + 3) / 5) ** 2) * fade)
            dolor = np.zeros_like(A)
            for j, Q in enumerate(PDOL):
                tj = DOLOR[j]
                if t < tj: continue
                rq = 135 * eo3(ramp(t, tj, tj + 0.5))
                thq = np.arctan2(YY - Q[1], XX - Q[0])
                dq = np.sqrt((XX - Q[0]) ** 2 + (YY - Q[1]) ** 2) - rq * (1 + 0.2 * np.sin(7 * thq + j * 2) + 0.1 * np.sin(13 * thq)) + 70 * (N3 - 0.5)
                A = A * ss(-5, 5, dq)
                rim = np.maximum(rim, np.exp(-((dq - 9) / 8) ** 2) * (dq > 0))
                dolor = np.maximum(dolor, ss(4, -4, dq) * (1 - 0.6 * ramp(t, tj + 0.8, tj + 3)))
            if t > ONDA[0]:
                Rw = 1500 * eio(ramp(t, ONDA[0], ONDA[1])) ** 1.2
                dw = np.sqrt((XX - PK[0]) ** 2 + (YY - PK[1]) ** 2) - Rw + 30 * (N2 - 0.5)
                A = A * ss(-12, 12, dw); agua = agua * ss(-12, 12, dw); anillo = anillo * ss(-12, 12, dw); dolor = dolor * ss(-12, 12, dw)
            sobre((255, 170, 150), dolor * 0.22)
            lav = 0.82 + 0.18 * N4
            base = np.array(TINTA, np.float32)
            c = base[None, None, :] * 1.75 * (lav[..., None] * (1 - 0.62 * rim[..., None]))
            sobre((140, 186, 238), agua * 0.30 * (0.7 + 0.6 * N4))
            sobre((95, 140, 205), anillo * 0.35)
            a = A * (0.93 + 0.07 * rim)
            col = col * (1 - a[..., None]) + c * a[..., None]; al[:] = al + (1 - al) * a
    # --- onda que sale de la espina ---
    if ONDA[0] < t < ONDA[1] + 0.3:
        Rw = 1500 * eio(ramp(t, ONDA[0], ONDA[1])) ** 1.2
        r = np.sqrt((XX - PK[0]) ** 2 + (YY - PK[1]) ** 2) + 30 * (N2 - 0.5)
        fo = 1 - ramp(t, ONDA[1] - 0.4, ONDA[1] + 0.3)
        for k, (off, g, w) in enumerate([(0, .75, 9), (-55, .35, 6), (-120, .18, 5)]):
            sobre(TOMATE, np.exp(-((r - Rw - off) / w) ** 2) * g * fo * (Rw + off > 0))
        sobre((255, 214, 200), ss(10, -30, r - Rw) * 0.16 * fo)
    # --- mancha 2 (el error siguiente) ---
    if t > SPLAT2 - 0.01:
        A, d = campo_mancha(t, SPLAT2, C2, 170, PH2, SAT2)
        if A is not None:
            k = 1 - eio(ramp(t, BLOOM - 0.2, BLOOM + 0.7))
            rim = np.exp(-((d + 7) / 7) ** 2)
            c = np.array(TINTA, np.float32)[None, None, :] * 1.75 * ((0.82 + 0.18 * N4)[..., None] * (1 - 0.62 * rim[..., None]))
            a = A * k
            col = col * (1 - a[..., None]) + c * a[..., None]; al[:] = al + (1 - al) * a
    # --- pincelada dorada alrededor ---
    if t > BRUSH[0]:
        p = eio(ramp(t, BRUSH[0], BRUSH[1]))
        dx = XX - C2[0]; dy = YY - C2[1]; r = np.sqrt(dx * dx + dy * dy)
        th = (np.arctan2(dy, dx) + math.pi / 2) % (2 * math.pi)       # 0 arriba, sentido horario
        th2 = th + 2 * math.pi * (th < 0.9)                            # solapa 0,9 rad al cerrar
        prog = p * (2 * math.pi + 0.9)
        frac = np.where(th <= prog, th, np.where(th2 <= prog, th2, 99)) / (2 * math.pi + 0.9)
        wdt = 24 + 10 * np.sin(frac * 9) - 14 * frac
        dr = np.abs(r - 262 - 8 * np.sin(th * 3)) - wdt + 10 * (N2 - 0.5)
        cerdas = 0.72 + 0.28 * np.sin((r - 262) * 0.8 + N3 * 9)
        a = ss(3, -3, dr) * (frac < 2) * cerdas
        borde = np.exp(-((dr + 4) / 5) ** 2)
        c = np.array(GIRASOL, np.float32)[None, None, :] * (1 - 0.18 * borde[..., None])
        col = col * (1 - a[..., None]) + c * a[..., None]; al[:] = al + (1 - al) * a
    # --- flor de acuarela ---
    if t > BLOOM:
        dx = XX - C2[0]; dy = YY - C2[1]
        for k in range(6):
            s = back(ramp(t, BLOOM + 0.09 * k, BLOOM + 0.75 + 0.09 * k), 1.6)
            if s <= 0: continue
            ph = math.radians(k * 60 - 75) + 0.04 * math.sin(t * 1.3 + k)
            u = dx * math.cos(ph) + dy * math.sin(ph) - 108 * s
            v = -dx * math.sin(ph) + dy * math.cos(ph)
            e = np.sqrt((u / (112 * s + 1e-3)) ** 2 + (v / (72 * s + 1e-3)) ** 2) + 0.12 * (N3 - 0.5)
            a = ss(1.03, 0.95, e)
            rim = np.exp(-((e - 0.97) / 0.05) ** 2)
            tip = np.clip((u / (112 * s + 1e-3) + 1) / 2, 0, 1)[..., None]
            c0 = np.array([214, 58, 40], np.float32); c1 = np.array([255, 128, 96], np.float32)
            c = (c0 * (1 - tip) + c1 * tip) * (0.92 + 0.08 * N4[..., None]) * (1 - 0.25 * rim[..., None])
            col = col * (1 - a[..., None] * 0.96) + c * a[..., None] * 0.96; al[:] = al + (1 - al) * a * 0.96
        s = back(ramp(t, BLOOM + 0.5, BLOOM + 1.1), 2.2)
        if s > 0:
            r = np.sqrt(dx * dx + dy * dy); e = r / (64 * s + 1e-3) + 0.1 * (N2 - 0.5)
            a = ss(1.03, 0.95, e)
            pun = 0.85 + 0.15 * np.sin(dx * 0.35) * np.sin(dy * 0.35)
            c = np.array(GIRASOL, np.float32)[None, None, :] * pun[..., None] * (1 - 0.3 * np.exp(-((e - 0.97) / 0.06) ** 2))[..., None]
            col = col * (1 - a[..., None]) + c * a[..., None]; al[:] = al + (1 - al) * a
    rgba = np.dstack([col, al * 255]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA').resize((W, H), Image.BICUBIC)

def burbujas():
    h = 160; img = Image.new('L', (HW, h), 0); dr = ImageDraw.Draw(img)
    r = np.random.default_rng(9)
    for i in range(900):
        x = r.uniform(0, HW); y = r.uniform(0, h) ** 1.3 / h ** 0.3; rad = r.uniform(2, 13) * (1 - y / h * 0.6)
        dr.ellipse([x - rad, y - rad, x + rad, y + rad], fill=int(r.uniform(190, 255)), outline=120)
    a = np.asarray(img.filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255
    return a
BURB_TEX = burbujas()

# ---------- cámara ----------
def camara(t):
    z = 1.055 + 0.02 * math.sin(t * 0.35)
    for tc, amp in [(SPLAT1, .03), (PINCHO, .03)] + [(CARD[k], .045) for k in CARD] + [(SPLAT2, .02)]:
        if t > tc: z += amp * math.exp(-(t - tc) * 7) * math.sin(min(1, (t - tc) * 14) * math.pi / 2)
    z += 0.06 * eio(ramp(t, 20.0, DUR))
    ox = 14 * math.sin(0.42 * t); oy = 20 * math.sin(0.29 * t + 1)
    rot = 0.5 * math.sin(0.23 * t + 0.4)
    if CARD[1] < t < CARD[1] + 0.45:
        k = (1 - (t - CARD[1]) / 0.45) * 7
        ox += k * math.sin(t * 97); oy += k * math.sin(t * 83 + 1)
    return z, ox, oy, rot

def aplicar_cam(img, t, cx=540, cy=1000):
    z, ox, oy, rot = camara(t)
    a = math.radians(rot); ca, sa = math.cos(a) / z, math.sin(a) / z
    # punto de salida (x,y) -> entrada
    m = (ca, sa, cx - ca * (cx + ox) - sa * (cy + oy) + 0, -sa, ca, cy + sa * (cx + ox) - ca * (cy + oy))
    return img.transform((W, H), Image.AFFINE, m, Image.BICUBIC), (ox, oy)

# ---------- elementos de primer plano ----------
def sombra(img, off=(16, 24), blur=16, op=0.32):
    a = img.split()[-1].point(lambda v: int(v * op))
    s = Image.new('RGBA', (img.width + 80, img.height + 80), (0, 0, 0, 0))
    sh = Image.new('RGBA', img.size, (40, 30, 20, 255)); sh.putalpha(a)
    s.alpha_composite(sh, (40 + off[0], 40 + off[1]))
    s = s.filter(ImageFilter.GaussianBlur(blur)); s.alpha_composite(img, (40, 40)); return s

def textura_carton(w, h, color, seed):
    n = fbm(h, w, 5, 5, seed); r = np.random.default_rng(seed).normal(0, 1, (h, w))
    c = np.array(color, np.float32)[None, None, :] * (0.94 + 0.09 * n[..., None] + 0.012 * r[..., None])
    return np.clip(c, 0, 255).astype(np.uint8)

def carta(num, color, seed):
    w, h = 470, 610
    base = Image.fromarray(textura_carton(w, h, color, seed), 'RGB').convert('RGBA')
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 46, fill=255)
    base.putalpha(m)
    d = ImageDraw.Draw(base); f = fnt(F_ANTON, 520)
    bb = d.textbbox((0, 0), str(num), font=f)
    x = (w - (bb[2] - bb[0])) / 2 - bb[0]; y = (h - (bb[3] - bb[1])) / 2 - bb[1] - 10
    tc = (243, 237, 226) if num != 1 else TINTA
    d.text((x + 6, y + 8), str(num), font=f, fill=tuple(int(v * 0.72) for v in color) + (255,))
    d.text((x, y), str(num), font=f, fill=tc + (255,))
    d.rounded_rectangle([14, 14, w - 15, h - 15], 34, outline=tc + (90,), width=4)
    return sombra(base, (18, 26), 18, 0.38)
CARTAS = {3: carta(3, COBALTO, 41), 2: carta(2, TOMATE, 42), 1: carta(1, GIRASOL, 43)}

def pegar(dst, im, cx, cy, sc=1.0, rot=0.0, alpha=1.0):
    if sc <= 0.01 or alpha <= 0.01: return
    if abs(sc - 1) > 1e-3: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if abs(rot) > 0.05: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = im.split()[-1].point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    x = int(round(cx - im.width / 2)); y = int(round(cy - im.height / 2))
    if x >= W or y >= H or x + im.width <= 0 or y + im.height <= 0: return
    dst.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))

BADGE = (128, 236)
def estado_carta(n, t):
    """posición (cx,cy,escala,rot,alfa) de la carta n en el tiempo t, o None."""
    t0 = CARD[n]; nxt = {3: CARD[2], 2: CARD[1], 1: 99}[n]
    hold = {3: t0 + 1.25, 2: t0 + 1.15, 1: t0 + 2.55}[n]
    if t < t0 - 0.30: return None
    if t < t0:                                     # entra desde la derecha
        k = back(ramp(t, t0 - 0.30, t0), 1.3)
        return (1500 - 960 * k, 560 - 120 * (1 - k), 1.0, 28 - 34 * k, 1)
    if t < hold:
        k = t - t0; wob = math.exp(-k * 6) * math.sin(k * 26)
        return (540, 560 + 2 * math.sin(k * 2), 1.0 + 0.05 * wob, -6 + 3 * wob + 1.2 * math.sin(k * 1.6), 1)
    if t < hold + 0.42:                           # vuela a la esquina
        k = eio(ramp(t, hold, hold + 0.42))
        return (540 + (BADGE[0] - 540) * k, 560 + (BADGE[1] - 560) * k - 120 * math.sin(k * math.pi), 1 - 0.76 * k, -6 + 12 * k, 1)
    if t < nxt - 0.32: return (BADGE[0], BADGE[1] + 3 * math.sin(t * 2), 0.24, 6, 1)
    if t < nxt - 0.02:
        k = eio(ramp(t, nxt - 0.32, nxt - 0.02))
        return (BADGE[0] - 300 * k, BADGE[1] - 60 * k, 0.24, 6 - 30 * k, 1 - k)
    return None

def dibujar_carta(fr, n, t):
    dt = 1 / FPS
    ss_ = [estado_carta(n, t - dt * j / 4) for j in range(4)]
    if ss_[0] is None: return
    vel = 0 if any(s is None for s in ss_) else math.hypot(ss_[0][0] - ss_[3][0], ss_[0][1] - ss_[3][1])
    if vel < 6: pegar(fr, CARTAS[n], *ss_[0]); return
    acc = None
    for s in ss_:
        if s is None: continue
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pegar(L, CARTAS[n], *s)
        a = np.asarray(L, np.float32); acc = a if acc is None else acc + a
    acc /= len([s for s in ss_ if s is not None])
    fr.alpha_composite(Image.fromarray(acc.clip(0, 255).astype(np.uint8), 'RGBA'))

# ---------- textos ----------
CACHE = {}
def bloque_texto(lineas, tam, fuente, color, resaltar=(), ancho=960, inter=1.12, marcador=GIRASOL, prog=1.0):
    key = (tuple(lineas), tam, fuente, color, tuple(resaltar), round(prog, 2))
    if key in CACHE: return CACHE[key]
    f = fnt(fuente, tam); tmp = ImageDraw.Draw(Image.new('L', (1, 1)))
    hs = [tmp.textbbox((0, 0), l, font=f) for l in lineas]
    lh = int(tam * inter); h = lh * len(lineas) + 40; w = ancho + 40
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lineas):
        bb = hs[i]; x0 = (w - (bb[2] - bb[0])) / 2 - bb[0]; y0 = 20 + i * lh
        for r in resaltar:
            j = l.find(r)
            if j < 0: continue
            xa = x0 + tmp.textlength(l[:j], font=f); xb = xa + tmp.textlength(r, font=f)
            xb = xa + (xb - xa + 20) * prog
            d.rounded_rectangle([xa - 10, y0 + tam * 0.18, xb, y0 + tam * 1.08], 10, fill=marcador + (235,))
        d.text((x0, y0), l, font=f, fill=color + (255,))
    CACHE[key] = im; return im

# subtítulos: (inicio, fin, líneas, resaltado)
SUBS = [(0.0, INI['02'] - 0.02, ['Esta mancha', 'es un pecado'], ['pecado']),
        (INI['02'], palabra('02', 'y la'), ['3 cosas la borran...'], ['3 cosas']),
        (palabra('02', 'y la'), INI['03'] - 0.15, ['y la última', 'no la ves venir'], ['no la ves venir']),
        (INI['03'], INI['04'] - 0.05, ['Nº 3:', 'las 5 oraciones'], ['las 5 oraciones']),
        (INI['04'], palabra('04', '¿Qu') - 0.05, ['Como bañarte en un río', '5 veces al día'], ['5 veces al día']),
        (palabra('04', '¿Qu') - 0.05, INI['05'] - 0.12, ['¿Quedaría algo sucio?'], []),
        (INI['05'], INI['06'] - 0.05, ['Nº 2:', 'lo que te duele'], ['lo que te duele']),
        (INI['06'], palabra('06', 'hasta') - 0.05, ['El cansancio,', 'la tristeza...'], []),
        (palabra('06', 'hasta') - 0.05, INI['07'] - 0.1, ['hasta una espina que se te', 'clava borra pecados'], ['borra pecados']),
        (INI['07'], INI['08'] - 0.02, ['Y el número 1...'], []),
        (INI['08'], INI['09'] - 0.05, ['lo tienes en la mano', 'ahora mismo'], ['ahora mismo']),
        (INI['09'], palabra('09', 'Dice') - 0.05, ['Lo siguiente', 'que hagas'], ['que hagas']),
        (palabra('09', 'Dice') - 0.05, FINAL - 0.05, ['«Las buenas obras', 'borran las malas»'], ['borran las malas'])]

ETIQ = [('FAJR', 0), ('DHUHR', 1), ('ASR', 2), ('MAGRIB', 3), ('ISHA', 4)]
def pastilla(txt, color=TINTA, fondo=(243, 237, 226), tam=34):
    key = ('pill', txt, color)
    if key in CACHE: return CACHE[key]
    f = fnt(F_XB, tam); tmp = ImageDraw.Draw(Image.new('L', (1, 1))); tw = tmp.textlength(txt, font=f)
    im = Image.new('RGBA', (int(tw) + 56, tam + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], (tam + 34) // 2, fill=color + (255,))
    d.text((28, 15), txt, font=f, fill=fondo + (255,))
    im = sombra(im, (6, 9), 8, 0.25); CACHE[key] = im; return im
FUENTES = [(CARD[3] + 1.6, CARD[2] - 0.35, 'Sahih al-Bujari 528'),
           (CARD[2] + 1.5, CARD[1] - 0.35, 'Sahih al-Bujari 5641-5642'),
           (palabra('09', 'Dice') - 0.05, 99, 'Corán 11:114')]

def gota_cayendo(fr, P, ti, t, color=(70, 130, 230), dur=0.30, y0=-80, sz=1.0):
    if not (ti - dur < t < ti): return
    k = ramp(t, ti - dur, ti) ** 2
    y = y0 + (P[1] - y0) * k; x = P[0]
    d = ImageDraw.Draw(fr); L = (26 + 90 * k) * sz
    for j in range(10):
        a = int(60 * (1 - j / 10)); rr = 15 * (1 - j / 14) * sz
        d.ellipse([x - rr, y - L * j / 10 - rr, x + rr, y - L * j / 10 + rr], fill=color + (a,))
    d.ellipse([x - 17 * sz, y - 22 * sz, x + 17 * sz, y + 17 * sz], fill=color + (255,))
    d.ellipse([x - 8 * sz, y - 14 * sz, x - 1 * sz, y - 5 * sz], fill=(235, 245, 255, 230))

def salpicaduras(fr, P, ti, t, color=(90, 150, 235), n=9, seed=0):
    if not (ti < t < ti + 0.5): return
    r = np.random.default_rng(seed); k = (t - ti) / 0.5; d = ImageDraw.Draw(fr)
    for j in range(n):
        a = r.uniform(0, 2 * math.pi); v = r.uniform(120, 260); s = r.uniform(4, 10) * (1 - k)
        x = P[0] + math.cos(a) * v * eo3(k); y = P[1] + math.sin(a) * v * eo3(k) - 160 * k + 260 * k * k
        d.ellipse([x - s, y - s, x + s, y + s], fill=color + (int(255 * (1 - k)),))

def espina(fr, t):
    a0, a1, a2, a3 = PINCHO - 0.45, PINCHO, PINCHO + 0.35, PINCHO + 0.8
    if not (a0 < t < a3): return
    if t < a1: k = eo3(ramp(t, a0, a1))
    elif t < a2: k = 1 - 0.04 * math.sin((t - a1) * 40) * math.exp(-(t - a1) * 8)
    else: k = 1 - eio(ramp(t, a2, a3))
    ang = math.radians(-35); ux, uy = math.cos(ang), math.sin(ang)     # dirección del tallo (hacia arriba-derecha)
    tip = PK + np.array([ux, uy]) * (1 - k) * 900
    L = 950; base = tip + np.array([ux, uy]) * L
    nx, ny = -uy, ux
    for sh, col in [((14, 20), (40, 30, 20, 70)), ((0, 0), None)]:
        d = ImageDraw.Draw(fr)
        def P(p): return (p[0] + sh[0], p[1] + sh[1])
        c = col or (58, 104, 60, 255); c2 = col or (38, 74, 42, 255)
        p0 = tip + np.array([ux, uy]) * 70
        d.line([P(p0), P(base)], fill=c, width=22)
        d.polygon([P(tip), P(p0 + np.array([nx, ny]) * 11), P(p0 - np.array([nx, ny]) * 11)], fill=c2)
        for j, s_ in enumerate([170, 290, 410, 540, 660, 790]):
            q = tip + np.array([ux, uy]) * s_; sg = 1 if j % 2 else -1
            d.polygon([P(q + np.array([nx, ny]) * sg * 9), P(q + np.array([ux, uy]) * 42 + np.array([nx, ny]) * sg * 9),
                       P(q + np.array([ux, uy]) * -12 + np.array([nx, ny]) * sg * 46)], fill=c2)
        if col is None:
            d.line([P(p0 + np.array([nx, ny]) * -5), P(base + np.array([nx, ny]) * -5)], fill=(110, 160, 100, 255), width=4)

def final(fr, t):
    if t < FINAL: return
    k = back(ramp(t, FINAL, FINAL + 0.45), 1.5)
    if 'fin' not in CACHE:
        w, h = 940, 520
        im = Image.fromarray(textura_carton(w, h, (250, 246, 238), 77), 'RGB').convert('RGBA')
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=255); im.putalpha(m)
        d = ImageDraw.Draw(im)
        f1 = fnt(F_XB, 50); s = 'Hoy acaba el año.'; bb = d.textbbox((0, 0), s, font=f1); d.text(((w - bb[2]) / 2, 44), s, font=f1, fill=(110, 104, 96, 255))
        f2 = fnt(F_ANTON, 118)
        for i, (s, c) in enumerate([('¿QUÉ BUENA OBRA', TINTA), ('VAS A HACER', TINTA), ('ESTA NOCHE?', TOMATE)]):
            bb = d.textbbox((0, 0), s, font=f2); d.text(((w - bb[2]) / 2, 120 + i * 128), s, font=f2, fill=c + (255,))
        CACHE['fin'] = sombra(im, (16, 24), 18, 0.33)
    pegar(fr, CACHE['fin'], 540, 545 + 30 * (1 - k) + 4 * math.sin(t * 1.7), 0.70 + 0.10 * k, -2 + 1 * math.sin(t * 1.2), cl(k * 1.4))

def titulo(fr, t):
    if t > CARD[3]: return
    sal = eio(ramp(t, CARD[3] - 0.34, CARD[3] - 0.02))
    k = eo3(ramp(t, 0, 0.30))
    if 'tit' not in CACHE:
        im = Image.new('RGBA', (1000, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        f1 = fnt(F_ANTON, 250); f2 = fnt(F_ANTON, 92)
        s = '3 COSAS'; bb = d.textbbox((0, 0), s, font=f1); d.text(((1000 - bb[2]) / 2 + 6, 8), s, font=f1, fill=(170, 40, 22, 255)); d.text(((1000 - bb[2]) / 2, 0), s, font=f1, fill=TOMATE + (255,))
        s = 'QUE BORRAN TUS PECADOS'; bb = d.textbbox((0, 0), s, font=f2); d.text(((1000 - bb[2]) / 2, 330), s, font=f2, fill=TINTA + (255,))
        CACHE['tit'] = im
    pegar(fr, CACHE['tit'], 540 - 1300 * sal, 395 - 14 * k, 0.98 - 0.10 * k, -3 * (1 - k) - 12 * sal, 1)

def frame(i):
    t = i / FPS
    bg = Image.fromarray(PAP.astype(np.uint8), 'RGB').convert('RGBA')
    bg.alpha_composite(capa_tinta(t))
    # gotas de agua y salpicaduras en el papel (antes de la cámara)
    for j, (P, R) in enumerate(HOYOS):
        gota_cayendo(bg, P, GOTAS[j], t); salpicaduras(bg, P, GOTAS[j], t, seed=j)
    gota_cayendo(bg, C1, SPLAT1, t, TINTA, 0.14, 700, 2.4); salpicaduras(bg, C1, SPLAT1, t, TINTA, 12, 7)
    gota_cayendo(bg, C2, SPLAT2, t, TINTA, 0.30, -80, 1.6)
    espina(bg, t); salpicaduras(bg, C2, SPLAT2, t, TINTA, 8, 8)
    fr, (ox, oy) = aplicar_cam(bg, t)
    fr = fr.convert('RGBA')
    # etiquetas OJOS / MANOS / PIES pegadas al papel (paralaje pequeño)
    for txt, j in ETIQ:
        ti = GOTAS[j]
        if ti + 0.08 < t < CARD[2]:
            k = back(ramp(t, ti + 0.08, ti + 0.3), 2.5); fo = 1 - ramp(t, CARD[2] - 0.35, CARD[2] - 0.05)
            P = HOYOS[j][0]; im = bloque_texto([txt], 62, F_ANTON, COBALTO, ancho=300)
            pegar(fr, im, P[0] + ox * 0.6, P[1] + oy * 0.6 - 6, 1.5 - 0.5 * k, [-8, 6, -4, 5, -6][j], fo * cl(k * 2))
    for j, txt in enumerate(['CANSANCIO', 'TRISTEZA']):
        tj = DOLOR[j]
        if tj + 0.05 < t < ONDA[0] + 0.4:
            k = back(ramp(t, tj + 0.05, tj + 0.28), 2.5); fo = 1 - ramp(t, ONDA[0], ONDA[0] + 0.4)
            Q = PDOL[j]; im = bloque_texto([txt], 70, F_ANTON, TOMATE, ancho=420)
            pegar(fr, im, Q[0] + ox * 0.6, Q[1] + oy * 0.6, 1.5 - 0.5 * k, [-7, 5][j], fo * cl(k * 2))
    titulo(fr, t)
    for n in (3, 2, 1): dibujar_carta(fr, n, t)
    for a, b, s in FUENTES:
        if a < t < b:
            k = back(ramp(t, a, a + 0.3), 2); fo = 1 - ramp(t, b - 0.2, b)
            im = pastilla(s); pegar(fr, im, 250 + im.width / 2 - 40 + 40 * (1 - k), BADGE[1], 1, 0, cl(k) * fo)
    final(fr, t)
    for a, b, ls, rs in SUBS:
        if a <= t < b:
            k = 1.0 if a == 0 else eo3(ramp(t, a, a + 0.16)); fo = 1 - ramp(t, b - 0.08, b)
            pr = eio(ramp(t, a + 0.12, a + 0.45))
            im = bloque_texto(ls, 74, F_BLACK, TINTA, rs, prog=round(pr * 20) / 20)
            pegar(fr, im, 540, 1500 + 24 * (1 - k), 0.94 + 0.06 * k, 0, fo * k)
    a = np.asarray(fr.convert('RGB'), np.float32) + GRANO[i % 5][..., None]
    return np.clip(a, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    if sys.argv[1] == 'prueba':
        os.makedirs('/home/claude/w2/prueba', exist_ok=True)
        for s in sys.argv[2:]:
            t = float(s); Image.fromarray(frame(int(round(t * FPS)))).save(f'/home/claude/w2/prueba/t{t:05.2f}.png'); print('ok', t, flush=True)
    else:
        import subprocess
        a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); p.wait(); print('hecho', out)
