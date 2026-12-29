# Piezas reutilizables del estilo Noche (importables sin efectos secundarios).
# Uso típico en un script de historia:
#   sys.path.insert(0, "historias-islam/plantilla/noche"); import piezas as Z; from noche import ...
#   starts, dur = Z.voz(lineas, pausas, "voz.wav", sfx=[...], guion="x.guion.json")
#   Z.render(frame_fn, dur, "voz.wav", "salida.mp4")   |   Z.fotogramas(frame_fn, [0, 5, 12], "pref")
import json, math, os, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import noche as N
from noche import S, W, H, GY, LX, RX, CREAM, GOLD, seg, lerp, P, star8, canopy, spaced

FPS = N.FPS
KOKORO_DIR = os.environ.get("KOKORO_DIR", "/home/claude/kok")
SHADOW = (66, 60, 82)

# ---------------- base y composición ----------------
def base_frame(t, bright):
    base = N.BG0 * (1 - bright) + N.BG1 * bright
    fg = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(fg)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    for x, y, r, ph in N.STARS:
        a = int((150 + 100 * math.sin(t * 2 + ph)) * (1 - 0.8 * bright * (y / GY)))
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(240, 240, 235, max(0, a)))
    star8(d, W / 2, 190, 56, t * 0.15)
    g.ellipse([W / 2 - 70, 120, W / 2 + 70, 260], fill=(60, 220, 220, 120))
    d.line([(0, GY * S), (W * S, GY * S)], fill=(225, 225, 220, 230), width=3 * S)
    return base, fg, d, glow, g

def new_layer():
    """Capa extra SIN halo turquesa (para sombras, niebla oscura...). Se pasa a finish(..., over=)."""
    lay = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); return lay, ImageDraw.Draw(lay)

def finish(base, fg, glow, bright, over=None, under=None):
    out = base.copy()
    if under is not None:                        # debajo de todo (sin halo)
        u = np.asarray(under.resize((W, H), Image.BILINEAR)).astype(np.float32); ua = u[..., 3:4] / 255
        out = out * (1 - ua) + u[..., :3] * ua
    fg1 = fg.resize((W, H), Image.LANCZOS)
    a = np.asarray(fg1)[..., 3].astype(np.float32)
    halo = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
    halo = np.asarray(halo).astype(np.float32)[..., None] / 255 * np.array([90, 200, 200]) * (0.35 + 0.4 * bright)
    gl = glow.filter(ImageFilter.GaussianBlur(28)); ga = np.asarray(gl).astype(np.float32)
    out = out + halo + ga[..., :3] * (ga[..., 3:4] / 255)
    f = np.asarray(fg1).astype(np.float32); fa = f[..., 3:4] / 255
    out = out * (1 - fa) + f[..., :3] * fa
    if over is not None:
        o = np.asarray(over.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))).astype(np.float32); oa = o[..., 3:4] / 255
        out = out * (1 - oa) + o[..., :3] * oa
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------- textos ----------------
def fit(text, size, maxw=800, track=0.32):
    """Reduce el tamaño para que el texto quepa en maxw px (zona segura)."""
    n = len(text)
    while size > 20 and (n * 0.602 * size + (n - 1) * track * size) > maxw: size -= 1
    return size

def labels(d, t, la, l1, l2, t10, t30, size=46, lx=LX, rx=RX, days=("DÍA 1", "DÍA 10", "DÍA 30")):
    s = min(fit(l1, size, 420), fit(l2, size, 2 * (930 - rx) - 10))
    spaced(d, l1, lx, 330, s, la); spaced(d, l2, rx, 330, s, la)
    day = days[0] if t < t10 else (days[1] if t < t30 else days[2])
    pulse = 1 + 0.25 * max(0, 1 - abs(t - t10) * 3) + 0.25 * max(0, 1 - abs(t - t30) * 3)
    for x_ in (lx, rx): spaced(d, day, x_, 400, int(38 * pulse), la * 0.8, col=(200, 225, 222))

def subs(d, t, lst, y=540):
    for a, b, txt in lst:
        al = 255 * seg(t, a, a + 0.3) * (1 - seg(t, b - 0.3, b))
        if al > 0: spaced(d, txt, W / 2, y, fit(txt, 40, 760, 0.22), al, bold=False, track=0.22, col=(190, 225, 222))

def pregunta(d, t, a, b, txt):
    if a <= t < b:
        al = 255 * seg(t, a, a + 0.3) * (1 - seg(t, b - 0.3, b)); sc = 1 + 0.05 * math.sin((t - a) * 6)
        spaced(d, txt, W / 2, 560, int(fit(txt, 52, 760) * sc), al)

def fuente(d, t, a, b, lineas, ref, ref_t=2.6):
    if a <= t < b:
        al = 255 * seg(t, a, a + 0.5) * (1 - seg(t, b - 0.4, b))
        s = min(fit(l, 50, 760) for l in lineas)
        for i, ln in enumerate(lineas):
            spaced(d, ln, W / 2, 330 + 70 * i, s, al * seg(t, a + 0.7 * i, a + 0.7 * i + 0.5))
        spaced(d, ref, W / 2, 330 + 70 * len(lineas) + 20, 32, al * 0.85 * seg(t, a + ref_t, a + ref_t + 0.5), bold=False, col=(190, 225, 222))

def final(d, t, a, l1, l2, ask_t, ask1, ask2):
    if t >= a:
        al = 255 * seg(t, a, a + 0.4)
        spaced(d, l1, W / 2, 360, fit(l1, 62, 760), al); spaced(d, l2, W / 2, 440, fit(l2, 50, 760), al * seg(t, a + 0.5, a + 0.9))
    if t >= ask_t:
        al = 255 * seg(t, ask_t, ask_t + 0.4)
        s = min(fit(ask1, 40, 760, 0.22), fit(ask2, 40, 760, 0.22))
        spaced(d, ask1, W / 2, 540, s, al, bold=False, track=0.22, col=(190, 235, 230))
        spaced(d, ask2, W / 2, 595, s, al, bold=False, track=0.22, col=(190, 235, 230))
        spaced(d, "COMENTA ↓", W / 2, 655, 34, al * (0.6 + 0.4 * math.sin(t * 5)), track=0.25, col=(120, 230, 225))

# ---------------- objetos ----------------
def roots(d, rg, x0=880, col=CREAM):
    dx = x0 - 880
    if rg > 0: d.ellipse([(x0 - 16) * S, (GY + 10) * S, (x0 + 16) * S, (GY + 28) * S], fill=col + (255,))
    for a, b, c, e, tb, w_ in N.ROOTS:
        if rg > tb:
            k = min(1, (rg - tb) / 0.06)
            d.line([((a + dx) * S, b * S), ((lerp(a, c, k) + dx) * S, lerp(b, e, k) * S)], fill=col + (235,), width=int(w_ * S))

def grietas(d, x, cr, seed=5, col=(150, 50, 45)):
    if cr <= 0: return
    rnd = random.Random(seed)
    for j in range(5):
        px, py = x + rnd.uniform(-40, 40), GY + 4
        pts = [(px, py)]
        for _ in range(int(1 + 6 * cr)):
            px += rnd.uniform(-40, 40); py += rnd.uniform(25, 60); pts.append((px, py))
        d.line([(a * S, b * S) for a, b in pts], fill=col + (230,), width=4 * S)

def walk_pose(ph, amp=1.0, lift=0.0):
    """Pose de caminar (ph en radianes). lift levanta el pie adelantado (para pasar por encima de algo)."""
    s, c = math.sin(ph) * amp, math.cos(ph) * amp
    p = dict(P["stand"])
    p["lk"] = (-4 + 22 * s, -66); p["lf"] = (-6 + 46 * s, -max(0, 22 * c) - lift * max(0, s))
    p["rk"] = (4 - 22 * s, -66); p["rf"] = (6 - 46 * s, -max(0, -22 * c) - lift * max(0, -s))
    p["lh"] = (-10 - 40 * s, -150); p["rh"] = (10 + 40 * s, -150)
    p["le"] = (-10 - 22 * s, -210); p["re"] = (10 + 22 * s, -210)
    return p

def mini_figure(d, x, p, k=0.5, rot=0.0, col=CREAM, alpha=255, y0=GY):
    """Figura de palitos a escala k, girada rot rad alrededor de los pies (para gente pequeña, caídas...)."""
    c = col + (int(alpha),); cr, sr = math.cos(rot), math.sin(rot)
    def q(j):
        px, py = p[j][0] * k, p[j][1] * k
        return ((x + px * cr - py * sr) * S, (y0 + px * sr + py * cr) * S)
    w = max(3, 13 * k) * S
    for a, b in [("neck", "hip"), ("neck", "le"), ("le", "lh"), ("neck", "re"), ("re", "rh"), ("hip", "lk"), ("lk", "lf"), ("hip", "rk"), ("rk", "rf")]:
        d.line([q(a), q(b)], fill=c, width=int(w))
        for pt in (q(a), q(b)): d.ellipse([pt[0] - w / 2, pt[1] - w / 2, pt[0] + w / 2, pt[1] + w / 2], fill=c)
    hx, hy = q("head"); r = 34 * k * S
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=c)

def casa(d, x0, x1, wall_h=390, roof_h=150, door=None, door_open=0.0, col=CREAM, alpha=255):
    """Casa de líneas. door=('l'|'r', alto). door_open 0..1 abre la puerta hacia fuera."""
    c = col + (int(alpha),); w = 6 * S; top = GY - wall_h; cx = (x0 + x1) / 2
    d.line([((x0 - 25) * S, top * S), (cx * S, (top - roof_h) * S), ((x1 + 25) * S, top * S)], fill=c, width=w, joint="curve")
    d.line([((x0 - 25) * S, top * S), ((x1 + 25) * S, top * S)], fill=c, width=w)
    for xs, side in ((x0, "l"), (x1, "r")):
        if door and door[0] == side:
            dh = door[1]
            d.line([(xs * S, top * S), (xs * S, (GY - dh) * S)], fill=c, width=w)
            d.line([((xs - 4) * S, (GY - dh) * S), ((xs + 4) * S, (GY - dh) * S)], fill=c, width=w)
            sg = 1 if side == "r" else -1                     # hoja de la puerta
            ang = door_open * 1.25
            ex = xs + sg * math.sin(ang) * 70; ey_off = math.cos(ang) * 0
            d.line([(xs * S, GY * S), (ex * S, GY * S)], fill=c, width=int(3 * S)) if door_open > 0.05 else None
            pts = [(xs, GY - dh), (ex, GY - dh + 14 * door_open), (ex, GY - 2), (xs, GY - 2)]
            if door_open > 0.05:
                d.polygon([(a * S, b * S) for a, b in pts], outline=c, width=int(4 * S))
            else:
                d.line([(xs * S, (GY - dh) * S), (xs * S, GY * S)], fill=c, width=w)
                d.ellipse([(xs - sg * 18 - 6) * S, (GY - dh / 2 - 6) * S, (xs - sg * 18 + 6) * S, (GY - dh / 2 + 6) * S], fill=c)
        else:
            d.line([(xs * S, top * S), (xs * S, GY * S)], fill=c, width=w)

def mesa(d, cx, half=70, h=120, col=CREAM, alpha=255):
    c = col + (int(alpha),)
    d.line([((cx - half) * S, (GY - h) * S), ((cx + half) * S, (GY - h) * S)], fill=c, width=8 * S)
    for sx in (-1, 1): d.line([((cx + sx * (half - 14)) * S, (GY - h) * S), ((cx + sx * (half - 22)) * S, GY * S)], fill=c, width=6 * S)

def plato(d, g, cx, nivel, h=120, gris=0.0, vapor=0.0, t=0.0, luz=0.0):
    """Plato con comida (nivel 0..1). gris apaga la comida; vapor y luz para el plato bendecido."""
    y = GY - h - 4
    food = tuple(int(lerp(a, b, gris)) for a, b in zip(GOLD, (95, 92, 96)))
    if nivel > 0.02:
        r = 42 * (0.35 + 0.65 * nivel); hh = 40 * nivel
        d.chord([(cx - r) * S, (y - hh) * S, (cx + r) * S, (y + hh) * S], 180, 360, fill=food + (255,))
    d.ellipse([(cx - 52) * S, (y - 9) * S, (cx + 52) * S, (y + 7) * S], fill=CREAM + (255,))
    for i in range(3):
        if vapor <= 0: break
        ph = (t * 0.6 + i / 3) % 1
        xs = cx - 22 + i * 22; ys = y - 46 - ph * 90
        pts = [((xs + 9 * math.sin(ph * 9 + k_ * 0.8)) * S, (ys - k_ * 8) * S) for k_ in range(5)]
        d.line(pts, fill=CREAM + (int(170 * vapor * (1 - ph)),), width=4 * S)
    if luz > 0:
        g.ellipse([cx - 80, y - 90, cx + 80, y + 40], fill=(250, 220, 140, int(140 * luz)))

def sombra(d, x, k, alpha, t, reach=0.0, col=SHADOW, y0=GY):
    """Silueta de humo oscura (lo que no se ve). Dibujar en una capa de new_layer(). reach 0..1 estira el brazo a la izquierda."""
    if alpha <= 0 or k <= 0: return
    rnd = random.Random(11)
    a = int(alpha)
    blobs = [(0, -60, 70, 60), (-6, -150, 58, 70), (-14, -235, 42, 42), (10, -30, 80, 34)]
    for bx, by, rx, ry in blobs:
        jx = 4 * math.sin(t * 3 + by); jy = 3 * math.cos(t * 2.3 + bx)
        d.ellipse([(x + (bx + jx - rx) * k) * S, (y0 + (by + jy - ry) * k) * S, (x + (bx + jx + rx) * k) * S, (y0 + (by + jy + ry) * k) * S], fill=col + (a,))
    for i in range(7):                                   # humo que sube
        ph = (t * 0.5 + i / 7) % 1
        px = x + (rnd.uniform(-40, 40) + 14 * math.sin(t * 2 + i)) * k; py = y0 + (-260 - ph * 120) * k
        r = (16 + 10 * ph) * k
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=col + (int(a * 0.7 * (1 - ph)),))
    if reach > 0:
        hx = x - (40 + 70 * reach) * k; hy = y0 - (150 - 30 * reach) * k
        d.line([((x - 20 * k) * S, (y0 - 170 * k) * S), (hx * S, hy * S)], fill=col + (a,), width=int(22 * k * S))
        d.ellipse([(hx - 14 * k) * S, (hy - 14 * k) * S, (hx + 14 * k) * S, (hy + 14 * k) * S], fill=col + (a,))

def rama(d, cx, y, ang=0.0, alpha=255, k=1.0, col=CREAM):
    """Rama con espinas (unos 170 px), centrada en (cx, y) y girada ang rad."""
    c = col + (int(alpha),); ca, sa = math.cos(ang), math.sin(ang)
    def tr(px, py): return ((cx + (px * ca - py * sa) * k) * S, (y + (px * sa + py * ca) * k) * S)
    d.line([tr(-85, 0), tr(-30, -4), tr(20, 2), tr(85, -6)], fill=c, width=int(9 * k * S), joint="curve")
    d.line([tr(10, 0), tr(45, -30), tr(60, -42)], fill=c, width=int(6 * k * S))
    d.line([tr(-40, -2), tr(-62, -30)], fill=c, width=int(5 * k * S))
    th = (200, 70, 60, int(alpha))
    for px, sg in [(-70, -1), (-50, 1), (-20, -1), (0, 1), (30, -1), (55, 1), (75, -1), (40, -1)]:
        d.polygon([tr(px - 6, 0), tr(px + 6, 0), tr(px, sg * 22)], fill=th)
    d.ellipse([tr(56, -50)[0] - 10 * S, tr(56, -50)[1] - 6 * S, tr(56, -50)[0] + 10 * S, tr(56, -50)[1] + 6 * S], fill=c)

def gota(d, g, x, y, r=9, col=(140, 245, 238), alpha=255):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=col + (int(alpha),))
    g.ellipse([x - 26, y - 26, x + 26, y + 26], fill=col + (int(120 * alpha / 255),))

def anillos(d, x, y, t, t0, dur, col=(120, 230, 225), rmax=160):
    if t0 <= t < t0 + dur:
        for k_ in range(2):
            ph = ((t - t0) * 0.8 + k_ * 0.5) % 1; r = 40 + rmax * ph
            d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], outline=col + (int(200 * (1 - ph)),), width=3 * S)

# ---------------- voz y render ----------------
def voz(lines, pausas, wav, sfx_fn=None, guion=None, t0=0.3, speed=1.0):
    """Genera la voz em_alex con pausas; devuelve (starts, dur). Escribe también un guion.json compatible con audio.py."""
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(KOKORO_DIR, "voices-v1.0.bin"))
    sr = 24000; clips = []
    for ln in lines:
        a, sr = k.create(ln, voice="em_alex", speed=speed, lang="es")
        idx = np.where(np.abs(a) > 0.01)[0]; clips.append(a[max(0, idx[0] - 240): idx[-1] + 480])
    starts, t = [], t0
    for c, p in zip(clips, pausas): starts.append(round(t, 2)); t += len(c) / sr + p
    dur = round(t + 0.6, 2)
    out = np.zeros(int(sr * dur), np.float32)
    for c, s in zip(clips, starts): out[int(s * sr): int(s * sr) + len(c)] += c
    sfx = sfx_fn(starts) if sfx_fn else []
    for s_ in sfx:
        n = int(s_["dur"] * sr); x = np.arange(n) / sr; f = s_["f"]; v = s_["v"]
        w = v * np.sin(2 * np.pi * f * x) * np.exp(-x * 3.5) + v * 0.4 * np.sin(4 * np.pi * f * x) * np.exp(-x * 5)
        i = int(s_["t"] * sr); out[i:i + n] += w[:len(out) - i]
    sf.write(wav, np.clip(out, -1, 1), sr)
    ends = [round(s + len(c) / sr, 2) for s, c in zip(starts, clips)]
    if guion:
        json.dump(dict(lines=lines, starts=starts, ends=ends, duration=dur, sfx=sfx), open(guion, "w"), ensure_ascii=False, indent=1)
    return starts, ends, dur

def _render_part(args):
    frame_fn, i0, i1, path = args
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(frame_fn(i / FPS).tobytes())
    p.stdin.close(); p.wait(); return path

def render(frame_fn, dur, wav, out, workers=None):
    """Renderiza en paralelo por tramos (fork), une los tramos y añade la voz (AAC 128k)."""
    import multiprocessing as mp
    n = int(dur * FPS); workers = workers or max(1, os.cpu_count() or 1)
    cuts = [round(n * k / workers) for k in range(workers + 1)]
    parts = [(frame_fn, cuts[k], cuts[k + 1], f"{out}.part{k}.mp4") for k in range(workers)]
    with mp.get_context("fork").Pool(workers) as pool: paths = pool.map(_render_part, parts)
    lst = out + ".txt"; open(lst, "w").write("".join(f"file '{os.path.abspath(q)}'\n" for q in paths))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "128k", "-shortest", out], check=True)
    for q in paths + [lst]: os.remove(q)

def fotogramas(frame_fn, ts, pref):
    for tt in ts: Image.fromarray(frame_fn(float(tt))).save(f"{pref}_{tt}.png")

def flor(d, fx, h, col=(255, 245, 230)):
    """Flor que crece desde el suelo hasta altura h."""
    if h <= 2: return
    d.line([(fx * S, GY * S), (fx * S, (GY - h) * S)], fill=(150, 230, 170, 255), width=4 * S)
    for a in range(5):
        ang = a * 2 * math.pi / 5
        d.ellipse([(fx + 11 * math.cos(ang) - 8) * S, (GY - h + 11 * math.sin(ang) - 8) * S, (fx + 11 * math.cos(ang) + 8) * S, (GY - h + 11 * math.sin(ang) + 8) * S], fill=col + (255,))
    d.ellipse([(fx - 6) * S, (GY - h - 6) * S, (fx + 6) * S, (GY - h + 6) * S], fill=GOLD + (255,))

def camino_luz(d, g, x0, x1, k, col=(130, 240, 232)):
    """La línea del suelo se vuelve de luz de x0 a x1 (k 0..1)."""
    if k <= 0: return
    xe = lerp(x0, x1, k)
    d.line([(x0 * S, GY * S), (xe * S, GY * S)], fill=col + (255,), width=6 * S)
    g.rectangle([x0, GY - 14, xe, GY + 14], fill=col + (170,))

# ---------------- piezas del 15 nov 2026 (ballena, mar, nube, dua que sube, montaña de bloques, postración) ----------------

def spline(pts, n=10):
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(n):
            u = k / n; u2, u3 = u * u, u * u * u
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u3) for j in (0, 1)))
    out.append(pts[-1]); return out

def ballena(d, cx, cy, k, boca, alpha, t):
    """Ballena de líneas (mira a la izquierda). boca 0..1 abre la mandíbula."""
    if alpha <= 0: return
    c = CREAM + (int(alpha),); sw = 5 * S
    wob = 6 * math.sin(t * 1.6)
    top = [(-215, -5), (-170, -70), (-60, -105), (80, -92), (190, -48), (250, -16 + wob * 0.3)]
    tail = [(250, -16 + wob * 0.3), (300, -78 + wob), (292, -14), (318, 40 + wob), (250, 14)]
    bot = [(250, 14), (170, 52), (40, 82), (-110, 70), (-185, 38), (-215, 18 + 36 * boca)]
    q = lambda pts: [((cx + x * k) * S, (cy + y * k) * S) for x, y in pts]
    body = spline(top) + spline(bot)
    d.polygon(q(body), fill=(14, 30, 40, int(alpha * 0.92)))
    d.line(q(spline(top)), fill=c, width=sw, joint="curve"); d.line(q(spline(bot)), fill=c, width=sw, joint="curve")
    d.line(q(tail), fill=c, width=sw, joint="curve")
    d.line(q([(-215, -5), (-150, 8 + 10 * boca)]), fill=c, width=int(3 * S))          # línea de la boca
    ex, ey = cx - 150 * k, cy - 40 * k
    d.ellipse([(ex - 7) * S, (ey - 7) * S, (ex + 7) * S, (ey + 7) * S], fill=c)
    for i in range(3):                                                              # surcos de la tripa
        x0 = -120 + i * 30
        d.line(q([(x0, 52 - i * 2), (x0 + 60, 66 - i * 3)]), fill=CREAM + (int(alpha * 0.5),), width=int(2 * S))

def mar(d, t, k, x0=0):
    """Olas debajo del suelo (k 0..1 las va dibujando)."""
    if k <= 0: return
    for i in range(8):
        y = GY + 45 + i * 58; a = int(110 * k * (1 - i * 0.07))
        pts = [((x0 + x) * S, (y + 7 * math.sin(x / 70 + t * 1.3 + i)) * S) for x in range(0, int((W - x0) * min(1, k * 1.4 - i * 0.05)) + 1, 12)]
        if len(pts) > 1: d.line(pts, fill=(90, 210, 210, a), width=2 * S)

def nube(d, cx, cy, alpha, t, lluvia=1.0, col=(78, 82, 98)):
    """Nube oscura con lluvia (dibujar en una capa sin halo)."""
    if alpha <= 0: return
    for bx, by, r in [(-70, 10, 48), (-20, -22, 62), (45, -8, 54), (85, 16, 40), (0, 20, 50)]:
        d.ellipse([(cx + bx - r) * S, (cy + by - r) * S, (cx + bx + r) * S, (cy + by + r) * S], fill=col + (int(alpha),))
    for i in range(10):
        ph = (t * 1.4 + i * 0.37) % 1; x = cx - 90 + i * 20; y = cy + 50 + ph * 190
        d.line([(x * S, y * S), ((x - 5) * S, (y + 22) * S)], fill=(150, 160, 180, int(alpha * lluvia * (1 - ph))), width=2 * S)

def orbe(d, g, t, t0, dur, x0, y0, x1, y1):
    """Luz de la dua que sube de (x0, y0) a (x1, y1) dejando una estela."""
    if t < t0: return None
    k = seg(t, t0, t0 + dur)
    def pos(u): return lerp(x0, x1, u) + 60 * math.sin(u * 7), lerp(y0, y1, u)
    if k < 1:
        for j in range(24):
            u = max(0.0, k - j * 0.012)
            px, py = pos(u); r = 12 * (1 - j / 24) + 2
            d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=(170, 250, 245, int(240 * (1 - j / 24))))
        px, py = pos(k); g.ellipse([px - 60, py - 60, px + 60, py + 60], fill=(120, 245, 238, 200))
    return k

def bloque(d, g, x, y, k, col, alpha, glow_col=None, crack=0.0, BW=50, BH=36):
    """Bloque de una montaña de buenas obras (k escala de aparición, crack 0..1 grieta)."""
    if k <= 0 or alpha <= 0: return
    w, h = BW * k / 2, BH * k / 2
    d.rounded_rectangle([(x - w) * S, (y - h) * S, (x + w) * S, (y + h) * S], radius=5 * S, fill=col + (int(alpha),))
    if crack > 0:
        d.line([((x - 8) * S, (y - h) * S), ((x + 2) * S, (y - 2) * S), ((x - 4) * S, (y + h * crack) * S)], fill=(40, 40, 46, int(alpha)), width=2 * S)
    if glow_col: g.ellipse([x - 30, y - 26, x + 30, y + 26], fill=glow_col + (int(90 * alpha / 255),))

# Postración (mira a la derecha; para mirar a la izquierda, cambia el signo de x).
SUJUD = dict(head=(136, -34), neck=(100, -62), hip=(-10, -120), le=(110, -30), lh=(90, -6), re=(116, -32), rh=(96, -6),
             lk=(0, -8), lf=(-80, -6), rk=(8, -8), rf=(-72, -6))
def a_sujud(k, izquierda=True):
    sg = -1 if izquierda else 1
    return {j: (lerp(P["stand"][j][0], sg * SUJUD[j][0], k), lerp(P["stand"][j][1], SUJUD[j][1], k)) for j in SUJUD}
PHONE = dict(P["stand"]); PHONE.update(re=(34, -200), rh=(30, -262), head=(-4, -298))   # mira el móvil (pantalla en (x+34, GY-272))

# ---------------- piezas del 16 nov 2026 (puerta, cúpula de luz, planta, cesta, fruta, nube de luz, pobre) ----------------

def puerta(d, x, open_k=0.0, h=230, w=104, col=CREAM, alpha=255, lado=1):
    """Marco de puerta de pie sobre el suelo, centrado en x. open_k 0..1 abre la hoja hacia el lado (1 derecha, -1 izquierda)."""
    c = col + (int(alpha),); lw = 6 * S
    x0, x1, top = x - w / 2, x + w / 2, GY - h
    d.line([(x0 * S, GY * S), (x0 * S, top * S), (x1 * S, top * S), (x1 * S, GY * S)], fill=c, width=lw, joint="curve")
    d.rectangle([x0 * S, top * S, x1 * S, GY * S], fill=(250, 215, 140, int(alpha * 0.25 * open_k)))   # luz de dentro
    hinge = x1 if lado > 0 else x0
    leaf = hinge - lado * w * math.cos(open_k * 1.3)           # la hoja se estrecha al abrirse
    skew = 16 * open_k
    pts = [(hinge, top), (leaf, top - skew * 0.5), (leaf, GY + skew * 0.3), (hinge, GY)]
    d.polygon([(a * S, b * S) for a, b in pts], fill=(18, 22, 28, int(alpha)), outline=c, width=int(4 * S))
    kx = lerp(hinge, leaf, 0.82)
    d.ellipse([(kx - 6) * S, (GY - h / 2 - 6) * S, (kx + 6) * S, (GY - h / 2 + 6) * S], fill=c)

def cupula(d, g, x, k, t, r=210, col=(130, 240, 232), ry=1.25):
    """Cúpula de luz protectora alrededor de una figura (k 0..1 la levanta)."""
    if k <= 0: return
    rr = r * (0.6 + 0.4 * k); a = int(200 * k)
    for i in range(3):
        ri = rr - i * 10 + 4 * math.sin(t * 3 + i)
        d.arc([(x - ri) * S, (GY - ri * ry) * S, (x + ri) * S, (GY + ri * ry) * S], 180, 360, fill=col + (int(a * (1 - 0.3 * i)),), width=int((4 - i) * S))
    g.ellipse([x - rr, GY - rr * ry, x + rr, GY + 30], fill=col + (int(55 * k),))
    for i in range(10):                                  # chispas que recorren la cúpula
        ang = math.pi + (t * 0.7 + i / 10) % 1 * math.pi
        px, py = x + rr * math.cos(ang), GY + rr * ry * math.sin(ang)
        d.ellipse([(px - 4) * S, (py - 4) * S, (px + 4) * S, (py + 4) * S], fill=(220, 255, 250, int(a * 0.9)))

def planta(d, g, x, h, vida=1.0, seca=0.0, t=0.0, luz=0.0):
    """Planta del huerto: tallo con hojas. vida 0..1 (tamaño), seca 0..1 (gris y caída), luz 0..1 (verde turquesa con brillo)."""
    if h <= 2 or vida <= 0: return
    hh = h * vida * (1 - 0.35 * seca)
    verde = tuple(int(lerp(a, b, luz)) for a, b in zip(CREAM, (150, 245, 200)))
    col = tuple(int(lerp(a, b, seca)) for a, b in zip(verde, (110, 100, 92)))
    c = col + (255,)
    sway = 4 * math.sin(t * 1.8 + x * 0.05) * (1 - seca)
    bend = 40 * seca                                     # la punta se cae cuando está seca
    pts = [(x, GY), (x + sway * 0.5, GY - hh * 0.5), (x + sway + bend * 0.6, GY - hh * 0.9), (x + sway + bend, GY - hh + bend * 0.8)]
    d.line([(a * S, b * S) for a, b in pts], fill=c, width=int(5 * S), joint="curve")
    for j, fy in enumerate((0.35, 0.6, 0.82)):
        sg = -1 if j % 2 else 1
        bx, by = x + sway * fy, GY - hh * fy
        lx, ly = bx + sg * 30 * vida, by - 14 * vida + 22 * seca
        d.polygon([(bx * S, by * S), ((bx + sg * 12) * S, (ly - 10) * S), (lx * S, ly * S), ((bx + sg * 14) * S, (by + 4) * S)], fill=c)
    if luz > 0: g.ellipse([x - 40, GY - hh - 30, x + 40, GY + 10], fill=(120, 240, 210, int(110 * luz)))

def fruta(d, g, x, y, r=13, alpha=255, glow=True):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=GOLD + (int(alpha),))
    d.line([(x * S, (y - r) * S), ((x + 3) * S, (y - r - 7) * S)], fill=CREAM + (int(alpha),), width=2 * S)
    if glow: g.ellipse([x - 24, y - 24, x + 24, y + 24], fill=(250, 220, 140, int(90 * alpha / 255)))

def cesta(d, g, x, n, alpha=255, gris=0.0, w=96, h=62):
    """Cesta de mimbre con n frutas apiladas encima. gris 0..1 apaga la fruta."""
    c = CREAM + (int(alpha),)
    d.polygon([((x - w / 2) * S, (GY - h) * S), ((x + w / 2) * S, (GY - h) * S), ((x + w / 2 - 12) * S, GY * S), ((x - w / 2 + 12) * S, GY * S)], fill=(40, 36, 30, int(alpha)), outline=c, width=int(4 * S))
    for k in range(1, 3): d.line([((x - w / 2 + 6 * k) * S, (GY - h + 20 * k) * S), ((x + w / 2 - 6 * k) * S, (GY - h + 20 * k) * S)], fill=c, width=int(2 * S))
    fc = tuple(int(lerp(a, b, gris)) for a, b in zip(GOLD, (100, 96, 92)))
    i = 0
    for row, cnt in enumerate((4, 3, 2, 1)):
        for k in range(cnt):
            if i >= n: return
            fx = x + (k - (cnt - 1) / 2) * 24; fy = GY - h - 10 - row * 19
            d.ellipse([(fx - 12) * S, (fy - 12) * S, (fx + 12) * S, (fy + 12) * S], fill=fc + (int(alpha),))
            i += 1

def nube_luz(d, g, cx, cy, alpha, t, lluvia=0.0, ancho=1.0):
    """Nube blanca luminosa (la nube buena). lluvia 0..1 deja caer gotas turquesa hasta el suelo."""
    if alpha <= 0: return
    for bx, by, r in [(-80, 12, 50), (-26, -24, 66), (44, -10, 58), (96, 16, 44), (8, 22, 54)]:
        bx *= ancho
        d.ellipse([(cx + bx - r) * S, (cy + by - r) * S, (cx + bx + r) * S, (cy + by + r) * S], fill=(236, 240, 236, int(alpha)))
    g.ellipse([cx - 170 * ancho, cy - 110, cx + 170 * ancho, cy + 90], fill=(200, 250, 245, int(90 * alpha / 255)))
    if lluvia > 0:
        span = GY - (cy + 60)
        for i in range(16):
            ph = (t * 1.1 + i * 0.29) % 1; x = cx - 110 * ancho + i * 14.5 * ancho; y = cy + 60 + ph * span
            d.line([(x * S, y * S), ((x - 3) * S, (y + 26) * S)], fill=(150, 245, 238, int(230 * lluvia * (1 - 0.5 * ph))), width=3 * S)

# ---------------- piezas del 17 nov 2026 (cama, tumbarse, farol guardián, haz de luz, luna, zzz, móvil, nieve, raíces escaladas, semilla, pose de frío) ----------------

def cama(d, x0, x1, h=64, col=CREAM, alpha=255, almohada="l"):
    """Cama baja de líneas sobre el suelo (colchón de x0 a x1, altura h). Devuelve la y del colchón."""
    c = col + (int(alpha),); top = GY - h
    d.rounded_rectangle([x0 * S, top * S, x1 * S, (top + 26) * S], radius=10 * S, fill=(24, 30, 38, int(alpha)), outline=c, width=int(4 * S))
    for xs in (x0 + 12, x1 - 12): d.line([(xs * S, (top + 26) * S), (xs * S, GY * S)], fill=c, width=int(6 * S))
    hx = x0 + 10 if almohada == "l" else x1 - 80
    d.rounded_rectangle([hx * S, (top - 16) * S, (hx + 70) * S, (top + 4) * S], radius=9 * S, fill=c)
    return top

def tumbar(d, xpie, k, y_cama, lado=-1, escala=0.92, col=CREAM, alpha=255, pose=None):
    """Figura que pasa de estar de pie (k=0) a tumbada en la cama (k=1). lado -1: cabeza a la izquierda; 1: a la derecha."""
    p = pose or P["stand"]
    mini_figure(d, xpie, p, k=lerp(1.0, escala, k), rot=lado * (math.pi / 2) * k * 0.97, col=col, alpha=alpha, y0=lerp(GY, y_cama - 4, k))

def manta(d, x0, x1, y_cama, alpha=255, col=(70, 84, 98)):
    """Manta sobre la figura tumbada (de x0 a x1)."""
    d.rounded_rectangle([x0 * S, (y_cama - 24) * S, x1 * S, (y_cama + 6) * S], radius=12 * S, fill=col + (int(alpha),), outline=CREAM + (int(alpha * 0.8),), width=int(3 * S))

def farol(d, g, x, y, k, t, col=GOLD):
    """Farol árabe que cuelga del cielo (k 0..1 aparece y brilla)."""
    if k <= 0: return
    a = int(255 * k); c = CREAM + (a,)
    d.line([(x * S, (y - 84) * S), (x * S, (y - 46) * S)], fill=CREAM + (int(a * 0.6),), width=int(2 * S))
    d.polygon([((x - 22) * S, (y - 46) * S), ((x + 22) * S, (y - 46) * S), (x * S, (y - 72) * S)], fill=c)
    body = [(x - 30, y - 40), (x + 30, y - 40), (x + 38, y), (x + 30, y + 40), (x - 30, y + 40), (x - 38, y)]
    d.polygon([(a_ * S, b_ * S) for a_, b_ in body], fill=col + (int(a * (0.75 + 0.25 * math.sin(t * 4))),), outline=c, width=int(4 * S))
    for xx in (x - 12, x + 12): d.line([(xx * S, (y - 40) * S), (xx * S, (y + 40) * S)], fill=(120, 90, 40, a), width=int(2 * S))
    d.polygon([((x - 20) * S, (y + 40) * S), ((x + 20) * S, (y + 40) * S), (x * S, (y + 58) * S)], fill=c)
    g.ellipse([x - 120, y - 120, x + 120, y + 120], fill=(250, 220, 150, int(150 * k)))

def haz(d, g, x, y, x0, x1, k, t, col=(150, 245, 238)):
    """Haz de luz en cono desde (x, y) hasta el suelo entre x0 y x1 (protección)."""
    if k <= 0: return
    pts = [(x - 20, y + 50), (x + 20, y + 50), (x1, GY), (x0, GY)]
    d.polygon([(a * S, b * S) for a, b in pts], fill=col + (int(38 * k),))
    for i, (xa, xb) in enumerate(((x - 20, x0), (x + 20, x1))):
        d.line([(xa * S, (y + 50) * S), (xb * S, GY * S)], fill=col + (int(150 * k * (0.8 + 0.2 * math.sin(t * 3 + i))),), width=int(3 * S))
    g.polygon([(x - 30, y + 50), (x + 30, y + 50), (x1, GY), (x0, GY)], fill=col + (int(45 * k),))

def luna(d, g, x, y, r=34, alpha=255):
    """Luna creciente."""
    if alpha <= 0: return
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(236, 232, 214, int(alpha)))
    d.ellipse([(x - r + 15) * S, (y - r - 8) * S, (x + r + 15) * S, (y + r - 8) * S], fill=(0, 0, 0, 0))
    g.ellipse([x - 70, y - 70, x + 70, y + 70], fill=(200, 230, 225, int(50 * alpha / 255)))

def zzz(d, x, y, t, alpha=255):
    """Zetas de sueño tranquilo que suben."""
    import noche as _N
    for i in range(3):
        ph = (t * 0.35 + i / 3) % 1
        a = alpha * min(1, ph * 4) * (1 - ph)
        if a > 2: spaced(d, "z", x + 40 * ph + 12 * math.sin(t + i), y - 120 * ph, int(26 + 16 * ph), a, col=(190, 235, 230))

def movil(d, g, x, y, alpha=255):
    """Pantalla de móvil encendida (luz azul fría)."""
    if alpha <= 0: return
    d.rounded_rectangle([(x - 13) * S, (y - 22) * S, (x + 13) * S, (y + 22) * S], radius=4 * S, fill=(150, 190, 255, int(alpha)), outline=CREAM + (int(alpha),), width=int(2 * S))
    g.ellipse([x - 60, y - 60, x + 60, y + 60], fill=(110, 150, 255, int(110 * alpha / 255)))

def copos(d, t, alpha, n=70, seed=21, ymax=GY):
    """Nieve que cae por todo el cielo."""
    if alpha <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        x0 = rnd.uniform(0, W); sp = rnd.uniform(0.05, 0.11); r = rnd.choice((3, 4, 5, 6)); ph0 = rnd.random()
        ph = (ph0 + t * sp) % 1
        y = 60 + ph * (ymax - 60); x = x0 + 18 * math.sin(t * 0.9 + i)
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(240, 244, 248, int(alpha * 0.85)))

def manto_nieve(d, x0, x1, h, alpha=255, seed=3):
    """Capa de nieve ondulada sobre el suelo, de altura h."""
    if h <= 1 or alpha <= 0: return
    pts = [(x0, GY)] + [(x, GY - h * (0.75 + 0.25 * math.sin(x / 55 + seed))) for x in range(int(x0), int(x1) + 1, 12)] + [(x1, GY)]
    d.polygon([(a * S, b * S) for a, b in pts], fill=(236, 240, 244, int(alpha)))

def raices_en(d, rg, x0, y0, k=1.0, col=CREAM, alpha=255):
    """Raíces (las de noche.ROOTS) que nacen en (x0, y0) a escala k."""
    if rg <= 0 or alpha <= 0: return
    for a, b, c, e, tb, w_ in N.ROOTS:
        if rg > tb:
            q = min(1, (rg - tb) / 0.06)
            pa = (x0 + (a - 880) * k, y0 + (b - GY - 18) * k); pc = (x0 + (lerp(a, c, q) - 880) * k, y0 + (lerp(b, e, q) - GY - 18) * k)
            d.line([(pa[0] * S, pa[1] * S), (pc[0] * S, pc[1] * S)], fill=col + (int(alpha * 0.92),), width=max(2, int(w_ * k * S)))

def semilla(d, g, x, y, alpha=255, col=GOLD, brillo=1.0, r=13):
    if alpha <= 0: return
    d.ellipse([(x - r) * S, (y - r * 0.7) * S, (x + r) * S, (y + r * 0.7) * S], fill=col + (int(alpha),))
    if brillo > 0: g.ellipse([x - 36, y - 30, x + 36, y + 30], fill=(250, 220, 140, int(110 * brillo * alpha / 255)))

FRIO = dict(P["stand"]); FRIO.update(le=(-36, -200), lh=(22, -218), re=(36, -204), rh=(-22, -212), head=(0, -296))   # se abraza por el frío

# ---------------- piezas del 18 nov 2026 (espuma del mar, tasbih, contador, corazón, corona, likes, destellos) ----------------

def _burbujas(x0, x1, y0, y1, n, seed):
    rnd = random.Random(seed); out = []
    for i in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1); r = rnd.uniform(9, 26) * (1 - 0.35 * (y - y0) / max(1, y1 - y0))
        out.append((x, y, r, rnd.uniform(0, 6.28), rnd.random()))
    out.sort(key=lambda b: -b[1])                        # se llena de abajo arriba
    return out

def espuma(d, g, x0, x1, k, t, limpio=0.0, seed=1, n=70, y0=GY + 40, y1=GY + 430, col=(96, 94, 108)):
    """Espuma oscura (pecados) bajo el suelo entre x0 y x1. k 0..1 cantidad visible (de abajo arriba).
    limpio 0..1: una ola de luz barre de izquierda a derecha y cada burbuja se vuelve gota turquesa que sube y se apaga."""
    if k <= 0: return
    bs = _burbujas(x0, x1, y0, y1, n, seed)
    for i, (x, y, r, ph, rr) in enumerate(bs):
        if i >= k * n: break
        pop = min(1.0, (k * n - i) / 2.5)
        thr = (x - x0) / max(1, x1 - x0)
        pr = max(0.0, min(1.0, (limpio * 1.35 - thr) / 0.35))
        if pr >= 1: continue
        xx = x + 4 * math.sin(t * 1.6 + ph); yy = y + 3 * math.cos(t * 1.3 + ph) - 120 * pr
        rad = r * (0.6 + 0.4 * pop) * (1 - 0.5 * pr)
        c = tuple(int(lerp(a, b, pr)) for a, b in zip(col, (150, 245, 238)))
        a = int(235 * (1 - pr))
        d.ellipse([(xx - rad) * S, (yy - rad) * S, (xx + rad) * S, (yy + rad) * S], fill=c + (a,), outline=(140, 138, 150, int(a * 0.8)), width=int(2 * S))
        d.ellipse([(xx - rad * 0.45) * S, (yy - rad * 0.6) * S, (xx - rad * 0.05) * S, (yy - rad * 0.25) * S], fill=(200, 200, 210, int(a * 0.5)))
        if pr > 0: g.ellipse([xx - 22, yy - 22, xx + 22, yy + 22], fill=(120, 245, 238, int(150 * (1 - pr))))

def ola_luz(d, g, x0, x1, k, y0=GY + 30, y1=GY + 450, col=(130, 240, 232)):
    """Frente de luz vertical que barre de x0 a x1 bajo el suelo (k 0..1)."""
    if k <= 0 or k >= 1: return
    x = lerp(x0, x1, k)
    for i in range(6):
        yy = lerp(y0, y1, i / 5)
        d.line([((x + 10 * math.sin(i * 1.7 + k * 8)) * S, (yy - 35) * S), ((x - 6) * S, (yy + 35) * S)], fill=col + (int(220 * math.sin(math.pi * k)),), width=int(5 * S))
    g.rectangle([x - 40, y0, x + 30, y1], fill=col + (int(120 * math.sin(math.pi * k)),))

DHIKR = dict(P["stand"]); DHIKR.update(re=(34, -196), rh=(52, -228), le=(-26, -212), lh=(-32, -150))   # sostiene el tasbih delante del pecho (mano en (x+52, GY-228))

def tasbih(d, g, hx, hy, t, activo=0.0, n=15, alpha=255, col=CREAM):
    """Tasbih (cuentas) colgando de la mano en (hx, hy). activo 0..1 hace correr las cuentas y brillar la que pasa."""
    if alpha <= 0: return
    cx, cy, rx, ry = hx, hy + 44, 20, 40
    pos = (t * 9 * activo) % n
    for i in range(n):
        ang = -math.pi / 2 + 2 * math.pi * (i + 0.5) / n
        px, py = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        hi = max(0.0, 1 - abs(((i - pos + n / 2) % n) - n / 2)) * activo
        c = tuple(int(lerp(a, b, hi)) for a, b in zip(col, (150, 245, 238)))
        r = 6 + 2 * hi
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=c + (int(alpha),))
        if hi > 0.3: g.ellipse([px - 24, py - 24, px + 24, py + 24], fill=(120, 245, 238, int(160 * hi)))
    d.line([(cx * S, (cy + ry + 4) * S), (cx * S, (cy + ry + 26) * S)], fill=col + (int(alpha),), width=int(3 * S))
    d.ellipse([(cx - 5) * S, (cy + ry + 24) * S, (cx + 5) * S, (cy + ry + 34) * S], fill=col + (int(alpha),))

def contador(d, x, y, n, alpha=255, size=40, total=100, col=(190, 235, 230)):
    """Contador «n/total» encima de una figura."""
    if alpha <= 0: return
    txt = f"{int(n)}/{total}" if n < total else f"×{total}"
    spaced(d, txt, x, y, size, alpha, col=col if n < total else (130, 240, 232))

def corazon(d, g, cx, cy, r, col=CREAM, alpha=255, brillo=0.0, grieta=0.0, glow_col=(120, 240, 232)):
    """Corazón relleno (lo de dentro). brillo 0..1 halo; grieta 0..1 lo parte."""
    if alpha <= 0 or r <= 1: return
    pts = []
    for i in range(60):
        u = 2 * math.pi * i / 60
        x = 16 * math.sin(u) ** 3; y = -(13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u))
        pts.append(((cx + x * r / 16) * S, (cy + y * r / 16) * S))
    d.polygon(pts, fill=col + (int(alpha),))
    if grieta > 0:
        zz = [(cx - 2, cy - r * 0.55), (cx + r * 0.12, cy - r * 0.2), (cx - r * 0.1, cy + r * 0.1), (cx + r * 0.1, cy + r * 0.45), (cx, cy + r * 0.8)]
        m = 1 + int(grieta * 4)
        d.line([(a * S, b * S) for a, b in zz[:m]], fill=(20, 20, 24, int(alpha)), width=int(max(3, r * 0.07) * S), joint="curve")
    if brillo > 0: g.ellipse([cx - r * 2, cy - r * 2, cx + r * 2, cy + r * 2], fill=glow_col + (int(170 * brillo * alpha / 255),))

def corona(d, g, x, y, k=1.0, alpha=255, col=GOLD, brillo=1.0):
    """Corona dorada centrada en (x, y) (base). k escala."""
    if alpha <= 0 or k <= 0: return
    w, h = 44 * k, 34 * k
    pts = [(x - w, y), (x - w, y - h * 0.6), (x - w * 0.5, y - h * 0.2), (x, y - h), (x + w * 0.5, y - h * 0.2), (x + w, y - h * 0.6), (x + w, y)]
    d.polygon([(a * S, b * S) for a, b in pts], fill=col + (int(alpha),), outline=(150, 120, 60, int(alpha)), width=int(2 * S))
    for px in (x - w, x, x + w):
        py = y - (h if px == x else h * 0.6)
        d.ellipse([(px - 5 * k) * S, (py - 5 * k) * S, (px + 5 * k) * S, (py + 5 * k) * S], fill=col + (int(alpha),))
    if brillo > 0: g.ellipse([x - 70, y - 70, x + 70, y + 30], fill=(250, 220, 140, int(120 * brillo * alpha / 255)))

def likes(d, g, x, y, t, k, seed=4, col=(235, 110, 120)):
    """Corazoncitos de «me gusta» que suben desde (x, y). k 0..1 intensidad."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(10):
        ph0 = rnd.random(); sp = rnd.uniform(0.35, 0.6); dx = rnd.uniform(-40, 70)
        ph = (ph0 + t * sp) % 1
        px = x + dx * ph + 10 * math.sin(t * 3 + i); py = y - 30 - 230 * ph
        a = 230 * k * min(1, ph * 5) * (1 - ph)
        corazon(d, g, px, py, 11 + 4 * ph, col=col, alpha=a, brillo=0)

def destellos(d, g, x, y0, y1, t, k, seed=6, col=GOLD):
    """Brillos dorados alrededor de una figura (lo que luce por fuera)."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(9):
        px = x + rnd.uniform(-90, 90); py = rnd.uniform(y0, y1); ph = (t * 1.3 + rnd.random()) % 1
        s = 12 * math.sin(math.pi * ph) * k
        if s <= 0.5: continue
        c = col + (int(240 * k),)
        d.line([((px - s) * S, py * S), ((px + s) * S, py * S)], fill=c, width=int(3 * S))
        d.line([(px * S, (py - s) * S), (px * S, (py + s) * S)], fill=c, width=int(3 * S))
        g.ellipse([px - 18, py - 18, px + 18, py + 18], fill=(250, 220, 140, int(100 * k * math.sin(math.pi * ph))))

# ---------------- piezas del 19 nov 2026 (bostezo, boca, hilo de sombra, humo bajo tierra, bocadillo, piedra, escalones de luz) ----------------

# Bostezo: estira los brazos arriba y echa la cabeza un poco atrás (mirando a la derecha; usa mirror para la izquierda).
BOSTEZO = dict(P["stand"]); BOSTEZO.update(head=(4, -304), neck=(0, -264), le=(-40, -286), lh=(-58, -342), re=(40, -286), rh=(58, -342))
# Se tapa la boca con la mano derecha mientras bosteza (la mano queda en (x+20, GY-294)).
TAPA = dict(P["stand"]); TAPA.update(head=(4, -304), neck=(0, -264), le=(-40, -286), lh=(-58, -342), re=(36, -232), rh=(22, -292))
# Habla gesticulando con una mano abierta hacia delante (derecha).
HABLA = dict(P["stand"]); HABLA.update(re=(44, -228), rh=(92, -246))

def lerp_pose(a, b, k):
    return {j: (lerp(a[j][0], b[j][0], k), lerp(a[j][1], b[j][1], k)) for j in a}

def espejo(p):
    return {j: (-v[0], v[1]) for j, v in p.items()}

def boca(d, x, y, k, alpha=255):
    """Boca abierta (óvalo oscuro) en la cara de una figura sin rasgos; k 0..1 cuánto se abre."""
    if k <= 0.02 or alpha <= 0: return
    rx, ry = 9 + 3 * k, 4 + 13 * k
    d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=(16, 18, 26, int(alpha)))

def hilo_sombra(d, x0, y0, x1, y1, k, t, alpha=220, n=14, col=SHADOW, r=16):
    """Hilo de humo oscuro que va de (x0, y0) a (x1, y1) (k 0..1 cuánto ha avanzado la punta). Para algo que «se cuela»."""
    if k <= 0 or alpha <= 0: return
    for i in range(n):
        u = k - i * 0.05
        if u <= 0: break
        u = min(1.0, u)
        px = lerp(x0, x1, u) + 18 * math.sin(u * 9 + t * 3) * (1 - u)
        py = lerp(y0, y1, u) - 40 * math.sin(math.pi * u)
        rr = r * (1 - i / n) * (1 - 0.5 * u) + 3
        d.ellipse([(px - rr) * S, (py - rr) * S, (px + rr) * S, (py + rr) * S], fill=col + (int(alpha * (1 - i / n)),))

def humo_dentro(d, x, k, t, col=(58, 54, 72), seed=8):
    """Humo oscuro que se acumula bajo el suelo debajo de x (lo que se ha colado). k 0..1."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(int(4 + 22 * k)):
        bx = x + rnd.uniform(-150, 150) * (0.4 + 0.6 * k); by = GY + 40 + rnd.uniform(0, 330) * (0.3 + 0.7 * k)
        r = rnd.uniform(24, 52) * (0.5 + 0.5 * k)
        bx += 8 * math.sin(t * 0.9 + i); by += 5 * math.cos(t * 0.7 + i)
        d.ellipse([(bx - r) * S, (by - r) * S, (bx + r) * S, (by + r) * S], fill=col + (int(170 + 60 * k),))

def bocadillo(d, x, y, txt, alpha=255, size=30, col=CREAM, fondo=(18, 22, 30), cola=-1, borde=None):
    """Bocadillo de diálogo con texto espaciado centrado en (x, y). cola -1 apunta abajo-izquierda, 1 abajo-derecha."""
    if alpha <= 0: return
    a = int(alpha); n = len(txt)
    w = n * size * (0.602 + 0.22) + 40; h = size + 34
    bc = (borde or col) + (a,)
    tx = x + cola * w * 0.22
    d.polygon([((tx - 14) * S, (y + h / 2 - 3) * S), ((tx + 14) * S, (y + h / 2 - 3) * S), ((tx + cola * 26) * S, (y + h / 2 + 26) * S)], fill=fondo + (a,), outline=bc, width=int(3 * S))
    d.rounded_rectangle([(x - w / 2) * S, (y - h / 2) * S, (x + w / 2) * S, (y + h / 2) * S], radius=int(h / 2 * S), fill=fondo + (a,), outline=bc, width=int(3 * S))
    d.line([((tx - 11) * S, (y + h / 2 - 2) * S), ((tx + 11) * S, (y + h / 2 - 2) * S)], fill=fondo + (a,), width=int(5 * S))
    spaced(d, txt, x, y, size, alpha, track=0.22, col=col)

def piedra(d, x, y, r=20, alpha=255, rot=0.0, col=(92, 86, 96)):
    """Piedra oscura irregular (una palabra que pesa y cae)."""
    if alpha <= 0: return
    pts = []
    for i, f in enumerate((1.0, 0.82, 1.08, 0.9, 1.0, 0.78, 1.05)):
        ang = rot + i * 2 * math.pi / 7
        pts.append(((x + r * f * math.cos(ang)) * S, (y + r * f * 0.85 * math.sin(ang)) * S))
    d.polygon(pts, fill=col + (int(alpha),), outline=(140, 132, 140, int(alpha * 0.8)), width=int(2 * S))

def escalones(d, g, x, n, k, ancho=150, alto=46, lado=1, col=(130, 240, 232)):
    """Escalones de luz (grados) que suben desde el suelo junto a x, hacia el lado indicado. k 0..1 cuántos se ven (de n).
    Devuelve la altura (px sobre el suelo) del último escalón completo, para subir a una figura."""
    top = 0.0
    for i in range(n):
        q = max(0.0, min(1.0, k * n - i))
        if q <= 0: break
        x0 = x + lado * i * ancho * 0.55 - ancho / 2; y = GY - (i + 1) * alto
        w = ancho * q
        d.rounded_rectangle([x0 * S, (y - 6) * S, (x0 + w) * S, (y + 6) * S], radius=6 * S, fill=col + (int(235 * q),))
        g.rectangle([x0, y - 18, x0 + w, y + 18], fill=col + (int(110 * q),))
        if q >= 1: top = (i + 1) * alto
    return top

# ---------------- piezas del 20 nov 2026 (sentado en el suelo comiendo, mantel, granos de baraka) ----------------

def sentado(comer=0.0, droop=0.0, joy=0.0):
    """Figura sentada en el suelo con las piernas cruzadas, mirando a la derecha (usa espejo() para la izquierda).
    comer 0..1 lleva la mano 're/rh' del plato (x+118, GY-20) a la boca; droop 0..1 se encoge; joy 0..1 levanta los brazos."""
    p = dict(head=(12, -206), neck=(4, -168), hip=(-10, -40), le=(22, -110), lh=(50, -56), re=(64, -90), rh=(118, -20),
             lk=(48, -40), lf=(18, -6), rk=(38, -30), rf=(4, -4))
    p["re"] = (lerp(64, 62, comer), lerp(-90, -122, comer)); p["rh"] = (lerp(118, 40, comer), lerp(-20, -186, comer))
    if droop > 0:
        for j, v in dict(head=(42, -168), neck=(26, -140), le=(34, -96), lh=(56, -50)).items():
            p[j] = (lerp(p[j][0], v[0], droop), lerp(p[j][1], v[1], droop))
    if joy > 0:
        for j, v in dict(le=(-20, -220), lh=(-46, -276), re=(30, -224), rh=(56, -280)).items():
            p[j] = (lerp(p[j][0], v[0], joy), lerp(p[j][1], v[1], joy))
    return p

def mantel(d, cx, w=170, alpha=255, col=CREAM):
    """Mantel (sufra) extendido en el suelo, con un dibujo de puntos."""
    if alpha <= 0: return
    a = int(alpha)
    d.rounded_rectangle([(cx - w / 2) * S, (GY - 7) * S, (cx + w / 2) * S, (GY + 5) * S], radius=5 * S, fill=(34, 40, 50, a), outline=col + (a,), width=int(3 * S))
    for i in range(7):
        x = cx - w / 2 + 16 + i * (w - 32) / 6
        d.ellipse([(x - 3) * S, (GY - 3) * S, (x + 3) * S, (GY + 3) * S], fill=GOLD + (int(a * 0.7),))

def granos(d, g, x, k, t, seed=12, col=GOLD):
    """Montón de granos dorados que se acumula bajo el suelo debajo de x (baraka, lo que no se ve). k 0..1."""
    if k <= 0: return
    rnd = random.Random(seed); n = int(60 * k)
    for i in range(n):
        u = rnd.random(); v = rnd.random()
        hw = 170 * (1 - v * 0.75)                     # forma de montaña: más ancho abajo
        bx = x + (u - 0.5) * 2 * hw; by = GY + 380 - v * 300 * (0.4 + 0.6 * k)
        r = rnd.uniform(5, 9); tw = 0.75 + 0.25 * math.sin(t * 3 + i)
        d.ellipse([(bx - r) * S, (by - r * 0.7) * S, (bx + r) * S, (by + r * 0.7) * S], fill=col + (int(235 * tw),))
    g.ellipse([x - 190, GY + 120 - 200 * k, x + 190, GY + 400], fill=(250, 220, 140, int(70 * k)))

# ---------------- piezas del 20 nov 2026 (b): mar que se abre en dos murallas, bastón, soldado con lanza y antorcha, polvo, pose de miedo ----------------

MIEDO = dict(P["stand"]); MIEDO.update(le=(-34, -250), lh=(-14, -300), re=(34, -250), rh=(14, -300), head=(0, -296))   # manos a la cabeza

def mar_alto(d, g, x0, x1, h0, t, abre=0.0, gx=820, gw_max=110, hmax=560, col=(18, 66, 80)):
    """Mar por ENCIMA del suelo, de x0 a x1 con altura h0. abre 0..1 lo parte en dos murallas alrededor de gx
    (hueco de 2*gw_max px con un camino de luz en el fondo). hmax: altura de las murallas (no taparlas con texto)."""
    gw = gw_max * abre
    def top(x):
        if abre > 0 and abs(x - gx) < gw - 0.5: return None
        dist = abs(x - gx) - gw
        hh = h0 + (hmax - h0) * abre * math.exp(-(dist / 150) ** 2) if abre > 0 else h0
        return GY - hh + 9 * math.sin(x / 45 + t * 1.6) * (1 - 0.6 * abre)
    for a, b in ((x0, gx - gw if abre > 0 else x1), (gx + gw, x1) if abre > 0 else (None, None)):
        if a is None or b - a < 4: continue
        xs = [a + (b - a) * i / 40 for i in range(41)]
        pts = [(a, GY)] + [(x, top(x)) for x in xs] + [(b, GY)]
        d.polygon([(px * S, py * S) for px, py in pts], fill=col + (235,))
        d.line([(x * S, top(x) * S) for x in xs], fill=(150, 235, 235, 230), width=int(4 * S))          # espuma de la superficie
        for k in range(1, 9):                                                                             # olas dentro del agua
            y = GY - k * 40
            seg_pts = [((x) * S, (y + 6 * math.sin(x / 38 + t * 1.3 + k)) * S) for x in xs if top(x) < y - 10]
            if len(seg_pts) > 1: d.line(seg_pts, fill=(90, 200, 205, 110), width=int(2 * S))
        if abre > 0:                                                                                      # bordes de las murallas
            for xe in (a, b):
                if abs(xe - gx) <= gw + 1:
                    ty = top(xe - 1 if xe == b else xe + 1)
                    d.line([(xe * S, ty * S), (xe * S, GY * S)], fill=(190, 250, 248, int(230 * abre)), width=int(4 * S))
                    g.rectangle([xe - 14, ty, xe + 14, GY], fill=(120, 240, 235, int(90 * abre)))
    if abre > 0:                                                                                          # camino de luz en el fondo
        d.line([((gx - gw) * S, (GY - 2) * S), ((gx + gw) * S, (GY - 2) * S)], fill=(150, 245, 238, 255), width=int(6 * S))
        g.rectangle([gx - gw, GY - 120 * abre, gx + gw, GY + 10], fill=(140, 245, 238, int(120 * abre)))

def baston(d, hx, hy, ang, largo=330, col=CREAM, alpha=255):
    """Bastón que sale de la mano (hx, hy) con ángulo ang (rad, 0 = vertical hacia abajo; positivo gira hacia la derecha).
    El punto de agarre está a 1/3 del largo. Devuelve la punta inferior."""
    ux, uy = -math.sin(ang), math.cos(ang)
    x0, y0 = hx - ux * largo / 3, hy - uy * largo / 3; x1, y1 = hx + ux * largo * 2 / 3, hy + uy * largo * 2 / 3
    d.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill=col + (int(alpha),), width=int(7 * S))
    d.arc([(x0 - 16) * S, (y0 - 16) * S, (x0 + 16) * S, (y0 + 16) * S], 180, 360, fill=col + (int(alpha),), width=int(6 * S))
    return x1, y1

def soldado(d, g, x, t, k=0.85, alpha=230, antorcha=False, ph=0.0, andar=1.0, col=(88, 80, 106)):
    """Soldado de sombra que marcha hacia la derecha con una lanza (y antorcha si antorcha=True)."""
    if alpha <= 0: return
    p = walk_pose(t * 6 + ph, amp=0.8 * andar)
    mini_figure(d, x, p, k=k, col=col, alpha=alpha)
    hx, hy = x + p["rh"][0] * k, GY + p["rh"][1] * k
    d.line([((hx - 10) * S, (hy + 60 * k) * S), ((hx + 24) * S, (hy - 250 * k) * S)], fill=(90, 84, 104, int(alpha)), width=int(4 * S))
    d.polygon([((hx + 24) * S, (hy - 250 * k - 26) * S), ((hx + 16) * S, (hy - 250 * k + 4) * S), ((hx + 32) * S, (hy - 250 * k + 2) * S)], fill=(120, 112, 130, int(alpha)))
    if antorcha:
        lx, ly = x + p["lh"][0] * k, GY + p["lh"][1] * k - 70 * k
        d.line([(lx * S, (ly + 70 * k) * S), (lx * S, ly * S)], fill=(90, 84, 104, int(alpha)), width=int(4 * S))
        fl = 1 + 0.2 * math.sin(t * 13 + ph)
        d.ellipse([(lx - 9 * fl) * S, (ly - 22 * fl) * S, (lx + 9 * fl) * S, (ly + 4) * S], fill=(240, 170, 90, int(alpha)))
        g.ellipse([lx - 46, ly - 50, lx + 46, ly + 36], fill=(240, 150, 70, int(110 * alpha / 255)))

def polvo(d, x0, x1, k, t, col=(70, 66, 80), seed=5):
    """Nube de polvo baja que levanta un ejército (dibujar en capa sin halo)."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(18):
        bx = rnd.uniform(x0, x1) + 20 * math.sin(t * 0.8 + i); by = GY - rnd.uniform(10, 90) - 10 * math.sin(t + i)
        r = rnd.uniform(30, 60)
        d.ellipse([(bx - r) * S, (by - r * 0.6) * S, (bx + r) * S, (by + r * 0.6) * S], fill=col + (int(110 * k),))


# ---------------- piezas del 23 nov 2026 (muro de distancia, lazo de luz entre corazones, caja pesada, hoguera, vela) ----------------
GRIS = (120, 116, 126)
TEAL_L = (130, 240, 232)
FUEGO = (250, 196, 120)

def muro(d, x, h, alpha=255, w=56, col=GRIS):
    """Muro de ladrillos grises que crece desde el suelo (h px). Objeto nuevo: la distancia que no se ve."""
    if h <= 2 or alpha <= 0: return
    bh = 26; n = int(h // bh) + 1
    for i in range(n):
        y1 = GY - i * bh; y0 = max(GY - h, y1 - bh)
        if y0 >= y1: break
        off = (bh / 2 if i % 2 else 0)
        d.rectangle([(x - w / 2) * S, y0 * S, (x + w / 2) * S, y1 * S], fill=(44, 44, 52, int(alpha * 0.9)), outline=col + (int(alpha),), width=int(2 * S))
        d.line([((x - w / 2 + 14 + off) * S, y0 * S), ((x - w / 2 + 14 + off) * S, y1 * S)], fill=col + (int(alpha * 0.8),), width=int(2 * S))

def lazo(d, g, x0, y0, x1, y1, k, t, alpha=255, alto=90, col=TEAL_L):
    """Lazo de luz en arco entre dos corazones; k 0..1 cuánto se ha tendido. Chispas que viajan por él (objeto nuevo)."""
    if k <= 0 or alpha <= 0: return
    pts = []
    for i in range(41):
        u = i / 40 * k
        pts.append((lerp(x0, x1, u), lerp(y0, y1, u) - alto * math.sin(math.pi * u)))
    d.line([(a * S, b * S) for a, b in pts], fill=col + (int(alpha * 0.9),), width=int(4 * S), joint="curve")
    for a, b in pts[::4]: g.ellipse([a - 18, b - 18, a + 18, b + 18], fill=(90, 235, 228, int(alpha * 0.35)))
    if k >= 1:
        for j in range(2):
            u = (t * 0.45 + j * 0.5) % 1
            a, b = lerp(x0, x1, u), lerp(y0, y1, u) - alto * math.sin(math.pi * u)
            d.ellipse([(a - 6) * S, (b - 6) * S, (a + 6) * S, (b + 6) * S], fill=(230, 255, 250, int(alpha)))
    for (a, b) in ((x0, y0), (pts[-1][0], pts[-1][1])):
        d.ellipse([(a - 9) * S, (b - 9) * S, (a + 9) * S, (b + 9) * S], fill=col + (int(alpha),))

def caja(d, x, y, alpha=255, w=112, h=84, col=CREAM, gris=0.0):
    """Caja de mudanza pesada (centro x, base y)."""
    c = tuple(int(lerp(a, b, gris)) for a, b in zip(col, (110, 108, 116))) + (int(alpha),)
    d.rectangle([(x - w / 2) * S, (y - h) * S, (x + w / 2) * S, y * S], fill=(30, 32, 40, int(alpha)), outline=c, width=int(5 * S))
    d.line([((x - w / 2) * S, (y - h + 18) * S), ((x + w / 2) * S, (y - h + 18) * S)], fill=c, width=int(3 * S))
    d.line([(x * S, (y - h) * S), (x * S, (y - h + 18) * S)], fill=c, width=int(3 * S))

def gotas_sudor(d, x, y, t, alpha=255):
    for i in range(2):
        ph = (t * 1.2 + i * 0.5) % 1
        yy = y + 30 * ph; xx = x + 20 * i
        d.ellipse([(xx - 4) * S, (yy - 7) * S, (xx + 4) * S, (yy + 5) * S], fill=(200, 225, 235, int(alpha * (1 - ph))))

def llama(d, g, x, y, h, w, t, alpha=255, col=FUEGO, seed=0):
    """Una lengua de fuego (gota alargada que tiembla)."""
    if h <= 2 or alpha <= 0: return
    sw = 1 + 0.08 * math.sin(t * 9 + seed); hh = h * (1 + 0.1 * math.sin(t * 7 + seed * 2))
    tip = x + w * 0.35 * math.sin(t * 5 + seed)
    pts = []
    for i in range(13):
        a = math.pi * i / 12
        pts.append((x - w * sw * math.cos(a), y - w * 0.55 * math.sin(a) * 0.6))
    pts += [(x + w * 0.6, y - hh * 0.4), (tip, y - hh), (x - w * 0.6, y - hh * 0.4)]
    d.polygon([(a * S, b * S) for a, b in pts], fill=col + (int(alpha),))
    inner = [(x + (px - x) * 0.5, y + (py - y) * 0.5) for px, py in pts]
    d.polygon([(a * S, b * S) for a, b in inner], fill=(255, 244, 214, int(alpha)))

def hoguera(d, g, x, k, t, ceniza=0.0):
    """Hoguera (objeto nuevo): k 0..1 tamaño del fuego; ceniza 0..1 brasas y ceniza gris cuando se apaga."""
    leña = tuple(int(lerp(a, b, ceniza)) for a, b in zip(CREAM, (100, 98, 104)))
    for a in (-0.35, 0.35, 0.0):
        dx = 90 * math.cos(a) ; dy = 90 * math.sin(a) * 0.25
        d.line([((x - dx) * S, (GY - 10 - dy) * S), ((x + dx) * S, (GY - 10 + dy) * S)], fill=leña + (255,), width=int(12 * S))
    if ceniza > 0:
        d.ellipse([(x - 80) * S, (GY - 22) * S, (x + 80) * S, (GY + 4) * S], fill=(80, 78, 84, int(220 * ceniza)))
        for i in range(5):
            bx = x - 50 + i * 25; d.ellipse([(bx - 5) * S, (GY - 16) * S, (bx + 5) * S, (GY - 6) * S], fill=(230, 120, 80, int(200 * ceniza * (1 - seg(ceniza, 0.6, 1.0)) * (0.5 + 0.5 * math.sin(t * 4 + i)))))
    if k > 0.02:
        for i, (ox, hk, wk) in enumerate(((0, 1.0, 1.0), (-48, 0.7, 0.7), (48, 0.75, 0.7), (-20, 0.55, 0.5), (26, 0.6, 0.5))):
            llama(d, g, x + ox * k, GY - 18, 330 * k * hk, 60 * k * wk + 6, t, seed=i)
        g.ellipse([x - 260 * k, GY - 420 * k - 40, x + 260 * k, GY + 40], fill=(255, 180, 90, int(150 * k)))
        rnd = random.Random(3)
        for i in range(int(14 * k)):                      # chispas
            ph = (t * 0.7 + rnd.random()) % 1
            sx = x + rnd.uniform(-90, 90) * k + 20 * math.sin(t * 3 + i); sy = GY - 60 - ph * 520 * k
            d.ellipse([(sx - 3) * S, (sy - 3) * S, (sx + 3) * S, (sy + 3) * S], fill=FUEGO + (int(255 * (1 - ph)),))

def humo(d, x, y, k, t, seed=4):
    """Humo gris que sube de lo que se apaga."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(10):
        ph = (t * 0.25 + i / 10) % 1
        px = x + 30 * math.sin(ph * 6 + i) + rnd.uniform(-20, 20); py = y - ph * 420
        r = 18 + 40 * ph
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=(110, 108, 118, int(120 * k * (1 - ph))))

def vela(d, g, x, y, t, alpha=255):
    """Vela pequeña en la mano: cuerpo blanco y llamita constante (objeto nuevo)."""
    d.rounded_rectangle([(x - 9) * S, (y - 4) * S, (x + 9) * S, (y + 40) * S], radius=3 * S, fill=CREAM + (int(alpha),))
    llama(d, g, x, y - 6, 34, 9, t * 0.6, alpha)
    g.ellipse([x - 70, y - 90, x + 70, y + 40], fill=(255, 200, 120, int(130 * alpha / 255)))

# ---- piezas del 25/11 (baño: SE OLVIDA vs SE REFUGIA) ----
DUA = dict(P["stand"]); DUA.update(le=(14, -214), lh=(40, -262), re=(40, -210), rh=(66, -256), head=(4, -300))   # manos levantadas (dua) hacia la derecha
CARGADO = dict(P["stand"]); CARGADO.update(head=(18, -270), neck=(10, -236), hip=(0, -124), le=(30, -180), lh=(40, -122),
                                           re=(36, -182), rh=(50, -124), lk=(-10, -60), rk=(18, -60))            # encorvado, cargado

def humo_puerta(d, x, k, t, seed=3, top=GY - 260, col=(52, 48, 66)):
    """Humo oscuro que asoma por encima de una puerta cerrada (algo espera detrás). Dibujar en capa under."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(9):
        ph = (t * 0.35 + i / 9) % 1
        px = x + rnd.uniform(-36, 36) + 16 * math.sin(t * 1.6 + i); py = top + 6 - ph * 150
        r = 12 + 22 * ph
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=col + (int(200 * k * (1 - ph)),))

def cortina(d, g, x, k, t, w=112, h=260, brillo=0.0, col=(130, 240, 232)):
    """Cortina de luz que cae desde el dintel y tapa una puerta (k 0..1 cuánto ha bajado)."""
    if k <= 0: return
    top = GY - h - 6; largo = (h + 6) * k; n = 9
    for i in range(n):
        u = i / (n - 1); bx = x - w / 2 + u * w
        pts = [((bx + 5 * math.sin(t * 2.2 + i * 0.9 + (j / 12) * 5) * (j / 12)) * S, (top + largo * j / 12) * S) for j in range(13)]
        a = int((150 + 90 * brillo) * (0.6 + 0.4 * math.sin(t * 3 + i)))
        d.line(pts, fill=col + (a,), width=int(4 * S), joint="curve")
        ex, ey = pts[-1][0] / S, pts[-1][1] / S
        d.ellipse([(ex - 5) * S, (ey - 5) * S, (ex + 5) * S, (ey + 5) * S], fill=(225, 255, 250, a))
    d.line([((x - w / 2 - 10) * S, top * S), ((x + w / 2 + 10) * S, top * S)], fill=col + (240,), width=int(6 * S))
    g.rectangle([x - w / 2 - 20, top - 10, x + w / 2 + 20, top + largo], fill=(80, 230, 225, int((70 + 90 * brillo) * k)))

def chispas(d, x, y, t, t0, dur=1.4, n=16, col=(200, 255, 250), seed=7):
    """Chispas turquesa que salen de un punto (algo oscuro que se deshace en luz)."""
    if not (t0 <= t < t0 + dur): return
    rnd = random.Random(seed); u = (t - t0) / dur
    for i in range(n):
        ang = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(60, 170)
        px = x + math.cos(ang) * sp * u; py = y + math.sin(ang) * sp * u - 40 * u
        r = 6 * (1 - u) + 1
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=col + (int(255 * (1 - u)),))

# ---------------- piezas del 26 nov 2026 (cuerda con nudos, despertador, balanza, bandeja, piedra de luz) ----------------
NUDO = (78, 70, 96)

def cuerda_nudos(d, g, cx, cy, k, t, sueltos=(0.0, 0.0, 0.0), oscuro=0.0, w=170, hilo_a=None, alpha=255):
    """Cuerda de humo flotante con 3 nudos (los nudos del shaitán). k 0..1 aparece; sueltos[i] 0..1 deshace el nudo i
    (se abre y queda un punto de luz que sube); oscuro 0..1 la cuerda se oscurece y engorda (pesa más).
    hilo_a=(x, y): hilo fino que baja de la cuerda hasta la nuca."""
    if k <= 0 or alpha <= 0: return
    a = alpha * k
    grosor = 6 + 4 * oscuro
    col = tuple(int(lerp(c1, c2, oscuro)) for c1, c2 in zip((120, 112, 138), (60, 52, 74)))
    pts = []
    for j in range(25):
        u = j / 24; x = cx - w / 2 + w * u
        pts.append((x * S, (cy + 8 * math.sin(u * 7 + t * 1.6)) * S))
    vivos = sum(1 for s in sueltos if s < 0.5)
    if vivos and a > 0:
        d.line(pts, fill=col + (int(a * 0.95),), width=int(grosor * S), joint="curve")
    else:
        d.line(pts, fill=(130, 240, 232, int(a * 0.25)), width=int(3 * S), joint="curve")
    if hilo_a and vivos:
        hx, hy = hilo_a
        d.line([(cx * S, (cy + 10) * S), ((cx + hx) / 2 * S, ((cy + hy) / 2 + 10 * math.sin(t * 2)) * S), (hx * S, hy * S)],
               fill=col + (int(a * 0.6),), width=int(3 * S), joint="curve")
    for i, s in enumerate(sueltos):
        u = (i + 1) / 4; nx = cx - w / 2 + w * u; ny = cy + 8 * math.sin(u * 7 + t * 1.6)
        r = (22 + 5 * oscuro) * (1 - s)
        if r > 1:
            d.ellipse([(nx - r) * S, (ny - r) * S, (nx + r) * S, (ny + r) * S], fill=col + (int(a),),
                      outline=(150, 142, 166, int(a)), width=int(3 * S))
            d.arc([(nx - r * 0.55) * S, (ny - r * 0.55) * S, (nx + r * 0.55) * S, (ny + r * 0.55) * S], 200, 520,
                  fill=(30, 26, 40, int(a)), width=int(3 * S))
        if 0 < s < 1:                                   # el nudo se abre en luz que sube
            py = ny - 140 * s
            d.ellipse([(nx - 8) * S, (py - 8) * S, (nx + 8) * S, (py + 8) * S], fill=(200, 255, 250, int(255 * (1 - s * 0.5))))
            g.ellipse([nx - 40, py - 40, nx + 40, py + 40], fill=(120, 240, 235, int(200 * (1 - s))))
        if s > 0.02:
            g.ellipse([nx - 22, ny - 22, nx + 22, ny + 22], fill=(120, 240, 235, int(90 * min(1, s * 3) * (1 - s))))

def despertador(d, x, y, t, suena=0.0, alpha=255, col=CREAM):
    """Despertador clásico de dos campanas (x, y = centro de la esfera). suena 0..1 vibra y saca ondas."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,)
    jx = 3 * math.sin(t * 60) * suena
    x = x + jx; r = 30
    for sgn in (-1, 1):
        d.pieslice([(x + sgn * 22 - 14) * S, (y - r - 18) * S, (x + sgn * 22 + 14) * S, (y - r + 10) * S], 180, 360, fill=c)
        d.line([((x + sgn * 20) * S, (y + r - 6) * S), ((x + sgn * 30) * S, (y + r + 10) * S)], fill=c, width=int(5 * S))
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(24, 30, 38, a), outline=c, width=int(5 * S))
    d.line([(x * S, y * S), (x * S, (y - 18) * S)], fill=c, width=int(4 * S))
    d.line([(x * S, y * S), ((x + 13) * S, (y + 4) * S)], fill=c, width=int(4 * S))
    if suena > 0:
        for i in range(2):
            ph = (t * 2.2 + i * 0.5) % 1; rr = r + 10 + 40 * ph
            for sgn in (-1, 1):
                d.arc([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], 300 if sgn > 0 else 200, 340 if sgn > 0 else 240,
                      fill=col + (int(a * suena * (1 - ph)),), width=int(3 * S))

def balanza(d, g, cx, top, ang, t, half=290, cadena=150, alpha=255, col=CREAM, brillo=0.0, plato_w=170):
    """Balanza grande con mástil desde el suelo. ang (rad) > 0 inclina hacia la derecha (el plato derecho baja).
    Devuelve ((xl, yl), (xr, yr)): centro superior de cada plato, para apilar cosas encima."""
    a = int(alpha); c = col + (a,)
    d.line([(cx * S, GY * S), (cx * S, (top + 10) * S)], fill=c, width=int(9 * S))
    d.polygon([((cx - 60) * S, GY * S), ((cx + 60) * S, GY * S), (cx * S, (GY - 40) * S)], fill=c)
    ca, sa = math.cos(ang), math.sin(ang)
    lx, ly = cx - half * ca, top - half * sa; rx_, ry_ = cx + half * ca, top + half * sa
    d.line([(lx * S, ly * S), (rx_ * S, ry_ * S)], fill=c, width=int(9 * S))
    star8(d, cx, top - 4, 22, t * 0.2, alpha=a)
    platos = []
    for (ex, ey) in ((lx, ly), (rx_, ry_)):
        py = ey + cadena
        for sgn in (-1, 1):
            d.line([(ex * S, ey * S), ((ex + sgn * plato_w / 2) * S, py * S)], fill=col + (int(a * 0.7),), width=int(3 * S))
        d.chord([(ex - plato_w / 2) * S, (py - 26) * S, (ex + plato_w / 2) * S, (py + 26) * S], 0, 180, fill=(24, 30, 38, a), outline=c, width=int(5 * S))
        d.line([((ex - plato_w / 2) * S, py * S), ((ex + plato_w / 2) * S, py * S)], fill=c, width=int(5 * S))
        d.ellipse([(ex - 9) * S, (ey - 9) * S, (ex + 9) * S, (ey + 9) * S], fill=c)
        platos.append((ex, py))
    if brillo > 0:
        g.ellipse([platos[1][0] - 160, platos[1][1] - 160, platos[1][0] + 160, platos[1][1] + 120], fill=(120, 240, 235, int(160 * brillo)))
    return platos

def bandeja(d, x, y, alpha=255, col=CREAM, vaso=True):
    """Bandeja de camarero sostenida en (x, y) (centro), con un vaso encima."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,)
    d.line([((x - 40) * S, y * S), ((x + 40) * S, y * S)], fill=c, width=int(6 * S))
    if vaso:
        d.polygon([((x - 12) * S, (y - 4) * S), ((x + 12) * S, (y - 4) * S), ((x + 15) * S, (y - 40) * S), ((x - 15) * S, (y - 40) * S)],
                  outline=c, fill=(110, 170, 200, int(a * 0.5)), width=int(3 * S))

def piedra_luz(d, g, x, y, r=18, alpha=255, rot=0.0):
    """Piedra de luz (un acto bueno que pesa): como piedra() pero dorada-turquesa y con halo."""
    if alpha <= 0: return
    piedra(d, x, y, r=r, alpha=alpha, rot=rot, col=(150, 240, 228))
    g.ellipse([x - r * 2.4, y - r * 2.4, x + r * 2.4, y + r * 2.4], fill=(120, 240, 235, int(140 * alpha / 255)))

# Poses del 26 nov: camarero con bandeja (brazo derecho delante), borde (señala con el dedo), sonríe/agradece (mano al pecho)
CAMARERO = dict(P["stand"]); CAMARERO.update(re=(30, -206), rh=(70, -196))
SENALA = dict(P["stand"]); SENALA.update(re=(52, -238), rh=(110, -250), head=(4, -300))
GRACIAS = dict(P["stand"]); GRACIAS.update(re=(22, -206), rh=(-6, -230), head=(6, -298))
DESPEREZA = dict(P["stand"]); DESPEREZA.update(le=(-40, -290), lh=(-30, -350), re=(40, -290), rh=(30, -350))

# ---------------- piezas del 27 nov 2026 (sol poniente, sombras que salen de la tierra, sello de luz en la puerta,
#                  casa llena de humo, ventana, huellas de luz, jardín de luz bajo el suelo, bocadillo de pensamiento) ----------------

def sol_poniente(d, g, x, k, r=70, col=(250, 196, 120)):
    """Sol que se esconde por el horizonte (k 0 = medio sol fuera, 1 = ya escondido). Solo dibuja la parte sobre el suelo."""
    if k >= 1: return
    cy = GY - r * 0.55 + r * 1.6 * k
    pts = []
    for i in range(41):
        ang = math.pi + i / 40 * math.pi
        px, py = x + r * math.cos(ang), cy + r * math.sin(ang)
        pts.append((px, min(py, GY)))
    pts += [(x + r, GY), (x - r, GY)]
    if cy - r < GY: d.polygon([(a * S, min(b, GY) * S) for a, b in pts], fill=col + (int(255 * (1 - k)),))
    g.ellipse([x - 300, GY - 160, x + 300, GY + 80], fill=(250, 170, 100, int(110 * (1 - k))))

def sombra_sale(d, x, k, rise, alpha, t, seed=0, col=SHADOW):
    """Sombra de humo que SALE de la tierra (rise 0 = enterrada, 1 = de pie sobre el suelo). Dibujar en una capa new_layer()."""
    if rise <= 0 or alpha <= 0: return
    sombra(d, x, k, alpha * min(1, rise * 2), t + seed, y0=GY + 280 * k * (1 - rise), col=col)

def sello_luz(d, g, x, y, k, t, w=104, col=(130, 240, 232)):
    """Sello de luz que cierra una puerta: cerrojo de luz de lado a lado y una estrella de 8 puntas que gira (k 0..1)."""
    if k <= 0: return
    a = int(255 * k)
    half = w / 2 * k
    d.line([((x - half) * S, y * S), ((x + half) * S, y * S)], fill=col + (a,), width=int(7 * S))
    for sx in (-1, 1):
        d.ellipse([(x + sx * half - 7) * S, (y - 7) * S, (x + sx * half + 7) * S, (y + 7) * S], fill=(220, 255, 250, a))
    rr = 26 * k
    for i, rad in enumerate((rr + 10 + 4 * math.sin(t * 3), rr + 24 + 4 * math.sin(t * 3 + 1))):
        d.ellipse([(x - rad) * S, (y - rad) * S, (x + rad) * S, (y + rad) * S], outline=col + (int(a * (0.7 - 0.3 * i)),), width=int(3 * S))
    star8(d, x, y, rr, t * 0.8, alpha=a)
    g.ellipse([x - 110, y - 110, x + 110, y + 110], fill=(90, 235, 225, int(120 * k)))

def humo_casa(d, x0, x1, top, k, t, seed=9, col=(58, 54, 74)):
    """Humo oscuro que va llenando el interior de una casa (k 0..1 de abajo arriba). Dibujar en una capa new_layer()."""
    if k <= 0: return
    rnd = random.Random(seed)
    nivel = GY - (GY - top) * k
    for i in range(46):
        bx = rnd.uniform(x0 + 20, x1 - 20); by = rnd.uniform(nivel, GY - 10); r = rnd.uniform(28, 58)
        bx += 14 * math.sin(t * 0.9 + i); by += 8 * math.cos(t * 0.7 + i * 1.3)
        d.ellipse([(bx - r) * S, (by - r * 0.8) * S, (bx + r) * S, (by + r * 0.8) * S], fill=col + (int(120 * min(1, k * 1.5)),))

def ventana(d, g, x, y, luz, w=74, h=74, col=CREAM, alpha=255, calida=(250, 215, 140)):
    """Ventana con cruz; luz 0..1 la enciende con luz cálida."""
    c = col + (int(alpha),)
    d.rectangle([(x - w / 2) * S, (y - h / 2) * S, (x + w / 2) * S, (y + h / 2) * S], fill=calida + (int(200 * luz),), outline=c, width=int(4 * S))
    d.line([(x * S, (y - h / 2) * S), (x * S, (y + h / 2) * S)], fill=c, width=int(3 * S))
    d.line([((x - w / 2) * S, y * S), ((x + w / 2) * S, y * S)], fill=c, width=int(3 * S))
    if luz > 0: g.ellipse([x - 90, y - 90, x + 90, y + 90], fill=calida + (int(110 * luz),))

def huella(d, g, x, a, col=(150, 245, 238)):
    """Huella de luz en el suelo (donde alguien ha pisado)."""
    if a <= 0: return
    d.ellipse([(x - 16) * S, (GY - 5) * S, (x + 16) * S, (GY + 5) * S], fill=col + (int(a),))
    g.ellipse([x - 34, GY - 24, x + 34, GY + 24], fill=col + (int(0.5 * a),))

def arbol_invertido(d, g, x, k, t, alto=300, seed=1, frutas=1.0, col=(150, 245, 225)):
    """Árbol de luz que crece HACIA ABAJO desde el suelo (el jardín que no se ve). k 0..1 crecimiento; frutas 0..1 frutas doradas."""
    if k <= 0: return
    rnd = random.Random(seed)
    h = alto * k
    d.line([(x * S, GY * S), (x * S, (GY + h) * S)], fill=col + (235,), width=int(7 * S))
    copa_y = GY + h
    pts_frutas = []
    for i in range(5):                                   # ramas
        u = 0.45 + 0.5 * i / 4; by = GY + h * u
        for sg in (-1, 1):
            L = (60 + rnd.uniform(0, 50)) * k * (1.1 - 0.4 * u)
            ex, ey = x + sg * L, by + L * 0.45
            d.line([(x * S, by * S), (ex * S, ey * S)], fill=col + (220,), width=int(4 * S))
            pts_frutas.append((ex, ey))
    rr = 70 * k                                          # copa (abajo)
    for bx, by, br in [(0, 0, 1.0), (-0.8, -0.35, 0.7), (0.8, -0.35, 0.7), (0, 0.5, 0.75)]:
        r = br * rr; cx_, cy_ = x + bx * rr, copa_y + by * rr
        d.ellipse([(cx_ - r) * S, (cy_ - r) * S, (cx_ + r) * S, (cy_ + r) * S], outline=col + (200,), width=int(3 * S), fill=(20, 60, 64, 160))
    g.ellipse([x - 140 * k, GY, x + 140 * k, copa_y + 110 * k], fill=(80, 230, 215, int(70 * k)))
    if frutas > 0:
        for i, (fx, fy) in enumerate(pts_frutas + [(x - 30 * k, copa_y + 10), (x + 26 * k, copa_y - 18), (x, copa_y + 40 * k)]):
            if frutas * 13 < i: break
            r = 10 + 2 * math.sin(t * 3 + i)
            d.ellipse([(fx - r) * S, (fy - r) * S, (fx + r) * S, (fy + r) * S], fill=GOLD + (255,))
            g.ellipse([fx - 26, fy - 26, fx + 26, fy + 26], fill=(250, 220, 140, 120))

def pensamiento(d, x, y, txt, alpha=255, size=26, col=CREAM, fondo=(18, 22, 30), hacia=(0, 0)):
    """Bocadillo de pensamiento (nube con burbujitas hacia la cabeza en 'hacia')."""
    if alpha <= 0: return
    bocadillo(d, x, y, txt, alpha=alpha, size=size, col=col, fondo=fondo, cola=0)
    hx, hy = hacia
    for i, r in enumerate((10, 7, 5)):
        u = 0.45 + 0.18 * i; px, py = lerp(x, hx, u), lerp(y + 40, hy, u)
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=fondo + (int(alpha),), outline=col + (int(alpha),), width=int(2 * S))

# ---------------- piezas del 28 nov 2026 (ira: soplo de la sombra, fuego en el pecho, brasas; sonrisa y monedas de luz) ----------------
GRITA = dict(P["stand"]); GRITA.update(head=(22, -294), neck=(14, -256), le=(-6, -206), lh=(-30, -160), re=(40, -206), rh=(30, -150))   # se inclina hacia la derecha con los puños abajo
CALMA = dict(P["stand"]); CALMA.update(le=(-20, -208), lh=(6, -196), re=(20, -208), rh=(-6, -196))     # manos juntas en el pecho (calma, dhikr)
SALUDA = dict(P["stand"]); SALUDA.update(re=(40, -246), rh=(56, -310))                                 # mano levantada saludando

def fuego_pecho(d, g, x, y, k, t, col=FUEGO, seed=0):
    """Fuego que arde en el pecho (la ira). k 0..1 tamaño (k > 1 desborda por encima de la cabeza)."""
    if k <= 0.02: return
    llama(d, g, x, y, 60 + 150 * k, 16 + 26 * min(k, 1.3), t, seed=seed, col=col)
    if k > 0.5: llama(d, g, x - 22 * k, y + 4, 40 + 80 * k, 10 + 12 * k, t * 1.1, seed=seed + 3, col=col)
    if k > 0.5: llama(d, g, x + 22 * k, y + 4, 40 + 90 * k, 10 + 12 * k, t * 0.9, seed=seed + 5, col=col)
    g.ellipse([x - 90 - 90 * k, y - 120 - 160 * k, x + 90 + 90 * k, y + 60], fill=(255, 150, 80, int(min(170, 90 + 80 * k))))

def soplo(d, x0, y0, x1, y1, k, t, alpha=235, col=(150, 140, 175)):
    """Ráfagas de aire (3 líneas onduladas) que van de la boca de la sombra (x0, y0) al fuego (x1, y1). k 0..1 intensidad."""
    if k <= 0 or alpha <= 0: return
    for i in range(3):
        ph = (t * 1.3 + i / 3) % 1
        u0, u1 = max(0, ph - 0.35), ph
        pts = []
        for j in range(9):
            u = lerp(u0, u1, j / 8)
            px = lerp(x0, x1, u); py = lerp(y0, y1, u) + (i - 1) * 22 + 9 * math.sin(u * 14 + t * 4 + i)
            pts.append((px * S, py * S))
        d.line(pts, fill=col + (int(alpha * k * (1 - ph * 0.6)),), width=int(7 * S), joint="curve")

def brasas(d, g, x, k, t, seed=2, w=200):
    """Brasas encendidas que se extienden bajo el suelo (lo que la ira va quemando por dentro). k 0..1."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(int(6 + 34 * k)):
        bx = x + rnd.uniform(-w, w) * (0.35 + 0.65 * k); by = GY + 30 + rnd.uniform(0, 320) * (0.3 + 0.7 * k)
        r = rnd.uniform(5, 13); fl = 0.55 + 0.45 * math.sin(t * 3 + i * 1.7)
        d.ellipse([(bx - r) * S, (by - r * 0.7) * S, (bx + r) * S, (by + r * 0.7) * S], fill=(240, 120 + int(60 * fl), 70, int(220 * fl)))
    g.ellipse([x - w * k, GY + 20, x + w * k, GY + 40 + 340 * k], fill=(240, 110, 60, int(70 * k)))

def sonrisa(d, x, y, k, alpha=255, col=(16, 18, 26)):
    """Sonrisa (arco oscuro) en la cabeza de una figura sin rasgos; k 0..1 cuánto sonríe (0 = boca recta seria)."""
    if alpha <= 0: return
    a = int(alpha)
    if k < 0.15:
        d.line([((x - 11) * S, y * S), ((x + 11) * S, y * S)], fill=col + (a,), width=int(4 * S)); return
    h = 4 + 12 * k
    d.arc([(x - 14) * S, (y - h) * S, (x + 14) * S, (y + h) * S], 15, 165, fill=col + (a,), width=int(4 * S))

def moneda_luz(d, g, x, y, r=16, alpha=255, col=GOLD):
    """Moneda de luz dorada (una buena obra que cae a tu cofre)."""
    if alpha <= 0: return
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=col + (int(alpha),), outline=(255, 245, 210, int(alpha)), width=int(2 * S))
    d.ellipse([(x - r * 0.45) * S, (y - r * 0.45) * S, (x + r * 0.45) * S, (y + r * 0.45) * S], outline=(200, 165, 90, int(alpha)), width=int(2 * S))
    g.ellipse([x - 3 * r, y - 3 * r, x + 3 * r, y + 3 * r], fill=(250, 220, 140, int(110 * alpha / 255)))

def cofre_luz(d, g, x, y, n, abre, t, alpha=255, gris=0.0, w=150, h=96):
    """Cofre bajo el suelo (objeto nuevo): n monedas de luz dentro; abre 0..1 levanta la tapa y deja salir la luz."""
    if alpha <= 0: return
    a = int(alpha)
    col = tuple(int(lerp(c, g_, gris)) for c, g_ in zip((214, 186, 120), (96, 94, 100)))
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - h / 2, y + h / 2
    if abre > 0:                                         # luz que sale
        g.ellipse([x - 160, y - 200 * abre - 60, x + 160, y + 30], fill=(250, 220, 140, int(150 * abre)))
        for i in range(min(n, 14)):
            cx = x - 50 + (i % 5) * 25; cy = y0 + 4 - (i // 5) * 14 - 14 * abre
            moneda_luz(d, g, cx, cy, r=12, alpha=alpha)
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=int(10 * S), fill=col + (a,), outline=(70, 55, 30, a), width=int(3 * S))
    d.line([(x0 * S, (y0 + 30) * S), (x1 * S, (y0 + 30) * S)], fill=(70, 55, 30, a), width=int(3 * S))
    lid = -abre * 54; ang = abre * 0.5
    d.rounded_rectangle([(x0 - 5) * S, (y0 - 30 + lid) * S, (x1 + 5) * S, (y0 + 2 + lid) * S], radius=int(12 * S), fill=col + (a,), outline=(70, 55, 30, a), width=int(3 * S))
    if abre < 0.3:
        d.rectangle([(x - 13) * S, (y0 - 6) * S, (x + 13) * S, (y0 + 20) * S], fill=(60, 60, 64, a))

# ---------------- piezas del 29 nov 2026 (pesadilla: nube de sueño, escupir/soplo; madre con velo, cargar peso) ----------------
NOCHE_MALA = (34, 28, 44)

def nube_sueno(d, cx, cy, k, t, hacia=None, alpha=255, oscuro=1.0, col=CREAM, fondo=NOCHE_MALA, seed=3):
    """Nube de sueño (bocadillo de pensamiento grande) sobre quien duerme. k 0..1 tamaño. hacia=(x, y) cabeza: burbujitas.
    Dibujar en una capa de new_layer() para que el relleno oscuro no lleve halo. Devuelve (rx, ry)."""
    if k <= 0.02 or alpha <= 0: return 0, 0
    a = int(alpha); rx, ry = 150 * k, 92 * k
    rnd = random.Random(seed)
    lobs = [(math.cos(2 * math.pi * i / 9), math.sin(2 * math.pi * i / 9)) for i in range(9)]
    rr = [44 + 8 * rnd.random() for _ in lobs]
    fill = tuple(int(lerp(c, f, oscuro)) for c, f in zip((40, 46, 58), fondo)) + (a,)
    for i, (ux, uy) in enumerate(lobs):                  # borde de la nube
        r = rr[i] * k * (1 + 0.04 * math.sin(t * 2 + i))
        px, py = cx + ux * rx * 0.9, cy + uy * ry * 0.85
        d.ellipse([(px - r - 3) * S, (py - r - 3) * S, (px + r + 3) * S, (py + r + 3) * S], fill=col + (int(a * 0.75),))
    for i, (ux, uy) in enumerate(lobs):
        r = rr[i] * k * (1 + 0.04 * math.sin(t * 2 + i))
        px, py = cx + ux * rx * 0.9, cy + uy * ry * 0.85
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=fill)
    d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=fill)
    if hacia:
        hx, hy = hacia
        for i, r in enumerate((14, 10, 7)):
            u = 0.35 + 0.22 * i; px, py = lerp(cx, hx, u), lerp(cy + ry, hy, u)
            r *= max(0.5, k)
            d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=fill, outline=col + (int(a * 0.75),), width=int(2 * S))
    return rx, ry

def rayo(d, x, y, h, alpha=255, col=(200, 90, 90), w=5):
    """Rayo en zigzag (miedo dentro de la pesadilla)."""
    if alpha <= 0: return
    pts = [(x, y), (x - 0.25 * h, y + 0.45 * h), (x + 0.05 * h, y + 0.45 * h), (x - 0.2 * h, y + h)]
    d.line([(a * S, b * S) for a, b in pts], fill=col + (int(alpha),), width=int(w * S), joint="curve")

def escupe(d, x, y, k, t, lado=-1, alpha=230, col=(190, 240, 235)):
    """Soplo leve hacia un lado (escupir levemente a la izquierda tras una pesadilla). k 0..1 progreso."""
    if k <= 0 or k >= 1 or alpha <= 0: return
    for i in range(3):
        u = max(0.0, min(1.0, k * 1.4 - i * 0.18))
        if u <= 0: continue
        px = x + lado * 70 * u; py = y + 12 * u + (i - 1) * 6
        r = 6 * (1 - 0.5 * u) + 2
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=col + (int(alpha * (1 - u)),))

INCORPORADO = dict(P["stand"])   # figura medio incorporada en la cama se hace con tumbar(k≈0.45)
MAYOR = dict(P["stand"]); MAYOR.update(head=(14, -286), neck=(10, -250), le=(-14, -200), lh=(-20, -140), re=(34, -198), rh=(40, -140))   # algo encorvada
CARGA = dict(P["stand"]); CARGA.update(head=(18, -272), neck=(14, -236), hip=(0, -126), le=(-4, -180), lh=(30, -150), re=(40, -184), rh=(62, -150), lk=(-10, -62), rk=(18, -62))  # carga peso delante, encorvada
LLEVA = dict(P["stand"]); LLEVA.update(le=(-6, -196), lh=(30, -172), re=(44, -198), rh=(66, -172))   # lleva algo delante, erguido

def velo(d, x, p, k=1.0, col=CREAM, alpha=255, y0=GY, linea=(24, 28, 36), ancho=58, cara=True, drape=30):
    """Pañuelo sobre la cabeza de una figura (madre). Dibujar DESPUÉS de mini_figure/figure con la misma pose y escala."""
    if alpha <= 0: return
    hx, hy = x + p["head"][0] * k, y0 + p["head"][1] * k
    nx, ny = x + p["neck"][0] * k, y0 + p["neck"][1] * k
    c = col + (int(alpha),); r = 40 * k
    d.ellipse([(hx - r) * S, (hy - r - 4 * k) * S, (hx + r) * S, (hy + r - 4 * k) * S], fill=c)
    d.polygon([((hx - r) * S, hy * S), ((hx + r) * S, hy * S), ((nx + ancho * k) * S, (ny + drape * k) * S), ((nx - ancho * k) * S, (ny + drape * k) * S)], fill=c)
    ri = 25 * k
    if cara: d.ellipse([(hx - ri) * S, (hy - ri + 4 * k) * S, (hx + ri) * S, (hy + ri + 4 * k) * S], outline=linea + (int(alpha * 0.8),), width=int(3 * S))

def madre(d, x, p, k=0.9, col=CREAM, alpha=255, gris=0.0):
    """Madre: figura con pañuelo. gris 0..1 la apaga (sola, triste)."""
    c = tuple(int(lerp(a, b, gris)) for a, b in zip(col, (120, 118, 128)))
    mini_figure(d, x, p, k=k, col=c, alpha=alpha)
    velo(d, x, p, k=k, col=c, alpha=alpha)

def corazon_luz(d, g, x, y, r, alpha=255, col=(150, 245, 238)):
    """Corazón pequeño de luz (cariño / dua de la madre)."""
    if alpha <= 0: return
    pts = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        px = 16 * math.sin(a) ** 3; py = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append(((x + px * r / 16) * S, (y + py * r / 16) * S))
    d.polygon(pts, fill=col + (int(alpha),))
    g.ellipse([x - 2.5 * r, y - 2.5 * r, x + 2.5 * r, y + 2.5 * r], fill=col + (int(120 * alpha / 255),))

# sentado en la cama (cadera en (0,0) sobre el colchón, piernas hacia la derecha; usar espejo() para el otro lado)
SENTADO_MIEDO = dict(head=(-2, -182), neck=(0, -144), hip=(0, -10), le=(22, -112), lh=(58, -66), re=(26, -114), rh=(64, -70), lk=(56, -66), lf=(112, -4), rk=(62, -62), rf=(118, -4))   # abraza las rodillas
SENTADO_MOVIL = dict(SENTADO_MIEDO); SENTADO_MOVIL.update(re=(30, -100), rh=(60, -128))
SENTADO_CANSADO = dict(head=(26, -160), neck=(20, -124), hip=(0, -10), le=(30, -96), lh=(60, -56), re=(34, -98), rh=(66, -58), lk=(56, -60), lf=(112, -4), rk=(62, -56), rf=(118, -4))  # encorvado
SENTADO_DUA = dict(head=(0, -184), neck=(0, -146), hip=(0, -10), le=(18, -114), lh=(44, -150), re=(24, -116), rh=(52, -146), lk=(64, -16), lf=(128, -8), rk=(66, -14), rf=(130, -6))     # manos delante (dua)

# ---------------- piezas del 30 nov 2026 (vaso con tapa y palito, el mundo en la balanza: casita, coche, oro, globo,
#                  dos rak'as de luz; poses BUSCA y AGARRA) ----------------
AGUA = (110, 170, 205)
AGUA_MALA = (52, 46, 64)
MADERA = (214, 178, 122)

def vaso(d, g, x, yb, oscuro=0.0, tapa=1.0, palito=0.0, brillo=0.0, t=0.0, alpha=255, col=CREAM, h=84, w0=46, w1=62):
    """Vaso de agua de pie en (x, yb) (base). oscuro 0..1 enturbia el agua con humo; tapa 0..1 baja la tapa desde arriba
    (0 = sin tapa); palito 0..1 deja caer un palito de madera atravesado encima; brillo 0..1 halo turquesa (bendecido)."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,)
    top = yb - h; lvl = yb - h * 0.72
    agua = tuple(int(lerp(p, q, oscuro)) for p, q in zip(AGUA, AGUA_MALA))
    # agua (trapecio interior)
    k = (lvl - top) / h
    wl = lerp(w1, w0, k) / 2 - 4
    d.polygon([((x - w0 / 2 + 4) * S, (yb - 4) * S), ((x + w0 / 2 - 4) * S, (yb - 4) * S), ((x + wl) * S, lvl * S), ((x - wl) * S, lvl * S)],
              fill=agua + (int(a * 0.85),))
    if oscuro > 0.05:                                  # remolinos de humo dentro del agua
        for i in range(3):
            ph = (t * 0.7 + i / 3) % 1
            cx = x + 10 * math.sin(t * 2 + i * 2); cy = yb - 12 - ph * (yb - lvl - 20)
            r = 6 + 5 * ph
            d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=(30, 26, 38, int(a * oscuro * 0.8)))
    else:
        d.line([((x - wl + 6) * S, (lvl + 6) * S), ((x - wl + 16) * S, (lvl + 6) * S)], fill=(230, 245, 250, int(a * 0.6)), width=int(3 * S))
    # cristal
    d.line([((x - w0 / 2) * S, yb * S), ((x - w1 / 2) * S, top * S)], fill=c, width=int(5 * S))
    d.line([((x + w0 / 2) * S, yb * S), ((x + w1 / 2) * S, top * S)], fill=c, width=int(5 * S))
    d.line([((x - w0 / 2) * S, yb * S), ((x + w0 / 2) * S, yb * S)], fill=c, width=int(6 * S))
    if tapa > 0.01:                                    # tapa que baja y encaja
        ty = top - 4 - 150 * (1 - tapa)
        ta = int(a * min(1, tapa * 2))
        d.rounded_rectangle([(x - w1 / 2 - 8) * S, (ty - 9) * S, (x + w1 / 2 + 8) * S, (ty + 3) * S], radius=4 * S, fill=col + (ta,))
        d.ellipse([(x - 8) * S, (ty - 20) * S, (x + 8) * S, (ty - 6) * S], fill=col + (ta,))
    if palito > 0.01:                                  # palito de madera que cae y queda atravesado
        py = top - 5 - 140 * (1 - palito); ang = 0.9 * (1 - palito) - 0.08
        L = 58
        dx, dy = L * math.cos(ang), L * math.sin(ang)
        d.line([((x - dx) * S, (py - dy) * S), ((x + dx) * S, (py + dy) * S)], fill=MADERA + (int(a * min(1, palito * 2)),), width=int(9 * S))
        d.line([((x + dx * 0.4) * S, (py + dy * 0.4) * S), ((x + dx * 0.4 + 10) * S, (py + dy * 0.4 - 14) * S)], fill=MADERA + (int(a * min(1, palito * 2)),), width=int(5 * S))
    if brillo > 0:
        g.ellipse([x - 70, top - 50, x + 70, yb + 20], fill=(120, 240, 235, int(130 * brillo)))

def mesita(d, cx, half=56, h=112, col=CREAM, alpha=255):
    """Mesita de noche (tablero + cajón). Devuelve la y del tablero."""
    c = col + (int(alpha),); y = GY - h
    d.line([((cx - half) * S, y * S), ((cx + half) * S, y * S)], fill=c, width=int(8 * S))
    d.rectangle([(cx - half + 10) * S, (y + 8) * S, (cx + half - 10) * S, (y + 50) * S], outline=c, width=int(4 * S))
    d.ellipse([(cx - 5) * S, (y + 25) * S, (cx + 5) * S, (y + 35) * S], fill=c)
    for sx in (-1, 1): d.line([((cx + sx * (half - 12)) * S, (y + 50) * S), ((cx + sx * (half - 12)) * S, GY * S)], fill=c, width=int(6 * S))
    return y

def casita(d, x, yb, k=1.0, alpha=255, col=CREAM, ventana_luz=0.0):
    """Casita pequeña (algo del mundo) con la base en (x, yb). k escala."""
    if alpha <= 0 or k <= 0: return
    c = col + (int(alpha),); w, hw, hr = 34 * k, 40 * k, 26 * k
    d.rectangle([(x - w) * S, (yb - hw) * S, (x + w) * S, yb * S], fill=(26, 30, 40, int(alpha)), outline=c, width=int(4 * S))
    d.polygon([((x - w - 8 * k) * S, (yb - hw) * S), ((x + w + 8 * k) * S, (yb - hw) * S), (x * S, (yb - hw - hr) * S)], fill=c)
    d.rectangle([(x - 8 * k) * S, (yb - 22 * k) * S, (x + 8 * k) * S, yb * S], fill=c)
    d.rectangle([(x + 14 * k) * S, (yb - 32 * k) * S, (x + 26 * k) * S, (yb - 20 * k) * S], fill=(250, 215, 140, int(alpha * (0.4 + 0.6 * ventana_luz))))

def coche(d, x, yb, k=1.0, alpha=255, col=CREAM):
    """Coche de líneas con la base de las ruedas en (x, yb)."""
    if alpha <= 0 or k <= 0: return
    c = col + (int(alpha),)
    d.rounded_rectangle([(x - 46 * k) * S, (yb - 30 * k) * S, (x + 46 * k) * S, (yb - 10 * k) * S], radius=int(6 * k * S), fill=c)
    d.polygon([((x - 26 * k) * S, (yb - 30 * k) * S), ((x - 14 * k) * S, (yb - 48 * k) * S), ((x + 18 * k) * S, (yb - 48 * k) * S), ((x + 30 * k) * S, (yb - 30 * k) * S)], fill=c)
    d.polygon([((x - 18 * k) * S, (yb - 32 * k) * S), ((x - 10 * k) * S, (yb - 44 * k) * S), ((x + 14 * k) * S, (yb - 44 * k) * S), ((x + 22 * k) * S, (yb - 32 * k) * S)], fill=(60, 90, 110, int(alpha)))
    for wx in (-26, 26):
        d.ellipse([(x + wx * k - 11 * k) * S, (yb - 21 * k) * S, (x + wx * k + 11 * k) * S, (yb + 1) * S], fill=(26, 30, 40, int(alpha)), outline=c, width=int(4 * S))

def oro(d, g, x, yb, n, alpha=255, r=20):
    """Montón de n monedas de oro apiladas con la base en (x, yb)."""
    if alpha <= 0 or n <= 0: return
    for i in range(int(n)):
        N.coin(d, x, yb - 6 - i * 10, alpha=int(alpha), r=r)
    g.ellipse([x - 40, yb - 20 - n * 10, x + 40, yb + 10], fill=(250, 215, 140, int(70 * alpha / 255)))

def globo(d, g, x, y, r, t, alpha=255, col=CREAM, gris=0.0):
    """El mundo entero: globo terráqueo de líneas (centro x, y; radio r) que gira despacio."""
    if alpha <= 0 or r <= 2: return
    a = int(alpha); c = col + (a,)
    mar_ = tuple(int(lerp(p, q, gris)) for p, q in zip((32, 72, 96), (60, 60, 68)))
    tierra = tuple(int(lerp(p, q, gris)) for p, q in zip((120, 190, 150), (100, 100, 106)))
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=mar_ + (a,))
    rnd = random.Random(5)
    for i in range(5):                                 # continentes que giran
        u = ((rnd.random() + t * 0.04) % 1) * 2 - 1
        vy = rnd.uniform(-0.6, 0.6)
        if abs(u) > 0.85: continue
        cx = x + u * r * 0.9; cy = y + vy * r
        rw = r * 0.28 * math.sqrt(1 - u * u) + 2; rh = r * 0.22
        d.ellipse([(cx - rw) * S, (cy - rh) * S, (cx + rw) * S, (cy + rh) * S], fill=tierra + (a,))
    for f in (-0.5, 0, 0.5):                           # paralelos
        yy = y + f * r; hw = r * math.sqrt(1 - f * f)
        d.line([((x - hw) * S, yy * S), ((x + hw) * S, yy * S)], fill=col + (int(a * 0.5),), width=int(2 * S))
    d.ellipse([(x - r * 0.45) * S, (y - r) * S, (x + r * 0.45) * S, (y + r) * S], outline=col + (int(a * 0.5),), width=int(2 * S))
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], outline=c, width=int(5 * S))
    if gris < 0.5: g.ellipse([x - r * 1.4, y - r * 1.4, x + r * 1.4, y + r * 1.4], fill=(120, 200, 220, int(60 * alpha / 255)))

def rakas_luz(d, g, x, yb, k=1.0, alpha=255, col=(150, 245, 238), brillo=1.0):
    """Las dos rak'as: dos figuritas de luz en postración, una junto a otra, con la base en (x, yb)."""
    if alpha <= 0 or k <= 0: return
    for dx in (-30, 30):
        mini_figure(d, x + dx * k + 34 * k * 0.35, a_sujud(1.0, izquierda=True), k=0.35 * k, col=col, alpha=alpha, y0=yb)
    g.ellipse([x - 90 * k, yb - 80 * k, x + 90 * k, yb + 20], fill=(120, 240, 235, int(150 * brillo * alpha / 255)))

# poses del 30 nov: mira a un lado y a otro buscando algo (usar con lerp hacia espejo), alarga los brazos para coger algo arriba
BUSCA = dict(P["stand"]); BUSCA.update(head=(14, -296), le=(-30, -210), lh=(-48, -160), re=(34, -214), rh=(58, -176))
AGARRA = dict(P["stand"]); AGARRA.update(head=(8, -302), le=(10, -280), lh=(40, -330), re=(40, -276), rh=(80, -320))

# ---------------- piezas del 1 dic 2026 (bocado de pan, mano de sombra que sale de la tierra, poses sentado recoger/levantar;
#                  pájaro, árbol que crece con frutas, estrella de luz que sube, hoyo con semilla, pose plantar) ----------------
PAN = (222, 184, 124)

def bocado(d, g, x, y, alpha=255, brillo=0.0, sucio=0.0, r=18, col=PAN):
    """Trozo de pan (bocado) apoyado con la base en (x, y): miga clara y corteza dorada arriba. sucio 0..1 le pone polvo de tierra;
    brillo 0..1 lo vuelve dorado con halo (baraka)."""
    if alpha <= 0: return
    a = int(alpha)
    c = tuple(int(lerp(p, q, brillo)) for p, q in zip((240, 226, 196), (255, 236, 170)))
    k = tuple(int(lerp(p, q, brillo)) for p, q in zip((200, 150, 86), (250, 205, 110)))
    d.rounded_rectangle([(x - r * 1.2) * S, (y - r * 1.25) * S, (x + r * 1.2) * S, y * S], radius=int(r * 0.45 * S), fill=c + (a,))
    d.arc([(x - r * 1.2) * S, (y - r * 1.25) * S, (x + r * 1.2) * S, (y + r * 0.6) * S], 195, 345, fill=k + (a,), width=int(5 * S))   # corteza
    d.line([((x + r * 1.15) * S, (y - r * 0.9) * S), ((x + r * 1.15) * S, (y - 2) * S)], fill=k + (a,), width=int(5 * S))
    if sucio > 0:
        for dx, dy in ((-0.9, -0.15), (-0.5, -0.4), (-0.1, -0.2), (0.3, -0.5), (0.6, -0.15), (-0.7, -0.7), (0.1, -0.8), (0.8, -0.6)):
            d.ellipse([(x + dx * r - 2) * S, (y + dy * r - 2) * S, (x + dx * r + 2) * S, (y + dy * r + 2) * S], fill=(96, 84, 74, int(a * sucio)))
    if brillo > 0:
        g.ellipse([x - 70 * brillo - 20, y - 70 * brillo - 30, x + 70 * brillo + 20, y + 70 * brillo], fill=(250, 220, 140, int(170 * brillo * alpha / 255)))

def mano_sombra(d, x, k, t, alpha=230, col=(96, 86, 118), agarra=0.0, alto=130):
    """Brazo de humo que SALE de la tierra en x (k 0..1 = cuánto asoma); agarra 0..1 cierra los dedos. Dibujar en capa new_layer()."""
    if k <= 0 or alpha <= 0: return
    a = int(alpha); top = GY - alto * k
    sw = 6 * math.sin(t * 4)
    pts = [(x + sw * u, GY + 20 - (GY + 20 - top) * u) for u in (0, 0.33, 0.66, 1.0)]
    d.line([(px * S, py * S) for px, py in pts], fill=col + (a,), width=int(30 * S), joint="curve")
    hx, hy = pts[-1]
    d.ellipse([(hx - 26) * S, (hy - 22) * S, (hx + 26) * S, (hy + 22) * S], fill=col + (a,))
    for i, ang in enumerate((-2.5, -1.95, -1.4, -0.85)):                      # dedos de humo (abanico hacia arriba que se cierra)
        ang2 = lerp(ang, -1.6 + (i - 1.5) * 0.12, agarra); L = 44 * (1 - 0.4 * agarra)
        d.line([(hx * S, hy * S), ((hx + math.cos(ang2) * L) * S, (hy + math.sin(ang2) * L) * S)], fill=col + (a,), width=int(11 * S))
    for i in range(4):                                                         # humo que se desprende
        ph = (t * 0.7 + i / 4) % 1
        px = hx + 14 * math.sin(t * 2 + i * 2); py = hy - 20 - ph * 60
        r = 7 + 6 * ph
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=col + (int(a * 0.6 * (1 - ph)),))

def _sent():
    return dict(head=(12, -206), neck=(4, -168), hip=(-10, -40), le=(22, -110), lh=(50, -56), re=(64, -90), rh=(118, -20),
                lk=(48, -40), lf=(18, -6), rk=(38, -30), rf=(4, -4))
RECOGE = _sent(); RECOGE.update(head=(54, -180), neck=(38, -146), re=(122, -72), rh=(206, -14))     # sentado, se inclina a recoger algo del suelo (mano en x+206)
LEVANTA = _sent(); LEVANTA.update(re=(52, -184), rh=(84, -254), head=(10, -210))                  # sentado, levanta algo en la mano (mano en x+84, GY-254)
SOPLA = _sent(); SOPLA.update(re=(62, -132), rh=(70, -176))                                       # sentado, sostiene algo delante de la boca (mano en x+70, GY-176)

def pajaro(d, x, y, t, k=1.0, alpha=255, col=CREAM, aleteo=1.0, lado=1):
    """Pájaro de trazo (cuerpo + alas en V que aletean). lado=1 mira a la derecha."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,)
    w = math.sin(t * 14) * aleteo
    d.ellipse([(x - 16 * k) * S, (y - 8 * k) * S, (x + 16 * k) * S, (y + 8 * k) * S], fill=c)
    d.ellipse([(x + lado * 14 * k - 7 * k) * S, (y - 14 * k) * S, (x + lado * 14 * k + 7 * k) * S, (y) * S], fill=c)
    d.polygon([((x + lado * 20 * k) * S, (y - 9 * k) * S), ((x + lado * 30 * k) * S, (y - 5 * k) * S), ((x + lado * 20 * k) * S, (y - 3 * k) * S)], fill=GOLD + (a,))
    for sg in (-1, 1):
        d.line([((x - 2 * k) * S, (y - 3 * k) * S), ((x - 8 * k + sg * 22 * k * 0.3) * S, (y - (6 + 26 * w) * k) * S), ((x - 14 * k + sg * 10 * k) * S, (y - (2 + 30 * w) * k) * S)],
               fill=c, width=int(5 * k * S), joint="curve")
    d.line([((x - lado * 14 * k) * S, y * S), ((x - lado * 28 * k) * S, (y + 4 * k) * S)], fill=c, width=int(5 * k * S))

def arbol(d, g, x, h, copa, t, frutas=(), col=CREAM, luz=0.0):
    """Árbol de trazo: tronco de altura h y copa (0..1) con frutas doradas en posiciones relativas a la copa.
    Devuelve (cx, cy, r) de la copa. frutas: lista de (dx, dy, alpha)."""
    if h <= 1: return x, GY, 0
    d.line([(x * S, GY * S), (x * S, (GY - h) * S)], fill=col + (255,), width=int(lerp(6, 18, min(1, h / 380)) * S))
    if h < 150 and copa < 0.2:
        lk = min(1, h / 120)
        for sgn in (-1, 1):
            d.ellipse([(x + sgn * 30 * lk - 24 * lk) * S, (GY - h + 4 - 11 * lk) * S, (x + sgn * 30 * lk + 24 * lk) * S, (GY - h + 4 + 11 * lk) * S], fill=col + (255,))
    cx, cy = x, GY - h - 30
    if copa > 0:
        for i, ang in enumerate((-2.4, -0.7)):
            L = 70 * copa
            d.line([(x * S, (GY - h * 0.7) * S), ((x + math.cos(ang) * L) * S, (GY - h * 0.7 + math.sin(ang) * L) * S)], fill=col + (255,), width=int(8 * S))
        canopy(d, cx, cy, copa * 0.78)
        if luz > 0: g.ellipse([cx - 220, cy - 170, cx + 220, cy + 190], fill=(110, 235, 220, int(90 * luz)))
    for fx, fy, fa in frutas:
        if fa > 0: fruta_arbol(d, g, cx + fx, cy + fy, alpha=fa)
    return cx, cy, 150 * copa * 0.78

def fruta_arbol(d, g, x, y, r=14, alpha=255):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=GOLD + (int(alpha),), outline=(170, 130, 70, int(alpha)), width=int(2 * S))
    d.line([(x * S, (y - r) * S), ((x + 3) * S, (y - r - 7) * S)], fill=(150, 120, 70, int(alpha)), width=int(3 * S))
    g.ellipse([x - 26, y - 26, x + 26, y + 26], fill=(250, 220, 140, int(80 * alpha / 255)))

def estrella_sube(d, g, t, t0, x0, y0, x1, y1, dur=1.6, r=12):
    """Estrella de luz que nace en (x0, y0), sube con estela y se queda fija en (x1, y1) titilando (una sadaqa que queda para siempre)."""
    if t < t0: return
    k = seg(t, t0, t0 + dur)
    def pos(u): return lerp(x0, x1, u) + 30 * math.sin(u * 5), lerp(y0, y1, u)
    for j in range(16 if k < 1 else 0):
        u = max(0.0, k - j * 0.02); px, py = pos(u); rr = 8 * (1 - j / 16) + 1
        d.ellipse([(px - rr) * S, (py - rr) * S, (px + rr) * S, (py + rr) * S], fill=(200, 255, 248, int(200 * (1 - j / 16))))
    px, py = pos(k); tw = 1 + 0.25 * math.sin(t * 5 + x1)
    rr = r * tw
    d.polygon([(px * S, (py - rr * 1.6) * S), ((px + rr * 0.35) * S, (py - rr * 0.35) * S), ((px + rr * 1.6) * S, py * S), ((px + rr * 0.35) * S, (py + rr * 0.35) * S),
               (px * S, (py + rr * 1.6) * S), ((px - rr * 0.35) * S, (py + rr * 0.35) * S), ((px - rr * 1.6) * S, py * S), ((px - rr * 0.35) * S, (py - rr * 0.35) * S)],
              fill=(215, 255, 250, 255))
    g.ellipse([px - 40, py - 40, px + 40, py + 40], fill=(120, 245, 238, 170))

def hoyo(d, x, k, alpha=255, col=(40, 34, 30)):
    """Hoyo pequeño en la tierra (para plantar). k 0..1 abierto; 0 = tapado."""
    if k <= 0: return
    d.chord([(x - 34) * S, (GY - 4) * S, (x + 34) * S, (GY + 30 * k) * S], 0, 180, fill=col + (int(alpha),))
    d.ellipse([(x + 30) * S, (GY - 14 * k) * S, (x + 56) * S, (GY + 2) * S], fill=(90, 78, 66, int(alpha)))      # montoncito de tierra

PLANTA = dict(P["stand"]); PLANTA.update(head=(34, -236), neck=(26, -200), hip=(-6, -104), le=(46, -150), lh=(74, -40), re=(56, -146), rh=(86, -36),
                                         lk=(36, -60), lf=(4, 0), rk=(22, -40), rf=(-30, 0))   # agachado plantando (manos en x+80, GY-38)

# ---------------- piezas del 30 nov 2026 (sacudir la cama; dua por el amigo: alas de luz del ángel, burbuja del amigo) ----------------
SACUDE = dict(P["stand"]); SACUDE.update(head=(10, -298), le=(20, -214), lh=(70, -200), re=(36, -212), rh=(86, -196))   # sujeta la sábana con las dos manos hacia la derecha (manos en x+80, GY-198)

def sabana(d, x0, y0, x1, y1, k, t, alpha=255, col=(70, 84, 98), borde=CREAM):
    """Sábana que se sacude: tira de tela desde las manos (x0, y0) hasta (x1, y1) con ondas que viajan (k 0..1 = fuerza)."""
    if alpha <= 0: return
    n = 26; top, bot = [], []
    for i in range(n + 1):
        u = i / n
        amp = 46 * k * math.sin(math.pi * u) * (0.6 + 0.4 * u)
        yy = lerp(y0, y1, u) + amp * math.sin(u * 7 - t * 16)
        xx = lerp(x0, x1, u)
        top.append((xx * S, (yy - 9) * S)); bot.append((xx * S, (yy + 9) * S))
    d.polygon(top + bot[::-1], fill=col + (int(alpha),))
    d.line(top, fill=borde + (int(alpha * 0.85),), width=int(3 * S), joint="curve")

def polvo_sube(d, x0, x1, y, t, t0, dur=1.6, n=18, col=(170, 160, 185), seed=3):
    """Motas de polvo/humo que saltan de una tela sacudida (entre x0 y x1)."""
    if not (t0 <= t < t0 + dur): return
    rnd = random.Random(seed); u = (t - t0) / dur
    for i in range(n):
        px = rnd.uniform(x0, x1) + rnd.uniform(-30, 30) * u; py = y - rnd.uniform(40, 200) * u
        r = rnd.uniform(3, 7) * (1 - 0.6 * u)
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=col + (int(220 * (1 - u)),))

def sombra_trepa(d, x0, x1, y1, u, rise, alpha, t, k=0.34, seed=0, col=(96, 86, 118)):
    """Sombra pequeña que sale de la tierra en x0 y se sube a una cama/mueble (x1, y1). rise 0..1 sale; u 0..1 trepa."""
    if rise <= 0 or alpha <= 0: return
    if u <= 0: sombra_sale(d, x0, k, rise, alpha, t, seed=seed, col=col); return
    x = lerp(x0, x1, u); y = lerp(GY, y1, u) - 60 * math.sin(math.pi * u)
    sombra(d, x, k, alpha, t + seed, y0=y, col=col)

def alas_luz(d, g, x, y, k, t, alpha=255, col=(150, 245, 238), tam=1.0):
    """Presencia del ángel SIN cuerpo ni rostro: dos alas de luz abiertas a la altura de los hombros (x, y). k 0..1 se abren."""
    if k <= 0 or alpha <= 0: return
    a = int(alpha); L = 230 * tam * (0.35 + 0.65 * k); bat = 0.06 * math.sin(t * 2.2)
    for lado in (-1, 1):
        def P_(u, v):   # u a lo largo del ala (0 hombro → 1 punta), v hacia abajo (0 borde superior)
            ang = math.radians(28 * (0.4 + 0.6 * k)) + bat
            bx = 20 + L * u; by = -L * 0.55 * math.sin(math.pi * 0.5 * u) * math.cos(ang) * 1.0 - L * 0.25 * u * math.sin(ang)
            return (x + lado * bx, y + by + v)
        # plumas largas (de la punta hacia dentro): gotas alargadas que cuelgan del borde superior
        for f in range(8):
            u = 1 - f / 9
            hx, hy = P_(u, 0)
            fl = (40 + 120 * u ** 0.8) * (0.4 + 0.6 * k)
            sway = 6 * math.sin(t * 2 + f)
            tipx, tipy = hx + lado * (12 + 26 * u) + sway, hy + fl
            w = 16 + 6 * u
            pts = [(hx - lado * w * 0.2, hy), (hx + lado * w, hy + fl * 0.3), (tipx, tipy), (hx - lado * w * 0.6, hy + fl * 0.5)]
            d.polygon([(p * S, q * S) for p, q in pts], fill=col + (int(a * (0.30 + 0.25 * u)),), outline=(225, 255, 250, int(a * 0.8)))
        # borde superior del ala (arco) y cobertoras
        top = [P_(i / 20, 0) for i in range(21)]
        low = [P_(i / 20, 34 + 10 * math.sin(i * 1.6)) for i in range(21)][::-1]
        d.polygon([(p * S, q * S) for p, q in top + low], fill=col + (int(a * 0.55),))
        d.line([(p * S, q * S) for p, q in top], fill=(230, 255, 252, a), width=int(5 * S), joint="curve")
    r = 12 * (0.5 + 0.5 * k)
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(230, 255, 252, a))
    g.ellipse([x - 260 * k * tam, y - 200 * k * tam, x + 260 * k * tam, y + 160 * k * tam], fill=(90, 235, 228, int(110 * k * alpha / 255)))

def burbuja_amigo(d, g, x, y, r, t, pena=1.0, alpha=255, hacia=None, col=CREAM, fondo=(18, 22, 30)):
    """Burbuja de pensamiento redonda con el amigo que lo está pasando mal dentro (pena 1 = nube y lluvia; 0 = alegre con luz)."""
    if alpha <= 0: return
    a = int(alpha)
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fondo + (a,), outline=col + (a,), width=int(3 * S))
    if hacia:
        hx, hy = hacia
        for i, rr in enumerate((11, 8, 5)):
            u = 0.3 + 0.22 * i; px, py = lerp(x, hx, u), lerp(y + r, hy, u)
            d.ellipse([(px - rr) * S, (py - rr) * S, (px + rr) * S, (py + rr) * S], fill=fondo + (a,), outline=col + (a,), width=int(2 * S))
    gris = tuple(int(lerp(c1, c2, pena * 0.5)) for c1, c2 in zip(col, (120, 118, 128)))
    pose = lerp_pose(P["joy"], P["sad"], pena)
    mini_figure(d, x - 4, pose, k=0.36 * r / 100, col=gris, alpha=a, y0=y + 0.62 * r)
    if pena > 0.05:
        cx, cy = x, y - 0.48 * r
        for bx, by, br in ((-26, 4, 20), (0, -6, 26), (26, 4, 20)):
            d.ellipse([(cx + bx - br) * S, (cy + by - br) * S, (cx + bx + br) * S, (cy + by + br) * S], fill=(78, 82, 98, int(a * pena)))
        for i in range(5):
            ph = (t * 1.3 + i * 0.21) % 1; lx = cx - 30 + i * 15; ly = cy + 20 + ph * 0.5 * r
            d.line([(lx * S, ly * S), ((lx - 2) * S, (ly + 12) * S)], fill=(150, 170, 190, int(a * pena * (1 - ph))), width=int(2 * S))
    if pena < 0.95:
        g.ellipse([x - r, y - r, x + r, y + r], fill=(90, 235, 228, int(90 * (1 - pena) * alpha / 255)))

# ---------------- piezas del 3 dic 2026 (tele que parpadea, atril con el Corán abierto, ondas de recitación,
#                  sombra que huye, rollos que se despliegan, tarjeta de luz; poses LEE, VE_TELE, CABIZBAJO) ----------------
def tele(d, g, x, yb, t, on=1.0, alpha=255, col=CREAM, w=118, h=80):
    """Tele encendida sobre un mueble bajo (x centro, yb = suelo). La pantalla parpadea en gris azulado frío."""
    a = int(alpha); c = col + (a,)
    d.rectangle([(x - w / 2 - 6) * S, (yb - 56) * S, (x + w / 2 + 6) * S, yb * S], outline=c, width=int(4 * S))
    y1 = yb - 62; y0 = y1 - h
    fl = 0.55 + 0.25 * math.sin(t * 17) * math.sin(t * 5.3) + 0.2 * math.sin(t * 31)
    scr = (int(90 + 50 * fl), int(110 + 50 * fl), int(150 + 50 * fl))
    d.rectangle([(x - w / 2) * S, y0 * S, (x + w / 2) * S, y1 * S], fill=scr + (int(a * (0.25 + 0.6 * on)),), outline=c, width=int(5 * S))
    for i in range(5):                                   # rayas de "ruido"
        yy = y0 + 10 + ((t * 70 + i * 17) % (h - 20))
        d.line([((x - w / 2 + 8) * S, yy * S), ((x + w / 2 - 8) * S, yy * S)], fill=(200, 210, 230, int(a * 0.35 * on)), width=int(2 * S))
    d.line([(x * S, y1 * S), (x * S, (yb - 56) * S)], fill=c, width=int(4 * S))
    if on > 0: g.ellipse([x - 150, y0 - 90, x + 150, y1 + 80], fill=(120, 140, 200, int(70 * on * (0.7 + 0.3 * fl))))

def atril(d, g, x, yb, t, luz=1.0, alpha=255, col=CREAM):
    """Atril de madera en X (rahl) con el Corán abierto encima; luz 0..1 lo hace brillar (se está recitando)."""
    a = int(alpha); c = col + (a,)
    d.line([((x - 46) * S, yb * S), ((x + 30) * S, (yb - 74) * S)], fill=c, width=int(6 * S))
    d.line([((x + 46) * S, yb * S), ((x - 30) * S, (yb - 74) * S)], fill=c, width=int(6 * S))
    cy = yb - 82
    for sg in (-1, 1):                                   # dos páginas abiertas
        pts = [(x, cy + 6), (x + sg * 64, cy - 8), (x + sg * 62, cy - 40), (x, cy - 26)]
        d.polygon([(p * S, q * S) for p, q in pts], fill=(250, 240, 215, int(a * (0.55 + 0.45 * luz))), outline=c)
        for k in range(3):
            yy = cy - 20 + 8 * k
            d.line([((x + sg * 12) * S, (yy - 2) * S), ((x + sg * 52) * S, (yy - 9) * S)], fill=(120, 110, 90, int(a * 0.8)), width=int(2 * S))
    if luz > 0: g.ellipse([x - 120, cy - 120, x + 120, cy + 70], fill=(120, 240, 235, int(130 * luz)))

def ondas(d, g, x, y, t, k, rmax=330, n=3, periodo=2.4, col=(130, 240, 232), alpha=255, arco=(200, 340)):
    """Ondas de luz (la recitación) que salen de (x, y) y se expanden; k 0..1 intensidad. Con estrellitas de 8 puntas en el borde."""
    if k <= 0: return
    for i in range(n):
        ph = ((t / periodo) + i / n) % 1
        r = 40 + ph * rmax; a = int(alpha * k * (1 - ph) * 0.9)
        if a <= 2: continue
        d.arc([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], arco[0], arco[1], fill=col + (a,), width=int(4 * S))
        for j in range(3):
            ang = math.radians(lerp(arco[0] + 15, arco[1] - 15, (j + 0.5) / 3) + 10 * i)
            star8(d, x + r * math.cos(ang), y + r * math.sin(ang), 7, t + j, alpha=a)
    g.ellipse([x - rmax * 0.6, y - rmax * 0.6, x + rmax * 0.6, y + rmax * 0.4], fill=(90, 235, 228, int(60 * k)))

def sombra_huye(d, x0, x1, u, alpha, t, k=0.5, seed=0, hunde=0.0, col=(96, 86, 118)):
    """Sombra que HUYE de x0 a x1 (u 0..1, rápido) inclinada y con estela; hunde 0..1 la mete en la tierra."""
    if alpha <= 0: return
    x = lerp(x0, x1, u)
    for j in range(4):                                   # estela
        xe = x + (x0 - x1) * 0.06 * (j + 1) * min(1, u * 4) * (1 - u)
        sombra(d, xe, k * (1 - 0.12 * j), alpha * 0.22 * (1 - u), t + seed + j, col=col, y0=GY + 280 * k * hunde)
    sombra(d, x, k, alpha, t + seed, col=col, y0=GY + 280 * k * hunde)

LEE = dict(head=(26, -200), neck=(14, -164), hip=(-10, -40), le=(46, -118), lh=(92, -112), re=(54, -112), rh=(100, -106),
           lk=(48, -40), lf=(18, -6), rk=(38, -30), rf=(4, -4))            # sentado, lee/recita ante el atril (manos en x+96, GY-110)
VE_TELE = dict(head=(4, -206), neck=(0, -168), hip=(-10, -40), le=(26, -110), lh=(54, -58), re=(30, -108), rh=(60, -60),
               lk=(48, -40), lf=(18, -6), rk=(38, -30), rf=(4, -4))        # sentado mirando la tele
CABIZBAJO = dict(VE_TELE); CABIZBAJO.update(head=(30, -168), neck=(20, -136), le=(34, -92), lh=(60, -50), re=(38, -94), rh=(66, -52))

PAPEL = (226, 214, 190)
def rollo(d, x, y, largo, t, alpha=255, col=PAPEL, lineas=(96, 84, 92), alto=34, dir_=-1, ondula=1.0, seed=0):
    """Rollo de escritura que se DESPLIEGA desde (x, y) hacia dir_ (−1 izquierda) una longitud 'largo'; con líneas de texto."""
    if alpha <= 0: return
    a = int(alpha); rnd = random.Random(seed)
    if largo > 4:
        n = max(2, int(largo / 22))
        top = [(x + dir_ * largo * i / n, y - alto / 2 + 6 * ondula * math.sin(i * 0.7 + t * 1.5 + seed)) for i in range(n + 1)]
        bot = [(px, py + alto) for px, py in top][::-1]
        d.polygon([(p * S, q * S) for p, q in top + bot], fill=col + (int(a * 0.92),))
        for i in range(n):
            px, py = top[i]
            for k in range(2):
                ln = rnd.uniform(8, 16)
                d.line([((px + dir_ * 3) * S, (py + 10 + 12 * k) * S), ((px + dir_ * (3 + ln)) * S, (py + 10 + 12 * k) * S)], fill=lineas + (int(a * 0.85),), width=int(2 * S))
        ex, ey = top[-1]
        d.ellipse([(ex - 9) * S, (ey - 2) * S, (ex + 9) * S, (ey + alto + 2) * S], fill=col + (a,), outline=lineas + (a,), width=int(2 * S))
    d.ellipse([(x - 13) * S, (y - alto / 2 - 4) * S, (x + 13) * S, (y + alto / 2 + 4) * S], fill=col + (a,), outline=lineas + (a,), width=int(3 * S))

def rollo_cerrado(d, x, y, alpha=255, rot=0.0, col=PAPEL, l=58, r=12, lineas=(96, 84, 92)):
    """Rollo enrollado (cilindro tumbado) en (x, y), girado rot rad; para apilar en un plato o hacerlos volar."""
    if alpha <= 0: return
    a = int(alpha); cr, sr = math.cos(rot), math.sin(rot)
    def q(u, v): return ((x + u * cr - v * sr) * S, (y + u * sr + v * cr) * S)
    d.polygon([q(-l / 2, -r), q(l / 2, -r), q(l / 2, r), q(-l / 2, r)], fill=col + (a,), outline=lineas + (a,))
    d.line([q(-l / 2 + 6, 0), q(l / 2 - 6, 0)], fill=lineas + (int(a * 0.6),), width=int(2 * S))
    for u in (-l / 2, l / 2):
        cx_, cy_ = q(u, 0)
        d.ellipse([cx_ - r * S * 0.55, cy_ - r * S, cx_ + r * S * 0.55, cy_ + r * S], fill=col + (a,), outline=lineas + (a,), width=int(2 * S))

def tarjeta(d, g, x, y, k, t, brillo=0.0, alpha=255, w=96, h=60, col=(250, 242, 220), txt=True):
    """Tarjeta pequeña (la shahada) centrada en (x, y); k escala; brillo 0..1 la enciende en turquesa-dorado."""
    if alpha <= 0 or k <= 0: return
    a = int(alpha); w2, h2 = w * k / 2, h * k / 2
    d.rounded_rectangle([(x - w2) * S, (y - h2) * S, (x + w2) * S, (y + h2) * S], radius=int(6 * k * S), fill=col + (a,), outline=(255, 230, 160, a), width=int(3 * S))
    if txt:
        for i, ln in enumerate((0.62, 0.86, 0.48)):
            yy = y - h2 + h * k * (0.3 + 0.2 * i)
            d.line([((x - w2 * ln) * S, yy * S), ((x + w2 * ln) * S, yy * S)], fill=(40, 120, 120, a), width=int(max(2, 3 * k) * S))
    star8(d, x, y - h2 - 12 * k, 8 * k, t * 0.6, alpha=int(a * (0.4 + 0.6 * brillo)))
    g.ellipse([x - 90 * k, y - 80 * k, x + 90 * k, y + 80 * k], fill=(120, 240, 230, int((50 + 170 * brillo) * alpha / 255)))

# ---------------- piezas del 4 dic 2026 (tienda de campaña, maleta, cerco de luz, animales de rebaño) ----------------
LONA = (24, 30, 38)
def tienda(d, g, x, w=260, h=200, luz=0.0, hundida=0.0, alpha=255, col=CREAM, fondo=LONA):
    """Tienda de campaña triangular con la puerta abierta (luz 0..1 enciende el interior; hundida 0..1 la deja caída)."""
    a = int(alpha); c = col + (a,)
    ax, ay = x + 18 * hundida, GY - h * (1 - 0.22 * hundida)
    pts = [(x - w / 2, GY), (ax, ay), (x + w / 2, GY)]
    d.polygon([(p * S, q * S) for p, q in pts], fill=fondo + (a,), outline=c, width=int(4 * S))
    dw = w * 0.2; dh = h * 0.62
    door = [(x - dw, GY), (lerp(x, ax, 0.6), GY - dh * (1 - 0.15 * hundida)), (x + dw, GY)]
    ic = tuple(int(lerp(8, v, luz)) for v in (250, 215, 140))
    d.polygon([(p * S, q * S) for p, q in door], fill=ic + (a,), outline=c, width=int(3 * S))
    d.line([(ax * S, ay * S), (ax * S, (ay - 22) * S)], fill=c, width=int(5 * S))
    for sx in (-1, 1):                                   # vientos y piquetas
        px = x + sx * (w / 2 + 46)
        d.line([(lerp(ax, x + sx * w / 2, 0.25) * S, lerp(ay, GY, 0.25) * S), (px * S, GY * S)], fill=col + (int(a * 0.55),), width=int(2 * S))
        d.line([(px * S, (GY - 10) * S), (px * S, (GY + 6) * S)], fill=c, width=int(4 * S))
    if luz > 0: g.polygon([(p, q) for p, q in door], fill=(250, 215, 140, int(110 * luz)))

def maleta(d, x, yb, alpha=255, col=CREAM, w=74, h=56, fondo=(40, 48, 60)):
    """Maleta con asa: x centro, yb base (si se lleva en la mano, asa en (x, yb - h - 16))."""
    a = int(alpha); c = col + (a,)
    d.rounded_rectangle([(x - w / 2) * S, (yb - h) * S, (x + w / 2) * S, yb * S], radius=8 * S, fill=fondo + (a,), outline=c, width=int(4 * S))
    d.rounded_rectangle([(x - 14) * S, (yb - h - 16) * S, (x + 14) * S, (yb - h + 2) * S], radius=6 * S, outline=c, width=int(4 * S))
    for xx in (x - w / 4, x + w / 4): d.line([(xx * S, (yb - h + 6) * S), (xx * S, (yb - 6) * S)], fill=col + (int(a * 0.6),), width=int(3 * S))

CON_MALETA = dict(P["stand"]); CON_MALETA.update(re=(30, -206), rh=(44, -146))      # de pie, la mano derecha baja agarra el asa (maleta en x+44, base GY-74)

def cerco_luz(d, g, cx, rx, k, t, pulso=0.0, ry=46, n=16, alto=170, col=(130, 240, 232)):
    """Cerco de luz en el suelo: anillo elíptico + columnas de luz alrededor (k 0..1 se levanta; pulso 0..1 destello)."""
    if k <= 0: return
    a = int(210 * k * (0.85 + 0.15 * math.sin(t * 3)) + 45 * pulso)
    rr = rx * (0.5 + 0.5 * k)
    d.ellipse([(cx - rr) * S, (GY - ry) * S, (cx + rr) * S, (GY + ry) * S], outline=col + (min(255, a),), width=int(4 * S))
    for i in range(n):
        ang = 2 * math.pi * i / n + t * 0.25
        px, py = cx + rr * math.cos(ang), GY + ry * math.sin(ang)
        hh = alto * k * (0.75 + 0.25 * math.sin(t * 2.4 + i)) * (1 + 0.4 * pulso)
        for j in range(6):
            y0, y1 = py - hh * j / 6, py - hh * (j + 1) / 6
            d.line([(px * S, y0 * S), (px * S, y1 * S)], fill=col + (int(min(255, a) * (1 - j / 6) * 0.9),), width=int(4 * S))
        d.ellipse([(px - 4) * S, (py - 4) * S, (px + 4) * S, (py + 4) * S], fill=(225, 255, 250, min(255, a)))
    g.ellipse([cx - rr, GY - alto * k * 1.1, cx + rr, GY + ry], fill=col + (int((40 + 60 * pulso) * k),))

def animal(d, kind, x, k=1.0, t=0.0, alpha=255, lado=1, gris=0.0, col=CREAM, fondo=LONA, andar=0.0, seed=0):
    """Animal de trazo con los pies en el suelo: kind 'camello', 'vaca' u 'oveja'. lado=1 mira a la derecha. gris 0..1 lo apaga."""
    if alpha <= 0 or k <= 0: return
    c0 = tuple(int(lerp(a, b, gris)) for a, b in zip(col, (110, 108, 118)))
    a = int(alpha); c = c0 + (a,); w = max(3, 9 * k) * S
    X = lambda px: (x + lado * px * k) * S
    Y = lambda py: (GY + py * k) * S
    sw = math.sin(t * 6 + seed) * andar
    if kind == "oveja":
        legs, by = (-22, -8, 10, 24), -54
        for i, lx in enumerate(legs): d.line([(X(lx), Y(by + 10)), (X(lx + (6 if i % 2 else -6) * sw), Y(0))], fill=c, width=int(w))
        for bx, byy, r in ((-24, -6, 24), (0, -16, 28), (24, -6, 24), (-10, 10, 22), (14, 10, 22), (0, 0, 26)):
            d.ellipse([X(bx) - r * k * S, Y(by + byy) - r * k * S, X(bx) + r * k * S, Y(by + byy) + r * k * S], fill=c)
        hx, hy = 46, by - 16
        d.ellipse([X(hx) - 15 * k * S, Y(hy) - 12 * k * S, X(hx) + 15 * k * S, Y(hy) + 12 * k * S], fill=(46, 50, 60, a), outline=c, width=int(3 * k * S))
        return
    if kind == "vaca":
        y0, y1, bx0, bx1 = -118, -66, -62, 52
        legs = (-52, -36, 32, 46)
    else:  # camello
        y0, y1, bx0, bx1 = -150, -104, -58, 50
        legs = (-48, -34, 30, 44)
    for i, lx in enumerate(legs):
        d.line([(X(lx), Y(y1 - 4)), (X(lx + (8 if i % 2 else -8) * sw), Y(0))], fill=c, width=int(w))
    box = sorted([X(bx0), X(bx1)])
    d.rounded_rectangle([box[0], Y(y0), box[1], Y(y1)], radius=int(20 * k * S), fill=fondo + (a,), outline=c, width=int(w * 0.6))
    if kind == "camello":
        d.chord([X(-40) if lado > 0 else X(30), Y(y0 - 52), X(30) if lado > 0 else X(-40), Y(y0 + 40)], 180, 360, fill=fondo + (a,), outline=c, width=int(w * 0.6))
        pts = [(46, -140), (80, -150), (96, -196), (112, -214)]
        d.line([(X(px), Y(py)) for px, py in pts], fill=c, width=int(w * 1.2), joint="curve")
        hx0, hx1 = sorted([X(104), X(146)])
        d.ellipse([hx0, Y(-228), hx1, Y(-204)], fill=c)
        d.line([(X(-58), Y(-138)), (X(-70), Y(-104))], fill=c, width=int(w * 0.5))
    else:
        d.line([(X(50), Y(-108)), (X(70), Y(-128))], fill=c, width=int(w))
        d.rounded_rectangle(sorted([X(62), X(96)]) and [min(X(62), X(96)), Y(-146), max(X(62), X(96)), Y(-118)], radius=int(10 * k * S), fill=c)
        for hx in (64, 82): d.line([(X(hx), Y(-144)), (X(hx - 6), Y(-162))], fill=c, width=int(w * 0.5))
        d.line([(X(-62), Y(-112)), (X(-74), Y(-76))], fill=c, width=int(w * 0.5))
        for sx, sy in ((-30, -100), (10, -92)): d.ellipse([X(sx) - 9 * k * S, Y(sy) - 7 * k * S, X(sx) + 9 * k * S, Y(sy) + 7 * k * S], fill=c)

def rebano(d, kind, x0, x1, n, k, t, alpha=255, gris=0.0, seed=1, lado=None):
    """Rebaño de n animales repartidos entre x0 y x1 (los primeros aparecen antes: usa n fraccionario para hacerlo crecer)."""
    rnd = random.Random(seed)
    pos = [(rnd.uniform(x0, x1), rnd.uniform(0.82, 1.08), rnd.choice((-1, 1)) if lado is None else lado, rnd.random() * 6) for _ in range(int(math.ceil(n)) + 1)]
    for i in range(int(math.ceil(n))):
        px, kk, ld, ph = pos[i]
        aa = alpha * min(1, n - i) if n - i < 1 else alpha
        animal(d, kind, px + 6 * math.sin(t * 0.6 + ph), k * kk * (0.6 + 0.4 * min(1, (n - i))), t, aa, ld, gris, seed=i)

def manchas(d, x, p, k=1.0, alpha=255, col=(120, 84, 96), seed=2):
    """Manchas oscuras sobre la figura (enfermedad de la piel). alpha 0 = curado."""
    if alpha <= 0: return
    rnd = random.Random(seed)
    for j in ("neck", "le", "re", "hip", "lk", "rk", "lh", "rh"):
        for _ in range(1):
            px, py = p[j][0] * k + rnd.uniform(-12, 12), p[j][1] * k + rnd.uniform(-12, 12)
            r = rnd.uniform(6, 10) * k
            d.ellipse([(x + px - r) * S, (GY + py - r) * S, (x + px + r) * S, (GY + py + r) * S], fill=col + (int(alpha),))

def pelo(d, x, p, k=1.0, alpha=255, col=CREAM):
    """Mechones de pelo sobre la cabeza (el calvo curado)."""
    if alpha <= 0: return
    hx, hy = x + p["head"][0] * k, GY + p["head"][1] * k
    for i in range(7):
        ang = math.pi + 0.35 + i * (math.pi - 0.7) / 6
        bx, by = hx + 30 * k * math.cos(ang), hy + 30 * k * math.sin(ang)
        d.line([(bx * S, by * S), ((bx + 16 * k * math.cos(ang)) * S, (by + 16 * k * math.sin(ang) - 6 * k) * S)], fill=col + (int(alpha),), width=int(6 * k * S))

CIEGO = dict(P["stand"]); CIEGO.update(head=(16, -290), re=(30, -206), rh=(56, -168))           # tantea con el bastón (mano en x+56, GY-168)
NIEGA = dict(P["stand"]); NIEGA.update(head=(-16, -296), le=(-30, -208), lh=(24, -196), re=(30, -208), rh=(-24, -192))   # brazos cruzados y gira la cara (se niega)
POBRE = dict(P["stand"]); POBRE.update(head=(14, -280), neck=(10, -244), le=(-14, -196), lh=(-20, -150), re=(40, -206), rh=(78, -200))  # encorvado, tiende la mano

# ---------------- 5 dic 2026: burro y gallo (Bujari 3303) · plumas y montañas de luz (Bujari 6406) ----------------
def burro(d, x, k=1.0, t=0.0, alpha=255, lado=1, rebuzna=0.0, col=CREAM, fondo=LONA, gris=0.0):
    """Burro de trazo con los pies en el suelo. lado=1 mira a la derecha. rebuzna 0..1 levanta la cabeza y abre la boca.
    Devuelve (bx, by): punto de la boca (para colgar el bocadillo «¡IIH-AAA!»)."""
    if alpha <= 0 or k <= 0: return (x, GY)
    c0 = tuple(int(lerp(a_, b_, gris)) for a_, b_ in zip(col, (110, 108, 118)))
    a = int(alpha); c = c0 + (a,); w = max(3, 11 * k) * S
    X = lambda px: (x + lado * px * k) * S
    Y = lambda py: (GY + py * k) * S
    def ell(px, py, rx, ry, fill):
        x0, x1 = sorted([X(px - rx), X(px + rx)]); d.ellipse([x0, Y(py - ry), x1, Y(py + ry)], fill=fill)
    for i, lx in enumerate((-58, -40, 34, 52)):
        d.line([(X(lx), Y(-86)), (X(lx), Y(-4))], fill=c, width=int(w))
        ell(lx + 3, -6, 10, 7, c)                                     # pezuña
    box = sorted([X(-74), X(66)])
    d.rounded_rectangle([box[0], Y(-156), box[1], Y(-80)], radius=int(34 * k * S), fill=fondo + (a,), outline=c, width=int(w * 0.55))
    # cola con borla
    d.line([(X(-72), Y(-140)), (X(-88), Y(-110)), (X(-88), Y(-84))], fill=c, width=int(w * 0.45), joint="curve")
    ell(-88, -80, 8, 12, c)
    r = rebuzna
    hx, hy = 104 + 4 * r, -214 - 30 * r                             # nuca (base de las orejas)
    # crin
    for j in range(5):
        u = j / 4; px, py = lerp(54, hx - 6, u), lerp(-150, hy + 4, u)
        d.line([(X(px), Y(py)), (X(px - 10), Y(py - 14))], fill=c, width=int(6 * k * S))
    d.line([(X(56), Y(-132)), (X(hx), Y(hy + 18))], fill=c, width=int(34 * k * S))   # cuello
    ang = 0.55 - 1.05 * r                                           # hocico: hacia abajo-delante en reposo, hacia arriba al rebuznar
    L = 70
    mx, my = hx + L * math.cos(ang), hy + L * math.sin(ang)
    d.line([(X(hx), Y(hy)), (X(mx), Y(my))], fill=c, width=int(38 * k * S))
    ell(hx, hy, 22, 22, c); ell(mx, my, 22, 20, c)
    # orejas largas (hojas) hacia arriba y atrás
    for j, ea in enumerate((-1.75, -2.05)):
        ea += -0.15 * r + 0.06 * math.sin(t * 2 + j)
        bx, by = hx - 6 - 6 * j, hy - 10
        L2 = 74
        tx, ty = bx + L2 * math.cos(ea), by + L2 * math.sin(ea)
        nx_, ny_ = -math.sin(ea), math.cos(ea)
        pts = [(bx + 9 * nx_, by + 9 * ny_), ((bx + tx) / 2 + 13 * nx_, (by + ty) / 2 + 13 * ny_), (tx, ty),
               ((bx + tx) / 2 - 13 * nx_, (by + ty) / 2 - 13 * ny_), (bx - 9 * nx_, by - 9 * ny_)]
        d.polygon([(X(px), Y(py)) for px, py in pts], fill=c)
        d.line([(X(lerp(bx, tx, 0.2)), Y(lerp(by, ty, 0.2))), (X(lerp(bx, tx, 0.8)), Y(lerp(by, ty, 0.8)))], fill=fondo + (a,), width=int(4 * k * S))
    # ojo y ollar
    ell(hx + 10 * math.cos(ang) - 6 * math.sin(ang), hy + 10 * math.sin(ang) - 8, 5, 5, fondo + (a,))
    ell(mx + 10 * math.cos(ang), my + 10 * math.sin(ang) - 4, 4, 3, fondo + (a,))
    # boca abierta
    if r > 0.05:
        op = 0.55 * r
        q0 = (mx + 18 * math.cos(ang), my + 18 * math.sin(ang))
        q1 = (mx - 30 * math.cos(ang - op) + 18 * math.sin(ang), my - 30 * math.sin(ang - op) + 18 * math.cos(ang) * 0.9)
        q2 = (mx - 22 * math.cos(ang), my - 22 * math.sin(ang) + 10)
        d.polygon([(X(px), Y(py)) for px, py in (q0, (q0[0] + 6 * math.sin(ang), q0[1] + 14 * r), q1, q2)], fill=(16, 18, 26, a))
    return (x + lado * (mx + 20) * k, GY + (my - 20) * k)

CRESTA = (232, 128, 112)
def gallo(d, g, x, yb, k=1.0, t=0.0, alpha=255, lado=1, canta=0.0, col=CREAM):
    """Gallo de trazo de pie en yb (p. ej. encima de una valla). canta 0..1 estira el cuello y abre el pico.
    Devuelve (px, py): punta del pico."""
    if alpha <= 0 or k <= 0: return (x, yb)
    a = int(alpha); c = col + (a,)
    X = lambda px: (x + lado * px * k) * S
    Y = lambda py: (yb + py * k) * S
    # patas
    for lx in (-8, 10):
        d.line([(X(lx), Y(-36)), (X(lx), Y(0))], fill=GOLD + (a,), width=int(5 * k * S))
        d.line([(X(lx - 10), Y(0)), (X(lx + 12), Y(0))], fill=GOLD + (a,), width=int(4 * k * S))
    # cola (plumas en arco)
    for i in range(5):
        ang = math.radians(200 + 22 * i) + 0.06 * math.sin(t * 2 + i)
        L = 70 - 6 * abs(i - 2)
        x0, y0 = -26, -62
        x1, y1 = x0 + L * math.cos(ang), y0 + L * math.sin(ang) - 20
        d.line([(X(x0), Y(y0)), (X((x0 + x1) / 2 - 6), Y((y0 + y1) / 2 - 18)), (X(x1), Y(y1))], fill=c, width=int(8 * k * S), joint="curve")
    # cuerpo
    bx0, bx1 = sorted([X(-36), X(30)])
    d.ellipse([bx0, Y(-80), bx1, Y(-30)], fill=c)
    # cuello y cabeza
    r = canta
    hx, hy = 30 + 6 * r, -100 - 26 * r
    d.line([(X(18), Y(-66)), (X(hx), Y(hy))], fill=c, width=int(18 * k * S))
    d.ellipse([X(hx) - 14 * k * S, Y(hy) - 14 * k * S, X(hx) + 14 * k * S, Y(hy) + 14 * k * S], fill=c)
    # cresta y barbilla
    for j in range(3):
        cx_, cy_ = hx - 8 + 8 * j, hy - 16 - 3 * (j == 1)
        d.ellipse([X(cx_) - 6 * k * S, Y(cy_) - 7 * k * S, X(cx_) + 6 * k * S, Y(cy_) + 7 * k * S], fill=CRESTA + (a,))
    d.ellipse([X(hx + 6) - 5 * k * S, Y(hy + 12) - 7 * k * S, X(hx + 6) + 5 * k * S, Y(hy + 12) + 7 * k * S], fill=CRESTA + (a,))
    # pico (se abre al cantar)
    ang = -0.5 * r; op = 0.45 * r
    p0 = (hx + 12, hy - 2)
    for s_ in (-1, 1):
        aa = ang + s_ * op * 0.5
        d.polygon([(X(p0[0]), Y(p0[1] - 5)), (X(p0[0]), Y(p0[1] + 5)), (X(p0[0] + 20 * math.cos(aa)), Y(p0[1] + 20 * math.sin(aa)))], fill=GOLD + (a,))
    d.ellipse([X(hx + 2) - 3 * k * S, Y(hy - 3) - 3 * k * S, X(hx + 2) + 3 * k * S, Y(hy - 3) + 3 * k * S], fill=(16, 18, 26, a))
    return (x + lado * (p0[0] + 22) * k, yb + (p0[1] + 22 * math.sin(ang)) * k)

def valla(d, x0, x1, h=110, alpha=255, col=CREAM):
    """Valla de madera de trazo sobre el suelo, de x0 a x1. Devuelve la y del travesaño superior."""
    a = int(alpha); c = col + (a,)
    n = max(2, int((x1 - x0) / 70) + 1)
    for i in range(n):
        px = lerp(x0, x1, i / (n - 1))
        d.line([(px * S, GY * S), (px * S, (GY - h - 12) * S)], fill=c, width=int(9 * S))
    for yy in (GY - h, GY - h * 0.5):
        d.line([((x0 - 10) * S, yy * S), ((x1 + 10) * S, yy * S)], fill=col + (int(a * 0.85),), width=int(7 * S))
    return GY - h

def ondas_sonido(d, x, y, t, k, lado=1, n=3, col=CREAM, alpha=200, rmax=90):
    """Arcos de sonido que salen de (x, y) hacia un lado (lado=1 derecha). k 0..1 intensidad."""
    if k <= 0: return
    for i in range(n):
        ph = (t * 1.6 + i / n) % 1
        r = 20 + rmax * ph
        a0, a1 = (-45, 45) if lado > 0 else (135, 225)
        d.arc([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], a0, a1, fill=col + (int(alpha * k * (1 - ph)),), width=int(5 * S))

def pluma(d, g, x, y, k=1.0, rot=0.0, alpha=255, col=(160, 245, 238), brillo=1.0):
    """Pluma de luz (ligera). rot en rad. Centro en (x, y), largo ~110*k."""
    if alpha <= 0 or k <= 0: return
    a = int(alpha); L = 110 * k; cr, sr = math.cos(rot), math.sin(rot)
    def q(u, v):  # u a lo largo (-0.5..0.5), v ancho
        px, py = v, -u * L
        return ((x + px * cr - py * sr) * S, (y + px * sr + py * cr) * S)
    left = [q(u / 10 - 0.4, -18 * k * math.sin(math.pi * (u / 10)) ** 0.8) for u in range(11)]
    right = [q(u / 10 - 0.4, 18 * k * math.sin(math.pi * (u / 10)) ** 0.8) for u in range(11)][::-1]
    d.polygon(left + right, fill=col + (int(a * 0.55),), outline=(230, 255, 252, a))
    for u in range(2, 9):
        uu = u / 10 - 0.4
        for s_ in (-1, 1):
            d.line([q(uu, 0), q(uu + 0.06, s_ * 14 * k * math.sin(math.pi * u / 10))], fill=(230, 255, 252, int(a * 0.6)), width=int(2 * S))
    d.line([q(-0.5, 0), q(0.6, 0)], fill=(240, 255, 252, a), width=int(3 * k * S))
    if brillo > 0: g.ellipse([x - 60 * k, y - 60 * k, x + 60 * k, y + 60 * k], fill=(90, 235, 228, int(90 * brillo * alpha / 255)))

def montana_luz(d, g, x, yb, k, t, alpha=255, col=(150, 245, 238), w=150, h=170):
    """Montaña de luz (pesada) con base en yb. k 0..1 la hace crecer."""
    if alpha <= 0 or k <= 0: return
    a = int(alpha); ww, hh = w * k, h * k
    pts = [(x - ww / 2, yb), (x - ww * 0.18, yb - hh * 0.72), (x - ww * 0.05, yb - hh * 0.62), (x + ww * 0.08, yb - hh),
           (x + ww * 0.28, yb - hh * 0.55), (x + ww / 2, yb)]
    d.polygon([(px * S, py * S) for px, py in pts], fill=(40, 120, 128, a), outline=col + (a,))
    d.line([(px * S, py * S) for px, py in pts], fill=col + (a,), width=int(5 * S), joint="curve")
    nieve = [(x - ww * 0.12, yb - hh * 0.8), (x + ww * 0.08, yb - hh), (x + ww * 0.2, yb - hh * 0.72), (x + ww * 0.08, yb - hh * 0.78), (x - 0.02 * ww, yb - hh * 0.7)]
    d.polygon([(px * S, py * S) for px, py in nieve], fill=(225, 255, 250, a))
    g.ellipse([x - ww, yb - hh * 1.3, x + ww, yb + 30], fill=col + (int(90 * k * alpha / 255),))

BURBUJA_GRIS = (120, 116, 128)
def charla(d, x, y, txt, alpha=255, size=24, pop=0.0):
    """Bocadillo gris de charla (palabras que no pesan). pop 0..1 lo revienta (se encoge y desaparece)."""
    if alpha <= 0 or pop >= 1: return
    bocadillo(d, x, y, txt, alpha=alpha * (1 - pop), size=max(8, int(size * (1 - 0.6 * pop))), col=BURBUJA_GRIS, cola=-1)

PARADA = (190, 200, 205)
def parada(d, x, alpha=255, col=CREAM):
    """Poste de parada de autobús con señal redonda «BUS»."""
    a = int(alpha); c = col + (a,)
    d.line([(x * S, GY * S), (x * S, (GY - 330) * S)], fill=c, width=int(8 * S))
    d.ellipse([(x - 46) * S, (GY - 420) * S, (x + 46) * S, (GY - 328) * S], fill=(24, 30, 38, a), outline=c, width=int(5 * S))
    spaced(d, "BUS", x + 2, GY - 374, 26, alpha, track=0.1)

# ---------------- 6 dic 2026: reloj de luna, batería del móvil, esterilla, dos estrellas con haz (Bujari 5009) ----------------
def reloj_luna(d, g, p, alpha=255, cx=540, rx=430, ry=380, base=GY - 180, horas=(22, 30)):
    """Luna que cruza el cielo en arco durante la noche (p 0 → 1) con la hora al lado (22:00 → 06:00) y marcas del arco."""
    if alpha <= 0: return
    a = int(alpha)
    for i in range(9):   # marcas del arco (cada hora)
        u = i / 8; ang = math.pi * (1 - u)
        mx, my = cx + rx * math.cos(ang), base - ry * math.sin(ang)
        r = 3 if i % 2 else 4
        d.ellipse([(mx - r) * S, (my - r) * S, (mx + r) * S, (my + r) * S], fill=(200, 225, 222, int(a * (0.5 if u > p else 0.18))))
    ang = math.pi * (1 - p); x, y = cx + rx * math.cos(ang), base - ry * math.sin(ang)
    luna(d, g, x, y, r=30, alpha=a)
    h = int(horas[0] + (horas[1] - horas[0]) * p) % 24
    spaced(d, f"{h:02d}:00", min(max(x, 150), 880), y + 62, 26, a * 0.85, bold=False, track=0.2, col=(200, 225, 222))

def bateria(d, g, x, y, nivel, t, alpha=255, w=74, h=34, col=CREAM):
    """Icono de batería que se va vaciando (nivel 1 → 0). Turquesa → ámbar → rojo, y parpadea cuando está casi vacía."""
    if alpha <= 0: return
    a = int(alpha)
    if nivel < 0.15: a = int(a * (0.55 + 0.45 * abs(math.sin(t * 6))))
    d.rounded_rectangle([(x - w / 2) * S, (y - h / 2) * S, (x + w / 2) * S, (y + h / 2) * S], radius=6 * S, outline=col + (a,), width=int(4 * S))
    d.rectangle([(x + w / 2 + 2) * S, (y - 8) * S, (x + w / 2 + 8) * S, (y + 8) * S], fill=col + (a,))
    fc = (130, 240, 232) if nivel > 0.5 else ((240, 200, 120) if nivel > 0.2 else (235, 110, 100))
    if nivel > 0.01:
        d.rectangle([(x - w / 2 + 7) * S, (y - h / 2 + 7) * S, (x - w / 2 + 7 + (w - 14) * nivel) * S, (y + h / 2 - 7) * S], fill=fc + (a,))

def esterilla(d, x0, x1, y, alpha=255, col=(70, 84, 98)):
    """Esterilla / colchoneta en el suelo (de x0 a x1, cara superior en y)."""
    c = CREAM + (int(alpha),)
    d.rounded_rectangle([x0 * S, y * S, x1 * S, (GY - 1) * S], radius=6 * S, fill=col + (int(alpha),), outline=c, width=int(3 * S))

def estrella_luz(d, g, x, y, t, k=1.0, alpha=255, col=(150, 245, 238)):
    """Pequeña estrella de 8 puntas de luz con halo (p. ej. una aleya que sube y se queda encendida)."""
    if alpha <= 0 or k <= 0: return
    star8(d, x, y, 24 * k, t * 0.6, alpha=int(alpha))
    g.ellipse([x - 70 * k, y - 70 * k, x + 70 * k, y + 70 * k], fill=(90, 235, 228, int(130 * alpha / 255)))

def haz_estrella(g, x, y, x0, x1, t, alpha=255, yb=GY, col=(90, 235, 228)):
    """Haz de luz suave que cae de una estrella (x, y) al suelo entre x0 y x1 (solo en la capa de brillo)."""
    pul = 0.85 + 0.15 * math.sin(t * 2.4)
    g.polygon([(x - 8, y + 20), (x + 8, y + 20), (x1, yb), (x0, yb)], fill=col + (int(55 * pul * alpha / 255),))

# ---------------- 6 dic 2026: camino de piedras entre casitas, hilo gris que se deshilacha (Muslim 2567) ----------------
def camino_piedras(d, x0, x1, alpha=255, n=9, col=CREAM, y=GY):
    """Camino de losas planas sobre el suelo entre x0 y x1 (el camino a otro pueblo)."""
    a = int(alpha)
    for i in range(n):
        cx = lerp(x0, x1, (i + 0.5) / n); w = (x1 - x0) / n * 0.34
        d.ellipse([(cx - w) * S, (y - 7) * S, (cx + w) * S, (y + 5) * S], fill=(40, 46, 56, a), outline=col + (int(a * 0.7),), width=int(2 * S))

def hilo_gris(d, x0, y0, x1, y1, k, t, col=(120, 116, 126), seed=3):
    """Hilo fino y gris entre dos personas; k 1 = entero, al bajar se rompe en tramos y se apaga (relación por interés)."""
    if k <= 0: return
    rnd = random.Random(seed); n = 24
    for i in range(n):
        if rnd.random() > 0.35 + 0.65 * k: continue
        u0, u1 = i / n, (i + 0.8) / n
        sag = 30 * (1 - k)
        p0 = (lerp(x0, x1, u0), lerp(y0, y1, u0) + sag * math.sin(math.pi * u0) + 2 * math.sin(t * 2 + i))
        p1 = (lerp(x0, x1, u1), lerp(y0, y1, u1) + sag * math.sin(math.pi * u1) + 2 * math.sin(t * 2 + i + 1))
        d.line([(p0[0] * S, p0[1] * S), (p1[0] * S, p1[1] * S)], fill=col + (int(200 * k + 40),), width=int(3 * S))

# ---------------- 7 dic 2026: maraña de hilo e interrogantes (susurros, Bujari 3276) · sol del Juicio, calor, dosel de sombra y likes (Bujari 1423) ----------------
HILO_GRIS = (150, 144, 168)
def marana(d, x, y, k, t, alpha=255, seed=3, col=HILO_GRIS, suelta=0.0):
    """Maraña de hilo gris enredada alrededor de la cabeza (x, y): los susurros que uno sigue. k 0..1 cuántas vueltas; suelta 0..1 se suelta y cae."""
    if k <= 0 or alpha <= 0 or suelta >= 1: return
    rnd = random.Random(seed); n = int(1 + 11 * k)
    for i in range(n):
        rx = rnd.uniform(46, 60 + 46 * k); ry = rnd.uniform(26, 36 + 34 * k)
        ang = rnd.uniform(0, math.pi); cx = x + rnd.uniform(-12, 12); cy = y + rnd.uniform(-10, 10)
        fall = suelta * (80 + 260 * rnd.random()); sp = 0.5 + 0.4 * rnd.random()
        pts = []
        for j in range(29):
            a = 2 * math.pi * j / 28 + t * sp * (1 if i % 2 else -1)
            wob = 1 + 0.14 * math.sin(a * 3 + i + t * 2)
            px, py = rx * wob * math.cos(a), ry * wob * math.sin(a)
            qx, qy = px * math.cos(ang) - py * math.sin(ang), px * math.sin(ang) + py * math.cos(ang)
            pts.append(((cx + qx * (1 + 0.6 * suelta)) * S, (cy + qy + fall) * S))
        al = int(alpha * (0.5 + 0.5 * (i + 1) / n) * (1 - suelta))
        if al > 0: d.line(pts, fill=col + (al,), width=int(4 * S), joint="curve")

def interrogantes(d, x, y, t, k, seed=2, col=HILO_GRIS, n=5, r=110):
    """Signos «?» que flotan alrededor de (x, y) (dudas, susurros). k 0..1 intensidad."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        ph = (rnd.random() + t * rnd.uniform(0.18, 0.3)) % 1
        px = x + rnd.uniform(-r, r) + 8 * math.sin(t * 2 + i); py = y + rnd.uniform(-r * 0.4, r * 0.3) - 90 * ph
        spaced(d, "?", px, py, int(rnd.uniform(28, 44)), 230 * k * math.sin(math.pi * ph), col=col)

SOL_J = (250, 170, 90)
def sol_juicio(d, g, x, y, r, k, t, col=SOL_J):
    """Sol del Día del Juicio, muy cerca: disco ardiente con rayos que palpitan. k 0..1 aparece."""
    if k <= 0: return
    a = int(255 * k); rr = r * (0.6 + 0.4 * k)
    for i in range(16):
        ang = 2 * math.pi * i / 16 + t * 0.15; L = rr * (1.35 + 0.18 * math.sin(t * 3 + i * 1.3))
        d.line([((x + math.cos(ang) * rr * 1.1) * S, (y + math.sin(ang) * rr * 1.1) * S), ((x + math.cos(ang) * L) * S, (y + math.sin(ang) * L) * S)],
               fill=(255, 200, 120, int(a * 0.8)), width=int(6 * S))
    d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=col + (a,), outline=(255, 225, 170, a), width=int(4 * S))
    g.ellipse([x - rr * 3.2, y - rr * 3.2, x + rr * 3.2, y + rr * 3.2], fill=(255, 140, 60, int(150 * k)))

def ondas_calor(d, x0, x1, k, t, top=GY - 420, col=(255, 190, 130), n=7, seed=5):
    """Líneas onduladas de calor que suben del suelo entre x0 y x1. k 0..1."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        bx = lerp(x0, x1, (i + 0.5) / n) + rnd.uniform(-20, 20); ph = (t * 0.6 + rnd.random()) % 1
        y0 = GY - 10 - ph * (GY - top) * 0.5; pts = []
        for j in range(12):
            yy = y0 - j * 16; pts.append(((bx + 9 * math.sin(yy * 0.05 + t * 5 + i)) * S, yy * S))
        d.line(pts, fill=col + (int(150 * k * math.sin(math.pi * ph)),), width=int(4 * S), joint="curve")

def dosel_sombra(d, g, x, y, k, t, w=300, col=(150, 245, 238), sombra_col=(20, 44, 60)):
    """Dosel de luz sobre una figura con su sombra fresca debajo (la sombra el día en que no hay otra). (x, y) = centro del dosel; k 0..1."""
    if k <= 0: return
    a = int(255 * k); hw = w / 2 * (0.3 + 0.7 * k)
    d.polygon([((x - hw * 0.9) * S, (y + 18) * S), ((x + hw * 0.9) * S, (y + 18) * S), ((x + hw * 1.15) * S, GY * S), ((x - hw * 1.15) * S, GY * S)],
              fill=sombra_col + (int(150 * k),))
    pts = [((x + hw * math.cos(math.pi * (1 - i / 30))) * S, (y - 46 * k * math.sin(math.pi * i / 30) + 3 * math.sin(t * 2 + i)) * S) for i in range(31)]
    d.line(pts, fill=col + (a,), width=int(9 * S), joint="curve")
    for i in range(7):   # flecos de luz
        px = x - hw + 2 * hw * i / 6; py = y + 8 * math.sin(t * 2 + i)
        d.ellipse([(px - 7) * S, (py - 7) * S, (px + 7) * S, (py + 7) * S], fill=(225, 255, 250, a))
    g.ellipse([x - hw * 1.3, y - 90, x + hw * 1.3, y + 60], fill=(90, 235, 228, int(130 * k)))

def contador_likes(d, g, x, y, n, alpha=255, size=34, col=(235, 110, 120)):
    """Contador de «me gusta»: corazón + número (n entero). Formato español con punto de miles."""
    if alpha <= 0: return
    txt = f"{int(n):,}".replace(",", ".")
    corazon(d, g, x - (len(txt) * size * 0.45) / 2 - 26, y, 15, col=col, alpha=alpha, brillo=0)
    spaced(d, txt, x + 14, y, size, alpha, track=0.12, col=(245, 235, 235))

# ---------------- piezas del 6 dic 2026 (manos que soplan, pasada de manos por el cuerpo, capas de luz,
#                  nombre de sura que flota; relevo de ángeles, sol que cruza el cielo, alfombra de oración) ----------------
def sentado_manos(fase, u=0.0):
    """Sentado en la cama (cadera en (0,0), piernas a la DERECHA; usar espejo() para el otro lado).
    fase 'junta': manos juntas delante de la cara (para soplar); fase 'pasa': u 0..1 las manos recorren cabeza → cara → pecho → piernas."""
    p = dict(SENTADO_DUA)
    if fase == "junta":
        p.update(head=(-4, -184), le=(16, -118), lh=(36, -168), re=(22, -116), rh=(42, -166))
    else:
        path = [(40, -168), (8, -232), (30, -178), (34, -118), (70, -40), (110, -18)]
        n = len(path) - 1; i = min(n - 1, int(u * n)); f = u * n - i
        hx, hy = lerp(path[i][0], path[i + 1][0], f), lerp(path[i][1], path[i + 1][1], f)
        p.update(lh=(hx - 6, hy + 2), rh=(hx + 6, hy - 2),
                 le=((0 + hx) / 2 - 18, (-146 + hy) / 2 + 22), re=((0 + hx) / 2 - 10, (-146 + hy) / 2 + 26),
                 head=(4 if u < 0.2 else 10, -184 + 8 * max(0, math.sin(math.pi * u))))
    return p

def soplo_manos(d, g, x0, y0, x1, y1, k, t, col=(160, 245, 238)):
    """Aliento de luz: motas que van de la boca (x0, y0) a las manos (x1, y1) y se quedan brillando en ellas (k 0..1)."""
    if k <= 0: return
    for i in range(10):
        ph = (t * 1.4 + i / 10) % 1
        px = lerp(x0, x1, ph) + 5 * math.sin(t * 6 + i); py = lerp(y0, y1, ph) - 10 * math.sin(math.pi * ph)
        r = 3 + 3 * ph
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=col + (int(220 * k * (1 - 0.4 * ph)),))
    g.ellipse([x1 - 50, y1 - 50, x1 + 50, y1 + 50], fill=col + (int(150 * k),))

def estela_manos(d, g, pts, k, col=(150, 245, 238)):
    """Rastro de luz que dejan las manos al pasar por el cuerpo (lista de puntos recorridos)."""
    if k <= 0 or len(pts) < 2: return
    d.line([(a * S, b * S) for a, b in pts], fill=col + (int(170 * k),), width=int(10 * S), joint="curve")
    for a, b in pts[::3]: g.ellipse([a - 26, b - 26, a + 26, b + 26], fill=col + (int(70 * k),))

def capas_luz(d, g, cx, cy, rx, ry, n, t, col=(130, 240, 232), brillo=0.0, sep=26):
    """Capas de luz alrededor de alguien (n 0..3, puede ser fraccionario: la capa siguiente aparece).
    Cada capa es un óvalo de luz que respira; brillo 0..1 las hace más intensas."""
    if n <= 0: return
    for i in range(3):
        k = max(0.0, min(1.0, n - i))
        if k <= 0: continue
        r_x = rx + i * sep + 3 * math.sin(t * 2.4 + i); r_y = ry + i * sep * 0.7 + 2 * math.cos(t * 2 + i)
        a = int((150 + 90 * brillo) * k * (1 - 0.18 * i))
        d.ellipse([(cx - r_x) * S, (cy - r_y) * S, (cx + r_x) * S, (cy + r_y) * S], outline=col + (a,), width=int((5 - i) * S))
        for j in range(6):                                   # chispas que recorren cada capa
            ang = (t * (0.5 + 0.15 * i) + j / 6 + i * 0.3) * 2 * math.pi
            px, py = cx + r_x * math.cos(ang), cy + r_y * math.sin(ang)
            d.ellipse([(px - 4) * S, (py - 4) * S, (px + 4) * S, (py + 4) * S], fill=(220, 255, 250, int(a * 0.9)))
    g.ellipse([cx - rx - 60, cy - ry - 50, cx + rx + 60, cy + ry + 50], fill=col + (int((40 + 50 * brillo) * min(1, n)),))

def sura_luz(d, g, txt, x, y, k, t, size=30, col=(170, 245, 238)):
    """Nombre de una sura que sube flotando en letras de luz (k 0..1 aparece; se puede desvanecer bajando k)."""
    if k <= 0: return
    spaced(d, txt, x, y - 16 * k + 3 * math.sin(t * 2), size, 255 * k, col=col, track=0.28)
    g.ellipse([x - 130, y - 40, x + 130, y + 30], fill=(90, 235, 228, int(60 * k)))

def alfombra(d, g, x0, x1, alpha=255, luz=0.0, col=CREAM, fondo=(40, 70, 76)):
    """Alfombra de oración vista de lado-arriba sobre el suelo (x0..x1), con el arco del mihrab dibujado. luz 0..1 la hace brillar."""
    if alpha <= 0: return
    a = int(alpha); y0, y1 = GY - 14, GY + 4
    d.polygon([(x0 * S, y1 * S), (x1 * S, y1 * S), ((x1 - 18) * S, y0 * S), ((x0 + 18) * S, y0 * S)], fill=fondo + (a,), outline=col + (a,))
    cx = x1 - 46
    d.arc([(cx - 22) * S, (y0 - 2) * S, (cx + 22) * S, (y1 + 10) * S], 180, 360, fill=col + (int(a * 0.9),), width=int(2 * S))
    for xx in range(int(x0 + 30), int(x1 - 80), 22): d.line([(xx * S, (y0 + 4) * S), ((xx + 8) * S, (y1 - 3) * S)], fill=col + (int(a * 0.5),), width=int(2 * S))
    if luz > 0: g.ellipse([x0 - 30, GY - 60, x1 + 30, GY + 40], fill=(90, 235, 228, int(120 * luz)))

def sol_cielo(d, g, x, y, r, k, col=(252, 214, 150)):
    """Sol redondo en el cielo (k 0..1 aparece). Si y + r pasa del suelo, solo se dibuja la parte de arriba (amanecer)."""
    if k <= 0: return
    a = int(255 * k)
    if y + r <= GY:
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=col + (a,))
    else:
        pts = [(x + r * math.cos(math.pi + i / 40 * math.pi), min(GY, y + r * math.sin(math.pi + i / 40 * math.pi))) for i in range(41)]
        if y - r < GY: d.polygon([(p * S, q * S) for p, q in pts + [(x + r, GY), (x - r, GY)]], fill=col + (a,))
    vis = max(0.0, min(1.0, (GY - (y - r)) / (2 * r))); yg = min(y, GY - 10)
    g.ellipse([x - 3 * r, yg - 2.4 * r, x + 3 * r, min(GY, yg + 2.4 * r)], fill=(250, 190, 120, int(120 * k * vis)))

def relevo(d, g, x, y_baja, y_sube, u, t, tam=0.6):
    """Relevo de ángeles (sin cuerpo ni rostro): unas alas de luz suben y se desvanecen mientras otras bajan y aparecen (u 0..1)."""
    if u <= 0 or u >= 1: return
    alas_luz(d, g, x, lerp(y_baja, y_sube, u), 1.0, t, alpha=255 * (1 - u), tam=tam)
    alas_luz(d, g, x, lerp(y_sube, y_baja, u), 0.4 + 0.6 * u, t + 1, alpha=255 * u, tam=tam)

# ---------------- piezas del 9 dic 2026 (vela de mesita con mecha, ratón, cortina de tela que prende,
#                  yegua y potro, nido con crías, cien gotas de misericordia) ----------------
def vela_mesa(d, g, x, yb, t, llama_k=1.0, humo_k=0.0, caida=0.0, alpha=255, h=56):
    """Vela con platito sobre una mesa (base en (x, yb)). llama_k 0..1 la apaga; humo_k hilo de humo al apagarla;
    caida 0..1 la tumba hacia la izquierda (la arrastra el ratón). Devuelve (x, y) de la punta de la mecha."""
    a = int(alpha); ang = -1.35 * caida
    ca, sa = math.cos(ang), math.sin(ang)
    def tr(px, py): return (x + px * ca - py * sa, yb + px * sa + py * ca)
    d.ellipse([(x - 30) * S, (yb - 7) * S, (x + 30) * S, (yb + 3) * S], fill=CREAM + (a,))
    body = [tr(-11, -2), tr(11, -2), tr(11, -h), tr(-11, -h)]
    d.polygon([(p * S, q * S) for p, q in body], fill=(244, 236, 214, a))
    wx, wy = tr(0, -h - 12)
    d.line([(tr(0, -h)[0] * S, tr(0, -h)[1] * S), (wx * S, wy * S)], fill=(40, 34, 30, a), width=int(3 * S))
    if llama_k > 0.02:
        llama(d, g, wx, wy + 4, 40 * llama_k, 11 * llama_k + 2, t * 0.7, a)
        g.ellipse([wx - 120 * llama_k, wy - 130 * llama_k, wx + 120 * llama_k, wy + 90 * llama_k], fill=(255, 200, 120, int(120 * llama_k * alpha / 255)))
    if humo_k > 0:
        for i in range(6):
            ph = (t * 0.45 + i / 6) % 1
            px = wx + 10 * math.sin(ph * 7 + i); py = wy - 10 - ph * 120
            d.ellipse([(px - 5 - 6 * ph) * S, (py - 5 - 6 * ph) * S, (px + 5 + 6 * ph) * S, (py + 5 + 6 * ph) * S], fill=(170, 166, 178, int(150 * humo_k * (1 - ph))))
    return wx, wy

def raton(d, x, yb, k=1.0, t=0.0, alpha=255, lado=1, andar=0.0, col=(150, 140, 150)):
    """Ratón pequeño de trazo (cuerpo ovalado, orejas, cola larga). lado=1 mira a la derecha. Devuelve (x, y) del hocico."""
    if alpha <= 0: return x, yb
    a = int(alpha); c = col + (a,)
    X = lambda px: (x + lado * px * k) * S; Y = lambda py: (yb + py * k) * S
    bob = 2 * math.sin(t * 22) * andar
    d.ellipse(sorted([X(-26), X(20)]) and [min(X(-26), X(20)), Y(-30 + bob), max(X(-26), X(20)), Y(-2 + bob)], fill=c)
    d.ellipse([min(X(10), X(38)), Y(-30 + bob), max(X(10), X(38)), Y(-10 + bob)], fill=c)
    d.ellipse([min(X(10), X(24)), Y(-40 + bob), max(X(10), X(24)), Y(-26 + bob)], fill=(196, 170, 180, a))
    d.ellipse([min(X(34), X(41)), Y(-24 + bob), max(X(34), X(41)), Y(-17 + bob)], fill=(230, 150, 160, a))
    for i in range(2):
        sw = 5 * math.sin(t * 22 + i * 3) * andar
        for lx in (-14, 8):
            d.line([(X(lx + sw), Y(-6 + bob)), (X(lx + sw + 2), Y(0))], fill=c, width=int(3 * k * S))
    pts = [(X(-26 - q * 9), Y(-12 + 10 * math.sin(q * 0.7 + t * 4) * (q / 8))) for q in range(9)]
    d.line(pts, fill=c, width=int(3 * k * S), joint="curve")
    return (x + lado * 40 * k), (yb - 20 * k)

def cortina_tela(d, g, x, top, h, t, fuego=0.0, quemada=0.0, w=70, alpha=255, col=(120, 140, 170)):
    """Cortina de tela colgada de una barra (de x-w/2 a x+w/2), con pliegues. fuego 0..1 las llamas suben desde abajo;
    quemada 0..1 la oscurece."""
    a = int(alpha)
    cc = tuple(int(lerp(p, q, quemada)) for p, q in zip(col, (48, 42, 46)))
    d.line([((x - w / 2 - 14) * S, top * S), ((x + w / 2 + 14) * S, top * S)], fill=CREAM + (a,), width=int(5 * S))
    pts = [(x - w / 2, top)]
    for i in range(9):
        u = i / 8; pts.append((x + w / 2 * (2 * u - 1) + 6 * math.sin(i * 1.7 + t * 0.8), top + h + 8 * math.sin(i * 2.3)))
    pts.append((x + w / 2, top))
    d.polygon([(p * S, q * S) for p, q in pts], fill=cc + (a,))
    for i in range(1, 4):
        xx = x - w / 2 + i * w / 4
        d.line([(xx * S, (top + 4) * S), ((xx + 4 * math.sin(t + i)) * S, (top + h - 4) * S)], fill=CREAM + (int(a * 0.35),), width=int(2 * S))
    if fuego > 0:
        for i in range(4):
            fx = x - w / 2 + 10 + i * (w - 20) / 3
            llama(d, g, fx, top + h + 4, (60 + 150 * fuego) * (0.7 + 0.3 * math.sin(i * 2.1 + 1)), 16 + 10 * fuego, t, a, seed=i)
        g.ellipse([x - 160, top + h - 260 * fuego - 60, x + 160, top + h + 80], fill=(255, 170, 90, int(150 * fuego)))

def caballo(d, x, k=1.0, t=0.0, alpha=255, lado=1, pata=0.0, cabeza=0.0, gris=0.0, col=CREAM, fondo=(24, 30, 38), y0=GY):
    """Caballo/yegua de trazo con los cascos en el suelo. pata 0..1 levanta la pata delantera (para no pisar);
    cabeza 0..1 baja la cabeza (mira a la cría). lado=1 mira a la derecha. Devuelve (x, y) del morro."""
    if alpha <= 0 or k <= 0: return x, y0
    c0 = tuple(int(lerp(a_, b_, gris)) for a_, b_ in zip(col, (110, 108, 118)))
    a = int(alpha); c = c0 + (a,)
    X = lambda px: (x + lado * px * k) * S; Y = lambda py: (y0 + py * k) * S
    L = lambda pts, w: d.line([(X(px), Y(py)) for px, py in pts], fill=c, width=int(w * k * S), joint="curve")
    def dot(px, py, r): d.ellipse([X(px) - r * k * S, Y(py) - r * k * S, X(px) + r * k * S, Y(py) + r * k * S], fill=c)
    # cola
    sw = 5 * math.sin(t * 1.5)
    L([(-86, -176), (-108, -160), (-118 + sw, -118), (-114 + sw, -84)], 12)
    # patas (traseras con corvejón, delantera de apoyo)
    for hx, kx in ((-70, -78), (-50, -58)):
        L([(hx, -136), (kx, -70), (hx + 2, -4)], 12); L([(hx - 8, -3), (hx + 12, -3)], 12)
    L([(66, -136), (70, -64), (68, -4)], 12); L([(60, -3), (80, -3)], 12)
    # pata delantera que se levanta (rodilla adelante, casco recogido)
    kx_, ky_ = lerp(86, 112, pata), lerp(-66, -96, pata)
    hx_, hy_ = lerp(86, 100, pata), lerp(-4, -46, pata)
    L([(84, -136), (kx_, ky_), (hx_, hy_)], 12); L([(hx_ - 9, hy_ + 1), (hx_ + 11, hy_ + 1)], 12)
    # cuerpo
    bx = sorted([X(-96), X(102)])
    d.rounded_rectangle([bx[0], Y(-198), bx[1], Y(-124)], radius=int(36 * k * S), fill=fondo + (a,), outline=c, width=int(7 * k * S))
    # cuello y cabeza
    hx, hy = lerp(132, 150, cabeza), lerp(-270, -176, cabeza)
    L([(76, -176), (lerp(108, 124, cabeza), lerp(-228, -186, cabeza)), (hx, hy)], 30)
    ang = lerp(0.55, 1.25, cabeza)
    mx, my = hx + math.cos(ang) * 50, hy + math.sin(ang) * 50
    L([(hx, hy), (mx, my)], 30); dot(mx, my, 17)
    d.polygon([(X(hx - 8), Y(hy - 6)), (X(hx - 2), Y(hy - 40)), (X(hx + 10), Y(hy - 8))], fill=c)    # oreja
    d.ellipse([X(hx + 14) - 4 * k * S, Y(hy + 8) - 4 * k * S, X(hx + 14) + 4 * k * S, Y(hy + 8) + 4 * k * S], fill=fondo + (a,))  # ojo
    for q in range(5):                                                                           # crin
        u = q / 4; px, py = lerp(70, hx - 6, u), lerp(-188, hy - 10, u)
        L([(px, py), (px - 20, py + 16 + 3 * math.sin(t * 2 + q))], 6)
    return (x + lado * mx * k), (y0 + my * k)

def potro(d, x, k=0.55, t=0.0, alpha=255, lado=1, y0=GY, col=CREAM, fondo=(24, 30, 38)):
    """Potro tumbado en el suelo (patas recogidas), cabeza levantada. Devuelve (x, y) del lomo."""
    if alpha <= 0: return x, y0
    a = int(alpha); c = col + (a,); w = max(3, 9 * k) * S
    X = lambda px: (x + lado * px * k) * S; Y = lambda py: (y0 + py * k) * S
    bx = sorted([X(-80), X(70)])
    d.rounded_rectangle([bx[0], Y(-78), bx[1], Y(-8)], radius=int(30 * k * S), fill=fondo + (a,), outline=c, width=int(w * 0.6))
    for lx, ex in ((-40, -10), (30, 70)):
        d.line([(X(lx), Y(-12)), (X(ex), Y(-4))], fill=c, width=int(w))
    bob = 3 * math.sin(t * 1.8)
    d.line([(X(56), Y(-62)), (X(84), Y(-120 + bob)), (X(96), Y(-142 + bob))], fill=c, width=int(w * 2), joint="curve")
    d.line([(X(96), Y(-142 + bob)), (X(126), Y(-120 + bob))], fill=c, width=int(w * 2.3))
    d.ellipse([X(126) - 11 * k * S, Y(-120 + bob) - 11 * k * S, X(126) + 11 * k * S, Y(-120 + bob) + 11 * k * S], fill=c)
    d.polygon([(X(90), Y(-148 + bob)), (X(96), Y(-176 + bob)), (X(104), Y(-146 + bob))], fill=c)
    d.line([(X(-80), Y(-60)), (X(-104), Y(-36))], fill=c, width=int(w * 0.8))
    return x, y0 - 78 * k

def nido(d, g, x, y, t, crias=3, boca=1.0, alpha=255, col=(214, 178, 122)):
    """Nido (cuenco de ramitas) con crías que abren el pico. (x, y) centro del borde de arriba."""
    a = int(alpha)
    for i in range(crias):
        cx = x - 22 + i * 22; hy = y - 14 - 6 * math.sin(t * 6 + i * 2) * boca
        d.ellipse([(cx - 11) * S, (hy - 11) * S, (cx + 11) * S, (hy + 11) * S], fill=CREAM + (a,))
        op = 6 + 6 * boca * (0.5 + 0.5 * math.sin(t * 6 + i * 2))
        d.polygon([(cx * S, (hy - 8) * S), ((cx - 6) * S, (hy - 8 - op) * S), ((cx + 6) * S, (hy - 8 - op) * S)], fill=GOLD + (a,))
    d.chord([(x - 50) * S, (y - 26) * S, (x + 50) * S, (y + 30) * S], 0, 180, fill=col + (a,))
    for i in range(7):
        xx = x - 44 + i * 14
        d.line([(xx * S, (y + 2) * S), ((xx + 18) * S, (y + 18) * S)], fill=(150, 116, 70, a), width=int(3 * S))

def cien_gotas(d, g, cx, cy, t, n=100, sep=24, alpha=255, fuera=(), col=(150, 245, 238), r=7, brillo=0.0):
    """Cuadrícula 10x10 de gotas de luz (las cien partes de la misericordia). fuera: índices que no se dibujan
    (ya han caído). Devuelve la lista de posiciones (x, y) de las 100 gotas."""
    pos = []
    for i in range(100):
        fx, fy = i % 10, i // 10
        pos.append((cx + (fx - 4.5) * sep, cy + (fy - 4.5) * sep))
    for i, (px, py) in enumerate(pos):
        if i >= n or i in fuera: continue
        tw = 0.75 + 0.25 * math.sin(t * 3 + i * 0.7)
        rr = r * (1 + 0.2 * brillo)
        d.ellipse([(px - rr) * S, (py - rr) * S, (px + rr) * S, (py + rr) * S], fill=col + (int(alpha * tw),))
    if alpha > 0:
        g.ellipse([cx - 5.5 * sep - 40, cy - 5.5 * sep - 40, cx + 5.5 * sep + 40, cy + 5.5 * sep + 40], fill=(90, 235, 228, int((50 + 70 * brillo) * alpha / 255)))
    return pos

# ---------------- piezas del 8 dic 2026 (perro que ladra, cascos, notas, farola; puerta del Paraíso, gateo, fuego bajo tierra) ----------------
def perro(d, x, k=1.0, t=0.0, alpha=255, lado=1, ladra=0.0, col=CREAM, fondo=(24, 30, 38), tumbado=0.0, cabeza=0.0, lengua=0.0):
    """Perro de trazo con los pies en el suelo. lado=1 mira a la derecha. ladra 0..1 levanta el hocico y abre la boca;
    tumbado 0..1 lo echa en el suelo (tranquilo); cabeza 0..1 baja el hocico al suelo; lengua 0..1 la saca (jadea). Devuelve (bx, by): punto de la boca."""
    if alpha <= 0 or k <= 0: return (x, GY)
    a = int(alpha); c = col + (a,); w = max(3, 9 * k) * S
    X = lambda px: (x + lado * px * k) * S
    Y = lambda py: (GY + py * k) * S
    baja = 40 * tumbado
    by0, by1 = -100 + baja, -60 + baja                   # cuerpo
    for i, lx in enumerate((-54, -40, 34, 48)):          # patas
        if tumbado < 0.5:
            d.line([(X(lx), Y(by1 - 4)), (X(lx + (4 if i % 2 else -4) * ladra), Y(0))], fill=c, width=int(w))
        else:
            d.line([(X(lx), Y(-6)), (X(lx + 26), Y(-6))], fill=c, width=int(w))
    box = sorted([X(-68), X(62)])
    d.rounded_rectangle([box[0], Y(by0), box[1], Y(by1)], radius=int(20 * k * S), fill=fondo + (a,), outline=c, width=int(w * 0.6))
    tw = math.sin(t * (10 if ladra > 0.1 else 3)) * 10   # cola que se mueve
    d.line([(X(-66), Y(by0 + 8)), (X(-86), Y(by0 - 12 + tw * 0.3)), (X(-94 + tw * 0.4), Y(by0 - 30))], fill=c, width=int(w * 0.7), joint="curve")
    lift = 14 * ladra                                     # cuello corto y cabeza (sube al ladrar)
    hx, hy = 78 + 8 * cabeza, by0 - 12 - lift + 88 * cabeza
    d.line([(X(50), Y(by0 + 10)), (X(hx - 10), Y(hy + 4))], fill=c, width=int(w * 2.2))
    x0, x1 = sorted([X(hx - 24), X(hx + 22)])
    d.ellipse([x0, Y(hy - 19), x1, Y(hy + 19)], fill=c)
    d.polygon([(X(hx - 20), Y(hy - 10)), (X(hx - 30), Y(hy + 22)), (X(hx - 8), Y(hy + 6))], fill=c)   # oreja caída
    if lengua > 0:
        ll = (22 + 5 * math.sin(t * 13)) * lengua
        d.line([(X(hx + 34), Y(hy + 8)), (X(hx + 38), Y(hy + 10 + ll))], fill=(236, 130, 140, a), width=int(w * 1.1))
    ang = 0.12 + 0.6 * ladra                              # hocico y mandíbula
    d.rounded_rectangle(sorted([X(hx + 6), X(hx + 44)]) and [min(X(hx + 6), X(hx + 44)), Y(hy - 12 - 4 * ladra), max(X(hx + 6), X(hx + 44)), Y(hy + 4 - 4 * ladra)], radius=int(7 * k * S), fill=c)
    d.line([(X(hx + 8), Y(hy + 10)), (X(hx + 8 + 32 * math.cos(ang)), Y(hy + 10 + 32 * math.sin(ang)))], fill=c, width=int(w * 0.9))
    d.ellipse([X(hx + 44) - 6 * k * S, Y(hy - 8 - 4 * ladra) - 6 * k * S, X(hx + 44) + 6 * k * S, Y(hy - 8 - 4 * ladra) + 6 * k * S], fill=(30, 30, 34, a))
    d.ellipse([X(hx + 2) - 4 * k * S, Y(hy - 8) - 4 * k * S, X(hx + 2) + 4 * k * S, Y(hy - 8) + 4 * k * S], fill=(30, 30, 34, a))
    return (x + lado * (hx + 44) * k, GY + (hy + 4) * k)

def cascos(d, hx, hy, alpha=255, col=(120, 200, 230), r=34):
    """Cascos de música sobre una cabeza con centro (hx, hy)."""
    if alpha <= 0: return
    a = int(alpha)
    d.arc([(hx - r - 6) * S, (hy - r - 8) * S, (hx + r + 6) * S, (hy + r + 4) * S], 180, 360, fill=col + (a,), width=int(7 * S))
    for sx in (-1, 1):
        d.rounded_rectangle([(hx + sx * (r + 2) - 11) * S, (hy - 14) * S, (hx + sx * (r + 2) + 11) * S, (hy + 16) * S], radius=int(8 * S), fill=col + (a,))

def notas(d, x, y, t, k, seed=3, col=(120, 200, 230), n=4, alto=150):
    """Notas musicales que suben y se desvanecen desde (x, y). k 0..1 intensidad (volumen)."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        ph = (t * 0.7 + i / n + rnd.random() * 0.1) % 1
        px = x + rnd.uniform(-40, 40) + 18 * math.sin(t * 2 + i); py = y - ph * alto
        a = int(255 * k * math.sin(math.pi * ph)); s = (10 + 6 * k)
        if a <= 0: continue
        d.ellipse([(px - s) * S, (py - s * 0.7) * S, (px + s) * S, (py + s * 0.7) * S], fill=col + (a,))
        d.line([((px + s - 2) * S, py * S), ((px + s - 2) * S, (py - 3.2 * s) * S)], fill=col + (a,), width=int(3 * S))
        if i % 2: d.line([((px + s - 2) * S, (py - 3.2 * s) * S), ((px + s + 14) * S, (py - 2.4 * s) * S)], fill=col + (a,), width=int(4 * S))

def barra_volumen(d, x, y, nivel, alpha=255, col=(120, 200, 230), n=6):
    """Barras de volumen (nivel 0..1) con la base en (x, y)."""
    if alpha <= 0: return
    for i in range(n):
        on = nivel * n > i
        h = 14 + i * 9
        d.rectangle([(x + i * 16) * S, (y - h) * S, (x + i * 16 + 10) * S, y * S],
                    fill=(col if on else (70, 76, 90)) + (int(alpha * (1 if on else 0.6)),))

def farola(d, g, x, luz=1.0, alto=430, alpha=255, col=CREAM, lado=1):
    """Farola de calle con la base en (x, GY); la lámpara cuelga hacia lado y da un cono de luz cálida."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,)
    top = GY - alto
    d.line([(x * S, GY * S), (x * S, top * S)], fill=c, width=int(9 * S))
    lx = x + lado * 70
    d.line([(x * S, top * S), (lx * S, top * S)], fill=c, width=int(7 * S))
    d.polygon([((lx - 26) * S, (top + 4) * S), ((lx + 26) * S, (top + 4) * S), ((lx + 16) * S, (top + 30) * S), ((lx - 16) * S, (top + 30) * S)], fill=c)
    if luz > 0:
        d.ellipse([(lx - 13) * S, (top + 24) * S, (lx + 13) * S, (top + 40) * S], fill=(255, 226, 160, int(a * luz)))
        g.polygon([(lx - 16, top + 34), (lx + 16, top + 34), (lx + 150, GY), (lx - 150, GY)], fill=(250, 215, 150, int(55 * luz)))
        g.ellipse([lx - 60, top - 30, lx + 60, top + 90], fill=(250, 220, 150, int(110 * luz)))

# gateo: la figura avanza a cuatro patas hacia la derecha (fase ph hace mover manos y rodillas)
def gateo_pose(ph, lev=0.0):
    s = math.sin(ph); c_ = math.cos(ph)
    p = dict(head=(84, -150 - 6 * lev), neck=(52, -126), hip=(-56, -94), le=(60, -64), lh=(70 + 14 * s, 0), re=(44, -64), rh=(54 - 14 * s, 0),
             lk=(-40 + 10 * c_, -8), lf=(-118 + 10 * c_, -6), rk=(-50 - 10 * c_, -8), rf=(-128 - 10 * c_, -6))
    return p

def fuego_bajo(d, g, x0, x1, k, t, seed=11, col=(200, 70, 40)):
    """Resplandor de fuego bajo tierra entre x0 y x1 (lo que hay «debajo»): brasas rojas que laten. Dibujar en capa under."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(26):
        px = rnd.uniform(x0, x1); py = rnd.uniform(GY + 40, GY + 520)
        r = rnd.uniform(30, 80) * (0.8 + 0.2 * math.sin(t * 3 + i))
        d.ellipse([(px - r) * S, (py - r * 0.6) * S, (px + r) * S, (py + r * 0.6) * S], fill=col + (int(110 * k),))
    for i in range(10):
        px = rnd.uniform(x0, x1); py = GY + 520 - ((t * 60 + rnd.uniform(0, 480)) % 480)
        d.ellipse([(px - 5) * S, (py - 5) * S, (px + 5) * S, (py + 5) * S], fill=(255, 170, 90, int(200 * k)))

def grieta_fuego(d, g, x, k, t, w=150):
    """Grieta en el suelo con llamas que asoman (la salida del Fuego). k 0..1 tamaño de las llamas."""
    d.polygon([((x - w / 2) * S, GY * S), ((x - w / 4) * S, (GY + 14) * S), (x * S, (GY + 8) * S), ((x + w / 4) * S, (GY + 16) * S), ((x + w / 2) * S, GY * S)],
              fill=(20, 10, 10, 255))
    if k > 0:
        for i, (dx, h) in enumerate(((-45, 70), (-10, 110), (25, 85), (55, 60))):
            llama(d, g, x + dx, GY + 4, h * k, 20, t, alpha=230, col=(240, 110, 60), seed=i * 3)
        g.ellipse([x - w, GY - 120 * k, x + w, GY + 60], fill=(250, 120, 60, int(120 * k)))

def puerta_paraiso(d, g, x, abre, t, luz=1.0, alto=400, ancho=230, alpha=255, col=CREAM):
    """Puerta del Paraíso: arco con dos hojas de luz que se abren (abre 0..1). Base en (x, GY)."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,)
    hw = ancho / 2; top = GY - alto
    for sx in (-1, 1):                                     # columnas
        d.rectangle([(x + sx * hw - 14) * S if sx < 0 else (x + sx * hw) * S, top * S + 60 * S, (x + sx * hw) * S if sx < 0 else (x + sx * hw + 14) * S, GY * S], fill=c)
    d.arc([(x - hw - 14) * S, (top - 20) * S, (x + hw + 14) * S, (top + 140) * S], 180, 360, fill=c, width=int(14 * S))
    star8(d, x, top - 40, 22, t * 0.4, alpha=a)
    # interior de luz
    g.rectangle([x - hw, top + 40, x + hw, GY], fill=(130, 240, 232, int(110 * luz * (0.3 + 0.7 * abre))))
    d.rectangle([(x - hw) * S, (top + 60) * S, (x + hw) * S, GY * S], fill=(150, 245, 238, int(a * 0.35 * luz * (0.2 + 0.8 * abre))))
    # hojas
    hoja = hw * (1 - abre)
    for sx in (-1, 1):
        x0, x1 = sorted([x + sx * hw, x + sx * (hw - hoja)])
        if x1 - x0 > 2:
            d.rectangle([x0 * S, (top + 60) * S, x1 * S, GY * S], fill=(32, 44, 54, a), outline=c, width=int(4 * S))

def mundos(d, g, cx, cy, n, t, r=58, sep=150, alpha=255):
    """Hasta 11 globos (el mundo y diez veces más) en dos filas centrados en (cx, cy). n puede ser fraccionario."""
    pos = [(-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (-2.5, 1), (-1.5, 1), (-0.5, 1), (0.5, 1), (1.5, 1), (2.5, 1)]
    for i in range(min(11, int(math.ceil(n)))):
        px, py = pos[i]; k = min(1, n - i)
        rr = r * (0.4 + 0.6 * k)
        globo(d, g, cx + px * sep, cy + py * sep * 0.95, rr, t + i, alpha=alpha * k)


# ---------------- piezas del 11 dic 2026 (pelota que bota, niño que juega, pose de llamar, hormiga, hormiguero, ejército en marcha) ----------------

LLAMA = dict(P["stand"]); LLAMA.update(head=(6, -300), re=(30, -240), rh=(30, -292), le=(-30, -214), lh=(-60, -170))   # mano en la boca llamando (hacia la izquierda: espejo())

def pelota(d, g, x, yb, t, bota=1.0, r=17, alpha=255, col=CREAM, luz=0.0, periodo=0.8, alto=90):
    """Pelota de rayas que bota sobre yb (suelo). bota 0..1 la altura del bote. Devuelve (x, y) del centro."""
    if alpha <= 0: return x, yb - r
    ph = (t / periodo) % 1
    y = yb - r - alto * bota * 4 * ph * (1 - ph)
    sq = 1 - 0.18 * bota * max(0, 1 - min(ph, 1 - ph) * 12)       # se aplasta al tocar el suelo
    a = int(alpha); rx, ry = r / sq ** 0.5, r * sq
    d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=col + (a,))
    d.arc([(x - rx * 0.55) * S, (y - ry) * S, (x + rx * 0.55) * S, (y + ry) * S], 270, 450, fill=(30, 40, 50, a), width=int(3 * S))
    d.line([((x - rx) * S, y * S), ((x + rx) * S, y * S)], fill=(30, 40, 50, a), width=int(3 * S))
    if luz > 0: g.ellipse([x - 50, y - 50, x + 50, y + 50], fill=(130, 240, 232, int(110 * luz)))
    return x, y

def nino(d, x, t, k=0.58, juega=0.0, andar=0.0, salta=0.0, triste=0.0, alpha=255, col=CREAM, y0=GY, lado=1):
    """Niño (figura pequeña). juega 0..1 = bota una pelota con la mano; andar = camina; salta 0..1 = da saltitos de alegría; triste = cabizbajo."""
    if andar > 0:
        p = walk_pose(t * 9, amp=0.9 * andar)
    else:
        p = dict(P["stand"])
    if juega > 0:
        b = math.sin(t / 0.8 * 2 * math.pi) * 0.5 + 0.5
        p["re"] = (30, -212 + 10 * juega); p["rh"] = (lerp(32, 58, juega), lerp(-150, -170 + 30 * b, juega))
    if triste > 0:
        p = lerp_pose(p, dict(P["stand"], head=(16, -282), neck=(10, -248), lh=(-24, -140), rh=(24, -140)), triste)
    if salta > 0:
        p = lerp_pose(p, P["joy"], salta)
        y0 = y0 - 26 * salta * abs(math.sin(t * 5))
    if lado < 0: p = espejo(p)
    mini_figure(d, x, p, k=k, col=col, alpha=alpha, y0=y0)
    return x + p["rh"][0] * k, y0 + p["rh"][1] * k

HORMIGA = (232, 228, 214)
def hormiga(d, x, y, k=1.0, t=0.0, alpha=255, lado=1, andar=1.0, col=HORMIGA, grita=0.0, ph=0.0):
    """Hormiga de perfil: abdomen, cintura fina, tórax, cabeza, antenas acodadas y 6 patas con la rodilla alta (animadas).
    (x, y) = punto del suelo bajo el tórax. lado=1 mira a la derecha. grita 0..1 levanta la cabeza y las patas delanteras (aviso)."""
    if alpha <= 0 or k <= 0: return
    a = int(alpha); c = col + (a,); L = lado; gk = grita
    def P_(px, py): return ((x + L * px * k) * S, (y + py * k) * S)
    def E(cx, cy, rx, ry):
        X, Y = P_(cx, cy); d.ellipse([X - rx * k * S, Y - ry * k * S, X + rx * k * S, Y + ry * k * S], fill=c)
    lw = max(2, int(1.9 * k * S))
    E(-18, -12 + 3 * gk, 11, 7.5)                          # abdomen
    d.line([P_(-9, -13 + 2 * gk), P_(-4, -14 - 2 * gk)], fill=c, width=lw)   # cintura
    E(1, -15 - 5 * gk, 6.5, 4.5)                           # tórax
    hx, hy = 11 + 1 * gk, -18 - 12 * gk
    E(hx, hy, 5.5, 5)                                      # cabeza
    for s_ in (0, 1):                                      # antenas acodadas
        wob = 1.5 * math.sin(t * 7 + s_ * 2)
        d.line([P_(hx + 1 + 2 * s_, hy - 3), P_(hx + 2 + 3 * s_, hy - 12 + 2 * s_ - 3 * gk + wob), P_(hx + 11 + 2 * s_, hy - 16 + 3 * s_ - 4 * gk + wob)], fill=col + (int(a * (1 - 0.35 * s_)),), width=max(2, int(1.6 * k * S)), joint="curve")
    for i, (bx, kx, fx) in enumerate(((-2, -10, -22), (1, -3, -6), (4, 10, 18))):
        sw = math.sin(t * 15 * max(andar, 0.01) + ph + i * 2.1) * 5 * min(andar, 1.5)
        top = (bx, -14 - 4 * gk)
        if i == 2 and gk > 0:
            kn = (lerp(kx + sw * 0.5, 14, gk), lerp(-24, -30, gk)); ft = (lerp(fx + sw, 22, gk), lerp(0, -38, gk))
        else:
            lift = max(0, math.cos(t * 15 * max(andar, 0.01) + ph + i * 2.1)) * 3 * min(andar, 1)
            kn = (kx + sw * 0.5, -21); ft = (fx + sw, -lift)
        d.line([P_(*top), P_(*kn), P_(*ft)], fill=c, width=lw, joint="curve")

def _tuneles(seed=4, entradas=(600, 760, 910)):
    rnd = random.Random(seed); out = []
    for i, ex in enumerate(entradas):
        pts = [(ex, GY + 2)]; px, py = ex, GY + 2
        for _ in range(5):
            px += rnd.uniform(-45, 45); py += rnd.uniform(40, 70); pts.append((px, py))
        out.append((pts, (px, py + 26), rnd.uniform(56, 76)))
    return out
TUNELES = _tuneles()

def hormiguero(d, g, k, t, luz=0.0, llenas=0.0, alpha=255, col=CREAM):
    """Túneles y cámaras bajo el suelo (lo que no se ve). k 0..1 los dibuja; llenas 0..1 pone hormiguitas dentro; luz 0..1 las ilumina en turquesa."""
    if k <= 0: return
    a = int(alpha * k)
    for i, (pts, (cx, cy), rr) in enumerate(TUNELES):
        d.line([(px * S, py * S) for px, py in pts + [(cx, cy - rr * 0.5)]], fill=col + (int(a * 0.55),), width=int(10 * S), joint="curve")
        d.ellipse([(cx - rr) * S, (cy - rr * 0.55) * S, (cx + rr) * S, (cy + rr * 0.55) * S],
                  fill=(130, 240, 232, int(90 * luz * k)) if luz > 0 else (20, 24, 30, a), outline=col + (int(a * 0.7),), width=int(3 * S))
        if luz > 0: g.ellipse([cx - rr - 40, cy - rr * 0.55 - 40, cx + rr + 40, cy + rr * 0.55 + 40], fill=(90, 235, 225, int(110 * luz)))
        for j in range(int(7 * llenas)):
            ax = cx - rr * 0.6 + (j % 4) * rr * 0.4 + 4 * math.sin(t * 2 + j); ay = cy + rr * 0.2 - (j // 4) * 16
            hormiga(d, ax, ay, k=0.42, t=t, alpha=a, lado=1 if j % 2 else -1, andar=0.3, ph=j)
        d.ellipse([(pts[0][0] - 16) * S, (GY - 6) * S, (pts[0][0] + 16) * S, (GY + 6) * S], fill=(14, 16, 20, a), outline=col + (int(a * 0.8),), width=int(2 * S))

def ejercito(d, g, x_frente, t, andar=1.0, filas=3, n=6, sep=78, alpha=220, col=(196, 192, 204), banderas=True):
    """Ejército en marcha hacia la derecha: filas de soldados con lanza (las de atrás más pequeñas y tenues). x_frente = x del primero."""
    for f in range(filas - 1, -1, -1):
        k = 0.72 - 0.1 * f; al = alpha * (1 - 0.25 * f); y0 = GY - 26 * f
        for i in range(n):
            x = x_frente - i * sep - f * 34
            if x < -60 or x > W + 60: continue
            p = walk_pose(t * 6 + i * 0.7 + f, amp=0.8 * andar)
            mini_figure(d, x, p, k=k, col=col, alpha=al, y0=y0)
            hx, hy = x + p["rh"][0] * k, y0 + p["rh"][1] * k
            d.line([((hx - 6) * S, (hy + 50 * k) * S), ((hx + 18) * S, (hy - 240 * k) * S)], fill=col + (int(al * 0.85),), width=int(4 * S))
            d.polygon([((hx + 18) * S, (hy - 240 * k - 22) * S), ((hx + 11) * S, (hy - 240 * k + 4) * S), ((hx + 25) * S, (hy - 240 * k + 2) * S)], fill=col + (int(al),))
            if banderas and i % 3 == 1 and f == filas - 1:
                tx, ty = hx + 18, hy - 240 * k
                wv = 6 * math.sin(t * 5 + i)
                d.polygon([(tx * S, (ty + 4) * S), ((tx - 46) * S, (ty + 12 + wv) * S), (tx * S, (ty + 26) * S)], fill=(150, 245, 238, int(al * 0.8)))

# ---------------- piezas del 12 dic 2026 (lupa con perfil y nariz, lavabo, gato, cuenco, recuerdos bajo tierra, temblor) ----------------
_PERFIL = [(-170, -170), (-20, -170), (2, -140), (8, -106), (0, -76), (10, -52), (40, -20), (74, 10), (100, 34), (98, 54), (80, 64), (50, 67),
           (44, 84), (62, 98), (50, 112), (60, 126), (40, 144), (52, 170), (36, 200), (-170, 200)]
_CANAL = [(76, 58), (52, 38), (22, 12), (-4, -18), (-22, -52)]        # de la aleta de la nariz a lo alto de ella

def _en_canal(u):
    u = max(0.0, min(1.0, u)) * (len(_CANAL) - 1); i = min(int(u), len(_CANAL) - 2); f = u - i
    return lerp(_CANAL[i][0], _CANAL[i + 1][0], f), lerp(_CANAL[i][1], _CANAL[i + 1][1], f)

def lupa_nariz(fg, d, g, cx, cy, r, t, revela=0.0, sombra_k=1.0, sombra_u=1.0, agua=0.0, limpio=0.0, alpha=255, hacia=None, inter=1.0):
    """Lupa redonda con el perfil de una cara (sin rasgos: solo la silueta) y el canal de la nariz por dentro.
    revela 0 = solo un «?» · 1 = se ve el perfil; sombra_k 0..1 la sombra que duerme en la nariz (sombra_u 1 = en lo alto, 0 = en la salida);
    agua 0..1: un ciclo de agua que entra (0→0.5) y sale (0.5→1); limpio 0..1 ilumina el canal. hacia=(x, y): línea hasta la cabeza."""
    if alpha <= 0 or r < 4: return
    a = int(alpha); k = r / 150 * S; n = int(2 * r * S); c = n / 2
    if hacia:
        ang = math.atan2(hacia[1] - cy, hacia[0] - cx)
        d.line([((cx + r * math.cos(ang)) * S, (cy + r * math.sin(ang)) * S), (hacia[0] * S, hacia[1] * S)], fill=CREAM + (int(a * 0.55),), width=int(3 * S))
    im = Image.new("RGBA", (n, n), (12, 22, 30, 255)); q = ImageDraw.Draw(im)
    M = lambda p: (c + (p[0] - 8) * k, c + p[1] * k)
    if revela > 0:
        ra = int(255 * revela)
        cara = [M(p) for p in spline(_PERFIL, 6)]
        pl = Image.new("RGBA", (n, n), (0, 0, 0, 0)); e = ImageDraw.Draw(pl)
        e.polygon(cara + [M((-170, 200)), M((-170, -170))], fill=(70, 92, 106, ra))
        e.line(cara, fill=CREAM + (ra,), width=int(6 * k), joint="curve")
        cc = tuple(int(lerp(u_, v_, limpio)) for u_, v_ in zip((14, 18, 26), (70, 215, 210)))
        cpt = [M(_en_canal(i / 24)) for i in range(25)]
        for i, (px, py) in enumerate(cpt):
            rr = (14 + 12 * i / 24) * k
            e.ellipse([px - rr, py - rr, px + rr, py + rr], fill=cc + (ra,))
        if 0 < agua < 1:                                          # agua que entra y sale
            u1 = seg(agua, 0, 0.45) if agua < 0.5 else 1 - seg(agua, 0.55, 0.95)
            for i in range(22):
                u_ = i / 21
                if u_ <= u1:
                    px, py = M(_en_canal(u_)); rr = (10 + 8 * u_) * k
                    e.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(110, 205, 235, ra))
            if agua > 0.5:
                rnd = random.Random(int(sombra_u * 10)); v = seg(agua, 0.5, 1.0)
                for i in range(16):
                    ang = rnd.uniform(0.1, 1.2); dist = v * rnd.uniform(40, 130)
                    px, py = M((70 + dist * math.cos(ang), 54 + dist * math.sin(ang))); rr = rnd.uniform(3, 7) * k
                    e.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(140, 225, 245, int(ra * (1 - v * 0.8))))
        if sombra_k > 0:
            sx, sy = _en_canal(sombra_u) if sombra_u >= 0 else (76 - 60 * sombra_u, 58 - 40 * sombra_u)
            for j, (ox, oy, rr) in enumerate(((0, 0, 21), (10, 15, 16), (-7, -15, 15), (17, 27, 10))):
                oy += 2.5 * math.sin(t * 2.2 + j); rr = rr * sombra_k * (1 + 0.05 * math.sin(t * 2.2))
                px, py = M((sx + ox, sy + oy)); e.ellipse([px - rr * k, py - rr * k, px + rr * k, py + rr * k], fill=(138, 112, 178, int(ra * sombra_k)))
        im.alpha_composite(pl)
    if inter > 0 and revela < 1:
        sz = 150 * (1 + 0.06 * math.sin(t * 4)); f = ImageFont.truetype(N.FONT_B, int(sz * k))
        q = ImageDraw.Draw(im); q.text((c, c), "?", font=f, fill=(190, 235, 230, int(255 * inter * (1 - revela))), anchor="mm")
    mask = Image.new("L", (n, n), 0); ImageDraw.Draw(mask).ellipse([0, 0, n - 1, n - 1], fill=a); im.putalpha(mask)
    fg.alpha_composite(im, (int((cx - r) * S), int((cy - r) * S)))
    col = tuple(int(lerp(u_, v_, limpio)) for u_, v_ in zip(CREAM, (130, 240, 232)))
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], outline=col + (a,), width=int(7 * S))
    if limpio > 0: g.ellipse([cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20], fill=(90, 230, 225, int(110 * limpio * a / 255)))

def lavabo(d, g, x, t, agua=0.0, h=150, w=120, alpha=255, col=CREAM):
    """Lavabo con grifo y pie (x centro). agua 0..1 abre el chorro."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,); y = GY - h
    d.line([(x * S, (y + 34) * S), (x * S, GY * S)], fill=c, width=int(12 * S))
    d.line([((x - 30) * S, (GY - 3) * S), ((x + 30) * S, (GY - 3) * S)], fill=c, width=int(7 * S))
    d.pieslice([(x - w / 2) * S, (y - 42) * S, (x + w / 2) * S, (y + 42) * S], 0, 180, fill=(30, 44, 54, a), outline=c, width=int(5 * S))
    d.line([((x - w / 2 - 6) * S, y * S), ((x + w / 2 + 6) * S, y * S)], fill=c, width=int(7 * S))
    gx = x + w / 2 - 12
    d.line([(gx * S, y * S), (gx * S, (y - 46) * S), ((gx - 44) * S, (y - 46) * S), ((gx - 44) * S, (y - 34) * S)], fill=c, width=int(8 * S), joint="curve")
    if agua > 0:
        d.line([((gx - 44) * S, (y - 32) * S), ((gx - 44 + 1.5 * math.sin(t * 20)) * S, (y + 2) * S)], fill=(130, 215, 240, int(a * agua)), width=int(7 * S))
        g.ellipse([gx - 74, y - 40, gx - 14, y + 20], fill=(100, 220, 235, int(90 * agua)))

LAVA = dict(P["stand"]); LAVA.update(head=(34, -276), neck=(22, -242), hip=(-8, -126), le=(34, -196), lh=(62, -252), re=(52, -190), rh=(72, -246))   # inclinado sobre el lavabo, manos a la nariz
COGE_AGUA = dict(LAVA); COGE_AGUA.update(le=(40, -190), lh=(96, -172), re=(56, -184), rh=(108, -170))                                             # manos bajo el chorro
LANZA = dict(P["stand"]); LANZA.update(head=(-8, -298), neck=(-4, -260), re=(-30, -292), rh=(-52, -340), le=(34, -232), lh=(74, -214))            # brazo atrás para lanzar
LANZADO = dict(P["stand"]); LANZADO.update(head=(14, -292), neck=(8, -256), re=(50, -246), rh=(104, -214), le=(-26, -208), lh=(-44, -160))         # tras el lanzamiento
AGACHADO = dict(head=(62, -176), neck=(46, -144), hip=(-18, -70), le=(64, -88), lh=(98, -26), re=(76, -92), rh=(112, -30), lk=(34, -84), lf=(10, 0), rk=(-2, -10), rf=(-46, -4))   # rodilla en tierra, deja algo en el suelo

def gato(d, x, k=1.0, t=0.0, alpha=255, lado=1, bebe=0.0, corre=0.0, triste=0.0, col=CREAM, fondo=(24, 30, 38)):
    """Gato de trazo con los pies en el suelo. lado=1 mira a la derecha. Sentado por defecto; bebe 0..1 baja la cabeza al cuenco;
    corre 0..1 huye estirado; triste 0..1 cabeza y cola caídas. Devuelve (x, y) de la boca."""
    if alpha <= 0 or k <= 0: return (x, GY)
    a = int(alpha); c = col + (a,); w = max(3, 8 * k) * S
    X = lambda px: (x + lado * px * k) * S
    Y = lambda py: (GY + py * k) * S
    L = lambda pts, ww=w: d.line([(X(p), Y(q)) for p, q in pts], fill=c, width=int(ww), joint="curve")
    if corre > 0.3:
        f = math.sin(t * 22)
        box = sorted([X(-46), X(44)]); d.rounded_rectangle([box[0], Y(-66), box[1], Y(-34)], radius=int(16 * k * S), fill=fondo + (a,), outline=c, width=int(w * 0.7))
        for lx, s_ in ((-36, 1), (-28, -1), (30, 1), (38, -1)): L([(lx, -38), (lx + 24 * f * s_, -2)])
        L([(-44, -58), (-74, -84), (-92, -76)]); hx, hy = 58, -78
    else:
        cab = 44 * bebe + 12 * triste
        cuerpo = [(-34, 0), (-40, -34), (-26, -66), (2, -84 + 22 * bebe), (24, -70 + 22 * bebe), (28, -30), (26, 0)]
        d.polygon([(X(p), Y(q)) for p, q in spline(cuerpo, 6)], fill=fondo + (a,)); L(spline(cuerpo, 6) + [(-34, 0)], w * 0.7)
        L([(14, -44), (18, 0)], w * 0.8)
        s_ = math.sin(t * 2.4) * 8 * (1 - triste)
        L(spline([(-34, -6), (-62, -8), (-76, -28 + 18 * triste), (-66 + s_, -56 + 46 * triste)], 6), w * 0.9)
        hx, hy = 24 + 20 * bebe, -104 + cab + (2 * math.sin(t * 9) if bebe > 0.8 else 0)
    r = 24
    for sx in (-1, 1):                                    # orejas de punta
        d.polygon([(X(hx + sx * 21), Y(hy - 8)), (X(hx + sx * 17), Y(hy - 40 + 6 * triste)), (X(hx + sx * 2), Y(hy - 20))], fill=c)
    x0, x1 = sorted([X(hx - r), X(hx + r)]); d.ellipse([x0, Y(hy - r * 0.86), x1, Y(hy + r * 0.86)], fill=c)
    for sy in (-3, 4):                                    # bigotes
        L([(hx + 18, hy + 6), (hx + 42, hy + 6 + sy * 2)], 2 * S)
    return (x + lado * (hx + 16) * k, GY + (hy + 14) * k)

def cuenco(d, g, x, t, lleno=1.0, y=GY, w=84, h=34, alpha=255, col=GOLD):
    """Cuenco de agua en el suelo (centro x, base y). lleno 0..1."""
    if alpha <= 0: return
    a = int(alpha)
    d.pieslice([(x - w / 2) * S, (y - 2 * h) * S, (x + w / 2) * S, y * S], 0, 180, fill=(70, 60, 44, a), outline=col + (a,), width=int(4 * S))
    ry = 8; d.ellipse([(x - w / 2) * S, (y - h - ry) * S, (x + w / 2) * S, (y - h + ry) * S], fill=(30, 34, 40, a), outline=col + (a,), width=int(4 * S))
    if lleno > 0:
        q = 0.82 * lleno; d.ellipse([(x - w / 2 * q) * S, (y - h - ry * q * 0.7) * S, (x + w / 2 * q) * S, (y - h + ry * q * 0.7) * S], fill=(120, 225, 240, a))
        g.ellipse([x - w / 2, y - h - 26, x + w / 2, y - h + 22], fill=(100, 225, 235, int(110 * lleno * a / 255)))

def recuerdo(d, g, x, y, icono, k, t, bueno=True, brillo=0.0, r=52, alpha=255):
    """Recuerdo guardado bajo tierra: cápsula redonda con lo que pasó encima (la tierra lo guarda). k 0..1 aparece.
    icono: 'piedra', 'cuenco', 'basura', 'pan', 'grito', 'flor'. bueno=False lo pinta en humo rojizo; brillo 0..1 lo enciende."""
    if k <= 0 or alpha <= 0: return
    rr = r * (0.4 + 0.6 * k) * (1 + 0.05 * brillo * math.sin(t * 6)); a = int(alpha * k)
    col = (140, 240, 232) if bueno else (206, 104, 92)
    d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=((16, 46, 54) if bueno else (44, 24, 30)) + (a,), outline=col + (a,), width=int(5 * S))
    for j in range(3):                                    # anillos de tierra que lo guardan
        q = rr + 12 + 10 * j; d.arc([(x - q) * S, (y - q) * S, (x + q) * S, (y + q) * S], 200 + 25 * j, 330 - 15 * j, fill=col + (int(a * (0.5 - 0.13 * j)),), width=int(3 * S))
    if brillo > 0: g.ellipse([x - rr - 30, y - rr - 30, x + rr + 30, y + rr + 30], fill=col + (int(150 * brillo * a / 255),))
    z = rr / 52; c = (235, 232, 220, a)
    if icono == "piedra":
        piedra(d, x + 8 * z, y - 4 * z, r=19 * z, alpha=a, rot=0.4, col=(170, 150, 150))
        for q in (-14, 0, 14): d.line([((x - 36 * z) * S, (y + (q + 4) * z) * S), ((x - 18 * z) * S, (y + q * z) * S)], fill=c, width=int(4 * z * S))
    elif icono == "cuenco": cuenco(d, g, x, t, 1.0, y=y + 18 * z, w=62 * z, h=26 * z, alpha=a)
    elif icono == "basura":
        piedra(d, x, y + 2 * z, r=20 * z, alpha=a, rot=1.1, col=(196, 190, 180))
        d.line([((x - 10 * z) * S, (y - 6 * z) * S), ((x + 2 * z) * S, (y + 6 * z) * S), ((x + 12 * z) * S, (y - 4 * z) * S)], fill=(100, 96, 96, a), width=int(3 * z * S))
    elif icono == "pan": bocado(d, g, x, y + 16 * z, alpha=a, brillo=0.4, r=24 * z)
    elif icono == "grito":
        f = ImageFont.truetype(N.FONT_B, int(56 * z * S)); d.text((x * S, y * S), "!", font=f, fill=c, anchor="mm")
    elif icono == "flor":
        for q in range(5):
            an = q * 2 * math.pi / 5 + t * 0.3; px, py = x + 15 * z * math.cos(an), y + 15 * z * math.sin(an)
            d.ellipse([(px - 11 * z) * S, (py - 11 * z) * S, (px + 11 * z) * S, (py + 11 * z) * S], fill=(255, 245, 230, a))
        d.ellipse([(x - 8 * z) * S, (y - 8 * z) * S, (x + 8 * z) * S, (y + 8 * z) * S], fill=GOLD + (a,))

def temblor(img, t, k, amp=13):
    """Terremoto: desplaza la imagen final (array) unos píxeles. k 0..1 intensidad. Usar sobre lo que devuelve finish()."""
    if k <= 0: return img
    dx = int(round(amp * k * math.sin(t * 47))); dy = int(round(amp * 0.7 * k * math.sin(t * 61 + 1)))
    return np.roll(np.roll(img, dx, axis=1), dy, axis=0)

def suelo_abierto(d, g, k, t, seed=4, col=(150, 245, 238), x0=40, x1=1040, n=9):
    """El suelo se raja de lado a lado y sale luz de las grietas (la tierra que va a hablar). k 0..1."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        px = lerp(x0, x1, (i + 0.5) / n) + rnd.uniform(-30, 30); py = GY; pts = [(px, py)]
        for _ in range(5):
            px += rnd.uniform(-34, 34); py += rnd.uniform(16, 40) * k; pts.append((px, py))
        d.line([(p * S, q * S) for p, q in pts], fill=col + (int(230 * k),), width=int((3 + 3 * k) * S), joint="curve")
        g.ellipse([pts[0][0] - 40, GY - 50 * k, pts[0][0] + 40, GY + 60 * k], fill=col + (int(110 * k * (0.7 + 0.3 * math.sin(t * 5 + i))),))

# ---------------- piezas del 13 dic 2026 (mezquita con minarete, telaraña-casa, araña, viento) ----------------
def mezquita(d, g, x, t, luz=0.0, alto=500, alpha=255, col=CREAM, fondo=(16, 20, 28)):
    """Mezquita pequeña de líneas: cúpula delante y minarete detrás (centrado en x). luz 0..1 enciende puerta y ventana del
    minarete (adhan). Devuelve (x, y) del balcón del minarete, de donde sale la voz del adhan."""
    a = int(alpha); c = col + (a,); lw = int(5 * S)
    top = GY - alto; bal = top + 120
    # minarete: torre ancha hasta el balcón, más estrecha arriba, cupulita, aguja y media luna
    d.rectangle([(x - 28) * S, bal * S, (x + 28) * S, GY * S], fill=fondo + (a,), outline=c, width=lw)
    d.polygon([((x - 46) * S, bal * S), ((x + 46) * S, bal * S), ((x + 30) * S, (bal + 22) * S), ((x - 30) * S, (bal + 22) * S)], fill=c)
    for xx in range(-40, 44, 16): d.line([((x + xx) * S, (bal - 22) * S), ((x + xx) * S, bal * S)], fill=c, width=int(3 * S))
    d.line([((x - 46) * S, (bal - 22) * S), ((x + 46) * S, (bal - 22) * S)], fill=c, width=int(3 * S))
    d.rectangle([(x - 20) * S, (top + 36) * S, (x + 20) * S, (bal - 22) * S], fill=fondo + (a,), outline=c, width=lw)
    d.chord([(x - 24) * S, (top + 10) * S, (x + 24) * S, (top + 60) * S], 180, 360, fill=c)
    d.line([(x * S, (top + 12) * S), (x * S, (top - 22) * S)], fill=c, width=int(3 * S))
    d.arc([(x - 13) * S, (top - 52) * S, (x + 13) * S, (top - 26) * S], 300, 160, fill=GOLD + (a,), width=int(4 * S))
    wy = bal + 22                                         # ventana en arco del minarete
    d.rounded_rectangle([(x - 10) * S, wy * S, (x + 10) * S, (wy + 40) * S], radius=10 * S, fill=(250, 215, 140, int(a * (0.25 + 0.75 * luz))))
    # sala de oración con cúpula delante
    bx0, bx1, bt = x - 105, x + 105, GY - 150
    d.rectangle([bx0 * S, bt * S, bx1 * S, GY * S], fill=fondo + (a,), outline=c, width=lw)
    d.chord([(x - 78) * S, (bt - 78) * S, (x + 78) * S, (bt + 78) * S], 180, 360, fill=fondo + (a,), outline=c, width=lw)
    d.line([(x * S, (bt - 78) * S), (x * S, (bt - 104) * S)], fill=c, width=int(3 * S))
    d.arc([(x - 11) * S, (bt - 128) * S, (x + 11) * S, (bt - 106) * S], 300, 160, fill=GOLD + (a,), width=int(4 * S))
    d.rounded_rectangle([(x - 30) * S, (GY - 100) * S, (x + 30) * S, GY * S], radius=28 * S, fill=(250, 215, 140, int(a * (0.18 + 0.7 * luz))), outline=c, width=int(4 * S))
    for sx in (-70, 70):
        d.rounded_rectangle([(x + sx - 12) * S, (GY - 110) * S, (x + sx + 12) * S, (GY - 66) * S], radius=12 * S, fill=(250, 215, 140, int(a * (0.15 + 0.6 * luz))))
    if luz > 0:
        g.ellipse([x - 140, GY - 160, x + 140, GY + 30], fill=(250, 215, 140, int(70 * luz)))
        g.ellipse([x - 60, wy - 40, x + 60, wy + 80], fill=(250, 215, 140, int(90 * luz)))
    return x, bal - 30

def _web_pts(x0, x1, h, roof):
    cx = (x0 + x1) / 2
    outline = [(x0, GY), (x0, GY - h), (cx, GY - h - roof), (x1, GY - h), (x1, GY)]
    pts = []                                              # puntos de anclaje repartidos por el contorno
    for (ax, ay), (bx, by) in zip(outline[:-1], outline[1:]):
        n = 3
        for i in range(n): pts.append((lerp(ax, bx, i / n), lerp(ay, by, i / n)))
    pts.append(outline[-1])
    return (cx, GY - h * 0.58), pts

def telarana_casa(d, g, x0, x1, k, t, rota=0.0, brillo=0.0, alpha=255, h=330, roof=130, col=(205, 210, 222), seed=3, viento=1):
    """Casa hecha de TELARAÑA (Corán 29:41): radios y espiral con forma de casa. k 0..1 la teje (crece), brillo 0..1 destellos
    dorados (parece valiosa), rota 0..1 el viento la rompe: los hilos se sueltan y salen volando hacia 'viento' (+1 derecha).
    Devuelve el centro (cx, cy)."""
    if k <= 0 or alpha <= 0: return None
    cx_, cy_ = (x0 + x1) / 2, GY
    hk, rk = h * (0.45 + 0.55 * k), roof * (0.45 + 0.55 * k)
    wk = (x1 - x0) * (0.6 + 0.4 * k) / 2
    (cx, cy), pts = _web_pts(cx_ - wk, cx_ + wk, hk, rk)
    rnd = random.Random(seed)
    a = int(alpha)
    def frag(p, q, i):                                   # dibuja un hilo, o sus restos volando si está roto
        sway = 3 * math.sin(t * 2 + i)
        if rota <= 0:
            d.line([(p[0] * S, (p[1] + sway * 0.3) * S), (q[0] * S, (q[1] + sway) * S)], fill=col + (a,), width=int(2 * S)); return
        r0 = rnd.random()
        if r0 > rota * 1.3:                              # aún aguanta, pero tiembla
            j = 14 * rota * math.sin(t * 23 + i)
            d.line([(p[0] * S, (p[1] + j * 0.4) * S), (q[0] * S, (q[1] + j) * S)], fill=col + (a,), width=int(2 * S))
        else:                                            # roto: el trozo sale volando y se desvanece
            u = min(1, (rota * 1.3 - r0) * 2.2)
            dx = viento * u * (260 + 300 * rnd.random()); dy = -u * (120 + 200 * rnd.random()) + 40 * math.sin(t * 6 + i)
            al = int(a * (1 - u))
            if al > 4:
                mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
                d.line([((mx + (p[0] - mx) * (1 - u * 0.6) + dx) * S, (my + (p[1] - my) * (1 - u * 0.6) + dy) * S),
                        ((mx + (q[0] - mx) * (1 - u * 0.6) + dx + 20 * u) * S, (my + (q[1] - my) * (1 - u * 0.6) + dy + 30 * u) * S)],
                       fill=col + (al,), width=int(2 * S))
    i = 0
    for p in pts:                                        # radios
        frag((cx, cy), p, i); i += 1
    rings = 6
    for r in range(1, rings + 1):                        # espiral (anillos con forma de casa, algo combados)
        f = r / (rings + 0.6)
        ring = [(lerp(cx, p[0], f), lerp(cy, p[1], f)) for p in pts]
        for p, q in zip(ring[:-1], ring[1:]):
            mid = ((p[0] + q[0]) / 2 + (cx - (p[0] + q[0]) / 2) * 0.06, (p[1] + q[1]) / 2 + (cy - (p[1] + q[1]) / 2) * 0.06)
            frag(p, mid, i); frag(mid, q, i + 1); i += 2
    outline_k = 1 - rota
    if outline_k > 0:                                    # contorno de la casa
        poly = [(cx_ - wk, GY), (cx_ - wk, GY - hk), (cx_, GY - hk - rk), (cx_ + wk, GY - hk), (cx_ + wk, GY)]
        d.line([(p * S, q * S) for p, q in poly], fill=col + (int(a * outline_k),), width=int(3 * S), joint="curve")
    if brillo > 0:                                       # destellos dorados que recorren los hilos
        for j in range(14):
            p = pts[j % len(pts)]; u = (t * 0.35 + j * 0.13) % 1
            px, py = lerp(cx, p[0], u), lerp(cy, p[1], u)
            al = int(230 * brillo * (1 - rota) * (0.5 + 0.5 * math.sin(t * 5 + j)))
            if al > 0:
                d.ellipse([(px - 4) * S, (py - 4) * S, (px + 4) * S, (py + 4) * S], fill=GOLD + (al,))
                g.ellipse([px - 22, py - 22, px + 22, py + 22], fill=(250, 215, 140, int(al * 0.5)))
        g.ellipse([cx - wk - 40, GY - hk - rk - 30, cx + wk + 40, GY + 10], fill=(250, 215, 140, int(40 * brillo * (1 - rota))))
    return cx, cy

def arana(d, x, y, k=1.0, t=0.0, alpha=255, col=CREAM, hilo_y=None):
    """Araña pequeña de líneas en (x, y); hilo_y dibuja el hilo del que cuelga."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,)
    if hilo_y is not None: d.line([(x * S, hilo_y * S), (x * S, (y - 14 * k) * S)], fill=col + (int(a * 0.7),), width=int(2 * S))
    for sg in (-1, 1):
        for i in range(4):
            ang = math.radians(-50 + i * 32) ; wig = 6 * math.sin(t * 6 + i * 1.3)
            kx, ky = x + sg * (18 + 4 * i) * k, y + (-14 + 9 * i + wig * 0.3) * k
            fx, fy = x + sg * (34 + 3 * i) * k, y + (-4 + 12 * i + wig * 0.5) * k
            d.line([(x * S, y * S), (kx * S, (ky - 10 * k) * S), (fx * S, fy * S)], fill=c, width=int(max(2, 3 * k) * S), joint="curve")
    d.ellipse([(x - 11 * k) * S, (y - 10 * k) * S, (x + 11 * k) * S, (y + 14 * k) * S], fill=c)
    d.ellipse([(x - 7 * k) * S, (y - 20 * k) * S, (x + 7 * k) * S, (y - 6 * k) * S], fill=c)

def viento(d, t, k, y0=640, y1=GY - 20, n=16, seed=5, dir_=1, col=(190, 205, 220), alpha=200):
    """Ráfagas de viento: trazos curvos que cruzan la pantalla hacia dir_ (k 0..1 intensidad). Dibujar en fg o en una capa."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        y = rnd.uniform(y0, y1); sp = rnd.uniform(0.9, 1.5); ln = rnd.uniform(140, 300)
        ph = (t * sp * 0.9 + rnd.random()) % 1
        xh = -300 + ph * 1700 if dir_ > 0 else 1380 - ph * 1700
        pts = [(xh - dir_ * ln * j / 8, y + 10 * math.sin((xh - dir_ * ln * j / 8) / 70 + i)) for j in range(9)]
        al = int(alpha * k * math.sin(math.pi * ph))
        if al > 3: d.line([(p * S, q * S) for p, q in pts], fill=col + (al,), width=int(3 * S), joint="curve")
        if i % 4 == 0 and al > 3:                        # remolino al final de algunas ráfagas
            d.arc([(xh - 18) * S, (y - 18) * S, (xh + 18) * S, (y + 18) * S], 200, 470, fill=col + (al,), width=int(3 * S))

# ---------------- 14 dic 2026: último tercio de la noche (reloj, rayos del cielo) y el arruinado (montaña que se reparte) ----------------
def reloj_digital(d, g, x, y, hh, mm, t, alpha=255, size=64, col=(150, 245, 238), parpadeo=True, marco=True):
    """Reloj digital luminoso «HH:MM» centrado en (x, y); los dos puntos parpadean. Para marcar la hora de la escena."""
    if alpha <= 0: return
    a = int(alpha)
    txt = f"{hh:02d}{':' if (not parpadeo or (t * 1.0) % 1 < 0.6) else ' '}{mm:02d}"
    w = size * 3.9; h = size * 1.5
    if marco:
        d.rounded_rectangle([(x - w / 2) * S, (y - h / 2) * S, (x + w / 2) * S, (y + h / 2) * S], radius=int(18 * S),
                            fill=(14, 20, 28, int(a * 0.85)), outline=CREAM + (int(a * 0.8),), width=int(4 * S))
    spaced(d, txt, x, y + 2, size, a, track=0.12, col=col)
    g.ellipse([x - w * 0.6, y - h, x + w * 0.6, y + h], fill=col + (int(70 * a / 255),))

def rayos_cielo(d, g, x, y, k, t, x0=60, x1=1020, yb=None, n=11, col=(150, 245, 238)):
    """Rayos de luz que bajan en abanico desde (x, y) (el cielo que se abre). k 0..1. yb = hasta dónde llegan."""
    if k <= 0: return
    yb = yb if yb is not None else GY
    for i in range(n):
        u = i / (n - 1); xe = lerp(x0, x1, u)
        tw = 0.65 + 0.35 * math.sin(t * 1.6 + i * 1.7)
        al = int(60 * k * tw)
        pts = [(x - 8 + 16 * u, y), (x - 4 + 16 * u, y), (xe + 26, yb), (xe - 26, yb)]
        d.polygon([(a_ * S, b_ * S) for a_, b_ in pts], fill=col + (al,))
    g.polygon([(x - 40, y), (x + 40, y), (x1, yb), (x0, yb)], fill=col + (int(40 * k),))

def ventanas_barrio(d, g, xs, apagadas, t, yb=GY, k=0.95, alpha=255):
    """Fila de casitas al fondo; apagadas[i] 0..1 apaga la ventana i (luz cálida → oscuro)."""
    for i, x in enumerate(xs):
        casita(d, x, yb, k=k, alpha=alpha, ventana_luz=max(0.0, 1 - apagadas[i]))
        if apagadas[i] < 1: g.ellipse([x + 4 * k, yb - 50 * k, x + 36 * k, yb - 2 * k], fill=(250, 215, 140, int(60 * (1 - apagadas[i]))))

def trozo_luz(d, g, t, t0, x0, y0, x1, y1, dur=1.2, r=26, seed=0, col=(150, 245, 238), alpha=255):
    """Trozo (esquirla) de luz que se desprende en (x0, y0) y vuela en arco hasta (x1, y1), donde se queda. Para obras que se reparten."""
    if t < t0 or alpha <= 0: return
    k = seg(t, t0, t0 + dur); rnd = random.Random(seed)
    px = lerp(x0, x1, k); py = lerp(y0, y1, k) - 170 * math.sin(math.pi * k)
    rot = rnd.uniform(0, 6) + 3 * k
    pts = []
    for j in range(5):
        ang = rot + j * 2 * math.pi / 5; rr = r * (0.6 + 0.4 * ((j * 7 + seed) % 3) / 2)
        pts.append(((px + math.cos(ang) * rr) * S, (py + math.sin(ang) * rr * 0.8) * S))
    d.polygon(pts, fill=(40, 120, 128, int(alpha)), outline=col + (int(alpha),))
    d.line(pts + [pts[0]], fill=col + (int(alpha),), width=int(3 * S))
    if k < 1:
        for j in range(1, 8):
            u = max(0.0, k - j * 0.03)
            qx = lerp(x0, x1, u); qy = lerp(y0, y1, u) - 170 * math.sin(math.pi * u)
            rr = 7 * (1 - j / 8)
            d.ellipse([(qx - rr) * S, (qy - rr) * S, (qx + rr) * S, (qy + rr) * S], fill=col + (int(alpha * 0.7 * (1 - j / 8)),))
    g.ellipse([px - 50, py - 50, px + 50, py + 50], fill=col + (int(110 * alpha / 255),))

def montana_rota(d, g, x, yb, k, quitado, t, alpha=255, w=200, h=230, col=(150, 245, 238)):
    """Montaña de luz (montana_luz) que va perdiendo trozos: quitado 0..1 la encoge y la mella; con 1 queda solo una mancha apagada."""
    if quitado < 1:
        kk = k * (1 - 0.85 * quitado)
        montana_luz(d, g, x, yb, kk, t, alpha=alpha * (1 - 0.3 * quitado), col=col, w=w, h=h)
        rnd = random.Random(7)
        for j in range(int(6 * quitado)):                    # mellas oscuras donde faltan trozos
            mx = x + rnd.uniform(-0.25, 0.25) * w * kk; my = yb - rnd.uniform(0.25, 0.7) * h * kk; r = rnd.uniform(10, 18) * kk
            d.ellipse([(mx - r) * S, (my - r) * S, (mx + r) * S, (my + r) * S], fill=(16, 20, 28, int(alpha)))
    else:
        d.ellipse([(x - w * 0.3) * S, (yb - 8) * S, (x + w * 0.3) * S, (yb + 4) * S], fill=(60, 70, 80, int(alpha * 0.6)))

# ---------------- 15 dic 2026: casa que se parte en dos, trono sobre el agua (bajo el suelo), pareja (Muslim 2813) ----------------
def casa_partida(d, g, x0, x1, split, t, wall_h=330, roof_h=120, col=CREAM, alpha=255, gris=0.0, seed=4):
    """Casa de líneas que se parte por la mitad: split 0..1 (0 = entera; >0 aparece una grieta en zigzag de arriba
    abajo; las dos mitades se separan hasta 70 px y se inclinan un poco hacia fuera). gris apaga la casa."""
    c0 = tuple(int(lerp(a, b, gris)) for a, b in zip(col, (120, 116, 126)))
    c = c0 + (int(alpha),); w = 6 * S; top = GY - wall_h; cx = (x0 + x1) / 2; peak = top - roof_h
    rnd = random.Random(seed)
    zz = [(cx, peak)] + [(cx + rnd.uniform(-16, 16), lerp(peak, GY, i / 7)) for i in range(1, 7)] + [(cx, GY)]
    gap = 35 * split; tilt = 0.035 * split
    for sg in (-1, 1):
        def q(px, py):
            dx, dy = px - cx, py - GY
            rx, ry = dx * math.cos(sg * tilt) - dy * math.sin(sg * tilt), dx * math.sin(sg * tilt) + dy * math.cos(sg * tilt)
            return ((cx + rx + sg * gap) * S, (GY + ry) * S)
        xe = x0 if sg < 0 else x1
        d.line([q(xe + sg * 25, top), q(cx, peak)], fill=c, width=w)       # tejado
        d.line([q(xe + sg * 25, top), q(zz[3][0], top)], fill=c, width=w)                         # viga
        d.line([q(xe, top), q(xe, GY)], fill=c, width=w)                                         # pared
        if split > 0.02:                                                                         # borde roto
            d.line([q(px, py) for px, py in zz], fill=c0 + (int(alpha * min(1, split * 3)),), width=int(4 * S), joint="curve")
    if 0 < split < 0.6:                                                                          # grieta roja al empezar
        a = int(230 * math.sin(math.pi * split / 0.6))
        d.line([(px * S, py * S) for px, py in zz[: 2 + int(6 * min(1, split * 3))]], fill=(220, 90, 80, a), width=int(5 * S), joint="curve")
        g.line([(px, py) for px, py in zz], fill=(220, 90, 80, a // 2), width=10)
    if split > 0.3:                                                                              # grietas en la tierra
        grietas(d, cx, min(1, (split - 0.3) * 1.5), seed=seed + 2, col=(120, 60, 66))

def trono_agua(d, g, x, y, t, k=1.0, alpha=235, abrazo=0.0, col=(66, 58, 84), agua=(26, 40, 58)):
    """Trono oscuro sobre el agua, bajo el suelo (lo que no se ve). Dibujar en una capa new_layer(). (x, y) = centro de la
    superficie del agua. abrazo 0..1 hace un pulso: los brazos del trono se cierran y late un brillo rojizo."""
    if alpha <= 0: return
    a = int(alpha)
    for i in range(4):                                                    # agua con ondas
        rx = (190 + 40 * i) * k + 6 * math.sin(t * 1.5 + i); ry = (22 + 7 * i) * k
        d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], outline=agua + (int(a * (0.9 - 0.18 * i)),), width=int(4 * S))
    d.ellipse([(x - 170 * k) * S, (y - 18 * k) * S, (x + 170 * k) * S, (y + 18 * k) * S], fill=agua + (a,))
    bob = 4 * math.sin(t * 1.2)
    seat = y - 40 * k + bob
    d.rectangle([(x - 62 * k) * S, (seat - 8 * k) * S, (x + 62 * k) * S, (seat + 22 * k) * S], fill=col + (a,))     # asiento
    for sx in (-1, 1):
        d.line([((x + sx * 52 * k) * S, (seat + 20 * k) * S), ((x + sx * 58 * k) * S, (y - 4 * k) * S)], fill=col + (a,), width=int(10 * k * S))
    back = [(x - 56 * k, seat), (x - 64 * k, seat - 150 * k), (x - 40 * k, seat - 120 * k), (x - 22 * k, seat - 175 * k),
            (x, seat - 140 * k), (x + 22 * k, seat - 175 * k), (x + 40 * k, seat - 120 * k), (x + 64 * k, seat - 150 * k), (x + 56 * k, seat)]
    d.polygon([(px * S, py * S) for px, py in back], fill=col + (a,))
    cl = 0.55 * abrazo
    for sx in (-1, 1):                                                    # brazos del trono (se cierran al abrazar)
        ex = x + sx * (110 - 60 * cl) * k; ey = seat - (70 + 30 * cl) * k
        d.line([((x + sx * 60 * k) * S, (seat - 4 * k) * S), (((x + ex) / 2 + sx * 30 * k) * S, (seat - 60 * k) * S), (ex * S, ey * S)],
               fill=col + (a,), width=int(16 * k * S), joint="curve")
    sombra(d, x, 0.55 * k, a, t, y0=seat - 6 * k)                         # la sombra sentada
    if abrazo > 0:
        g.ellipse([x - 160 * k, seat - 200 * k, x + 160 * k, seat + 40 * k], fill=(200, 70, 70, int(110 * abrazo)))

def pareja(d, x_el, x_ella, p_el, p_ella, k=0.74, alpha=255, col=CREAM, gris=0.0):
    """Pareja: él (figura) en x_el y ella (figura con velo) en x_ella, a escala k. gris 0..1 los apaga."""
    c = tuple(int(lerp(a, b, gris)) for a, b in zip(col, (120, 118, 128)))
    mini_figure(d, x_el, p_el, k=k, col=c, alpha=alpha)
    mini_figure(d, x_ella, p_ella, k=k, col=c, alpha=alpha)
    velo(d, x_ella, p_ella, k=k, col=c, alpha=alpha)

# ---------------- 15 dic 2026 (b): pájaro con la tripa vacía/llena y grano en el pico, vuelo en arco (Tirmidhi 2344) ----------------
def pajaro_tripa(d, g, x, y, t, k=1.6, lleno=0.0, grano=0.0, alpha=255, lado=1, aleteo=1.0, col=CREAM):
    """Pájaro (pajaro) con una tripa que se ve: lleno 0 = círculo vacío (hambre), 1 = tripa llena de luz dorada.
    grano 0..1 lleva un grano de luz en el pico (para dar de comer a las crías)."""
    if alpha <= 0: return
    pajaro(d, x, y, t, k=k, alpha=alpha, col=col, aleteo=aleteo, lado=lado)
    a = int(alpha); r = 7 * k; bx, by = x - lado * 2 * k, y + 2 * k
    d.ellipse([(bx - r) * S, (by - r) * S, (bx + r) * S, (by + r) * S], fill=(24, 30, 38, a), outline=GOLD + (a,), width=int(2 * S))
    if lleno > 0:
        rr = r * (0.3 + 0.7 * lleno)
        d.ellipse([(bx - rr) * S, (by - rr) * S, (bx + rr) * S, (by + rr) * S], fill=GOLD + (a,))
        g.ellipse([bx - 40 * lleno, by - 40 * lleno, bx + 40 * lleno, by + 40 * lleno], fill=(250, 220, 140, int(140 * lleno * a / 255)))
    if grano > 0:
        gx = x + lado * 32 * k; gy = y - 6 * k
        d.ellipse([(gx - 4 * k) * S, (gy - 4 * k) * S, (gx + 4 * k) * S, (gy + 4 * k) * S], fill=GOLD + (int(a * grano),))

def vuelo(u, x0, y0, x1, y1, alto=160):
    """Posición en un vuelo en arco de (x0, y0) a (x1, y1) (u 0..1). Devuelve (x, y, lado)."""
    x = lerp(x0, x1, u); y = lerp(y0, y1, u) - alto * math.sin(math.pi * u)
    return x, y, (1 if x1 >= x0 else -1)

# ---------------- 16 dic 2026 (a): luz de la oración que pierde trozos, botín de luz robada, cabeza que se gira (Bujari 751) ----------------
REZA = dict(P["stand"]); REZA.update(le=(-20, -208), lh=(8, -200), re=(20, -208), rh=(-4, -198), head=(4, -298))   # de pie en la oración, manos al pecho
def mira(p, k):
    """Gira la cabeza hacia un lado: k -1..1 (negativo = izquierda). k = 0 la deja; la cabeza baja un poco al mirar al suelo con mira_suelo()."""
    q = dict(p); hx, hy = p["head"]; q["head"] = (hx + 36 * k, hy + 8 * abs(k)); return q
def mira_suelo(p, k):
    """Inclina la cabeza hacia delante y abajo (mira al sitio del sujud). k 0..1."""
    q = dict(p); hx, hy = p["head"]; q["head"] = (hx + 14 * k, hy + 14 * k); return q

def luz_oracion(d, g, x, y, nivel, t, mellas=0, alpha=255, r=58, col=(150, 245, 238), seed=3):
    """La oración como esfera de luz sobre la cabeza (centro x, y). nivel escala el tamaño (1 = entera);
    mellas = nº de mordiscos oscuros (trozos que le han quitado)."""
    if alpha <= 0 or nivel <= 0.02: return
    a = int(alpha); rr = r * nivel * (1 + 0.04 * math.sin(t * 3))
    g.ellipse([x - rr * 2.2, y - rr * 2.2, x + rr * 2.2, y + rr * 2.2], fill=(90, 235, 228, int(150 * alpha / 255 * min(1, nivel))))
    d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=(40, 120, 128, a), outline=col + (a,), width=int(4 * S))
    star8(d, x, y, rr * 0.55, t * 0.5, alpha=a)
    rnd = random.Random(seed)
    for j in range(int(mellas)):                       # mordiscos: círculos del color del cielo en el borde
        ang = rnd.uniform(0, 2 * math.pi) + j * 2.1; mr = rr * rnd.uniform(0.28, 0.38)
        mx, my = x + math.cos(ang) * rr * 0.95, y + math.sin(ang) * rr * 0.95
        d.ellipse([(mx - mr) * S, (my - mr) * S, (mx + mr) * S, (my + mr) * S], fill=(14, 36, 44, a))

def botin(d, g, x, y, n, t, alpha=255, col=(110, 170, 172), seed=9):
    """Bajo el suelo: hueco oscuro donde se amontonan n trozos de luz robados (apagados). Lo que no ves."""
    if alpha <= 0: return
    a = int(alpha); w = 120 + 6 * n
    d.ellipse([(x - w) * S, (y - 46) * S, (x + w) * S, (y + 60) * S], fill=(26, 22, 34, a), outline=(66, 60, 82, int(a * 0.8)), width=int(3 * S))
    rnd = random.Random(seed)
    for j in range(int(n)):
        px = x + rnd.uniform(-w * 0.7, w * 0.7); py = y + rnd.uniform(-10, 34); rot = rnd.uniform(0, 6); rr = rnd.uniform(12, 18)
        pts = [((px + math.cos(rot + k_ * 1.26) * rr) * S, (py + math.sin(rot + k_ * 1.26) * rr * 0.8) * S) for k_ in range(5)]
        d.polygon(pts, fill=(30, 70, 76, a), outline=col + (int(a * 0.8),))
    for j in range(5):                                  # humo del hueco
        ph = (t * 0.4 + j / 5) % 1; px = x + (j - 2) * w * 0.3 + 10 * math.sin(t + j)
        d.ellipse([(px - 14) * S, (y - 50 - ph * 50 - 14) * S, (px + 14) * S, (y - 50 - ph * 50 + 14) * S], fill=(66, 60, 82, int(a * 0.5 * (1 - ph))))

def zumbido(d, x, y, t, k, col=(150, 190, 255)):
    """Rayitas de vibración alrededor de un móvil (k 0..1)."""
    if k <= 0: return
    for sg in (-1, 1):
        for i in range(2):
            o = 24 + 12 * i + 3 * math.sin(t * 30)
            d.line([((x + sg * o) * S, (y - 14) * S), ((x + sg * (o + 4)) * S, (y + 14) * S)], fill=col + (int(220 * k),), width=int(3 * S))

# ---------------- 16 dic 2026 (b): camello con carga, lágrimas y temblor; caricia de luz (Abu Dawud 2549) ----------------
SACO = (176, 150, 118)
def camello(d, g, x, k=1.0, t=0.0, alpha=255, lado=1, carga=0.0, triste=0.0, lagrima=0.0, temblor=0.0, gris=0.0, brillo=0.0,
            come=0.0, col=CREAM, fondo=(24, 30, 38)):
    """Camello en silueta maciza color crema (pies en GY, mira a la derecha con lado=1, ~300 px de alto con k=1).
    carga 0..1 = hasta 5 sacos en pirámide sobre la joroba (lo hunde y le dobla las rodillas); triste 0..1 baja el cuello;
    lagrima 0..1 lágrimas que caen del ojo; temblor 0..1 tiemblan las patas; come 0..1 baja la cabeza al suelo;
    brillo 0..1 halo turquesa (cuidado)."""
    if alpha <= 0: return
    a = int(alpha); c0 = tuple(int(lerp(p, q, gris)) for p, q in zip(col, (118, 114, 124))); c = c0 + (a,)
    X = lambda px: (x + lado * px * k) * S
    Y = lambda py: (GY + py * k) * S
    w = max(3, 13 * k) * S
    hunde = 16 * carga
    if brillo > 0: g.ellipse([x - 200 * k, GY - 340 * k, x + 220 * k, GY + 20], fill=(90, 235, 228, int(120 * brillo * a / 255)))
    def dot(px, py, r):
        d.ellipse([X(px) - r, Y(py) - r, X(px) + r, Y(py) + r], fill=c)
    # patas (de la tripa al suelo, rodilla a media altura; tiemblan con el peso)
    for i, lx in enumerate((-72, -50, 52, 74)):
        j = temblor * 6 * math.sin(t * 38 + i * 1.7)
        kx = lx + (7 if i < 2 else -7) * carga + j; ky = -76 + hunde * 0.5
        d.line([(X(lx), Y(-150 + hunde)), (X(kx), Y(ky)), (X(lx + j * 0.4), Y(-4))], fill=c, width=int(w), joint="curve")
        dot(kx, ky, w * 0.75); dot(lx + j * 0.4, -6, w * 0.6)
        d.ellipse([X(lx + j * 0.4) - w, Y(-8), X(lx + j * 0.4) + w, Y(0)], fill=c)        # pezuña
    # cuerpo con joroba (silueta)
    body = [(-96, -150), (-104, -182), (-88, -214), (-60, -252), (-22, -282), (14, -270), (40, -236), (72, -214), (98, -196),
            (104, -172), (86, -150), (40, -140), (-40, -140)]
    d.polygon([(X(px), Y(py + hunde)) for px, py in spline(body + [body[0]], 6)], fill=c)
    d.line([(X(-100), Y(-184 + hunde)), (X(-118), Y(-150 + hunde)), (X(-114), Y(-122 + hunde))], fill=c, width=int(w * 0.5), joint="curve")  # cola
    # cuello y cabeza: erguido -> triste (cabeza baja) -> come (cabeza al suelo)
    up = [(90, -196), (118, -232), (132, -272), (150, -296)]
    sad = [(90, -196), (128, -200), (156, -186), (178, -166)]
    eat = [(90, -196), (130, -172), (152, -110), (166, -36)]
    pts = []
    for (ux, uy), (sx, sy), (ex, ey) in zip(up, sad, eat):
        px, py = lerp(ux, sx, triste), lerp(uy, sy, triste); px, py = lerp(px, ex, come), lerp(py, ey, come)
        pts.append((px, py + hunde * 0.6))
    for i in range(len(pts) - 1):
        ww = w * lerp(2.0, 1.4, i / 3)
        d.line([(X(pts[i][0]), Y(pts[i][1])), (X(pts[i + 1][0]), Y(pts[i + 1][1]))], fill=c, width=int(ww))
        dot(pts[i + 1][0], pts[i + 1][1], ww / 2)
    hpx, hpy = pts[-1]
    hl = sorted([X(hpx - 14), X(hpx + 46)])
    d.ellipse([hl[0], Y(hpy - 18), hl[1], Y(hpy + 14)], fill=c)
    d.ellipse([X(hpx + 34) - 9 * k * S, Y(hpy - 4) - 9 * k * S, X(hpx + 34) + 9 * k * S, Y(hpy + 12) + 0 * S], fill=c)   # hocico
    d.line([(X(hpx - 6), Y(hpy - 14)), (X(hpx - 14), Y(hpy - 32))], fill=c, width=int(w * 0.55))                         # oreja
    ex_, ey_ = X(hpx + 10), Y(hpy - 4); er = 4.4 * k * S
    d.ellipse([ex_ - er, ey_ - er, ex_ + er, ey_ + er], fill=(16, 18, 26, a))                                             # ojo
    if lagrima > 0:                                                                                                       # lágrimas
        for j in range(3):
            ph = (t * 0.7 + j / 3) % 1
            ty = ey_ / S + 10 * k + ph * 70 * k; tx = ex_ / S + lado * 3
            r_ = (6 - 2.5 * ph) * k
            d.ellipse([(tx - r_) * S, (ty - r_ * 1.35) * S, (tx + r_) * S, (ty + r_ * 1.35) * S], fill=(140, 210, 250, int(a * lagrima * (1 - ph * 0.8))))
        g.ellipse([ex_ / S - 28, ey_ / S - 10, ex_ / S + 28, ey_ / S + 80], fill=(110, 190, 240, int(110 * lagrima)))
    # sacos en pirámide sobre la joroba
    slots = [(-52, -262), (20, -262), (-16, -300), (-60, -300), (-20, -338)]
    n = 5 * carga
    for i in range(int(math.ceil(n))):
        aa = int(a * min(1, n - i)); sx, sy = slots[i]; sy += hunde
        sl = sorted([X(sx - 40), X(sx + 40)])
        d.rounded_rectangle([sl[0], Y(sy - 40), sl[1], Y(sy)], radius=int(13 * k * S), fill=SACO + (aa,), outline=(40, 34, 30, aa), width=int(3 * S))
        d.line([(X(sx - 6), Y(sy - 40)), (X(sx + 4), Y(sy - 50))], fill=SACO + (aa,), width=int(4 * S))
    if carga > 0.05:                                                                                                      # cuerda
        d.line([(X(-70), Y(-240 + hunde)), (X(-70), Y(-150 + hunde))], fill=(40, 34, 30, a), width=int(3 * S))
        d.line([(X(36), Y(-240 + hunde)), (X(36), Y(-150 + hunde))], fill=(40, 34, 30, a), width=int(3 * S))

def caricia(d, g, x, y, k, t, col=(170, 250, 242)):
    """Caricia de luz sobre una cabeza (sin mostrar quién): un brillo suave que pasa de un lado a otro, k 0..1 intensidad."""
    if k <= 0: return
    ox = 26 * math.sin(t * 2.4)
    g.ellipse([x + ox - 70, y - 60, x + ox + 70, y + 60], fill=(120, 245, 238, int(170 * k)))
    for i in range(3):
        d.arc([(x + ox - 30 - 8 * i) * S, (y - 34 - 8 * i) * S, (x + ox + 30 + 8 * i) * S, (y + 10) * S], 200, 340, fill=col + (int(160 * k * (1 - i / 3)),), width=int(3 * S))

def saco_suelo(d, x, alpha=255, col=CREAM):
    """Saco en el suelo (para la carga que se quita)."""
    if alpha <= 0: return
    a = int(alpha)
    d.rounded_rectangle([(x - 40) * S, (GY - 54) * S, (x + 40) * S, GY * S], radius=14 * S, fill=SACO + (a,), outline=col + (a,), width=int(3 * S))
    d.line([((x - 6) * S, (GY - 54) * S), ((x + 4) * S, (GY - 64) * S)], fill=col + (a,), width=int(3 * S))

def brazo_sombra(d, x0, x1, y1, k, t, agarra=0.0, alpha=230, col=(96, 86, 118), curva=-70, grosor=26):
    """Brazo de humo que sale de la tierra en x0 y se curva hasta (x1, y1) (k 0..1 = cuánto se ha estirado).
    curva < 0 lo arquea hacia la izquierda. agarra 0..1 cierra los dedos. Dibujar en capa new_layer()."""
    if k <= 0.02 or alpha <= 0: return
    a = int(alpha)
    def B(u):
        cx, cy = (x0 + x1) / 2 + curva, (GY + y1) / 2
        return ((1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u * u * x1 + 5 * math.sin(t * 4 + u * 3) * u,
                (1 - u) ** 2 * (GY + 24) + 2 * (1 - u) * u * cy + u * u * y1)
    n = 14; pts = [B(k * i / n) for i in range(n + 1)]
    for i in range(n):
        w = grosor * (1 - 0.45 * i / n)
        d.line([(pts[i][0] * S, pts[i][1] * S), (pts[i + 1][0] * S, pts[i + 1][1] * S)], fill=col + (a,), width=int(w * S))
        d.ellipse([(pts[i][0] - w / 2) * S, (pts[i][1] - w / 2) * S, (pts[i][0] + w / 2) * S, (pts[i][1] + w / 2) * S], fill=col + (a,))
    hx, hy = pts[-1]; px, py = pts[-2]; ang0 = math.atan2(hy - py, hx - px)
    d.ellipse([(hx - 18) * S, (hy - 16) * S, (hx + 18) * S, (hy + 16) * S], fill=col + (a,))
    for i in range(4):
        sp = (i - 1.5) * lerp(0.42, 0.16, agarra); L = lerp(36, 22, agarra)
        ang = ang0 + sp; mx, my = hx + math.cos(ang) * L * 0.6, hy + math.sin(ang) * L * 0.6
        ex, ey = hx + math.cos(ang + 0.9 * agarra) * L, hy + math.sin(ang + 0.9 * agarra) * L
        d.line([(hx * S, hy * S), (mx * S, my * S), (ex * S, ey * S)], fill=col + (a,), width=int(9 * S), joint="curve")
    for i in range(5):
        ph = (t * 0.7 + i / 5) % 1; q = B(max(0.0, k - 0.15 * i))
        r = 6 + 6 * ph
        d.ellipse([(q[0] - r + 8 * math.sin(t * 2 + i)) * S, (q[1] - r - ph * 40) * S, (q[0] + r + 8 * math.sin(t * 2 + i)) * S, (q[1] + r - ph * 40) * S], fill=col + (int(a * 0.5 * (1 - ph)),))

# ---------------- 17 dic 2026 (a): mejor que un sirviente (Sahih al-Bujari 3705): platos, anillos de dhikr 33·33·34, molino de mano ----------------
def pila_platos(d, x, n, alpha=255, col=CREAM, w=74, gris=0.0, tambalea=0.0, t=0.0):
    """Pila de n platos sucios en el suelo (base en x, GY). tambalea 0..1 la hace oscilar (cansancio, demasiado trabajo)."""
    if alpha <= 0 or n <= 0: return
    a = int(alpha); c = tuple(int(lerp(p, q, gris)) for p, q in zip(col, (120, 116, 126)))
    for i in range(int(n)):
        off = tambalea * 6 * math.sin(t * 5 + i * 0.7) * (i / max(1, n))
        y = GY - 12 - i * 15; xx = x + off
        d.ellipse([(xx - w / 2) * S, (y - 8) * S, (xx + w / 2) * S, (y + 8) * S], fill=(30, 34, 42, a), outline=c + (a,), width=int(3 * S))
        if i % 2 == 0: d.ellipse([(xx - 8) * S, (y - 4) * S, (xx + 4) * S, (y + 2) * S], fill=(96, 86, 92, int(a * 0.8)))   # mancha

def anillos_dhikr(d, g, cx, cy, fases, t, alpha=255, r0=62, sep=24, col=(150, 245, 238), numeros=True, size=26):
    """Tres anillos concéntricos que se llenan como un contador: fases = (f1, f2, f3) 0..1 para 33 Subhanallah, 33 Alhamdulillah y 34 Allahu akbar.
    Debajo (o en el centro) el número que va contando. Un anillo lleno brilla."""
    if alpha <= 0: return
    a = int(alpha); tot = (33, 33, 34)
    for i, f in enumerate(fases):
        r = r0 + sep * (2 - i)
        d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], outline=(60, 80, 90, int(a * 0.7)), width=int(9 * S))
        if f > 0.005:
            d.arc([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], -90, -90 + 360 * min(1, f), fill=col + (a,), width=int(9 * S))
            ang = math.radians(-90 + 360 * min(1, f)); px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
            d.ellipse([(px - 8) * S, (py - 8) * S, (px + 8) * S, (py + 8) * S], fill=(225, 255, 250, a))
            g.ellipse([px - 30, py - 30, px + 30, py + 30], fill=(120, 245, 238, int(150 * a / 255)))
        if f >= 1: g.ellipse([cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20], outline=(120, 245, 238, int(90 * a / 255)), width=18)
    if numeros:
        act = next((i for i, f in enumerate(fases) if f < 1), None)
        if act is None: txt = "100"
        else: txt = str(int(round(tot[act] * fases[act]))) if fases[act] > 0 else "0"
        spaced(d, txt, cx, cy, size, alpha, col=(210, 250, 246))

def molino(d, g, x, t, gira=0.0, alpha=255, col=(150, 146, 156), w=130):
    """Molino de mano de piedra (dos ruedas y un mango) con harina; gira 0..1 hace girar el mango."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,)
    for j, (yb, hh) in enumerate(((GY, 40), (GY - 40, 34))):
        d.rounded_rectangle([(x - w / 2 + 6 * j) * S, (yb - hh) * S, (x + w / 2 - 6 * j) * S, yb * S], radius=12 * S, fill=(44, 42, 52, a), outline=c, width=int(4 * S))
    d.ellipse([(x - 10) * S, (GY - 84) * S, (x + 10) * S, (GY - 70) * S], fill=c)
    ang = t * 4 * gira
    hx = x + math.cos(ang) * (w / 2 - 22); hy = GY - 74 + math.sin(ang) * 10
    d.line([(hx * S, hy * S), (hx * S, (hy - 46) * S)], fill=CREAM + (a,), width=int(8 * S))
    for i in range(7):                                   # harina
        px = x - w / 2 - 10 + i * 5; d.ellipse([(px - 6) * S, (GY - 6 - (i % 3) * 3) * S, (px + 6) * S, GY * S], fill=(225, 220, 205, int(a * 0.8)))

# ---------------- 17 dic 2026 (b): la abeja (Corán 16:68-69): abeja, panal bajo tierra, tarro de miel, poses ESPANTA y MALO ----------------
MIEL = (240, 186, 80)
ESPANTA = dict(P["stand"]); ESPANTA.update(head=(-10, -298), re=(44, -250), rh=(80, -318), le=(-28, -210), lh=(-40, -150))   # agita la mano derecha en alto (espanta un bicho)
MALO = dict(head=(26, -168), neck=(18, -132), hip=(0, -10), le=(34, -104), lh=(16, -132), re=(40, -100), rh=(22, -128),
            lk=(56, -60), lf=(112, -4), rk=(62, -56), rf=(118, -4))   # sentado encogido, con la mano en el pecho (enfermo)

def abeja(d, g, x, y, t, k=1.0, alpha=255, lado=1, col=CREAM, rayas=(40, 36, 30), polen=0.0):
    """Abeja de trazo (cuerpo ovalado con rayas, alas que baten, aguijón). lado 1 mira a la derecha. polen 0..1 la llena de puntitos dorados."""
    if alpha <= 0: return
    a = int(alpha); bw, bh = 30 * k, 19 * k
    bat = abs(math.sin(t * 40))
    for sg, dx in ((-1, -6), (1, 8)):                    # alas
        wh = (20 + 10 * bat) * k
        d.ellipse([(x + dx * k * lado - 13 * k) * S, (y - bh - wh) * S, (x + dx * k * lado + 13 * k) * S, (y - bh + 4 * k) * S],
                  fill=(200, 230, 240, int(a * 0.55)), outline=(220, 240, 245, int(a * 0.9)), width=int(2 * S))
    d.ellipse([(x - bw) * S, (y - bh) * S, (x + bw) * S, (y + bh) * S], fill=MIEL + (a,), outline=col + (a,), width=int(3 * S))
    for i in (-1, 0, 1):
        xx = x + i * 11 * k
        d.line([(xx * S, (y - bh + 3 * k) * S), (xx * S, (y + bh - 3 * k) * S)], fill=rayas + (a,), width=int(5 * k * S))
    hx = x + lado * (bw + 6 * k)
    d.ellipse([(hx - 11 * k) * S, (y - 11 * k) * S, (hx + 11 * k) * S, (y + 11 * k) * S], fill=col + (a,))
    for sg in (-1, 1):                                   # antenas
        d.line([(hx * S, (y - 8 * k) * S), ((hx + lado * 10 * k + sg * 4 * k) * S, (y - 24 * k) * S)], fill=col + (a,), width=int(2 * S))
    sx = x - lado * bw
    d.polygon([(sx * S, (y - 4 * k) * S), (sx * S, (y + 4 * k) * S), ((sx - lado * 10 * k) * S, y * S)], fill=col + (a,))
    if polen > 0:
        rnd = random.Random(int(x) % 7)
        for _ in range(int(6 * polen)):
            px, py = x + rnd.uniform(-bw, bw) * 0.8, y + rnd.uniform(-bh, bh) * 0.6
            d.ellipse([(px - 3) * S, (py - 3) * S, (px + 3) * S, (py + 3) * S], fill=GOLD + (a,))
    g.ellipse([x - 40 * k, y - 40 * k, x + 40 * k, y + 40 * k], fill=(250, 210, 120, int(60 * a / 255)))

def ruta_abeja(t, pts, periodo):
    """Posición (x, y, lado) de una abeja que recorre en bucle la lista de puntos pts, con un zigzag suave."""
    n = len(pts); u = (t / periodo) % 1 * n; i = int(u) % n; f = u - int(u); f = f * f * (3 - 2 * f)
    (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
    x = lerp(x0, x1, f); y = lerp(y0, y1, f) - 40 * math.sin(math.pi * f) + 6 * math.sin(t * 9)
    return x, y, (1 if x1 >= x0 else -1)

PANAL_COLS = [(240, 186, 80), (226, 150, 60), (250, 214, 120), (200, 120, 60), (246, 200, 96)]
def panal(d, g, cx, cy, n_vis, lleno, t, r=30, cols=7, filas=4, alpha=255, col=CREAM, brillo=0.0):
    """Panal de celdas hexagonales (bajo el suelo: lo que no ves). n_vis = cuántas celdas se ven construidas;
    lleno 0..1 = cuántas de ellas tienen miel (de colores distintos, como dice la aleya). brillo hace que la miel brille."""
    if alpha <= 0: return
    a = int(alpha); hx = r * math.sqrt(3); celdas = []
    for fi in range(filas):
        for ci in range(cols):
            x = cx + (ci - (cols - 1) / 2) * hx + (hx / 2 if fi % 2 else 0); y = cy + fi * r * 1.5
            celdas.append((abs(ci - cols / 2) + fi * 0.8, x, y))
    celdas.sort()
    nmax = int(n_vis); nm = int(round(nmax * lleno))
    for j, (_, x, y) in enumerate(celdas[:nmax]):
        pts = [((x + r * math.cos(math.radians(60 * k_ + 30))) * S, (y + r * math.sin(math.radians(60 * k_ + 30))) * S) for k_ in range(6)]
        if j < nm:
            mc = PANAL_COLS[(j * 3) % len(PANAL_COLS)]
            d.polygon(pts, fill=mc + (a,), outline=col + (a,))
            if brillo > 0: g.ellipse([x - r * 1.4, y - r * 1.4, x + r * 1.4, y + r * 1.4], fill=(250, 200, 110, int(70 * brillo * a / 255)))
        else:
            d.polygon(pts, fill=(26, 24, 30, a), outline=col + (a,))
        d.line(pts + [pts[0]], fill=col + (a,), width=int(3 * S))

def tarro_miel(d, g, x, yb, nivel=1.0, alpha=255, col=CREAM, brillo=0.0, w=56, h=70):
    """Tarro de cristal con miel (nivel 0..1) y tapa; base en (x, yb)."""
    if alpha <= 0: return
    a = int(alpha)
    if nivel > 0:
        top = yb - 6 - (h - 14) * nivel
        d.rounded_rectangle([(x - w / 2 + 5) * S, top * S, (x + w / 2 - 5) * S, (yb - 5) * S], radius=8 * S, fill=MIEL + (a,))
    d.rounded_rectangle([(x - w / 2) * S, (yb - h) * S, (x + w / 2) * S, yb * S], radius=12 * S, outline=col + (a,), width=int(4 * S))
    d.rounded_rectangle([(x - w / 2 - 4) * S, (yb - h - 14) * S, (x + w / 2 + 4) * S, (yb - h + 2) * S], radius=5 * S, fill=col + (a,))
    if brillo > 0: g.ellipse([x - 70, yb - h - 50, x + 70, yb + 20], fill=(250, 200, 110, int(140 * brillo * a / 255)))

def colmena(d, g, x, y, t, alpha=255, col=CREAM, k=1.0, brillo=0.0):
    """Colmena colgada de una rama (óvalo con franjas y una entrada), con la parte de arriba en (x, y)."""
    if alpha <= 0: return
    a = int(alpha); w, h = 46 * k, 70 * k
    d.line([(x * S, (y - 24 * k) * S), (x * S, y * S)], fill=col + (a,), width=int(5 * S))
    d.ellipse([(x - w) * S, y * S, (x + w) * S, (y + 2 * h) * S], fill=MIEL + (a,), outline=col + (a,), width=int(4 * S))
    for i in range(1, 4):
        yy = y + 2 * h * i / 4; hw = w * math.sqrt(max(0, 1 - ((yy - y - h) / h) ** 2))
        d.line([((x - hw) * S, yy * S), ((x + hw) * S, yy * S)], fill=(150, 100, 40, a), width=int(3 * S))
    d.ellipse([(x - 10 * k) * S, (y + 1.35 * h) * S, (x + 10 * k) * S, (y + 1.35 * h + 16 * k) * S], fill=(30, 24, 20, a))
    g.ellipse([x - 90 * k, y - 20, x + 90 * k, y + 2 * h + 30], fill=(250, 200, 110, int((40 + 80 * brillo) * a / 255)))

# ---------------- 18 dic 2026 (a): ola de luz del salam que entra por la puerta, raíces de la familia que se separan o se trenzan,
#                  móvil en la mano de una figura sentada (Corán 24:61 · Muslim 54) ----------------
FRIA = (110, 150, 255)
def ola_salam(d, g, xd, xe, u, alpha=255, alto=250, col=TEAL_L):
    """Ola de luz que entra por una puerta (xd) y recorre la casa hasta xe. u 0..1 avance. Arcos verticales + resplandor."""
    if u <= 0 or alpha <= 0: return
    for i in range(3):
        v = u - i * 0.14
        if v <= 0 or v >= 1.15: continue
        x = lerp(xd, xe, min(v, 1)); a = alpha * (1 - i * 0.28) * (1 - max(0, v - 0.85) / 0.3)
        if a <= 0: continue
        h = alto * (0.7 + 0.3 * math.sin(math.pi * min(v, 1)))
        sg = 1 if xe > xd else -1
        bb = [(x - 40) * S, (GY - h) * S, (x + 40) * S, GY * S]
        d.arc(bb, start=-90 if sg > 0 else 90, end=90 if sg > 0 else 270, fill=col + (int(a),), width=int(5 * S))
        g.ellipse([x - 70, GY - h - 20, x + 70, GY + 10], fill=(90, 235, 228, int(0.45 * a)))

def raices_familia(d, g, xs, cx, k, unidas, t, alpha=255, prof=330, seed=4, col=CREAM, col_luz=TEAL_L):
    """Raíces que bajan desde los pies de cada miembro de la familia. unidas 1 = se trenzan hacia un nudo de luz en (cx, GY+prof);
    unidas 0 = se separan hacia fuera y se apagan. k 0..1 cuánto han crecido."""
    if k <= 0 or alpha <= 0: return
    rnd = random.Random(seed)
    c = tuple(int(lerp(a, b, unidas)) for a, b in zip(col, col_luz))
    for j, x in enumerate(xs):
        tx = lerp(x + (x - cx) * 0.9 + (j - 1) * 40, cx + (j - 1) * 12, unidas)
        ty = GY + prof * lerp(0.85, 1.0, unidas)
        pts = []
        for i in range(7):
            u = i / 6
            wob = 22 * math.sin(u * 5 + j * 2.1 + 0.6 * t) * (1 - u * 0.5) * lerp(0.4, 1.0, unidas)
            pts.append((lerp(x, tx, u * u * (3 - 2 * u)) + wob, lerp(GY + 6, ty, u)))
        sp = spline(pts, 8); n = max(2, int(len(sp) * k))
        w = int(lerp(5, 6, unidas) * S)
        d.line([(a * S, b * S) for a, b in sp[:n]], fill=c + (int(alpha),), width=w, joint="curve")
        for m in range(4):                                     # ramitas
            idx = int(len(sp) * (0.25 + 0.18 * m))
            if idx >= n: break
            bx, by = sp[idx]; ang = rnd.uniform(0.5, 1.2) * (1 if m % 2 else -1)
            L = rnd.uniform(26, 50) * min(1, (n - idx) / 8)
            d.line([(bx * S, by * S), ((bx + math.sin(ang) * L) * S, (by + math.cos(ang) * L * 0.8) * S)], fill=c + (int(alpha * 0.85),), width=int(3 * S))
        if unidas > 0.3:
            for a, b in sp[:n:5]: g.ellipse([a - 14, b - 14, a + 14, b + 14], fill=(90, 235, 228, int(alpha * 0.3 * unidas)))
    if unidas > 0.5 and k > 0.9:
        r = 16 + 4 * math.sin(t * 3); a = alpha * (unidas - 0.5) * 2 * (k - 0.9) * 10
        d.ellipse([(cx - r) * S, (GY + prof - r) * S, (cx + r) * S, (GY + prof + r) * S], fill=(220, 255, 250, int(min(255, a))))
        g.ellipse([cx - 80, GY + prof - 80, cx + 80, GY + prof + 80], fill=(90, 235, 228, int(min(255, a) * 0.6)))

def pantalla_mano(d, g, x, y, alpha=255, k=0.7):
    """Móvil pequeño en la mano de una figura sentada (luz azul fría hacia la cara)."""
    if alpha <= 0: return
    a = int(alpha)
    d.rounded_rectangle([(x - 10 * k) * S, (y - 17 * k) * S, (x + 10 * k) * S, (y + 17 * k) * S], radius=int(3 * S), fill=(150, 190, 255, a), outline=CREAM + (a,), width=int(2 * S))
    g.ellipse([x - 55, y - 70, x + 45, y + 30], fill=FRIA + (int(100 * alpha / 255),))


# ---------------- 18 dic 2026 (b): grabar con el móvil (REC), charco, chaqueta que cubre, vídeo viral, papeles de errores,
#                  velo de luz que baja del cielo (Bujari 2442 · 2441) ----------------
REC = (235, 80, 80)
CHARCO = (40, 56, 80)
GRABA = dict(P["stand"]); GRABA.update(re=(46, -240), rh=(96, -262), le=(-26, -212), lh=(-32, -150))   # brazo estirado grabando (móvil en x+96, GY-262)
def movil_rec(d, g, x, y, t, alpha=255, rec=1.0):
    """Móvil en vertical grabando: pantalla fría con un punto rojo REC que parpadea."""
    if alpha <= 0: return
    a = int(alpha)
    d.rounded_rectangle([(x - 15) * S, (y - 26) * S, (x + 15) * S, (y + 26) * S], radius=int(4 * S), fill=(150, 190, 255, a), outline=CREAM + (a,), width=int(2 * S))
    if rec > 0 and math.sin(t * 7) > -0.2:
        d.ellipse([(x - 6) * S, (y - 46) * S, (x + 6) * S, (y - 34) * S], fill=REC + (int(a * rec),))
    g.ellipse([x - 60, y - 60, x + 60, y + 60], fill=(110, 150, 255, int(100 * alpha / 255)))

def charco(d, g, x, w=150, alpha=255):
    d.ellipse([(x - w / 2) * S, (GY - 10) * S, (x + w / 2) * S, (GY + 12) * S], fill=CHARCO + (int(alpha),), outline=(90, 120, 160, int(alpha * 0.8)), width=int(2 * S))

def chaqueta(d, x, y, k=0.74, alpha=255, rot=0.0, col=(70, 84, 98), borde=CREAM):
    """Chaqueta/manto doblado: trapecio de tela con borde, centrado en (x, y) (sobre los hombros de una figura)."""
    if alpha <= 0: return
    cr, sr = math.cos(rot), math.sin(rot)
    def q(u, v): return ((x + (u * cr - v * sr) * k) * S, (y + (u * sr + v * cr) * k) * S)
    pts = [q(-38, -14), q(38, -14), q(62, 92), q(30, 100), q(0, 94), q(-30, 100), q(-62, 92)]
    d.polygon(pts, fill=col + (int(alpha),))
    d.line(pts + [pts[0]], fill=borde + (int(alpha * 0.85),), width=int(3 * S), joint="curve")
    d.line([q(0, -12), q(0, 92)], fill=borde + (int(alpha * 0.5),), width=int(2 * S))

def virales(d, g, cx, cy, n, t, alpha=255, seed=5):
    """Copias del vídeo dando vueltas: pantallitas con una figura caída y un triángulo de «play» (n = cuántas)."""
    if alpha <= 0 or n <= 0: return
    rnd = random.Random(seed)
    for i in range(int(math.ceil(n))):
        a = alpha * min(1, n - i)
        if a <= 0: continue
        ang = rnd.uniform(0, 6.28) + t * rnd.uniform(0.25, 0.5) * (1 if i % 2 else -1)
        rx, ry = rnd.uniform(110, 190), rnd.uniform(60, 120)
        x, y = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        w, h = 54, 86
        d.rounded_rectangle([(x - w / 2) * S, (y - h / 2) * S, (x + w / 2) * S, (y + h / 2) * S], radius=int(5 * S),
                            fill=(70, 90, 140, int(a * 0.85)), outline=CREAM + (int(a),), width=int(2 * S))
        d.ellipse([(x - 6) * S, (y + 4) * S, (x + 6) * S, (y + 16) * S], fill=CREAM + (int(a),))            # figurita caída
        d.line([((x - 2) * S, (y + 14) * S), ((x + 14) * S, (y + 24) * S)], fill=CREAM + (int(a),), width=int(3 * S))
        d.polygon([((x - 6) * S, (y - 24) * S), ((x - 6) * S, (y - 8) * S), ((x + 8) * S, (y - 16) * S)], fill=REC + (int(a),))
        g.ellipse([x - 40, y - 50, x + 40, y + 50], fill=(110, 150, 255, int(a * 0.25)))

def papeles_error(d, x, y, n, t, alpha=255, r=120, seed=2, col=(70, 64, 80), linea=(140, 130, 150), hunde=0.0):
    """Papeles oscuros (los propios errores) que giran alrededor de una figura. hunde 0..1 los encoge hacia el centro (cubiertos)."""
    if alpha <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        ang = 2 * math.pi * i / n + t * 0.45 + rnd.uniform(-0.2, 0.2)
        rr = r * (1 - 0.7 * hunde); px, py = x + rr * math.cos(ang), y + 0.55 * rr * math.sin(ang) + 8 * math.sin(t * 2 + i)
        rot = 0.3 * math.sin(t * 1.5 + i); a = int(alpha * (1 - hunde))
        if a <= 0: continue
        cr, sr = math.cos(rot), math.sin(rot)
        def q(u, v): return ((px + u * cr - v * sr) * S, (py + u * sr + v * cr) * S)
        d.polygon([q(-17, -22), q(17, -22), q(17, 22), q(-17, 22)], fill=col + (a,), outline=linea + (a,))
        for v in (-10, 0, 10): d.line([q(-10, v), q(10, v)], fill=linea + (int(a * 0.8),), width=int(2 * S))

def velo_luz(d, g, x, k, t, w=260, top=GY - 520, alpha=255, col=TEAL_L):
    """Velo de luz que baja del cielo y cubre a una figura (k 0..1 cuánto ha bajado). Pliegues verticales y borde ondulado."""
    if k <= 0 or alpha <= 0: return
    bot = lerp(top + 40, GY + 6, k)
    n = 24; edge = []
    for i in range(n + 1):
        u = i / n; xx = x - w / 2 + w * u
        edge.append((xx, bot - 10 * math.sin(u * 12 + t * 3) * (1 - 0.6 * k)))
    a = alpha
    poly = [(x - w * 0.18, top), (x + w * 0.18, top)] + edge[::-1]
    d.polygon([(px * S, py * S) for px, py in poly], fill=(90, 220, 215, int(a * 0.28)))
    d.line([(px * S, py * S) for px, py in edge], fill=col + (int(a * 0.95),), width=int(4 * S), joint="curve")
    for i in range(1, 6):                                   # pliegues
        u = i / 6; xb = x - w / 2 + w * u; xt = lerp(x - w * 0.18, x + w * 0.18, u)
        d.line([(xt * S, top * S), ((xb + 6 * math.sin(t * 2 + i)) * S, (bot - 12) * S)], fill=col + (int(a * 0.45),), width=int(2 * S))
    d.line([((x - w * 0.18) * S, top * S), ((x + w * 0.18) * S, top * S)], fill=col + (int(a),), width=int(5 * S))
    g.polygon(poly, fill=(90, 235, 228, int(a * 0.3)))

# ---------------- piezas del 19 dic 2026 (jarra del wudu, manta de luz, palabras que suben, pose LAVA; montaña de piedras que se encienden y suben como estrellas) ----------------
LAVA = dict(P["stand"]); LAVA.update(le=(20, -204), lh=(62, -192), re=(28, -208), rh=(70, -198), head=(6, -300))   # manos delante, juntas (lavándose)

def jarra_wudu(d, g, x, y, inc, t, pour=0.0, alpha=255, col=CREAM):
    """Jarra (ibrik) de líneas con el pico a la IZQUIERDA; inc<0 la inclina hacia el pico. pour 0..1 vierte gotas desde el pico."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,); ci, si = math.cos(inc), math.sin(inc)
    def r(u, v): return (x + u * ci - v * si, y + u * si + v * ci)
    def q(u, v): px, py = r(u, v); return (px * S, py * S)
    body = [q(-30, -10), q(-34, 20), q(-24, 44), q(24, 44), q(34, 20), q(30, -10), q(16, -26), q(-16, -26)]
    d.polygon(body, fill=(24, 30, 38, a), outline=c, width=int(4 * S))
    d.line([q(-12, -26), q(-14, -44), q(14, -44), q(12, -26)], fill=c, width=int(4 * S))          # cuello
    d.line([q(-30, 4), q(-56, -18), q(-70, -34)], fill=c, width=int(5 * S), joint="curve")         # pico
    d.line([q(30, -4), q(52, 0), q(52, 22), q(32, 28)], fill=c, width=int(4 * S), joint="curve")    # asa
    if pour > 0:
        px, py = r(-70, -34)
        for i in range(6):
            ph = (t * 1.8 + i / 6) % 1
            gota(d, g, px - 4 * ph, py + 8 + ph * 62, r=6, alpha=230 * pour * (1 - 0.5 * ph))

def manta_luz(d, g, x0, x1, y_cama, k, t, col=(130, 240, 232), alpha=255):
    """Manta de luz que cubre a la figura tumbada: se despliega de derecha (cabeza) a izquierda (k 0..1) y respira."""
    if k <= 0 or alpha <= 0: return
    xa = lerp(x1, x0, k); a = int(alpha)
    br = 0.75 + 0.25 * math.sin(t * 2.2)
    d.rounded_rectangle([xa * S, (y_cama - 30) * S, x1 * S, (y_cama + 6) * S], radius=int(14 * S), fill=(70, 180, 180, int(a * 0.55)),
                        outline=col + (int(a * br),), width=int(4 * S))
    for i in range(1, 5):                                     # pliegues
        xx = lerp(xa, x1, i / 5)
        d.line([(xx * S, (y_cama - 24) * S), ((xx - 8) * S, (y_cama + 2) * S)], fill=col + (int(a * 0.5),), width=int(2 * S))
    g.rounded_rectangle([xa - 30, y_cama - 80, x1 + 30, y_cama + 30], radius=30, fill=(90, 235, 228, int(110 * k * br * alpha / 255)))

def palabras_suben(d, g, txt, x, y0, k, t, size=30, alpha=255, col=(170, 245, 238)):
    """Frase de luz que sale de la boca y sube despacio (k 0..1: 0 nace, 1 arriba), con halo."""
    if k <= 0 or alpha <= 0: return
    y = y0 - 110 * k; al = alpha * min(1, k * 4)
    spaced(d, txt, x, y, size, al, bold=False, track=0.22, col=col)
    g.ellipse([x - 200, y - 40, x + 200, y + 40], fill=(90, 235, 228, int(70 * al / 255)))

def _pos_piedras(cx, filas=(6, 5, 4, 3, 2, 1, 1), r=22, seed=3):
    rnd = random.Random(seed); out = []
    for j, n in enumerate(filas):
        for i in range(n):
            out.append((cx + (i - (n - 1) / 2) * 44 + rnd.uniform(-5, 5), GY - r - 2 - j * 36 + rnd.uniform(-3, 3), rnd.uniform(0, 6.28), r + rnd.uniform(-3, 4)))
    return out

def montana_piedras(d, g, cx, n, t, luz=0.0, ida=0.0, t_caida=None, seed=3, alpha=255, gris=(92, 86, 96)):
    """Montaña de piedras oscuras (errores) con n piedras (fraccionario: la última cae desde arriba).
    luz: cuántas piedras (desde arriba) están encendidas; ida: cuántas (desde arriba) ya se han ido (subieron como estrellas)."""
    pos = _pos_piedras(cx, seed=seed); N = len(pos)
    n = max(0.0, min(N, n)); nf = int(math.ceil(n))
    for i in range(nf):
        k_top = nf - 1 - i                                     # 0 = la de más arriba
        if k_top < ida: continue
        x, y, rot, r = pos[i]
        caida = min(1.0, n - i)
        if caida < 1: y = lerp(y - 320, y, caida * caida)
        if k_top < luz:
            piedra_luz(d, g, x, y, r=r, alpha=alpha, rot=rot)
        else:
            piedra(d, x, y, r=r, alpha=alpha * min(1, caida * 3), rot=rot, col=gris)
    return pos, nf

SKY_PIEDRAS = [(560 + (i * 97) % 440, 640 + (i * 53) % 300) for i in range(22)]

def estrellas_de(d, g, t, cx, n_ida, t_idas, seed=3, pos_cielo=SKY_PIEDRAS, off=0):
    """Dibuja las estrellas que subieron desde la montaña (una por piedra ida)."""
    pos = _pos_piedras(cx, seed=seed)
    for k, t0 in enumerate(t_idas):
        if t < t0: break
        x0, y0 = pos[max(0, 14 - k)][:2]
        estrella_sube(d, g, t, t0, x0, y0, *pos_cielo[(k + off) % len(pos_cielo)], dur=1.6, r=9)


# ---------------- 20 dic 2026: lluvia, paraguas, manga que se remanga, agua que cala (Muslim 898) ----------------
CON_PARAGUAS = dict(P["stand"]); CON_PARAGUAS.update(re=(40, -206), rh=(34, -256))                     # sujeta el mango (mano en x+34, GY-256)
PALMA = dict(P["stand"]); PALMA.update(re=(46, -226), rh=(102, -246), head=(-4, -302))                 # palma extendida (mano en x+102, GY-246)
GRIS_LLUVIA = (150, 168, 192)

def paraguas(d, x, y, k=1.0, alpha=255, col=(86, 104, 128), borde=CREAM, r=135, largo=170):
    """Paraguas: mano en (x, y). k 1 abierto, 0 cerrado. Cúpula de radio r centrada encima de la mano."""
    if alpha <= 0: return
    a = int(alpha); top = y - largo; rr = lerp(15, r, k); hh = lerp(150, 88, k); yb = top + hh
    d.line([(x * S, (top - 12) * S), (x * S, (y + 26) * S)], fill=borde + (a,), width=int(6 * S))
    d.arc([(x - 20) * S, (y + 14) * S, x * S, (y + 38) * S], 0, 180, fill=borde + (a,), width=int(6 * S))
    pts = []
    for i in range(25):
        u = math.pi + math.pi * i / 24; pts.append((x + rr * math.cos(u), yb + hh * math.sin(u)))
    n = 4
    for j in range(n):                                  # borde ondulado
        for i in range(1, 7):
            u = i / 6; pts.append((x + rr - 2 * rr * (j + u) / n, yb - 13 * k * math.sin(math.pi * u)))
    q = [(px * S, py * S) for px, py in pts]
    d.polygon(q, fill=col + (a,)); d.line(q + [q[0]], fill=borde + (a,), width=int(4 * S), joint="curve")
    for j in (1, 2, 3):
        d.line([(x * S, top * S), ((x + rr - 2 * rr * j / n) * S, yb * S)], fill=borde + (int(a * 0.5),), width=int(2 * S))

def banco_nubes(d, t, alpha=255, y=712, luz=0.0, abre=0.0, seed=8):
    """Banco de nubes de lado a lado. luz 0..1 las aclara; abre 0..1 las separa del centro."""
    if alpha <= 0: return
    rnd = random.Random(seed); col = tuple(int(lerp(a, b, luz)) for a, b in zip((58, 66, 82), (150, 214, 214)))
    for i in range(30):
        x = -20 + i * 39; r = rnd.uniform(26, 42); yy = y + rnd.uniform(-9, 11) + 4 * math.sin(t * 0.7 + i)
        x += (1 if x > W / 2 else -1) * 330 * abre * max(0, 1 - abs(x - W / 2) / 620)
        d.ellipse([(x - r * 1.5) * S, (yy - r) * S, (x + r * 1.5) * S, (yy + r) * S], fill=col + (int(alpha),))

_LLUVIA = [(random.Random(900 + i).uniform(-10, 1090), random.Random(1900 + i).random(), random.Random(2900 + i).uniform(0.85, 1.25)) for i in range(150)]
def lluvia(d, g, t, k=1.0, luz=0.0, techo=None, y0=735, zona=None):
    """Lluvia en toda la pantalla. k 0..1 densidad; luz 0..1 la vuelve turquesa. techo(x) -> y donde choca la gota (None = suelo).
    zona=(x0, x1, k): franja donde las gotas brillan ya."""
    for i, (x, ph0, sp) in enumerate(_LLUVIA[:int(len(_LLUVIA) * k)]):
        ph = (t * 1.25 * sp + ph0) % 1.12
        yt = (techo(x) if techo else None) or GY
        y = lerp(y0, GY, ph); lz = luz
        if zona and zona[0] < x < zona[1]: lz = max(lz, zona[2])
        c = tuple(int(lerp(a, b, lz)) for a, b in zip(GRIS_LLUVIA, (150, 250, 242)))
        al = int(lerp(195, 235, lz))
        if y + 24 < yt:
            d.line([(x * S, y * S), ((x - 4) * S, (y + 26) * S)], fill=c + (al,), width=int(lerp(2.6, 4, lz) * S))
            if lz > 0.5: g.ellipse([x - 12, y - 4, x + 12, y + 30], fill=c + (int(80 * lz),))
        elif (y - yt) < 60:                              # salpicadura
            u = max(0, (y + 24 - yt) / 84)
            for sg in (-1, 1):
                px, py = x + sg * 16 * u, yt - 16 * math.sin(math.pi * u) - 2
                d.ellipse([(px - 3) * S, (py - 3) * S, (px + 3) * S, (py + 3) * S], fill=c + (int(al * (1 - u)),))

def manga(d, x, p, k, alpha=255, col=(70, 84, 98), borde=CREAM):
    """Manga de la ropa en el brazo derecho: k 0 = hasta la muñeca, k 1 = remangada hasta el codo."""
    nx, ny = p["neck"]; ex, ey = p["re"]; hx, hy = p["rh"]
    qx, qy = lerp(hx, ex, 0.12 + 0.88 * k), lerp(hy, ey, 0.12 + 0.88 * k)
    pts = [((x + a) * S, (GY + b) * S) for a, b in ((nx + 8, ny + 6), (ex, ey), (qx, qy))]
    d.line(pts, fill=borde + (int(alpha),), width=int(29 * S), joint="curve"); d.line(pts, fill=col + (int(alpha),), width=int(23 * S), joint="curve")
    d.ellipse([pts[-1][0] - (12 + 4 * k) * S, pts[-1][1] - (12 + 4 * k) * S, pts[-1][0] + (12 + 4 * k) * S, pts[-1][1] + (12 + 4 * k) * S], fill=col + (int(alpha),), outline=borde + (int(alpha),), width=int(3 * S))

def agua_cala(d, g, k, t, luz=0.0, seed=6, n=15, prof=400, x0=50, x1=1030):
    """El agua de la lluvia cala en la tierra: hilos que bajan (k 0..1) con gotas que los recorren. luz 0..1."""
    if k <= 0: return
    rnd = random.Random(seed); c = tuple(int(lerp(a, b, luz)) for a, b in zip((70, 88, 112), (120, 240, 232)))
    for i in range(n):
        bx = lerp(x0, x1, i / (n - 1)) + rnd.uniform(-16, 16); L = prof * rnd.uniform(0.45, 1.0); f = rnd.uniform(0, 6.28)
        kk = min(1, k * rnd.uniform(1.0, 1.5)); m = 14
        pt = lambda u: (bx + 12 * math.sin(u * 7 + f) * u + 5 * math.sin(u * 17 + f), GY + 6 + L * u)
        d.line([(pt(kk * j / m)[0] * S, pt(kk * j / m)[1] * S) for j in range(m + 1)], fill=c + (int(lerp(150, 215, luz)),), width=int(3 * S), joint="curve")
        u = (t * 0.35 + rnd.random()) % 1
        if u < kk:
            px, py = pt(u); r = 5
            d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=c + (255,))
            if luz > 0: g.ellipse([px - 20, py - 20, px + 20, py + 20], fill=c + (int(130 * luz),))

# ---------------- 20 dic 2026: pozo en sección, zapato con agua, trepar (Bujari 2363) ----------------
BEBE_POZO = dict(P["stand"]); BEBE_POZO.update(le=(24, -214), lh=(30, -268), re=(44, -212), rh=(40, -266), head=(2, -302))   # bebe con las manos juntas
DA_AGUA = dict(head=(50, -226), neck=(36, -192), hip=(-14, -112), le=(62, -146), lh=(98, -104), re=(70, -142), rh=(106, -100),
               lk=(10, -58), lf=(-26, 0), rk=(34, -62), rf=(22, 0))            # inclinado, ofrece algo con las dos manos (manos en x+102, GY-102)
ZAPATO = (176, 130, 86)

def trepa_pose(ph):
    """Trepar por la pared del pozo (ph en radianes): brazos y piernas alternos."""
    s = math.sin(ph); p = dict(P["stand"])
    p.update(head=(0, -296), neck=(0, -258), le=(-44, -270 - 18 * s), lh=(-58, -322 - 34 * s), re=(44, -270 + 18 * s), rh=(58, -322 + 34 * s),
             lk=(-38, -84 + 20 * s), lf=(-54, -22 + 26 * s), rk=(38, -84 - 20 * s), rf=(54, -22 - 26 * s))
    return p

def pozo_fondo(d, g, x, t, w=170, yb=1610, agua=0.12, luz=0.0, alpha=255, col=CREAM):
    """Interior del pozo bajo el suelo (dibujar ANTES de la figura). agua 0..1 altura del agua; luz 0..1 la enciende. Devuelve y del agua."""
    a = int(alpha); x0, x1 = x - w / 2, x + w / 2
    d.rectangle([x0 * S, GY * S, x1 * S, yb * S], fill=(16, 24, 34, a))
    for j in range(1, int((yb - GY) / 44) + 1):          # piedras de la pared
        yy = GY + j * 44
        for xa, sg in ((x0, -1), (x1, 1)):
            o = 10 if j % 2 else 0
            d.rounded_rectangle([min(xa, xa + sg * (26 + o)) * S, (yy - 40) * S, max(xa, xa + sg * (26 + o)) * S, (yy - 4) * S], radius=int(7 * S), fill=(34, 38, 46, a), outline=col + (int(a * 0.55),), width=int(2 * S))
    ya = lerp(yb - 6, GY - 40, agua)
    ca = tuple(int(lerp(p_, q_, luz)) for p_, q_ in zip((60, 130, 160), (130, 245, 236)))
    pts = [(x0 + (x1 - x0) * i / 16, ya + 4 * math.sin(t * 3 + i * 0.9)) for i in range(17)]
    d.polygon([(px * S, py * S) for px, py in pts] + [(x1 * S, yb * S), (x0 * S, yb * S)], fill=ca + (int(a * 0.85),))
    d.line([(px * S, py * S) for px, py in pts], fill=(210, 250, 248, a), width=int(4 * S))
    g.rectangle([x0, ya - 10, x1, yb], fill=ca + (int(lerp(60, 190, luz)),))
    d.line([(x0 * S, GY * S), (x0 * S, yb * S), (x1 * S, yb * S), (x1 * S, GY * S)], fill=col + (a,), width=int(5 * S), joint="curve")
    return ya

def pozo_brocal(d, x, w=170, h=70, alpha=255, col=CREAM, fondo=(34, 38, 46)):
    """Brocal de piedra del pozo sobre el suelo (dibujar DESPUÉS de la figura que está dentro)."""
    a = int(alpha); x0, x1 = x - w / 2 - 14, x + w / 2 + 14
    for j in range(2):
        yy = GY - h + j * h / 2; n = 4; o = 0.5 if j else 0
        d.rectangle([x0 * S, yy * S, x1 * S, (yy + h / 2) * S], fill=fondo + (a,), outline=col + (a,), width=int(4 * S))
        for i in range(1, n + 1):
            xx = x0 + (x1 - x0) * (i - o) / n
            if x0 < xx < x1: d.line([(xx * S, yy * S), (xx * S, (yy + h / 2) * S)], fill=col + (a,), width=int(3 * S))
    d.rounded_rectangle([(x0 - 8) * S, (GY - h - 12) * S, (x1 + 8) * S, (GY - h + 4) * S], radius=int(6 * S), fill=col + (a,))

def zapato(d, g, x, y, k=1.0, agua=0.0, brillo=0.0, rot=0.0, alpha=255, lado=1, t=0.0, col=ZAPATO):
    """Zapato de cuero de perfil, centro (x, y), puntera hacia lado. agua 0..1 lo llena; brillo 0..1."""
    if alpha <= 0: return
    a = int(alpha); cr, sr = math.cos(rot), math.sin(rot)
    tr = lambda px, py: ((x + lado * (px * cr - py * sr) * k) * S, (y + (px * sr + py * cr) * k) * S)
    if agua > 0:
        d.polygon([tr(-32, -18), tr(-30, -18 - 10 * agua), tr(0, -20 - 10 * agua), tr(4, -16)], fill=(150, 240, 240, a))
    cuerpo = [(-34, -20), (4, -18), (14, -4), (36, 2), (44, 12), (42, 20), (-36, 20), (-38, 0)]
    q = [tr(*p_) for p_ in cuerpo]
    d.polygon(q, fill=col + (a,)); d.line(q + [q[0]], fill=CREAM + (a,), width=int(3.5 * k * S), joint="curve")
    d.line([tr(-38, 23), tr(44, 23)], fill=(90, 62, 44, a), width=int(7 * k * S))
    for i in range(2): d.line([tr(8 + 8 * i, -8 + 4 * i), tr(0 + 8 * i, -2 + 4 * i)], fill=CREAM + (a,), width=int(3 * k * S))
    if brillo > 0: g.ellipse([x - 75 * k, y - 65 * k, x + 75 * k, y + 60 * k], fill=(250, 220, 140, int(170 * brillo * a / 255)))

def columna_luz(d, g, x, k, t, w=150, y0=GY - 70, y1=250, col=(140, 245, 238), seed=4):
    """Columna de luz que sale del pozo hacia el cielo (k 0..1) con gotas que suben."""
    if k <= 0: return
    yt = lerp(y0, y1, k)
    n = 40
    for i in range(n):                                   # se va apagando hacia arriba
        u0, u1 = i / n, (i + 1) / n; f = (1 - u0) ** 1.2; a0, a1 = w / 2 * (1 - 0.36 * u0), w / 2 * (1 - 0.36 * u1); ya_, yb_ = lerp(y0, yt, u0), lerp(y0, yt, u1)
        d.rectangle([(x - a1) * S, yb_ * S, (x + a1) * S, max(yb_ * S, ya_ * S - 1)], fill=col + (int(60 * k * f),))
        g.polygon([(x - a0, ya_), (x + a0, ya_), (x + a1, yb_), (x - a1, yb_)], fill=col + (int(120 * k * f),))
    rnd = random.Random(seed)
    for i in range(22):
        ph = (t * rnd.uniform(0.25, 0.45) + rnd.random()) % 1; px = x + rnd.uniform(-0.4, 0.4) * w * (1 - 0.3 * ph); py = lerp(y0, yt, ph); r = rnd.uniform(3, 7)
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=(214, 255, 250, int(230 * k * math.sin(math.pi * ph))))

# ---------------- 21 dic 2026: sol y sombra que se mueve, figura partida, asiento de humo (Abu Dawud 4821 · Ahmad 15421) ----------------
SENT_REPOSO = _sent(); SENT_REPOSO.update(re=(40, -108), rh=(66, -58))                            # sentado, manos en las rodillas
SOL_COL, FRESCO = (255, 214, 140), (126, 158, 186)

def aire_sol(du, k, sombras=(), top=780, col=(255, 190, 96)):
    """Aire soleado (capa under): resplandor cálido sobre el suelo de lado a lado, MENOS las zonas de sombra.
    sombras: lista de (xa0, xa1, ya, xs0, xs1): tramo bajo la copa (a la altura ya) y tramo en el suelo."""
    if k <= 0: return
    n = 60
    for i in range(n):
        y0, y1 = lerp(top, GY, i / n), lerp(top, GY, (i + 1) / n); a = int(118 * k * ((i + 1) / n) ** 1.3)
        du.rectangle([0, y0 * S, W * S, y1 * S - 1], fill=col + (a,))
    for xa0, xa1, ya, xs0, xs1 in sombras:
        du.polygon([(xa0 * S, ya * S), (xa1 * S, ya * S), (xs1 * S, GY * S), (xs0 * S, GY * S)], fill=(12, 34, 50, int(235 * k)))

def suelo_sol(d, g, k, sombras=(), col=SOL_COL):
    """La línea del suelo dorada donde da el sol y azul donde hay sombra."""
    if k <= 0: return
    d.line([(0, GY * S), (W * S, GY * S)], fill=col + (int(255 * k),), width=int(7 * S))
    for *_, xs0, xs1 in sombras:
        d.line([(xs0 * S, GY * S), (xs1 * S, GY * S)], fill=(52, 92, 118, 255), width=int(9 * S))

def figura_partida(fg, x, p, xb, col_izq=FRESCO, col_der=SOL_COL, k=1.0, alpha=255):
    """Figura partida en dos por una línea vertical en xb: a la izquierda en sombra, a la derecha al sol."""
    for lado, c in ((0, col_izq), (1, col_der)):
        lay = Image.new("RGBA", fg.size, (0, 0, 0, 0)); N.figure(ImageDraw.Draw(lay), x, p, col=tuple(int(lerp(q, r, k)) for q, r in zip(CREAM, c)), alpha=int(alpha))
        xc = int(max(0, min(W, xb)) * S)
        box = (0, 0, xc, H * S) if lado == 0 else (xc, 0, W * S, H * S)
        if box[2] > box[0]: fg.alpha_composite(lay.crop(box), (box[0], 0))

def linea_limite(d, g, x, k, t, top=GY - 250):
    """Línea de puntos que marca el límite entre sol y sombra."""
    if k <= 0: return
    y = GY - 4 - (t * 30) % 22
    while y > top:
        d.line([(x * S, y * S), (x * S, (y - 10) * S)], fill=(255, 240, 205, int(230 * k)), width=int(4 * S)); y -= 22

def asiento_humo(d, x, k, t, alpha=235, col=(84, 74, 104), h=300, w=150):
    """Trono de humo que sube del suelo detrás de alguien sentado (k 0..1): respaldo, brazos y volutas. Capa over/under."""
    if k <= 0 or alpha <= 0: return
    a = int(alpha * min(1, k * 1.5)); hh = h * k
    for i in range(26):                                  # respaldo
        u = i / 25; yy = GY - hh * u; ww = w / 2 * (1 - 0.15 * u) + 7 * math.sin(t * 2 + i * 0.8); r = 17
        d.ellipse([(x - ww - r) * S, (yy - r) * S, (x - ww + r) * S, (yy + r) * S], fill=col + (a,))
        d.ellipse([(x + ww - r) * S, (yy - r) * S, (x + ww + r) * S, (yy + r) * S], fill=col + (a,))
    d.rectangle([(x - w / 2) * S, (GY - hh) * S, (x + w / 2) * S, GY * S], fill=tuple(int(c * 0.62) for c in col) + (int(a * 0.72),))
    for sg in (-1, 0, 1):                                # tres puntas arriba
        px = x + sg * w * 0.42; L = (64 if sg == 0 else 46) * k
        d.polygon([((px - 24) * S, (GY - hh + 8) * S), ((px + 24) * S, (GY - hh + 8) * S), ((px + 6 * math.sin(t * 2 + sg)) * S, (GY - hh - L) * S)], fill=col + (a,))

# ---------------- 21 dic 2026: mar entre dos orillas, tronco con carta, barca de vela (Bujari 2291) ----------------
MADERA, MADERA_O = (164, 116, 74), (96, 64, 40)
LLEVA = dict(P["stand"]); LLEVA.update(le=(20, -206), lh=(62, -176), re=(34, -198), rh=(84, -180))   # sujeta algo delante con las dos manos (x+74, GY-180)

def ola_y(x, t, amp=6.0):
    """Altura de la superficie del mar (para que floten cosas)."""
    return GY + 14 + amp * math.sin(x / 62 + t * 1.5) + amp * 0.5 * math.sin(x / 27 - t * 2.1)

def mar_orillas(d, g, x0, x1, t, amp=6.0, prof=430, luz=0.0, col=(16, 58, 74)):
    """Mar en sección entre dos orillas (x0, x1), con el fondo en cuenco bajo el suelo. amp = oleaje; luz 0..1 lo enciende."""
    n = 60; xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    def w_(x): return min(1.0, (x - x0) / 40, (x1 - x) / 40)
    top = [(x, lerp(GY, ola_y(x, t, amp), max(0, w_(x)))) for x in xs]
    fondo = [(x, GY + prof * (1 - abs(2 * (x - x0) / (x1 - x0) - 1) ** 2.6) + 8 * math.sin(x / 33)) for x in xs]
    c = tuple(int(lerp(a, b, luz)) for a, b in zip(col, (26, 128, 138)))
    d.polygon([(x * S, (GY - 4) * S) for x in (x0, x1)] + [(x * S, y * S) for x, y in fondo[::-1]], fill=(0, 0, 0, 0))
    d.polygon([(x * S, y * S) for x, y in top + fondo[::-1]], fill=c + (255,))
    for k in range(1, 8):
        y = GY + 14 + k * 54; pts = [(x * S, (y + 6 * math.sin(x / 40 + t * 1.1 + k)) * S) for (x, yf) in fondo if yf > y + 16]
        if len(pts) > 2: d.line(pts, fill=(96, 200, 205, 80 - 6 * k), width=int(2 * S))
    d.line([(x * S, y * S) for x, y in fondo], fill=(120, 118, 112, 230), width=int(4 * S), joint="curve")
    d.line([(x * S, y * S) for x, y in top], fill=(170, 240, 240, 255), width=int(5 * S), joint="curve")
    if luz > 0: g.rectangle([x0 + 30, GY + 10, x1 - 30, GY + prof * 0.7], fill=(60, 220, 215, int(90 * luz)))

def tronco(d, g, x, y, rot=0.0, k=1.0, brillo=0.0, abre=0.0, sello=1.0, alpha=255, L=128, r=21):
    """Tronco corto (x, y centro). abre 0..1 separa la mitad de arriba y deja ver luz dentro; sello 0..1 = tapa puesta."""
    if alpha <= 0: return
    a = int(alpha); cr, sr = math.cos(rot), math.sin(rot)
    q = lambda u, v: ((x + (u * cr - v * sr) * k) * S, (y + (u * sr + v * cr) * k) * S)
    if brillo > 0: g.ellipse([x - 110 * k, y - 80 * k, x + 110 * k, y + 80 * k], fill=(250, 215, 130, int(190 * brillo * a / 255)))
    def media(v0, v1, dy):
        d.polygon([q(-L / 2, v0 + dy), q(L / 2, v0 + dy), q(L / 2, v1 + dy), q(-L / 2, v1 + dy)], fill=MADERA + (a,), outline=CREAM + (a,), width=int(3 * S))
        for u, w in ((-38, 30), (4, 40), (-10, 22)): 
            vv = lerp(v0, v1, 0.3 if w == 30 else 0.7) + dy
            d.line([q(u, vv), q(u + w, vv)], fill=MADERA_O + (a,), width=int(3 * k * S))
    if abre > 0:
        media(0, r, 6 * abre); media(-r, 0, -46 * abre)
        d.polygon([q(-L / 2 + 12, -2 + 4 * abre), q(L / 2 - 12, -2 + 4 * abre), q(L / 2 - 12, -2 - 40 * abre), q(-L / 2 + 12, -2 - 40 * abre)], fill=(255, 232, 165, int(a * 0.55 * abre)))
    else:
        media(-r, r, 0)
        cx_, cy_ = q(L / 2, 0); rr = r * k * S
        d.ellipse([cx_ - rr * 0.5, cy_ - rr, cx_ + rr * 0.5, cy_ + rr], fill=(206, 162, 112, a), outline=CREAM + (a,), width=int(3 * S))
        d.ellipse([cx_ - rr * 0.22, cy_ - rr * 0.45, cx_ + rr * 0.22, cy_ + rr * 0.45], outline=MADERA_O + (a,), width=int(2 * S))
        if sello > 0: d.polygon([q(-18, -r), q(18, -r), q(14, -r + 13), q(-14, -r + 13)], fill=GOLD + (int(a * sello),))

def carta(d, g, x, y, k=1.0, rot=0.0, alpha=255):
    """Carta doblada con líneas de texto."""
    if alpha <= 0: return
    a = int(alpha); cr, sr = math.cos(rot), math.sin(rot)
    q = lambda u, v: ((x + (u * cr - v * sr) * k) * S, (y + (u * sr + v * cr) * k) * S)
    d.polygon([q(-24, -17), q(24, -17), q(24, 17), q(-24, 17)], fill=PAPEL + (a,), outline=MADERA_O + (a,), width=int(2 * S))
    for v in (-8, 0, 8): d.line([q(-16, v), q(16 if v < 8 else 4, v)], fill=MADERA_O + (a,), width=int(3 * k * S))
    g.ellipse([x - 45 * k, y - 40 * k, x + 45 * k, y + 40 * k], fill=(250, 230, 170, int(90 * a / 255)))

def barca(d, g, x, y, rot=0.0, k=1.0, alpha=255, lado=1, col=CREAM, t=0.0):
    """Barca de vela vista de lado; (x, y) = línea de flotación."""
    if alpha <= 0: return
    a = int(alpha); cr, sr = math.cos(rot), math.sin(rot)
    q = lambda u, v: ((x + (lado * u * cr - v * sr) * k) * S, (y + (lado * u * sr + v * cr) * k) * S)
    casco = [q(-92, -26), q(96, -26), q(66, 22), q(-66, 22)]
    d.polygon(casco, fill=MADERA + (a,)); d.line(casco + [casco[0]], fill=col + (a,), width=int(5 * S), joint="curve")
    d.line([q(4, -26), q(4, -236)], fill=col + (a,), width=int(7 * S))
    b = 16 + 6 * math.sin(t * 1.7)
    d.polygon([q(12, -228), q(50 + b, -150), q(76, -56), q(12, -56)], fill=(214, 216, 210, a)); d.polygon([q(-4, -200), q(-50, -60), q(-4, -60)], fill=(176, 186, 188, a))

def corriente_luz(d, g, x0, x1, t, k, y=GY + 120, col=(130, 245, 238)):
    """Corriente de luz bajo el agua que lleva algo de x0 a x1 (k 0..1 intensidad)."""
    if k <= 0: return
    for j in range(3):
        pts = [((lerp(x0, x1, i / 40)) * S, (y + j * 34 + 13 * math.sin(i / 4 - t * 3 + j)) * S) for i in range(41)]
        d.line(pts, fill=col + (int((190 - 45 * j) * k),), width=int((7 - 2 * j) * S), joint="curve")
        for m in range(5):
            u = (t * 0.28 + m / 5 + j * 0.07) % 1; px = lerp(x0, x1, u); py = y + j * 34 + 13 * math.sin(u * 10 - t * 3 + j); r = 7
            d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=(225, 255, 250, int(240 * k * math.sin(math.pi * u))))
    g.rectangle([min(x0, x1), y - 20, max(x0, x1), y + 90], fill=col + (int(80 * k),))

# ================= 22 dic 2026: manos antes de dormir · los polluelos =================
MUESTRA = dict(P["stand"]); MUESTRA.update(le=(-30, -206), lh=(-62, -232), re=(30, -206), rh=(62, -232))   # enseña las dos manos, palmas arriba
CUELGA = dict(P["stand"]); CUELGA.update(le=(-34, -214), lh=(-64, -196))                                  # para tumbar(): el brazo cuelga fuera de la cama
GRASA = (240, 190, 92)

def mano_lupa(d, g, cx, cy, r, t, grasa=1.0, agua=0.0, limpia=0.0, alpha=255, bichos=0.0, hacia=None):
    """Lupa con una mano abierta en primer plano. grasa 0..1 manchas doradas que gotean; agua 0..1 chorro y espuma;
    limpia 0..1 brillo turquesa; bichos 0..1 hormiguitas que suben por los dedos. hacia=(x, y): línea fina a la mano real."""
    if alpha <= 0: return
    a = int(alpha); k = r / 120
    borde = tuple(int(lerp(p, q, limpia)) for p, q in zip(CREAM, TEAL_L))
    if hacia:
        ang = math.atan2(hacia[1] - cy, hacia[0] - cx)
        d.line([((cx + r * math.cos(ang)) * S, (cy + r * math.sin(ang)) * S), (hacia[0] * S, hacia[1] * S)], fill=borde + (int(a * 0.55),), width=int(3 * S))
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=(14, 22, 30, a), outline=borde + (a,), width=int(6 * S))
    c = CREAM + (a,); q = lambda u, v: ((cx + u * k) * S, (cy + v * k) * S)
    def dedo(u0, v0, u1, v1, w):
        d.line([q(u0, v0), q(u1, v1)], fill=c, width=int(w * k * S))
        for u, v in ((u0, v0), (u1, v1)): X, Y = q(u, v); R = w * k * S / 2; d.ellipse([X - R, Y - R, X + R, Y + R], fill=c)
    d.rounded_rectangle([*q(-34, -8), *q(34, 66)], radius=int(20 * k * S), fill=c)
    dedos = [(-25, 4, -34, -56), (-8, 0, -11, -74), (9, 0, 13, -70), (26, 6, 36, -50)]
    for f in dedos: dedo(*f, 17)
    dedo(-26, 46, -64, 8, 18)
    if limpia > 0: g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 235, 228, int(110 * limpia * a / 255)))
    if grasa > 0:
        for i, (u, v, w) in enumerate([(-34, -56, 9), (-11, -72, 9), (13, -68, 9), (36, -48, 8), (-62, 10, 9), (-12, 30, 15), (14, 44, 11), (18, 14, 8)]):
            X, Y = q(u, v); R = w * k * S * (0.4 + 0.6 * grasa)
            d.ellipse([X - R, Y - R, X + R, Y + R], fill=GRASA + (int(a * min(1, grasa * 1.5)),))
            d.ellipse([X - R * .5, Y - R * .6, X - R * .05, Y - R * .15], fill=(255, 240, 200, int(a * grasa)))
            if i in (0, 3, 5, 6):                       # gotas que resbalan
                ph = (t * 0.5 + i * 0.23) % 1; yy = Y + ph * 34 * k * S; rr = 4 * k * S
                d.ellipse([X - rr, yy - rr, X + rr, yy + rr * 1.6], fill=GRASA + (int(a * grasa * (1 - ph)),))
        g.ellipse([cx - r * .8, cy - r * .8, cx + r * .8, cy + r * .8], fill=GRASA + (int(70 * grasa * a / 255),))
    if agua > 0:
        rnd = random.Random(4)
        for i in range(16):
            u = rnd.uniform(-52, 52); ph = (t * 1.6 + rnd.random()) % 1; X, Y = q(u, -80 + 150 * ph)
            d.line([(X, Y), (X, Y + 15 * k * S)], fill=(130, 215, 240, int(a * agua)), width=int(5 * k * S))
        for i in range(9):
            X, Y = q(rnd.uniform(-40, 40), rnd.uniform(-40, 58)); R = (7 + 3 * math.sin(t * 5 + i)) * k * S
            d.ellipse([X - R, Y - R, X + R, Y + R], outline=(200, 240, 250, int(a * agua)), width=int(3 * S))
    for i in range(7):
        if bichos <= 0: break
        u0, v0, u1, v1 = dedos[i % 4]; s_ = (bichos * 1.2 + i * 0.17 + t * 0.12) % 1
        X, Y = lerp(u1, u0, s_), lerp(v1, v0 + 50, s_)
        hormiguita(d, cx + X * k, cy + Y * k, math.pi / 2, 1.5 * k, t, alpha=a * min(1, bichos * 2), col=(40, 30, 30))

def hormiguita(d, x, y, ang, k=1.0, t=0.0, alpha=255, col=CREAM):
    """Hormiga mínima vista desde arriba, girada ang rad (para columnas que siguen un camino)."""
    if alpha <= 0: return
    c = col + (int(alpha),); ca, sa = math.cos(ang), math.sin(ang)
    q = lambda u, v: ((x + (u * ca - v * sa) * k) * S, (y + (u * sa + v * ca) * k) * S)
    for i, u in enumerate((-4, 0, 4)):
        w = 2.5 * math.sin(t * 18 + i * 2)
        for sg in (-1, 1): d.line([q(u, 0), q(u + sg * w + (u * .5), sg * 8)], fill=c, width=max(1, int(1.6 * k * S)))
    for u, r in ((-8, 5), (0, 3.2), (7, 4)):
        X, Y = q(u, 0); R = r * k * S; d.ellipse([X - R, Y - R, X + R, Y + R], fill=c)

def camino(pts, u):
    """Punto y ángulo a fracción u (0..1) de una polilínea suavizada."""
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; s_ = max(0, min(1, u)) * sum(L)
    for i, l in enumerate(L):
        if s_ <= l or i == len(L) - 1:
            f = min(1, s_ / l); a, b = pts[i], pts[i + 1]
            return lerp(a[0], b[0], f), lerp(a[1], b[1], f), math.atan2(b[1] - a[1], b[0] - a[0])
        s_ -= l

def olor(d, g, pts, k, t, alpha=255, col=GRASA):
    """Cinta de olor: hilos dorados ondulantes que se extienden por un camino (k 0..1)."""
    if k <= 0 or alpha <= 0: return
    for j in range(3):
        ln = []
        for i in range(61):
            x, y, an = camino(pts, i / 60 * k); w = 9 * math.sin(i * 0.45 - t * 3 + j * 2.1)
            ln.append(((x - math.sin(an) * w) * S, (y + math.cos(an) * w) * S))
        d.line(ln, fill=col + (int(alpha * (0.6 - 0.15 * j)),), width=int((5 - j) * S), joint="curve")
    for i in range(0, 13):
        x, y, _ = camino(pts, i / 12 * k); g.ellipse([x - 26, y - 26, x + 26, y + 26], fill=col + (int(60 * alpha / 255),))

def polluelo(d, x, y, t, k=1.0, alpha=255, triste=0.0, pia=0.0, col=(250, 224, 150)):
    """Polluelo redondo con pico; (x, y) = base. triste encoge y baja la cabeza; pia abre el pico y da saltitos."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,); y -= 7 * pia * abs(math.sin(t * 8 + x)); h = lerp(34, 25, triste)
    d.ellipse([(x - 15 * k) * S, (y - 24 * k) * S, (x + 15 * k) * S, y * S], fill=c)
    hx = x + 5 * k; hy = y - h * k
    d.ellipse([(hx - 11 * k) * S, (hy - 11 * k) * S, (hx + 11 * k) * S, (hy + 11 * k) * S], fill=c)
    op = (3 + 5 * pia * (0.5 + 0.5 * math.sin(t * 14 + x))) * k; px = hx + 9 * k; py = hy + (4 * triste) * k
    d.polygon([(px * S, (py - op) * S), ((px + 11 * k) * S, (py - op) * S), (px * S, py * S)], fill=(230, 150, 80, a))
    d.polygon([(px * S, (py + op * .6) * S), ((px + 10 * k) * S, (py + op * .6) * S), (px * S, py * S)], fill=(230, 150, 80, a))
    d.ellipse([(hx + 1 * k) * S, (hy - 5 * k) * S, (hx + 6 * k) * S, (hy + 0 * k) * S], fill=(30, 34, 40, a))

def ave_madre(d, g, x, y, t, k=1.0, alpha=255, aleteo=1.0, lado=1, posada=0.0, lagrima=0.0, luz=0.0, col=CREAM):
    """Pájaro madre de perfil, con alas grandes de plumas que baten. posada 0..1 pliega las alas; lagrima 0..1 gotas que caen."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,); L = lado
    q = lambda u, v: ((x + L * u * k) * S, (y + v * k) * S)
    b = math.sin(t * 13) * aleteo * (1 - posada)
    if luz > 0: g.ellipse([x - 90 * k, y - 90 * k, x + 90 * k, y + 90 * k], fill=(120, 240, 232, int(110 * luz)))
    def ala(u0, dv, esc, tono):
        al = []
        tip = (u0 - 34 * esc, -14 - 62 * esc * b + dv)
        al = [(u0 + 14, -8), (u0 + 4, -20 - 44 * esc * b + dv), tip, (tip[0] - 8, tip[1] + 16), (u0 - 22 * esc, -4 - 30 * esc * b), (u0 - 26 * esc, 4 - 14 * esc * b), (u0 - 12, 2)]
        d.polygon([q(*p) for p in al], fill=tono + (a,))
    if posada < 0.9: ala(6, -6, 1.15, (150, 160, 162))
    d.polygon([q(-22, -4), q(-58, -8), q(-54, 4), q(-60, 12), q(-20, 8)], fill=c)                # cola
    X0, Y0 = q(-28, -16); X1, Y1 = q(26, 16); d.ellipse([min(X0, X1), Y0, max(X0, X1), Y1], fill=c)
    X0, Y0 = q(14, -30); X1, Y1 = q(42, -3); d.ellipse([min(X0, X1), Y0, max(X0, X1), Y1], fill=c)
    d.polygon([q(39, -21), q(56, -15), q(39, -11)], fill=GOLD + (a,))
    ex, ey = q(31, -19); R = 3 * k * S; d.ellipse([ex - R, ey - R, ex + R, ey + R], fill=(24, 30, 38, a))
    if posada < 0.9: ala(2, 0, 1.0, (205, 206, 198))
    else: d.polygon([q(12, -8), q(-34, -4), q(-40, 4), q(-6, 8)], fill=(190, 192, 186, a))
    for i in range(2):
        if lagrima <= 0: break
        ph = (t * 0.8 + i * 0.5) % 1; lx, ly = q(34, -10 + 90 * ph); R = 4.5 * k * S
        d.ellipse([lx - R, ly - R, lx + R, ly + R * 1.5], fill=(130, 215, 240, int(a * lagrima * (1 - ph))))

def caja_carton(d, x, y, w=112, h=56, alpha=255):
    """Caja de cartón abierta (delante): dibujar los polluelos antes. (x, y) = centro de la base."""
    a = int(alpha)
    d.polygon([((x - w / 2) * S, (y - h) * S), ((x - w / 2 - 22) * S, (y - h - 16) * S), ((x - w / 2 - 14) * S, (y - h + 10) * S)], fill=(150, 118, 80, a))
    d.polygon([((x + w / 2) * S, (y - h) * S), ((x + w / 2 + 22) * S, (y - h - 16) * S), ((x + w / 2 + 14) * S, (y - h + 10) * S)], fill=(150, 118, 80, a))
    d.rectangle([(x - w / 2) * S, (y - h) * S, (x + w / 2) * S, y * S], fill=(184, 146, 100, a), outline=CREAM + (a,), width=int(3 * S))
    d.line([(x * S, (y - h) * S), (x * S, y * S)], fill=(150, 118, 80, a), width=int(5 * S))

# ---------------- 23 dic 2026: el trueno (relámpago, ondas de trueno que suben) y la mosca (mosca, torre, migas, gente que lo intenta) ----------------
TAPA_CABEZA = dict(head=(22, -236), neck=(16, -200), hip=(-10, -100), le=(-22, -222), lh=(6, -262), re=(50, -218), rh=(34, -266),
                   lk=(-46, -58), lf=(-30, 0), rk=(40, -60), rf=(34, 0))                      # agachado con las manos sobre la cabeza (miedo)
MIRA_ARRIBA = dict(P["stand"]); MIRA_ARRIBA.update(head=(-6, -306), neck=(-2, -264))           # erguido, la cabeza un poco atrás (mira al cielo)
MANOS_CIELO = dict(MIRA_ARRIBA); MANOS_CIELO.update(le=(-40, -240), lh=(-64, -292), re=(40, -240), rh=(64, -292))   # palmas hacia el cielo
BRAZOS_ABIERTOS = dict(P["stand"]); BRAZOS_ABIERTOS.update(le=(-56, -232), lh=(-118, -250), re=(56, -232), rh=(118, -250), head=(0, -304))  # presume (mirad)
INCLINADO = dict(P["stand"]); INCLINADO.update(head=(30, -284), neck=(20, -248), re=(46, -220), rh=(70, -190), le=(-10, -212), lh=(8, -160))  # se inclina a mirar algo cerca

_RELAMPAGOS = {}
def _rel_pts(seed, x, y0, y1):
    key = (seed, int(x), int(y0), int(y1))
    if key not in _RELAMPAGOS:
        rnd = random.Random(seed); pts = [(x, y0)]; n = 9; xx = x
        for i in range(1, n + 1):
            xx += rnd.uniform(-46, 46); pts.append((xx, lerp(y0, y1, i / n)))
        ramas = []
        for j in (3, 5):
            bx, by = pts[j]; br = [(bx, by)]
            for i in range(1, 4): br.append((bx + rnd.choice((-1, 1)) * 30 * i + rnd.uniform(-10, 10), by + 46 * i))
            ramas.append(br)
        _RELAMPAGOS[key] = (pts, ramas)
    return _RELAMPAGOS[key]

def relampago(d, g, x, y0, y1, k, seed=1, col=(225, 240, 255), alpha=255):
    """Relámpago en zigzag de (x, y0) a (x?, y1) con dos ramas. k 0..1 (destello que se apaga)."""
    if k <= 0.01 or alpha <= 0: return
    pts, ramas = _rel_pts(seed, x, y0, y1); a = int(alpha * k)
    for br in ramas: d.line([(p * S, q * S) for p, q in br], fill=col + (int(a * 0.7),), width=int(3 * S), joint="curve")
    d.line([(p * S, q * S) for p, q in pts], fill=col + (a,), width=int(7 * S), joint="curve")
    for p, q in pts[::2]: g.ellipse([p - 50, q - 50, p + 50, q + 50], fill=(170, 210, 255, int(90 * k)))

def destello(du, k, col=(150, 175, 215)):
    """Fogonazo del relámpago en todo el cielo (dibujar en una capa under/over). k 0..1."""
    if k <= 0.01: return
    du.rectangle([0, 0, W * S, GY * S], fill=col + (int(70 * k),))

def ondas_trueno(d, g, x, y, t, t0, dur=2.2, luz=0.0, sube=0.0, rmax=420, n=3, seed=0):
    """Ondas del trueno que salen de la nube (x, y): arcos dentados grises (ruido). luz 0..1 los vuelve anillos turquesa lisos
    con estrellitas; sube 0..1 hace que, ya de luz, se eleven hacia la estrella de arriba."""
    if t < t0 or t > t0 + dur + 0.6: return
    rnd = random.Random(seed)
    for i in range(n):
        ph = (t - t0 - i * 0.22) / dur
        if not 0 < ph < 1: continue
        r = 60 + ph * rmax; cy = y - sube * ph * 420; a = int(220 * (1 - ph))
        c = tuple(int(lerp(p, q, luz)) for p, q in zip((150, 152, 168), (150, 245, 238)))
        pts = []
        for j in range(29):
            ang = math.radians(lerp(195, 345, j / 28) if sube > 0.5 else lerp(5, 175, j / 28))
            jag = (1 - luz) * (9 if j % 2 else -9)
            pts.append((x + (r + jag) * math.cos(ang), cy + (r + jag) * 0.62 * math.sin(ang)))
        d.line([(p * S, q * S) for p, q in pts], fill=c + (a,), width=int(lerp(5, 4, luz) * S), joint="curve")
        if luz > 0.5:
            for j in (6, 14, 22): star8(d, pts[j][0], pts[j][1], 8, t + j, alpha=a)
            g.ellipse([x - r * 0.7, cy, x + r * 0.7, cy + r * 0.5], fill=(90, 235, 228, int(45 * luz * (1 - ph))))

def nubarron(d, g, cx, cy, t, k=1.0, luz=0.0, alpha=255, seed=2, ancho=1.0):
    """Nubarrón de tormenta compacto (más alto que banco_nubes). luz 0..1 lo ilumina por dentro (relámpago o turquesa)."""
    if alpha <= 0: return
    rnd = random.Random(seed); col = tuple(int(lerp(a, b, luz)) for a, b in zip((52, 56, 72), (130, 200, 210)))
    for i in range(11):
        bx = rnd.uniform(-230, 230) * ancho; by = rnd.uniform(-46, 36); r = rnd.uniform(48, 82) * k
        bx += 6 * math.sin(t * 0.6 + i)
        d.ellipse([(cx + bx - r * 1.35) * S, (cy + by - r) * S, (cx + bx + r * 1.35) * S, (cy + by + r) * S], fill=col + (int(alpha),))
    d.line([((cx - 250 * ancho) * S, (cy + 62) * S), ((cx + 250 * ancho) * S, (cy + 62) * S)], fill=col + (int(alpha * 0.6),), width=int(4 * S))

def mosca(d, g, x, y, t, k=1.0, alpha=255, lado=1, vuela=0.0, col=(40, 44, 52), borde=CREAM, brillo=0.0, carga=False):
    """Mosca vista de lado (x, y = centro del cuerpo). k escala (1 ≈ 30 px). vuela 0..1 agita las alas. carga: lleva una miga dorada."""
    if alpha <= 0: return
    a = int(alpha); L = lado; s = 15 * k
    q = lambda u, v: ((x + L * u * s) * S, (y + v * s) * S)
    if brillo > 0: g.ellipse([x - 60 * k, y - 60 * k, x + 60 * k, y + 60 * k], fill=(150, 245, 238, int(110 * brillo)))
    bat = math.sin(t * 40) * vuela
    for dv, tono in ((-0.6, 0.55), (0.0, 0.8)):          # alas translúcidas
        tip = (-0.4, -2.2 + 1.0 * bat + dv)
        pts = [q(0.2, -0.6), q(*tip), q(-1.6, -1.2 + 0.6 * bat + dv), q(-0.6, -0.4)]
        d.polygon(pts, fill=(200, 225, 235, int(a * tono * 0.6)), outline=borde + (int(a * 0.8),))
    for u in (-0.4, 0.3, 0.9):                             # patas
        d.line([q(u, 0.5), q(u - 0.3, 1.3)], fill=borde + (int(a * 0.8),), width=max(2, int(2.2 * k * S)))
    X0, Y0 = q(-1.4, -0.7); X1, Y1 = q(0.6, 0.75); d.ellipse([min(X0, X1), Y0, max(X0, X1), Y1], fill=col + (a,), outline=borde + (a,), width=max(2, int(2.5 * k * S)))
    X0, Y0 = q(0.5, -0.6); X1, Y1 = q(1.5, 0.45); d.ellipse([min(X0, X1), Y0, max(X0, X1), Y1], fill=col + (a,), outline=borde + (a,), width=max(2, int(2.5 * k * S)))
    X0, Y0 = q(0.95, -0.55); X1, Y1 = q(1.45, -0.05); d.ellipse([min(X0, X1), Y0, max(X0, X1), Y1], fill=(196, 86, 80, a))   # ojo
    if carga:
        mx, my = q(1.7, 0.6); R = 6 * k * S; d.ellipse([mx - R, my - R, mx + R, my + R], fill=GOLD + (a,))

def ruta_mosca(t, cx, cy, rx=120, ry=60, vel=1.3, fase=0.0):
    """Vuelo en bucle irregular alrededor de (cx, cy). Devuelve (x, y, lado)."""
    u = t * vel + fase
    x = cx + rx * math.sin(u) + 22 * math.sin(u * 3.1); y = cy + ry * math.sin(u * 2) + 12 * math.sin(u * 4.3)
    return x, y, (1 if math.cos(u) >= 0 else -1)

def torre(d, g, x, h, t, alpha=255, w=150, col=CREAM, fondo=(22, 28, 38), luces=1.0, grieta=0.0, seed=4):
    """Rascacielos (base en el suelo, centro x, alto h) con ventanas y antena. grieta 0..1 (se ve frágil)."""
    if alpha <= 0 or h <= 4: return
    a = int(alpha); top = GY - h
    d.rectangle([(x - w / 2) * S, top * S, (x + w / 2) * S, GY * S], fill=fondo + (a,), outline=col + (a,), width=int(4 * S))
    rnd = random.Random(seed)
    for row in range(int((h - 30) // 46)):
        for c in range(3):
            wx = x - w / 2 + 22 + c * ((w - 44) / 2) - 12; wy = GY - 40 - row * 46
            on = rnd.random() < 0.7 * luces
            d.rectangle([wx * S, (wy - 22) * S, (wx + 24) * S, wy * S], fill=((250, 215, 140) if on else (60, 66, 80)) + (a,))
    if h > 200:
        d.line([(x * S, top * S), (x * S, (top - 70) * S)], fill=col + (a,), width=int(4 * S))
        bl = 0.5 + 0.5 * math.sin(t * 4); d.ellipse([(x - 7) * S, (top - 78) * S, (x + 7) * S, (top - 64) * S], fill=(235, 80, 80, int(a * bl)))
    if grieta > 0:
        pts = [(x - 20, top + 30), (x + 6, top + 90), (x - 12, top + 150), (x + 14, top + 230), (x - 4, top + 300)]
        n = 1 + int(grieta * (len(pts) - 1))
        d.line([(p * S, q * S) for p, q in pts[:n]], fill=(150, 150, 160, a), width=int(4 * S))

def miga(d, g, x, y, alpha=255, r=7, brillo=0.0):
    if alpha <= 0: return
    d.ellipse([(x - r) * S, (y - r * 0.8) * S, (x + r) * S, (y + r * 0.8) * S], fill=PAN + (int(alpha),))
    if brillo > 0: g.ellipse([x - 26, y - 26, x + 26, y + 26], fill=(250, 220, 140, int(120 * brillo)))

def plano_mosca(d, g, cx, cy, k, t, alpha=255, col=(150, 152, 168), fallo=0.0):
    """Contorno de mosca a trazos (el «plano» que nadie consigue llenar) con un «?» que late. fallo 0..1: las piezas se caen."""
    if alpha <= 0: return
    a = int(alpha * k); s = 70
    for i in range(16):
        u0, u1 = i / 16, (i + 0.55) / 16
        ang0, ang1 = 2 * math.pi * u0, 2 * math.pi * u1
        drop = fallo * (60 + 30 * (i % 3)) * (i % 2)
        d.arc([(cx - 1.6 * s) * S, (cy - s + drop) * S, (cx + 1.6 * s) * S, (cy + s + drop) * S], math.degrees(ang0), math.degrees(ang1), fill=col + (a,), width=int(4 * S))
    for sg in (-1, 1):
        d.arc([(cx - 30 + sg * 70 - 70) * S, (cy - 2.2 * s) * S, (cx - 30 + sg * 70 + 70) * S, (cy - 0.4 * s) * S], 200, 340, fill=col + (int(a * 0.7),), width=int(3 * S))
    spaced(d, "?", cx, cy + 4, int(70 * (1 + 0.08 * math.sin(t * 5))), a, col=(190, 200, 215))

# ---------------- 24 dic 2026: la abubilla de Sulaimán (27:20-22) y el viento (Abu Dawud 5097) ----------------
ABUBILLA = (232, 168, 112)        # canela anaranjado
def abubilla(d, g, x, y, t, k=1.0, alpha=255, lado=1, aleteo=0.0, cresta=0.0, luz=0.0, habla=0.0, col=ABUBILLA):
    """Abubilla de perfil: cuerpo canela, pico largo y curvo, alas a rayas blancas y negras, cresta en abanico.
    aleteo 0..1 bate las alas (en vuelo); cresta 0..1 abre el abanico; habla 0..1 abre un poco el pico; luz 0..1 halo turquesa."""
    if alpha <= 0: return
    a = int(alpha); L = lado
    q = lambda u, v: ((x + L * u * k) * S, (y + v * k) * S)
    if luz > 0: g.ellipse([x - 110 * k, y - 120 * k, x + 110 * k, y + 80 * k], fill=(120, 240, 232, int(120 * luz)))
    b = math.sin(t * 12) * aleteo
    # cola negra con banda blanca
    d.polygon([q(-24, -2), q(-62, -10), q(-64, 6), q(-22, 10)], fill=(30, 30, 34, a))
    d.line([q(-50, -7), q(-52, 7)], fill=(240, 236, 226, a), width=int(4 * k * S))
    # ala trasera (en vuelo)
    if aleteo > 0.05:
        tip = (-20, -20 - 70 * b)
        d.polygon([q(10, -6), q(-4, -16 - 40 * b), q(*tip), q(-34, -6 - 26 * b), q(-14, 2)], fill=(40, 38, 44, a))
    # cuerpo y cabeza
    X0, Y0 = q(-28, -18); X1, Y1 = q(24, 16); d.ellipse([min(X0, X1), Y0, max(X0, X1), Y1], fill=col + (a,))
    X0, Y0 = q(12, -36); X1, Y1 = q(40, -8); d.ellipse([min(X0, X1), Y0, max(X0, X1), Y1], fill=col + (a,))
    # cresta en abanico (plumas anaranjadas con punta negra)
    ab = 0.25 + 0.75 * cresta
    for i in range(7):
        ang = math.radians(lerp(178, 178 - 150 * ab, i / 6))          # de atrás hacia delante
        r = (34 + 6 * math.sin(i * 1.3)) * (0.75 + 0.25 * ab)
        bx, by = 22, -32
        ex, ey = bx + r * math.cos(ang) * 1.0, by - abs(r * math.sin(ang)) * (0.35 + 0.65 * ab)
        d.line([q(bx, by), q(ex, ey)], fill=col + (a,), width=int(7 * k * S))
        tx, ty = q(ex, ey); R = 3.6 * k * S
        d.ellipse([tx - R, ty - R, tx + R, ty + R], fill=(28, 28, 32, a))
    # pico largo, fino y algo curvo
    ab_p = 6 * habla * (0.5 + 0.5 * math.sin(t * 16))
    d.line([q(38, -24), q(58, -20), q(76, -12)], fill=(60, 56, 60, a), width=int(4 * k * S), joint="curve")
    d.line([q(38, -18), q(58, -16 + ab_p), q(74, -10 + ab_p)], fill=(60, 56, 60, a), width=int(3 * k * S), joint="curve")
    ex, ey = q(29, -24); R = 3 * k * S; d.ellipse([ex - R, ey - R, ex + R, ey + R], fill=(24, 30, 38, a))
    # ala delantera a rayas
    if aleteo > 0.05:
        tip = (-26, -24 - 80 * b)
        pts = [q(12, -4), q(0, -18 - 46 * b), q(*tip), q(-40, -4 - 30 * b), q(-16, 4)]
    else:
        pts = [q(14, -10), q(-10, -12), q(-40, -4), q(-36, 6), q(6, 8)]
    d.polygon(pts, fill=(36, 34, 40, a))
    for j in range(3):                                    # rayas blancas
        u = 0.25 + 0.22 * j
        if aleteo > 0.05:
            p0 = (lerp(8, -14, u), lerp(-4, -10 - 40 * b, u)); p1 = (lerp(-10, -34, u), lerp(2, -2 - 26 * b, u))
        else:
            p0 = (lerp(10, -36, u), -10 + 2 * j); p1 = (lerp(6, -34, u), 6)
        d.line([q(*p0), q(*p1)], fill=(240, 236, 226, a), width=int(3.5 * k * S))
    # patas (posada)
    if aleteo <= 0.05:
        for u in (-6, 6):
            d.line([q(u, 14), q(u + 2, 30)], fill=(60, 56, 60, a), width=int(3 * k * S))

def palacio_lejano(d, g, x, yb, k=1.0, alpha=255, brillo=0.0, col=CREAM, fondo=(22, 26, 36), t=0.0):
    """Palacio lejano (el reino de Saba) en el horizonte: muros, torres y cúpulas; brillo 0..1 enciende el trono dorado."""
    if alpha <= 0 or k <= 0: return
    a = int(alpha); c = col + (a,); f = fondo + (a,)
    def rect(x0, y0, x1, y1): d.rectangle([(x + x0 * k) * S, (yb - y1 * k) * S, (x + x1 * k) * S, (yb - y0 * k) * S], fill=f, outline=c, width=int(3 * S))
    rect(-120, 0, 120, 80)                               # muralla
    for i in range(-5, 6):                               # almenas
        d.rectangle([(x + (i * 22 - 7) * k) * S, (yb - 92 * k) * S, (x + (i * 22 + 7) * k) * S, (yb - 80 * k) * S], fill=c)
    for tx in (-100, 100):                               # torres
        rect(tx - 18, 0, tx + 18, 150)
        d.polygon([((x + (tx - 24) * k) * S, (yb - 150 * k) * S), ((x + (tx + 24) * k) * S, (yb - 150 * k) * S), ((x + tx * k) * S, (yb - 190 * k) * S)], fill=c)
    rect(-48, 80, 48, 130)                               # cuerpo central
    d.pieslice([(x - 48 * k) * S, (yb - 178 * k) * S, (x + 48 * k) * S, (yb - 82 * k) * S], 180, 360, fill=c)
    d.line([(x * S, (yb - 178 * k) * S), (x * S, (yb - 200 * k) * S)], fill=c, width=int(3 * S))
    d.ellipse([(x - 5 * k) * S, (yb - 208 * k) * S, (x + 5 * k) * S, (yb - 198 * k) * S], fill=c)
    # puerta con el trono dentro
    d.rounded_rectangle([(x - 20 * k) * S, (yb - 64 * k) * S, (x + 20 * k) * S, yb * S], radius=int(16 * k * S), fill=(int(lerp(30, 235, brillo)), int(lerp(30, 200, brillo)), int(lerp(36, 120, brillo)), a))
    if brillo > 0:
        g.ellipse([x - 90 * k, yb - 120 * k, x + 90 * k, yb + 20 * k], fill=(250, 215, 140, int(130 * brillo * alpha / 255)))
        for j in range(6):                               # destellos del trono
            ang = t * 0.8 + j * 1.05; rr = 46 * k + 8 * math.sin(t * 3 + j)
            px, py = x + rr * math.cos(ang), yb - 34 * k + rr * 0.6 * math.sin(ang)
            star8(d, px, py, 5 * k + 2, t + j, alpha=int(alpha * brillo * 0.9))

def arbol_viento(d, g, x, h, t, k_v=0.0, copa=1.0, alpha=255, col=CREAM, luz=0.0, seed=2):
    """Árbol que se dobla con el viento (k_v 0..1 hacia la derecha) y deja escapar hojas; luz 0..1 lo vuelve turquesa."""
    if alpha <= 0: return
    a = int(alpha); cc = tuple(int(lerp(p, q_, luz)) for p, q_ in zip(col, (160, 245, 230)))
    sway = (60 * k_v + 14 * k_v * math.sin(t * 6.5)) + 3 * math.sin(t * 1.3)
    pts = [(x, GY), (x + sway * 0.15, GY - h * 0.35), (x + sway * 0.5, GY - h * 0.7), (x + sway, GY - h)]
    d.line([(p * S, q_ * S) for p, q_ in pts], fill=cc + (a,), width=int(14 * S), joint="curve")
    for fr, sg in ((0.55, -1), (0.72, 1)):
        bx, by = x + sway * fr * fr, GY - h * fr
        d.line([(bx * S, by * S), ((bx + sg * 50 + sway * 0.4) * S, (by - 48) * S)], fill=cc + (a,), width=int(7 * S))
    cx, cy = x + sway, GY - h - 30
    rnd = random.Random(seed)
    for i in range(9):
        ox, oy, r = rnd.uniform(-80, 80), rnd.uniform(-60, 40), rnd.uniform(38, 58) * copa
        ox += 18 * k_v * math.sin(t * 7 + i)
        if r > 2: d.ellipse([(cx + ox - r) * S, (cy + oy - r) * S, (cx + ox + r) * S, (cy + oy + r) * S], fill=cc + (int(a * 0.92),))
    if luz > 0: g.ellipse([cx - 150, cy - 120, cx + 150, cy + 110], fill=(120, 240, 220, int(90 * luz)))
    return cx, cy

def hojas_viento(d, t, k, x0=-40, y0=700, y1=GY - 40, n=14, seed=4, col=CREAM, alpha=230, dir_=1):
    """Hojas que vuelan girando con el viento (k 0..1 cuántas y qué rápido)."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(int(n * k + 0.999)):
        sp = rnd.uniform(0.35, 0.6) * (0.6 + 0.8 * k); ph = (t * sp + rnd.random()) % 1
        px = (x0 + ph * 1250) if dir_ > 0 else (1120 - ph * 1250)
        py = rnd.uniform(y0, y1) + 40 * math.sin(ph * 9 + i) - 60 * ph
        ang = t * rnd.uniform(4, 8) + i; L = rnd.uniform(14, 20)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(px + ca * L, py + sa * L), (px - sa * L * 0.4, py + ca * L * 0.4), (px - ca * L, py - sa * L), (px + sa * L * 0.4, py - ca * L * 0.4)]
        al = int(alpha * math.sin(math.pi * ph))
        if al > 3: d.polygon([(p * S, q_ * S) for p, q_ in pts], fill=col + (al,))

def letras_vuelan(d, txt, x, y, u, t, size=30, seed=3, col=(150, 144, 160), alpha=230, hacia=(-1, 1)):
    """Las letras de una frase (un insulto) se despegan y el viento se las lleva girando (u 0..1).
    hacia=(dx, dy): dirección general (por defecto, de vuelta abajo-izquierda, hacia quien lo dijo)."""
    if u <= 0 or alpha <= 0: return
    rnd = random.Random(seed); n = len(txt); step = size * (0.602 + 0.22)
    for i, ch in enumerate(txt):
        if ch == " ": continue
        lx = x + (i - (n - 1) / 2) * step
        uu = max(0.0, min(1.0, u * 1.6 - rnd.random() * 0.6))
        px = lx + hacia[0] * uu * rnd.uniform(160, 380) + 30 * math.sin(t * 3 + i) * uu
        py = y + hacia[1] * uu * rnd.uniform(60, 260) - 80 * math.sin(math.pi * uu)
        al = alpha * (1 - uu * 0.85)
        spaced(d, ch, px, py, int(size * (1 - 0.3 * uu)), al, col=col)

# ---------------- piezas del 25 dic 2026 (dua de protección para los hijos; María bajo la palmera) ----------------
ARROPA = dict(P["stand"]); ARROPA.update(head=(-34, -262), neck=(-26, -226), hip=(0, -126), le=(-60, -170), lh=(-100, -120), re=(-46, -176), rh=(-92, -114))   # se inclina hacia la izquierda y arropa (manos en x-96, GY-116)
MANO_ENCIMA = dict(ARROPA); MANO_ENCIMA.update(le=(-40, -196), lh=(-30, -150), re=(-66, -178), rh=(-110, -134))                  # una mano sobre la cabeza del niño (x-110, GY-134), la otra junto al pecho

def ojo_mal(d, g, x, y, k, t, cierra=0.0, alpha=255, col=(200, 120, 130), r=30):
    """Mal de ojo: ojo almendrado que se abre en una ventana y mira (k 0..1 aparece; cierra 0..1 lo cierra y se apaga)."""
    if k <= 0 or alpha <= 0: return
    a = int(alpha * k * (1 - 0.7 * cierra)); ab = max(0.04, (1 - cierra) * (0.75 + 0.25 * math.sin(t * 3)))
    pts_t = [(x + r * 1.5 * math.cos(math.pi - math.pi * i / 16), y - r * ab * math.sin(math.pi * i / 16)) for i in range(17)]
    pts_b = [(x + r * 1.5 * math.cos(math.pi * i / 16), y + r * ab * math.sin(math.pi * i / 16)) for i in range(17)]
    d.polygon([(p * S, q * S) for p, q in pts_t + pts_b], fill=(28, 20, 30, a), outline=col + (a,))
    if ab > 0.2:
        pr = r * 0.45 * min(1, ab * 1.4); dx = 8 * math.sin(t * 1.3)
        d.ellipse([(x + dx - pr) * S, (y - pr) * S, (x + dx + pr) * S, (y + pr) * S], fill=col + (a,))
        d.ellipse([(x + dx - pr * 0.4) * S, (y - pr * 0.4) * S, (x + dx + pr * 0.4) * S, (y + pr * 0.4) * S], fill=(20, 10, 16, a))
    g.ellipse([x - r * 2.4, y - r * 1.6, x + r * 2.4, y + r * 1.6], fill=(220, 80, 90, int(70 * k * (1 - cierra) * alpha / 255)))

def escorpion(d, x, y, k=1.0, t=0.0, alpha=255, lado=1, andar=1.0, col=(150, 132, 120)):
    """Bicho venenoso (escorpión) de perfil en el suelo: cuerpo, pinzas y cola curvada con aguijón. lado=1 mira a la derecha."""
    if alpha <= 0 or k <= 0: return
    a = int(alpha); c = col + (a,); L = lado
    def P_(px, py): return ((x + L * px * k) * S, (y + py * k) * S)
    lw = max(2, int(3 * k * S))
    for i in range(4):                                                       # patas
        ph = math.sin(t * 14 + i * 1.7) * 4 * andar
        bx = -14 + 9 * i
        d.line([P_(bx, -8), P_(bx - 6 + ph, -14), P_(bx - 10 + ph, 0)], fill=c, width=lw, joint="curve")
    d.ellipse([P_(-22, -18)[0], P_(-22, -18)[1], P_(14, -4)[0], P_(14, -4)[1]] if L > 0 else [P_(14, -18)[0], P_(14, -18)[1], P_(-22, -4)[0], P_(-22, -4)[1]], fill=c)
    tail = [(-22, -11), (-34, -16), (-42, -28), (-40, -42), (-30, -50), (-20, -46)]
    sw = 3 * math.sin(t * 5)
    d.line([P_(px, py + (sw if j > 2 else 0)) for j, (px, py) in enumerate(tail)], fill=c, width=max(2, int(5 * k * S)), joint="curve")
    d.polygon([P_(-20, -46 + sw), P_(-12, -40 + sw), P_(-18, -38 + sw)], fill=(210, 90, 90, a))     # aguijón
    for s_ in (-1, 1):                                                       # pinzas
        d.line([P_(12, -12), P_(24, -16 + 4 * s_), P_(32, -12 + 6 * s_)], fill=c, width=lw, joint="curve")
        d.ellipse([P_(28, -16 + 6 * s_)[0] - 4 * k * S, P_(28, -16 + 6 * s_)[1] - 4 * k * S, P_(28, -16 + 6 * s_)[0] + 4 * k * S, P_(28, -16 + 6 * s_)[1] + 4 * k * S], fill=c)

def anillos_dua(d, g, x, y0, ks, textos, t, rs=(150, 205, 260), ry=0.9, col=(130, 240, 232), size=22):
    """Tres cúpulas de luz concéntricas sobre una cama (centro x, base y0), cada una con su palabra en la cima.
    ks: lista 0..1 por anillo (aparece). textos: lo que protege cada anillo («SHAITÁN», «BICHOS», «MAL DE OJO»)."""
    for i, (k, r, txt) in enumerate(zip(ks, rs, textos)):
        if k <= 0: continue
        a = int(220 * k); rr = r * (0.7 + 0.3 * k) + 3 * math.sin(t * 2.5 + i)
        d.arc([(x - rr) * S, (y0 - rr * ry) * S, (x + rr) * S, (y0 + rr * ry) * S], 180, 360, fill=col + (a,), width=int((5 - i) * S))
        g.ellipse([x - rr, y0 - rr * ry, x + rr, y0 + 20], fill=col + (int(26 * k),))
        for j in range(6):
            ang = math.pi + ((t * (0.35 + 0.12 * i) + j / 6 + i * 0.3) % 1) * math.pi
            px, py = x + rr * math.cos(ang), y0 + rr * ry * math.sin(ang)
            d.ellipse([(px - 3.5) * S, (py - 3.5) * S, (px + 3.5) * S, (py + 3.5) * S], fill=(220, 255, 250, int(a * 0.9)))
        if txt:
            ty = y0 - rr * ry - 2
            tw = len(txt) * size * 0.82 + 22
            d.rounded_rectangle([(x - tw / 2) * S, (ty - size * 0.75) * S, (x + tw / 2) * S, (ty + size * 0.75) * S], radius=int(size * 0.75 * S), fill=(14, 30, 36, a))
            spaced(d, txt, x, ty, size, a, track=0.22, col=(190, 250, 245))

def palmera(d, g, x, h, t, sway=0.0, datiles=1.0, luz=0.0, col=CREAM, alpha=255, curva=46):
    """Palmera de trazo: tronco anillado y algo curvo, copa de hojas largas que cuelgan y racimos de dátiles.
    sway = balanceo (−1..1, p. ej. al sacudirla); datiles 0..1 los racimos que quedan; luz 0..1 la vuelve turquesa.
    Devuelve (cx, cy) de la copa."""
    if alpha <= 0: return x, GY - h
    a = int(alpha); c = tuple(int(lerp(p, q_, luz)) for p, q_ in zip(col, (170, 248, 238))) + (a,)
    n = 16; pts = []
    for i in range(n + 1):
        u = i / n
        pts.append((x + curva * math.sin(u * 1.4) + sway * 26 * u * u, GY - h * u))
    for i in range(n):                                                        # tronco que se estrecha, con anillos
        w0 = lerp(30, 16, i / n)
        d.line([(pts[i][0] * S, pts[i][1] * S), (pts[i + 1][0] * S, pts[i + 1][1] * S)], fill=c, width=int(w0 * S))
        if i % 1 == 0 and i > 0:
            px, py = pts[i]; ww = w0 * 0.55
            d.line([((px - ww) * S, (py - 3) * S), ((px + ww) * S, (py + 3) * S)], fill=(24, 30, 38, int(a * 0.8)), width=int(2.5 * S))
    cx, cy = pts[-1]
    for j, ang in enumerate((-170, -140, -110, -70, -40, -10, 200, 160)):     # hojas
        an = math.radians(ang) + 0.06 * math.sin(t * 1.6 + j) + 0.18 * sway
        L = 230 if j < 6 else 190
        lp = []
        for k_ in range(13):
            u = k_ / 12
            lp.append((cx + math.cos(an) * L * u, cy + math.sin(an) * L * u + 120 * u * u * (1 if abs(math.cos(an)) > 0.3 else 0.6)))
        d.line([(p * S, q * S) for p, q in lp], fill=c, width=int(6 * S), joint="curve")
        for k_ in range(2, 12):                                               # foliolos
            px, py = lp[k_]; u = k_ / 12; ll = 46 * (1 - u * 0.6)
            for s_ in (-1, 1):
                pa = an + s_ * 1.0
                d.line([(px * S, py * S), ((px + math.cos(pa + 0.9 * s_) * ll * 0.3) * S, (py + ll * (0.55 + 0.2 * s_)) * S)], fill=c[:3] + (int(a * 0.85),), width=int(3 * S))
    if datiles > 0:                                                           # racimos de dátiles
        for bx in (-34, 30):
            for i, (ox, oy) in enumerate(((-12, 0), (0, 0), (12, 0), (-6, 14), (6, 14), (-12, 14), (12, 14), (0, 28), (-6, 40), (6, 28))):
                dx = bx + ox + sway * 10; dy = 30 + oy
                r = 6
                d.ellipse([(cx + dx - r) * S, (cy + dy - r * 1.3) * S, (cx + dx + r) * S, (cy + dy + r * 1.3) * S], fill=(222, 170, 92, int(a * datiles)))
            g.ellipse([cx + bx - 40, cy + 10, cx + bx + 40, cy + 90], fill=(250, 210, 120, int(70 * datiles * alpha / 255)))
    if luz > 0: g.ellipse([cx - 260, cy - 140, cx + 260, cy + 180], fill=(90, 235, 228, int(70 * luz)))
    return cx, cy

def datil(d, g, x, y, ang=0.0, alpha=255, r=8, brillo=1.0):
    """Dátil fresco (dorado), girado ang rad, con un brillo cálido."""
    if alpha <= 0: return
    pts = [(x + math.cos(ang) * r * 1.35 * math.cos(u) - math.sin(ang) * r * math.sin(u), y + math.sin(ang) * r * 1.35 * math.cos(u) + math.cos(ang) * r * math.sin(u)) for u in [i * math.pi / 8 for i in range(16)]]
    d.polygon([(p * S, q * S) for p, q in pts], fill=(226, 172, 92, int(alpha)), outline=(255, 230, 170, int(alpha * 0.8)))
    g.ellipse([x - 24, y - 24, x + 24, y + 24], fill=(250, 215, 130, int(80 * brillo * alpha / 255)))

def arroyo_luz(d, g, x0, x1, y, k, t, ancho=26, alpha=255, col=(130, 245, 238), seed=4):
    """Arroyo de luz que corre de x0 a x1 a la altura y (bajo tierra o sobre el suelo). k 0..1: cuánto ha avanzado la cabeza."""
    if k <= 0 or alpha <= 0: return
    xe = lerp(x0, x1, k); n = max(2, int(abs(xe - x0) / 14)); a = int(alpha)
    top, bot = [], []
    for i in range(n + 1):
        u = i / n; xx = lerp(x0, xe, u)
        ww = ancho * (0.55 + 0.45 * math.sin(math.pi * min(1, u * 1.3))) * (0.3 + 0.7 * min(1, (1 - u) * 6 + 0.2))
        yy = y + 8 * math.sin(xx * 0.018 + t * 2.2)
        top.append((xx * S, (yy - ww / 2) * S)); bot.append((xx * S, (yy + ww / 2) * S))
    d.polygon(top + bot[::-1], fill=col + (int(a * 0.55),))
    d.line(top, fill=(225, 255, 250, int(a * 0.9)), width=int(2.5 * S), joint="curve")
    rnd = random.Random(seed)
    for i in range(int(n * 0.6)):                                             # brillos que corren con el agua
        ph = rnd.random(); u = (ph + t * 0.35 * (1 if x1 > x0 else 1)) % 1
        xx = lerp(x0, xe, u); yy = y + 8 * math.sin(xx * 0.018 + t * 2.2) + rnd.uniform(-ancho * 0.25, ancho * 0.25)
        rr = rnd.uniform(2, 4)
        d.ellipse([(xx - rr * 2) * S, (yy - rr) * S, (xx + rr * 2) * S, (yy + rr) * S], fill=(235, 255, 252, int(a * 0.9)))
    g.line([(lerp(x0, xe, i / 8), y) for i in range(9)], fill=(90, 235, 228, int(110 * alpha / 255)), width=int(ancho * 2.4))

# ---------------- 26 dic 2026: tres suras ×3 · perro de la cueva ----------------
def tres_veces(d, g, x, y, n, t, size=30, col=(150, 245, 238)):
    """Contador de tres puntos «×1 ×2 ×3»: n 0..3 (fraccionario) enciende cada punto con un pulso de luz."""
    if n <= 0: return
    for i in range(3):
        k = max(0.0, min(1.0, n - i)); px = x + (i - 1) * 74
        d.ellipse([(px - 13) * S, (y - 13) * S, (px + 13) * S, (y + 13) * S], outline=col + (int(120 + 120 * min(1, n)),), width=int(3 * S))
        if k > 0:
            r = 9 + 5 * max(0, 1 - abs(n - i - 0.5) * 2)
            d.ellipse([(px - r) * S, (y - r) * S, (px + r) * S, (y + r) * S], fill=col + (int(255 * k),))
            g.ellipse([px - 34, y - 34, px + 34, y + 34], fill=col + (int(70 * k),))
    if n >= 0.2: spaced(d, "×" + str(min(3, max(1, int(math.ceil(n - 0.001))))), x, y - 46, size, 230 * min(1, n * 2), track=0.2, col=col)

def montana_cueva(d, g, x0, x1, pico, t, luz=0.0, boca=(560, 640), camara=(640, 1010, 230), alpha=255, col=CREAM):
    """Montaña de líneas (de x0 a x1, cima en pico=(x, y)) cortada por dentro: se ve una cueva (camara=(xa, xb, alto)) con
    la boca abierta a la izquierda (boca=(xa, xb)). luz 0..1 llena la cueva de una calma turquesa (misericordia)."""
    a = int(alpha); c = col + (a,); px, py = pico
    pts = [(x0, GY)]
    for i in range(1, 30):
        u = i / 30; xx = lerp(x0, x1, u)
        if xx < px: yy = lerp(GY, py, ((xx - x0) / (px - x0)) ** 0.8)
        else: yy = lerp(py, GY - 330, ((xx - px) / (x1 - px)) ** 1.2)
        yy += 9 * math.sin(xx / 37) + 5 * math.sin(xx / 13)
        pts.append((xx, yy))
    pts.append((x1, GY - 330)); pts.append((x1, GY))
    d.polygon([(p[0] * S, p[1] * S) for p in pts], fill=(20, 24, 33, a))
    d.line([(p[0] * S, p[1] * S) for p in pts[:-1]], fill=c, width=int(6 * S), joint="curve")
    xa, xb, h = camara; ba, bb = boca
    # la cueva: bóveda irregular cortada en la roca
    cv = [(ba, GY)]
    for i in range(0, 25):
        u = i / 24; xx = lerp(ba + 10, xb, u)
        yy = GY - (h * 0.62 if xx < xa else h) * math.sin(math.pi * min(1, (xx - ba) / (xb - ba)) ** 0.85) ** 0.6 + 6 * math.sin(xx / 21)
        cv.append((xx, yy))
    cv.append((xb, GY))
    d.polygon([(p[0] * S, p[1] * S) for p in cv], fill=(10, 13, 19, a))
    d.line([(p[0] * S, p[1] * S) for p in cv], fill=(150, 150, 150, int(a * 0.75)), width=int(4 * S), joint="curve")
    if luz > 0:
        g.ellipse([xa - 40, GY - h - 20, xb + 10, GY + 40], fill=(90, 235, 228, int(80 * luz)))
        for i in range(14):                                       # motas de calma que flotan en la cueva
            ph = (t * 0.12 + i / 14) % 1; mx = lerp(xa + 20, xb - 30, (i * 0.618) % 1) + 8 * math.sin(t + i)
            my = GY - 20 - ph * (h - 40); r = 3 + 2 * math.sin(t * 2 + i)
            d.ellipse([(mx - r) * S, (my - r) * S, (mx + r) * S, (my + r) * S], fill=(190, 255, 250, int(200 * luz * math.sin(math.pi * ph))))

def ciudad_epoca(d, g, x0, x1, era, t, alpha=255, col=CREAM):
    """Ciudad que cambia con los siglos (timelapse). era 0: casitas con ventanas encendidas; 1: ruinas; 2: ciudad nueva con
    cúpulas y torres. Valores intermedios funden una época en la siguiente (las paredes bajan y suben)."""
    def peso(e): return max(0.0, 1 - abs(era - e))
    w = x1 - x0
    k0, k1, k2 = peso(0), peso(1), peso(2)
    if k0 > 0:                                                    # casitas
        for i, (u, ww, hh) in enumerate(((0.02, 0.26, 150), (0.34, 0.3, 200), (0.70, 0.27, 130))):
            a = int(alpha * k0); xa = x0 + u * w; xb = xa + ww * w; top = GY - hh * (0.4 + 0.6 * k0)
            c = col + (a,)
            d.line([(xa * S, GY * S), (xa * S, top * S), (xb * S, top * S), (xb * S, GY * S)], fill=c, width=int(5 * S), joint="curve")
            d.line([((xa - 12) * S, top * S), (((xa + xb) / 2) * S, (top - 55 * k0) * S), ((xb + 12) * S, top * S)], fill=c, width=int(5 * S), joint="curve")
            wx = (xa + xb) / 2; wy = top + 45
            d.rectangle([(wx - 18) * S, (wy - 18) * S, (wx + 18) * S, (wy + 18) * S], fill=(250, 215, 140, int(a * 0.85)))
            g.ellipse([wx - 50, wy - 50, wx + 50, wy + 50], fill=(250, 210, 130, int(60 * k0)))
    if k1 > 0:                                                    # ruinas: muros rotos y piedras
        a = int(alpha * k1); c = (170, 168, 172, a)
        for i, (u, hh) in enumerate(((0.05, 90), (0.2, 50), (0.4, 120), (0.55, 40), (0.75, 80), (0.9, 30))):
            xx = x0 + u * w; top = GY - hh * k1
            d.line([(xx * S, GY * S), (xx * S, top * S), ((xx + 28) * S, (top + 18) * S)], fill=c, width=int(5 * S), joint="curve")
        for i in range(7):
            xx = x0 + (i * 0.137 + 0.03) * w; piedra(d, xx, GY - 10, r=12 + 4 * (i % 3), alpha=a, rot=i)
    if k2 > 0:                                                    # ciudad nueva: torres y cúpulas
        a = int(alpha * k2); c = col + (a,)
        for i, (u, ww, hh, cup) in enumerate(((0.0, 0.18, 260, False), (0.22, 0.30, 170, True), (0.56, 0.14, 330, False), (0.74, 0.24, 200, True))):
            xa = x0 + u * w; xb = xa + ww * w; top = GY - hh * (0.3 + 0.7 * k2)
            d.line([(xa * S, GY * S), (xa * S, top * S), (xb * S, top * S), (xb * S, GY * S)], fill=c, width=int(5 * S), joint="curve")
            if cup:
                r = (xb - xa) / 2
                d.arc([xa * S, (top - r) * S, xb * S, (top + r) * S], 180, 360, fill=c, width=int(5 * S))
            for j in range(int(hh / 70)):
                wy = top + 30 + j * 60
                if wy > GY - 30: break
                on = (math.sin(t * 1.7 + i * 3 + j * 1.3) > -0.2)
                d.rectangle([((xa + xb) / 2 - 12) * S, (wy - 12) * S, ((xa + xb) / 2 + 12) * S, (wy + 12) * S],
                            fill=(250, 215, 140, int(a * (0.85 if on else 0.15))))

# ---------------- piezas del 27 dic 2026 (estrella fugaz, sombras que suben a escuchar el cielo, mentiras que caen; calendario y rueda del tiempo) ----------------
SOMBRA_C = (104, 94, 128)
GRIS_M = (150, 144, 160)
def estrella_fugaz(d, g, x0, y0, x1, y1, u, cola=0.38, r=9, col=(225, 255, 250), alpha=255):
    """Estrella fugaz que cruza de (x0, y0) a (x1, y1) (u 0..1) con estela que se apaga."""
    if u <= 0 or u >= 1.08 or alpha <= 0: return
    uh = min(u, 1.0); hx, hy = lerp(x0, x1, uh), lerp(y0, y1, uh)
    ut = max(0.0, u - cola); tx, ty = lerp(x0, x1, ut), lerp(y0, y1, ut)
    fade = alpha * (1 - seg(u, 0.92, 1.08))
    for j in range(12):
        a0, a1 = j / 12, (j + 1) / 12
        p0 = (lerp(tx, hx, a0), lerp(ty, hy, a0)); p1 = (lerp(tx, hx, a1), lerp(ty, hy, a1))
        d.line([(p0[0] * S, p0[1] * S), (p1[0] * S, p1[1] * S)], fill=col + (int(fade * a1 * 0.9),), width=int((1 + 5 * a1) * S))
    d.ellipse([(hx - r) * S, (hy - r) * S, (hx + r) * S, (hy + r) * S], fill=col + (int(fade),))
    g.ellipse([hx - 40, hy - 40, hx + 40, hy + 40], fill=(120, 245, 238, int(170 * fade / 255)))

def sombra_cielo(d, x, y, k, alpha, t, estira=0.0, seed=0, col=SOMBRA_C):
    """Sombra pequeña que sube por el cielo para escuchar (pies en y). estira 0..1 alarga el cuello hacia arriba (escucha)."""
    if alpha <= 0 or k <= 0: return
    a = int(alpha); rnd = random.Random(seed)
    for bx, by, rx, ry in [(0, -50, 46, 52), (-4, -120, 38, 50), (-6, -180 - 40 * estira, 28, 30 + 12 * estira)]:
        jx = 3 * math.sin(t * 3 + by + seed); jy = 3 * math.cos(t * 2.3 + bx + seed)
        d.ellipse([(x + (bx + jx - rx) * k) * S, (y + (by + jy - ry) * k) * S, (x + (bx + jx + rx) * k) * S, (y + (by + jy + ry) * k) * S], fill=col + (a,))
    for i in range(5):                                       # jirones de humo que cuelgan
        ph = (t * 0.6 + i / 5 + seed * 0.13) % 1
        px = x + (rnd.uniform(-30, 30) + 8 * math.sin(t * 2 + i)) * k; py = y + (10 + ph * 70) * k
        r = (12 - 6 * ph) * k
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=col + (int(a * 0.6 * (1 - ph)),))

def mentiras_caen(d, g, x0, y0, x1, y1, u, t, n=14, seed=5, col=GRIS_M, verdad=(150, 245, 238)):
    """Un punto de luz (lo que se robó) cae rodeado de muchos puntos grises (mentiras) hasta (x1, y1). u 0..1."""
    if u <= 0 or u >= 1.15: return
    rnd = random.Random(seed); uu = min(1.0, u); fade = 1 - seg(u, 1.0, 1.15)
    cx, cy = lerp(x0, x1, uu), lerp(y0, y1, uu) - 60 * math.sin(math.pi * uu)
    spread = 70 * (0.3 + 0.7 * min(1, uu * 2)) * (1 - 0.6 * seg(uu, 0.7, 1.0))
    for i in range(n):
        ang = rnd.uniform(0, 6.28) + t * 0.8; rr = rnd.uniform(0.35, 1.0) * spread
        px, py = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.8; r = rnd.uniform(6, 10)
        d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S], fill=col + (int(230 * fade),))
    d.ellipse([(cx - 7) * S, (cy - 7) * S, (cx + 7) * S, (cy + 7) * S], fill=verdad + (int(255 * fade),))
    g.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=verdad + (int(110 * fade),))

def calendario(d, g, x, y, txt, alpha=255, w=176, h=146, col=CREAM, fondo=(20, 26, 36), brillo=0.0, flip=0.0, txt2=None, size=46):
    """Hoja de calendario de pared con anillas y un año grande. flip 0..1: la hoja se levanta y aparece txt2 debajo."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,)
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    if brillo > 0: g.rounded_rectangle([x0 - 30, y0 - 30, x1 + 30, y1 + 30], radius=30, fill=(120, 245, 238, int(150 * brillo * alpha / 255)))
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=int(12 * S), fill=fondo + (a,), outline=c, width=int(4 * S))
    d.rectangle([(x0 + 3) * S, (y0 + 3) * S, (x1 - 3) * S, (y0 + 34) * S], fill=(70, 84, 98, a))
    for rx in (x0 + 40, x1 - 40):
        d.rounded_rectangle([(rx - 6) * S, (y0 - 20) * S, (rx + 6) * S, (y0 + 12) * S], radius=int(6 * S), fill=c)
    top = txt2 if (txt2 and flip > 0.5) else txt
    col_t = tuple(int(lerp(p, q, brillo)) for p, q in zip(CREAM, (170, 250, 242)))
    if flip <= 0 or flip >= 1:
        spaced(d, top, x, y + 18, size, a, track=0.12, col=col_t)
    else:                                                  # la hoja sube y se dobla
        k = abs(math.cos(math.pi * flip))
        hh = (h - 40) * k
        if flip < 0.5:
            d.rectangle([(x0 + 6) * S, (y1 - 6 - hh) * S, (x1 - 6) * S, (y1 - 6) * S], fill=(40, 48, 60, a))
        else:
            spaced(d, txt2, x, y + 18, size, a * (flip - 0.5) * 2, track=0.12, col=col_t)

def rueda_tiempo(d, g, x, y, r, ang, k, t, alpha=255, col=(130, 240, 232)):
    """Rueda del tiempo: un anillo de luz con el sol y la luna en lados opuestos que giran (ang en radianes; 0 = sol arriba)."""
    if k <= 0 or alpha <= 0: return
    a = int(alpha * k); rr = r * (0.6 + 0.4 * k)
    d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], outline=col + (a,), width=int(4 * S))
    for i in range(12):                                     # marcas de las horas
        q = i / 12 * 2 * math.pi + ang * 0.0
        r0, r1 = rr - 12, rr + 2
        d.line([((x + r0 * math.sin(q)) * S, (y - r0 * math.cos(q)) * S), ((x + r1 * math.sin(q)) * S, (y - r1 * math.cos(q)) * S)], fill=col + (int(a * 0.7),), width=int(3 * S))
    for j in range(3):                                      # flechas que giran
        q0 = ang + j * 2 * math.pi / 3 + 0.4
        pts = [((x + (rr + 26) * math.sin(q0 + u * 0.7)) * S, (y - (rr + 26) * math.cos(q0 + u * 0.7)) * S) for u in [i / 8 for i in range(9)]]
        d.line(pts, fill=col + (int(a * 0.55),), width=int(3 * S))
        q1 = q0 + 0.7; hx, hy = x + (rr + 26) * math.sin(q1), y - (rr + 26) * math.cos(q1)
        tx, ty = math.cos(q1), math.sin(q1)
        d.polygon([((hx + 12 * tx) * S, (hy + 12 * ty) * S), ((hx - 8 * math.sin(q1) - 6 * tx) * S, (hy + 8 * math.cos(q1) - 6 * ty) * S),
                   ((hx + 8 * math.sin(q1) - 6 * tx) * S, (hy - 8 * math.cos(q1) - 6 * ty) * S)], fill=col + (int(a * 0.55),))
    sx, sy = x + rr * math.sin(ang), y - rr * math.cos(ang)
    mx, my = x - rr * math.sin(ang), y + rr * math.cos(ang)
    sol_cielo(d, g, sx, sy, 34 * k, k * alpha / 255)
    luna(d, g, mx, my, r=30 * k, alpha=alpha * k)
    g.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(90, 235, 228, int(40 * k * alpha / 255)))

# ---------------- piezas del 28 dic 2026 (nube con lámparas de Usaid, caballo inquieto, anillos de alabanza, burbuja de ruido) ----------------
LEE_MIRA = dict(LEE); LEE_MIRA.update(head=(10, -214), neck=(8, -168))   # sentado ante el atril, levanta la vista
ESCUCHA = dict(P["stand"]); ESCUCHA.update(re=(38, -246), rh=(40, -296), head=(-6, -300))         # de pie, mano en la oreja
QUITA_CASCOS = dict(P["stand"]); QUITA_CASCOS.update(le=(-48, -270), lh=(-40, -330), re=(48, -270), rh=(40, -330))   # se quita los cascos

def lamparita(d, g, x, y, k, t, seed=0, col=GOLD):
    """Lamparita colgante pequeña (farol de 8 lados) que titila; k 0..1."""
    if k <= 0: return
    a = int(255 * k); fl = 0.75 + 0.25 * math.sin(t * 5 + seed * 1.7)
    body = [(x - 11, y - 14), (x + 11, y - 14), (x + 15, y), (x + 11, y + 14), (x - 11, y + 14), (x - 15, y)]
    d.polygon([(p * S, q * S) for p, q in body], fill=col + (int(a * fl),), outline=CREAM + (a,), width=int(2 * S))
    d.polygon([((x - 8) * S, (y - 14) * S), ((x + 8) * S, (y - 14) * S), (x * S, (y - 24) * S)], fill=CREAM + (a,))
    d.polygon([((x - 7) * S, (y + 14) * S), ((x + 7) * S, (y + 14) * S), (x * S, (y + 22) * S)], fill=CREAM + (a,))
    g.ellipse([x - 46, y - 46, x + 46, y + 46], fill=(250, 225, 160, int(150 * k * fl)))

def nube_lamparas(d, g, cx, cy, alpha, t, n=7, ancho=1.0, hilos=1.0, suben=0.0, seed=4):
    """Nube clara con lamparitas colgando de hilos (como la vio Usaid). suben 0..1: las lámparas se sueltan y suben como estrellas."""
    if alpha <= 0 and suben <= 0: return
    rnd = random.Random(seed); k = alpha / 255
    for bx, by, r in [(-110, 14, 46), (-56, -20, 60), (8, -32, 70), (74, -14, 58), (126, 14, 44), (10, 16, 60)]:
        bx *= ancho; yy = cy + by + 4 * math.sin(t * 0.8 + bx)
        d.ellipse([(cx + bx - r) * S, (yy - r) * S, (cx + bx + r) * S, (yy + r) * S], fill=(228, 236, 234, int(alpha * 0.92)))
    g.ellipse([cx - 210 * ancho, cy - 120, cx + 210 * ancho, cy + 120], fill=(190, 250, 245, int(110 * k)))
    for i in range(n):
        lx = cx + (-130 + 260 * i / (n - 1)) * ancho + rnd.uniform(-8, 8)
        largo = rnd.uniform(60, 130); sw = 6 * math.sin(t * 1.3 + i)
        ly = cy + 40 + largo
        if suben > 0:                                   # se sueltan y suben (siguen en el cielo aunque la nube se vaya)
            u = seg(suben, i / (n + 3), i / (n + 3) + 0.5)
            tx = rnd.choice([rnd.uniform(70, 420), rnd.uniform(660, 1000)]); ly = lerp(ly, rnd.uniform(235, 295), u); lx = lerp(lx + sw, tx, u)
            if u > 0.85: star8(d, lx, ly, 9, t + i, alpha=int(230 * seg(u, 0.85, 1.0))); g.ellipse([lx - 30, ly - 30, lx + 30, ly + 30], fill=(150, 245, 238, int(90 * seg(u, 0.85, 1.0)))); continue
            lamparita(d, g, lx, ly, max(k, 0.5) * (1 - 0.6 * u), t, seed=i); continue
        d.line([((cx + (-130 + 260 * i / (n - 1)) * ancho) * S, (cy + 40) * S), ((lx + sw) * S, (ly - 22) * S)],
               fill=CREAM + (int(alpha * 0.55 * hilos),), width=int(2 * S))
        lamparita(d, g, lx + sw, ly, k, t, seed=i)

def caballo_inquieto(d, x, t, agit, lado=1, k=0.74, calma=0.0):
    """Caballo que salta y patea cuando agit sube (0..1); calma 0..1 baja la cabeza tranquilo."""
    hop = 18 * agit * abs(math.sin(t * 5.2))
    pata = agit * (0.5 + 0.5 * math.sin(t * 7.0))
    cab = calma * 0.55 - agit * 0.1 * (0.5 + 0.5 * math.sin(t * 6))
    caballo(d, x + lado * 4 * agit * math.sin(t * 9), k=k, t=t, lado=lado, pata=pata, cabeza=max(0, cab), y0=GY - hop)
    if agit > 0.3:                                                 # polvo bajo los cascos
        polvo(d, x - 80, x + 80, agit * 0.3, t, seed=3 + lado)

def anillo_tasbih(d, g, x, y, t, k, rmax=120, n=2, periodo=1.8, fase=0.0, col=(150, 245, 238), ry=1.0, bloqueo=None):
    """Anillos de alabanza que salen de una cosa (piedra, árbol, pájaro, estrella) y se apagan al crecer.
    bloqueo=(bx, by, br): los anillos no se dibujan dentro de esa burbuja (rebotan en el ruido)."""
    if k <= 0: return
    for i in range(n):
        ph = ((t + fase) / periodo + i / n) % 1
        r = 10 + ph * rmax; a = int(230 * k * (1 - ph))
        if a <= 3: continue
        if bloqueo is not None:
            bx, by, br = bloqueo
            if math.hypot(x - bx, y - by) < br + r * 0.6:              # el anillo toca la burbuja: se queda en chispas
                a = int(a * 0.35)
        d.ellipse([(x - r) * S, (y - r * ry) * S, (x + r) * S, (y + r * ry) * S], outline=col + (a,), width=int(3 * S))
        if i == 0:
            for j in range(4):
                ang = j * math.pi / 2 + t * 0.6 + fase
                star8(d, x + r * math.cos(ang), y + r * ry * math.sin(ang), 5, t + j, alpha=a)
    g.ellipse([x - 40, y - 40, x + 40, y + 40], fill=(110, 240, 232, int(90 * k)))

def burbuja_ruido(d, g, x, y, r, k, t, col=(120, 116, 132)):
    """Burbuja gris de ruido alrededor de la cabeza (los cascos a tope): no deja pasar nada."""
    if k <= 0: return
    a = int(200 * k)
    for i in range(3):
        rr = r + 6 * i + 4 * math.sin(t * 6 + i * 2)
        d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], outline=col + (int(a * (1 - 0.28 * i)),), width=int(4 * S))
    rnd = random.Random(7)
    for i in range(10):                                         # garabatos de ruido dentro
        ang = rnd.uniform(0, 6.28) + t * 1.5; rr = rnd.uniform(0.75, 0.95) * r
        px, py = x + rr * math.cos(ang), y + rr * math.sin(ang)
        d.line([((px - 6) * S, (py - 4) * S), ((px + 6) * S, (py + 4) * S)], fill=col + (int(a * 0.8),), width=int(3 * S))


# ---------------- piezas del 29 dic 2026 (gato y agua · eclipse) ----------------

def huella_gato(d, g, x, y, a, k=1.0, col=TEAL_L):
    """Huella de gato (almohadilla + 4 dedos) de luz, vista un poco de frente, justo bajo la línea del suelo."""
    if a <= 0: return
    A = int(a)
    d.ellipse([(x - 11 * k) * S, (y - 6 * k) * S, (x + 11 * k) * S, (y + 8 * k) * S], fill=col + (A,))
    for dx, dy in ((-13, -10), (-5, -14), (5, -14), (13, -10)):
        d.ellipse([(x + dx * k - 4 * k) * S, (y + dy * k - 4 * k) * S, (x + dx * k + 4 * k) * S, (y + dy * k + 4 * k) * S], fill=col + (A,))
    g.ellipse([x - 26, y - 22, x + 26, y + 16], fill=(110, 240, 232, int(0.5 * a)))

def ojos_noche(d, g, x, y, a, t, col=(200, 245, 170)):
    """Dos ojos de gato que brillan en la oscuridad y parpadean."""
    if a <= 0: return
    blink = 1.0 - 0.9 * max(0.0, 1 - abs(((t * 0.45) % 1) - 0.5) * 30)
    for sx in (-20, 20):
        ry = 9 * blink
        d.ellipse([(x + sx - 10) * S, (y - ry) * S, (x + sx + 10) * S, (y + ry) * S], fill=col + (int(a),))
        d.line([((x + sx) * S, (y - ry) * S), ((x + sx) * S, (y + ry) * S)], fill=(20, 24, 20, int(a)), width=int(3 * S))
    g.ellipse([x - 40, y - 22, x + 40, y + 22], fill=(180, 240, 160, int(0.35 * a)))

def gato_trota(d, x, k, t, alpha=255, lado=1, col=CREAM, fondo=(24, 30, 38)):
    """Gato andando a paso suave (cuerpo horizontal, patas que alternan, cola alta)."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,); w = max(3, 8 * k) * S
    X = lambda px: (x + lado * px * k) * S
    Y = lambda py: (GY + py * k) * S
    L = lambda pts, ww=w: d.line([(X(p), Y(q)) for p, q in pts], fill=c, width=int(ww), joint="curve")
    f = math.sin(t * 9)
    box = sorted([X(-44), X(40)]); d.rounded_rectangle([box[0], Y(-74), box[1], Y(-40)], radius=int(17 * k * S), fill=fondo + (a,), outline=c, width=int(w * 0.7))
    for lx, s_ in ((-32, 1), (-22, -1), (24, -1), (34, 1)): L([(lx, -44), (lx + 12 * f * s_, -2)])
    L(spline([(-42, -64), (-64, -86), (-70, -116), (-58, -132)], 6), w * 0.9)
    hx, hy = 52, -92 + 3 * math.sin(t * 9)
    for sx in (-1, 1):
        d.polygon([(X(hx + sx * 19), Y(hy - 8)), (X(hx + sx * 15), Y(hy - 38)), (X(hx + sx * 2), Y(hy - 20))], fill=c)
    x0, x1 = sorted([X(hx - 22), X(hx + 22)]); d.ellipse([x0, Y(hy - 19), x1, Y(hy + 19)], fill=c)

SOL_ECL = (252, 206, 130)

def sol_eclipse(d, g, x, y, r, cov, t, alpha=255, col=SOL_ECL, luna_col=(10, 14, 20), corona_col=(205, 250, 245)):
    """Sol con la luna delante. cov 0..1: 0 la luna fuera (a la derecha), 1 eclipse total (corona + anillo de diamante),
    y de 1 a 2 la luna sigue hacia la izquierda y el sol vuelve."""
    a = int(alpha)
    tot = max(0.0, 1 - abs(cov - 1) / 0.08)                       # cerca del total
    dx = (1 - cov) * 2.15 * r                                      # centro de la luna respecto al sol
    vis = min(1.0, abs(dx) / (2 * r))                              # fracción visible aprox.
    g.ellipse([x - 3.2 * r, y - 3.2 * r, x + 3.2 * r, y + 3.2 * r], fill=(250, 190, 110, int(150 * vis * alpha / 255)))
    if tot > 0:                                                    # corona
        for i in range(14):
            ang = i / 14 * 2 * math.pi + 0.15 * math.sin(t * 0.7 + i)
            L = r * (1.35 + 0.25 * math.sin(i * 2.3 + t))
            d.line([((x + r * 0.95 * math.cos(ang)) * S, (y + r * 0.95 * math.sin(ang)) * S),
                    ((x + L * math.cos(ang)) * S, (y + L * math.sin(ang)) * S)], fill=corona_col + (int(150 * tot),), width=int(5 * S))
        d.ellipse([(x - r * 1.08) * S, (y - r * 1.08) * S, (x + r * 1.08) * S, (y + r * 1.08) * S], outline=corona_col + (int(230 * tot),), width=int(6 * S))
        g.ellipse([x - 2.2 * r, y - 2.2 * r, x + 2.2 * r, y + 2.2 * r], fill=(140, 240, 235, int(160 * tot)))
    mx = x + dx
    # el sol MENOS la luna (la luna solo se ve como silueta negra cuando tapa casi todo)
    from PIL import Image, ImageDraw
    pad = int(r * 1.1 * S); cx0, cy0 = int((x - r) * S) - pad, int((y - r) * S) - pad
    sz = int(2 * r * S) + 2 * pad
    m = Image.new("L", (sz, sz), 0); md = ImageDraw.Draw(m)
    md.ellipse([(x - r) * S - cx0, (y - r) * S - cy0, (x + r) * S - cx0, (y + r) * S - cy0], fill=a)
    md.ellipse([(mx - r * 1.01) * S - cx0, (y - r * 1.01) * S - cy0, (mx + r * 1.01) * S - cx0, (y + r * 1.01) * S - cy0], fill=0)
    lay = Image.new("RGBA", (sz, sz), col + (0,)); lay.putalpha(m)
    d._image.alpha_composite(lay, (cx0, cy0))
    sil = seg(cov, 0.72, 0.95) * (1 - seg(cov, 1.05, 1.3))
    if sil > 0:
        d.ellipse([(mx - r * 1.01) * S, (y - r * 1.01) * S, (mx + r * 1.01) * S, (y + r * 1.01) * S], fill=luna_col + (int(a * sil),))
    if 0.04 < tot < 0.85:                                          # anillo de diamante (un punto de luz al borde)
        ax = x - r * 0.95 * (1 if cov < 1 else -1)
        d.ellipse([(ax - 9) * S, (y - 9) * S, (ax + 9) * S, (y + 9) * S], fill=(255, 255, 245, int(255 * (1 - tot))))
        g.ellipse([ax - 50, y - 50, ax + 50, y + 50], fill=(255, 250, 230, int(200 * (1 - tot))))

INCLINA_RUKU = dict(P["stand"]); INCLINA_RUKU.update(head=(-92, -214), neck=(-70, -206), hip=(0, -130), le=(-50, -150), lh=(-34, -82),
                                           re=(-40, -150), rh=(-22, -84))   # ruku: inclinado, manos en las rodillas (mira a la izquierda)

def ciclo_oracion(u):
    """Pose de oración a lo largo de u (segundos desde que empieza): de pie → ruku → de pie → sujud → sentado... en bucle de 6 s."""
    ph = u % 6.0
    if ph < 1.6: return lerp_pose(P["stand"], REZA, seg(ph, 0, 0.5))
    if ph < 2.8: return lerp_pose(REZA, INCLINA_RUKU, seg(ph, 1.6, 2.1))
    if ph < 3.6: return lerp_pose(INCLINA_RUKU, REZA, seg(ph, 2.8, 3.2))
    if ph < 5.4: return lerp_pose(REZA, a_sujud(1.0, izquierda=True), seg(ph, 3.6, 4.2))
    return lerp_pose(a_sujud(1.0, izquierda=True), P["stand"], seg(ph, 5.4, 6.0))


# ---------------- 30 dic 2026: wudu con agua helada (Muslim 251) y dua por los padres (Corán 17:24) ----------------
HIELO = (200, 232, 245)
MANCHA = (40, 36, 50)
def termometro(d, g, x, y_bot, temp, alpha=255, col=CREAM, h=250):
    """Termómetro de líneas apoyado en el suelo (bulbo en y_bot). temp en °C (-5..10): sube/baja la columna y escribe la cifra."""
    if alpha <= 0: return
    a = int(alpha); c = col + (a,)
    top = y_bot - h; r = 26
    d.rounded_rectangle([(x - 14) * S, top * S, (x + 14) * S, (y_bot - r + 6) * S], radius=14 * S, fill=(22, 28, 36, a), outline=c, width=int(4 * S))
    d.ellipse([(x - r) * S, (y_bot - 2 * r) * S, (x + r) * S, y_bot * S], fill=(22, 28, 36, a), outline=c, width=int(4 * S))
    k = max(0.04, min(1.0, (temp + 5) / 15))
    lvl = (y_bot - r) - k * (h - r - 18)
    fc = (110, 200, 240, a)
    d.ellipse([(x - r + 9) * S, (y_bot - 2 * r + 9) * S, (x + r - 9) * S, (y_bot - 9) * S], fill=fc)
    d.rectangle([(x - 6) * S, lvl * S, (x + 6) * S, (y_bot - r) * S], fill=fc)
    for i in range(6):                                            # marcas
        yy = top + 24 + i * (h - 70) / 5
        d.line([((x + 14) * S, yy * S), ((x + 26) * S, yy * S)], fill=c, width=int(3 * S))
    g.ellipse([x - 40, y_bot - 60, x + 40, y_bot + 10], fill=(110, 200, 240, int(70 * alpha / 255)))
    txt = f"{temp:+.0f} °C".replace("+", "") if temp != 0 else "0 °C"
    spaced(d, txt, x, top - 34, 34, alpha, track=0.18, col=HIELO)
def carambanos(d, x0, x1, y, alpha=255, n=6, largo=34, t=0.0, seed=2, col=HIELO):
    """Carámbanos colgando de un borde horizontal (x0..x1, y), con un brillo que recorre las puntas."""
    if alpha <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        xx = lerp(x0, x1, (i + 0.5) / n) + rnd.uniform(-4, 4); L = largo * rnd.uniform(0.5, 1.1)
        d.polygon([((xx - 6) * S, y * S), ((xx + 6) * S, y * S), (xx * S, (y + L) * S)], fill=col + (int(alpha * 0.9),))
        b = max(0.0, math.sin(t * 2.2 - i * 0.9))
        if b > 0.8: d.ellipse([(xx - 3) * S, (y + L - 5) * S, (xx + 3) * S, (y + L + 1) * S], fill=(255, 255, 255, int(alpha * (b - 0.8) * 5)))
def escarcha(d, t, alpha=255, n=16, seed=9, col=HIELO, x0=40, x1=1040):
    """Cristalitos de hielo (estrellas de 6 brazos) sobre la línea del suelo, que destellan despacio."""
    if alpha <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(x0, x1); y = GY - rnd.uniform(4, 16); r = rnd.uniform(6, 12)
        a = alpha * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 1.6 + i * 1.7)))
        for k in range(3):
            ang = k * math.pi / 3
            d.line([((x - r * math.cos(ang)) * S, (y - r * math.sin(ang)) * S), ((x + r * math.cos(ang)) * S, (y + r * math.sin(ang)) * S)],
                   fill=col + (int(a),), width=int(2.5 * S))
def vaho(d, x, y, t, k, lado=1, periodo=2.2, fase=0.0, col=(225, 232, 240)):
    """Vaho de la respiración: nubecilla que sale de la boca (x, y) hacia el lado y se deshace. k 0..1 intensidad."""
    if k <= 0: return
    ph = ((t + fase) % periodo) / periodo
    if ph > 0.6: return
    u = ph / 0.6
    for j in range(3):
        rr = (8 + 10 * u) * (1 - 0.2 * j); xx = x + lado * (14 + 46 * u + 12 * j); yy = y - 8 * u - 5 * j
        d.ellipse([(xx - rr) * S, (yy - rr) * S, (xx + rr) * S, (yy + rr) * S], fill=col + (int(110 * k * (1 - u)),))
MANCHAS = [("neck", "hip", 0.35, 6), ("neck", "hip", 0.7, -5), ("le", "lh", 0.5, 4), ("re", "rh", 0.45, -4),
           ("hip", "lk", 0.5, 5), ("hip", "rk", 0.55, -5), ("neck", "le", 0.6, 0), ("lk", "lf", 0.5, 3)]
def manchas_cuerpo(d, x, p, quedan, y0=GY, col=MANCHA, alpha=255, r=7):
    """Manchas oscuras pegadas al cuerpo de una figura (las faltas). quedan: lista de 0..1 por mancha (1 = entera)."""
    for (a, b, u, off), q in zip(MANCHAS, quedan):
        if q <= 0: continue
        px = x + lerp(p[a][0], p[b][0], u) + off * 0.4; py = y0 + lerp(p[a][1], p[b][1], u)
        rr = r * (0.4 + 0.6 * q)
        d.ellipse([(px - rr) * S, (py - rr) * S, (px + rr) * S, (py + rr) * S], fill=col + (int(alpha * q),))
def mancha_cae(d, x, y, u, col=MANCHA, r=8):
    """Una mancha que se suelta en (x, y), cae al suelo y se hunde en la tierra hasta desaparecer (u 0..1)."""
    if u <= 0 or u >= 1: return
    yy = y + (GY + 140 - y) * (u ** 1.6); a = 255 * (1 - seg(u, 0.7, 1.0))
    rr = r * (1 - 0.5 * u)
    d.ellipse([(x - rr) * S, (yy - rr) * S, (x + rr) * S, (yy + rr) * S], fill=col + (int(a),))
def pedestal_grados(d, g, x, n, k, ancho=190, alto=42, col=(130, 240, 232)):
    """Escalones de luz apilados bajo una figura (los grados que le elevan). k 0..1 cuántos (de n). Devuelve la altura actual."""
    h = 0.0
    for i in range(n):
        q = max(0.0, min(1.0, k * n - i))
        if q <= 0: break
        hh = alto * q; y1 = GY - h; y0 = y1 - hh
        if hh < 8: break
        w = ancho * (1 - 0.08 * i)
        d.rounded_rectangle([(x - w / 2) * S, y0 * S, (x + w / 2) * S, (y1 - 3) * S], radius=6 * S, fill=(20, 60, 66, int(235 * q)), outline=col + (int(255 * q),), width=int(4 * S))
        g.rectangle([x - w / 2, y0 - 10, x + w / 2, y1 + 6], fill=col + (int(90 * q),))
        h += hh
    return h
FROTA = dict(P["stand"]); FROTA.update(head=(30, -282), neck=(20, -248), hip=(-6, -128), le=(40, -196), lh=(96, -196), re=(30, -206), rh=(78, -214))  # se frota el antebrazo sobre el lavabo
MOJA = dict(P["stand"]); MOJA.update(head=(22, -290), neck=(14, -254), re=(52, -214), rh=(104, -206))   # alarga una mano y moja la punta de los dedos
ACUNA = dict(P["stand"]); ACUNA.update(head=(8, -296), le=(-6, -204), lh=(40, -190), re=(30, -206), rh=(70, -214))   # acuna un bebé delante (en x+52, GY-205)
ANCIANO = dict(P["stand"]); ANCIANO.update(head=(30, -258), neck=(22, -224), hip=(0, -120), le=(10, -176), lh=(24, -126), re=(44, -178), rh=(60, -132),
                                           lk=(-6, -58), rk=(16, -58))                                         # muy encorvado (mano derecha en el bastón)
DA_MANO = dict(P["stand"]); DA_MANO.update(re=(36, -200), rh=(70, -160))                                     # hijo: alarga la mano derecha hacia abajo
TOMA_MANO = dict(MAYOR); TOMA_MANO.update(le=(-30, -196), lh=(-64, -160))                                   # padre (mira a la izquierda en espejo)
SOSTIENE = dict(P["stand"]); SOSTIENE.update(head=(10, -294), re=(44, -212), rh=(96, -226), le=(30, -196), lh=(70, -170))  # sostiene al mayor (brazo por la espalda)
def bebe_brazos(d, g, x, y, t, alpha=255, lado=1, col=CREAM):
    """Bebé envuelto en una mantita, tumbado en brazos (centro x, y). lado 1: cabeza a la derecha. Respira y se mece."""
    if alpha <= 0: return
    a = int(alpha); yy = y + 2 * math.sin(t * 2.2)
    d.rounded_rectangle([(x - 40) * S, (yy - 17) * S, (x + 26) * S, (yy + 17) * S], radius=17 * S, fill=(70, 84, 98, a), outline=col + (a,), width=int(4 * S))
    hx = x + 30 * lado if lado > 0 else x - 44
    if lado < 0:
        d.rounded_rectangle([(x - 26) * S, (yy - 17) * S, (x + 40) * S, (yy + 17) * S], radius=17 * S, fill=(70, 84, 98, a), outline=col + (a,), width=int(4 * S))
        hx = x - 34
    d.ellipse([(hx - 20) * S, (yy - 24) * S, (hx + 20) * S, (yy + 16) * S], fill=col + (a,))
    g.ellipse([x - 70, yy - 60, x + 70, yy + 60], fill=(250, 220, 170, int(60 * alpha / 255)))
def brazos_luz(d, g, x, k, t, alpha=255, col=(140, 245, 238), y_top=GY - 330):
    """Dos brazos de luz que bajan del cielo y acunan a una figura en x (como se acuna a un bebé). k 0..1."""
    if k <= 0 or alpha <= 0: return
    a = int(alpha * min(1, k * 2)); res = 0.9 + 0.1 * math.sin(t * 2)
    for lado in (-1, 1):
        pts = []
        for i in range(19):
            u = i / 18 * k                                     # de arriba (hombro de luz) hacia abajo, rodeándole
            th_ = math.radians(-35 + 125 * u)                  # cuna: bajan por los lados y se cierran por debajo
            px = x + lado * 105 * res * math.cos(th_); py = GY - 150 + 150 * math.sin(th_)
            pts.append((px, py))
        d.line([(p[0] * S, p[1] * S) for p in pts], fill=col + (a,), width=int(10 * S), joint="curve")
        if len(pts) > 1:
            ex, ey = pts[-1]; d.ellipse([(ex - 10) * S, (ey - 10) * S, (ex + 10) * S, (ey + 10) * S], fill=col + (a,))
        for p in pts[::3]: g.ellipse([p[0] - 34, p[1] - 34, p[0] + 34, p[1] + 34], fill=col + (int(80 * a / 255),))
    g.ellipse([x - 170, GY - 360, x + 170, GY + 20], fill=(80, 230, 225, int(70 * k * alpha / 255)))
def recuerdo_acuna(d, g, x, y, k, t, r=78, alpha=255, col=(150, 245, 238)):
    """Recuerdo en una burbuja de luz: un padre pequeñito acunando a su bebé. k 0..1 aparece."""
    if k <= 0 or alpha <= 0: return
    a = int(alpha * k); rr = r * (0.5 + 0.5 * k)
    d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=(16, 46, 54, a), outline=col + (a,), width=int(5 * S))
    g.ellipse([x - rr - 30, y - rr - 30, x + rr + 30, y + rr + 30], fill=col + (int(70 * a / 255),))
    kk = 0.36 * rr / r; base_y = y + rr * 0.72
    mini_figure(d, x - 10, ACUNA, k=kk, col=col, alpha=a, y0=base_y)
    bx, by = x - 10 + 52 * kk, base_y - 205 * kk
    d.rounded_rectangle([(bx - 20) * S, (by - 9) * S, (bx + 12) * S, (by + 9) * S], radius=9 * S, fill=col + (a,))
    d.ellipse([(bx + 10) * S, (by - 12) * S, (bx + 26) * S, (by + 4) * S], fill=col + (a,))


# ---------------- 31 dic 2026: gallo y Fajr (Abu Dawud 5101) y cielo de noche (Bujari 4569, Corán 3:190) ----------------
TEAL_L2 = (150, 245, 238)
GRIS_C = (118, 116, 128)

def amaneceres(d, g, cx, cy, n_on, lit=1.0, t=0.0, gris=False, cols=6, filas=5, sep=44, r=13, alpha=255, col=TEAL_L2):
    """Calendario de amaneceres bajo el suelo: filas x cols soles pequeños (uno por día). n_on (float) = días ya pasados.
    gris=False: los días pasados se encienden como soles turquesa con rayitos; gris=True: se quedan como círculos grises vacíos."""
    if alpha <= 0: return
    a = int(alpha); x0 = cx - (cols - 1) * sep / 2; y0 = cy - (filas - 1) * sep / 2
    for i in range(cols * filas):
        x = x0 + (i % cols) * sep; y = y0 + (i // cols) * sep
        on = max(0.0, min(1.0, n_on - i))
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], outline=(70, 72, 84, int(a * 0.7)), width=int(2 * S))
        if on <= 0: continue
        if gris:
            d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(40, 40, 50, int(a * on)), outline=GRIS_C + (int(a * on),), width=int(3 * S))
        else:
            rr = r * (0.6 + 0.4 * on) * (1 + 0.08 * math.sin(t * 3 + i))
            d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=col + (int(a * on),))
            for j in range(8):
                an = j * math.pi / 4 + t * 0.4
                d.line([((x + (rr + 3) * math.cos(an)) * S, (y + (rr + 3) * math.sin(an)) * S),
                        ((x + (rr + 8) * math.cos(an)) * S, (y + (rr + 8) * math.sin(an)) * S)], fill=col + (int(a * on * 0.8),), width=int(2 * S))
            g.ellipse([x - 30, y - 30, x + 30, y + 30], fill=(90, 235, 228, int(90 * on * lit * alpha / 255)))

def ondas_viajan(d, g, x0, y0, x1, y1, t, k, col=CREAM, n=3, alpha=220, rebota=0.0, periodo=1.3, glow=False):
    """Arcos de sonido que viajan de (x0, y0) a (x1, y1). rebota 0..1: se paran antes de llegar y se apagan (no llegan)."""
    if k <= 0: return
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for i in range(n):
        u = ((t / periodo) + i / n) % 1
        lim = 1 - 0.45 * rebota
        if u > lim: continue
        x = lerp(x0, x1, u); y = lerp(y0, y1, u) - 60 * math.sin(math.pi * u)
        r = 22 + 18 * u
        fade = (1 - seg(u, lim - 0.15, lim)) if rebota > 0 else (1 - seg(u, 0.85, 1.0))
        a = int(alpha * k * min(1, u * 6) * fade)
        d.arc([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], ang - 50, ang + 50, fill=col + (a,), width=int(5 * S))
        if glow: g.ellipse([x - 40, y - 40, x + 40, y + 40], fill=(90, 235, 228, int(60 * a / 255)))

def almohada_cabeza(d, hx, hy, k, t, alpha=255, col=CREAM, fondo=(52, 60, 74)):
    """Almohada apretada sobre la cabeza de alguien tumbado (cabeza en hx, hy). k 0..1 baja desde arriba."""
    if k <= 0: return
    a = int(alpha); y = lerp(hy - 90, hy - 6, k) + 1.5 * math.sin(t * 9) * k
    d.rounded_rectangle([(hx - 46) * S, (y - 20) * S, (hx + 46) * S, (y + 18) * S], radius=int(16 * S), fill=fondo + (a,), outline=col + (a,), width=int(3 * S))
    for sx in (-1, 1):                                    # la mano que la aprieta
        d.ellipse([(hx + sx * 40 - 9) * S, (y - 30) * S, (hx + sx * 40 + 9) * S, (y - 12) * S], fill=col + (int(a * k),))

def constelacion(d, g, pts, k, t, alpha=255, col=TEAL_L2, brillo=0.0):
    """Estrellas que se encienden y se unen con líneas de luz (k 0..1 dibuja de la primera a la última)."""
    if k <= 0 or alpha <= 0: return
    n = len(pts) - 1; a = int(alpha)
    for i in range(n):
        u = max(0.0, min(1.0, k * n - i))
        if u <= 0: break
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        d.line([(x0 * S, y0 * S), (lerp(x0, x1, u) * S, lerp(y0, y1, u) * S)], fill=col + (int(a * 0.75),), width=int(3 * S))
    for i, (x, y) in enumerate(pts):
        on = max(0.0, min(1.0, k * n - i + 1))
        if on <= 0: continue
        r = (6 + 2 * math.sin(t * 3 + i * 1.7)) * on
        d.polygon([((x - r * 2.2) * S, y * S), (x * S, (y - r * 0.5) * S), ((x + r * 2.2) * S, y * S), (x * S, (y + r * 0.5) * S)], fill=(235, 255, 250, int(a * on)))
        d.polygon([(x * S, (y - r * 2.2) * S), ((x + r * 0.5) * S, y * S), (x * S, (y + r * 2.2) * S), ((x - r * 0.5) * S, y * S)], fill=(235, 255, 250, int(a * on)))
        g.ellipse([x - 26 - 20 * brillo, y - 26 - 20 * brillo, x + 26 + 20 * brillo, y + 26 + 20 * brillo], fill=(90, 235, 228, int((90 + 80 * brillo) * on * a / 255)))

def tarjeta(d, x, y, w=58, h=78, alpha=255, col=GRIS_C, fondo=(36, 38, 48)):
    """Tarjeta de vídeo (rectángulo con triángulo de play y dos líneas)."""
    if alpha <= 0: return
    a = int(alpha)
    d.rounded_rectangle([(x - w / 2) * S, (y - h / 2) * S, (x + w / 2) * S, (y + h / 2) * S], radius=int(7 * S), fill=fondo + (a,), outline=col + (a,), width=int(3 * S))
    d.polygon([((x - 8) * S, (y - 20) * S), ((x - 8) * S, (y - 2) * S), ((x + 9) * S, (y - 11) * S)], fill=col + (a,))
    for j, ww in enumerate((0.6, 0.4)):
        d.line([((x - w * ww / 2) * S, (y + 14 + 12 * j) * S), ((x + w * ww / 2) * S, (y + 14 + 12 * j) * S)], fill=col + (int(a * 0.8),), width=int(3 * S))

def tarjetas_scroll(d, x, y0, t, k, vel=1.0, alpha=255, seed=3):
    """Vídeos que suben de la pantalla del móvil uno tras otro y se desvanecen (scroll infinito). vel = rapidez."""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(4):
        u = ((t * 0.7 * vel) + i / 4) % 1
        xx = x + 26 * math.sin(i * 2.1 + rnd.random()) * u
        tarjeta(d, xx, y0 - 30 - 230 * u, w=46 + 14 * u, h=62 + 18 * u, alpha=alpha * k * min(1, u * 5) * (1 - u))
