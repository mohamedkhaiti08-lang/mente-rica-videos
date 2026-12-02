# Estilo Noche · LLEGA SIN MÁS vs SE REFUGIA · "¿Sabes qué dice un musulmán al llegar a un sitio nuevo?" (Sahih Muslim 2708)
# Apuesta segura: hábito de noche + «lo invisible» (como la puerta 1.595 / el baño 1.001), gancho «¿Sabes qué…?» + final «mándaselo».
# Los dos llegan de noche con la maleta a un sitio que no conocen (tiendas de campaña). De la tierra salen sombras.
# Uno entra sin decir nada: las sombras se le sientan alrededor y no duerme (DÍA 1 → 3 → 7). El otro dice la dua y se levanta
# un CERCO DE LUZ alrededor de su tienda: cada sombra que lo toca se deshace en chispas; duerme tranquilo (zzz), raíces.
# Pregunta «¿HASTA CUÁNDO?» → giro: «nada le hará daño hasta que se vaya de ese sitio»: recoge la maleta, sale y el cerco se cierra.
# Objetos nuevos: tienda de campaña, maleta, cerco de luz con columnas (en piezas.py).
# Uso: python3 2026-12-04-1200-sitio-nuevo.py salida.mp4 [t1 t2 ... para fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué dice un musulmán al llegar a un sitio nuevo?",
         "Los dos llegan de noche a un sitio que no conocen.",
         "Uno entra sin decir nada.",
         "El otro dice: me refugio en las palabras perfectas de Allah, del mal de lo que ha creado.",
         "Día tres.",
         "Día siete. Uno ya no duerme tranquilo.",
         "¿Y el otro? ¿Hasta cuándo le dura?",
         "El Profeta, la paz sea con él, dijo: quien lo diga al llegar a un sitio, nada le hará daño hasta que se vaya de allí.",
         "Antes de entrar, dilo.",
         "¿Te la sabías? Mándasela a quien se va de viaje."]
PAUSAS = [0.35, 0.45, 0.5, 0.9, 1.0, 0.6, 1.9, 0.6, 0.5, 1.1]
def SFX(s): return [dict(t=s[3] + 2.0, f=1320, dur=0.8, v=0.06), dict(t=s[4] + 0.6, f=1320, dur=0.8, v=0.05),
                    dict(t=s[7] - 0.35, f=660, dur=2.0, v=0.08), dict(t=s[7] - 0.2, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-04-1200-sitio-nuevo.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, s3, t3, t7, tq, thad, tfin, task = starts
tgiro = thad - 0.6
print("DUR", DUR, starts)

TL, TR = 390, 830                 # tiendas
FL0, FR0 = 110, 620               # figuras de pie al principio (con maleta)
FLS = 95                          # izquierda sentado delante de su tienda
CX, RXC = 770, 250                # cerco de luz
SOMBRA = (112, 100, 138)
EDGE = CX - RXC + 10              # borde izquierdo del cerco

# intentos contra el cerco: t en que la sombra sale de la tierra (sale en 455, va al borde y se deshace)
INTENTOS = [s3 + 1.6, t3 + 0.2, t7 + 0.4]
# sombras que se quedan con el de la izquierda: (x final, t sale, x sale, k)
IZQ = [(250, s1 + 0.3, 470, 0.5), (30, t3 - 0.2, 20, 0.46), (390, t7 - 0.1, 390, 0.62)]

def WM(t): return {**Z.walk_pose(t * 7, amp=0.6), "re": (30, -206), "rh": (44, -146)}

def frame(t):
    bright = 0.1 + 0.08 * seg(t, s3 + 2.0, s3 + 3.5) + 0.8 * seg(t, tgiro, tgiro + 2.4)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    Z.luna(d, g, 930, 250, alpha=200 * seg(t, s1 - 0.3, s1 + 0.8))
    # ---------- bajo el suelo ----------
    hk = 0.25 * seg(t, s2 + 0.8, s2 + 2.2) + 0.3 * seg(t, t3 + 0.3, t3 + 2.0) + 0.45 * seg(t, t7, t7 + 2.0)
    Z.humo_dentro(du, 200, hk, t)
    Z.grietas(d, 200, seg(t, t7 + 0.8, t7 + 2.6), seed=4)
    rg = 0.3 * seg(t, s3 + 2.2, s3 + 3.6) + 0.3 * seg(t, t3 + 0.6, t3 + 2.2) + 0.4 * seg(t, tgiro, tgiro + 2.0)
    Z.roots(d, rg, x0=CX)
    # ---------- tiendas ----------
    Z.tienda(d, g, TL, luz=0.15 * (1 - seg(t, t7, t7 + 1.5)), hundida=0.6 * seg(t, t7 + 0.3, t7 + 1.8))
    Z.tienda(d, g, TR, luz=0.25 + 0.65 * seg(t, s3 + 3.3, s3 + 4.0) * (1 - seg(t, thad + 3.0, thad + 4.2)))
    # ---------- cerco de luz ----------
    ck = seg(t, s3 + 0.9, s3 + 2.4) * (1 - seg(t, thad + 3.6, thad + 5.0))
    pul = sum(max(0, 1 - abs(t - (ti + 1.8)) * 2.5) for ti in INTENTOS) + max(0, 1 - abs(t - tgiro) * 1.5)
    Z.cerco_luz(d, g, CX, RXC, ck, t, pulso=min(1, pul))
    # ---------- IZQUIERDA ----------
    wl = seg(t, s2, s2 + 1.2)
    if t < s2 + 1.2:
        x = lerp(FL0, FLS, wl)
        p = Z.CON_MALETA if wl <= 0 else WM(t)
        figure(d, x, p); Z.maleta(d, x + 44, GY - 74)
    else:
        Z.maleta(d, FLS + 230, GY)
        mk = seg(t, t3, t3 + 1.0); ck_ = seg(t, t7, t7 + 1.2)
        pl = Z.lerp_pose(Z.lerp_pose(Z.sentado(), Z.SENTADO_MIEDO, mk), Z.SENTADO_CANSADO, ck_)
        if t > t3: pl = dict(pl); pl["head"] = (pl["head"][0] + 3 * math.sin(t * 2.3), pl["head"][1])
        figure(d, FLS, pl, alpha=int(255 - 60 * seg(t, tgiro, tgiro + 1.5)))
    for i, (xf, t0, xs, k) in enumerate(IZQ):
        if t < t0: continue
        rise = seg(t, t0, t0 + 1.0)
        if rise < 1: Z.sombra_sale(du, xs, k, rise, 235, t, seed=i, col=SOMBRA)
        else:
            x = lerp(xs, xf, seg(t, t0 + 1.0, t0 + 2.0)) + 6 * math.sin(t * 1.3 + i)
            Z.sombra(du, x, k, 225, t + i, col=SOMBRA)
    # ---------- DERECHA ----------
    entra = seg(t, s3 + 2.6, s3 + 3.6); sale = seg(t, thad + 1.0, thad + 4.6)
    if t < s3 + 2.6:
        p = Z.CON_MALETA if t < s3 else Z.lerp_pose(Z.CON_MALETA, Z.DUA, seg(t, s3, s3 + 0.5) * (1 - seg(t, s3 + 2.2, s3 + 2.6)))
        figure(d, FR0, p); Z.maleta(d, FR0 + 44, GY - 74)
    elif t < s3 + 3.6:
        x = lerp(FR0, TR - 40, entra); a = 255 * (1 - seg(t, s3 + 3.2, s3 + 3.6))
        figure(d, x, WM(t), alpha=int(a)); Z.maleta(d, x + 44, GY - 74, alpha=a)
    elif t < thad + 1.0:
        Z.zzz(d, TR + 40, GY - 230, t, alpha=255 * seg(t, s3 + 3.8, s3 + 4.4) * (1 - seg(t, thad + 0.4, thad + 1.0)))
    else:
        x = lerp(TR - 30, 1180, sale); a = 255 * seg(t, thad + 1.0, thad + 1.4)
        figure(d, x, WM(t), alpha=int(a)); Z.maleta(d, x + 44, GY - 74, alpha=a)
    if s3 < t < t3 - 0.2:
        Z.bocadillo(d, 640, 690, "ME REFUGIO EN ALLAH", alpha=255 * seg(t, s3 + 0.1, s3 + 0.4) * (1 - seg(t, t3 - 0.6, t3 - 0.2)), size=28, cola=-1)
    # ---------- sombras contra el cerco ----------
    for i, ti in enumerate(INTENTOS):
        if not (ti <= t < ti + 2.6): continue
        rise = seg(t, ti, ti + 0.9)
        if rise < 1: Z.sombra_sale(du, 455, 0.5, rise, 240, t, seed=5 + i, col=SOMBRA)
        elif t < ti + 1.8: Z.sombra(du, lerp(455, EDGE - 20, seg(t, ti + 0.9, ti + 1.8)), 0.5, 240, t + i, col=SOMBRA)
        Z.chispas(d, EDGE, GY - 110, t, ti + 1.8, seed=3 + i)
    # sombra grande: sale en la pregunta, empuja el cerco y se deshace en el giro
    if tq - 0.3 < t < tgiro + 1.6:
        rise = seg(t, tq - 0.3, tq + 0.9)
        if t < tgiro:
            if rise < 1: Z.sombra_sale(du, 450, 0.8, rise, 250, t, seed=9, col=SOMBRA)
            else: Z.sombra(du, lerp(450, EDGE - 40, seg(t, tq + 0.9, tgiro - 0.3)) + 5 * math.sin(t * 9) * seg(t, tq + 1.5, tgiro), 0.8, 250, t, col=SOMBRA)
        else:
            Z.sombra(du, EDGE - 40, 0.8 * (1 - 0.5 * seg(t, tgiro, tgiro + 0.8)), 250 * (1 - seg(t, tgiro, tgiro + 0.8)), t, col=SOMBRA)
        Z.chispas(d, EDGE - 20, GY - 200, t, tgiro, dur=1.6, n=26, seed=21)
    Z.anillos(d, CX, GY - 120, t, tgiro, 2.6)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "LLEGA SIN MÁS", "SE REFUGIA", t3, t7, 46, lx=270, rx=760, days=("DÍA 1", "DÍA 3", "DÍA 7"))
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿QUÉ DICE EN UN SITIO NUEVO?"), (s1, s2 - 0.1, "UN SITIO QUE NO CONOCEN"),
                  (s2, s3 - 0.1, "UNO ENTRA SIN DECIR NADA"), (s3, t3 - 0.1, "EL OTRO SE REFUGIA EN ALLAH"),
                  (t7, tq - 0.1, "UNO YA NO DUERME TRANQUILO")])
    Z.pregunta(d, t, tq, thad, "¿HASTA CUÁNDO LE DURA?")
    Z.fuente(d, t, thad, tfin, ["«QUIEN LLEGUE A UN SITIO", "Y DIGA: ME REFUGIO EN LAS", "PALABRAS PERFECTAS DE ALLAH,", "NADA LE HARÁ DAÑO", "HASTA QUE SE VAYA»"], "SAHIH MUSLIM 2708")
    Z.final(d, t, tfin, "ANTES DE ENTRAR,", "DILO.", task, "¿TE LA SABÍAS?", "MÁNDASELA A QUIEN SE VA DE VIAJE")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
