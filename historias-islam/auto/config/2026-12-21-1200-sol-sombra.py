# Estilo Noche · SE QUEDA vs SE LEVANTA · "¿Sabes por qué un musulmán no se sienta entre el sol y la sombra?" (Abu Dawud 4821 · Musnad Ahmad 15421 · Ibn Majah 3722)
# Apuesta segura: gesto de la sunnah + escena cotidiana + lo invisible (shaitán) + gancho «¿Sabes por qué un musulmán…?».
# Dos árboles; el sol se mueve y la sombra se desliza: la figura queda PARTIDA en dos (mitad dorada, mitad azul). Uno se queda; el otro se cambia.
# Giro: un TRONO DE HUMO sube detrás del que se quedó. Día 30: se levantan los dos y el trono se deshace en chispas.
# Objetos nuevos (piezas.py): aire_sol, suelo_sol, figura_partida, linea_limite, asiento_humo, SENT_REPOSO.
# Uso: python3 2026-12-21-1200-sol-sombra.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán… no se sienta entre el sol y la sombra?",
         "Los dos descansan a la sombra. Pero el sol… se mueve.",
         "Uno se queda: medio cuerpo al sol, medio a la sombra.",
         "El otro se levanta… y se cambia de sitio.",
         "Día diez. Otra vez igual.",
         "¿Y qué más da?",
         "El Profeta, la paz sea con él, dijo: si la sombra se te va, y quedas a medias… levántate.",
         "Y prohibió sentarse ahí. ¿Por qué? Es el asiento del shaitán.",
         "Día treinta. Ahora se levantan los dos.",
         "Hasta el sitio donde te sientas… importa.",
         "¿Lo sabías? Dime: sí o no."]
PAUSAS = [0.35, 0.35, 0.4, 0.45, 0.35, 1.1, 0.5, 0.9, 0.6, 0.4, 1.0]
def SFX(s): return [dict(t=s[3] + 1.6, f=1320, dur=0.9, v=0.05), dict(t=s[7] + 2.1, f=110, dur=2.2, v=0.16), dict(t=s[7] + 2.1, f=165, dur=2.0, v=0.08),
                    dict(t=s[8] + 1.9, f=660, dur=2.0, v=0.07), dict(t=s[8] + 2.05, f=990, dur=2.0, v=0.05), dict(t=s[9] + 0.2, f=1320, dur=1.2, v=0.05)]
GUION = os.path.join(HERE, "2026-12-21-1200-sol-sombra.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.14)
s0, s1, s2, s3, t10, tq, th1, th2, t30, tfin, task = starts
print("DUR", DUR, starts)

TL, TR = 225, 705                          # troncos
XL, XR = 300, 775                          # figuras sentadas
TS = th2 + 2.0                             # «es el asiento del shaitán»

def avance(t):
    """Cuánto se ha movido el sol: 0 = sombra entera encima, 1 = la sombra llega a la mitad de la figura."""
    if t < s1 - 0.1: return 1.0
    if t < t10: return (1 - seg(t, s1 - 0.1, s1 + 0.5)) + seg(t, s1 + 1.9, s2 + 0.3)
    if t < t30: return (1 - seg(t, t10, t10 + 0.5)) + seg(t, t10 + 0.8, t10 + 1.9)
    return (1 - seg(t, t30, t30 + 0.5)) + seg(t, t30 + 0.6, t30 + 1.4)

def mudanza(x0, x1, u):
    """Se levanta, camina y se sienta (u 0..1). Devuelve x, pose."""
    if u <= 0: return x0, Z.SENT_REPOSO
    if u >= 1: return x1, Z.SENT_REPOSO
    x = lerp(x0, x1, seg(u, 0.25, 0.75)); w = Z.walk_pose(u * 22, amp=0.8 * math.sin(math.pi * u))
    return x, (Z.lerp_pose(Z.SENT_REPOSO, w, seg(u, 0, 0.25)) if u < 0.5 else Z.lerp_pose(w, Z.SENT_REPOSO, seg(u, 0.75, 1)))

def frame(t):
    luz = seg(t, t30 + 1.6, t30 + 3.2); osc = seg(t, TS - 0.5, TS + 0.5) * (1 - seg(t, t30, t30 + 0.8))
    bright = 0.1 + 0.15 * seg(t, th1, th1 + 1.5) * (1 - osc) + 0.6 * luz
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    av = avance(t); sol = (1 - 0.72 * osc) * (1 - 0.35 * luz)
    # ---------- sol, aire y sombras ----------
    sx = lerp(455, 925, av); sy = 655 - 22 * math.sin(math.pi * av)
    Z.sol_cielo(d, g, sx, sy, 36, 1 - 0.45 * osc)
    dx = -127 * av
    somb = [(tr - 112, tr + 112, GY - 400, tr - 62 + dx, tr + 210 + dx) for tr in (TL, TR)]
    lim = [tr + 210 + dx for tr in (TL, TR)]
    Z.aire_sol(du, sol, somb); Z.suelo_sol(d, g, sol, somb)
    # ---------- árboles ----------
    for i, tr in enumerate((TL, TR)): Z.arbol(d, g, tr, 385, 0.8, t, luz=0.6 * luz)
    Z.roots(d, 0.22 + 0.78 * luz, x0=TL, col=tuple(int(lerp(a, b, luz)) for a, b in zip((140, 138, 130), (150, 245, 238))))
    Z.roots(d, 0.22 + 0.3 * seg(t, s3 + 1, t10) + 0.48 * seg(t, th1, th1 + 2.5), x0=TR, col=tuple(int(lerp(a, b, max(luz, 0.6 * seg(t, th1, th1 + 2)))) for a, b in zip((140, 138, 130), (150, 245, 238))))
    # ---------- trono de humo (detrás del que se queda) ----------
    kt = seg(t, TS - 0.15, TS + 0.9) * (1 - seg(t, t30 + 1.5, t30 + 2.3))
    if kt > 0:
        Z.asiento_humo(du, XL + 16, kt, t)
        Z.sombra_sale(du, XL + 18, 0.95, seg(t, TS + 0.5, TS + 1.6), 225 * (1 - seg(t, t30 + 0.9, t30 + 1.7)), t, col=(96, 84, 120))
        Z.grietas(d, XL, seg(t, TS, TS + 1.5) * (1 - seg(t, t30 + 1.4, t30 + 2.0)), seed=4, col=(96, 84, 120))
        for sg in (-1, 1):                                   # ojos tenues de la sombra
            e = 255 * seg(t, TS + 1.4, TS + 1.8) * (1 - seg(t, t30 + 0.7, t30 + 1.0))
            if e > 0: d.ellipse([(XL + 6 + sg * 15 - 5) * S, (GY - 268) * S, (XL + 6 + sg * 15 + 5) * S, (GY - 258) * S], fill=(230, 120, 110, int(e)))
    Z.chispas(d, XL, GY - 160, t, t30 + 1.8, n=26)
    # ---------- IZQUIERDA ----------
    ul = min(1.0, max(0.0, (t - t30 - 1.2) / 1.7)); xl, pl = mudanza(XL, 172, ul)
    if t < s1 - 0.1: pl = Z.SENT_REPOSO
    Z.figura_partida(fg, xl, pl, lim[0] + 4, k=sol * 0.95 * (1 - 0.8 * luz))
    # ---------- DERECHA ----------
    if t < s1 + 0.4: xr, pr = XR, Z.SENT_REPOSO
    elif t < t10: xr, pr = mudanza(XR, 634, min(1, max(0, (t - s3 - 0.2) / 1.7)))
    elif t < t30: xr, pr = mudanza(634, 775, min(1, max(0, (t - t10 + 0.05) / 0.6))) if t < t10 + 0.6 else mudanza(XR, 634, min(1, max(0, (t - t10 - 1.1) / 1.5)))
    else: xr, pr = mudanza(634, 775, min(1, max(0, (t - t30 + 0.05) / 0.6))) if t < t30 + 0.6 else mudanza(XR, 634, min(1, max(0, (t - t30 - 1.0) / 1.7)))
    Z.figura_partida(fg, xr, pr, lim[1] + 4, k=sol * 0.95 * (1 - 0.8 * luz))
    paz = seg(t, s3 + 1.8, s3 + 2.4) * (1 - seg(t, t10 - 0.2, t10)) + seg(t, t10 + 2.4, t10 + 3) * (1 - seg(t, t30, t30 + 0.3)) + luz
    if paz > 0: g.ellipse([xr - 110, GY - 270, xr + 120, GY + 10], fill=(80, 230, 225, int(85 * min(1, paz))))
    if luz > 0: g.ellipse([xl - 110, GY - 270, xl + 120, GY + 10], fill=(80, 230, 225, int(85 * luz)))
    # línea del límite
    kl = (seg(t, 0, 0.01) * (1 - seg(t, s1 - 0.3, s1)) + seg(t, s2 + 0.3, s2 + 0.8) * (1 - seg(t, t10 - 0.2, t10)) + seg(t, t10 + 1.9, t10 + 2.2) * (1 - seg(t, t30 - 0.2, t30)))
    if t < 0.05: kl = 1
    Z.linea_limite(d, g, lim[0] + 4, min(1, kl), t)
    if t > 0 and t < s3 + 0.6: Z.linea_limite(d, g, lim[1] + 4, min(1, kl), t)
    # ---------- durante el hadiz: silueta de luz que enseña qué hacer (levantarse y pasar a la sombra) + humo que asoma ----------
    gh = seg(t, th1 + 1.0, th1 + 1.4) * (1 - seg(t, th2 - 0.3, th2))
    if gh > 0:
        xg, pg = mudanza(XL, 172, min(1, max(0, (t - th1 - 1.5) / 2.6)))
        lay, dg = Z.new_layer(); figure(dg, xg, pg, col=(150, 245, 238), alpha=255); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.55 * gh))); fg.alpha_composite(lay)
        g.ellipse([xg - 90, GY - 320, xg + 90, GY + 10], fill=(90, 235, 228, int(70 * gh)))
        Z.anillos(d, xr + 8, GY - 206, t, th1 + 1.0, 3.0, rmax=70)
    for i in range(7):
        ph = (t * 0.45 + i / 7) % 1; a_ = 150 * seg(t, th1 + 2.6, th2) * (1 - seg(t, TS, TS + 0.6)) * math.sin(math.pi * ph)
        if a_ > 0: rr = 14 + 12 * ph; qx = XL - 40 + 22 * i + 10 * math.sin(t * 2 + i); qy = GY + 30 - 120 * ph; du.ellipse([(qx - rr) * S, (qy - rr) * S, (qx + rr) * S, (qy + rr) * S], fill=(96, 84, 120, int(a_)))
    # ---------- flores finales ----------
    for i, (fx, fh) in enumerate([(60, 56), (400, 70), (455, 48), (520, 78), (850, 62), (915, 84), (980, 54)]):
        Z.flor(d, fx, fh * seg(t, t30 + 2.2 + 0.12 * i, t30 + 3.3 + 0.12 * i))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th1 - 0.4, th1)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, min(255, la), "SE QUEDA", "SE LEVANTA", t10, t30, 48, lx=280, rx=760)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ UN MUSULMÁN", W / 2, 490, 42, al); spaced(d, "NO SE SIENTA ASÍ?", W / 2, 558, 46, al, track=0.3)
    Z.subs(d, t, [(s1, s2 - 0.1, "EL SOL SE MUEVE…"), (s2, s3 - 0.1, "MITAD SOL, MITAD SOMBRA"), (s3, t10 - 0.1, "EL OTRO SE CAMBIA DE SITIO"),
                  (t10, tq - 0.1, "OTRA VEZ IGUAL"), (t30, tfin - 0.1, "SE LEVANTAN LOS DOS")])
    Z.pregunta(d, t, tq, th1 - 0.05, "¿Y QUÉ MÁS DA?")
    Z.fuente(d, t, th1 + 0.3, th2 - 0.05, ["SI LA SOMBRA SE TE VA", "Y QUEDAS A MEDIAS…", "LEVÁNTATE"], "SUNAN ABI DAWUD 4821", ref_t=1.2)
    Z.fuente(d, t, TS - 0.2, t30, ["«EL ASIENTO", "DEL SHAITÁN»"], "MUSNAD AHMAD 15421", ref_t=0.8)
    if th2 <= t < TS - 0.2:
        al = 255 * seg(t, th2, th2 + 0.3) * (1 - seg(t, TS - 0.5, TS - 0.2)); spaced(d, "PROHIBIÓ SENTARSE AHÍ", W / 2, 400, Z.fit("PROHIBIÓ SENTARSE AHÍ", 46, 760), al)
    Z.final(d, t, tfin, "HASTA DÓNDE", "TE SIENTAS… IMPORTA.", task, "¿LO SABÍAS?", "SÍ O NO")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
