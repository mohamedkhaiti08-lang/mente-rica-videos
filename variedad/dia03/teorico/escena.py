# Teórico B día 3: "Cámara de salpicadero: ¿qué va a pasar?" (balón entre coches aparcados).
# Calle residencial de un sentido, mañana fría de invierno, árboles sin hojas. Blender Cycles, 60 fps.
# Uso: python3 escena.py OUT ini fin   |   python3 escena.py OUT --sueltos f1 f2 ...
# Tiempo de grabación tau = f/60 (0..11.7 s). El coche de la cámara frena al ver el balón y el niño cruza con el coche ya parado.
import bpy, math, random, sys, os, time, mathutils
import mathutils.noise as mn
OUT = sys.argv[1]; args = sys.argv[2:]; os.makedirs(OUT, exist_ok=True)
FPS = 60; NF = 705
rng = random.Random(2027)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = FPS; COL = sc.collection

def mesh_from_op(op, **kw):
    op(**kw); o = bpy.context.active_object; m = o.data; bpy.data.objects.remove(o); return m
CUBE = bpy.data.meshes.new("cubo")
CUBE.from_pydata([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)], [],
                 [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); CUBE.update()
ICO = mesh_from_op(bpy.ops.mesh.primitive_ico_sphere_add, subdivisions=1, radius=1)
def hexc(h, a=1.0):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)
def obj(mesh, c, s, col, parent=None, rot=None, mt=None):
    o = bpy.data.objects.new("o", mesh); COL.objects.link(o)
    o.location, o.scale = c, s
    o.color = hexc(col) if isinstance(col, str) else col
    if rot: o.rotation_euler = rot
    if parent: o.parent = parent
    if mt: o['mt'] = mt
    return o
def box(c, s, col, parent=None, rot=None, mt=None): return obj(CUBE, c, s, col, parent, rot, mt)
def text(t, c, size, col, rot=(0, 0, 0), parent=None):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = t; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.01
    o = bpy.data.objects.new("t", cu); COL.objects.link(o); o.location, o.rotation_euler, o.color = c, rot, hexc(col)
    if parent: o.parent = parent
    return o

# modelo de coche del día 1 (piezas redondeadas con subdivisión)
S = open('/home/claude/mente-rica-videos/variedad/dia01/hd_stop.py').read()
exec(S.split("COCHE='''")[1].split("'''")[0])
BEV = {}
def bevm(sx, sy, sz, b):
    k = (sx, sy, sz, b)
    if k not in BEV: BEV[k] = bev(sx, sy, sz, b, 'bv')
    return BEV[k]

# ---------------- calle ----------------
L0, L1 = -15, 165
ASF = '#2c2e33'
box((0, 50, -0.05), (9.2, 140, 0.1), ASF, mt='asfalto')
for sx in (-1, 1):
    box((sx * 5.9, 50, 0.075), (2.6, 140, 0.15), '#b9b4aa', mt='acera')                 # acera
    box((sx * 4.64, 50, 0.08), (0.2, 140, 0.16), '#8f8d88', mt='bordillo')              # bordillo de granito
    for y in range(L0, L1, 6): box((sx * 2.25, y, 0.006), (0.1, 4.2, 0.012), '#d8d8d2', mt='pintura_suelo')  # plazas
for k, y in enumerate(range(L0 + 7, L1, 23)):                                             # tapas de registro y parches
    obj(bpy.data.meshes.get('cy40') or CY, (rng.uniform(-1.4, 1.4), y, 0.004), (0.34, 0.34, 0.01), '#3a3b3e', mt='metal_osc')
    box((rng.uniform(-2, 2), y + 9, 0.003), (rng.uniform(1, 2.4), rng.uniform(1.5, 4), 0.006), '#24262a', mt='asfalto')
# texto en el suelo: 30
for sx, ch in ((-0.45, '3'), (0.45, '0')):
    t = text(ch, (sx, 22, 0.008), 2.4, '#d8d8d2', rot=(0, 0, 0)); t.scale = (0.55, 1.6, 1); t['mt'] = 'pintura_suelo'

# ---------------- edificios ----------------
LADR = ['#9c4f36', '#a65a3e', '#8d4632', '#b06a4a']
ENL = ['#e7e0d0', '#ddd3bf', '#efe9dc', '#d9cdb6', '#c9d2d0']
for sx in (-1, 1):
    y = L0
    while y < L1:
        L = rng.uniform(8, 14); nfl = rng.choice([3, 4, 4, 5]); h = 3.6 + 3.05 * (nfl - 1) + 1.0
        lad = rng.random() < 0.5; col = rng.choice(LADR if lad else ENL); fx = sx * 7.2
        box((sx * 13.2, y + L / 2, h / 2), (12, L - 0.05, h), col, mt='ladrillo' if lad else 'pared')
        box((fx - sx * 0.12, y + L / 2, h + 0.12), (0.45, L, 0.24), '#e9e4d8', mt='pared')      # cornisa
        box((fx - sx * 0.05, y + L / 2, 0.55), (0.12, L, 1.1), '#7d776d', mt='zocalo')           # zócalo
        # planta baja
        yy = y + 1.4
        while yy < y + L - 1.3:
            r = rng.random()
            if r < 0.4:   # persiana de local
                box((fx - sx * 0.07, yy, 1.4), (0.08, 2.6, 2.8), '#9aa0a6', mt='metal_mate')
                for z in (0.6, 1.1, 1.6, 2.1, 2.6): box((fx - sx * 0.12, yy, z), (0.03, 2.55, 0.05), '#80868c', mt='metal_mate')
            elif r < 0.75:  # escaparate
                box((fx - sx * 0.07, yy, 1.45), (0.08, 2.5, 2.4), '#141a20', mt='ventana')
                box((fx - sx * 0.1, yy, 2.75), (0.06, 2.7, 0.14), '#2d3134', mt='metal_osc')
                box((fx - sx * 0.55, yy, 3.05), (1.0, 2.6, 0.08), rng.choice(['#2f6b4f', '#7b2d2d', '#24456b', '#c79a3a']), rot=(0, sx * 0.3, 0), mt='lona')
            else:            # portal de madera
                box((fx - sx * 0.07, yy, 1.3), (0.08, 1.3, 2.6), '#5a3b25', mt='madera')
                box((fx - sx * 0.1, yy, 2.75), (0.06, 1.6, 0.16), '#e9e4d8', mt='pared')
            yy += 3.3
        # pisos
        for fl in range(1, nfl):
            z = 3.6 + 3.05 * (fl - 1); balc = rng.random() < 0.55
            yy = y + 1.6
            while yy < y + L - 1.2:
                box((fx - sx * 0.04, yy, z + 1.15), (0.06, 1.25, 1.75), '#10161c', mt='ventana')
                per = rng.choice([0.0, 0.3, 0.6, 0.9])                                           # persiana enrollable
                if per: box((fx - sx * 0.06, yy, z + 2.02 - per * 0.875), (0.05, 1.22, per * 1.75), rng.choice(['#cfc9bc', '#8c7a63', '#e8e3d6']), mt='persiana')
                box((fx - sx * 0.08, yy, z + 2.1), (0.1, 1.45, 0.14), '#efe9dc', mt='pared')
                if balc:
                    box((fx - sx * 0.45, yy, z + 0.2), (0.9, 1.9, 0.12), '#d8d2c4', mt='pared')
                    for bz in (0.35, 1.15): box((fx - sx * 0.88, yy, z + bz), (0.03, 1.9, 0.04), '#1d1f22', mt='hierro')
                    for k in range(-4, 5): box((fx - sx * 0.88, yy + k * 0.22, z + 0.75), (0.02, 0.02, 0.8), '#1d1f22', mt='hierro')
                    if rng.random() < 0.3: obj(ICO, (fx - sx * 0.6, yy + 0.6, z + 0.5), (0.25, 0.25, 0.25), rng.choice(['#3d7a3a', '#4b8a3f']), mt='hoja')
                else:
                    box((fx - sx * 0.1, yy, z + 0.22), (0.16, 1.45, 0.08), '#efe9dc', mt='pared')
                if rng.random() < 0.1: box((fx - sx * 0.3, yy + 0.9, z + 0.4), (0.55, 0.5, 0.45), '#dcdfe2', mt='mate')
                yy += 2.7
        y += L
# fondo de la calle
box((0, L1 + 6, 9), (40, 2, 18), '#c9c0ae', mt='pared')

# ---------------- árboles sin hojas (plátanos de sombra) y farolas ----------------
def rama(p, d, l, r, n):
    q = p + d * l
    o = obj(CY, (p + q) / 2, (r, r, l), '#5b544b', rot=d.to_track_quat('Z', 'Y').to_euler(), mt='corteza')
    if n == 0 or r < 0.015: return
    for k in range(rng.choice([2, 2, 3])):
        ax = mathutils.Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.2, .4))).normalized()
        nd = (d + ax * rng.uniform(0.5, 0.9)).normalized(); nd.z = max(nd.z, 0.15); nd.normalize()
        rama(q, nd, l * rng.uniform(0.62, 0.8), r * 0.62, n - 1)
for sx in (-1, 1):
    for y in range(L0 + 4, L1, 11):
        if sx == 1 and 38 < y < 52: continue                     # deja limpio el hueco de la furgoneta
        x = sx * 5.6 + rng.uniform(-.1, .1); yy = y + rng.uniform(-1, 1)
        rama(mathutils.Vector((x, yy, 0.15)), mathutils.Vector((rng.uniform(-.05, .05), 0, 1)).normalized(), 2.6, 0.13, 5)
        box((x, yy, 0.152), (1.0, 1.0, 0.01), '#4b4034', mt='tierra')
    for y in range(L0 + 9, L1, 22):
        x = sx * 4.95
        obj(CY, (x, y, 2.4), (0.06, 0.06, 4.8), '#2a2d31', mt='metal_osc')
        box((x - sx * 0.35, y, 4.82), (0.75, 0.08, 0.06), '#2a2d31', mt='metal_osc'); box((x - sx * 0.7, y, 4.74), (0.38, 0.24, 0.12), '#2a2d31', mt='metal_osc')

# ---------------- coches aparcados ----------------
PARK = ['#b8bcc2', '#20252c', '#7a1f22', '#e8e8e6', '#33475e', '#5c6166', '#2d4a3a', '#9a8e7a', '#0f1115', '#c4c7cb']
VY0, VY1 = 40.3, 45.5          # furgoneta blanca aparcada a la derecha
def aparcado(x, y, col):
    e = car(col, 'p')[0]; e.location = (x, y, 0); e.rotation_euler = (0, 0, rng.uniform(-0.015, 0.015))
for sx in (-1, 1):
    y = L0 + 2
    while y < L1 - 5:
        if sx == 1 and VY0 - 6 < y < VY1 + 2.6:
            y = VY1 + 2.8 + 2.15; continue
        if rng.random() < 0.9: aparcado(sx * 3.3, y + 2.15, rng.choice(PARK))
        y += 4.3 + rng.uniform(0.6, 1.5)
aparcado(3.3, VY0 - 2.6, '#9a8e7a')
# furgoneta
fv = bpy.data.objects.new('furgo', None); COL.objects.link(fv); fv.location = (3.3, (VY0 + VY1) / 2, 0)
L_ = VY1 - VY0
obj(bevm(1.95, L_ - 1.2, 2.05, .09), (0, -0.55, 1.4), (1, 1, 1), '#f1f1ee', fv, mt='pintura')
obj(bevm(1.93, 1.5, 1.05, .12), (0, L_ / 2 - 1.0, 0.95), (1, 1, 1), '#f1f1ee', fv, mt='pintura')
obj(bevm(1.9, 1.0, 0.9, .1), (0, L_ / 2 - 1.75, 1.75), (1, 1, 1), '#0b1016', fv, rot=(0.55, 0, 0), mt='cristal2')
for sx in (-1, 1):
    box((sx * 0.985, L_ / 2 - 1.6, 1.75), (0.02, 0.9, 0.65), '#0b1016', fv, mt='cristal2')
    obj(FARO, (sx * 0.65, L_ / 2 - 0.27, 0.95), (1, 1, 1), '#fff4d8', fv, (0, 0, -sx * .2), mt='luz')
    for sy in (-L_ / 2 + 1.0, L_ / 2 - 1.1):
        obj(CY, (sx * 0.9, sy, 0.38), (0.36, 0.36, 0.24), '#0c0c0d', fv, (0, math.pi / 2, 0), mt='goma')
        obj(CY, (sx * 0.99, sy, 0.38), (0.2, 0.2, 0.05), '#9da2a8', fv, (0, math.pi / 2, 0), mt='metal')
box((0, L_ / 2 - 0.25, 0.45), (1.98, 0.14, 0.3), '#2b2d30', fv, mt='goma')
box((0, -L_ / 2 + 0.05, 0.45), (1.98, 0.14, 0.3), '#2b2d30', fv, mt='goma')
box((-0.985, -0.6, 1.3), (0.02, 2.6, 0.5), '#2a6f9e', fv, mt='pintura')   # franja azul sin marca

# ---------------- coche propio: capó ----------------
CAPO = loft([(0.0, [(0, .02), (.5, .015), (.75, -.04), (.83, -.14)]), (0.7, [(0, 0.0), (.5, -.01), (.74, -.06), (.82, -.16)]),
             (1.3, [(0, -.07), (.5, -.08), (.72, -.13), (.8, -.22)])], 'capo')
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); COL.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.lens = float(os.environ.get('LENS', '26')); cam.data.clip_start = 0.05
rig = bpy.data.objects.new('rig', None); COL.objects.link(rig)
capo = obj(CAPO, (0, 0.62, 0.93), (1.12, 1.25, 1), '#1b2a44', rig, mt='pintura')
obj(bevm(2.0, 0.9, 0.3, .12), (0, 0.05, 0.86), (1, 1, 1), '#0c0d0f', rig, mt='salpicadero')     # salpicadero
box((0, 0.5, 0.995), (1.9, 0.2, 0.04), '#0b0c0e', rig, mt='goma')      # junta del parabrisas
cam.parent = rig; cam.location = (0, 0.3, 1.33)

# ---------------- balón y niño ----------------
BOL = mesh_from_op(bpy.ops.mesh.primitive_uv_sphere_add, segments=32, ring_count=16, radius=1)
for p in BOL.polygons: p.use_smooth = True
bal = obj(BOL, (0, 0, 0), (0.2, 0.2, 0.2), '#ff6a13', mt='balon')
nino = bpy.data.objects.new('nino', None); COL.objects.link(nino)
PIEL, PELO, SUD, PAN, ZAP = '#d9a07a', '#2b1a12', '#e8b417', '#2c3e66', '#f2f2f2'
def part(mesh, c, s, col, par, mt='tela', rot=None): return obj(mesh, c, s, col, par, rot, mt)
part(BOLA, (0, 0, 1.07), (0.1, 0.105, 0.115), PIEL, nino, 'piel')
part(BOLA, (0, -0.012, 1.11), (0.108, 0.108, 0.098), PELO, nino, 'pelo')
part(BOLA, (0, 0, 0.78), (0.16, 0.11, 0.21), SUD, nino)
part(BOLA, (0, 0, 0.94), (0.07, 0.065, 0.05), SUD, nino)
part(BOLA, (0, 0, 0.6), (0.14, 0.1, 0.09), PAN, nino)
LIMBS = {}
for nm, x, z, ln, w, col in (('pi', -0.07, 0.58, 0.56, 0.055, PAN), ('pd', 0.07, 0.58, 0.56, 0.055, PAN), ('bi', -0.18, 0.92, 0.42, 0.04, SUD), ('bd', 0.18, 0.92, 0.42, 0.04, SUD)):
    e = bpy.data.objects.new(nm, None); COL.objects.link(e); e.parent = nino; e.location = (x, 0, z)
    part(BOLA, (0, 0, -ln / 2), (w, w, ln / 2), col, e)
    if nm[0] == 'p': part(BOLA, (0, 0.04, -ln), (0.055, 0.1, 0.04), ZAP, e, 'goma')
    else: part(BOLA, (0, 0, -ln), (0.04, 0.04, 0.045), PIEL, e, 'piel')
    LIMBS[nm] = e
nino.rotation_euler = (0, 0, math.pi / 2)        # mira hacia -x (cruza de derecha a izquierda)

# ---------------- movimiento ----------------
def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
V0 = 30 / 3.6
def vel(t):
    if t < 3.9: return V0
    if t < 4.5: return V0 - (V0 - 7.4) * sm((t - 3.9) / 0.6)
    a = 7.0; v = 7.4 - a * (t - 4.5)
    return max(0.0, v)
DT = 1 / 600; YS = [0.0]
for i in range(int(13 / DT)): YS.append(YS[-1] + vel(i * DT) * DT)
Y0 = 0.0
PITCH = float(os.environ.get('PITCH', '85'))
def vn(tn): return 0.0 if tn < 0 else 2.7 * sm(tn / 0.35) * (1 - sm((tn - 2.6) / 0.5))
XN = [0.0]
for i in range(int(6 / DT)): XN.append(XN[-1] + vn(i * DT) * DT)
def ycar(t): return Y0 + YS[min(len(YS) - 1, int(t / DT))]
def acc(t): return (vel(t + 0.02) - vel(t - 0.02)) / 0.04
def ruido(t, s): return math.sin(t * 9.1 + s) * .5 + math.sin(t * 17.3 + s * 2.3) * .3 + math.sin(t * 31.7 + s * 1.7) * .2
def pose(t):
    y = ycar(t); v = vel(t); a = acc(t)
    vib = 0.0025 * (v / V0 + 0.15)
    dive = -0.035 * sm(-a / 7.0) if a < -0.5 else 0.0
    if t > 5.5: dive = -0.035 * math.exp(-(t - 5.5) * 5) * math.cos((t - 5.5) * 14)         # rebote al pararse
    rig.location = (-0.15 + vib * ruido(t, 1), y, vib * ruido(t, 4))
    rig.rotation_euler = (dive, vib * 0.5 * ruido(t, 2), 0)
    cam.rotation_euler = (math.radians(PITCH) + vib * 0.8 * ruido(t, 7), 0, vib * 0.3 * ruido(t, 9))
    # balón
    tb = t - 3.45
    if tb < 0: bal.location = (4.4, VY1 + 1.3, 0.26)
    else:
        x = max(-2.0, 4.4 - 3.3 * tb); x = x if tb < 1.94 else -2.0 - 0.35 * (1 - math.exp(-(tb - 1.94) * 2))
        bz = 0.2 + 0.75 * abs(math.sin(math.pi * (tb + 0.1) / 0.42)) * math.exp(-tb * 1.6)
        bal.location = (x, VY1 + 1.3 + 0.15 * tb, bz)
        bal.rotation_euler = (0, -(4.4 - x) / 0.2, 0.3)
    # niño
    tn = t - 7.0
    i = min(len(XN) - 1, max(0, int(tn / DT))); xn = 5.3 - XN[i]; run = vn(tn) / 2.7
    nino.location = (xn, VY1 + 0.95, 0.0 + 0.035 * abs(math.sin(2 * math.pi * 2.6 * max(0, tn))) * run)
    ph = 2 * math.pi * 2.6 * max(0, tn) / 2
    sw = 0.75 * math.sin(ph) * run
    LIMBS['pi'].rotation_euler = (sw, 0, 0); LIMBS['pd'].rotation_euler = (-sw, 0, 0)
    LIMBS['bi'].rotation_euler = (-sw * 0.9, 0, 0); LIMBS['bd'].rotation_euler = (sw * 0.9, 0, 0)
    nino.rotation_euler = (0.18 * run, 0, math.pi / 2)

# ---------------- materiales ----------------
def lin(c): return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c[:3]) + (1,)
def mat(n, rough, metal=0, coat=0, emis=0, bump=None, alpha=1, ladrillo=False, sss=0):
    m = bpy.data.materials.new(n); nt = m.node_tree; b = nt.nodes['Principled BSDF']; N = nt.nodes.new; L = nt.links.new
    o = N('ShaderNodeObjectInfo'); col = o.outputs['Color']
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .04
    g = N('ShaderNodeNewGeometry')
    if ladrillo:
        br = N('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = 0.012
        br.inputs['Brick Width'].default_value = 0.25; br.inputs['Row Height'].default_value = 0.075
        sp = N('ShaderNodeSeparateXYZ'); cb = N('ShaderNodeCombineXYZ'); L(g.outputs['Position'], sp.inputs[0])
        L(sp.outputs['Y'], cb.inputs['X']); L(sp.outputs['Z'], cb.inputs['Y']); L(sp.outputs['X'], cb.inputs['Z']); L(cb.outputs[0], br.inputs['Vector'])
        L(col, br.inputs['Color1']); mx = N('ShaderNodeVectorMath'); mx.operation = 'SCALE'; L(col, mx.inputs[0]); mx.inputs['Scale'].default_value = 0.8; L(mx.outputs[0], br.inputs['Color2'])
        br.inputs['Mortar'].default_value = (0.55, 0.52, 0.48, 1)
        bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; bp.inputs['Distance'].default_value = .01; L(br.outputs['Fac'], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
        col = br.outputs['Color']
    if bump:
        esc, amt, var, det = bump; x = N('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = esc; x.inputs['Detail'].default_value = det; L(g.outputs['Position'], x.inputs['Vector'])
        bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = amt; bp.inputs['Distance'].default_value = .03; L(x.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
        y = N('ShaderNodeTexNoise'); y.inputs['Scale'].default_value = esc * .04; y.inputs['Detail'].default_value = 3; L(g.outputs['Position'], y.inputs['Vector'])
        mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = 1 - var; mr.inputs['To Max'].default_value = 1 + var; L(y.outputs[0], mr.inputs[0])
        mx = N('ShaderNodeVectorMath'); mx.operation = 'SCALE'; L(col, mx.inputs[0]); L(mr.outputs[0], mx.inputs['Scale']); col = mx.outputs[0]
    L(col, b.inputs['Base Color'])
    if emis: L(col, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emis
    if sss: b.inputs['Subsurface Weight'].default_value = sss
    b.inputs['Alpha'].default_value = alpha; return m
MT = dict(mate=mat('mate', .75), pared=mat('pared', .92, bump=(9, .25, .08, 3)), ladrillo=mat('ladrillo', .9, ladrillo=True, bump=(30, .1, .1, 2)),
          asfalto=mat('asfalto', .7, bump=(60, .35, .18, 4)), acera=mat('acera', .85, bump=(25, .2, .09, 2)), bordillo=mat('bordillo', .7, bump=(40, .2, .1, 3)),
          pintura_suelo=mat('ps', .6, bump=(50, .2, .12, 3)), pintura=mat('pintura', .3, .2, 1), cristal=mat('cristal', .03, 0, 1, alpha=.42), cristal2=mat('cristal2', .04, 0, 1),
          ventana=mat('ventana', .05, 0, 1), goma=mat('goma', .65), metal=mat('metal', .25, 1), metal_osc=mat('metal_osc', .45, .8), metal_mate=mat('metal_mate', .5, .7, bump=(8, .1, .05, 2)),
          luz=mat('luz', .1, 0, 1, 0.4), piloto=mat('piloto', .15, 0, 1, 0.3), hoja=mat('hoja', .7, bump=(9, 1., .35, 6)), corteza=mat('corteza', .9, bump=(25, .5, .2, 4)),
          tierra=mat('tierra', 1, bump=(30, .4, .2, 3)), zocalo=mat('zocalo', .8, bump=(15, .3, .1, 3)), persiana=mat('persiana', .55, bump=(3, .05, .05, 1)),
          madera=mat('madera', .5, bump=(6, .2, .1, 4)), hierro=mat('hierro', .4, .9), salpicadero=mat('salp', .6), lona=mat('lona', .85, bump=(40, .1, .1, 2)),
          balon=mat('balon', .35, 0, .6), tela=mat('tela', .85, bump=(80, .2, .05, 2)), piel=mat('piel', .55, sss=.2), pelo=mat('pelo', .6, bump=(90, .5, .1, 3)))
for o in list(bpy.data.objects):
    if o.type not in ('MESH', 'FONT'): continue
    k = o.get('mt') or 'mate'
    if k not in MT: k = 'mate'
    if not o.data.materials: o.data.materials.append(None)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = MT[k]; o.color = lin(o.color)
# ---------------- luz: mañana de invierno, sol bajo desde detrás a la izquierda ----------------
w = bpy.data.worlds.new('w'); sc.world = w; nt = w.node_tree; s = nt.nodes.new('ShaderNodeTexSky'); s.sky_type = 'MULTIPLE_SCATTERING'; s.sun_disc = False
AZ = math.radians(float(os.environ.get('AZ','335'))); EL = math.radians(22)
s.sun_elevation = EL; s.sun_rotation = AZ; nt.links.new(s.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .4
sl = bpy.data.lights.new('sol', 'SUN'); sl.energy = 7.0; sl.color = (1, .86, .70); sl.angle = math.radians(1.0); so_ = bpy.data.objects.new('sol', sl); COL.objects.link(so_)
so_.rotation_euler = mathutils.Vector((math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), math.sin(EL))).to_track_quat('Z', 'Y').to_euler()

# ---------------- claves (desenfoque de movimiento) ----------------
fs = [int(z) for z in args[1:]] if args[0] == '--sueltos' else list(range(int(args[0]), int(args[1])))
moving = [rig, cam, bal, nino] + list(LIMBS.values())
for f in sorted({g for f in fs for g in (f - 1, f, f + 1) if g >= 0}):
    pose(f / FPS)
    for o in moving: o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = int(os.environ.get('SPP', '8')); cy.use_adaptive_sampling = False
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_quality = 'FAST'; cy.denoising_prefilter = 'FAST'
cy.max_bounces = 3; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 4; cy.sample_clamp_indirect = 3; cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXP', '0.0'))
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = int(os.environ.get('PCT', '50')); sc.render.image_settings.color_mode = 'RGB'
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
for f in fs:
    p = f'{OUT}/{f:04d}.png'
    if os.path.exists(p) and args[0] != '--sueltos': continue
    sc.frame_set(f); sc.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print('T', f, round(time.time() - t, 1), flush=True)
