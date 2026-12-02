# Estilo Noche · OLVIDAN vs RECUERDA · "Allah te lo da todo… y un pobre te pide un poco" (Sahih al-Bujari 3464)
# Explorar: HISTORIA REAL impactante (lo que mejor funcionaba en IG con los formatos antiguos) contada en Noche,
# con dilema en 2ª persona en el gancho y giro de «lo invisible»: el pobre era el ángel.
# Línea de tiempo ANTES → DESPUÉS → LA PRUEBA. Un leproso y un calvo (izquierda) y un ciego (derecha). Un ángel los cura
# y les da una camella, una vaca y una oveja; los rebaños llenan el valle. Llega un pobre encorvado con bastón (unas alas
# de luz MUY tenues detrás: solo las ve el espectador). Los dos de la izquierda: «¡LO HEREDÉ!». El ciego: «COGE LO QUE QUIERAS».
# «¿QUIÉN ERA ESE POBRE?» → giro: se abren las alas, el cielo se ilumina sobre el ciego; los otros dos se apagan.
# Objetos nuevos: camello, vaca, oveja y rebaños, manchas del leproso, pelo del calvo, poses CIEGO / NIEGA / POBRE (piezas.py).
# Uso: python3 2026-12-04-1800-tres-hombres.py salida.mp4 [t1 t2 ... para fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["Allah te lo da todo… y un pobre te pide un poco. ¿Qué haces?",
         "El Profeta, la paz sea con él, contó: un leproso, un calvo y un ciego.",
         "Un ángel los curó, y les dio una camella, una vaca y una oveja.",
         "Años después, tenían valles enteros.",
         "Entonces llegó un pobre: dame uno, por Allah, que te curó.",
         "Dos dijeron: esto lo heredé.",
         "El ciego dijo: coge lo que quieras.",
         "¿Quién era ese pobre?",
         "Era el ángel, probándolos. Allah se enfadó con los dos… y se complació con el ciego.",
         "Lo que tienes, te lo dieron.",
         "¿Tú qué habrías dicho? Dímelo abajo."]
PAUSAS = [0.35, 0.35, 0.35, 0.45, 0.35, 0.3, 0.5, 1.7, 0.5, 0.45, 1.0]
def SFX(s): return [dict(t=s[2] + 0.4, f=1320, dur=0.8, v=0.06), dict(t=s[3] + 0.3, f=1320, dur=0.8, v=0.05),
                    dict(t=s[8] - 0.35, f=660, dur=2.0, v=0.08), dict(t=s[8] - 0.2, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-04-1800-tres-hombres.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.12)
s0, s1, s2, tdes, tpru, s5, s6, tq, thad, tfin, task = starts
tgiro = thad - 0.6
print("DUR", DUR, starts)

LP, CL, CG, PM = 120, 330, 770, 545      # leproso, calvo, ciego, pobre
ANG = (130, 240, 232)

def frame(t):
    bright = 0.1 + 0.05 * seg(t, tdes, tdes + 1.5) + 0.8 * seg(t, tgiro, tgiro + 2.4)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    # ---------- bajo el suelo ----------
    Z.grietas(d, 230, seg(t, thad + 1.0, thad + 3.0), seed=6)
    Z.humo_dentro(du, 230, 0.6 * seg(t, thad + 1.0, thad + 3.0), t)
    Z.roots(d, seg(t, s6 + 0.4, s6 + 1.6) * 0.45 + 0.55 * seg(t, tgiro, tgiro + 2.0), x0=CG)
    if t > thad: Z.granos(d, g, CG, seg(t, thad + 0.6, thad + 2.6), t)
    # ---------- rebaños ----------
    gris_l = seg(t, thad + 1.0, thad + 2.6)
    na = 0.0 if t < s2 + 2.0 else 1.0 + 3.0 * seg(t, tdes, tdes + 2.0)
    Z.rebano(d, "camello", 0, 200, na, 0.85, t, alpha=215 * seg(t, s2 + 2.0, s2 + 2.5), gris=gris_l, seed=3)
    Z.rebano(d, "vaca", 220, 470, na, 0.85, t, alpha=215 * seg(t, s2 + 2.4, s2 + 2.9), gris=gris_l, seed=5)
    no = 0.0 if t < s2 + 2.8 else 1.0 + 5.0 * seg(t, tdes, tdes + 2.0)
    Z.rebano(d, "oveja", 640, 1010, no, 0.85, t, alpha=225 * seg(t, s2 + 2.8, s2 + 3.3), seed=8)
    # el ciego da: dos ovejas van hacia el pobre
    if t > s6 + 0.3:
        for i, x0 in enumerate((660, 700)):
            u = seg(t, s6 + 0.3 + 0.3 * i, s6 + 1.8 + 0.3 * i)
            Z.animal(d, "oveja", lerp(x0, PM + 80 + 50 * i, u), 0.85, t, 255, -1, andar=1.0 * (u < 1), seed=i)
    # ---------- personajes ----------
    cura = [seg(t, s2 + 0.3 + 0.45 * i, s2 + 0.8 + 0.45 * i) for i in range(3)]
    dim = int(255 - 95 * gris_l)
    niega = seg(t, s5, s5 + 0.5)
    pl = Z.lerp_pose(P["stand"], Z.NIEGA, niega)
    figure(d, LP, pl, alpha=dim); Z.manchas(d, LP, pl, alpha=230 * (1 - cura[0]))
    figure(d, CL, pl, alpha=dim); Z.pelo(d, CL, pl, alpha=dim * cura[1])
    pc = Z.lerp_pose(Z.CIEGO, P["stand"], cura[2])
    if t > s6: pc = Z.lerp_pose(pc, Z.espejo(P["give"]), seg(t, s6, s6 + 0.5))
    if t > tgiro + 0.6: pc = Z.lerp_pose(pc, P["joy"], seg(t, tgiro + 0.6, tgiro + 1.3))
    figure(d, CG, pc)
    if cura[2] < 1: Z.baston(d, CG + 56, GY - 168, 0.35 + 0.9 * cura[2], largo=230, alpha=255 * (1 - cura[2]))
    for i, x in enumerate((LP, CL, CG)): Z.chispas(d, x, GY - 300, t, s2 + 0.3 + 0.45 * i, seed=11 + i)
    # nombres pequeños
    na_ = 255 * seg(t, s1 + 2.0, s1 + 2.4) * (1 - seg(t, tdes - 0.3, tdes))
    for x, nm in ((LP, "LEPROSO"), (CL, "CALVO"), (CG, "CIEGO")):
        if na_ > 0: spaced(d, nm, x, GY - 380, 26, na_, bold=False, track=0.22, col=(190, 225, 222))
    # el ángel (en la curación: alas de luz que pasan)
    ak = seg(t, s2 - 0.2, s2 + 0.4) * (1 - seg(t, s2 + 1.8, s2 + 2.4))
    if ak > 0: Z.alas_luz(d, g, PM, GY - 420, ak, t, alpha=220 * ak, tam=0.42)
    # el pobre
    if t > tpru - 0.3:
        pa = seg(t, tpru - 0.3, tpru + 0.5)
        x = lerp(PM + 40, PM, pa)
        gk = seg(t, tgiro, tgiro + 1.0)
        Z.alas_luz(d, g, x + 8, GY - 250, 0.45 + 0.55 * gk, t, alpha=pa * (55 + 200 * gk), tam=0.8 + 0.08 * gk)
        lado = -1 if t < s6 else 1
        pp = Z.POBRE if lado > 0 else Z.espejo(Z.POBRE)
        pp = Z.lerp_pose(pp, P["stand"], gk)
        figure(d, x, pp, alpha=int(255 * pa))
        Z.baston(d, x - lado * 20, GY - 150, -lado * 0.15, largo=240, alpha=255 * pa * (1 - gk))
        Z.chispas(d, x, GY - 260, t, tgiro, dur=1.8, n=28, seed=31)
    if t > tgiro: Z.anillos(d, x, GY - 260, t, tgiro, 2.6)
    # ---------- bocadillos ----------
    Z.bocadillo(d, PM - 10, 720, "¿ME DAS UNO, POR ALLAH?", alpha=255 * seg(t, tpru + 0.6, tpru + 0.9) * (1 - seg(t, s5 - 0.3, s5)), size=24, cola=1)
    Z.bocadillo(d, 280, 760, "¡LO HEREDÉ!", alpha=255 * seg(t, s5 + 0.3, s5 + 0.6) * (1 - seg(t, tq - 0.2, tq + 0.1)), size=30, cola=-1)
    Z.bocadillo(d, 720, 720, "COGE LO QUE QUIERAS", alpha=255 * seg(t, s6 + 0.3, s6 + 0.6) * (1 - seg(t, tq - 0.2, tq + 0.1)), size=24, cola=1)
    if t > tgiro: g.ellipse([CG - 260, GY - 420, CG + 260, GY + 40], fill=(80, 230, 225, int(60 * seg(t, tgiro, tgiro + 2.0))))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "OLVIDAN", "RECUERDA", tdes, tpru, 46, lx=230, rx=760, days=("ANTES", "DESPUÉS", "LA PRUEBA"))
    Z.subs(d, t, [(-0.4, s1 - 0.1, "TE LO DA TODO… ¿Y TÚ?"), (s1, s2 - 0.1, "UN LEPROSO, UN CALVO Y UN CIEGO"),
                  (s2, tdes - 0.1, "UN ÁNGEL LOS CURÓ"), (tdes, tpru - 0.1, "VALLES ENTEROS"),
                  (tpru, s5 - 0.1, "LLEGA UN POBRE")])
    Z.pregunta(d, t, tq, thad, "¿QUIÉN ERA ESE POBRE?")
    Z.fuente(d, t, thad, tfin, ["ERA EL ÁNGEL:", "«ALLAH ESTÁ COMPLACIDO", "CONTIGO Y ENFADADO CON", "TUS DOS COMPAÑEROS»"], "SAHIH AL-BUJARI 3464")
    Z.final(d, t, tfin, "LO QUE TIENES,", "TE LO DIERON.", task, "¿TÚ QUÉ HABRÍAS DICHO?", "DÍMELO ABAJO")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
