# Estilo Noche · CON PARAGUAS vs SE MOJA · "¿Sabes por qué un musulmán se deja mojar por la lluvia?" (Sahih Muslim 898 · Sahih al-Bujari 1032)
# Apuesta segura: gesto de la sunnah + OBJETO cotidiano (paraguas) + gancho «¿Sabes por qué un musulmán…?». Diciembre = época de lluvia.
# Llueve en toda la pantalla. Uno abre el paraguas («¡QUÉ ASCO DE DÍA!»); el otro se remanga y extiende la palma: sus gotas brillan.
# Bajo el suelo (lo que no ves) el agua va calando. Día 10: la gente pasa y le mira («¿QUÉ HACE?»). «¿POR QUÉ LO HACE?» → hadiz:
# las nubes se abren, bajan rayos y toda la lluvia se vuelve luz. Día 30: el del paraguas lo cierra y también saca la mano; todo florece.
# Objetos nuevos (en piezas.py): paraguas, banco_nubes, lluvia, manga, agua_cala, poses CON_PARAGUAS y PALMA.
# Uso: python3 2026-12-20-1200-lluvia.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán… se deja mojar por la lluvia?",
         "Uno abre el paraguas: ¡qué asco de día!",
         "El otro se remanga… y deja que la lluvia le toque.",
         "Día diez. Vuelve a llover. Y la gente le mira raro.",
         "¿Por qué lo hace?",
         "Un día llovió, y el Profeta, la paz sea con él, se descubrió un poco para que el agua le mojara.",
         "Le preguntaron por qué. Y dijo: porque acaba de venir de su Señor.",
         "Y al ver la lluvia, pedía: oh Alá, que sea una lluvia beneficiosa.",
         "Día treinta. El otro… cierra el paraguas.",
         "No es solo agua. Es un regalo recién llegado.",
         "¿Y tú? Cuando llueva… ¿sacarás la mano?"]
PAUSAS = [0.3, 0.3, 0.35, 0.3, 1.1, 0.3, 0.4, 0.35, 0.4, 0.35, 1.0]
def SFX(s): return [dict(t=s[2] + 1.7, f=1320, dur=0.9, v=0.05), dict(t=s[6] + 1.7, f=660, dur=2.0, v=0.07),
                    dict(t=s[6] + 1.85, f=990, dur=2.0, v=0.05), dict(t=s[8] + 1.5, f=1320, dur=1.2, v=0.05), dict(t=s[9] + 0.2, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-20-1200-lluvia.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.16)
s0, s1, s2, t10, tq, th1, th2, th3, t30, tfin, task = starts
print("DUR", DUR, starts)

XL, XR = 270, 780
PLANTAS = [(70, 120), (140, 90), (400, 110), (470, 150), (545, 100), (620, 135), (690, 95), (930, 140), (1000, 105)]
FLORES = [(105, 60), (350, 74), (510, 62), (585, 80), (655, 58), (965, 72), (1035, 55)]
TR = th2 + 1.6                                            # «porque acaba de venir de su Señor»

def frame(t):
    luz = seg(t, TR, TR + 1.6)
    bright = 0.05 + 0.12 * seg(t, s2 + 1, s2 + 3) + 0.4 * luz + 0.3 * seg(t, t30 + 1, t30 + 3)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    # ---------- cielo: nubes que se abren y rayos ----------
    Z.banco_nubes(du, t, 235, luz=0.75 * luz, abre=0.8 * luz)
    if luz > 0: Z.rayos_cielo(d, g, W / 2, 262, 0.75 * luz, t)
    # ---------- bajo el suelo ----------
    Z.agua_cala(d, g, 0.2 * seg(t, s0, s1) + 0.3 * seg(t, s1, t10) + 0.2 * seg(t, t10, th1) + 0.3 * luz, t, luz=luz)
    Z.roots(d, 0.25 * seg(t, s2 + 1.5, t10) + 0.2 * seg(t, t10, tq) + 0.55 * seg(t, TR, TR + 3), x0=XR,
            col=tuple(int(lerp(a, b, luz)) for a, b in zip(CREAM, (150, 245, 238))))
    # ---------- plantas ----------
    for i, (px, ph) in enumerate(PLANTAS):
        Z.planta(d, g, px, ph, vida=0.25 * seg(t, t10 + 0.1 * i, t10 + 1.2 + 0.1 * i) + 0.35 * seg(t, TR + 0.1 * i, TR + 2) + 0.4 * seg(t, t30 + 0.1 * i, t30 + 1.8), t=t, luz=0.15 + 0.4 * luz)
    for i, (fx, fh) in enumerate(FLORES): Z.flor(d, fx, fh * seg(t, t30 + 0.8 + 0.15 * i, t30 + 2.0 + 0.15 * i))
    # ---------- IZQUIERDA: paraguas ----------
    ab = seg(t, s1 + 0.1, s1 + 0.6)                       # abre
    ci = seg(t, t30 + 1.2, t30 + 2.0)                     # cierra
    ok = 0.0 if t < s1 else ab * (1 - ci)
    baja = seg(t, t30 + 2.0, t30 + 2.6)
    if t < t30 + 1.9: pl = Z.lerp_pose(P["stand"], Z.CON_PARAGUAS, 1.0)
    else: pl = Z.lerp_pose(Z.CON_PARAGUAS, dict(Z.PALMA, le=(-30, -212), lh=(-46, -150)), baja)
    figure(d, XL, pl, col=tuple(int(lerp(a, b, 0.25 * seg(t, s1, s1 + 1) * (1 - ci))) for a, b in zip(CREAM, (125, 122, 132))))
    if baja < 0.5: Z.paraguas(d, XL + 34, GY - 256, ok)
    else: Z.paraguas(d, XL - 46, GY - 150, 0.0, largo=-0 + 130, alpha=255 * seg(t, t30 + 2.3, t30 + 2.6))
    ba = 255 * seg(t, s1 + 1.0, s1 + 1.3) * (1 - seg(t, s2 + 0.2, s2 + 0.5))
    # ---------- DERECHA: se moja ----------
    man = seg(t, s2 + 0.1, s2 + 0.9); pal = seg(t, s2 + 0.8, s2 + 1.5)
    mir = 0.5 + 0.5 * math.sin(t * 1.3)
    pr = Z.lerp_pose(P["stand"], dict(P["stand"], re=(44, -226), rh=(60, -176)), man) if pal <= 0 else Z.lerp_pose(dict(P["stand"], re=(44, -226), rh=(60, -176)), Z.PALMA, pal)
    ab2 = seg(t, t30 + 2.2, t30 + 3.0)                    # abre también el otro brazo
    if ab2 > 0: pr = Z.lerp_pose(pr, dict(Z.PALMA, le=(-46, -226), lh=(-102, -246), head=(0, -304)), ab2)
    figure(d, XR, pr, col=tuple(int(lerp(a, b, 0.4 * luz)) for a, b in zip(CREAM, (205, 255, 250))))
    Z.manga(d, XR, pr, man)
    if pal > 0.5:
        g.ellipse([XR + 40, GY - 310, XR + 164, GY - 190], fill=(120, 245, 238, int((90 + 40 * mir + 60 * luz) * pal)))
        Z.anillos(d, XR + 102, GY - 252, t, s2 + 1.5, 60, rmax=60)
    if luz > 0: g.ellipse([XR - 140, GY - 390, XR + 140, GY + 20], fill=(80, 230, 225, int(70 * luz)))
    # ---------- la gente que pasa (día 10) ----------
    for i, (t0, xa, xb) in enumerate([(t10 + 0.2, 1150, 440), (t10 + 0.9, 1260, 560)]):
        if t10 < t < th2:
            u = seg(t, t0, t0 + 2.6); fuera = seg(t, th1 + 0.1, th1 + 2.2)
            xx = lerp(xa, xb, u) - (xb + 120) * fuera
            if xx < -90: continue
            mov = 1.0 if (0 < u < 1 or fuera > 0) else 0.0
            p = Z.walk_pose(t * 8 + i, amp=0.7 * mov); p["re"], p["rh"] = Z.CON_PARAGUAS["re"], Z.CON_PARAGUAS["rh"]
            if u >= 1 and fuera <= 0: p["head"] = (12, -296)
            Z.mini_figure(d, xx, p, k=0.6, col=(176, 178, 184))
            Z.paraguas(d, xx + 20, GY - 154, 1.0, col=(60, 64, 76), borde=(176, 178, 184), r=72, largo=94)
    if t10 < t < th1: Z.bocadillo(d, 500, GY - 345, "¿QUÉ HACE?", alpha=255 * seg(t, t10 + 2.5, t10 + 2.8) * (1 - seg(t, th1 - 0.4, th1 - 0.1)), size=26, cola=-1)
    # ---------- lluvia ----------
    ux = XL + 34; utop = GY - 256 - 170
    def techo(x):
        dx = (x - ux) / 138
        if ok > 0.5 and abs(dx) < 1: return utop + 88 * (1 - math.sqrt(1 - dx * dx))
        if abs(x - (XR + 102)) < 14 and pal > 0.5: return GY - 250
        if abs(x - XR) < 30: return GY - 334
        return None
    Z.lluvia(d, g, t, k=1.0, luz=luz, techo=techo, zona=(XR - 95, XR + 170, pal))
    if ok > 0.6:                                          # chorritos del borde del paraguas
        for sg in (-1, 1):
            ph = (t * 1.6 + (0.5 if sg > 0 else 0)) % 1; yy = lerp(utop + 92, GY, ph * ph)
            d.ellipse([(ux + sg * 137 - 4) * S, (yy - 7) * S, (ux + sg * 137 + 4) * S, (yy + 7) * S], fill=Z.GRIS_LLUVIA + (220,))
    Z.bocadillo(d, XL + 10, GY - 490, "¡QUÉ ASCO DE DÍA!", alpha=ba, size=26, cola=-1)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th1 - 0.4, th1)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, min(255, la), "CON PARAGUAS", "SE MOJA", t10, t30, 46, lx=280, rx=780)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ UN MUSULMÁN", W / 2, 505, 42, al); spaced(d, "SE DEJA MOJAR POR LA LLUVIA?", W / 2, 575, 36, al, track=0.2)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO SE TAPA"), (s2, t10 - 0.1, "EL OTRO DEJA QUE LE TOQUE"),
                  (t10, tq - 0.1, "LA GENTE LE MIRA RARO"), (t30, tfin - 0.1, "Y EL OTRO CIERRA EL PARAGUAS")])
    Z.pregunta(d, t, tq, th1 - 0.05, "¿POR QUÉ LO HACE?")
    if th1 <= t < th2:
        al = seg(t, th1, th1 + 0.4) * (1 - seg(t, th2 - 0.35, th2 - 0.05)) * 255
        for i, ln in enumerate(["EL PROFETA SE DESCUBRIÓ", "UN POCO… PARA QUE LA", "LLUVIA LE MOJARA"]):
            spaced(d, ln, W / 2, 350 + 66 * i, 40, al * seg(t, th1 + 0.8 * i, th1 + 0.8 * i + 0.5), track=0.24)
        spaced(d, "SAHIH MUSLIM 898", W / 2, 560, 32, al * 0.85 * seg(t, th1 + 1.8, th1 + 2.2), bold=False, col=(190, 225, 222))
    Z.fuente(d, t, th2 + 0.9, th3, ["«PORQUE ACABA", "DE VENIR", "DE SU SEÑOR»"], "SAHIH MUSLIM 898", ref_t=0.2)
    Z.fuente(d, t, th3, t30, ["«OH ALLAH, QUE SEA", "UNA LLUVIA", "BENEFICIOSA»"], "SAHIH AL-BUJARI 1032", ref_t=1.0)
    Z.final(d, t, tfin, "NO ES SOLO AGUA.", "ES UN REGALO RECIÉN LLEGADO.", task, "CUANDO LLUEVA…", "¿SACARÁS LA MANO?")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
