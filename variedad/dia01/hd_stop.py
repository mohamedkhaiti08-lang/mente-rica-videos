# Corto 3D en calidad cine (Cycles): coche modelado, luz de atardecer, desenfoque de movimiento. python3 hd_stop.py OUT ini fin | OUT --sueltos f...
import sys,os,math,time
S=open('corto_stop.py').read(); A0,A1=S.split("SRC_A,SRC_B="); LOAD,RESTO=A1.split("\nexec(SRC_A)\n")
exec(A0+"SRC_A,SRC_B="+LOAD)
COCHE='''
def loft(secs,name,sub=2):
  vs=[];fs=[];n=len(secs[0][1]);m=2*n-2
  for y,p in secs:
    ring=[(x,y,z) for x,z in p]+[(-x,y,z) for x,z in p[-2:0:-1]];vs+=ring
  for i in range(len(secs)-1):
    for j in range(m):fs.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
  fs.append(tuple(range(m))[::-1]);fs.append(tuple((len(secs)-1)*m+j for j in range(m)))
  me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);o=bpy.data.objects.new(name,me);COL.objects.link(o)
  o.modifiers.new('s','SUBSURF').levels=sub;dg=bpy.context.evaluated_depsgraph_get();r=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
  for p in r.polygons:p.use_smooth=True
  return r
def sec(y,w,zb,zt,k=.90):return (y,[(0,zb),(w*.80,zb),(w*.97,zb+.09),(w,zb+.30*(zt-zb)+.05),(w*.985,zt-.17),(w*k,zt-.03),(w*k*.55,zt+.015),(0,zt+.025)])
CUERPO=loft([sec(-2.13,.70,.36,.80),sec(-2.10,.84,.27,.93),sec(-1.85,.91,.21,1.0),sec(-1.0,.93,.19,1.01),sec(.2,.93,.19,.99),sec(1.0,.925,.19,.96),sec(1.62,.90,.21,.87),sec(2.0,.82,.27,.76),sec(2.13,.66,.36,.66)],'cuerpo')
def cab(y,w0,w1,z0,z1):return (y,[(0,z0),(w0*.7,z0),(w0,z0+.02),(w0*.5+w1*.5,(z0+z1)/2),(w1,z1-.06),(w1*.85,z1),(0,z1+.02)])
CRISTAL=loft([cab(-1.92,.70,.62,.92,1.02),cab(-1.72,.80,.66,.92,1.30),cab(-1.35,.83,.67,.92,1.475),cab(-.5,.84,.68,.92,1.525),cab(.15,.84,.67,.92,1.49),cab(.55,.83,.66,.92,1.30),cab(1.12,.78,.62,.90,.98)],'cristal')
TECHO=loft([(-1.72,[(0,1.33),(.60,1.31),(.665,1.27),(.685,1.27),(.62,1.36),(0,1.39)]),(-1.35,[(0,1.45),(.60,1.44),(.675,1.39),(.70,1.40),(.62,1.505),(0,1.53)]),(-.5,[(0,1.5),(.6,1.49),(.685,1.44),(.71,1.45),(.63,1.555),(0,1.58)]),(.15,[(0,1.47),(.6,1.455),(.675,1.41),(.70,1.42),(.62,1.52),(0,1.545)]),(.30,[(0,1.42),(.6,1.405),(.67,1.36),(.69,1.37),(.61,1.46),(0,1.485)])],'techo')
def tor(R,r,n=40):
  bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=n,minor_segments=12);o=bpy.context.active_object;m=o.data;bpy.data.objects.remove(o)
  for p in m.polygons:p.use_smooth=True
  return m
GOMA=tor(.265,.095);LLANTA=tor(.205,.018)
CY=mesh_from_op(bpy.ops.mesh.primitive_cylinder_add,vertices=40,radius=1,depth=1)
def bev(sx,sy,sz,b,name):
  me=CUBE.copy();o=bpy.data.objects.new(name,me);COL.objects.link(o);me.transform(__import__('mathutils').Matrix.Diagonal((sx,sy,sz,1)));q=o.modifiers.new('b','BEVEL');q.width=b;q.segments=4;dg=bpy.context.evaluated_depsgraph_get();r=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
  for p in r.polygons:p.use_smooth=True
  return r
FARO=bev(.42,.16,.17,.05,'faro');PILOTO=bev(.36,.12,.17,.045,'pil');PLACA=bev(.52,.03,.12,.012,'pl');ESPEJO=bev(.20,.12,.13,.045,'esp');REJ=bev(.86,.08,.16,.04,'rej');PARA=bev(1.62,.12,.10,.04,'par');CARTEL=bev(.62,.13,.26,.03,'car')
BOLA=mesh_from_op(bpy.ops.mesh.primitive_uv_sphere_add,segments=24,ring_count=14,radius=1)
for p in BOLA.polygons:p.use_smooth=True
def P(mesh,c,col,mt,e,rot=None,s=(1,1,1)):
  o=obj(mesh,c,s,col,e,rot);o['mt']=mt;return o
def pilar(a,b,w,col,e):
  import mathutils
  a,b=mathutils.Vector(a),mathutils.Vector(b);d=b-a;o=P(CY,(a+b)/2,col,'pintura',e,d.to_track_quat('Z','Y').to_euler(),(w,w*.6,d.length));return o
def car(col,name,amb=False):
  e=bpy.data.objects.new(name,None);COL.objects.link(e);yo_=name=='yo'
  P(CUERPO,(0,0,0),col,'pintura',e);P(CRISTAL,(0,0,0),'#0b1016','cristal' if yo_ else 'cristal2',e);P(TECHO,(0,0,0),col,'pintura',e)
  for sx in(-1,1):
    pilar((sx*.70,.98,.965),(sx*.60,.20,1.405),.05,col,e);pilar((sx*.83,-.42,.98),(sx*.70,-.42,1.47),.05,'#111418',e);pilar((sx*.73,-1.70,.95),(sx*.615,-1.33,1.41),.085,col,e)
    P(ESPEJO,(sx*.99,.72,1.04),col,'pintura',e)
    P(FARO,(sx*.60,1.99,.665),'#fff4d8','luz',e,(0,0,-sx*.32));P(PILOTO,(sx*.70,-2.06,.80),'#ff1a10','piloto',e,(0,0,sx*.28))
    for y in(-.42,.62):P(CUBE,(sx*.925,y,.66),'#1a0a08','goma',e,None,(.02,.012,.56))
    P(CUBE,(sx*.935,.42,.80),'#d9dde2','metal',e,None,(.03,.17,.025));P(CUBE,(sx*.935,-.62,.80),'#d9dde2','metal',e,None,(.03,.17,.025))
    for sy in(-1.32,1.34):
      P(CY,(sx*.80,sy,.42),'#050505','goma',e,(0,math.pi/2,0),(.41,.41,.262));
      w=bpy.data.objects.new('rueda',None);COL.objects.link(w);w.parent=e;w.location=(sx*.875,sy,.36);w['r']=1
      P(GOMA,(0,0,0),'#0c0c0d','goma',w,(0,math.pi/2,0));P(CY,(0,0,0),'#24272b','metal',w,(0,math.pi/2,0),(.20,.20,.07));P(LLANTA,(sx*.05,0,0),'#e6e9ed','metal',w,(0,math.pi/2,0));P(CY,(sx*.06,0,0),'#e6e9ed','metal',w,(0,math.pi/2,0),(.045,.045,.03))
      for k in range(5):
        a=k*2*math.pi/5;P(CUBE,(sx*.055,-math.sin(a)*.115,math.cos(a)*.115),'#e6e9ed','metal',w,(a,0,0),(.022,.05,.20))
  P(REJ,(0,2.09,.52),'#08090b','goma',e);P(PLACA,(0,2.15,.42),'#f4f4f4','mate',e);P(PLACA,(0,-2.13,.60),'#f4f4f4','mate',e);P(PARA,(0,-2.08,.38),'#101214','goma',e)
  if yo_:
    P(CUBE,(0,-.56,1.03),'#0d0f12','goma',e,None,(1.38,1.75,.03))
    for x,y,pelo,piel,ropa in((-.36,.02,'#3a1c10','#d79a70','#e5447a'),(.36,.02,'#20160f','#c98f68','#2f8f5b'),(.30,-.98,'#c9ced6','#e6b592','#1f3b73')):
      P(BOLA,(x,y,1.24),piel,'mate',e,None,(.105,.115,.14));P(BOLA,(x,y-.025,1.29),pelo,'mate',e,None,(.122,.125,.12));P(BOLA,(x,y-.02,.92),ropa,'mate',e,None,(.22,.15,.24))
    P(CARTEL,(0,-.55,1.72),'#1457c8','pintura',e)
    for s,rz in((-1,0),(1,math.pi)):
      t=text('L',(0,-.55+s*.07,1.72),.27,'#ffffff',rot=(math.pi/2,0,rz),parent=e);t['mt']='mate'
  return e,[]
'''
SRC_A=SRC_A.replace("FACH = rng.choice(PALETAS)","rng.choice(PALETAS); FACH = ['#e8c9a0','#f3e3c8','#d99a6c','#f0d6b4','#c97f58','#ece4d6']")
i=SRC_A.index("for y in range(L0 + 6, int(L1), 6):");SRC_A=SRC_A[:i]+COCHE+SRC_A[i:]
SRC_A=SRC_A.replace("SENALES_GIRO =",'''for Y in YS:
    for sx in (-1,1):
        for sy in (-1,1): box((sx*5.6,Y+sy*4.9,.084),(1.5,1.9,.17),ACERA)
box((0,L0-3,9),(44,5,18),'#f3e3c8')
for zz in range(5):
    for xx in range(-6,7,2):
        box((xx,L0-.45,2+zz*3.2),(1.15,.1,1.9),'#ffd27a' if (xx+zz)%3==0 else '#2f4766'); box((xx,L0-.2,1+zz*3.2),(1.5,.6,.12),'#fbfbf7')
box((0,L0,.08),(44,2,.16),ACERA)
for (bx,by,rr) in ((93,YS[0],1),(-93,YS[0],-1),(0,L1+3,0)):
    box((bx,by,9),(5,44,18) if rr else (44,5,18),'#f0d6b4')
    for zz in range(5):
        for k in range(-6,7,2):
            c_='#ffd27a' if (k+zz)%3==0 else '#2f4766'
            if rr: box((bx-rr*2.55,by+k,2+zz*3.2),(.1,1.15,1.9),c_)
            else: box((k,by-2.55,2+zz*3.2),(1.15,.1,1.9),c_)
SENALES_GIRO =''')
SRC_A=SRC_A.replace("L0, L1 = -40, YS[-1] + 140","L0, L1 = -40, YS[-1] + 110")
R1,R2=RESTO.split("# cartel L de autoescuela y radios en las ruedas")
exec("exec(SRC_A)\n"+R1)
exec("# --- simulación ---"+R2.split("# --- simulación ---")[1].split("fs=[int(z)")[0])
W=[o for o in yo.children if o.get('r')]
def ruido1(t,s):return math.sin(t*2.1+s)*.5+math.sin(t*3.7+s*2.3)*.3+math.sin(t*7.9+s*1.7)*.12
_look=look
def look(p,q,lens,roll=0):
  t=_T[0];k=.018;p=(p[0]+k*ruido1(t,1),p[1]+k*ruido1(t,5),p[2]+k*.7*ruido1(t,9));_look(p,q,lens)
_T=[0]
# --- materiales ---
import bpy
def lin(c):return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c[:3])+(1,)
def mat(n,rough,metal=0,coat=0,emis=0,bump=None,alpha=1):
  m=bpy.data.materials.new(n);nt=m.node_tree;b=nt.nodes['Principled BSDF'];N=nt.nodes.new;L=nt.links.new;o=N('ShaderNodeObjectInfo');col=o.outputs['Color']
  b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.03
  if bump:
    esc,amt,var,det=bump;g=N('ShaderNodeNewGeometry');x=N('ShaderNodeTexNoise');x.inputs['Scale'].default_value=esc;x.inputs['Detail'].default_value=det;L(g.outputs['Position'],x.inputs['Vector'])
    bp=N('ShaderNodeBump');bp.inputs['Strength'].default_value=amt;bp.inputs['Distance'].default_value=.03;L(x.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
    y=N('ShaderNodeTexNoise');y.inputs['Scale'].default_value=esc*.035;y.inputs['Detail'].default_value=3;L(g.outputs['Position'],y.inputs['Vector'])
    mr=N('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.3;mr.inputs['From Max'].default_value=.7;mr.inputs['To Min'].default_value=1-var;mr.inputs['To Max'].default_value=1+var;L(y.outputs[0],mr.inputs[0])
    mx=N('ShaderNodeVectorMath');mx.operation='SCALE';L(col,mx.inputs[0]);L(mr.outputs[0],mx.inputs['Scale']);col=mx.outputs[0]
    if False:
      r2=N('ShaderNodeMapRange');r2.inputs['From Min'].default_value=.35;r2.inputs['From Max'].default_value=.65;r2.inputs['To Min'].default_value=.38;r2.inputs['To Max'].default_value=.72;L(y.outputs[0],r2.inputs[0]);L(r2.outputs[0],b.inputs['Roughness'])
  L(col,b.inputs['Base Color'])
  if emis:L(col,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emis
  b.inputs['Alpha'].default_value=alpha;return m
MT=dict(mate=mat('mate',.75),pared=mat('pared',.9,bump=(14,.18,.07,2)),asfalto=mat('asfalto',.62,bump=(45,.22,.13,3)),acera=mat('acera',.8,bump=(20,.15,.07,2)),pintura=mat('pintura',.32,.15,1),cristal=mat('cristal',.03,0,1,alpha=.42),cristal2=mat('cristal2',.04,0,1),ventana=mat('ventana',.06,0,1),goma=mat('goma',.65),metal=mat('metal',.25,1),luz=mat('luz',.1,0,1,3.0),piloto=mat('piloto',.15,0,1,1.6),hoja=mat('hoja',.7,bump=(9,1.,.35,6)),calida=mat('calida',.4,0,0,1.6))
HOJ=mesh_from_op(bpy.ops.mesh.primitive_ico_sphere_add,subdivisions=5,radius=1)
import mathutils.noise as mn
for v_ in HOJ.vertices:v_.co*=1+.20*mn.noise(v_.co*2.4)+.14*mn.noise(v_.co*6)+.08*mn.noise(v_.co*14)
for o in list(bpy.data.objects):
  if o.type not in('MESH','FONT'):continue
  r_,g_,b_=o.color[:3];hx='#%02x%02x%02x'%tuple(round(q*255) for q in(r_,g_,b_))
  if o.type=='MESH' and o.data==ICO:o.data=HOJ;o.scale=[q*1.15 for q in o.scale]
  k=o.get('mt') or ('hoja' if o.data==HOJ else 'asfalto' if hx==ASF else 'acera' if hx in(ACERA,'#eeeeee') else 'calida' if hx in('#ffd27a','#fff3c4') else 'ventana' if hx in('#2f4766','#35506f','#283c58','#33475b','#1d2838') else 'pared' if hx in FACH else 'mate')
  if not o.data.materials:o.data.materials.append(None)
  o.material_slots[0].link='OBJECT';o.material_slots[0].material=MT[k];o.color=lin(o.color)
  if k=='asfalto':o.color=(.055,.057,.063,1)
# --- luz ---
w=bpy.data.worlds.new('w');sc.world=w;nt=w.node_tree;s=nt.nodes.new('ShaderNodeTexSky');s.sky_type='MULTIPLE_SCATTERING';s.sun_disc=False;AZ=math.radians(7);EL=math.radians(21)
s.sun_elevation=math.radians(7);s.sun_rotation=AZ;nt.links.new(s.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=.42
sl=bpy.data.lights.new('sol','SUN');sl.energy=6.5;sl.color=(1,.70,.42);sl.angle=math.radians(1.2);so_=bpy.data.objects.new('sol',sl);COL.objects.link(so_)
import mathutils
so_.rotation_euler=mathutils.Vector((math.sin(AZ)*math.cos(EL),math.cos(AZ)*math.cos(EL),math.sin(EL))).to_track_quat('Z','Y').to_euler()
# --- claves (para el desenfoque de movimiento) ---
rng_f=[int(z) for z in args[1:]] if args[0]=='--sueltos' else list(range(int(args[0]),int(args[1])))
CF=[round(c*30) for c in CUTS]
for f in sorted({g for f in rng_f for g in(f,f+1)}):
  _T[0]=f/30;frame(f/30)
  yo.keyframe_insert('location',frame=f);yo.keyframe_insert('rotation_euler',frame=f);cam.keyframe_insert('location',frame=f);cam.rotation_mode='QUATERNION';cam.rotation_quaternion=cam.rotation_euler.to_quaternion();cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f);cam.rotation_mode='XYZ'
  for q in W:q.keyframe_insert('rotation_euler',frame=f)
cam.rotation_mode='QUATERNION'
for o in[yo,cam,cam.data]+W:
  for fc in fcurves(o):
    pr=None
    for k in fc.keyframe_points:
      k.interpolation='CONSTANT' if round(k.co.x)+1 in CF else 'LINEAR'
    if 'quaternion' in fc.data_path:pass
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=int(os.environ.get('SPP','5'));cy.use_adaptive_sampling=False;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_quality='FAST';cy.denoising_prefilter='FAST'
cy.max_bounces=3;cy.diffuse_bounces=2;cy.glossy_bounces=2;cy.transparent_max_bounces=4;cy.sample_clamp_indirect=3;cy.caustics_reflective=False;cy.caustics_refractive=False
sc.render.use_persistent_data=True;sc.render.film_transparent=False;sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.5
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(os.environ.get('EXP','.65'))
sc.render.resolution_percentage=int(os.environ.get('PCT','67'));sc.render.image_settings.color_mode='RGB'
for f in rng_f:
  p=f'{OUT}/{f:04d}.png'
  if os.path.exists(p) and args[0]!='--sueltos':continue
  sc.frame_set(f);sc.render.filepath=p;t=time.time();bpy.ops.render.render(write_still=True);print('T',f,round(time.time()-t,1),flush=True)
