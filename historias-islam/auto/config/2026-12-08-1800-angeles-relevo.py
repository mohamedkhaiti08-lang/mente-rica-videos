# Estilo Noche · SIN REZAR vs REZANDO · "Cada día, unos ángeles preguntan por ti… ¿qué van a contar?" (Sahih al-Bujari 555)
# Explorar: «lo invisible en positivo» (los ángeles que no ves) + acto concreto (Fajr y Asr). Ángeles siempre como ALAS DE LUZ,
# sin cuerpo ni rostro. Línea de tiempo AL FAJR → AL ASR → CADA DÍA (en vez de días).
# Unas alas de luz sobre cada uno. Al amanecer (sol que sale) se hace el RELEVO: unas alas suben y otras bajan. Uno sigue dormido
# (despertador sonando); el otro reza en su ALFOMBRA. Por la tarde (sol al oeste) otro relevo: uno con el móvil, el otro reza otra vez.
# Las alas suben hacia la estrella; «¿CÓMO DEJASTEIS A MIS SIERVOS?» → «LOS DEJAMOS REZANDO… Y LOS ENCONTRAMOS REZANDO»:
# columna de luz sobre el que reza, cielo turquesa, raíces. Final con esperanza: el primero deja el móvil y se va a rezar.
# Objetos nuevos: alfombra de oración, sol que cruza el cielo, relevo de alas.
# Uso: python3 2026-12-08-1800-angeles-relevo.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["Cada día, unos ángeles preguntan por ti. ¿Qué van a contar?",
         "Unos se quedan contigo de noche. Otros, de día.",
         "Y se cruzan en el Fajr.",
         "Uno sigue dormido. El otro, rezando.",
         "Por la tarde… otra vez, en el Asr.",
         "Uno, con el móvil. El otro, rezando.",
         "Suben. Y Allah les pregunta, aunque Él lo sabe mejor: ¿cómo dejasteis a Mis siervos?",
         "Los dejamos rezando… y los encontramos rezando.",
         "Lo contó el Profeta, la paz sea con él.",
         "Que te encuentren rezando.",
         "¿Cuál te cuesta más: el Fajr o el Asr? Escríbelo abajo."]
PAUSAS = [0.35, 0.4, 0.35, 0.55, 0.35, 0.55, 1.4, 0.55, 0.4, 0.5, 1.0]
def SFX(s): return [dict(t=s[2] + 0.2, f=1320, dur=0.8, v=0.05), dict(t=s[4] + 0.2, f=1320, dur=0.8, v=0.05),
                    dict(t=s[7] + 0.05, f=660, dur=2.0, v=0.08), dict(t=s[7] + 0.2, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-08-1800-angeles-relevo.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, tf, s3, ta, s5, tq, t30, thad, tfin, task = starts
print("DUR", DUR, starts)

LB0, LB1 = 60, 360            # cama del que no reza
LXC, RXC = 230, 800
RUG0, RUG1 = 660, 930         # alfombra
XR = 740                      # el que reza (mira a la derecha)
YA = GY - 470                 # altura de las alas sobre cada uno
TEAL = (130, 240, 232)

def rezo(t, a, b):
    """Ciclo de oración entre a y b: de pie → postración → de pie (0..1)."""
    if not (a <= t < b): return 0.0
    ph = (t - a) / 3.2
    return 0.5 - 0.5 * math.cos(2 * math.pi * ph) if ph % 1 < 1 else 0.0

def frame(t):
    fajr = seg(t, tf - 0.3, tf + 1.6); asr = seg(t, ta - 0.3, ta + 1.4); luz = seg(t, t30, t30 + 2.4)
    bright = 0.05 + 0.2 * fajr + 0.1 * asr + 0.65 * luz
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer(); over, do = Z.new_layer()
    # ---------- cielo: luna → sol que sale → sol al oeste ----------
    Z.luna(d, g, 955, 880, alpha=255 * (1 - fajr))
    sx = lerp(lerp(150, 520, seg(t, tf, s3 + 2.0)), 985, asr); sy = lerp(lerp(GY + 40, GY - 90, seg(t, tf - 0.2, s3 + 1.0)), 930, asr)
    Z.sol_cielo(d, g, sx, sy, 44, fajr * (1 - 0.6 * luz))
    yl = Z.cama(d, LB0, LB1, almohada="l")
    # ---------- bajo el suelo ----------
    Z.roots(d, 0.3 * seg(t, s3 + 0.5, s3 + 1.8) + 0.3 * seg(t, s5 + 0.5, s5 + 1.8) + 0.4 * seg(t, t30 + 0.3, t30 + 2.4), x0=RXC)
    # ---------- IZQUIERDA ----------
    sit_l = seg(t, ta + 0.2, ta + 0.9)            # por la tarde, sentado en la cama con el móvil
    up_l = seg(t, thad + 0.2, thad + 1.0)         # al final deja el móvil y se levanta
    if sit_l <= 0:
        Z.tumbar(d, LB1 - 10, 1.0, yl, lado=-1); Z.manta(d, 170, LB1 - 6, yl)
        suena = seg(t, tf, tf + 0.3) * (1 - seg(t, s3 + 2.2, s3 + 2.6))
        Z.despertador(d, 410, GY - 34, t, suena=suena)
        if t < ta - 0.2: Z.zzz(d, 120, yl - 90, t, alpha=200)
    elif up_l <= 0:
        Z.mini_figure(d, 210, Z.SENTADO_MOVIL, k=0.95, y0=yl - 4, alpha=255)
        Z.movil(d, g, 210 + 57, yl - 4 - 122, alpha=255 * (1 - seg(t, tq + 0.5, t30) * 0.0))
        Z.despertador(d, 410, GY - 34, t)
    else:
        walk = seg(t, thad + 1.0, tfin + 0.2)
        xl = lerp(300, 430, walk)
        Z.alfombra(d, g, 330, 560, alpha=255 * seg(t, thad + 0.6, thad + 1.2), luz=0.6 * seg(t, tfin + 0.4, tfin + 1.4))
        if walk < 1:
            figure(d, xl, Z.walk_pose(t * 7, amp=1.0) if walk > 0 else P["stand"], alpha=int(255 * up_l))
        else:
            figure(d, xl, Z.a_sujud(seg(t, tfin + 0.4, tfin + 1.3), izquierda=False))
        Z.despertador(d, 410 if walk <= 0 else 120, GY - 34, t, alpha=255 * (1 - walk))
    # alas sobre el de la izquierda
    xa_l = 220
    if t < tf: Z.alas_luz(d, g, xa_l, YA, 0.6 + 0.4 * seg(t, 0.2, 1.4), t, alpha=200, tam=0.45)
    elif t < tf + 2.0: Z.relevo(d, g, xa_l, YA, YA - 150, seg(t, tf, tf + 2.0), t, tam=0.45)
    elif t < ta: Z.alas_luz(d, g, xa_l, YA, 1.0, t, alpha=200, tam=0.45)
    elif t < ta + 2.0: Z.relevo(d, g, xa_l, YA, YA - 150, seg(t, ta, ta + 2.0), t, tam=0.45)
    elif t < tq: Z.alas_luz(d, g, xa_l, YA, 1.0, t, alpha=200, tam=0.45)
    else:
        u = seg(t, tq, tq + 1.6)
        Z.alas_luz(d, g, xa_l, lerp(YA, YA - 160, u), 1.0, t, alpha=200 * (1 - u), tam=0.45)
    # ---------- DERECHA: reza en su alfombra ----------
    # columna (antes que la figura: ImageDraw reemplaza píxeles) de luz sobre el que reza (respuesta)
    if luz > 0:
        g.polygon([(XR - 60, 260), (XR + 60, 260), (XR + 150, GY), (XR - 150, GY)], fill=(90, 235, 228, int(80 * luz)))
        d.polygon([((XR - 40) * S, 260 * S), ((XR + 40) * S, 260 * S), ((XR + 120) * S, GY * S), ((XR - 120) * S, GY * S)], fill=TEAL + (int(28 * luz),))
    Z.alfombra(d, g, RUG0, RUG1, luz=0.4 * (fajr * (1 - seg(t, s3 + 2.5, ta)) + asr * (1 - seg(t, s5 + 2.4, tq))) + 0.8 * luz)
    k = max(rezo(t, s3 - 0.4, s3 + 2.8), rezo(t, s5 - 0.4, s5 + 2.8), rezo(t, tfin + 0.0, tfin + 3.2))
    if t < s3 - 0.4 and t < tf - 0.3:
        figure(d, XR, Z.CALMA if t > s1 else P["stand"])
    elif luz > 0 and t < tfin:
        figure(d, XR, Z.lerp_pose(Z.CALMA, Z.DUA, seg(t, t30 + 0.3, t30 + 1.0)))
    else:
        figure(d, XR, Z.lerp_pose(Z.CALMA, Z.a_sujud(1.0, izquierda=False), k) if k > 0 else Z.CALMA)
    xa_r = 790
    if t < tf: Z.alas_luz(d, g, xa_r, YA, 0.6 + 0.4 * seg(t, 0.4, 1.6), t, alpha=230, tam=0.45)
    elif t < tf + 2.0: Z.relevo(d, g, xa_r, YA, YA - 150, seg(t, tf, tf + 2.0), t, tam=0.45)
    elif t < ta: Z.alas_luz(d, g, xa_r, YA, 1.0, t, alpha=230, tam=0.45)
    elif t < ta + 2.0: Z.relevo(d, g, xa_r, YA, YA - 150, seg(t, ta, ta + 2.0), t, tam=0.45)
    elif t < tq: Z.alas_luz(d, g, xa_r, YA, 1.0, t, alpha=230, tam=0.45)
    else:
        u = seg(t, tq, tq + 1.6)
        Z.alas_luz(d, g, xa_r, lerp(YA, YA - 160, u), 1.0, t, alpha=230 * (1 - u), tam=0.45)
    # luz que sube con las alas del que reza (lo que vieron)
    for t0 in (tf + 0.2, ta + 0.2):
        if t0 <= t < t0 + 2.2:
            Z.estrella_sube(d, g, t, t0, XR + 20, GY - 320, W / 2, 230, dur=2.2, r=12)
    if tq <= t < t30 + 0.4:
        Z.estrella_sube(d, g, t, tq + 0.2, XR + 20, GY - 320, W / 2, 230, dur=1.8, r=14)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "SIN REZAR", "REZANDO", ta, tq, 46, lx=LXC + 10, rx=RXC - 20, days=("AL FAJR", "AL ASR", "Y SUBEN…"))
    Z.subs(d, t, [(-0.4, s1 - 0.15, "¿QUÉ VAN A CONTAR DE TI?"), (s1, tf - 0.1, "UNOS DE NOCHE. OTROS DE DÍA"),
                  (tf, s3 - 0.1, "SE CRUZAN EN EL FAJR"), (s3, ta - 0.1, "UNO DUERME. EL OTRO REZA"),
                  (ta, s5 - 0.1, "Y OTRA VEZ EN EL ASR"), (s5, tq - 0.1, "UNO, CON EL MÓVIL. EL OTRO, REZANDO")])
    if tq + 2.2 <= t < t30:
        al = 255 * seg(t, tq + 2.2, tq + 2.5) * (1 - seg(t, t30 - 0.3, t30)); sc = 1 + 0.05 * math.sin((t - tq) * 6)
        spaced(d, "¿CÓMO DEJASTEIS", W / 2, 540, int(50 * sc), al); spaced(d, "A MIS SIERVOS?", W / 2, 610, int(50 * sc), al)
    if tq <= t < tq + 2.2:
        Z.subs(d, t, [(tq, tq + 2.2, "Y ALLAH LES PREGUNTA…")])
    if t30 <= t < thad:
        al = 255 * seg(t, t30, t30 + 0.4) * (1 - seg(t, thad - 0.3, thad))
        spaced(d, "«LOS DEJAMOS", W / 2, 500, 46, al); spaced(d, "REZANDO…", W / 2, 565, 46, al)
        a2 = al * seg(t, t30 + 1.3, t30 + 1.7)
        spaced(d, "Y LOS ENCONTRAMOS", W / 2, 650, 46, a2); spaced(d, "REZANDO»", W / 2, 715, 46, a2)
    Z.fuente(d, t, thad, tfin, ["«LOS ÁNGELES SE TURNAN", "Y SE REÚNEN EN", "EL FAJR Y EN EL ASR»"], "SAHIH AL-BUJARI 555")
    Z.final(d, t, tfin, "QUE TE ENCUENTREN", "REZANDO.", task, "¿CUÁL TE CUESTA MÁS:", "EL FAJR O EL ASR?")
    return Z.finish(base, fg, glow, bright, over=over, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
