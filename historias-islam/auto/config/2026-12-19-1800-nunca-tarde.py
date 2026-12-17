# Estilo Noche · SE RINDE vs VUELVE · "¿Sabes qué le dice Allah… a quien cree que ya es tarde?" (Corán 39:53, sura Az-Zumar)
# Explorar: ESPERANZA y misericordia (no miedo), con gancho «¿Sabes qué…?» para Instagram.
# Día 1: dos personas, cada una junto a su MONTAÑA DE PIEDRAS OSCURAS (sus errores); caen más piedras.
# Uno piensa «YA ES TARDE» (bocadillo), se sienta abrazado a las rodillas y una nube gris le llueve encima; su montaña crece.
# El otro levanta las manos y VUELVE: las piedras de arriba se encienden una a una y suben al cielo como ESTRELLAS.
# Día 10: una montaña llega al cielo; la otra se va deshaciendo. «¿ES DEMASIADO TARDE?» (silencio).
# Aleya: «no desesperéis de la misericordia de Allah; Allah perdona todos los pecados» → toda la montaña se deshace en estrellas,
# el cielo se ilumina y un CAMINO DE LUZ va por el suelo hasta el que se rindió. Día 30: él también se levanta, levanta las
# manos y sus piedras empiezan a encenderse (final de esperanza que enlaza con el principio). Lema «NUNCA ES TARDE. VUELVE.».
# Objetos nuevos (también en piezas.py): montana_piedras (piedras que caen, se encienden y suben como estrellas).
# Uso: python3 2026-12-19-1800-nunca-tarde.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué le dice Allah… a quien cree que ya es tarde?",
         "Los dos han cometido muchos errores.",
         "Uno piensa: para mí ya no hay perdón… y se rinde.",
         "El otro levanta las manos… y vuelve.",
         "Día diez.",
         "¿Es demasiado tarde… para alguno de los dos?",
         "Allah dice en el Corán: oh, siervos Míos que os habéis excedido… no desesperéis de la misericordia de Allah.",
         "Allah perdona todos los pecados.",
         "Día treinta. Y el que se rindió… también levanta las manos.",
         "Nunca es tarde. Vuelve.",
         "¿Qué le dirías tú a alguien que cree que ya es tarde?"]
PAUSAS = [0.3, 0.3, 0.3, 0.6, 1.0, 1.6, 0.3, 0.5, 0.45, 0.4, 1.0]
def SFX(s): return [dict(t=s[3] + 1.2, f=1320, dur=0.8, v=0.05), dict(t=s[6] + 0.2, f=660, dur=2.0, v=0.07),
                    dict(t=s[6] + 0.35, f=990, dur=2.0, v=0.05), dict(t=s[7] + 0.3, f=1320, dur=1.4, v=0.05),
                    dict(t=s[8] + 1.8, f=1480, dur=1.2, v=0.05), dict(t=s[9] + 0.2, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-19-1800-nunca-tarde.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.12)
s0, s1, s2, s3, t10, tq, th1, th2, t30, tfin, task = starts
print("DUR", DUR, starts)

TEAL = (130, 240, 232)
XL, ML = 190, 380          # se rinde / su montaña
XR, MR = 880, 690          # vuelve / su montaña
LXL, RXL = 270, 790

# ---------------- objeto nuevo: montaña de piedras ----------------
def _pos_piedras(cx, filas=(6, 5, 4, 3, 2, 1, 1), r=22, seed=3):
    rnd = random.Random(seed); out = []
    for j, n in enumerate(filas):
        for i in range(n):
            out.append((cx + (i - (n - 1) / 2) * 44 + rnd.uniform(-5, 5), GY - r - 2 - j * 36 + rnd.uniform(-3, 3), rnd.uniform(0, 6.28), r + rnd.uniform(-3, 4)))
    return out

def montana_piedras(d, g, cx, n, t, luz=0.0, ida=0.0, t_caida=None, seed=3, alpha=255, gris=(92, 86, 96)):
    """Montaña de piedras oscuras (errores) con n piedras (fraccionario: la última cae desde arriba).
    luz: cuántas piedras (desde arriba) están encendidas; ida: cuántas (desde arriba) ya se han ido (subieron como estrellas)."""
    pos = _pos_piedras(cx, seed=seed); N = len(pos)
    n = max(0.0, min(N, n)); nf = int(math.ceil(n))
    for i in range(nf):
        k_top = nf - 1 - i                                     # 0 = la de más arriba
        if k_top < ida: continue
        x, y, rot, r = pos[i]
        caida = min(1.0, n - i)
        if caida < 1: y = lerp(y - 320, y, caida * caida)
        if k_top < luz:
            Z.piedra_luz(d, g, x, y, r=r, alpha=alpha, rot=rot)
        else:
            Z.piedra(d, x, y, r=r, alpha=alpha * min(1, caida * 3), rot=rot, col=gris)
    return pos, nf

SKY = [(560 + (i * 97) % 440, 640 + (i * 53) % 300) for i in range(22)]

def estrellas_de(d, g, t, cx, n_ida, t_idas, seed=3, pos_cielo=SKY, off=0):
    """Dibuja las estrellas que subieron desde la montaña (una por piedra ida)."""
    pos = _pos_piedras(cx, seed=seed)
    for k, t0 in enumerate(t_idas):
        if t < t0: break
        x0, y0 = pos[max(0, 14 - k)][:2]
        Z.estrella_sube(d, g, t, t0, x0, y0, *pos_cielo[(k + off) % len(pos_cielo)], dur=1.6, r=9)

def frame(t):
    bright = 0.05 + 0.05 * seg(t, s3 + 1.0, t10) - 0.04 * seg(t, tq, tq + 0.8) + 0.4 * seg(t, th1 + 0.5, th2 + 1.0) + 0.3 * seg(t, t30 + 1.5, t30 + 3.0)
    bright = max(0.0, bright)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer(); over, do = Z.new_layer()
    # ---------- montaña izquierda (crece; al final se enciende) ----------
    nl = 10 + 5 * seg(t, s1 + 0.2, s1 + 2.0) + 4 * seg(t, s2 + 0.8, s2 + 2.2) + 3 * seg(t, t10 + 0.2, t10 + 1.6)
    luz_l = 4 * seg(t, t30 + 1.8, t30 + 3.0)
    ida_l = 0.0
    montana_piedras(d, g, ML, nl, t, luz=luz_l, seed=3)
    # ---------- montaña derecha (crece igual; luego se enciende y sube) ----------
    nr = 10 + 5 * seg(t, s1 + 0.2, s1 + 2.0)
    # piedras que se van: unas pocas al volver, más el día 10, todas con la aleya
    t_idas = [s3 + 1.0 + 0.45 * i for i in range(4)] + [t10 + 0.3 + 0.4 * i for i in range(4)] + [th2 + 0.1 + 0.18 * i for i in range(7)]
    ida_r = sum(1 for x in t_idas if t >= x)
    luz_r = min(15, ida_r + (1 if t > s3 + 0.6 else 0) + (7 if t > th1 + 1.2 else 0))
    montana_piedras(d, g, MR, nr, t, luz=luz_r, ida=ida_r, seed=4)
    estrellas_de(d, g, t, MR, ida_r, t_idas, seed=4)
    # las de la izquierda, al final, también empiezan a subir
    t_idas_l = [t30 + 2.6 + 0.5 * i for i in range(3)]
    for k, t0 in enumerate(t_idas_l):
        if t >= t0:
            Z.estrella_sube(d, g, t, t0, ML, GY - 260 + 36 * k, 150 + 90 * k, 700 + 50 * (k % 2), dur=1.6, r=9)
    # ---------- bajo el suelo ----------
    hk = 0.35 * seg(t, s2 + 0.8, s2 + 2.2) + 0.35 * seg(t, t10 + 0.3, t10 + 1.8) - 0.4 * seg(t, t30 + 1.5, t30 + 3.0)
    Z.humo_dentro(du, ML - 60, max(0.0, hk), t)
    Z.grietas(d, ML - 40, 0.4 * seg(t, s2 + 1.0, s2 + 2.4) + 0.5 * seg(t, t10 + 0.3, t10 + 1.8), seed=6, col=(120, 70, 80))
    Z.roots(d, 0.3 * seg(t, s3 + 1.0, s3 + 2.4) + 0.3 * seg(t, t10 + 0.3, t10 + 1.8) + 0.4 * seg(t, th2, th2 + 2.0), x0=XR - 40,
            col=tuple(int(lerp(a, b, seg(t, th1, th1 + 2))) for a, b in zip(CREAM, (150, 245, 238))))
    # camino de luz hasta el que se rindió
    kc = seg(t, th2 + 1.4, t30 + 0.8)
    if kc > 0: Z.camino_luz(d, g, lerp(XR, XL - 60, kc), XR, 1.0)
    # ---------- IZQUIERDA: se rinde ----------
    sad = seg(t, s2 + 0.9, s2 + 1.8)
    mira = seg(t, th2 + 1.6, t30)                       # levanta la cabeza hacia la luz
    up = seg(t, t30 + 0.8, t30 + 1.8)
    if up <= 0:
        pl = Z.lerp_pose(P["stand"], P["sad"], sad)
        if mira > 0: pl = Z.lerp_pose(pl, dict(P["sad"], head=(30, -186), neck=(24, -146)), mira)
        figure(d, XL, pl, col=tuple(int(lerp(a, b, 0.35 * sad * (1 - mira))) for a, b in zip(CREAM, (125, 122, 132))))
    else:
        pl = Z.lerp_pose(P["stand"], Z.DUA, seg(t, t30 + 1.4, t30 + 2.0))
        figure(d, XL, pl, col=tuple(int(lerp(a, b, 0.3 * seg(t, t30 + 2.0, t30 + 3.0))) for a, b in zip(CREAM, (205, 255, 250))))
    nube_a = 220 * seg(t, s2 + 1.2, s2 + 2.0) * (1 - seg(t, th2 + 1.0, th2 + 2.2))
    Z.nube(do, XL + 20, 730, nube_a, t, lluvia=1.0)
    pa = 255 * seg(t, s2 + 0.2, s2 + 0.6) * (1 - seg(t, t10 - 0.3, t10))
    Z.pensamiento(d, XL + 50, 820, "YA ES TARDE", alpha=pa, size=32, hacia=(XL + 10, GY - 320))
    # ---------- DERECHA: vuelve ----------
    dua = seg(t, s3 + 0.1, s3 + 0.7)
    joy = seg(t, th2 + 0.6, th2 + 1.2) * (1 - seg(t, t30 + 0.6, t30 + 1.2))
    pr = Z.lerp_pose(P["stand"], Z.espejo(Z.DUA), dua)
    if joy > 0: pr = Z.lerp_pose(pr, P["joy"], joy)
    if t > t30 + 0.6: pr = Z.lerp_pose(P["joy"], Z.espejo(Z.DUA), seg(t, t30 + 0.6, t30 + 1.2))
    figure(d, XR, pr, col=tuple(int(lerp(a, b, 0.3 * seg(t, th1, th1 + 2))) for a, b in zip(CREAM, (205, 255, 250))))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th1 - 0.4, th1)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    la = min(255, la)
    if la > 0: Z.labels(d, t, la, "SE RINDE", "VUELVE", t10, t30, 50, lx=LXL, rx=RXL)
    if t < s1:                                                       # gancho en grande desde el primer fotograma
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ LE DICE ALLAH A QUIEN", W / 2, 520, 36, al); spaced(d, "CREE QUE YA ES TARDE?", W / 2, 590, 44, al)
    Z.subs(d, t, [(s1, s2 - 0.1, "LOS DOS, CON MUCHOS ERRORES"), (s2, s3 - 0.1, "UNO PIENSA: «YA NO HAY PERDÓN»"),
                  (s3, t10 - 0.1, "EL OTRO LEVANTA LAS MANOS… Y VUELVE"),
                  (t10, tq - 0.1, "UNA MONTAÑA CRECE. LA OTRA SE VA AL CIELO"),
                  (t30, tfin - 0.1, "EL QUE SE RINDIÓ… TAMBIÉN VUELVE")])
    if tq <= t < th1 - 0.05:
        al = 255 * seg(t, tq, tq + 0.3) * (1 - seg(t, th1 - 0.35, th1 - 0.05)); sc = 1 + 0.05 * math.sin((t - tq) * 6)
        spaced(d, "¿ES DEMASIADO TARDE", W / 2, 530, int(50 * sc), al); spaced(d, "PARA ALGUNO?", W / 2, 600, int(50 * sc), al)
    Z.fuente(d, t, th1, th2, ["«OH, SIERVOS MÍOS…", "NO DESESPERÉIS DE LA", "MISERICORDIA DE ALLAH»"], "CORÁN 39:53")
    Z.fuente(d, t, th2, t30, ["«ALLAH PERDONA", "TODOS LOS PECADOS»"], "CORÁN 39:53 · SURA AZ-ZUMAR")
    Z.final(d, t, tfin, "NUNCA ES TARDE.", "VUELVE.", task, "¿QUÉ LE DIRÍAS A QUIEN", "CREE QUE YA ES TARDE?")
    return Z.finish(base, fg, glow, bright, over=over, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
