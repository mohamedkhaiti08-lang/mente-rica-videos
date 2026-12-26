# Estilo Noche · CON CASCOS vs ESCUCHA · "¿Sabes qué está haciendo ahora mismo… la piedra que tienes al lado?"
# Fuente: Corán 17:44 (sura Al-Isra) — los siete cielos y la tierra le glorifican; no hay nada que no le glorifique
# con alabanzas, pero no entendéis su glorificación. Comprobado en quran.com.
# EXPLORAR (lunes 28 dic, 18:00): «cielo y naturaleza» (lluvia 3.084 TikTok / 3.376 IG; sol y sombra 3.021 IG; viento 1.234 IG):
# lo que ves cada día y lo que el Corán dice de ello, con gancho «¿Sabes qué…?» y un objeto concreto (la piedra). Vídeo corto (≈27 s)
# con el giro antes del segundo 15.
# Un parque de noche: piedras, un árbol con un pájaro y estrellas. Uno camina con cascos a tope (notas + burbuja de ruido gris);
# el otro se para con la mano en la oreja. Día 10: más volumen. «¿QUÉ HAY QUE OÍR?» → todo empieza a soltar anillos de luz
# (piedras, árbol, pájaro, estrellas); en la burbuja gris del de los cascos rebotan. Día 30: se quita los cascos y dice «Subhanallah».
# Objetos nuevos (también en piezas.py): anillo_tasbih (anillos de alabanza que salen de una cosa), burbuja_ruido, ESCUCHA, QUITA_CASCOS.
# Uso: python3 2026-12-28-1800-piedra-alaba.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced, star8

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué está haciendo ahora mismo… la piedra que tienes al lado?",
         "Dos caminan de noche. Uno, con los cascos a tope.",
         "El otro se para… y escucha.",
         "Día diez. Más volumen. No oye nada.",
         "¿Qué hay que oír?",
         "Dice Alá en el Corán: no hay nada que no le glorifique… pero no entendéis su glorificación.",
         "La piedra, el árbol, el pájaro… las estrellas.",
         "Día treinta. Se quita los cascos… y dice: Subjanalá.",
         "¿Y tú? ¿Cuándo dijiste Subjanalá por última vez?"]
PAUSAS = [0.3, 0.3, 0.35, 0.4, 1.2, 0.3, 0.4, 0.4, 1.1]
def SFX(s): return [dict(t=s[5] + 0.1, f=660, dur=2.0, v=0.07), dict(t=s[5] + 0.25, f=990, dur=2.0, v=0.05),
                    dict(t=s[6] + 0.1, f=1320, dur=0.8, v=0.04), dict(t=s[6] + 1.2, f=1320, dur=0.8, v=0.04),
                    dict(t=s[7] + 1.8, f=990, dur=1.6, v=0.05)]
GUION = os.path.join(HERE, "2026-12-28-1800-piedra-alaba.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.12)
s0, s1, s2, t10, tq, th, th2, t30, task = starts
tfin = t30 + 0.6
print("DUR", DUR, starts)

XL, XR, TX = 250, 810, 540
TEAL_L = (150, 245, 238)
ESCUCHA = dict(P["stand"]); ESCUCHA.update(re=(38, -246), rh=(40, -296), head=(-6, -300))         # se para, mano en la oreja
QUITA_CASCOS = dict(P["stand"]); QUITA_CASCOS.update(le=(-48, -270), lh=(-40, -330), re=(48, -270), rh=(40, -330))   # se quita los cascos
PIEDRAS = [(95, 22, 0.3), (395, 20, 1.1), (665, 34, 2.0), (965, 22, 2.6), (585, 15, 0.7)]   # x, radio, giro
STAR_R = [(90, 770), (300, 800), (985, 750), (760, 790), (60, 690), (1010, 700)]                         # estrellas que alaban (lejos de los textos)

# ---------------- objetos nuevos ----------------
def anillo_tasbih(d, g, x, y, t, k, rmax=120, n=2, periodo=1.8, fase=0.0, col=TEAL_L, ry=1.0, bloqueo=None):
    """Anillos de alabanza que salen de una cosa (piedra, árbol, pájaro, estrella) y se apagan al crecer.
    bloqueo=(bx, by, br): los anillos no se dibujan dentro de esa burbuja (rebotan en el ruido)."""
    if k <= 0: return
    for i in range(n):
        ph = ((t + fase) / periodo + i / n) % 1
        r = 10 + ph * rmax; a = int(230 * k * (1 - ph))
        if a <= 3: continue
        if bloqueo is not None:
            bx, by, br = bloqueo
            if math.hypot(x - bx, y - by) < br + r * 0.6:              # el anillo toca la burbuja: se queda en chispas
                a = int(a * 0.35)
        d.ellipse([(x - r) * S, (y - r * ry) * S, (x + r) * S, (y + r * ry) * S], outline=col + (a,), width=int(3 * S))
        if i == 0:
            for j in range(4):
                ang = j * math.pi / 2 + t * 0.6 + fase
                star8(d, x + r * math.cos(ang), y + r * ry * math.sin(ang), 5, t + j, alpha=a)
    g.ellipse([x - 40, y - 40, x + 40, y + 40], fill=(110, 240, 232, int(90 * k)))

def burbuja_ruido(d, g, x, y, r, k, t, col=(120, 116, 132)):
    """Burbuja gris de ruido alrededor de la cabeza (los cascos a tope): no deja pasar nada."""
    if k <= 0: return
    a = int(200 * k)
    for i in range(3):
        rr = r + 6 * i + 4 * math.sin(t * 6 + i * 2)
        d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], outline=col + (int(a * (1 - 0.28 * i)),), width=int(4 * S))
    rnd = random.Random(7)
    for i in range(10):                                         # garabatos de ruido dentro
        ang = rnd.uniform(0, 6.28) + t * 1.5; rr = rnd.uniform(0.75, 0.95) * r
        px, py = x + rr * math.cos(ang), y + rr * math.sin(ang)
        d.line([((px - 6) * S, (py - 4) * S), ((px + 6) * S, (py + 4) * S)], fill=col + (int(a * 0.8),), width=int(3 * S))

# ---------------- línea de tiempo ----------------
def frame(t):
    alaba = seg(t, th + 0.2, th + 1.6); fin = seg(t, t30 + 0.6, t30 + 2.2)
    bright = 0.05 + 0.2 * alaba + 0.3 * fin
    base, fg, d, glow, g = Z.base_frame(t, bright)
    Z.luna(d, g, 960, 640, r=26, alpha=170)
    # ---------- bajo el suelo ----------
    Z.roots(d, 0.2 * seg(t, s2 + 0.4, t10 + 1) + 0.3 * seg(t, th, th2 + 1) + 0.5 * seg(t, t30, t30 + 2.4), x0=XR,
            col=tuple(int(lerp(a, b, max(alaba, fin))) for a, b in zip(CREAM, TEAL_L)))
    Z.roots(d, 0.6 * seg(t, t30 + 0.8, t30 + 3.0), x0=XL, col=TEAL_L)
    # ---------- árbol y pájaro ----------
    cx, cy, cr = Z.arbol(d, g, TX, 230, 0.6, t, luz=0.6 * alaba)
    bird = (TX + 130, cy - 34)
    d.line([(TX * S, (cy + 40) * S), ((TX + 120) * S, (cy - 26) * S)], fill=CREAM + (255,), width=int(6 * S))
    Z.pajaro(d, bird[0], bird[1] + 3 * math.sin(t * 2), t, k=1.1, lado=-1, aleteo=0.25)
    # ---------- piedras ----------
    pulso0 = (0.6 + 0.35 * seg(t, 0.0, 0.4)) * (1 - seg(t, s1, s1 + 0.5))      # la piedra del gancho brilla en el primer segundo
    for i, (px, r, rot) in enumerate(PIEDRAS):
        col = tuple(int(lerp(a, b, 0.6 * alaba)) for a, b in zip((92, 86, 96), (150, 240, 228)))
        Z.piedra(d, px, GY - r + 2, r=r, rot=rot, col=col)
    # ---------- ruido de los cascos ----------
    puesta = 1 - seg(t, t30 + 0.1, t30 + 0.9)
    vol = (0.55 + 0.45 * seg(t, t10, t10 + 0.6)) * seg(t, s1 + 0.2, s1 + 0.8) * puesta
    hx, hy = XL, GY - 300
    burb = (hx, hy, 70)
    burbuja_ruido(d, g, hx, hy, 70, seg(t, t10, t10 + 0.6) * puesta, t)
    # ---------- anillos de alabanza ----------
    blk = burb if puesta > 0.5 and t > t10 else None
    anillo_tasbih(d, g, 665, GY - 30, t, max(pulso0, 0.35 * seg(t, s2 + 0.6, s2 + 1.4) * (1 - seg(t, t10, t10 + 0.4))), rmax=110, bloqueo=blk)
    for i, (px, r, rot) in enumerate(PIEDRAS):
        anillo_tasbih(d, g, px, GY - r, t, alaba, rmax=130, fase=i * 0.37, bloqueo=blk)
    hi = lambda a, b: 1 + 0.6 * seg(t, a, a + 0.3) * (1 - seg(t, b, b + 0.4))                 # resalta cada cosa al nombrarla
    w = (th2 - 0.0)
    anillo_tasbih(d, g, cx, cy - 10, t, alaba * 0.9 * hi(w + 0.9, w + 1.8), rmax=230, n=3, periodo=2.4, fase=0.5, bloqueo=blk)
    anillo_tasbih(d, g, bird[0], bird[1], t, alaba * hi(w + 1.6, w + 2.6), rmax=90, fase=0.9)
    for i, (sx, sy) in enumerate(STAR_R):
        k_ = alaba * seg(t, th + 1.0 + 0.3 * i, th + 1.8 + 0.3 * i) * hi(w + 2.3, w + 3.4)
        star8(d, sx, sy, 10, t + i, alpha=int(255 * k_))
        anillo_tasbih(d, g, sx, sy, t, 0.8 * k_, rmax=80, fase=i * 0.5)
    # ---------- IZQUIERDA: con cascos ----------
    quita = seg(t, t30 + 0.1, t30 + 0.9) * (1 - seg(t, t30 + 1.5, t30 + 2.1))
    walk = (1 - seg(t, t30, t30 + 0.4))
    pl = Z.walk_pose(t * 3.2, amp=0.55 * walk) if walk > 0 else P["stand"]
    pl = Z.lerp_pose(pl, QUITA_CASCOS, quita)
    if t > t30 + 1.5: pl = Z.lerp_pose(pl, Z.MIRA_ARRIBA, seg(t, t30 + 1.5, t30 + 2.1))
    gris = 0.3 * seg(t, t10, tq) * puesta
    figure(d, XL, pl, col=tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, (130, 128, 138))))
    cyc = lerp(0, -40, seg(t, t30 + 0.1, t30 + 0.9))
    if t < t30 + 1.4:
        Z.cascos(d, XL + pl["head"][0], GY + pl["head"][1] + cyc, alpha=255 * seg(t, s1 - 0.6, s1 + 0.4) * (1 - seg(t, t30 + 1.0, t30 + 1.4)))
    Z.notas(d, XL + 50, GY - 340, t, vol, seed=3, n=3 + int(3 * vol))
    Z.barra_volumen(d, XL - 60, GY - 440, vol, alpha=255 * seg(t, s1 + 0.2, s1 + 0.6) * puesta)
    if t > t30 + 1.6:
        Z.palabras_suben(d, g, "SUBHANALLAH", XL, GY - 400, seg(t, t30 + 1.8, t30 + 3.6), t, size=28, alpha=255 * (1 - seg(t, task - 0.2, task + 0.3)))
    # ---------- DERECHA: se para y escucha ----------
    para = seg(t, s2, s2 + 0.6)
    pr = Z.walk_pose(t * 3.2, amp=0.55 * (1 - para)) if para < 1 else P["stand"]
    pr = Z.lerp_pose(pr, ESCUCHA, para)
    if t > th2 + 3.0: pr = Z.lerp_pose(pr, Z.MANOS_CIELO, seg(t, th2 + 3.0, th2 + 3.6))
    figure(d, XR, pr, col=tuple(int(lerp(a, b, 0.45 * max(alaba, fin))) for a, b in zip(CREAM, (205, 255, 250))))
    if fin > 0:
        Z.haz_estrella(g, W / 2, 190, 120, 960, t, alpha=200 * fin)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.1, tfin + 0.3))
    if la > 0: Z.labels(d, t, min(255, la), "CON CASCOS", "ESCUCHA", t10, t30, 46, lx=XL + 20, rx=XR - 30)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ ESTÁ HACIENDO", W / 2, 505, 40, al, track=0.22); spaced(d, "ESA PIEDRA?", W / 2, 570, 40, al, track=0.22)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO, CON LOS CASCOS A TOPE"), (s2, t10 - 0.1, "EL OTRO SE PARA Y ESCUCHA"),
                  (t10, tq - 0.1, "MÁS VOLUMEN. NO OYE NADA"),
                  (th2, th2 + 0.9, "LA PIEDRA"), (th2 + 0.9, th2 + 1.6, "EL ÁRBOL"), (th2 + 1.6, th2 + 2.3, "EL PÁJARO"),
                  (th2 + 2.3, t30 - 0.1, "LAS ESTRELLAS")], y=600)
    Z.pregunta(d, t, tq, th + 0.2, "¿QUÉ HAY QUE OÍR?")
    Z.fuente(d, t, th + 0.2, th2, ["«NO HAY NADA QUE NO", "LE GLORIFIQUE… PERO", "NO ENTENDÉIS SU", "GLORIFICACIÓN»"], "CORÁN 17:44", ref_t=2.6)
    Z.final(d, t, tfin + 0.3, "TODO LE ALABA.", "¿Y TÚ?", task, "¿CUÁNDO DIJISTE SUBHANALLAH", "POR ÚLTIMA VEZ?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
