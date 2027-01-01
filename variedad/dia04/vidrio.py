# Halal día 4: texto escrito con el dedo en un cristal empañado, de noche, con lluvia fuera.
# Uso: python3 vidrio.py prep            -> prepara capas en /home/claude/w4/cache
#      python3 vidrio.py A B salida.mp4   -> renderiza los fotogramas [A, B)
#      python3 vidrio.py frame T out.png  -> un fotograma suelto (segundos)
import sys, os, pickle, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *

CACHE = '/home/claude/w4/cache'
M = 110                      # margen del fondo para paralaje
BW, BH = W + 2 * M, H + 2 * M
rng0 = np.random.default_rng(4)

def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def eo(x): x = np.clip(x, 0, 1); return 1 - (1 - x) ** 3
def gblur(a, s): return cv2.GaussianBlur(a, (0, 0), s)

# ---------------------------------------------------------------- fondo de calle desenfocado
def disco(r, rim=0.35, soft=2.5):
    n = int(r * 2 + soft * 4 + 4); c = n / 2
    y, x = np.mgrid[0:n, 0:n]; d = np.hypot(x - c, y - c)
    a = np.clip((r - d) / soft, 0, 1)
    ring = 1 + rim * ss((d - r * 0.55) / (r * 0.45))           # bokeh con borde algo más brillante
    tex = 1 + 0.06 * gblur(rng0.normal(0, 1, (n, n)).astype(np.float32), r * .15)
    return (a * ring * tex).astype(np.float32)

def pega(img, spr, cx, cy, col, g=1.0):
    h, w = spr.shape; x0 = int(cx - w / 2); y0 = int(cy - h / 2)
    xa, ya = max(0, x0), max(0, y0); xb, yb = min(img.shape[1], x0 + w), min(img.shape[0], y0 + h)
    if xb <= xa or yb <= ya: return
    s = spr[ya - y0:yb - y0, xa - x0:xb - x0]
    img[ya:yb, xa:xb] += (g * s)[..., None] * np.array(col, np.float32)

def fondo():
    y = np.linspace(0, 1, BH)[:, None, None]
    bg = (np.array([.010, .016, .036]) * (1 - y) + np.array([.018, .040, .052]) * y) * np.ones((BH, BW, 3))
    bg = bg.astype(np.float32)
    # edificios: bloques oscuros con ventanas cálidas, todo muy desenfocado
    ed = np.zeros_like(bg)
    for x0, x1, top in [(-50, 330, 380), (300, 640, 250), (610, 980, 430), (950, 1400, 300)]:
        ed[top:1300, max(0, x0):x1] = [.020, .026, .040]
        for wy in range(top + 60, 1240, 95):
            for wx in range(max(0, x0) + 30, x1 - 40, 85):
                if rng0.random() < .33:
                    c = [.55, .33, .12] if rng0.random() < .75 else [.30, .40, .50]
                    ed[wy:wy + 46, wx:wx + 34] = np.array(c) * rng0.uniform(.25, .7)
    bg = bg * .4 + gblur(ed, 14) + bg * .6 * 0
    bg += np.array([.012, .02, .03], np.float32)
    # farolas y luces de tiendas (bokeh)
    luces = []
    for _ in range(34):
        cx, cy = rng0.uniform(-40, BW + 40), rng0.uniform(150, 1500)
        r = rng0.uniform(26, 120) * (0.6 + 0.6 * cy / 1500)
        t = rng0.random()
        col = [1.0, .58, .22] if t < .55 else ([.35, .75, 1.0] if t < .72 else ([1.0, .22, .18] if t < .84 else [.95, .92, .85]))
        luces.append((cx, cy, r, col, rng0.uniform(.10, .55)))
    for cx, cy, r, col, g in luces:
        pega(bg, disco(r), cx, cy, col, g)
    # calle mojada: reflejos alargados en vertical bajo las luces
    refl = np.zeros_like(bg)
    for cx, cy, r, col, g in luces:
        if cy > 700: pega(refl, disco(r * .7), cx, 2 * 1500 - cy + 120, col, g * .6)
    refl = cv2.GaussianBlur(refl, (0, 0), sigmaX=10, sigmaY=70)
    yy = np.linspace(0, 1, BH)[:, None, None]
    bg += refl * ss((yy - .70) / .1)
    bg[int(BH * .74):] *= .9
    return bg

def niebla_tex():
    """Densidad del vaho: ruido multiescala + micro-gotitas de condensación."""
    n = np.zeros((H, W), np.float32)
    for s, a in [(90, .55), (30, .3), (8, .15)]:
        n += a * gblur(rng0.normal(0, 1, (H, W)).astype(np.float32), s) * s ** .5 / 4
    n = (n - n.mean()) / (n.std() + 1e-6)
    dens = np.clip(.93 + .05 * n, .8, 1.0)
    # más vaho hacia abajo y en los bordes (aire caliente de la habitación)
    yy, xx = np.mgrid[0:H, 0:W]
    dens = np.clip(dens + .04 * ((yy / H) ** 2) + .04 * (np.abs(xx / W - .5) * 2) ** 3, 0, 1)
    micro = np.zeros((H, W), np.float32)
    k = 90000
    xs, ys = rng0.integers(0, W, k), rng0.integers(0, H, k)
    micro[ys, xs] = rng0.uniform(.3, 1, k)
    micro = gblur(micro, .9) * 3
    return dens.astype(np.float32), np.clip(micro, 0, 1).astype(np.float32)

def gotas_fuera():
    """Gotas de lluvia en la cara exterior del cristal (se ven al limpiar el vaho)."""
    D = np.zeros((H, W), np.float32); S = np.zeros((H, W), np.float32)
    for _ in range(2600):
        x, y = rng0.uniform(0, W), rng0.uniform(0, H); r = rng0.choice([2, 3, 4, 5, 7, 10], p=[.3, .25, .2, .12, .09, .04])
        ry = r * rng0.uniform(1, 1.35)
        cv2.ellipse(D, (int(x), int(y)), (int(r), int(ry)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        cv2.circle(S, (int(x - r * .35), int(y - ry * .4)), max(1, int(r * .28)), 1.0, -1, cv2.LINE_AA)
    return gblur(D, .8), gblur(S, .7)

# ---------------------------------------------------------------- textos
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def fuente(k, sz):
    f = ImageFont.truetype(FONT_DEDO if k == 'dedo' else FONT_GOTA, sz)
    try: f.set_variation_by_axes([700 if k == 'dedo' else 900])
    except Exception: pass
    return f

def mascara_texto(e):
    k, sz = e['k'], e['sz']
    lineas = e['t'].split('\n')
    while True:
        f = fuente(k, sz); fb = ImageFont.truetype(FB, int(sz * .82))
        def ancho(s): return sum((fb if ch in '→↓' else f).getlength(ch) for ch in s)
        if max(ancho(l) for l in lineas) <= 840 or sz < 40: break
        sz = int(sz * .95)
    lh = int(sz * (1.08 if k == 'dedo' else 1.18))
    img = Image.new('L', (W, H)); d = ImageDraw.Draw(img)
    y0 = e['y'] - lh * len(lineas) / 2
    cajas = []
    for i, l in enumerate(lineas):
        x = (W - ancho(l)) / 2; yb = y0 + i * lh
        x_ini = x
        for ch in l:
            ff = fb if ch in '→↓' else f
            dy = (sz * .12) if ch in '→↓' else 0
            d.text((x, yb + dy), ch, font=ff, fill=255)
            x += ff.getlength(ch)
        cajas.append((x_ini, x, yb, yb + lh))
    m = np.asarray(img, np.float32) / 255
    if k == 'dedo':   # trazo de dedo: más grueso, puntas redondas y borde algo irregular
        g = max(2, sz * .012)
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(g) * 2 + 1,) * 2))
        m = gblur(m, 1.5 + sz * .01)
        nz = gblur(rng0.normal(0, 1, (H, W)).astype(np.float32), 2.5) * 2
        m = ss((m - .42 + .05 * nz) / .16)
    return m.astype(np.float32), cajas, sz

def prep_elementos():
    els = []
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for e in E:
        m, cajas, sz = mascara_texto(e)
        ys, xs = np.nonzero(m > .02)
        y0, y1, x0, x1 = max(0, ys.min() - 40), min(H, ys.max() + 40), max(0, xs.min() - 40), min(W, xs.max() + 40)
        mc = m[y0:y1, x0:x1].copy()
        # campo de avance de escritura: línea a línea, de izquierda a derecha, con oscilación vertical de trazo
        R = np.full(mc.shape, 9.0, np.float32)
        n = len(cajas)
        for i, (a, b, ya, yb) in enumerate(cajas):
            sel = (yy[y0:y1, x0:x1] >= ya - sz * .35) & (yy[y0:y1, x0:x1] < yb + sz * .2)
            r = (i + (xx[y0:y1, x0:x1] - a) / max(1, b - a)) / n
            r += .004 * np.sin(yy[y0:y1, x0:x1] / (sz * .09))
            R = np.where(sel & (R > 8), r, R)
        el = dict(e=e, m=mc, R=R, box=(y0, y1, x0, x1), sz=sz, nl=n, anch=max(b - a for a, b, _, _ in cajas))
        rg = np.random.default_rng(abs(hash(e['id'])) % 2**32)
        if e['k'] == 'gotas':   # gotitas de condensación que forman las letras
            pts = []
            cand = np.argwhere(mc > .5); rg.shuffle(cand)
            ocup = np.zeros(mc.shape, bool)
            for (py, px) in cand:
                if ocup[py, px]: continue
                r = rg.choice([3, 4, 5, 6.2, 7.5], p=[.25, .3, .25, .14, .06]) * sz / 100
                pts.append((px + x0, py + y0, r, R[py, px]))
                cv2.circle(ocup.view(np.uint8), (int(px), int(py)), int(r * 1.05 + 1), 1, -1)
                ocup = ocup.view(bool)
            el['beads'] = np.array(pts, np.float32)
        else:                   # gotas que escurren desde la parte baja de algunas letras
            cols = np.nonzero(mc.max(0) > .5)[0]
            nd = 1 if sz < 120 else (2 if sz < 200 else 3)
            gotas = []
            for c in rg.choice(cols, nd, replace=False):
                fy = np.nonzero(mc[:, c] > .5)[0].max()
                L = rg.uniform(.25, .55) * sz
                gotas.append((c + x0, fy + y0, L, R[fy, c], rg.uniform(.35, .9), rg.uniform(.6, .9) * sz * .045 + 2))
            el['drips'] = gotas
        els.append(el)
    return els

def prep():
    os.makedirs(CACHE, exist_ok=True)
    bg = fondo()
    fog = gblur(bg, 38)
    dens, micro = niebla_tex()
    D, S = gotas_fuera()
    np.savez(CACHE + '/capas.npz', bg=bg, fog=fog, dens=dens, micro=micro, D=D, S=S)
    with open(CACHE + '/els.pkl', 'wb') as f: pickle.dump(prep_elementos(), f)
    print('prep ok')

# ---------------------------------------------------------------- animación
def progreso(el, t):
    e = el['e']; return ss((t - e['a']) / e['d']) * 1.0 if t < e['a'] + e['d'] else 1.0

def vaho_factor(t, tv, dist):
    """0 = despejado intacto, 1 = vuelto a empañar por el aliento que llega desde abajo."""
    if t < tv: return None
    r = 1800 * eo((t - tv) / .75)
    return np.clip((r - dist) / 260, 0, 1)

class Escena:
    def __init__(s):
        z = np.load(CACHE + '/capas.npz')
        s.bg, s.fog, s.dens, s.micro, s.D, s.S = [z[k] for k in ['bg', 'fog', 'dens', 'micro', 'D', 'S']]
        with open(CACHE + '/els.pkl', 'rb') as f: s.els = pickle.load(f)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        s.dist = np.hypot(xx - 540, (yy - 2150) * .8)     # el aliento llega desde abajo
        s.yy, s.xx = yy, xx
        s.faro = disco(95, .25, 4); s.faro2 = disco(190, .15, 8); s.piloto = disco(60, .3, 3)
        rg = np.random.default_rng(9)
        s.lluvia = [(rg.uniform(0, BW), rg.uniform(0, BH), rg.uniform(1500, 2300), rg.uniform(14, 40), rg.uniform(.3, 1)) for _ in range(170)]
        # chorros de agua por fuera del cristal (se ven a través del texto despejado)
        s.chorros_fuera = [(rg.uniform(60, W - 60), rg.uniform(-2, DUR), rg.uniform(90, 260), rg.uniform(3, 6)) for _ in range(26)]
        # chorros que lavan la frase de la estrella
        s.lava = [(x, LAVA + i * .13 + rg.uniform(0, .08), rg.uniform(14, 24), rg.uniform(900, 1000)) for i, x in enumerate(np.linspace(190, 890, 8) + rg.uniform(-30, 30, 8))]
        s.grano = [rg.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]

    def vida(s, e, t):
        """Multiplicador del despejado de un elemento: 1 vivo, 0 empañado (deja un fantasma muy leve)."""
        if t < e['fin']: return 1.0
        if e['borra'] == 'lava': return 0.0
        return None

    def fondo(s, t):
        ox = M + 70 * np.sin(t * .11) - 20 * t / DUR * 3; oy = M + 30 * np.sin(t * .17 + 1)
        ox, oy = int(np.clip(ox, 0, 2 * M)), int(np.clip(oy, 0, 2 * M))
        bg = s.bg[oy:oy + H, ox:ox + W].copy(); fog = s.fog[oy:oy + H, ox:ox + W].copy()
        # lluvia cayendo fuera, iluminada por las farolas
        ll = np.zeros((H // 2, W // 2), np.float32)
        for x, y, v, L, g in s.lluvia:
            yy = (y + v * t) % (BH + 200) - 100 - oy
            xx = x - ox + .12 * (yy)
            cv2.line(ll, (int(xx / 2), int(yy / 2)), (int((xx - .12 * L) / 2), int((yy - L) / 2)), g, 1, cv2.LINE_AA)
        ll = cv2.resize(gblur(ll, .6), (W, H))
        lum = gblur(bg.mean(2), 20)
        bg += (ll * np.clip(lum * 5, .08, 1.2))[..., None] * np.array([.9, .9, 1.0]) * .5
        # coche que pasa: faros cálidos que cruzan de izquierda a derecha
        a, b = COCHE; k = (t - a) / (b - a)
        if -0.1 < k < 1.1:
            cx = -250 + 1600 * ss(k); g = np.sin(np.pi * np.clip(k, 0, 1)) ** .7
            for dx in (0, 150):
                pega(bg, s.faro, cx - dx, 1560, [1.0, .78, .45], 1.3 * g)
                pega(fog, s.faro2, cx - dx, 1560, [1.0, .70, .38], .55 * g)
            pega(bg, s.piloto, cx - 480, 1570, [1, .15, .1], .6 * g)
        # relámpago lejano
        fl = 0.0
        for dt, a_ in [(0, 1), (.13, .6), (.33, .35)]:
            q = t - TRUENO - dt
            if 0 <= q < .4: fl += a_ * np.exp(-q / .06)
        if fl > 0:
            cielo = np.clip(1.3 - s.yy / 1000, 0, 1)[..., None]
            bg += fl * .5 * cielo * np.array([.55, .65, 1.0], np.float32)
            fog += fl * .32 * cielo * np.array([.55, .65, 1.0], np.float32)
        return bg, fog, fl

    def render(s, t):
        bg, fog, flash = s.fondo(t)
        C = np.zeros((H, W), np.float32)              # 1 = cristal despejado
        ghost = np.zeros((H, W), np.float32)
        hi = np.zeros((H, W), np.float32)              # brillos especulares sueltos
        warm = np.zeros((H, W), np.float32)            # gotas que brillan en cálido
        for el in s.els:
            e = el['e']
            if t < e['a'] - .05: continue
            y0, y1, x0, x1 = el['box']; sl = (slice(y0, y1), slice(x0, x1))
            p = progreso(el, t)
            vf = None
            if t >= e['fin'] and e['borra'] == 'vaho':
                vf = vaho_factor(t, e['fin'], s.dist[sl])
                if vf.min() >= 1 and t > e['fin'] + 4: continue
            if e['k'] == 'dedo':
                edge = 30.0 / max(1.0, el['anch'] * el['nl'])
                rev = np.clip((p * (1 + edge) - el['R']) / edge, 0, 1)
                m = el['m'] * rev
                if e['borra'] == 'lava' and t > LAVA + .25:
                    k = ss((t - LAVA - .25) / (e['fin'] - LAVA - .25))
                    m = cv2.blur(np.roll(m, int(70 * k), 0), (1, 1 + int(60 * k))) * (1 - k) ** 1.5
                    if t >= e['fin']: m = m * 0
                if vf is not None:
                    ghost[sl] = np.maximum(ghost[sl], m * vf * .07 * np.exp(-(t - e['fin']) / 3))
                    m = m * (1 - vf)
                C[sl] = np.maximum(C[sl], m)
                # gotas que escurren desde las letras
                for (gx, gy, L, r0, vel, w) in el['drips']:
                    ts = e['a'] + e['d'] * min(1, r0) + .25
                    if t < ts: continue
                    q = t - ts
                    y = gy + L * (1 - np.exp(-q * vel)) + 6 * np.sin(q * 3) * np.exp(-q)   # avanza a tirones y se frena
                    lay = np.zeros((y1 - y0 + 400, x1 - x0), np.float32)
                    gx_, gy_, yl = int(gx - x0), int(gy - y0), int(y - y0)
                    if e['borra'] == 'lava' and t > LAVA + .25:
                        yl += int(500 * (t - LAVA - .25) ** 2)
                    cv2.line(lay, (gx_, gy_), (gx_ + int(3 * np.sin(yl * .05)), yl), 1.0, max(2, int(w)), cv2.LINE_AA)
                    cv2.circle(lay, (gx_ + int(3 * np.sin(yl * .05)), yl), int(w * 1.15 + 2), 1.0, -1, cv2.LINE_AA)
                    yy1 = min(H, y0 + lay.shape[0]); lay = lay[:yy1 - y0]
                    if vf is not None:
                        vv = vaho_factor(t, e['fin'], s.dist[y0:yy1, x0:x1]); lay = lay * (1 - vv)
                    if e['borra'] == 'lava' and t >= e['fin']: lay *= 0
                    C[y0:yy1, x0:x1] = np.maximum(C[y0:yy1, x0:x1], lay)
            else:
                bd = el['beads']
                lay = np.zeros((y1 - y0 + 500, x1 - x0), np.float32); sp = np.zeros_like(lay)
                drop = 0
                if e['borra'] == 'lava' and t > LAVA + .35:
                    drop = (t - LAVA - .35)
                for (bx, by, r, rr) in bd:
                    tb = e['a'] + e['d'] * rr
                    if t < tb: continue
                    g = eo((t - tb) / .18) * (1 + .15 * np.exp(-(t - tb) / .08) * np.sin((t - tb) * 40))
                    rad = r * g
                    yb = by - y0 + (drop * drop * 380 * (0.6 + (r % 1.7) / 2) if drop else 0)
                    if yb > lay.shape[0] - 5: continue
                    cv2.circle(lay, (int(bx - x0), int(yb)), max(1, int(round(rad))), 1.0, -1, cv2.LINE_AA)
                    cv2.circle(sp, (int(bx - x0), int(yb)), max(1, int(round(rad))), .55, -1, cv2.LINE_AA)
                    cv2.circle(sp, (int(bx - x0 - rad * .35), int(yb - rad * .4)), max(1, int(rad * .32)), 1.0, -1, cv2.LINE_AA)
                yy1 = min(H, y0 + lay.shape[0]); lay = lay[:yy1 - y0]; sp = sp[:yy1 - y0]
                if vf is not None:
                    vv = vaho_factor(t, e['fin'], s.dist[y0:yy1, x0:x1]); lay = lay * (1 - vv); sp = sp * (1 - vv)
                if drop: fd = max(0., 1 - drop / .55) ** 1.5; lay *= fd; sp *= fd
                if e['borra'] == 'lava' and t >= e['fin']: lay *= 0; sp *= 0
                C[y0:yy1, x0:x1] = np.maximum(C[y0:yy1, x0:x1], lay * .92)
                hi[y0:yy1, x0:x1] = np.maximum(hi[y0:yy1, x0:x1], sp)
                if e['id'] == 'cree':
                    warm[y0:yy1, x0:x1] = np.maximum(warm[y0:yy1, x0:x1], lay)
        # chorros que lavan la frase de la estrella (siguen despejados hasta el siguiente vaho)
        tv = [v for v in VAHOS if v > LAVA][0]
        for (x, t0, w, sp_) in s.lava:
            if t < t0: continue
            q = t - t0; yh = 960 + sp_ * q * q * .9 + 120 * q
            lay = np.zeros((H, 80), np.float32)
            pts = np.array([[40 + 6 * np.sin(yy * .021 + x) , yy] for yy in np.arange(960, min(yh, H + 40), 12)], np.int32)
            if len(pts) > 1: cv2.polylines(lay, [pts], False, 1.0, int(w), cv2.LINE_AA)
            cv2.circle(lay, (40, int(min(yh, H + 40))), int(w * .75), 1.0, -1, cv2.LINE_AA)
            xs = int(x) - 40; a_, b_ = max(0, xs), min(W, xs + 80)
            lay = lay[:, a_ - xs:b_ - xs]
            if t >= tv: lay = lay * (1 - vaho_factor(t, tv, s.dist[:, a_:b_]))
            C[:, a_:b_] = np.maximum(C[:, a_:b_], lay)
        # vaho: niebla algo más densa y clara justo después del aliento
        extra = 0.0
        for v in VAHOS:
            if v <= t < v + 2.2:
                q = t - v; r = 1800 * eo(q / .75)
                extra = np.maximum(extra, .10 * np.exp(-q / .9) * ss(1 - np.abs(s.dist - r + 300) / 900) + .05 * np.exp(-q / 1.2) * (s.dist < r))
        # ---- composición
        Cb = gblur(C, 1.2)
        dens = np.clip(s.dens + (extra if np.ndim(extra) else 0) - ghost, 0, 1)
        fogc = fog * .6 + np.array([.102, .120, .140], np.float32) * (1 + .35 * flash)
        fogc = fogc * (.9 + .25 * s.micro[..., None]) + (extra[..., None] * .5 if np.ndim(extra) else 0)
        # gotas por fuera del cristal
        cl = bg * (1 - .35 * s.D[..., None]) + gblur(bg, 4) * 1.9 * s.D[..., None] * .5 + s.S[..., None] * np.clip(gblur(bg.mean(2), 15) * 4, .05, .8)[..., None] * .8
        # chorros de agua por fuera
        ch = np.zeros((H, W), np.float32)
        for (x, t0, L, w) in s.chorros_fuera:
            q = (t - t0) % 7.0; y = -80 + 340 * q * q * .5 + 90 * q
            if y - L > H: continue
            cv2.line(ch, (int(x), int(y - L)), (int(x + 4 * np.sin(y * .01)), int(y)), 1.0, int(w), cv2.LINE_AA)
            cv2.circle(ch, (int(x + 4 * np.sin(y * .01)), int(y)), int(w * .9 + 1), 1.0, -1, cv2.LINE_AA)
        ch = gblur(ch, 1)
        cl = cl * (1 - .25 * ch[..., None]) + ch[..., None] * np.clip(gblur(bg.mean(2), 12) * 3, .04, .6)[..., None]
        a = (Cb * dens)[..., None] if False else (1 - dens * (1 - Cb))[..., None]
        img = fogc * (1 - a) + cl * a
        # bordes mojados de los trazos y gotas: luz desde arriba a la izquierda
        gx = cv2.Sobel(Cb, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Cb, cv2.CV_32F, 0, 1, ksize=3)
        lit = np.clip(-(gx * .6 + gy * .8), 0, 3); sh = np.clip(gx * .6 + gy * .8, 0, 3)
        luz = np.clip(gblur(bg.mean(2), 25) * 2.5 + .12 + .5 * flash, 0, 1.4)
        img += (lit * .22 * luz)[..., None] * np.array([.95, .97, 1.0])
        img *= (1 - .28 * np.clip(sh, 0, 1))[..., None]
        img += (hi * (.45 + .6 * luz))[..., None] * np.array([1, 1, 1])
        a_, b_ = COCHE; kc = np.sin(np.pi * np.clip((t - a_) / (b_ - a_), 0, 1))
        if kc > 0:
            img += (warm * (.25 * kc))[..., None] * np.array([1.0, .62, .25])
            img += (lit * warm * .6 * kc)[..., None] * np.array([1.0, .7, .35])
        return img

    def acabado(s, img, t, fi):
        # cámara: acercamiento lento y pulso de mano
        sc = 1.025 + .035 * t / DUR
        dx = 3.5 * np.sin(t * 1.3) + 2 * np.sin(t * 2.9 + 1); dy = 3 * np.sin(t * 1.1 + 2) + 2 * np.sin(t * 2.3)
        Mx = np.float32([[sc, 0, (1 - sc) * W / 2 + dx], [0, sc, (1 - sc) * H / 2 + dy]])
        img = cv2.warpAffine(img, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # halo suave de las luces
        img += gblur(np.clip(img - .5, 0, None), 18) * .35
        # tono: curva filmica, sombras frías
        img = img / (1 + .55 * img) * 1.55
        img = np.clip(img, 0, 1) ** (1 / 2.1)
        img[..., 2] += .012; img[..., 0] -= .004
        yy, xx = s.yy / H - .5, s.xx / W - .5
        vig = 1 - .42 * ss((np.hypot(xx * 1.1, yy) - .25) / .5)
        img *= vig[..., None]
        g = cv2.resize(s.grano[fi % 6], (W, H), interpolation=cv2.INTER_LINEAR)
        img += (g * .018)[..., None]
        return np.clip(img * 255 + .5, 0, 255).astype(np.uint8)

def main():
    if sys.argv[1] == 'prep': prep(); return
    sc = Escena()
    if sys.argv[1] == 'frame':
        t = float(sys.argv[2]); fi = int(t * FPS)
        out = sc.acabado(sc.render(t), t, fi)
        cv2.imwrite(sys.argv[3], cv2.cvtColor(out, cv2.COLOR_RGB2BGR)); return
    A, B, dst = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    for fi in range(A, B):
        t = fi / FPS
        p.stdin.write(sc.acabado(sc.render(t), t, fi).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__': main()
