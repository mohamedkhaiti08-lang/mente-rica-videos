# Estilo Noche · EL EJÉRCITO vs LA HORMIGA · "¿Sabes por qué una sura del Corán se llama La Hormiga?" (Corán 27:18-19, sura An-Naml)
# Explorar (18:00): ANIMALES y lo que ven o hacen (burro/gallo 819 TikTok + 1.244 IG; perros y yegua en la cola), con metáfora nueva:
# lo GRANDE que se ve arriba frente a lo PEQUEÑO que vive debajo (el hormiguero bajo el suelo).
# Un ejército enorme (filas de soldados con lanzas, banderas, polvo y pájaros) avanza hacia un valle. Abajo, hormiguitas que
# no lo ven venir; bajo el suelo, su hormiguero. Contador «A LO LEJOS → MÁS CERCA → YA LLEGAN». Una hormiga se sube a una piedra.
# «¿QUÉ PUEDE HACER ALGO TAN PEQUEÑO?» → grita «¡A VUESTRAS CASAS!» (ondas) y todas corren a los túneles; el ejército pasa sin
# aplastar a ninguna; las cámaras del hormiguero se llenan y se iluminan; el cielo se vuelve turquesa. Fuente 27:18-19.
# Lema «NADIE ES DEMASIADO PEQUEÑO.». No se dibuja a Sulaimán (la paz sea con él): solo su ejército y sus palabras en texto.
# Objetos nuevos (en piezas.py): hormiga de 6 patas animada (con pose de grito), hormiguero con túneles y cámaras, ejército en marcha.
# Uso: python3 2026-12-11-1800-hormiga.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué una sura del Corán se llama La Hormiga?",
         "Un ejército enorme avanza hacia un valle.",
         "Abajo, miles de hormigas. Ni lo ven venir.",
         "Más cerca. Una hormiga se sube a una piedra.",
         "¿Qué puede hacer algo tan pequeño?",
         "Grita: ¡hormigas, a vuestras casas!",
         "Todas entran. Y el ejército pasa… sin aplastar a ninguna.",
         "Sulaimán, la paz sea con él, la oyó, sonrió y dijo: Señor mío, haz que te agradezca Tu favor.",
         "Nadie es demasiado pequeño.",
         "¿Lo sabías? Escribe: An-Naml."]
PAUSAS = [0.3, 0.35, 0.4, 0.35, 1.9, 0.5, 0.45, 0.4, 0.35, 0.5]
def SFX(s): return [dict(t=s[5] + 0.1, f=1320, dur=0.8, v=0.06), dict(t=s[5] + 0.5, f=1760, dur=0.9, v=0.04),
                    dict(t=s[6] + 2.2, f=660, dur=2.0, v=0.08), dict(t=s[6] + 2.35, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-11-1800-hormiga.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.15)
s0, s1, s2, s3, tq, tgr, tpasa, thad, tfin, task = starts
tluz = tpasa + 1.8
print("DUR", DUR, starts)

XP, YP = 690, GY - 26                  # piedra
ENTR = [pts[0][0] for pts, _, _ in Z.TUNELES]
rnd = random.Random(5)
HORMIGAS = [(rnd.uniform(560, 960), rnd.uniform(0, 6.28), rnd.choice((-1, 1)), rnd.uniform(0.0, 0.7)) for _ in range(16)]

def frente(t):
    """x del primer soldado."""
    if t < tgr + 0.4:
        return lerp(230, 300, seg(t, 0, s1)) + 90 * seg(t, s1, s3) + 90 * seg(t, s3, tq + 0.6) + 25 * seg(t, tq + 0.6, tgr + 0.4)
    return 435 + 1450 * seg(t, tpasa + 0.6, thad + 0.8)

def frame(t):
    bright = 0.08 + 0.82 * seg(t, tluz, tluz + 2.4)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    # ---------- bajo el suelo: hormiguero ----------
    hk = 0.55 * seg(t, s2 + 0.3, s2 + 1.6) + 0.45 * seg(t, tgr + 0.3, tgr + 1.2)
    llenas = seg(t, tgr + 0.8, tpasa + 0.8) * (1 - 0.6 * seg(t, thad + 0.8, thad + 2.2))
    Z.hormiguero(d, g, hk, t, luz=seg(t, tluz, tluz + 1.6), llenas=llenas)
    Z.destellos(d, g, 760, GY + 120, GY + 430, t, seg(t, tluz + 0.6, tluz + 2.0), seed=8, col=(170, 250, 240))
    # ---------- ejército ----------
    xf = frente(t)
    andar = 1.0 if (t < tgr + 0.4 or t > tpasa + 0.5) else 0.15
    Z.polvo(du, xf - 600, xf + 40, 0.8 * (1 - seg(t, thad, thad + 1.0)), t)
    Z.ejercito(d, g, xf, t, andar=andar, filas=2, n=6, sep=92, alpha=225)
    for i in range(4):                                        # pájaros sobre el ejército
        bx = xf - 60 - i * 120 + 18 * math.sin(t * 1.3 + i); by = 760 + 40 * math.sin(t * 0.9 + i * 1.7) - 50 * (i % 2)
        Z.pajaro(d, bx, by, t + i * 0.3, k=0.8, alpha=200)
    # ---------- hormigas ----------
    Z.piedra(d, XP, YP, r=44, rot=0.3, col=(96, 92, 104))
    for i, (bx, ph, lado, dl) in enumerate(HORMIGAS):
        x0 = bx + 34 * math.sin(t * 0.7 + ph)
        dir0 = lado if math.cos(t * 0.7 + ph) > 0 else -lado
        corre = seg(t, tgr + 0.5 + dl, tgr + 1.6 + dl)
        ex = min(ENTR, key=lambda e: abs(e - bx))
        x = lerp(x0, ex, corre)
        a = 255 * (1 - seg(corre, 0.85, 1.0))
        vuelve = seg(t, thad + 0.8 + dl, thad + 1.8 + dl)          # al final vuelven a salir, sanas y salvas
        if vuelve > 0:
            x, a, corre = x0, 255 * vuelve, 0.0
        if a > 0:
            Z.hormiga(d, x, GY, k=0.75, t=t, alpha=a, lado=(1 if ex > x0 else -1) if corre > 0 else dir0 * (1 if lado > 0 else 1), andar=1.0 + 0.8 * corre, ph=ph)
    # la hormiga protagonista: llega a la piedra, sube, grita y entra la última
    sube = seg(t, s3 + 0.3, s3 + 1.6)
    baja = seg(t, tpasa - 0.2, tpasa + 0.6)
    if t < s3 + 0.3:
        hx, hy = 620 + 12 * math.sin(t * 0.8), GY; la = 1
    elif baja <= 0:
        hx, hy = lerp(620, XP, sube), lerp(GY, YP - 34, sube); la = 1
    else:
        hx, hy = lerp(XP, ENTR[0], baja), lerp(YP - 34, GY, min(1, baja * 2)); la = -1
    gr = seg(t, tgr, tgr + 0.3) * (1 - seg(t, tpasa - 0.5, tpasa - 0.2))
    ha = 255 * (1 - seg(baja, 0.85, 1.0))
    Z.hormiga(d, hx, hy, k=2.0, t=t, alpha=ha, lado=la, andar=0.0 if (s3 + 1.6 < t < tpasa - 0.2) else 1.0, grita=gr)
    if t > thad + 0.6:                                       # vuelve a su piedra, con luz
        va = seg(t, thad + 0.6, thad + 1.6)
        Z.hormiga(d, XP, YP - 34, k=2.0, t=t, alpha=255 * va, lado=1, andar=0.0)
        g.ellipse([XP - 80, YP - 120, XP + 80, YP + 20], fill=(120, 235, 225, int(110 * va)))
    if s3 + 0.2 < t < tgr:                                   # foco en ella
        g.ellipse([hx - 70, hy - 90, hx + 70, hy + 30], fill=(120, 235, 225, int(90 * seg(t, s3 + 0.3, s3 + 1.0))))
    if gr > 0:
        Z.ondas_sonido(d, hx + 30, hy - 40, t, gr, lado=-1, rmax=140)
        Z.bocadillo(d, 720, GY - 330, "¡A VUESTRAS CASAS!", alpha=255 * gr, size=28, cola=-1)
    if t > tluz:
        g.ellipse([560, GY - 160, 980, GY + 40], fill=(80, 230, 225, int(60 * seg(t, tluz, tluz + 2.0))))
    Z.anillos(d, 760, GY + 200, t, tluz + 0.2, 2.4)
    # ---------- TEXTOS ----------
    la_ = 255 * (1 - seg(t, thad - 0.4, thad))
    if la_ > 0: Z.labels(d, t, la_, "EL EJÉRCITO", "LA HORMIGA", s3, tgr, 46, lx=270, rx=760, days=("A LO LEJOS", "MÁS CERCA", "YA LLEGAN"))
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿POR QUÉ UNA SURA SE LLAMA ASÍ?"),
                  (s1, s2 - 0.1, "UN EJÉRCITO ENORME"), (s2, s3 - 0.1, "ABAJO, MILES DE HORMIGAS"),
                  (s3, tq - 0.1, "UNA SE SUBE A UNA PIEDRA"), (tpasa, thad - 0.1, "PASA… SIN APLASTAR A NINGUNA")])
    Z.pregunta(d, t, tq, tgr - 0.1, "¿QUÉ PUEDE HACER ALGO TAN PEQUEÑO?")
    Z.fuente(d, t, thad, tfin, ["«¡OH HORMIGAS, ENTRAD", "EN VUESTRAS MORADAS!»", "ÉL SONRIÓ Y DIJO: «SEÑOR,", "HAZ QUE TE AGRADEZCA»"], "CORÁN 27:18-19 · SURA AN-NAML")
    Z.final(d, t, tfin, "NADIE ES", "DEMASIADO PEQUEÑO.", task, "¿LO SABÍAS? ESCRIBE", "«AN-NAML» (LA HORMIGA)")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
