# Estilo Noche · FUERA vs DENTRO · "¿Sabes qué perro sale en el Corán… guardando una cueva?" (Corán 18:18 · 18:25 · 18:16)
# EXPLORAR · animales (araña 1.502 TT, perros de noche 1.268 IG) + variante «lo que pasa fuera vs lo que Allah guarda dentro».
# Prueba corta 22-27 dic: ~26 s, el giro (309 años) antes del segundo 15 y el objeto raro (perro en la boca de una cueva) en el 1.er fotograma.
# A la izquierda, FUERA: una ciudad que cambia con los siglos (casitas → ruinas → torres) mientras la luna cruza el cielo a toda
# velocidad. A la derecha, DENTRO: una montaña en corte con la cueva; tres jóvenes duermen y su perro está tumbado en la entrada,
# con las patas estiradas. «¿CUÁNTO TIEMPO DURMIERON?» → «300 AÑOS… Y NUEVE MÁS». La cueva se llena de calma turquesa.
# Sin fijar cuántos eran (18:22: solo Allah lo sabe): los de atrás se pierden en la penumbra de la cueva.
# Objetos nuevos (en piezas.py): montana_cueva, ciudad_epoca.
# Uso: python3 2026-12-26-1200-perro-cueva.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué perro sale en el Corán… guardando una cueva?",
         "Unos jóvenes se refugian en una cueva, por su fe.",
         "Alá les hace dormir… y su perro se tumba en la entrada.",
         "Fuera pasan los años. Cien… doscientos…",
         "¿Cuánto tiempo crees que durmieron?",
         "Trescientos años… y nueve más.",
         "Y el Corán no se olvidó… ni de su perro.",
         "Quien se refugia en Alá… Alá lo guarda.",
         "¿Cuántos años habrías dicho tú? Comenta."]
PAUSAS = [0.3, 0.25, 0.25, 0.2, 1.1, 0.6, 0.3, 0.35, 1.3]
def SFX(s): return [dict(t=s[5] + 0.05, f=660, dur=2.0, v=0.07), dict(t=s[5] + 0.2, f=990, dur=2.0, v=0.05),
                    dict(t=s[6] + 1.6, f=1320, dur=1.2, v=0.05), dict(t=s[7] + 0.05, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-26-1200-perro-cueva.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, s2, t10, tq, th, tperro, tfin, task = starts
print("DUR", DUR, starts)

CX0, CX1 = 30, 400                       # ciudad (fuera)
MX0, MX1, PICO = 500, 1110, (790, 690)   # montaña
CAM = (680, 1010, 210); BOCA = (575, 680)
PERRO_X = 630
DUERMEN = ((875, 0), (925, 22), (970, 42), (1005, 60))
FONDO_CUEVA = (10, 13, 19)
NIEBLA = (1.0, 0.62, 0.28, 0.1)       # los de atrás se pierden en la penumbra: el Corán no fija su número (18:22)
TEAL = (150, 245, 238)

def era(t):                              # siglos que pasan fuera
    return 2.0 * seg(t, t10 + 0.2, tq - 0.2) + 0.0 * t

def anos(t):
    if t < t10: return None
    if t < th: return int(1 + 229 * seg(t, t10 + 0.2, tq + 0.4))
    return 309

def frame(t):
    calma = seg(t, th, th + 1.5)
    bright = 0.04 + 0.08 * seg(t, s2, s2 + 2) + 0.28 * calma
    base, fg, d, glow, g = Z.base_frame(t, bright)
    # ---------- el cielo: la luna cruza deprisa mientras pasan los siglos ----------
    rap = seg(t, t10, t10 + 0.6) * (1 - seg(t, th - 0.4, th))
    ph = (t - t10) * 1.4 * rap if t > t10 else 0
    lx = 140 + (ph % 1) * 820 if rap > 0.05 else 165; ly = 790 - 100 * math.sin(math.pi * (ph % 1)) if rap > 0.05 else 655
    Z.luna(d, g, lx, ly, r=28, alpha=int(200 * (1 - 0.6 * rap * abs(math.sin(math.pi * (ph % 1)) - 0.5))))
    # ---------- FUERA: la ciudad ----------
    Z.ciudad_epoca(d, g, CX0, CX1, era(t), t)
    if t < t10 + 0.6:                    # gente de la ciudad (día 1): dos figuras pequeñas
        al = 255 * (1 - seg(t, t10, t10 + 0.6))
        Z.mini_figure(d, 170 + 20 * math.sin(t * 0.8), Z.walk_pose(t * 5, 0.5), k=0.45, alpha=al, col=(200, 200, 205))
        Z.mini_figure(d, 330 - 15 * math.sin(t * 0.7), Z.walk_pose(t * 5 + 1, 0.5), k=0.42, alpha=al, col=(200, 200, 205))
    # ---------- DENTRO: la montaña y la cueva ----------
    Z.montana_cueva(d, g, MX0, MX1, PICO, t, luz=0.35 * seg(t, s2 + 0.5, s2 + 2.5) + 0.65 * calma, boca=BOCA, camara=CAM)
    # bajo el suelo: raíces de luz bajo la cueva (lo que Allah guarda)
    Z.roots(d, seg(t, th, th + 3), x0=830,
            col=tuple(int(lerp(a, b, calma)) for a, b in zip(CREAM, TEAL)))
    # los jóvenes: llegan andando (s1) y se tumban (s2)
    for i, (xf, dy) in reversed(list(enumerate(DUERMEN))):
        lleg = seg(t, s1 + 0.2 + 0.25 * i, s1 + 1.8 + 0.25 * i)
        xx = lerp(420 + 24 * i, xf - 70, lleg) if t < s2 + 0.2 else xf - 70 * (1 - seg(t, s2 + 0.2 + 0.2 * i, s2 + 1.2 + 0.2 * i))
        tum = seg(t, s2 + 0.2 + 0.2 * i, s2 + 1.2 + 0.2 * i)
        respira = 1.5 * math.sin(t * 1.6 + i)
        colj = tuple(int(lerp(a, b, 0.5 * calma)) for a, b in zip(CREAM, (205, 255, 250)))
        colj = tuple(int(lerp(b, a, NIEBLA[i])) for a, b in zip(colj, FONDO_CUEVA if lleg > 0.6 else (24, 34, 42)))
        if tum <= 0:
            Z.mini_figure(d, xx, Z.walk_pose(t * 6 + i, 0.6 * min(1, 4 * lleg * (1 - lleg)) + 0.02), k=0.5, col=colj, y0=GY - dy * lleg)
        else:
            Z.mini_figure(d, xx, P["stand"], k=lerp(0.5, 0.45, tum), rot=-(math.pi / 2) * tum * 0.97, col=colj, y0=GY - dy - 4 * tum + respira * tum)
    if seg(t, s2 + 1.2, s2 + 2.2) > 0:
        Z.zzz(d, 930, GY - 150, t, alpha=200 * seg(t, s2 + 1.2, s2 + 2.2) * (1 - seg(t, th, th + 0.5))) if hasattr(Z, "zzz") else None
    # el perro, en la boca de la cueva (visible desde el primer fotograma, mirando fuera)
    perro_luz = seg(t, tperro, tperro + 1.0)
    pcol = tuple(int(lerp(a, b, perro_luz)) for a, b in zip(CREAM, (190, 255, 250)))
    if perro_luz > 0: g.ellipse([PERRO_X - 120, GY - 140, PERRO_X + 120, GY + 30], fill=(100, 240, 232, int(110 * perro_luz)))
    Z.perro(d, PERRO_X, k=0.95, t=t, lado=-1, tumbado=seg(t, s2 + 1.0, s2 + 2.0), cabeza=0.0, col=pcol, fondo=(10, 13, 19))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, tperro - 0.5, tperro - 0.1))
    if la > 0:
        s_ = 46
        spaced(d, "FUERA", 255, 330, s_, la); spaced(d, "DENTRO", 765, 330, s_, la)
        n = anos(t); txt = "DÍA 1" if n is None else ("AÑO ???" if tq + 0.6 <= t < th else f"AÑO {n}")
        pulse = 1 + 0.3 * max(0, 1 - abs(t - th) * 2.5) + 0.2 * max(0, 1 - abs(t - t10) * 3)
        for x_ in (255, 765): spaced(d, txt, x_, 400, int(38 * pulse), la * 0.85, col=(200, 225, 222))
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ PERRO SALE", W / 2, 505, 44, al); spaced(d, "EN EL CORÁN?", W / 2, 572, 44, al)
    Z.subs(d, t, [(s1, s2 - 0.1, "SE REFUGIAN EN UNA CUEVA POR SU FE"), (s2, t10 - 0.1, "ALLAH LES HACE DORMIR"),
                  (t10, tq - 0.1, "FUERA PASAN LOS AÑOS")])
    Z.pregunta(d, t, tq, th - 0.05, "¿CUÁNTO TIEMPO DURMIERON?")
    if th <= t < tperro:
        al = 255 * seg(t, th, th + 0.3) * (1 - seg(t, tperro - 0.3, tperro))
        spaced(d, "300 AÑOS…", W / 2, 520, 64, al); spaced(d, "Y NUEVE MÁS", W / 2, 600, 46, al * seg(t, th + 1.0, th + 1.4))
        spaced(d, "CORÁN 18:25", W / 2, 670, 32, al * 0.85 * seg(t, th + 1.4, th + 1.8), bold=False, col=(190, 225, 222))
    if tperro <= t < tfin:
        al = 255 * seg(t, tperro, tperro + 0.4) * (1 - seg(t, tfin - 0.35, tfin))
        for i, ln in enumerate(["«Y SU PERRO, CON LAS PATAS", "ESTIRADAS EN LA ENTRADA»"]):
            spaced(d, ln, W / 2, 360 + 66 * i, 38, al * seg(t, tperro + 0.5 * i, tperro + 0.5 * i + 0.4), track=0.22)
        spaced(d, "CORÁN 18:18 · SURA AL-KAHF", W / 2, 500, 30, al * 0.85 * seg(t, tperro + 1.0, tperro + 1.4), bold=False, col=(190, 225, 222))
    Z.final(d, t, tfin, "TE REFUGIAS EN ALLAH…", "Y ALLAH TE GUARDA.", task, "¿CUÁNTOS AÑOS", "HABRÍAS DICHO TÚ?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
