# Estilo Noche · SE LOS LLEVA vs LOS CUIDA · "¿Sabes por qué un musulmán devuelve los polluelos al nido?" (Sunan Abi Dawud 2675, sahih)
# Explorar: ANIMALES + emoción de madre (la yegua, 1.543 en TikTok) con gancho «¿Sabes por qué un musulmán…?» para ganar también en IG.
# Metáfora: un HILO DE LUZ une a la madre con sus crías; si te las llevas, se estira y tiembla. Giro: el niño las devuelve y la etiqueta cambia a «LOS DEVUELVE».
# Nunca se representa al Profeta (la paz sea con él): solo texto y el pájaro.
# Objetos nuevos (piezas.py): ave_madre, polluelo, caja_carton.
# Uso: python3 2026-12-22-1200-polluelos.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán devuelve los polluelos al nido?",
         "Dos niños encuentran un nido.",
         "Uno se lleva los polluelos en una caja.",
         "El otro los mira… y los deja con su madre.",
         "Cae la noche. La madre vuelve… y el nido está vacío.",
         "¿A quién le importa un pájaro?",
         "Unos compañeros del Profeta hicieron lo mismo.",
         "Y él, la paz sea con él, preguntó: ¿quién ha hecho sufrir a esta madre? ¡Devolvedle sus crías!",
         "Entonces, el niño vuelve.",
         "Hasta el dolor de un pájaro… importa.",
         "¿Tú los habrías devuelto?"]
PAUSAS = [0.3, 0.3, 0.5, 0.5, 0.9, 1.2, 0.35, 0.6, 2.0, 0.5, 1.1]
def SFX(s): return [dict(t=s[4] + 2.6, f=220, dur=1.8, v=0.1), dict(t=s[5] + 1.6, f=110, dur=1.8, v=0.12), dict(t=s[7] + 2.0, f=880, dur=1.4, v=0.05),
                    dict(t=s[8] + 2.2, f=660, dur=2.0, v=0.08), dict(t=s[8] + 2.35, f=990, dur=2.0, v=0.06), dict(t=s[9] + 0.2, f=1320, dur=1.2, v=0.05)]
GUION = os.path.join(HERE, "2026-12-22-1200-polluelos.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.14)
s0, s1, s2, s3, tn, tq, tc, thad, tv, tfin, task = starts
print("DUR", DUR, starts)

TL, TR = 125, 955                       # árboles
NL, NR = (300, GY - 232), (780, GY - 232)   # nidos
CX = 548                                # caja
DEV = tv + 2.0                          # los polluelos tocan el nido

def rama_nido(d, x0, x1, y):
    d.line([(x0 * S, (GY - 150) * S), (lerp(x0, x1, 0.45) * S, (y + 46) * S), (x1 * S, (y + 24) * S)], fill=CREAM + (255,), width=int(12 * S), joint="curve")

def nido_con(d, g, pos, t, n, k=1.05, triste=0, pia=0, dirs=1):
    for i in range(n): Z.polluelo(d, pos[0] - 20 + 40 * i, pos[1] + 6, t + i, k=k, triste=triste, pia=pia)
    Z.nido(d, g, pos[0], pos[1], t, crias=0)

def frame(t):
    noche = seg(t, tn - 0.1, tn + 1.0) * (1 - seg(t, tv, tv + 2.0)); luz = seg(t, DEV - 0.3, DEV + 1.6)
    bright = 0.3 - 0.24 * noche + 0.1 * seg(t, thad, thad + 1.5) * noche + 0.5 * luz
    base, fg, d, glow, g = Z.base_frame(t, bright)
    Z.luna(d, g, 540, 660, alpha=255 * noche * (1 - seg(t, tc - 0.2, tc + 0.3)))
    tl = (200, 250, 245)
    Z.roots(d, 0.45 - 0.15 * noche + 0.55 * luz, x0=TL + 10, col=tuple(int(lerp(a, b, max(noche * .8, 0))) for a, b in zip(tl, (110, 106, 112))))
    Z.roots(d, 0.45 + 0.2 * seg(t, s3 + 1, tn) + 0.35 * luz, x0=TR - 10, col=tl)
    Z.arbol(d, g, TL, 365, 0.74, t, luz=0.6 * luz); Z.arbol(d, g, TR, 365, 0.74, t, luz=0.5 * luz)
    rama_nido(d, TL, NL[0] + 6, NL[1]); rama_nido(d, TR, NR[0] - 6, NR[1])
    # ---------- tiempos izquierda: coge, lleva, caja, noche, vuelve ----------
    coge = seg(t, s2 + 0.2, s2 + 0.7); lleva = seg(t, s2 + 0.8, s2 + 1.8); deja = seg(t, s2 + 1.8, s2 + 2.2)
    toma = seg(t, tv + 0.1, tv + 0.5); corre = seg(t, tv + 0.5, tv + 1.4); sube = seg(t, tv + 1.4, DEV)
    en_nido = t < s2 + 0.7 or t >= DEV
    # nidos
    nido_con(d, g, NL, t, 2 if en_nido else 0, pia=1 if (t < s2 or luz > 0) else 0.4)
    nido_con(d, g, NR, t, 2, pia=0.7)
    # x del niño izquierdo
    x = lerp(388, CX - 95, lleva); x = lerp(x, 388, corre)
    pose = dict(P["stand"]); alza = dict(P["stand"]); alza.update(le=(-40, -270), lh=(-84, -330), re=(10, -280), rh=(-30, -344), head=(-4, -298))
    if t < s2: pose = Z.lerp_pose(P["stand"], Z.espejo(Z.SENALA), seg(t, s1 + 0.2, s1 + 0.7) * (1 - seg(t, s2 - 0.3, s2)))
    if s2 <= t < s2 + 0.8: pose = Z.lerp_pose(P["stand"], alza, coge)
    elif 0 < lleva < 1: pose = Z.walk_pose(t * 10, amp=0.9)
    elif 0 < corre < 1: pose = Z.walk_pose(t * 16, amp=1.1)
    elif t >= tv + 1.4: pose = Z.lerp_pose(alza, P["joy"], seg(t, DEV + 0.2, DEV + 0.8) * (0.5 + 0.5 * abs(math.sin(t * 2.4))))
    if 0 < lleva < 1 or 0 < corre < 1 or s2 + 0.7 <= t < s2 + 0.8: pose.update(lh=(-22, -190) if corre > 0 else (40, -190), rh=(-52, -190) if corre > 0 else (66, -190))
    if s3 <= t < tv:                                                     # pensativo: se queda mirando la caja, cabizbajo tras el hadiz
        pose = Z.lerp_pose(P["stand"], dict(P["stand"], head=(18, -284), neck=(10, -250), rh=(44, -168), re=(34, -210)), 0.5 + 0.5 * seg(t, thad + 1.5, thad + 2.5))
    saltar = 16 * abs(math.sin(t * 4.5)) * seg(t, DEV + 0.3, DEV + 0.9) * (1 - seg(t, tfin + 1, tfin + 2))
    Z.mini_figure(d, x, pose, k=0.7, y0=GY - saltar)
    # polluelos en la mano / en la caja / volviendo
    if not en_nido:
        pio = 0.6 if t < tn else 0.25
        if t < s2 + 1.8: px, py = x + 38, GY - 136
        elif t < tv + 0.3: u = deja; px, py = lerp(CX - 57, CX, u), lerp(GY - 136, GY - 44, u)
        elif t < tv + 1.4: u = toma; px, py = lerp(CX, x - 28, u), lerp(GY - 44, GY - 136, u)
        else: u = sube; px, py = lerp(360, NL[0], u), lerp(GY - 136, NL[1] + 6, u) - 24 * math.sin(math.pi * u)
        tr = seg(t, tn, tn + 1) * (1 - seg(t, tv, tv + 0.6))
        for i in range(2): Z.polluelo(d, px - 20 + 40 * i, py, t + i, k=1.05, triste=tr, pia=pio)
    ka = seg(t, s2 + 0.9, s2 + 1.3)
    if ka > 0: Z.caja_carton(d, CX, GY - 2, alpha=255 * ka)
    # ---------- niño derecho ----------
    sal = 0.35 * abs(math.sin(t * 2)) * luz
    pr = Z.lerp_pose(P["stand"], Z.SENALA, seg(t, s1 + 0.5, s1 + 1.0) * (1 - seg(t, s2 - 0.3, s2)))
    pr = Z.lerp_pose(pr, Z.SALUDA, seg(t, s3 + 1.2, s3 + 1.6) * (1 - seg(t, tn - 0.2, tn + 0.2)))
    Z.mini_figure(d, 690, Z.lerp_pose(pr, P["joy"], sal), k=0.7)
    if t > s3: g.ellipse([610, GY - 270, 870, GY + 10], fill=(80, 230, 225, int(60 * seg(t, s3 + 0.8, s3 + 1.6) + 30 * luz)))
    # ---------- madre de la derecha (posada en su nido) ----------
    ur = seg(t, s3 + 0.5, s3 + 1.5)
    if t < s2 + 0.2:                                                     # primer fotograma: las dos madres en sus nidos
        uo = seg(t, s1 + 0.6, s1 + 1.9)                                  # la madre izquierda sale a buscar comida
        Z.ave_madre(d, g, lerp(NL[0] + 4, 640, uo), lerp(NL[1] - 62, 590, uo), t + 0.12, k=1.15, aleteo=1, posada=0 if t > s1 + 0.5 else 0.0, alpha=255 * (1 - seg(uo, 0.75, 1)), lado=1)
    Z.ave_madre(d, g, lerp(700, NR[0] + 8, ur), lerp(660, NR[1] - 58, ur), t, k=1.1, lado=1 if ur < 1 else -1, posada=seg(ur, 0.95, 1), alpha=255 * seg(ur, 0, 0.15))
    if ur >= 1: Z.corazon_luz(d, g, NR[0] - 50, NR[1] - 92 - 8 * math.sin(t * 2), 13, alpha=255 * seg(t, s3 + 1.6, s3 + 2) * (1 - 0.6 * noche))
    # ---------- madre de la izquierda: vuelve y el nido está vacío ----------
    if t >= tn + 0.3:
        e = seg(t, tn + 0.3, tn + 1.4)
        mx = lerp(640, NL[0] + 10, e); my = lerp(600, NL[1] - 84, e)
        if t > tn + 1.4:                                                 # revolotea entre el nido y la caja
            q = (t - tn - 1.4) * (1 - seg(t, DEV - 0.8, DEV)); mz = seg(t, tn + 3.0, tn + 3.8) * (1 - seg(t, tv + 0.4, tv + 1.4))
            mx += 24 * math.sin(q * 2.6) + mz * (170 + 120 * math.sin(q * 1.05)); my += 12 * math.sin(q * 4.1) - 46 * mz
        pos = seg(t, DEV + 0.3, DEV + 0.8)
        mx = lerp(mx, NL[0] + 6, pos); my = lerp(my, NL[1] - 58, pos)
        sufre = seg(t, tn + 1.5, tn + 2.1) * (1 - seg(t, tv + 0.6, tv + 1.4))
        # hilo de luz madre–crías
        hk = seg(t, tn + 2.3, tn + 3.2) * (1 - seg(t, DEV - 0.2, DEV + 0.3))
        if hk > 0:
            if t < tv + 0.3: fx, fy = CX, GY - 60
            elif t < tv + 1.4: fx, fy = x - 28, GY - 160
            else: fx, fy = lerp(360, NL[0], sube), lerp(GY - 160, NL[1] - 20, sube)
            k2 = seg(t, thad + 2, thad + 4)
            Z.lazo(d, g, mx, my + 10, fx, fy, hk, t, alpha=150 + 60 * math.sin(t * 9) * (1 - k2) + 100 * k2 if hk >= 1 else 200, alto=26 + 8 * math.sin(t * 7), col=tuple(int(lerp(a, b, k2)) for a, b in zip((240, 170, 120), Z.TEAL_L)))
        Z.ave_madre(d, g, mx, my, t, k=1.25, lado=-1 if (0 < e < 1 or math.cos((t - tn) * 1.05) < 0 and pos < 1) else 1, aleteo=1, posada=pos, lagrima=sufre, luz=0.6 * luz)
        Z.anillos(d, mx, my, t, tn + 1.6, 1.6, col=(240, 170, 120), rmax=90)
        if luz > 0: Z.corazon_luz(d, g, NL[0] + 74, NL[1] - 92 - 8 * math.sin(t * 2), 15, alpha=255 * seg(t, DEV + 0.6, DEV + 1.0))
    Z.grietas(d, TL + 40, 0.8 * noche * seg(t, tn + 1.6, tn + 3.0), seed=4, col=(120, 60, 56))
    Z.chispas(d, NL[0], NL[1] - 20, t, DEV, n=30, dur=1.6); Z.anillos(d, NL[0], NL[1] - 20, t, DEV, 2.0)
    if luz > 0: g.ellipse([NL[0] - 150, NL[1] - 150, NL[0] + 150, NL[1] + 130], fill=(90, 235, 228, int(120 * luz)))
    for i, (fx, fh) in enumerate([(215, 46), (440, 70), (340, 50), (640, 78), (800, 48), (860, 66)]):
        Z.flor(d, fx, fh * seg(t, DEV + 0.5 + 0.12 * i, DEV + 1.7 + 0.12 * i))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, tc - 0.4, tc)) + 255 * seg(t, tv, tv + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0:
        cam = seg(t, DEV - 0.1, DEV + 0.2); l1 = "SE LOS LLEVA" if cam < 0.5 else "LOS DEVUELVE"
        s_ = Z.fit("SE LOS LLEVA", 44, 400); pu = 1 + 0.15 * max(0, 1 - abs(t - DEV) * 3)
        spaced(d, l1, 290, 330, int(s_ * pu), la, col=(235, 235, 230) if cam < 0.5 else (150, 245, 238)); spaced(d, "LOS CUIDA", 765, 330, s_, la)
        dia = "DÍA 1" if t < tn else ("ESA NOCHE" if t < tv else "DÍA 2"); pu = 1 + 0.25 * max(0, 1 - abs(t - tn) * 3) + 0.25 * max(0, 1 - abs(t - tv) * 3)
        for x_ in (290, 765): spaced(d, dia, x_, 400, int(36 * pu), la * 0.8, col=(200, 225, 222))
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿POR QUÉ LOS DEVUELVE?"), (s1, s2 - 0.1, "DOS NIÑOS. DOS NIDOS"), (s2, s3 - 0.1, "UNO SE LLEVA LOS POLLUELOS"), (s3, tn - 0.1, "EL OTRO LOS DEJA CON SU MADRE"),
                  (tn, tq - 0.1, "EL NIDO ESTÁ VACÍO…"), (tv, tfin - 0.1, "EL NIÑO VUELVE")], y=520)
    Z.pregunta(d, t, tq, tc - 0.05, "¿A QUIÉN LE IMPORTA?")
    if tc <= t < thad:
        al = 255 * seg(t, tc, tc + 0.3) * (1 - seg(t, thad - 0.3, thad))
        spaced(d, "HACE 1.400 AÑOS", W / 2, 360, Z.fit("HACE 1.400 AÑOS", 52, 760), al); spaced(d, "PASÓ LO MISMO", W / 2, 435, 44, al)
    Z.fuente(d, t, thad + 0.2, tv - 0.05, ["«¿QUIÉN HA HECHO SUFRIR", "A ESTA MADRE?", "¡DEVOLVEDLE SUS CRÍAS!»"], "SUNAN ABI DAWUD 2675", ref_t=2.6)
    Z.final(d, t, tfin, "HASTA EL DOLOR", "DE UN PÁJARO IMPORTA.", task, "¿TÚ LOS HABRÍAS", "DEVUELTO?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
