# Estilo Noche · LO GRABA vs EN SECRETO · "El día que el sol queme… ¿quién tendrá sombra?" (Sahih al-Bujari 1423)
# Explorar: «el Día del Juicio» (la tarjeta 1.372 y las balanzas 1.544 funcionan) con otra metáfora: EL SOL Y LA SOMBRA, y la
# tentación de enseñar lo que das (redes sociales, gancho que entiende también quien no es musulmán).
# Los dos ayudan a la misma persona (sentada en medio). Uno lo graba con el móvil: «me gusta» que suben y un contador que crece
# (DÍA 1 → 10 → 30). El otro da con la derecha y esconde la izquierda: nadie lo ve, pero bajo el suelo se le acumulan granos de luz.
# «EL DÍA DEL JUICIO»: el cielo se vuelve de brasa, un SOL enorme baja muy cerca, ondas de calor, sudor; el móvil cae y el contador
# se queda en 0. «¿QUIÉN TENDRÁ SOMBRA?» → giro: un DOSEL DE LUZ con sombra fresca aparece solo sobre el que dio en secreto.
# Final: «¿Sabes quiénes son los otros seis? Escribe uno abajo» (comentarios).
# Objetos nuevos (en piezas.py): sol del Juicio, ondas de calor, dosel de sombra, contador de likes.
# Uso: python3 2026-12-07-1800-sombra-secreto.py salida.mp4 [t1 t2 ... para fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
import noche as N
from noche import S, W, H, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["El día que el sol queme… ¿quién tendrá sombra?",
         "Uno ayuda… y lo graba para subirlo.",
         "El otro da con la derecha… y esconde la izquierda.",
         "Día diez. Día treinta. A uno le llueven los «me gusta».",
         "Y llega el Día del Juicio. El sol, muy cerca.",
         "¿Quién tendrá sombra?",
         "El Profeta, la paz sea con él, dijo: siete tendrán la sombra de Allah, el día que no habrá otra sombra.",
         "Uno de ellos: quien da en secreto, tanto que su izquierda no sabe lo que da su derecha.",
         "Da. Que no se entere ni tu izquierda.",
         "¿Sabes quiénes son los otros seis? Escribe uno abajo."]
PAUSAS = [0.35, 0.4, 0.45, 0.45, 0.5, 1.6, 0.35, 0.6, 0.45, 0.8]
def SFX(s): return [dict(t=s[2] + 1.0, f=1320, dur=0.8, v=0.05), dict(t=s[7] - 0.2, f=660, dur=2.0, v=0.08), dict(t=s[7] - 0.05, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-07-1800-sombra-secreto.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, s3, tj, tq, thad, tgiro, tfin, task = starts
t10 = s3; t30 = s3 + 0.3 * (ends[3] - s3)
print("DUR", DUR, starts)

XL, XR, XN = 210, 860, 470           # graba / en secreto / la persona que recibe (sentada)
HN = (XN + 44, GY - 150)             # manos de la persona que recibe
GRABA = dict(P["stand"]); GRABA.update(le=(14, -236), lh=(40, -270), re=(50, -212), rh=(104, -200))        # móvil en (x+40, GY-292), da con la otra
SECRETO = dict(P["stand"]); SECRETO.update(le=(-50, -212), lh=(-104, -200), re=(22, -204), rh=(8, -160))   # da con una mano y recoge la otra
SECRETO0 = dict(P["stand"]); SECRETO0.update(re=(22, -204), rh=(8, -160))
SOL = dict(P["stand"]); SOL.update(re=(30, -252), rh=(8, -306), head=(6, -294))                            # se tapa del sol
GENTE = (178, 174, 186)
# entregas: (t, quién) → la moneda vuela de su mano a las manos del que recibe
DL = [s1 + 0.6, t10 + 0.2, t30 + 0.3]
DR = [s2 + 0.3, t10 + 0.5, t30 + 0.6]
TEAL = (150, 240, 232)
_warm = None
def warm_sky():
    global _warm
    if _warm is None:
        y = np.arange(H, dtype=np.float32)[:, None, None] / GY
        top, hor = np.array([70, 26, 22], np.float32), np.array([200, 96, 44], np.float32)
        _warm = (top * (1 - np.clip(y, 0, 1)) + hor * np.clip(y, 0, 1)) * np.ones((1, W, 1), np.float32)
        _warm[GY:] = 0
    return _warm

def likes_n(t):
    n = 37 * seg(t, s1 + 1.6, s1 + 2.6) + 1203 * seg(t, t10 + 0.6, t30) + 11160 * seg(t, t30 + 0.6, tj - 0.2)
    return n * (1 - seg(t, tj + 1.2, tj + 2.2))

def frame(t):
    bright = 0.1 + 0.85 * seg(t, tgiro + 0.4, tgiro + 2.6)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    hk = seg(t, tj, tj + 1.6) * (1 - 0.75 * seg(t, tgiro + 0.3, tgiro + 2.4))
    if hk > 0:
        m = np.zeros((H, 1, 1), np.float32); m[:GY] = 1
        base = base * (1 - 0.85 * hk * m) + warm_sky() * 0.85 * hk
    under, du = Z.new_layer()
    if t < tj + 1.0: Z.luna(d, g, 930, 250, alpha=170 * (1 - seg(t, tj, tj + 1.0)))
    # ---------- bajo el suelo ----------
    gk = sum(0.2 * seg(t, a + 0.9, a + 1.8) for a in DR) + 0.4 * seg(t, tgiro + 0.4, tgiro + 2.2)
    Z.granos(d, g, XR, gk, t)
    Z.roots(d, 0.7 * seg(t, tgiro + 0.5, tgiro + 2.6), x0=XR)
    Z.grietas(d, XL, seg(t, tj + 1.5, tj + 3.5), seed=4, col=(170, 90, 60))
    # ---------- el que recibe (sentado en medio) ----------
    na = 255 * (1 - seg(t, tj, tj + 0.9))
    if na > 0: figure(d, XN, Z.SENTADO_DUA, col=GENTE, alpha=int(na))
    # ---------- sol y calor ----------
    sk = seg(t, tj + 0.2, tj + 2.0)
    Z.sol_juicio(d, g, 540, lerp(520, 760, sk), 92, sk * (1 - 0.55 * seg(t, tgiro + 0.2, tgiro + 1.6) - 0.35 * seg(t, tfin - 0.5, tfin + 0.5)), t)
    Z.ondas_calor(d, 40, 1040, seg(t, tj + 1.0, tj + 2.4) * (1 - 0.6 * seg(t, tgiro + 0.6, tgiro + 2.4)), t)
    # ---------- dosel de sombra ----------
    dk = 0.25 * seg(t, thad + 2.6, thad + 3.6) + 0.75 * seg(t, tgiro + 0.1, tgiro + 1.2)
    Z.dosel_sombra(d, g, XR, GY - 400, dk, t, w=330)
    Z.anillos(d, XR, GY - 400, t, tgiro + 0.2, 2.4)
    # ---------- IZQUIERDA: lo graba ----------
    if t < tj:
        pl = GRABA
    else:
        pl = Z.lerp_pose(GRABA, SOL, seg(t, tj + 1.0, tj + 1.6))
    figure(d, XL, pl, alpha=int(255 - 70 * seg(t, tgiro + 0.8, tgiro + 2.2)))
    ph = (XL + pl["lh"][0], GY + pl["lh"][1] - 22)
    if t < tj + 0.8:
        Z.movil(d, g, ph[0], ph[1])
        if int(t * 2) % 2 == 0: d.ellipse([(ph[0] + 4) * S, (ph[1] - 16) * S, (ph[0] + 10) * S, (ph[1] - 10) * S], fill=(240, 80, 80, 255))
    else:   # el móvil cae al suelo y se apaga
        u = seg(t, tj + 0.8, tj + 1.5); fx, fy = ph[0] + 30 * u, lerp(ph[1], GY - 10, u * u)
        d.rounded_rectangle([(fx - 13) * S, (fy - 22) * S, (fx + 13) * S, (fy + 22) * S], radius=4 * S, fill=(40, 44, 54, int(255 * (1 - seg(t, tj + 2.5, tj + 3.5)))),
                            outline=CREAM + (int(200 * (1 - seg(t, tj + 2.5, tj + 3.5))),), width=int(2 * S))
    Z.likes(d, g, ph[0], ph[1] - 10, t, seg(t, s1 + 1.4, s1 + 2.0) * (1 - seg(t, tj - 0.3, tj + 0.4)))
    ca = 255 * seg(t, s1 + 1.4, s1 + 1.8) * (1 - seg(t, tj + 2.4, tj + 3.2))
    Z.contador_likes(d, g, XL + 40, 700, likes_n(t), alpha=ca)
    if s1 + 1.2 < t < s1 + 2.2:
        spaced(d, "SUBIENDO…", XL + 40, 760, 24, 230 * seg(t, s1 + 1.2, s1 + 1.4) * (1 - seg(t, s1 + 1.9, s1 + 2.2)), bold=False, col=(200, 210, 230))
    if t > tj + 1.4: Z.gotas_sudor(d, XL + 30, GY - 320, t, alpha=230 * (1 - seg(t, tfin, tfin + 1)))
    # ---------- DERECHA: en secreto ----------
    give_r = max([seg(t, a - 0.3, a) * (1 - seg(t, a + 0.7, a + 1.0)) for a in DR])
    if t < tj: pr = Z.lerp_pose(SECRETO0, SECRETO, give_r)
    elif t < tgiro + 0.6: pr = Z.lerp_pose(SECRETO0, SOL, seg(t, tj + 1.0, tj + 1.6))
    else: pr = Z.lerp_pose(Z.lerp_pose(SOL, P["stand"], seg(t, tgiro + 0.6, tgiro + 1.2)), P["joy"], seg(t, tgiro + 1.6, tgiro + 2.2) * (1 - seg(t, tfin + 0.5, tfin + 1.2)))
    figure(d, XR, pr)
    if tj + 1.4 < t < tgiro + 0.8: Z.gotas_sudor(d, XR + 30, GY - 320, t, alpha=230 * (1 - seg(t, tgiro + 0.3, tgiro + 0.8)))
    if t > tgiro: g.ellipse([XR - 150, GY - 380, XR + 150, GY + 20], fill=(80, 230, 225, int(80 * seg(t, tgiro + 0.4, tgiro + 2))))
    # ---------- monedas ----------
    for lst, x0, y0 in ((DL, XL + 104, GY - 200), (DR, XR - 104, GY - 200)):
        for a in lst:
            u = seg(t, a, a + 0.8)
            if 0 < u < 1: Z.moneda_luz(d, g, lerp(x0, HN[0], u), lerp(y0, HN[1], u) - 50 * math.sin(math.pi * u), r=13)
    for a in DR:        # la del secreto deja además una luz que baja bajo su suelo
        u = seg(t, a + 0.9, a + 1.8)
        if 0 < u < 1: Z.semilla(d, g, XR, lerp(GY + 10, GY + 200, u), alpha=255 * (1 - u), r=10)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0:
        days = ("DÍA 1", "DÍA 10", "DÍA 30") if t < tj else (" ", " ", " ")
        Z.labels(d, t, la, "LO GRABA", "EN SECRETO", t10, t30, 46, lx=255, rx=760, days=days)
        if t >= tj: spaced(d, "EL DÍA DEL JUICIO", W / 2, 400, Z.fit("EL DÍA DEL JUICIO", 40, 700), la * seg(t, tj, tj + 0.5), col=(255, 210, 170))
    Z.subs(d, t, [(-0.4, 2.0, "EL DÍA QUE EL SOL QUEME…"), (2.0, s1 - 0.1, "¿QUIÉN TENDRÁ SOMBRA?"), (s1, s2 - 0.1, "UNO AYUDA… Y LO GRABA"),
                  (s2, t10 - 0.1, "EL OTRO DA Y ESCONDE LA OTRA MANO"), (t30, tj - 0.1, "A UNO LE LLUEVEN LOS «ME GUSTA»"),
                  (tj + 1.6, tq - 0.1, "EL SOL, MUY CERCA")])
    Z.pregunta(d, t, tq, thad, "¿QUIÉN TENDRÁ SOMBRA?")
    if thad <= t < tfin:
        al = 255 * seg(t, thad, thad + 0.5) * (1 - seg(t, tfin - 0.4, tfin))
        l1 = ["«SIETE TENDRÁN LA SOMBRA", "DE ALLAH EL DÍA QUE NO", "HABRÁ OTRA SOMBRA…»"]
        l2 = ["«…QUIEN DA EN SECRETO, TANTO", "QUE SU IZQUIERDA NO SABE", "LO QUE DA SU DERECHA»"]
        sz = min(Z.fit(l, 46, 760) for l in l1 + l2)
        for i, ln in enumerate(l1): spaced(d, ln, W / 2, 255 + 56 * i, sz, al * seg(t, thad + 0.7 * i, thad + 0.7 * i + 0.5) * (1 - 0.45 * seg(t, tgiro, tgiro + 0.5)), bold=False)
        for i, ln in enumerate(l2): spaced(d, ln, W / 2, 425 + 56 * i, sz, al * seg(t, tgiro + 0.6 * i, tgiro + 0.6 * i + 0.5), col=TEAL)
        spaced(d, "SAHIH AL-BUJARI 1423", W / 2, 600, 30, al * 0.85 * seg(t, thad + 2.2, thad + 2.7), bold=False, col=(225, 225, 215))
    Z.final(d, t, tfin, "DA.", "QUE NO SE ENTERE NI TU IZQUIERDA.", task, "¿SABES QUIÉNES SON LOS OTROS SEIS?", "ESCRIBE UNO ABAJO")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
