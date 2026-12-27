# Estilo Noche · MAL PRESAGIO vs REZA · "¿Sabes qué hace un musulmán… cuando el sol se apaga en pleno día?"
# Fuente: Sahih al-Bujari 1043 (al-Mughira ibn Shu'ba) — el día que murió Ibrahim, el hijo del Profeta (la paz sea con él), hubo
# un eclipse y la gente dijo que era por su muerte. Él dijo: «el sol y la luna no se eclipsan por la muerte ni por la vida de nadie;
# cuando lo veáis, rezad y pedid a Allah». Comprobado en sunnah.com.
# APUESTA SEGURA (martes 29 dic, 18:00): «cielo y naturaleza» con «¿Sabes qué hace un musulmán…?» y una sunnah que casi nadie conoce,
# lo que más ha funcionado (lluvia 3.092 TikTok / 3.505 IG; sol y sombra 3.102 IG; viento 1.235 IG y 66 compartidos).
# El contador va por minutos (MINUTO 1 → 10 → 30) porque todo pasa durante un eclipse.
# Mediodía: la luna empieza a morder el sol. Uno lo graba y grita «¡ES UNA SEÑAL!»; el otro guarda el móvil y se pone a rezar.
# Minuto 10: eclipse total, se hace de noche y salen las estrellas; al primero le rodean los «?» del miedo. «¿ES UN AVISO?» →
# la historia de Ibrahim: una pequeña multitud gris dice «¡ES POR SU MUERTE!»; el hadiz; «rezad»: todos se postran.
# Minuto 30: la luna se aparta, vuelve la luz y el cielo se ilumina en turquesa.
# Objetos nuevos (también en piezas.py): sol_eclipse (sol con la luna delante, corona y anillo de diamante), ciclo_oracion (pose de rezo
# que pasa de pie → inclinado → postrado).
# Uso: python3 2026-12-29-1800-eclipse.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced, star8

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué hace un musulmán… cuando el sol se apaga en pleno día?",
         "Eclipse. Uno lo graba: ¡es una señal, algo malo va a pasar!",
         "El otro guarda el móvil… y se pone a rezar.",
         "Minuto diez. De noche… a mediodía.",
         "¿Es un aviso?",
         "El día que murió Ibrahim, el hijo del Profeta, la paz sea con él, el sol se apagó. Y la gente dijo: es por su muerte.",
         "Él acababa de perder a su hijo… y dijo: el sol y la luna no se apagan por la muerte ni por la vida de nadie.",
         "Cuando lo veáis, rezad y pedid a Alá.",
         "Minuto treinta. Vuelve la luz.",
         "¿Y tú? ¿Sabías que hay una oración del eclipse?"]
PAUSAS = [0.3, 0.3, 0.35, 0.35, 1.0, 0.3, 0.35, 0.4, 0.35, 0.9]
def SFX(s): return [dict(t=s[3] + 0.2, f=440, dur=2.2, v=0.05), dict(t=s[6] + 0.1, f=660, dur=2.0, v=0.06),
                    dict(t=s[7] + 0.1, f=660, dur=2.0, v=0.07), dict(t=s[7] + 0.25, f=990, dur=2.0, v=0.05),
                    dict(t=s[8] + 0.9, f=1320, dur=1.2, v=0.05)]
GUION = os.path.join(HERE, "2026-12-29-1800-eclipse.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.18)
s0, s1, s2, t10, tq, th, th2, th3, t30, task = starts
tfin = t30 + 1.6
print("DUR", DUR, starts)

XL, XR = 240, 830
SX, SY, SR = 540, 815, 88
TEAL_L = (150, 245, 238)
GRIS = (128, 126, 138)
SOL = (252, 206, 130)
DIAS = ("MINUTO 1", "MINUTO 10", "MINUTO 30")

# ---------------- objetos nuevos ----------------
def sol_eclipse(d, g, x, y, r, cov, t, alpha=255, col=SOL, luna_col=(10, 14, 20), corona_col=(205, 250, 245)):
    """Sol con la luna delante. cov 0..1: 0 la luna fuera (a la derecha), 1 eclipse total (corona + anillo de diamante),
    y de 1 a 2 la luna sigue hacia la izquierda y el sol vuelve."""
    a = int(alpha)
    tot = max(0.0, 1 - abs(cov - 1) / 0.08)                       # cerca del total
    dx = (1 - cov) * 2.15 * r                                      # centro de la luna respecto al sol
    vis = min(1.0, abs(dx) / (2 * r))                              # fracción visible aprox.
    g.ellipse([x - 3.2 * r, y - 3.2 * r, x + 3.2 * r, y + 3.2 * r], fill=(250, 190, 110, int(150 * vis * alpha / 255)))
    if tot > 0:                                                    # corona
        for i in range(14):
            ang = i / 14 * 2 * math.pi + 0.15 * math.sin(t * 0.7 + i)
            L = r * (1.35 + 0.25 * math.sin(i * 2.3 + t))
            d.line([((x + r * 0.95 * math.cos(ang)) * S, (y + r * 0.95 * math.sin(ang)) * S),
                    ((x + L * math.cos(ang)) * S, (y + L * math.sin(ang)) * S)], fill=corona_col + (int(150 * tot),), width=int(5 * S))
        d.ellipse([(x - r * 1.08) * S, (y - r * 1.08) * S, (x + r * 1.08) * S, (y + r * 1.08) * S], outline=corona_col + (int(230 * tot),), width=int(6 * S))
        g.ellipse([x - 2.2 * r, y - 2.2 * r, x + 2.2 * r, y + 2.2 * r], fill=(140, 240, 235, int(160 * tot)))
    mx = x + dx
    # el sol MENOS la luna (la luna solo se ve como silueta negra cuando tapa casi todo)
    from PIL import Image, ImageDraw
    pad = int(r * 1.1 * S); cx0, cy0 = int((x - r) * S) - pad, int((y - r) * S) - pad
    sz = int(2 * r * S) + 2 * pad
    m = Image.new("L", (sz, sz), 0); md = ImageDraw.Draw(m)
    md.ellipse([(x - r) * S - cx0, (y - r) * S - cy0, (x + r) * S - cx0, (y + r) * S - cy0], fill=a)
    md.ellipse([(mx - r * 1.01) * S - cx0, (y - r * 1.01) * S - cy0, (mx + r * 1.01) * S - cx0, (y + r * 1.01) * S - cy0], fill=0)
    lay = Image.new("RGBA", (sz, sz), col + (0,)); lay.putalpha(m)
    d._image.alpha_composite(lay, (cx0, cy0))
    sil = seg(cov, 0.72, 0.95) * (1 - seg(cov, 1.05, 1.3))
    if sil > 0:
        d.ellipse([(mx - r * 1.01) * S, (y - r * 1.01) * S, (mx + r * 1.01) * S, (y + r * 1.01) * S], fill=luna_col + (int(a * sil),))
    if 0.04 < tot < 0.85:                                          # anillo de diamante (un punto de luz al borde)
        ax = x - r * 0.95 * (1 if cov < 1 else -1)
        d.ellipse([(ax - 9) * S, (y - 9) * S, (ax + 9) * S, (y + 9) * S], fill=(255, 255, 245, int(255 * (1 - tot))))
        g.ellipse([ax - 50, y - 50, ax + 50, y + 50], fill=(255, 250, 230, int(200 * (1 - tot))))

INCLINA = dict(P["stand"]); INCLINA.update(head=(-92, -214), neck=(-70, -206), hip=(0, -130), le=(-50, -150), lh=(-34, -82),
                                           re=(-40, -150), rh=(-22, -84))   # ruku: inclinado, manos en las rodillas (mira a la izquierda)
def ciclo_oracion(u):
    """Pose de oración a lo largo de u (segundos desde que empieza): de pie → ruku → de pie → sujud → sentado... en bucle de 6 s."""
    ph = u % 6.0
    if ph < 1.6: return Z.lerp_pose(P["stand"], Z.REZA, seg(ph, 0, 0.5))
    if ph < 2.8: return Z.lerp_pose(Z.REZA, INCLINA, seg(ph, 1.6, 2.1))
    if ph < 3.6: return Z.lerp_pose(INCLINA, Z.REZA, seg(ph, 2.8, 3.2))
    if ph < 5.4: return Z.lerp_pose(Z.REZA, Z.a_sujud(1.0, izquierda=True), seg(ph, 3.6, 4.2))
    return Z.lerp_pose(Z.a_sujud(1.0, izquierda=True), P["stand"], seg(ph, 5.4, 6.0))

def cov_t(t):
    """Avance del eclipse: ya mordido en el primer fotograma, total en el minuto 10, se va en el minuto 30."""
    c = 0.22 + 0.38 * seg(t, 0.2, s2 + 1.0) + 0.4 * seg(t, s2 + 1.0, t10 + 0.9)
    return c + 0.95 * seg(t, t30 - 0.2, t30 + 2.0)

MULTITUD = [(410, 0.52, 0.0), (470, 0.48, 1.3), (610, 0.5, 2.1), (665, 0.46, 0.7)]

# ---------------- línea de tiempo ----------------
def frame(t):
    cov = cov_t(t); tot = max(0.0, 1 - abs(cov - 1) / 0.25)
    dia = 1 - min(1.0, cov) if cov <= 1 else min(1.0, (cov - 1) / 0.95)          # luz de día
    reza_luz = seg(t, th3 + 0.2, th3 + 1.6)
    bright = 0.04 + 0.34 * dia * (1 - 0.3 * reza_luz) + 0.22 * reza_luz + 0.2 * seg(t, t30 + 0.5, t30 + 2.5)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    # ---------- sol ----------
    sol_eclipse(d, g, SX, SY, SR, cov, t)
    # ---------- bajo el suelo ----------
    Z.roots(d, 0.25 * seg(t, s2 + 1.2, t10 + 1) + 0.2 * seg(t, t10, tq) + 0.55 * seg(t, th3, th3 + 2.5), x0=XR,
            col=tuple(int(lerp(a, b, reza_luz)) for a, b in zip(CREAM, TEAL_L)))
    Z.roots(d, 0.5 * seg(t, t30 + 0.6, t30 + 3.0), x0=XL, col=TEAL_L)
    # ---------- la multitud de la historia ----------
    mul = seg(t, th + 0.3, th + 1.2) * (1 - seg(t, t30 - 0.3, t30 + 0.4))
    if mul > 0:
        suj = seg(t, th3 + 0.4, th3 + 1.1)
        for i, (mx, k, ph) in enumerate(MULTITUD):
            p = Z.lerp_pose(P["stand"], dict(P["stand"], head=(6 * math.sin(t * 2 + ph), -300)), 1.0)
            if suj > 0: p = Z.lerp_pose(p, Z.a_sujud(1.0, izquierda=(mx > SX)), seg(t, th3 + 0.4 + 0.15 * i, th3 + 1.0 + 0.15 * i))
            col = tuple(int(lerp(a, b, reza_luz)) for a, b in zip(GRIS, (190, 245, 240)))
            Z.mini_figure(d, mx, p, k=k, col=col, alpha=230 * mul)
        bm = 255 * seg(t, th + 3.3, th + 3.6) * (1 - seg(t, th2 - 0.2, th2 + 0.1))
        Z.bocadillo(d, SX, GY - 232, "¡ES POR SU MUERTE!", alpha=bm, size=24, cola=-1)
    # ---------- IZQUIERDA: mal presagio ----------
    gris = 0.35 * seg(t, t10, tq) * (1 - seg(t, t30 + 0.4, t30 + 1.6))
    colL = tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, GRIS))
    graba = seg(t, s1 - 0.2, s1 + 0.4) * (1 - seg(t, t30 + 0.6, t30 + 1.2))
    pl = Z.lerp_pose(P["stand"], dict(Z.GRABA, head=(-6, -304)), graba)
    if t > t30 + 1.2: pl = Z.lerp_pose(P["stand"], Z.MANOS_CIELO, seg(t, t30 + 1.4, t30 + 2.0))
    tiembla = 3 * math.sin(t * 40) * seg(t, t10, t10 + 0.5) * (1 - seg(t, th, th + 0.5))
    figure(d, XL + tiembla, pl, col=colL)
    if graba > 0.3: Z.movil_rec(d, g, XL + 96 + tiembla, GY - 270, t, alpha=255 * graba)
    Z.interrogantes(d, XL - 20, GY - 330, t, seg(t, t10 + 0.3, t10 + 1.0) * (1 - seg(t, th + 0.5, th + 1.2)))
    if t10 < t < th + 0.6: Z.gotas_sudor(d, XL - 30, GY - 330, t, alpha=220 * seg(t, t10 + 0.5, t10 + 1.0))
    ba = 255 * seg(t, s1 + 0.9, s1 + 1.2) * (1 - seg(t, s2 - 0.1, s2 + 0.2))
    Z.bocadillo(d, XL + 60, GY - 470, "¡ES UNA SEÑAL!", alpha=ba, size=28, cola=-1)
    bb = 255 * seg(t, t10 + 0.4, t10 + 0.7) * (1 - seg(t, tq - 0.2, tq + 0.1))
    Z.bocadillo(d, XL + 15, GY - 470, "¡ALGO MALO VA A PASAR!", alpha=bb, size=26, cola=-1)
    # ---------- DERECHA: reza ----------
    guarda = seg(t, s2 + 0.1, s2 + 0.7)
    if t < s2 + 0.8:
        pr = Z.lerp_pose(dict(Z.GRABA, re=(-46, -240), rh=(-96, -262)), Z.PHONE, guarda) if t < s2 + 0.1 else Z.lerp_pose(Z.espejo(Z.PHONE), P["stand"], guarda)
        if t < s2 + 0.1: pr = Z.espejo(Z.PHONE)
    elif t < th3:
        pr = ciclo_oracion(t - (s2 + 0.8))
    else:
        pr = Z.lerp_pose(ciclo_oracion(th3 - (s2 + 0.8)), Z.MANOS_CIELO, seg(t, th3, th3 + 0.6))
    figure(d, XR, pr, col=tuple(int(lerp(a, b, 0.5 * max(reza_luz, tot * 0.5))) for a, b in zip(CREAM, (205, 255, 250))))
    if t < s2 + 0.4: Z.movil_rec(d, g, XR - 34, GY - 272, t, alpha=255 * (1 - guarda), rec=0.0)
    if t > s2 + 1.0:
        Z.esterilla(d, XR - 150, XR + 50, GY - 2, alpha=255 * seg(t, s2 + 0.6, s2 + 1.0))
        g.ellipse([XR - 150, GY - 360, XR + 110, GY + 10], fill=(80, 230, 225, int(60 * seg(t, s2 + 1.0, s2 + 2.5) + 60 * reza_luz)))
    if reza_luz > 0: Z.haz_estrella(g, W / 2, 190, 120, 960, t, alpha=150 * reza_luz)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, min(255, la), "MAL PRESAGIO", "REZA", t10, t30, 46, lx=XL + 40, rx=XR - 40, days=DIAS)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ HACE UN MUSULMÁN", W / 2, 505, 40, al, track=0.22); spaced(d, "SI EL SOL SE APAGA?", W / 2, 570, 40, al, track=0.22)
    Z.subs(d, t, [(s1 + 0.1, s2 - 0.1, "UNO LO GRABA"), (s2, t10 - 0.1, "EL OTRO SE PONE A REZAR"),
                  (t10, tq - 0.1, "DE NOCHE A MEDIODÍA"), (t30, tfin - 0.1, "VUELVE LA LUZ")], y=600)
    Z.pregunta(d, t, tq, th, "¿ES UN AVISO?")
    if th <= t < th2:
        al = seg(t, th, th + 0.4) * (1 - seg(t, th2 - 0.35, th2 - 0.05)) * 255
        for i, ln in enumerate(["EL DÍA QUE MURIÓ IBRAHIM,", "EL HIJO DEL PROFETA,", "EL SOL SE APAGÓ"]):
            spaced(d, ln, W / 2, 350 + 66 * i, 38, al * seg(t, th + 0.9 * i, th + 0.9 * i + 0.5), track=0.22)
    Z.fuente(d, t, th2 + 0.6, th3, ["«EL SOL Y LA LUNA", "NO SE APAGAN POR LA", "MUERTE NI POR LA", "VIDA DE NADIE»"], "SAHIH AL-BUJARI 1043", ref_t=2.4)
    Z.fuente(d, t, th3, t30, ["«CUANDO LO VEÁIS,", "REZAD Y PEDID", "A ALLAH»"], "SAHIH AL-BUJARI 1043", ref_t=0.8)
    Z.final(d, t, tfin, "NO ES UN MAL PRESAGIO.", "ES UNA SEÑAL PARA REZAR.", task, "¿SABÍAS QUE HAY UNA", "ORACIÓN DEL ECLIPSE?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
