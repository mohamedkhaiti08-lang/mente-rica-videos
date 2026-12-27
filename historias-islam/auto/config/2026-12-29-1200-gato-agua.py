# Estilo Noche · LO ECHA vs LE DA DE BEBER · "¿Sabes por qué un musulmán… deja que el gato beba de su agua?"
# Fuente: Sunan Abi Dawud 75 (hasan sahih) — Abu Qatada inclinó el recipiente del wudu para que bebiera un gato y dijo que el
# Profeta (la paz sea con él) enseñó: «no es impuro; es de los que andan a vuestro alrededor». Comprobado en sunnah.com / ihadis.
# EXPLORAR (martes 29 dic, 12:00): ANIMALES con el gancho «¿Sabes por qué un musulmán…?» (no como relato: los relatos de animales
# cayeron en IG — cueva 135, abubilla 147 — y los gestos con animales en 2ª persona aguantaron: perro y pozo 1.250, polluelos 1.245).
# Vídeo corto (≈28 s) con el giro antes del segundo 15.
# Noche, dos con su jarra del wudu. Llega un gato: uno lo echa («¡FUERA!») y el gato huye hacia el otro, que se agacha, inclina
# la jarra y le deja beber. Día 10: el gato ya solo va con él; desde lejos, al primero solo le miran dos ojos en la oscuridad.
# «¿SE HA ENSUCIADO EL AGUA?» → el hadiz: el gato trota a su alrededor dejando huellas de luz. Día 30: el primero se agacha y
# le pone un cuenco de agua; el gato va y bebe.
# Objetos nuevos (también en piezas.py): huella_gato, ojos_noche, gato_trota (gato que anda/trota sin el estirón de la carrera).
# Uso: python3 2026-12-29-1200-gato-agua.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced, star8

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán… deja que el gato beba de su agua?",
         "Uno va a hacer el wudu. Llega un gato… ¡fuera, sucio!",
         "El otro inclina la jarra… y le deja beber.",
         "Día diez. El gato ya no se acerca al primero.",
         "¿Se ha ensuciado el agua?",
         "Un compañero del Profeta hizo lo mismo. Y explicó: el Profeta, la paz sea con él, dijo que el gato no es impuro.",
         "Es de los que andan a vuestro alrededor.",
         "Día treinta. El primero… le pone un cuenco de agua.",
         "¿Y tú? ¿Le dejarías beber de tu vaso?"]
PAUSAS = [0.3, 0.3, 0.35, 0.35, 1.1, 0.3, 0.4, 0.4, 1.1]
def SFX(s): return [dict(t=s[2] + 1.2, f=1320, dur=0.9, v=0.045), dict(t=s[5] + 0.1, f=660, dur=2.0, v=0.07),
                    dict(t=s[5] + 0.25, f=990, dur=2.0, v=0.05), dict(t=s[6] + 0.4, f=1320, dur=0.8, v=0.04),
                    dict(t=s[7] + 2.0, f=990, dur=1.6, v=0.05)]
GUION = os.path.join(HERE, "2026-12-29-1200-gato-agua.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.12)
s0, s1, s2, t10, tq, th, th2, t30, task = starts
tfin = t30 + 0.4
print("DUR", DUR, starts)

XL, XR = 250, 820
TEAL_L = (150, 245, 238)
GRIS = (128, 126, 138)
AGACHA_L = Z.AGACHADO                     # mira a la derecha, manos en x+105 junto al suelo
AGACHA_R = Z.espejo(Z.AGACHADO)           # mira a la izquierda, manos en x-105
INCLINA_R = dict(AGACHA_R); INCLINA_R.update(le=(-58, -150), lh=(-98, -124), re=(-68, -146), rh=(-108, -120))   # agachado, sostiene la jarra a media altura
JARRA_MANO = dict(Z.LLEVA)                # de pie con la jarra delante (manos x+74, GY-180)

# ---------------- objetos nuevos ----------------
def huella_gato(d, g, x, y, a, k=1.0, col=TEAL_L):
    """Huella de gato (almohadilla + 4 dedos) de luz, vista un poco de frente, justo bajo la línea del suelo."""
    if a <= 0: return
    A = int(a)
    d.ellipse([(x - 11 * k) * S, (y - 6 * k) * S, (x + 11 * k) * S, (y + 8 * k) * S], fill=col + (A,))
    for dx, dy in ((-13, -10), (-5, -14), (5, -14), (13, -10)):
        d.ellipse([(x + dx * k - 4 * k) * S, (y + dy * k - 4 * k) * S, (x + dx * k + 4 * k) * S, (y + dy * k + 4 * k) * S], fill=col + (A,))
    g.ellipse([x - 26, y - 22, x + 26, y + 16], fill=(110, 240, 232, int(0.5 * a)))

def ojos_noche(d, g, x, y, a, t, col=(200, 245, 170)):
    """Dos ojos de gato que brillan en la oscuridad y parpadean."""
    if a <= 0: return
    blink = 1.0 - 0.9 * max(0.0, 1 - abs(((t * 0.45) % 1) - 0.5) * 30)
    for sx in (-20, 20):
        ry = 9 * blink
        d.ellipse([(x + sx - 10) * S, (y - ry) * S, (x + sx + 10) * S, (y + ry) * S], fill=col + (int(a),))
        d.line([((x + sx) * S, (y - ry) * S), ((x + sx) * S, (y + ry) * S)], fill=(20, 24, 20, int(a)), width=int(3 * S))
    g.ellipse([x - 40, y - 22, x + 40, y + 22], fill=(180, 240, 160, int(0.35 * a)))

def gato_trota(d, x, k, t, alpha=255, lado=1, col=CREAM, fondo=(24, 30, 38)):
    """Gato andando a paso suave (cuerpo horizontal, patas que alternan, cola alta)."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,); w = max(3, 8 * k) * S
    X = lambda px: (x + lado * px * k) * S
    Y = lambda py: (GY + py * k) * S
    L = lambda pts, ww=w: d.line([(X(p), Y(q)) for p, q in pts], fill=c, width=int(ww), joint="curve")
    f = math.sin(t * 9)
    box = sorted([X(-44), X(40)]); d.rounded_rectangle([box[0], Y(-74), box[1], Y(-40)], radius=int(17 * k * S), fill=fondo + (a,), outline=c, width=int(w * 0.7))
    for lx, s_ in ((-32, 1), (-22, -1), (24, -1), (34, 1)): L([(lx, -44), (lx + 12 * f * s_, -2)])
    L(Z.spline([(-42, -64), (-64, -86), (-70, -116), (-58, -132)], 6), w * 0.9)
    hx, hy = 52, -92 + 3 * math.sin(t * 9)
    for sx in (-1, 1):
        d.polygon([(X(hx + sx * 19), Y(hy - 8)), (X(hx + sx * 15), Y(hy - 38)), (X(hx + sx * 2), Y(hy - 20))], fill=c)
    x0, x1 = sorted([X(hx - 22), X(hx + 22)]); d.ellipse([x0, Y(hy - 19), x1, Y(hy + 19)], fill=c)

# ---------------- trayecto del gato ----------------
CAT_K = 1.1
X_PIDE = 420          # se sienta delante del primero
X_BEBE = 575          # bebe de la jarra del otro
def gato_estado(t):
    """(modo, x, lado, bebe): modo 'sit' | 'run' | 'trot'."""
    if t < s1 + 2.1: return "sit", X_PIDE, -1, 0.0
    if t < s1 + 2.9: return "run", lerp(X_PIDE, X_BEBE, seg(t, s1 + 2.1, s1 + 2.9)), 1, 0.0
    if t < t10: return "sit", X_BEBE, 1, seg(t, s2 + 1.0, s2 + 1.5)
    if t < th2 - 0.2: return "sit", 690, -1, 0.0                                      # sentado junto a él, mirando
    if t < t30 + 0.2:                                                                # trota a su alrededor (huellas)
        u = seg(t, th2 - 0.2, t30 + 0.2)
        if u < 0.5: return "trot", lerp(700, 1000, u / 0.5), 1, 0.0
        return "trot", lerp(1000, 700, (u - 0.5) / 0.5), -1, 0.0
    if t < t30 + 1.4: return "sit", 700, -1, 0.0
    if t < t30 + 2.6: return "trot", lerp(700, XL + 200, seg(t, t30 + 1.4, t30 + 2.6)), -1, 0.0
    return "sit", XL + 200, -1, seg(t, t30 + 2.7, t30 + 3.1)

# ---------------- línea de tiempo ----------------
def frame(t):
    luz = seg(t, th + 0.3, th + 1.8); fin = seg(t, t30 + 2.6, t30 + 4.0)
    bright = 0.05 + 0.08 * seg(t, s2 + 1, s2 + 2.5) + 0.32 * luz + 0.25 * fin
    base, fg, d, glow, g = Z.base_frame(t, bright)
    Z.luna(d, g, 940, 650, r=26, alpha=170)
    # ---------- bajo el suelo ----------
    Z.roots(d, 0.25 * seg(t, s2 + 1.2, t10 + 1) + 0.25 * seg(t, t10, tq) + 0.5 * seg(t, th, th2 + 1.5), x0=XR,
            col=tuple(int(lerp(a, b, luz)) for a, b in zip(CREAM, TEAL_L)))
    Z.roots(d, 0.6 * seg(t, t30 + 2.8, t30 + 4.6), x0=XL, col=TEAL_L)
    # huellas de luz: aparecen cuando el gato trota alrededor del que le dio de beber
    if t > th2 - 0.2:
        for i in range(8):
            hx = 715 + i * 38; t_ap = lerp(th2 - 0.2, (th2 - 0.2 + t30 + 0.2) / 2, i / 8)
            huella_gato(d, g, hx, GY + 30 + 10 * (i % 2), 230 * seg(t, t_ap, t_ap + 0.3) * (1 - 0.5 * seg(t, t30 + 2, t30 + 3)), k=0.9)
    # ---------- IZQUIERDA: lo echa ----------
    gris = 0.35 * seg(t, s1 + 1.6, s1 + 2.4) * (1 - seg(t, t30 + 0.4, t30 + 1.6))
    colL = tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, GRIS))
    esp = seg(t, s1 + 1.3, s1 + 1.7) * (1 - seg(t, s1 + 3.0, s1 + 3.5))
    agL = seg(t, t30 + 0.3, t30 + 1.1)
    pl = Z.lerp_pose(JARRA_MANO, Z.ESPANTA, esp)
    if agL > 0: pl = Z.lerp_pose(JARRA_MANO, AGACHA_L, agL)
    figure(d, XL, pl, col=colL)
    if agL < 0.5:                                         # la jarra en la mano (o en la otra mano mientras espanta)
        jx = XL + lerp(74, 4, esp) if esp < 1 else XL + 4
        jy = GY - lerp(180, 150, esp)
        Z.jarra_wudu(d, g, jx, jy - 20, 0.0, t, alpha=255)
    else:
        Z.jarra_wudu(d, g, XL - 60, GY - 46, 0.0, t, alpha=255)          # la deja en el suelo
        Z.cuenco(d, g, XL + 135, t, lleno=seg(t, t30 + 1.0, t30 + 1.6) * (1 - 0.4 * seg(t, t30 + 2.8, t30 + 4.5)), w=80, h=30)
    if t10 < t < t30 + 0.3:
        ojos_noche(d, g, 80, GY - 260, 230 * seg(t, t10 + 0.8, t10 + 1.3) * (1 - seg(t, tq + 0.2, tq + 0.7)), t)
    ba = 255 * seg(t, s1 + 1.4, s1 + 1.7) * (1 - seg(t, s2 - 0.1, s2 + 0.2))
    Z.bocadillo(d, XL + 40, GY - 470, "¡FUERA, SUCIO!", alpha=ba, size=28, cola=-1)
    # ---------- DERECHA: le da de beber ----------
    agR = seg(t, s2 + 0.1, s2 + 0.8) * (1 - seg(t, t10 + 0.1, t10 + 0.8))
    pr = Z.lerp_pose(Z.espejo(JARRA_MANO), INCLINA_R, agR)
    if t > th + 0.8: pr = Z.lerp_pose(pr, Z.MANOS_CIELO, seg(t, th2 + 0.4, th2 + 1.0) * (1 - seg(t, t30, t30 + 0.6)))
    figure(d, XR, pr, col=tuple(int(lerp(a, b, 0.45 * max(luz, fin))) for a, b in zip(CREAM, (205, 255, 250))))
    inc = -0.75 * seg(t, s2 + 0.7, s2 + 1.1) * (1 - seg(t, t10 - 0.2, t10 + 0.2))
    jx = lerp(XR - 74, XR - 105, agR); jy = lerp(GY - 200, GY - 123, agR)
    if t > th2 + 0.3 and t < t30: jx, jy = XR - 74, GY - 200
    Z.jarra_wudu(d, g, jx, jy, inc, t, pour=seg(t, s2 + 1.0, s2 + 1.3) * (1 - seg(t, t10 - 0.4, t10)), alpha=255)
    if agR > 0.5 and t < t10:
        g.ellipse([X_BEBE - 60, GY - 150, X_BEBE + 120, GY + 10], fill=(110, 240, 232, int(80 * seg(t, s2 + 1, s2 + 2))))
    # ---------- el gato ----------
    modo, cx, lado, bebe = gato_estado(t)
    cl = tuple(int(lerp(a, b, 0.5 * luz)) for a, b in zip(CREAM, (205, 255, 250)))
    if modo == "trot": gato_trota(d, cx, CAT_K, t, lado=lado, col=cl)
    else: Z.gato(d, cx, CAT_K, t, lado=lado, bebe=bebe, corre=1.0 if modo == "run" else 0.0, col=cl)
    if luz > 0 and t < t30 + 1.4:
        Z.anillo_tasbih(d, g, cx, GY - 70, t, 0.6 * luz * (1 - seg(t, t30, t30 + 1)), rmax=90, periodo=2.0)
    # gotas en el cuenco nuevo y halo
    if t > t30 + 2.7:
        g.ellipse([XL + 120, GY - 120, XL + 260, GY + 10], fill=(110, 240, 232, int(90 * fin)))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin + 1.6, tfin + 2.0))
    if la > 0: Z.labels(d, t, min(255, la), "LO ECHA", "LE DA AGUA", t10, t30, 50, lx=XL + 30, rx=XR - 80)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ UN MUSULMÁN", W / 2, 505, 40, al, track=0.22); spaced(d, "DEJA BEBER AL GATO?", W / 2, 570, 40, al, track=0.22)
    Z.subs(d, t, [(s1 + 0.2, s2 - 0.1, "UNO LO ECHA"), (s2, t10 - 0.1, "EL OTRO INCLINA LA JARRA"),
                  (t10, tq - 0.1, "YA NO SE LE ACERCA"),
                  (t30, tfin + 1.9, "LE PONE UN CUENCO DE AGUA")], y=600)
    Z.pregunta(d, t, tq, th + 0.2, "¿SE HA ENSUCIADO EL AGUA?")
    Z.fuente(d, t, th + 0.2, t30, ["«NO ES IMPURO.", "ES DE LOS QUE ANDAN", "A VUESTRO", "ALREDEDOR»"], "SUNAN ABI DAWUD 75", ref_t=2.0)
    Z.final(d, t, tfin + 2.0, "NO ES SUCIO.", "VIVE A TU ALREDEDOR.", task, "¿LE DEJARÍAS BEBER", "DE TU VASO?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
