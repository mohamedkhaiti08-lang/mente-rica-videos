# Estilo Noche · 99 ROLLOS vs 1 TARJETA · "99 rollos de errores… contra una tarjeta. ¿Qué pesa más?" (Jami' at-Tirmidhi 2639)
# Explorar: LA BALANZA (la regla de «Qué funciona»: «¿qué pesa más?» + giro) con la emoción ESPERANZA (nunca es tarde).
# Variante: un solo personaje ante la balanza el Día del Juicio. A la izquierda le despliegan sus errores: rollos que se
# DESENROLLAN hasta salir de la pantalla (y por debajo de la tierra), contador 1 → 99; él agacha la cabeza («No, Señor»).
# Sacan una TARJETA pequeña. «¿Qué es esta tarjeta frente a todo esto?» Giro: los rollos salen volando y la tarjeta pesa más.
# Objetos nuevos: rollos que se despliegan, rollos enrollados apilados que salen volando, tarjeta de luz.
# Uso: python3 2026-12-03-1800-tarjeta.py salida.mp4 [t1 t2 ... para fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["Noventa y nueve rollos de errores… contra una tarjeta. ¿Qué pesa más?",
         "El Día del Juicio, le despliegan sus errores… hasta donde alcanza la vista.",
         "¿Tienes alguna excusa? No, Señor.",
         "Entonces sacan una tarjeta pequeña.",
         "¿Qué es esta tarjeta… frente a todo esto?",
         "Los rollos salen volando. Y la tarjeta pesa más.",
         "En ella ponía: no hay más dios que Allah, y Muhammad es Su siervo y mensajero. Nada pesa más que el nombre de Allah.",
         "Una frase. Más que todo.",
         "¿La dices con el corazón? Escribe: la ilaja ila Allah."]
PAUSAS = [0.5, 0.5, 0.5, 0.6, 1.8, 0.6, 0.5, 0.4, 1.0]
def SFX(s): return [dict(t=s[3] + 1.0, f=1320, dur=0.8, v=0.06),
                    dict(t=s[5] - 0.3, f=660, dur=2.0, v=0.08), dict(t=s[5] - 0.15, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-03-1800-tarjeta.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, s3, tq, tgiro, thad, tfin, task = starts
print("DUR", DUR, starts)

CX, TOP, HALF = 470, 700, 240         # balanza
XM = 900                              # el hombre
TEAL = (130, 240, 232)
# cintas que se despliegan: (y, t de inicio, largo final, dentro de la tierra)
CINTAS = [(640, 0.15, 520, False), (990, s1 + 0.3, 420, False), (1090, s1 + 0.9, 480, False),
          (1290, s1 + 0.6, 900, True), (1420, s1 + 1.3, 950, True), (1560, s1 + 2.0, 900, True), (1690, s1 + 2.6, 950, True)]
PILA = [(-48, 0), (0, 0), (48, 0), (-24, -24), (24, -24), (0, -48), (-60, -24), (60, -24)]

def frame(t):
    bright = 0.1 + 0.05 * seg(t, s3, s3 + 1.0) + 0.85 * seg(t, tgiro, tgiro + 2.4)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    vuela = seg(t, tgiro, tgiro + 1.4)
    # ---------- cintas de errores (arriba y bajo la tierra) ----------
    for i, (y, t0, L, tierra) in enumerate(CINTAS):
        k = seg(t, t0, t0 + 1.6)
        largo = L * k * (1 - vuela)
        if largo <= 2 and k <= 0: continue
        x0 = (CX - HALF - 10) if not tierra else 600 + 60 * (i % 2)
        dd = du if tierra else d
        Z.rollo(dd, x0, y, largo, t, alpha=255 * (1 - seg(t, tgiro + 0.6, tgiro + 1.2)) * (0.8 if tierra else 1),
                col=Z.PAPEL if not tierra else (150, 140, 128), seed=i, alto=30 if not tierra else 26)
    Z.roots(d, seg(t, tgiro + 0.4, tgiro + 2.4), x0=XM)
    # ---------- balanza ----------
    peso = 0.17 + 0.08 * seg(t, s1, s1 + 2.6)
    temb = 0.025 * math.sin(t * 8) * seg(t, tq, tq + 0.4) * (1 - seg(t, tgiro - 0.1, tgiro))
    ang = -peso * (1 - seg(t, tgiro + 0.3, tgiro + 1.4)) + 0.22 * seg(t, tgiro + 0.3, tgiro + 1.4) + temb
    (lx, ly), (rx, ry) = Z.balanza(d, g, CX, TOP, ang, t, half=HALF, cadena=110, brillo=seg(t, tgiro + 0.3, tgiro + 1.6))
    # pila de rollos en el plato izquierdo (salen volando en el giro)
    for j, (dx, dy) in enumerate(PILA):
        u = seg(t, tgiro + 0.05 * j, tgiro + 0.05 * j + 1.2)
        px = lx + dx + u * (-260 - 40 * j); py = ly - 14 + dy - u * (520 + 30 * (j % 3)) + 60 * math.sin(u * 3)
        Z.rollo_cerrado(d, px, py, alpha=255 * (1 - seg(u, 0.5, 1.0)), rot=0.15 * (j % 3 - 1) + u * (2 + j))
    # la tarjeta en el plato derecho
    kt = 0.8 + 0.35 * seg(t, s3, s3 + 0.8) + 0.25 * seg(t, tgiro + 0.3, tgiro + 1.3)
    Z.tarjeta(d, g, rx, ry - 26 * kt - 6, kt, t, brillo=0.25 + 0.5 * seg(t, s3, s3 + 0.8) + 0.25 * seg(t, tgiro, tgiro + 1.0))
    Z.anillos(d, rx, ry - 30, t, s3 + 0.1, 1.8)
    Z.anillos(d, rx, ry - 30, t, tgiro + 0.3, 2.6)
    # contador de rollos
    n = 99 if t >= s1 + 3.0 else max(1, int(1 + 98 * seg(t, s1 + 0.2, s1 + 3.0)))
    if s1 <= t < tgiro + 0.6:
        spaced(d, f"{n} ROLLO" + ("S" if n > 1 else ""), lx, ly + 62, 32, 255 * seg(t, s1, s1 + 0.3) * (1 - seg(t, tgiro, tgiro + 0.6)), bold=False, col=(225, 214, 190))
    # ---------- el hombre ----------
    gacha = dict(P["stand"]); gacha.update(head=(14, -282), neck=(8, -250), le=(-22, -200), lh=(-18, -140), re=(26, -200), rh=(22, -140))
    pm = Z.lerp_pose(P["stand"], gacha, seg(t, s1 + 1.0, s1 + 2.2))
    pm = Z.lerp_pose(pm, P["joy"], seg(t, tgiro + 0.6, tgiro + 1.4) * (1 - seg(t, tfin - 0.4, tfin + 0.2)))
    figure(d, XM, pm)
    if s2 + 1.0 < t < s3:
        Z.bocadillo(d, 760, GY - 230, "NO, SEÑOR", alpha=255 * seg(t, s2 + 1.0, s2 + 1.3) * (1 - seg(t, s3 - 0.3, s3)), size=26, cola=1)
    if t > tgiro: g.ellipse([XM - 160, GY - 420, XM + 160, GY + 30], fill=(80, 230, 225, int(70 * seg(t, tgiro + 0.5, tgiro + 2.0))))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0:
        sz = min(Z.fit("99 ROLLOS", 46, 400), Z.fit("1 TARJETA", 46, 320))
        spaced(d, "99 ROLLOS", 270, 330, sz, la); spaced(d, "1 TARJETA", 760, 330, sz, la)
        spaced(d, "EL DÍA DEL JUICIO", W / 2, 400, 34, la * 0.8, col=(200, 225, 222))
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿QUÉ PESA MÁS?"), (s1, s2 - 0.1, "HASTA DONDE ALCANZA LA VISTA"),
                  (s2, s3 - 0.1, "«¿TIENES ALGUNA EXCUSA?»"), (s3, tq - 0.1, "UNA TARJETA PEQUEÑA"),
                  (tgiro, thad - 0.1, "Y LA TARJETA PESA MÁS")])
    Z.pregunta(d, t, tq, tgiro, "¿ESTO… CONTRA TODO ESO?")
    Z.fuente(d, t, thad, tfin, ["EN LA TARJETA: «NO HAY", "MÁS DIOS QUE ALLAH…»", "NADA PESA MÁS QUE", "EL NOMBRE DE ALLAH"], "JAMI' AT-TIRMIDHI 2639")
    if t >= tfin:
        al = 255 * seg(t, tfin, tfin + 0.4)
        spaced(d, "UNA FRASE.", W / 2, 330, 62, al)
        spaced(d, "MÁS QUE TODO.", W / 2, 400, 50, al * seg(t, tfin + 0.5, tfin + 0.9))
    if t >= task:
        al = 255 * seg(t, task, task + 0.4); sz = Z.fit("ESCRIBE «LA ILAHA ILLA ALLAH»", 40, 760, 0.22)
        spaced(d, "¿LA DICES CON EL CORAZÓN?", W / 2, 470, sz, al, bold=False, track=0.22, col=(190, 235, 230))
        spaced(d, "ESCRIBE «LA ILAHA ILLA ALLAH»", W / 2, 522, sz, al, bold=False, track=0.22, col=(190, 235, 230))
        spaced(d, "COMENTA ↓", W / 2, 572, 32, al * (0.6 + 0.4 * math.sin(t * 5)), track=0.25, col=(120, 230, 225))
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
