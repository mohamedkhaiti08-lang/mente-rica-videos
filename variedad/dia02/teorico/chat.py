# Teórico B día 2 — "¿Me estás escribiendo desde el coche?"
# Chat inventado en el móvil de la alumna, de noche, parada en un semáforo en rojo. 2D con PIL + numpy, 60 fps.
# Capas: calle con bokeh (lejos) + interior del coche con gotas (cerca, paralaje) + móvil (UI propia, no imita ninguna app) + rótulos.
# uso: python3 chat.py INICIO FIN salida.mp4   (fotogramas)   |   python3 chat.py prueba t1 t2 ...  (PNG sueltos)
import sys, os, math, numpy as np, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *

W, H = 1080, 1920
BW, BH = 1400, 2400
rng = np.random.default_rng(31)
FD = '/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf'
EMO = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
_fc = {}
def F(size, w=500):
    k = (size, w)
    if k not in _fc:
        f = ImageFont.truetype(FD, size); f.set_variation_by_axes([min(40, max(9, size * .6)), w]); _fc[k] = f
    return _fc[k]
_ec = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _ec:
        f = ImageFont.truetype(EMO, 109); im = Image.new('RGBA', (140, 140), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4, 4), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox()); _ec[k] = im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)
    return _ec[k]
isemo = lambda w: 0 < len(w) <= 2 and ord(w[0]) > 0x2600

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eio(x): x = min(1, max(0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)
def eout(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def spring(tau, a=0.4, k=9, w=22): return 1 - a * math.exp(-tau * k) * math.cos(tau * w) if tau >= 0 else 1 - a

# ---------------------------------------------------------------- fondo: calle de noche (lejos)
YY, XX = np.mgrid[0:BH, 0:BW].astype(np.float32)
def add_disc(img, cx, cy, r, col, I=1.0, soft=2.5, rim=0.25):
    x0, x1 = int(max(0, cx - r - 4)), int(min(BW, cx + r + 4)); y0, y1 = int(max(0, cy - r - 4)), int(min(BH, cy + r + 4))
    if x0 >= x1 or y0 >= y1: return
    d = np.sqrt((XX[y0:y1, x0:x1] - cx) ** 2 + (YY[y0:y1, x0:x1] - cy) ** 2)
    a = np.clip((r - d) / soft, 0, 1) * (1 - rim + rim * np.clip((d / r - .55) / .45, 0, 1) ** 2)
    img[y0:y1, x0:x1] += a[..., None] * np.array(col, np.float32) * I
def add_glow(img, cx, cy, s, col, I=1.0):
    x0, x1 = int(max(0, cx - 3 * s)), int(min(BW, cx + 3 * s)); y0, y1 = int(max(0, cy - 3 * s)), int(min(BH, cy + 3 * s))
    if x0 >= x1 or y0 >= y1: return
    g = np.exp(-((XX[y0:y1, x0:x1] - cx) ** 2 + (YY[y0:y1, x0:x1] - cy) ** 2) / (2 * s * s))
    img[y0:y1, x0:x1] += g[..., None] * np.array(col, np.float32) * I
def add_streak(img, cx, y0, y1, wdt, col, I):
    ys = slice(int(y0), int(min(BH, y1))); yy = YY[ys, :]; xx = XX[ys, :]
    g = np.exp(-((xx - cx) ** 2) / (2 * wdt * wdt)) * np.exp(-(yy - y0) / ((y1 - y0) * .45)) * (0.75 + 0.25 * np.sin(yy * .09 + cx))
    img[ys, :] += g[..., None] * np.array(col, np.float32) * I

RED, GRN, AMB = (1.0, .13, .16), (.15, 1.0, .55), (1.0, .62, .25)
HZ = 1060
def far_layer(verde):
    img = np.zeros((BH, BW, 3), np.float32)
    t = np.clip(YY / HZ, 0, 1)[..., None]
    img += (1 - t) * np.array([.018, .024, .07]) + t * np.array([.10, .05, .12])
    below = YY >= HZ
    img[below] = (np.array([.035, .03, .05]) + (YY[below] - HZ)[..., None] / BH * np.array([.02, .02, .03]))
    # edificios
    for (x0, x1, top, c) in [(-50, 330, 380, (.04, .035, .07)), (300, 560, 640, (.05, .04, .08)), (860, 1100, 560, (.045, .04, .075)), (1080, 1460, 300, (.035, .03, .06))]:
        img[top:HZ + 10, max(0, x0):min(BW, x1)] = np.array(c)
        for wy in range(top + 40, HZ - 40, 70):
            for wx in range(max(0, x0) + 30, min(BW, x1) - 20, 60):
                if rng.random() < .45:
                    add_disc(img, wx, wy, 9, AMB if rng.random() < .7 else (.6, .8, 1.0), .25 + .35 * rng.random(), 2)
    for (cx, top, sc) in [(1150, 520, 1.0), (240, 900, .45)]:
        bx0, bx1 = int(cx - 46 * sc), int(cx + 46 * sc); by0, by1 = int(top), int(top + 260 * sc)
        img[by0:by1, bx0:bx1] = img[by0:by1, bx0:bx1] * .3 + np.array([.02, .02, .025])
        img[by1:int(by1 + 900 * sc), int(cx - 7 * sc):int(cx + 7 * sc)] = np.array([.03, .03, .035])
    img = np.array(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255
    # farolas en perspectiva
    for side in (-1, 1):
        for d in [.08, .14, .22, .33, .48, .68]:
            x = 700 + side * (60 + 900 * d); y = HZ - 40 - 560 * d; r = 10 + 85 * d
            add_glow(img, x, y, r * 2.2, AMB, .10); add_disc(img, x, y, r, AMB, .55 + .3 * d)
            add_streak(img, x, HZ + 10, HZ + 300 + 900 * d, 6 + 20 * d, AMB, .12)
    # neones
    add_disc(img, 1270, 900, 70, (.2, .9, 1.0), .5); add_glow(img, 1270, 900, 160, (.2, .9, 1.0), .12)
    add_disc(img, 120, 830, 60, (1.0, .25, .8), .5); add_glow(img, 120, 830, 150, (1.0, .25, .8), .12)
    add_streak(img, 1270, HZ + 10, 2000, 30, (.2, .9, 1.0), .08); add_streak(img, 120, HZ + 10, 1900, 26, (1.0, .25, .8), .08)
    # coche de delante: pilotos (frenando en rojo; arranca y se aleja en verde)
    if not verde:
        for x in (330, 560):
            add_glow(img, x, 1170, 120, RED, .22); add_disc(img, x, 1170, 52, RED, 1.0)
            add_streak(img, x, 1220, 2100, 26, RED, .25)
        add_disc(img, 445, 1185, 14, (1, .95, .85), .35)
    else:
        for x in (395, 500):
            add_glow(img, x, 1120, 50, RED, .12); add_disc(img, x, 1120, 22, RED, .6)
    # semáforos (uno cerca a la derecha, otro lejos a la izquierda)
    for (cx, top, sc) in [(1150, 520, 1.0), (240, 900, .45)]:
        lamps = [(top + 45 * sc, RED, not verde), (top + 130 * sc, AMB, False), (top + 215 * sc, GRN, verde)]
        for (ly, c, on) in lamps:
            if on:
                add_glow(img, cx, ly, 230 * sc, c, .30); add_glow(img, cx, ly, 70 * sc, c, .5)
                add_disc(img, cx, ly, 34 * sc, c, 1.6, rim=0); add_disc(img, cx, ly, 120 * sc, c, .18, soft=4)
                add_streak(img, cx, HZ + 20, 2300, 40 * sc, c, .35 * sc + .05)
            else:
                add_disc(img, cx, ly, 30 * sc, tuple(v * .12 for v in c), 1, rim=0)
    # tinte general de la luz del semáforo
    c = GRN if verde else RED
    img += np.exp(-((XX - 1150) ** 2 + (YY - 700) ** 2) / (2 * 700 ** 2))[..., None] * np.array(c) * .05
    return img

# ---------------------------------------------------------------- interior del coche (cerca)
def interior_layer(verde):
    c = np.array(GRN if verde else RED, np.float32)
    rgb = np.zeros((BH, BW, 3), np.float32); a = np.zeros((BH, BW), np.float32)
    # techo y parasol
    top = 230 + 30 * np.cos((XX - 700) / 700)
    m = np.clip((top - YY) / 25, 0, 1); a = np.maximum(a, m); rgb += m[..., None] * np.array([.02, .02, .028])
    # montantes (pilares A)
    for side in (-1, 1):
        xe = 700 + side * (560 + (YY / BH) * -260)
        d = (XX - xe) * side
        m = np.clip(d / 18, 0, 1); a = np.maximum(a, m); rgb = rgb * (1 - m[..., None]) + m[..., None] * np.array([.018, .018, .024])
        hl = np.exp(-(d - 6) ** 2 / 40) * (YY < 1700)
        rgb += hl[..., None] * c * (.10 if side > 0 else .04)
    # salpicadero
    dash = 1700 - 70 * np.cos((XX - 700) / 600)
    m = np.clip((YY - dash) / 14, 0, 1); a = np.maximum(a, m)
    rgb = rgb * (1 - m[..., None]) + m[..., None] * (np.array([.022, .022, .03]) + ((YY - dash) / 700)[..., None].clip(0, 1) * -.01)
    edge = np.exp(-(YY - dash - 6) ** 2 / 30)
    rgb += edge[..., None] * (c * .22 + .03)
    # testigos del cuadro, muy suaves
    for x in (560, 620, 780, 840):
        g = np.exp(-((XX - x) ** 2 + (YY - 1790) ** 2) / 60); rgb += g[..., None] * np.array([.1, .5, .8]) * .5; a = np.maximum(a, g)
    # volante (aro de cuero con brillo de la luz)
    cx, cy, R1, R2 = 700, 2200, 770, 645
    d = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2)
    ring = np.clip((R1 - d) / 4, 0, 1) * np.clip((d - R2) / 4, 0, 1)
    u = (d - R2) / (R1 - R2)
    shade = .05 + .09 * np.sin(np.clip(u, 0, 1) * math.pi) ** 2
    ang = np.arctan2(YY - cy, XX - cx)
    spec = np.exp(-(u - .30) ** 2 / .010) * np.clip(-np.sin(ang), 0, 1) ** 1.5
    col = shade[..., None] * np.array([1, 1, 1.1]) + spec[..., None] * (c * .95 + .18)
    # costuras
    col += (np.abs(u - .5) < .012)[..., None] * .015
    rgb = rgb * (1 - ring[..., None]) + ring[..., None] * col; a = np.maximum(a, ring)
    # radios y buje
    for s in (-1, 1):
        m = (np.abs((YY - cy) + .18 * s * (XX - cx)) < 70) * (d < R2 + 5) * (d > 200) * ((XX - cx) * s > 0)
        m = m.astype(np.float32); rgb = rgb * (1 - m[..., None]) + m[..., None] * np.array([.03, .03, .035]); a = np.maximum(a, m)
    hub = np.clip((260 - d) / 4, 0, 1); rgb = rgb * (1 - hub[..., None]) + hub[..., None] * np.array([.035, .035, .04])
    a = np.maximum(a, hub)
    # retrovisor
    mx0, mx1, my0, my1 = 490, 910, 250, 370
    mm = ((XX > mx0) & (XX < mx1) & (YY > my0) & (YY < my1)).astype(np.float32)
    mm = np.array(Image.fromarray((mm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    inner = ((XX > mx0 + 16) & (XX < mx1 - 16) & (YY > my0 + 14) & (YY < my1 - 14)).astype(np.float32)
    rgb = rgb * (1 - mm[..., None]) + mm[..., None] * np.array([.015, .015, .02]); a = np.maximum(a, mm)
    rgb += inner[..., None] * (np.array([.03, .035, .06]) + ((YY - my0) / 120)[..., None].clip(0, 1) * .02)
    img = np.dstack([rgb, a])
    img = np.array(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(3.5))).astype(np.float32) / 255
    # gotas en el parabrisas (entre el techo y el salpicadero)
    r2 = np.random.default_rng(5)
    for _ in range(420):
        x, y = r2.uniform(150, 1250), r2.uniform(280, 1640); r = r2.uniform(3, 11)
        y0, y1, x0, x1 = int(y - r - 3), int(y + r + 3), int(x - r - 3), int(x + r + 3)
        dd = np.sqrt((XX[y0:y1, x0:x1] - x) ** 2 + (YY[y0:y1, x0:x1] - y) ** 2) / r
        body = np.clip((1 - dd) * 3, 0, 1)
        hi = np.exp(-((XX[y0:y1, x0:x1] - x + r * .35) ** 2 + (YY[y0:y1, x0:x1] - y + r * .4) ** 2) / (r * r * .08))
        rim = np.exp(-(dd - .85) ** 2 / .02)
        al = np.maximum(body * .10 + rim * .28, hi * .55)
        cc = (hi[..., None] * np.array([1, 1, 1]) + rim[..., None] * (c * .25)) / np.maximum(al[..., None], 1e-3) * .6
        img[y0:y1, x0:x1, :3] = img[y0:y1, x0:x1, :3] * (1 - al[..., None]) + cc * al[..., None]
        img[y0:y1, x0:x1, 3] = np.maximum(img[y0:y1, x0:x1, 3], al)
    return img

def to_img(a, mode='RGB'): return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), mode)
CACHE = '/home/claude/w2t/cache/'; os.makedirs(CACHE, exist_ok=True)
def capa(nombre, fn):
    p = CACHE + nombre + '.png'
    if not os.path.exists(p): fn().save(p)
    return Image.open(p).convert('RGBA' if nombre.startswith('int') else 'RGB')
FAR = [capa('far_r', lambda: to_img(far_layer(False))), capa('far_v', lambda: to_img(far_layer(True)))]
INT = [capa('int_r', lambda: to_img(interior_layer(False), 'RGBA')), capa('int_v', lambda: to_img(interior_layer(True), 'RGBA'))]

# ---------------------------------------------------------------- móvil
PW, PH = 820, 1640; SX, SY = 22, 22; SW, SH = PW - 2 * SX, PH - 2 * SY
def rrect_mask(w, h, r, ss=3):
    m = Image.new('L', (w * ss, h * ss), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), r * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)
BODY_M = rrect_mask(PW, PH, 112); SCR_M = rrect_mask(SW, SH, 92)
def body(verde):
    c = np.array(GRN if verde else RED)
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    base = np.array([.10, .105, .12]) + (xx / PW)[..., None] * .04 - (yy / PH)[..., None] * .03
    m = np.array(BODY_M).astype(np.float32) / 255
    er = np.array(BODY_M.filter(ImageFilter.MinFilter(9))).astype(np.float32) / 255
    edge = np.clip(m - er, 0, 1)
    rim = edge * np.clip((xx - PW * .45) / (PW * .55), 0, 1) ** 1.5
    tl = edge * np.clip(1 - (xx + yy) / (PW * 1.2), 0, 1)
    rgb = base + edge[..., None] * .10 + rim[..., None] * c * .85 + tl[..., None] * .25
    img = to_img(np.dstack([rgb, m]), 'RGBA')
    d = ImageDraw.Draw(img)
    for (y0, y1) in [(330, 420), (450, 560)]: d.rounded_rectangle((0, y0, 6, y1), 3, fill=(60, 62, 70, 255))
    d.rounded_rectangle((PW - 6, 400, PW, 560), 3, fill=tuple(int(40 + 160 * v) for v in c * .6) + (255,))
    return img
BODY = [body(False), body(True)]
SHADOW = Image.new('L', (PW + 200, PH + 200), 0); SHADOW.paste(BODY_M, (100, 100)); SHADOW = SHADOW.filter(ImageFilter.GaussianBlur(38))

# --- contenido del chat
MAXW = 520
def wrap(text, f, emo, maxw):
    lines, cur, cw = [], [], 0
    sp = f.getlength(' ')
    for w in text.split(' '):
        ww = emo if isemo(w) else f.getlength(w)
        if cur and cw + sp + ww > maxw: lines.append(cur); cur, cw = [], 0
        cw += (sp if cur else 0) + ww; cur.append(w)
    if cur: lines.append(cur)
    return lines
def draw_lines(img, x, y, lines, f, col, lh, emo):
    d = ImageDraw.Draw(img); sp = f.getlength(' ')
    for ln in lines:
        cx = x
        for w in ln:
            if isemo(w):
                e = emoji(w, emo); img.alpha_composite(e, (int(cx), int(y + lh * .5 - e.height * .55))); cx += emo + sp
            else:
                d.text((cx, y), w, font=f, fill=col); cx += f.getlength(w) + sp
        y += lh

VIOL = ((132, 98, 255), (92, 62, 236)); GRAF = (35, 38, 56)
def grad(w, h, c0, c1):
    t = np.linspace(0, 1, h)[:, None, None]; a = np.array(c0) * (1 - t) + np.array(c1) * t
    return Image.fromarray(np.repeat(a, w, 1).astype(np.uint8), 'RGB')
def bubble(text, side, hora, big=False, foto=None):
    f = F(54, 900) if big else F(40, 450); lh = 66 if big else 52; emo = 46
    lines = wrap(text, f, emo, MAXW)
    tw = max(sum((emo if isemo(w) else f.getlength(w)) for w in ln) + f.getlength(' ') * (len(ln) - 1) for ln in lines)
    pw_, ph_ = 30, 20
    w = int(tw + 2 * pw_ + 70)
    if foto: w = max(w, 486); foto = foto.resize((w - 16, int((w - 16) * foto.height / foto.width)), Image.LANCZOS)
    fw, fh = (foto.size if foto else (0, 0)); h = int(len(lines) * lh + 2 * ph_ + 8 + (fh + 10 if foto else 0))
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if big: fill = grad(w, h, (255, 70, 95), (220, 30, 60))
    elif side == 'A': fill = grad(w, h, *VIOL)
    else: fill = Image.new('RGB', (w, h), GRAF)
    m = rrect_mask(w, h, 34)
    md = ImageDraw.Draw(m); r = 34
    if side == 'A': md.rectangle((w - r, h - r, w, h), fill=255)
    else: md.rectangle((0, h - r, r, h), fill=255)
    img.paste(fill, (0, 0), m)
    y0 = ph_
    if foto:
        fm = rrect_mask(fw, fh, 26); img.paste(foto, (8, 8), fm); y0 = fh + 10 + ph_ - 4
    draw_lines(img, pw_, y0, lines, f, (255, 255, 255) if side == 'A' or big else (236, 238, 247), lh, emo)
    ImageDraw.Draw(img).text((w - 22, h - 14), hora, font=F(22, 450), fill=(225, 220, 255) if side == 'A' else (150, 155, 175), anchor='rb')
    return img
def chip(text, amber=False):
    f = F(26, 600); w = int(f.getlength(text) + 44); h = 48
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 24, fill=(60, 44, 10, 230) if amber else (30, 32, 46, 235))
    d.text((w / 2, h / 2), text, font=f, fill=(255, 205, 110) if amber else (170, 175, 195), anchor='mm')
    return img

FOTO = FAR[0].crop((560, 440, 1240, 1060)).resize((470, 426), Image.LANCZOS)
_fi = INT[0].crop((560, 440, 1240, 1060)).resize((470, 426), Image.LANCZOS)
FOTO = Image.alpha_composite(FOTO.convert('RGBA'), _fi).convert('RGB')
TXTP = {k: tp for k, _, _, _, tp in VOZ}
ITEMS = [('chip', None, chip('15 dic.'), -99), ('msg', 'P', bubble('¡APROBADA! 🎉 Enhorabuena, Lucía', 'P', '12:04'), -99),
         ('msg', 'A', bubble('¡¡Graciaaas profe!! 🙌', 'A', '12:05'), -99),
         ('chip', None, chip('Conversación de ficción · la norma es real', True), -99), ('chip', None, chip('Hoy'), -99)]
HORA = {'s1': '21:47', 't1': '21:47', 's2': '21:47', 't2': '21:47', 's3': '21:48', 't3': '21:48', 't4': '21:48', 's4': '21:48', 't5': '21:48'}
for k, who, t0, _, tp in VOZ:
    if k == 'q': continue
    ITEMS.append(('msg', who, bubble(tp, who, HORA[k], big=(k == 't5'), foto=FOTO if k == 's2' else None), t0))
TYP = bubble('· · ·', 'P', '')  # sólo para tamaño
TYPW, TYPH = 150, 84

def typing_img(t):
    img = Image.new('RGBA', (TYPW, TYPH), (0, 0, 0, 0)); m = rrect_mask(TYPW, TYPH, 34)
    ImageDraw.Draw(m).rectangle((0, TYPH - 34, 34, TYPH), fill=255)
    img.paste(Image.new('RGB', (TYPW, TYPH), GRAF), (0, 0), m); d = ImageDraw.Draw(img)
    for i in range(3):
        ph = (t * 3.2 - i * .18) % 1; dy = -10 * max(0, math.sin(ph * math.pi * 2)) if ph < .5 else 0
        a = 150 + int(100 * max(0, math.sin(ph * math.pi * 2)))
        d.ellipse((38 + i * 30 - 9, 42 + dy - 9, 38 + i * 30 + 9, 42 + dy + 9), fill=(170, 175, 200, a))
    return img

def typing_amt(t):
    v = 0
    for a, b in TYPING: v = max(v, ease((t - a) / .15) * (1 - ease((t - b) / .12)))
    return v
def typing_now(t): return any(a <= t < b for a, b in TYPING)

# patrón sutil del fondo del chat
_yy, _xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
CHATBG = np.dstack([np.full((SH, SW), v, np.float32) for v in (14, 15, 23)]) + (_yy / SH)[..., None] * np.array([4, 2, 10])
pat = ((np.sin(_xx * .09) * np.sin(_yy * .09)) > .97).astype(np.float32) * 6
CHATBG = Image.fromarray(np.clip(CHATBG + pat[..., None], 0, 255).astype(np.uint8), 'RGB')

def caja_texto(t):
    for k, (a, b) in CAJA.items():
        if a <= t < b + .02:
            full = TXTP[k]; n = int(len(full) * ease((t - a) / (b - a - .04)))
            return full[:n], True
    return '', False

def screen_chat(t):
    s = CHATBG.copy().convert('RGBA'); d = ImageDraw.Draw(s)
    # mensajes: altura acumulada con animación de entrada
    gap = 16; items = []
    for kind, side, im, t0 in ITEMS:
        if t < t0 - .001: continue
        p = eout((t - t0) / .28); items.append((kind, side, im, t0, p))
    tya = typing_amt(t)
    tot = sum((im.height + gap) * p for _, _, im, _, p in items) + (TYPH + gap) * tya
    bottom = 1428; y = bottom - tot
    clip = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    def put(im, side, kind, yb, sc, al):
        w, h = im.size
        if sc != 1: im = im.resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.BILINEAR)
        if al < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * al)))
        if kind == 'chip': x = (SW - im.width) // 2
        elif side == 'A': x = SW - 26 - im.width
        else: x = 26
        clip.alpha_composite(im, (int(x), int(yb - im.height)))
    for kind, side, im, t0, p in items:
        y += (im.height + gap) * p
        if y < 180: continue
        tau = t - t0
        sc = spring(tau) if t0 > -50 else 1; al = min(1, tau / .1) if t0 > -50 else 1
        put(im, side, kind, y - gap * p, min(1.0, sc) if sc < 1 else sc, al)
    if tya > 0:
        y += (TYPH + gap) * tya
        put(typing_img(t), 'P', 'msg', y - gap * tya, .7 + .3 * tya, tya)
    m = Image.new('L', (SW, SH), 0); ImageDraw.Draw(m).rectangle((0, 232, SW, 1442), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(3))
    s.paste(clip, (0, 0), Image.composite(clip.getchannel('A'), Image.new('L', (SW, SH), 0), m))
    # leído
    # cabecera
    d.rectangle((0, 0, SW, 226), fill=(18, 19, 29)); d.line((0, 226, SW, 226), fill=(36, 38, 54), width=2)
    estado(d, t)
    d.text((34, 160), '‹', font=F(64, 400), fill=(150, 130, 255), anchor='lm')
    av = grad(92, 92, (255, 190, 80), (240, 110, 40)); s.paste(av, (82, 114), rrect_mask(92, 92, 46))
    d.text((128, 160), 'A', font=F(44, 800), fill=(255, 255, 255), anchor='mm')
    d.text((196, 118), 'Profe Andrés', font=F(38, 700), fill=(240, 241, 250))
    if typing_now(t): d.text((196, 166), 'escribiendo…', font=F(27, 500), fill=(150, 130, 255))
    else: d.text((196, 166), 'Autoescuela · en línea', font=F(27, 450), fill=(140, 146, 168))
    # iconos: cámara y teléfono, dibujados a mano
    d.rounded_rectangle((SW - 168, 146, SW - 128, 176), 7, outline=(150, 130, 255), width=4)
    d.polygon([(SW - 128, 156), (SW - 112, 147), (SW - 112, 175), (SW - 128, 166)], fill=(150, 130, 255))
    for k in range(3): d.ellipse((SW - 62, 140 + k * 15, SW - 52, 150 + k * 15), fill=(150, 130, 255))
    # caja de texto
    d.rectangle((0, 1446, SW, SH), fill=(18, 19, 29))
    d.rounded_rectangle((24, 1462, SW - 128, 1548), 43, fill=(30, 32, 46))
    txt, act = caja_texto(t)
    f = F(36, 450)
    if txt:
        vis = txt
        while f.getlength(vis) > SW - 220 and len(vis) > 1: vis = vis[1:]
        vis_words = vis.split(' ')
        cx = 56
        for w in vis_words:
            if isemo(w): e = emoji(w, 38); s.alpha_composite(e, (int(cx), 1486)); cx += 38 + f.getlength(' ')
            else: d.text((cx, 1505), w, font=f, fill=(240, 240, 250), anchor='lm'); cx += f.getlength(w + ' ')
        if (t * 2.5) % 1 < .6: d.line((cx - 4, 1484, cx - 4, 1526), fill=(150, 130, 255), width=3)
    else:
        d.text((56, 1505), 'Mensaje', font=f, fill=(110, 115, 135), anchor='lm')
    sb = grad(86, 86, *VIOL); s.paste(sb, (SW - 110, 1462), rrect_mask(86, 86, 43))
    d.polygon([(SW - 46, 1505), (SW - 82, 1486), (SW - 74, 1505), (SW - 82, 1524)], fill=(255, 255, 255))
    d.rounded_rectangle((SW / 2 - 110, SH - 22, SW / 2 + 110, SH - 13), 5, fill=(200, 200, 215))
    return s

def estado(d, t, hora=None):
    d.text((70, 48), hora or ('21:47' if t < 7.8 else '21:48'), font=F(30, 650), fill=(240, 240, 248), anchor='lm')
    d.rounded_rectangle((SW / 2 - 112, 18, SW / 2 + 112, 78), 30, fill=(0, 0, 0))
    for i in range(4): d.rounded_rectangle((SW - 190 + i * 13, 58 - 8 - i * 6, SW - 181 + i * 13, 60), 2, fill=(235, 235, 245))
    d.rounded_rectangle((SW - 120, 34, SW - 66, 62), 8, outline=(200, 200, 210), width=3)
    d.rounded_rectangle((SW - 115, 39, SW - 92, 57), 4, fill=(255, 200, 70))
    d.rectangle((SW - 64, 43, SW - 60, 53), fill=(200, 200, 210))

def screen_lock(t, reflejo):
    s = Image.new('RGBA', (SW, SH), (0, 0, 0, 255))
    # fondo de bloqueo: degradado profundo + reflejo de la calle en el cristal apagado
    bgl = grad(SW, SH, (10, 10, 24), (26, 14, 34)).convert('RGBA'); s.alpha_composite(bgl)
    r = reflejo.resize((SW, SH)).convert('RGBA'); r.putalpha(40); s.alpha_composite(r)
    d = ImageDraw.Draw(s); estado(d, t, '21:48')
    ap = eout((t - APAGA - .25) / .5)
    d.text((SW / 2, 330 - 20 * (1 - ap)), 'jueves, 31 de diciembre', font=F(34, 550), fill=(220, 220, 235, int(255 * ap)), anchor='mm')
    d.text((SW / 2, 470 - 20 * (1 - ap)), '21:48', font=F(200, 250), fill=(240, 240, 250, int(255 * ap)), anchor='mm')
    if t >= NOTI:
        tau = t - NOTI; p = eout(tau / .45); sc = spring(tau, .25, 8, 18)
        card = noti_card()
        cw, ch = card.size; c2 = card.resize((int(cw * sc), int(ch * sc)), Image.BILINEAR)
        c2.putalpha(c2.getchannel('A').point(lambda v: int(v * min(1, tau / .15))))
        s.alpha_composite(c2, (int((SW - c2.width) / 2), int(640 - 60 * (1 - p))))
        if tau > .7:
            k = chip('Chat inventado · norma real (DGT)', True); al = min(1, (tau - .7) / .3)
            k.putalpha(k.getchannel('A').point(lambda v: int(v * al))); s.alpha_composite(k, ((SW - k.width) // 2, 1080))
    d.rounded_rectangle((SW / 2 - 110, SH - 22, SW / 2 + 110, SH - 13), 5, fill=(200, 200, 215))
    return s
_card = None
def noti_card():
    global _card
    if _card: return _card
    w, h = SW - 60, 330
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); m = rrect_mask(w, h, 40)
    img.paste(Image.new('RGB', (w, h), (38, 40, 58)), (0, 0), m); d = ImageDraw.Draw(img)
    ic = grad(56, 56, *VIOL); img.paste(ic, (30, 28), rrect_mask(56, 56, 14))
    d.ellipse((44, 40, 72, 66), outline=(255, 255, 255), width=4)
    d.text((104, 56), 'Profe Andrés', font=F(30, 750), fill=(245, 245, 252), anchor='lm')
    d.text((w - 30, 56), 'ahora', font=F(26, 450), fill=(150, 155, 175), anchor='rm')
    f = F(44, 750); lines = wrap('Y tú, ¿lo has cogido alguna vez en un semáforo? Sé sincero 👇', f, 46, w - 70)
    draw_lines(img, 32, 104, lines, f, (255, 255, 255), 60, 46)
    _card = img; return img

# ---------------------------------------------------------------- rótulos sobre el plano
def pill(text, f, fill, fg, padx=46, pady=22, ang=0):
    tw = f.getlength(text); w, h = int(tw + 2 * padx), int(f.size * 1.25 + 2 * pady)
    img = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((30, 42, 30 + w, 42 + h), h // 2, fill=(0, 0, 0, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    g = grad(w, h, *fill); img.paste(g, (30, 30), rrect_mask(w, h, h // 2))
    hl = Image.new('RGBA', (w, h // 2), (255, 255, 255, 50)); img.alpha_composite(hl, (30, 30), ) if False else None
    d.text((30 + w / 2, 30 + h / 2), text, font=f, fill=fg, anchor='mm')
    return img.rotate(ang, Image.BICUBIC, expand=True)
BADGE6 = pill('−6 PUNTOS', F(92, 950), ((255, 74, 96), (205, 20, 52)), (255, 255, 255), ang=-7)
BADGE200 = pill('200 €', F(96, 950), ((255, 214, 80), (245, 160, 20)), (40, 22, 0), ang=6)

def hook_layer(frame, t):
    if t > 2.75: return
    p_in = eout((t + .3) / .3); p_out = ease((t - 2.4) / .35); al = p_in * (1 - p_out)
    if al <= 0: return
    y0 = int(300 - 40 * (1 - p_in) - 60 * p_out)
    box = (60, y0, 1020, y0 + 300)
    reg = frame.crop(box).filter(ImageFilter.GaussianBlur(22))
    dark = Image.new('RGB', reg.size, (8, 8, 16)); reg = Image.blend(reg, dark, .55)
    m = rrect_mask(box[2] - box[0], box[3] - box[1], 44).point(lambda v: int(v * al))
    frame.paste(reg, box[:2], m)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((540, y0 + 98), 'Ella no ve el problema.', font=F(68, 850), fill=(255, 255, 255, int(255 * al)), anchor='mm')
    sc = 1 + .08 * math.sin(min(1, max(0, (t - .55) / .3)) * math.pi)
    f2 = F(int(104 * sc), 950)
    d.text((540, y0 + 210), '¿Y tú?', font=f2, fill=(255, 200, 60, int(255 * al * ease((t - .45) / .2))), anchor='mm')
    frame.paste(lay, (0, 0), lay)

def badges(frame, t):
    for (img, t0, cx, cy) in [(BADGE6, B6, 520, 720), (BADGE200, B200, 640, 930)]:
        if t < t0 - .01: continue
        tau = t - t0; out = ease((t - BADGE_OUT) / .3)
        if out >= 1: continue
        sc = 1 + 1.3 * math.exp(-tau * 14) if tau < .5 else 1
        sc = max(sc, 1) * (1 - .25 * out) * (1 + .015 * math.sin(tau * 4))
        al = min(1, tau / .06) * (1 - out)
        im = img.resize((int(img.width * sc), int(img.height * sc)), Image.BILINEAR)
        if al < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * al)))
        frame.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2 - 260 * out)), im)

def sacudida(t):
    x = y = 0
    for t0, A in [(B6, 16), (B200, 12), (CLAX[0], 10), (CLAX[1], 10)]:
        if t >= t0: e = math.exp(-(t - t0) * 9) * A; x += e * math.sin((t - t0) * 60); y += e * math.cos((t - t0) * 47)
    if INI['t5'] <= t < INI['t5'] + .6:
        e = 1 - (t - INI['t5']) / .6; x += 7 * e * math.sin(t * 190); y += 3 * e * math.sin(t * 160)
    return x, y

GRAIN = [np.random.default_rng(i).normal(0, 1, (H, W, 1)).astype(np.float32) for i in range(6)]
_vy, _vx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .42 * (((_vx - 540) / 760) ** 2 + ((_vy - 900) / 1150) ** 2)).clip(.35, 1)[..., None].astype(np.float32)
del _vy, _vx

_bl = {}
def blend_cached(pair, g, key):
    q = round(g * 30) / 30
    if q <= 0: return pair[0]
    if q >= 1: return pair[1]
    k = (key, q)
    if k not in _bl: _bl.clear() if len(_bl) > 6 else None; _bl[k] = Image.blend(pair[0], pair[1], q)
    return _bl[k]

def cam(t):
    pp = eio((t - PULL[0]) / (PULL[1] - PULL[0]))
    pe = eio((t - NOTI) / 3.5)
    ps = 1.18 + (.95 - 1.18) * pp + .07 * pe
    pcy = 945 + (905 - 945) * pp - 20 * pe
    zf = 1.10 + (1.0 - 1.10) * pp + .03 * pe
    zi = 1.32 + (1.0 - 1.32) * pp + .05 * pe
    luz = .45 + .55 * pp
    ox, oy = 14 * math.sin(t * .5) + 8 * math.sin(t * 1.3), 9 * math.sin(t * .37 + 1)
    ang = -1.6 * (1 - pp) + .9 * math.sin(t * .6) * (.4 + .6 * pp)
    return ps, pcy, zf, zi, luz, ox, oy, ang

def frame(i):
    t = i / FPS
    g = ease((t - VERDE) / .25)
    ps, pcy, zf, zi, luz, ox, oy, ang = cam(t)
    sx, sy = sacudida(t)
    far = blend_cached(FAR, g, 'f')
    cw, ch = W / zf, H / zf; cx, cy = BW / 2 + ox, BH / 2 + oy
    fr = far.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H), Image.BILINEAR)
    if luz < 1: fr = Image.blend(Image.new('RGB', (W, H), (0, 0, 0)), fr, luz)
    fr = fr.convert('RGBA')
    inn = blend_cached(INT, g, 'i')
    cw, ch = W / zi, H / zi; cx, cy = BW / 2 + ox * 1.9 + sx * .5, BH / 2 + oy * 1.9 + sy * .5
    ii = inn.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H), Image.BILINEAR)
    fr.alpha_composite(ii)
    # destellos de largas del coche de atrás en el retrovisor
    fl = 0
    for c0 in CLAX: fl = max(fl, math.exp(-((t - c0 - .05) / .09) ** 2))
    if fl > .01:
        mx = (700 - cx) * zi + W / 2; my = (310 - cy) * zi + H / 2
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for dx in (-70, 70):
            for rr, a in [(60, 40), (30, 120), (14, 255)]:
                d.ellipse((mx + dx * zi - rr * zi, my - rr * zi, mx + dx * zi + rr * zi, my + rr * zi), fill=(255, 250, 235, int(a * fl)))
        L = L.filter(ImageFilter.GaussianBlur(6)); fr.alpha_composite(L)
    # móvil
    ph = BODY[0] if g <= 0 else (BODY[1] if g >= 1 else Image.blend(BODY[0], BODY[1], g))
    ph = ph.copy()
    if t < APAGA: scr = screen_chat(t)
    else:
        scr = screen_lock(t, fr.convert('RGB').filter(ImageFilter.GaussianBlur(20)))
        if t < APAGA + .18:  # pantalla se apaga: fundido a negro rápido y vuelve el bloqueo
            k = 1 - abs((t - APAGA) / .09 - 1); scr = Image.blend(scr, Image.new('RGBA', scr.size, (0, 0, 0, 255)), max(0, min(1, k)))
    if APAGA - .1 < t < APAGA:
        scr = Image.blend(scr, Image.new('RGBA', scr.size, (0, 0, 0, 255)), (t - APAGA + .1) / .1)
    ph.paste(scr, (SX, SY), SCR_M)
    # reflejo del cristal
    gl = Image.new('L', (PW, PH), 0); gd = ImageDraw.Draw(gl)
    gd.polygon([(PW * .55, 0), (PW, 0), (PW, PH * .30), (PW * .10, PH)], fill=10)
    ph.alpha_composite(Image.merge('RGBA', [Image.new('L', (PW, PH), 255)] * 3 + [Image.composite(gl, Image.new('L', (PW, PH), 0), SCR_M.resize((PW, PH)))]))
    sc = ps
    pr = ph.resize((int(PW * sc), int(PH * sc)), Image.BICUBIC).rotate(ang, Image.BICUBIC, expand=True)
    sh = SHADOW.resize((int(SHADOW.width * sc), int(SHADOW.height * sc)), Image.BILINEAR).rotate(ang, Image.BILINEAR, expand=True)
    px, py = 540 + sx, pcy + sy
    shl = Image.new('RGBA', sh.size, (0, 0, 0, 0)); shl.putalpha(sh.point(lambda v: int(v * .8)))
    fr.alpha_composite(shl, (int(px - sh.width / 2 + 18), int(py - sh.height / 2 + 46)))
    fr.alpha_composite(pr, (int(px - pr.width / 2), int(py - pr.height / 2)))
    fr = fr.convert('RGB')
    hook_layer(fr, t)
    badges(fr, t)
    a = np.asarray(fr).astype(np.float32)
    a = a * VIG + GRAIN[i % 6] * 4.5
    return np.clip(a, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    if sys.argv[1] == 'prueba':
        os.makedirs('/home/claude/w2t/prueba', exist_ok=True)
        for s in sys.argv[2:]:
            Image.fromarray(frame(int(float(s) * FPS))).save(f'/home/claude/w2t/prueba/{s}.png'); print(s, flush=True)
    else:
        a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(a, b):
            p.stdin.write(frame(i).tobytes())
            if i % 60 == 0: print(i, flush=True)
        p.stdin.close(); p.wait()
