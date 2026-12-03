# Estilo Noche · NO HACE CASO vs SE REFUGIA · "¿Sabes por qué un musulmán pide refugio cuando rebuzna un burro?" (Sahih al-Bujari 3303)
# Apuesta segura: «lo invisible» de noche + gancho de curiosidad «¿Sabes por qué un musulmán…?» (puerta 1.596, balanza 1.542, baño 1.005).
# Noche: un burro rebuzna entre los dos (bocadillo «¡IIH-AAA!» + ondas). Uno sigue con el móvil; el otro dice «me refugio en Allah»
# y le rodea una cúpula de luz. Bajo el suelo: humo y grietas vs raíces. «¿QUÉ HA VISTO EL BURRO?» → silencio → «MIRA LO QUE VE ÉL»:
# aparecen las sombras (dos sentadas junto al primero; la que va hacia el otro se deshace contra su cúpula).
# DÍA 30, al amanecer: un gallo canta en la valla («¡KIKIRIKÍ!») y aparecen unas ALAS DE LUZ (el ángel, sin cuerpo ni rostro);
# el segundo levanta las manos («Allah, dame de Tu favor») y le cae luz; el cielo se ilumina. Lema «ELLOS LO VEN. TÚ, PIDE.».
# Objetos nuevos (en piezas.py): burro que rebuzna, gallo que canta, valla, ondas de sonido.
# Uso: python3 2026-12-05-1200-burro-gallo.py salida.mp4 [t1 t2 ... para fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán pide refugio cuando rebuzna un burro?",
         "Uno sigue a lo suyo.",
         "El otro dice: me refugio en Allah del shaitán.",
         "Día diez. Uno, cada vez más cansado.",
         "Pero… ¿qué ha visto el burro?",
         "Día treinta. Al amanecer, canta el gallo. ¿Y él qué ha visto?",
         "El Profeta, la paz sea con él, dijo: si oís al gallo, pedid a Allah de Su favor: ha visto un ángel. Si oís al burro, refugiaos en Allah: ha visto un shaitán.",
         "Ellos lo ven. Tú, pide.",
         "¿Lo sabías? Dime sí o no, y mándaselo."]
PAUSAS = [0.4, 0.35, 0.55, 0.45, 2.9, 1.3, 0.5, 0.4, 0.9]
def SFX(s): return [dict(t=s[2] + 1.6, f=1320, dur=0.8, v=0.06), dict(t=s[4] + 2.0, f=880, dur=1.2, v=0.06),
                    dict(t=s[5] + 2.7, f=660, dur=2.0, v=0.08), dict(t=s[5] + 2.85, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-05-1200-burro-gallo.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s2, s3, t10, tq, t30, thad, tfin, task = starts
trev = tq + 2.0                    # se ven las sombras (lo que ve el burro)
tang = t30 + 2.7                   # el gallo ha visto un ángel: se abren las alas
print("DUR", DUR, starts)

XL, XR, XB = 170, 880, 390         # figuras y burro
VX0, VX1, XG = 610, 690, 650       # valla y gallo
SOMBRA = (112, 100, 138)
TEAL = (130, 240, 232)
REBUZNOS = [-0.4, s3 - 1.5, t10 + 0.2]       # el burro rebuzna (cada uno ~1.6 s)

def rebuzno(t):
    return max([math.sin(math.pi * seg(t, r, r + 1.6)) if r <= t < r + 1.6 else 0 for r in REBUZNOS] + [0])

def frame(t):
    amanece = seg(t, t30, t30 + 1.5)
    bright = 0.08 + 0.12 * amanece + 0.75 * seg(t, tang, tang + 2.4)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    Z.luna(d, g, 930, 250, alpha=200 * (1 - amanece))
    # ---------- bajo el suelo ----------
    hk = 0.3 * seg(t, s2 + 0.6, s2 + 2.0) + 0.35 * seg(t, t10 + 0.3, t10 + 2.0) + 0.35 * seg(t, t30, t30 + 2.0)
    Z.humo_dentro(du, XL + 20, hk, t)
    Z.grietas(d, XL + 20, seg(t, t10 + 0.8, t10 + 2.6) * 0.6 + 0.4 * seg(t, t30, t30 + 2.0), seed=4)
    rg = 0.3 * seg(t, s3 + 1.8, s3 + 3.2) + 0.3 * seg(t, t10 + 0.6, t10 + 2.2) + 0.4 * seg(t, tang, tang + 2.0)
    Z.roots(d, rg, x0=XR)
    # ---------- burro ----------
    rb = rebuzno(t)
    bx, by = Z.burro(d, XB, 1.0, t, rebuzna=rb, lado=1)
    if rb > 0.05:
        Z.bocadillo(d, bx + 10, by - 80, "¡IIH-AAA!", alpha=255 * min(1, rb * 2), size=26, cola=-1)
        Z.ondas_sonido(d, bx, by, t, rb, lado=1)
    # el burro mira hacia la sombra en la revelación (un brillo en su ojo)
    # ---------- valla y gallo (día 30) ----------
    va = 255 * seg(t, t30 - 0.2, t30 + 0.8)
    if va > 0:
        yv = Z.valla(d, VX0, VX1, alpha=va)
        canta = math.sin(math.pi * seg(t, t30 + 0.9, t30 + 2.7)) if t30 + 0.9 <= t < t30 + 2.7 else 0
        canta = max(canta, math.sin(math.pi * seg(t, thad + 2.0, thad + 3.6)) if thad + 2.0 <= t < thad + 3.6 else 0)
        px, py = Z.gallo(d, g, XG, yv, 0.95, t, alpha=va, lado=1, canta=canta)
        if canta > 0.05:
            Z.bocadillo(d, px + 30, py - 70, "¡KIKIRIKÍ!", alpha=255 * min(1, canta * 2), size=24, cola=-1)
            Z.ondas_sonido(d, px, py, t, canta, lado=1, rmax=70)
    # ---------- IZQUIERDA ----------
    ck = seg(t, t10, t10 + 1.2)
    if t < t10:
        figure(d, XL, Z.PHONE); Z.movil(d, g, XL + 34, GY - 272)
    else:
        pl = Z.lerp_pose(Z.SENTADO_MOVIL, Z.SENTADO_CANSADO, seg(t, t30, t30 + 1.2))
        figure(d, XL - 40, pl, alpha=int(255 - 70 * seg(t, tang, tang + 1.5)))
        Z.movil(d, g, XL - 40 + 60, GY - 130, alpha=255 * (1 - seg(t, t30, t30 + 1.0)))
    # sombras que ve el burro (solo desde la revelación)
    rev = seg(t, trev, trev + 1.0)
    for i, (sx, k_) in enumerate(((35, 0.5), (275, 0.52))):
        if rev > 0:
            Z.sombra_sale(du, sx, k_, rev, 230, t, seed=i, col=SOMBRA)
    # ---------- DERECHA ----------
    if t < s3:
        pr = P["stand"]
    elif t < tang:
        pr = Z.lerp_pose(P["stand"], Z.DUA, seg(t, s3, s3 + 0.5) * (1 - seg(t, s3 + 2.6, s3 + 3.1)))
    else:
        pr = Z.lerp_pose(P["stand"], Z.DUA, seg(t, tang, tang + 0.4))
        pr = Z.lerp_pose(pr, P["joy"], seg(t, thad + 0.6, thad + 1.2) * (1 - seg(t, tfin - 0.5, tfin)))
    figure(d, XR, pr)
    cup = seg(t, s3 + 0.6, s3 + 1.8)
    pul = max(0, 1 - abs(t - (trev + 1.6)) * 2)
    Z.cupula(d, g, XR, cup, t, r=180 + 30 * pul)
    if s3 < t < t10 - 0.1:
        Z.bocadillo(d, 730, 800, "ME REFUGIO EN ALLAH", alpha=255 * seg(t, s3 + 0.1, s3 + 0.4) * (1 - seg(t, t10 - 0.5, t10 - 0.1)), size=26, cola=1)
    # la sombra que va hacia él y se deshace contra la cúpula (en la revelación)
    if trev <= t < trev + 1.6:
        u = seg(t, trev, trev + 1.6)
        Z.sombra(du, lerp(600, XR - 200, u), 0.5, 230 * rev * (1 - seg(u, 0.85, 1.0)), t, col=SOMBRA)
    Z.chispas(d, XR - 185, GY - 120, t, trev + 1.55, dur=1.5, n=22, seed=5)
    # ---------- el ángel (lo que ve el gallo) ----------
    ak = seg(t, tang, tang + 1.6)
    if ak > 0:
        Z.alas_luz(d, g, 430, 730, ak, t, alpha=230 * (1 - seg(t, thad, thad + 0.6)), tam=0.85)
    if tang + 0.2 < t < thad:
        Z.bocadillo(d, 760, 790, "¡DAME DE TU FAVOR!", alpha=255 * seg(t, tang + 0.2, tang + 0.5) * (1 - seg(t, thad - 0.4, thad)), size=20, cola=1)
    if t > tang:   # luz que le cae
        Z.destellos(d, g, XR, GY - 420, GY - 40, t, seg(t, tang + 0.4, tang + 1.4), seed=8, col=(170, 250, 240))
        g.ellipse([XR - 170, GY - 440, XR + 170, GY + 30], fill=(80, 230, 225, int(80 * seg(t, tang + 0.4, tang + 2.0))))
    Z.anillos(d, XR, GY - 160, t, tang + 0.3, 2.4)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "NO HACE CASO", "SE REFUGIA", t10, t30, 46, lx=270, rx=760)
    Z.subs(d, t, [(-0.4, s2 - 0.1, "¿POR QUÉ CUANDO REBUZNA UN BURRO?"),
                  (s2, s3 - 0.1, "UNO SIGUE A LO SUYO"), (s3, t10 - 0.1, "EL OTRO SE REFUGIA EN ALLAH"),
                  (t10, tq - 0.1, "UNO, CADA VEZ MÁS CANSADO"), (trev, t30 - 0.1, "MIRA LO QUE VE ÉL"),
                  (t30, tang - 0.1, "AL AMANECER, CANTA EL GALLO"), (tang, thad - 0.1, "¿Y ÉL? HA VISTO UN ÁNGEL")])
    Z.pregunta(d, t, tq, trev - 0.1, "¿QUÉ HA VISTO EL BURRO?")
    Z.fuente(d, t, thad, tfin, ["«SI OÍS AL GALLO, PEDID", "A ALLAH DE SU FAVOR: HA", "VISTO UN ÁNGEL. SI OÍS", "AL BURRO, REFUGIAOS EN", "ALLAH: HA VISTO UN SHAITÁN»"], "SAHIH AL-BUJARI 3303")
    Z.final(d, t, tfin, "ELLOS LO VEN.", "TÚ, PIDE.", task, "¿LO SABÍAS? DIME SÍ O NO", "Y MÁNDASELO A ALGUIEN")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
