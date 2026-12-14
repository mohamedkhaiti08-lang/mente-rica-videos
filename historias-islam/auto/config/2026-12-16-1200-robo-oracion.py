# Estilo Noche · DISTRAÍDO vs PRESENTE · "¿Sabes qué te roban… mientras rezas?" (Sahih al-Bujari 751)
# Apuesta segura: lo invisible + un gesto concreto (girar la cabeza al rezar) + gancho «¿Sabes qué…?».
# Dos personas rezan en su alfombra; sobre cada una, su oración es una esfera de luz con una estrella de 8 puntas.
# Izquierda: el móvil vibra en el suelo y gira la cabeza; cada vez, una mano de humo sale de la tierra y le arranca
# un trozo de luz, que cae a un hueco bajo el suelo (botín). Su luz se hace pequeña y mellada.
# Derecha: mira al sitio de su sujud; su luz crece y suben estrellas; raíces de luz bajo el suelo.
# «¿QUIÉN SE LA LLEVA?» → hadiz. Día 30 con esperanza: el primero aleja el móvil, mira al suelo y su luz vuelve a crecer.
# Lema «TU ORACIÓN ES TUYA. NO LA REGALES.».
# Objetos nuevos (en piezas.py): luz_oracion (esfera con mordiscos), botin (hueco con trozos robados), zumbido (móvil que vibra),
# poses REZA, mira() y mira_suelo().
# Uso: python3 2026-12-16-1200-robo-oracion.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué te roban… mientras rezas?",
         "Los dos rezan. Uno gira la cabeza: el móvil, un ruido…",
         "Y cada vez que mira, algo le quita un trozo.",
         "El otro mira al sitio de su sujud. Su luz sube entera.",
         "Día diez. Uno sigue rezando… pero su luz, cada vez más pequeña.",
         "¿Quién se la lleva?",
         "Le preguntaron al Profeta, la paz sea con él, por girarse al rezar. Y dijo: es un robo, con el que el shaitán se lleva parte de la oración.",
         "Día treinta. Aleja el móvil… y mira al suelo. Ya no le roban.",
         "Tu oración es tuya. No la regales.",
         "¿Qué te distrae a ti al rezar? Escríbelo."]
PAUSAS = [0.3, 0.25, 0.3, 0.3, 0.3, 1.7, 0.35, 0.3, 0.3, 1.0]
def SFX(s): return ([dict(t=s[3] + 0.6, f=1320, dur=0.8, v=0.05),
                     dict(t=s[6] + 0.2, f=660, dur=2.0, v=0.07), dict(t=s[6] + 0.35, f=990, dur=2.0, v=0.05),
                     dict(t=s[7] + 2.2, f=990, dur=1.4, v=0.05)])
GUION = os.path.join(HERE, "2026-12-16-1200-robo-oracion.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.15)
s0, s1, s2, s3, t10, tq, thad, t30, tfin, task = starts
print("DUR", DUR, starts)

XL, XR = 270, 740
OY = GY - 430                 # altura de las esferas de luz
BOT = (XL - 30, GY + 250)     # hueco bajo el suelo
# giros de cabeza del de la izquierda: (inicio, dirección)
GIROS = [(s1 + 0.9, -1), (s1 + 2.2, 1), (s2 + 0.5, -1), (t10 + 0.9, -1), (t10 + 2.2, 1), (t10 + 3.4, -1)]
GIROS = [(e, dr) for e, dr in GIROS if e + 1.0 < (tq if e > t10 else (s3 if e < s3 else t10))]

def frame(t):
    bright = 0.05 + 0.4 * seg(t, thad, thad + 2.5) + 0.42 * seg(t, t30 + 1.5, t30 + 3.5)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    lay, ld = Z.new_layer()
    # ---------- IZQUIERDA: distraído ----------
    Z.alfombra(d, g, XL - 110, XL + 130)
    giro = 0.0; robados = 0
    for e, dr in GIROS:
        giro += dr * math.sin(math.pi * seg(t, e, e + 1.0))
        if t > e + 0.55: robados += 1
        mk = math.sin(math.pi * seg(t, e - 0.1, e + 1.0))
        Z.brazo_sombra(ld, XL - 150, XL - 62, OY + 26, mk, t, agarra=seg(t, e + 0.3, e + 0.55), curva=-90)
        Z.trozo_luz(d, g, t, e + 0.55, XL - 40, OY + 20, BOT[0] + 40 * ((robados % 3) - 1), BOT[1], dur=1.0, r=26, seed=int(e * 10),
                    alpha=255 * (1 - seg(t, e + 1.5, e + 1.7)))
    # «¿quién se la lleva?»: la mano asoma y se queda con un trozo
    mq = seg(t, tq + 0.1, tq + 0.6) * (1 - seg(t, thad + 0.5, thad + 1.2))
    Z.brazo_sombra(ld, XL - 150, XL - 62, OY + 26, mq, t, agarra=1.0, curva=-90)
    recupera = seg(t, t30 + 1.4, t30 + 3.4)
    nivel_l = lerp(1.0 - 0.075 * robados, 1.05, recupera)
    mell = 0 if t > t30 + 1.6 else robados
    gris = 0.3 * seg(t, t10, t10 + 1.5) * (1 - recupera)
    col_l = tuple(int(lerp(a, b, gris)) for a, b in zip(CREAM, (120, 118, 128)))
    pl = Z.mira(Z.REZA, max(-1, min(1, giro)))
    if t > t30 + 1.2: pl = Z.mira_suelo(Z.REZA, seg(t, t30 + 1.2, t30 + 1.8))
    figure(d, XL, pl, col=col_l)
    Z.luz_oracion(d, g, XL, OY, nivel_l, t, mellas=mell, seed=5)
    Z.botin(d, g, BOT[0], BOT[1], robados, t, alpha=255 * seg(t, s2 - 0.6, s2))
    # móvil en el suelo que vibra; en el día 30 lo aleja
    mx = lerp(XL - 175, -80, seg(t, t30 + 0.3, t30 + 1.3))
    vib = 0.0
    for e, dr in GIROS:
        if dr < 0: vib = max(vib, 1 - abs(t - (e - 0.1)) / 0.5)
    Z.movil(d, g, mx + (3 * math.sin(t * 60) if vib > 0 else 0), GY - 24)
    Z.zumbido(d, mx, GY - 24, t, max(0, vib))
    if s1 + 2.0 < t < s1 + 3.0 or t10 + 2.0 < t < t10 + 3.0:              # un ruido a la derecha (el otro giro)
        Z.ondas_sonido(d, XL + 210, GY - 300, t, 0.8, lado=-1, alpha=160)
    # ---------- DERECHA: presente ----------
    Z.alfombra(d, g, XR - 110, XR + 130, luz=0.6 * seg(t, s3, s3 + 1) + 0.4 * seg(t, t30, t30 + 1))
    k_suj = math.sin(math.pi * seg(t, t10 + 0.4, t10 + 3.0)) if t10 + 0.4 < t < t10 + 3.0 else 0
    pr = Z.mira_suelo(Z.REZA, 1.0) if k_suj <= 0 else Z.a_sujud(min(1, k_suj * 1.6), izquierda=False)
    figure(d, XR, pr)
    nivel_r = 1.0 + 0.12 * seg(t, s3, s3 + 1.2) + 0.12 * seg(t, t10, t10 + 1.5) + 0.1 * seg(t, t30, t30 + 1.5)
    Z.luz_oracion(d, g, XR, OY, nivel_r, t)
    for i, (sx, sy) in enumerate([(820, 250), (690, 290), (900, 170), (760, 150)]):
        t0 = (s3 + 0.5, t10 + 1.2, t10 + 2.6, t30 + 0.8)[i]
        Z.estrella_sube(d, g, t, t0, XR, OY - 60, sx, sy, dur=1.6, r=10)
    rg = 0.3 * seg(t, s3 + 0.3, s3 + 2.0) + 0.35 * seg(t, t10 + 0.5, t10 + 2.5) + 0.35 * seg(t, t30, t30 + 2.0)
    Z.roots(d, rg, x0=XR + 10)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad)) + 255 * seg(t, t30, t30 + 0.4) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, la, "DISTRAÍDO", "PRESENTE", t10, t30, 46, lx=XL, rx=XR)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ TE ROBAN…", W / 2, 520, 46, al); spaced(d, "MIENTRAS REZAS?", W / 2, 592, 46, al)
    Z.subs(d, t, [(s1, s2 - 0.1, "UNO GIRA LA CABEZA…"), (s2, s3 - 0.1, "…Y ALGO LE QUITA UN TROZO"),
                  (s3, t10 - 0.1, "EL OTRO MIRA AL SITIO DE SU SUJUD"),
                  (t10, tq - 0.1, "SU LUZ, CADA VEZ MÁS PEQUEÑA"),
                  (t30, tfin - 0.1, "ALEJA EL MÓVIL. YA NO LE ROBAN.")])
    Z.pregunta(d, t, tq, thad - 0.1, "¿QUIÉN SE LA LLEVA?")
    Z.fuente(d, t, thad, t30, ["«ES UN ROBO", "CON EL QUE EL SHAITÁN", "SE LLEVA PARTE", "DE LA ORACIÓN»"], "SAHIH AL-BUJARI 751")
    Z.final(d, t, tfin, "TU ORACIÓN ES TUYA.", "NO LA REGALES.", task, "¿QUÉ TE DISTRAE AL REZAR?", "ESCRÍBELO ABAJO")
    return Z.finish(base, fg, glow, bright, over=lay)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
