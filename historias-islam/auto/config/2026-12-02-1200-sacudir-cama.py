# Estilo Noche · SE TIRA SIN MÁS vs SACUDE LA CAMA · "¿Sabes por qué un musulmán sacude la cama antes de acostarse?" (Sahih al-Bujari 6320)
# Apuesta segura: hábito de la sunnah AL DORMIR + «lo invisible» (récord Noche: la puerta de noche 1.595; pesadilla, nudos, baño ~980).
# Dos camas vacías: mientras no están, unas sombras pequeñas salen de la tierra y SE SUBEN a las camas.
# Uno se tira encima sin mirar y se duerme con la sombra pegada (humo bajo el suelo, grietas); día 10 ya son dos.
# El otro SACUDE LA SÁBANA con el borde de su ropa (ondas + polvo) y dice «Bismika Rabbi»: la sombra sale volando en chispas;
# se acuesta tranquilo (zzz), le crecen raíces. Pregunta «¿QUIÉN DUERME SOLO?» → día 30 amanece: uno agotado con sus sombras,
# el otro se levanta con alegría y el cielo se ilumina. Objetos nuevos: sábana que se sacude, polvo que salta, sombra que trepa.
# Uso: python3 2026-12-02-1200-sacudir-cama.py salida.mp4 [t1 t2 ... fotogramas]   (NOVOZ=1 reutiliza el guion)
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "plantilla", "noche"))
import piezas as Z
from noche import S, W, GY, CREAM, GOLD, seg, lerp, P, pose_mix, figure, spaced

OUT = sys.argv[1]; TMP = os.path.splitext(OUT)[0]
LINES = ["¿Sabes por qué un musulmán sacude la cama antes de acostarse?",
         "Mientras no estás… algo se sube a ella.",
         "Uno se tira encima, sin mirar.",
         "El otro la sacude… y dice: en Tu nombre, mi Señor, me acuesto.",
         "Día diez.",
         "¿Quién de los dos duerme solo?",
         "Día treinta.",
         "El Profeta, la paz sea con él, dijo: que sacuda su cama, porque no sabe qué ha venido a ella después de él.",
         "Sacúdela. Y nombra a Allah.",
         "¿Tú la sacudes? Escribe: desde hoy."]
PAUSAS = [0.35, 0.5, 0.5, 0.8, 1.6, 1.7, 1.6, 0.5, 0.5, 1.0]
def SFX(s): return [dict(t=s[3] + 1.5, f=1320, dur=0.8, v=0.05), dict(t=s[4] + 1.1, f=1320, dur=0.8, v=0.05),
                    dict(t=s[6] + 0.1, f=660, dur=2.0, v=0.08), dict(t=s[6] + 0.25, f=990, dur=2.0, v=0.06)]
GUION = os.path.join(HERE, "2026-12-02-1200-sacudir-cama.guion.json")
if os.environ.get("NOVOZ"):
    g_ = json.load(open(GUION)); starts, ends, DUR = g_["starts"], g_["ends"], g_["duration"]
else:
    starts, ends, DUR = Z.voz(LINES, PAUSAS, TMP + ".wav", SFX, guion=GUION, speed=1.08)
s0, s1, s2, s3, t10, tq, t30, thad, tfin, task = starts
print("DUR", DUR, starts)

LB0, LB1 = 60, 360            # cama izquierda (almohada a la izquierda)
RB0, RB1 = 690, 980           # cama derecha (almohada a la derecha)
FL0, FR0 = 415, 635           # donde están de pie al principio
LXC, RXC = 230, 800
SOMBRA = (92, 82, 116)
SOMBRA_D = (52, 44, 70)
TEAL = (130, 240, 232)

def frame(t):
    bright = 0.08 + 0.08 * seg(t, s3 + 2.0, s3 + 3.4) + 0.84 * seg(t, t30 + 0.2, t30 + 3.0)
    base, fg, d, glow, g = Z.base_frame(t, bright)
    under, du = Z.new_layer(); over, do = Z.new_layer()
    dawn = seg(t, t30 + 0.2, t30 + 3.0)
    Z.luna(d, g, 930 - 30 * dawn, 720 + 120 * dawn, alpha=255 * (1 - dawn))
    yl = Z.cama(d, LB0, LB1, almohada="l"); yr = Z.cama(d, RB0, RB1, almohada="r")
    # ---------- bajo el suelo ----------
    hk = 0.35 * seg(t, s2 + 1.2, s2 + 2.6) + 0.3 * seg(t, t10 + 0.8, t10 + 2.2) + 0.35 * seg(t, t30, t30 + 2.0)
    Z.humo_dentro(du, LXC, hk, t)
    Z.grietas(d, LXC + 20, 0.4 * seg(t, t10 + 0.8, t10 + 2.2) + 0.6 * seg(t, t30, t30 + 2.0), seed=6)
    Z.roots(d, 0.3 * seg(t, s3 + 2.6, s3 + 3.8) + 0.3 * seg(t, t10 + 1.4, t10 + 2.6) + 0.4 * seg(t, t30 + 0.4, t30 + 2.6), x0=RXC + 20)
    # ---------- sombras que trepan a las camas ----------
    fin_a = 1 - seg(t, tfin - 0.5, tfin)
    # izquierda: 1ª (noche 1) y 2ª (día 10) se quedan encima
    for i, (sx, t0, xb) in enumerate(((300, s1 + 0.1, 230), (420, t10 + 0.1, 150))):
        rise = seg(t, t0, t0 + 0.9); u = seg(t, t0 + 1.0, t0 + 1.8)
        if i == 0: rise = max(rise, 0.45 * seg(t, 1.5, 2.6))          # asoma desde la tierra durante el gancho
        al = 235 * fin_a
        scol = tuple(int(lerp(a_, b_, dawn)) for a_, b_ in zip(SOMBRA, SOMBRA_D))
        if t30 + 1.2 < t:   # día 30: se ha sentado; las sombras se le quedan en los hombros
            Z.sombra(do, lerp(xb, 95 + 75 * i, seg(t, t30 + 1.0, t30 + 1.8)), 0.4, al, t + i, y0=lerp(yl - 30, yl - 60 - 25 * i, seg(t, t30 + 1.0, t30 + 1.8)), col=scol)
        else:
            Z.sombra_trepa(do, sx, xb, yl - 30, u, rise, al, t, k=0.44, seed=i, col=scol)
    # derecha: suben y salen volando al sacudir
    sh1, sh2 = s3 + 0.9, t10 + 0.6           # momentos de la sacudida
    for i, (sx, t0, xb, tsh) in enumerate(((740, s1 + 0.5, 830, sh1), (660, t10 + 0.0, 860, sh2))):
        rise = seg(t, t0, t0 + 0.9); u = seg(t, t0 + 1.0, t0 + 1.8)
        if i == 0: rise = max(rise, 0.45 * seg(t, 2.0, 3.1))
        if t < tsh + 0.3:
            Z.sombra_trepa(do, sx, xb, yr - 30, u, rise, 235, t, k=0.44, seed=4 + i, col=SOMBRA)
        else:
            v = seg(t, tsh + 0.3, tsh + 1.0)
            Z.sombra(do, xb + 60 * v, 0.44 * (1 - 0.5 * v), 235 * (1 - v), t + i, y0=yr - 30 - 140 * v, col=SOMBRA)
            Z.chispas(d, xb + 60, yr - 140, t, tsh + 0.8, n=20, seed=11 + i)
    # ---------- IZQUIERDA: se tira sin mirar ----------
    walk_l = seg(t, s2 + 0.0, s2 + 0.6); lie_l = seg(t, s2 + 0.6, s2 + 1.3)
    sit_l = seg(t, t30 + 1.0, t30 + 1.8)
    if lie_l <= 0:
        xl = lerp(FL0, LB1 - 10, walk_l)
        figure(d, xl, Z.walk_pose(t * 7, amp=walk_l * (1 - walk_l) * 4) if 0 < walk_l < 1 else P["stand"])
    elif sit_l < 1:
        Z.tumbar(d, LB1 - 10, lie_l, yl, lado=-1, alpha=255 * (1 - sit_l))
        if lie_l > 0.8: Z.manta(d, 170, LB1 - 6, yl, alpha=255 * (1 - sit_l))
    if sit_l > 0:
        Z.mini_figure(d, 110, Z.SENTADO_CANSADO, k=0.92, y0=yl - 4, alpha=255 * sit_l)
        Z.manta(d, 170, LB1 - 6, yl + 2, alpha=255 * sit_l)
    # ---------- DERECHA: sacude la cama ----------
    xr_ = lerp(FR0, RB0 - 50, seg(t, s3 - 0.2, s3 + 0.3))
    shake = max(seg(t, s3 + 0.2, s3 + 0.5) * (1 - seg(t, s3 + 1.6, s3 + 1.9)), seg(t, t10 - 0.1, t10 + 0.2) * (1 - seg(t, t10 + 1.1, t10 + 1.4)))
    lie_r = seg(t, s3 + 2.4, s3 + 3.0) * (1 - seg(t, t10 - 0.4, t10 - 0.2)) + seg(t, t10 + 1.5, t10 + 2.0) * (1 - seg(t, t30 + 1.0, t30 + 1.6))
    up_r = seg(t, t30 + 1.0, t30 + 1.6)
    if lie_r <= 0.02:
        xr = xr_ if up_r <= 0 else lerp(RB0 - 40, 560, seg(t, t30 + 1.0, t30 + 1.8))
        pr = Z.lerp_pose(P["stand"], Z.SACUDE, shake)
        if up_r > 0: pr = Z.lerp_pose(P["stand"], P["joy"], seg(t, t30 + 1.8, t30 + 2.4) * (1 - seg(t, thad + 1.5, thad + 2.3)))
        figure(d, xr, pr)
        if shake > 0.05:
            Z.sabana(d, xr + 84, GY - 196, RB1 - 20, yr - 18, shake, t, alpha=255 * shake, col=(60, 110, 112))
            for tsh in (sh1, sh2): Z.polvo_sube(d, RB0 + 20, RB1 - 30, yr - 20, t, tsh, seed=int(tsh))
    else:
        Z.tumbar(d, RB0 + 15, lie_r, yr, lado=1)
        if lie_r > 0.8: Z.manta(d, RB0 + 20, RB1 - 120, yr, alpha=255 * seg(lie_r, 0.8, 1.0), col=(60, 110, 112))
    if s3 + 0.9 < t < t10 - 0.3:
        Z.bocadillo(d, 760, GY - 430, "BISMIKA RABBI", alpha=255 * seg(t, s3 + 0.9, s3 + 1.2) * (1 - seg(t, t10 - 0.7, t10 - 0.3)),
                    size=26, cola=-1, col=(170, 245, 238), borde=TEAL)
    zz = seg(t, s3 + 3.1, s3 + 3.5) * (1 - seg(t, t10 - 0.4, t10 - 0.1)) + seg(t, t10 + 2.1, t10 + 2.5) * (1 - seg(t, t30 + 0.8, t30 + 1.1))
    if zz > 0: Z.zzz(d, 920, yr - 90, t, alpha=220 * zz)
    if t > t30: g.ellipse([560 - 200, GY - 430, 560 + 200, GY + 30], fill=(80, 230, 225, int(70 * dawn)))
    # ---------- TEXTOS ----------
    la = 255 * (1 - seg(t, thad - 0.4, thad))
    if la > 0: Z.labels(d, t, la, "SE TIRA", "LA SACUDE", t10, t30, 46, lx=LXC + 10, rx=RXC - 40)
    Z.subs(d, t, [(-0.4, s1 - 0.15, "¿POR QUÉ SACUDE LA CAMA?"), (s1, s2 - 0.1, "MIENTRAS NO ESTÁS… ALGO SE SUBE"),
                  (s2, s3 - 0.1, "UNO SE TIRA SIN MIRAR"), (s3, t10 - 0.1, "EL OTRO LA SACUDE Y NOMBRA A ALLAH"),
                  (t30, thad - 0.1, "UNO AMANECE AGOTADO. EL OTRO, LIGERO")])
    Z.pregunta(d, t, tq, t30, "¿QUIÉN DUERME SOLO?")
    Z.fuente(d, t, thad, tfin, ["«QUE SACUDA SU CAMA:", "NO SABE QUÉ HA VENIDO", "A ELLA DESPUÉS DE ÉL»"], "SAHIH AL-BUJARI 6320")
    Z.final(d, t, tfin, "SACÚDELA.", "Y NOMBRA A ALLAH.", task, "¿TÚ LA SACUDES?", "ESCRIBE «DESDE HOY»")
    return Z.finish(base, fg, glow, bright, over=over, under=under)

if len(sys.argv) > 2: Z.fotogramas(frame, sys.argv[2:], TMP)
else: Z.render(frame, DUR, TMP + ".wav", OUT); print("OK", OUT)
