# Estilo Noche · SE CALLA vs RECITA · "¿Sabes por qué su caballo se asustaba… cuando leía el Corán de noche?"
# Fuente: Sahih al-Bujari 5018 (Usaid ibn Hudair recitaba de noche; el caballo saltaba al recitar y se calmaba al callar;
# vio algo como una nube con lámparas; el Profeta dijo: eran ángeles que se acercaron por tu voz; si hubieras seguido,
# la gente los habría visto por la mañana). Comprobado en sunnah.com.
# APUESTA SEGURA (lunes 28 dic, 12:00): «lo invisible de noche» en casa + animal + objeto concreto (atril, caballo, hijo dormido),
# gancho «¿Sabes por qué…?» (caballo de cien partes / perros de noche / adhan: 1.000-1.500 TikTok y IG).
# Dos patios iguales: a la izquierda calla (caballo tranquilo), a la derecha recita (ondas de luz y el caballo salta junto al niño).
# «¿QUÉ ESTÁ VIENDO EL CABALLO?» → mira arriba: baja una nube con lámparas colgando. Fuente. Al final las lámparas suben como estrellas.
# Objetos nuevos (también en piezas.py): nube_lamparas (nube con lamparitas colgantes), caballo_inquieto (salto + patas), LEE_MIRA.
# Uso: python3 2026-12-28-1200-caballo-lamparas.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced, star8

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué su caballo se asustaba… cuando leía el Corán de noche?",
         "De noche, un compañero del Profeta recita en su patio. Su hijo duerme al lado.",
         "Cuando recita… el caballo salta.",
         "Cuando calla… se calma.",
         "¿Qué está viendo el caballo?",
         "Teme por su hijo. Mira arriba… y ve algo como una nube llena de lámparas.",
         "El Profeta, la paz sea con él, le dijo: eran ángeles. Se acercaban por tu voz.",
         "Si hubieras seguido, la gente los habría visto al amanecer.",
         "Cuando lees el Corán… no lees solo.",
         "¿Y tú? ¿Qué sura lees antes de dormir?"]
PAUSAS = [0.3, 0.3, 0.3, 0.4, 1.35, 0.3, 0.35, 0.4, 0.35, 1.1]
def SFX(s): return [dict(t=s[5] + 2.4, f=660, dur=2.0, v=0.07), dict(t=s[5] + 2.55, f=990, dur=2.0, v=0.05),
                    dict(t=s[6] + 3.2, f=1320, dur=1.0, v=0.045), dict(t=s[8] + 0.2, f=990, dur=1.6, v=0.05)]
GUION = os.path.join(HERE, "2026-12-28-1200-caballo-lamparas.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.12)
s0, s1, s2, s3, tq, th, th2, th3, tfin, task = starts
print("DUR", DUR, starts)

ML, MR = 105, 975            # hombres sentados (izq. mira a la derecha, der. mira a la izquierda)
HL, HR = 440, 650            # caballos
KH = 0.74
LEE_MIRA = dict(Z.LEE); LEE_MIRA.update(head=(10, -214), neck=(8, -168))   # sentado ante el atril, levanta la vista

# ---------------- objetos nuevos ----------------
def lamparita(d, g, x, y, k, t, seed=0, col=GOLD):
    """Lamparita colgante pequeña (farol de 8 lados) que titila; k 0..1."""
    if k <= 0: return
    a = int(255 * k); fl = 0.75 + 0.25 * math.sin(t * 5 + seed * 1.7)
    body = [(x - 11, y - 14), (x + 11, y - 14), (x + 15, y), (x + 11, y + 14), (x - 11, y + 14), (x - 15, y)]
    d.polygon([(p * S, q * S) for p, q in body], fill=col + (int(a * fl),), outline=CREAM + (a,), width=int(2 * S))
    d.polygon([((x - 8) * S, (y - 14) * S), ((x + 8) * S, (y - 14) * S), (x * S, (y - 24) * S)], fill=CREAM + (a,))
    d.polygon([((x - 7) * S, (y + 14) * S), ((x + 7) * S, (y + 14) * S), (x * S, (y + 22) * S)], fill=CREAM + (a,))
    g.ellipse([x - 46, y - 46, x + 46, y + 46], fill=(250, 225, 160, int(150 * k * fl)))

def nube_lamparas(d, g, cx, cy, alpha, t, n=7, ancho=1.0, hilos=1.0, suben=0.0, seed=4):
    """Nube clara con lamparitas colgando de hilos (como la vio Usaid). suben 0..1: las lámparas se sueltan y suben como estrellas."""
    if alpha <= 0 and suben <= 0: return
    rnd = random.Random(seed); k = alpha / 255
    for bx, by, r in [(-110, 14, 46), (-56, -20, 60), (8, -32, 70), (74, -14, 58), (126, 14, 44), (10, 16, 60)]:
        bx *= ancho; yy = cy + by + 4 * math.sin(t * 0.8 + bx)
        d.ellipse([(cx + bx - r) * S, (yy - r) * S, (cx + bx + r) * S, (yy + r) * S], fill=(228, 236, 234, int(alpha * 0.92)))
    g.ellipse([cx - 210 * ancho, cy - 120, cx + 210 * ancho, cy + 120], fill=(190, 250, 245, int(110 * k)))
    for i in range(n):
        lx = cx + (-130 + 260 * i / (n - 1)) * ancho + rnd.uniform(-8, 8)
        largo = rnd.uniform(60, 130); sw = 6 * math.sin(t * 1.3 + i)
        ly = cy + 40 + largo
        if suben > 0:                                   # se sueltan y suben (siguen en el cielo aunque la nube se vaya)
            u = seg(suben, i / (n + 3), i / (n + 3) + 0.5)
            tx = rnd.choice([rnd.uniform(70, 420), rnd.uniform(660, 1000)]); ly = lerp(ly, rnd.uniform(235, 295), u); lx = lerp(lx + sw, tx, u)
            if u > 0.85: star8(d, lx, ly, 9, t + i, alpha=int(230 * seg(u, 0.85, 1.0))); g.ellipse([lx - 30, ly - 30, lx + 30, ly + 30], fill=(150, 245, 238, int(90 * seg(u, 0.85, 1.0)))); continue
            lamparita(d, g, lx, ly, max(k, 0.5) * (1 - 0.6 * u), t, seed=i); continue
        d.line([((cx + (-130 + 260 * i / (n - 1)) * ancho) * S, (cy + 40) * S), ((lx + sw) * S, (ly - 22) * S)],
               fill=CREAM + (int(alpha * 0.55 * hilos),), width=int(2 * S))
        lamparita(d, g, lx + sw, ly, k, t, seed=i)

def caballo_inquieto(d, x, t, agit, lado=1, k=KH, calma=0.0):
    """Caballo que salta y patea cuando agit sube (0..1); calma 0..1 baja la cabeza tranquilo."""
    hop = 18 * agit * abs(math.sin(t * 5.2))
    pata = agit * (0.5 + 0.5 * math.sin(t * 7.0))
    cab = calma * 0.55 - agit * 0.1 * (0.5 + 0.5 * math.sin(t * 6))
    Z.caballo(d, x + lado * 4 * agit * math.sin(t * 9), k=k, t=t, lado=lado, pata=pata, cabeza=max(0, cab), y0=GY - hop)
    if agit > 0.3:                                                 # polvo bajo los cascos
        Z.polvo(d, x - 80, x + 80, agit * 0.3, t, seed=3 + lado)

# ---------------- línea de tiempo ----------------
def agit_der(t):
    a = 0.45 * seg(t, 0.0, 0.6)                                   # ya se mueve en el primer segundo
    a += 0.55 * seg(t, s2, s2 + 0.5)
    return min(1.0, a) * (1 - 0.35 * seg(t, th2, th2 + 1)) * (1 - seg(t, tfin, tfin + 1))

def frame(t):
    luz = seg(t, th + 2.2, th + 4.0); fin = seg(t, th3, th3 + 2.0)
    bright = 0.05 + 0.18 * luz + 0.3 * fin
    base, fg, d, glow, g = Z.base_frame(t, bright)
    Z.luna(d, g, 150, 640, r=26, alpha=170)
    # ---------- bajo el suelo: raíces de luz bajo el que recita ----------
    Z.roots(d, 0.2 * seg(t, s0 + 0.5, s1 + 1) + 0.3 * seg(t, s2, tq) + 0.5 * seg(t, th3, th3 + 2.4), x0=MR - 120,
            col=tuple(int(lerp(a, b, max(luz, fin))) for a, b in zip(CREAM, (150, 245, 238))))
    # ---------- IZQUIERDA: calla ----------
    calla = seg(t, s3, s3 + 0.6)
    Z.atril(d, g, ML + 96, GY, t, luz=0.0, alpha=200)
    figure(d, ML, Z.lerp_pose(Z.LEE, dict(Z.LEE, head=(24, -196)), calla), col=(210, 208, 200))
    caballo_inquieto(d, HL, t, 0.0, lado=-1, calma=0.3 + 0.7 * calla)
    Z.tumbar(d, 270, 1.0, GY, lado=1, escala=0.48)
    Z.manta(d, 300, 380, GY, alpha=235)
    if s3 < t < tq + 0.5:
        Z.corazon_luz(d, g, HL - 40, GY - 300 - 30 * seg(t, s3 + 0.5, s3 + 1.8), 12, alpha=200 * seg(t, s3 + 0.4, s3 + 0.8) * (1 - seg(t, tq, tq + 0.5)))
    # ---------- DERECHA: recita ----------
    mira = seg(t, th + 0.9, th + 1.6)
    pr = Z.lerp_pose(Z.LEE, LEE_MIRA, mira)
    figure(d, MR, Z.espejo(pr), col=tuple(int(lerp(a, b, 0.45 * max(luz, fin))) for a, b in zip(CREAM, (205, 255, 250))))
    Z.atril(d, g, MR - 96, GY, t, luz=1.0)
    rec = (1 - 0.6 * seg(t, th, th + 0.6) * (1 - seg(t, th + 2.0, th + 2.6)))
    Z.ondas(d, g, MR - 40, GY - 190, t, 0.9 * rec, rmax=300, n=3, periodo=2.2, arco=(190, 300))
    caballo_inquieto(d, HR, t, agit_der(t), lado=1)
    Z.tumbar(d, 820, 1.0, GY, lado=-1, escala=0.48)
    Z.manta(d, 710, 790, GY, alpha=235)
    # ---------- la nube con lámparas ----------
    baja = seg(t, th + 1.2, th + 3.2)
    if baja > 0:
        cy = lerp(620, 720, baja)
        nube_lamparas(d, g, 760, cy, 255 * baja * (1 - seg(t, tfin + 1.0, tfin + 2.6)), t, suben=seg(t, tfin - 0.2, tfin + 2.4))
        if th2 < t < tfin:                                       # destellos que bajan hacia el que recita
            for i in range(3):
                ph = ((t - th2) * 0.5 + i / 3) % 1
                Z.gota(d, g, lerp(700 + 60 * i, MR - 50, ph), lerp(820, GY - 200, ph), r=5, col=(170, 250, 242), alpha=220 * math.sin(math.pi * ph))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th2 - 0.4, th2)) + 0 * fin
    if la > 0: Z.labels(d, t, la, "SE CALLA", "RECITA", s2, th3 + 99, 46, days=("NOCHE 1", "NOCHE 1", "NOCHE 1"))
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ SU CABALLO", W / 2, 505, 40, al, track=0.22); spaced(d, "SE ASUSTABA?", W / 2, 570, 40, al, track=0.22)
    Z.subs(d, t, [(s1, s2 - 0.1, "SU HIJO DUERME AL LADO"), (s2, s3 - 0.1, "CUANDO RECITA, SALTA"),
                  (s3, tq - 0.1, "CUANDO CALLA, SE CALMA"), (th + 1.0, th2 - 0.1, "UNA NUBE LLENA DE LÁMPARAS")])
    Z.pregunta(d, t, tq, th + 0.6, "¿QUÉ ESTÁ VIENDO?")
    Z.fuente(d, t, th2 + 0.1, tfin - 0.1, ["«ERAN ÁNGELES:", "SE ACERCABAN", "POR TU VOZ»"], "SAHIH AL-BUJARI 5018", ref_t=2.4)
    Z.final(d, t, tfin, "CUANDO LEES EL CORÁN,", "NO LEES SOLO.", task, "¿QUÉ SURA LEES", "ANTES DE DORMIR?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
