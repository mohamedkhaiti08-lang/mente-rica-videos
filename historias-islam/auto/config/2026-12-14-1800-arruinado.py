# Estilo Noche · INSULTA vs RESPETA · "Llegó al Juicio con montañas de buenas obras… y se quedó sin nada" (Sahih Muslim 2581)
# Explorar: DÍA DEL JUICIO con escena dramática y giro de esperanza (tarjeta 1.384 TikTok, yegua 1.538, último del Paraíso 1.364 IG).
# Variante visual: dos MONTAÑAS DE LUZ (las buenas obras) que crecen con los años junto a cada uno; en medio, tres personas.
# Los dos rezan y sus montañas crecen. Uno insulta, se burla y empuja a la gente; el otro saluda y respeta. EL JUICIO: el sol cerca,
# las montañas iguales. «¿QUIÉN SE QUEDA CON MÁS?» → llegan los que insultó y cada uno se lleva un TROZO de su montaña hasta que
# no queda nada; luego le caen piedras oscuras encima. Fuente y esperanza: «HOY TODAVÍA PUEDES PEDIR PERDÓN».
# Objetos nuevos (en piezas.py): trozo_luz (esquirla de luz que vuela en arco) y montana_rota (montaña que pierde trozos).
# Uso: python3 2026-12-14-1800-arruinado.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["Llegó al Juicio con montañas de buenas obras… y se quedó sin nada.",
         "Los dos rezan. Los dos ayunan. Sus montañas crecen.",
         "Pero uno insulta… se burla… y empuja.",
         "El otro reza… y respeta.",
         "El Día del Juicio. Sus montañas, iguales.",
         "¿Quién de los dos se queda con más?",
         "Llegan los que insultó… y cada uno se lleva un trozo.",
         "El Profeta, la paz sea con él, dijo: el arruinado llega con oración y ayuno… pero insultó a este y pegó a aquel. Y se reparten sus obras.",
         "Hoy todavía puedes pedir perdón.",
         "¿A quién le debes un perdón? Mándaselo."]
PAUSAS = [0.3, 0.3, 0.3, 0.4, 0.3, 2.0, 0.4, 0.4, 0.35, 0.9]
def SFX(s): return [dict(t=s[4] + 0.1, f=330, dur=1.6, v=0.06), dict(t=s[6] + 0.6, f=520, dur=0.8, v=0.04),
                    dict(t=s[6] + 1.3, f=490, dur=0.8, v=0.04), dict(t=s[6] + 2.0, f=440, dur=0.8, v=0.04),
                    dict(t=s[8] + 0.1, f=660, dur=2.0, v=0.07), dict(t=s[8] + 0.25, f=990, dur=2.0, v=0.05)]
GUION = os.path.join(HERE, "2026-12-14-1800-arruinado.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.12)
s0, s1, s2, s3, tj, tq, tlle, thad, tfin, task = starts
print("DUR", DUR, starts)

XL, XR = 320, 760              # personajes
ML, MR = 140, 940              # montañas
GENTE = [450, 545, 640]        # tres personas en medio
KG = 0.62
SOMB = (40, 44, 56)

def montana_k(t):
    return 0.55 + 0.2 * seg(t, s1 + 0.6, s1 + 2.4) + 0.25 * seg(t, s2, tj + 0.6)

def frame(t):
    bright = 0.05 + 0.03 * seg(t, s1, s1 + 2) + 0.55 * seg(t, thad + 1.0, thad + 3.5) + 0.25 * seg(t, tfin, tfin + 1.5)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    Z.luna(d, g, 900, 650, alpha=200 * (1 - seg(t, tj - 0.3, tj + 0.5)))
    # sol del Juicio (cerca)
    sk = seg(t, tj, tj + 1.0) * (1 - seg(t, thad + 1.0, thad + 2.5))
    Z.sol_juicio(d, g, 540, 760, 50, sk, t)
    if sk > 0: Z.ondas_calor(d, 60, 1020, sk * 0.7, t, top=GY - 380)
    mk = montana_k(t)
    # ---------- montañas ----------
    quit = seg(t, tlle + 0.5, tlle + 3.4)
    Z.montana_rota(d, g, ML, GY, mk, quit, t, w=240, h=360)
    Z.montana_luz(d, g, MR, GY, mk, t, w=240, h=360)
    if t > thad + 1.0:
        g.ellipse([MR - 200, GY - 420, MR + 200, GY + 40], fill=(90, 235, 228, int(90 * seg(t, thad + 1.0, thad + 3.0))))
        Z.destellos(d, g, MR, GY - 360, GY - 30, t, seg(t, thad + 1.0, thad + 2.0), seed=9, col=(170, 250, 240))
    # ---------- bajo el suelo ----------
    Z.roots(d, 0.25 * seg(t, s1 + 0.6, s1 + 2.2) + 0.35 * seg(t, s3, s3 + 1.4) + 0.4 * seg(t, thad + 1.0, thad + 3.0), x0=XR)
    Z.roots(d, 0.25 * seg(t, s1 + 0.6, s1 + 2.2) * (1 - seg(t, tlle + 0.5, tlle + 3.0)), x0=XL)
    hk = 0.3 * seg(t, s2 + 0.5, s2 + 2.0) + 0.7 * seg(t, thad, thad + 2.5)
    Z.humo_dentro(du, XL, hk, t)
    Z.grietas(d, XL, seg(t, thad + 0.5, thad + 2.8), seed=6)
    # ---------- GENTE en medio ----------
    insult = [s2 + 0.1, s2 + 0.9, s2 + 1.7]          # a quién insulta/burla/empuja y cuándo
    for i, gx in enumerate(GENTE):
        p = P["stand"]; rot = 0.0; x = gx
        hit = seg(t, insult[i] + 0.2, insult[i] + 0.6)
        respeto = seg(t, s3 + 0.4, s3 + 1.0)
        if i == 2:                                     # al tercero le empuja: se tambalea y vuelve
            rot = 0.35 * hit * (1 - seg(t, s3, s3 + 0.8)); x = gx + 30 * hit * (1 - seg(t, s3, s3 + 0.8))
        p = Z.lerp_pose(p, Z.MAYOR, hit * (1 - respeto))
        if respeto > 0 and t < tj: p = Z.lerp_pose(p, Z.SALUDA, respeto * (1 - seg(t, tj - 0.4, tj)))
        if t >= tlle - 0.2:                            # señalan al que les insultó
            p = Z.lerp_pose(P["stand"], Z.espejo(Z.SENALA), seg(t, tlle - 0.2, tlle + 0.3) * (1 - seg(t, thad + 1.0, thad + 1.8)))
        Z.mini_figure(d, x, p, k=KG, rot=rot, alpha=230)
    # insultos
    bubbles = [("¡INÚTIL!", insult[0]), ("¡JA, JA, JA!", insult[1]), ("¡QUITA!", insult[2])]
    for txt, t0 in bubbles:
        al = 255 * seg(t, t0, t0 + 0.2) * (1 - seg(t, t0 + 0.75, t0 + 0.95))
        Z.bocadillo(d, 520, GY - 430, txt, alpha=al, size=28, cola=-1, borde=(200, 120, 120))
    # saludo del que respeta
    al = 255 * seg(t, s3 + 0.1, s3 + 0.3) * (1 - seg(t, s3 + 1.6, s3 + 1.9))
    Z.bocadillo(d, 600, GY - 430, "AS-SALAMU ALAIKUM", alpha=al, size=24, cola=1)
    # trozos de la montaña que se lleva cada uno
    for i, gx in enumerate(GENTE):
        t0 = tlle + 0.6 + 0.8 * i
        if t >= t0:
            Z.trozo_luz(d, g, t, t0, ML + 20 * (i - 1), GY - 150, gx, GY - 260 * KG - 50, dur=1.0, r=22, seed=i,
                        alpha=255 * (1 - seg(t, thad + 1.2, thad + 2.2)))
    # piedras que caen sobre el arruinado
    for i in range(4):
        t0 = thad + 0.6 + 0.45 * i
        if t > t0:
            u = seg(t, t0, t0 + 0.5)
            px = XL - 60 + 40 * i; py = lerp(620, GY - 120 + (14 if i % 2 else 0) - 26 * (i // 2), u)
            Z.piedra(d, px, py, r=26, rot=i, alpha=240)
    # ---------- IZQUIERDA: reza, insulta, se queda sin nada ----------
    rezo = (s1 + 0.2, s1 + 2.4)
    k_suj = math.sin(math.pi * seg(t, *rezo)) if rezo[0] < t < rezo[1] else 0
    if k_suj > 0:
        pl = Z.a_sujud(min(1, k_suj * 1.6), izquierda=True)
    elif s2 < t < s3 + 0.2:
        pl = Z.lerp_pose(P["stand"], Z.GRITA if (t - s2) % 0.8 < 0.55 else Z.HABLA, 0.9)
        if insult[2] + 0.1 < t < insult[2] + 0.6: pl = Z.LANZADO
    elif t >= thad + 0.6:
        pl = Z.lerp_pose(Z.CARGA, P["sad"], seg(t, thad + 2.6, thad + 3.6))
    elif t >= tlle:
        pl = Z.lerp_pose(P["stand"], Z.MIEDO, seg(t, tlle + 1.0, tlle + 1.6))
    else:
        pl = P["stand"]
    figure(d, XL, pl, alpha=int(255 - 60 * seg(t, thad + 2.6, thad + 3.6)))
    # ---------- DERECHA: reza y respeta ----------
    if k_suj > 0:
        pr = Z.a_sujud(min(1, k_suj * 1.6), izquierda=True)
    elif s3 < t < tj:
        pr = Z.lerp_pose(P["stand"], Z.espejo(Z.SALUDA), seg(t, s3, s3 + 0.4) * (1 - seg(t, tj - 0.6, tj - 0.2)))
    elif t > thad + 1.5:
        pr = Z.lerp_pose(P["stand"], P["joy"], seg(t, thad + 1.5, thad + 2.1) * (1 - seg(t, tfin + 0.3, tfin + 1.0)))
    else:
        pr = P["stand"]
    figure(d, XR, pr)
    Z.anillos(d, XR, GY - 160, t, thad + 1.5, 2.4)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "INSULTA", "RESPETA", s2, tj, 46, lx=280, rx=780, days=("DÍA 1", "AÑO 30", "EL JUICIO"))
    Z.subs(d, t, [(-0.4, s1 - 0.1, "MONTAÑAS DE BUENAS OBRAS… Y SIN NADA"),
                  (s1, s2 - 0.1, "LOS DOS REZAN. LOS DOS AYUNAN"), (s2, s3 - 0.1, "PERO UNO INSULTA… Y EMPUJA"),
                  (s3, tj - 0.1, "EL OTRO REZA… Y RESPETA"), (tj, tq - 0.1, "SUS MONTAÑAS, IGUALES"),
                  (tlle, thad - 0.1, "CADA UNO SE LLEVA UN TROZO")])
    Z.pregunta(d, t, tq, tlle - 0.1, "¿QUIÉN SE QUEDA CON MÁS?")
    Z.fuente(d, t, thad, tfin, ["«EL ARRUINADO LLEGA", "CON ORACIÓN Y AYUNO…", "PERO INSULTÓ A ESTE", "Y PEGÓ A AQUEL»"], "SAHIH MUSLIM 2581")
    Z.final(d, t, tfin, "HOY TODAVÍA", "PUEDES PEDIR PERDÓN.", task, "¿A QUIÉN LE DEBES", "UN «PERDÓN»?")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
