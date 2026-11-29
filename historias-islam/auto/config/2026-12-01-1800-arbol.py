# Estilo Noche · NO PLANTA vs PLANTA · "¿Sabes por qué un musulmán planta un árbol… aunque no vaya a comer de él?" (Sahih Muslim 1552)
# Explorar: «lo que ves vs lo que Allah ve» con un acto concreto + historia de asombro (giro: «¿y lo que le roban? también cuenta»).
# Línea de tiempo en años (HOY → AÑO 1 → AÑO 20) en vez de días: variante nueva.
# Uno se sienta con el móvil: «¿para qué? nunca lo veré crecer» (su tierra sigue seca y se agrieta). El otro cava un hoyo y planta
# una semilla. Año 1: un brote. Año 20: un árbol con frutas; él ya mayor. Un PÁJARO come una fruta → una ESTRELLA DE LUZ sube y se
# queda junto a la estrella de 8 puntas. Un NIÑO coge una → otra estrella. Un LADRÓN se la roba y huye… «¿ESO TAMBIÉN CUENTA?» →
# giro: «También»: sube otra estrella, se encienden muchas más y el cielo se ilumina.
# Objetos nuevos: árbol que crece con frutas, pájaro que aletea, estrella de luz que sube y se queda, hoyo; pose PLANTA; ladrón.
# Uso: python3 2026-12-01-1800-arbol.py salida.mp4 [t1 t2 ... para fotogramas]   (NOVOZ=1 reutiliza el guion)
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán planta un árbol… aunque no vaya a comer de él?",
         "Uno dice: ¿para qué? Nunca lo veré crecer.",
         "El otro planta una semilla.",
         "Un año.",
         "Veinte años. Un pájaro come de su árbol.",
         "Un niño coge una fruta.",
         "Y alguien se la roba.",
         "¿Eso también cuenta?",
         "También.",
         "El Profeta, la paz sea con él, dijo: lo que se coma de lo que planta un musulmán es una caridad para él… y lo que le roben, también.",
         "Planta hoy. Cuenta para siempre.",
         "¿Qué vas a plantar tú? Escríbelo abajo."]
PAUSAS = [0.4, 0.4, 0.8, 0.6, 0.5, 0.5, 0.5, 1.6, 0.9, 0.4, 0.4, 0.9]
def SFX(s): return [dict(t=s[4] + 2.0, f=1320, dur=0.8, v=0.05), dict(t=s[5] + 1.0, f=1320, dur=0.8, v=0.05),
                    dict(t=s[8] + 0.1, f=660, dur=2.0, v=0.08), dict(t=s[8] + 0.25, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-01-1800-arbol.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.1)
s0, s1, s2, t1, t20, tnino, trobo, tq, tgiro, thad, tfin, task = starts
tluz = tgiro + 0.3
print("DUR", DUR, starts)

FL, FR, TX = 210, 600, 790            # el que no planta, el que planta, el árbol
TEAL = (130, 240, 232)
# frutas (dx, dy) respecto al centro de la copa
FRUTAS = [(-80, 20), (50, -40), (95, 40), (-30, -75), (10, 62), (-105, -30), (70, 85)]
I_PAJARO, I_NINO, I_ROBO = 1, 2, 6
# estrellas que quedan alrededor de la estrella de 8 puntas (540, 190)
def anillo(i, n=12, r=118):
    a = -math.pi / 2 + i * 2 * math.pi / n + 0.26
    return 540 + r * math.cos(a), 190 + r * 0.62 * math.sin(a)

def frame(t):
    t_pa, t_ni, t_ro = t20 + 1.6, tnino + 0.5, trobo + 0.3          # momentos en que se come / coge / roba
    bright = 0.1 + 0.03 * seg(t, t_pa + 0.4, t_pa + 1.4) + 0.03 * seg(t, t_ni + 0.8, t_ni + 1.8) + 0.84 * seg(t, tluz, tluz + 2.6)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    # ---------- crecimiento ----------
    h = 0 if t < t1 else 110 * seg(t, t1, t1 + 1.2) + 215 * seg(t, t20, t20 + 1.4)
    copa = seg(t, t20 + 0.3, t20 + 1.4)
    Z.roots(d, 0.35 * seg(t, s2 + 1.6, s2 + 2.6) + 0.25 * seg(t, t1, t1 + 1.5) + 0.4 * seg(t, t20, t20 + 1.8), x0=TX)
    Z.grietas(d, FL + 40, 0.4 * seg(t, t1, t1 + 1.5) + 0.6 * seg(t, t20, t20 + 2.0), seed=8)
    # hoyo y semilla
    if t < t1 + 0.5:
        Z.hoyo(d, TX, seg(t, s2 + 0.1, s2 + 0.6) * (1 - seg(t, s2 + 1.4, s2 + 1.9)))
        sm = seg(t, s2 + 0.5, s2 + 1.0)
        if sm > 0: Z.semilla(d, g, TX, lerp(GY - 40, GY + 6, seg(t, s2 + 0.7, s2 + 1.3)), alpha=255 * (1 - seg(t, s2 + 1.6, s2 + 2.0)))
        if t > s2 + 1.3 and t < t1: Z.semilla(d, g, TX, GY + 22, alpha=200, brillo=0.6)
    # frutas
    fr = []
    for i, (fx, fy) in enumerate(FRUTAS):
        fa = 255 * seg(t, t20 + 1.0 + 0.1 * i, t20 + 1.4 + 0.1 * i)
        if i == I_PAJARO and t > t_pa + 0.2: fa = 0
        if i in (I_NINO, I_ROBO) and t > (t_ni if i == I_NINO else t_ro): fa = 0
        fr.append((fx, fy, fa))
    cx, cy, cr = Z.arbol(d, g, TX, h, copa, t, frutas=fr, luz=seg(t, tluz, tluz + 2))
    # ---------- el pájaro ----------
    if t20 + 0.8 < t < t_pa + 2.2:
        fx, fy = cx + FRUTAS[I_PAJARO][0], cy + FRUTAS[I_PAJARO][1]
        u = seg(t, t20 + 0.8, t_pa); v = seg(t, t_pa + 0.6, t_pa + 2.2)
        bx = lerp(-40, fx - 26, u) if v == 0 else lerp(fx - 26, 1150, v)
        by = lerp(650, fy - 12, u) if v == 0 else lerp(fy - 12, 640, v)
        Z.pajaro(d, bx, by, t, k=1.5, col=(140, 245, 236), aleteo=1.0 if (u < 1 or v > 0) else 0.15, lado=1)
        if t_pa - 0.1 < t < t_pa + 0.4: Z.fruta_arbol(d, g, fx, fy, alpha=255 * (1 - seg(t, t_pa, t_pa + 0.3)))
    # ---------- el niño ----------
    if t > tnino - 0.4:
        nx = lerp(1130, 925, seg(t, tnino - 0.4, t_ni - 0.1))
        if t > t_ni + 0.8: nx = lerp(925, 980, seg(t, t_ni + 0.8, t_ni + 1.8))
        pose = Z.walk_pose((t - tnino) * 9, 0.8) if t < t_ni - 0.1 else Z.lerp_pose(P["stand"], Z.espejo(Z.AGARRA), seg(t, t_ni - 0.1, t_ni + 0.2) * (1 - seg(t, t_ni + 0.6, t_ni + 1.0)))
        if t > t_ni + 0.9: pose = Z.lerp_pose(P["stand"], P["joy"], seg(t, t_ni + 0.9, t_ni + 1.3))
        Z.mini_figure(d, nx, Z.espejo(pose) if t < t_ni - 0.1 else pose, k=0.62, alpha=255 * (1 - seg(t, tq - 0.3, tq + 0.3)))
        if t > t_ni: Z.fruta_arbol(d, g, nx + (6 if t > t_ni + 0.9 else -30), GY - (215 if t > t_ni + 0.9 else 200), r=11, alpha=255 * (1 - seg(t, tq - 0.3, tq + 0.3)))
    # ---------- el ladrón ----------
    if t > trobo - 0.6:
        rx_ = lerp(1160, 905, seg(t, trobo - 0.6, t_ro - 0.05))
        huye = seg(t, t_ro + 0.4, t_ro + 2.2); rx_ = lerp(rx_, 1180, huye)
        if t < t_ro - 0.05: pose = Z.espejo(Z.walk_pose((t - trobo) * 10, 1.0))
        elif t < t_ro + 0.4: pose = Z.espejo(Z.AGARRA)
        else: pose = Z.walk_pose((t - t_ro) * 13, 1.2)
        Z.mini_figure(du, rx_, pose, k=0.86, col=(120, 112, 136), alpha=240)
        if t > t_ro: Z.fruta_arbol(d, g, rx_ + (-30 if t < t_ro + 0.4 else 34), GY - (290 if t < t_ro + 0.4 else 150), r=12)
    # ---------- estrellas de luz (cada fruta comida es una sadaqa) ----------
    fpos = lambda i: (cx + FRUTAS[i][0], cy + FRUTAS[i][1])
    Z.estrella_sube(d, g, t, t_pa + 0.3, *fpos(I_PAJARO), *anillo(0))
    Z.estrella_sube(d, g, t, t_ni + 0.4, *fpos(I_NINO), *anillo(4))
    Z.estrella_sube(d, g, t, tgiro + 0.05, *fpos(I_ROBO), *anillo(8), dur=1.2)
    for j, i in enumerate((2, 6, 10, 1, 5, 9, 3, 7, 11)):          # «para siempre»: se encienden muchas más
        ax, ay = anillo(i)
        Z.estrella_sube(d, g, t, tluz + 0.3 + 0.12 * j, lerp(540, ax, 0.3), lerp(190, ay, 0.3), ax, ay, dur=0.8, r=10)   # brotan de la estrella de 8 puntas
    # ---------- figuras ----------
    lp = Z.SENTADO_MOVIL
    if s1 - 0.2 < t < s2 - 0.2: lp = Z.lerp_pose(Z.SENTADO_MOVIL, Z.SENTADO_CANSADO, 0)
    lp = Z.lerp_pose(lp, Z.SENTADO_CANSADO, seg(t, t20, t20 + 1.2))
    figure(d, FL, lp, alpha=int(255 - 70 * seg(t, tluz, tluz + 1.5)))
    Z.movil(d, g, FL + 60, GY - 128, alpha=255 * (1 - seg(t, t20, t20 + 1.0)))
    if s1 + 0.1 < t < s2:
        Z.bocadillo(d, FL + 150, GY - 330, "¿PARA QUÉ?", alpha=255 * seg(t, s1 + 0.1, s1 + 0.4) * (1 - seg(t, s2 - 0.4, s2)), size=26, cola=-1)
    planta = seg(t, s2, s2 + 0.4) * (1 - seg(t, s2 + 1.8, s2 + 2.3))
    rp = Z.lerp_pose(P["stand"], Z.PLANTA, planta)
    rp = Z.lerp_pose(rp, Z.MAYOR, seg(t, t20, t20 + 1.2) * (1 - seg(t, tluz, tluz + 1.0)))
    rp = Z.lerp_pose(rp, P["joy"], seg(t, tluz + 0.2, tluz + 1.0) * (1 - seg(t, tfin - 0.2, tfin + 0.4)))
    if t < s2 - 0.9: xr = FR
    elif t < s2 + 2.0: xr = lerp(FR, TX - 80, seg(t, s2 - 0.9, s2 - 0.1))
    else: xr = lerp(TX - 80, FR, seg(t, s2 + 2.0, s2 + 2.9))
    if s2 - 0.9 < t < s2 - 0.15: rp = Z.walk_pose(t * 9, 0.8)
    if s2 + 2.0 < t < s2 + 2.9: rp = Z.espejo(Z.walk_pose(t * 9, 0.8))
    figure(d, xr, rp)
    if t > tluz: g.ellipse([FR - 160, GY - 420, TX + 220, GY + 40], fill=(80, 230, 225, int(60 * seg(t, tluz, tluz + 2.0))))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "NO PLANTA", "PLANTA", t1, t20, 46, lx=255, rx=760, days=("HOY", "AÑO 1", "AÑO 20"))
    Z.subs(d, t, [(-0.4, s1 - 0.15, "¿POR QUÉ PLANTA UN ÁRBOL?"), (s1, s2 - 0.1, "«NUNCA LO VERÉ CRECER»"),
                  (s2, t1 - 0.1, "EL OTRO PLANTA UNA SEMILLA"), (t20 + 0.6, tnino - 0.1, "UN PÁJARO COME DE SU ÁRBOL"),
                  (tnino, trobo - 0.1, "UN NIÑO COGE UNA FRUTA"), (trobo, tq - 0.1, "Y ALGUIEN SE LA ROBA"),
                  (tgiro, thad - 0.1, "TAMBIÉN.")])
    Z.pregunta(d, t, tq, tgiro, "¿ESO TAMBIÉN CUENTA?")
    Z.fuente(d, t, thad, tfin, ["«LO QUE SE COMA DE LO QUE", "PLANTA UN MUSULMÁN ES UNA", "CARIDAD PARA ÉL… Y LO QUE", "LE ROBEN, TAMBIÉN»"], "SAHIH MUSLIM 1552")
    Z.final(d, t, tfin, "PLANTA HOY.", "CUENTA PARA SIEMPRE.", task, "¿QUÉ VAS A PLANTAR TÚ?", "ESCRÍBELO ABAJO")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
