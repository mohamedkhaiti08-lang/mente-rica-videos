# Estilo Noche · HORÓSCOPO vs CONFÍA (en Allah) · "¿Sabes qué es una estrella fugaz… según el islam?"
# Fuentes: Sahih Muslim 2229a (las estrellas fugaces no se lanzan por la vida ni la muerte de nadie; los yinn intentan escuchar
# y lo poco que roban lo mezclan con mentiras) · Corán 67:5 (lámparas del cielo y proyectiles contra los demonios). Comprobadas en sunnah.com / quran.com.
# APUESTA SEGURA (domingo 27 dic, 12:00): la «amenaza invisible de noche» (sombras que suben a escuchar el cielo) + un objeto concreto
# (la estrella fugaz, el móvil con el horóscopo) + el «cielo y naturaleza» que más ha subido (lluvia 3.075 TikTok / 3.164 IG; sol y sombra 2.836 IG).
# Pasa una estrella fugaz: uno pide un deseo y abre el horóscopo; el otro dice «Subhanallah». Día 10: burbujas grises del horóscopo y humo debajo.
# «¿Y si esa estrella persiguiera a alguien?» → tres sombras suben a escuchar el cielo; el hadiz: las estrellas fugaces las alcanzan y se deshacen.
# Lo poco que roban cae mezclado con puntos grises (mentiras) en el móvil. Día 30: el cielo se ilumina sobre el que confía en Allah.
# Objetos nuevos (también en piezas.py): estrella_fugaz, sombra_cielo, mentiras_caen.
# Uso: python3 2026-12-27-1200-estrella-fugaz.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué es una estrella fugaz… según el islam?",
         "Pasa una. Uno pide un deseo… y mira su horóscopo.",
         "El otro dice: Subjanalá.",
         "Día diez. Se cree todo lo que le dice.",
         "¿Y si esa estrella… persiguiera a alguien?",
         "El Profeta, la paz sea con él, dijo: no caen por la vida ni por la muerte de nadie.",
         "Los demonios intentan escuchar el cielo… y les lanzan estrellas.",
         "Lo poco que roban… lo mezclan con mentiras.",
         "Día treinta. El futuro solo lo sabe Alá.",
         "¿Y tú? ¿Has pedido alguna vez un deseo a una estrella?"]
PAUSAS = [0.3, 0.35, 0.4, 0.3, 1.3, 0.3, 0.3, 0.45, 0.4, 1.3]
def SFX(s): return [dict(t=s[5] + 0.1, f=660, dur=2.0, v=0.07), dict(t=s[5] + 0.25, f=990, dur=2.0, v=0.05),
                    dict(t=s[6] + 2.0, f=1320, dur=1.0, v=0.045), dict(t=s[8] + 0.3, f=990, dur=1.6, v=0.05)]
GUION = os.path.join(HERE, "2026-12-27-1200-estrella-fugaz.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.06)
s0, s1, s2, t10, tq, th, th2, th3, t30, task = starts
tfin = t30 + 1.0
print("DUR", DUR, starts)

XL, XR = 255, 785
GRIS = (150, 144, 160)
SOMBRA_C = (104, 94, 128)

# ---------------- objetos nuevos ----------------
def estrella_fugaz(d, g, x0, y0, x1, y1, u, cola=0.38, r=9, col=(225, 255, 250), alpha=255):
    """Estrella fugaz que cruza de (x0, y0) a (x1, y1) (u 0..1) con estela que se apaga."""
    if u <= 0 or u >= 1.08 or alpha <= 0: return
    uh = min(u, 1.0); hx, hy = lerp(x0, x1, uh), lerp(y0, y1, uh)
    ut = max(0.0, u - cola); tx, ty = lerp(x0, x1, ut), lerp(y0, y1, ut)
    fade = alpha * (1 - seg(u, 0.92, 1.08))
    for j in range(12):
        a0, a1 = j / 12, (j + 1) / 12
        p0 = (lerp(tx, hx, a0), lerp(ty, hy, a0)); p1 = (lerp(tx, hx, a1), lerp(ty, hy, a1))
        d.line([(p0[0] * S, p0[1] * S), (p1[0] * S, p1[1] * S)], fill=col + (int(fade * a1 * 0.9),), width=int((1 + 5 * a1) * S))
    d.ellipse([(hx - r) * S, (hy - r) * S, (hx + r) * S, (hy + r) * S], fill=col + (int(fade),))
    g.ellipse([hx - 40, hy - 40, hx + 40, hy + 40], fill=(120, 245, 238, int(170 * fade / 255)))

def sombra_cielo(d, x, y, k, alpha, t, estira=0.0, seed=0, col=SOMBRA_C):
    """Sombra pequeña que sube por el cielo para escuchar (pies en y). estira 0..1 alarga el cuello hacia arriba (escucha)."""
    if alpha <= 0 or k <= 0: return
    a = int(alpha); rnd = random.Random(seed)
    for bx, by, rx, ry in [(0, -50, 46, 52), (-4, -120, 38, 50), (-6, -180 - 40 * estira, 28, 30 + 12 * estira)]:
        jx = 3 * math.sin(t * 3 + by + seed); jy = 3 * math.cos(t * 2.3 + bx + seed)
        d.ellipse([(x + (bx + jx - rx) * k) * S, (y + (by + jy - ry) * k) * S, (x + (bx + jx + rx) * k) * S, (y + (by + jy + ry) * k) * S], fill=col + (a,))
    for i in range(5):                                       # jirones de humo que cuelgan
        ph = (t * 0.6 + i / 5 + seed * 0.13) % 1
        px = x + (rnd.uniform(-30, 30) + 8 * math.sin(t * 2 + i)) * k; py = y + (10 + ph * 70) * k
        r = (12 - 6 * ph) * k
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=col + (int(a * 0.6 * (1 - ph)),))

def mentiras_caen(d, g, x0, y0, x1, y1, u, t, n=14, seed=5, col=GRIS, verdad=(150, 245, 238)):
    """Un punto de luz (lo que se robó) cae rodeado de muchos puntos grises (mentiras) hasta (x1, y1). u 0..1."""
    if u <= 0 or u >= 1.15: return
    rnd = random.Random(seed); uu = min(1.0, u); fade = 1 - seg(u, 1.0, 1.15)
    cx, cy = lerp(x0, x1, uu), lerp(y0, y1, uu) - 60 * math.sin(math.pi * uu)
    spread = 70 * (0.3 + 0.7 * min(1, uu * 2)) * (1 - 0.6 * seg(uu, 0.7, 1.0))
    for i in range(n):
        ang = rnd.uniform(0, 6.28) + t * 0.8; rr = rnd.uniform(0.35, 1.0) * spread
        px, py = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.8; r = rnd.uniform(6, 10)
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=col + (int(230 * fade),))
    d.ellipse([(cx - 7) * S, (cy - 7) * S, (cx + 7) * S, (cy + 7) * S], fill=verdad + (int(255 * fade),))
    g.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=verdad + (int(110 * fade),))

# ---------------- línea de tiempo ----------------
F0 = (0.15, 1.35, 1010, 610, 470, 790)                  # la estrella del gancho (primer segundo)
F1 = (s1 + 0.1, s1 + 1.2, 980, 640, 520, 800)          # «pasa una»
SOMBRAS = [(430, 0.0, 790, 1), (545, 0.35, 765, 2), (655, 0.7, 800, 3)]   # x, retraso, y final de los pies, semilla
GOLPES = [th + 0.4, th2 + 0.2, th2 + 1.4]               # cada estrella alcanza a una sombra
ORIG = [(1010, 600), (90, 610), (1000, 640)]
BOC = [(s1 + 2.0, t10 - 0.1, "HOY TENDRÁS SUERTE", 300, 770),
       (t10 + 0.2, tq - 0.1, "NO SALGAS EL LUNES", 300, 770),
       (t10 + 1.1, tq - 0.1, "CUIDADO CON TU AMIGO", 330, 690)]
CAIDA = (th3 + 0.2, th3 + 2.0)

def frame(t):
    luz = seg(t, th, th + 1.6) * (1 - 0.4 * seg(t, th3, th3 + 1)); fin = seg(t, t30, t30 + 1.8)
    bright = 0.04 + 0.12 * luz + 0.3 * fin
    base, fg, d, glow, g = Z.base_frame(t, bright)
    lay, dl = Z.new_layer()
    Z.luna(d, g, 170, 660, r=28, alpha=190)
    # ---------- estrellas fugaces ----------
    for a, b, x0, y0, x1, y1 in (F0, F1):
        estrella_fugaz(d, g, x0, y0, x1, y1, (t - a) / (b - a))
    if t10 + 0.6 < t < tq:                                     # otra que pasa el día 10
        estrella_fugaz(d, g, 1000, 600, 600, 760, (t - t10 - 0.6) / 0.9)
    # ---------- sombras que suben a escuchar ----------
    for i, (sx, dl_, sy, sd) in enumerate(SOMBRAS):
        rise = seg(t, tq + 0.2 + dl_, tq + 1.9 + dl_)
        if rise <= 0: continue
        hit = GOLPES[i]
        y = lerp(GY, sy, rise)
        al = 235 * (1 - seg(t, hit, hit + 0.35))
        sombra_cielo(dl, sx + 10 * math.sin(t * 1.3 + i), y, 0.62, al, t, estira=seg(t, tq + 1.9 + dl_, tq + 2.6 + dl_), seed=sd)
        ox, oy = ORIG[i]; hx, hy = sx, y - 150 * 0.62
        estrella_fugaz(d, g, ox, oy, hx, hy, (t - (hit - 0.75)) / 0.75, cola=0.4)
        Z.chispas(d, hx, hy, t, hit, dur=1.3, n=18, seed=10 + i)
    # ---------- lo que roban cae mezclado con mentiras en el móvil ----------
    mentiras_caen(d, g, 560, 760, XL + 34, GY - 272, (t - CAIDA[0]) / (CAIDA[1] - CAIDA[0]), t, n=20)
    # ---------- bajo el suelo ----------
    Z.humo_dentro(d, XL, 0.3 * seg(t, s1 + 2.2, t10) + 0.35 * seg(t, t10, tq) + 0.35 * seg(t, CAIDA[1] - 0.2, CAIDA[1] + 1.2), t)
    Z.roots(d, 0.25 * seg(t, s2 + 0.6, t10 + 1) + 0.25 * seg(t, t10 + 1, tq) + 0.5 * seg(t, t30, t30 + 2.4), x0=XR,
            col=tuple(int(lerp(a, b, max(luz, fin))) for a, b in zip(CREAM, (150, 245, 238))))
    # ---------- IZQUIERDA: pide un deseo y mira el horóscopo ----------
    deseo = seg(t, s1 + 0.9, s1 + 1.3) * (1 - seg(t, s1 + 1.9, s1 + 2.3))
    movk = seg(t, s1 + 1.9, s1 + 2.4)
    pl = Z.lerp_pose(P["stand"], Z.CALMA, deseo)
    pl = Z.lerp_pose(pl, Z.PHONE, movk)
    if t > CAIDA[1]: pl = Z.lerp_pose(pl, Z.lerp_pose(Z.PHONE, Z.MAYOR, 0.5), seg(t, CAIDA[1], CAIDA[1] + 1.2))
    gris = 0.25 * seg(t, t10, tq) + 0.3 * seg(t, CAIDA[1], CAIDA[1] + 1.2)
    figure(d, XL, pl, col=tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, (118, 116, 128))))
    if movk > 0.5:
        ph = Z.PHONE["rh"]; Z.movil(d, g, XL + ph[0] + 4, GY + ph[1] + 10, alpha=255 * (1 - 0.35 * seg(t, CAIDA[1], CAIDA[1] + 1)))
    for a, b, txt, bx, by in BOC:
        al = 255 * seg(t, a, a + 0.3) * (1 - seg(t, b - 0.3, b))
        if al > 0: Z.bocadillo(d, bx, by, txt, alpha=al, size=22, col=(200, 196, 210), cola=-1, borde=GRIS)
    # ---------- DERECHA: mira al cielo y dice Subhanallah ----------
    mira = seg(t, s1 + 0.3, s1 + 0.9)
    pr = Z.lerp_pose(P["stand"], Z.MIRA_ARRIBA, mira)
    if t > s2 + 0.2: pr = Z.lerp_pose(pr, Z.espejo(Z.DUA), seg(t, s2 + 0.2, s2 + 0.8) * (1 - seg(t, t30, t30 + 0.8)))
    if t > t30: pr = Z.lerp_pose(pr, Z.MANOS_CIELO, seg(t, t30, t30 + 0.8))
    figure(d, XR, pr, col=tuple(int(lerp(a, b, 0.45 * max(luz, fin))) for a, b in zip(CREAM, (205, 255, 250))))
    Z.palabras_suben(d, g, "SUBHANALLAH", XR, GY - 400, seg(t, s2 + 0.5, s2 + 2.6) * (1 - seg(t, s2 + 2.8, s2 + 3.3)), t, size=28)
    if fin > 0:
        Z.haz_estrella(g, W / 2, 190, XR - 170, XR + 170, t, alpha=255 * fin)
        for i, (px, h) in enumerate(((XR - 120, 64), (XR + 110, 52), (XR - 185, 40))):
            Z.planta(d, g, px, h, vida=seg(t, t30 + 0.8 + 0.4 * i, t30 + 1.8 + 0.4 * i), t=t, luz=fin)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, min(255, la), "HORÓSCOPO", "CONFÍA", t10, t30, 46, lx=XL, rx=XR)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ ES UNA ESTRELLA FUGAZ", W / 2, 505, 38, al, track=0.22); spaced(d, "SEGÚN EL ISLAM?", W / 2, 570, 38, al, track=0.22)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO PIDE UN DESEO"), (s2, t10 - 0.1, "EL OTRO DICE «SUBHANALLAH»"),
                  (t10, tq - 0.1, "SE CREE TODO LO QUE LE DICE"), (th3, t30 - 0.1, "Y LO MEZCLAN CON MENTIRAS")])
    Z.pregunta(d, t, tq, th - 0.05, "¿Y SI PERSIGUIERA A ALGUIEN?")
    Z.fuente(d, t, th + 0.1, th3, ["«NO SE LANZAN POR LA", "MUERTE NI POR LA VIDA", "DE NADIE»"], "SAHIH MUSLIM 2229 · CORÁN 67:5", ref_t=2.2)
    Z.final(d, t, tfin, "EL FUTURO", "SOLO LO SABE ALLAH.", task, "¿HAS PEDIDO ALGUNA VEZ", "UN DESEO A UNA ESTRELLA?")
    return Z.finish(base, fg, glow, bright, over=lay)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
