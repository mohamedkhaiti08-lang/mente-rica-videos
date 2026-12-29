# Estilo Noche · CON EL MÓVIL vs MIRA ARRIBA · "¿Sabes qué recitaba el Profeta… mirando al cielo de noche?"
# Fuente: Sahih al-Bujari 4569 (Ibn Abbas pasó la noche en casa de Maimuna: el Profeta se levantó, miró al cielo y recitó Corán 3:190)
# y Corán 3:190-191 («En la creación de los cielos y la tierra y en la sucesión de la noche y el día hay signos para los dotados de
# intelecto… Señor nuestro, no has creado esto en vano»). Comprobado en sunnah.com y quran.com.
# EXPLORAR (jueves 31 dic, 12:00, la última noche del año): LUNA, ESTRELLAS Y CALENDARIO («qué año más malo» 925 TikTok / 1.153 IG).
# Variante visual nueva: la línea de tiempo va en NOCHES (NOCHE 1 → 10 → 30). Uno hace scroll: de su pantalla suben tarjetas grises
# (vídeos) que se apilan bajo el suelo y, en la noche 30, se deshacen (no recuerda ninguno). El otro mira arriba: cada noche las
# estrellas de su cielo se unen en CONSTELACIONES de luz, más y más. «¿QUIÉN HA VISTO MÁS?» → el hadiz y la aleya; levanta las manos,
# las constelaciones se enlazan con la estrella de 8 puntas y el cielo se ilumina. Al final, el
# del móvil baja la pantalla y mira arriba (bucle con el principio). Lema «APAGA LA PANTALLA. MIRA ARRIBA.».
# Objetos nuevos (también en piezas.py): constelacion (estrellas que se unen con líneas de luz), tarjetas_scroll (vídeos que suben
# de la pantalla), pila_tarjetas (lo que se acumula bajo el suelo y se deshace).
# Uso: python3 2026-12-31-1200-cielo-noche.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion; FAKE=1 tiempos de prueba)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced, star8

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué recitaba el Profeta… mirando al cielo de noche?",
         "Noche uno. Uno no suelta la pantalla.",
         "El otro… levanta la vista.",
         "Noche diez. Uno ha visto mil vídeos.",
         "El otro… cada noche ve más.",
         "Noche treinta. Uno ya no recuerda ni uno.",
         "¿Quién de los dos ha visto más?",
         "El Profeta, la paz sea con él, miraba al cielo de noche y recitaba: en la creación de los cielos y la tierra hay signos para los que reflexionan.",
         "Esta noche, apaga la pantalla… y mira arriba.",
         "¿Cuándo miraste las estrellas por última vez? Comenta."]
PAUSAS = [0.35, 0.3, 0.45, 0.3, 0.45, 0.4, 1.1, 0.5, 0.45, 1.1]
def SFX(s): return [dict(t=s[2] + 0.5, f=880, dur=1.6, v=0.04), dict(t=s[4] + 0.6, f=880, dur=1.6, v=0.04),
                    dict(t=s[5] + 0.1, f=440, dur=2.0, v=0.05), dict(t=s[7] + 0.3, f=660, dur=2.0, v=0.06),
                    dict(t=s[7] + 4.0, f=990, dur=1.8, v=0.05), dict(t=s[8] + 0.1, f=1320, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-31-1200-cielo-noche.guion.json")
if os.environ.get("FAKE"):
    starts = [0.3, 3.9, 6.6, 8.6, 11.0, 14.0, 16.6, 19.2, 28.0, 30.6]; DUR = 34.0
elif os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, t10, s4, t30, tq, th, tfin, task = starts
print("DUR", DUR, starts)

XL, XR = 230, 800
KF = 0.82                         # figuras algo más pequeñas: más cielo para las constelaciones
TEAL_L = (150, 245, 238)
GRIS = (120, 118, 130)
NOCHES = ("NOCHE 1", "NOCHE 10", "NOCHE 30")

# constelaciones del cielo del que mira arriba (zona libre de textos: y 690-930)
CONS = [
    [(640, 760), (700, 720), (770, 745), (830, 700), (890, 735)],                       # noche 1
    [(620, 880), (680, 850), (700, 800), (760, 830), (760, 890)],                        # noche 10
    [(850, 820), (910, 790), (960, 840), (930, 900), (870, 890), (850, 820)],            # noche 10
    [(560, 700), (600, 650), (660, 640), (720, 620), (790, 640)],                        # noche 30
    [(980, 700), (1000, 760), (960, 760), (980, 700)],                                   # noche 30
    [(540, 900), (580, 830), (620, 880)],                                                # noche 30
]

# ---------------- objetos nuevos ----------------
def constelacion(d, g, pts, k, t, alpha=255, col=TEAL_L, brillo=0.0):
    """Estrellas que se encienden y se unen con líneas de luz (k 0..1 dibuja de la primera a la última)."""
    if k <= 0 or alpha <= 0: return
    n = len(pts) - 1; a = int(alpha)
    for i in range(n):
        u = max(0.0, min(1.0, k * n - i))
        if u <= 0: break
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        d.line([(x0 * S, y0 * S), (lerp(x0, x1, u) * S, lerp(y0, y1, u) * S)], fill=col + (int(a * 0.75),), width=int(3 * S))
    for i, (x, y) in enumerate(pts):
        on = max(0.0, min(1.0, k * n - i + 1))
        if on <= 0: continue
        r = (6 + 2 * math.sin(t * 3 + i * 1.7)) * on
        d.polygon([((x - r * 2.2) * S, y * S), (x * S, (y - r * 0.5) * S), ((x + r * 2.2) * S, y * S), (x * S, (y + r * 0.5) * S)], fill=(235, 255, 250, int(a * on)))
        d.polygon([(x * S, (y - r * 2.2) * S), ((x + r * 0.5) * S, y * S), (x * S, (y + r * 2.2) * S), ((x - r * 0.5) * S, y * S)], fill=(235, 255, 250, int(a * on)))
        g.ellipse([x - 26 - 20 * brillo, y - 26 - 20 * brillo, x + 26 + 20 * brillo, y + 26 + 20 * brillo], fill=(90, 235, 228, int((90 + 80 * brillo) * on * a / 255)))

def tarjeta(d, x, y, w=58, h=78, alpha=255, col=GRIS, fondo=(36, 38, 48)):
    """Tarjeta de vídeo (rectángulo con triángulo de play y dos líneas)."""
    if alpha <= 0: return
    a = int(alpha)
    d.rounded_rectangle([(x - w / 2) * S, (y - h / 2) * S, (x + w / 2) * S, (y + h / 2) * S], radius=int(7 * S), fill=fondo + (a,), outline=col + (a,), width=int(3 * S))
    d.polygon([((x - 8) * S, (y - 20) * S), ((x - 8) * S, (y - 2) * S), ((x + 9) * S, (y - 11) * S)], fill=col + (a,))
    for j, ww in enumerate((0.6, 0.4)):
        d.line([((x - w * ww / 2) * S, (y + 14 + 12 * j) * S), ((x + w * ww / 2) * S, (y + 14 + 12 * j) * S)], fill=col + (int(a * 0.8),), width=int(3 * S))

def tarjetas_scroll(d, x, y0, t, k, vel=1.0, alpha=255, seed=3):
    """Vídeos que suben de la pantalla del móvil uno tras otro y se desvanecen (scroll infinito). vel = rapidez."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(4):
        u = ((t * 0.7 * vel) + i / 4) % 1
        xx = x + 26 * math.sin(i * 2.1 + rnd.random()) * u
        tarjeta(d, xx, y0 - 30 - 230 * u, w=46 + 14 * u, h=62 + 18 * u, alpha=alpha * k * min(1, u * 5) * (1 - u))

PILA = [(XL - 110 + (i % 6) * 44 + random.Random(i).uniform(-8, 8), GY + 70 + (i // 6) * 58 + random.Random(50 + i).uniform(-6, 6),
         random.Random(90 + i).uniform(-0.3, 0.3)) for i in range(24)]
def pila_tarjetas(d, n, deshace, t, alpha=255):
    """Las tarjetas vistas se apilan bajo el suelo (n de 0 a 24); deshace 0..1: se rompen en polvo gris y desaparecen."""
    for i, (x, y, rot) in enumerate(PILA):
        on = max(0.0, min(1.0, n - i))
        if on <= 0: continue
        cae = 1 - on
        al = alpha * on * (1 - seg(deshace, i / 40, i / 40 + 0.4))
        yy = y - 50 * cae + 30 * seg(deshace, i / 40, i / 40 + 0.4)
        tarjeta(d, x, yy, w=40, h=54, alpha=al)
        if 0 < deshace < 1:
            for j in range(5):
                rr = random.Random(i * 10 + j); px = x + rr.uniform(-25, 25); py = yy + rr.uniform(-25, 25) + 40 * deshace
                aa = alpha * math.sin(math.pi * seg(deshace, i / 40, i / 40 + 0.6))
                if aa > 0: d.ellipse([(px - 3) * S, (py - 3) * S, (px + 3) * S, (py + 3) * S], fill=GRIS + (int(aa),))

def fig(d, x, p, col=CREAM, alpha=255):
    Z.mini_figure(d, x, p, k=KF, col=col, alpha=alpha)

def frame(t):
    luz = seg(t, th + 1.0, th + 3.5)
    bright = 0.04 + 0.04 * seg(t, s2, s2 + 1) + 0.04 * seg(t, s4, s4 + 1) + 0.04 * seg(t, t30, t30 + 1) + 0.68 * luz
    base, fg, d, glow, g = Z.base_frame(t, bright)
    # ---------- bajo el suelo ----------
    n_vistas = 3 * seg(t, s1 + 0.4, s2) + 13 * seg(t, t10, s4) + 8 * seg(t, s4, t30)
    pila_tarjetas(d, n_vistas, seg(t, t30 + 0.6, t30 + 2.6), t, alpha=235)
    rg = 0.15 * seg(t, s2 + 0.5, s2 + 1.6) + 0.25 * seg(t, s4, s4 + 2) + 0.2 * seg(t, t30, t30 + 2) + 0.4 * luz
    Z.roots(d, rg, x0=XR, col=tuple(int(lerp(a, b, 0.5 + 0.5 * luz)) for a, b in zip(CREAM, TEAL_L)))
    # ---------- cielo del que mira arriba: constelaciones ----------
    ks = [seg(t, s2 + 0.3, s2 + 1.8),
          seg(t, s4 + 0.3, s4 + 1.6), seg(t, s4 + 1.0, s4 + 2.4),
          seg(t, t30 + 0.2, t30 + 1.4), seg(t, t30 + 0.6, t30 + 1.8), seg(t, t30 + 1.0, t30 + 2.0)]
    fa = 1 - 0.35 * seg(t, th, th + 0.4) * (1 - seg(t, tfin, tfin + 0.6))
    for pts, k in zip(CONS, ks):
        constelacion(d, g, pts, k, t, alpha=235 * fa, brillo=luz)
    if luz > 0:                       # las constelaciones se enlazan con la estrella de 8 puntas
        for pts in CONS:
            x, y = pts[0]
            d.line([(W / 2 * S, 230 * S), (lerp(W / 2, x, luz) * S, lerp(230, y, luz) * S)], fill=TEAL_L + (int(70 * luz),), width=int(2 * S))
        Z.haz_estrella(g, W / 2, 190, XR - 160, XR + 160, t, alpha=170 * luz)
    # ---------- IZQUIERDA: con el móvil ----------
    gris = 0.3 * seg(t, t10, s4) + 0.3 * seg(t, t30, tq)
    colL = tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, GRIS))
    baja = seg(t, tfin + 0.6, tfin + 1.6)            # al final baja el móvil y mira arriba
    pl = Z.lerp_pose(Z.PHONE, Z.MIRA_ARRIBA, baja)
    fig(d, XL, pl, col=colL)
    mx, my = XL + 34 * KF, GY - 272 * KF
    if baja < 1:
        Z.movil(d, g, mx, my, alpha=255 * (1 - baja))
        vel = 1 + 1.5 * seg(t, t10, t10 + 1)
        tarjetas_scroll(d, mx, my, t, seg(t, s1, s1 + 0.6) * (1 - seg(t, th, th + 0.6)), vel=vel)
    g.ellipse([XL - 120, GY - 330, XL + 140, GY - 120], fill=(110, 150, 255, int(60 * (1 - baja) * (1 - luz))))
    if t10 + 0.6 < t < s4 + 1.2:
        Z.bocadillo(d, XL + 10, 640, "1.000 VÍDEOS", alpha=255 * seg(t, t10 + 0.6, t10 + 1.0) * (1 - seg(t, s4 + 0.8, s4 + 1.2)), size=26, cola=1)
    if t30 + 1.4 < t < tq:
        Z.pensamiento(d, XL + 20, 690, "¿CUÁL ERA…?", alpha=255 * seg(t, t30 + 1.4, t30 + 1.8) * (1 - seg(t, tq - 0.4, tq)), size=24,
                      hacia=(XL, GY - 300 * KF))
    # ---------- DERECHA: mira arriba ----------
    colR = tuple(int(lerp(a, b, 0.5 * luz)) for a, b in zip(CREAM, (215, 255, 250)))
    if t < s2: pr = P["stand"]
    elif t < th + 1.0: pr = Z.lerp_pose(P["stand"], Z.MIRA_ARRIBA, seg(t, s2, s2 + 0.7))
    else: pr = Z.lerp_pose(Z.MIRA_ARRIBA, Z.MANOS_CIELO, seg(t, th + 1.0, th + 1.8))
    fig(d, XR, pr, col=colR)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th))
    if la > 0: Z.labels(d, t, min(255, la), "CON EL MÓVIL", "MIRA ARRIBA", t10, t30, 46, lx=XL, rx=XR - 20, days=NOCHES)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ RECITABA EL PROFETA", W / 2, 505, 38, al, track=0.2); spaced(d, "MIRANDO AL CIELO DE NOCHE?", W / 2, 565, 36, al, track=0.2)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO NO SUELTA LA PANTALLA"), (s2, t10 - 0.1, "EL OTRO LEVANTA LA VISTA"),
                  (t10 + 0.1, s4 - 0.1, "UNO HA VISTO MIL VÍDEOS"), (s4, t30 - 0.1, "EL OTRO, CADA NOCHE VE MÁS"),
                  (t30 + 0.1, tq - 0.1, "UNO YA NO RECUERDA NI UNO")])
    Z.pregunta(d, t, tq, th - 0.05, "¿QUIÉN HA VISTO MÁS?")
    Z.fuente(d, t, th + 0.2, tfin, ["«EN LA CREACIÓN DE LOS CIELOS", "Y LA TIERRA… HAY SIGNOS", "PARA LOS QUE REFLEXIONAN»"],
             "CORÁN 3:190 · BUJARI 4569", ref_t=3.0)
    Z.final(d, t, tfin, "APAGA LA PANTALLA.", "MIRA ARRIBA.", task, "¿CUÁNDO MIRASTE LAS ESTRELLAS", "POR ÚLTIMA VEZ?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
