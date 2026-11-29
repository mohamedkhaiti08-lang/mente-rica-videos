# Estilo Noche · LO DEJA vs LO RECOGE · "¿Sabes por qué un musulmán recoge la comida que se le cae?" (Sahih Muslim 2033)
# Apuesta segura: hábito diario de la sunnah + «lo invisible» (el shaitán) + gancho «¿Sabes por qué…?» (la puerta 1.593 TikTok,
# balanza 1.534, tres nudos 982, baño 973, bostezo 912: los mejores de los últimos 14 días son de este tema).
# Los dos comen sentados en el suelo y a los dos se les cae un trozo de pan. Uno lo deja: una MANO DE HUMO sale de la tierra,
# se lo lleva y bajo el suelo una sombra se lo come (cada día más grande; el día 30 ya se sienta a comer con él y su plato
# se apaga). El otro lo recoge, le quita lo sucio, «bismillah» y se lo come: bajo el suelo se le acumulan granos dorados.
# Pregunta: «¿QUÉ MÁS DA UN TROZO DE PAN?» → giro: «no sabes en qué bocado está la baraka»: el bocado recogido se enciende.
# Objetos nuevos: bocado de pan (sucio/baraka), mano de sombra que sale de la tierra; poses RECOGE, SOPLA, LEVANTA.
# Uso: python3 2026-12-01-1200-bocado.py salida.mp4 [t1 t2 ... para fotogramas]   (NOVOZ=1 reutiliza el guion)
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán recoge la comida que se le cae?",
         "A los dos se les cae un trozo de pan.",
         "Uno lo deja… y alguien lo coge por él.",
         "El otro lo recoge, lo limpia… y se lo come.",
         "Día diez.",
         "Día treinta. Uno ya no come solo.",
         "¿Qué más da un trozo de pan?",
         "No sabes en qué bocado está la baraka.",
         "El Profeta, la paz sea con él, dijo: si se te cae un bocado, quítale lo sucio, cómetelo… y no se lo dejes al shaitán.",
         "No se lo dejes a él.",
         "¿Tú lo recoges? Mándaselo a quien siempre lo deja."]
PAUSAS = [0.35, 0.4, 0.4, 0.7, 0.8, 0.5, 1.5, 0.7, 0.4, 0.4, 0.8]
def SFX(s): return [dict(t=s[3] + 2.4, f=1320, dur=0.8, v=0.06), dict(t=s[4] + 1.2, f=1320, dur=0.8, v=0.05),
                    dict(t=s[7] + 0.5, f=660, dur=2.0, v=0.08), dict(t=s[7] + 0.65, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-01-1200-bocado.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, s3, t10, t30, tq, tgiro, thad, tfin, task = starts
tluz = tgiro + 0.6
print("DUR", DUR, starts)

FL, FR = 190, 890                         # figuras sentadas (izq. mira a la derecha; der. mira a la izquierda)
PLL, PLR = FL + 118, FR - 118             # platos
CL, CR = FL + 218, FR - 218               # donde cae el bocado
SOMBRA = (96, 86, 118)
TEAL = (130, 240, 232)

def caida(t, t0, x, hand_dx, lado):
    """Posición del bocado que cae de la mano (t0) al suelo en (x). Devuelve (x, y) o None si aún no ha caído."""
    if t < t0: return None
    u = seg(t, t0, t0 + 0.55)
    x0, y0 = x - lado * (218 - hand_dx), GY - 103
    yy = lerp(y0, GY, u ** 1.6) - 14 * math.sin(math.pi * seg(t, t0 + 0.55, t0 + 0.8))
    return lerp(x0, x, u), yy

def frame(t):
    bright = 0.1 + 0.05 * seg(t, s3 + 2, s3 + 3) + 0.85 * seg(t, tluz, tluz + 2.6)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    dia30 = seg(t, t30, t30 + 1.6)
    # ---------- bajo el suelo ----------
    sk = 0.35 * seg(t, s2 + 2.2, s2 + 3.2) + 0.15 * seg(t, t10 + 1.0, t10 + 2.0) + 0.25 * dia30
    Z.sombra(du, CL - 70, 0.45 + 0.5 * sk, 220 * min(1, sk * 3) * (1 - 0.3 * seg(t, tluz, tluz + 2)), t, y0=GY + 440, col=SOMBRA)
    Z.humo_dentro(du, CL - 60, 0.3 * seg(t, t10 + 1, t10 + 2) + 0.4 * dia30, t)
    Z.grietas(d, FL + 20, seg(t, tq, tq + 2.0), seed=6)
    gk = 0.3 * seg(t, s3 + 2.4, s3 + 3.4) + 0.25 * seg(t, t10 + 1.4, t10 + 2.4) + 0.2 * dia30 + 0.25 * seg(t, tluz, tluz + 1.5)
    Z.granos(d, g, PLR, gk, t, seed=12)
    Z.roots(d, 0.5 * seg(t, t10 + 1.4, t10 + 3) + 0.5 * seg(t, tluz, tluz + 2.0), x0=FR - 10)
    # ---------- manteles y platos ----------
    Z.mantel(d, PLL, w=180); Z.mantel(d, PLR, w=180)
    Z.plato(d, g, PLL, 0.8, h=10, gris=0.85 * dia30)
    Z.plato(d, g, PLR, 0.8, h=10, luz=0.5 * dia30 + 0.5 * seg(t, tluz, tluz + 1.5), vapor=dia30, t=t)
    # ---------- bocados ----------
    # IZQUIERDA: cae (s1, día 10) → la mano de humo lo agarra y se lo lleva bajo tierra
    for (tc, tm) in ((s1 + 0.9, s2 + 1.6), (t10 + 0.1, t10 + 0.7)):
        pos = caida(t, tc, CL, 79, 1)
        if pos is None: continue
        mk = seg(t, tm, tm + 0.6) * (1 - seg(t, tm + 1.7, tm + 2.3))
        ag = seg(t, tm + 0.6, tm + 0.9)
        down = seg(t, tm + 1.0, tm + 1.9)
        if down < 1:
            bx, by = pos
            if down > 0: bx, by = lerp(CL, CL - 60, down), lerp(GY - 24, GY + 260, down)
            if by <= GY: Z.bocado(d, g, bx, by, sucio=seg(t, tc + 0.6, tc + 0.9))
            else: Z.bocado(du, g, bx, by, alpha=200 * (1 - down), sucio=1, col=(150, 140, 160))
        Z.mano_sombra(du, CL + 6, mk, t, alpha=240, col=SOMBRA, agarra=ag, alto=150)
    # día 30: una sombra se sienta a comer con él (al otro lado del mantel)
    if dia30 > 0:
        Z.sombra_sale(du, CL + 70, 0.55, dia30, 225 * (1 - 0.3 * seg(t, tluz, tluz + 2)), t, seed=3, col=SOMBRA)
        if t > t30 + 1.2: Z.hilo_sombra(du, CL + 40, GY - 90, PLL + 20, GY - 30, seg(t, t30 + 1.2, t30 + 2.2), t, alpha=200, col=SOMBRA, r=10)
    # DERECHA: cae → lo recoge, lo limpia (chispas de polvo), «bismillah» y se lo come
    for (tc, tr) in ((s1 + 0.9, s3 + 0.1), (t10 + 0.1, t10 + 0.5)):
        rapido = 0.55 if tc > s3 else 1.0
        pos = caida(t, tc, CR, 79, -1)
        if pos is None: continue
        ph1, ph2, ph3 = tr + 0.7 * rapido, tr + 1.8 * rapido, tr + 2.6 * rapido
        if t < ph1: Z.bocado(d, g, pos[0], pos[1], sucio=seg(t, tc + 0.6, tc + 0.9))
        elif t < ph3:
            u = seg(t, ph1, ph1 + 0.5 * rapido)
            hx = lerp(FR - 206, FR - 70, u); hy = lerp(GY - 12, GY - 176, u)
            if t > ph2: hx, hy = lerp(FR - 70, FR - 40, seg(t, ph2, ph3)), lerp(GY - 176, GY - 186, seg(t, ph2, ph3))
            Z.bocado(d, g, hx, hy, sucio=1 - seg(t, ph1 + 0.5 * rapido, ph2), r=15 * (1 - 0.6 * seg(t, ph2 + 0.4 * rapido, ph3)))
            if ph1 + 0.5 * rapido < t < ph2: Z.chispas(d, hx, hy - 8, t, ph1 + 0.5 * rapido, dur=1.0 * rapido, n=10, col=(150, 140, 130), seed=3)
    # giro: levanta el último bocado recogido y se enciende (baraka)
    if t > tgiro:
        lv = seg(t, tgiro, tgiro + 0.6)
        Z.bocado(d, g, lerp(FR - 40, FR - 84, lv), lerp(GY - 186, GY - 262, lv), brillo=seg(t, tgiro + 0.3, tgiro + 1.0))
        Z.anillos(d, FR - 84, GY - 270, t, tgiro + 0.5, 2.6)
        Z.destellos(d, g, FR - 84, GY - 520, GY - 280, t, seg(t, tluz, tluz + 1.5))
    # ---------- figuras ----------
    def come(t, ini):        # ciclo de comer (mano plato → boca)
        return 0.5 - 0.5 * math.cos(max(0, t - ini) * 2.4)
    # izquierda
    lp = Z.sentado(comer=come(t, 0) if t < s1 + 0.8 else 0.5)
    if s2 + 3.5 < t < t10: lp = Z.sentado(comer=come(t, s2 + 3.5))
    if t10 + 1 < t < t30: lp = Z.sentado(comer=come(t, t10 + 1))
    lp = Z.lerp_pose(lp, Z.sentado(droop=1.0), seg(t, t30 + 0.6, t30 + 1.6) * 0.7 + 0.3 * seg(t, tluz, tluz + 1.5))
    figure(d, FL, lp, alpha=int(255 - 70 * seg(t, tluz, tluz + 1.5)))
    # derecha (espejo)
    rp = Z.sentado(comer=come(t, 0) if t < s1 + 0.8 else 0.5)
    for (tr, rapido) in ((s3 + 0.1, 1.0), (t10 + 0.5, 0.55)):
        ph1, ph2, ph3 = tr + 0.7 * rapido, tr + 1.8 * rapido, tr + 2.6 * rapido
        if tr - 0.05 < t < ph3 + 0.5:
            rp = Z.lerp_pose(Z.sentado(comer=0.5), Z.RECOGE, seg(t, tr, ph1) * (1 - seg(t, ph1, ph1 + 0.5 * rapido)))
            rp = Z.lerp_pose(rp, Z.SOPLA, seg(t, ph1, ph1 + 0.5 * rapido) * (1 - seg(t, ph2, ph3)))
            rp = Z.lerp_pose(rp, Z.sentado(comer=1.0), seg(t, ph2, ph3) * (1 - seg(t, ph3, ph3 + 0.5)))
    if s3 + 3.2 < t < t10 + 0.4: rp = Z.sentado(comer=come(t, s3 + 3.2))
    if t10 + 2.2 < t < tgiro: rp = Z.sentado(comer=come(t, t10 + 2.2))
    if t > tgiro - 0.1: rp = Z.lerp_pose(Z.sentado(comer=1.0), Z.LEVANTA, seg(t, tgiro, tgiro + 0.6))
    if t > tfin - 0.3: rp = Z.lerp_pose(rp, Z.sentado(comer=0.5), seg(t, tfin - 0.3, tfin + 0.4))
    figure(d, FR, Z.espejo(rp))
    if s3 + 1.6 < t < t10 - 0.2:
        Z.bocadillo(d, FR - 130, GY - 340, "BISMILLAH", alpha=255 * seg(t, s3 + 1.6, s3 + 1.9) * (1 - seg(t, t10 - 0.6, t10 - 0.2)), size=26, cola=-1)
    if t > tluz: g.ellipse([FR - 260, GY - 400, FR + 120, GY + 30], fill=(80, 230, 225, int(70 * seg(t, tluz, tluz + 2.0))))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "LO DEJA", "LO RECOGE", t10, t30, 46, lx=260, rx=790)
    Z.subs(d, t, [(-0.4, s1 - 0.15, "¿POR QUÉ RECOGE LO QUE SE LE CAE?"), (s1, s2 - 0.1, "SE LES CAE UN TROZO DE PAN"),
                  (s2, s3 - 0.1, "UNO LO DEJA… Y ALGUIEN LO COGE"), (s3, t10 - 0.1, "EL OTRO LO RECOGE Y LO LIMPIA"),
                  (t30, tq - 0.1, "UNO YA NO COME SOLO"), (tgiro, thad - 0.1, "¿Y SI LA BARAKA ESTABA AHÍ?")])
    Z.pregunta(d, t, tq, tgiro, "¿QUÉ MÁS DA UN TROZO DE PAN?")
    Z.fuente(d, t, thad, tfin, ["«SI SE TE CAE UN BOCADO,", "QUÍTALE LO SUCIO,", "CÓMETELO… Y NO SE LO", "DEJES AL SHAITÁN»"], "SAHIH MUSLIM 2033")
    Z.final(d, t, tfin, "UN BOCADO.", "NO SE LO DEJES A ÉL.", task, "¿TÚ LO RECOGES? MÁNDASELO", "A QUIEN SIEMPRE LO DEJA")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
