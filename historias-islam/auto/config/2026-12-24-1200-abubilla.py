# Estilo Noche · EL REY vs LA ABUBILLA · "¿Sabes qué pájaro le dijo a un rey: «sé algo que tú no sabes»?" (Corán 27:20-22)
# EXPLORAR (animales del Corán, 2ª categoría de "Qué funciona"). Vídeo corto de la prueba 22-27 dic (25-28 s, giro antes del s. 15).
# Sulaimán (la paz sea con él), con corona, pasa revista a los pájaros: a cada uno le sale una marca de luz.
# La abubilla se ha ido: su sitio en la piedra queda vacío (silueta fantasma + «?»). «¿DÓNDE ESTÁ LA ABUBILLA?»
# Giro: vuelve volando, abre la cresta en abanico y dice: «sé algo que tú no sabes» → aparece en el horizonte el palacio de Saba.
# El rey se inclina y la escucha: le crecen raíces de luz y el cielo se vuelve turquesa. Lema: «UN REY ESCUCHÓ A UN PÁJARO.»
# Objetos nuevos (en piezas.py): abubilla (cresta en abanico, alas a rayas, vuelo), palacio_lejano.
# Uso: python3 2026-12-24-1200-abubilla.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced, star8

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué pájaro le dijo a un rey… sé algo que tú no sabes?",
         "El profeta Sulaimán, la paz sea con él, pasa revista a los pájaros.",
         "Y falta uno.",
         "¿Dónde está la abubilla?",
         "Vuelve enseguida… pequeñita… y le dice al rey:",
         "Sé algo que tú no sabes. Te traigo noticias seguras de Saba.",
         "Y el rey… la escucha.",
         "Un rey… escuchó a un pájaro.",
         "¿Y tú? ¿Escuchas al que ves pequeño?"]
PAUSAS = [0.35, 0.3, 0.35, 1.1, 0.3, 0.5, 0.45, 0.4, 1.4]
def SFX(s): return [dict(t=s[4] + 1.7, f=880, dur=1.6, v=0.06), dict(t=s[5] + 0.2, f=660, dur=2.0, v=0.06),
                    dict(t=s[6] + 0.5, f=1320, dur=1.2, v=0.05), dict(t=s[7] + 0.1, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-24-1200-abubilla.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.05)
s0, s1, s2, tq, tv, th, te, tfin, task = starts
print("DUR", DUR, starts)

XL, XR = 250, 800
ROCA = (XR, GY - 22)
POSADA = (XR + 10, GY - 112)
FUERA = (1180, 640)
KB = 2.3                                         # tamaño de la abubilla
AVES = [(352 + 72 * i, 0.9 + 0.05 * (i % 2)) for i in range(4)]
LAND = tv + 1.6

def pos_abubilla(t):
    """(x, y, aleteo, lado, visible)"""
    if t < s1 + 0.4: return POSADA[0], POSADA[1], 0.0, -1, 1.0
    if t < s1 + 2.0:
        u = seg(t, s1 + 0.4, s1 + 2.0); x, y, _ = Z.vuelo(u, POSADA[0], POSADA[1], FUERA[0], FUERA[1], alto=120)
        return x, y, 1.0, 1, 1.0
    if t < tv: return 0, 0, 0, 1, 0.0
    if t < LAND:
        u = seg(t, tv, LAND); x, y, _ = Z.vuelo(u, FUERA[0], FUERA[1] - 40, POSADA[0], POSADA[1], alto=90)
        return x, y, 1.0 - seg(t, LAND - 0.25, LAND), -1, 1.0
    return POSADA[0], POSADA[1], 0.0, -1, 1.0

def frame(t):
    luz = seg(t, te, te + 1.6)
    bright = 0.05 + 0.12 * seg(t, th, th + 2) + 0.3 * luz
    base, fg, d, glow, g = Z.base_frame(t, bright)
    # ---------- horizonte: el palacio de Saba ----------
    pk = seg(t, th + 0.4, th + 1.6) * (1 - seg(t, tfin - 0.3, tfin + 0.6))
    if pk > 0:                                     # visión del reino lejano en un círculo de luz sobre la abubilla
        cx, cy, R = 540, 820, 130 * (0.85 + 0.15 * pk)
        g.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(80, 200, 200, int(70 * pk)))
        d.ellipse([(cx - R) * S, (cy - R) * S, (cx + R) * S, (cy + R) * S], fill=(14, 30, 40, int(200 * pk)), outline=(150, 245, 238, int(235 * pk)), width=int(4 * S))
        Z.palacio_lejano(d, g, cx, cy + 70, k=0.5, alpha=240 * pk, brillo=seg(t, th + 1.2, th + 2.4), t=t)
        spaced(d, "SABA", cx, cy + 96, 24, 220 * pk, col=(190, 235, 230))
        for j, (bx_, by_, r_) in enumerate(((664, 900, 10), (694, 940, 7), (718, 972, 5))):
            d.ellipse([(bx_ - r_) * S, (by_ - r_) * S, (bx_ + r_) * S, (by_ + r_) * S], fill=(150, 245, 238, int(220 * pk * seg(t, th + 0.2 * j, th + 0.2 * j + 0.3))))
    # ---------- raíces de luz del rey cuando escucha ----------
    Z.roots(d, 0.15 * seg(t, s1, s2) + 0.85 * seg(t, te, te + 3), x0=XL,
            col=tuple(int(lerp(a, b, luz)) for a, b in zip(CREAM, (150, 245, 238))))
    # ---------- la fila de pájaros ----------
    for i, (bx, kk) in enumerate(AVES):
        bob = 3 * abs(math.sin(t * 2.2 + i))
        Z.ave_madre(d, g, bx, GY - 22 * kk - 4 - bob, t, k=kk, posada=1.0, lado=-1, alpha=235, luz=0.4 * luz)
        tk = s1 + 0.9 + 0.42 * i                      # marca de luz al pasar revista
        if t > tk:
            al = 255 * seg(t, tk, tk + 0.25) * (1 - 0.6 * seg(t, s2 + 0.5, s2 + 1.2))
            cx, cy = bx, GY - 108 - 6 * math.sin(min(1, (t - tk) * 3) * math.pi)
            d.line([((cx - 12) * S, cy * S), ((cx - 3) * S, (cy + 10) * S), ((cx + 14) * S, (cy - 12) * S)], fill=(150, 245, 238, int(al)), width=int(5 * S), joint="curve")
            g.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(120, 240, 232, int(0.5 * al)))
    # ---------- la piedra de la abubilla ----------
    Z.piedra(d, ROCA[0], ROCA[1], r=36, alpha=255, col=(84, 80, 92))
    x, y, al_, lado, vis = pos_abubilla(t)
    if vis:
        cr = max(seg(t, 0.25, 0.7) * (1 - seg(t, 1.6, 2.2)), seg(t, LAND + 0.05, LAND + 0.5)) * (0.85 + 0.15 * math.sin(t * 4))
        hab = 1.0 if th <= t < ends[5] else 0.0
        Z.abubilla(d, g, x, y, t, k=KB, aleteo=al_, lado=lado, cresta=cr, habla=hab, luz=0.5 * luz)
    else:                                          # sitio vacío: silueta fantasma que late
        gk = seg(t, s2, s2 + 0.5)
        if gk > 0:
            Z.abubilla(d, g, POSADA[0], POSADA[1], t, k=KB, lado=-1, alpha=gk * (70 + 40 * math.sin(t * 5)), col=(120, 116, 128))
            Z.interrogantes(d, POSADA[0], POSADA[1] - 70, t, seg(t, tq - 0.2, tq + 0.3) * (1 - seg(t, tv - 0.2, tv + 0.2)), seed=5, col=(190, 225, 222), n=4, r=90)
    # ondas de luz: lo que dice la abubilla llega al rey
    if th <= t < te + 2.5:
        Z.ondas(d, g, POSADA[0] - 70, POSADA[1] - 30, t, seg(t, th, th + 0.5) * (1 - seg(t, te + 1.8, te + 2.5)), rmax=420, arco=(160, 210), periodo=1.8)
    # ---------- el rey ----------
    if t < s1: pk_ = P["stand"]
    elif t < s2 + 0.3: pk_ = Z.lerp_pose(P["stand"], Z.SENALA, seg(t, s1 + 0.4, s1 + 0.9))
    elif t < tv + 0.4: pk_ = Z.lerp_pose(Z.SENALA, Z.BUSCA, seg(t, s2 + 0.3, s2 + 0.8))
    elif t < te: pk_ = Z.lerp_pose(Z.BUSCA, P["stand"], seg(t, tv + 0.4, tv + 1.0))
    else: pk_ = Z.lerp_pose(P["stand"], Z.INCLINADO, seg(t, te, te + 0.8))
    look = 14 * math.sin(t * 2.4) * seg(t, s2 + 0.3, s2 + 0.8) * (1 - seg(t, tv, tv + 0.4))
    pk_ = dict(pk_); pk_["head"] = (pk_["head"][0] + look, pk_["head"][1])
    figure(d, XL, pk_, col=tuple(int(lerp(a, b, 0.45 * luz)) for a, b in zip(CREAM, (205, 255, 250))))
    hx, hy = XL + pk_["head"][0], GY + pk_["head"][1]
    Z.corona(d, g, hx, hy - 30, k=0.72, brillo=0.6)
    if luz > 0: g.ellipse([XL - 140, GY - 400, XL + 140, GY + 20], fill=(80, 230, 225, int(70 * luz)))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th)) + 255 * seg(t, te, te + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, min(255, la), "EL REY", "LA ABUBILLA", s2, tv, 46, lx=270, rx=770, days=("DÍA 1", "NO ESTÁ", "VUELVE"))
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ PÁJARO LE DIJO", W / 2, 505, 40, al, track=0.22); spaced(d, "A UN REY: «SÉ ALGO", W / 2, 568, 40, al, track=0.22)
        spaced(d, "QUE TÚ NO SABES»?", W / 2, 631, 40, al, track=0.22)
    Z.subs(d, t, [(s1, s2 - 0.1, "PASA REVISTA A LOS PÁJAROS"), (s2, tq - 0.1, "FALTA UNO"),
                  (tv, th - 0.1, "VUELVE… Y LE DICE AL REY:"), (te, tfin - 0.1, "EL REY LA ESCUCHA")])
    Z.pregunta(d, t, tq, tv - 0.05, "¿DÓNDE ESTÁ LA ABUBILLA?")
    Z.fuente(d, t, th, te, ["«SÉ ALGO QUE", "TÚ NO SABES. TE TRAIGO", "NOTICIAS SEGURAS", "DE SABA»"], "CORÁN 27:20-22", ref_t=1.8)
    Z.final(d, t, tfin, "UN REY ESCUCHÓ", "A UN PÁJARO.", task, "¿Y TÚ? ¿ESCUCHAS", "AL QUE VES PEQUEÑO?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
