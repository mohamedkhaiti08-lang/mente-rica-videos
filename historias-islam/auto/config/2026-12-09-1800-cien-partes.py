# Estilo Noche · 1 PARTE vs 99 PARTES · "Una yegua levanta la pata para no pisar a su cría… y eso es solo 1 de 100"
# (Sahih al-Bujari 6000 · Sahih Muslim 2752c). Explorar: ANIMALES + DÍA DEL JUICIO con esperanza (tarjeta 1.375, burro 808/984 IG).
# Variante visual: metáfora de las CIEN GOTAS de luz (no es la comparación de dos personas). En el cielo, una cuadrícula de 100 gotas.
# Una cae a la tierra y se reparte en lazos de luz: la yegua levanta la pata sobre su potro, una madre abraza a su hijo,
# un pájaro da de comer a sus crías. «¿Y LAS OTRAS 99?» → giro: el Día del Juicio caen las 99 sobre una multitud y el cielo
# se ilumina. Lema «SI ESTO ES 1… IMAGINA 99.».
# Objetos nuevos: yegua que levanta la pata, potro tumbado, nido con crías, cuadrícula de cien gotas.
# Uso: python3 2026-12-09-1800-cien-partes.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import math, os, sys, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["Una yegua levanta la pata para no pisar a su cría.",
         "¿Sabes de dónde sale ese cariño?",
         "Allah creó la misericordia en cien partes.",
         "Y envió solo una a la tierra.",
         "Con esa una, la madre abraza a su hijo…",
         "y el pájaro da de comer a sus crías.",
         "¿Y las otras noventa y nueve?",
         "Allah las guarda… para el Día del Juicio.",
         "El Profeta, la paz sea con él, dijo: Allah guardó noventa y nueve, para Sus siervos el Día del Juicio.",
         "Si esto es una… imagina noventa y nueve.",
         "¿A quién se lo mandas? Escribe: Ya Rahmán."]
PAUSAS = [0.3, 0.35, 0.35, 0.3, 0.2, 0.35, 1.6, 0.8, 0.45, 0.5, 1.0]
def SFX(s): return [dict(t=s[3] + 1.0, f=1320, dur=0.9, v=0.06), dict(t=s[4] + 0.6, f=1480, dur=0.7, v=0.04),
                    dict(t=s[5] + 0.9, f=1760, dur=0.7, v=0.04),
                    dict(t=s[7] + 0.2, f=660, dur=2.2, v=0.08), dict(t=s[7] + 0.35, f=990, dur=2.2, v=0.06)]
GUION = os.path.join(HERE, "2026-12-09-1800-cien-partes.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, s2, s3, s4, s5, tq, tj, thad, tfin, task = starts
print("DUR", DUR, starts)

YX, PX = 330, 545                # yegua y potro
MX, KX = 70, 150                 # madre e hijo
TX = 690                         # árbol con nido
GX, GYc, SEP = 850, 720, 27      # cuadrícula de 100 gotas
TEAL = (130, 240, 232)
CAE = (YX + 40, GY - 400)        # donde aterriza la gota
# multitud del Día del Juicio (derecha)
rnd = random.Random(5)
GENTE = []
for fila, (y0, k, n) in enumerate(((GY - 26, 0.44, 5), (GY, 0.56, 4))):
    for i in range(n):
        x = lerp(770, 1030, (i + 0.5 * (fila % 2) + 0.15) / n)
        GENTE.append((x + rnd.uniform(-8, 8), y0, k, rnd.uniform(0, 0.8)))
CAIDAS = [(i, (i * 7) % len(GENTE), rnd.uniform(0, 1.9)) for i in range(1, 100)]

def frame(t):
    giro = seg(t, tj, tj + 2.6)
    bright = 0.1 + 0.1 * seg(t, s3 + 0.8, s3 + 2.0) + 0.75 * giro
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    land = s3 + 0.95                                  # la gota llega a la tierra
    # ---------- bajo el suelo: raíces de luz que se reparten ----------
    Z.roots(d, 0.35 * seg(t, land, land + 1.4) + 0.25 * seg(t, s4 + 0.4, s5 + 1.0) + 0.4 * seg(t, tj + 0.6, tj + 2.6), x0=YX + 20, col=(200, 250, 245))
    Z.roots(d, 0.9 * seg(t, tj + 1.0, tj + 3.0), x0=860, col=(200, 250, 245))
    # ---------- madre e hijo ----------
    hug = seg(t, s4 + 0.3, s4 + 1.0)
    Z.madre(d, MX, Z.lerp_pose(P["stand"], P["hug"], hug), k=0.82)
    Z.mini_figure(d, lerp(KX, KX - 22, hug), P["stand"], k=0.5)
    if hug > 0: Z.corazon_luz(d, g, MX + 60, GY - 210 - 30 * seg(t, s4 + 0.8, s4 + 2.2), 16, alpha=255 * seg(t, s4 + 0.7, s4 + 1.0) * (1 - 0.5 * seg(t, thad, thad + 1)))
    # ---------- yegua y potro ----------
    pata = seg(t, 0.5, 1.5) * (1 - 0.35 * seg(t, s1 + 0.5, s2)) + 0.35 * seg(t, s3 + 1.0, s3 + 1.8) * seg(t, s1 + 0.5, s2)
    cab = seg(t, 0.3, 1.3)
    Z.caballo(d, YX, k=1.1, t=t, lado=1, pata=pata, cabeza=0.75 * cab)
    Z.potro(d, PX, k=0.72, t=t, lado=-1)
    # ---------- árbol con nido y pájaro ----------
    Z.arbol(d, g, TX, 210, 0.62, t)
    nest_y = GY - 300
    boca = seg(t, s5 + 0.6, s5 + 1.0)
    Z.nido(d, g, TX, nest_y, t, boca=0.3 + 0.7 * boca)
    u = seg(t, s5 - 0.2, s5 + 0.8)
    bx, by = lerp(1000, TX + 40, u), lerp(860, nest_y - 50, u) + 20 * math.sin(u * 6)
    Z.pajaro(d, bx, by, t, k=1.2, lado=-1, aleteo=1.0 - 0.7 * seg(u, 0.9, 1.0))
    if u >= 1: Z.gota(d, g, TX + 14, nest_y - 40, r=5, col=GOLD, alpha=255 * (1 - seg(t, s5 + 1.2, s5 + 1.5)))
    if boca > 0: Z.corazon_luz(d, g, TX - 40, nest_y - 60 - 30 * seg(t, s5 + 1.0, s5 + 2.2), 12, alpha=255 * seg(t, s5 + 1.0, s5 + 1.3) * (1 - 0.5 * seg(t, thad, thad + 1)))
    # ---------- cien gotas ----------
    fuera = set()
    if t > s3 + 0.1: fuera.add(0)
    for i, j, dl in CAIDAS:
        if t > tj + 0.3 + dl: fuera.add(i)
    ga = 255 * seg(t, -1, 0.01) * (1 - seg(t, thad - 0.3, thad + 0.2))
    pos = Z.cien_gotas(d, g, GX, GYc, t, sep=SEP, r=8, alpha=ga, fuera=fuera, brillo=seg(t, s2, s2 + 0.6) * (1 - seg(t, s3, s3 + 0.4)) + seg(t, tq, tq + 0.6))
    # la gota que cae a la tierra
    if s3 + 0.1 < t < land:
        k = seg(t, s3 + 0.1, land); x0, y0 = pos[0]
        Z.gota(d, g, lerp(x0, CAE[0], k), lerp(y0, CAE[1], k) - 120 * math.sin(math.pi * k), r=11)
    if t >= land:
        Z.chispas(d, CAE[0], CAE[1], t, land, dur=1.2, n=20)
        la = 255 * (1 - 0.6 * seg(t, thad, thad + 1.0))
        Z.gota(d, g, CAE[0], CAE[1], r=10, alpha=la)
        Z.lazo(d, g, CAE[0], CAE[1], YX + 150, GY - 300, seg(t, land, land + 0.8), t, alpha=la, alto=30)
        Z.lazo(d, g, CAE[0], CAE[1], MX + 40, GY - 260, seg(t, s4, s4 + 0.8), t, alpha=la, alto=50)
        Z.lazo(d, g, CAE[0], CAE[1], TX, nest_y - 40, seg(t, s5, s5 + 0.8), t, alpha=la, alto=60)
    # ---------- Día del Juicio: la multitud y las 99 gotas ----------
    ap = seg(t, tj - 0.2, tj + 0.8)
    luz_gente = [0.0] * len(GENTE)
    for i, j, dl in CAIDAS:
        t0 = tj + 0.3 + dl
        if t0 <= t < t0 + 0.7:
            x0, y0 = pos[i]; px, py, kk, _ = GENTE[j]
            k = seg(t, t0, t0 + 0.7)
            Z.gota(d, g, lerp(x0, px, k), lerp(y0, py - 330 * kk, k), r=7)
        if t >= t0 + 0.7: luz_gente[j] = min(1.0, luz_gente[j] + 0.25)
    for n_, (px, py, kk, ph) in enumerate(GENTE):
        a = ap * seg(t, tj - 0.2 + ph * 0.5, tj + 0.6 + ph * 0.5)
        if a <= 0: continue
        lz = luz_gente[n_]
        col = tuple(int(lerp(c1, c2, lz)) for c1, c2 in zip((150, 150, 160), (225, 255, 250)))
        pose = Z.lerp_pose(P["stand"], P["joy"], seg(lz, 0.5, 1.0) * (0.45 + 0.4 * (n_ % 2)))
        Z.mini_figure(d, px, pose, k=kk, col=col, alpha=255 * a, y0=py)
        if lz > 0: g.ellipse([px - 60 * kk * 2, py - 340 * kk, px + 60 * kk * 2, py + 10], fill=(90, 235, 228, int(60 * lz * a)))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0:
        p1 = 1 + 0.25 * max(0, 1 - abs(t - land) * 3); p2 = 1 + 0.25 * max(0, 1 - abs(t - tq) * 3)
        spaced(d, "1 PARTE", 280, 330, int(48 * p1), la); spaced(d, "99 PARTES", 760, 330, int(Z.fit("99 PARTES", 48, 330) * p2), la)
        spaced(d, "EN LA TIERRA", 280, 400, 30, la * 0.8, col=(200, 225, 222))
        r2 = "CON ALLAH" if t < tj else "DÍA DEL JUICIO"
        spaced(d, r2, 760, 400, Z.fit(r2, 30, 330), la * 0.8, col=(200, 225, 222))
    Z.subs(d, t, [(-0.4, s1 - 0.1, "LEVANTA LA PATA PARA NO PISARLO"), (s1, s2 - 0.1, "¿DE DÓNDE SALE ESE CARIÑO?"),
                  (s2, s3 - 0.1, "LA MISERICORDIA: 100 PARTES"), (s3, s4 - 0.1, "SOLO UNA BAJÓ A LA TIERRA"),
                  (s4, s5 - 0.05, "LA MADRE ABRAZA A SU HIJO"), (s5, tq - 0.1, "EL PÁJARO DA DE COMER A SUS CRÍAS"),
                  (tj, thad - 0.1, "GUARDADAS PARA EL DÍA DEL JUICIO")])
    Z.pregunta(d, t, tq, tj, "¿Y LAS OTRAS 99?")
    Z.fuente(d, t, thad, tfin, ["«ALLAH GUARDÓ 99 PARTES", "DE MISERICORDIA PARA", "SUS SIERVOS EL DÍA", "DE LA RESURRECCIÓN»"], "SAHIH MUSLIM 2752 · AL-BUJARI 6000")
    Z.final(d, t, tfin, "SI ESTO ES 1…", "IMAGINA 99.", task, "¿A QUIÉN SE LO MANDAS?", "ESCRIBE «YA RAHMÁN»")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
