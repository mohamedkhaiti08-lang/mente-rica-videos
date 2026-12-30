# Corto 3D "Suspendida en 10 segundos" (STOP sin parar). python3 corto_stop.py OUT ini fin [--sueltos f...]
import sys,json,math,os
R='/home/claude/mente-rica-videos/teorico-b/3d/motor3d.py'
OUT=sys.argv[1]; args=sys.argv[2:]; os.makedirs(OUT,exist_ok=True)
Y=40.0
spec=dict(seed=77,ys=[Y],hora='tarde',color_yo='#ff4d2e',yo=[(0,4.0)],actores=[],dur=22,libres=[],
 senales=[dict(tipo='stop',x=4.6,y=Y-7.2,rz=0),dict(tipo='linea',x=1.1,y=Y-6.6-1.2,w=5.0,h=.45),dict(tipo='texto_suelo',txt='STOP',x=1.7,y=Y-11,size=1.5)])
json.dump(spec,open(OUT+f'/s{os.getpid()}.json','w'))
sys.argv=['x',OUT+f'/s{os.getpid()}.json',OUT,'0','0']
SRC_A,SRC_B=open(R).read().split('# ---------- cámara ----------'); SRC_C=SRC_B.split('# ---------- render ----------')[1].split('if "--sueltos"')[0]
exec(SRC_A)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c'));COL.objects.link(cam);cam.data.sensor_width=36;sc.camera=cam
exec(SRC_C)
yo.animation_data_clear()
# cartel L de autoescuela y radios en las ruedas
box((0,-.25,1.72),(.75,.12,.42),'#1f5fbf',yo)
for s,rz in((-1,0),(1,math.pi)): text('L',(0,-.25+s*.075,1.72),.42,'#ffffff',rot=(math.pi/2,0,rz),parent=yo)
W=[]
for sx in(-1,1):
  for sy in(-1.35,1.35):
    e=bpy.data.objects.new('w',None);COL.objects.link(e);e.parent=yo;e.location=(sx*1.02,sy,.36)
    for k in range(3): box((0,0,0),(.02,.38,.055),'#30343a',e,rot=(k*math.pi/3,0,0))
    W.append(e)
# --- simulación ---
def v(t):
  P=[(0,8),(2.4,7),(4.7,1.2),(6.2,1.2),(7.4,6.5),(9.2,0),(99,0)]
  for (t0,v0),(t1,v1) in zip(P,P[1:]):
    if t<=t1:
      u=(t-t0)/(t1-t0);u=u*u*(3-2*u);return v0+(v1-v0)*u
DT=1/300;S=[0.]
for i in range(int(12/DT)):S.append(S[-1]+v(i*DT)*DT)
LINE=Y-7.8-.22; off=(LINE-2.15)-S[int(5.35/DT)]
def pos(t):
  y=off+S[min(len(S)-1,int(t/DT))];u=min(1,max(0,(t-7.2)/1.6));u=u*u*(3-2*u);return 1.3+1.25*u,y,u
def look(p,q,lens,roll=0):
  d=mathutils.Vector(q)-mathutils.Vector(p);cam.location=p;cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
import mathutils
def sm(u):u=min(1,max(0,u));return u*u*(3-2*u)
CUTS=[2.5,4.6,6.6,9.0,10.3,13.4,17.2]
def frame(t):
  n=sum(t>=x for x in CUTS)
  ts=t
  if n==5: ts=10.2
  if n==6: ts=4.75+(t-13.4)*.36
  if n==7: ts=4.3+(t-17.2)*.8
  x,y,u=pos(ts)
  yo.location=(x,y,0);yo.rotation_euler=(0,0,-.09*math.sin(math.pi*u))
  for w in W:w.rotation_euler=(-(y-off)/.36,0,0)
  if n==0: k=t/2.5;look((x-2.1+.5*k,y+6.0-1.0*k,1.25+.2*k),(x+.1,y,1.35),24)
  elif n==1: k=(t-2.5)/2.1;look((-1.15+k*.3,y-6.4+.5*k,2.3),(1.9,y+4,1.25),24)
  elif n==2: look((-2.0,LINE-1.5,1.0),(.6,LINE-.7,.5),20)
  elif n==3: k=(t-6.6)/2.4;look((-1.4,y-7.5,4.6+k),(1.9,y+3,.8),22)
  elif n==4: k=(t-9)/1.3;look((x-1.9,y+5.4-.5*k,1.45),(x,y,1.1),30)
  elif n==5: k=(t-10.3)/3.1;a=-.6+1.5*k;look((x-7*math.cos(a)*.75,y+7*math.sin(a),3.2+k),(x,y,1.0),26)
  elif n==6: look((-1.55,LINE-.9+.1*(t-13.4),.85),(.5,LINE-.75,.33),22)
  else: k=sm((t-17.2)/4);look((.9,LINE-3.2+k*.8,12.5-3*k),(1.5,LINE+.3,0),24)
fs=[int(z) for z in args[args.index('--sueltos')+1:]] if '--sueltos' in args else range(int(args[0]),int(args[1]))
for f in fs:
  p=f'{OUT}/{f:04d}.png'
  if os.path.exists(p) and '--sueltos' not in args: continue
  frame(f/30);sc.render.filepath=p;bpy.ops.render.render(write_still=True)
