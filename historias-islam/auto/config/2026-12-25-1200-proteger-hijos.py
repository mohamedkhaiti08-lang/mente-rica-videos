# Estilo Noche · LO ARROPA vs LO PROTEGE · "¿Sabes qué palabras decía el Profeta para proteger a sus nietos?" (Sahih al-Bujari 3371)
# APUESTA SEGURA (viernes: apuesta a las 12:00): «amenaza invisible en casa y de noche» + niños (niños al anochecer 1.384 TikTok / 1.281 IG)
# + algo útil y guardable (la dua en pantalla). Dos casas, dos niños en la cama. Uno solo arropa a su hijo y apaga la luz; el otro le pone
# la mano encima y dice unas palabras. Día 10: un ojo se abre en la ventana, una sombra sale de la tierra y un escorpión se acerca.
# Giro: la dua, y tres cúpulas de luz (SHAITÁN, BICHOS, MAL DE OJO) que los echan uno a uno. Día 30: el otro padre también la aprende.
# Objetos nuevos (piezas.py): ojo_mal, escorpion, anillos_dua, ARROPA, MANO_ENCIMA.
# Uso: python3 2026-12-25-1200-proteger-hijos.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué palabras decía el Profeta… para proteger a sus nietos?",
         "De noche. Uno arropa a su hijo… y apaga la luz.",
         "El otro le pone la mano encima… y dice unas palabras.",
         "Día diez. Algo se acerca a la ventana.",
         "¿Qué palabras son?",
         "Os pongo bajo las palabras perfectas de Alá… de todo shaitán, de todo bicho… y de todo mal de ojo.",
         "Así protegía el Profeta, la paz sea con él, a Hasan y a Husain… como Ibrahim a sus hijos.",
         "Día treinta. El otro también las aprende.",
         "Guárdalas… y dilas cada noche.",
         "¿Y tú? ¿Se las dices a los tuyos?"]
PAUSAS = [0.3, 0.3, 0.45, 0.3, 1.2, 0.35, 0.4, 0.35, 0.35, 1.3]
L5 = LINES[5]
def frac(w): return (L5.index(w) + len(w) * 0.4) / len(L5)
def SFX(s):
    d5 = 6.2
    return [dict(t=s[5] + frac("shaitán") * d5, f=660, dur=1.6, v=0.06), dict(t=s[5] + frac("bicho") * d5, f=880, dur=1.6, v=0.055),
            dict(t=s[5] + frac("mal de ojo") * d5, f=990, dur=2.0, v=0.06), dict(t=s[7] + 1.2, f=1320, dur=1.4, v=0.05), dict(t=s[8] + 0.05, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-25-1200-proteger-hijos.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, s2, t10, tq, th, th2, t30, tfin, task = starts
d5 = ends[5] - th
R1, R2, R3 = (th + frac(w) * d5 for w in ("shaitán", "bicho", "mal de ojo"))
print("DUR", DUR, starts, R1, R2, R3)

HL0, HL1, HR0, HR1 = 30, 505, 575, 1050
LB0, LB1, RB0, RB1 = 70, 360, 720, 1010
XPL, XPR = 450, 630                      # padres
KL, KR = 150, 950                        # pies de los niños tumbados (cabeza hacia el padre)
WLX, WRX, WY = 330, 880, GY - 320        # ventanas
TEAL = (130, 240, 232)

def frame(t):
    lu = seg(t, t30 + 0.4, t30 + 2.5)
    bright = 0.05 + 0.05 * seg(t, R3, R3 + 1.5) + 0.35 * lu + 0.1 * seg(t, tfin, tfin + 1.5)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    sh, sd = Z.new_layer()
    Z.luna(d, g, 545, 760, r=26, alpha=230)
    # ---------- casas ----------
    Z.casa(d, HL0, HL1, wall_h=380, roof_h=110)
    Z.casa(d, HR0, HR1, wall_h=380, roof_h=110)
    Z.ventana(d, g, WLX, WY, 0.55 * (1 - seg(t, s1 + 1.8, s1 + 2.2)) + 0.3 * lu, w=84, h=84)
    Z.ventana(d, g, WRX, WY, 0.25, w=84, h=84)
    yl = Z.cama(d, LB0, LB1, almohada="l"); yr = Z.cama(d, RB0, RB1, almohada="r")
    # ---------- bajo el suelo: raíces de luz bajo el que protege ----------
    Z.roots(d, 0.25 * seg(t, s2 + 1.5, t10) + 0.35 * seg(t, R1, R3 + 1) + 0.4 * seg(t, t30 + 0.5, tfin + 1), x0=RB0 + 145, col=(160, 245, 238))
    Z.roots(d, 0.45 * seg(t, t30 + 1.0, tfin + 1.5), x0=LB0 + 145, col=(160, 245, 238))
    # ---------- niños ----------
    pes = seg(t, th + 0.8, th + 1.6) * (1 - seg(t, t30 + 1.6, t30 + 2.4))          # pesadilla del niño de la izquierda
    tl = 4 * pes * math.sin(t * 23)
    Z.tumbar(d, KL + tl, 1, yl, lado=1, escala=0.7)
    Z.tumbar(d, KR, 1, yr, lado=-1, escala=0.7)
    arr = seg(t, s1 + 0.4, s1 + 1.2)
    Z.manta(d, LB0 + 20, LB0 + 20 + 190 * max(0.3, arr), yl)
    Z.manta(d, RB1 - 210, RB1 - 20, yr, col=(60, 110, 112))
    if t < th + 0.5 or t > t30 + 2.4: Z.zzz(d, LB1 - 20, yl - 70, t, alpha=170)
    Z.zzz(d, RB0 + 10, yr - 70, t, alpha=170)
    if pes > 0: Z.nube_sueno(sd, LB0 + 100, yl - 200, 0.75 * pes, t, hacia=(LB1 - 40, yl - 40), alpha=240)
    # ---------- padres ----------
    pl = Z.lerp_pose(P["stand"], Z.espejo(Z.ARROPA), arr * (1 - seg(t, s1 + 1.6, s1 + 2.2)))
    ap = seg(t, t30 + 0.2, t30 + 0.9)
    pl = Z.lerp_pose(pl, Z.espejo(Z.MANO_ENCIMA), ap) if False else pl
    if ap > 0: pl = Z.lerp_pose(pl, Z.MANO_ENCIMA, ap)
    figure(d, XPL if ap <= 0 else lerp(XPL, XPL - 20, ap), pl)
    if ap > 0: Z.palabras_suben(d, g, "«OS PONGO BAJO…»", 280, GY - 240, seg(t, t30 + 1.0, t30 + 3.0) * (1 - seg(t, t30 + 3.2, t30 + 3.8)), t, size=24)
    me = seg(t, s2 + 0.2, s2 + 0.9)
    pr = Z.lerp_pose(P["stand"], Z.espejo(Z.MANO_ENCIMA), me * (1 - 0.6 * seg(t, t10 + 0.5, t10 + 1.2)) + 0.6 * seg(t, th - 0.2, th + 0.4) * (1 - seg(t, th2, th2 + 0.8)))
    figure(d, XPR, pr, col=tuple(int(lerp(a, b, 0.4 * max(seg(t, R1, R3), lu))) for a, b in zip(CREAM, (205, 255, 250))))
    Z.palabras_suben(d, g, "« · · · »", 720, GY - 380, seg(t, s2 + 1.2, s2 + 3.0) * (1 - seg(t, s2 + 3.1, s2 + 3.6)), t, size=30)
    # cúpula suave tras las palabras (día 1) y anillos en el giro
    Z.cupula(d, g, (RB0 + RB1) / 2 - 35, seg(t, s2 + 2.6, s2 + 3.4) * (1 - seg(t, R1 - 0.2, R1 + 0.3)), t, r=200, ry=0.95)
    kr = [seg(t, R1 - 0.1, R1 + 0.5), seg(t, R2 - 0.1, R2 + 0.5), seg(t, R3 - 0.1, R3 + 0.5)]
    etiquetas = ("SHAITÁN", "BICHOS", "MAL DE OJO") if t < t30 + 0.2 else ("", "", "")
    Z.anillos_dua(d, g, (RB0 + RB1) / 2 - 35, GY, kr, etiquetas, t, rs=(165, 225, 285), ry=0.75, size=21)
    kl = [seg(t, t30 + 1.3, t30 + 1.8), seg(t, t30 + 1.7, t30 + 2.2), seg(t, t30 + 2.1, t30 + 2.6)]
    Z.anillos_dua(d, g, (LB0 + LB1) / 2 + 20, GY, kl, ("", "", ""), t, rs=(165, 225, 285), ry=0.75)
    # ---------- las amenazas ----------
    ap10 = seg(t, t10 + 0.2, t10 + 1.0)
    # ojos en las ventanas
    Z.ojo_mal(d, g, WLX, WY, ap10, t, cierra=seg(t, t30 + 2.1, t30 + 2.6), r=22)
    Z.ojo_mal(d, g, WRX, WY, ap10, t, cierra=seg(t, R3, R3 + 0.5), r=22)
    # sombras que salen de la tierra
    rise = seg(t, t10 + 0.4, t10 + 1.6)
    Z.sombra_trepa(sd, 115, LB0 + 120, yl - 10, seg(t, th + 0.3, th + 1.4) * (1 - seg(t, t30 + 1.3, t30 + 1.8)), rise, 230 * (1 - seg(t, t30 + 1.4, t30 + 2.2)), t, k=0.44, seed=2)
    if t < R1: Z.sombra_sale(sd, 975 - 30 * seg(t, tq, R1), 0.44, rise, 230, t, seed=5)
    else: Z.sombra_huye(sd, 945, 1180, seg(t, R1, R1 + 1.0), 230 * (1 - seg(t, R1 + 0.6, R1 + 1.0)), t, k=0.44, seed=5, hunde=seg(t, R1, R1 + 1.0))
    if t >= t30 + 1.3: Z.sombra_huye(sd, LB0 + 120, -120, seg(t, t30 + 1.3, t30 + 2.3), 230 * (1 - seg(t, t30 + 1.9, t30 + 2.3)), t, k=0.44, seed=2, hunde=seg(t, t30 + 1.3, t30 + 2.3))
    # escorpiones
    if t > t10 + 0.6:
        u = seg(t, t10 + 0.6, th + 0.5); back = seg(t, t30 + 1.7, t30 + 2.7)
        Z.escorpion(d, lerp(lerp(-60, 60, u), -100, back), GY, k=2.0, t=t, lado=-1 if back > 0 else 1, alpha=240 * (1 - seg(t, t30 + 2.4, t30 + 2.8)))
        ur = seg(t, t10 + 0.6, R2); bk = seg(t, R2, R2 + 1.0)
        Z.escorpion(d, lerp(lerp(1150, 1050, ur), 1180, bk), GY, k=2.0, t=t, lado=1 if bk > 0 else -1, alpha=240 * (1 - seg(t, R2 + 0.6, R2 + 1.0)))
    for x0, t0 in ((975, R1), (1040, R2), (WRX, R3)): Z.chispas(d, x0, GY - 60 if x0 != WRX else WY, t, t0, n=14)
    for i, fx in enumerate((540, 600, 520, 640)):
        Z.flor(d, fx, (50 + 12 * (i % 2)) * seg(t, tfin + 0.15 * i, tfin + 1.2 + 0.15 * i))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, min(255, la), "LO ARROPA", "LO PROTEGE", t10, t30, 46, lx=270, rx=790)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ DECÍA EL PROFETA PARA", W / 2, 505, 36, al, track=0.22); spaced(d, "PROTEGER A SUS NIETOS?", W / 2, 565, 40, al, track=0.22)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO LO ARROPA Y APAGA LA LUZ"), (s2, t10 - 0.1, "EL OTRO DICE UNAS PALABRAS"),
                  (t10, tq - 0.1, "ALGO SE ACERCA…"), (t30, tfin - 0.1, "EL OTRO TAMBIÉN LAS APRENDE")])
    Z.pregunta(d, t, tq, th - 0.05, "¿QUÉ PALABRAS SON?")
    Z.fuente(d, t, th + 0.1, t30, ["«OS PONGO BAJO LAS PALABRAS", "PERFECTAS DE ALLAH: DE TODO", "SHAITÁN, DE TODO BICHO", "Y DE TODO MAL DE OJO»"], "SAHIH AL-BUJARI 3371", ref_t=2.6)
    Z.final(d, t, tfin, "GUÁRDALAS.", "DILAS CADA NOCHE.", task, "¿Y TÚ? ¿SE LAS DICES", "A LOS TUYOS?")
    return Z.finish(base, fg, glow, bright, over=sh)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
