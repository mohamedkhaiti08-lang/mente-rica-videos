# Estilo Noche · MÁS VOLUMEN vs SE REFUGIA · "¿Sabes por qué un musulmán pide refugio cuando ladran los perros de noche?" (Sunan Abi Dawud 5103, sahih)
# Apuesta segura + PARTE 2 del burro (Bujari 3303: 817 TikTok / 1.244 IG, el 2.º mejor reel de 14 días): «lo invisible de noche»
# con un animal concreto y gancho «¿Sabes por qué un musulmán…?».
# Una calle de noche con una farola. Un perro ladra («¡GUAU!» + ondas) hacia la nada. Uno se pone los cascos y sube el volumen
# (notas + barras de volumen); el otro dice «me refugio en Allah» y le rodea una cúpula de luz. Día 10: vuelve a ladrar y él sube más.
# «¿A QUIÉN LE LADRAN?» → silencio → «MIRA LO QUE VEN ELLOS»: aparecen las sombras (dos se sientan junto al de los cascos;
# la que va hacia el otro se deshace contra su cúpula). Día 30: uno sentado y pesado (humo y grietas debajo); el otro en paz:
# raíces, luz y cielo turquesa. Lema «ELLOS LO VEN. TÚ, REFÚGIATE.».
# Objetos nuevos (en piezas.py): perro que ladra, cascos, notas musicales, barras de volumen, farola de calle.
# Uso: python3 2026-12-10-1200-perros-noche.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán pide refugio cuando ladran los perros de noche?",
         "Uno se pone los cascos y sube el volumen.",
         "El otro dice: me refugio en Allah.",
         "Día diez. Ladran otra vez… y él, más volumen.",
         "Pero… ¿a quién le ladran?",
         "Mira lo que ven ellos.",
         "Día treinta. Uno, más pesado. El otro, en paz.",
         "El Profeta, la paz sea con él, dijo: si oís ladrar a los perros de noche, refugiaos en Allah: ven lo que vosotros no veis.",
         "Ellos lo ven. Tú, refúgiate.",
         "¿Lo sabías? Escribe: me refugio en Allah."]
PAUSAS = [0.3, 0.35, 0.5, 0.4, 2.3, 1.1, 0.45, 0.4, 0.35, 1.0]
def SFX(s): return [dict(t=s[2] + 1.5, f=1320, dur=0.8, v=0.06), dict(t=s[5] + 0.2, f=880, dur=1.2, v=0.06),
                    dict(t=s[6] + 2.4, f=660, dur=2.0, v=0.08), dict(t=s[6] + 2.55, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-10-1200-perros-noche.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.12)
s0, s1, s2, t10, tq, trev, t30, thad, tfin, task = starts
tluz = t30 + 2.4                   # el que se refugia: luz y paz
print("DUR", DUR, starts)

XL, XR, XD, XF = 190, 860, 540, 660   # figuras, perro y farola
SOMBRA = (112, 100, 138)
AZUL = (120, 200, 230)
LADRIDOS = [-0.4, s1 + 1.2, t10 + 0.1, tq + 0.1, t30 + 0.3]   # el perro ladra (cada uno ~1.4 s)

def ladra(t):
    return max([math.sin(math.pi * seg(t, r, r + 1.4)) if r <= t < r + 1.4 else 0 for r in LADRIDOS] + [0])

def frame(t):
    bright = 0.08 + 0.05 * seg(t, s2 + 0.6, s2 + 1.8) + 0.78 * seg(t, tluz, tluz + 2.4)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    Z.luna(d, g, 930, 640, alpha=200 * (1 - seg(t, tluz, tluz + 1.5)))
    # ---------- bajo el suelo ----------
    hk = 0.25 * seg(t, s1 + 0.6, s1 + 2.0) + 0.3 * seg(t, t10 + 0.3, t10 + 2.0) + 0.45 * seg(t, t30, t30 + 2.0)
    Z.humo_dentro(du, XL + 30, hk, t)
    Z.grietas(d, XL + 30, seg(t, t10 + 0.8, t10 + 2.6) * 0.5 + 0.5 * seg(t, t30, t30 + 2.0), seed=4)
    rg = 0.3 * seg(t, s2 + 1.6, s2 + 3.0) + 0.3 * seg(t, t10 + 0.6, t10 + 2.2) + 0.4 * seg(t, tluz, tluz + 2.0)
    Z.roots(d, rg, x0=XR)
    # ---------- farola y perro ----------
    Z.farola(d, g, XF, luz=0.9, alto=440, lado=-1)
    lb = ladra(t)
    bx, by = Z.perro(d, XD, 1.25, t, ladra=lb, lado=-1)
    if lb > 0.05:
        Z.bocadillo(d, bx - 20, by - 80, "¡GUAU!", alpha=255 * min(1, lb * 2), size=28, cola=1)
        Z.ondas_sonido(d, bx, by, t, lb, lado=-1)
    # ---------- IZQUIERDA: cascos y más volumen ----------
    vol = 0.35 + 0.3 * seg(t, s1 + 0.8, s1 + 1.6) + 0.35 * seg(t, t10 + 1.5, t10 + 2.2)
    puesta = seg(t, s1 + 0.2, s1 + 0.8)
    if t < t30:
        if t < s1 + 0.9:
            pose = Z.lerp_pose(P["stand"], Z.MIEDO, math.sin(math.pi * seg(t, s1, s1 + 0.9)))
        else:
            pose = P["stand"]
        figure(d, XL, pose)
        hx, hy = XL + pose["head"][0], GY + pose["head"][1]
        ny = hy
    else:
        pose = Z.lerp_pose(P["stand"], Z.SENTADO_CANSADO, seg(t, t30, t30 + 1.0))
        figure(d, XL - 30 * seg(t, t30, t30 + 1.0), pose, alpha=int(255 - 70 * seg(t, tluz, tluz + 1.5)))
        hx, hy = XL - 30 * seg(t, t30, t30 + 1.0) + pose["head"][0], GY + pose["head"][1]
        ny = hy
    Z.cascos(d, hx, hy, alpha=255 * puesta)
    if puesta > 0:
        Z.notas(d, hx + 40, ny - 40, t, vol * puesta, seed=3, n=3 + int(3 * vol))
        bv = 255 * seg(t, s1 + 0.9, s1 + 1.3) * (1 - seg(t, tq - 0.3, tq))
        Z.barra_volumen(d, XL - 50, GY - 360 - 40, vol, alpha=bv)
    # sombras que ven los perros (solo desde la revelación)
    rev = seg(t, trev, trev + 1.0)
    for i, (sx, k_) in enumerate(((80, 0.5), (330, 0.52))):
        if rev > 0:
            Z.sombra_sale(du, sx, k_, rev, 230, t, seed=i, col=SOMBRA)
    # ---------- DERECHA: se refugia ----------
    if t < s2:
        pr = P["stand"]
    elif t < tluz:
        pr = Z.lerp_pose(P["stand"], Z.DUA, seg(t, s2, s2 + 0.5) * (1 - seg(t, s2 + 2.4, s2 + 2.9)))
    else:
        pr = Z.lerp_pose(P["stand"], P["joy"], seg(t, tluz, tluz + 0.6) * (1 - seg(t, tfin - 0.5, tfin)))
    figure(d, XR, pr)
    cup = seg(t, s2 + 0.6, s2 + 1.8)
    pul = max(0, 1 - abs(t - (trev + 1.6)) * 2)
    Z.cupula(d, g, XR, cup, t, r=175 + 30 * pul)
    if s2 < t < t10 - 0.1:
        Z.bocadillo(d, 740, 790, "ME REFUGIO EN ALLAH", alpha=255 * seg(t, s2 + 0.1, s2 + 0.4) * (1 - seg(t, t10 - 0.5, t10 - 0.1)), size=26, cola=1)
    if trev <= t < trev + 1.6:     # la sombra que va hacia él se deshace contra la cúpula
        u = seg(t, trev, trev + 1.6)
        Z.sombra(du, lerp(600, XR - 190, u), 0.5, 230 * rev * (1 - seg(u, 0.85, 1.0)), t, col=SOMBRA)
    Z.chispas(d, XR - 180, GY - 120, t, trev + 1.55, dur=1.5, n=22, seed=5)
    if t > tluz:
        Z.destellos(d, g, XR, GY - 420, GY - 40, t, seg(t, tluz, tluz + 1.0), seed=8, col=(170, 250, 240))
        g.ellipse([XR - 170, GY - 440, XR + 170, GY + 30], fill=(80, 230, 225, int(80 * seg(t, tluz, tluz + 2.0))))
    Z.anillos(d, XR, GY - 160, t, tluz + 0.2, 2.4)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "MÁS VOLUMEN", "SE REFUGIA", t10, t30, 46, lx=270, rx=760)
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿POR QUÉ CUANDO LADRA UN PERRO?"),
                  (s1, s2 - 0.1, "UNO SE PONE LOS CASCOS"), (s2, t10 - 0.1, "EL OTRO SE REFUGIA EN ALLAH"),
                  (t10, tq - 0.1, "LADRAN OTRA VEZ… MÁS VOLUMEN"), (trev, t30 - 0.1, "MIRA LO QUE VEN ELLOS"),
                  (t30, thad - 0.1, "UNO, MÁS PESADO. EL OTRO, EN PAZ")])
    Z.pregunta(d, t, tq, trev - 0.1, "¿A QUIÉN LE LADRAN?")
    Z.fuente(d, t, thad, tfin, ["«SI OÍS LADRAR A LOS", "PERROS DE NOCHE,", "REFUGIAOS EN ALLAH: VEN", "LO QUE VOSOTROS NO VEIS»"], "SUNAN ABI DAWUD 5103")
    Z.final(d, t, tfin, "ELLOS LO VEN.", "TÚ, REFÚGIATE.", task, "¿LO SABÍAS? ESCRIBE", "«ME REFUGIO EN ALLAH»")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
