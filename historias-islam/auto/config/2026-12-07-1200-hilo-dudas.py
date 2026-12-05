# Estilo Noche · SIGUE EL HILO vs LO CORTA · "¿Te vienen preguntas raras… que no te atreves a decir?" (Sahih al-Bujari 3276 · Sahih Muslim 132)
# Apuesta segura: «lo invisible» de noche (una sombra que susurra) bloqueado por una frase («me refugio en Allah»), como la puerta (1.597),
# la casa con Al-Baqara (1.599) y la ira (sombra que sopla). Emoción: miedo/vergüenza → esperanza (la tarjeta, 1.372).
# Una sola sombra en el centro susurra a los dos (ondas de soplo) y aparecen preguntas: «¿QUIÉN CREÓ ESTO?» → «¿Y ESTO?» → «¿Y A TU SEÑOR…?».
# Cada pregunta enrolla un HILO GRIS alrededor de sus cabezas. Uno sigue el hilo: la MARAÑA crece, manos a la cabeza, acaba sentado
# (DÍA 10 → 30), humo y grietas bajo el suelo. El otro dice «me refugio en Allah»: el hilo se suelta en chispas y la sombra deja de
# susurrarle (vuelve en el día 10 y lo corta otra vez); raíces. Pregunta «¿Y SI TE ASUSTA HABERLO PENSADO?» → giro (Muslim 132):
# «eso es la fe, clara»: se enciende un corazón de luz en el pecho del primero, su maraña cae, la sombra se deshace y el cielo se ilumina.
# Objetos nuevos (en piezas.py): maraña de hilo, interrogantes flotantes.
# Uso: python3 2026-12-07-1200-hilo-dudas.py salida.mp4 [t1 t2 ... para fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Te vienen preguntas raras… que no te atreves a decir?",
         "El shaitán les susurra lo mismo a los dos.",
         "¿Quién creó esto? ¿Y esto?… ¿Y a tu Señor, quién lo creó?",
         "Uno sigue el hilo… y se enreda.",
         "El otro dice: me refugio en Allah. Y lo deja ahí.",
         "Día diez. Día treinta. Uno ya no descansa.",
         "¿Y si te asusta haberlo pensado?",
         "Unos compañeros se lo contaron al Profeta, la paz sea con él. Y él dijo: eso es la fe, clara.",
         "No sigas el hilo. Córtalo.",
         "¿Te ha pasado alguna vez? Escribe abajo: me refugio en Allah."]
PAUSAS = [0.35, 0.4, 0.5, 0.45, 0.8, 0.55, 1.9, 1.1, 0.5, 1.0]
def SFX(s): return [dict(t=s[4] + 1.6, f=1320, dur=0.8, v=0.06), dict(t=s[5] + 1.5, f=1320, dur=0.8, v=0.05),
                    dict(t=s[7] + 3.95, f=660, dur=2.0, v=0.08), dict(t=s[7] + 4.1, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-07-1200-hilo-dudas.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, s3, s4, s5, tq, thad, tfin, task = starts
d2 = ends[2] - s2
Q = [(s2 - 0.1, "¿QUIÉN CREÓ ESTO?"), (s2 + 0.36 * d2, "¿Y ESTO?"), (s2 + 0.55 * d2, "¿Y A TU SEÑOR…?")]
tcut = s4 + 1.6                      # el de la derecha corta el hilo
t10 = s5; t30 = s5 + 0.33 * (ends[5] - s5)
tgiro = thad + 4.0                   # «eso es la fe, clara»
print("DUR", DUR, starts, "giro", tgiro)

XL, XR = 250, 830
SX, SK = 540, 0.9                    # sombra que susurra
SOMBRA = (112, 100, 138)
TEAL = (150, 240, 232)

def pose_izq(t):
    if t < s3: return P["stand"], XL
    if t < t10: return Z.lerp_pose(P["stand"], Z.MIEDO, seg(t, s3, s3 + 0.6)), XL
    if t < tgiro + 0.6:
        p = Z.lerp_pose(Z.SENTADO_MIEDO, Z.SENTADO_CANSADO, seg(t, t30, t30 + 1.0))
        p = Z.lerp_pose(p, Z.SENTADO_DUA, seg(t, tgiro - 0.2, tgiro + 0.4)) if t > tgiro - 0.2 else p
        return p, XL - 40
    p = Z.lerp_pose(P["stand"], P["joy"], seg(t, tgiro + 1.4, tgiro + 2.0) * (1 - seg(t, tfin - 0.4, tfin + 0.2)))
    return p, XL

def frame(t):
    bright = 0.1 + 0.05 * seg(t, tcut, tcut + 1.5) + 0.8 * seg(t, tgiro, tgiro + 2.4)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    Z.luna(d, g, 930, 250, alpha=170)
    # ---------- bajo el suelo ----------
    hk = (0.3 * seg(t, s3 + 0.4, s3 + 2.0) + 0.3 * seg(t, t10, t10 + 1.4) + 0.4 * seg(t, t30, t30 + 1.4)) * (1 - seg(t, tgiro, tgiro + 2.2))
    Z.humo_dentro(du, XL, hk, t)
    Z.grietas(d, XL, seg(t, t30 + 0.3, t30 + 2.0) * (1 - seg(t, tgiro + 0.4, tgiro + 1.6)), seed=4)
    Z.roots(d, 0.3 * seg(t, tcut, tcut + 1.6) + 0.25 * seg(t, t10 + 1.6, t10 + 3.0) + 0.45 * seg(t, tgiro, tgiro + 2.0), x0=XR)
    Z.roots(d, 0.85 * seg(t, tgiro + 0.6, tgiro + 2.8), x0=XL)
    # ---------- la sombra que susurra ----------
    disuelve = seg(t, tgiro, tgiro + 0.9)
    sx = SX - 90 * seg(t, t30, t30 + 1.4)
    sa = 225 * (1 - disuelve)
    Z.sombra(du, sx + 6 * math.sin(t * 1.3), SK * (1 - 0.4 * disuelve), sa, t, col=SOMBRA)
    Z.chispas(d, sx, GY - 150, t, tgiro, dur=1.8, n=28, seed=21)
    mouth = (sx - 10, GY - 200)
    pl, xl = pose_izq(t); hl = (xl + pl["head"][0], GY + pl["head"][1])
    pr = Z.CALMA if s4 <= t < tcut + 1.0 else P["stand"]
    if t > tgiro + 1.4: pr = Z.lerp_pose(P["stand"], P["joy"], seg(t, tgiro + 1.6, tgiro + 2.2) * (1 - seg(t, tfin - 0.4, tfin + 0.2)))
    hr = (XR + pr["head"][0], GY + pr["head"][1])
    # soplo hacia la izquierda: desde que empieza a susurrar hasta el giro
    kl = seg(t, s1, s1 + 0.6) * (1 - seg(t, tgiro - 0.3, tgiro + 0.3))
    Z.soplo(d, mouth[0] - 40, mouth[1], hl[0] + 50, hl[1] + 10, kl, t, alpha=200)
    # soplo hacia la derecha: hasta que lo corta; vuelve un momento en el día 10 y lo vuelve a cortar
    kr = seg(t, s1, s1 + 0.6) * (1 - seg(t, tcut - 0.2, tcut + 0.3)) + seg(t, t10 + 0.1, t10 + 0.5) * (1 - seg(t, t10 + 1.3, t10 + 1.7))
    Z.soplo(d, mouth[0] + 30, mouth[1], hr[0] - 50, hr[1] + 10, kr, t + 0.5, alpha=200)
    # ---------- marañas ----------
    ml = 0.08 * seg(t, s1 + 0.6, s1 + 1.6) + sum(0.08 * seg(t, q0 + 0.2, q0 + 0.8) for q0, _ in Q) + 0.32 * seg(t, s3, s3 + 1.6) \
        + 0.18 * seg(t, t10, t10 + 1.0) + 0.18 * seg(t, t30, t30 + 1.0)
    Z.marana(d, hl[0], hl[1], ml, t, suelta=seg(t, tgiro + 0.3, tgiro + 1.6), seed=3)
    mr = 0.08 * seg(t, s1 + 0.6, s1 + 1.6) + sum(0.08 * seg(t, q0 + 0.2, q0 + 0.8) for q0, _ in Q)
    mr2 = 0.14 * seg(t, t10 + 0.4, t10 + 1.0)
    Z.marana(d, hr[0], hr[1], mr, t, suelta=seg(t, tcut, tcut + 1.0), seed=7)
    Z.marana(d, hr[0], hr[1], mr2, t, suelta=seg(t, t10 + 1.4, t10 + 2.0), seed=8)
    Z.chispas(d, hr[0], hr[1], t, tcut, dur=1.4, n=20, seed=5)
    Z.chispas(d, hr[0], hr[1], t, t10 + 1.4, dur=1.2, n=14, seed=6)
    Z.interrogantes(d, hl[0], hl[1] - 70, t, (0.6 + 0.4 * seg(t, s1, s1 + 1.0)) * (1 - seg(t, tgiro, tgiro + 0.8)), seed=2)
    Z.interrogantes(d, hr[0], hr[1] - 70, t, (0.6 + 0.4 * seg(t, s1, s1 + 1.0)) * (1 - seg(t, tcut, tcut + 0.6)), seed=9, n=4)
    # ---------- figuras ----------
    figure(d, xl, pl)
    figure(d, XR, pr)
    if t > tcut: g.ellipse([XR - 150, GY - 380, XR + 150, GY + 20], fill=(80, 230, 225, int(45 * seg(t, tcut, tcut + 1.2) + 40 * seg(t, tgiro, tgiro + 2))))
    # corazón de luz en el pecho del primero (giro)
    ck = seg(t, tgiro - 0.1, tgiro + 0.6)
    if ck > 0:
        cx_, cy_ = xl + (pl["neck"][0] + pl["hip"][0]) / 2, GY + (pl["neck"][1] * 0.65 + pl["hip"][1] * 0.35)
        Z.corazon_luz(d, g, cx_, cy_, 16 + 6 * ck + 2 * math.sin(t * 4), alpha=255 * ck)
        Z.anillos(d, cx_, cy_, t, tgiro, 2.4)
    if s4 + 0.1 < t < tcut + 0.9:
        Z.bocadillo(d, 640, 745, "ME REFUGIO EN ALLAH", alpha=255 * seg(t, s4 + 0.1, s4 + 0.4) * (1 - seg(t, tcut + 0.5, tcut + 0.9)), size=27, cola=1)
    if t10 + 1.0 < t < t10 + 2.4:
        Z.bocadillo(d, 690, 745, "A'ÚDHU BILLAH", alpha=255 * seg(t, t10 + 1.0, t10 + 1.3) * (1 - seg(t, t10 + 2.0, t10 + 2.4)), size=25, cola=1)
    # ---------- preguntas que susurra ----------
    for i, (q0, txt) in enumerate(Q):
        q1 = Q[i + 1][0] if i + 1 < len(Q) else ends[2] + 0.4
        if q0 <= t < q1:
            al = 255 * seg(t, q0, q0 + 0.2) * (1 - seg(t, q1 - 0.2, q1))
            Z.pensamiento(d, 540, 700, txt, alpha=al, size=30, col=(200, 196, 214), hacia=(mouth[0], mouth[1] - 30))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "SIGUE EL HILO", "LO CORTA", t10, t30, 46, lx=270, rx=760)
    Z.subs(d, t, [(-0.4, s1 - 0.1, "PREGUNTAS QUE NO TE ATREVES A DECIR"), (s1, s2 - 0.2, "LES SUSURRA LO MISMO A LOS DOS"),
                  (s3, s4 - 0.1, "UNO SIGUE EL HILO… Y SE ENREDA"), (s4, t10 - 0.1, "EL OTRO SE REFUGIA EN ALLAH Y LO DEJA"),
                  (t30, tq - 0.1, "UNO YA NO DESCANSA")])
    if s4 + 0.6 <= t < t10:   # fuente de lo que hace el segundo (Bujari 3276)
        spaced(d, "«QUE PIDA REFUGIO EN ALLAH Y LO DEJE»", W / 2, 600, Z.fit("«QUE PIDA REFUGIO EN ALLAH Y LO DEJE»", 28, 760, 0.22),
               230 * seg(t, s4 + 0.6, s4 + 1.0) * (1 - seg(t, t10 - 0.3, t10)), bold=False, track=0.22, col=TEAL)
        spaced(d, "SAHIH AL-BUJARI 3276", W / 2, 645, 26, 210 * seg(t, s4 + 0.8, s4 + 1.2) * (1 - seg(t, t10 - 0.3, t10)), bold=False, col=(190, 225, 222))
    Z.pregunta(d, t, tq, thad, "¿Y SI TE ASUSTA HABERLO PENSADO?")
    if thad <= t < tfin:
        al = 255 * seg(t, thad, thad + 0.5) * (1 - seg(t, tfin - 0.4, tfin))
        lin = ["«NOS VIENEN COSAS QUE", "NO NOS ATREVEMOS A DECIR»"]
        sz = min(Z.fit(l, 46, 760) for l in lin)
        for i, ln in enumerate(lin): spaced(d, ln, W / 2, 300 + 62 * i, sz, al * 0.9 * seg(t, thad + 0.6 * i, thad + 0.6 * i + 0.5), bold=False)
        s3_ = Z.fit("«ESO ES LA FE, CLARA»", 56, 760)
        spaced(d, "«ESO ES LA FE, CLARA»", W / 2, 455, s3_, al * seg(t, tgiro - 0.2, tgiro + 0.3), col=TEAL)
        spaced(d, "SAHIH MUSLIM 132", W / 2, 520, 30, al * 0.85 * seg(t, tgiro + 0.4, tgiro + 0.9), bold=False, col=(190, 225, 222))
    Z.final(d, t, tfin, "NO SIGAS EL HILO.", "CÓRTALO.", task, "¿TE HA PASADO ALGUNA VEZ?", "ESCRIBE: ME REFUGIO EN ALLAH")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
