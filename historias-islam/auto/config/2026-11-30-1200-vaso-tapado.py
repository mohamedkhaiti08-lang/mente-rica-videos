# Estilo Noche · DESTAPADO vs TAPADO · "¿Sabes por qué un musulmán tapa el vaso antes de dormir?" (Sahih Muslim 2012)
# Apuesta segura y PARTE 2 de «la puerta» (27 nov, 1.589 TikTok = el doble de la media): mismo hadiz de la noche,
# hábito diario de la sunnah + «lo invisible», gancho «¿Sabes por qué…?».
# Dos mesitas de noche con un vaso de agua. Cae la noche y las sombras salen de la tierra. Uno deja el agua destapada:
# una sombra mete un hilo de humo en su vaso y el agua se enturbia (humo bajo el suelo). El otro la tapa diciendo
# «bismillah»: la sombra empuja la tapa y se deshace en chispas; le crecen raíces. Día 30: NO ENCUENTRA LA TAPA (busca a
# un lado y a otro) → «¿Y AHORA QUÉ HACE?» → giro: pone un PALITO atravesado y dice «bismillah»… y la sombra tampoco entra.
# Objetos nuevos: vaso con tapa/palito y agua que se enturbia, mesita de noche; pose BUSCA.
# Uso: python3 2026-11-30-1200-vaso-tapado.py salida.mp4 [t1 t2 ... para fotogramas]   (NOVOZ=1 reutiliza el guion)
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán tapa el vaso antes de dormir?",
         "Cae la noche… y salen las sombras.",
         "Uno deja el agua destapada.",
         "El otro la tapa y dice: bismillah.",
         "Día diez.",
         "Día treinta. No encuentra la tapa.",
         "¿Y ahora qué hace?",
         "Pone un palito encima… y dice: bismillah.",
         "El Profeta, la paz sea con él, dijo: tapad los recipientes; el shaitán no destapa un recipiente. Y si solo tienes un palito, ponlo y nombra a Allah.",
         "Un palito. Un nombre.",
         "¿Lo sabías? Mándaselo a quien deja el vaso destapado."]
PAUSAS = [0.3, 0.4, 0.4, 0.8, 0.7, 0.45, 1.5, 0.6, 0.4, 0.4, 1.0]
def SFX(s): return [dict(t=s[3] + 1.3, f=1320, dur=0.8, v=0.06), dict(t=s[4] + 0.6, f=1320, dur=0.8, v=0.05),
                    dict(t=s[7] + 1.4, f=660, dur=2.0, v=0.08), dict(t=s[7] + 1.55, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-11-30-1200-vaso-tapado.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, s3, t10, t30, tq, tpal, thad, tfin, task = starts
tluz = tpal + 1.4                     # el palito encaja y el cielo empieza a iluminarse
print("DUR", DUR, starts)

FL, FR = 170, 905                     # figuras
ML, MR = 360, 715                     # mesitas
SOMBRA = (96, 86, 118)
TEAL = (130, 240, 232)
TAPA_ = dict(P["stand"]); TAPA_.update(re=(48, -214), rh=(92, -206))       # mano hacia la mesita (derecha)
TAPA_L = Z.espejo(TAPA_)                                                     # mano hacia la mesita (izquierda)
CARGADO = dict(P["stand"]); CARGADO.update(head=(18, -270), neck=(10, -236), hip=(0, -124), le=(30, -180), lh=(40, -122),
                                           re=(36, -182), rh=(50, -124), lk=(-10, -60), rk=(18, -60))

def frame(t):
    bright = 0.1 + 0.06 * seg(t, s3, s3 + 1.5) + 0.84 * seg(t, tluz, tluz + 2.6)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    Z.sol_poniente(d, g, 540, seg(t, 0.0, s1 + 1.2))
    Z.luna(d, g, 990, 455 - 25 * seg(t, s1, s1 + 2.5), alpha=255 * seg(t, s1, s1 + 1.5) * (1 - seg(t, tluz, tluz + 2.0)))
    # ---------- bajo el suelo ----------
    hk = 0.3 * seg(t, s2 + 1.4, s2 + 2.8) + 0.3 * seg(t, t10 + 0.3, t10 + 1.8) + 0.4 * seg(t, t30, t30 + 2.0)
    Z.humo_dentro(du, ML - 40, hk, t)
    Z.grietas(d, FL + 30, seg(t, tq, tq + 2.0), seed=4)
    rg = 0.3 * seg(t, s3 + 1.5, s3 + 3.0) + 0.3 * seg(t, t10 + 0.4, t10 + 2.0) + 0.4 * seg(t, tluz, tluz + 2.0)
    Z.roots(d, rg, x0=MR + 70)
    # ---------- mesitas y vasos ----------
    yl = Z.mesita(d, ML); yr = Z.mesita(d, MR)
    osc = 0.35 * seg(t, s2 + 1.3, s2 + 2.6) + 0.3 * seg(t, t10 + 0.3, t10 + 1.5) + 0.35 * seg(t, t30, t30 + 1.5)
    Z.vaso(d, g, ML, yl - 4, oscuro=osc, tapa=0.0, t=t, h=104, w0=56, w1=76)
    # tapa: baja con «bismillah» y desaparece (cada noche) antes del día 30
    tapa_k = seg(t, s3 + 0.3, s3 + 1.1) * (1 - seg(t, t30 - 0.4, t30))
    tapa_k = max(tapa_k, seg(t, t10 + 0.0, t10 + 0.6) * (1 - seg(t, t30 - 0.4, t30)))
    Z.vaso(d, g, MR, yr - 4, oscuro=0.0, tapa=tapa_k, palito=seg(t, tpal + 0.6, tpal + 1.4), t=t, h=104, w0=56, w1=76,
           brillo=0.6 * seg(t, s3 + 1.0, s3 + 1.6) * (1 - seg(t, s3 + 2.4, s3 + 3.2)) + seg(t, tluz, tluz + 1.5))
    # ---------- sombras que salen de la tierra ----------
    # 0: va al vaso destapado (y se queda); 1: empuja la tapa y se deshace; 2: día 10 → vaso izq.; 3: día 10 → tapa;
    # 4: día 30 → espera junto al vaso sin tapa… y se deshace al caer el palito
    sal = [(470, s1 + 0.2, "L"), (600, s1 + 0.6, "R"), (500, t10 + 0.0, "L"), (585, t10 + 0.2, "R"), (560, t30 + 0.4, "W")]
    for i, (sx, t0, tipo) in enumerate(sal):
        rise = seg(t, t0, t0 + 1.1)
        if rise <= 0: continue
        if tipo == "L":
            u = seg(t, max(t0 + 1.1, s2 + 0.2), max(t0 + 1.1, s2 + 0.2) + 1.2)
            x = lerp(sx, ML + 85, u); al = 235 * (1 - 0.5 * seg(t, tluz, tluz + 2))
            Z.sombra_sale(du, x, 0.5, rise, al, t, seed=i, col=SOMBRA)
            if u > 0.6 and i == 0:
                Z.hilo_sombra(du, x - 20, GY - 150, ML + 10, yl - 60, seg(t, s2 + 1.0, s2 + 2.0), t, alpha=al, col=SOMBRA, r=14)
        elif tipo == "R":
            t_go = max(t0 + 1.1, s3 + 1.2)
            if t < t_go: Z.sombra_sale(du, sx, 0.5, rise, 235, t, seed=i, col=SOMBRA)
            else:
                u = seg(t, t_go, t_go + 0.9)
                Z.sombra(du, lerp(sx, MR - 60, u), 0.5, 235 * (1 - seg(t, t_go + 0.8, t_go + 1.1)), t + i, reach=0.0, col=SOMBRA)
                Z.chispas(d, MR, yr - 112, t, t_go + 0.8, seed=7 + i)
        else:   # día 30: espera junto al vaso sin tapa
            u = seg(t, t0 + 1.1, t0 + 2.2)
            x = lerp(sx, MR - 75, u); al = 235 * (1 - seg(t, tpal + 1.6, tpal + 1.9))
            Z.sombra_sale(du, x, 0.5, rise, al, t, seed=i, col=SOMBRA)
            if t > tpal + 1.6: Z.chispas(d, MR, yr - 112, t, tpal + 1.6, seed=21)
    # ---------- IZQUIERDA: destapado ----------
    lp = Z.lerp_pose(P["stand"], CARGADO, 0.4 * seg(t, t10 + 0.6, t10 + 1.6))
    lp = Z.lerp_pose(lp, CARGADO, seg(t, t30 + 0.4, t30 + 1.4))
    lp = Z.lerp_pose(lp, Z.espejo(P["sad"]), seg(t, tluz + 0.4, tluz + 1.6))
    figure(d, FL, lp, alpha=int(255 - 70 * seg(t, tluz, tluz + 1.5)))
    # ---------- DERECHA: tapado ----------
    mano = seg(t, s3, s3 + 0.35) * (1 - seg(t, s3 + 1.5, s3 + 2.0)) + seg(t, t10, t10 + 0.3) * (1 - seg(t, t10 + 0.8, t10 + 1.1)) \
           + seg(t, tpal + 0.1, tpal + 0.5) * (1 - seg(t, tpal + 1.6, tpal + 2.0))
    busca = seg(t, t30 + 0.2, t30 + 0.6) * (1 - seg(t, tpal - 0.2, tpal + 0.2))
    rp = Z.lerp_pose(P["stand"], TAPA_L, min(1, mano))
    lado = math.sin((t - t30) * 3.2)
    rp = Z.lerp_pose(rp, Z.BUSCA if lado > 0 else Z.espejo(Z.BUSCA), busca * abs(lado) ** 0.5)
    rp = Z.lerp_pose(rp, P["joy"], seg(t, tluz + 0.6, tluz + 1.4) * (1 - seg(t, tfin - 0.2, tfin + 0.4)))
    figure(d, FR, rp)
    if s3 + 0.1 < t < t10 - 0.2:
        Z.bocadillo(d, 880, GY - 420, "BISMILLAH", alpha=255 * seg(t, s3 + 0.1, s3 + 0.4) * (1 - seg(t, t10 - 0.6, t10 - 0.2)), size=28, cola=-1)
    if t30 + 0.6 < t < tq + 0.2:
        Z.pensamiento(d, 860, GY - 450, "¿Y LA TAPA?", alpha=255 * seg(t, t30 + 0.6, t30 + 0.9) * (1 - seg(t, tq - 0.2, tq + 0.2)), size=26, hacia=(FR, GY - 330))
    if tpal + 0.9 < t < thad + 1.0:
        Z.bocadillo(d, 880, GY - 420, "BISMILLAH", alpha=255 * seg(t, tpal + 0.9, tpal + 1.2) * (1 - seg(t, thad + 0.5, thad + 1.0)), size=28, cola=-1,
                    col=(170, 245, 238), borde=TEAL)
    if t > tluz: g.ellipse([FR - 260, GY - 430, FR + 160, GY + 30], fill=(80, 230, 225, int(70 * seg(t, tluz, tluz + 2.0))))
    Z.anillos(d, MR, yr - 70, t, tluz, 2.6)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "DESTAPADO", "TAPADO", t10, t30, 46, lx=255, rx=790)
    Z.subs(d, t, [(-0.4, s1 - 0.15, "¿POR QUÉ TAPA EL VASO DE NOCHE?"), (s1, s2 - 0.1, "CAE LA NOCHE… Y SALEN LAS SOMBRAS"),
                  (s2, s3 - 0.1, "UNO DEJA EL AGUA DESTAPADA"), (s3, t10 - 0.1, "EL OTRO LA TAPA: «BISMILLAH»"),
                  (t30, tq - 0.1, "NO ENCUENTRA LA TAPA"), (tpal, thad - 0.1, "UN PALITO… Y «BISMILLAH»")])
    Z.pregunta(d, t, tq, tpal, "¿Y AHORA QUÉ HACE?")
    Z.fuente(d, t, thad, tfin, ["«TAPAD LOS RECIPIENTES:", "EL SHAITÁN NO DESTAPA", "UN RECIPIENTE… Y SI SOLO", "TIENES UN PALITO, PONLO", "Y NOMBRA A ALLAH»"], "SAHIH MUSLIM 2012")
    Z.final(d, t, tfin, "UN PALITO.", "UN NOMBRE.", task, "¿LO SABÍAS? MÁNDASELO A", "QUIEN DEJA EL VASO DESTAPADO")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
