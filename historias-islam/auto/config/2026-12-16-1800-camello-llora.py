# Estilo Noche · LO CARGA vs LO CUIDA · "¿Sabes qué le dijo un camello al Profeta… llorando?" (Sunan Abi Dawud 2549, sahih según al-Albani)
# Explorar: ANIMALES con una lección de la sunnah (como la hormiga, la yegua y el pájaro) + gancho «¿Sabes…?» para IG.
# Dos dueños, dos camellos. Izquierda: lo carga de sacos y el cuenco está vacío; día 10 el camello tiembla, baja el cuello
# y llora; bajo el suelo, grietas. Derecha: carga justa, agua y comida; el camello come tranquilo; raíces de luz.
# «¿QUIÉN LE ESCUCHA?» → la historia: el camello lloró al ver al Profeta (no se le dibuja: solo una caricia de luz en la cabeza)
# y se calmó; hadiz en pantalla. Día 30 con esperanza: el primero le quita los sacos y le llena el cuenco; el camello come.
# Lema «ELLOS TAMBIÉN SE QUEJAN. Y ALLAH LOS OYE.».
# Objetos nuevos (en piezas.py): camello (carga de sacos, cuello triste, lágrimas, temblor, come), caricia (luz), saco_suelo.
# Uso: python3 2026-12-16-1800-camello-llora.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué le dijo un camello al Profeta… llorando?",
         "Dos dueños. Uno lo carga hasta arriba… y no le da de comer.",
         "El otro le pone lo justo. Agua, comida y descanso.",
         "Día diez. Un camello tiembla. Y llora.",
         "¿Quién le escucha?",
         "Un día, un camello lloró al ver al Profeta, la paz sea con él. Le acarició la cabeza… y se calmó.",
         "Y dijo a su dueño: ¿no temes a Allah con este animal? Se me ha quejado de que le haces pasar hambre y lo agotas.",
         "Día treinta. El primero le quita la carga… y le da de comer.",
         "Ellos también se quejan. Y Allah los oye.",
         "¿Tienes un animal en casa? Escribe su nombre."]
PAUSAS = [0.3, 0.25, 0.3, 0.3, 1.35, 0.3, 0.35, 0.3, 0.3, 0.9]
def SFX(s): return ([dict(t=s[5] + 2.6, f=1320, dur=1.0, v=0.05),
                     dict(t=s[6] + 0.2, f=660, dur=2.0, v=0.07), dict(t=s[6] + 0.35, f=990, dur=2.0, v=0.05),
                     dict(t=s[7] + 2.2, f=990, dur=1.4, v=0.05)])
GUION = os.path.join(HERE, "2026-12-16-1800-camello-llora.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.15)
s0, s1, s2, t10, tq, tcar, thad, t30, tfin, task = starts
print("DUR", DUR, starts)

K = 1.05
CL, CR = 225, 700             # camellos (miran a la derecha)
OL, OR = 70, 505              # dueños
BL, BR = 412, 895             # cuencos

def frame(t):
    bright = 0.05 + 0.25 * seg(t, tcar + 1.5, tcar + 3.0) + 0.2 * seg(t, thad, thad + 2) + 0.4 * seg(t, t30 + 1.5, t30 + 3.5)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    calma = seg(t, tcar + 1.8, tcar + 3.2)                        # la caricia le calma
    quita = seg(t, t30 + 0.3, t30 + 2.0)                          # el dueño le quita los sacos (día 30)
    da = seg(t, t30 + 2.0, t30 + 2.8)                             # y le llena el cuenco
    # ---------- bajo el suelo ----------
    cr = (0.35 * seg(t, s1 + 0.8, s1 + 2.5) + 0.55 * seg(t, t10, t10 + 2)) * (1 - 0.9 * seg(t, t30 + 1.0, t30 + 3.5))
    Z.grietas(d, CL, cr, seed=7)
    rg = 0.3 * seg(t, s2 + 0.5, s2 + 2.0) + 0.3 * seg(t, t10 + 0.3, t10 + 2.0) + 0.4 * seg(t, t30, t30 + 2.0)
    Z.roots(d, rg, x0=CR + 20)
    if t > t30 + 2.4: Z.roots(d, 0.5 * seg(t, t30 + 2.4, t30 + 4.0), x0=CL + 20)
    # ---------- IZQUIERDA: lo carga ----------
    carga = (0.55 * seg(t, s1 + 0.3, s1 + 1.8) + 0.45 * seg(t, t10, t10 + 1.0)) * (1 - quita)
    triste = (0.35 * seg(t, s1 + 1.5, s1 + 2.5) + 0.65 * seg(t, t10, t10 + 1.2)) * (1 - 0.6 * calma) * (1 - quita)
    lag = seg(t, t10 + 0.6, t10 + 1.2) * (1 - calma)
    tem = seg(t, t10, t10 + 0.8) * (1 - calma)
    come_l = seg(t, t30 + 2.6, t30 + 3.4)
    Z.camello(d, g, CL, K, t, carga=carga, triste=triste, lagrima=lag, temblor=tem, come=come_l,
              gris=0.3 * seg(t, t10, t10 + 1.5) * (1 - quita), brillo=0.6 * come_l)
    # la caricia de luz sobre la cabeza (sin dibujar a nadie)
    hx = CL + K * (lerp(lerp(150, 178, triste), 166, come_l) + 14); hy = GY - K * lerp(lerp(296, 166, triste), 36, come_l)
    Z.caricia(d, g, hx, hy - 8, seg(t, tcar + 1.2, tcar + 1.8) * (1 - seg(t, thad + 0.5, thad + 1.5)), t)
    Z.cuenco(d, g, BL, t, lleno=da, col=GOLD)
    Z.saco_suelo(d, 40, alpha=255 * quita)                       # los sacos quitados, en el suelo
    if t30 + 2.0 < t < t30 + 3.2: Z.chispas(d, BL, GY - 40, t, t30 + 2.0, dur=1.2, n=12, col=(250, 225, 150))
    # dueño izquierdo
    if t < s1: po = P["stand"]
    elif t < t30: po = Z.HABLA if (s1 < t < s2) else (Z.NIEGA if t > t10 + 1.0 else P["stand"])
    elif t < t30 + 2.0: po = Z.lerp_pose(Z.AGARRA, Z.CARGA, 0.5 + 0.5 * math.sin(t * 5))
    elif t < t30 + 3.0: po = Z.CAMARERO
    else: po = Z.CALMA
    if True:
        figure(d, OL, po, col=tuple(int(lerp(a, b, 0.25 * seg(t, t10, t10 + 1.5) * (1 - quita))) for a, b in zip(CREAM, (120, 118, 128))))
    # ---------- DERECHA: lo cuida ----------
    Z.camello(d, g, CR, K, t, carga=0.2 * seg(t, s2 + 0.2, s2 + 1.2), come=0.9 * seg(t, s2 + 1.4, s2 + 2.4) * (1 - seg(t, t10 + 2.2, t10 + 3.0)) + 0.9 * seg(t, t30, t30 + 1.0),
              brillo=0.4 * seg(t, s2 + 1.4, s2 + 2.4) + 0.4 * seg(t, t30, t30 + 1))
    Z.cuenco(d, g, BR, t, lleno=seg(t, s2 + 0.5, s2 + 1.2), col=GOLD)
    pr = Z.CALMA if t > s2 + 1.5 else (Z.LLEVA if t > s2 else P["stand"])
    figure(d, OR, pr)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, tcar - 0.4, tcar)) + 255 * seg(t, t30, t30 + 0.4) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, la, "LO CARGA", "LO CUIDA", t10, t30, 46, lx=250, rx=740)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ LE DIJO UN CAMELLO", W / 2, 520, 40, al); spaced(d, "AL PROFETA… LLORANDO?", W / 2, 590, 40, al)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO LO CARGA… Y NO LE DA DE COMER"), (s2, t10 - 0.1, "EL OTRO: AGUA, COMIDA, DESCANSO"),
                  (t10, tq - 0.1, "UN CAMELLO TIEMBLA. Y LLORA."),
                  (tcar, tcar + 2.4, "UN CAMELLO LLORÓ AL VER AL PROFETA"), (tcar + 2.4, thad - 0.1, "LE ACARICIÓ LA CABEZA… Y SE CALMÓ"),
                  (t30, tfin - 0.1, "LE QUITA LA CARGA. LE DA DE COMER.")])
    if tcar < t < thad:
        spaced(d, "(LA PAZ SEA CON ÉL)", W / 2, 600, 28, 255 * seg(t, tcar + 0.6, tcar + 1.0) * (1 - seg(t, tcar + 2.1, tcar + 2.4)), bold=False, col=(190, 225, 222))
    Z.pregunta(d, t, tq, tcar - 0.1, "¿QUIÉN LE ESCUCHA?")
    Z.fuente(d, t, thad, t30, ["«¿NO TEMES A ALLAH", "CON ESTE ANIMAL?", "SE ME HA QUEJADO DE QUE", "LE HACES PASAR HAMBRE", "Y LO AGOTAS»"], "SUNAN ABI DAWUD 2549")
    Z.final(d, t, tfin, "ELLOS TAMBIÉN SE QUEJAN.", "Y ALLAH LOS OYE.", task, "¿TIENES UN ANIMAL EN CASA?", "ESCRIBE SU NOMBRE")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
