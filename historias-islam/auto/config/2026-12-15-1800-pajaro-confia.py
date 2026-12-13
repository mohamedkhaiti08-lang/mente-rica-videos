# Estilo Noche · SE QUEDA vs CONFÍA · "¿Sabes por qué un pájaro sale con hambre… y nunca vuelve vacío?" (Jami' at-Tirmidhi 2344)
# Explorar: ANIMALES y lo que hacen (como la hormiga y la yegua) + tawakkul (confiar en Allah haciendo tu parte).
# Un árbol en el centro con un nido: el pájaro tiene la tripa vacía (círculo) y las crías piden. Amanece.
# Izquierda: uno se queda sentado en la cama, preocupado («¿Y SI NO LLEGA?»): bajo el suelo se le enreda una maraña gris.
# Derecha: el otro dice «confío en Allah» y sale, como el pájaro. Día 10: el pájaro vuelve con la tripa llena de luz y da de
# comer a sus crías; el que salió vuelve con una cesta; bajo el suelo, raíces y granos de luz. «¿QUIÉN LE DA DE COMER?» → hadiz.
# Día 30: uno sigue en la cama con la maraña; el otro sale y vuelve en paz. Lema «SAL. Y CONFÍA EN ÉL.».
# Objetos nuevos (en piezas.py): pajaro_tripa (tripa vacía/llena, grano en el pico), vuelo (arco).
# Uso: python3 2026-12-15-1800-pajaro-confia.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un pájaro sale con hambre… y nunca vuelve vacío?",
         "Amanece. Uno se queda en la cama: ¿y si no llega?",
         "El otro dice: confío en Allah. Y sale, como el pájaro.",
         "Día diez. El pájaro vuelve lleno. Otra vez.",
         "¿Quién le da de comer?",
         "El Profeta, la paz sea con él, dijo: si confiarais en Allah como se debe, os daría el sustento como al pájaro: sale por la mañana con hambre, y vuelve por la tarde lleno.",
         "Día treinta. Uno, sigue preocupado. El otro, sale cada mañana… y vuelve en paz.",
         "Sal. Y confía en Él.",
         "¿Qué te preocupa hoy? Escribe: confío en Allah."]
PAUSAS = [0.3, 0.3, 0.3, 0.3, 1.7, 0.35, 0.3, 0.3, 1.0]
def SFX(s): return ([dict(t=s[3] + 0.9, f=1320, dur=0.8, v=0.06), dict(t=s[3] + 1.6, f=1320, dur=0.8, v=0.05),
                     dict(t=s[5] + 0.2, f=660, dur=2.0, v=0.07), dict(t=s[5] + 0.35, f=990, dur=2.0, v=0.05),
                     dict(t=s[6] + 0.2, f=990, dur=1.4, v=0.05)])
GUION = os.path.join(HERE, "2026-12-15-1800-pajaro-confia.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.15)
s0, s1, s2, t10, tq, thad, t30, tfin, task = starts
print("DUR", DUR, starts)

TX = 540                      # árbol con nido
LB0, LB1 = 60, 330            # cama izquierda
XR = 800                      # el que confía
FUERA = 1180                  # fuera de la pantalla (derecha)

def frame(t):
    bright = 0.05 + 0.06 * seg(t, s1, s1 + 2) + 0.42 * seg(t, thad, thad + 2.5) + 0.38 * seg(t, t30, t30 + 2.0)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    # ---------- sol: amanece (s1) y atardece (día 10) ----------
    sy = lerp(GY + 80, GY - 30, seg(t, s1, s1 + 2.5)) if t < t10 else lerp(GY - 30, GY + 80, seg(t, t10 + 1.6, t10 + 3.0))
    if t > t30: sy = lerp(GY + 80, GY - 30, seg(t, t30, t30 + 2.0))
    Z.sol_cielo(d, g, 690, sy, 46, 0.85 * seg(t, s1, s1 + 0.8) * (1 - seg(t, thad, thad + 1.0)) + 0.85 * seg(t, t30, t30 + 1.0))
    # ---------- bajo el suelo ----------
    mar = 0.3 * seg(t, s1, s1 + 2.0) + 0.3 * seg(t, t10, t10 + 2) + 0.4 * seg(t, t30, t30 + 2)
    Z.marana(d, 200, GY + 200, mar, t, alpha=220, seed=5)
    rg = 0.25 * seg(t, s2 + 1.0, s2 + 2.4) + 0.3 * seg(t, t10 + 0.5, t10 + 2.0) + 0.45 * seg(t, t30, t30 + 2.0)
    Z.roots(d, rg, x0=XR + 40)
    Z.granos(d, g, XR + 40, 0.3 * seg(t, t10 + 1.0, t10 + 2.5) + 0.7 * seg(t, t30 + 0.5, t30 + 3.0), t, seed=14, col=(150, 245, 238))
    # ---------- árbol, nido y pájaro ----------
    cx, cy, r = Z.arbol(d, g, TX, 250, 1.0, t, luz=0.5 * seg(t, thad, thad + 2))
    ny = cy - r + 18
    pide = 1.0 if t < t10 + 1.6 else 0.3
    if t > t30: pide = 1.0 if (t30 + 0.3 < t < t30 + 2.6) else 0.3
    Z.nido(d, g, TX, ny, t, crias=3, boca=pide)
    home = (TX + 4, ny - 58)
    out1 = seg(t, s2 + 0.4, s2 + 1.9)                 # sale con hambre (s2)
    back1 = seg(t, t10 + 0.3, t10 + 1.7)              # vuelve lleno (día 10)
    out2 = seg(t, t30 + 0.2, t30 + 1.2); back2 = seg(t, t30 + 1.6, t30 + 2.8)
    if t < s2 + 0.4:
        bx, by, ld = home[0], home[1], 1; lleno = 0.0; gr = 0.0; al_ = 1.0; ale = 0.15
    elif t < t10 + 0.3:
        bx, by, ld = Z.vuelo(out1, home[0], home[1], FUERA, 660, alto=120); lleno = 0.0; gr = 0.0; al_ = 1.0; ale = 1.0
    elif t < t30 + 0.2:
        bx, by, ld = Z.vuelo(back1, FUERA, 660, home[0], home[1], alto=120); ld = -1 if back1 < 1 else 1
        lleno = 1.0; gr = 1 - seg(t, t10 + 1.9, t10 + 2.3); al_ = 1.0; ale = 1.0 if back1 < 1 else 0.15
    elif t < t30 + 1.6:
        bx, by, ld = Z.vuelo(out2, home[0], home[1], FUERA, 660, alto=120); lleno = 0.0; gr = 0.0; al_ = 1.0; ale = 1.0
    else:
        bx, by, ld = Z.vuelo(back2, FUERA, 660, home[0], home[1], alto=120); ld = -1 if back2 < 1 else 1
        lleno = 1.0; gr = 1 - seg(t, t30 + 3.0, t30 + 3.4); al_ = 1.0; ale = 1.0 if back2 < 1 else 0.15
    Z.pajaro_tripa(d, g, bx, by, t, k=2.6, lleno=lleno, grano=gr, lado=ld, aleteo=ale)
    if t10 + 1.8 < t < t10 + 3.0: Z.chispas(d, TX, ny - 20, t, t10 + 1.8, dur=1.2, n=12, col=(250, 225, 150))
    # ---------- IZQUIERDA: se queda en la cama, preocupado ----------
    yl = Z.cama(d, LB0, LB1, almohada="l")
    gris = 0.35 * seg(t, t30, t30 + 2.0)
    col_l = tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, (120, 118, 128)))
    pl = Z.SENTADO_MIEDO if t > s1 else Z.SENTADO_CANSADO
    Z.mini_figure(d, 110, pl, k=0.9, col=col_l, y0=yl)
    hx, hy = 110 + pl["head"][0] * 0.9, yl + pl["head"][1] * 0.9
    pa = 255 * seg(t, s1 + 0.9, s1 + 1.3) * (1 - seg(t, tq - 0.3, tq)) + 255 * seg(t, t30 + 0.4, t30 + 0.8) * (1 - seg(t, tfin - 0.3, tfin))
    Z.pensamiento(d, 250, GY - 360, "¿Y SI NO LLEGA?", alpha=pa, size=26, hacia=(hx + 20, hy - 30))
    Z.interrogantes(d, hx, hy - 40, t, 0.6 * seg(t, s1 + 0.6, s1 + 1.4) * (1 - 0.6 * seg(t, thad, thad + 1)), seed=3, n=4, r=70)
    # ---------- DERECHA: confía y sale ----------
    walk_out = seg(t, s2 + 1.8, s2 + 3.2)
    walk_in = seg(t, t10 + 0.2, t10 + 1.8)
    walk_out2 = seg(t, t30 + 0.3, t30 + 1.3); walk_in2 = seg(t, t30 + 1.5, t30 + 2.7)
    cesta_n = 0
    if t < s2:
        xr, pr = XR, P["stand"]
    elif t < s2 + 1.8:
        xr, pr = XR, Z.lerp_pose(P["stand"], Z.DUA, seg(t, s2, s2 + 0.4) * (1 - seg(t, s2 + 1.4, s2 + 1.8)))
    elif t < t10 + 0.2:
        xr, pr = lerp(XR, FUERA, walk_out), Z.walk_pose(walk_out * 14)
    elif t < t30 + 0.3:
        xr = lerp(FUERA, XR, walk_in); pr = Z.walk_pose(walk_in * 14) if walk_in < 1 else Z.LLEVA
        if walk_in >= 1: cesta_n = 6
    elif t < t30 + 1.5:
        xr, pr = lerp(XR, FUERA, walk_out2), Z.walk_pose(walk_out2 * 10); cesta_n = 6
    else:
        xr = lerp(FUERA, XR, walk_in2); pr = Z.walk_pose(walk_in2 * 10) if walk_in2 < 1 else Z.lerp_pose(Z.LLEVA, P["joy"], seg(t, t30 + 2.9, t30 + 3.4) * (1 - seg(t, tfin + 0.6, tfin + 1.2)))
        cesta_n = 6 + int(4 * walk_in2)
    if xr < FUERA - 5: figure(d, xr, pr)
    if cesta_n: Z.cesta(d, g, XR - 95, cesta_n)
    if s2 < t < s2 + 1.8:
        Z.bocadillo(d, XR - 70, GY - 400, "TAWAKKALTU ALA ALLAH", alpha=255 * seg(t, s2, s2 + 0.3) * (1 - seg(t, s2 + 1.5, s2 + 1.8)), size=24, cola=1)
    for i in range(6):                                 # huellas de luz donde pisa
        Z.huella(d, g, XR + 40 + 60 * i, 200 * seg(t, s2 + 1.9 + 0.2 * i, s2 + 2.1 + 0.2 * i) * (1 - seg(t, thad, thad + 1)))
    if t > t30 + 2.8:
        Z.destellos(d, g, XR, GY - 400, GY - 40, t, seg(t, t30 + 2.8, t30 + 3.6), seed=8, col=(170, 250, 240))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad)) + 255 * seg(t, t30, t30 + 0.4) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, la, "SE QUEDA", "CONFÍA", t10, t30, 46, lx=250, rx=805)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ SALE CON HAMBRE…", W / 2, 520, 40, al); spaced(d, "Y NUNCA VUELVE VACÍO?", W / 2, 590, 44, al)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO SE QUEDA: «¿Y SI NO LLEGA?»"), (s2, t10 - 0.1, "EL OTRO CONFÍA EN ALLAH… Y SALE"),
                  (t10, tq - 0.1, "EL PÁJARO VUELVE LLENO. OTRA VEZ."),
                  (t30, tfin - 0.1, "UNO, PREOCUPADO. EL OTRO, EN PAZ")])
    Z.pregunta(d, t, tq, thad - 0.1, "¿QUIÉN LE DA DE COMER?")
    Z.fuente(d, t, thad, t30, ["«SI CONFIARAIS EN ALLAH", "COMO SE DEBE, OS DARÍA", "EL SUSTENTO COMO", "AL PÁJARO»"], "JAMI' AT-TIRMIDHI 2344")
    Z.final(d, t, tfin, "SAL.", "Y CONFÍA EN ÉL.", task, "¿QUÉ TE PREOCUPA HOY?", "ESCRIBE «CONFÍO EN ALLAH»")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
