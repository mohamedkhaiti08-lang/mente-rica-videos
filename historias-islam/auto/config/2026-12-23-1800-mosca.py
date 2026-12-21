# Estilo Noche · PRESUME vs SE ASOMBRA · "¿Sabes qué reto lanza el Corán… con una mosca?" (Corán 22:73, sura Al-Hajj)
# Explorar (animales del Corán con gancho «¿Sabes…?»: araña 1.502 / 1.183, abeja 765 / 467). Metáfora: torre enorme vs mosca diminuta.
# Uno presume de su torre (crece hasta el cielo); el otro se para a mirar una mosca que se posa en su plato.
# Día 10: la mosca le roba una miga al que presume y no la puede atrapar. «¿QUIÉN ES MÁS FUERTE?» → Corán 22:73:
# lupa sobre la mosca (lo que nadie puede hacer), un corrillo de gente intenta llenar el «plano» de una mosca y se desmonta;
# la mosca se lleva la miga y nadie la recupera. Día 30: él también se para y la mira; el cielo se ilumina.
# Objetos nuevos (en piezas.py): mosca, ruta_mosca, torre, miga, plano_mosca, poses BRAZOS_ABIERTOS e INCLINADO.
# Uso: python3 2026-12-23-1800-mosca.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué reto lanza el Corán… con una mosca?",
         "Uno presume: mirad lo que hemos construido.",
         "El otro se para… y mira una mosca.",
         "Día diez. Su torre ya es enorme.",
         "Y una mosca le roba una miga.",
         "¿Quién es más fuerte?",
         "Alá dice: los que invocáis fuera de Él no podrían crear ni una mosca…",
         "aunque se juntaran todos para ello.",
         "Y si la mosca les quita algo… no lo pueden recuperar.",
         "Día treinta. Él también se para… y la mira.",
         "Ni una mosca. Solo Alá crea.",
         "¿Y tú? ¿Qué cosa pequeña te hace decir Subhanalá?"]
PAUSAS = [0.35, 0.35, 0.4, 0.3, 0.35, 1.3, 0.3, 0.4, 0.45, 0.4, 0.35, 1.2]
def SFX(s): return [dict(t=s[2] + 1.6, f=1320, dur=0.9, v=0.05), dict(t=s[6] + 0.4, f=660, dur=2.0, v=0.07),
                    dict(t=s[6] + 0.55, f=990, dur=2.0, v=0.05), dict(t=s[9] + 1.8, f=1320, dur=1.2, v=0.05), dict(t=s[10] + 0.1, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-23-1800-mosca.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, s2, t10, trob, tq, th1, th2, th3, t30, tfin, task = starts
print("DUR", DUR, starts)

XL, XR = 300, 740
TX = 105                                                  # torre
MX, MH = 880, 120                                         # mesa del que se asombra
PLATO = (MX, GY - MH - 14)
MANO = (XL + 118, GY - 228)                               # mano del que presume (bocadillo)
LUPA = (540, 870)

def lerp2(a, b, u): return (lerp(a[0], b[0], u), lerp(a[1], b[1], u))

def pos_mosca(t):
    """Trayectoria de la mosca a lo largo de toda la historia: (x, y, lado, vuela, carga, posada)."""
    if t < s2 + 0.4:                                      # zumba alrededor del plato
        x, y, l = Z.ruta_mosca(t, MX - 20, GY - 300, rx=110, ry=55, vel=1.6); return x, y, l, 1.0, False
    if t < s2 + 1.4:                                      # baja y se posa en el plato
        x0, y0, _ = Z.ruta_mosca(s2 + 0.4, MX - 20, GY - 300, rx=110, ry=55, vel=1.6)
        u = seg(t, s2 + 0.4, s2 + 1.4); x, y = lerp2((x0, y0), (PLATO[0] - 8, PLATO[1] - 22), u); return x, y, -1, 1 - u, False
    if t < trob + 0.2: return PLATO[0] - 8, PLATO[1] - 22, -1, 0.0, False
    if t < trob + 1.4:                                    # vuela hasta la mano del otro
        u = seg(t, trob + 0.2, trob + 1.4); x = lerp(PLATO[0], MANO[0] + 10, u); y = lerp(PLATO[1] - 22, MANO[1] - 26, u) - 120 * math.sin(math.pi * u)
        return x, y, -1, 1.0, False
    if t < trob + 1.8: return MANO[0] + 10, MANO[1] - 26, -1, 0.3, False
    if t < th1:                                           # se escapa con la miga y da vueltas arriba
        x, y, l = Z.ruta_mosca(t, 560, 800, rx=150, ry=60, vel=1.4)
        u = seg(t, trob + 1.8, trob + 2.6); return lerp(MANO[0] + 10, x, u), lerp(MANO[1] - 26, y, u), l, 1.0, True
    if t < th3:                                           # se queda dando vueltas, lejos
        x, y, l = Z.ruta_mosca(t, 880, 780, rx=80, ry=40, vel=1.7); return x, y, l, 1.0, True
    if t < t30:                                           # pasa por encima de la gente con la miga
        x, y, l = Z.ruta_mosca(t, 560, 820, rx=240, ry=50, vel=1.5); return x, y, l, 1.0, True
    u = seg(t, t30, t30 + 1.4)                            # día 30: se posa en el suelo entre los dos
    x, y, l = Z.ruta_mosca(t, 560, 820, rx=240, ry=50, vel=1.5)
    return lerp(x, 520, u), lerp(y, GY - 14, u), 1, 1 - u, True

def frame(t):
    luz = seg(t, th1 + 0.3, th1 + 1.6)
    bright = 0.05 + 0.08 * seg(t, s2, s2 + 2) + 0.3 * luz + 0.3 * seg(t, t30 + 1, t30 + 3)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    # ---------- bajo el suelo: raíces del que se asombra ----------
    Z.roots(d, 0.25 * seg(t, s2 + 1, t10) + 0.2 * seg(t, t10, tq) + 0.55 * seg(t, th1 + 0.5, th1 + 3.5), x0=XR,
            col=tuple(int(lerp(a, b, luz)) for a, b in zip(CREAM, (150, 245, 238))))
    # ---------- la torre ----------
    h = 320 + 110 * seg(t, s1 + 0.2, s1 + 1.6) + 130 * seg(t, t10 + 0.1, t10 + 1.6)
    apaga = seg(t, t30 + 0.5, t30 + 2.0)
    Z.torre(d, g, TX, h, t, alpha=255 * (1 - 0.55 * apaga), w=150, luces=1.0 - 0.6 * apaga)
    # ---------- IZQUIERDA: presume ----------
    pl = P["stand"]
    if t < t10: pl = Z.lerp_pose(P["stand"], Z.BRAZOS_ABIERTOS, seg(t, -1.0, -0.5) * (1 - seg(t, t10 - 0.5, t10)))
    if t10 <= t: pl = Z.lerp_pose(P["stand"], P["give"], seg(t, t10, t10 + 0.5))
    if trob + 1.6 <= t: pl = Z.lerp_pose(P["give"], Z.ESPANTA, seg(t, trob + 1.6, trob + 2.0) * (1 - seg(t, tq + 0.4, tq + 1.0)))
    if tq + 1.0 <= t: pl = P["stand"]
    if t30 <= t: pl = Z.lerp_pose(P["stand"], Z.INCLINADO, seg(t, t30 + 0.6, t30 + 1.6))
    if tfin <= t: pl = Z.lerp_pose(Z.INCLINADO, Z.MIRA_ARRIBA, seg(t, tfin, tfin + 0.8))
    figure(d, XL, pl)
    if t10 + 0.3 <= t < tq + 0.6:                         # su bocadillo (pan)
        Z.bocado(d, g, MANO[0] + 4, MANO[1] + 6, alpha=255 * seg(t, t10 + 0.3, t10 + 0.6) * (1 - seg(t, tq + 0.2, tq + 0.6)), r=16)
    Z.bocadillo(d, XL + 30, GY - 470, "¡MIRAD QUÉ TORRE!", alpha=255 * seg(t, s1 + 0.6, s1 + 0.9) * (1 - seg(t, s2 + 0.3, s2 + 0.6)), size=26, cola=-1)
    Z.bocadillo(d, XL + 30, GY - 470, "¡EH! ¡DEVUÉLVEMELA!", alpha=255 * seg(t, trob + 1.9, trob + 2.2) * (1 - seg(t, tq - 0.3, tq)), size=26, cola=-1)
    # ---------- DERECHA: se asombra ----------
    Z.mesa(d, MX, half=62, h=MH)
    Z.plato(d, g, MX, 0.5, h=MH, luz=0.3 * luz)
    pr = Z.lerp_pose(P["stand"], Z.INCLINADO, seg(t, -1.0, -0.5))
    if t > th1 + 0.6: pr = Z.lerp_pose(pr, Z.MIRA_ARRIBA, seg(t, th1 + 0.6, th1 + 1.4))
    figure(d, XR, pr, col=tuple(int(lerp(a, b, 0.4 * luz)) for a, b in zip(CREAM, (205, 255, 250))))
    if luz > 0: g.ellipse([XR - 140, GY - 400, XR + 140, GY + 20], fill=(80, 230, 225, int(70 * luz)))
    # ---------- la gente que se junta (aunque se juntaran todos) ----------
    gj = seg(t, th2, th2 + 1.0) * (1 - seg(t, t30 - 0.4, t30 + 0.4))
    if gj > 0:
        fallo = seg(t, th2 + 1.6, th2 + 2.4)
        Z.plano_mosca(d, g, 540, 900, gj, t, alpha=255, fallo=fallo)
        for i in range(8):
            ang = math.pi * (i + 0.5) / 8; side = -1 if i < 4 else 1
            xx = 540 + 150 * math.cos(ang + math.pi) + side * 40 * (1 - seg(t, th2 + 0.08 * i, th2 + 0.9 + 0.08 * i))
            p = Z.walk_pose(t * 7 + i, amp=0.6 * (1 - seg(t, th2 + 0.9, th2 + 1.0)))
            if t > th3: p = Z.lerp_pose(p, Z.AGARRA, seg(t, th3 + 0.3 + 0.05 * i, th3 + 0.8))
            Z.mini_figure(d, xx, p, k=0.5, col=(150, 150, 162), alpha=255 * gj * seg(t, th2 + 0.08 * i, th2 + 0.6 + 0.08 * i))
    # ---------- la lupa sobre la mosca ----------
    lu = seg(t, th1 + 0.4, th1 + 1.0) * (1 - seg(t, th2 - 0.3, th2 + 0.1))
    if lu > 0:
        cx, cy = LUPA; r = 150 * lu
        d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=(14, 22, 30, 235), outline=Z.TEAL_L + (255,), width=int(6 * S))
        g.ellipse([cx - r * 1.2, cy - r * 1.2, cx + r * 1.2, cy + r * 1.2], fill=(90, 235, 228, int(80 * lu)))
        Z.mosca(d, g, cx - 6, cy + 46, t, k=3.3 * lu, lado=1, vuela=0.25, col=(52, 58, 70), borde=(205, 250, 245), brillo=0.6 * lu)
    # ---------- la mosca ----------
    x, y, l, vu, carga = pos_mosca(t)
    if lu < 0.5: Z.mosca(d, g, x, y, t, k=1.8, lado=l, vuela=vu, carga=carga, brillo=0.25 * luz + 0.6 * seg(t, t30 + 1.4, t30 + 2.4))
    if t > s2 + 1.4 and t < trob + 0.4: Z.anillos(d, PLATO[0] - 8, PLATO[1] - 22, t, s2 + 1.4, 1.6, rmax=50)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th1 - 0.4, th1)) + 255 * seg(t, t30, t30 + 0.3) * (1 - seg(t, tfin - 0.4, tfin))
    if la > 0: Z.labels(d, t, min(255, la), "PRESUME", "SE ASOMBRA", t10, t30, 46, lx=300, rx=740)
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ RETO LANZA EL CORÁN", W / 2, 505, 38, al, track=0.24); spaced(d, "CON UNA MOSCA?", W / 2, 575, 42, al)
    Z.subs(d, t, [(s2, t10 - 0.1, "EL OTRO SE PARA A MIRARLA"), (t10, trob - 0.1, "SU TORRE YA ES ENORME"),
                  (trob, tq - 0.1, "Y LA MOSCA LE ROBA UNA MIGA"), (t30, tfin - 0.1, "ÉL TAMBIÉN SE PARA A MIRARLA")])
    Z.pregunta(d, t, tq, th1 - 0.05, "¿QUIÉN ES MÁS FUERTE?")
    Z.fuente(d, t, th1 + 0.2, th3, ["«NO PODRÍAN CREAR", "NI UNA MOSCA, AUNQUE", "SE JUNTARAN TODOS»"], "CORÁN 22:73", ref_t=1.2)
    Z.fuente(d, t, th3, t30, ["«Y SI LA MOSCA LES", "QUITA ALGO, NO LO", "PUEDEN RECUPERAR»"], "CORÁN 22:73", ref_t=0.4)
    Z.final(d, t, tfin, "NI UNA MOSCA.", "SOLO ALLAH CREA.", task, "¿QUÉ COSA PEQUEÑA TE", "HACE DECIR SUBHANALLAH?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
