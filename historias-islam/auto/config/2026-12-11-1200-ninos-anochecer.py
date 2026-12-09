# Estilo Noche · SIGUEN FUERA vs A CASA · "¿Sabes por qué un musulmán mete a sus hijos en casa al ponerse el sol?" (Sahih al-Bujari 3280)
# Apuesta segura (12:00): «lo invisible en casa y de noche» (casa Al-Baqara 1.617 y puerta 1.597 TikTok, los dos mejores de 14 días)
# con una escena cotidiana concreta (niños jugando a la pelota al atardecer) y gancho «¿Sabes por qué un musulmán…?».
# Dos casas. El sol se esconde. Uno sigue con el móvil y su hijo sigue en la calle botando la pelota; el otro llama «¡A CASA!»,
# entran y cierra con «Bismillah»: sello de luz en la puerta y la ventana encendida. Día 10: el sol vuelve a ponerse (lapso).
# «¿QUIÉN SALE AL IRSE EL SOL?» → «MIRA DEBAJO»: las sombras salen de la tierra y rodean al niño de fuera; la que va hacia la otra
# casa se deshace contra el sello. Día 30: sale la luna, pasa un rato, las sombras se hunden; la puerta se abre y el niño sale a jugar
# con la pelota de luz bajo las estrellas (raíces y cielo turquesa). El de fuera, cabizbajo; humo y grietas debajo. Lema «AL ANOCHECER, A CASA.».
# Objetos nuevos (en piezas.py): pelota que bota, niño que juega/salta, pose LLAMA.
# Uso: python3 2026-12-11-1200-ninos-anochecer.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán mete a sus hijos en casa al ponerse el sol?",
         "Se pone el sol. Uno sigue con el móvil… su hijo, fuera.",
         "El otro llama: ¡a casa! Y cierra con Bismillah.",
         "Día diez. Lo mismo. ¿Qué más da un rato?",
         "Pero… ¿quién sale cuando se va el sol?",
         "Mira debajo.",
         "Día treinta. Pasa un rato… las sombras se van. Y sale a jugar.",
         "El Profeta, la paz sea con él, dijo: al caer la noche, retened a vuestros hijos: los demonios se esparcen entonces. Pasado un rato, dejadlos.",
         "Al anochecer, a casa.",
         "¿Lo sabías? Dime sí o no, y mándaselo."]
PAUSAS = [0.25, 0.3, 0.4, 0.35, 1.9, 1.0, 0.4, 0.35, 0.3, 0.5]
def SFX(s): return [dict(t=s[2] + 2.2, f=1320, dur=0.8, v=0.06), dict(t=s[5] + 0.1, f=880, dur=1.2, v=0.06),
                    dict(t=s[6] + 2.6, f=660, dur=2.0, v=0.08), dict(t=s[6] + 2.75, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-11-1200-ninos-anochecer.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, DUR = g_["starts"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.15)
s0, s1, s2, t10, tq, trev, t30, thad, tfin, task = starts
tsale = t30 + 2.6                  # pasa un rato: las sombras se van, se abre la puerta
print("DUR", DUR, starts)

SOMBRA = (112, 100, 138)
HL0, HL1, HR0, HR1 = 30, 180, 560, 710          # casas (puerta a la derecha de cada una)
XPL, XNL = 280, 430                             # padre y niño de la izquierda
XPR, XNR = 800, 905                             # padre y niño de la derecha

def sol_k(t):
    """0 = sol medio fuera, 1 = escondido. Se pone dos veces (día 1 y lapso del día 10)."""
    k1 = seg(t, s0 + 1.0, s1 + 2.2)
    if t < t10: return k1
    return 1 - seg(t, t10, t10 + 0.5) + seg(t, t10 + 0.6, t10 + 2.2)

def frame(t):
    bright = 0.08 + 0.04 * seg(t, s2 + 1.6, s2 + 2.6) + 0.8 * seg(t, tsale + 0.4, tsale + 2.8)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer()
    Z.sol_poniente(d, g, 540, sol_k(t), r=64)
    mo = seg(t, t30 + 0.3, t30 + 2.0) * (1 - seg(t, tsale + 1.5, tsale + 2.6))
    if mo > 0: Z.luna(d, g, 540, lerp(760, 680, mo), alpha=220 * mo)
    noche = seg(t, s1 + 1.0, s1 + 2.6)          # ya ha anochecido (sombras posibles)
    # ---------- bajo el suelo ----------
    hk = 0.35 * seg(t, trev + 0.4, trev + 2.0) + 0.45 * seg(t, t30 + 0.5, t30 + 2.5)
    Z.humo_dentro(du, XNL - 40, hk, t)
    Z.grietas(d, XNL - 40, 0.5 * seg(t, trev + 1.0, trev + 2.4) + 0.5 * seg(t, tsale, tsale + 1.6), seed=6)
    rg = 0.3 * seg(t, s2 + 2.2, s2 + 3.4) + 0.2 * seg(t, t10 + 0.8, t10 + 2.2) + 0.5 * seg(t, tsale, tsale + 2.2)
    Z.roots(d, rg, x0=780)
    # ---------- CASAS ----------
    Z.casa(d, HL0, HL1, wall_h=230, roof_h=90, door=("r", 150))
    Z.ventana(d, g, (HL0 + HL1) / 2 - 20, GY - 150, 0.0, w=56, h=56)
    abre = seg(t, s2 + 1.1, s2 + 1.4) * (1 - seg(t, s2 + 1.9, s2 + 2.2)) + seg(t, tsale, tsale + 0.5)
    Z.casa(d, HR0, HR1, wall_h=230, roof_h=90, door=("r", 150), door_open=abre)
    Z.ventana(d, g, (HR0 + HR1) / 2 - 20, GY - 150, seg(t, s2 + 2.2, s2 + 2.8), w=56, h=56)
    sello = seg(t, s2 + 2.1, s2 + 2.8) * (1 - seg(t, tsale - 0.4, tsale))
    pul = max(0, 1 - abs(t - (trev + 1.7)) * 2)
    Z.sello_luz(d, g, HR1 + 4, GY - 80, sello * (1 + 0.25 * pul), t, w=60)
    # ---------- IZQUIERDA: sigue con el móvil, el niño sigue fuera ----------
    if t < t30:
        figure(d, XPL, Z.PHONE)
        Z.movil(d, g, XPL + 34, GY - 272)
    else:
        sk = seg(t, t30, t30 + 1.0)
        pose = Z.lerp_pose(Z.PHONE, Z.SENTADO_CANSADO, sk)
        figure(d, XPL - 20 * sk, pose, alpha=int(255 - 70 * seg(t, tsale, tsale + 1.5)))
    trist = seg(t, t30 + 0.4, t30 + 1.4)
    hxl, hyl = Z.nino(d, XNL, t, juega=1 - trist, triste=trist)
    Z.pelota(d, g, hxl + 8, GY, t, bota=1 - trist, r=15, alto=70 * (1 - 0.5 * noche))
    # sombras que salen de la tierra (desde la revelación) y se hunden al pasar un rato
    rev = seg(t, trev, trev + 1.2) * (1 - seg(t, tsale - 0.6, tsale + 0.6))
    if rev > 0:
        for i, (sx, k_) in enumerate(((XNL - 95, 0.78), (XNL + 120, 0.72), (XPL - 85, 0.62))):
            Z.sombra_sale(du, sx + 10 * math.sin(t + i), k_, rev, 230, t, seed=i, col=SOMBRA)
    # ---------- DERECHA: «¡A CASA!» ----------
    entra = seg(t, s2 + 0.5, s2 + 1.6)                 # niño hacia la puerta
    fuera = seg(t, tsale + 0.2, tsale + 1.4)            # vuelven a salir
    if t < s2 + 1.7:
        xn = lerp(XNR, HR1 - 10, entra)
        a_n = 255 * (1 - seg(t, s2 + 1.4, s2 + 1.7))
        hxr, hyr = Z.nino(d, xn, t, juega=1 - entra, andar=entra * (1 - seg(t, s2 + 1.5, s2 + 1.7)), lado=-1 if entra > 0 else 1, alpha=a_n)
        if entra < 0.05: Z.pelota(d, g, hxr + 8, GY, t, r=15, alto=70)
    elif t > tsale:
        xn = lerp(HR1 + 10, XNR, fuera)
        sal = seg(t, tsale + 1.4, tsale + 2.0)
        hxr, hyr = Z.nino(d, xn, t, andar=fuera * (1 - seg(t, tsale + 1.2, tsale + 1.4)), salta=sal * (1 - seg(t, tfin - 0.5, tfin)), alpha=255 * seg(t, tsale, tsale + 0.3))
        if sal > 0:
            Z.pelota(d, g, xn - 60, GY, t, r=16, alto=110, luz=sal, col=(200, 252, 246))
            Z.destellos(d, g, xn - 30, GY - 300, GY - 30, t, sal, seed=8, col=(170, 250, 240))
    # padre de la derecha: llama, entra tras el niño, y sale al final
    if t < s2:
        figure(d, XPR, P["stand"])
    elif t < s2 + 1.9:
        llama = seg(t, s2, s2 + 0.3) * (1 - seg(t, s2 + 1.0, s2 + 1.2))
        u = seg(t, s2 + 1.1, s2 + 1.9)
        pr = Z.lerp_pose(P["stand"], Z.LLAMA, llama) if u <= 0 else Z.walk_pose(t * 8, amp=0.8)
        pr = {j: (-v[0], v[1]) for j, v in pr.items()} if u > 0 else pr
        figure(d, lerp(XPR, HR1 + 10, u), pr, alpha=int(255 * (1 - seg(t, s2 + 1.6, s2 + 1.9))))
        if llama > 0: Z.bocadillo(d, XPR + 20, GY - 410, "¡A CASA!", alpha=255 * llama, size=30, cola=-1)
    elif t > tsale + 0.3:
        u = seg(t, tsale + 0.3, tsale + 1.3)
        pr = Z.walk_pose(t * 8, amp=0.8 * (1 - seg(t, tsale + 1.1, tsale + 1.3))) if u < 1 else Z.lerp_pose(P["stand"], P["joy"], seg(t, tsale + 1.5, tsale + 2.0) * (1 - seg(t, tfin - 0.5, tfin)))
        figure(d, lerp(HR1 + 10, XPR - 20, u), pr, alpha=int(255 * seg(t, tsale + 0.3, tsale + 0.6)))
    if s2 + 1.9 < t < t10 - 0.2:
        Z.bocadillo(d, HR1 + 70, GY - 300, "BISMILLAH", alpha=255 * seg(t, s2 + 1.9, s2 + 2.2) * (1 - seg(t, t10 - 0.6, t10 - 0.2)), size=26, cola=-1)
    # la sombra que va hacia la casa cerrada se deshace contra el sello
    if trev <= t < trev + 1.7:
        u = seg(t, trev, trev + 1.7)
        Z.sombra_sale(du, lerp(1010, HR1 + 90, u), 0.7, seg(t, trev, trev + 0.6), 230 * (1 - seg(u, 0.85, 1.0)), t, seed=5, col=SOMBRA)
    Z.chispas(d, HR1 + 40, GY - 90, t, trev + 1.6, dur=1.5, n=22, seed=5)
    if t > tsale + 1.0:
        g.ellipse([XNR - 200, GY - 420, XNR + 140, GY + 30], fill=(80, 230, 225, int(80 * seg(t, tsale + 1.0, tsale + 3.0))))
    Z.anillos(d, XNR - 40, GY - 160, t, tsale + 1.4, 2.4)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "SIGUEN FUERA", "A CASA", t10, t30, 46, lx=270, rx=760)
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿POR QUÉ A CASA AL PONERSE EL SOL?"),
                  (s1, s2 - 0.1, "UNO SIGUE CON EL MÓVIL"), (s2, t10 - 0.1, "EL OTRO: «¡A CASA!» Y BISMILLAH"),
                  (t10, tq - 0.1, "¿QUÉ MÁS DA UN RATO?"), (trev, t30 - 0.1, "MIRA DEBAJO"),
                  (t30, thad - 0.1, "PASA UN RATO… Y A JUGAR")])
    Z.pregunta(d, t, tq, trev - 0.1, "¿QUIÉN SALE AL IRSE EL SOL?")
    Z.fuente(d, t, thad, tfin, ["«AL CAER LA NOCHE,", "RETENED A VUESTROS HIJOS:", "LOS DEMONIOS SE ESPARCEN", "ENTONCES»"], "SAHIH AL-BUJARI 3280")
    Z.final(d, t, tfin, "AL ANOCHECER,", "A CASA.", task, "¿LO SABÍAS? DIME SÍ O NO", "Y MÁNDASELO A QUIEN TIENE HIJOS")
    return Z.finish(base, fg, glow, bright, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
