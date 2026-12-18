# Estilo Noche · LO IGNORA vs LE DA AGUA · "¿Sabes por qué Allah perdonó a un hombre… por un perro?" (Sahih al-Bujari 2363)
# Explorar: ANIMALES + ESPERANZA, con gancho «¿Sabes por qué…?» (para ganar también en IG).
# Un POZO EN SECCIÓN (se ve el interior bajo el suelo). Los dos beben. Fuera, un perro come barro de la sed. Uno sigue su camino
# (contraste nuestro, no está en el hadiz); el otro piensa «TIENE LA MISMA SED QUE YO», baja otra vez, llena su ZAPATO de agua
# y sube con él entre los dientes. «¿CUÁNTO VALE ESO?» → el agua del pozo se enciende y sale una COLUMNA DE LUZ: «Allah le perdonó».
# Luego aparecen un gato y un pájaro: «por todo ser vivo hay recompensa». Lema «NADA BUENO ES PEQUEÑO PARA ALLAH.»
# Objetos nuevos (en piezas.py): pozo_fondo, pozo_brocal, zapato, columna_luz, trepa_pose, poses BEBE_POZO y DA_AGUA; perro(cabeza, lengua).
# Uso: python3 2026-12-20-1800-perro-pozo.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué Alá perdonó a un hombre… por un perro?",
         "Mucho calor. Los dos beben agua de un pozo.",
         "Fuera, un perro come barro… de la sed que tiene.",
         "Uno lo ve… y sigue su camino.",
         "El otro piensa: tiene la misma sed que tenía yo.",
         "Baja otra vez al pozo. Llena su zapato de agua. Y sube con él entre los dientes.",
         "Nadie le ve. ¿Cuánto vale eso?",
         "Alá se lo agradeció… y le perdonó.",
         "Le preguntaron al Profeta, la paz sea con él: ¿hay recompensa por los animales? Y dijo: sí, por todo ser vivo.",
         "Nada bueno es pequeño para Alá.",
         "¿Y tú? ¿A qué animal has ayudado?"]
PAUSAS = [0.3, 0.25, 0.3, 0.3, 0.3, 0.5, 1.3, 0.6, 0.35, 0.35, 1.0]
def SFX(s): return [dict(t=s[5] + 2.6, f=1320, dur=0.9, v=0.05), dict(t=s[7] + 0.1, f=660, dur=2.0, v=0.07),
                    dict(t=s[7] + 0.25, f=990, dur=2.0, v=0.05), dict(t=s[8] + 5.2, f=1320, dur=1.2, v=0.05), dict(t=s[9] + 0.2, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-20-1800-perro-pozo.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.16)
s0, s1, s2, s3, s4, s5, tq, thad, th2, tfin, task = starts
print("DUR", DUR, starts)

XL, XP, XR, XD = 230, 500, 730, 935        # ignora, pozo, ayuda, perro
XG = 700                                    # donde le da de beber
YA = 1545                                   # pies en el agua
BR = GY - 78                                # borde del brocal
T0 = s4 + 2.1                               # empieza a ir hacia el pozo
TB, TF, TS = s5 + 0.2, s5 + 1.6, s5 + 2.6   # baja, llega al fondo, empieza a subir
TT, TG = s5 + 4.7, tq + 1.1                 # arriba del brocal, junto al perro

def hombre(t):
    """(x, y_pies, pose, zapato(x, y, rot) o None, dentro) del que ayuda."""
    if t < s1: return XR, GY, P["stand"], None, False
    if t < T0:
        k = seg(t, s1 + 0.2, s1 + 0.7) * (1 - seg(t, s2 - 0.2, s2 + 0.3))
        return XR, GY, Z.lerp_pose(P["stand"], Z.espejo(Z.BEBE_POZO), k), None, False
    if t < TB - 0.3:
        u = seg(t, T0, TB - 0.3); return lerp(XR, XP + 130, u), GY, Z.espejo(Z.walk_pose(t * 9, 0.8)), None, False
    if t < TB + 0.35:                                     # pasa por encima del brocal
        u = seg(t, TB - 0.3, TB + 0.35); return lerp(XP + 130, XP, u), lerp(GY, BR, u) - 30 * math.sin(math.pi * u), Z.trepa_pose(t * 6), None, u > 0.6
    if t < TF: u = seg(t, TB + 0.35, TF); return XP, lerp(BR, YA, u), Z.trepa_pose(t * 11), None, True
    if t < TS:                                            # llena el zapato
        u = seg(t, TF, TF + 0.4); p = Z.lerp_pose(P["stand"], dict(P["stand"], head=(16, -280), re=(40, -190), rh=(34, -118)), u)
        return XP, YA, p, (XP + 28, YA - 104 + 30 * math.sin(math.pi * seg(t, TF + 0.3, TS - 0.2)), 0.0), True
    if t < TT: u = seg(t, TS, TT); y = lerp(YA, BR, u); return XP, y, Z.trepa_pose(t * 10), (XP + 26, y - 262, 0.12 * math.sin(t * 6)), True
    if t < TT + 0.45:
        u = seg(t, TT, TT + 0.45); x, y = lerp(XP, XP + 130, u), lerp(BR, GY, u) - 24 * math.sin(math.pi * u)
        return x, y, Z.walk_pose(t * 6, 0.5), (x + 30, y - 268, 0.0), u < 0.4
    u = seg(t, TT + 0.45, TG); x = lerp(XP + 130, XG, u); g_ = seg(t, TG - 0.3, TG + 0.2)
    fin = seg(t, th2 + 1.0, th2 + 1.6)
    p = Z.lerp_pose(Z.walk_pose(t * 6, 0.5 * (1 - u)), Z.DA_AGUA, g_)
    if fin > 0: p = Z.lerp_pose(Z.DA_AGUA, Z.espejo(Z.DUA), fin) if t < task else Z.espejo(Z.DUA)
    zx, zy = lerp(x + 30, XG + 108, g_), lerp(GY - 268, GY - 92, g_)
    if fin > 0: zx, zy = lerp(zx, XD - 150, fin), lerp(zy, GY - 24, fin)
    return x, GY, p, (zx, zy, 0.0), False

def frame(t):
    luz = seg(t, thad, thad + 1.6)
    bright = 0.05 + 0.08 * seg(t, s5, s5 + 4) + 0.6 * luz + 0.15 * seg(t, th2 + 3, th2 + 6)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    Z.columna_luz(d, g, XP, luz * (1 - 0.6 * seg(t, th2, th2 + 1)), t)
    Z.ondas_calor(d, 60, 1000, 0.6 * (1 - seg(t, s5, s5 + 1)), t)
    # ---------- pozo ----------
    ya = Z.pozo_fondo(d, g, XP, t, agua=0.13 + 0.8 * seg(t, thad, thad + 2.2), luz=luz)
    x, y, p, z, dentro = hombre(t)
    colr = tuple(int(lerp(a, b, 0.4 * luz)) for a, b in zip(CREAM, (205, 255, 250)))
    if dentro:
        Z.mini_figure(d, x, p, k=1.0, col=colr, y0=y); g.ellipse([x - 70, y - 330, x + 70, y], fill=(120, 225, 235, 60))
        if z: Z.zapato(d, g, z[0], z[1], 0.95, agua=seg(t, TF + 0.6, TF + 1.1), rot=z[2], brillo=0.7 * seg(t, TF + 0.6, TF + 1.1))
        if t < TS + 2 and t > TF + 0.5: Z.anillos(d, XP, YA - 10, t, TF + 0.5, 1.2, rmax=30)
    Z.pozo_brocal(d, XP)
    # gotas que caen del zapato al subir
    if TS < t < TT and z:
        for i in range(3):
            ph = (t * 1.5 + i / 3) % 1; Z.gota(d, g, z[0] + 8 * i - 8, min(ya, z[1] + 24 + ph * 190), r=5, alpha=255 * (1 - ph))
    # ---------- raíces de luz bajo el que ayuda ----------
    Z.roots(d, seg(t, thad + 0.4, thad + 3), x0=820, col=(150, 245, 238))
    # ---------- IZQUIERDA: lo ignora ----------
    ve = seg(t, s3 + 0.3, s3 + 2.2)
    if t < s3 + 0.2:
        k = seg(t, s1 + 0.4, s1 + 0.9) * (1 - seg(t, s2 - 0.1, s2 + 0.4)); pl = Z.lerp_pose(P["stand"], Z.BEBE_POZO, k)
        if t > s3 - 0.2: pl = Z.mira(pl, 0.5)
    else: pl = Z.espejo(Z.walk_pose(t * 8, 0.9 * (1 - seg(t, s3 + 2.0, s3 + 2.3))))
    xl = lerp(XL, 95, ve)
    figure(d, xl, pl, col=tuple(int(lerp(a, b, 0.55 * ve)) for a, b in zip(CREAM, (110, 108, 118))), alpha=int(255 * (1 - 0.25 * ve)))
    # gotas de beber
    for xx, sg in ((XL + 35, 1), (XR - 35, -1)):
        if s1 + 0.7 < t < s2:
            ph = (t * 1.8) % 1; Z.gota(d, g, xx, GY - 262 + 170 * ph, r=5, alpha=220 * (1 - ph))
    # ---------- perro ----------
    bebe = seg(t, TG, TG + 0.5)
    sed = (1 - bebe)
    ck = sed * (0.5 + 0.5 * math.sin((t - s2) * 3.2 - 1.2)) * (1 if s2 < t < s4 else 0.35)
    alegre = seg(t, thad + 0.4, thad + 1)
    gd = tuple(int(lerp(a, b, 0.4 * sed)) for a, b in zip(CREAM, (120, 116, 126)))
    salto = 0
    Z.perro(d, XD, 0.95, t * (2.4 if alegre else 1), lado=-1, col=gd, cabeza=ck if t < TG else 0.06 * math.sin(t * 9) * (1 - seg(t, th2, th2 + 1)),
            lengua=sed if ck < 0.6 else 0.0)
    if sed > 0:                                           # barro
        for i, (mx, mr) in enumerate([(792, 15), (816, 20), (842, 14)]):
            d.ellipse([(mx - mr) * S, (GY - mr * 0.7) * S, (mx + mr) * S, (GY + mr * 0.5) * S], fill=(92, 70, 56, int(255 * sed)))
    # ---------- el que ayuda (fuera) ----------
    if not dentro:
        Z.mini_figure(d, x, p, k=1.0, col=colr, y0=y)
        if z: Z.zapato(d, g, z[0], z[1], 0.95, agua=1.0, rot=z[2], brillo=0.7 + 0.3 * luz)
    if TG < t < thad + 1.5:
        for i in range(3):
            ph = (t * 1.4 + i / 3) % 1; Z.gota(d, g, XG + 112 + 12 * math.sin(i * 2), GY - 80 + 70 * ph, r=4, alpha=200 * (1 - ph))
    if luz > 0: g.ellipse([x - 130, GY - 380, x + 130, GY + 20], fill=(80, 230, 225, int(70 * luz)))
    Z.pensamiento(d, 730, GY - 455, "LA MISMA SED QUE YO", alpha=255 * seg(t, s4 + 0.5, s4 + 0.8) * (1 - seg(t, s5 - 0.2, s5 + 0.1)), size=26, hacia=(XR, GY - 330))
    # ---------- todo ser vivo ----------
    an = seg(t, th2 + 4.6, th2 + 5.4)
    if an > 0:
        Z.gato(d, lerp(330, 300, an), 0.9, t, alpha=255 * an, lado=1)
        Z.pajaro(d, lerp(250, 330, an), GY - 250 + 12 * math.sin(t * 2), t, 1.3, alpha=255 * an)
        Z.hormiga(d, 190, GY - 2, 0.9, t, alpha=255 * an)
        for xx, yy in ((300, GY - 60), (330, GY - 250), (190, GY - 20), (XD, GY - 80)):
            g.ellipse([xx - 70, yy - 60, xx + 70, yy + 60], fill=(250, 220, 140, int(90 * an)))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "LO IGNORA", "LE DA AGUA", 99, 99, 46, lx=270, rx=770)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ ALLAH PERDONÓ", W / 2, 520, 42, al, track=0.28); spaced(d, "A UN HOMBRE… POR UN PERRO?", W / 2, 590, 38, al, track=0.24)
    Z.subs(d, t, [(s1, s2 - 0.1, "LOS DOS BEBEN"), (s2, s3 - 0.1, "UN PERRO COME BARRO DE LA SED"),
                  (s3, s4 - 0.1, "UNO SIGUE SU CAMINO"), (s5, TF, "BAJA OTRA VEZ"), (TF, TS, "LLENA SU ZAPATO"), (TS, tq - 0.1, "Y SUBE CON ÉL ENTRE LOS DIENTES")])
    Z.pregunta(d, t, tq + 0.7, thad - 0.05, "¿CUÁNTO VALE ESO?")
    Z.fuente(d, t, thad, th2, ["«ALLAH SE LO AGRADECIÓ…", "Y LE PERDONÓ»"], "SAHIH AL-BUJARI 2363", ref_t=0.7)
    if th2 <= t < th2 + 4.4:
        al = 255 * seg(t, th2, th2 + 0.4) * (1 - seg(t, th2 + 4.0, th2 + 4.4))
        spaced(d, "¿HAY RECOMPENSA", W / 2, 350, 46, al); spaced(d, "POR LOS ANIMALES?", W / 2, 420, 46, al)
    if th2 + 4.4 <= t < tfin:
        a0 = th2 + 4.4; al = 255 * seg(t, a0, a0 + 0.4) * (1 - seg(t, tfin - 0.35, tfin - 0.05))
        spaced(d, "«SÍ, POR TODO", W / 2, 350, 54, al); spaced(d, "SER VIVO»", W / 2, 425, 54, al)
        spaced(d, "SAHIH AL-BUJARI 2363", W / 2, 505, 32, al * 0.85, bold=False, col=(190, 225, 222))
    Z.final(d, t, tfin, "NADA BUENO", "ES PEQUEÑO PARA ALLAH.", task, "¿A QUÉ ANIMAL", "HAS AYUDADO TÚ?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
