# Estilo Noche · A MEDIAS vs COMPLETO · "¿Sabes por qué un musulmán hace el wudu… con agua helada?"
# Fuente: Sahih Muslim 251a (Abu Huraira) — «¿Queréis que os diga con qué borra Allah las faltas y eleva los grados? Hacer bien
# el wudu cuando cuesta, dar muchos pasos a las mezquitas y esperar la oración después de la oración». Comprobado en sunnah.com.
# APUESTA SEGURA (miércoles 30 dic, 12:00): «estación + gesto de un musulmán» con «¿Sabes por qué un musulmán…?» (lluvia 3.098
# TikTok / 3.582 IG; sol y sombra 3.152 IG; viento 1.235 IG y 66 compartidos). Pleno invierno: todo el mundo nota el agua helada.
# Noche de helada: dos lavabos con carámbanos y un termómetro a 2 °C en medio. Los dos llevan manchas oscuras (las faltas).
# Uno moja la punta de los dedos («¡UF, QUÉ FRÍA!») y se aparta abrazándose; el otro tirita pero lava cada parte y cada gota
# se lleva una mancha que se hunde y desaparece bajo el suelo. Día 10: -1 °C. «¿PARA QUÉ SUFRIR?» → hadiz: las gotas se vuelven
# luz. Día 30: bajo sus pies suben escalones de luz (los grados) y le elevan; el otro sigue abajo con sus manchas.
# Objetos nuevos (también en piezas.py): termometro, carambanos, escarcha, vaho, manchas_cuerpo, pedestal_grados.
# Uso: python3 2026-12-30-1200-wudu-frio.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán hace el wudu… con agua helada?",
         "Dos grados. Uno se moja la punta de los dedos… y se aparta.",
         "El otro tirita… pero se lava bien. Cada parte.",
         "Día diez. Bajo cero.",
         "¿Para qué sufrir?",
         "El Profeta, la paz sea con él, dijo: hacer bien el wudu cuando cuesta…",
         "borra las faltas… y eleva los grados.",
         "Día treinta. Cada gota fría… le ha subido un escalón.",
         "Cuanto más cuesta… más sube.",
         "¿Y tú? ¿Te lavas bien… aunque el agua esté helada?"]
PAUSAS = [0.3, 0.35, 0.4, 0.35, 1.3, 0.25, 0.45, 0.4, 0.4, 1.3]
def SFX(s): return [dict(t=s[5] + 0.3, f=660, dur=2.0, v=0.06), dict(t=s[6] + 0.1, f=990, dur=1.6, v=0.05),
                    dict(t=s[7] + 0.9, f=660, dur=1.2, v=0.05), dict(t=s[7] + 1.6, f=880, dur=1.2, v=0.05),
                    dict(t=s[7] + 2.3, f=1100, dur=1.2, v=0.05), dict(t=s[7] + 3.0, f=1320, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-30-1200-wudu-frio.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.06)
s0, s1, s2, t10, tq, th, th2, t30, tfin, task = starts
print("DUR", DUR, starts)

XL, XR = 220, 860
LAVL, LAVR = 340, 730
TERM_X = 535
TEAL_L = (150, 245, 238)
GRIS = (122, 120, 134)
HIELO = (200, 232, 245)
MANCHA = (40, 36, 50)

# ---------------- objetos nuevos ----------------
def termometro(d, g, x, y_bot, temp, alpha=255, col=CREAM, h=250):
    """Termómetro de líneas apoyado en el suelo (bulbo en y_bot). temp en °C (-5..10): sube/baja la columna y escribe la cifra."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,)
    top = y_bot - h; r = 26
    d.rounded_rectangle([(x - 14) * S, top * S, (x + 14) * S, (y_bot - r + 6) * S], radius=14 * S, fill=(22, 28, 36, a), outline=c, width=int(4 * S))
    d.ellipse([(x - r) * S, (y_bot - 2 * r) * S, (x + r) * S, y_bot * S], fill=(22, 28, 36, a), outline=c, width=int(4 * S))
    k = max(0.04, min(1.0, (temp + 5) / 15))
    lvl = (y_bot - r) - k * (h - r - 18)
    fc = (110, 200, 240, a)
    d.ellipse([(x - r + 9) * S, (y_bot - 2 * r + 9) * S, (x + r - 9) * S, (y_bot - 9) * S], fill=fc)
    d.rectangle([(x - 6) * S, lvl * S, (x + 6) * S, (y_bot - r) * S], fill=fc)
    for i in range(6):                                            # marcas
        yy = top + 24 + i * (h - 70) / 5
        d.line([((x + 14) * S, yy * S), ((x + 26) * S, yy * S)], fill=c, width=int(3 * S))
    g.ellipse([x - 40, y_bot - 60, x + 40, y_bot + 10], fill=(110, 200, 240, int(70 * alpha / 255)))
    txt = f"{temp:+.0f} °C".replace("+", "") if temp != 0 else "0 °C"
    spaced(d, txt, x, top - 34, 34, alpha, track=0.18, col=HIELO)

def carambanos(d, x0, x1, y, alpha=255, n=6, largo=34, t=0.0, seed=2, col=HIELO):
    """Carámbanos colgando de un borde horizontal (x0..x1, y), con un brillo que recorre las puntas."""
    if alpha <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        xx = lerp(x0, x1, (i + 0.5) / n) + rnd.uniform(-4, 4); L = largo * rnd.uniform(0.5, 1.1)
        d.polygon([((xx - 6) * S, y * S), ((xx + 6) * S, y * S), (xx * S, (y + L) * S)], fill=col + (int(alpha * 0.9),))
        b = max(0.0, math.sin(t * 2.2 - i * 0.9))
        if b > 0.8: d.ellipse([(xx - 3) * S, (y + L - 5) * S, (xx + 3) * S, (y + L + 1) * S], fill=(255, 255, 255, int(alpha * (b - 0.8) * 5)))

def escarcha(d, t, alpha=255, n=16, seed=9, col=HIELO, x0=40, x1=1040):
    """Cristalitos de hielo (estrellas de 6 brazos) sobre la línea del suelo, que destellan despacio."""
    if alpha <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(x0, x1); y = GY - rnd.uniform(4, 16); r = rnd.uniform(6, 12)
        a = alpha * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 1.6 + i * 1.7)))
        for k in range(3):
            ang = k * math.pi / 3
            d.line([((x - r * math.cos(ang)) * S, (y - r * math.sin(ang)) * S), ((x + r * math.cos(ang)) * S, (y + r * math.sin(ang)) * S)],
                   fill=col + (int(a),), width=int(2.5 * S))

def vaho(d, x, y, t, k, lado=1, periodo=2.2, fase=0.0, col=(225, 232, 240)):
    """Vaho de la respiración: nubecilla que sale de la boca (x, y) hacia el lado y se deshace. k 0..1 intensidad."""
    if k <= 0: return
    ph = ((t + fase) % periodo) / periodo
    if ph > 0.6: return
    u = ph / 0.6
    for j in range(3):
        rr = (8 + 10 * u) * (1 - 0.2 * j); xx = x + lado * (14 + 46 * u + 12 * j); yy = y - 8 * u - 5 * j
        d.ellipse([(xx - rr) * S, (yy - rr) * S, (xx + rr) * S, (yy + rr) * S], fill=col + (int(110 * k * (1 - u)),))

MANCHAS = [("neck", "hip", 0.35, 6), ("neck", "hip", 0.7, -5), ("le", "lh", 0.5, 4), ("re", "rh", 0.45, -4),
           ("hip", "lk", 0.5, 5), ("hip", "rk", 0.55, -5), ("neck", "le", 0.6, 0), ("lk", "lf", 0.5, 3)]
def manchas_cuerpo(d, x, p, quedan, y0=GY, col=MANCHA, alpha=255, r=7):
    """Manchas oscuras pegadas al cuerpo de una figura (las faltas). quedan: lista de 0..1 por mancha (1 = entera)."""
    for (a, b, u, off), q in zip(MANCHAS, quedan):
        if q <= 0: continue
        px = x + lerp(p[a][0], p[b][0], u) + off * 0.4; py = y0 + lerp(p[a][1], p[b][1], u)
        rr = r * (0.4 + 0.6 * q)
        d.ellipse([(px - rr) * S, (py - rr) * S, (px + rr) * S, (py + rr) * S], fill=col + (int(alpha * q),))

def mancha_cae(d, x, y, u, col=MANCHA, r=8):
    """Una mancha que se suelta en (x, y), cae al suelo y se hunde en la tierra hasta desaparecer (u 0..1)."""
    if u <= 0 or u >= 1: return
    yy = y + (GY + 140 - y) * (u ** 1.6); a = 255 * (1 - seg(u, 0.7, 1.0))
    rr = r * (1 - 0.5 * u)
    d.ellipse([(x - rr) * S, (yy - rr) * S, (x + rr) * S, (yy + rr) * S], fill=col + (int(a),))

def pedestal_grados(d, g, x, n, k, ancho=190, alto=42, col=(130, 240, 232)):
    """Escalones de luz apilados bajo una figura (los grados que le elevan). k 0..1 cuántos (de n). Devuelve la altura actual."""
    h = 0.0
    for i in range(n):
        q = max(0.0, min(1.0, k * n - i))
        if q <= 0: break
        hh = alto * q; y1 = GY - h; y0 = y1 - hh
        if hh < 8: break
        w = ancho * (1 - 0.08 * i)
        d.rounded_rectangle([(x - w / 2) * S, y0 * S, (x + w / 2) * S, (y1 - 3) * S], radius=6 * S, fill=(20, 60, 66, int(235 * q)), outline=col + (int(255 * q),), width=int(4 * S))
        g.rectangle([x - w / 2, y0 - 10, x + w / 2, y1 + 6], fill=col + (int(90 * q),))
        h += hh
    return h

# ---------------- poses ----------------
FROTA = dict(P["stand"]); FROTA.update(head=(30, -282), neck=(20, -248), hip=(-6, -128), le=(40, -196), lh=(96, -196), re=(30, -206), rh=(78, -214))  # se frota el antebrazo sobre el lavabo
MOJA = dict(P["stand"]); MOJA.update(head=(22, -290), neck=(14, -254), re=(52, -214), rh=(104, -206))   # alarga una mano y moja la punta de los dedos
def lavado(u):
    """Ciclo del wudu sobre el lavabo (mirando a la derecha): manos bajo el chorro → cara → antebrazos, en bucle de 3 s."""
    ph = u % 3.0
    if ph < 1.0: return Z.lerp_pose(FROTA, Z.COGE_AGUA, seg(ph, 0, 0.35))
    if ph < 2.0: return Z.lerp_pose(Z.COGE_AGUA, LAVA_CARA, seg(ph, 1.0, 1.35))
    return Z.lerp_pose(LAVA_CARA, FROTA, seg(ph, 2.0, 2.35))
LAVA_CARA = dict(P["stand"]); LAVA_CARA.update(head=(34, -276), neck=(22, -242), hip=(-8, -126), le=(34, -196), lh=(62, -252), re=(52, -190), rh=(72, -246))

def quedan_R(t):
    """Manchas que le quedan al de la derecha: se va soltando una cada ~1,4 s mientras se lava (y las últimas con el hadiz)."""
    out = []
    for i in range(8):
        tt = (s2 + 0.9 + 1.35 * i) if i < 4 else (t10 + 0.6 + 1.2 * (i - 4)) if i < 6 else (th + 0.6 + 1.1 * (i - 6))
        out.append(1 - seg(t, tt, tt + 0.25))
    return out, [(s2 + 0.9 + 1.35 * i) if i < 4 else (t10 + 0.6 + 1.2 * (i - 4)) if i < 6 else (th + 0.6 + 1.1 * (i - 6)) for i in range(8)]

# ---------------- línea de tiempo ----------------
def frame(t):
    luz = seg(t, th + 0.2, th + 1.6)
    sube = seg(t, t30 + 0.8, t30 + 3.6)
    bright = 0.04 + 0.12 * luz + 0.3 * sube
    base, fg, d, glow, g = Z.base_frame(t, bright)
    frio = 0.6 + 0.4 * seg(t, t10, t10 + 1.0) - 0.5 * sube
    Z.copos(d, t, 70 * frio, n=40, seed=33)
    escarcha(d, t, 230 * (1 - 0.6 * sube))
    temp = 2 - 3 * seg(t, t10, t10 + 1.0)
    termometro(d, g, TERM_X, GY - 4, temp, alpha=255 * (1 - seg(t, tfin - 0.6, tfin)))
    # ---------- lavabos ----------
    for lx, k_ag in ((LAVL, max(seg(t, s1 + 0.2, s1 + 0.4) * (1 - seg(t, s1 + 1.6, s1 + 1.9)), seg(t, t10 + 0.2, t10 + 0.4) * (1 - seg(t, t10 + 1.4, t10 + 1.7)))),
                     (LAVR, seg(t, s2, s2 + 0.3) * (1 - seg(t, t30 + 0.2, t30 + 0.6)))):
        alv = 255 if lx == LAVL else 255 * (1 - seg(t, t30 + 0.2, t30 + 0.9))
        Z.lavabo(d, g, lx, t, agua=k_ag, alpha=alv)
        carambanos(d, lx - 60, lx + 60, GY - 150 + 4, alpha=alv * (1 - 0.7 * sube), t=t, seed=lx)
    # ---------- bajo el suelo ----------
    Z.humo_dentro(d, XL + 40, 0.25 + 0.25 * seg(t, s1 + 1.5, s1 + 3) + 0.2 * seg(t, t10 + 1.4, t10 + 2.5), t)
    Z.roots(d, 0.2 * seg(t, s2 + 1, t10) + 0.25 * seg(t, t10, tq) + 0.55 * seg(t, t30 + 0.5, t30 + 3.5), x0=XR,
            col=tuple(int(lerp(a, b, max(luz, sube))) for a, b in zip(CREAM, TEAL_L)))
    # ---------- IZQUIERDA: a medias ----------
    dab = max(seg(t, s1 + 0.2, s1 + 0.6) * (1 - seg(t, s1 + 1.2, s1 + 1.5)), seg(t, t10 + 0.2, t10 + 0.5) * (1 - seg(t, t10 + 1.0, t10 + 1.3)))
    abraza = max(seg(t, s1 + 1.3, s1 + 1.8), seg(t, t10 + 1.1, t10 + 1.5) if t > t10 else 0.0) * (1 - seg(t, t10, t10 + 0.25) * (1 - seg(t, t10 + 1.1, t10 + 1.5)))
    pl = Z.lerp_pose(Z.lerp_pose(P["stand"], Z.FRIO, abraza), MOJA, dab)
    xl = XL - 30 * abraza
    temb = (2 + 3 * abraza) * math.sin(t * 38)
    gris = 0.15 + 0.3 * seg(t, t10 + 1.2, tq)
    colL = tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, GRIS))
    figure(d, xl + temb, pl, col=colL)
    manchas_cuerpo(d, xl + temb, pl, [1.0] * 8)
    vaho(d, xl + temb + pl["head"][0] + 20, GY + pl["head"][1] + 6, t, 0.8 * frio, lado=1, fase=0.3)
    for a_, b_, txt in ((s1 + 1.2, s2 - 0.2, "¡UF, QUÉ FRÍA!"), (t10 + 1.0, tq - 0.2, "¡PARA LUEGO!")):
        al = 255 * seg(t, a_, a_ + 0.25) * (1 - seg(t, b_ - 0.2, b_))
        Z.bocadillo(d, XL + 70, GY - 455, txt, alpha=al, size=28, cola=-1)
    # ---------- DERECHA: completo ----------
    quedan, tsuelta = quedan_R(t)
    if t < s2 + 0.2:
        pr = Z.lerp_pose(P["stand"], Z.FRIO, 0.4)
    elif t < t30 + 0.4:
        pr = Z.espejo(lavado(t - (s2 + 0.2)))
    else:
        pr = Z.lerp_pose(Z.espejo(lavado(t30 + 0.4 - (s2 + 0.2))), P["stand"], seg(t, t30 + 0.4, t30 + 0.9))
        if t > tfin - 0.6: pr = Z.lerp_pose(pr, Z.MANOS_CIELO, seg(t, tfin - 0.6, tfin))
    tembR = (3.5 * frio) * math.sin(t * 41 + 1) * (1 - seg(t, t30 + 0.4, t30 + 1.0))
    h_ped = pedestal_grados(d, g, XR, 4, seg(t, t30 + 0.8, t30 + 3.4))
    colR = tuple(int(lerp(a, b, 0.5 * max(luz, sube))) for a, b in zip(CREAM, (205, 255, 250)))
    Z.mini_figure(d, XR + tembR, pr, k=1.0, col=colR, y0=GY - h_ped)
    manchas_cuerpo(d, XR + tembR, pr, quedan, y0=GY - h_ped)
    for i, ts in enumerate(tsuelta):                                   # cada gota se lleva una mancha
        a_, b_, u_, off = MANCHAS[i]; p0 = Z.espejo(lavado(max(0, ts - (s2 + 0.2))))
        mx = XR + lerp(p0[a_][0], p0[b_][0], u_) + off * 0.4; my = GY + lerp(p0[a_][1], p0[b_][1], u_)
        mancha_cae(d, mx, my, seg(t, ts, ts + 1.6))
        if ts <= t < ts + 0.7: Z.gota(d, g, mx - 6, my + 30 * seg(t, ts, ts + 0.7) * 2, r=7, col=HIELO if t < th else TEAL_L, alpha=230)
    if s2 + 0.3 < t < t30 + 0.4:                                       # gotas que caen al lavabo
        for i in range(3):
            ph = (t * 1.4 + i / 3) % 1
            Z.gota(d, g, LAVR + 30 - 14 * i, GY - 230 + 90 * ph, r=6, col=HIELO if t < th else TEAL_L, alpha=220 * (1 - ph))
    vaho(d, XR + pr["head"][0] - 20, GY - h_ped + pr["head"][1] + 6, t, 0.8 * frio, lado=-1, fase=1.1)
    if max(luz, sube) > 0:
        g.ellipse([XR - 150, GY - h_ped - 380, XR + 150, GY + 20], fill=(80, 230, 225, int(70 * max(luz, sube))))
        Z.haz_estrella(g, W / 2, 190, XR - 160, XR + 160, t, alpha=200 * sube)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, min(255, la), "A MEDIAS", "COMPLETO", t10, t30, 46, lx=XL + 60, rx=XR - 70)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ UN MUSULMÁN", W / 2, 505, 40, al, track=0.22); spaced(d, "SE LAVA CON AGUA HELADA?", W / 2, 570, 40, al, track=0.22)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO SE MOJA LA PUNTA DE LOS DEDOS"), (s2, t10 - 0.1, "EL OTRO TIRITA… Y SE LAVA BIEN"),
                  (t10, tq - 0.1, "BAJO CERO"), (t30, tfin - 0.1, "CADA GOTA FRÍA, UN ESCALÓN")])
    Z.pregunta(d, t, tq, th - 0.05, "¿PARA QUÉ SUFRIR?")
    Z.fuente(d, t, th + 0.1, t30, ["ALLAH BORRA LAS FALTAS", "Y ELEVA LOS GRADOS CON:", "«HACER BIEN EL WUDU", "CUANDO CUESTA»"], "SAHIH MUSLIM 251", ref_t=2.4)
    Z.final(d, t, tfin, "CUANTO MÁS CUESTA,", "MÁS SUBE.", task, "¿TE LAVAS BIEN AUNQUE", "EL AGUA ESTÉ HELADA?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
