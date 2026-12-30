import sys,math,subprocess,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
W,H,FPS,N=1080,1920,60,1278
import cv2;cv2.setNumThreads(1)
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';_f={}
def F(s):return _f.setdefault(s,ImageFont.truetype(P,s))
def v(t):
  Q=[(0,8),(2.4,7),(4.7,1.2),(6.2,1.2),(7.4,6.5),(9.2,0),(99,0)]
  for (a,b),(c,d) in zip(Q,Q[1:]):
    if t<=c:u=(t-a)/(c-a);u=u*u*(3-2*u);return b+(d-b)*u
sky=np.zeros((H,W,3),np.float32);yy=np.linspace(0,1,H)[:,None]
for i,(a,b,c) in enumerate(zip((58,255,255),(224,122,190),(255,196,120))):
  sky[:,:,i]=np.interp(yy,[0,.28,.55],[(66,120,215)[i],(255,120,95)[i],(255,205,130)[i]])
SKY=Image.fromarray(sky.astype('uint8')).convert('RGBA')
def ct(d,t,y,s,fill='white',sw=0,sf_='black',x=W//2):d.text((x,y),t,font=F(s),fill=fill,anchor='mm',stroke_width=sw,stroke_fill=sf_)
def pill(d,t,y,s,bg,fg,pad=36,x=W//2):
  w=d.textlength(t,font=F(s))/2+pad;h=s*.82;d.rounded_rectangle((x-w,y-h,x+w,y+h),h,fill=bg);ct(d,t,y,s,fg,x=x)
def cara(quien,boca):
  S=2;im=Image.new('RGBA',(230*S,230*S));d=ImageDraw.Draw(im);q=lambda *a:[z*S for z in a]
  ex=quien=='e'
  d.ellipse(q(4,4,226,226),fill='#1f3b73' if ex else '#ffb020',outline='white',width=7*S)
  d.ellipse(q(50,168,180,290),fill='#2c3140' if ex else '#e5447a')
  if not ex:d.ellipse(q(42,34,188,190),fill='#4a2718')
  d.rounded_rectangle(q(62,52,168,180),50*S,fill='#e9b892' if ex else '#d9986b')
  if ex:
    d.pieslice(q(58,34,172,130),180,360,fill='#b9bec8')
    for x in(88,142):d.rounded_rectangle(q(x-22,92,x+22,124),9*S,outline='#1b1b1b',width=5*S)
    d.line(q(110,106,120,106),fill='#1b1b1b',width=5*S);d.rounded_rectangle(q(88,136,142,148),6*S,fill='#b9bec8')
    d.line(q(68,82,104,88),fill='#8b909a',width=6*S);d.line(q(126,88,162,82),fill='#8b909a',width=6*S)
  else:
    d.pieslice(q(56,34,174,128),180,360,fill='#4a2718')
  for x in(88,142):d.ellipse(q(x-6,101,x+6,115),fill='#1b1b1b')
  h=3+boca*13;d.ellipse(q(100,158-h,130,158+h),fill='#7a1f26')
  im=im.crop((0,0,230*S,230*S)).resize((230,230),Image.LANCZOS)
  m=Image.new('L',(460,460));ImageDraw.Draw(m).ellipse((6,6,454,454),fill=255);im.putalpha(Image.fromarray(np.minimum(np.array(im.split()[3]),np.array(m.resize((230,230))))));return im
D=[(.2,2.4,'e',['Al llegar al cruce,','siga recto.'],'e1',.25),(2.6,4.6,'a',['Tranquilo.','¡No viene nadie!'],'a1',2.75),(6.6,8.95,'e',['Pare a la derecha.','Hemos terminado.'],'e2',6.75),(9.0,10.15,'a',['¿Ya?','¿He aprobado?'],'a2',9.1)]
V=[(s,n) for *_,n,s in D]+[(10.45,'q'),(13.65,'r1'),(17.4,'r2')]
wav={n:sf.read(f't2/p/{n}.wav')[0] for _,n in V}
def boca(n,t0,t):
  a=wav[n];i=int((t-t0)*44100);return 0 if i<0 or i>=len(a) else min(1,np.abs(a[i:i+1470]).mean()*9)
def ease(u):u=min(1,max(0,u));return 1-(1-u)**3
CF=[75,138,198,270,309,402,516]
def lee(i):return cv2.imread(f'hf/{min(i,639):04d}.png')
def base(f):
  a=f//2;A=lee(a)
  if f%2 and a+1 not in CF and a<638:
    B=lee(a+1);g=[cv2.cvtColor(z,cv2.COLOR_BGR2GRAY) for z in(A,B)];D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    f1=D.calc(g[0],g[1],None);f2=D.calc(g[1],g[0],None);h,w=g[0].shape;y,x=np.mgrid[0:h,0:w].astype(np.float32)
    P=cv2.remap(A,x-f1[...,0]*.5,y-f1[...,1]*.5,1,borderMode=1);Q=cv2.remap(B,x-f2[...,0]*.5,y-f2[...,1]*.5,1,borderMode=1);A=cv2.addWeighted(P,.5,Q,.5,0)
  h,w=A.shape[:2];A=A[14:h-14,8:w-8];A=cv2.resize(A,(W,H),interpolation=cv2.INTER_LANCZOS4);bl=cv2.GaussianBlur(A,(0,0),1.6);A=cv2.addWeighted(A,1.55,bl,-.55,0)
  lum=cv2.resize(A,(W//8,H//8));lum=np.clip(lum.astype(np.float32)-205,0,None)*2.2;lum=cv2.resize(cv2.GaussianBlur(lum,(0,0),9),(W,H));A=np.clip(A+lum*.42,0,255).astype('uint8')
  return Image.fromarray(A[:,:,::-1])
def cuadro(f):
  t=f/FPS;im=base(f)
  im=ImageEnhance.Color(im).enhance(1.12);im=ImageEnhance.Contrast(im).enhance(1.05).convert('RGBA')
  ov=Image.new('RGBA',(W,H));d=ImageDraw.Draw(ov)
  if 10.3<=t<17.2 or t<0:pass
  if t<10.3:
    r=max(0,10-t);pill(d,f'00:{r:04.1f}'.replace('.',','),205,58,'#e02b2b' if (r>3 or int(t*4)%2) else '#ffffff','white' if (r>3 or int(t*4)%2) else '#e02b2b')
  if t<2.45:
    ct(d,'SUSPENDE',345,132,'white',12,'#14182b');ct(d,'EN 10 SEGUNDOS',478,96,'#ffd21f',12,'#14182b')
  if 4.7<t<6.55:
    pill(d,f'{v(t)*3.6:.0f} km/h',1340,84,'#14182bee','#ffd21f')
  for a,b,q,tx,n,s in D:
    if a<=t<b:
      k=ease((t-a)/.22);x0=int(-300+k*350);y0=1290
      w=max(d.textlength(z,font=F(54)) for z in tx);d.rounded_rectangle((x0+205,y0+18,x0+205+w+80,y0+202),40,fill='white')
      d.polygon([(x0+212,y0+90),(x0+180,y0+118),(x0+212,y0+140)],fill='white')
      for j,z in enumerate(tx):d.text((x0+248,y0+76+j*68),z,font=F(54),fill='#14182b',anchor='lm')
      ov.alpha_composite(cara(q,boca(n,s,t)),(max(0,x0-40),y0)) if x0>=0 else None
  im=Image.alpha_composite(im,ov)
  if 10.1<=t<11.0:
    k=ease((t-10.1)/.16);z=2.2-1.2*k;s=Image.new('RGBA',(1000,300));e=ImageDraw.Draw(s);e.rounded_rectangle((12,12,988,288),30,outline='#ff1f2d',width=18,fill=(255,255,255,235));e.text((500,152),'SUSPENDIDA',font=F(140),fill='#ff1f2d',anchor='mm')
    s=s.resize((int(1000*z),int(300*z))).rotate(9,expand=True);b=Image.new('RGBA',(W,H));b.paste(s,((W-s.width)//2,560-s.height//2),s);im=Image.alpha_composite(im,b)
  ov=Image.new('RGBA',(W,H));d=ImageDraw.Draw(ov)
  if 11.0<=t<13.4:
    ct(d,'¿QUÉ HA',290,128,'white',12,'#14182b');ct(d,'HECHO MAL?',425,128,'#ffd21f',12,'#14182b')
    u=(t-11.0)/.8;n=3-int(u)
    if n>0:
      g=1-(u%1);d.ellipse((430,1310,650,1530),fill='#14182bee');d.arc((430,1310,650,1530),-90,-90+360*g,fill='#ffd21f',width=16);ct(d,str(n),1420,130)
  if 13.4<=t<17.2:
    if int(t*2)%2:d.ellipse((330,186,366,222),fill='#ff2a2a')
    ct(d,'REPETICIÓN',205,62,'white',8,'#14182b',x=570)
    ts=4.75+(t-13.4)*.36;kmh=v(ts)*3.6
    d.rounded_rectangle((250,1240,830,1500),48,fill='#14182bee');ct(d,f'{kmh:.0f} km/h',1335,140,'#ff5148');ct(d,'y nunca llega a 0',1448,48,'white')
  if t>=17.2:
    k=ease((t-17.2)/.25);ct(d,'STOP = 0 km/h',int(120+180*k),116,'#ffd21f',12,'#14182b')
    if t>18.0:pill(d,'«Casi parar» no es parar',430,54,'#ffffff','#14182b')
    if t>19.3:pill(d,'FALTA ELIMINATORIA',1330,64,'#e02b2b','white')
    if t>20.1:pill(d,'¿Te ha pasado? Cuéntalo',1460,52,'#ffffff','#14182b')
  im=Image.alpha_composite(im,ov).convert('RGB')
  if 0<=t-10.1<.1:im=Image.blend(im,Image.new('RGB',(W,H),'white'),.6)
  return im
def audio():
  sr=44100;n=int(N/FPS*sr);o=np.zeros(n);T=np.arange(n)/sr
  sp=np.array([v(min(t,9.9)) if t<10.1 else (v(4.75+(t-13.4)*.36)*.5 if 13.4<t<17.2 else 0) for t in T[::240]]).repeat(240)[:n]
  fr=38+sp*9;ph=np.cumsum(fr)/sr*2*np.pi;am=np.where(T<10,.055+.004*sp,np.where((T>13.4)&(T<17.2),.05,0));am=np.convolve(am,np.ones(1200)/1200,'same')
  o+=am*(np.sin(ph)+.6*np.sin(2*ph+.4)+.35*np.sin(3*ph)+.2*np.sin(5*ph))
  rng=np.random.default_rng(1)
  def add(t,w,g=1):i=int(t*sr);w=w[:n-i];o[i:i+len(w)]+=g*w
  def tone(f,du,g,dec=6):x=np.arange(int(du*sr))/sr;return g*np.sin(2*np.pi*f*x)*np.exp(-x*dec)
  for c in(2.5,4.6,6.6,9.0,13.4,17.2):
    x=np.arange(int(.35*sr))/sr;w=rng.normal(size=len(x));w=np.convolve(w,np.ones(14)/14,'same');add(c-.18,w*np.sin(np.pi*x/.35)**2*.22)
  for k in range(10):add(k,tone(1100,.06,.05,40))
  x=np.arange(int(.9*sr))/sr;add(10.1,.17*np.sign(np.sin(2*np.pi*(150-40*x)*x))*np.exp(-x*3));add(10.1,tone(55,.7,.6,7))
  for k in range(3):add(11+.8*k,tone(880,.16,.18,18))
  add(19.3,tone(160,.5,.4,8));add(20.1,tone(1320,.5,.12,8))
  for s,nm in V:add(s,wav[nm],1.25)
  sf.write('t2/a.wav',np.tanh(o*1.05)*.95,sr)
if sys.argv[1]=='muestra':
  import os;os.makedirs('m',exist_ok=True)
  for f in map(int,sys.argv[2:]):cuadro(f).save(f'm/{f:04d}.png')
elif sys.argv[1]=='video':
  audio();p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 60 -i - -i t2/a.wav -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -af loudnorm=I=-15:TP=-1.5 -ar 44100 -c:a aac -b:a 160k -movflags +faststart -t {N/FPS} t2/tmp.mp4'.split(),stdin=subprocess.PIPE)
  from multiprocessing import Pool
  def g(f):return cuadro(f).tobytes()
  with Pool(2) as q:
    for b in q.imap(g,range(N),4):p.stdin.write(b)
  p.stdin.close();assert p.wait()==0;import os;os.rename('t2/tmp.mp4','Suspende en 10 segundos HD.mp4')
