# Estilo Noche · variante «LO QUE ELLA VE / LO QUE ALLAH PREPARA» (arriba/abajo del suelo, un solo personaje) · "¿Sabes qué oyó María… sola, bajo una palmera?" (Corán 19:23-26)
# EXPLORAR (viernes: explorar a las 18:00): CIELO Y NATURALEZA + esperanza, el 25 dic, cuando mucha gente que no es musulmana habla de María.
# Versión corta (prueba 22-27 dic: 25-28 s, giro antes del segundo 15). María (figura con pañuelo, sin cara) sentada contra el tronco de una
# palmera, de noche, sola. Bajo el suelo, sin que ella lo vea, ya corre un arroyo de luz hacia sus pies. «¿QUIÉN LA VA A AYUDAR?» → una voz:
# «no estés triste»; el arroyo sale a la superficie, sacude la palmera y caen dátiles frescos; el cielo se ilumina.
# Objetos nuevos (piezas.py): palmera, datil, arroyo_luz.
# Uso: python3 2026-12-25-1800-maria-palmera.py salida.mp4 [t1 t2 ...]   (NOVOZ=1 reutiliza el guion)
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes qué oyó María… sola, bajo una palmera?",
         "Noche. Dolor. Nadie a su lado.",
         "Dijo: ojalá… me hubieran olvidado.",
         "¿Quién la va a ayudar?",
         "Una voz le dijo: no estés triste. Tu Señor ha puesto un arroyo a tus pies.",
         "Sacude la palmera… y caerán dátiles frescos.",
         "Come, bebe… y alegra tus ojos.",
         "Cuando crees que estás solo… Alá ya lo tiene preparado.",
         "¿Sabías que María tiene una sura con su nombre?"]
PAUSAS = [0.3, 0.3, 0.3, 1.1, 0.3, 0.3, 0.35, 0.35, 1.2]
def SFX(s): return [dict(t=s[4] + 0.1, f=660, dur=2.0, v=0.07), dict(t=s[4] + 0.25, f=990, dur=2.0, v=0.05),
                    dict(t=s[5] + 1.6, f=1320, dur=1.2, v=0.05), dict(t=s[7] + 0.05, f=990, dur=1.4, v=0.05)]
GUION = os.path.join(HERE, "2026-12-25-1800-maria-palmera.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, s2, tq, th, tsac, tcome, tfin, task = starts
print("DUR", DUR, starts)

XT = 650; HT = 370                       # palmera
XM = 455                                 # María sentada
XS = 570                                 # María de pie sacudiendo (manos en x+80 ≈ tronco)
YR = GY + 200                            # arroyo bajo tierra
DATILES = [(-40, 30, 560, 0.0), (-30, 46, 700, 0.15), (30, 34, 760, 0.3), (40, 50, 650, 0.05), (-20, 62, 590, 0.4),
           (24, 62, 730, 0.22), (0, 40, 680, 0.5), (-46, 54, 540, 0.35), (46, 40, 800, 0.45), (10, 70, 620, 0.6)]

def maria(d, x, po, gris, col):
    c = tuple(int(lerp(a, b, gris)) for a, b in zip(col, (120, 118, 128)))
    Z.mini_figure(d, x, po, k=0.95, col=c)
    Z.velo(d, x, po, k=0.95, col=c, ancho=34, cara=False, drape=6)

def frame(t):
    voz = seg(t, th, th + 1.0)
    luz = seg(t, tcome, tcome + 2.0)
    bright = 0.03 + 0.12 * voz + 0.45 * luz
    base, fg, d, glow, g = Z.base_frame(t, bright)
    Z.luna(d, g, 960, 800, r=26, alpha=220)
    for i, (cx, cy) in enumerate(((210, 650), (870, 690))):        # nubes grises de la noche dura, se van con la voz
        Z.nube(d, cx + 20 * math.sin(t * 0.3 + i) + 400 * voz * (1 if i else -1), cy, 200 * (1 - voz), t, lluvia=0.0)
    # ---------- bajo el suelo: lo que Allah prepara ----------
    kr = 0.5 + 0.25 * seg(t, s1, tq) + 0.25 * seg(t, tq, th)
    Z.arroyo_luz(d, g, 1120, XM + 40, YR, kr, t, ancho=30, alpha=200 + 55 * voz)
    sube = seg(t, th + 0.6, th + 1.6)
    if sube > 0:                                                   # manantial que sube hasta sus pies
        y1 = lerp(YR, GY, sube)
        d.line([((XM + 50) * S, YR * S), ((XM + 50) * S, y1 * S)], fill=(150, 245, 238, 230), width=int(14 * S))
        g.line([(XM + 50, YR), (XM + 50, y1)], fill=(90, 235, 228, 150), width=50)
    sup = seg(t, th + 1.6, th + 3.2)
    if sup > 0:
        Z.arroyo_luz(d, g, XM + 50, 120, GY - 2, sup, t, ancho=16, seed=7)
        Z.arroyo_luz(d, g, XM + 50, 1000, GY - 2, sup, t, ancho=16, seed=8)
    # ---------- la palmera ----------
    sac = seg(t, tsac + 0.4, tsac + 0.7) * (1 - seg(t, tsac + 2.6, tsac + 3.0))
    sway = sac * math.sin(t * 13) * 0.9
    caen = seg(t, tsac + 0.9, tsac + 1.0)
    cx, cy = Z.palmera(d, g, XT, HT, t, sway=sway, datiles=1 - 0.75 * caen, luz=0.7 * luz)
    for dx, dy, x1, dl in DATILES:                                 # dátiles que caen y se quedan brillando
        t0 = tsac + 0.9 + dl
        if t < t0: continue
        u = min(1, (t - t0) / 0.75)
        x = lerp(cx + dx, x1, u); y = lerp(cy + dy, GY - 9, u * u)
        Z.datil(d, g, x, y, ang=(t - t0) * 9 * (1 - u) + dx * 0.05, alpha=255, brillo=0.6 + 0.6 * luz)
    # flores al final
    for i, (fx, fh) in enumerate([(160, 60), (230, 80), (300, 54), (860, 70), (930, 56), (990, 74)]):
        Z.flor(d, fx, fh * seg(t, tcome + 0.6 + 0.15 * i, tcome + 1.6 + 0.15 * i))
    # ---------- María ----------
    pie = seg(t, tsac - 0.1, tsac + 0.5) * (1 - seg(t, tcome - 0.2, tcome + 0.5))
    gris = 0.4 * (1 - voz)
    temb = 2.5 * math.sin(t * 29) * (1 - voz)
    col = tuple(int(lerp(a, b, 0.35 * luz)) for a, b in zip(CREAM, (205, 255, 250)))
    if pie <= 0.02:
        po = Z.SENTADO_MIEDO if t < th + 0.6 else Z.lerp_pose(Z.SENTADO_MIEDO, Z.SENTADO_DUA, seg(t, th + 0.6, th + 1.4))
        if t > tcome - 0.2: po = Z.SENTADO_DUA
        maria(d, XM + temb, po, gris, col)
    else:
        po = Z.lerp_pose(P["stand"], Z.SACUDE, seg(t, tsac + 0.3, tsac + 0.6))
        maria(d, lerp(XM, XS, min(1, pie * 1.5)), po, 0.0, col)
    if luz > 0: g.ellipse([XM - 170, GY - 330, XM + 210, GY + 30], fill=(80, 230, 225, int(70 * luz)))
    Z.palabras_suben(d, g, "«NO ESTÉS TRISTE»", 300, GY - 330, seg(t, th + 0.4, th + 2.6) * (1 - seg(t, th + 2.8, th + 3.4)), t, size=28)
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, th - 0.4, th)) 
    if la > 0:
        spaced(d, "LO QUE ELLA VE", W / 2, 330, 46, la)
        spaced(d, "SOLA", W / 2, 400, 38, la * 0.8, col=(200, 225, 222))
    lb = 255 * (1 - seg(t, tfin - 0.4, tfin))
    if lb > 0: spaced(d, "LO QUE ALLAH PREPARA", W / 2, GY + 85, 40, lb * (0.75 + 0.25 * seg(t, tq, th)), col=(170, 240, 232))
    if t < s1:
        al = 255 * (1 - seg(t, s1 - 0.4, s1 - 0.05))
        spaced(d, "¿QUÉ OYÓ MARÍA… SOLA,", W / 2, 505, 40, al, track=0.22); spaced(d, "BAJO UNA PALMERA?", W / 2, 565, 40, al, track=0.22)
    Z.subs(d, t, [(s1, s2 - 0.1, "NOCHE. DOLOR. NADIE A SU LADO"), (s2, tq - 0.1, "«OJALÁ ME HUBIERAN OLVIDADO»")])
    Z.pregunta(d, t, tq, th - 0.05, "¿QUIÉN LA VA A AYUDAR?")
    Z.fuente(d, t, th + 0.1, tfin, ["«NO ESTÉS TRISTE: TU SEÑOR", "HA PUESTO UN ARROYO A TUS PIES.", "SACUDE LA PALMERA: CAERÁN", "DÁTILES FRESCOS»"], "CORÁN 19:24-25", ref_t=2.8)
    Z.final(d, t, tfin, "NUNCA ESTÁS SOLO.", "ALLAH YA LO HA PREPARADO.", task, "¿SABÍAS QUE MARÍA TIENE", "UNA SURA CON SU NOMBRE?")
    return Z.finish(base, fg, glow, bright)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
