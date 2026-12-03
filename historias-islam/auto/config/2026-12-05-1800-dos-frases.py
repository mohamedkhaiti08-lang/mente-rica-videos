# Estilo Noche · HABLA Y HABLA vs DICE DOS FRASES · "Dos frases que no pesan nada en la boca… y pesan muchísimo en la balanza" (Sahih al-Bujari 6406)
# Explorar: LA BALANZA («¿qué pesa más?» + giro; camarero 1.542 TikTok) con un acto útil del día a día que se guarda y se comparte.
# Metáfora nueva: PLUMAS que se vuelven MONTAÑAS. Los dos esperan el autobús (parada). Uno habla de todo: sus bocadillos grises
# vuelan al plato izquierdo y se amontonan (la balanza baja hacia él). El otro dice en voz baja las dos frases: dos plumas de luz
# bajan flotando a su plato. DÍA 10 → DÍA 30: el montón gris crece; él sigue con sus dos plumas. «¿TODO ESO… O DOS PLUMAS?»
# Giro: las plumas se vuelven dos montañas de luz, la balanza bascula de golpe y los bocadillos grises se deshacen. Cielo turquesa.
# Sin contador de dhikr (la regla dice que falló). La charla no se pinta como pecado: solo «no pesa».
# Objetos nuevos (en piezas.py): pluma de luz, montaña de luz, bocadillo gris de charla, parada de autobús.
# Uso: python3 2026-12-05-1800-dos-frases.py salida.mp4 [t1 t2 ... para fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["Dos frases que no pesan nada en la boca… y pesan muchísimo en la balanza. ¿Las sabes?",
         "Uno se pasa el rato hablando de todo.",
         "El otro dice en voz baja: subjanal-láhi wa bijamdihi. Subjanal-láhil adím.",
         "¿Qué pesa más? ¿Todo eso… o dos plumas?",
         "Las plumas… se vuelven montañas.",
         "El Profeta, la paz sea con él, dijo: dos frases ligeras en la lengua, pesadas en la balanza y amadas por el Misericordioso.",
         "Dos frases. Una montaña.",
         "¿Las vas a decir hoy? Escríbelas abajo."]
PAUSAS = [0.45, 0.4, 2.6, 1.7, 0.6, 0.5, 0.45, 1.0]
def SFX(s): return [dict(t=s[2] + 2.2, f=1320, dur=0.8, v=0.05), dict(t=s[2] + 4.6, f=1320, dur=0.8, v=0.05),
                    dict(t=s[4] - 0.3, f=660, dur=2.0, v=0.08), dict(t=s[4] - 0.15, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-05-1800-dos-frases.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s2, s3, tq, tgiro, thad, tfin, task = starts
t10 = ends[2] + 0.3; t30 = t10 + 1.2
tg = tgiro - 0.3                    # empieza el giro (un poco antes de la frase)
print("DUR", DUR, starts)

XL, XR = 175, 885                   # figuras
CX, TOP, HALF = 530, 730, 215       # balanza
GRIS = (120, 116, 128)
TEAL = (130, 240, 232)
# charla: (t de inicio, texto). Las primeras se ven; en los días salen más rápido (sin texto legible: solo bocadillos que vuelan).
CHARLA = [(-0.3, "¿VISTE EL PARTIDO?"), (s2 + 0.2, "¡QUÉ FRÍO HACE!"), (s2 + 1.3, "JAJAJA"), (s2 + 2.3, "PUES YO…")]
RAPIDAS = [t10 - 0.6 + 0.32 * i for i in range(10)]
# frases del otro: (t de inicio, texto) → cada una suelta una pluma
FRASES = [(s3 + 1.4, "SUBHANALLAHI WA BIHAMDIHI"), (s3 + 2.95, "SUBHANALLAHIL ADHIM")]
# montón gris en el plato izquierdo (dx, dy) por orden de llegada
rnd = random.Random(4)
PILA = []
for row, n in enumerate((5, 4, 4, 3, 3, 2, 2, 1)):
    for j in range(n):
        PILA.append((-(n - 1) * 17 + 34 * j + rnd.uniform(-4, 4), -16 - 24 * row + rnd.uniform(-3, 3)))

def llegadas(t):
    """cuántos bocadillos han llegado al plato (fraccionario)"""
    n = sum(seg(t, a + 1.0, a + 1.6) for a, _ in CHARLA) + sum(seg(t, a + 0.2, a + 0.8) for a in RAPIDAS)
    return n * 2.0                                  # cada bocadillo deja dos bolitas en el montón

def bolita(d, x, y, alpha=255, r=15, pop=0.0):
    if alpha <= 0 or pop >= 1: return
    rr = r * (1 + 0.6 * pop); a = int(alpha * (1 - pop))
    d.ellipse([(x - rr) * S, (y - rr * 0.75) * S, (x + rr) * S, (y + rr * 0.75) * S], fill=(46, 46, 56, a), outline=GRIS + (a,), width=int(3 * S))
    d.polygon([((x - rr * 0.5) * S, (y + rr * 0.5) * S), ((x - rr * 0.1) * S, (y + rr * 0.6) * S), ((x - rr * 0.8) * S, (y + rr * 1.1) * S)], fill=GRIS + (a,))

def frame(t):
    bright = 0.1 + 0.85 * seg(t, tg + 0.4, tg + 2.6)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    # ---------- bajo el suelo: granos dorados y raíces bajo el que dice las frases ----------
    Z.granos(d, g, XR, 0.25 * seg(t, s3 + 2.0, s3 + 3.0) + 0.25 * seg(t, s3 + 4.2, s3 + 5.2) + 0.5 * seg(t, tg + 0.6, tg + 2.4), t)
    Z.roots(d, 0.25 * seg(t, s3 + 2.4, s3 + 4.0) + 0.15 * seg(t, t30, t30 + 1.2) + 0.6 * seg(t, tg + 0.5, tg + 2.4), x0=XR)
    # ---------- parada ----------
    Z.parada(d, 52)
    # ---------- balanza ----------
    n = llegadas(t)
    pesoL = 0.04 + min(0.18, 0.009 * n)
    plumas = sum(seg(t, f0 + 1.0, f0 + 2.6) for f0, _ in FRASES)
    temb = 0.02 * math.sin(t * 8) * seg(t, tq + 0.6, tq + 1.0) * (1 - seg(t, tg, tg + 0.2))
    giro = seg(t, tg + 0.5, tg + 1.5)
    ang = -pesoL * (1 - giro) + 0.24 * giro + temb
    (lx, ly), (rx, ry) = Z.balanza(d, g, CX, TOP, ang, t, half=HALF, cadena=120, brillo=seg(t, tg + 0.8, tg + 2.0), plato_w=180)
    # montón gris
    pop = seg(t, tg + 0.4, tg + 1.4)
    for i, (dx, dy) in enumerate(PILA[:int(math.ceil(n))]):
        a = 255 * min(1, n - i)
        bolita(d, lx + dx, ly - 4 + dy, alpha=a, pop=seg(pop, 0.04 * (i % 10), 0.04 * (i % 10) + 0.6))
    if tg + 0.4 < t < tg + 2.0: Z.chispas(d, lx, ly - 60, t, tg + 0.5, dur=1.4, n=20, col=(170, 166, 180), seed=3)
    # plumas → montañas en el plato derecho
    mk = seg(t, tg + 0.2, tg + 1.4)
    for j, (f0, _) in enumerate(FRASES):
        u = seg(t, f0 + 0.6, f0 + 2.6)
        if u <= 0: continue
        px0, py0 = XR - 150, GY - 330
        tx, ty = rx - 40 + 70 * j, ry - 16
        px = lerp(px0, tx, u) + 40 * math.sin(u * 7 + j) * (1 - u)
        py = lerp(py0, ty, u)
        rot = (1 - u) * 0.9 * math.sin(t * 2.5 + j) + (1.35 if u >= 1 else 1.35 * u)
        Z.pluma(d, g, px, py, k=(0.8 - 0.25 * u) * (1 - mk), rot=rot, alpha=255 * (1 - mk))
        Z.montana_luz(d, g, tx, ry - 4, mk * (1 + 0.04 * math.sin(t * 3 + j)), t, w=95, h=120 - 20 * j)
    Z.anillos(d, rx, ry - 40, t, tg + 0.6, 2.4)
    # ---------- IZQUIERDA: habla y habla ----------
    habla = any(a <= t < a + 1.0 for a, _ in CHARLA) or (RAPIDAS[0] <= t < RAPIDAS[-1] + 0.4) or (s2 <= t < s3)
    pl = Z.lerp_pose(P["stand"], Z.HABLA, 0.5 + 0.5 * math.sin(t * 7)) if habla and t < tg else P["stand"]
    figure(d, XL, pl, alpha=int(255 - 60 * seg(t, tg + 0.6, tg + 2.0)))
    for i, (a0, txt) in enumerate(CHARLA):
        if a0 <= t < a0 + 1.0:
            al = 255 * seg(t, a0, a0 + 0.2) * (1 - seg(t, a0 + 0.8, a0 + 1.0))
            Z.charla(d, 385, 915, txt, alpha=al, size=22)
        u = seg(t, a0 + 1.0, a0 + 1.6)
        if 0 < u < 1: bolita(d, lerp(330, lx, u), lerp(900, ly - 30, u) - 80 * math.sin(math.pi * u), r=18)
    for a0 in RAPIDAS:
        u = seg(t, a0, a0 + 0.8)
        if 0 < u < 1: bolita(d, lerp(XL + 40, lx, u), lerp(GY - 300, ly - 30, u) - 60 * math.sin(math.pi * u), r=16)
    # ---------- DERECHA: dice las dos frases ----------
    say = any(f0 - 0.2 <= t < f0 + 1.8 for f0, _ in FRASES)
    pr = Z.CALMA if (s3 <= t < tg) else P["stand"]
    pr = Z.lerp_pose(pr, P["joy"], seg(t, tg + 1.0, tg + 1.6) * (1 - seg(t, tfin - 0.5, tfin)))
    figure(d, XR, pr)
    for f0, txt in FRASES:
        if f0 <= t < f0 + 1.5:
            al = 255 * seg(t, f0, f0 + 0.2) * (1 - seg(t, f0 + 1.3, f0 + 1.5))
            Z.bocadillo(d, 690, 905, txt, alpha=al, size=18, cola=1)
    if t > tg + 0.8: g.ellipse([XR - 160, GY - 420, XR + 160, GY + 30], fill=(80, 230, 225, int(70 * seg(t, tg + 0.8, tg + 2.2))))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "SOLO CHARLA", "DOS FRASES", t10, t30, 46, lx=265, rx=740)
    Z.subs(d, t, [(-0.4, 2.6, "NO PESAN NADA EN LA BOCA…"), (2.6, s2 - 0.1, "…Y MUCHÍSIMO EN LA BALANZA"), (s2, s3 - 0.1, "UNO HABLA DE TODO"),
                  (s3, t10 - 0.1, "EL OTRO, EN VOZ BAJA, DOS FRASES"), (t30, tq - 0.1, "ÉL SIGUE CON SUS DOS PLUMAS"),
                  (tgiro, thad - 0.1, "LAS PLUMAS SE VUELVEN MONTAÑAS")])
    Z.pregunta(d, t, tq, tg + 0.2, "¿TODO ESO… O DOS PLUMAS?")
    if thad <= t < tfin:   # fuente (maquetada aquí para que no toque la balanza)
        al = 255 * seg(t, thad, thad + 0.5) * (1 - seg(t, tfin - 0.4, tfin))
        lin = ["«DOS FRASES LIGERAS", "EN LA LENGUA, PESADAS", "EN LA BALANZA Y AMADAS", "POR EL MISERICORDIOSO»"]
        sz = min(Z.fit(l, 50, 760) for l in lin)
        for i, ln in enumerate(lin): spaced(d, ln, W / 2, 290 + 64 * i, sz, al * seg(t, thad + 0.8 * i, thad + 0.8 * i + 0.5))
        sz2 = Z.fit("SUBHANALLAHI WA BIHAMDIHI", 34, 700, 0.22)
        spaced(d, "SUBHANALLAHI WA BIHAMDIHI", W / 2, 560, sz2, al * seg(t, thad + 3.6, thad + 4.1), bold=False, track=0.22, col=(150, 240, 232))
        spaced(d, "SUBHANALLAHIL ADHIM", W / 2, 605, sz2, al * seg(t, thad + 3.9, thad + 4.4), bold=False, track=0.22, col=(150, 240, 232))
        spaced(d, "SAHIH AL-BUJARI 6406", W / 2, 655, 30, al * 0.85 * seg(t, thad + 2.6, thad + 3.1), bold=False, col=(190, 225, 222))
    Z.final(d, t, tfin, "DOS FRASES.", "UNA MONTAÑA.", task, "¿LAS VAS A DECIR HOY?", "ESCRÍBELAS ABAJO")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
