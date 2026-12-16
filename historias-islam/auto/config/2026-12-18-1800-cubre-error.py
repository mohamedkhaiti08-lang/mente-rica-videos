# Estilo Noche · LO GRABA vs LO CUBRE · "Tu amigo se cae delante de todos… ¿lo grabas?" (Sahih al-Bujari 2442 · 2441)
# Explorar: Día del Juicio con MISERICORDIA y esperanza + dilema cotidiano en segunda persona (grabar y subir el error de otro).
# Día 1: dos amigos se han caído en un charco delante de la gente (dos mirones se ríen). Uno saca el móvil (REC) y lo sube:
# suben los «me gusta». El otro le echa su chaqueta por encima y le levanta. Día 10: el vídeo sigue dando vueltas (pantallitas
# que se multiplican alrededor del amigo, que no levanta la cabeza); el otro amigo camina unido por un lazo de luz.
# EL JUICIO: los dos solos, cada uno con sus propios errores (papeles oscuros que le rodean). «¿A QUIÉN CUBRIRÁ ALLAH?»
# Bujari 2442: «quien cubre a un musulmán, Allah le cubrirá el Día de la Resurrección» → un VELO DE LUZ baja del cielo y le
# cubre; sus papeles desaparecen debajo. Bujari 2441: «te los cubrí en el mundo y hoy te los perdono» → los papeles se vuelven
# estrellas que suben. Lema «CUBRE… Y ALLAH TE CUBRIRÁ.».
# Objetos nuevos (también en piezas.py): GRABA (pose), movil_rec, chaqueta, virales, papeles_error, velo_luz.
# Uso: python3 2026-12-18-1800-cubre-error.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["Tu amigo se cae delante de todos… ¿lo grabas?",
         "Uno saca el móvil… y lo sube.",
         "El otro le echa su chaqueta por encima… y le levanta.",
         "Día diez. El vídeo sigue dando vueltas.",
         "Y llega el Día del Juicio. Los dos, con sus propios errores.",
         "¿A quién crees que cubrirá Allah?",
         "El Profeta, la paz sea con él, dijo: quien cubre a un musulmán, Allah le cubrirá el Día de la Resurrección.",
         "Y a Su siervo le dirá: te los cubrí en el mundo… y hoy te los perdono.",
         "Cubre… y Allah te cubrirá.",
         "¿Qué haces tú cuando ves el error de alguien?"]
PAUSAS = [0.25, 0.25, 0.3, 0.3, 0.3, 1.5, 0.3, 0.35, 0.3, 1.0]
def SFX(s): return ([dict(t=s[2] + 1.6, f=1320, dur=0.8, v=0.06), dict(t=s[6] + 0.2, f=660, dur=2.0, v=0.07),
                     dict(t=s[6] + 0.35, f=990, dur=2.0, v=0.05), dict(t=s[7] + 1.2, f=1320, dur=1.2, v=0.05),
                     dict(t=s[8] + 0.2, f=990, dur=1.4, v=0.05)])
GUION = os.path.join(HERE, "2026-12-18-1800-cubre-error.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.15)
s0, s1, s2, t10, tj, tq, th1, th2, tfin, task = starts
print("DUR", DUR, starts)

TEAL = (130, 240, 232); REC = (235, 80, 80); CHARCO = (40, 56, 80)
XG, XA = 160, 300          # graba / su amigo (izquierda)
XC, XB = 690, 830          # cubre / su amigo (derecha)
LXL, RXL = 270, 790        # etiquetas

# ---------------- objetos nuevos ----------------
GRABA = dict(P["stand"]); GRABA.update(re=(46, -240), rh=(96, -262), le=(-26, -212), lh=(-32, -150))   # brazo estirado grabando (móvil en x+96, GY-262)

def movil_rec(d, g, x, y, t, alpha=255, rec=1.0):
    """Móvil en vertical grabando: pantalla fría con un punto rojo REC que parpadea."""
    if alpha <= 0: return
    a = int(alpha)
    d.rounded_rectangle([(x - 15) * S, (y - 26) * S, (x + 15) * S, (y + 26) * S], radius=int(4 * S), fill=(150, 190, 255, a), outline=CREAM + (a,), width=int(2 * S))
    if rec > 0 and math.sin(t * 7) > -0.2:
        d.ellipse([(x - 6) * S, (y - 46) * S, (x + 6) * S, (y - 34) * S], fill=REC + (int(a * rec),))
    g.ellipse([x - 60, y - 60, x + 60, y + 60], fill=(110, 150, 255, int(100 * alpha / 255)))

def charco(d, g, x, w=150, alpha=255):
    d.ellipse([(x - w / 2) * S, (GY - 10) * S, (x + w / 2) * S, (GY + 12) * S], fill=CHARCO + (int(alpha),), outline=(90, 120, 160, int(alpha * 0.8)), width=int(2 * S))

def chaqueta(d, x, y, k=0.74, alpha=255, rot=0.0, col=(70, 84, 98), borde=CREAM):
    """Chaqueta/manto doblado: trapecio de tela con borde, centrado en (x, y) (sobre los hombros de una figura)."""
    if alpha <= 0: return
    cr, sr = math.cos(rot), math.sin(rot)
    def q(u, v): return ((x + (u * cr - v * sr) * k) * S, (y + (u * sr + v * cr) * k) * S)
    pts = [q(-38, -14), q(38, -14), q(62, 92), q(30, 100), q(0, 94), q(-30, 100), q(-62, 92)]
    d.polygon(pts, fill=col + (int(alpha),))
    d.line(pts + [pts[0]], fill=borde + (int(alpha * 0.85),), width=int(3 * S), joint="curve")
    d.line([q(0, -12), q(0, 92)], fill=borde + (int(alpha * 0.5),), width=int(2 * S))

def virales(d, g, cx, cy, n, t, alpha=255, seed=5):
    """Copias del vídeo dando vueltas: pantallitas con una figura caída y un triángulo de «play» (n = cuántas)."""
    if alpha <= 0 or n <= 0: return
    rnd = random.Random(seed)
    for i in range(int(math.ceil(n))):
        a = alpha * min(1, n - i)
        if a <= 0: continue
        ang = rnd.uniform(0, 6.28) + t * rnd.uniform(0.25, 0.5) * (1 if i % 2 else -1)
        rx, ry = rnd.uniform(110, 190), rnd.uniform(60, 120)
        x, y = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        w, h = 54, 86
        d.rounded_rectangle([(x - w / 2) * S, (y - h / 2) * S, (x + w / 2) * S, (y + h / 2) * S], radius=int(5 * S),
                            fill=(70, 90, 140, int(a * 0.85)), outline=CREAM + (int(a),), width=int(2 * S))
        d.ellipse([(x - 6) * S, (y + 4) * S, (x + 6) * S, (y + 16) * S], fill=CREAM + (int(a),))            # figurita caída
        d.line([((x - 2) * S, (y + 14) * S), ((x + 14) * S, (y + 24) * S)], fill=CREAM + (int(a),), width=int(3 * S))
        d.polygon([((x - 6) * S, (y - 24) * S), ((x - 6) * S, (y - 8) * S), ((x + 8) * S, (y - 16) * S)], fill=REC + (int(a),))
        g.ellipse([x - 40, y - 50, x + 40, y + 50], fill=(110, 150, 255, int(a * 0.25)))

def papeles_error(d, x, y, n, t, alpha=255, r=120, seed=2, col=(70, 64, 80), linea=(140, 130, 150), hunde=0.0):
    """Papeles oscuros (los propios errores) que giran alrededor de una figura. hunde 0..1 los encoge hacia el centro (cubiertos)."""
    if alpha <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        ang = 2 * math.pi * i / n + t * 0.45 + rnd.uniform(-0.2, 0.2)
        rr = r * (1 - 0.7 * hunde); px, py = x + rr * math.cos(ang), y + 0.55 * rr * math.sin(ang) + 8 * math.sin(t * 2 + i)
        rot = 0.3 * math.sin(t * 1.5 + i); a = int(alpha * (1 - hunde))
        if a <= 0: continue
        cr, sr = math.cos(rot), math.sin(rot)
        def q(u, v): return ((px + u * cr - v * sr) * S, (py + u * sr + v * cr) * S)
        d.polygon([q(-17, -22), q(17, -22), q(17, 22), q(-17, 22)], fill=col + (a,), outline=linea + (a,))
        for v in (-10, 0, 10): d.line([q(-10, v), q(10, v)], fill=linea + (int(a * 0.8),), width=int(2 * S))

def velo_luz(d, g, x, k, t, w=260, top=GY - 520, alpha=255, col=TEAL):
    """Velo de luz que baja del cielo y cubre a una figura (k 0..1 cuánto ha bajado). Pliegues verticales y borde ondulado."""
    if k <= 0 or alpha <= 0: return
    bot = lerp(top + 40, GY + 6, k)
    n = 24; edge = []
    for i in range(n + 1):
        u = i / n; xx = x - w / 2 + w * u
        edge.append((xx, bot - 10 * math.sin(u * 12 + t * 3) * (1 - 0.6 * k)))
    a = alpha
    poly = [(x - w * 0.18, top), (x + w * 0.18, top)] + edge[::-1]
    d.polygon([(px * S, py * S) for px, py in poly], fill=(90, 220, 215, int(a * 0.28)))
    d.line([(px * S, py * S) for px, py in edge], fill=col + (int(a * 0.95),), width=int(4 * S), joint="curve")
    for i in range(1, 6):                                   # pliegues
        u = i / 6; xb = x - w / 2 + w * u; xt = lerp(x - w * 0.18, x + w * 0.18, u)
        d.line([(xt * S, top * S), ((xb + 6 * math.sin(t * 2 + i)) * S, (bot - 12) * S)], fill=col + (int(a * 0.45),), width=int(2 * S))
    d.line([((x - w * 0.18) * S, top * S), ((x + w * 0.18) * S, top * S)], fill=col + (int(a),), width=int(5 * S))
    g.polygon(poly, fill=(90, 235, 228, int(a * 0.3)))

STARS_F = [(560, 820), (640, 720), (760, 690), (870, 760), (930, 870), (600, 930)]

def frame(t):
    bright = 0.04 + 0.03 * seg(t, s2 + 1.5, s2 + 3) - 0.04 * seg(t, tj, tj + 1.5) + 0.45 * seg(t, th1, th1 + 2.5) + 0.35 * seg(t, th2, th2 + 2.0)
    bright = max(0.0, bright)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    over, do = Z.new_layer()
    Z.luna(d, g, 905, 640, alpha=190 * (1 - seg(t, th1, th1 + 1.5)))
    esc = 1 - seg(t, tj, tj + 1.2)                      # la escena de la calle se desvanece al llegar el Juicio
    # ---------- mirones (centro, pequeños, se ríen) ----------
    if esc > 0:
        for i, xm in enumerate((495, 545)):
            p = Z.SENALA if i == 0 else P["stand"]
            Z.mini_figure(d, xm, p if i == 0 else Z.espejo(Z.SENALA), k=0.45, col=(150, 146, 158), alpha=200 * esc * (1 - seg(t, t10, t10 + 1)))
            if t < t10: Z.ondas_sonido(d, xm + (14 if i == 0 else -14), GY - 150, t, 0.6, lado=(1 if i == 0 else -1), n=2, col=(170, 166, 178), alpha=150 * esc)
    # ---------- bajo el suelo (lo que no se ve): grietas de vergüenza bajo el amigo grabado, raíces de luz bajo el que cubre ----------
    Z.grietas(d, XA + 40, 0.4 * seg(t, s1 + 1.2, s1 + 2.6) + 0.5 * seg(t, t10, t10 + 2.0), seed=6, col=(120, 70, 80))
    Z.roots(d, 0.3 * seg(t, s2 + 1.4, s2 + 3.0) + 0.3 * seg(t, t10 + 0.5, t10 + 2.0) + 0.4 * seg(t, th1 + 0.4, th1 + 2.4), x0=XC,
            col=tuple(int(lerp(a, b, seg(t, th1, th1 + 2))) for a, b in zip(CREAM, (150, 245, 238))))
    # ---------- IZQUIERDA: lo graba ----------
    gris_l = 0.45 * seg(t, th1, th1 + 2)
    cl = tuple(int(lerp(a, b, gris_l)) for a, b in zip(CREAM, (120, 118, 128)))
    if esc > 0:
        charco(d, g, XA + 50, alpha=255 * esc)
        pa = Z.SENTADO_CANSADO if t < t10 + 0.5 else Z.lerp_pose(Z.SENTADO_CANSADO, dict(Z.SENTADO_CANSADO, head=(40, -132), neck=(28, -104)), seg(t, t10 + 0.5, t10 + 1.5))
        gr_a = 0.5 * seg(t, t10, t10 + 1.5)
        Z.mini_figure(d, XA, pa, k=0.74, col=tuple(int(lerp(a, b, gr_a)) for a, b in zip(CREAM, (120, 118, 128))), alpha=255 * esc)
        virales(d, g, XA + 40, GY - 420, 7 * seg(t, t10 + 0.2, t10 + 2.2), t, alpha=255 * esc)
    rec = seg(t, s1 + 0.2, s1 + 0.8) * (1 - seg(t, t10 + 1.0, t10 + 1.6))
    pg = Z.lerp_pose(P["stand"], GRABA, rec)
    figure(d, XG, pg, col=cl)
    movil_rec(d, g, XG + 96, GY - 262, t, alpha=255 * rec)
    Z.likes(d, g, XG + 96, GY - 300, t, seg(t, s1 + 1.2, s1 + 2.0) * (1 - seg(t, t10 + 0.8, t10 + 1.6)))
    # ---------- DERECHA: lo cubre ----------
    if esc > 0:
        charco(d, g, XB + 50, alpha=255 * esc)
        up = seg(t, s2 + 1.8, s2 + 2.8)
        pb = Z.lerp_pose(Z.SENTADO_CANSADO, P["stand"], up)
        xb = lerp(XB, XB + 20, up)
        Z.mini_figure(d, xb, pb, k=0.74, alpha=255 * esc)
        # chaqueta: de la mano del que cubre a los hombros del amigo
        u = seg(t, s2 + 0.3, s2 + 1.4)
        nx, ny = xb + pb["neck"][0] * 0.74, GY + pb["neck"][1] * 0.74
        jx, jy = lerp(XC + 60, nx, u), lerp(GY - 230, ny + 4, u) - 60 * math.sin(math.pi * u)
        if t > s2 + 0.1: chaqueta(d, jx, jy, k=0.74, alpha=255 * esc * seg(t, s2 + 0.1, s2 + 0.3), rot=0.4 * (1 - u))
    pc = P["stand"]
    if s2 < t < s2 + 1.4: pc = Z.lerp_pose(P["stand"], P["give"], math.sin(math.pi * seg(t, s2, s2 + 1.4)))
    elif s2 + 1.6 < t < s2 + 2.8: pc = Z.lerp_pose(P["stand"], P["give"], math.sin(math.pi * seg(t, s2 + 1.6, s2 + 2.8)))
    if t > th2 + 0.5: pc = Z.lerp_pose(P["stand"], P["joy"], seg(t, th2 + 0.5, th2 + 1.2))
    velo_luz(d, g, XC, seg(t, th1 + 0.4, th1 + 2.4), t, alpha=255)
    figure(d, XC, pc, col=tuple(int(lerp(a, b, 0.25 * seg(t, th1 + 1.5, th1 + 2.4))) for a, b in zip(CREAM, (200, 255, 250))))
    if esc > 0 and t > t10 + 0.6:
        Z.lazo(d, g, XC, GY - 300 - 40, XB + 20, GY - 300 * 0.74 - 40, seg(t, t10 + 0.6, t10 + 1.6), t, alto=60, alpha=255 * esc)
    # ---------- EL JUICIO: errores, velo de luz ----------
    jk = seg(t, tj + 0.6, tj + 1.8)
    papeles_error(d, XG, GY - 170, 6, t, alpha=235 * jk, seed=2)
    cub = seg(t, th1 + 0.4, th1 + 2.4)
    papeles_error(d, XC, GY - 170, 6, t + 1.3, alpha=235 * jk * (1 - seg(t, th2 + 0.2, th2 + 1.4)), seed=4, hunde=0.6 * seg(t, th1 + 1.6, th1 + 2.8))
    for i in range(6):
        t0 = th2 + 0.4 + 0.25 * i
        if t > t0: Z.estrella_sube(d, g, t, t0, XC + (i - 2.5) * 30, GY - 170, *STARS_F[i], dur=1.8, r=10)
    if t > tfin: Z.destellos(d, g, XC, GY - 420, GY - 40, t, seg(t, tfin, tfin + 1.0), seed=8, col=(170, 250, 240))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th1 - 0.4, th1))
    if la > 0: Z.labels(d, t, la, "LO GRABA", "LO CUBRE", t10, tj, 50, lx=LXL, rx=RXL, days=("DÍA 1", "DÍA 10", "EL JUICIO"))
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO LO GRABA… Y LO SUBE"), (s2, t10 - 0.1, "EL OTRO LE CUBRE Y LE LEVANTA"),
                  (t10, tj - 0.1, "EL VÍDEO SIGUE DANDO VUELTAS"),
                  (tj, tq - 0.1, "CADA UNO, CON SUS PROPIOS ERRORES")])
    if t < s1:                                                       # gancho en grande desde el primer fotograma
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "SE CAE DELANTE DE TODOS…", W / 2, 520, 40, al); spaced(d, "¿LO GRABAS?", W / 2, 590, 54, al)
    Z.pregunta(d, t, tq, th1 - 0.1, "¿A QUIÉN CUBRIRÁ ALLAH?")
    Z.fuente(d, t, th1, th2, ["«QUIEN CUBRE A UN", "MUSULMÁN, ALLAH LE", "CUBRIRÁ EL DÍA DE", "LA RESURRECCIÓN»"], "SAHIH AL-BUJARI 2442")
    Z.fuente(d, t, th2, tfin, ["«TE LOS CUBRÍ", "EN EL MUNDO…", "Y HOY TE LOS PERDONO»"], "SAHIH AL-BUJARI 2441")
    Z.final(d, t, tfin, "CUBRE…", "Y ALLAH TE CUBRIRÁ.", task, "¿QUÉ HACES TÚ CUANDO", "VES EL ERROR DE ALGUIEN?")
    return Z.finish(base, fg, glow, bright, over=over)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
