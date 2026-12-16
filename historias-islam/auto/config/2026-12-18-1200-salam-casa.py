# Estilo Noche · ENTRA CALLADO vs DICE SALAM · "¿Sabes por qué un musulmán saluda al entrar en casa?" (Corán 24:61 · Sahih Muslim 54)
# Apuesta segura: «lo invisible en casa y de noche» con un gesto de la sunnah y una escena cotidiana (la puerta de casa), gancho «¿Sabes por qué un musulmán…?».
# Dos casas de noche; dentro, una madre (con velo) y un niño sentados con el móvil. Dos padres vuelven del trabajo y están en la puerta.
# Izquierda: entra callado, nadie levanta la vista, cada uno con su pantalla (luz azul fría). Derecha: abre la puerta y dice
# «AS-SALAMU ALAYKUM»: una OLA DE LUZ entra por la puerta y recorre la casa, la madre se levanta y el niño corre hacia él.
# Día 10, bajo el suelo (lo que no se ve): las RAÍCES DE LA FAMILIA; en una casa se separan y se apagan, en la otra se trenzan
# en un nudo de luz. «¿QUÉ CASA TIENE MÁS BARAKA?» → Corán 24:61 → Muslim 54. Día 30: una casa fría y gris, la otra llena de luz.
# Lema «DOS PALABRAS. ENTRA LA BARAKA.». Pregunta final enlaza con el gancho (bucle).
# Objetos nuevos (también en piezas.py): ola_salam (ola de luz que entra por la puerta), raices_familia (raíces que se separan o se trenzan).
# Uso: python3 2026-12-18-1200-salam-casa.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán saluda al entrar en casa?",
         "Dos padres vuelven a casa. La misma noche.",
         "Uno entra callado. Cada uno, con su pantalla.",
         "El otro abre la puerta y dice: as salámu aláikum.",
         "Día diez. Debajo, unas raíces se separan… y otras se abrazan.",
         "¿Qué casa tiene más baraka?",
         "Allah dice en el Corán: cuando entréis en las casas, saludaos con un saludo de Allah, bendito y bueno.",
         "Y el Profeta, la paz sea con él, enseñó: si queréis amaros… difundid el salam.",
         "Día treinta. Dos palabras… y entra la baraka.",
         "¿Tú saludas al entrar en casa?"]
PAUSAS = [0.25, 0.2, 0.25, 0.3, 0.3, 1.5, 0.3, 0.3, 0.35, 1.0]
def SFX(s): return ([dict(t=s[3] + 1.5, f=1320, dur=0.9, v=0.06), dict(t=s[4] + 1.6, f=990, dur=1.0, v=0.05),
                     dict(t=s[6] + 0.2, f=660, dur=2.0, v=0.07), dict(t=s[6] + 0.35, f=990, dur=2.0, v=0.05),
                     dict(t=s[8] + 0.2, f=990, dur=1.4, v=0.05)])
GUION = os.path.join(HERE, "2026-12-18-1200-salam-casa.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.15)
s0, s1, s2, s3, t10, tq, th1, th2, t30, task = starts
tfin = t30
print("DUR", DUR, starts)

TEAL = (130, 240, 232); FRIA = (110, 150, 255)
LH0, LH1 = 90, 480                  # casa izquierda (puerta a la izquierda)
RH0, RH1 = 600, 990                 # casa derecha (puerta a la derecha)
WALL, ROOF, DOORH = 330, 120, 200
FK = 0.72

# ---------------- objetos nuevos ----------------
def ola_salam(d, g, xd, xe, u, alpha=255, alto=250, col=TEAL):
    """Ola de luz que entra por una puerta (xd) y recorre la casa hasta xe. u 0..1 avance. Arcos verticales + resplandor."""
    if u <= 0 or alpha <= 0: return
    for i in range(3):
        v = u - i * 0.14
        if v <= 0 or v >= 1.15: continue
        x = lerp(xd, xe, min(v, 1)); a = alpha * (1 - i * 0.28) * (1 - max(0, v - 0.85) / 0.3)
        if a <= 0: continue
        h = alto * (0.7 + 0.3 * math.sin(math.pi * min(v, 1)))
        sg = 1 if xe > xd else -1
        bb = [(x - 40) * S, (GY - h) * S, (x + 40) * S, GY * S]
        d.arc(bb, start=-90 if sg > 0 else 90, end=90 if sg > 0 else 270, fill=col + (int(a),), width=int(5 * S))
        g.ellipse([x - 70, GY - h - 20, x + 70, GY + 10], fill=(90, 235, 228, int(0.45 * a)))

def raices_familia(d, g, xs, cx, k, unidas, t, alpha=255, prof=330, seed=4, col=CREAM, col_luz=TEAL):
    """Raíces que bajan desde los pies de cada miembro de la familia. unidas 1 = se trenzan hacia un nudo de luz en (cx, GY+prof);
    unidas 0 = se separan hacia fuera y se apagan. k 0..1 cuánto han crecido."""
    if k <= 0 or alpha <= 0: return
    rnd = random.Random(seed)
    c = tuple(int(lerp(a, b, unidas)) for a, b in zip(col, col_luz))
    for j, x in enumerate(xs):
        tx = lerp(x + (x - cx) * 0.9 + (j - 1) * 40, cx + (j - 1) * 12, unidas)
        ty = GY + prof * lerp(0.85, 1.0, unidas)
        pts = []
        for i in range(7):
            u = i / 6
            wob = 22 * math.sin(u * 5 + j * 2.1 + 0.6 * t) * (1 - u * 0.5) * lerp(0.4, 1.0, unidas)
            pts.append((lerp(x, tx, u * u * (3 - 2 * u)) + wob, lerp(GY + 6, ty, u)))
        sp = Z.spline(pts, 8); n = max(2, int(len(sp) * k))
        w = int(lerp(5, 6, unidas) * S)
        d.line([(a * S, b * S) for a, b in sp[:n]], fill=c + (int(alpha),), width=w, joint="curve")
        for m in range(4):                                     # ramitas
            idx = int(len(sp) * (0.25 + 0.18 * m))
            if idx >= n: break
            bx, by = sp[idx]; ang = rnd.uniform(0.5, 1.2) * (1 if m % 2 else -1)
            L = rnd.uniform(26, 50) * min(1, (n - idx) / 8)
            d.line([(bx * S, by * S), ((bx + math.sin(ang) * L) * S, (by + math.cos(ang) * L * 0.8) * S)], fill=c + (int(alpha * 0.85),), width=int(3 * S))
        if unidas > 0.3:
            for a, b in sp[:n:5]: g.ellipse([a - 14, b - 14, a + 14, b + 14], fill=(90, 235, 228, int(alpha * 0.3 * unidas)))
    if unidas > 0.5 and k > 0.9:
        r = 16 + 4 * math.sin(t * 3); a = alpha * (unidas - 0.5) * 2 * (k - 0.9) * 10
        d.ellipse([(cx - r) * S, (GY + prof - r) * S, (cx + r) * S, (GY + prof + r) * S], fill=(220, 255, 250, int(min(255, a))))
        g.ellipse([cx - 80, GY + prof - 80, cx + 80, GY + prof + 80], fill=(90, 235, 228, int(min(255, a) * 0.6)))

def pantalla(d, g, x, y, alpha=255, k=0.7):
    """Móvil pequeño en la mano de una figura sentada (luz azul fría hacia la cara)."""
    if alpha <= 0: return
    a = int(alpha)
    d.rounded_rectangle([(x - 10 * k) * S, (y - 17 * k) * S, (x + 10 * k) * S, (y + 17 * k) * S], radius=int(3 * S), fill=(150, 190, 255, a), outline=CREAM + (a,), width=int(2 * S))
    g.ellipse([x - 55, y - 70, x + 45, y + 30], fill=FRIA + (int(100 * alpha / 255),))

def sentada(d, x, p, k, madre=False, alpha=255, gris=0.0):
    c = tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, (120, 118, 128)))
    Z.mini_figure(d, x, p, k=k, col=c, alpha=alpha)
    if madre: Z.velo(d, x, p, k=k, col=c, alpha=alpha)

# posiciones dentro de las casas
LM, LN = 300, 400                 # madre y niño (izquierda), miran a la derecha, de espaldas a la puerta
RM, RN = 690, 800                 # madre y niño (derecha), miran a la puerta (derecha)

def frame(t):
    bright = 0.04 + 0.05 * seg(t, s3 + 1.4, s3 + 3) + 0.42 * seg(t, th1, th1 + 2.5) + 0.35 * seg(t, t30, t30 + 2.0)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    over, do = Z.new_layer()
    Z.luna(d, g, 905, 640, alpha=190 * (1 - seg(t, th1, th1 + 1.5)))
    gris_l = 0.25 * seg(t, t10, t10 + 1.5) + 0.45 * seg(t, t30, t30 + 1.5)
    # ---------- bajo el suelo: raíces de cada familia (día 10) ----------
    kr = 0.35 * seg(t, s3 + 1.6, s3 + 3.0) + 0.65 * seg(t, t10 + 0.2, t10 + 2.4)
    Z_lx = [160, LM, LN]; Z_rx = [RM, RN, 930]
    raices_familia(d, g, Z_lx, (LH0 + LH1) / 2, kr, 0.0, t, alpha=235 * (1 - 0.5 * gris_l), col=tuple(int(lerp(a, b, gris_l)) for a, b in zip(CREAM, (110, 106, 118))), seed=3)
    raices_familia(d, g, Z_rx, (RH0 + RH1) / 2, kr, seg(t, t10 + 0.6, t10 + 2.6), t, seed=8)
    # ---------- casa izquierda: entra callado ----------
    open_l = seg(t, s1 + 0.2, s1 + 0.9) * (1 - seg(t, s2 + 0.8, s2 + 1.4))
    Z.casa(d, LH0, LH1, wall_h=WALL, roof_h=ROOF, door=("l", DOORH), door_open=open_l, col=tuple(int(lerp(a, b, gris_l)) for a, b in zip(CREAM, (130, 126, 136))))
    Z.ventana(d, g, 385, GY - 250, 0.0, w=56, h=56)
    # padre izquierdo: fuera → entra → se sienta con su móvil
    wk = seg(t, s1 + 0.6, s2 + 0.6)
    xl = lerp(40, 175, wk)
    if t < s1 + 0.6: pl = P["stand"]
    elif t < s2 + 0.6: pl = Z.walk_pose(t * 8, amp=0.9)
    else: pl = Z.lerp_pose(P["stand"], Z.VE_TELE, seg(t, s2 + 0.8, s2 + 1.5))
    sentada(d, xl, pl, FK, gris=gris_l)
    sentada(d, LM, Z.VE_TELE, FK, madre=True, gris=gris_l)
    sentada(d, LN, Z.VE_TELE, 0.5, gris=gris_l)
    pa = 255 * (1 - 0.3 * seg(t, t30, t30 + 2))
    pantalla(d, g, LM + 58 * FK, GY - 62 * FK, alpha=pa)
    pantalla(d, g, LN + 58 * 0.5, GY - 62 * 0.5, alpha=pa, k=0.55)
    pantalla(d, g, xl + 58 * FK, GY - 62 * FK, alpha=pa * seg(t, s2 + 1.2, s2 + 1.7))
    if t > t10 + 0.5:                                           # frío: rayitas grises separándoles
        al = 160 * seg(t, t10 + 0.5, t10 + 1.5)
        for xg in ((xl + LM) / 2 + 10, (LM + LN) / 2 + 12):
            d.line([(xg * S, (GY - 150) * S), (xg * S, (GY - 20) * S)], fill=(120, 130, 160, int(al)), width=int(3 * S))
    # ---------- casa derecha: dice salam ----------
    open_r = seg(t, s3 - 0.4, s3 + 0.3)
    Z.casa(d, RH0, RH1, wall_h=WALL, roof_h=ROOF, door=("r", DOORH), door_open=open_r * (1 - seg(t, s3 + 2.6, s3 + 3.2)))
    luz = 0.45 * seg(t, s3 + 1.4, s3 + 2.6) + 0.25 * seg(t, t10 + 0.8, t10 + 2.2) + 0.3 * seg(t, t30, t30 + 1.5)
    Z.ventana(d, g, 835, GY - 268, 0.3 + 0.7 * luz, w=56, h=56)
    if luz > 0:
        g.rectangle([RH0 + 10, GY - WALL + 10, RH1 - 10, GY - 6], fill=(250, 215, 140, int(55 * luz)))
    ola_salam(d, g, RH1, RH0 + 30, seg(t, s3 + 1.2, s3 + 3.0))
    if t > th1: ola_salam(d, g, RH1, RH0 + 30, seg(t, th1 + 1.0, th1 + 2.8), alpha=210)
    if t > t30: ola_salam(d, g, RH1, RH0 + 30, seg(t, t30 + 0.2, t30 + 2.0), alpha=200)
    if th2 + 1.2 < t < t30 + 3:                                 # corazoncitos que suben de la familia unida
        for i, (hx, t0) in enumerate(((RM, th2 + 1.2), (860, th2 + 1.8), (925, th2 + 2.4))):
            u = ((t - t0) / 2.2) % 1 if t > t0 else -1
            if u >= 0: Z.corazon_luz(d, g, hx + 10 * math.sin(t * 2 + i), GY - 250 - 120 * u, 11, alpha=230 * math.sin(math.pi * u))
    # padre derecho: en la puerta (fuera) → dice salam → entra
    wr = seg(t, s3 + 1.6, s3 + 2.8)
    xr = lerp(1045, 925, wr)
    if t < s3 + 1.6: pr = Z.espejo(Z.SALUDA) if s3 + 0.3 < t else P["stand"]
    elif t < s3 + 2.8: pr = Z.espejo(Z.walk_pose(t * 8, amp=0.9))
    elif t < t30: pr = Z.espejo(Z.lerp_pose(P["stand"], P["hug"], 0.0))
    else: pr = P["joy"]
    sentada(d, xr, pr, FK)
    # madre: sentada con el móvil → se levanta y saluda
    up = seg(t, s3 + 1.8, s3 + 2.6)
    pm = Z.lerp_pose(Z.VE_TELE, Z.SALUDA, up)
    if t > t30: pm = Z.lerp_pose(Z.SALUDA, P["joy"], seg(t, t30, t30 + 0.6))
    sentada(d, RM, pm, FK, madre=True)
    pantalla(d, g, RM + 58 * FK, GY - 62 * FK, alpha=255 * (1 - up))
    # niño: sentado con el móvil → corre hacia su padre
    run = seg(t, s3 + 2.0, s3 + 3.0)
    if t < s3 + 2.0:
        sentada(d, RN, Z.VE_TELE, 0.5); pantalla(d, g, RN + 58 * 0.5, GY - 62 * 0.5, k=0.55)
    else:
        Z.nino(d, lerp(RN, 860, run), t, k=0.5, andar=1.0 * (1 - seg(t, s3 + 2.9, s3 + 3.1)), salta=seg(t, s3 + 3.0, s3 + 3.4) * (1 - seg(t, t10, t10 + 0.5)) + seg(t, t30, t30 + 0.5))
    if t > t10 + 1.6:                                           # corazones de luz unidos por un lazo
        lk = seg(t, t10 + 1.6, t10 + 2.6)
        Z.lazo(d, g, RM, GY - 200 * FK - 20, xr - 10, GY - 200 * FK - 20, lk, t, alto=70)
    if t > t30:
        Z.destellos(d, g, (RH0 + RH1) / 2, GY - 380, GY - 40, t, seg(t, t30, t30 + 1.0), seed=8, col=(170, 250, 240))
    # bocadillos
    if s3 + 0.3 < t < s3 + 2.6:
        Z.bocadillo(d, 720, GY - WALL - ROOF - 70, "AS-SALAMU ALAYKUM", alpha=255 * seg(t, s3 + 0.3, s3 + 0.6) * (1 - seg(t, s3 + 2.3, s3 + 2.6)), size=25, cola=1)
    if s3 + 2.5 < t < t10 + 0.2:
        Z.bocadillo(d, 560, GY - WALL - ROOF - 70, "WA ALAYKUM AS-SALAM", alpha=255 * seg(t, s3 + 2.5, s3 + 2.8) * (1 - seg(t, t10 - 0.1, t10 + 0.2)), size=23, cola=1)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th1 - 0.4, th1)) + 255 * seg(t, t30, t30 + 0.4) * (1 - seg(t, tfin - 0.01, tfin))
    if t < th1: Z.labels(d, t, la, "CALLADO", "«SALAM»", t10, t30, 50, lx=285, rx=795)
    Z.subs(d, t, [(s1, s2 - 0.1, "DOS PADRES VUELVEN A CASA"), (s2, s3 - 0.1, "UNO ENTRA CALLADO"),
                  (s3, t10 - 0.1, "EL OTRO DICE: «AS-SALAMU ALAYKUM»"),
                  (t10, tq - 0.1, "UNAS RAÍCES SE SEPARAN… OTRAS SE ABRAZAN")])
    if t < s1:                                                       # gancho en grande desde el primer fotograma
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ SALUDA", W / 2, 520, 48, al); spaced(d, "AL ENTRAR EN CASA?", W / 2, 590, 48, al)
    Z.pregunta(d, t, tq, th1 - 0.1, "¿CUÁL TIENE MÁS BARAKA?")
    Z.fuente(d, t, th1, th2, ["«CUANDO ENTRÉIS", "EN LAS CASAS, SALUDAOS", "CON UN SALUDO DE ALLAH,", "BENDITO Y BUENO»"], "CORÁN 24:61")
    Z.fuente(d, t, th2, t30, ["«DIFUNDID EL SALAM", "ENTRE VOSOTROS»", "…Y OS AMARÉIS"], "SAHIH MUSLIM 54")
    Z.final(d, t, tfin, "DOS PALABRAS.", "ENTRA LA BARAKA.", task, "¿TÚ SALUDAS", "AL ENTRAR EN CASA?")
    return Z.finish(base, fg, glow, bright, over=over)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
