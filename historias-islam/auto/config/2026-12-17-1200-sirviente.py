# Estilo Noche · AGOTADO vs 33·33·34 · "¿Sabes qué es mejor… que tener un sirviente en casa?" (Sahih al-Bujari 3705)
# Apuesta segura: lo de casa y de noche + un gesto concreto antes de dormir + gancho «¿Sabes qué…?».
# Dos personas llegan agotadas junto a su pila de platos. Izquierda: se tira en la cama con el móvil y piensa «OJALÁ ME AYUDARAN…»;
# su pila de platos crece y se tambalea. Derecha: antes de dormir cuenta 33 Subhanallah, 33 Alhamdulillah y 34 Allahu akbar:
# tres anillos de luz se llenan como un contador (0 → 100), cada anillo lleno baja como gota a la tierra y crecen raíces de luz.
# «¿QUÉ PUEDE SER MEJOR QUE UN SIRVIENTE?»: aparece un sirviente gris con bandeja en medio. Hadiz: el molino de mano de Fátima gira;
# el sirviente se desvanece y los anillos brillan. Día 30 con esperanza: el de la izquierda también cuenta. Lema «100 PALABRAS. MEJOR QUE UN SIRVIENTE.».
# Objetos nuevos (en piezas.py): pila_platos, anillos_dhikr, molino.
# Uso: python3 2026-12-17-1200-sirviente.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué es mejor… que tener un sirviente en casa?",
         "Los dos llegan agotados. Uno se tira en la cama: ojalá me ayudaran…",
         "El otro, antes de dormir, cuenta: Subjanalá, treinta y tres. Alhamdulilá, treinta y tres. Alahu ákbar, treinta y cuatro.",
         "Día diez. Uno sigue esperando ayuda.",
         "¿Qué puede ser mejor que un sirviente?",
         "Fátima, la hija del Profeta, la paz sea con él, cansada del molino, le pidió un sirviente. Y él le dijo: esto es mejor para vosotros que un sirviente.",
         "Día treinta. Ya cuentan los dos.",
         "Cien palabras. Mejor que un sirviente.",
         "¿Las dirás esta noche? Escribe: treinta y tres."]
PAUSAS = [0.25, 0.3, 0.3, 0.3, 1.3, 0.35, 0.3, 0.3, 1.0]
def SFX(s): return ([dict(t=s[2] + 7.0, f=1320, dur=0.9, v=0.05),
                     dict(t=s[5] + 0.2, f=660, dur=2.0, v=0.07), dict(t=s[5] + 0.35, f=990, dur=2.0, v=0.05),
                     dict(t=s[6] + 2.0, f=990, dur=1.4, v=0.05)])
GUION = os.path.join(HERE, "2026-12-17-1200-sirviente.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.2)
s0, s1, s2, t10, tq, thad, t30, tfin, task = starts
print("DUR", DUR, starts)

XL, XR = 290, 750
BL = (120, 440); BR = (610, 930)            # camas
YC = GY - 64                                 # colchón
RING_L, RING_R = (280, GY - 380), (770, GY - 380)
TEAL = (150, 245, 238)

def fases(t, a, dur):
    """Tres anillos que se llenan uno detrás de otro entre a y a+dur."""
    k = dur / 3
    return tuple(seg(t, a + i * k, a + (i + 1) * k - 0.05) for i in range(3))

def frame(t):
    bright = 0.05 + 0.08 * seg(t, s2 + 5, s2 + 7) + 0.37 * seg(t, thad + 0.5, thad + 3) + 0.4 * seg(t, t30 + 1.5, t30 + 3.5)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    lay, ld = Z.new_layer()
    Z.cama(d, *BL); Z.cama(d, *BR, almohada="r")
    # ---------- IZQUIERDA: agotado ----------
    lie_l = seg(t, s1 + 1.2, s1 + 2.0)
    n_pl = 5 + 3 * seg(t, t10 + 0.5, t10 + 2.0) + 2 * seg(t, tq + 0.3, tq + 1.0)
    Z.pila_platos(d, 70, n_pl, tambalea=seg(t, t10 + 0.5, t10 + 2.0) * (1 - seg(t, t30, t30 + 1)), t=t)
    if lie_l <= 0:
        figure(d, XL, Z.MAYOR)
        Z.gotas_sudor(d, XL + 30, GY - 330, t, alpha=200)
    else:
        Z.tumbar(d, lerp(XL, BL[1] - 30, lie_l), lie_l, YC, lado=-1)
        if lie_l > 0.8: Z.manta(d, BL[0] + 110, BL[1] - 20, YC, alpha=255 * seg(lie_l, 0.8, 1.0))
    ph_a = 255 * seg(lie_l, 0.6, 1.0) * (1 - seg(t, t30, t30 + 0.6))
    if ph_a > 0: Z.movil(d, g, BL[0] + 60, YC - 74, alpha=ph_a)
    pa = 255 * (seg(t, s1 + 2.2, s1 + 2.6) * (1 - seg(t, s2 - 0.4, s2)) + seg(t, t10 + 0.3, t10 + 0.7) * (1 - seg(t, tq - 0.3, tq)))
    Z.pensamiento(d, 300, YC - 330, "OJALÁ ME AYUDARAN…", alpha=pa, size=30, hacia=(150, YC - 70))
    # día 30: también cuenta
    fl = fases(t, t30 + 0.6, 2.4)
    Z.anillos_dhikr(d, g, *RING_L, fl, t, alpha=255 * seg(t, t30 + 0.2, t30 + 0.6))
    Z.roots(d, 0.5 * seg(t, t30 + 1.5, t30 + 3.5), x0=XL - 20)
    for i in range(3): Z.estrella_sube(d, g, t, t30 + 0.6 + 0.8 * (i + 1), RING_L[0], RING_L[1], (150, 250, 380)[i], (680, 600, 690)[i], dur=1.4, r=9) if t > t30 else None
    # ---------- DERECHA: 33 · 33 · 34 ----------
    lie_r = seg(t, s2 + 0.2, s2 + 1.0)
    Z.pila_platos(d, 985, 5)
    if lie_r <= 0: figure(d, XR, Z.MAYOR); Z.gotas_sudor(d, XR + 30, GY - 330, t, alpha=200)
    else:
        Z.tumbar(d, lerp(XR, BR[0] + 30, lie_r), lie_r, YC, lado=1)
        if lie_r > 0.8: Z.manta(d, BR[0] + 20, BR[1] - 110, YC, alpha=255 * seg(lie_r, 0.8, 1.0), col=(60, 110, 112))
    # primera noche: se llenan con la voz; día 10: otra vez; después quedan llenos
    a1 = s2 + 1.2; d1 = (ends[2] - 0.2) - a1
    if t < t10 + 0.4: fr = fases(t, a1, d1)
    else: fr = fases(t, t10 + 0.5, 1.6)
    ra = 255 * seg(t, s2 + 0.6, s2 + 1.1)
    Z.anillos_dhikr(d, g, *RING_R, fr, t, alpha=ra)
    # cada anillo lleno baja como gota a la tierra (lo que no ves)
    for j, a0 in enumerate([a1 + d1 / 3 * (i + 1) for i in range(3)] + [t10 + 0.5 + 1.6 / 3 * (i + 1) for i in range(3)]):
        u = seg(t, a0, a0 + 0.9)
        if 0 < u < 1: Z.gota(d, g, RING_R[0], lerp(RING_R[1] + 120, GY + 60, u), r=10, alpha=255 * (1 - seg(u, 0.85, 1)))
    rg = sum(0.15 * seg(t, a1 + d1 / 3 * (i + 1) + 0.8, a1 + d1 / 3 * (i + 1) + 1.6) for i in range(3)) \
        + 0.3 * seg(t, t10 + 1.6, t10 + 3.0) + 0.25 * seg(t, thad + 1, thad + 3)
    Z.roots(d, rg, x0=RING_R[0])
    for i, (sx, sy) in enumerate([(880, 690), (660, 620), (900, 560)]):
        t0 = (a1 + d1 + 0.2, t10 + 2.0, thad + 1.5)[i]
        Z.estrella_sube(d, g, t, t0, RING_R[0], RING_R[1] - 120, sx, sy, dur=1.4, r=10)
    # ---------- EL SIRVIENTE (lo que pedía) y EL MOLINO ----------
    sa = 150 * seg(t, tq + 0.2, tq + 0.9) * (1 - seg(t, thad + 5.0, thad + 6.5))
    if sa > 0:
        figure(d, 520, Z.CAMARERO, col=(120, 116, 126), alpha=int(sa)); Z.bandeja(d, 590, GY - 196, alpha=sa, col=(120, 116, 126))
    ma = 255 * seg(t, thad + 0.4, thad + 1.2) * (1 - seg(t, t30 - 0.4, t30))
    Z.molino(d, g, 535, t, gira=1.0 if t < thad + 4.5 else 0.0, alpha=ma) if ma > 0 else None
    if thad + 5.0 < t < t30:
        g.ellipse([RING_R[0] - 170, RING_R[1] - 170, RING_R[0] + 170, RING_R[1] + 170], fill=(120, 245, 238, int(70 * seg(t, thad + 5, thad + 6))))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad)) + 255 * seg(t, t30, t30 + 0.4) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, la, "AGOTADO", "33·33·34", t10, t30, 46, lx=XL, rx=XR)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ ES MEJOR QUE", W / 2, 520, 44, al); spaced(d, "UN SIRVIENTE EN CASA?", W / 2, 592, 44, al)
    Z.subs(d, t, [(s1, s2 - 0.1, "LOS DOS LLEGAN AGOTADOS"),
                  (s2, t10 - 0.1, "EL OTRO CUENTA ANTES DE DORMIR"),
                  (t10, tq - 0.1, "UNO SIGUE ESPERANDO AYUDA"),
                  (t30, tfin - 0.1, "AHORA LOS DOS CUENTAN")])
    Z.pregunta(d, t, tq, thad - 0.1, "¿QUÉ PUEDE SER MEJOR?")
    Z.fuente(d, t, thad, t30, ["«ES MEJOR", "PARA VOSOTROS", "QUE UN SIRVIENTE»"], "SAHIH AL-BUJARI 3705")
    Z.final(d, t, tfin, "100 PALABRAS.", "MEJOR QUE UN SIRVIENTE.", task, "¿LAS DIRÁS ESTA NOCHE?", "ESCRIBE «33» ABAJO")
    return Z.finish(base, fg, glow, bright, over=lay)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
