# Estilo Noche · SIN CORÁN vs CON CORÁN · "¿Sabes de qué casa huye el shaitán?" (Sahih Muslim 780)
# Apuesta segura: casa + noche + «lo invisible» (variante de «la puerta», 1.595 TikTok = récord Noche), gancho «¿Sabes…?».
# Dos casas iguales al anochecer; las sombras salen de la tierra entre ellas. En una solo suena la tele: las sombras entran
# y se quedan. En la otra alguien recita Al-Baqara ante un atril: salen ONDAS DE LUZ por las paredes y cada sombra que se
# acerca HUYE… y se mete en la casa de la tele. Día 30: una casa llena de sombras. Giro: una sombra grande lo intenta y huye.
# Objetos nuevos: tele que parpadea, atril (rahl) con el Corán abierto, ondas de recitación, sombra que huye con estela.
# Uso: python3 2026-12-03-1200-casa-baqara.py salida.mp4 [t1 t2 ... para fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes de qué casa huye el shaitán?",
         "Cae la noche.",
         "En una casa, solo suena la tele.",
         "En la otra, alguien recita la sura Al Bácara.",
         "Día diez.",
         "Día treinta. Una casa llena de sombras.",
         "¿Y por qué en la otra no entra ninguna?",
         "El Profeta, la paz sea con él, dijo: no hagáis de vuestras casas tumbas. El shaitán huye de la casa donde se recita la sura Al Bácara.",
         "Tu casa no es una tumba.",
         "¿En tu casa se oye el Corán? Dime: sí, o desde hoy."]
PAUSAS = [0.35, 0.5, 0.5, 1.1, 1.1, 0.6, 1.9, 0.6, 0.5, 1.1]
def SFX(s): return [dict(t=s[3] + 1.2, f=1320, dur=0.8, v=0.06), dict(t=s[4] + 0.5, f=1320, dur=0.8, v=0.05),
                    dict(t=s[7] - 0.35, f=660, dur=2.0, v=0.08), dict(t=s[7] - 0.2, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-03-1200-casa-baqara.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, s3, t10, t30, tq, thad, tfin, task = starts
tgiro = thad - 0.6
print("DUR", DUR, starts)

HL = (40, 470); HR = (610, 1040)          # casas
FL, FR = 95, 690                          # figuras sentadas (miran a la derecha)
TVX, ATX = 330, 800                       # tele y atril
OX, OY = ATX, GY - 120                    # centro de las ondas
SOMBRA = (112, 100, 138)
BORDE = 585                               # donde las ondas las frenan

# sombras: (x donde sale, t sale, destino en la casa de la tele, t en que intenta ir a la casa del Corán o None)
SOMB = [(530, 0.0, 250, None),                 # ya está fuera en el gancho y entra con la tele
        (575, s1 + 0.2, 400, s3 + 0.9),        # intenta la casa del Corán → huye → casa de la tele
        (545, t10 - 0.2, 180, None),
        (590, t10 + 0.1, 330, t10 + 0.7),
        (520, t30 - 0.3, 130, None),
        (580, t30 - 0.1, 420, t30 + 0.5)]

def pos_sombra(t, sx, t0, dest, tgo):
    """Devuelve (modo, x, u, alpha): modo 'sale', 'va', 'huye', 'dentro'."""
    rise = seg(t, t0, t0 + 1.1)
    t_in = max(t0 + 1.1, s2 + 0.3)
    if tgo is None:
        if t < t_in: return "sale", sx, rise, 1
        u = seg(t, t_in, t_in + 1.6); return ("va" if u < 1 else "dentro"), lerp(sx, dest, u), u, 1
    tg = max(tgo, t0 + 1.1)
    if t < tg: return "sale", sx, rise, 1
    if t < tg + 0.7: return "va", lerp(sx, BORDE + 25, seg(t, tg, tg + 0.7)), 0, 1
    u = seg(t, tg + 0.7, tg + 1.6)
    return ("huye" if u < 1 else "dentro"), lerp(BORDE + 25, dest, u), u, 1

def frame(t):
    bright = 0.1 + 0.08 * seg(t, s3, s3 + 1.5) + 0.8 * seg(t, tgiro, tgiro + 2.4)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    Z.sol_poniente(d, g, 540, seg(t, s1 - 0.4, s1 + 1.4))
    # ---------- bajo el suelo ----------
    hk = 0.25 * seg(t, s2 + 1.0, s2 + 2.4) + 0.3 * seg(t, t10 + 0.4, t10 + 2.0) + 0.45 * seg(t, t30, t30 + 2.0)
    Z.humo_dentro(du, 250, hk, t)
    Z.grietas(d, 250, seg(t, tq + 0.3, tq + 2.2), seed=4)
    rg = 0.3 * seg(t, s3 + 1.4, s3 + 2.8) + 0.3 * seg(t, t10 + 0.6, t10 + 2.2) + 0.4 * seg(t, tgiro, tgiro + 2.0)
    Z.roots(d, rg, x0=ATX)
    # ---------- casas ----------
    Z.casa(d, *HL, wall_h=340, roof_h=120)
    Z.casa(d, *HR, wall_h=340, roof_h=120)
    Z.ventana(d, g, 960, GY - 290, 0.35 + 0.65 * seg(t, tgiro, tgiro + 1.5))
    fl = 0.5 + 0.5 * math.sin(t * 13) * math.sin(t * 4.1)
    Z.ventana(d, g, 130, GY - 290, 0.35 * (1 - seg(t, t30, t30 + 1.5)), calida=(110, 130, 190), alpha=255 * (1 - 0.3 * seg(t, t30, t30 + 1.5)))
    # ---------- IZQUIERDA: solo la tele ----------
    Z.tele(d, g, TVX, GY, t, on=0.7 + 0.3 * fl)
    lp = Z.lerp_pose(Z.VE_TELE, Z.CABIZBAJO, 0.4 * seg(t, t10 + 0.6, t10 + 1.6) + 0.6 * seg(t, t30 + 0.6, t30 + 1.8))
    figure(d, FL, lp, alpha=int(255 - 70 * seg(t, tgiro, tgiro + 1.5)))
    # ---------- DERECHA: recita Al-Baqara ----------
    rec = 0.55 + 0.45 * seg(t, s3, s3 + 1.0)
    Z.atril(d, g, ATX, GY, t, luz=0.5 + 0.5 * seg(t, s3, s3 + 1.0) + 0.5 * seg(t, tgiro, tgiro + 1.0))
    rp = dict(Z.LEE); bob = 4 * math.sin(t * 3.2) * seg(t, s3, s3 + 0.5)
    rp["head"] = (rp["head"][0], rp["head"][1] + bob)
    figure(d, FR, rp)
    Z.ondas(d, g, OX, OY, t, rec * (1 + 0.3 * seg(t, tgiro, tgiro + 1.0)), rmax=300 + 120 * seg(t, tgiro, tgiro + 1.2), arco=(150, 390))
    if s3 < t < t10 - 0.2:
        Z.bocadillo(d, 790, 655, "AL-BAQARA", alpha=255 * seg(t, s3 + 0.1, s3 + 0.4) * (1 - seg(t, t10 - 0.6, t10 - 0.2)), size=28, cola=-1)
    # ---------- sombras ----------
    for i, (sx, t0, dest, tgo) in enumerate(SOMB):
        if t < t0: continue
        modo, x, u, _ = pos_sombra(t, sx, t0, dest, tgo)
        k = 0.5
        if modo == "sale": Z.sombra_sale(du, x, 0.55, u, 245, t, seed=i, col=SOMBRA)
        elif modo == "va": Z.sombra(du, x, 0.55, 245, t + i, col=SOMBRA)
        elif modo == "huye": Z.sombra_huye(du, BORDE + 25, dest, u, 245, t, k=0.55 - 0.05 * u, seed=i, col=SOMBRA)
        else: Z.sombra(du, x, k, 225, t + i, col=SOMBRA)
        if tgo is not None: Z.chispas(d, BORDE + 40, GY - 120, t, max(tgo, t0 + 1.1) + 0.65, seed=3 + i)
    # sombra grande: se acerca en la pregunta y huye en el giro
    if t > tq - 0.4:
        rise = seg(t, tq - 0.4, tq + 0.8)
        if t < tgiro:
            x = lerp(545, BORDE + 10, seg(t, tq + 0.6, tgiro - 0.2))
            if rise < 1: Z.sombra_sale(du, 545, 0.78, rise, 250, t, seed=9, col=SOMBRA)
            else: Z.sombra(du, x + 4 * math.sin(t * 9) * seg(t, tq + 1.4, tgiro), 0.78, 250, t, col=SOMBRA)
        else:
            u = seg(t, tgiro, tgiro + 1.1)
            Z.sombra_huye(du, BORDE + 10, 300, u, 250 * (1 - seg(t, tgiro + 0.8, tgiro + 1.4)), t, k=0.78, seed=9, hunde=seg(t, tgiro + 0.5, tgiro + 1.4), col=SOMBRA)
            Z.chispas(d, BORDE + 40, GY - 200, t, tgiro, dur=1.6, n=26, seed=21)
    Z.humo_casa(du, HL[0], HL[1], GY - 330, 0.2 * seg(t, t10 + 1.0, t10 + 2.5) + 0.75 * seg(t, t30 + 0.3, t30 + 2.3), t)
    if t > tgiro: g.ellipse([HR[0] - 40, GY - 470, HR[1] + 40, GY + 30], fill=(80, 230, 225, int(70 * seg(t, tgiro, tgiro + 2.0))))
    Z.anillos(d, OX, OY, t, tgiro, 2.6)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "SIN CORÁN", "CON CORÁN", t10, t30, 46, lx=270, rx=750)
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿DE QUÉ CASA HUYE EL SHAITÁN?"), (s1, s2 - 0.1, "CAE LA NOCHE"),
                  (s2, s3 - 0.1, "EN UNA, SOLO SUENA LA TELE"), (s3, t10 - 0.1, "EN LA OTRA, RECITAN AL-BAQARA"),
                  (t30, tq - 0.1, "UNA CASA LLENA DE SOMBRAS")])
    Z.pregunta(d, t, tq, thad, "¿Y EN LA OTRA?")
    Z.fuente(d, t, thad, tfin, ["«NO HAGÁIS DE VUESTRAS", "CASAS TUMBAS: EL SHAITÁN", "HUYE DE LA CASA DONDE", "SE RECITA AL-BAQARA»"], "SAHIH MUSLIM 780")
    Z.final(d, t, tfin, "TU CASA", "NO ES UNA TUMBA.", task, "¿EN TU CASA SE OYE EL CORÁN?", "DIME: «SÍ» O «DESDE HOY»")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
