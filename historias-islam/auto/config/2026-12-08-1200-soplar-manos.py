# Estilo Noche · SE DUERME SIN MÁS vs SOPLA Y SE CUBRE · "¿Sabes qué hace un musulmán con las manos antes de dormir?" (Sahih al-Bujari 5017)
# Apuesta segura: hábito de la sunnah AL DORMIR + «lo invisible» (récord Noche: casa Al-Baqara 1.603, puerta 1.597).
# Dos camas; la noche se llena de sombras. Uno se duerme con el móvil: las sombras se le acercan y día tras día se le sientan
# encima (humo y grietas bajo el suelo). El otro se sienta, JUNTA LAS MANOS, SOPLA (aliento de luz), suben los nombres de las
# tres suras (AL-IJLÁS · AL-FALAQ · AN-NÁS) y se PASA LAS MANOS POR EL CUERPO tres veces: cada pasada deja una CAPA DE LUZ (1 → 2 → 3).
# Las sombras que llegan se deshacen en chispas contra la capa de fuera; raíces. «¿QUIÉN DUERME CUBIERTO?» → día 30 amanece.
# Objetos nuevos: manos que soplan, estela de las manos, capas de luz que respiran, nombres de sura de luz.
# Uso: python3 2026-12-08-1200-soplar-manos.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué hace un musulmán con las manos antes de dormir?",
         "Cae la noche… y salen las sombras.",
         "Uno se duerme con el móvil.",
         "El otro sopla en sus manos… y recita tres suras.",
         "Y se las pasa por el cuerpo.",
         "Una.", "Dos.", "Tres veces.",
         "Día diez.",
         "¿Quién de los dos duerme cubierto?",
         "Día treinta.",
         "El Profeta, la paz sea con él, lo hacía cada noche: Al Ijlás, Al Fálak y An Nás.",
         "Tres suras. Tres veces. Cada noche.",
         "¿Tú lo haces? Escribe: desde esta noche."]
PAUSAS = [0.3, 0.4, 0.4, 0.35, 0.25, 0.3, 0.3, 0.7, 1.2, 1.5, 1.4, 0.45, 0.45, 1.0]
def SFX(s): return [dict(t=s[5] + 0.05, f=1320, dur=0.7, v=0.04), dict(t=s[6] + 0.05, f=1480, dur=0.7, v=0.04),
                    dict(t=s[7] + 0.05, f=1760, dur=0.9, v=0.05),
                    dict(t=s[10] + 0.1, f=660, dur=2.0, v=0.08), dict(t=s[10] + 0.25, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-08-1200-soplar-manos.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, s2, s3, s4, w1, w2, w3, t10, tq, t30, thad, tfin, task = starts
e3 = ends[3]
print("DUR", DUR, starts)

LB0, LB1 = 60, 360            # cama izquierda (almohada a la izquierda)
RB0, RB1 = 690, 990           # cama derecha (almohada a la derecha)
FL0, FR0 = 410, 640           # de pie al principio
LXC, RXC = 230, 800
SOMBRA = (92, 82, 116)
SOMBRA_D = (52, 44, 70)
TEAL = (130, 240, 232)
HIP_R = 920                   # cadera del que se sienta en la cama derecha (piernas hacia la izquierda)

def capas_n(t):
    """Número de capas de luz del de la derecha (0..3)."""
    n = sum(seg(t, w + 0.0, w + 0.45) for w in (w1, w2, w3))
    return n

def frame(t):
    dawn = seg(t, t30 + 0.2, t30 + 3.0)
    bright = 0.08 + 0.07 * seg(t, w3, w3 + 1.2) + 0.85 * dawn
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer(); over, do = Z.new_layer()
    Z.luna(d, g, 930 - 30 * dawn, 720 + 120 * dawn, alpha=255 * (1 - dawn))
    yl = Z.cama(d, LB0, LB1, almohada="l"); yr = Z.cama(d, RB0, RB1, almohada="r")
    # ---------- bajo el suelo ----------
    hk = 0.35 * seg(t, s2 + 1.0, s2 + 2.4) + 0.3 * seg(t, t10 + 0.6, t10 + 2.0) + 0.35 * seg(t, t30, t30 + 2.0)
    Z.humo_dentro(du, LXC, hk, t)
    Z.grietas(d, LXC + 20, 0.4 * seg(t, t10 + 0.6, t10 + 2.0) + 0.6 * seg(t, t30, t30 + 2.0), seed=6)
    Z.roots(d, 0.3 * seg(t, w3 + 0.2, w3 + 1.6) + 0.3 * seg(t, t10 + 1.2, t10 + 2.4) + 0.4 * seg(t, t30 + 0.4, t30 + 2.6), x0=RXC + 40)
    fin_a = 1 - seg(t, tfin - 0.5, tfin)
    scol = tuple(int(lerp(a_, b_, dawn)) for a_, b_ in zip(SOMBRA, SOMBRA_D))
    # ---------- sombras de la izquierda: salen, se acercan y se le sientan encima ----------
    for i, (sx, t0, xb) in enumerate(((470, s1 + 0.4, 250), (520, t10 + 0.1, 140), (430, t30 + 0.0, 320))):
        rise = seg(t, t0, t0 + 1.0)
        if i == 0: rise = max(rise, 0.4 * seg(t, 0.8, 2.0))       # asoma ya durante el gancho
        u = seg(t, max(t0 + 1.2, s2 + 0.8 if i == 0 else 0), max(t0 + 2.2, s2 + 1.8 if i == 0 else 0))
        Z.sombra_trepa(do, sx, xb, yl - 30, u, rise, 235 * fin_a, t, k=0.44, seed=i, col=scol)
    # ---------- sombras de la derecha: llegan a la capa de fuera y se deshacen ----------
    for i, (sx, t0, xb) in enumerate(((600, s1 + 0.9, 690), (1010, t10 + 0.2, 1000), (470, t30 - 0.2, 590))):
        rise = seg(t, t0, t0 + 1.0)
        if i == 0: rise = max(rise, 0.4 * seg(t, 1.2, 2.4))
        tmuere = max(t0 + 2.0, w3 + 0.6) if i == 0 else (t0 + 1.7 if i == 2 else t0 + 2.0)
        if t < tmuere:
            u = seg(t, t0 + 1.0, tmuere) * (0.55 if capas_n(t) < 2.5 and i == 0 else 1.0)
            Z.sombra_sale(do, lerp(sx, xb, u), 0.44, rise, 235, t, seed=4 + i, col=SOMBRA)
        else:
            v = seg(t, tmuere, tmuere + 0.6)
            Z.sombra(do, xb, 0.44 * (1 - 0.6 * v), 235 * (1 - v), t + i, col=SOMBRA)
            Z.chispas(d, xb, GY - 120, t, tmuere, n=20, seed=11 + i)
    # ---------- IZQUIERDA: se duerme con el móvil ----------
    walk_l = seg(t, s2 - 0.1, s2 + 0.5); lie_l = seg(t, s2 + 0.5, s2 + 1.2)
    sit_l = seg(t, t30 + 1.0, t30 + 1.8)
    if lie_l <= 0:
        xl = lerp(FL0, LB1 - 10, walk_l)
        pl = Z.walk_pose(t * 7, amp=walk_l * (1 - walk_l) * 4) if 0 < walk_l < 1 else Z.PHONE
        figure(d, xl, pl)
        if walk_l <= 0: Z.movil(d, g, xl + 34, GY - 272)
    elif sit_l < 1:
        Z.tumbar(d, LB1 - 10, lie_l, yl, lado=-1, alpha=255 * (1 - sit_l))
        if lie_l > 0.8:
            Z.manta(d, 170, LB1 - 6, yl, alpha=255 * (1 - sit_l))
            ph = 0.6 + 0.4 * (1 - seg(t, t10 - 0.6, t10 - 0.2) * (1 - seg(t, t10 + 0.2, t10 + 0.6)))
            Z.movil(d, g, 150, yl - 70, alpha=255 * (1 - sit_l) * ph)
    if sit_l > 0:
        Z.mini_figure(d, 110, Z.SENTADO_CANSADO, k=0.92, y0=yl - 4, alpha=255 * sit_l)
        Z.manta(d, 170, LB1 - 6, yl + 2, alpha=255 * sit_l)
    # ---------- DERECHA: se sienta, junta las manos, sopla, recita y se las pasa por el cuerpo ----------
    walk_r = seg(t, s3 - 0.3, s3 + 0.3); sit_r = seg(t, s3 + 0.3, s3 + 0.8)
    lie_r = seg(t, w3 + 0.9, w3 + 1.5) * (1 - seg(t, t30 + 1.0, t30 + 1.6))
    up_r = seg(t, t30 + 1.0, t30 + 1.6)
    hy0 = yr - 4
    n_cap = capas_n(t)
    if sit_r <= 0:
        figure(d, lerp(FR0, HIP_R - 40, walk_r), Z.walk_pose(t * 7, amp=walk_r * (1 - walk_r) * 4) if 0 < walk_r < 1 else P["stand"])
    elif lie_r <= 0.02 and up_r <= 0:
        # junta (s3..s4), pasa (w1, w2, w3)
        pasa = None; wact = w1
        for w in (w1, w2, w3):
            if w - 0.15 <= t < w + 0.75: pasa = seg(t, w - 0.15, w + 0.65); wact = w
        if pasa is None or t < s4 - 0.1:
            pose = Z.sentado_manos("junta")
            if t >= s4 - 0.1 and t < w1 - 0.15: pose = Z.lerp_pose(Z.sentado_manos("junta"), Z.sentado_manos("pasa", 0.0), seg(t, s4 - 0.1, w1 - 0.15))
        else:
            pose = Z.sentado_manos("pasa", pasa)
            pts = [(HIP_R - Z.sentado_manos("pasa", q / 20 * pasa)["rh"][0], hy0 + Z.sentado_manos("pasa", q / 20 * pasa)["rh"][1]) for q in range(21)]
            Z.estela_manos(d, g, pts, 0.9 * (1 - seg(t, wact + 0.5, wact + 0.75)))
        pose_s = Z.lerp_pose(Z.espejo(Z.SENTADO_DUA), Z.espejo(pose), sit_r) if sit_r < 1 else Z.espejo(pose)
        Z.mini_figure(d, HIP_R, pose_s, k=1.0, y0=hy0)
        # soplo y nombres de las suras
        sop = seg(t, s3 + 1.0, s3 + 1.5) * (1 - seg(t, s4 - 0.3, s4))
        if sop > 0:
            Z.soplo_manos(d, g, HIP_R + 4, hy0 - 178, HIP_R - 38, hy0 - 168, sop, t)
        for i, nm in enumerate(("AL-IJLÁS", "AL-FALAQ", "AN-NÁS")):
            ta = lerp(s3 + 1.8, e3 - 0.3, i / 2)
            k = seg(t, ta, ta + 0.4) * (1 - seg(t, w1 - 0.2, w1 + 0.4))
            Z.sura_luz(d, g, nm, 720, 780 - 56 * (2 - i) + 40, k, t, size=30)
    elif up_r <= 0:
        Z.tumbar(d, RB0 + 15, lie_r, yr, lado=1)
        if lie_r > 0.8: Z.manta(d, RB0 + 20, RB1 - 120, yr, alpha=255 * seg(lie_r, 0.8, 1.0), col=(60, 110, 112))
    else:
        xr = lerp(RB0 - 30, 600, seg(t, t30 + 1.0, t30 + 1.8))
        figure(d, xr, Z.lerp_pose(P["stand"], P["joy"], seg(t, t30 + 1.8, t30 + 2.4) * (1 - seg(t, thad + 1.5, thad + 2.3))))
    # capas de luz: alrededor del que está sentado y luego de la cama
    if n_cap > 0:
        if lie_r < 0.5 and up_r <= 0:
            Z.capas_luz(d, g, HIP_R - 20, hy0 - 110, 92, 120, n_cap, t, sep=24)
        elif up_r <= 0:
            Z.capas_luz(d, g, 840, yr - 30, 175, 62, n_cap, t, brillo=0.3 * seg(t, t10, t10 + 1.0), sep=24)
        else:
            xr = lerp(RB0 - 30, 600, seg(t, t30 + 1.0, t30 + 1.8))
            Z.capas_luz(d, g, xr, GY - 160, 95, 175, n_cap * (1 - seg(t, thad + 1.0, thad + 2.5)), t, brillo=1.0, sep=24)
    # contador de pasadas
    for i, w in enumerate((w1, w2, w3)):
        k = seg(t, w, w + 0.25) * (1 - seg(t, w3 + 1.0, w3 + 1.4))
        if k > 0: spaced(d, str(i + 1), 640 + 70 * i, 720, int(48 + 14 * max(0, 1 - abs(t - w - 0.15) * 4)), 255 * k, col=(170, 245, 238))
    zz = seg(t, w3 + 1.6, w3 + 2.0) * (1 - seg(t, t30 + 0.8, t30 + 1.1))
    if zz > 0: Z.zzz(d, 930, yr - 110, t, alpha=220 * zz)
    if t > t30: g.ellipse([600 - 200, GY - 430, 600 + 200, GY + 30], fill=(80, 230, 225, int(70 * dawn)))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "SIN MÁS", "SE CUBRE", t10, t30, 46, lx=LXC + 10, rx=RXC - 40)
    Z.subs(d, t, [(-0.4, s1 - 0.15, "¿QUÉ HACE CON LAS MANOS?"), (s1, s2 - 0.1, "CAE LA NOCHE… Y SALEN LAS SOMBRAS"),
                  (s2, s3 - 0.1, "UNO SE DUERME CON EL MÓVIL"), (s3, s4 - 0.1, "EL OTRO SOPLA EN SUS MANOS"),
                  (s4, w3 + 1.2, "Y SE LAS PASA POR EL CUERPO"),
                  (t30, thad - 0.1, "UNO AMANECE AGOTADO. EL OTRO, CUBIERTO")])
    Z.pregunta(d, t, tq, t30, "¿QUIÉN DUERME CUBIERTO?")
    Z.fuente(d, t, thad, tfin, ["«CADA NOCHE SOPLABA", "EN SUS MANOS, RECITABA", "LAS 3 SURAS Y SE LAS", "PASABA POR EL CUERPO»"], "SAHIH AL-BUJARI 5017")
    Z.final(d, t, tfin, "TRES SURAS. TRES VECES.", "CADA NOCHE.", task, "¿TÚ LO HACES?", "ESCRIBE «DESDE ESTA NOCHE»")
    return Z.finish(base, fg, glow, bright, over=over, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
