# Estilo Noche · CON EL MÓVIL vs CON DOS ALEYAS · "¿Sabes qué dos aleyas le bastan a un musulmán toda la noche?" (Sahih al-Bujari 5009)
# Apuesta segura: PARTE 2 de «¿de qué casa huye el shaitán?» (Al-Baqara, 1.587 TikTok = el doble de la media) + noche + lo invisible.
# Metáfora nueva: LA LUZ QUE SE AGOTA vs LA LUZ QUE BASTA. Los dos se acuestan en su esterilla. Uno se duerme con el móvil: la
# batería baja cada noche y su círculo de luz se encoge; las sombras esperan en el borde. El otro recita las dos últimas aleyas de
# Al-Baqara: suben DOS ESTRELLAS de 8 puntas que se quedan sobre él y le bañan de luz; las sombras que entran se deshacen.
# Un RELOJ DE LUNA cruza el cielo (22:00 → 06:00). Día 30, en la pregunta, pasa la noche entera: el móvil muere (0 %) y las
# sombras se le sientan encima; las dos estrellas aguantan hasta el amanecer. Giro: sale el sol y las estrellas vuelven al cielo.
# Objetos nuevos: reloj de luna con la hora, batería del móvil, esterilla, dos estrellas con haces de luz (piezas.py, 6 dic).
# Uso: python3 2026-12-06-1200-dos-aleyas.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué dos aleyas le bastan a un musulmán toda la noche?",
         "Los dos se acuestan, agotados.",
         "Uno se duerme con el móvil.",
         "El otro recita las dos últimas aleyas de Al Bácara.",
         "Día diez.",
         "Día treinta.",
         "¿Solo dos aleyas… para toda una noche?",
         "El Profeta, la paz sea con él, dijo: quien recita por la noche las dos últimas aleyas de la sura Al Bácara, le bastarán.",
         "Dos aleyas. Toda la noche.",
         "¿Te las sabes? Escribe: sí, o las aprendo hoy."]
PAUSAS = [0.35, 0.45, 0.5, 1.1, 1.1, 1.2, 2.6, 0.5, 0.45, 0.8]
def SFX(s): return [dict(t=s[3] + 1.3, f=1320, dur=0.8, v=0.05), dict(t=s[3] + 1.6, f=1760, dur=0.8, v=0.04),
                    dict(t=s[4] + 0.6, f=1320, dur=0.8, v=0.04),
                    dict(t=s[7] - 0.6, f=660, dur=2.2, v=0.08), dict(t=s[7] - 0.45, f=990, dur=2.2, v=0.06)]
GUION = os.path.join(HERE, "2026-12-06-1200-dos-aleyas.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, s2, s3, t10, t30, tq, thad, tfin, task = starts
tgiro = thad - 0.8
print("DUR", DUR, starts)

LM0, LM1 = 50, 390          # esterilla izquierda (cabeza a la izquierda)
RM0, RM1 = 610, 950         # esterilla derecha (cabeza a la derecha)
YM = GY - 12                # altura de las esterillas
LXC, RXC = 220, 780
SOMBRA = (96, 86, 120)
TEAL = (130, 240, 232)
ST1, ST2 = (700, GY - 360), (860, GY - 360)   # donde se quedan las dos estrellas

def noche_p(t):
    """Avance de la luna (0 = 22:00 por la izquierda, 1 = 06:00 por la derecha) en cada noche."""
    if t < t10 - 0.3: return 0.1 + 0.25 * seg(t, s1, t10 - 0.3)
    if t < t30 - 0.3: return lerp(0.08, 0.36, seg(t, t10, t30 - 0.3))
    return 0.08 + 0.17 * seg(t, t30, tq) + 0.75 * seg(t, tq + 0.1, tgiro)

def bateria_nivel(t):
    if t < s2: return 1.0
    if t < t10 - 0.3: return 1 - 0.6 * seg(t, s2, t10 - 0.3)
    if t < t30 - 0.3: return lerp(1.0, 0.45, seg(t, t10, t30 - 0.3))
    return max(0.0, lerp(0.85, 0.5, seg(t, t30, tq)) - 0.5 * seg(t, tq + 0.1, tq + 1.7))

def frame(t):
    dawn = seg(t, tgiro, tgiro + 2.4)
    bright = 0.07 + 0.05 * seg(t, s3 + 1.5, s3 + 3.0) + 0.04 * seg(t, t10 + 1.0, t10 + 2.0) + 0.84 * dawn
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer(); over, do = Z.new_layer()
    fin_a = 1 - seg(t, tfin - 0.5, tfin)
    # ---------- reloj de luna ----------
    p = noche_p(t)
    if t < tgiro + 0.6: Z.reloj_luna(d, g, p, alpha=255 * (1 - seg(t, tgiro, tgiro + 0.6)))
    Z.sol_poniente(d, g, 540, 1 - seg(t, tgiro + 0.2, tgiro + 2.2))      # al revés: sale el sol
    # ---------- bajo el suelo ----------
    hk = 0.3 * seg(t, s2 + 1.5, s2 + 3.0) + 0.3 * seg(t, t10 + 0.8, t10 + 2.2) + 0.4 * seg(t, tq + 1.6, tq + 3.0)
    Z.humo_dentro(du, LXC, hk, t)
    Z.grietas(d, LXC + 10, 0.4 * seg(t, t10 + 0.8, t10 + 2.2) + 0.6 * seg(t, tq + 1.8, tq + 3.0), seed=6)
    Z.roots(d, 0.3 * seg(t, s3 + 2.4, s3 + 3.6) + 0.3 * seg(t, t10 + 1.2, t10 + 2.4) + 0.4 * seg(t, tgiro + 0.4, tgiro + 2.4), x0=RXC)
    Z.esterilla(d, LM0, LM1, YM); Z.esterilla(d, RM0, RM1, YM, col=(60, 110, 112))
    # ---------- IZQUIERDA: con el móvil ----------
    lie_l = seg(t, s1 + 0.2, s1 + 1.0); sit_l = seg(t, tgiro + 0.8, tgiro + 1.6)
    lvl = bateria_nivel(t); dead = lvl <= 0.001
    if lie_l <= 0:
        figure(d, LXC + 40, Z.PHONE); Z.movil(d, g, LXC + 74, GY - 272, alpha=255)
    elif sit_l < 1:
        Z.tumbar(d, LM1 - 20, lie_l, YM, lado=-1, alpha=255 * (1 - sit_l))
        if lie_l > 0.8: Z.manta(d, 150, LM1 - 16, YM, alpha=255 * (1 - sit_l))
    if sit_l > 0:
        Z.mini_figure(d, 100, Z.SENTADO_CANSADO, k=0.92, y0=YM - 4, alpha=255 * sit_l)
        Z.manta(d, 160, LM1 - 16, YM + 2, alpha=255 * sit_l)
    phx, phy = 118, YM - 70
    if lie_l > 0.6 and sit_l < 0.5:
        ph_a = 255 * seg(lie_l, 0.6, 1.0) * (1 - seg(t, tq + 1.5, tq + 1.9))
        if ph_a > 0:
            Z.movil(d, g, phx, phy, alpha=ph_a)
            R = 60 + 190 * lvl
            for q in (1.0, 0.7, 0.45):
                g.ellipse([phx + 40 - R * q, phy - R * 0.7 * q, phx + 40 + R * q, phy + R * 0.5 * q], fill=(110, 150, 255, int(28 * ph_a / 255)))
    if lie_l > 0.5 and t < tgiro + 0.6:
        ba = 255 * seg(lie_l, 0.5, 1.0) * (1 - seg(t, tgiro, tgiro + 0.6))
        Z.bateria(d, g, 330, YM - 110, lvl, t, alpha=ba)
    # sombras de la izquierda: esperan en el borde de la luz; cuando muere el móvil, se le sientan encima
    lsh = [(440, s2 + 1.2, 300), (470, t10 + 0.6, 190), (420, tq + 0.6, 380)]
    for i, (sx, t0, xb) in enumerate(lsh):
        rise = seg(t, t0, t0 + 1.0)
        if rise <= 0: continue
        borde = 120 + 230 * max(lvl, 0.0) + (30 if i == 1 else 0)
        x = max(xb, phx + borde) if not dead else lerp(max(xb, phx + borde), xb - 40 * i, seg(t, tq + 1.7, tq + 2.5))
        x = min(x, sx)
        if t < tq + 1.7:
            if rise < 1: Z.sombra_sale(do, sx, 0.5, rise, 230 * fin_a, t, seed=i, col=SOMBRA)
            else: Z.sombra(do, lerp(sx, x, seg(t, t0 + 1.0, t0 + 2.0)), 0.5, 230 * fin_a, t + i, col=SOMBRA)
        else:
            u = seg(t, tq + 1.7, tq + 2.5)
            Z.sombra(do, lerp(x, 120 + 90 * i, u), lerp(0.5, 0.38, u), 230 * fin_a, t + i, y0=lerp(GY, YM - 40 - 20 * i, u), col=SOMBRA)
    if tq + 1.4 < t < tgiro:
        spaced(d, "0 %", 330, YM - 165, 34, 255 * seg(t, tq + 1.5, tq + 1.8) * (1 - seg(t, tgiro - 0.5, tgiro)), col=(235, 120, 110))
    # ---------- DERECHA: dos aleyas ----------
    lie_r = seg(t, s1 + 0.4, s1 + 1.2); up_r = seg(t, tgiro + 0.8, tgiro + 1.6)
    if lie_r <= 0:
        figure(d, RXC - 40, Z.CALMA)
    elif up_r <= 0:
        Z.tumbar(d, RM0 + 20, lie_r, YM, lado=1)
        if lie_r > 0.8: Z.manta(d, RM0 + 26, RM1 - 140, YM, alpha=255 * seg(lie_r, 0.8, 1.0), col=(60, 110, 112))
    else:
        figure(d, lerp(RM0 + 60, RXC, up_r), Z.lerp_pose(P["stand"], P["joy"], seg(t, tgiro + 1.6, tgiro + 2.2) * (1 - seg(t, thad + 2.5, thad + 3.2))))
    if s3 + 0.3 < t < t10 - 0.2:
        Z.bocadillo(d, 750, GY - 470, "ÁMANA R-RASÚL…", alpha=255 * seg(t, s3 + 0.3, s3 + 0.6) * (1 - seg(t, t10 - 0.6, t10 - 0.2)),
                    size=26, cola=1, col=(170, 245, 238), borde=TEAL)
    # las dos estrellas: suben de su boca y se quedan encima; en el giro vuelven al cielo
    mouth = (RM1 - 30, YM - 40)
    for j, (sx_, sy_) in enumerate((ST1, ST2)):
        a0 = s3 + 1.2 + 0.35 * j
        if t < a0: continue
        u = seg(t, a0, a0 + 1.2); v = seg(t, tgiro + 1.6 + 0.2 * j, tgiro + 3.2 + 0.2 * j)
        x = lerp(lerp(mouth[0], sx_, u), 540, v)
        y = lerp(lerp(mouth[1], sy_, u) - 60 * math.sin(math.pi * u), 200, v)
        al = 255 * (1 - v)
        Z.estrella_luz(d, g, x, y, t + j, k=0.55 + 0.45 * u, alpha=al)
        if u >= 1 and v <= 0: Z.haz_estrella(g, x, y, RM0 - 10 + 160 * j, RM0 + 180 + 160 * j, t, alpha=255)
    if t > s3 + 2.4 and t < tgiro + 1.6:
        g.ellipse([RM0 - 40, GY - 120, RM1 + 10, GY + 40], fill=(80, 230, 225, int(70 * seg(t, s3 + 2.4, s3 + 3.2))))
    # sombras de la derecha: entran en la luz y se deshacen
    for i, (sx, t0) in enumerate(((560, s3 + 2.6), (575, t10 + 0.3), (560, t30 + 0.2), (570, tq + 0.4), (590, tq + 1.9))):
        rise = seg(t, t0, t0 + 0.8); u = seg(t, t0 + 0.8, t0 + 1.4)
        if rise <= 0 or t > t0 + 1.6: continue
        Z.sombra(do, lerp(sx, 650, u), 0.5, 230 * rise * (1 - seg(t, t0 + 1.3, t0 + 1.6)), t + i, y0=GY + 120 * (1 - rise), col=SOMBRA)
        Z.chispas(d, 660, GY - 140, t, t0 + 1.35, n=16, seed=3 + i)
    zz = seg(t, s3 + 3.3, s3 + 3.7) * (1 - seg(t, tgiro + 0.4, tgiro + 0.8))
    if zz > 0: Z.zzz(d, 900, YM - 100, t, alpha=220 * zz)
    if t > tgiro: g.ellipse([RXC - 230, GY - 470, RXC + 230, GY + 30], fill=(80, 230, 225, int(70 * dawn)))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "CON EL MÓVIL", "CON DOS ALEYAS", t10, t30, 44, lx=LXC + 20, rx=RXC - 20)
    Z.subs(d, t, [(-0.4, s1 - 0.15, "¿QUÉ DOS ALEYAS BASTAN TODA LA NOCHE?"), (s1, s2 - 0.1, "LOS DOS SE ACUESTAN, AGOTADOS"),
                  (s2, s3 - 0.1, "UNO SE DUERME CON EL MÓVIL"), (s3, t10 - 0.1, "EL OTRO RECITA LAS 2 ÚLTIMAS DE AL-BAQARA")])
    Z.pregunta(d, t, tq, tgiro + 0.3, "¿DOS ALEYAS… TODA LA NOCHE?")
    Z.fuente(d, t, thad, tfin, ["«QUIEN RECITA DE NOCHE", "LAS DOS ÚLTIMAS ALEYAS", "DE AL-BAQARA…", "LE BASTARÁN»"], "SAHIH AL-BUJARI 5009")
    Z.final(d, t, tfin, "DOS ALEYAS.", "TODA LA NOCHE.", task, "¿TE LAS SABES?", "ESCRIBE «SÍ» O «LAS APRENDO»")
    return Z.finish(base, fg, glow, bright, over=over, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
