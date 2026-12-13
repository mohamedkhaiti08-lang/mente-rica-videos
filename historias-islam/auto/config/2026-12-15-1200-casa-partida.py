# Estilo Noche · GRITOS vs CALMA · "¿Sabes cuál es el trabajo favorito del shaitán? Pasa en tu casa." (Sahih Muslim 2813)
# Apuesta segura: «lo invisible en casa y de noche» (casa + sombras), gancho «¿Sabes…?».
# Dos casas de noche con una pareja dentro. Bajo el suelo (lo que no se ve), un trono oscuro sobre el agua manda hilos de humo
# hacia arriba. En la casa de la izquierda se gritan: los hilos tiran de cada uno hacia un lado y la casa se PARTE en dos
# mitades que se separan. En la de la derecha, uno se para y dice «me refugio en Allah»: los hilos chocan con un sello de luz,
# se deshacen y la grieta se cierra en turquesa. Día 10: una sombra pequeña baja al trono y el trono la «abraza» (pulso).
# «¿QUIÉN SE ALEGRA MÁS?» → hadiz. Día 30: una casa rota, la otra unida y llena de luz. Lema «QUE NO GANE ÉL.».
# Objetos nuevos (en piezas.py): casa_partida, trono_agua, pareja (hombre + mujer con velo).
# Uso: python3 2026-12-15-1200-casa-partida.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes cuál es el trabajo favorito del shaitán? Pasa en tu casa.",
         "Dos parejas. La misma noche.",
         "En una, se gritan… y algo tira de ellos.",
         "En la otra, uno se para: me refugio en Allah.",
         "Día diez. Una casa se parte. La otra, se cierra con luz.",
         "¿Quién crees que se alegra más?",
         "El Profeta, la paz sea con él, dijo: Iblís pone su trono sobre el agua. Y al que separa a un hombre de su mujer, lo acerca… y lo abraza.",
         "Día treinta. Una, rota. La otra, más unida que nunca.",
         "Que no gane él.",
         "¿Quién pide perdón primero en tu casa?"]
PAUSAS = [0.25, 0.25, 0.3, 0.3, 0.3, 1.6, 0.35, 0.3, 0.3, 1.0]
def SFX(s): return ([dict(t=s[3] + 1.6, f=1320, dur=0.8, v=0.06), dict(t=s[4] + 0.9, f=990, dur=1.0, v=0.05),
                     dict(t=s[6] + 0.2, f=660, dur=2.0, v=0.07), dict(t=s[6] + 0.35, f=990, dur=2.0, v=0.05),
                     dict(t=s[7] + 0.2, f=990, dur=1.4, v=0.05)])
GUION = os.path.join(HERE, "2026-12-15-1200-casa-partida.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.15)
s0, s1, s2, s3, t10, tq, thad, t30, tfin, task = starts
print("DUR", DUR, starts)

LH0, LH1 = 80, 480; LC = (LH0 + LH1) / 2          # casa izquierda (se parte)
RH0, RH1 = 610, 1000; RC = (RH0 + RH1) / 2        # casa derecha (se cierra con luz)
WALL, ROOF = 330, 120
TX, TY = 540, GY + 300                            # trono bajo el suelo
FK = 0.74                                        # escala de las figuras dentro de las casas

def frame(t):
    bright = 0.04 + 0.04 * seg(t, s3, s3 + 2) + 0.42 * seg(t, thad, thad + 2.5) + 0.4 * seg(t, t30, t30 + 2.0)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    over, do = Z.new_layer()
    Z.luna(d, g, 900, 640, alpha=190 * (1 - seg(t, thad, thad + 1.5)))
    # ---------- bajo el suelo: trono sobre el agua ----------
    pulso = math.sin(math.pi * seg(t, t10 + 1.4, t10 + 2.6)) if t10 + 1.4 < t < t10 + 2.6 else 0.0
    Z.trono_agua(do, g, TX, TY, t, k=1.25, alpha=250 * (1 - 0.5 * seg(t, t30, t30 + 2)), abrazo=pulso)
    # hilos de humo que suben a las casas
    split = 0.35 * seg(t, s2 + 0.8, s2 + 3.0) + 0.65 * seg(t, t10, t10 + 1.6)
    for i, (xe, t0) in enumerate(((LC - 90 - 60 * split, s2), (LC + 90 + 60 * split, s2 + 0.3))):
        k_ = seg(t, t0, t0 + 1.4)
        Z.hilo_sombra(do, TX - 40, TY - 60, xe, GY - 120, k_, t + i, alpha=210 * (1 - 0.6 * seg(t, t30, t30 + 2)))
    blq = seg(t, s3 + 1.4, s3 + 2.6)                              # hilos que chocan con el sello y se deshacen
    for i, (xe, t0) in enumerate(((RC - 80, s2 + 0.6), (RC + 80, s2 + 0.9))):
        k_ = seg(t, t0, t0 + 1.4) * (1 - 0.75 * blq)
        Z.hilo_sombra(do, TX + 40, TY - 60, xe, GY - 120, k_, t + 3 + i, alpha=210 * (1 - blq))
    if s3 + 1.4 < t < s3 + 3.0: Z.chispas(d, RC, GY + 30, t, s3 + 1.4, dur=1.4, n=18)
    # pequeña sombra que baja al trono (día 10) desde la casa rota
    if t10 + 0.4 < t < t10 + 2.0:
        u = seg(t, t10 + 0.4, t10 + 1.6)
        Z.sombra(do, lerp(LC, TX - 70, u), 0.32, 230 * (1 - seg(t, t10 + 1.6, t10 + 2.0)), t, y0=lerp(GY + 40, TY + 10, u))
    # luz bajo la casa unida
    Z.roots(d, 0.25 * seg(t, s3 + 2.0, s3 + 3.4) + 0.3 * seg(t, t10 + 0.5, t10 + 2.0) + 0.45 * seg(t, t30, t30 + 2.0), x0=RC + 70)
    # ---------- casa izquierda: se parte ----------
    Z.casa_partida(d, g, LH0, LH1, split, t, wall_h=WALL, roof_h=ROOF, gris=0.4 * seg(t, t30, t30 + 2))
    gap = 70 * split
    Z.ventana(d, g, LC - 105 - 0.5 * gap, GY - 250, 0.7 * (1 - seg(t, s2 + 0.5, s2 + 2.0)), w=58, h=58)
    gr = math.sin(t * 7) * 0.5 + 0.5
    if t < s2:   pa, pb = Z.HABLA, Z.espejo(Z.HABLA)
    elif t < t30 + 1.0:
        pa, pb = Z.lerp_pose(Z.GRITA, Z.HABLA, gr * 0.6), Z.espejo(Z.lerp_pose(Z.GRITA, Z.HABLA, (1 - gr) * 0.6))
        if t > t10 + 1.6: pa, pb = Z.espejo(Z.NIEGA), Z.NIEGA       # se dan la espalda
    else: pa, pb = Z.espejo(Z.NIEGA), Z.NIEGA
    al_l = 255 * (1 - 0.35 * seg(t, t30, t30 + 2))
    Z.pareja(d, LC - 75 - gap * 1.4, LC + 75 + gap * 1.4, pa, pb, k=FK, alpha=al_l)
    if s2 < t < t10 + 1.6:                                         # rayitas de grito
        for sx, x_ in ((1, LC - 30 - gap), (-1, LC + 30 + gap)):
            Z.ondas_sonido(d, x_, GY - 210 * FK - 20, t, 0.8, lado=sx, n=2, col=(220, 120, 110), alpha=200)
    # ---------- casa derecha: se refugian y se cierra con luz ----------
    sk = seg(t, s2 + 0.6, s2 + 2.2) * (1 - seg(t, s3 + 1.4, s3 + 2.6))     # grieta que empieza... y se cierra
    luz = 0.5 * seg(t, s3 + 1.6, s3 + 2.8) + 0.5 * seg(t, t10 + 0.6, t10 + 2.0)
    Z.casa(d, RH0, RH1, wall_h=WALL, roof_h=ROOF)
    Z.grietas(d, RC, 0.6 * sk, seed=7)
    if sk > 0.02:
        d.line([(RC * S, (GY - WALL - ROOF) * S), ((RC - 10) * S, (GY - WALL - ROOF + 60 * sk) * S), ((RC + 8) * S, (GY - WALL - ROOF + 120 * sk) * S)],
               fill=(200, 90, 80, int(230 * sk)), width=4 * S)
    if luz > 0:
        top = GY - WALL
        for pts in ([(RH0 - 25, top), (RC, top - ROOF), (RH1 + 25, top)], [(RH0, top), (RH0, GY)], [(RH1, top), (RH1, GY)]):
            d.line([(a * S, b * S) for a, b in pts], fill=(150, 245, 238, int(220 * luz)), width=5 * S, joint="curve")
        g.polygon([(RH0 - 30, top), (RC, top - ROOF - 10), (RH1 + 30, top), (RH1 + 20, GY), (RH0 - 20, GY)], fill=(90, 230, 225, int(70 * luz)))
    Z.ventana(d, g, RC + 120, GY - 250, 0.5 + 0.5 * luz, w=58, h=58)
    Z.sello_luz(d, g, RC, GY - WALL - 30, seg(t, s3 + 1.2, s3 + 2.0) * (1 - seg(t, s3 + 3.2, s3 + 3.8)), t, w=140)
    if t < s2 + 0.6: qa, qb = Z.HABLA, Z.espejo(Z.HABLA)
    elif t < s3: qa, qb = Z.lerp_pose(Z.GRITA, Z.HABLA, gr * 0.6), Z.espejo(Z.lerp_pose(Z.GRITA, Z.HABLA, (1 - gr) * 0.6))
    elif t < s3 + 1.6: qa, qb = Z.CALMA, Z.espejo(Z.lerp_pose(Z.GRITA, Z.CALMA, seg(t, s3 + 0.6, s3 + 1.4)))
    elif t < t30 + 1.0: qa, qb = Z.lerp_pose(Z.CALMA, Z.SALUDA, 0.0), Z.espejo(Z.CALMA)
    else: qa, qb = P["joy"], Z.espejo(P["joy"])
    acerca = 30 * seg(t, t10 + 0.3, t10 + 1.4)
    Z.pareja(d, RC - 70 + acerca, RC + 70 - acerca, qa, qb, k=FK)
    if s3 < t < s3 + 2.0:
        Z.bocadillo(d, RC - 40, GY - WALL - 60 - 70, "A'ÚDHU BILLAH", alpha=255 * seg(t, s3, s3 + 0.3) * (1 - seg(t, s3 + 1.7, s3 + 2.0)), size=26, cola=1)
    if t > t10 + 1.4: Z.lazo(d, g, RC - 40, GY - 190 * FK, RC + 40, GY - 190 * FK, seg(t, t10 + 1.4, t10 + 2.4), t, alto=60)
    if t > t30:
        Z.destellos(d, g, RC, GY - 400, GY - 40, t, seg(t, t30, t30 + 1.0), seed=8, col=(170, 250, 240))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad)) + 255 * seg(t, t30, t30 + 0.4) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, la, "GRITOS", "CALMA", t10, t30, 46, lx=255, rx=805)
    Z.subs(d, t, [(s1, s2 - 0.1, "DOS PAREJAS. LA MISMA NOCHE."), (s2, s3 - 0.1, "SE GRITAN… Y ALGO TIRA DE ELLOS"),
                  (s3, t10 - 0.1, "LA OTRA: «ME REFUGIO EN ALLAH»"),
                  (t10, tq - 0.1, "UNA SE ROMPE… LA OTRA SE UNE"),
                  (t30, tfin - 0.1, "UNA, ROTA. LA OTRA, MÁS UNIDA")])
    if t < s1:                                                       # gancho en grande desde el primer fotograma
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿EL TRABAJO FAVORITO", W / 2, 520, 44, al); spaced(d, "DEL SHAITÁN?", W / 2, 590, 50, al)
    Z.pregunta(d, t, tq, thad - 0.1, "¿QUIÉN SE ALEGRA MÁS?")
    Z.fuente(d, t, thad, t30, ["«IBLÍS PONE SU TRONO", "SOBRE EL AGUA… Y AL QUE", "SEPARA A UN MATRIMONIO,", "LO ABRAZA»"], "SAHIH MUSLIM 2813")
    Z.final(d, t, tfin, "QUE NO GANE ÉL.", "REFÚGIATE. PIDE PERDÓN.", task, "¿QUIÉN PIDE PERDÓN", "PRIMERO EN TU CASA?")
    return Z.finish(base, fg, glow, bright, over=over)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
