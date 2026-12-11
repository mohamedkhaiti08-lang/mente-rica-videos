# Estilo Noche · EN LA GENTE vs EN ALLAH · "¿Sabes cuál es la casa más frágil del mundo?" (Corán 29:41)
# Explorar: ANIMAL + metáfora de casa (yegua 1.534 TikTok, burro 820 / 1.247 IG; casas de Al-Baqara y la vela, récords Noche).
# Variante "metáfora visual": dos casas. Uno teje una CASA DE TELARAÑA y cuelga en ella todo aquello en lo que se apoya
# (gente, móvil, casa, coche); el otro levanta una casa pequeña que echa RAÍCES bajo el suelo. Día 10: la telaraña crece y brilla
# (destellos dorados); la otra sigue pequeña, pero sus raíces bajan. «¿CUÁL AGUANTA MÁS?» → Día 30: llega el VIENTO: la
# telaraña se rompe hilo a hilo y todo sale volando; él se queda sentado bajo la nube. La casa con raíces tiembla y aguanta;
# el cielo se ilumina. Lema «APÓYATE EN QUIEN NO SE CAE.».
# Objetos nuevos (en piezas.py): casa de telaraña que se teje, brilla y se rompe; araña; ráfagas de viento.
# Uso: python3 2026-12-13-1800-arana.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes cuál es la casa más frágil del mundo? El Corán lo dice.",
         "Uno se apoya solo en la gente, en el móvil, en lo que tiene.",
         "El otro se apoya en Allah.",
         "Día diez. La casa del primero crece… y brilla.",
         "La del otro es pequeña. Pero tiene raíces.",
         "¿Cuál aguanta más?",
         "Día treinta. Llega el viento.",
         "Allah dice: los que toman protectores fuera de Allah son como la araña que se hace una casa. Y la casa más frágil es la de la araña.",
         "Apóyate en quien no se cae.",
         "¿Y tú, en qué te apoyas? Comenta."]
PAUSAS = [0.35, 0.35, 0.45, 0.35, 0.4, 2.0, 2.2, 0.4, 0.4, 1.0]
def SFX(s): return [dict(t=s[2] + 0.6, f=1320, dur=0.8, v=0.05), dict(t=s[4] + 0.6, f=880, dur=1.2, v=0.05),
                    dict(t=s[6] + 2.2, f=660, dur=2.0, v=0.08), dict(t=s[6] + 2.35, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-13-1800-arana.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.12)
s0, s1, s2, t10, s4, tq, t30, tcor, tfin, task = starts
tvi = t30 + 0.2                    # empieza el viento
trot = t30 + 0.9                   # la telaraña se rompe
tluz = t30 + 2.2                   # la casa con raíces aguanta: luz
print("DUR", DUR, starts)

XL, XR = 240, 790
WX0, WX1 = 60, 420                 # telaraña-casa
HX0, HX1 = 690, 890                # casa con raíces
NUBE = (70, 74, 90)

def frame(t):
    bright = 0.06 + 0.05 * seg(t, s2, s2 + 1.5) + 0.8 * seg(t, tluz, tluz + 2.4) - 0.04 * seg(t, t30, t30 + 0.6) * (1 - seg(t, tluz, tluz + 1))
    base, fg, d, glow, g = Z.base_frame(t, max(0.0, bright))
    under, du = Z.new_layer()
    Z.luna(d, g, 930, 640, alpha=200 * (1 - seg(t, t30, t30 + 1.0)))
    vk = seg(t, tvi, tvi + 0.8) * (1 - seg(t, tluz + 1.5, tluz + 3.0))
    Z.viento(d, t, vk, y0=650, y1=GY - 30, n=18, dir_=1)
    Z.nube(du, 250, 700, 230 * seg(t, t30, t30 + 1.0), t, lluvia=seg(t, trot, trot + 0.8), col=NUBE)
    # ---------- bajo el suelo ----------
    Z.humo_dentro(du, XL, 0.6 * seg(t, trot + 0.4, trot + 2.2), t)
    Z.grietas(d, XL, seg(t, trot + 0.6, trot + 2.4), seed=6)
    rg = 0.3 * seg(t, s2 + 0.4, s2 + 2.0) + 0.35 * seg(t, s4 + 0.2, s4 + 2.0) + 0.35 * seg(t, tluz, tluz + 2.0)
    rcol = tuple(int(lerp(a, b, seg(t, tluz, tluz + 1.5))) for a, b in zip(CREAM, (160, 250, 240)))
    Z.roots(d, rg, x0=XR, col=rcol)
    # ---------- IZQUIERDA: casa de telaraña ----------
    wk = 0.55 + 0.15 * seg(t, s1, s1 + 2.5) + 0.3 * seg(t, t10, t10 + 1.6)
    rota = seg(t, trot, trot + 2.2)
    br = 0.35 * seg(t, s1, s1 + 2) + 0.65 * seg(t, t10 + 0.2, t10 + 1.4)
    c = Z.telarana_casa(d, g, WX0, WX1, wk, t, rota=rota, brillo=br, h=340, roof=140)
    if c:
        cx, cy = c
        # cosas en las que se apoya, colgadas de la telaraña (aparecen con la frase 1 y salen volando con el viento)
        cosas = [("movil", cx - 95, cy - 80, s1 + 0.9), ("gente", cx + 105, cy - 70, s1 + 0.3), ("casa", cx - 110, cy + 95, s1 + 2.3),
                 ("gente2", cx - 20, cy - 190, t10 + 0.5), ("coche", cx + 110, cy + 105, t10 + 1.0)]
        for i, (kind, x, y, ta) in enumerate(cosas):
            ap = seg(t, ta, ta + 0.4)
            u = seg(t, trot + 0.15 * i, trot + 1.6 + 0.15 * i)
            x += 420 * u * (1 + 0.3 * i); y -= 260 * u * (0.6 + 0.2 * i) - 30 * math.sin(u * 6)
            al = 255 * ap * (1 - u)
            if al <= 2: continue
            d.line([(x * S, (y - 30) * S), (x * S, (y - 60) * S)], fill=(205, 210, 222, int(al * 0.6 * (1 - u))), width=int(2 * S))
            if kind == "movil": Z.movil(d, g, x, y, alpha=al)
            elif kind in ("gente", "gente2"): Z.mini_figure(d, x, P["stand"], k=0.22, alpha=al, y0=y + 34)
            elif kind == "casa": Z.casita(d, x, y + 30, k=0.9, alpha=al)
            elif kind == "coche": Z.coche(d, x, y + 24, k=0.85, alpha=al)
        # la araña en el centro de su casa
        hk_, rk_ = 340 * (0.45 + 0.55 * wk), 140 * (0.45 + 0.55 * wk); half_ = (WX1 - WX0) * (0.6 + 0.4 * wk) / 2
        top_ = GY - hk_ - rk_; roof_y = top_ + rk_ * 70 / half_
        Z.arana(d, cx + 70, roof_y + 36 + 6 * math.sin(t * 2.1), hilo_y=roof_y, k=0.9 + 0.2 * seg(t, t10, t10 + 1), t=t, alpha=255 * (1 - seg(t, trot, trot + 1.2)))
    # figura izquierda: de pie dentro de su telaraña → se sienta, empapado y cansado
    if t < s1 + 0.5:
        pl = P["stand"]
    elif t < trot + 0.8:
        pl = Z.lerp_pose(P["stand"], Z.PHONE, seg(t, s1 + 0.5, s1 + 1.0))
    else:
        pl = Z.lerp_pose(Z.PHONE, Z.SENTADO_CANSADO, seg(t, trot + 0.8, trot + 1.6))
    if trot - 0.3 < t < trot + 0.8:     # se tambalea con el viento
        pl = Z.lerp_pose(pl, Z.MIEDO, math.sin(math.pi * seg(t, trot - 0.3, trot + 0.8)))
    figure(d, XL - 30 * seg(t, trot + 0.8, trot + 1.6), pl, alpha=int(255 - 60 * seg(t, tluz, tluz + 1.5)))
    if s1 + 0.6 < t < trot + 0.6:
        Z.movil(d, g, XL + 34, GY - 272, alpha=255 * seg(t, s1 + 0.6, s1 + 1.0) * (1 - seg(t, trot + 0.2, trot + 0.6)))
    # ---------- DERECHA: casa pequeña con raíces ----------
    sway = 6 * vk * math.sin(t * 13) * (1 - seg(t, tluz, tluz + 0.8))
    hx0, hx1 = HX0 + sway, HX1 + sway
    Z.casa(d, hx0, hx1, wall_h=300, roof_h=110)
    Z.ventana(d, g, (hx0 + hx1) / 2 + 60, GY - 210, 0.35 + 0.65 * seg(t, s2, s2 + 1.0), w=56, h=56)
    if t < s2:
        pr = P["stand"]
    elif t < tluz:
        pr = Z.lerp_pose(P["stand"], Z.DUA, seg(t, s2, s2 + 0.5) * (1 - seg(t, s2 + 2.0, s2 + 2.5)))
        if trot < t < tluz: pr = Z.CALMA
    else:
        pr = Z.lerp_pose(P["stand"], P["joy"], seg(t, tluz, tluz + 0.6) * (1 - seg(t, tfin - 0.5, tfin)))
    figure(d, XR - 40 + sway, pr)
    if t > tluz:
        Z.destellos(d, g, XR - 40, GY - 420, GY - 40, t, seg(t, tluz, tluz + 1.0), seed=8, col=(170, 250, 240))
        g.ellipse([XR - 220, GY - 480, XR + 140, GY + 30], fill=(80, 230, 225, int(80 * seg(t, tluz, tluz + 2.0))))
    Z.anillos(d, XR - 40, GY - 160, t, tluz + 0.2, 2.4)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, tcor - 0.4, tcor))
    if la > 0: Z.labels(d, t, la, "EN LA GENTE", "EN ALLAH", t10, t30, 46, lx=260, rx=770)
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿LA CASA MÁS FRÁGIL DEL MUNDO?"),
                  (s1, s2 - 0.1, "UNO SE APOYA SOLO EN LA GENTE"), (s2, t10 - 0.1, "EL OTRO SE APOYA EN ALLAH"),
                  (t10, s4 - 0.1, "UNA CRECE… Y BRILLA"), (s4, tq - 0.1, "LA OTRA ES PEQUEÑA… CON RAÍCES"),
                  (t30, tcor - 0.1, "LLEGA EL VIENTO")])
    Z.pregunta(d, t, tq, t30 - 0.1, "¿CUÁL AGUANTA MÁS?")
    Z.fuente(d, t, tcor, tfin, ["«Y LA CASA MÁS FRÁGIL", "ES LA CASA", "DE LA ARAÑA.", "¡SI LO SUPIERAN!»"], "CORÁN 29:41")
    Z.final(d, t, tfin, "APÓYATE EN QUIEN", "NO SE CAE.", task, "¿Y TÚ,", "EN QUÉ TE APOYAS?")
    img = Z.finish(base, fg, glow, max(0.0, bright), under=under)
    return img

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
