# Estilo Noche · SUBE LA TELE vs RESPONDE · "¿Sabes qué sonido hace huir al shaitán?" (Sahih al-Bujari 608)
# Apuesta segura: «lo invisible de noche» con escena concreta y gancho «¿Sabes qué…?» (casa de Al-Baqara 1.618 TikTok,
# puerta 1.598, vela 1.446: noche + sombras que huyen). Variante: aquí las sombras huyen de UN SONIDO que barre toda la calle.
# Una calle de noche con una mezquita y su minarete en el centro. Las sombras salen de la tierra. Suena el adhan: ondas de luz
# desde el balcón del minarete y «ALLAHU AKBAR»; las sombras huyen corriendo fuera de la pantalla. Uno sube la tele; el otro
# responde y reza en su alfombra. Día 10: «el adhan termina… ¿y adónde van las sombras?» → vuelven y se sientan con el que no
# se movió. Día 30: uno, pesado (humo y grietas); el otro, raíces y luz. Lema «CUANDO LLAMA, RESPONDE.».
# Objetos nuevos (en piezas.py): mezquita con minarete que se ilumina con el adhan.
# Uso: python3 2026-12-13-1200-adhan.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué sonido hace huir al shaitán?",
         "Cae la noche. Las sombras salen a la calle.",
         "Suena el adhan… y salen corriendo, para no oírlo.",
         "Uno sube la tele. El otro responde, y va a rezar.",
         "Día diez. El adhan termina…",
         "¿Y adónde van las sombras?",
         "Vuelven. Con el que no se movió.",
         "Día treinta. Uno, más pesado. El otro, lleno de luz.",
         "El Profeta, la paz sea con él, dijo: cuando se llama a la oración, el shaitán huye para no oír el adhan. Cuando termina, vuelve.",
         "Cuando llama, responde.",
         "¿Lo sabías? Escribe: Allahu akbar."]
PAUSAS = [0.3, 0.3, 0.4, 0.4, 0.3, 2.0, 0.4, 0.4, 0.35, 0.35, 1.0]
def SFX(s): return [dict(t=s[2] + 0.1, f=990, dur=1.4, v=0.06), dict(t=s[6] + 0.1, f=440, dur=1.2, v=0.05),
                    dict(t=s[7] + 1.6, f=660, dur=2.0, v=0.08), dict(t=s[7] + 1.75, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-13-1200-adhan.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.12)
s0, s1, s2, s3, t10, tq, tvu, t30, thad, tfin, task = starts
tluz = t30 + 1.6
print("DUR", DUR, starts)

XL, XR, XM, TVX = 150, 880, 540, 300
SOMBRA = (112, 100, 138)
# adhan sonando: (inicio, fin)
ADHAN = [(s2 - 0.1, s3 + 2.4), (t10 - 1.2, t10 + 1.6)]
def adhan(t): return max([seg(t, a, a + 0.5) * (1 - seg(t, b - 0.6, b)) for a, b in ADHAN] + [0])
# sombras: x donde salen, destino de huida, x donde se sientan al volver (junto al de la tele)
SOMB = [(400, -260, 60, 0.48), (690, 1340, 405, 0.5), (990, 1360, 460, 0.44)]

def sombra_x(t, i):
    x0, xh, xv, k = SOMB[i]
    if t < s2 + 0.3 + 0.25 * i: return x0, 1.0
    if t < tvu: return xh, 0.0                               # fuera (huyó)
    u = seg(t, tvu + 0.2 * i, tvu + 1.6 + 0.2 * i)
    return lerp(xh, xv, u), u

def frame(t):
    bright = 0.06 + 0.06 * seg(t, s3, s3 + 1.5) + 0.8 * seg(t, tluz, tluz + 2.4)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    Z.luna(d, g, 930, 640, alpha=200 * (1 - seg(t, tluz, tluz + 1.5)))
    ad = adhan(t)
    # ---------- mezquita y adhan ----------
    bx, by = Z.mezquita(d, g, XM, t, luz=max(ad, 0.25 + 0.75 * seg(t, tluz, tluz + 1.5)), alto=500)
    Z.ondas(d, g, bx, by, t, ad, rmax=620, n=4, periodo=2.0, col=(150, 245, 238), arco=(160, 380))
    if ad > 0.05 and t < t10 + 1.6:
        Z.bocadillo(d, bx - 190, by + 10, "ALLAHU AKBAR", alpha=255 * min(1, ad * 1.5), size=26, cola=1)
    # ---------- bajo el suelo ----------
    hk = 0.35 * seg(t, tvu + 0.6, tvu + 2.2) + 0.65 * seg(t, t30, t30 + 2.0)
    Z.humo_dentro(du, XL + 90, hk, t)
    Z.grietas(d, XL + 90, seg(t, t30, t30 + 2.2), seed=4)
    rg = 0.3 * seg(t, s3 + 1.2, s3 + 2.6) + 0.3 * seg(t, t10 + 0.2, t10 + 1.6) + 0.4 * seg(t, tluz, tluz + 2.0)
    Z.roots(d, rg, x0=XR)
    # ---------- sombras ----------
    rise = 0.5 + 0.5 * seg(t, s1 + 0.4, s1 + 1.8)
    for i in range(3):
        x0, xh, xv, k_ = SOMB[i]
        if t < s2 + 0.3 + 0.25 * i:
            Z.sombra_sale(du, x0 + 10 * math.sin(t + i), k_, rise, 230, t, seed=i, col=SOMBRA)
        elif t < tvu:
            u = seg(t, s2 + 0.3 + 0.25 * i, s2 + 1.6 + 0.25 * i)
            if u < 1: Z.sombra_huye(du, x0, xh, u, 230, t, k=k_, seed=i, col=SOMBRA)
        else:
            x, u = sombra_x(t, i)
            Z.sombra(du, x, k_ * (1 + 0.25 * seg(t, t30, t30 + 2)), 230 * min(1, u * 3), t + i, col=SOMBRA)
    # ---------- IZQUIERDA: sentado con la tele ----------
    Z.tele(d, g, TVX, GY, t, on=0.6 + 0.4 * seg(t, s3, s3 + 0.6))
    if t < t30:
        pl = Z.VE_TELE
    else:
        pl = Z.lerp_pose(Z.VE_TELE, Z.CABIZBAJO, seg(t, t30, t30 + 1.2))
    figure(d, XL, pl, alpha=int(255 - 70 * seg(t, tluz, tluz + 1.5)))
    vol = 0.35 + 0.35 * seg(t, s3, s3 + 0.8) + 0.3 * seg(t, t10 - 1.0, t10 - 0.2)
    bv = 255 * seg(t, s3, s3 + 0.4) * (1 - seg(t, tq - 0.3, tq))
    Z.barra_volumen(d, TVX - 50, GY - 250, vol, alpha=bv)
    if s3 < t < t10:
        Z.notas(d, TVX + 30, GY - 160, t, vol, seed=3, n=3)
    # ---------- DERECHA: responde y reza ----------
    Z.alfombra(d, g, XR - 170, XR + 40, luz=0.4 * seg(t, s3 + 1.0, s3 + 2.0) + 0.6 * seg(t, tluz, tluz + 1.5))
    # rezos: (inicio, fin)
    rezos = [(s3 + 1.2, s3 + 4.2), (t10 + 0.2, t10 + 2.8)]
    k_suj = max([math.sin(math.pi * seg(t, a, b)) for a, b in rezos] + [0])
    if s2 < t < s3 + 1.2:
        pr = Z.lerp_pose(P["stand"], Z.DUA, seg(t, s3 + 0.1, s3 + 0.5) * (1 - seg(t, s3 + 0.9, s3 + 1.2)))
        pr = Z.espejo(pr)
    elif k_suj > 0:
        pr = Z.a_sujud(min(1, k_suj * 1.6), izquierda=True)
    elif t > tluz:
        pr = Z.lerp_pose(P["stand"], P["joy"], seg(t, tluz, tluz + 0.6) * (1 - seg(t, tfin - 0.5, tfin)))
    else:
        pr = P["stand"]
    figure(d, XR, pr)
    if k_suj > 0.3:
        Z.orbe(d, g, t, rezos[0][0] + 1.0, 1.6, XR - 120, GY - 40, XM, 240) if t < rezos[0][1] + 0.4 else None
    if t > tluz:
        Z.destellos(d, g, XR, GY - 420, GY - 40, t, seg(t, tluz, tluz + 1.0), seed=8, col=(170, 250, 240))
        g.ellipse([XR - 170, GY - 440, XR + 170, GY + 30], fill=(80, 230, 225, int(80 * seg(t, tluz, tluz + 2.0))))
        Z.cupula(d, g, XR - 40, seg(t, tluz, tluz + 1.4), t, r=190)
    Z.anillos(d, XR, GY - 160, t, tluz + 0.2, 2.4)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "SUBE LA TELE", "RESPONDE", t10, t30, 46, lx=270, rx=790)
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿QUÉ SONIDO HACE HUIR AL SHAITÁN?"),
                  (s1, s2 - 0.1, "CAE LA NOCHE… SALEN LAS SOMBRAS"), (s2, s3 - 0.1, "SUENA EL ADHAN… Y HUYEN"),
                  (s3, t10 - 0.1, "UNO SUBE LA TELE. EL OTRO VA A REZAR"), (t10, tq - 0.1, "EL ADHAN TERMINA…"),
                  (tvu, t30 - 0.1, "VUELVEN… CON EL QUE NO SE MOVIÓ"),
                  (t30, thad - 0.1, "UNO, MÁS PESADO. EL OTRO, LLENO DE LUZ")])
    Z.pregunta(d, t, tq, tvu - 0.1, "¿ADÓNDE VAN LAS SOMBRAS?")
    Z.fuente(d, t, thad, tfin, ["«CUANDO SE LLAMA A LA", "ORACIÓN, EL SHAITÁN HUYE", "PARA NO OÍR EL ADHAN;", "CUANDO TERMINA, VUELVE»"], "SAHIH AL-BUJARI 608")
    Z.final(d, t, tfin, "CUANDO LLAMA,", "RESPONDE.", task, "¿LO SABÍAS? ESCRIBE", "«ALLAHU AKBAR»")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
