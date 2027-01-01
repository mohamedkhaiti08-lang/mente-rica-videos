# Montaje Teórico B día 3: aspecto de cámara de salpicadero (lente curva, aberración, ruido, OSD REC/fecha/velocidad)
# + capa de concurso (pausa, opciones A/B/C, cuenta atrás, revelación, rebobinado, la norma y pregunta final).
# Uso: python3 monta.py FRAMES salida_video.mp4 [--sueltos T1 T2 ...]  (con --sueltos guarda PNG de esos instantes)
import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *
FR, OUTV = sys.argv[1], sys.argv[2]
SUELTOS = [float(x) for x in sys.argv[sys.argv.index('--sueltos') + 1:]] if '--sueltos' in sys.argv else None
W, H, FPS = 1080, 1920, 60
GF = '/usr/share/fonts/truetype/google-fonts/ofl/'
F_BLK = GF + 'archivoblack/ArchivoBlack-Regular.ttf'
F_MONO = GF + 'anonymouspro/AnonymousPro-Bold.ttf'
F_DJ = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
_fc = {}
def fnt(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]
AMA, NEG, ROJ, VER = (255, 212, 0), (12, 12, 14), (255, 42, 42), (40, 200, 90)
def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def eo(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 3
def back(u, s=1.7): u = min(1, max(0, u)); return 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2

# ---------- lente de cámara de salpicadero ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
cx, cy = W / 2, H / 2; rn = math.hypot(cx, cy)
def mapa(k1, esc):
    dx, dy = (xx - cx) / rn, (yy - cy) / rn; r2 = dx * dx + dy * dy
    f = (1 + k1 * r2) * esc
    return (cx + dx * f * rn).astype(np.float32), (cy + dy * f * rn).astype(np.float32)
K1, ESC = -0.10, 0.93
MAPS = [mapa(K1, ESC * s) for s in (1.0035, 1.0, 0.9965)]           # R, G, B (aberración cromática)
vig = 1 - 0.38 * (((xx - cx) / cx) ** 2 * 0.6 + ((yy - cy * 0.95) / cy) ** 2 * 0.55)
vig = np.clip(vig, 0.45, 1)[..., None].astype(np.float32)
rng = np.random.default_rng(3)
def lente(img):          # img RGB uint8 HxW
    f = img.astype(np.float32)
    ch = [cv2.remap(f[..., i], MAPS[i][0], MAPS[i][1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for i in range(3)]
    f = np.stack(ch, -1) / 255.0
    f = np.clip((f - 0.03) * 1.08, 0, 1) ** 0.95                  # contraste de sensor pequeño
    g = f.mean(-1, keepdims=True); f = g + (f - g) * 0.9            # algo menos de saturación
    f = f * np.array([0.97, 1.0, 1.03])                               # tinte frío
    f = f * vig
    bl = cv2.GaussianBlur(f, (0, 0), 2.2); f = f + (f - bl) * 0.55  # nitidez de cámara barata
    f = f + rng.normal(0, 0.012, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)   # ruido de sensor
    return np.clip(f * 255, 0, 255).astype(np.uint8)

CACHE = {}
def toma(t):
    i = max(0, min(int(round(t * 60)), 704))
    while not os.path.exists(f'{FR}/{i:04d}.png') and i > 0: i -= 1
    if i not in CACHE:
        if len(CACHE) > 40: CACHE.clear()
        im = cv2.cvtColor(cv2.imread(f'{FR}/{i:04d}.png'), cv2.COLOR_BGR2RGB)
        CACHE[i] = lente(cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC))
    return CACHE[i]
import json
BJ = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'balon.json')))   # balon_pos.py: proyección del balón en cámara
MX, MY = MAPS[1][0][::4, ::4], MAPS[1][1][::4, ::4]
def balon_en(ta):
    u, v, d = BJ[str(int(round(ta * 60)))]; sx, sy = u * W, v * H
    k = np.argmin((MX - sx) ** 2 + (MY - sy) ** 2); y4, x4 = divmod(int(k), MX.shape[1])
    return float(x4 * 4), float(y4 * 4), 0.2 / d * (W / 2) / (18 / 26) / ESC
def balon_color(img):          # (no se usa: confundía los pilotos rojos)
    s = cv2.resize(img, (W // 4, H // 4)).astype(int)
    R, G, B = s[..., 0] + 1, s[..., 1], s[..., 2]
    m = (R > 140) & (G / R > 0.28) & (G / R < 0.62) & (B / R < 0.3)
    m[:int(H / 4 * 0.33)] = False; m[int(H / 4 * 0.62):] = False
    ys, xs = np.nonzero(m)
    if len(xs) < 2: return None
    return float(np.median(xs) * 4 + 2), float(np.median(ys) * 4 + 2), max(16.0, math.sqrt(len(xs)) * 4 * 0.7)

# ---------- utilidades de dibujo ----------
def txt(d, xy, s, f, fill, anchor='la', stroke=0, sf=(0, 0, 0)):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)
def envolver(s, f, ancho):
    out, cur = [], ''
    for w in s.split():
        p = (cur + ' ' + w).strip()
        if f.getlength(p) <= ancho: cur = p
        else: out.append(cur); cur = w
    out.append(cur); return out
def capa(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def pega(base, lay, op=1.0, esc=1.0, centro=None, rot=0):
    if op <= 0: return
    if esc != 1.0 or rot:
        c = centro or (W / 2, H / 2)
        lay = lay.transform((W, H), Image.AFFINE, (1 / esc, 0, c[0] - c[0] / esc, 0, 1 / esc, c[1] - c[1] / esc), Image.BICUBIC)
        if rot: lay = lay.rotate(rot, Image.BICUBIC, center=c)
    if op < 1: a = lay.getchannel('A').point(lambda v: int(v * op)); lay.putalpha(a)
    base.alpha_composite(lay)

# ---------- OSD de la cámara ----------
def kmh(t):
    V0 = 30.0
    if t < 3.9: v = V0
    elif t < 4.5: v = V0 - (V0 - 26.6) * sm((t - 3.9) / 0.6)
    else: v = max(0.0, 26.6 - 25.2 * (t - 4.5))
    return v
def osd(base, T, ta):
    d = ImageDraw.Draw(base); fm = fnt(F_MONO, 40); fms = fnt(F_MONO, 30)
    rec_on = (T % 1.0) < 0.6 or (T_PAUSA <= T < T_RES)
    pausa = T_PAUSA <= T < T_RES or T_PISTA <= T < T_FIN
    if pausa:
        d.rectangle((52, 66, 64, 106), fill=(255, 255, 255)); d.rectangle((74, 66, 86, 106), fill=(255, 255, 255))
        txt(d, (102, 64), 'PAUSA', fm, (255, 255, 255), stroke=3)
    elif T_REW <= T < T_PISTA:
        for x0 in (52, 76):
            d.polygon([(x0 + 24, 68), (x0 + 24, 104), (x0, 86)], fill=(255, 255, 255), outline=(0, 0, 0))
        txt(d, (112, 64), 'REBOBINANDO', fm, (255, 255, 255), stroke=3)
    else:
        if rec_on: d.ellipse((52, 70, 86, 104), fill=ROJ)
        txt(d, (102, 64), 'REC', fm, (255, 255, 255), stroke=3)
    s = 32 + int(ta)
    txt(d, (W - 52, 64), f'01/01/2027  09:14:{s:02d}', fm, (255, 255, 255), 'ra', stroke=3)
    txt(d, (W - 52, 112), 'CAM-1  1080P  60FPS', fms, (230, 230, 230), 'ra', stroke=3)
    v = kmh(ta); col = (255, 255, 255) if v > 29 else (255, 90, 70)
    txt(d, (60, 1505), f'{v:3.0f}', fnt(F_MONO, 96), col, 'ls', stroke=4)
    txt(d, (60 + fnt(F_MONO, 96).getlength(f'{v:3.0f}') + 12, 1505), 'km/h', fms, (255, 255, 255), 'ls', stroke=3)
    if 4.62 <= ta < 7.2 and not (T_PAUSA <= T < T_RES):                   # el sensor de impacto guarda el vídeo al frenar fuerte
        if (T * 3) % 1 < 0.72:
            d.rounded_rectangle((W - 500, 1430, W - 52, 1505), 10, fill=(255, 212, 0, 235))
            txt(d, (W - 276, 1468), '⚠ FRENAZO · GUARDADO', fnt(F_DJ, 30), NEG, 'mm')

# ---------- piezas del concurso ----------
def titulo(T):
    L = capa(); d = ImageDraw.Draw(L); f = fnt(F_BLK, 80)
    s = '¿QUÉ VA A PASAR?'; w = f.getlength(s)
    x0, y0 = (W - w) / 2 - 34, 190
    d.rectangle((x0, y0, x0 + w + 68, y0 + 120), fill=AMA)
    txt(d, (W / 2, y0 + 58), s, f, NEG, 'mm')
    txt(d, (W / 2, y0 + 160), 'CÁMARA DEL COCHE · RECREACIÓN 3D', fnt(F_MONO, 34), (255, 255, 255), 'mm', stroke=3)
    return L
TIT = titulo(0)
OPCS = [('A', 'El balón cruza y ya.'), ('B', 'Sale alguien detrás.'), ('C', 'Te pita el de atrás.')]
def tarjeta(i, estado=0):           # estado 0 normal, 1 correcta, 2 fallo
    L = Image.new('RGBA', (900, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    fondo = (16, 16, 18, 235) if estado != 1 else (24, 150, 70, 245)
    d.rounded_rectangle((0, 0, 899, 127), 22, fill=fondo)
    d.rounded_rectangle((14, 14, 114, 113), 16, fill=AMA if estado != 2 else (90, 90, 95))
    txt(d, (64, 62), OPCS[i][0], fnt(F_BLK, 66), NEG, 'mm')
    txt(d, (146, 62), OPCS[i][1], fnt(F_BLK, 54), (255, 255, 255) if estado != 2 else (150, 150, 155), 'lm')
    if estado == 1: txt(d, (860, 62), '✔', fnt(F_DJ, 70), (255, 255, 255), 'rm')
    return L
TARJ = {(i, e): tarjeta(i, e) for i in range(3) for e in range(3)}
def subtitulo(base, s, u, y=1255, tam=64, color=(255, 255, 255)):
    if not s: return
    L = capa(); d = ImageDraw.Draw(L); f = fnt(F_BLK, tam)
    ls = envolver(s, f, 900)
    for k, l in enumerate(ls):
        txt(d, (W / 2, y + k * (tam + 14)), l, f, color, 'mm', stroke=8, sf=(0, 0, 0))
    pega(base, L, min(1, u * 5), 0.85 + 0.15 * back(u * 3), (W / 2, y))
def anillo(base, x, y, r, u, color=ROJ, ancho=10):
    L = capa(); d = ImageDraw.Draw(L)
    d.arc((x - r, y - r, x + r, y + r), -90, -90 + 360 * eo(u), fill=color + (255,), width=ancho)
    base.alpha_composite(L)

NORMA_T = 'Reglamento General de Circulación, art. 46'
NORMA = 'Velocidad moderada y, si hace falta, parar cuando pueda preverse que salga un peatón. Sobre todo, niños.'
def norma(u):
    L = capa(); d = ImageDraw.Draw(L); f = fnt(F_BLK, 50); ls = envolver(NORMA, f, 860)
    h = 120 + len(ls) * 64
    y0 = 330
    d.rounded_rectangle((60, y0, W - 60, y0 + h), 26, fill=(14, 14, 16, 232))
    d.rectangle((60, y0, 78, y0 + h), fill=AMA)
    txt(d, (110, y0 + 34), 'LA NORMA', fnt(F_MONO, 36), AMA)
    txt(d, (W - 100, y0 + 34), NORMA_T, fnt(F_MONO, 26), (200, 200, 200), 'ra')
    for k, l in enumerate(ls): txt(d, (110, y0 + 96 + k * 64), l, f, (255, 255, 255))
    return L
NORMA_L = norma(1)
PREG = '¿Qué otra pista has visto justo antes de que saliera alguien?'
def final_capa():
    L = capa(); d = ImageDraw.Draw(L); f = fnt(F_BLK, 84); ls = envolver(PREG, f, 920)
    y = 560
    for k, l in enumerate(ls):
        col = AMA if 'pista' in l else (255, 255, 255)
        txt(d, (W / 2, y + k * 108), l, f, col, 'mm', stroke=6)
    txt(d, (W / 2, y + len(ls) * 108 + 90), 'Cuéntalo en comentarios ↓', fnt(F_DJ, 48), (255, 255, 255), 'mm', stroke=4)
    return L, len(ls)
FIN_L, NL = final_capa()

def zoom(img, z, cxz, cyz, tx=None, ty=None):
    tx = cxz if tx is None else tx; ty = cyz if ty is None else ty
    if z <= 1.001 and abs(tx - cxz) < 1 and abs(ty - cyz) < 1: return img
    M = np.float32([[z, 0, tx - z * cxz], [0, z, ty - z * cyz]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

BP = None; BP2 = None
def cuadro(T):
    global BP, BP2
    ta = tau(T)
    img = toma(ta).copy()
    # --- efectos por tramo ---
    if T_PAUSA <= T < T_RES:
        if BP is None: BP = balon_en(FREEZE)
        u = sm((T - T_PAUSA - 0.1) / 1.2); z = 1 + 0.55 * u
        img = zoom(img, z, BP[0], BP[1], BP[0] + (540 - BP[0]) * u, BP[1] + (660 - BP[1]) * u)
        g = img.mean(-1, keepdims=True); img = (g + (img - g) * (1 - 0.45 * u)).astype(np.uint8)
        img = (img * (1 - 0.12 * u)).astype(np.uint8)
        img[::4] = (img[::4] * 0.86).astype(np.uint8)                       # líneas de vídeo en pausa
        if T - T_PAUSA < 0.12: img = np.clip(img.astype(int) + int(200 * (1 - (T - T_PAUSA) / 0.12)), 0, 255).astype(np.uint8)
    if T_REW <= T < T_PISTA:                                                  # rebobinado: líneas de arrastre de cinta
        k = int(T * 60); r = np.random.default_rng(k)
        for _ in range(5):
            y = r.integers(0, H - 60); h = r.integers(8, 40); img[y:y + h] = np.roll(img[y:y + h], r.integers(-60, 60), 1)
        img = np.clip(img.astype(int) * 0.95 + 8, 0, 255).astype(np.uint8)
    if T_PISTA <= T < T_FIN:
        if BP2 is None: BP2 = balon_en(TAU_PISTA)
        u = sm((T - T_PISTA) / 1.4); z = 1 + 0.6 * u
        img = zoom(img, z, BP2[0], BP2[1], BP2[0] + (640 - BP2[0]) * u, BP2[1] + (830 - BP2[1]) * u)
    if T >= T_FIN:
        u = sm((T - T_FIN) / 0.5)
        img = cv2.GaussianBlur(img, (0, 0), 1 + 22 * u); img = (img * (1 - 0.55 * u)).astype(np.uint8)
    base = Image.fromarray(img).convert('RGBA')
    osd(base, T, ta)
    # --- título ---
    if T < T_PAUSA:
        u = T / 0.35
        sc_ = 1.0 + 0.08 * (1 - eo(u)) if T < 3.2 else 1 - 0.25 * sm((T - 3.2) / 0.5)
        op = 1 if T < 3.2 else 1 - sm((T - 3.4) / 0.4)
        pega(base, TIT.copy(), op, sc_, (W / 2, 260), rot=2 * math.sin(T * 1.3) * 0.5)
    # --- subtítulos ---
    for k, s in SUBS:
        t0 = VOZ[k]; t1 = t0 + dur(k)
        if k == 'n2b' or not s: continue
        if t0 - 0.05 <= T < t1 + 0.25:
            y = 1255
            if k == 'n1': s = '¿Qué pasa en el siguiente segundo?'; y = 1180
            if k == 'd2': y = 1180
            if k == 'n2': continue
            if k == 'n5': y = 1250
            subtitulo(base, s, T - t0 + 0.05, y, 70 if k in ('d2', 'n3') else 60)
    # --- pausa: anillo en el balón y tarjetas ---
    if T_PAUSA <= T < T_RES and BP:
        u = sm((T - T_PAUSA - 0.1) / 1.2); z = 1 + 0.55 * u
        bx = BP[0] + (540 - BP[0]) * u; by = BP[1] + (660 - BP[1]) * u
        opr = 1 - sm((T - CUENTA[0] + 0.15) / 0.2)
        if opr > 0:
            L = capa(); anillo(L, bx, by, BP[2] * z * 1.9 + 18, (T - T_PAUSA - 0.5) / 0.6); pega(base, L, opr)
        if T_PAUSA + 0.9 < T < CUENTA[0]:
            L = capa(); d = ImageDraw.Draw(L); txt(d, (bx, by - BP[2] * z * 1.9 - 60), '¿Y ESTO?', fnt(F_BLK, 54), (255, 255, 255), 'mm', stroke=7)
            pega(base, L, sm((T - T_PAUSA - 0.9) / 0.25))
        L = capa(); d = ImageDraw.Draw(L)
        txt(d, (W / 2, 240), '¿QUÉ PASA AHORA?', fnt(F_BLK, 86), AMA, 'mm', stroke=8)
        pega(base, L, sm((T - T_PAUSA - 0.15) / 0.3), 0.9 + 0.1 * back((T - T_PAUSA - 0.15) / 0.4), (W / 2, 240))
    if T_PAUSA + 2.5 <= T < T_B + 2.6:
        for i, t0 in enumerate(OPC):
            if T < t0: continue
            u = eo((T - t0) / 0.35)
            est = 0
            if T >= T_B: est = 1 if i == 1 else 2
            y = 1000 + i * 146; esc = 1.0; opx = 1.0
            if T >= T_RES:                                  # durante la grabación, las tarjetas suben y se encogen
                k = sm((T - T_RES) / 0.45); kb = sm((T - T_B) / 0.35) if T >= T_B else 0
                y = (1000 + i * 146) * (1 - k) + (330 + i * 92) * k; esc = 1 - 0.4 * k
                if i == 1: y = y * (1 - kb) + 330 * kb; esc = esc + 0.4 * kb
                else: opx = 1 - 0.75 * kb
            t = TARJ[(i, est)]
            if esc != 1: t = t.resize((int(900 * esc), int(128 * esc)), Image.LANCZOS)
            x = int((W - t.width) / 2 - (1 - u) * 700)
            op = (u if T < T_B + 2.2 else 1 - sm((T - T_B - 2.2) / 0.4)) * opx
            if op <= 0: continue
            L = capa(); L.alpha_composite(t, (x, int(y))); pega(base, L, op)
    # --- cuenta atrás ---
    for k, t0 in enumerate(CUENTA):
        dd = (CUENTA[k + 1] - t0) if k < 2 else 0.6
        if t0 <= T < t0 + dd:
            u = (T - t0) / dd
            L = capa(); d = ImageDraw.Draw(L)
            r = 150; cxx, cyy = W / 2, 660
            d.ellipse((cxx - r, cyy - r, cxx + r, cyy + r), fill=(12, 12, 14, 220))
            d.arc((cxx - r, cyy - r, cxx + r, cyy + r), -90, -90 + 360 * (1 - u), fill=AMA, width=16)
            txt(d, (cxx, cyy + 6), str(3 - k), fnt(F_BLK, 190), AMA, 'mm')
            pega(base, L, 1, 0.8 + 0.2 * back(u * 2.5), (cxx, cyy))
    # --- la pista y la norma ---
    if T_PISTA <= T < T_FIN and BP2:
        u = sm((T - T_PISTA) / 1.4); z = 1 + 0.6 * u
        bx = W / 2 + (BP2[0] - W / 2) * 1 + (BP2[0] - BP2[0]) ; by = BP2[1]
        bx = BP2[0] + (640 - BP2[0]) * u; by = BP2[1] + (830 - BP2[1]) * u; rr = BP2[2] * z * 2.0 + 20
        anillo(base, bx, by, rr, (T - T_PISTA - 0.9) / 0.5, AMA, 12)
        if T > T_PISTA + 1.2:
            L = capa(); d = ImageDraw.Draw(L); txt(d, (bx - rr - 24, by), 'LA PISTA →', fnt(F_BLK, 58), AMA, 'rm', stroke=8)
            pega(base, L, sm((T - T_PISTA - 1.2) / 0.25), 0.8 + 0.2 * back((T - T_PISTA - 1.2) / 0.35), (bx - rr, by))
        if T > T_PISTA + 0.35:
            uu = (T - T_PISTA - 0.35) / 0.45
            pega(base, NORMA_L.copy(), sm(uu), 1, None)
    if T >= T_FIN:
        u = (T - T_FIN - 0.15) / 0.5
        pega(base, FIN_L.copy(), sm(u), 0.92 + 0.08 * back(u), (W / 2, 700))
    if T > DUR - 0.25:                                                       # fundido a negro muy corto
        base.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * sm((T - DUR + 0.25) / 0.25)))))
    return np.asarray(base.convert('RGB'))

if SUELTOS:
    for T in SUELTOS:
        Image.fromarray(cuadro(T)).save(f'{OUTV}_{T:05.2f}.png'); print('ok', T, flush=True)
else:
    n = int(round(DUR * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-b:v', '17M', '-maxrate', '20M', '-bufsize', '34M', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUTV], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(cuadro(k / FPS).tobytes())
        if k % 120 == 0: print('f', k, n, flush=True)
    p.stdin.close(); p.wait()
