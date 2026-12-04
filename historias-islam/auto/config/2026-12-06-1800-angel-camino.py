# Estilo Noche · POR INTERÉS vs POR ALLAH · "¿Sabes por qué un ángel esperó a un hombre en el camino?" (Sahih Muslim 2567)
# Explorar: los ángeles = «lo invisible en positivo» (regla de «Qué funciona») + amistad/convivencia (lo que mejor va en IG)
# + historia real del hadiz con gancho de curiosidad «¿Sabes por qué…?».
# Cada uno visita a un amigo que vive en otra casita. Uno solo va cuando necesita algo (bocadillos «¿ME HACES UN FAVOR?»):
# el hilo gris entre ellos se va apagando y la ventana del amigo también. El otro va sin motivo («¿QUÉ TAL ESTÁS?»): se tiende
# un lazo de luz entre los dos corazones y la ventana se enciende. Día 30: en el camino le esperan unas ALAS DE LUZ (el ángel,
# sin cuerpo ni rostro). «¿QUÉ LE VA A PREGUNTAR?» → «¿BUSCAS ALGO DE ÉL?» → «NO. SOLO LE QUIERO POR ALLAH» →
# «ALLAH TE AMA COMO TÚ LE AMAS A ÉL»: lluvia de luz, un corazón de luz grande baja a la tierra bajo él; el cielo se ilumina.
# Objetos nuevos: camino de piedras entre casitas, hilo gris que se deshilacha, corazón de luz enterrado (piezas.py, 6 dic).
# Uso: python3 2026-12-06-1800-angel-camino.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un ángel esperó a un hombre en el camino?",
         "Uno solo visita a su amigo cuando necesita algo.",
         "El otro va sin motivo. Solo a verle.",
         "Día diez.",
         "Día treinta. En el camino, alguien le espera.",
         "¿Qué le va a preguntar?",
         "Y le pregunta: ¿buscas algo de él?",
         "No. Solo le quiero por Allah.",
         "El Profeta, la paz sea con él, contó lo que le dijo el ángel: Allah te ama, como tú le amas a él.",
         "Visítale. Solo por Allah.",
         "¿A quién quieres tú por Allah? Mándaselo."]
PAUSAS = [0.4, 0.5, 0.8, 1.3, 0.6, 2.0, 0.5, 0.6, 0.5, 0.4, 0.8]
def SFX(s): return [dict(t=s[2] + 1.6, f=1320, dur=0.8, v=0.05), dict(t=s[4] + 1.4, f=990, dur=1.6, v=0.06),
                    dict(t=s[8] - 0.3, f=660, dur=2.2, v=0.08), dict(t=s[8] - 0.15, f=990, dur=2.2, v=0.06),
                    dict(t=s[8] + 4.0, f=1320, dur=1.2, v=0.04)]
GUION = os.path.join(HERE, "2026-12-06-1800-angel-camino.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, s2, t10, t30, tq, tpreg, tresp, thad, tfin, task = starts
tama = thad + 3.0          # «Allah te ama…»: momento de la luz
print("DUR", DUR, starts)

HXL, HXR = 120, 950          # casitas de los amigos
AFL, AFR = 245, 830          # amigos (de pie junto a su puerta)
LX0, LX1 = 450, 340          # visitante izquierdo: sale de LX0 y llega a LX1
RX0, RX1 = 640, 735          # visitante derecho
WX, WY = 760, GY - 330       # alas del ángel (día 30, en el camino)
RSTOP = 520                  # donde se para el de la derecha el día 30
TEAL = (130, 240, 232)
GRIS = (120, 116, 126)

def visita(t, a, x0, x1, dur=0.8):
    u = seg(t, a, a + dur)
    walking = 0 < u < 1
    return lerp(x0, x1, u), walking

def frame(t):
    luz = seg(t, tama - 0.4, tama + 2.0)
    bright = 0.08 + 0.06 * seg(t, s2 + 1.5, s2 + 3.0) + 0.06 * seg(t, t10 + 1.0, t10 + 2.2) + 0.08 * seg(t, t30 + 1.2, t30 + 2.4) + 0.72 * luz
    base, fg, d, glow, g = Z.base_frame(t, bright)
    Z.luna(d, g, 960, 640, alpha=255 * (1 - seg(t, tama - 0.5, tama + 0.8)))
    # ---------- camino y casitas ----------
    Z.camino_piedras(d, 300, 880, alpha=200)
    winL = 1.0 - 0.35 * seg(t, s1 + 1.6, s1 + 2.4) - 0.3 * seg(t, t10 + 1.0, t10 + 1.8) - 0.25 * seg(t, t30 + 0.6, t30 + 1.4)
    winR = 0.3 + 0.35 * seg(t, s2 + 1.6, s2 + 2.4) + 0.35 * seg(t, t10 + 1.2, t10 + 2.0)
    Z.casita(d, HXL, GY, k=3.0, ventana_luz=winL)
    Z.casita(d, HXR, GY, k=3.0, ventana_luz=winR)
    # ---------- bajo el suelo (solo el de la derecha: lo que no se ve) ----------
    Z.roots(d, 0.25 * seg(t, s2 + 2.0, s2 + 3.2) + 0.25 * seg(t, t10 + 1.2, t10 + 2.4) + 0.5 * seg(t, tama, tama + 2.4), x0=600)
    hk = seg(t, tama + 0.6, tama + 2.4)
    if hk > 0: Z.corazon_luz(d, g, 600, GY + 250, 30 + 40 * hk, alpha=255 * hk)
    # ---------- amigos ----------
    pfl = Z.lerp_pose(P["stand"], Z.MAYOR, seg(t, t10 + 1.0, t10 + 1.8))
    al_fl = 235 * seg(t, s1 + 0.6, s1 + 1.1) * (1 - 0.25 * seg(t, t30 + 0.6, t30 + 1.4))
    if al_fl > 0: Z.mini_figure(d, AFL, pfl, k=0.85, alpha=al_fl)
    pfr = Z.lerp_pose(P["stand"], P["joy"], seg(t, t10 + 1.4, t10 + 1.9) * (1 - seg(t, t10 + 3.0, t10 + 3.5)))
    al_fr = 235 * seg(t, s2 + 0.5, s2 + 1.0) * (1 - seg(t, t30 - 0.2, t30 + 0.3))
    if al_fr > 0: Z.mini_figure(d, AFR, pfr, k=0.85, alpha=al_fr)
    # ---------- visitante IZQUIERDO: por interés ----------
    vL = (s1 + 0.2, t10 + 0.1, t30 + 0.1)
    a = max([v for v in vL if v <= t] or [None]) if any(v <= t for v in vL) else None
    if a is None: xl, wl = LX0, False
    else: xl, wl = visita(t, a, LX0, LX1)
    pl = Z.walk_pose(t * 7, amp=0.9) if wl else Z.HABLA if a is not None and t > a + 0.8 else P["stand"]
    figure(d, xl, Z.espejo(pl) if a is not None else pl, alpha=int(255 * (1 - 0.3 * luz)))
    # hilo gris entre los dos (se va apagando)
    hg = seg(t, s1 + 1.2, s1 + 1.8) * (1 - 0.45 * seg(t, t10 + 1.0, t10 + 1.8) - 0.4 * seg(t, t30 + 0.8, t30 + 1.6))
    if hg > 0.02 and a is not None: Z.hilo_gris(d, AFL + 10, GY - 178, xl - 10, GY - 210, hg, t)
    msgsL = ((vL[0], "¿ME HACES UN FAVOR?"), (vL[1], "¿ME DEJAS EL COCHE?"), (vL[2], "¿ME AYUDAS OTRA VEZ?"))
    for i, (a_, txt) in enumerate(msgsL):
        b_ = (vL[i + 1] - 0.3) if i < 2 else tq + 0.2
        if a_ + 0.8 < t < b_:
            Z.bocadillo(d, 340, GY - 440, txt, alpha=255 * seg(t, a_ + 0.8, a_ + 1.1) * (1 - seg(t, b_ - 0.4, b_)) * (1 - 0.5 * seg(t, t30 + 1.4, t30 + 1.8)), size=24, cola=-1)
    # ---------- visitante DERECHO: por Allah ----------
    vR = (s2 + 0.1, t10 + 0.3)
    if t < vR[0]: xr, wr = RX0, False
    elif t < t30: xr, wr = visita(t, vR[0] if t < vR[1] else vR[1], RX0, RX1)
    else:   # día 30: sale de más atrás y se para ante el ángel
        xr, wr = visita(t, t30 + 0.1, 470, RSTOP, dur=1.3)
    ang = seg(t, t30 + 1.4, t30 + 2.6)
    if t >= tama: pr = Z.lerp_pose(P["stand"], P["joy"], seg(t, tama, tama + 0.6) * (1 - seg(t, tfin + 1.0, tfin + 1.6)))
    elif wr: pr = Z.walk_pose(t * 7, amp=0.9)
    elif t > tresp - 0.1 and t < thad + 0.5: pr = Z.CALMA
    elif t30 <= t: pr = P["stand"]
    elif t > vR[0] + 0.8: pr = Z.SALUDA if (vR[0] + 0.8 < t < vR[0] + 2.4 or vR[1] + 0.8 < t < vR[1] + 2.4) else P["stand"]
    else: pr = P["stand"]
    figure(d, xr, pr)
    # lazo de luz entre los corazones (se tiende y se refuerza)
    lz = seg(t, s2 + 1.2, s2 + 2.4)
    if lz > 0 and t < t30: Z.lazo(d, g, xr + 4, GY - 205, AFR - 4, GY - 178, lz, t, alpha=255 * (0.6 + 0.4 * seg(t, t10 + 1.2, t10 + 2.0)), alto=50)
    msgsR = ((vR[0] + 0.9, vR[1] - 0.3, "¿QUÉ TAL ESTÁS?"), (vR[1] + 0.9, t30 - 0.2, "¡TE ECHABA DE MENOS!"))
    for a_, b_, txt in msgsR:
        if a_ < t < b_:
            Z.bocadillo(d, 700, GY - 440, txt, alpha=255 * seg(t, a_, a_ + 0.3) * (1 - seg(t, b_ - 0.4, b_)), size=24, cola=-1, col=(170, 245, 238), borde=TEAL)
    # ---------- el ángel en el camino ----------
    wk = ang * (1 - 0.6 * seg(t, tfin - 0.6, tfin))
    Z.alas_luz(d, g, WX, WY, wk, t, alpha=235 * wk, tam=0.55)
    if tpreg - 0.1 < t < tresp - 0.1:
        Z.bocadillo(d, 640, 690, "¿BUSCAS ALGO DE ÉL?", alpha=255 * seg(t, tpreg - 0.1, tpreg + 0.2) * (1 - seg(t, tresp - 0.4, tresp - 0.1)),
                    size=26, cola=1, col=(170, 245, 238), borde=TEAL)
    if tresp < t < thad + 0.3:
        Z.bocadillo(d, 430, 690, "SOLO LE QUIERO POR ALLAH", alpha=255 * seg(t, tresp, tresp + 0.3) * (1 - seg(t, thad, thad + 0.3)), size=24, cola=1)
    if t > tama - 0.2:   # lluvia de luz del ángel sobre él
        for j in range(12):
            a0 = tama + j * 0.3
            if a0 < t < a0 + 1.1:
                u = seg(t, a0, a0 + 1.1)
                Z.gota(d, g, lerp(WX - 60, RSTOP - 60 + (j * 37) % 120, u) + 8 * math.sin(u * 5), lerp(WY + 20, GY + 60, u), r=7, alpha=230 * (1 - 0.4 * u))
        g.ellipse([RSTOP - 230, GY - 470, RSTOP + 230, GY + 30], fill=(80, 230, 225, int(80 * luz)))
        Z.corazon_luz(d, g, RSTOP, GY - 470, 26 * seg(t, tama, tama + 0.8), alpha=255 * seg(t, tama, tama + 0.8) * (1 - seg(t, tfin + 2.0, tfin + 2.6)))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "POR INTERÉS", "POR ALLAH", t10, t30, 46, lx=280, rx=760)
    Z.subs(d, t, [(-0.4, s1 - 0.15, "¿POR QUÉ LE ESPERÓ UN ÁNGEL?"), (s1, s2 - 0.1, "UNO SOLO VA CUANDO NECESITA ALGO"),
                  (s2, t10 - 0.1, "EL OTRO VA SIN MOTIVO. SOLO A VERLE"), (t30, tq - 0.1, "EN EL CAMINO, ALGUIEN LE ESPERA")])
    Z.pregunta(d, t, tq, tpreg - 0.1, "¿QUÉ LE VA A PREGUNTAR?")
    Z.fuente(d, t, thad, tfin, ["EL ÁNGEL LE DIJO:", "«ALLAH TE AMA", "COMO TÚ LE AMAS", "A ÉL»"], "SAHIH MUSLIM 2567")
    Z.final(d, t, tfin, "VISÍTALE.", "SOLO POR ALLAH.", task, "¿A QUIÉN QUIERES TÚ POR ALLAH?", "MÁNDASELO")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
