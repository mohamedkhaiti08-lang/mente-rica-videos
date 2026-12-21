# Estilo Noche · SE TAPA vs ESCUCHA · "¿Sabes qué está haciendo el trueno… cuando suena?" (Corán 13:13)
# Apuesta segura (variante de la lluvia del 20 dic, 2.769 TikTok / 2.306 IG): cielo y naturaleza de noche + amenaza (tormenta)
# + gancho «¿Sabes qué…?». Vídeo corto de la prueba 22-27 dic (25-28 s, giro antes del segundo 15).
# Tormenta de noche: uno se agacha y se tapa la cabeza; el otro mira arriba. Cada trueno = ondas grises dentadas (ruido).
# Día 10: más fuerte. «¿SOLO ES RUIDO?» → Corán 13:13: las ondas se vuelven anillos de luz, suben estrellitas a la nube,
# aparecen alas de luz (los ángeles, sin cuerpo ni rostro). Día 30: los dos de pie dicen Subhanallah; el cielo se vuelve turquesa.
# Objetos nuevos (en piezas.py): relampago, destello, ondas_trueno, poses TAPA_CABEZA, MIRA_ARRIBA, MANOS_CIELO.
# Uso: python3 2026-12-23-1200-trueno.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué está haciendo el trueno… cuando suena?",
         "Uno se tapa la cabeza.",
         "El otro mira arriba… y escucha.",
         "Día diez. Truena más fuerte.",
         "¿Solo es ruido?",
         "Alá dice en el Corán: el trueno glorifica Su alabanza…",
         "y los ángeles también, por temor a Él.",
         "Día treinta. Truena… y los dos dicen: Subhanalá.",
         "No es solo ruido.",
         "¿Y tú? Cuando truene… ¿qué dirás?"]
PAUSAS = [0.4, 0.35, 0.6, 0.4, 1.4, 0.3, 0.6, 0.5, 0.4, 1.4]
def SFX(s): return [dict(t=s[5] + 2.2, f=660, dur=2.0, v=0.07), dict(t=s[5] + 2.35, f=990, dur=2.0, v=0.05),
                    dict(t=s[7] + 2.4, f=1320, dur=1.2, v=0.05), dict(t=s[8] + 0.1, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-23-1200-trueno.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.03)
s0, s1, s2, t10, tq, th1, th2, t30, tfin, task = starts
print("DUR", DUR, starts)

XL, XR = 270, 780
TL = th1 + 2.2                                            # «el trueno glorifica…»: el ruido se vuelve luz
# truenos: (instante, x del rayo, semilla, fuerza)
TRUENOS = [(-0.05, 520, 1, 0.8), (s1 + 0.2, 600, 2, 0.9), (s2 + 0.9, 470, 3, 0.9), (t10 + 0.15, 560, 4, 1.0),
           (t10 + 1.3, 430, 5, 1.0), (TL, 540, 6, 1.0), (t30 + 1.0, 500, 7, 1.0)]

def flash(t, t0): return 0.0 if t < t0 else math.exp(-(t - t0) * 5.5)

def frame(t):
    luz = seg(t, TL, TL + 1.4)
    fl = max(flash(t, a) * f for a, _, _, f in TRUENOS)
    bright = 0.04 + 0.06 * fl + 0.33 * luz + 0.3 * seg(t, t30 + 1.2, t30 + 3)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    Z.destello(du, fl * (1 - 0.6 * luz))
    # ---------- cielo: nubes de tormenta ----------
    Z.banco_nubes(du, t, 255, y=712, luz=0.55 * luz + 0.3 * fl * (1 - luz), seed=11)
    for a, x, sd, f in TRUENOS:
        k = flash(t, a)
        if k > 0.02: Z.relampago(d, g, x, 740, GY - 6, k * f, seed=sd, col=tuple(int(lerp(p, q, luz)) for p, q in zip((225, 240, 255), (170, 250, 245))))
    # ---------- ondas del trueno ----------
    for i, (a, x, sd, f) in enumerate(TRUENOS):
        Z.ondas_trueno(d, g, x, 760, t, a + 0.12, dur=2.0, luz=1.0 if a >= TL - 0.01 else 0.0, rmax=470 * f, seed=i)
    # ---------- lluvia fina ----------
    Z.lluvia(d, g, t, k=0.45 * (1 - 0.5 * seg(t, t30 + 1.5, t30 + 3)), luz=luz, y0=770)
    # ---------- bajo el suelo: raíces del que escucha ----------
    Z.roots(d, 0.2 * seg(t, s2 + 1, t10) + 0.25 * seg(t, t10, tq) + 0.55 * seg(t, TL, TL + 3), x0=XR,
            col=tuple(int(lerp(a, b, luz)) for a, b in zip(CREAM, (150, 245, 238))))
    # ---------- IZQUIERDA: se tapa ----------
    ag = seg(t, 0.15, 0.6); le = seg(t, t30 + 0.4, t30 + 1.2)
    temb = 3 * math.sin(t * 40) * fl * ag * (1 - le)
    pl = Z.lerp_pose(P["stand"], Z.TAPA_CABEZA, ag)
    if le > 0: pl = Z.lerp_pose(pl, Z.MIRA_ARRIBA, le)
    if t > t30 + 1.4: pl = Z.lerp_pose(pl, Z.MANOS_CIELO, seg(t, t30 + 1.4, t30 + 2.1))
    gris = 0.45 * ag * (1 - le)
    figure(d, XL + temb, pl, col=tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, (120, 118, 130))))
    # ---------- DERECHA: escucha ----------
    mi = seg(t, s2 + 0.1, s2 + 0.8)
    pr = Z.lerp_pose(P["stand"], Z.MIRA_ARRIBA, mi)
    if t > TL + 0.4: pr = Z.lerp_pose(pr, Z.MANOS_CIELO, seg(t, TL + 0.4, TL + 1.2))
    figure(d, XR, pr, col=tuple(int(lerp(a, b, 0.45 * luz)) for a, b in zip(CREAM, (205, 255, 250))))
    if luz > 0: g.ellipse([XR - 140, GY - 400, XR + 140, GY + 20], fill=(80, 230, 225, int(70 * luz)))
    # estrellitas que suben del que dice Subhanallah hasta las nubes
    for j in range(6):
        Z.estrella_sube(d, g, t, TL + 0.6 + 0.55 * j, XR + 30 * math.sin(j), GY - 330, 300 + 110 * j, 760, dur=1.5, r=10)
    for j in range(4):
        Z.estrella_sube(d, g, t, t30 + 1.6 + 0.5 * j, XL + 20 * math.sin(j), GY - 330, 200 + 220 * j, 760, dur=1.5, r=10)
    # ---------- los ángeles: alas de luz bajo las nubes ----------
    al_k = seg(t, th2, th2 + 1.0) * (1 - seg(t, tfin - 0.6, tfin))
    if al_k > 0:
        for x_, ph in ((130, 0.0), (540, 0.7), (950, 1.4)):
            Z.alas_luz(d, g, x_, 806 + 6 * math.sin(t * 1.5 + ph), al_k, t + ph, alpha=230 * al_k, tam=0.36)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th1 - 0.4, th1)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, min(255, la), "SE TAPA", "ESCUCHA", t10, t30, 46, lx=280, rx=780)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ ESTÁ HACIENDO", W / 2, 505, 42, al); spaced(d, "EL TRUENO CUANDO SUENA?", W / 2, 575, 38, al, track=0.22)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO SE TAPA LA CABEZA"), (s2, t10 - 0.1, "EL OTRO MIRA ARRIBA Y ESCUCHA"),
                  (t10, tq - 0.1, "TRUENA MÁS FUERTE"), (t30, tfin - 0.1, "LOS DOS: «SUBHANALLAH»")])
    Z.pregunta(d, t, tq, th1 - 0.05, "¿SOLO ES RUIDO?")
    Z.fuente(d, t, th1 + 0.3, t30, ["«EL TRUENO GLORIFICA", "SU ALABANZA, Y TAMBIÉN", "LOS ÁNGELES, POR", "TEMOR A ÉL»"], "CORÁN 13:13", ref_t=1.6)
    Z.final(d, t, tfin, "NO ES SOLO RUIDO.", "ES ALABANZA.", task, "¿Y TÚ? CUANDO TRUENE…", "¿QUÉ DIRÁS?")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
