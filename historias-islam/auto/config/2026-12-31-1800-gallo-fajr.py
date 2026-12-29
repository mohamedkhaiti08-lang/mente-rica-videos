# Estilo Noche · LO INSULTA vs SE LEVANTA · "¿Sabes por qué un musulmán nunca insulta al gallo que le despierta?"
# Fuente: Sunan Abi Dawud 5101 (sahih según al-Albani) — «No insultéis al gallo, porque despierta para la oración». Comprobado en sunnah.com.
# APUESTA SEGURA (jueves 31 dic, 18:00): «CIELO Y NATURALEZA + GESTO DE UN MUSULMÁN» con el gancho «¿Sabes por qué un musulmán…?»
# (lluvia 3.102 TikTok / 3.604 IG; sol y sombra 3.182 IG y 84 compartidos; viento 1.238 IG y 68 compartidos, misma estructura "insulta").
# Madrugada: dos camas y un gallo en una valla en medio. El gallo canta: uno grita «¡CÁLLATE!» y se tapa con la almohada; el otro se
# levanta y reza en su esterilla. Las ondas del canto viajan hacia los dos: a uno le rebotan en la almohada (grises); al otro le llegan.
# Bajo el suelo, un CALENDARIO DE AMANECERES (30 soles pequeños, uno por día): al que se levanta se le encienden en turquesa; al otro se
# le quedan grises y vacíos. DÍA 10 y DÍA 30 (el reloj marca 05:40; al final del otro, 10:30). «¿TE MOLESTA… O TE LLAMA?» → el hadiz:
# las ondas del gallo se vuelven luz y suben al cielo; el cielo se ilumina. Lema «NO ES UN RUIDO. ES UNA LLAMADA.».
# Objetos nuevos (también en piezas.py): amaneceres (calendario de soles bajo el suelo), ondas_viajan (ondas que van de un punto a otro),
# almohada_cabeza (almohada apretada sobre la cabeza del que está tumbado).
# Uso: python3 2026-12-31-1800-gallo-fajr.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced, star8

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán nunca insulta… al gallo que le despierta?",
         "Cinco y cuarenta de la mañana. Canta el gallo.",
         "Uno grita: ¡cállate!, y se tapa con la almohada.",
         "El otro abre los ojos… y se levanta a rezar.",
         "Día diez. Uno ya ni lo oye.",
         "Día treinta. Treinta amaneceres.",
         "¿Ese gallo te molesta… o te llama?",
         "El Profeta, la paz sea con él, dijo: no insultéis al gallo… porque despierta para la oración.",
         "No es un ruido. Es una llamada.",
         "¿Y tú? ¿Qué te despierta para el fayr? Comenta."]
PAUSAS = [0.35, 0.3, 0.35, 0.45, 0.45, 0.4, 1.3, 0.6, 0.5, 1.3]
def SFX(s): return [dict(t=s[3] + 0.4, f=660, dur=1.6, v=0.05), dict(t=s[4] + 0.1, f=440, dur=2.0, v=0.05),
                    dict(t=s[5] + 0.1, f=440, dur=2.0, v=0.05), dict(t=s[7] + 0.3, f=660, dur=2.0, v=0.06),
                    dict(t=s[7] + 3.0, f=990, dur=1.8, v=0.05), dict(t=s[8] + 0.1, f=1320, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-31-1800-gallo-fajr.guion.json")
if os.environ.get("FAKE"):
    starts = [0.3, 4.2, 7.3, 10.6, 13.9, 16.0, 18.4, 21.2, 27.4, 29.6]; DUR = 32.8
elif os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, s3, t10, t30, tq, th, tfin, task = starts
print("DUR", DUR, starts)

LB0, LB1 = 40, 330          # cama izquierda
RB0, RB1 = 600, 850         # cama derecha
XG = 455                    # gallo (sobre la valla)
VX0, VX1 = 410, 500
XM = 960                    # el de la derecha reza aquí (esterilla)
TEAL_L = (150, 245, 238)
GRIS = (118, 116, 128)

# ---------------- objetos nuevos ----------------
def amaneceres(d, g, cx, cy, n_on, lit=1.0, t=0.0, gris=False, cols=6, filas=5, sep=44, r=13, alpha=255, col=TEAL_L):
    """Calendario de amaneceres bajo el suelo: filas x cols soles pequeños (uno por día). n_on (float) = días ya pasados.
    gris=False: los días pasados se encienden como soles turquesa con rayitos; gris=True: se quedan como círculos grises vacíos."""
    if alpha <= 0: return
    a = int(alpha); x0 = cx - (cols - 1) * sep / 2; y0 = cy - (filas - 1) * sep / 2
    for i in range(cols * filas):
        x = x0 + (i % cols) * sep; y = y0 + (i // cols) * sep
        on = max(0.0, min(1.0, n_on - i))
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], outline=(70, 72, 84, int(a * 0.7)), width=int(2 * S))
        if on <= 0: continue
        if gris:
            d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(40, 40, 50, int(a * on)), outline=GRIS + (int(a * on),), width=int(3 * S))
        else:
            rr = r * (0.6 + 0.4 * on) * (1 + 0.08 * math.sin(t * 3 + i))
            d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=col + (int(a * on),))
            for j in range(8):
                an = j * math.pi / 4 + t * 0.4
                d.line([((x + (rr + 3) * math.cos(an)) * S, (y + (rr + 3) * math.sin(an)) * S),
                        ((x + (rr + 8) * math.cos(an)) * S, (y + (rr + 8) * math.sin(an)) * S)], fill=col + (int(a * on * 0.8),), width=int(2 * S))
            g.ellipse([x - 30, y - 30, x + 30, y + 30], fill=(90, 235, 228, int(90 * on * lit * alpha / 255)))

def ondas_viajan(d, g, x0, y0, x1, y1, t, k, col=CREAM, n=3, alpha=220, rebota=0.0, periodo=1.3, glow=False):
    """Arcos de sonido que viajan de (x0, y0) a (x1, y1). rebota 0..1: se paran antes de llegar y se apagan (no llegan)."""
    if k <= 0: return
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for i in range(n):
        u = ((t / periodo) + i / n) % 1
        lim = 1 - 0.45 * rebota
        if u > lim: continue
        x = lerp(x0, x1, u); y = lerp(y0, y1, u) - 60 * math.sin(math.pi * u)
        r = 22 + 18 * u
        fade = (1 - seg(u, lim - 0.15, lim)) if rebota > 0 else (1 - seg(u, 0.85, 1.0))
        a = int(alpha * k * min(1, u * 6) * fade)
        d.arc([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], ang - 50, ang + 50, fill=col + (a,), width=int(5 * S))
        if glow: g.ellipse([x - 40, y - 40, x + 40, y + 40], fill=(90, 235, 228, int(60 * a / 255)))

def almohada_cabeza(d, hx, hy, k, t, alpha=255, col=CREAM, fondo=(52, 60, 74)):
    """Almohada apretada sobre la cabeza de alguien tumbado (cabeza en hx, hy). k 0..1 baja desde arriba."""
    if k <= 0: return
    a = int(alpha); y = lerp(hy - 90, hy - 6, k) + 1.5 * math.sin(t * 9) * k
    d.rounded_rectangle([(hx - 46) * S, (y - 20) * S, (hx + 46) * S, (y + 18) * S], radius=int(16 * S), fill=fondo + (a,), outline=col + (a,), width=int(3 * S))
    for sx in (-1, 1):                                    # la mano que la aprieta
        d.ellipse([(hx + sx * 40 - 9) * S, (y - 30) * S, (hx + sx * 40 + 9) * S, (y - 12) * S], fill=col + (int(a * k),))

# ---------------- tiempos de los cantos ----------------
CANTOS = [(-0.3, 1.9), (s1 + 1.6, 1.8), (t10 + 0.1, 1.6), (t30 + 0.1, 1.6), (th + 3.2, 2.0), (task + 1.4, 1.6)]
def canto(t):
    v = 0.0
    for a, dur in CANTOS:
        if a <= t < a + dur: v = max(v, math.sin(math.pi * (t - a) / dur))
    return v

def frame(t):
    luz = seg(t, th + 0.8, th + 3.2)
    alba = 0.05 * seg(t, s1, s1 + 2) + 0.05 * seg(t, t10, t10 + 1.5) + 0.05 * seg(t, t30, t30 + 1.5)
    bright = 0.05 + alba + 0.7 * luz
    base, fg, d, glow, g = Z.base_frame(t, bright)
    # ---------- bajo el suelo: calendario de amaneceres ----------
    dias = 1 * seg(t, s3 + 0.6, s3 + 1.6) + 9 * seg(t, t10, t10 + 1.6) + 20 * seg(t, t30, t30 + 1.8)
    amaneceres(d, g, 190, GY + 175, dias, t=t, gris=True, alpha=230)
    amaneceres(d, g, 790, GY + 175, dias, lit=1 + luz, t=t, alpha=255)
    # ---------- reloj ----------
    ra = 255 * (1 - seg(t, tq - 0.3, tq + 0.1))
    if t < t30 + 0.3: Z.reloj_digital(d, g, XG + 10, 760, 5, 40, t, alpha=ra, size=40)
    else:                                   # día 30: el reloj del dormilón ya marca las 10:30
        Z.reloj_digital(d, g, XG + 10, 760, 10, 30, t, alpha=ra * 0.9, size=40, col=(200, 200, 210))
    # ---------- gallo en la valla ----------
    yv = Z.valla(d, VX0, VX1, h=100)
    c = canto(t)
    px, py = Z.gallo(d, g, XG, yv, 0.95, t, lado=-1, canta=c, col=tuple(int(lerp(a, b, luz)) for a, b in zip(CREAM, (215, 255, 250))))
    if luz > 0: g.ellipse([XG - 130, yv - 220, XG + 130, yv + 20], fill=(90, 235, 228, int(110 * luz)))
    if c > 0.05:
        Z.bocadillo(d, px - 40, py - 74, "¡KIKIRIKÍ!", alpha=255 * min(1, c * 2.2), size=24, cola=1)
    # ondas que viajan: a la izquierda rebotan en la almohada; a la derecha llegan (al final suben al cielo en luz)
    ok = max(c, 0.0)
    ondas_viajan(d, g, XG - 20, yv - 120, LB0 + 90, GY - 110, t, ok * (1 - luz), col=GRIS, rebota=seg(t, s2, s2 + 0.8))
    ondas_viajan(d, g, XG + 30, yv - 120, RB0 + 70 if t < s3 + 1.5 else XM, GY - 230, t, ok * (1 - luz),
                 col=tuple(int(lerp(a, b, seg(t, s3, s3 + 1))) for a, b in zip(CREAM, TEAL_L)))
    if luz > 0:
        for i in range(3):
            ondas_viajan(d, g, XG + 20, yv - 150, XG + 20 + (i - 1) * 260, 260, t + i * 0.4, luz * (1 - seg(t, tfin + 1, tfin + 2)), col=TEAL_L, glow=True, periodo=1.6)
    # ---------- IZQUIERDA: en la cama, se tapa con la almohada ----------
    yl = Z.cama(d, LB0, LB1, almohada="l")
    colL = tuple(int(lerp(a, b, 0.4 * seg(t, t10, t30 + 1) + 0.25 * luz)) for a, b in zip(CREAM, GRIS))
    xpie = LB1 - 10
    Z.tumbar(d, xpie, 1.0, yl, lado=-1, col=colL)
    Z.manta(d, LB0 + 80, LB1 - 6, yl, alpha=235)
    hx, hy = xpie - 276, yl - 20
    tapa = seg(t, s2 + 0.9, s2 + 1.4)
    almohada_cabeza(d, hx + 8, hy, tapa, t * (1 if c > 0.05 else 0.0), col=colL)
    if s2 < t < s3 + 0.4:
        Z.bocadillo(d, 200, GY - 250, "¡CÁLLATE!", alpha=255 * seg(t, s2 + 0.2, s2 + 0.5) * (1 - seg(t, s3, s3 + 0.4)), size=30, cola=-1,
                    borde=(220, 140, 140))
    if t > t10 + 0.5:
        Z.zzz(d, hx + 40, hy - 60, t, alpha=200 * (1 - luz))
    # ---------- DERECHA: se levanta y reza ----------
    yr = Z.cama(d, RB0, RB1, almohada="l")
    colR = tuple(int(lerp(a, b, 0.5 * luz)) for a, b in zip(CREAM, (215, 255, 250)))
    sube = seg(t, s3 + 0.2, s3 + 1.2)
    camina = seg(t, s3 + 1.2, s3 + 2.4)
    if sube < 1:
        Z.tumbar(d, RB1 - 10, 1 - sube, yr, lado=-1, col=colR)
        Z.manta(d, min(RB0 + 80 + 140 * sube, RB1 - 40), RB1 - 6, yr, alpha=235 * (1 - sube))
    else:
        Z.manta(d, RB0 + 150, RB1 - 6, yr, alpha=120)
    if sube >= 1:
        xr = lerp(RB1 - 10, XM, camina)
        Z.esterilla(d, XM - 165, XM + 50, GY - 8, alpha=255 * seg(t, s3 + 1.0, s3 + 1.6))
        if camina < 1: pr = Z.walk_pose(t * 7, amp=0.7)
        elif t < th: pr = Z.ciclo_oracion(t - (s3 + 2.4))
        else: pr = Z.lerp_pose(Z.ciclo_oracion(th - (s3 + 2.4)), Z.DUA, seg(t, th, th + 0.6))
        figure(d, xr, pr, col=colR)
    if s3 < t < s3 + 2.5 and sube < 1:
        g.ellipse([RB0 - 20, yr - 120, RB0 + 120, yr + 20], fill=(90, 235, 228, int(80 * math.sin(math.pi * seg(t, s3, s3 + 1.2)))))
    if luz > 0:
        Z.haz_estrella(g, W / 2, 190, XM - 200, XM + 80, t, alpha=190 * luz)
        Z.anillos(d, XM - 30, GY - 160, t, th + 1.0, 2.4)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th))
    if la > 0: Z.labels(d, t, min(255, la), "LO INSULTA", "SE LEVANTA", t10, t30, 46, lx=200, rx=790)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ UN MUSULMÁN NUNCA", W / 2, 505, 36, al, track=0.2); spaced(d, "INSULTA AL GALLO?", W / 2, 565, 40, al, track=0.2)
    Z.subs(d, t, [(s1, s2 - 0.1, "05:40 · CANTA EL GALLO"), (s2 + 0.4, s3 - 0.1, "UNO SE TAPA CON LA ALMOHADA"),
                  (s3, t10 - 0.1, "EL OTRO SE LEVANTA A REZAR"), (t10 + 0.1, t30 - 0.1, "UNO YA NI LO OYE"),
                  (t30 + 0.1, tq - 0.1, "30 AMANECERES")])
    Z.pregunta(d, t, tq, th - 0.05, "¿TE MOLESTA… O TE LLAMA?")
    Z.fuente(d, t, th + 0.2, tfin, ["«NO INSULTÉIS AL GALLO,", "PORQUE DESPIERTA", "PARA LA ORACIÓN»"], "SUNAN ABI DAWUD 5101", ref_t=2.2)
    Z.final(d, t, tfin, "NO ES UN RUIDO.", "ES UNA LLAMADA.", task, "¿Y TÚ? ¿QUÉ TE DESPIERTA", "PARA EL FAJR?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
