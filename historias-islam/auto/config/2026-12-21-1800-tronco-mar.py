# Estilo Noche · DEBE vs ESPERA · "¿Sabes por qué un hombre lanzó un tronco al mar?" (Sahih al-Bujari 2291)
# Explorar: historia real de un hadiz + metáfora visual nueva (el mar en sección entre dos orillas; bajo el agua, lo que no se ve).
# Sin testigos, solo Allah. Cruza en barca; el día fijado no hay barco; mete lo que debe y una carta en un TRONCO y lo lanza.
# «¿LLEGARÁ?» tormenta; una corriente de luz lo lleva por debajo. En la otra orilla: «¿leña?»… lo abre y está todo.
# Objetos nuevos (piezas.py): mar_orillas, ola_y, tronco, carta, barca, corriente_luz, pose LLEVA.
# Uso: python3 2026-12-21-1800-tronco-mar.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un hombre… lanzó un tronco al mar?",
         "Le prestaron dinero. ¿El testigo? Solo Alá.",
         "Y se fue lejos, al otro lado del mar.",
         "Llega el día de devolverlo. Y no hay ni un barco.",
         "Entonces abre un tronco, mete lo que debe y una carta… y lo lanza al mar.",
         "¿Llegará?",
         "En la otra orilla, el otro espera un barco. Solo ve un tronco.",
         "Se lo lleva para leña. Lo abre… y ahí está todo.",
         "Cuando por fin se ven, le dice: Alá ya lo hizo llegar por ti.",
         "Cumple tu palabra. Y confía.",
         "¿Y tú? ¿Lo habrías lanzado?"]
PAUSAS = [0.3, 0.3, 0.35, 0.35, 0.4, 1.5, 0.35, 0.6, 0.6, 0.4, 1.0]
def SFX(s): return [dict(t=s[4] + 4.0, f=330, dur=1.2, v=0.08), dict(t=s[5] + 0.9, f=110, dur=2.0, v=0.12), dict(t=s[7] + 1.9, f=660, dur=2.0, v=0.07),
                    dict(t=s[7] + 2.05, f=990, dur=2.0, v=0.05), dict(t=s[8] + 1.8, f=1320, dur=1.4, v=0.05), dict(t=s[9] + 0.2, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-21-1800-tronco-mar.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.12)
s0, s1, s2, s3, s4, tq, s6, s7, s8, tfin, task = starts
print("DUR", DUR, starts)

X0, X1 = 250, 810                                   # orillas
XA, XB = 130, 925                                   # el que debe / el que espera
TL = s4 + 3.9                                       # lo lanza
TV = s6 + 2.4                                       # el tronco toca la otra orilla
TO = s7 + 1.7                                       # lo abre

def rot_ola(x, t, amp): return math.atan2(Z.ola_y(x + 20, t, amp) - Z.ola_y(x - 20, t, amp), 40)

def frame(t):
    tor = seg(t, TL + 0.4, tq + 0.5) * (1 - seg(t, s6, s6 + 1.4))
    luz = seg(t, TO, TO + 1.6)
    amp = 6 + 22 * tor
    bright = 0.12 + 0.12 * seg(t, s1, s1 + 1) * (1 - tor) + 0.55 * luz
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    if tor > 0.02:
        Z.banco_nubes(du, t, 235 * tor, y=700)
        Z.lluvia(d, g, t, k=0.55 * tor, techo=lambda x: Z.ola_y(x, t, amp) if X0 + 20 < x < X1 - 20 else None, y0=730)
        Z.viento(d, t, 0.6 * tor)
    if tor < 0.45: Z.luna(d, g, 560, 715, r=30, alpha=230 * (1 - luz) * (1 - tor / 0.45))
    Z.mar_orillas(d, g, X0, X1, t, amp=amp, luz=0.8 * luz)
    # raíces bajo cada orilla
    cl = tuple(int(lerp(a, b, luz)) for a, b in zip((150, 148, 140), (150, 245, 238)))
    Z.raices_en(d, 0.2 + 0.25 * seg(t, s1, s2) + 0.55 * luz, XA - 10, GY + 14, k=0.62, col=cl); Z.raices_en(d, 0.2 + 0.25 * seg(t, s1, s2) + 0.55 * luz, XB + 10, GY + 14, k=0.62, col=cl)
    # corriente de luz (lo que no se ve)
    cor = seg(t, tq + 0.5, tq + 1.5) * (1 - seg(t, TV + 0.2, TV + 1.2)) + 0.0
    Z.corriente_luz(d, g, X0 + 70, X1 - 70, t, cor)
    # ---------- barca: él cruza (s2) y al final vuelve (s8) ----------
    bx = None
    if s2 - 0.6 < t < s3: u = seg(t, s2 - 0.2, s3 - 0.5); bx = lerp(X1 - 110, X0 + 110, u); ba = 255 * seg(t, s2 - 0.6, s2 - 0.2) * (1 - seg(t, s3 - 0.4, s3)); ld = -1
    if t > s8 - 0.5: u = seg(t, s8 - 0.5, s8 + 1.5); bx = lerp(X0 + 110, X1 - 110, u); ba = 255 * seg(t, s8 - 0.5, s8 - 0.1); ld = 1
    if bx is not None: Z.barca(d, g, bx, Z.ola_y(bx, t, amp) - 6, rot=rot_ola(bx, t, amp), k=0.92, alpha=ba, lado=ld, t=t)
    # ---------- EL QUE DEBE ----------
    if t < s1 - 0.1:                                     # gancho: ya lo está lanzando
        u = seg(t, 0.5, 1.5); pa = Z.lerp_pose(Z.LLEVA, P["give"], seg(t, 0.5, 0.9))
        figure(d, XA, pa, alpha=int(255 * (1 - seg(t, s1 - 0.4, s1 - 0.1))))
        x = lerp(XA + 82, 345, u) + 70 * seg(t, 1.5, 4); y = lerp(GY - 182, Z.ola_y(x, t, amp) - 8, u) - 130 * math.sin(math.pi * u)
        Z.tronco(d, g, x, y, rot=(rot_ola(x, t, amp) if u >= 1 else 0.5 * math.sin(math.pi * u)), brillo=0.75, alpha=255 * (1 - seg(t, s1 - 0.4, s1 - 0.1)))
        Z.anillos(d, 345, GY + 12, t, 1.5, 1.2, rmax=70)
        figure(d, XB, P["stand"])
    elif t < s2 - 0.2:                                   # el préstamo, en la otra orilla
        al = seg(t, s1 - 0.1, s1 + 0.3); xa = 845
        Z.haz(d, g, 915, 615, 790, 1040, 0.6 * seg(t, s1 + 1.4, s1 + 2.0) * (1 - seg(t, s2 - 0.4, s2 - 0.1)), t)
        esc = seg(t, s1 + 0.1, s1 + 0.6)
        Z.mini_figure(d, xa - 2, Z.lerp_pose(P["stand"], P["give"], esc), k=0.92, alpha=255 * al)
        pb = Z.espejo(Z.lerp_pose(P["stand"], P["give"], 0)); figure(d, XB + 75, Z.lerp_pose(P["stand"], Z.espejo(Z.LLEVA), esc))
        for i in range(3):                               # monedas que pasan de mano
            u = seg(t, s1 + 0.3 + 0.2 * i, s1 + 0.9 + 0.2 * i)
            if 0 < u: Z.moneda_luz(d, g, lerp(XB + 5, xa + 100, u) , GY - 190 - 14 * i - 46 * math.sin(math.pi * u), r=13, alpha=255 * (1 - seg(t, s2 - 0.6, s2 - 0.2)))
    elif t < s3 - 0.3:                                   # va en la barca
        by = Z.ola_y(bx, t, amp) - 6
        Z.mini_figure(d, bx + 34, Z.espejo(P["stand"]), k=0.62, y0=by - 20, alpha=ba)
        figure(d, int(lerp(XB + 75, XB, seg(t, s2, s2 + 1))), Z.lerp_pose(P["stand"], Z.espejo(P["joy"]), 0.5 * seg(t, s2 + 0.2, s2 + 0.8) * (1 - seg(t, s3 - 0.9, s3 - 0.4))))
    if t >= s3 - 0.3:
        # A en su orilla
        if t < s8 - 0.5:
            mira = P["stand"]
            if t < s4: pa = Z.lerp_pose(P["stand"], dict(P["stand"], re=(40, -262), rh=(22, -306)), seg(t, s3 + 0.3, s3 + 0.8))       # mano en la frente
            elif t < TL: pa = Z.lerp_pose(P["stand"], Z.LLEVA, seg(t, s4, s4 + 0.4))
            else: pa = Z.lerp_pose(Z.lerp_pose(Z.LLEVA, P["give"], seg(t, TL, TL + 0.3)), dict(P["stand"], le=(-30, -226), lh=(-12, -270), re=(30, -226), rh=(12, -270)) if t < s8 else P["stand"], seg(t, TL + 1.2, TL + 1.8))
            figure(d, XA, pa, alpha=int(255 * seg(t, s3 - 0.3, s3) * (1 - seg(t, s8 - 0.8, s8 - 0.5))))
        elif t < s8 + 1.3: Z.mini_figure(d, bx - 34, P["stand"], k=0.62, y0=Z.ola_y(bx, t, amp) - 26, alpha=ba)
        else:
            xa = lerp(X1 - 95, 838, seg(t, s8 + 1.3, s8 + 1.8)); Z.mini_figure(d, xa, Z.lerp_pose(P["stand"], P["give"], 0.8 * seg(t, s8 + 1.8, s8 + 2.2) * (1 - seg(t, tfin, tfin + 0.5))), k=lerp(0.62, 0.95, seg(t, s8 + 1.3, s8 + 1.8)), y0=lerp(GY - 14, GY, seg(t, s8 + 1.3, s8 + 1.8)))
        # nubecita «ni un barco»: horizonte vacío con una barca tachada en el pensamiento
        pe = seg(t, s3 + 1.4, s3 + 1.8) * (1 - seg(t, s4 - 0.3, s4))
        if pe > 0: Z.pensamiento(d, 330, GY - 420, "NI UN BARCO…", alpha=255 * pe, size=26, hacia=(XA + 20, GY - 345))
        # ---------- TRONCO ----------
        if s4 + 0.1 < t < TL:                             # lo abre, mete monedas y carta, lo cierra
            al = 255 * seg(t, s4 + 0.1, s4 + 0.4); ab = seg(t, s4 + 0.4, s4 + 0.8) * (1 - seg(t, TL - 0.8, TL - 0.4))
            tx, ty = XA + 92, GY - 182
            Z.tronco(d, g, tx, ty, brillo=0.3 + 0.5 * seg(t, s4 + 1.2, s4 + 2.4), abre=ab, sello=seg(t, TL - 0.5, TL - 0.2), alpha=al)
            for i in range(3):
                u = seg(t, s4 + 1.0 + 0.22 * i, s4 + 1.5 + 0.22 * i)
                if 0 < u < 1 or (u >= 1 and ab > 0.3): Z.moneda_luz(d, g, tx - 34 + 30 * i, lerp(GY - 400, ty - 14, u * u), r=12, alpha=255 * min(1, u * 4))
            u = seg(t, s4 + 2.0, s4 + 2.7)
            if 0 < u < 1 or (u >= 1 and ab > 0.3): Z.carta(d, g, tx + 14, lerp(GY - 410, ty - 18, u * u), k=0.9, rot=0.3 * (1 - u), alpha=255 * min(1, u * 4))
        if TL <= t < s7 + 0.3:
            u = seg(t, TL, TL + 0.8); v = seg(t, TL + 0.8, TV) 
            vv = min(1.0, max(0.0, (t - TL - 0.8) / (TV - TL - 0.8)))
            x = lerp(XA + 92, 340, u) + (X1 - 70 - 340) * vv
            hund = 105 * tor * max(0, math.sin((t - tq) * 1.9 + 0.2)) if t > tq else 0          # se hunde y sale
            y = lerp(GY - 182, Z.ola_y(x, t, amp) - 8, u) - 120 * math.sin(math.pi * u) + hund
            Z.tronco(d, g, x, y, rot=(1.5 * rot_ola(x, t, amp) if u >= 1 else 0.5 * math.sin(math.pi * u)), brillo=0.6, alpha=255 * (1 - seg(t, s7, s7 + 0.3)))
            Z.anillos(d, 340, GY + 12, t, TL + 0.8, 1.0, rmax=70)
        # ---------- B en su orilla ----------
        if t < s6 + 0.2: pb = P["stand"]
        elif t < s7: pb = Z.lerp_pose(P["stand"], Z.espejo(dict(P["stand"], re=(40, -262), rh=(22, -306))), seg(t, s6 + 0.2, s6 + 0.7) * (1 - seg(t, TV, TV + 0.5)))
        elif t < s8: pb = Z.lerp_pose(P["stand"], Z.espejo(Z.LLEVA), seg(t, s7, s7 + 0.4))
        else: pb = Z.lerp_pose(Z.espejo(Z.LLEVA), Z.lerp_pose(P["stand"], Z.espejo(P["give"]), 0.8 * (1 - seg(t, tfin, tfin + 0.5))), seg(t, s8, s8 + 0.6))
        xb = lerp(XB, XB + 75, seg(t, s8, s8 + 1.0))
        figure(d, xb, pb, col=tuple(int(lerp(a, b, 0.4 * luz)) for a, b in zip(CREAM, (205, 255, 250))))
        if s6 + 1.9 < t < s7 - 0.1: Z.bocadillo(d, 850, GY - 420, "¿UN TRONCO?", alpha=255 * seg(t, s6 + 2.6, s6 + 2.9) * (1 - seg(t, s7 - 0.4, s7 - 0.1)), size=26, cola=1)
        if s7 + 0.1 < t:
            fin = seg(t, s8 - 0.1, s8 + 0.5)
            tx, ty = lerp(XB - 92, 1000, 0) , lerp(GY - 182, GY - 26, fin)
            tx = lerp(XB - 92, 905, fin); ab = seg(t, TO, TO + 0.5)
            Z.tronco(d, g, tx, ty, brillo=0.5 + 0.5 * ab, abre=ab * (1 - 0.0 * fin), sello=1 - ab, alpha=255 * seg(t, s7 + 0.1, s7 + 0.4) * (1 - fin))
            if ab > 0 and fin < 1:
                for i in range(3):
                    yy = ty - 14 - (70 + 12 * math.sin(t * 2.4 + i)) * seg(t, TO + 0.3 + 0.12 * i, TO + 1.1 + 0.12 * i)
                    Z.moneda_luz(d, g, tx - 52 + 34 * i, yy - (14 if i == 1 else 0), r=13, alpha=255 * ab * (1 - fin))
                Z.carta(d, g, tx + 54, ty - 18 - (88 + 8 * math.sin(t * 2)) * seg(t, TO + 0.6, TO + 1.4), k=1.0, rot=0.12 * math.sin(t * 2), alpha=255 * ab * (1 - fin))
            Z.chispas(d, XB - 92, GY - 200, t, TO, n=24)
            if luz > 0: g.ellipse([xb - 130, GY - 390, xb + 130, GY + 10], fill=(80, 230, 225, int(80 * luz)))
    # ---------- estrellas que suben al final ----------
    for i, (ex, ey) in enumerate([(300, 800), (430, 900), (540, 760), (660, 880), (760, 790)]):
        if t > s8 + 0.4 + 0.25 * i: Z.estrella_sube(d, g, t, s8 + 0.4 + 0.25 * i, 340 + 80 * i, GY + 20, ex, ey - 20, r=9)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, s8 - 0.4, s8))
    if la > 0: Z.labels(d, t, la, "DEBE", "ESPERA", s3, s6, 50, lx=250, rx=800, days=("DÍA 1", "EL PLAZO", "DESPUÉS"))
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿POR QUÉ LANZÓ", W / 2, 500, 46, al); spaced(d, "UN TRONCO AL MAR?", W / 2, 568, 46, al, track=0.3)
    Z.subs(d, t, [(s1, s1 + 1.35, "LE PRESTARON DINERO"), (s1 + 1.35, s2 - 0.1, "¿EL TESTIGO? SOLO ALLAH"), (s2, s3 - 0.1, "Y SE FUE MUY LEJOS"), (s3, s4 - 0.1, "EL DÍA DE DEVOLVERLO"),
                  (s4, TL - 0.2, "LO QUE DEBE… Y UNA CARTA"), (TL - 0.1, tq - 0.1, "Y LO LANZA"), (s6, s7 - 0.1, "EL OTRO ESPERA UN BARCO"), (s7, TO - 0.05, "¿LEÑA?"), (TO, s8 - 0.1, "ESTABA TODO")])
    Z.pregunta(d, t, tq, s6 - 0.05, "¿LLEGARÁ?")
    Z.fuente(d, t, s8, tfin, ["«ALLAH YA LO", "HIZO LLEGAR", "POR TI»"], "SAHIH AL-BUJARI 2291", ref_t=1.8)
    Z.final(d, t, tfin, "CUMPLE TU PALABRA.", "Y CONFÍA.", task, "¿Y TÚ?", "¿LO HABRÍAS LANZADO?")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
