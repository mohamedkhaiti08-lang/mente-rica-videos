# Estilo Noche · DUERME vs PIDE · "¿Sabes por qué un musulmán se levanta a las cuatro?" (Sahih al-Bujari 1145)
# Apuesta segura: «lo invisible en casa y de noche» con un OBJETO concreto (despertador + reloj 04:00) y gancho «¿Sabes por qué…?».
# Dos casas de noche y un barrio de casitas en medio; un reloj digital marca 03:59 → 04:00. Suena la alarma: uno la apaga y sigue
# durmiendo; el otro se levanta, hace el wudu en el lavabo y levanta las manos: su dua sube como una luz. Día 10: todas las ventanas
# del barrio se apagan… menos una. «¿PARA QUÉ, SI NADIE LE VE?» → giro: el cielo se abre en rayos de luz y aparece el hadiz
# «¿Quién Me llama, para que le responda? ¿Quién Me pide, para que le dé?» (sin representar a Allah: solo texto y luz). Día 30:
# sus duas, estrellas guardadas en el cielo y granos de luz bajo el suelo; el otro sigue dormido. Lema «PIDE. ÉL PREGUNTA CADA NOCHE.».
# Objetos nuevos (en piezas.py): reloj_digital, rayos_cielo, ventanas_barrio.
# Uso: python3 2026-12-14-1200-ultimo-tercio.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán se levanta a las cuatro?",
         "Suena la alarma. Uno la apaga, y sigue durmiendo.",
         "El otro se levanta, hace el wudu, y levanta las manos.",
         "Día diez. Todas las ventanas, apagadas… menos una.",
         "¿Para qué, si nadie le ve?",
         "El Profeta, la paz sea con él, dijo: en el último tercio de cada noche, nuestro Señor dice: ¿quién Me llama, para que le responda? ¿Quién Me pide, para que le dé?",
         "Día treinta. Uno, dormido. El otro, treinta noches pidiendo.",
         "Pide. Él pregunta cada noche.",
         "¿Qué le pedirías tú esta noche? Escríbelo."]
PAUSAS = [0.3, 0.3, 0.4, 0.3, 2.0, 0.4, 0.4, 0.35, 1.0]
def SFX(s): return ([dict(t=s[0] + 1.6, f=880, dur=1.0, v=0.04)] +
                    [dict(t=s[1] + 0.05 + 0.22 * i, f=1320, dur=0.18, v=0.035) for i in range(4)] +
                    [dict(t=s[5] + 0.2, f=660, dur=2.0, v=0.07), dict(t=s[5] + 0.35, f=990, dur=2.0, v=0.05),
                     dict(t=s[6] + 0.2, f=990, dur=1.4, v=0.05)])
GUION = os.path.join(HERE, "2026-12-14-1200-ultimo-tercio.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.12)
s0, s1, s2, t10, tq, thad, t30, tfin, task = starts
print("DUR", DUR, starts)

LH0, LH1 = 40, 400          # casa izquierda
RH0, RH1 = 680, 1040        # casa derecha
LB0, LB1 = 70, 330          # cama izquierda (almohada a la izquierda)
RB0, RB1 = 740, 960         # cama derecha (almohada a la derecha)
CASITAS = [470, 540, 610]
XL_ALARM, XR_ALARM = 368, 708
XDUA = 820; XLAVA = 890; LAVX = 968

def frame(t):
    bright = 0.05 + 0.04 * seg(t, s2, s2 + 2) + 0.45 * seg(t, thad, thad + 2.5) + 0.4 * seg(t, t30, t30 + 2.0)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    Z.luna(d, g, 900, 660, alpha=200 * (1 - seg(t, thad, thad + 1.5)))
    # ---------- cielo que se abre (giro) ----------
    rk = seg(t, thad + 0.2, thad + 2.2)
    Z.rayos_cielo(d, g, 540, 250, rk * (1 - 0.35 * seg(t, t30, t30 + 1)), t, x0=-40, x1=1120, yb=GY)
    # ---------- casas, ventanas y barrio ----------
    Z.casa(d, LH0, LH1, wall_h=360, roof_h=130)
    Z.casa(d, RH0, RH1, wall_h=360, roof_h=130)
    off = [seg(t, t10 + 0.3 + 0.35 * i, t10 + 0.6 + 0.35 * i) for i in range(4)]
    Z.ventanas_barrio(d, g, CASITAS, off[1:], t, k=0.85)
    Z.ventana(d, g, 200, GY - 300, 0.9 * (1 - off[0]))
    Z.ventana(d, g, 735, GY - 300, 0.35 + 0.65 * seg(t, s2, s2 + 0.6))
    # reloj digital
    ca = 255 * (1 - seg(t, thad - 0.3, thad + 0.2)) + 255 * seg(t, t30, t30 + 0.5) * (1 - seg(t, tfin - 0.3, tfin))
    mm = 59 if t < s0 + 1.6 else (0 if t < t10 else (0 if t < thad else 0))
    hh = 3 if t < s0 + 1.6 else 4
    if t10 <= t < t10 + 0.4: hh, mm = 3, 59
    Z.reloj_digital(d, g, 540, 735, hh, mm, t, alpha=min(255, ca), size=54)
    if s0 + 1.6 <= t < s0 + 2.4: Z.anillos(d, 540, 735, t, s0 + 1.6, 0.8, rmax=110)
    # ---------- bajo el suelo ----------
    rg = 0.25 * seg(t, s2 + 2.4, s2 + 3.6) + 0.3 * seg(t, t10 + 0.5, t10 + 2.0) + 0.45 * seg(t, t30, t30 + 2.0)
    Z.roots(d, rg, x0=XDUA)
    Z.granos(d, g, XDUA, 0.25 * seg(t, t10, t10 + 2) + 0.75 * seg(t, t30, t30 + 2.5), t, seed=14, col=(150, 245, 238))
    # ---------- IZQUIERDA: duerme ----------
    yl = Z.cama(d, LB0, LB1, almohada="l")
    Z.tumbar(d, LB1 - 20, 1, yl, lado=-1, escala=0.78, alpha=int(255 - 60 * seg(t, thad, thad + 1.5)))
    Z.manta(d, 170, LB1 - 6, yl)
    Z.zzz(d, 90, GY - 140, t, alpha=200)
    suena_l = seg(t, s1, s1 + 0.1) * (1 - seg(t, s1 + 1.4, s1 + 1.6))
    Z.despertador(d, XL_ALARM, GY - 34, t, suena=suena_l)
    # ---------- DERECHA: se levanta y pide ----------
    up = seg(t, s2, s2 + 0.7)
    ba = 255 * (1 - seg(t, s2 + 0.2, s2 + 1.0))
    if ba > 0:
        yr = Z.cama(d, RB0, RB1, almohada="r", alpha=ba)
        if up < 0.5:
            Z.tumbar(d, RB0 + 20, 1, yr, lado=1, escala=0.78, alpha=255 * (1 - up * 2))
            Z.manta(d, RB0 + 20, RB1 - 120, yr, alpha=255 * (1 - up * 2))
    if t < s2: Z.zzz(d, 930, GY - 140, t, alpha=200)
    suena_r = seg(t, s1, s1 + 0.1) * (1 - seg(t, s2 - 0.2, s2))
    Z.despertador(d, XR_ALARM, GY - 34, t, suena=suena_r, alpha=255 * (1 - seg(t, s2 + 0.2, s2 + 0.8)))
    la_ = 255 * seg(t, s2 + 0.3, s2 + 0.9)
    Z.lavabo(d, g, LAVX, t, agua=seg(t, s2 + 0.8, s2 + 1.0) * (1 - seg(t, s2 + 2.0, s2 + 2.2)), alpha=la_)
    Z.alfombra(d, g, XDUA - 110, XDUA + 70, alpha=255 * seg(t, s2 + 1.8, s2 + 2.4),
               luz=0.4 * seg(t, s2 + 2.4, s2 + 3.0) + 0.6 * seg(t, thad, thad + 1.5))
    rezo = (t10 + 0.3, t10 + 2.6)
    k_suj = math.sin(math.pi * seg(t, *rezo)) if rezo[0] < t < rezo[1] else 0
    if up >= 0.5:
        if t < s2 + 0.8:
            xr, pr = XLAVA, P["stand"]
        elif t < s2 + 2.0:
            xr, pr = XLAVA, Z.lerp_pose(P["stand"], Z.COGE_AGUA, seg(t, s2 + 0.8, s2 + 1.1))
            for i in range(3):
                ph = (t * 1.6 + i / 3) % 1
                Z.gota(d, g, XLAVA + 96 + 8 * i, GY - 175 + 70 * ph, r=6, alpha=220 * (1 - ph))
        elif t < s2 + 2.4:
            u = seg(t, s2 + 2.0, s2 + 2.4); xr = lerp(XLAVA, XDUA, u); pr = Z.walk_pose(u * 6)
        elif k_suj > 0:
            xr, pr = XDUA, Z.a_sujud(min(1, k_suj * 1.6), izquierda=False)
        elif t > t30 + 1.0:
            xr, pr = XDUA, Z.lerp_pose(Z.DUA, P["joy"], seg(t, t30 + 1.0, t30 + 1.6) * (1 - seg(t, tfin + 0.5, tfin + 1.2)))
        else:
            xr, pr = XDUA, Z.lerp_pose(P["stand"], Z.DUA, seg(t, s2 + 2.4, s2 + 2.8))
        figure(d, xr, pr, alpha=int(255 * min(1, (up - 0.5) * 2)))
    # duas que suben: orbes y estrellas que se quedan en el cielo
    hx, hy = XDUA + 66, GY - 256
    Z.orbe(d, g, t, s2 + 2.7, 1.8, hx, hy, 540, 260)
    Z.orbe(d, g, t, t10 + 2.7, 1.6, hx, hy, 540, 260)
    Z.orbe(d, g, t, tq + 0.4, 1.6, hx, hy, 540, 260)
    stars = [(650, 170), (730, 250), (800, 150), (880, 230), (690, 290), (950, 160), (770, 290), (1010, 250), (850, 290), (620, 250)]
    for i, (sx, sy) in enumerate(stars):
        t0 = thad + 1.2 + 0.55 * i if i < 5 else t30 + 0.3 + 0.3 * (i - 5)
        Z.estrella_sube(d, g, t, t0, hx, hy, sx, sy, dur=1.4, r=10)
    if t > t30:
        Z.destellos(d, g, XDUA, GY - 420, GY - 40, t, seg(t, t30, t30 + 1.0), seed=8, col=(170, 250, 240))
        g.ellipse([XDUA - 170, GY - 440, XDUA + 170, GY + 30], fill=(80, 230, 225, int(80 * seg(t, t30, t30 + 2.0))))
    Z.anillos(d, XDUA, GY - 160, t, t30 + 0.2, 2.4)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad)) + 255 * seg(t, t30, t30 + 0.4) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, la, "DUERME", "PIDE", t10, t30, 46, lx=220, rx=840)
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿POR QUÉ SE LEVANTA A LAS 4?"),
                  (s1, s2 - 0.1, "SUENA LA ALARMA… Y SIGUE DURMIENDO"), (s2, t10 - 0.1, "EL OTRO SE LEVANTA… Y PIDE"),
                  (t10, tq - 0.1, "TODAS LAS VENTANAS APAGADAS… MENOS UNA"),
                  (t30, tfin - 0.1, "UNO, DORMIDO. EL OTRO, 30 NOCHES PIDIENDO")])
    Z.pregunta(d, t, tq, thad - 0.1, "¿PARA QUÉ, SI NADIE LE VE?")
    Z.fuente(d, t, thad, t30, ["«¿QUIÉN ME LLAMA,", "PARA QUE LE RESPONDA?", "¿QUIÉN ME PIDE,", "PARA QUE LE DÉ?»"], "SAHIH AL-BUJARI 1145")
    Z.final(d, t, tfin, "PIDE.", "ÉL PREGUNTA CADA NOCHE.", task, "¿QUÉ LE PEDIRÍAS", "TÚ ESTA NOCHE?")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
