# Estilo Noche · SOLO PARA ÉL vs POR SU AMIGO · "¿Sabes qué pasa cuando pides por alguien… sin que lo sepa?" (Sahih Muslim 2732)
# Explorar: «lo invisible en positivo» (los ángeles, aún sin probar según «Qué funciona») + relación/amistad (IG premia convivencia:
# sonrisa 1.196 IG). Los dos levantan las manos de noche. Uno pide solo para él: su luz sube y le vuelve (granos bajo el suelo).
# El otro pide por su amigo, que lo está pasando mal (burbuja con el amigo bajo una nube): su luz vuela a la burbuja y la nube
# se va (día 10 menos, día 30 el amigo salta de alegría)… pero bajo sus pies no hay nada. «¿QUIÉN HA RECIBIDO MÁS?» →
# giro «Mira detrás de él»: aparecen unas ALAS DE LUZ (el ángel, sin cuerpo ni rostro) que dicen «AMÍN… Y PARA TI LO MISMO»
# y una lluvia de luz le cae a él: bajo el suelo, el doble de granos y raíces; el cielo se ilumina.
# Objetos nuevos: alas de luz del ángel, burbuja del amigo con nube y lluvia. Piezas en noche/piezas.py (30 nov).
# Uso: python3 2026-12-02-1800-angel-amin.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, pose_mix, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué pasa cuando pides por alguien… sin que lo sepa?",
         "Los dos levantan las manos, de noche.",
         "Uno pide solo para él.",
         "El otro pide por su amigo, que lo está pasando mal.",
         "Día diez.",
         "Día treinta.",
         "¿Quién ha recibido más?",
         "Mira detrás de él.",
         "El Profeta, la paz sea con él, dijo: quien pide por su hermano en su ausencia, el ángel dice: amín, y para ti lo mismo.",
         "Pide por él. El ángel dice amín.",
         "¿Por quién vas a pedir esta noche? Escribe su inicial."]
PAUSAS = [0.3, 0.35, 0.4, 0.6, 1.0, 0.9, 1.6, 1.7, 0.4, 0.4, 0.8]
def SFX(s): return [dict(t=s[3] + 1.6, f=1320, dur=0.8, v=0.05), dict(t=s[4] + 1.0, f=1320, dur=0.8, v=0.05),
                    dict(t=s[7] + 0.2, f=660, dur=2.2, v=0.08), dict(t=s[7] + 0.35, f=990, dur=2.2, v=0.06),
                    dict(t=s[7] + 1.4, f=1320, dur=1.2, v=0.04)]
GUION = os.path.join(HERE, "2026-12-02-1800-angel-amin.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, s2, s3, t10, t30, tq, tgiro, thad, tfin, task = starts
print("DUR", DUR, starts)

FL, FR = 230, 640                    # figuras
BX, BY, BR = 860, 745, 90            # burbuja del amigo
TEAL = (130, 240, 232)
HL = (FL + 66, GY - 256); HR = (FR + 66, GY - 256)   # manos (pose DUA)

def luz_vuela(d, g, t, t0, x0, y0, x1, y1, dur=1.3, alto=160, r=9, n=3, col=(150, 245, 238)):
    """Unas luces que salen de (x0, y0) y vuelan en arco hasta (x1, y1)."""
    for j in range(n):
        a = t0 + j * 0.22
        if a < t < a + dur:
            u = seg(t, a, a + dur)
            Z.gota(d, g, lerp(x0, x1, u) + 10 * math.sin(u * 7 + j), lerp(y0, y1, u) - alto * math.sin(math.pi * u), r=r, col=col, alpha=240)

def frame(t):
    giro = seg(t, tgiro, tgiro + 1.2)
    bright = 0.08 + 0.05 * seg(t, s3 + 1.5, s3 + 3.0) + 0.05 * seg(t, t10 + 1.0, t10 + 2.5) + 0.82 * seg(t, tgiro + 0.8, tgiro + 3.4)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    Z.luna(d, g, 110, 650, alpha=255 * (1 - seg(t, tgiro + 0.8, tgiro + 3.0)))
    # momentos de dua (noche 1, día 10, día 30)
    duaL = (s2 - 0.1, t10 + 0.05, t30 + 0.05)
    duaR = (s3 + 0.0, t10 + 0.2, t30 + 0.2)
    # ---------- bajo el suelo ----------
    kl = 0.18 * seg(t, s2 + 1.6, s2 + 2.4) + 0.16 * seg(t, t10 + 1.5, t10 + 2.2) + 0.16 * seg(t, t30 + 1.5, t30 + 2.2)
    Z.granos(d, g, FL + 20, kl, t, seed=12)
    kr = seg(t, tgiro + 1.6, tgiro + 4.0)
    Z.granos(d, g, FR + 30, kr, t, seed=31, col=(150, 245, 238))
    Z.roots(d, 0.9 * seg(t, tgiro + 2.4, tgiro + 4.6), x0=FR + 30)
    # ---------- alas del ángel (detrás del de la derecha) ----------
    wings = seg(t, tgiro + 0.2, tgiro + 1.4) * (1 - 0.6 * seg(t, tfin - 0.6, tfin))
    AX, AY = FR - 95, GY - 440
    Z.alas_luz(d, g, AX, AY, wings, t, alpha=235 * wings, tam=0.8)
    if wings > 0.5:   # lluvia de luz del ángel hacia él y hacia la tierra
        for j in range(10):
            a0 = tgiro + 1.4 + j * 0.28
            if a0 < t < a0 + 1.1:
                u = seg(t, a0, a0 + 1.1)
                Z.gota(d, g, lerp(AX, FR - 50 + (j * 37) % 110, u) + 10 * math.sin(u * 5), lerp(AY + 20, GY + 40, u), r=7, alpha=230 * (1 - 0.4 * u))
    # ---------- luces de las duas ----------
    for a in duaL:   # sube… y le vuelve a él, se hunde en la tierra
        luz_vuela(d, g, t, a + 0.5, HL[0], HL[1], HL[0] + 40, GY - 560, dur=1.0, alto=40, col=(250, 225, 150))
        luz_vuela(d, g, t, a + 1.6, HL[0] + 40, GY - 560, FL + 20, GY + 60, dur=1.0, alto=0, n=1, col=(250, 225, 150))
    for a in duaR:   # vuela a la burbuja del amigo
        luz_vuela(d, g, t, a + 0.5, HR[0], HR[1], BX - 20, BY + 20, dur=1.2, alto=120)
    # ---------- burbuja del amigo ----------
    pena = 1 - 0.4 * seg(t, s3 + 1.6, s3 + 2.4) - 0.3 * seg(t, t10 + 1.5, t10 + 2.1) - 0.3 * seg(t, t30 + 1.5, t30 + 2.1)
    ba = 255 * seg(t, 1.3, 1.8) * (1 - seg(t, tgiro + 1.0, tgiro + 1.6))
    Z.burbuja_amigo(d, g, BX, BY, BR, t, pena=pena, alpha=ba, hacia=(FR + 20, GY - 340))
    if t > s3 + 1.8: Z.chispas(d, BX, BY - 40, t, s3 + 1.7, n=12, seed=3)
    if t > t10 + 1.6: Z.chispas(d, BX, BY - 40, t, t10 + 1.5, n=12, seed=4)
    if t > t30 + 1.6: Z.chispas(d, BX, BY - 40, t, t30 + 1.5, n=16, seed=5)
    # ---------- figuras ----------
    def manos(t, momentos):
        return max(seg(t, a, a + 0.4) * (1 - seg(t, a + 1.5, a + 1.8)) for a in momentos)
    noche1 = seg(t, s1 + 0.3, s1 + 0.8) * (1 - seg(t, s3 + 1.9, s3 + 2.3))        # la primera noche levantan las manos juntos
    pl = Z.lerp_pose(P["stand"], Z.DUA, max(noche1, manos(t, duaL)))
    figure(d, FL, pl)
    mr = max(noche1, manos(t, duaR), seg(t, tgiro - 0.2, tgiro + 0.3) * (1 - seg(t, thad + 1.0, thad + 1.6)))
    pr = Z.lerp_pose(P["stand"], Z.DUA, mr)
    pr = Z.lerp_pose(pr, P["joy"], seg(t, tfin - 0.4, tfin + 0.2))
    figure(d, FR, pr)
    if tgiro + 1.5 < t < thad + 0.6:
        Z.bocadillo(d, 500, 545, "AMÍN… Y PARA TI LO MISMO", alpha=255 * seg(t, tgiro + 1.6, tgiro + 1.9) * (1 - seg(t, thad + 0.1, thad + 0.6)),
                    size=24, cola=1, col=(170, 245, 238), borde=TEAL)
    if t > tgiro + 0.8: g.ellipse([FR - 230, GY - 470, FR + 230, GY + 30], fill=(80, 230, 225, int(80 * seg(t, tgiro + 0.8, tgiro + 2.5))))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "SOLO PARA ÉL", "POR SU AMIGO", t10, t30, 44, lx=FL + 20, rx=FR + 110)
    Z.subs(d, t, [(-0.4, s1 - 0.15, "¿PIDES POR ALGUIEN SIN QUE LO SEPA?"), (s1, s2 - 0.1, "LOS DOS LEVANTAN LAS MANOS"),
                  (s2, s3 - 0.1, "UNO PIDE SOLO PARA ÉL"), (s3, t10 - 0.1, "EL OTRO PIDE POR SU AMIGO"),
                  (tgiro, tgiro + 1.55, "MIRA DETRÁS DE ÉL")])
    Z.pregunta(d, t, tq, tgiro, "¿QUIÉN HA RECIBIDO MÁS?")
    Z.fuente(d, t, thad, tfin, ["«QUIEN PIDE POR SU HERMANO", "EN SU AUSENCIA… EL ÁNGEL", "DICE: AMÍN, Y PARA TI", "LO MISMO»"], "SAHIH MUSLIM 2732")
    Z.final(d, t, tfin, "PIDE POR ÉL.", "EL ÁNGEL DICE AMÍN.", task, "¿POR QUIÉN VAS A PEDIR HOY?", "ESCRIBE SU INICIAL")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
