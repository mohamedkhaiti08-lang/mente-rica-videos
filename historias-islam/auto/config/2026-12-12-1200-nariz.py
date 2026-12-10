# Estilo Noche · SIGUE SIN MÁS vs VA AL AGUA · "¿Sabes dónde pasa la noche el shaitán? Más cerca de lo que crees." (Sahih al-Bujari 3295)
# Apuesta segura (12:00): «lo invisible en casa y de noche» (casa Al-Baqara 1.618 y puerta 1.597 TikTok; vaso 1.256, manos 1.342 IG).
# Metáfora nueva: una LUPA sobre la cabeza de cada uno con un «?» desde el primer fotograma (la respuesta se guarda hasta el giro).
# Dos camas. Algo de humo baja y se mete en la lupa. Suena la alarma: uno se levanta y sigue; el otro va al LAVABO. «¿DÓNDE SE ESCONDE?»
# → el «?» se abre: perfil de una cara y la sombra durmiendo en lo alto de la nariz. Agua dentro y fuera ×3 (1-2-3): la sombra baja,
# sale y se deshace en chispas; canal de luz, raíces y cielo turquesa. En la otra lupa sigue ahí. Lema «AGUA. TRES VECES. / CADA MAÑANA.».
# No dice que dé cansancio: el hadiz no lo dice. Objetos nuevos (piezas.py): lupa_nariz, lavabo, poses LAVA y COGE_AGUA.
# Uso: python3 2026-12-12-1200-nariz.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes dónde pasa la noche el shaitán? Más cerca de lo que crees.",
         "Los dos duermen. Algo se acerca… y se queda.",
         "Suena la alarma. Uno se levanta y sigue.",
         "El otro va directo al agua.",
         "Día diez. Lo lleva encima… y no lo sabe.",
         "¿Dónde se esconde?",
         "En lo alto de la nariz.",
         "Agua dentro, agua fuera. Una.", "Dos.", "Y tres.",
         "El Profeta, la paz sea con él, dijo: al despertar y hacer el wudú, limpiaos la nariz tres veces: el shaitán pasa la noche en ella.",
         "Agua. Tres veces. Cada mañana.",
         "¿Lo sabías? Dime sí o no."]
PAUSAS = [0.25, 0.35, 0.35, 0.6, 0.3, 1.35, 0.6, 0.6, 0.65, 1.3, 0.35, 0.35, 0.6]
def SFX(s): return [dict(t=s[6], f=880, dur=1.2, v=0.06), dict(t=s[7] + 1.9, f=1320, dur=0.7, v=0.05), dict(t=s[8] + 0.1, f=1480, dur=0.7, v=0.05),
                    dict(t=s[9] + 0.2, f=1760, dur=0.9, v=0.06), dict(t=s[9] + 0.9, f=660, dur=2.0, v=0.08), dict(t=s[9] + 1.05, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-12-1200-nariz.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.18)
s0, s1, s2, s3, t10, tq, trev, w1, w2, w3, thad, tfin, task = starts
print("DUR", DUR, starts)
tlimpio = w3 + 0.75
SOMBRA = (112, 100, 138)
LB0, LB1, RB0, RB1 = 60, 360, 580, 880
XL, XR = 110, 625                        # de pie
CL, CR = (335, 742), (835, 742)          # lupas
CIC = [(w1 + 0.1, ends[7] + 0.35), (w2 - 0.2, w2 + 0.75), (w3 - 0.2, w3 + 0.8)]   # ciclos de agua

def frame(t):
    dia = seg(t, s2, s2 + 1.2) * (1 - seg(t, t10 - 0.3, t10 + 0.1)) + seg(t, t10 + 0.2, t10 + 1.2)
    bright = 0.08 + 0.12 * dia + 0.68 * seg(t, tlimpio, tlimpio + 2.2)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer(); over, do = Z.new_layer()
    noche = 1 - seg(t, s2, s2 + 1.0)
    Z.luna(d, g, 540, 690, alpha=255 * noche)
    Z.humo_dentro(du, 200, 0.35 * seg(t, s2 + 1.6, s3) + 0.3 * seg(t, t10, t10 + 1.2) + 0.35 * seg(t, w3, w3 + 1.6), t)
    Z.grietas(d, 200, seg(t, w3 + 0.4, w3 + 2.4), seed=6)
    Z.roots(d, 0.25 * seg(t, s3 + 1.0, s3 + 2.4) + 0.2 * seg(t, t10 + 0.6, t10 + 1.8) + 0.12 * sum(seg(t, b, b + 0.6) for _, b in CIC) + 0.19 * seg(t, tlimpio, tlimpio + 2), x0=790)
    sol = seg(t, thad - 0.2, tfin)
    if sol > 0: Z.sol_cielo(d, g, 400, lerp(GY + 60, GY - 40, sol), 62, sol)
    # ---------- camas y figuras ----------
    upL = seg(t, s2 + 1.0, s2 + 1.9); upR = seg(t, s3 - 0.5, s3 + 0.3)
    for (b0, b1, up, xs, cm) in ((LB0, LB1, upL, XL, (70, 84, 98)), (RB0, RB1, upR, XR, (60, 110, 112))):
        ba = 255 * (1 - seg(up, 0.5, 1))
        if ba > 0:
            y = Z.cama(d, b0, b1, almohada="l", alpha=ba)
            if up < 0.5: Z.tumbar(d, b1 - 8, 1, y, lado=-1, alpha=255 * (1 - up * 2)); Z.manta(d, b0 + 112, b1 - 4, y, alpha=255 * (1 - up * 2), col=cm)
        if up < 0.1 and t > 0.1: Z.zzz(d, b0 + 20, GY - 150, t, alpha=150)
    suena = seg(t, s2, s2 + 0.15) * (1 - seg(t, s2 + 1.1, s2 + 1.4))
    if t < s3 + 0.5: Z.despertador(d, 470, GY - 34, t, suena=suena, alpha=255 * (1 - seg(t, s3, s3 + 0.5)))
    if upL > 0.5:                                         # uno se levanta, mira el móvil y sigue
        ph = seg(t, s2 + 2.0, s2 + 2.5)
        figure(d, XL, Z.lerp_pose(P["stand"], Z.PHONE, ph), alpha=int(255 * seg(upL, 0.5, 1) * (1 - 0.3 * seg(t, tlimpio, tlimpio + 1.5))))
        if ph > 0.8: Z.movil(d, g, XL + 34, GY - 272)
    lav = 0.0
    if upR > 0.5:
        va = seg(t, s3 + 0.1, s3 + 0.5)
        # se lava: coge agua y la lleva a la nariz (dos veces en el día 1, en bucle en el giro)
        def ciclo(tt):
            for a, b in [(s3 + 0.7, s3 + 1.5), (t10 + 0.5, t10 + 1.4), (t10 + 1.5, t10 + 2.4)] + CIC:
                if a - 0.45 <= tt < b + 0.25: return seg(tt, a - 0.4, a - 0.05) * (1 - seg(tt, b, b + 0.25))
            return 0.0
        lav = ciclo(t)
        pose = Z.lerp_pose(P["stand"], Z.COGE_AGUA, va * (1 - seg(t, tlimpio + 0.1, tlimpio + 0.6)))
        pose = Z.lerp_pose(pose, Z.LAVA, lav)
        pose = Z.lerp_pose(pose, P["joy"], seg(t, tlimpio + 0.6, tlimpio + 1.2) * (1 - seg(t, thad + 1.0, thad + 1.8)))
        for q0 in (thad + 2.6, thad + 4.9):               # ya con wudú, reza (dos postraciones mientras se lee la fuente)
            pose = Z.lerp_pose(pose, Z.a_sujud(1.0, izquierda=False), seg(t, q0, q0 + 0.8) * (1 - seg(t, q0 + 1.3, q0 + 2.0)))
        rz = seg(t, thad + 0.6, thad + 1.6)
        if rz > 0: Z.alfombra(d, g, XR - 70, XR + 210, alpha=255 * rz, luz=rz)
        figure(d, XR, pose, alpha=int(255 * seg(upR, 0.5, 1)))
        la_ = 255 * seg(t, s3, s3 + 0.5) * (1 - seg(t, thad + 0.2, thad + 1.0))
        Z.lavabo(d, g, 748, t, agua=va * (1 - seg(t, tlimpio + 0.2, tlimpio + 0.6)), alpha=la_)
        if lav > 0.7:
            for j in range(6):
                q = (t * 1.8 + j / 6) % 1
                Z.gota(d, g, XR + 72 + 12 * math.sin(j * 2.3), GY - 236 + 80 * q, r=5, alpha=230 * lav * (1 - q))
    # ---------- sombras: rondan, llegan a cada lupa y se meten ----------
    ronda = seg(t, 0.6, 1.8) * (1 - seg(t, s1 + 1.4, s1 + 2.2))
    for i, (sx, c) in enumerate(((505, CL), (995, CR))):
        if ronda > 0: Z.sombra_sale(du, sx + 14 * math.sin(t + i), 0.62, ronda, 235, t, seed=i, col=SOMBRA)
        a0 = s1 + 1.0 + 0.25 * i
        if a0 < t < a0 + 1.7: Z.hilo_sombra(do, sx, GY - 190, c[0], c[1], seg(t, a0, a0 + 1.0), t, alpha=240 * (1 - seg(t, a0 + 1.1, a0 + 1.7)), col=(138, 112, 178))
    # ---------- lupas ----------
    rev = seg(t, trev - 0.1, trev + 0.5); van = 1 - seg(t, thad - 0.2, thad + 0.3)
    r = 138 + 22 * rev + 8 * max(0, 1 - abs(t - trev - 0.3) * 3)
    hL = (lerp(LB0 + 46, XL + 30, upL), lerp(GY - 100, GY - 318, upL)); hR = (lerp(RB0 + 46, XR + 30, upR), lerp(GY - 100, GY - 318, upR))
    if lav > 0: hR = (XR + 30 + 30 * lav, GY - 318 + 22 * lav)
    ag, baj = 0.0, 0.0
    for i, (a, b) in enumerate(CIC):
        if a <= t < b: ag = (t - a) / (b - a)
        baj += (0.34 if i < 2 else 1.1) * seg(t, lerp(a, b, 0.5), b)
    limpio = seg(t, tlimpio - 0.1, tlimpio + 0.6)
    ap = seg(t, -0.5, 0.0) * van * 255
    Z.lupa_nariz(fg, d, g, CL[0], CL[1], r, t, revela=rev, alpha=ap, hacia=hL)
    Z.lupa_nariz(fg, d, g, CR[0], CR[1], r, t + 1, revela=rev, alpha=ap, hacia=hR, agua=ag, sombra_u=1 - baj, sombra_k=1 - seg(t, tlimpio - 0.25, tlimpio + 0.05), limpio=limpio)
    Z.chispas(d, CR[0] + 110, CR[1] + 90, t, tlimpio - 0.15, dur=1.5, n=26, seed=5)
    if rev > 0.5 and van > 0.5:                           # contador 1-2-3
        n = sum(t >= lerp(a, b, 0.5) for a, b in CIC)
        if n: spaced(d, f"{n}/3", CR[0], 940, int(44 * (1 + 0.3 * max(0, 1 - abs(t - lerp(*CIC[n - 1], 0.5) - 0.1) * 4))), 255 * van, col=(130, 240, 232))
    if t > tlimpio: g.ellipse([XR - 170, GY - 440, XR + 260, GY + 30], fill=(80, 230, 225, int(80 * seg(t, tlimpio, tlimpio + 2))))
    Z.anillos(d, XR, GY - 230, t, tlimpio + 0.5, 2.4)
    # ---------- textos ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "SIGUE SIN MÁS", "VA AL AGUA", t10, w1, 46, lx=270, rx=760)
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿DÓNDE PASA LA NOCHE EL SHAITÁN?"), (s1, s2 - 0.1, "ALGO SE ACERCA… Y SE QUEDA"),
                  (s2, s3 - 0.1, "UNO SE LEVANTA Y SIGUE"), (s3, t10 - 0.1, "EL OTRO VA AL AGUA"), (t10, tq - 0.1, "LO LLEVA ENCIMA… Y NO LO SABE"),
                  (trev, w1 - 0.1, "EN LO ALTO DE LA NARIZ"), (w1, thad - 0.2, "AGUA DENTRO… AGUA FUERA")])
    Z.pregunta(d, t, tq, trev - 0.1, "¿DÓNDE SE ESCONDE?")
    Z.fuente(d, t, thad, tfin, ["«…QUE SE LIMPIE LA NARIZ", "TRES VECES, PORQUE", "EL SHAITÁN PASA LA NOCHE", "EN LO ALTO DE ELLA»"], "SAHIH AL-BUJARI 3295")
    Z.final(d, t, tfin, "AGUA. TRES VECES.", "CADA MAÑANA.", task, "¿LO SABÍAS? DIME SÍ O NO", "Y MÁNDASELO A QUIEN MADRUGA")
    return Z.finish(base, fg, glow, bright, under=under, over=over)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
