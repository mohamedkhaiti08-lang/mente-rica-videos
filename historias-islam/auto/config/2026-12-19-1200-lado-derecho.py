# Estilo Noche · CON EL MÓVIL vs LADO DERECHO · "¿Sabes por qué un musulmán duerme sobre el lado derecho?" (Sahih al-Bujari 247)
# Apuesta segura: hábito de la sunnah AL DORMIR + «lo invisible» con un objeto concreto (cama, jarra del wudu).
# Día 1: dos camas. Uno se tira en la cama con el móvil (pantalla azul) y unas sombras pequeñas trepan a su cama.
# El otro hace el WUDU (JARRA que vierte gotas sobre sus manos), se tumba sobre el LADO DERECHO y dice «Oh Allah, me entrego
# a Ti»: las palabras suben en luz y bajan como una MANTA DE LUZ que le cubre; las sombras chocan y se deshacen en chispas.
# Día 10: raíces de luz bajo su cama; humo y grietas bajo la otra. «¿Y SI ESTA NOCHE FUERA LA ÚLTIMA?» (silencio, la luna).
# Hadiz: «si mueres esa noche, mueres en la fitra» → estrellas que suben de su cama. Día 30: amanece; uno se levanta agotado,
# el otro en paz. Lema «LA ÚLTIMA PALABRA DEL DÍA… QUE SEA PARA ALLAH.».
# Objetos nuevos (también en piezas.py): LAVA (pose), jarra_wudu, manta_luz, palabras_suben.
# Uso: python3 2026-12-19-1200-lado-derecho.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán duerme sobre el lado derecho?",
         "Uno se tira en la cama… con el móvil.",
         "El otro hace el wudu…",
         "se tumba sobre su lado derecho…",
         "y dice: Oh Allah, me entrego a Ti.",
         "Día diez.",
         "¿Y si esta noche… fuera la última?",
         "El Profeta, la paz sea con él, dijo: si mueres esa noche, mueres en la fitra.",
         "Día treinta. Uno se levanta agotado… el otro, en paz.",
         "La última palabra del día… que sea para Allah.",
         "¿Cuál es tu última palabra antes de dormir? Escríbela."]
PAUSAS = [0.3, 0.35, 0.2, 0.2, 0.6, 1.0, 1.6, 0.5, 0.45, 0.4, 1.0]
def SFX(s): return [dict(t=s[4] + 0.9, f=1320, dur=0.9, v=0.05), dict(t=s[7] + 0.2, f=660, dur=2.0, v=0.07),
                    dict(t=s[7] + 0.35, f=990, dur=2.0, v=0.05), dict(t=s[8] + 0.2, f=1320, dur=1.2, v=0.05),
                    dict(t=s[9] + 0.2, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-19-1200-lado-derecho.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, s3, s4, t10, tq, thad, t30, tfin, task = starts
print("DUR", DUR, starts)

LB0, LB1 = 60, 360            # cama izquierda (almohada a la izquierda)
RB0, RB1 = 690, 990           # cama derecha (almohada a la derecha: duerme sobre el lado derecho, mirando al espectador)
FL0, FR0 = 410, 610
LXC, RXC = 230, 800
TEAL = (130, 240, 232)
SOMBRA = (92, 82, 116)

# ---------------- objetos nuevos ----------------
LAVA = dict(P["stand"]); LAVA.update(le=(20, -204), lh=(62, -192), re=(28, -208), rh=(70, -198), head=(6, -300))   # manos delante, juntas (lavándose)

def jarra_wudu(d, g, x, y, inc, t, pour=0.0, alpha=255, col=CREAM):
    """Jarra (ibrik) de líneas con el pico a la IZQUIERDA; inc<0 la inclina hacia el pico. pour 0..1 vierte gotas desde el pico."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,); ci, si = math.cos(inc), math.sin(inc)
    def r(u, v): return (x + u * ci - v * si, y + u * si + v * ci)
    def q(u, v): px, py = r(u, v); return (px * S, py * S)
    body = [q(-30, -10), q(-34, 20), q(-24, 44), q(24, 44), q(34, 20), q(30, -10), q(16, -26), q(-16, -26)]
    d.polygon(body, fill=(24, 30, 38, a), outline=c, width=int(4 * S))
    d.line([q(-12, -26), q(-14, -44), q(14, -44), q(12, -26)], fill=c, width=int(4 * S))          # cuello
    d.line([q(-30, 4), q(-56, -18), q(-70, -34)], fill=c, width=int(5 * S), joint="curve")         # pico
    d.line([q(30, -4), q(52, 0), q(52, 22), q(32, 28)], fill=c, width=int(4 * S), joint="curve")    # asa
    if pour > 0:
        px, py = r(-70, -34)
        for i in range(6):
            ph = (t * 1.8 + i / 6) % 1
            Z.gota(d, g, px - 4 * ph, py + 8 + ph * 62, r=6, alpha=230 * pour * (1 - 0.5 * ph))

def manta_luz(d, g, x0, x1, y_cama, k, t, col=TEAL, alpha=255):
    """Manta de luz que cubre a la figura tumbada: se despliega de derecha (cabeza) a izquierda (k 0..1) y respira."""
    if k <= 0 or alpha <= 0: return
    xa = lerp(x1, x0, k); a = int(alpha)
    br = 0.75 + 0.25 * math.sin(t * 2.2)
    d.rounded_rectangle([xa * S, (y_cama - 30) * S, x1 * S, (y_cama + 6) * S], radius=int(14 * S), fill=(70, 180, 180, int(a * 0.55)),
                        outline=col + (int(a * br),), width=int(4 * S))
    for i in range(1, 5):                                     # pliegues
        xx = lerp(xa, x1, i / 5)
        d.line([(xx * S, (y_cama - 24) * S), ((xx - 8) * S, (y_cama + 2) * S)], fill=col + (int(a * 0.5),), width=int(2 * S))
    g.rounded_rectangle([xa - 30, y_cama - 80, x1 + 30, y_cama + 30], radius=30, fill=(90, 235, 228, int(110 * k * br * alpha / 255)))

def palabras_suben(d, g, txt, x, y0, k, t, size=30, alpha=255, col=(170, 245, 238)):
    """Frase de luz que sale de la boca y sube despacio (k 0..1: 0 nace, 1 arriba), con halo."""
    if k <= 0 or alpha <= 0: return
    y = y0 - 110 * k; al = alpha * min(1, k * 4)
    spaced(d, txt, x, y, size, al, bold=False, track=0.22, col=col)
    g.ellipse([x - 200, y - 40, x + 200, y + 40], fill=(90, 235, 228, int(70 * al / 255)))

STARS_F = [(600, 860), (700, 760), (820, 720), (930, 800), (760, 880), (880, 900)]

def frame(t):
    dawn = seg(t, t30 + 0.1, t30 + 2.6)
    night = seg(t, tq - 0.2, tq + 0.8) * (1 - seg(t, thad, thad + 1.0))
    bright = 0.06 + 0.06 * seg(t, s4 + 0.6, s4 + 1.8) - 0.06 * night + 0.25 * seg(t, thad + 0.4, thad + 2.4) + 0.55 * dawn
    bright = max(0.0, bright)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer(); over, do = Z.new_layer()
    Z.luna(d, g, 930 - 30 * dawn, 690 + 120 * dawn, alpha=255 * (1 - dawn) * (0.8 + 0.2 * night))
    yl = Z.cama(d, LB0, LB1, almohada="l"); yr = Z.cama(d, RB0, RB1, almohada="r")
    # ---------- bajo el suelo ----------
    hk = 0.35 * seg(t, s1 + 1.2, s1 + 2.6) + 0.3 * seg(t, t10 + 0.3, t10 + 1.8) + 0.35 * seg(t, t30, t30 + 2.0)
    Z.humo_dentro(du, LXC, hk, t)
    Z.grietas(d, LXC + 20, 0.4 * seg(t, t10 + 0.3, t10 + 1.8) + 0.6 * seg(t, t30, t30 + 2.0), seed=6)
    Z.roots(d, 0.3 * seg(t, s4 + 0.8, s4 + 2.0) + 0.3 * seg(t, t10 + 0.3, t10 + 1.8) + 0.4 * seg(t, thad + 0.5, thad + 2.6), x0=RXC + 40,
            col=tuple(int(lerp(a, b, seg(t, thad, thad + 2))) for a, b in zip(CREAM, (150, 245, 238))))
    fin_a = 1 - seg(t, t30, t30 + 1.2)
    # ---------- sombras de la izquierda: salen y trepan a su cama ----------
    for i, (sx, t0, xb) in enumerate(((470, s1 + 0.6, 250), (520, t10 + 0.1, 140))):
        rise = seg(t, t0, t0 + 0.9)
        u = seg(t, t0 + 1.0, t0 + 2.0)
        Z.sombra_trepa(do, sx, xb, yl - 30, u, rise, 230 * fin_a, t, k=0.42, seed=i, col=SOMBRA)
    # ---------- sombras de la derecha: llegan a la manta de luz y se deshacen ----------
    for i, (sx, t0, xb) in enumerate(((560, s4 + 0.2, 680), (1010, t10 + 0.3, 1000))):
        tm = t0 + 1.9
        if t < t0: continue
        if t < tm:
            Z.sombra_sale(do, lerp(sx, xb, seg(t, t0 + 0.8, tm)), 0.42, seg(t, t0, t0 + 0.8), 230, t, seed=4 + i, col=SOMBRA)
        else:
            v = seg(t, tm, tm + 0.6)
            Z.sombra(do, xb, 0.42 * (1 - 0.6 * v), 230 * (1 - v), t + i, col=SOMBRA)
            Z.chispas(d, xb, GY - 110, t, tm, n=20, seed=11 + i)
    # ---------- IZQUIERDA: con el móvil ----------
    walk_l = seg(t, s1, s1 + 0.6); lie_l = seg(t, s1 + 0.6, s1 + 1.3)
    sit_l = seg(t, t30 + 0.6, t30 + 1.4)
    gris = 0.4 * seg(t, t30 + 0.6, t30 + 1.4)
    cl = tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, (125, 122, 132)))
    if lie_l <= 0:
        xl = lerp(FL0, LB1 - 10, walk_l)
        pl = Z.walk_pose(t * 7, amp=walk_l * (1 - walk_l) * 4) if 0 < walk_l < 1 else Z.PHONE
        figure(d, xl, pl)
        if walk_l <= 0: Z.movil(d, g, xl + 34, GY - 272)
    elif sit_l < 1:
        Z.tumbar(d, LB1 - 10, lie_l, yl, lado=-1, alpha=255 * (1 - sit_l))
        if lie_l > 0.8:
            Z.manta(d, 170, LB1 - 6, yl, alpha=255 * (1 - sit_l))
            Z.movil(d, g, 150, yl - 70, alpha=255 * (1 - sit_l) * (0.75 + 0.25 * math.sin(t * 3)))
    if sit_l > 0:
        Z.mini_figure(d, 110, Z.SENTADO_CANSADO, k=0.92, y0=yl - 4, alpha=255 * sit_l, col=cl)
        Z.manta(d, 170, LB1 - 6, yl + 2, alpha=255 * sit_l)
        Z.gotas_sudor(d, 150, yl - 160, t, alpha=200 * sit_l)
    # ---------- DERECHA: wudu, lado derecho, dua, manta de luz ----------
    wud = seg(t, s2 - 0.1, s2 + 0.4) * (1 - seg(t, s3 - 0.3, s3))
    walk_r = seg(t, s3 - 0.2, s3 + 0.4); lie_r = seg(t, s3 + 0.4, s3 + 1.1)
    up_r = seg(t, t30 + 0.6, t30 + 1.4)
    if walk_r <= 0:
        pr = Z.lerp_pose(P["stand"], LAVA, wud)
        figure(d, FR0, pr, col=tuple(int(lerp(a, b, 0.3 * seg(t, s2 + 0.6, s2 + 1.4))) for a, b in zip(CREAM, (205, 255, 250))))
        jarra_wudu(d, g, FR0 + 150, GY - 290, -0.8 * wud, t, pour=seg(t, s2 + 0.2, s2 + 0.5), alpha=255 * wud)
    elif up_r <= 0:
        if lie_r <= 0:
            figure(d, lerp(FR0, RB0 + 15, walk_r), Z.walk_pose(t * 7, amp=walk_r * (1 - walk_r) * 4) if walk_r < 1 else P["stand"])
        else:
            Z.tumbar(d, RB0 + 15, lie_r, yr, lado=1)
    else:
        xr = lerp(RB0 - 20, 600, seg(t, t30 + 0.6, t30 + 1.4))
        figure(d, xr, Z.lerp_pose(P["stand"], P["joy"], seg(t, t30 + 1.4, t30 + 2.0) * (1 - seg(t, tfin - 0.6, tfin))),
               col=(205, 255, 250))
    # la dua sube en luz y baja como manta
    palabras_suben(d, g, "«ME ENTREGO A TI»", 800, yr - 150, seg(t, s4 + 0.5, s4 + 1.9) * (1 - seg(t, s4 + 2.2, s4 + 2.6)), t, size=30)
    mk = seg(t, s4 + 2.0, s4 + 2.9) * (1 - up_r)
    manta_luz(d, g, RB0 + 20, RB1 - 100, yr, mk, t)
    zz = seg(t, t10 - 0.2, t10 + 0.3) * (1 - seg(t, t30 + 0.3, t30 + 0.6))
    if zz > 0: Z.zzz(d, 900, yr - 100, t, alpha=220 * zz)
    if up_r > 0: Z.capas_luz(d, g, lerp(RB0 - 20, 600, up_r), GY - 160, 95, 175, 1.0 * (1 - seg(t, tfin, tfin + 1.0)), t, brillo=0.6)
    # estrellas: «muere en la fitra», su noche queda en luz
    for i in range(6):
        t0 = thad + 1.2 + 0.3 * i
        if t > t0 and t < t30 + 1.5: Z.estrella_sube(d, g, t, t0, 760 + 25 * i, yr - 30, *STARS_F[i], dur=1.8, r=10)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    la = min(255, la)
    if la > 0: Z.labels(d, t, la, "CON EL MÓVIL", "LADO DERECHO", t10, t30, 44, lx=LXC + 10, rx=RXC - 40)
    if t < s1:                                                       # gancho en grande desde el primer fotograma
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ DUERME", W / 2, 520, 44, al); spaced(d, "SOBRE EL LADO DERECHO?", W / 2, 590, 40, al)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO SE TIRA CON EL MÓVIL"), (s2, s3 - 0.1, "EL OTRO HACE EL WUDU"),
                  (s3, s4 - 0.1, "SE TUMBA SOBRE SU LADO DERECHO"), (s4, t10 - 0.1, "«OH ALLAH, ME ENTREGO A TI»"),
                  (t10, tq - 0.1, "UNO, SOMBRAS. EL OTRO, CUBIERTO DE LUZ"),
                  (t30, tfin - 0.1, "UNO SE LEVANTA AGOTADO. EL OTRO, EN PAZ")])
    if tq <= t < thad - 0.05:                                         # pregunta de tensión en dos líneas grandes
        al = 255 * seg(t, tq, tq + 0.3) * (1 - seg(t, thad - 0.35, thad - 0.05)); sc = 1 + 0.05 * math.sin((t - tq) * 6)
        spaced(d, "¿Y SI ESTA NOCHE", W / 2, 530, int(50 * sc), al); spaced(d, "FUERA LA ÚLTIMA?", W / 2, 600, int(50 * sc), al)
    Z.fuente(d, t, thad, t30, ["«HAZ EL WUDU, TÚMBATE", "SOBRE TU LADO DERECHO…", "Y SI MUERES ESA NOCHE,", "MUERES EN LA FITRA»"], "SAHIH AL-BUJARI 247")
    Z.final(d, t, tfin, "LA ÚLTIMA PALABRA DEL DÍA…", "QUE SEA PARA ALLAH.", task, "¿CUÁL ES TU ÚLTIMA PALABRA", "ANTES DE DORMIR?")
    return Z.finish(base, fg, glow, bright, over=over, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
