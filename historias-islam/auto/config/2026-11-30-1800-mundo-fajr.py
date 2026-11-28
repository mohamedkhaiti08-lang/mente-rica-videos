# Estilo Noche · EL MUNDO vs 2 RAK'AS · "¿Sabes qué vale más que el mundo entero?" (Sahih Muslim 725)
# Explorar: variante de LA BALANZA (26 nov, 1.530 TikTok = el doble de la media) con otro tema: el valor de las dos rak'as
# antes del Fajr. Una balanza gigante entre los dos. Uno se pasa los días cogiendo cosas del mundo (casita, monedas, coche…)
# que vuelan a su plato; el otro, antes del Fajr, se postra: caen dos figuritas de luz (las dos rak'as) en el suyo.
# Día 10 y 30: el plato del mundo se llena (al final, el GLOBO entero) y la balanza se inclina hacia él. «¿QUÉ PESA MÁS?»
# Giro: la balanza bascula de golpe hacia las dos rak'as y el cielo se ilumina.
# Objetos nuevos: casita, coche, montón de oro, globo terráqueo que gira, dos rak'as de luz; pose AGARRA.
# Uso: python3 2026-11-30-1800-mundo-fajr.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué vale más que el mundo entero?",
         "Uno se pasa los días detrás del mundo.",
         "El otro, antes del Fajr, reza dos rakas. Dos minutos.",
         "Día diez. Una casa. Un coche.",
         "Día treinta. Lo tiene casi todo.",
         "¿Qué pesa más?",
         "El Profeta, la paz sea con él, dijo: las dos rakas del Fajr son mejores que el mundo y todo lo que hay en él.",
         "Dos minutos. Más que el mundo.",
         "¿Mañana las rezas? Escribe: in sha Allah."]
PAUSAS = [0.5, 0.6, 0.8, 0.7, 0.6, 2.0, 0.7, 0.6, 1.4]
def SFX(s): return [dict(t=s[2] + 2.0, f=1320, dur=0.8, v=0.06), dict(t=s[3] + 0.4, f=1320, dur=0.8, v=0.05),
                    dict(t=s[6] - 0.4, f=660, dur=2.0, v=0.08), dict(t=s[6] - 0.25, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-11-30-1800-mundo-fajr.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, s2, t10, t30, tq, thad, tfin, task = starts
tgiro = thad - 0.5
print("DUR", DUR, starts)

XA, XB = 120, 930          # personajes
CX, TOP = 540, 720         # balanza
HALF = 250
TEAL = (130, 240, 232)

# lo que coge del mundo: (tiempo en que lo lanza, tipo, dx, dy sobre el plato)
COSAS = [(s1 + 0.6, "oro", -48, 0), (s1 + 1.6, "casa", 30, 0),
         (t10 + 0.3, "coche", -40, -34), (t10 + 1.2, "oro2", 52, -40),
         (t30 + 0.2, "globo", 0, -70)]

def frame(t):
    bright = 0.1 + 0.06 * seg(t, s2 + 1.0, s2 + 2.0) + 0.84 * seg(t, tgiro, tgiro + 2.4)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    # amanecer suave tras el que reza (antes del Fajr)
    g.ellipse([XB - 260, GY - 120, XB + 260, GY + 120], fill=(250, 200, 150, int(60 * seg(t, s2, s2 + 1.5) * (1 - seg(t, t10, t10 + 1)))))
    # ---------- lo que no se ve ----------
    Z.grietas(d, XA + 40, 0.4 * seg(t, t30 + 0.6, tq) + 0.6 * seg(t, tgiro, tgiro + 2.0), seed=6)
    Z.roots(d, 0.3 * seg(t, s2 + 2.0, s2 + 3.4) + 0.3 * seg(t, t10, t10 + 1.4) + 0.4 * seg(t, tgiro, tgiro + 2.4), x0=XB - 40)
    # ---------- la balanza ----------
    peso = 0.07 * seg(t, s1 + 1.0, s1 + 2.2) + 0.07 * seg(t, t10 + 0.6, t10 + 1.8) + 0.1 * seg(t, t30 + 0.8, t30 + 1.8)
    temb = 0.02 * math.sin(t * 7) * seg(t, tq, tq + 0.4) * (1 - seg(t, tgiro - 0.1, tgiro))
    ang = -peso * (1 - seg(t, tgiro, tgiro + 1.3)) + 0.2 * seg(t, tgiro, tgiro + 1.3) + temb
    (lx, ly), (rx, ry) = Z.balanza(d, g, CX, TOP, ang, t, half=HALF, cadena=110, brillo=seg(t, tgiro, tgiro + 1.4))
    gris = seg(t, tgiro + 0.8, tgiro + 2.2)
    for t0, tipo, dx, dy in COSAS:
        k = seg(t, t0, t0 + 0.9)
        if k <= 0: continue
        ox, oy = XA + 70, GY - 330
        px = lerp(ox, lx + dx, k); py = lerp(oy, ly + dy, k) - 110 * math.sin(math.pi * k)
        al = 255 * (1 - 0.45 * gris)
        if tipo == "oro": Z.oro(d, g, px, py - 2, 4, alpha=al)
        elif tipo == "oro2": Z.oro(d, g, px, py - 2, 3, alpha=al)
        elif tipo == "casa": Z.casita(d, px, py - 2, 0.9, alpha=al)
        elif tipo == "coche": Z.coche(d, px, py - 2, 0.85, alpha=al)
        else: Z.globo(d, g, px, py - 2 - 56 * k, 56 * (0.5 + 0.5 * k), t, alpha=al, gris=gris)
    # las dos rak'as: bajan de luz al plato derecho (cada día igual: solo dos)
    kr = seg(t, s2 + 1.6, s2 + 2.4)
    if kr > 0:
        Z.rakas_luz(d, g, rx - 8, lerp(ry - 160, ry - 2, kr), k=1.2, alpha=255 * kr,
                    brillo=0.6 + 0.4 * math.sin(t * 3) ** 2 + seg(t, tgiro, tgiro + 1.5))
    # ---------- IZQUIERDA: detrás del mundo ----------
    coge = 0.0
    for t0, *_ in COSAS: coge = max(coge, seg(t, t0 - 0.4, t0) * (1 - seg(t, t0 + 0.3, t0 + 0.7)))
    pa = Z.lerp_pose(P["stand"], Z.AGARRA, coge)
    pa = Z.lerp_pose(pa, Z.espejo(P["sad"]), seg(t, tgiro + 0.8, tgiro + 2.0))
    figure(d, XA, pa, alpha=int(255 - 70 * seg(t, tgiro, tgiro + 1.5)))
    # ---------- DERECHA: reza dos rak'as antes del Fajr ----------
    suj = 0.0
    for a0 in (s2 + 0.6, t10 + 0.0, t30 + 0.0):
        suj = max(suj, seg(t, a0, a0 + 0.6) * (1 - seg(t, a0 + 1.4, a0 + 2.0)))
    pb = Z.a_sujud(suj, izquierda=True)
    pb = Z.lerp_pose(pb, P["joy"], seg(t, tgiro + 0.4, tgiro + 1.2) * (1 - seg(t, tfin - 0.3, tfin + 0.3)))
    figure(d, XB, pb)
    if t > tgiro: g.ellipse([XB - 200, GY - 420, XB + 140, GY + 30], fill=(80, 230, 225, int(80 * seg(t, tgiro, tgiro + 2.0))))
    Z.anillos(d, rx, ry - 30, t, tgiro, 2.6)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "EL MUNDO", "2 RAK'AS", t10, t30, 46, lx=260, rx=760)
    Z.subs(d, t, [(-0.4, s1 - 0.15, "¿QUÉ VALE MÁS QUE EL MUNDO?"), (s1, s2 - 0.15, "UNO VA DETRÁS DEL MUNDO"),
                  (s2, t10 - 0.1, "EL OTRO, ANTES DEL FAJR: 2 RAK'AS"), (t10, t30 - 0.1, "UNA CASA. UN COCHE."),
                  (t30, tq - 0.1, "LO TIENE CASI TODO")], y=520)
    Z.pregunta(d, t, tq, thad, "¿QUÉ PESA MÁS?")
    Z.fuente(d, t, thad, tfin, ["«LAS DOS RAK'AS DEL FAJR", "SON MEJORES QUE EL MUNDO", "Y LO QUE HAY EN ÉL»"], "SAHIH MUSLIM 725")
    if t >= tfin:                                   # final más arriba para no tocar la balanza
        al = 255 * seg(t, tfin, tfin + 0.4)
        spaced(d, "DOS MINUTOS.", W / 2, 330, 62, al)
        spaced(d, "MÁS QUE EL MUNDO.", W / 2, 400, Z.fit("MÁS QUE EL MUNDO.", 50, 760), al * seg(t, tfin + 0.5, tfin + 0.9))
    if t >= task:
        al = 255 * seg(t, task, task + 0.4); sz = Z.fit("ESCRIBE «IN SHA ALLAH»", 40, 760, 0.22)
        spaced(d, "¿MAÑANA LAS REZAS?", W / 2, 470, sz, al, bold=False, track=0.22, col=(190, 235, 230))
        spaced(d, "ESCRIBE «IN SHA ALLAH»", W / 2, 522, sz, al, bold=False, track=0.22, col=(190, 235, 230))
        spaced(d, "COMENTA ↓", W / 2, 572, 32, al * (0.6 + 0.4 * math.sin(t * 5)), track=0.25, col=(120, 230, 225))
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
