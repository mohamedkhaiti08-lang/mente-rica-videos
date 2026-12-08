# Estilo Noche · EL FUEGO → EL PARAÍSO · "El último hombre en entrar al Paraíso… ¿sabes qué recibe?" (Sahih Muslim 186)
# Explorar: DÍA DEL JUICIO con escena dramática y giro de ESPERANZA (la regla de «Qué funciona»: tarjeta 1.380, camarero 1.544).
# Variante: un solo personaje que cambia con las veces (1 → 2 → 3) en lugar de los días.
# Un hombre sale del Fuego a gatas por una grieta (llamas y brasas bajo la tierra, a la izquierda). «Ve y entra en el Paraíso»:
# llega a una PUERTA de luz y le parece que está llena (una multitud que tiembla, como un espejismo). Vuelve: «¡ESTÁ LLENO!».
# Una, dos, tres veces (contador). «¿QUÉ LE QUEDA AL ÚLTIMO?» → silencio → giro: aparece el MUNDO (un globo grande) y luego
# diez más en arco; la multitud se desvanece, la puerta se abre del todo y el cielo se ilumina. «¿TE BURLAS DE MÍ?».
# Fuente, lema «SI ESE ES EL ÚLTIMO… ¿Y EL PRIMERO?» (enlaza con el gancho: el último → el primero).
# Objetos nuevos (en piezas.py): puerta del Paraíso que se abre, figura a gatas (gateo_pose), grieta con llamas, fuego bajo tierra, mundos.
# Uso: python3 2026-12-10-1800-ultimo-paraiso.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["El último hombre en entrar al Paraíso… ¿sabes qué recibe?",
         "Sale del Fuego arrastrándose.",
         "Allah le dice: ve, y entra en el Paraíso.",
         "Llega… y le parece que está lleno.",
         "Vuelve: Señor, está lleno.",
         "Otra vez. Y otra.",
         "¿Qué le queda al último?",
         "Allah le dice: tienes como el mundo… y diez veces más.",
         "Y él dice: ¿te burlas de mí, siendo Tú el Rey?",
         "El Profeta, la paz sea con él, lo contó… y se rió.",
         "Si ese es el último… ¿qué tendrá el primero?",
         "¿Qué le pedirías tú a Allah? Escríbelo."]
PAUSAS = [0.35, 0.3, 0.35, 0.3, 0.3, 0.6, 2.3, 0.5, 0.4, 0.45, 0.4, 1.0]
def SFX(s): return [dict(t=s[7] + 0.1, f=660, dur=2.2, v=0.08), dict(t=s[7] + 0.25, f=990, dur=2.2, v=0.06),
                    dict(t=s[7] + 2.4, f=1320, dur=1.2, v=0.05), dict(t=s[7] + 2.8, f=1760, dur=1.2, v=0.04)]
GUION = os.path.join(HERE, "2026-12-10-1800-ultimo-paraiso.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, s3, s4, s5, tq, tg, tb, thad, tfin, task = starts
tdiez = tg + 2.3                   # «y diez veces más»
print("DUR", DUR, starts)

XC, XG = 150, 800                  # grieta del Fuego y puerta del Paraíso
XA = 560                           # donde se para al volver
TEAL = (130, 240, 232)

# ---------- trayectoria del hombre ----------
# (t0, t1, x0, x1, modo) modo: 'gatea', 'anda', 'quieto'
def ruta(t):
    gatea_fin = s2 - 0.1
    R5 = (s5, s5 + 0.55, s5 + 1.1, s5 + 1.65)              # 2.ª y 3.ª vez: va y vuelve rápido
    if t < gatea_fin:
        u = seg(t, -0.6, gatea_fin); return lerp(260, XA - 60, u), "gatea", 0
    if t < s3:
        return XA - 60, "levanta", seg(t, gatea_fin, gatea_fin + 0.8)
    if t < s4:
        u = seg(t, s3, s3 + 1.0); return lerp(XA - 60, XG - 150, u), ("anda" if u < 1 else "quieto"), u
    if t < s5:
        u = seg(t, s4, s4 + 0.9); return lerp(XG - 150, XA - 40, u), ("vuelve" if u < 1 else "quieto"), u
    for i, (a, b) in enumerate(((R5[0], R5[1]), (R5[1], R5[2]), (R5[2], R5[3]))):
        if a <= t < b:
            u = seg(t, a, b)
            x0, x1 = ((XA - 40, XG - 150), (XG - 150, XA - 40), (XA - 40, XG - 150))[i]
            return lerp(x0, x1, u), ("anda" if i % 2 == 0 else "vuelve"), u
    if t < tg:
        u = seg(t, R5[3], R5[3] + 0.8); return lerp(XG - 150, XA - 40, u), ("vuelve" if u < 1 else "quieto"), u
    return XA - 40, "quieto", 1

def veces(t):
    n = 0
    if t >= s4 + 0.4: n = 1
    if t >= s5 + 1.0: n = 2
    if t >= s5 + 2.3: n = 3
    return n

def frame(t):
    calm = seg(t, tg, tg + 2.6)
    bright = 0.07 + 0.83 * calm
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    # ---------- el Fuego (bajo la tierra, a la izquierda) ----------
    fk = 1.0 - 0.6 * calm
    Z.fuego_bajo(du, g, -40, 470, fk, t)
    Z.grieta_fuego(d, g, XC, fk, t)
    # raíces de luz bajo la puerta al final
    Z.roots(d, 0.3 * seg(t, s2 + 0.3, s2 + 1.8) + 0.7 * seg(t, tg + 0.6, tg + 3.0), x0=XG)
    # ---------- la puerta del Paraíso ----------
    abre = 0.25 * seg(t, s3 + 0.6, s3 + 1.2) + 0.75 * seg(t, tg + 0.4, tg + 2.0)
    Z.puerta_paraiso(d, g, XG, abre, t, luz=0.6 + 0.4 * calm, alto=360, ancho=230)
    # multitud que «le parece» que llena la puerta (espejismo que tiembla)
    llena = seg(t, s3 + 0.9, s3 + 1.6) * (1 - seg(t, tg + 0.3, tg + 1.6))
    if llena > 0:
        rnd = random.Random(4)
        for fila, (yy, kk) in enumerate(((GY - 4, 0.42), (GY - 70, 0.36), (GY - 130, 0.31), (GY - 185, 0.27))):
            for j in range(7):
                px = XG - 95 + j * 31 + (fila % 2) * 14 + 3 * math.sin(t * 5 + j + fila)
                al = 150 * llena * (0.7 + 0.3 * math.sin(t * 7 + j * 2 + fila))
                Z.mini_figure(d, px, P["stand"], k=kk, col=(170, 200, 205), alpha=al, y0=yy)
    # ---------- el hombre ----------
    x, modo, u = ruta(t)
    if modo == "gatea":
        figure(d, x, Z.gateo_pose(t * 6))
    elif modo == "levanta":
        figure(d, x, Z.lerp_pose(Z.gateo_pose(0), P["stand"], u))
    elif modo == "anda":
        figure(d, x, Z.walk_pose(t * 8, amp=1.0))
    elif modo == "vuelve":
        figure(d, x, Z.espejo(Z.walk_pose(t * 8, amp=1.0)))
    else:
        if t < tg:
            pose = Z.lerp_pose(P["stand"], P["sad"], seg(t, s5 + 3.0, s5 + 3.6) if t > s5 else 0)
        elif t < tb:
            pose = Z.lerp_pose(P["sad"] if veces(t) else P["stand"], P["stand"], seg(t, tg, tg + 0.8))
        else:
            pose = Z.lerp_pose(P["stand"], P["joy"], seg(t, tb + 1.6, tb + 2.2) * (1 - seg(t, tfin - 0.4, tfin)))
        figure(d, x, pose)
    # bocadillos
    if s4 + 0.2 < t < s5 + 0.2:
        Z.bocadillo(d, 470, 770, "¡SEÑOR, ESTÁ LLENO!", alpha=255 * seg(t, s4 + 0.2, s4 + 0.5) * (1 - seg(t, s5 - 0.1, s5 + 0.2)), size=26, cola=1)
    if s5 + 0.9 < t < s5 + 1.6 or s5 + 2.2 < t < s5 + 2.9:
        Z.bocadillo(d, 470, 770, "¡ESTÁ LLENO!", alpha=230, size=26, cola=1)
    if tb + 0.1 < t < thad + 0.3:
        Z.bocadillo(d, 430, 748, "¿TE BURLAS DE MÍ?", alpha=255 * seg(t, tb + 0.1, tb + 0.4) * (1 - seg(t, thad, thad + 0.3)), size=28, cola=1)
    # ---------- giro: el mundo… y diez veces más ----------
    m1 = seg(t, tg + 0.2, tg + 1.0)
    if m1 > 0:
        dim = (1 - 0.65 * seg(t, thad - 0.3, thad + 0.3)) * (1 - seg(t, tfin - 0.4, tfin + 0.2))
        ar = seg(t, tdiez, tdiez + 0.6)                 # el primero se va a su sitio en el arco
        n = 1 + 10 * seg(t, tdiez + 0.3, tdiez + 2.2)
        ORDEN = [5, 4, 6, 3, 7, 2, 8, 1, 9, 0, 10]       # el mundo en el centro y los diez a los lados
        for j, i in enumerate(ORDEN):
            if j >= n: break
            k_ = min(1, n - j)
            uu = i / 10
            ax, ay = 140 + 800 * uu, 640 + 200 * (uu - 0.5) ** 2
            if i == 5:
                cx, cy, r, al = lerp(540, ax, ar), lerp(720, ay, ar), lerp(95 * m1, 40, ar), 255 * dim
            else:
                cx, cy, r, al = ax, ay, 40 * (0.4 + 0.6 * k_), 255 * dim * k_
            Z.globo(d, g, cx, cy, r, t + i, alpha=al)
    if t > tg:
        Z.destellos(d, g, XA - 40, GY - 420, GY - 40, t, seg(t, tg + 1.0, tg + 2.0), seed=8, col=(170, 250, 240))
        g.ellipse([XA - 210, GY - 440, XA + 130, GY + 30], fill=(80, 230, 225, int(70 * calm)))
    Z.anillos(d, XA - 40, GY - 160, t, tdiez + 0.2, 2.4)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0:
        spaced(d, "EL FUEGO", 270, 330, 46, la); spaced(d, "EL PARAÍSO", 760, 330, 46, la)
        n = veces(t)
        txt = "EL ÚLTIMO EN SALIR" if n == 0 else ("VUELVE: 1 VEZ" if n == 1 else f"VUELVE: {n} VECES")
        pulse = 1 + 0.25 * max(0, 1 - abs(t - (s4 + 0.4)) * 3) + 0.25 * max(0, 1 - abs(t - (s5 + 1.0)) * 3) + 0.25 * max(0, 1 - abs(t - (s5 + 2.3)) * 3)
        spaced(d, txt, W / 2, 400, int(36 * pulse), la * 0.85, col=(200, 225, 222))
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿SABES QUÉ RECIBE?"), (s1, s2 - 0.1, "SALE DEL FUEGO ARRASTRÁNDOSE"),
                  (s2, s3 - 0.1, "«VE, Y ENTRA EN EL PARAÍSO»"), (s3, s4 - 0.1, "LE PARECE QUE ESTÁ LLENO…"),
                  (s5, tq - 0.1, "OTRA VEZ. Y OTRA."),
                  (tg, tb - 0.1, "«EL MUNDO… Y DIEZ VECES MÁS»"), (tb, thad - 0.1, "«¿TE BURLAS DE MÍ, SIENDO TÚ EL REY?»")])
    Z.pregunta(d, t, tq, tg - 0.1, "¿QUÉ LE QUEDA AL ÚLTIMO?")
    Z.fuente(d, t, thad, tfin, ["«TIENES COMO EL MUNDO", "Y DIEZ VECES MÁS»"], "SAHIH MUSLIM 186")
    Z.final(d, t, tfin, "SI ESE ES EL ÚLTIMO…", "¿QUÉ TENDRÁ EL PRIMERO?", task, "¿QUÉ LE PEDIRÍAS TÚ A ALLAH?", "ESCRÍBELO ABAJO")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
