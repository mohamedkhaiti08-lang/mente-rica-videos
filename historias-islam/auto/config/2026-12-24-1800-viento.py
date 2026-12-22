# Estilo Noche · LO INSULTA vs PIDE SU BIEN · "¿Sabes por qué un musulmán… nunca insulta al viento?" (Sunan Abi Dawud 5097)
# APUESTA SEGURA: variante del mejor vídeo de los últimos 14 días (lluvia, 20 dic: 3.035 TikTok / 2.912 IG, ~3,5 veces la media)
# con la «amenaza de noche» de la regla de "Qué funciona": noche de viento fuerte + sunnah que casi nadie conoce + gancho «¿Sabes por qué…?».
# Noche de viento (sopla de derecha a izquierda): un árbol se dobla, vuelan hojas. Uno grita «¡MALDITO VIENTO!» y el viento le devuelve
# sus propias letras; debajo de él se acumula humo. El otro dice la dua: sus palabras suben en luz y le rodea una cúpula (refugio).
# Día 10 más fuerte. «¿DE DÓNDE VIENE EL VIENTO?» → hadiz: las ráfagas se vuelven turquesa, bajan de la estrella.
# Día 30: el mismo viento trae una nube de luz que llueve sobre el que pidió su bien; brotan plantas y raíces de luz.
# Objetos nuevos (en piezas.py): arbol_viento, hojas_viento, letras_vuelan.
# Uso: python3 2026-12-24-1800-viento.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán… nunca insulta al viento?",
         "Noche de viento. Uno grita: ¡maldito viento!",
         "El otro dice: oh Alá, te pido su bien… y me refugio en Ti de su mal.",
         "Día diez. Sopla más fuerte.",
         "¿De dónde viene el viento?",
         "El Profeta, la paz sea con él, dijo: el viento viene de la misericordia de Alá.",
         "Trae bendición… o castigo. Por eso, no lo insultes.",
         "Día treinta. El mismo viento… le trae la lluvia.",
         "Pide su bien.",
         "¿Y tú? Cuando sople el viento… ¿qué dirás?"]
PAUSAS = [0.35, 0.3, 0.45, 0.3, 1.3, 0.3, 0.45, 0.45, 0.35, 1.4]
def SFX(s): return [dict(t=s[5] + 0.6, f=660, dur=2.0, v=0.07), dict(t=s[5] + 0.75, f=990, dur=2.0, v=0.05),
                    dict(t=s[7] + 1.6, f=1320, dur=1.2, v=0.05), dict(t=s[8] + 0.05, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-24-1800-viento.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.06)
s0, s1, s2, t10, tq, th, th2, t30, tfin, task = starts
print("DUR", DUR, starts)

XL, XR, XT = 255, 785, 520
AMENAZA = dict(Z.GRITA); AMENAZA.update(re=(40, -250), rh=(58, -318))        # puño en alto hacia el viento
TEAL_V = (130, 240, 232)
BOC1 = (s1 + 1.1, s1 + 2.5)                  # «¡MALDITO VIENTO!»
BOC2 = (t10 + 0.2, t10 + 1.4)                # «¡QUÉ ASCO DE VIENTO!»

def frame(t):
    luz = seg(t, th + 0.3, th + 1.8)                       # el viento se vuelve luz (misericordia)
    llu = seg(t, t30 + 0.6, t30 + 2.2)
    bright = 0.04 + 0.16 * luz + 0.25 * llu
    base, fg, d, glow, g = Z.base_frame(t, bright)
    fuerza = 0.65 + 0.35 * seg(t, t10, t10 + 0.8) - 0.25 * seg(t, t30 + 1.5, t30 + 3)
    vcol = tuple(int(lerp(a, b, luz)) for a, b in zip((190, 205, 220), (150, 245, 238)))
    Z.luna(d, g, 165, 650, r=30, alpha=200)
    # ---------- el árbol que se dobla y las ráfagas ----------
    Z.arbol_viento(d, g, XT, 230, t, k_v=-fuerza * (1 - 0.6 * llu), copa=0.8, alpha=235, luz=0.6 * llu)
    Z.viento(d, t, fuerza, y0=710, y1=GY - 30, n=18, seed=5, dir_=-1, col=vcol, alpha=int(190 + 50 * luz))
    Z.hojas_viento(d, t, fuerza * (1 - 0.7 * llu), y0=760, y1=GY - 60, n=14, dir_=-1, col=tuple(int(lerp(a, b, luz)) for a, b in zip(CREAM, (170, 245, 225))))
    # haz que baja de la estrella cuando se dice de dónde viene
    if luz > 0:
        hz = luz * (1 - seg(t, t30, t30 + 1.5))
        g.polygon([(W / 2 - 40, 230), (W / 2 + 40, 230), (W / 2 + 330, 760), (W / 2 - 330, 760)], fill=(110, 235, 228, int(55 * hz)))
    # ---------- día 30: la nube de luz que trae el viento ----------
    if t > t30 - 0.2:
        u = seg(t, t30 - 0.2, t30 + 1.6)
        Z.nube_luz(d, g, lerp(1240, XR, u), 795, 240 * u, t, lluvia=llu, ancho=0.95)
    for i, (px, h, ph) in enumerate(((XR - 120, 70, 0.0), (XR + 110, 60, 0.4), (XR - 190, 46, 0.8), (XR + 170, 40, 1.1))):
        Z.planta(d, g, px, h, vida=seg(t, t30 + 1.6 + ph, t30 + 2.6 + ph), t=t, luz=llu)
    # ---------- bajo el suelo ----------
    Z.roots(d, 0.2 * seg(t, s2 + 1, t10) + 0.25 * seg(t, t10, tq) + 0.55 * seg(t, t30 + 1, t30 + 3.5), x0=XR,
            col=tuple(int(lerp(a, b, max(luz, llu))) for a, b in zip(CREAM, (150, 245, 238))))
    Z.humo_dentro(d, XL, 0.35 * seg(t, BOC1[1], BOC1[1] + 1.5) + 0.4 * seg(t, BOC2[1], BOC2[1] + 1.5) - 0.3 * seg(t, t30 + 1.5, t30 + 3), t)
    # ---------- IZQUIERDA: lo insulta ----------
    grita = max(seg(t, s1 + 0.6, s1 + 1.1) * (1 - seg(t, s2 + 0.6, s2 + 1.2)), seg(t, t10, t10 + 0.3) * (1 - seg(t, BOC2[1] + 0.8, BOC2[1] + 1.4)))
    pl = Z.lerp_pose(P["stand"], AMENAZA, grita)
    if t > BOC2[1] + 1.0 and t < t30 + 1.0: pl = Z.lerp_pose(pl, Z.TAPA_CABEZA, 0.35 * seg(t, BOC2[1] + 1.0, BOC2[1] + 1.8))
    if t >= t30 + 1.0: pl = Z.lerp_pose(Z.lerp_pose(P["stand"], Z.TAPA_CABEZA, 0.35), Z.MIRA_ARRIBA, seg(t, t30 + 1.0, t30 + 1.8))
    temb = (2.5 + 3 * seg(t, t10, t10 + 1)) * math.sin(t * 31) * (1 - seg(t, t30 + 1, t30 + 2))
    gris = 0.35 * seg(t, BOC1[1], BOC1[1] + 1) + 0.15 * seg(t, BOC2[1], BOC2[1] + 1)
    figure(d, XL + temb, pl, col=tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, (120, 118, 130))))
    for (a, b), txt in ((BOC1, "¡MALDITO VIENTO!"), (BOC2, "¡QUÉ ASCO DE VIENTO!")):
        al = 255 * seg(t, a, a + 0.25) * (1 - seg(t, b - 0.15, b))
        bx = 360 if len(txt) < 17 else 385
        if al > 0: Z.bocadillo(d, bx, 760, txt, alpha=al, size=30 if len(txt) < 17 else 25, col=(235, 150, 140), cola=-1)
        Z.letras_vuelan(d, txt, bx, 760, seg(t, b - 0.15, b + 1.6), t, size=30 if len(txt) < 17 else 25, col=(150, 144, 160), hacia=(-1, 1.1), seed=len(txt))
    # ---------- DERECHA: pide su bien ----------
    du = seg(t, s2 + 0.2, s2 + 0.8)
    pr = Z.lerp_pose(P["stand"], Z.espejo(Z.DUA), du)
    if t >= t30 + 1.0: pr = Z.lerp_pose(pr, Z.MANOS_CIELO, seg(t, t30 + 1.0, t30 + 1.8))
    figure(d, XR, pr, col=tuple(int(lerp(a, b, 0.45 * max(luz, llu))) for a, b in zip(CREAM, (205, 255, 250))))
    Z.palabras_suben(d, g, "«TE PIDO SU BIEN»", 690, GY - 400, seg(t, s2 + 0.9, s2 + 3.0) * (1 - seg(t, s2 + 3.3, s2 + 3.9)), t, size=26)
    Z.cupula(d, g, XR, seg(t, s2 + 2.8, s2 + 3.8) * (1 - 0.6 * seg(t, t30 + 1.6, t30 + 2.6)), t, r=200, ry=1.85)
    if max(luz, llu) > 0: g.ellipse([XR - 140, GY - 400, XR + 140, GY + 20], fill=(80, 230, 225, int(60 * max(luz, llu))))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, min(255, la), "LO INSULTA", "PIDE SU BIEN", t10, t30, 46, lx=280, rx=730)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ UN MUSULMÁN", W / 2, 505, 40, al, track=0.22); spaced(d, "NUNCA INSULTA AL VIENTO?", W / 2, 570, 40, al, track=0.22)
    Z.subs(d, t, [(s1, s2 - 0.1, "NOCHE DE VIENTO. UNO GRITA"), (s2, t10 - 0.1, "EL OTRO PIDE A ALLAH SU BIEN"),
                  (t10, tq - 0.1, "SOPLA MÁS FUERTE"), (t30, tfin - 0.1, "EL MISMO VIENTO LE TRAE LA LLUVIA")])
    Z.pregunta(d, t, tq, th - 0.05, "¿DE DÓNDE VIENE EL VIENTO?")
    Z.fuente(d, t, th + 0.2, t30, ["«EL VIENTO VIENE DE", "LA MISERICORDIA DE ALLAH…", "NO LO INSULTÉIS: PEDID", "A ALLAH SU BIEN»"], "SUNAN ABI DAWUD 5097", ref_t=2.4)
    Z.final(d, t, tfin, "NO LO INSULTES.", "PIDE SU BIEN.", task, "¿Y TÚ? CUANDO SOPLE EL VIENTO…", "¿QUÉ DIRÁS?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
