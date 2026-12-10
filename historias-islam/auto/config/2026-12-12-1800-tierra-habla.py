# Estilo Noche · LO ECHA vs LE DA AGUA · "¿Sabes que el suelo que pisas… va a hablar de ti?" (Corán 99:4-5, sura Az-Zalzala)
# Explorar (18:00): DÍA DEL JUICIO con escena dramática y giro de esperanza (tarjeta 1.383 TikTok; camarero 1.544) + un ANIMAL (burro 820/1.244).
# Metáfora nueva: la tierra GUARDA lo que pasa encima (recuerdos redondos bajo el suelo) y el Día del Juicio los saca y habla.
# De noche, una calle vacía y dos gatos con sed. Uno le tira una piedra («¡FUERA!»); el otro se agacha y le pone un cuenco de agua.
# Nadie lo ve… pero cada cosa baja y se queda guardada. Contador «DE NOCHE → DÍA 30 → DÍA DEL JUICIO». «¿SEGURO QUE NADIE LO VIO?» →
# la tierra tiembla, se abre en luz y habla: «AQUÍ TIRÓ UNA PIEDRA», «AQUÍ DIO DE BEBER». Esperanza: aún es hoy; el primero vuelve con un
# cuenco, sus recuerdos rojos se vuelven luz y los dos gatos beben. Lema «AÚN ESTÁS A TIEMPO. / QUE HABLE BIEN DE TI.».
# Objetos nuevos (piezas.py): gato, cuenco, recuerdo (bajo tierra), temblor, suelo_abierto, poses LANZA/LANZADO/AGACHADO.
# Uso: python3 2026-12-12-1800-tierra-habla.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes que el suelo que pisas… va a hablar de ti?",
         "Es de noche. No hay nadie. Solo un gato con sed.",
         "Uno le tira una piedra.",
         "El otro le pone agua.",
         "Día treinta. Ya nadie se acuerda.",
         "¿Seguro que nadie lo vio?",
         "El Día del Juicio, la tierra tiembla… y habla.",
         "Aquí tiró una piedra.", "Aquí dio de beber.",
         "Dice el Corán: ese día, la tierra contará sus noticias, porque tu Señor se lo habrá ordenado.",
         "Aún estás a tiempo. Que hable bien de ti.",
         "¿Qué quieres que cuente de hoy? Escríbelo."]
PAUSAS = [0.35, 0.35, 0.8, 1.2, 0.45, 1.4, 0.35, 0.45, 0.6, 0.5, 0.6, 0.7]
def SFX(s): return [dict(t=s[3] + 1.5, f=1320, dur=0.8, v=0.05), dict(t=s[6] + 0.2, f=70, dur=2.6, v=0.20), dict(t=s[6] + 0.9, f=55, dur=2.6, v=0.20),
                    dict(t=s[8] + 0.1, f=1320, dur=0.9, v=0.05), dict(t=s[9] - 0.3, f=660, dur=2.0, v=0.08), dict(t=s[9] - 0.15, f=990, dur=2.0, v=0.06),
                    dict(t=s[10] + 1.2, f=1760, dur=1.0, v=0.05)]
GUION = os.path.join(HERE, "2026-12-12-1800-tierra-habla.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.15)
s0, s1, s2, s3, t10, tq, tj, h1, h2, thad, tfin, task = starts
print("DUR", DUR, starts)
XL, XR, GL, GR = 190, 660, 400, 860            # personas y gatos
BR = 800                                       # cuenco de la derecha
REC_L = [(200, 1330, "piedra"), (350, 1440, "grito"), (190, 1530, "basura")]
REC_R = [(700, 1330, "cuenco"), (860, 1440, "pan"), (700, 1530, "flor")]
T_L = [s2 + 1.5, t10 + 0.3, t10 + 0.9]; T_R = [s3 + 1.9, t10 + 0.5, t10 + 1.1]
tarr = tfin + 0.1                              # el primero se arrepiente y vuelve con agua

def frame(t):
    quake = seg(t, tj, tj + 0.5) * (1 - seg(t, h1 - 0.5, h1 + 0.2))
    fin = seg(t, tfin - 0.3, tfin + 0.2)       # vuelta a «hoy»
    bright = 0.08 + 0.16 * seg(t, tj + 0.6, tj + 2.0) + 0.45 * seg(t, h2, h2 + 2.0) + 0.17 * seg(t, tarr + 1, tarr + 3)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    juicio = seg(t, tj, tj + 1.0) * (1 - fin)
    Z.luna(d, g, 540, 720, alpha=255 * (1 - seg(t, tj, tj + 0.8)))
    # ---------- farola de la calle vacía: se apaga con el temblor ----------
    luz = (1 - seg(t, tj, tj + 0.6)) if t < tj + 0.6 else 0.0
    if 0 < quake < 1 and t < h1: luz *= 0.5 + 0.5 * math.sin(t * 40)
    for ld in (-1, 1): Z.farola(d, g, 520, luz=max(luz, fin), alto=380, alpha=255 * max(1 - juicio, 0.0), lado=ld)
    gan = seg(t, -0.5, 0.1) * (1 - seg(t, s1 - 0.2, s1 + 0.6))     # gancho: el suelo late, como si fuera a decir algo
    if gan > 0:
        for cx_, dy in ((270, 0), (750, 1.1)):
            Z.ondas(d, g, cx_, GY + 150, t + dy, gan, rmax=230, arco=(20, 160)); Z.ondas(d, g, cx_, GY + 150, t + dy, gan, rmax=120, arco=(200, 340))
        g.rectangle([0, GY - 6, W, GY + 14], fill=(110, 235, 228, int(120 * gan * (0.6 + 0.4 * math.sin(t * 5)))))
    Z.suelo_abierto(d, g, seg(t, tj + 0.2, tj + 1.6) * (1 - 0.75 * fin), t)
    # ---------- lo que guarda la tierra ----------
    perd = seg(t, tarr + 0.9, tarr + 2.2)
    hab1 = seg(t, h1 - 0.1, h1 + 0.3); hab2 = seg(t, h2 - 0.1, h2 + 0.3)
    for i, ((x, y, ic), a) in enumerate(zip(REC_L, T_L)):
        k = seg(t, a, a + 0.7); yy = lerp(GY + 10, y, k)
        br = max(0.25 * seg(t, tj + 0.5, tj + 1.5) + (0.75 * hab1 if i == 0 else 0.25 * hab1), perd)
        if perd < 1: Z.recuerdo(d, g, x, yy, ic, k, t + i, bueno=False, brillo=br, alpha=255 * (1 - perd))
        if perd > 0: Z.recuerdo(d, g, x, yy, ("cuenco", "flor", "pan")[i], perd, t + i, bueno=True, brillo=1)
    for i, ((x, y, ic), a) in enumerate(zip(REC_R, T_R)):
        k = seg(t, a, a + 0.7)
        br = 0.3 * k + 0.2 * seg(t, tj + 0.5, tj + 1.5) + (0.5 if i == 0 else 0.35) * hab2
        Z.recuerdo(d, g, x, lerp(GY + 10, y, k), ic, k, t + 2 + i, bueno=True, brillo=br)
    # ---------- IZQUIERDA: le tira una piedra ----------
    prep = seg(t, s2 - 0.1, s2 + 0.5); lanza = seg(t, s2 + 0.6, s2 + 0.8)
    huye = seg(t, s2 + 0.95, s2 + 2.0)
    vuelve = seg(t, tarr + 0.7, tarr + 1.7)
    deja = seg(t, tarr + 0.1, tarr + 0.7)
    pl = Z.lerp_pose(P["stand"], Z.LANZA, prep); pl = Z.lerp_pose(pl, Z.LANZADO, lanza)
    pl = Z.lerp_pose(pl, P["stand"], seg(t, s2 + 1.6, s2 + 2.2))
    pl = Z.lerp_pose(pl, Z.PHONE, seg(t, s3, s3 + 0.5) * (1 - seg(t, tj, tj + 0.3)))
    pl = Z.lerp_pose(pl, Z.MIEDO, seg(t, tj + 0.2, tj + 0.8) * (1 - fin))
    cab = seg(t, h1 + 0.5, h1 + 1.2) * (1 - fin)
    if cab > 0: pl = Z.lerp_pose(pl, Z.SENTADO_CANSADO, cab)
    pl = Z.lerp_pose(pl, Z.AGACHADO, deja)
    xl = XL + 20 * deja
    figure(d, xl, pl, alpha=int(255 - 70 * cab))
    if s3 + 0.4 < t < tj: Z.movil(d, g, XL + 34, GY - 272)
    if prep > 0.1 and lanza < 0.5: Z.piedra(d, xl + pl["rh"][0], GY + pl["rh"][1] - 14, r=17, rot=0.4, col=(150, 140, 150))
    if s2 + 0.7 < t < s2 + 1.6:                           # la piedra vuela y rueda (no le da)
        u = seg(t, s2 + 0.7, s2 + 1.05); Z.piedra(d, lerp(XL + 90, GL - 46, u), lerp(GY - 230, GY - 14, u) - 50 * math.sin(math.pi * u), r=17, rot=t * 9, col=(150, 140, 150), alpha=255 * (1 - seg(t, s2 + 1.3, s2 + 1.6)))
    if s2 < t < s2 + 1.9: Z.bocadillo(d, XL + 40, GY - 410, "¡FUERA!", alpha=255 * seg(t, s2 + 0.3, s2 + 0.5) * (1 - seg(t, s2 + 1.5, s2 + 1.9)), size=30, cola=-1)
    if huye < 1 and t < s2 + 2.1: Z.gato(d, lerp(GL, GL + 210, huye), k=1.0, t=t, lado=-1 if huye <= 0 else 1, corre=1.0 if huye > 0 else 0.0, triste=1, alpha=255 * (1 - seg(huye, 0.75, 1)))
    if deja > 0.3: Z.cuenco(d, g, xl + 130, t, lleno=seg(t, tarr + 0.5, tarr + 1.0), alpha=255 * seg(deja, 0.3, 0.8))
    if vuelve > 0: Z.gato(d, lerp(GL + 170, GL + 6, vuelve), k=1.0, t=t, lado=-1, bebe=seg(t, tarr + 1.8, tarr + 2.3), alpha=255 * seg(vuelve, 0, 0.3))
    # ---------- DERECHA: le pone agua ----------
    ag = seg(t, s3 - 0.1, s3 + 0.6) * (1 - seg(t, s3 + 2.0, s3 + 2.6))
    pr = Z.lerp_pose(P["stand"], Z.AGACHADO, ag)
    pr = Z.lerp_pose(pr, P["joy"], seg(t, h2 + 0.4, h2 + 1.0) * (1 - seg(t, thad + 1.5, thad + 2.3)))
    figure(d, XR, pr)
    Z.cuenco(d, g, BR, t, lleno=seg(t, s3 + 0.5, s3 + 1.0), alpha=255 * seg(t, s3 + 0.3, s3 + 0.6))
    asusta = 0.4 * quake
    Z.gato(d, GR + 20, k=1.0, t=t + 1, lado=-1, bebe=seg(t, s3 + 1.1, s3 + 1.6) * (1 - seg(t, t10 + 1.2, t10 + 1.7)) + seg(t, thad + 0.5, thad + 1.1) * (t > tj), triste=(1 - seg(t, s3 + 0.6, s3 + 1.0)) + asusta)
    # ---------- la tierra habla ----------
    sal = 1 - seg(t, thad - 0.3, thad + 0.1)
    Z.polvo(du, 0, 1080, 0.9 * quake, t)
    for tt_, x, txt, rx, ry, c in ((h1, 290, "AQUÍ TIRÓ UNA PIEDRA", 200, 1330, (240, 170, 155)), (h2, 690, "AQUÍ DIO DE BEBER", 700, 1330, (170, 250, 242))):
        k = seg(t, tt_ - 0.1, tt_ + 0.25) * sal
        if k > 0:
            Z.ondas(d, g, rx, GY, t, k, rmax=240, col=c, arco=(200, 340))
            Z.bocadillo(d, x, lerp(GY + 30, 760 if tt_ == h1 else 690, k), txt, alpha=255 * k, size=23, cola=-1 if x < 500 else 1, col=c)
    if t > h2: g.ellipse([XR - 150, GY - 420, XR + 300, GY + 30], fill=(80, 230, 225, int(75 * seg(t, h2, h2 + 1.5))))
    if perd > 0: g.ellipse([XL - 150, GY - 400, XL + 300, GY + 30], fill=(80, 230, 225, int(75 * perd)))
    Z.anillos(d, 200, 1330, t, tarr + 1.0, 2.0); Z.chispas(d, 200, 1330, t, tarr + 0.9, n=24)
    # ---------- textos ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "LO ECHA", "LE DA AGUA", t10, tj, 46, lx=270, rx=750, days=("DE NOCHE", "DÍA 30", "EL JUICIO"))
    Z.subs(d, t, [(-0.4, s1 - 0.1, "EL SUELO VA A HABLAR DE TI"), (s1, s2 - 0.1, "NO HAY NADIE. SOLO UN GATO"), (s2, s3 - 0.1, "UNO LE TIRA UNA PIEDRA"),
                  (s3, t10 - 0.1, "EL OTRO LE PONE AGUA"), (t10, tq - 0.1, "YA NADIE SE ACUERDA"), (tj, h1 - 0.1, "LA TIERRA TIEMBLA… Y HABLA"), (h1, thad - 0.2, "LO GUARDABA TODO")])
    Z.pregunta(d, t, tq, tj - 0.1, "¿SEGURO QUE NADIE LO VIO?")
    Z.fuente(d, t, thad, tfin - 0.1, ["«ESE DÍA, LA TIERRA", "CONTARÁ SUS NOTICIAS,", "PORQUE TU SEÑOR", "SE LO HABRÁ ORDENADO»"], "CORÁN 99:4-5")
    Z.final(d, t, tfin, "AÚN ESTÁS A TIEMPO.", "QUE HABLE BIEN DE TI.", task, "¿QUÉ QUIERES QUE CUENTE", "DE HOY? ESCRÍBELO")
    return Z.temblor(Z.finish(base, fg, glow, bright, under=under), t, quake)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
