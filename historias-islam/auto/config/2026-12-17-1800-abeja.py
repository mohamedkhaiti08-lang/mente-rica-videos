# Estilo Noche · LA ESPANTA vs LA OBSERVA · "¿Sabes a qué insecto le dio Allah una orden… en el Corán?" (Corán 16:68-69, sura An-Nahl)
# Explorar · animales con lección del Corán (como la hormiga) y gancho «¿Sabes…?».
# Un árbol con una colmena en el centro, flores en el suelo. Una abeja se acerca al de la izquierda, que la espanta («¡QUÉ PESADA!»);
# el de la derecha se para y la mira. La abeja va de flor en flor y, bajo el suelo (lo que no ves), se construye un panal de celdas
# hexagonales que se llena de miel de colores distintos. Día 10: miles de celdas, todas de seis lados. «¿QUIÉN LE ENSEÑÓ?» → aleya.
# Día 30: el que la espantó está malo y el otro le lleva un tarro de miel que brilla. Lema «TAN PEQUEÑA… Y TIENE UNA SURA ENTERA.».
# Objetos nuevos (en piezas.py): abeja, ruta_abeja, panal, tarro_miel, colmena, poses ESPANTA y MALO.
# Uso: python3 2026-12-17-1800-abeja.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes a qué insecto le dio Alá una orden… en el Corán?",
         "Una abeja se acerca. Uno la espanta: ¡qué pesada!",
         "El otro se para… y la mira.",
         "Va de flor en flor. Y dentro, algo se va llenando.",
         "Día diez. Miles de celdas. Todas, de seis lados.",
         "¿Quién le enseñó a hacer esto?",
         "Alá dice en el Corán: tu Señor inspiró a la abeja: haz tus casas en los montes y en los árboles. De su vientre sale una bebida de colores, en la que hay curación para la gente.",
         "Día treinta. El que la espantó se pone malo… y le traen miel.",
         "Tan pequeña… y tiene una sura entera.",
         "¿Lo sabías? Escribe: An-Nájl."]
PAUSAS = [0.25, 0.25, 0.3, 0.3, 0.3, 1.3, 0.35, 0.3, 0.3, 1.0]
def SFX(s): return ([dict(t=s[4] + 0.3, f=1320, dur=0.9, v=0.05),
                     dict(t=s[6] + 0.2, f=660, dur=2.0, v=0.07), dict(t=s[6] + 0.35, f=990, dur=2.0, v=0.05),
                     dict(t=s[7] + 2.6, f=990, dur=1.4, v=0.05)])
GUION = os.path.join(HERE, "2026-12-17-1800-abeja.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.2)
s0, s1, s2, s3, t10, tq, thad, t30, tfin, task = starts
print("DUR", DUR, starts)

XL, XR = 230, 840            # figuras
TX = 540                     # árbol
HIVE = (610, GY - 250)       # colmena (arriba)
FLORES = [(110, 70), (370, 90), (440, 60), (680, 80), (960, 66)]
PANAL = (TX, GY + 110)

def pos_abeja(t):
    """Posición de la abeja según la escena."""
    def ronda(cx, cy, rx=70, ry=40, sp=2.2):
        return cx + rx * math.cos(t * sp), cy + ry * math.sin(t * sp * 1.7), (1 if math.sin(t * sp) < 0 else -1)
    ruta = [(fx, GY - fh - 26) for fx, fh in FLORES] + [(HIVE[0], HIVE[1] + 150)]
    ruta = [ruta[0], ruta[1], ruta[5], ruta[2], ruta[3], ruta[5], ruta[4], ruta[3], ruta[5]]
    escenas = [(-1, lambda: ronda(XL + 80, GY - 400)),
               (s1 + 1.6, lambda: ronda(XR - 70, GY - 420, 60, 30)),
               (s3, lambda: Z.ruta_abeja(t - s3, ruta, 9.0)),
               (tq, lambda: ronda(HIVE[0] + 20, HIVE[1] + 90, 80, 30, 1.6)),
               (t30 + 0.5, lambda: ronda(XL + 120, GY - 330, 50, 26, 1.8))]
    cur, prev = escenas[0], None
    for e in escenas:
        if t >= e[0]: prev, cur = cur, e
    x1, y1, l1 = cur[1]()
    if prev is not None and t < cur[0] + 1.0:
        x0, y0, l0 = prev[1](); u = seg(t, cur[0], cur[0] + 1.0)
        return lerp(x0, x1, u), lerp(y0, y1, u) - 60 * math.sin(math.pi * u), (1 if x1 > x0 else -1)
    return x1, y1, l1

def frame(t):
    bright = 0.05 + 0.06 * seg(t, s3 + 2, s3 + 4) + 0.37 * seg(t, thad + 0.5, thad + 3) + 0.4 * seg(t, t30 + 2.4, t30 + 4.2)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    # ---------- árbol, colmena y flores ----------
    Z.arbol(d, g, TX, 270, 1.0, t)
    hk = seg(t, thad + 6, thad + 8) + seg(t, t30 + 2.5, t30 + 3.5)
    Z.colmena(d, g, *HIVE, t, brillo=min(1, hk))
    for fx, fh in FLORES: Z.flor(d, fx, fh)
    # ---------- bajo el suelo: el panal ----------
    nv = 3 + 9 * seg(t, s3 + 1, ends[3]) + 16 * seg(t, t10, t10 + 2.2)
    ll = 0.15 + 0.35 * seg(t, s3 + 2, ends[3] + 0.5) + 0.3 * seg(t, t10 + 0.5, tq) + 0.2 * seg(t, thad + 5, thad + 8)
    Z.panal(d, g, *PANAL, nv, ll, t, brillo=seg(t, thad + 6, thad + 8) + 0.5 * seg(t, t10, t10 + 1))
    if t10 - 0.2 < t < tq:
        spaced(d, "6 LADOS", TX, GY + 360, 38, 230 * seg(t, t10 + 1.2, t10 + 1.6) * (1 - seg(t, tq - 0.3, tq)), col=(250, 214, 140))
    # hilo de luz de la colmena al panal (lo que se guarda dentro)
    if s3 + 1 < t:
        a_ = 140 * seg(t, s3 + 1, s3 + 2)
        for i in range(8):
            u = ((t * 0.6 + i / 8) % 1); yy = lerp(HIVE[1] + 150, PANAL[1] - 20, u)
            Z.gota(d, g, HIVE[0] - (HIVE[0] - TX) * u, yy, r=4, col=(250, 200, 110), alpha=a_ * math.sin(math.pi * u))
    # ---------- IZQUIERDA: la espanta ----------
    esp = math.sin(math.pi * seg(t, s1 + 0.9, s1 + 2.3))
    malo = seg(t, t30 + 0.2, t30 + 1.0)
    if malo <= 0:
        pl = Z.lerp_pose(P["stand"], Z.ESPANTA, esp)
        if esp > 0: pl = dict(pl); pl["rh"] = (pl["rh"][0] + 24 * math.sin(t * 22) * esp, pl["rh"][1])
        figure(d, XL, pl)
    else:
        Z.mini_figure(d, XL - 70, Z.MALO, k=1.0, alpha=255 * malo)
        Z.gotas_sudor(d, XL - 40, GY - 200, t, alpha=200 * malo * (1 - seg(t, tfin, tfin + 1)))
    ba = 255 * seg(t, s1 + 1.0, s1 + 1.3) * (1 - seg(t, s2 + 0.3, s2 + 0.6))
    Z.bocadillo(d, XL + 40, GY - 570, "¡QUÉ PESADA!", alpha=ba, size=30, cola=-1)
    # ---------- DERECHA: la observa ----------
    lleva = seg(t, t30 + 0.6, t30 + 2.4)
    xr = lerp(XR, XL + 130, lleva)
    if t < t30 + 0.6:
        mk = seg(t, s2 + 0.2, s2 + 0.8)
        pr = Z.mira(P["stand"], -0.6 * mk) if t < s3 else Z.mira(P["stand"], -0.5)
        figure(d, xr, pr)
        if s2 < t < s3:
            Z.anillos(d, XR - 70, GY - 420, t, s2 + 0.4, s3 - s2 - 0.4, rmax=70)
    else:
        if lleva < 1:
            pr = Z.walk_pose((t - t30) * 9, amp=0.8); pr.update(le=Z.LLEVA["le"], lh=Z.LLEVA["lh"], re=Z.LLEVA["re"], rh=Z.LLEVA["rh"])
            pr = Z.espejo(pr); figure(d, xr, pr)
            Z.tarro_miel(d, g, xr - 66, GY - 150, brillo=0.5)
        else:
            figure(d, xr, Z.espejo(Z.AGACHADO))
            Z.tarro_miel(d, g, XL + 10, GY, brillo=0.6 + 0.4 * seg(t, t30 + 2.6, t30 + 3.4))
    # ---------- la abeja ----------
    bx, by, bl = pos_abeja(t)
    Z.abeja(d, g, bx, by, t, k=1.25, lado=bl, polen=seg(t, s3 + 1.5, s3 + 2.5))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad)) + 255 * seg(t, t30, t30 + 0.4) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, la, "LA ESPANTA", "LA OBSERVA", t10, t30, 46)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿A QUÉ INSECTO", W / 2, 520, 46, al); spaced(d, "LE DIO ALLAH UNA ORDEN?", W / 2, 592, 42, al)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO LA ESPANTA"), (s2, s3 - 0.1, "EL OTRO SE PARA Y LA MIRA"),
                  (s3, t10 - 0.1, "DE FLOR EN FLOR…"), (t10, tq - 0.1, "TODAS DE SEIS LADOS"),
                  (t30, tfin - 0.1, "Y LE TRAEN MIEL")])
    Z.pregunta(d, t, tq, thad - 0.1, "¿QUIÉN LE ENSEÑÓ?")
    Z.fuente(d, t, thad, t30, ["«DE SU VIENTRE SALE", "UNA BEBIDA DE COLORES", "EN LA QUE HAY", "CURACIÓN PARA LA GENTE»"], "CORÁN 16:68-69 · AN-NAHL")
    Z.final(d, t, tfin, "TAN PEQUEÑA…", "Y TIENE UNA SURA ENTERA.", task, "¿LO SABÍAS?", "ESCRIBE «AN-NAHL»")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
