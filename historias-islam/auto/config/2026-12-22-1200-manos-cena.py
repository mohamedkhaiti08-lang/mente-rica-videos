# Estilo Noche · NO SE LAVA vs SE LAVA · "¿Sabes por qué un musulmán se lava las manos antes de dormir?" (Sunan Abi Dawud 3852, sahih)
# Apuesta segura: casa + noche + lo que no se ve + gesto de la sunnah con algo cotidiano (línea de «la vela» y «las manos»).
# Una LUPA enseña la mano manchada. Al dormir, el OLOR baja por la tierra y una columna de hormigas lo huele: día 10 se acercan, día 30 suben.
# Objetos nuevos (piezas.py): mano_lupa, hormiguita, camino, olor, MUESTRA, CUELGA.
# Uso: python3 2026-12-22-1200-manos-cena.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán se lava las manos antes de dormir?",
         "Los dos acaban de cenar.",
         "Uno se tira en la cama, con las manos sucias.",
         "El otro se levanta… y se las lava.",
         "Día diez. No pasa nada.",
         "¿Seguro?",
         "Día treinta. A oscuras… algo sigue el olor.",
         "El Profeta, la paz sea con él, dijo: quien duerme con grasa en la mano, sin lavarla, y le pasa algo… que solo se culpe a sí mismo.",
         "Lo dijo hace mil cuatrocientos años.",
         "Un poco de agua. Y una noche en paz.",
         "¿Y tú? ¿Te las lavas siempre?"]
PAUSAS = [0.3, 0.3, 0.45, 0.9, 0.5, 1.3, 2.0, 0.4, 0.5, 0.45, 1.1]
def SFX(s): return [dict(t=s[3] + 1.3, f=1320, dur=0.9, v=0.05), dict(t=s[5] + 0.5, f=110, dur=2.0, v=0.14), dict(t=s[7] - 1.15, f=98, dur=1.6, v=0.2), dict(t=s[7] - 1.15, f=147, dur=1.4, v=0.1),
                    dict(t=s[8] + 0.1, f=660, dur=2.0, v=0.07), dict(t=s[8] + 0.25, f=990, dur=2.0, v=0.05), dict(t=s[9] + 0.2, f=1320, dur=1.2, v=0.05)]
GUION = os.path.join(HERE, "2026-12-22-1200-manos-cena.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.13)
s0, s1, s2, s3, t10, tq, t30, thad, tmil, tfin, task = starts
print("DUR", DUR, starts)

LB0, LB1, RB0, RB1 = 60, 330, 750, 1020
XPL = 320; HAND = (XPL - 196 * 0.78, GY - 68 + 64 * 0.78)     # mano que cuelga de la cama izquierda
LAV = 650
BITE = thad - 1.15
BOCA = 470                                                    # boca del hormiguero
TUN = [(760, 1640), (690, 1560), (560, 1520), (500, 1420), (520, 1320), (BOCA, GY + 8)]
SUP = TUN + [(BOCA - 40, GY - 6), (HAND[0] + 26, GY - 6), (HAND[0] + 4, HAND[1])]
OLOR = [(HAND[0], HAND[1] + 4), (HAND[0] + 60, GY - 16), (BOCA - 30, GY - 10), (BOCA, GY + 10), (520, 1320), (500, 1420), (560, 1520), (690, 1560), (760, 1640)]

def frame(t):
    luz = seg(t, tmil, tmil + 2.0)
    osc = seg(t, t30 - 0.2, t30 + 0.6) * (1 - seg(t, thad, thad + 0.8))
    bright = 0.16 - 0.1 * osc + 0.14 * seg(t, thad, thad + 1.5) + 0.6 * luz
    base, fg, d, glow, g = Z.base_frame(t, bright)
    Z.luna(d, g, 955, 640, alpha=255 * (1 - luz))
    # ---------- bajo el suelo ----------
    vis = seg(t, s2 + 1.6, s2 + 2.6)
    for i in range(len(TUN) - 1):
        if vis <= 0: break
        a_, b_ = TUN[i], TUN[i + 1]; c = (46, 42, 46, int(255 * vis)); w = 46 * S
        d.line([(a_[0] * S, a_[1] * S), (b_[0] * S, b_[1] * S)], fill=c, width=w)
        for p in (a_, b_): d.ellipse([p[0] * S - w / 2, p[1] * S - w / 2, p[0] * S + w / 2, p[1] * S + w / 2], fill=c)
    if vis > 0: d.rectangle([(BOCA - 40) * S, (GY - 30) * S, (BOCA + 40) * S, (GY - 2) * S], fill=(0, 0, 0, 0)); d.line([(0, GY * S), (W * S, GY * S)], fill=(225, 225, 220, 230), width=3 * S)
    vuelve = seg(t, thad + 0.6, thad + 3.2)
    ok = 0.45 * seg(t, s2 + 1.6, s3 + 1.0) + 0.55 * seg(t, s3 + 1.0, t10 + 1.2)
    Z.olor(d, g, OLOR, ok, t, alpha=225 * (1 - seg(t, thad + 0.2, thad + 1.2)))
    for i in range(14):                                       # columna de hormigas
        if t < t10 - 0.2: break
        av = 0.42 * seg(t, t10, tq + 1.2) - 0.046 * i + 0.16 * seg(t, tq, t30)
        av += 0.60 * seg(t, t30 + 0.1, BITE + 0.1) * 1.0
        av = min(0.985 - 0.05 * i, av) * (1 - vuelve)
        if av <= 0.004: continue
        x, y, an = Z.camino(SUP, av)
        Z.hormiguita(d, x, y + 5 * math.sin(i * 2.3), an + (math.pi if vuelve > 0 else 0), 1.6, t + i, alpha=255 * seg(av, 0, 0.05))
    Z.roots(d, 0.3 * seg(t, s3 + 1.5, s3 + 3) + 0.2 * seg(t, t10, t10 + 1.5) + 0.5 * seg(t, thad + 0.5, tmil + 1.5), x0=890, col=(170, 245, 238))
    # ---------- muebles ----------
    yl = Z.cama(d, LB0, LB1, almohada="l"); yr = Z.cama(d, RB0, RB1, almohada="r")
    lava = seg(t, s3 + 0.6, s3 + 0.9) * (1 - seg(t, s3 + 2.3, s3 + 2.6))
    Z.lavabo(d, g, LAV, t, agua=lava)
    # ---------- IZQUIERDA ----------
    lie = seg(t, s2 + 0.5, s2 + 1.3); up = seg(t, BITE + 0.05, BITE + 0.5)
    lava2 = seg(t, tmil + 1.0, tmil + 1.4)
    if up <= 0:
        pose = Z.lerp_pose(Z.MUESTRA, Z.CUELGA, lie)
        xl = lerp(285, XPL, lie)
        if lie <= 0: figure(d, xl, pose)
        else:
            Z.tumbar(d, xl, lie, yl, lado=-1, escala=0.78, pose=pose)
            if lie > 0.8: Z.manta(d, 195, LB1 - 8, yl, alpha=255 * seg(lie, 0.8, 1))
        if lie >= 1:
            if t < t30 + 1.2: Z.zzz(d, 100, yl - 70, t, alpha=200)
            gr = 8; d.ellipse([(HAND[0] - gr) * S, (HAND[1] - gr) * S, (HAND[0] + gr) * S, (HAND[1] + gr) * S], fill=Z.GRASA + (255,)); g.ellipse([HAND[0] - 40, HAND[1] - 40, HAND[0] + 40, HAND[1] + 40], fill=Z.GRASA + (130,))
            hand = HAND
        else: hand = (xl + 62, GY - 232)
    else:
        Z.manta(d, 100, 230, yl)
        xf = lerp(XPL - 20, 340, up)
        sh = 6 * math.sin(t * 40) * (1 - seg(t, thad + 0.3, thad + 1.0))
        pz = Z.lerp_pose(Z.MIEDO, P["stand"], seg(t, thad + 0.8, thad + 1.6))
        pz = Z.lerp_pose(pz, Z.MUESTRA, seg(t, thad + 1.8, thad + 2.4) * (1 - lava2))
        pz = Z.lerp_pose(pz, Z.DUA, lava2)
        figure(d, xf + sh, pz); hand = (xf + 62, GY - 232)
        if t < thad + 1.5: Z.gotas_sudor(d, xf, GY - 330, t, alpha=255 * up * (1 - seg(t, thad + 0.8, thad + 1.6)))
    if BITE <= t < BITE + 0.9:                                # picotazo
        u = (t - BITE) / 0.9
        for j in range(10):
            an = j * math.pi / 5; r0, r1 = 20 + 60 * u, 36 + 100 * u
            d.line([((HAND[0] + math.cos(an) * r0) * S, (HAND[1] + math.sin(an) * r0) * S), ((HAND[0] + math.cos(an) * r1) * S, (HAND[1] + math.sin(an) * r1) * S)], fill=(240, 110, 90, int(255 * (1 - u))), width=int(7 * S))
        g.ellipse([HAND[0] - 130, HAND[1] - 130, HAND[0] + 130, HAND[1] + 130], fill=(250, 90, 70, int(200 * (1 - u))))
    # ---------- DERECHA ----------
    va = seg(t, s3 + 2.5, s3 + 2.9); lr = seg(t, s3 + 2.9, s3 + 3.5)
    sale = seg(t, tmil + 0.2, tmil + 0.9)
    if lr <= 0:
        xr = 775; po = Z.lerp_pose(Z.MUESTRA, Z.espejo(Z.LAVA), seg(t, s3 + 0.2, s3 + 0.7) * (1 - seg(t, s3 + 2.3, s3 + 2.6)))
        if t >= s3 + 2.45: po = Z.lerp_pose(po, P["stand"], va)
        figure(d, xr, po); hr = (xr - 62, GY - 232)
    else:
        Z.tumbar(d, 775, lr, yr, lado=1, escala=0.78)
        if lr > 0.8: Z.manta(d, RB0 + 18, RB1 - 120, yr, alpha=255 * seg(lr, 0.8, 1), col=(60, 110, 112)); Z.zzz(d, 960, yr - 70, t, alpha=200)
        g.ellipse([RB0 - 30, GY - 190, RB1 + 20, GY + 20], fill=(80, 230, 225, int((60 + 60 * luz) * lr)))
        hr = None
    if t < s3 + 1.3:                                          # manchas en las manos
        for sg in (-1, 1):
            if t < s2 + 0.5: hx = 285 + sg * 62; d.ellipse([(hx - 9) * S, (GY - 242) * S, (hx + 9) * S, (GY - 224) * S], fill=Z.GRASA + (255,)); g.ellipse([hx - 36, GY - 268, hx + 36, GY - 196], fill=Z.GRASA + (120,))
            if t < s3 + 0.4: hx = 775 + sg * 62; d.ellipse([(hx - 9) * S, (GY - 242) * S, (hx + 9) * S, (GY - 224) * S], fill=Z.GRASA + (255,)); g.ellipse([hx - 36, GY - 268, hx + 36, GY - 196], fill=Z.GRASA + (120,))
    # ---------- LUPA ----------
    CY = 745; R = 118
    if t < s2 + 0.4: Z.mano_lupa(d, g, W / 2, CY, R * (1 + 0.04 * math.sin(t * 4)), t, grasa=1, alpha=255 * (1 - seg(t, s2 + 0.1, s2 + 0.4)), hacia=(347, GY - 232))
    elif s3 + 0.3 < t < t10 + 0.2:
        Z.mano_lupa(d, g, 560, CY, R, t, grasa=1 - seg(t, s3 + 0.9, s3 + 2.1), agua=lava, limpia=seg(t, s3 + 1.9, s3 + 2.5), alpha=255 * seg(t, s3 + 0.3, s3 + 0.6) * (1 - seg(t, t10 - 0.2, t10 + 0.2)), hacia=(705, GY - 196) if t < s3 + 2.4 else None)
        Z.chispas(d, 560, CY, t, s3 + 2.1, n=22)
    elif t30 + 1.5 < t < thad + 0.2:
        Z.mano_lupa(d, g, 530, CY, R, t, grasa=1, bichos=seg(t, BITE - 0.5, BITE + 0.5), alpha=255 * seg(t, t30 + 1.5, t30 + 1.9) * (1 - seg(t, thad - 0.2, thad + 0.2)), hacia=HAND if t < BITE else hand)
    elif t > thad + 2.2:
        Z.mano_lupa(d, g, 560, 850, 100, t, grasa=1 - seg(t, tmil + 1.2, tfin), agua=seg(t, tmil + 0.9, tmil + 1.2) * (1 - seg(t, tfin, tfin + 0.4)), limpia=seg(t, tfin - 0.3, tfin + 0.4), alpha=255 * seg(t, thad + 2.2, thad + 2.6), hacia=(385 + 17 * (1 - lava2), GY - 250 + 18 * (1 - lava2)))
        Z.chispas(d, 560, 850, t, tfin, n=22)
    for i, (fx, fh) in enumerate([(415, 60), (470, 84), (525, 56), (580, 76), (735, 52)]):
        Z.flor(d, fx, fh * seg(t, tfin + 0.12 * i, tfin + 1.2 + 0.12 * i))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "NO SE LAVA", "SE LAVA", t10, t30, 48)
    Z.subs(d, t, [(-0.4, s1 - 0.1, "¿POR QUÉ ANTES DE DORMIR?"), (s1, s2 - 0.1, "ACABAN DE CENAR"), (s2, s3 - 0.1, "MANOS SUCIAS… Y A DORMIR"), (s3, t10 - 0.1, "EL OTRO SE LAS LAVA"),
                  (t10, tq - 0.1, "NO PASA NADA…"), (t30, thad - 0.1, "ALGO SIGUE EL OLOR…")])
    Z.pregunta(d, t, tq, t30 - 0.05, "¿SEGURO?")
    Z.fuente(d, t, thad + 0.3, tmil - 0.05, ["«QUIEN DUERME CON GRASA", "EN LA MANO, SIN LAVARLA,", "Y LE PASA ALGO… QUE SOLO", "SE CULPE A SÍ MISMO»"], "SUNAN ABI DAWUD 3852", ref_t=2.8)
    if tmil <= t < tfin:
        al = 255 * seg(t, tmil, tmil + 0.3) * (1 - seg(t, tfin - 0.3, tfin))
        spaced(d, "HACE 1.400 AÑOS", W / 2, 400, Z.fit("HACE 1.400 AÑOS", 58, 760), al)
    Z.final(d, t, tfin, "UN POCO DE AGUA.", "UNA NOCHE EN PAZ.", task, "¿TE LAS LAVAS", "SIEMPRE?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
