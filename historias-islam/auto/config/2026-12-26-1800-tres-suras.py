# Estilo Noche · SALE SIN MÁS vs RECITA ×3 · "¿Sabes qué tres suras le bastan a un musulmán… para todo?" (Sunan Abi Dawud 5082)
# APUESTA SEGURA: variante del mejor vídeo de los últimos 14 días (lluvia, 20 dic: 3.072 TikTok / 3.068 IG, unas 4 veces la media)
# + «amenaza invisible de noche» + gancho «¿Sabes qué…?» + algo útil y guardable (las tres suras, tarde y mañana).
# Noche de lluvia muy oscura (como la del hadiz). Los dos salen de casa. Uno sale sin decir nada; el otro recita Al-Ijlás,
# Al-Falaq y An-Nás: cada sura sube en luz y se queda como un anillo a su alrededor; un contador de tres puntos marca ×1 ×2 ×3.
# Día 10: salen sombras de la tierra; al primero se le suben encima, al segundo rebotan contra los anillos y la lluvia resbala.
# «¿QUÉ TIENE ÉL QUE EL OTRO NO TIENE?» → hadiz. Día 30: el otro también recita; las sombras huyen y la lluvia se vuelve luz.
# Objetos nuevos (en piezas.py): tres_veces (contador ×1 ×2 ×3). Reutiliza anillos_dua, nubarron, lluvia, sombra_sale, sombra_huye.
# Uso: python3 2026-12-26-1800-tres-suras.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué tres suras… le bastan a un musulmán para todo?",
         "Noche de lluvia. Uno sale sin decir nada.",
         "El otro, antes de salir, recita tres suras… tres veces.",
         "Día diez. La noche es más oscura.",
         "¿Qué tiene él… que el otro no tiene?",
         "En una noche así, el Profeta, la paz sea con él, dijo:",
         "Recita las tres últimas suras, tres veces, tarde y mañana. Te bastarán para todo.",
         "Día treinta. El otro también las recita.",
         "Tres suras. Tres veces.",
         "¿Y tú? ¿Las dices cada mañana… y cada noche?"]
PAUSAS = [0.3, 0.3, 1.2, 0.25, 1.3, 0.3, 0.45, 0.6, 0.35, 1.3]
def SFX(s): return [dict(t=s[2] + 2.4, f=1320, dur=0.8, v=0.04), dict(t=s[2] + 3.1, f=1320, dur=0.8, v=0.04), dict(t=s[2] + 3.75, f=1320, dur=0.8, v=0.05),
                    dict(t=s[6] + 0.1, f=660, dur=2.0, v=0.07), dict(t=s[6] + 0.25, f=990, dur=2.0, v=0.05),
                    dict(t=s[7] + 1.4, f=1320, dur=1.2, v=0.05), dict(t=s[8] + 0.05, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-26-1800-tres-suras.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, t10, tq, th, th2, t30, tfin, task = starts
print("DUR", DUR, starts)

XL, XR = 255, 755
SURAS = ["AL-IJLÁS", "AL-FALAQ", "AN-NÁS"]
RS = (195, 225, 255); RY = 1.75
TEAL = (130, 240, 232)
# cada sura sube (s2+0.4 .. ) y luego cuenta ×1 ×2 ×3
def k_anillo(t, i, a, paso=0.55): return seg(t, a + paso * i, a + paso * i + 0.6)

def etiquetas_anillos(d, x, ks, t, size=20):
    """Nombre de cada sura en el costado izquierdo de su anillo (encima no caben: la cabeza y las nubes)."""
    for i, (k, r, txt) in enumerate(zip(ks, RS, SURAS)):
        if k <= 0: continue
        rr = r * (0.7 + 0.3 * k); a = math.radians(236)
        px, py = x + rr * math.cos(a), GY + rr * RY * math.sin(a)
        al = int(230 * k); tw = len(txt) * size * 0.82 + 22
        d.rounded_rectangle([(px - tw / 2) * S, (py - size * 0.75) * S, (px + tw / 2) * S, (py + size * 0.75) * S], radius=int(size * 0.75 * S), fill=(14, 30, 36, al))
        spaced(d, txt, px, py, size, al, track=0.22, col=(190, 250, 245))

def frame(t):
    luz = seg(t, th2 + 0.6, th2 + 2.4)
    fin = seg(t, t30 + 1.4, t30 + 3.0)
    bright = 0.02 + 0.05 * seg(t, s2 + 2, s2 + 4) + 0.22 * luz + 0.25 * fin
    base, fg, d, glow, g = Z.base_frame(t, bright)
    sh, ds = Z.new_layer()
    un, du = Z.new_layer()
    oscuro = seg(t, t10, t10 + 1.0) * (1 - fin)
    # ---------- nubarrones y lluvia ----------
    nal = 255 * (1 - seg(t, t30 + 2.6, t30 + 4.0))                # al final el cielo se despeja
    Z.nubarron(d, g, 270, 665, t, k=1.0, luz=0.6 * max(luz, fin), seed=2, ancho=1.0, alpha=nal)
    Z.nubarron(d, g, 820, 650, t, k=1.0, luz=0.6 * max(luz, fin), seed=5, ancho=1.1, alpha=nal)
    # ---------- casas detrás (de donde salen) ----------
    Z.puerta(d, XL - 120, open_k=seg(t, s1 + 0.4, s1 + 1.2), h=230, alpha=200)
    Z.puerta(d, XR + 125, open_k=0.6 + 0.4 * seg(t, s2, s2 + 0.8), h=230, alpha=200, lado=-1)
    # ---------- anillos del que recita (derecha) ----------
    ks_r = [k_anillo(t, i, s2 + 1.0) for i in range(3)]
    Z.anillos_dua(d, g, XR, GY, ks_r, [""] * 3, t, rs=RS, ry=RY); etiquetas_anillos(d, XR, ks_r, t)
    n_r = 3 * seg(t, s2 + 1.8, s2 + 3.8)
    if t < th2: Z.tres_veces(d, g, XR, GY + 70, n_r, t)
    # anillos del de la izquierda (día 30)
    ks_l = [k_anillo(t, i, t30 + 0.8, 0.45) for i in range(3)]
    Z.anillos_dua(d, g, XL, GY, ks_l, [""] * 3, t, rs=RS, ry=RY); etiquetas_anillos(d, XL, ks_l, t)
    if t < t30 + 3.2: Z.tres_veces(d, g, XL, GY + 70, 3 * seg(t, t30 + 1.0, t30 + 2.2), t)
    # nombres que suben de la boca y se posan en su anillo
    for i, nm in enumerate(SURAS):
        u = seg(t, s2 + 0.4 + 0.55 * i, s2 + 1.2 + 0.55 * i)
        if 0 < u < 1:
            a_ = math.radians(236); tx, ty = XR + RS[i] * math.cos(a_), GY + RS[i] * RY * math.sin(a_)
            spaced(d, nm, lerp(XR + 10, tx, u), lerp(GY - 330, ty, u), 22, 255 * min(1, u * 3) * (1 - seg(t, s2 + 1.0 + 0.55 * i + 0.5, s2 + 1.0 + 0.55 * i + 0.6)), track=0.22, col=(190, 250, 245))
    # ---------- bajo el suelo ----------
    Z.roots(d, seg(t, th2 + 0.8, th2 + 3.5), x0=XR,
            col=tuple(int(lerp(a, b, luz)) for a, b in zip(CREAM, (150, 245, 238))))
    Z.roots(d, seg(t, t30 + 3.2, t30 + 5), x0=XL, col=(150, 245, 238))
    # ---------- sombras (día 10) ----------
    sube = seg(t, t10 + 0.3, t10 + 1.5)
    huye = seg(t, t30 + 1.8, t30 + 2.8)
    if sube > 0 and huye < 1:
        a_s = 235 * (1 - huye)
        # dos sombras van a por el de la izquierda
        u1 = seg(t, t10 + 1.0, t10 + 2.6)
        x1 = lerp(470, XL + 70, u1)
        if huye <= 0:
            Z.sombra_sale(ds, x1, 0.85, sube, a_s, t, seed=1)
            Z.sombra_sale(ds, lerp(40, XL - 80, u1), 0.7, sube, a_s * 0.9, t, seed=3)
        else:
            Z.sombra_huye(ds, XL + 70, -200, huye, a_s, t, k=0.85, seed=1, hunde=huye)
            Z.sombra_huye(ds, XL - 80, -300, huye, a_s, t, k=0.7, seed=3, hunde=huye)
        # una va a por el de la derecha y rebota contra los anillos
        u2 = seg(t, t10 + 1.0, t10 + 2.2)
        reb = seg(t, t10 + 2.2, t10 + 3.0)
        x2 = lerp(1060, XR + RS[2] + 55, u2) + 90 * reb * (1 - 0.3 * math.sin(t * 3))
        if huye <= 0: Z.sombra_sale(ds, x2, 0.75, sube, a_s, t, seed=7)
        else: Z.sombra_huye(ds, x2, 1300, huye, a_s, t, k=0.75, seed=7, hunde=huye)
        if 0 < reb < 1:
            fx = XR + RS[2] + 5
            g.ellipse([fx - 60, GY - 290, fx + 60, GY - 170], fill=(170, 255, 250, int(160 * math.sin(math.pi * reb))))
    # ---------- IZQUIERDA: sale sin más ----------
    sal = seg(t, s1 + 0.9, s1 + 2.2)
    xl = lerp(XL - 120, XL, sal)
    pl = Z.walk_pose(t * 6, 0.8 * min(1, 4 * sal * (1 - sal)) + 0.02) if t < s1 + 2.3 else dict(P["stand"])
    miedo = seg(t, t10 + 2.2, t10 + 3.0) * (1 - seg(t, t30 + 0.2, t30 + 0.9))
    if miedo > 0: pl = Z.lerp_pose(pl, Z.TAPA_CABEZA, miedo)
    if t >= t30 + 0.2: pl = Z.lerp_pose(Z.lerp_pose(P["stand"], Z.TAPA_CABEZA, 1 - seg(t, t30 + 0.2, t30 + 0.9)), Z.espejo(Z.DUA), seg(t, t30 + 0.3, t30 + 1.0))
    if t >= t30 + 2.4: pl = Z.lerp_pose(Z.espejo(Z.DUA), Z.MIRA_ARRIBA, seg(t, t30 + 2.4, t30 + 3.2))
    gris = 0.4 * seg(t, t10 + 2.2, t10 + 3.2) * (1 - seg(t, t30 + 1, t30 + 2))
    temb = 2.5 * math.sin(t * 29) * miedo
    figure(d, xl + temb, pl, col=tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, (118, 116, 128))))
    # ---------- DERECHA: recita ×3 ----------
    rec = seg(t, s2 + 0.1, s2 + 0.6) * (1 - seg(t, s2 + 4.4, s2 + 4.9))
    xr = XR
    pr = Z.lerp_pose(P["stand"], Z.DUA, rec)
    if t >= th2 + 0.6: pr = Z.lerp_pose(P["stand"], Z.MIRA_ARRIBA, seg(t, th2 + 0.6, th2 + 1.4))
    if t >= t30 + 2.4: pr = Z.lerp_pose(Z.MIRA_ARRIBA, Z.MANOS_CIELO, seg(t, t30 + 2.4, t30 + 3.2))
    figure(d, xr, pr, col=tuple(int(lerp(a, b, 0.45 * max(luz, fin))) for a, b in zip(CREAM, (205, 255, 250))))
    # ---------- lluvia (resbala por el anillo exterior) ----------
    def techo(x):
        for cx, ks in ((XR, ks_r), (XL, ks_l)):
            k = ks[2]
            if k > 0.6:
                rr = RS[2] * (0.7 + 0.3 * k); dx = (x - cx) / rr
                if abs(dx) < 1: return GY - rr * RY * math.sqrt(1 - dx * dx)
        if abs(x - xl) < 26: return GY - 334
        return None
    Z.lluvia(d, g, t, k=1.0, luz=max(luz * 0.8, fin), techo=techo)
    # oscuridad extra del día 10 (sobre el cielo, sin halo)
    if oscuro > 0:
        du.rectangle([0, 0, W * S, (GY - 2) * S], fill=(4, 6, 10, int(110 * oscuro)))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, tq - 0.4, tq)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, min(255, la), "SALE SIN MÁS", "RECITA ×3", t10, t30, 46, lx=275, rx=760)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ TRES SURAS", W / 2, 505, 44, al); spaced(d, "LE BASTAN PARA TODO?", W / 2, 572, 40, al, track=0.24)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO SALE SIN DECIR NADA"), (s2, t10 - 0.1, "EL OTRO RECITA TRES SURAS, TRES VECES"),
                  (t10, tq - 0.1, "LA NOCHE ES MÁS OSCURA"), (t30, tfin - 0.1, "EL OTRO TAMBIÉN LAS RECITA")])
    Z.pregunta(d, t, tq, th - 0.05, "¿QUÉ TIENE ÉL QUE EL OTRO NO?")
    if th <= t < th2:
        al = 255 * seg(t, th, th + 0.4) * (1 - seg(t, th2 - 0.3, th2))
        for i, ln in enumerate(["UNA NOCHE DE LLUVIA", "Y MUY OSCURA, EL PROFETA", "(LA PAZ SEA CON ÉL) DIJO:"]):
            spaced(d, ln, W / 2, 360 + 66 * i, 38, al * seg(t, th + 0.6 * i, th + 0.6 * i + 0.4), track=0.22)
    if th2 <= t < t30:                                           # la fuente (más arriba: debajo están las nubes)
        al = 255 * seg(t, th2, th2 + 0.5) * (1 - seg(t, t30 - 0.4, t30))
        for i, ln in enumerate(["«AL-IJLÁS, AL-FALAQ", "Y AN-NÁS, TRES VECES,", "TARDE Y MAÑANA:", "TE BASTARÁN PARA TODO»"]):
            spaced(d, ln, W / 2, 300 + 64 * i, 40, al * seg(t, th2 + 0.8 * i, th2 + 0.8 * i + 0.5), track=0.26)
        spaced(d, "SUNAN ABI DAWUD 5082 · HASAN", W / 2, 572, 30, al * 0.85 * seg(t, th2 + 2.6, th2 + 3.0), bold=False, col=(190, 225, 222))
    Z.final(d, t, tfin, "TRES SURAS. TRES VECES.", "TE BASTAN PARA TODO.", task, "¿LAS DICES CADA MAÑANA…", "Y CADA NOCHE?")
    return Z.finish(base, fg, glow, bright, over=sh, under=un)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
