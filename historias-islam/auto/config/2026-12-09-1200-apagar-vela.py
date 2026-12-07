# Estilo Noche · LA DEJA vs LA APAGA · "¿Sabes por qué un musulmán apaga la vela antes de dormir?" (Sahih al-Bujari 3316)
# Apuesta segura: casa + noche + gesto de la sunnah con un OBJETO concreto (variante de «la puerta», 1.597, y «el vaso», 1.256 IG).
# Dos casas de noche, una vela en cada mesita. Uno se duerme con la vela encendida; el otro dice «Bismillah» y la apaga
# de un soplo (hilo de humo) y un sello de luz queda sobre su casa. Día 10: no pasa nada… «¿QUÉ PUEDE PASAR POR UNA VELA?».
# Día 30: un RATÓN sale de un agujero, sube a la mesita, tira de la MECHA, la vela cae, prende la CORTINA y el humo llena la casa;
# se despierta asustado. El otro duerme en paz: raíces y cielo turquesa. Lema «APAGA. Y NOMBRA A ALLAH.».
# Objetos nuevos: vela de mesita con mecha que se tumba, ratón, cortina de tela que prende.
# Uso: python3 2026-12-09-1200-apagar-vela.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced, star8

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán apaga la vela antes de dormir?",
         "Dos casas. La misma noche.",
         "Uno se duerme con la vela encendida.",
         "El otro dice: Bismillah… y la apaga.",
         "Día diez. No pasa nada.",
         "¿Qué puede pasar por una vela?",
         "Día treinta. Esa noche, un ratón tira de la mecha.",
         "El Profeta, la paz sea con él, dijo: apagad las lámparas al dormir, porque el ratón puede tirar de la mecha y quemar la casa.",
         "Apaga. Y nombra a Allah.",
         "¿Tú la apagas? Escribe: Bismillah."]
PAUSAS = [0.35, 0.35, 0.4, 0.9, 0.5, 1.6, 2.6, 0.45, 0.5, 1.0]
def SFX(s): return [dict(t=s[3] + 1.9, f=1320, dur=0.8, v=0.05), dict(t=s[3] + 2.3, f=1760, dur=0.9, v=0.04),
                    dict(t=s[7] - 0.6, f=660, dur=2.0, v=0.08), dict(t=s[7] - 0.45, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-09-1200-apagar-vela.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, s2, s3, t10, tq, t30, thad, tfin, task = starts
print("DUR", DUR, starts)

HL = (40, 470); HR = (610, 1040)          # casas
LB0, LB1 = 60, 320                        # cama izquierda (almohada a la izquierda)
RB0, RB1 = 760, 1020                      # cama derecha (almohada a la derecha)
MXL, MXR = 375, 705                       # mesitas
CXL, CXR = 440, 640                       # cortinas (junto a las ventanas)
SOMBRA = (92, 82, 116)
TEAL = (130, 240, 232)
HUMO = (64, 58, 72)

# --- tiempos del giro (día 30, izquierda) ---
RA0 = t30 + 0.2          # sale el ratón
RA1 = t30 + 1.0          # llega a la pata de la mesita
RA2 = t30 + 1.6          # arriba, junto a la vela
RA3 = t30 + 2.2          # muerde la mecha
RA4 = t30 + 3.0          # tira: la vela cae
FUEGO0 = t30 + 3.0       # prende la cortina
DESP = t30 + 3.9         # se despierta

def frame(t):
    calm = seg(t, t30 + 3.2, thad + 0.4)
    bright = 0.08 + 0.06 * seg(t, s3 + 1.6, s3 + 2.8) + 0.8 * calm
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer(); over, do = Z.new_layer()
    Z.luna(d, g, 960, 630, alpha=255 * (1 - calm))
    # ---------- bajo el suelo ----------
    hk = 0.2 * seg(t, s2 + 1.0, s2 + 2.4) + 0.25 * seg(t, t10 + 0.4, t10 + 2.0) + 0.55 * seg(t, FUEGO0, FUEGO0 + 2.0)
    Z.humo_dentro(du, 255, hk, t)
    Z.grietas(d, 255, seg(t, FUEGO0 + 0.4, FUEGO0 + 2.4), seed=4)
    rg = 0.3 * seg(t, s3 + 1.8, s3 + 3.0) + 0.3 * seg(t, t10 + 0.4, t10 + 2.0) + 0.4 * seg(t, t30 + 3.2, t30 + 5.0)
    Z.roots(d, rg, x0=825)
    # ---------- casas ----------
    Z.casa(d, *HL, wall_h=340, roof_h=120)
    Z.casa(d, *HR, wall_h=340, roof_h=120)
    fuego = seg(t, FUEGO0, FUEGO0 + 1.6) * (1 - 0.7 * seg(t, tfin - 1.0, tfin + 0.6))
    Z.ventana(d, g, CXL - 4, GY - 250, 0.25 + 0.75 * fuego, w=64, h=64, calida=(255, 170, 90))
    Z.ventana(d, g, CXR + 4, GY - 250, 0.12 + 0.5 * calm, w=64, h=64, calida=(140, 235, 228))
    Z.cortina_tela(d, g, CXL, GY - 318, 188, t, fuego=fuego, quemada=seg(t, FUEGO0 + 0.5, FUEGO0 + 3.0), w=50)
    Z.cortina_tela(d, g, CXR, GY - 318, 188, t, w=50)
    yl = Z.cama(d, LB0, LB1, almohada="l"); yr = Z.cama(d, RB0, RB1, almohada="r")
    myl = Z.mesita(d, MXL, half=44, h=100); myr = Z.mesita(d, MXR, half=44, h=100)
    # ---------- vela izquierda: sigue encendida; el día 30 el ratón la tumba ----------
    caida = seg(t, RA3 + 0.1, RA4)
    wl = Z.vela_mesa(d, g, MXL, myl, t, llama_k=1.0 - 0.2 * seg(t, RA4, RA4 + 0.4), caida=-caida)
    # ---------- ratón ----------
    if RA0 <= t < thad:
        if t < RA1:
            u = seg(t, RA0, RA1); Z.raton(d, lerp(455, MXL + 50, u), GY, k=1.35, t=t, lado=-1, andar=1)
            if t < RA0 + 0.3: Z.hoyo(d, 452, 1.0)
        elif t < RA2:
            u = seg(t, RA1, RA2); Z.raton(d, MXL + 50, lerp(GY, myl, u), k=1.35, t=t, lado=-1, andar=1)
        elif t < RA4 + 0.3:
            back = seg(t, RA3, RA4)
            mx_, my_ = Z.raton(d, MXL + 34 + 24 * back, myl - 3, k=1.35, t=t, lado=-1, andar=0.4 * back)
            if RA3 - 0.1 <= t < RA4:      # tira de la mecha
                wx, wy = wl
                d.line([(mx_ * S, my_ * S), (wx * S, wy * S)], fill=(40, 34, 30, 255), width=int(3 * S))
        else:
            u = seg(t, RA4 + 0.3, RA4 + 1.2)
            Z.raton(d, lerp(MXL + 60, 455, u), lerp(myl - 3, GY, min(1, u * 2)), k=1.35, t=t, lado=1, andar=1, alpha=255 * (1 - seg(u, 0.8, 1.0)))
    # ---------- IZQUIERDA: se duerme con la vela encendida ----------
    walk_l = seg(t, s2, s2 + 0.6); lie_l = seg(t, s2 + 0.6, s2 + 1.3)
    up = seg(t, DESP, DESP + 0.6)
    if lie_l <= 0:
        figure(d, lerp(200, LB1 - 10, walk_l), Z.walk_pose(t * 7, amp=walk_l * (1 - walk_l) * 4) if 0 < walk_l < 1 else P["stand"])
    elif up <= 0:
        Z.tumbar(d, LB1 - 10, lie_l, yl, lado=-1, escala=0.78)
        if lie_l > 0.8: Z.manta(d, 170, LB1 - 6, yl, alpha=255 * seg(lie_l, 0.8, 1.0))
    else:
        Z.manta(d, 170, LB1 - 6, yl + 2)
        pose = Z.lerp_pose(P["stand"], Z.MIEDO, seg(t, DESP + 0.3, DESP + 0.8))
        figure(d, lerp(LB1 - 10, 190, up), pose)
        Z.gotas_sudor(d, 210, GY - 330, t, alpha=255 * up * (1 - seg(t, tfin - 0.5, tfin)))
    zl = seg(t, s2 + 1.6, s2 + 2.0) * (1 - seg(t, RA3, RA3 + 0.3))
    if zl > 0: Z.zzz(d, 110, yl - 90, t, alpha=200 * zl)
    # humo y fuego en la casa de la izquierda
    Z.humo_casa(do, HL[0] + 6, HL[1] - 6, GY - 330, 0.9 * seg(t, FUEGO0 + 0.3, FUEGO0 + 2.6) * (1 - 0.5 * seg(t, tfin - 1, tfin + 0.6)), t)
    Z.humo(do, CXL, GY - 330, fuego * 0.8, t)
    # ---------- DERECHA: Bismillah, sopla la vela, sello de luz y a dormir ----------
    sopla = seg(t, s3 + 1.2, s3 + 1.6)                # la vela se apaga
    lean = seg(t, s3 + 0.6, s3 + 1.1) * (1 - seg(t, s3 + 1.9, s3 + 2.3))
    walk_r = seg(t, s3 + 2.3, s3 + 2.8); lie_r = seg(t, s3 + 2.8, s3 + 3.4)
    Z.vela_mesa(d, g, MXR, myr, t, llama_k=1 - sopla, humo_k=seg(t, s3 + 1.3, s3 + 1.6) * (1 - seg(t, s3 + 3.4, s3 + 4.2)))
    if lie_r <= 0:
        x_r = lerp(800, RB0 + 15, walk_r)
        pose = Z.lerp_pose(P["stand"], Z.espejo(P["give"]), lean)
        if 0 < walk_r < 1: pose = Z.walk_pose(t * 7, amp=walk_r * (1 - walk_r) * 4)
        figure(d, x_r, pose)
        if s3 + 1.15 < t < s3 + 1.6:
            Z.soplo(d, x_r - 30, GY - 300, MXR + 6, myr - 70, seg(t, s3 + 1.15, s3 + 1.5), t)
    else:
        Z.tumbar(d, RB0 + 15, lie_r, yr, lado=1, escala=0.78)
        if lie_r > 0.8: Z.manta(d, RB0 + 20, RB1 - 110, yr, alpha=255 * seg(lie_r, 0.8, 1.0), col=(60, 110, 112))
    if s3 + 0.05 < t < s3 + 2.0:
        Z.bocadillo(d, 800, 650, "BISMILLAH", alpha=255 * seg(t, s3 + 0.1, s3 + 0.4) * (1 - seg(t, s3 + 1.7, s3 + 2.0)), size=28, cola=-1)
    # sello de luz en la casa del que la apaga
    Z.sello_luz(d, g, 825, GY - 400, seg(t, s3 + 1.7, s3 + 2.3) * (0.85 + 0.15 * calm), t, w=120)
    zr = seg(t, s3 + 3.6, s3 + 4.0)
    if zr > 0: Z.zzz(d, 960, yr - 90, t, alpha=200 * zr)
    if calm > 0: g.ellipse([HR[0] - 40, GY - 480, HR[1] + 40, GY + 30], fill=(80, 230, 225, int(80 * calm)))
    Z.anillos(d, 825, GY - 400, t, t30 + 3.3, 2.4)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "LA DEJA", "LA APAGA", t10, t30, 46)
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿POR QUÉ APAGA LA VELA?"), (s1, s2 - 0.1, "DOS CASAS. LA MISMA NOCHE"),
                  (s2, s3 - 0.1, "UNO LA DEJA ENCENDIDA"), (s3, t10 - 0.1, "EL OTRO: «BISMILLAH»… Y LA APAGA"),
                  (t10, tq - 0.1, "NO PASA NADA… ¿VERDAD?"),
                  (t30, thad - 0.1, "UN RATÓN TIRA DE LA MECHA…")])
    Z.pregunta(d, t, tq, t30, "¿QUÉ PUEDE PASAR?")
    Z.fuente(d, t, thad, tfin, ["«APAGAD LAS LÁMPARAS", "AL DORMIR: EL RATÓN", "PUEDE TIRAR DE LA MECHA", "Y QUEMAR LA CASA»"], "SAHIH AL-BUJARI 3316")
    Z.final(d, t, tfin, "APAGA.", "Y NOMBRA A ALLAH.", task, "¿TÚ LA APAGAS?", "ESCRIBE «BISMILLAH»")
    return Z.finish(base, fg, glow, bright, over=over, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
