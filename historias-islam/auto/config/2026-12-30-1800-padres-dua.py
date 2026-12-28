# Estilo Noche · SE OLVIDA vs HACE DUA · "¿Sabes qué frase te pide el Corán… decir por tus padres?"
# Fuente: Corán 17:24 (sura Al-Isra) — «y di: Señor mío, ten misericordia de ellos como ellos me criaron cuando era pequeño»
# (rabbi irhamhuma kama rabbayani saghira). Comprobado en quran.com.
# EXPLORAR (miércoles 30 dic, 18:00): PROTECCIÓN DE LA FAMILIA con la dua en pantalla (nietos 1.208 IG y 24 guardados; tres suras
# 1.323 IG y 25 guardados). Variante nueva: la línea de tiempo va en AÑOS (HOY → 20 AÑOS → 40 AÑOS) y los papeles se invierten.
# HOY: dos padres acunan a su bebé. 20 AÑOS: los hijos ya son adultos; uno se va con el móvil y su padre espera una llamada
# («¿LLAMARÁ HOY?») mientras se abre una grieta entre los dos; el otro coge a su padre de la mano. 40 AÑOS: los padres, muy mayores
# y encorvados con bastón. «¿QUIÉN LES CARGA AHORA?» → la aleya: el hijo levanta las manos, su dua sube en luz y se convierte en
# unos brazos de luz que acunan a su padre, como él le acunó; arriba, un recuerdo con el padre cargando al bebé. Dua en pantalla.
# Objetos nuevos (también en piezas.py): bebe_brazos, brazos_luz, recuerdo_acuna; poses ACUNA, ANCIANO, DA_MANO, TOMA_MANO.
# Uso: python3 2026-12-30-1800-padres-dua.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué frase te pide el Corán… decir por tus padres?",
         "Hoy. Dos padres cargan a sus hijos en brazos.",
         "Sin pedir nada a cambio.",
         "Veinte años después. Uno ya ni llama.",
         "El otro le coge de la mano.",
         "Cuarenta años. Ya casi no pueden andar.",
         "¿Quién les carga ahora?",
         "El Corán dice: di: Señor mío, ten misericordia de ellos… como ellos me criaron cuando era pequeño.",
         "Te cargaron en brazos… cárgalos tú en tu dua.",
         "¿Y tú? ¿Hoy has pedido por tus padres? Guárdalo."]
PAUSAS = [0.3, 0.3, 0.35, 0.3, 0.4, 0.3, 1.25, 0.6, 0.5, 1.4]
def SFX(s): return [dict(t=s[3] + 0.1, f=440, dur=2.0, v=0.05), dict(t=s[5] + 0.1, f=440, dur=2.0, v=0.05),
                    dict(t=s[7] + 0.3, f=660, dur=2.0, v=0.06), dict(t=s[7] + 3.2, f=990, dur=1.8, v=0.05),
                    dict(t=s[8] + 0.1, f=1320, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-30-1800-padres-dua.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, t20, s4, t40, tq, th, tfin, task = starts
print("DUR", DUR, starts)

FL, SL = 330, 140          # padre e hijo de la izquierda
FR, SR = 810, 620          # padre e hijo de la derecha
TEAL_L = (150, 245, 238)
GRIS = (122, 120, 134)
DIAS = ("HOY", "20 AÑOS", "40 AÑOS")

# ---------------- poses ----------------
ACUNA = dict(P["stand"]); ACUNA.update(head=(8, -296), le=(-6, -204), lh=(40, -190), re=(30, -206), rh=(70, -214))   # acuna un bebé delante (en x+52, GY-205)
ANCIANO = dict(P["stand"]); ANCIANO.update(head=(30, -258), neck=(22, -224), hip=(0, -120), le=(10, -176), lh=(24, -126), re=(44, -178), rh=(60, -132),
                                           lk=(-6, -58), rk=(16, -58))                                         # muy encorvado (mano derecha en el bastón)
DA_MANO = dict(P["stand"]); DA_MANO.update(re=(36, -200), rh=(70, -160))                                     # hijo: alarga la mano derecha hacia abajo
TOMA_MANO = dict(Z.MAYOR); TOMA_MANO.update(le=(-30, -196), lh=(-64, -160))                                   # padre (mira a la izquierda en espejo)
SOSTIENE = dict(P["stand"]); SOSTIENE.update(head=(10, -294), re=(44, -212), rh=(96, -226), le=(30, -196), lh=(70, -170))  # sostiene al mayor (brazo por la espalda)

def edad_padre(t):
    """0 = joven (hoy), 1 = 20 años (mayor), 2 = 40 años (anciano)."""
    return seg(t, t20, t20 + 1.0) + seg(t, t40, t40 + 1.0)

# ---------------- objetos nuevos ----------------
def bebe_brazos(d, g, x, y, t, alpha=255, lado=1, col=CREAM):
    """Bebé envuelto en una mantita, tumbado en brazos (centro x, y). lado 1: cabeza a la derecha. Respira y se mece."""
    if alpha <= 0: return
    a = int(alpha); yy = y + 2 * math.sin(t * 2.2)
    d.rounded_rectangle([(x - 40) * S, (yy - 17) * S, (x + 26) * S, (yy + 17) * S], radius=17 * S, fill=(70, 84, 98, a), outline=col + (a,), width=int(4 * S))
    hx = x + 30 * lado if lado > 0 else x - 44
    if lado < 0:
        d.rounded_rectangle([(x - 26) * S, (yy - 17) * S, (x + 40) * S, (yy + 17) * S], radius=17 * S, fill=(70, 84, 98, a), outline=col + (a,), width=int(4 * S))
        hx = x - 34
    d.ellipse([(hx - 20) * S, (yy - 24) * S, (hx + 20) * S, (yy + 16) * S], fill=col + (a,))
    g.ellipse([x - 70, yy - 60, x + 70, yy + 60], fill=(250, 220, 170, int(60 * alpha / 255)))

def brazos_luz(d, g, x, k, t, alpha=255, col=(140, 245, 238), y_top=GY - 330):
    """Dos brazos de luz que bajan del cielo y acunan a una figura en x (como se acuna a un bebé). k 0..1."""
    if k <= 0 or alpha <= 0: return
    a = int(alpha * min(1, k * 2)); res = 0.9 + 0.1 * math.sin(t * 2)
    for lado in (-1, 1):
        pts = []
        for i in range(19):
            u = i / 18 * k                                     # de arriba (hombro de luz) hacia abajo, rodeándole
            th_ = math.radians(-35 + 125 * u)                  # cuna: bajan por los lados y se cierran por debajo
            px = x + lado * 105 * res * math.cos(th_); py = GY - 150 + 150 * math.sin(th_)
            pts.append((px, py))
        d.line([(p[0] * S, p[1] * S) for p in pts], fill=col + (a,), width=int(10 * S), joint="curve")
        if len(pts) > 1:
            ex, ey = pts[-1]; d.ellipse([(ex - 10) * S, (ey - 10) * S, (ex + 10) * S, (ey + 10) * S], fill=col + (a,))
        for p in pts[::3]: g.ellipse([p[0] - 34, p[1] - 34, p[0] + 34, p[1] + 34], fill=col + (int(80 * a / 255),))
    g.ellipse([x - 170, GY - 360, x + 170, GY + 20], fill=(80, 230, 225, int(70 * k * alpha / 255)))

def recuerdo_acuna(d, g, x, y, k, t, r=78, alpha=255, col=(150, 245, 238)):
    """Recuerdo en una burbuja de luz: un padre pequeñito acunando a su bebé. k 0..1 aparece."""
    if k <= 0 or alpha <= 0: return
    a = int(alpha * k); rr = r * (0.5 + 0.5 * k)
    d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=(16, 46, 54, a), outline=col + (a,), width=int(5 * S))
    g.ellipse([x - rr - 30, y - rr - 30, x + rr + 30, y + rr + 30], fill=col + (int(70 * a / 255),))
    kk = 0.36 * rr / r; base_y = y + rr * 0.72
    Z.mini_figure(d, x - 10, ACUNA, k=kk, col=col, alpha=a, y0=base_y)
    bx, by = x - 10 + 52 * kk, base_y - 205 * kk
    d.rounded_rectangle([(bx - 20) * S, (by - 9) * S, (bx + 12) * S, (by + 9) * S], radius=9 * S, fill=col + (a,))
    d.ellipse([(bx + 10) * S, (by - 12) * S, (bx + 26) * S, (by + 4) * S], fill=col + (a,))

def figura(d, x, p, k=1.0, col=CREAM, alpha=255):
    Z.mini_figure(d, x, p, k=k, col=col, alpha=alpha)

# ---------------- línea de tiempo ----------------
def frame(t):
    luz = seg(t, th + 0.4, th + 2.4)
    bright = 0.04 + 0.06 * seg(t, s1, s2 + 1) * (1 - seg(t, t20, t20 + 1)) + 0.34 * luz
    base, fg, d, glow, g = Z.base_frame(t, bright)
    e = edad_padre(t)
    crece = seg(t, t20 - 0.1, t20 + 0.9)            # el bebé se hace adulto
    # ---------- bajo el suelo ----------
    Z.grietas(d, (FL + SL) / 2, 0.5 * seg(t, t20 + 1.2, s4) + 0.5 * seg(t, t40, tq), seed=7, col=(120, 110, 130))
    Z.roots(d, 0.25 * seg(t, s4, s4 + 1.5) + 0.2 * seg(t, t40, tq) + 0.55 * seg(t, th + 0.5, th + 3.5), x0=(SR + FR) / 2,
            col=tuple(int(lerp(a, b, luz)) for a, b in zip(CREAM, TEAL_L)))
    # ---------- IZQUIERDA ----------
    grisL = 0.35 * seg(t, t20 + 1.0, s4) + 0.25 * seg(t, t40, t40 + 1.2)
    colFL = tuple(int(lerp(a, b, grisL)) for a, b in zip(CREAM, GRIS))
    if e < 1: pFL = Z.lerp_pose(ACUNA, Z.MAYOR, e)
    else: pFL = Z.lerp_pose(Z.MAYOR, ANCIANO, e - 1)
    kFL = 1 - 0.07 * min(e, 2) / 2 * 2 * 0.5
    temb = (2 * seg(t, t40, t40 + 1)) * math.sin(t * 30)
    figura(d, FL + temb, pFL, k=kFL, col=colFL)
    if e > 0.3:                                       # bastón
        hx = FL + temb + pFL["rh"][0] * kFL; hy = GY + pFL["rh"][1] * kFL
        Z.baston(d, hx, hy, 0.08 - 0.12 * min(1, e - 1 if e > 1 else 0), largo=int(lerp(160, 140, max(0, e - 1))) * 1, alpha=255 * seg(e, 0.3, 0.8), col=colFL)
    if crece < 1:
        bebe_brazos(d, g, FL + 52 + 30 * e, GY - 202, t, alpha=255 * (1 - crece), lado=1)
    if crece > 0:                                     # hijo adulto que se va con el móvil
        va = seg(t, t20 + 0.2, t20 + 2.0)
        xs = lerp(FL + 50, SL, va)
        ps = Z.walk_pose(t * 7, amp=0.8) if 0 < va < 1 else Z.espejo(Z.PHONE)
        ps = Z.espejo(ps) if 0 < va < 1 else ps
        figura(d, xs, ps, k=lerp(0.5, 1.0, crece), col=(205, 205, 210), alpha=255 * crece)
        if va >= 1: Z.movil(d, g, xs - 34, GY - 272, alpha=230)
    # el padre espera la llamada
    esp = seg(t, t20 + 1.6, t20 + 2.0) * (1 - seg(t, tq - 0.2, tq + 0.2))
    Z.pensamiento(d, FL + 70, GY - 470, "¿LLAMARÁ HOY?", alpha=255 * esp, size=26, hacia=(FL + 30, GY - 300))
    # ---------- DERECHA ----------
    colFR = tuple(int(lerp(a, b, 0.4 * luz)) for a, b in zip(CREAM, (215, 255, 250)))
    if e < 1: pFR = Z.lerp_pose(ACUNA, TOMA_MANO, e)
    else: pFR = Z.lerp_pose(TOMA_MANO, ANCIANO, e - 1)
    if luz > 0: pFR = Z.lerp_pose(pFR, dict(ANCIANO, head=(24, -270), neck=(18, -232)), luz)
    pFRm = Z.espejo(pFR)
    xfr = FR - 40 * min(1, e) * 0 + 0
    figura(d, xfr, pFRm, k=kFL, col=colFR)
    if e > 0.3:
        hx = xfr + pFRm["rh"][0] * kFL if e > 1 else xfr + pFRm["rh"][0] * kFL
        hy = GY + pFRm["rh"][1] * kFL
        Z.baston(d, hx, hy, -0.08, largo=150, alpha=255 * seg(e, 0.3, 0.8), col=colFR)
    if crece < 1:
        bebe_brazos(d, g, FR - 52, GY - 202, t, alpha=255 * (1 - crece), lado=-1)
    if crece > 0:
        llega = seg(t, t20 + 0.2, t20 + 1.4)
        xs = lerp(FR - 50, SR, llega)
        if t < s4: ps = Z.lerp_pose(P["stand"], DA_MANO, 0.0)
        elif t < t40 + 0.6: ps = Z.lerp_pose(P["stand"], DA_MANO, seg(t, s4, s4 + 0.6))
        elif t < th + 0.2: ps = Z.lerp_pose(DA_MANO, SOSTIENE, seg(t, t40 + 0.6, t40 + 1.4))
        else: ps = Z.lerp_pose(SOSTIENE, Z.espejo(Z.DUA) if False else Z.DUA, seg(t, th + 0.2, th + 0.8))
        colS = tuple(int(lerp(a, b, 0.5 * luz)) for a, b in zip(CREAM, (205, 255, 250)))
        figura(d, xs, ps, k=lerp(0.5, 1.0, crece), col=colS, alpha=255 * crece)
        if t > s4 and t < th + 0.4:
            g.ellipse([SR + 40, GY - 200, SR + 110, GY - 130], fill=(250, 220, 170, int(90 * seg(t, s4 + 0.4, s4 + 1.0) * (1 - seg(t, th, th + 0.4)))))
    # la dua sube y se convierte en brazos de luz
    Z.palabras_suben(d, g, "«RABBI IRHAMHUMA»", SR + 20, GY - 380, seg(t, th + 0.8, th + 3.0) * (1 - seg(t, th + 3.2, th + 3.8)), t, size=26)
    brazos_luz(d, g, xfr - 6, seg(t, th + 3.2, th + 5.0), t)
    recuerdo_acuna(d, g, xfr - 20, GY - 465, seg(t, th + 4.0, th + 5.0) * (1 - seg(t, tfin - 0.6, tfin - 0.1)), t)
    if luz > 0: Z.haz_estrella(g, W / 2, 190, SR - 120, FR + 120, t, alpha=170 * luz)
    # corazones de los padres (hoy)
    for i, (x0, ph) in enumerate(((FL + 60, 0.0), (FR - 60, 0.6))):
        u = ((t + ph) % 2.4) / 2.4
        al = 200 * seg(t, s2 - 0.3, s2 + 0.3) * (1 - seg(t, t20 - 0.3, t20 + 0.1)) * (1 - u)
        Z.corazon_luz(d, g, x0, GY - 270 - 90 * u, 12, alpha=al, col=(250, 225, 180))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th))
    if la > 0: Z.labels(d, t, min(255, la), "SE OLVIDA", "HACE DUA", t20, t40, 46, lx=FL - 70, rx=(SR + FR) / 2, days=DIAS)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ FRASE TE PIDE EL CORÁN", W / 2, 505, 38, al, track=0.2); spaced(d, "DECIR POR TUS PADRES?", W / 2, 565, 38, al, track=0.2)
    Z.subs(d, t, [(s1, s2 - 0.1, "TE CARGAN EN BRAZOS"), (s2, t20 - 0.1, "SIN PEDIR NADA A CAMBIO"),
                  (t20 + 0.2, s4 - 0.1, "UNO YA NI LLAMA"), (s4, t40 - 0.1, "EL OTRO LE COGE DE LA MANO"),
                  (t40, tq - 0.1, "YA CASI NO PUEDEN ANDAR")])
    Z.pregunta(d, t, tq, th - 0.05, "¿QUIÉN LES CARGA AHORA?")
    Z.fuente(d, t, th + 0.2, tfin, ["«DI: SEÑOR MÍO,", "TEN MISERICORDIA DE ELLOS", "COMO ELLOS ME CRIARON", "CUANDO ERA PEQUEÑO»"], "CORÁN 17:24", ref_t=3.0)
    Z.final(d, t, tfin, "TE CARGARON EN BRAZOS.", "CÁRGALOS EN TU DUA.", task, "¿HOY HAS PEDIDO", "POR TUS PADRES?")
    if t > tfin + 0.8:                                 # la dua en pantalla, para guardarla
        al = 255 * seg(t, tfin + 0.8, tfin + 1.4)
        yy = 735
        spaced(d, "RABBI IRHAMHUMA", W / 2, yy, 34, al, track=0.25, col=(150, 245, 238))
        spaced(d, "KAMA RABBAYANI SAGHIRA", W / 2, yy + 52, 30, al, track=0.22, col=(150, 245, 238))
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
