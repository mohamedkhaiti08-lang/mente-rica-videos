# Estilo Noche · LO INSULTA vs PIDE · "¿Sabes por qué un musulmán nunca dice «qué año más malo»?" (Sahih al-Bujari 4826, hadiz qudsi:
# «el hijo de Adán me ofende: insulta al tiempo, y Yo soy el tiempo; en Mi mano está todo, Yo hago alternar la noche y el día»). Comprobado en sunnah.com.
# EXPLORAR (domingo 27 dic, 18:00): «cielo y naturaleza» con otra metáfora (la rueda del tiempo: sol y luna que giran), variante del «no insultes»
# del viento (24 dic: 761 TikTok / 1.170 IG) y la lluvia (20 dic: 3.075 / 3.164), en la semana de fin de año. PRUEBA de vídeo corto (25-28 s, giro antes del s 15).
# DÍA 1 → DÍA 180 → DÍA 365. Una nube gris llueve sobre los dos. Uno grita «¡QUÉ AÑO MÁS MALO!» y sus letras le vuelven encima; el otro pide a Allah lo mejor.
# «¿A QUIÉN INSULTA DE VERDAD?» → el calendario 2026 se convierte en una rueda con el sol y la luna que Allah hace girar (el cielo pasa de noche a día).
# Día 365: el calendario pasa a 2027; al que pidió le llueve luz y le brotan plantas; el otro sigue bajo su nube gris.
# Objetos nuevos (también en piezas.py): calendario, rueda_tiempo.
# Uso: python3 2026-12-27-1800-ano-malo.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán nunca dice: qué año más malo?",
         "Día uno. A los dos les sale todo mal.",
         "Uno grita: ¡qué año más malo! El otro dice: oh Alá, tráeme lo mejor.",
         "¿A quién está insultando de verdad?",
         "Alá dice: el hijo de Adán insulta al tiempo… y Yo soy el tiempo.",
         "Yo hago girar la noche y el día.",
         "Día trescientos sesenta y cinco. Lo que pidió… le llega.",
         "No insultes al tiempo.",
         "¿Y tú? ¿Qué le pides a Alá para el año nuevo?"]
PAUSAS = [0.3, 0.3, 0.35, 1.3, 0.25, 0.35, 0.35, 0.3, 1.2]
def SFX(s): return [dict(t=s[4] + 0.1, f=660, dur=2.0, v=0.07), dict(t=s[4] + 0.25, f=990, dur=2.0, v=0.05),
                    dict(t=s[6] + 0.2, f=1320, dur=1.2, v=0.05), dict(t=s[7] + 0.05, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-27-1800-ano-malo.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.06)
s0, s1, s2, tq, th, th2, t30, tfin, task = starts
t10 = tq
print("DUR", DUR, starts)

XL, XR = 255, 785
CX, CY = 520, 700                # calendario
RX_, RY_ = 520, 860              # rueda
GRIS_L = (150, 144, 160)
BOC1 = (s2 + 0.6, s2 + 2.0)      # «¡QUÉ AÑO MÁS MALO!»
BOC2 = (tq + 0.1, tq + 1.9)      # «¡AÑO MALDITO!» (día 180)

# ---------------- objetos nuevos ----------------
def calendario(d, g, x, y, txt, alpha=255, w=176, h=146, col=CREAM, fondo=(20, 26, 36), brillo=0.0, flip=0.0, txt2=None, size=46):
    """Hoja de calendario de pared con anillas y un año grande. flip 0..1: la hoja se levanta y aparece txt2 debajo."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,)
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    if brillo > 0: g.rounded_rectangle([x0 - 30, y0 - 30, x1 + 30, y1 + 30], radius=30, fill=(120, 245, 238, int(150 * brillo * alpha / 255)))
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=int(12 * S), fill=fondo + (a,), outline=c, width=int(4 * S))
    d.rectangle([(x0 + 3) * S, (y0 + 3) * S, (x1 - 3) * S, (y0 + 34) * S], fill=(70, 84, 98, a))
    for rx in (x0 + 40, x1 - 40):
        d.rounded_rectangle([(rx - 6) * S, (y0 - 20) * S, (rx + 6) * S, (y0 + 12) * S], radius=int(6 * S), fill=c)
    top = txt2 if (txt2 and flip > 0.5) else txt
    col_t = tuple(int(lerp(p, q, brillo)) for p, q in zip(CREAM, (170, 250, 242)))
    if flip <= 0 or flip >= 1:
        spaced(d, top, x, y + 18, size, a, track=0.12, col=col_t)
    else:                                                  # la hoja sube y se dobla
        k = abs(math.cos(math.pi * flip))
        hh = (h - 40) * k
        if flip < 0.5:
            d.rectangle([(x0 + 6) * S, (y1 - 6 - hh) * S, (x1 - 6) * S, (y1 - 6) * S], fill=(40, 48, 60, a))
        else:
            spaced(d, txt2, x, y + 18, size, a * (flip - 0.5) * 2, track=0.12, col=col_t)

def rueda_tiempo(d, g, x, y, r, ang, k, t, alpha=255, col=(130, 240, 232)):
    """Rueda del tiempo: un anillo de luz con el sol y la luna en lados opuestos que giran (ang en radianes; 0 = sol arriba)."""
    if k <= 0 or alpha <= 0: return
    a = int(alpha * k); rr = r * (0.6 + 0.4 * k)
    d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], outline=col + (a,), width=int(4 * S))
    for i in range(12):                                     # marcas de las horas
        q = i / 12 * 2 * math.pi + ang * 0.0
        r0, r1 = rr - 12, rr + 2
        d.line([((x + r0 * math.sin(q)) * S, (y - r0 * math.cos(q)) * S), ((x + r1 * math.sin(q)) * S, (y - r1 * math.cos(q)) * S)], fill=col + (int(a * 0.7),), width=int(3 * S))
    for j in range(3):                                      # flechas que giran
        q0 = ang + j * 2 * math.pi / 3 + 0.4
        pts = [((x + (rr + 26) * math.sin(q0 + u * 0.7)) * S, (y - (rr + 26) * math.cos(q0 + u * 0.7)) * S) for u in [i / 8 for i in range(9)]]
        d.line(pts, fill=col + (int(a * 0.55),), width=int(3 * S))
        q1 = q0 + 0.7; hx, hy = x + (rr + 26) * math.sin(q1), y - (rr + 26) * math.cos(q1)
        tx, ty = math.cos(q1), math.sin(q1)
        d.polygon([((hx + 12 * tx) * S, (hy + 12 * ty) * S), ((hx - 8 * math.sin(q1) - 6 * tx) * S, (hy + 8 * math.cos(q1) - 6 * ty) * S),
                   ((hx + 8 * math.sin(q1) - 6 * tx) * S, (hy - 8 * math.cos(q1) - 6 * ty) * S)], fill=col + (int(a * 0.55),))
    sx, sy = x + rr * math.sin(ang), y - rr * math.cos(ang)
    mx, my = x - rr * math.sin(ang), y + rr * math.cos(ang)
    Z.sol_cielo(d, g, sx, sy, 34 * k, k * alpha / 255)
    Z.luna(d, g, mx, my, r=30 * k, alpha=alpha * k)
    g.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(90, 235, 228, int(40 * k * alpha / 255)))

def frame(t):
    rk = seg(t, th + 0.2, th + 1.2) * (1 - seg(t, t30 - 0.2, t30 + 0.6))
    spin = seg(t, th2 - 0.1, th2 + 2.2)                      # dos vueltas (noche, día, noche, día)
    ang = math.pi + 4 * math.pi * spin                       # empieza con la luna arriba (es de noche)
    dia = max(0.0, -math.cos(ang - math.pi)) * rk * (1 - seg(t, th2 + 2.2, th2 + 2.6)) if t > th2 - 0.1 else 0.0
    fin = seg(t, t30 + 0.4, t30 + 2.0)
    bright = 0.04 + 0.08 * rk + 0.42 * dia + 0.28 * fin
    base, fg, d, glow, g = Z.base_frame(t, bright)
    lay, dl = Z.new_layer()
    # ---------- nubes ----------
    gris_k = seg(t, s1 + 0.2, s1 + 1.0) * (1 - 0.85 * rk)
    Z.nube(dl, XL, 700, 230 * gris_k, t, lluvia=1.0)
    Z.nube(dl, XR, 700, 230 * gris_k * (1 - 0.65 * seg(t, s2 + 2.4, s2 + 3.4)) * (1 - seg(t, t30, t30 + 0.6)), t + 0.4, lluvia=1.0)
    if fin > 0: Z.nube_luz(d, g, XR, 700, 240 * fin, t, lluvia=seg(t, t30 + 1.0, t30 + 2.0), ancho=0.9)
    for i, (px, h) in enumerate(((XR - 120, 66), (XR + 110, 54), (XR - 190, 42), (XR + 165, 38))):
        Z.planta(d, g, px, h, vida=seg(t, t30 + 1.6 + 0.35 * i, t30 + 2.6 + 0.35 * i), t=t, luz=fin)
    # ---------- calendario → rueda del tiempo → calendario 2027 ----------
    cal_a = 255 * (1 - seg(t, th, th + 0.5)) + 255 * seg(t, t30 - 0.1, t30 + 0.4)
    flip = seg(t, t30 + 0.2, t30 + 1.2) if t > t30 else 0.0
    calendario(d, g, CX, CY, "2026", alpha=min(255, cal_a) * (1 - seg(t, task - 0.4, task + 0.1)), flip=flip, txt2="2027", brillo=fin)
    rueda_tiempo(d, g, RX_, RY_, 150, ang, rk, t)
    # ---------- bajo el suelo ----------
    Z.humo_dentro(d, XL, 0.4 * seg(t, BOC1[1], BOC1[1] + 1.4) + 0.35 * seg(t, BOC2[1], BOC2[1] + 1.4), t)
    Z.roots(d, 0.3 * seg(t, s2 + 2.4, tq + 1) + 0.2 * seg(t, tq + 1, th) + 0.5 * seg(t, t30 + 1.2, t30 + 3.2), x0=XR,
            col=tuple(int(lerp(a, b, max(rk, fin))) for a, b in zip(CREAM, (150, 245, 238))))
    # ---------- IZQUIERDA: lo insulta ----------
    AMENAZA = dict(Z.GRITA); AMENAZA.update(re=(40, -250), rh=(58, -318))
    grita = max(seg(t, BOC1[0] - 0.4, BOC1[0]) * (1 - seg(t, BOC1[1] + 0.3, BOC1[1] + 0.8)), seg(t, BOC2[0] - 0.2, BOC2[0] + 0.2) * (1 - seg(t, BOC2[1] + 0.3, BOC2[1] + 0.8)))
    pl = Z.lerp_pose(P["stand"], AMENAZA, grita)
    if t > s1 + 0.8 and grita < 0.5: pl = Z.lerp_pose(pl, Z.MAYOR, 0.5 * seg(t, s1 + 0.8, s1 + 1.6))
    if t > t30: pl = Z.lerp_pose(pl, Z.MAYOR, seg(t, t30, t30 + 1))
    gris = 0.3 * seg(t, BOC1[1], BOC1[1] + 1) + 0.2 * seg(t, BOC2[1], BOC2[1] + 1)
    figure(d, XL, pl, col=tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, (118, 116, 128))))
    for (a, b), txt in ((BOC1, "¡QUÉ AÑO MÁS MALO!"), (BOC2, "¡AÑO MALDITO!")):
        al = 255 * seg(t, a, a + 0.25) * (1 - seg(t, b - 0.15, b))
        if al > 0: Z.bocadillo(d, 300, 800, txt, alpha=al, size=24, col=(235, 150, 140), cola=-1)
        Z.letras_vuelan(d, txt, 300, 800, seg(t, b - 0.15, b + 1.5), t, size=24, col=GRIS_L, hacia=(-0.4, 1.4), seed=len(txt))
    # ---------- DERECHA: pide a Allah lo mejor ----------
    du = seg(t, s2 + 2.0, s2 + 2.6)
    pr = Z.lerp_pose(P["stand"], Z.espejo(Z.DUA), du)
    if t >= t30 + 0.8: pr = Z.lerp_pose(pr, Z.MANOS_CIELO, seg(t, t30 + 0.8, t30 + 1.6))
    figure(d, XR, pr, col=tuple(int(lerp(a, b, 0.45 * max(rk, fin))) for a, b in zip(CREAM, (205, 255, 250))))
    Z.palabras_suben(d, g, "«TRÁEME LO MEJOR»", 770, GY - 330, seg(t, s2 + 2.3, s2 + 4.2) * (1 - seg(t, s2 + 4.4, s2 + 4.9)), t, size=24)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, min(255, la), "LO INSULTA", "PIDE", t10, t30, 46, lx=XL, rx=XR, days=("DÍA 1", "DÍA 180", "DÍA 365"))
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ UN MUSULMÁN NUNCA", W / 2, 505, 38, al, track=0.22); spaced(d, "DICE «¡QUÉ AÑO MÁS MALO!»?", W / 2, 570, 38, al, track=0.22)
    Z.subs(d, t, [(s1, s2 - 0.1, "A LOS DOS LES SALE TODO MAL"), (s2, s2 + 2.0, "UNO GRITA…"), (s2 + 2.0, tq - 0.1, "EL OTRO PIDE A ALLAH LO MEJOR"),
                  (t30, tfin - 0.1, "LO QUE PIDIÓ… LE LLEGA")])
    Z.pregunta(d, t, tq, th - 0.05, "¿A QUIÉN INSULTA DE VERDAD?")
    Z.fuente(d, t, th + 0.1, t30, ["«EL HIJO DE ADÁN INSULTA", "AL TIEMPO… Y YO SOY", "EL TIEMPO: YO HAGO GIRAR", "LA NOCHE Y EL DÍA»"], "SAHIH AL-BUJARI 4826", ref_t=2.4)
    Z.final(d, t, tfin, "NO INSULTES AL TIEMPO.", "EL TIEMPO ES DE ALLAH.", task, "¿Y TÚ? ¿QUÉ LE PIDES A ALLAH", "PARA EL AÑO NUEVO?")
    return Z.finish(base, fg, glow, bright, over=lay)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
