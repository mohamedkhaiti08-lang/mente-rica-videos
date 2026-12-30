# "Perdido en el desierto": dunas 3D (mapa de alturas) con cielo real (Osa Mayor -> Polar).
import sys,os,math,subprocess,numpy as np,soundfile as sf
from numba import njit,prange,set_num_threads
from scipy.ndimage import gaussian_filter,map_coordinates
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,60;DUR=27.6;N=int(DUR*FPS);K=math.radians(74)/H
rng=np.random.default_rng(5);M=2048;CELL=.22;SIZE=M*CELL
def ruido(b,seed):
  r=np.random.default_rng(seed).normal(size=(M//4,M//4));g=gaussian_filter(r,b/4,mode='wrap');g=(g-g.mean())/g.std()
  yy,xx=np.mgrid[0:M,0:M]/4.;return map_coordinates(g,[yy,xx],order=1,mode='grid-wrap').astype(np.float32)
def mapa():
  z,x=np.mgrid[0:M,0:M].astype(np.float32)*CELL
  def cap(n,ang,wa,seed,b):
    a=2*np.pi*(n*(z*math.cos(ang)+0)/SIZE)+0
    u=(n*z/SIZE+round(n*ang)*x/SIZE+wa*ruido(b,seed)*.5)%1
    return np.where(u<.72,np.sin(u/.72*np.pi/2)**1.5,np.cos((u-.72)/.28*np.pi/2)**1.2)
  amp=.65+.35*np.tanh(ruido(130,9))
  h=11*cap(5,.45,.55,1,110)*amp+3.0*cap(13,-.35,.5,2,60)+1.0*ruido(60,3)
  return gaussian_filter(h,1.6,mode='wrap').astype(np.float32)
@njit(fastmath=True)
def bil(h,x,z):
  x/=.22;z/=.22;i=math.floor(x);j=math.floor(z);u=x-i;w=z-j;i=int(i)&2047;j=int(j)&2047;i2=(i+1)&2047;j2=(j+1)&2047
  return (h[j,i]*(1-u)+h[j,i2]*u)*(1-w)+(h[j2,i]*(1-u)+h[j2,i2]*u)*w
@njit(parallel=True,fastmath=True)
def sombra(h,sx,sy,sz):
  o=np.ones((2048,2048),np.float32)
  for j in prange(2048):
    for i in range(2048):
      x=i*.22;z=j*.22;y=h[j,i]+.05;m=1.
      t=.5
      for k in range(70):
        d=y+sy*t-bil(h,x+sx*t,z+sz*t)
        if d<m*t*.05: m=d/(t*.05)
        if m<0:m=0.;break
        t+=.4+t*.05
      o[j,i]=m
  return o
@njit(parallel=True,fastmath=True)
def pinta(h,sh,rip,cx,cy,cz,yaw,pit,sun,cs,ca,cf,fog,lamp,lp,hue,pasos,fz0,fz1,path,out,dep):
  K=math.radians(74)/1920
  for yy in prange(1920):
    p=pit-(yy-960)*K;sp=math.sin(p);cp=math.cos(p)
    for xx in range(1080):
      dep[yy,xx]=1e9
      if p>.30:continue
      a=yaw+(xx-540)*K;dx=math.sin(a)*cp;dz=math.cos(a)*cp;t=.4;hit=False;pt=0.
      for k in range(230):
        d=cy+sp*t-bil(h,cx+dx*t,cz+dz*t)
        if d<.002*t:hit=True;break
        pt=t;t+=max(.02+.0025*t,d*.42)
        if t>330 or (sp>0 and cy+sp*t>16):break
      if not hit:continue
      lo=pt;hi=t
      for k in range(6):
        m=(lo+hi)/2
        if cy+sp*m-bil(h,cx+dx*m,cz+dz*m)<0:hi=m
        else:lo=m
      t=hi;x=cx+dx*t;z=cz+dz*t;y=cy+sp*t;e=.3+.004*t
      nx=bil(h,x-e,z)-bil(h,x+e,z);nz=bil(h,x,z-e)-bil(h,x,z+e);ny=2*e
      r=math.exp(-t*.035)
      if r>.02:
        g=bil(rip,x*3.,z*3.);f=math.cos((z*.92+x*.38+g*.5)*11.)*.17*r;nz+=f*ny;nx+=f*.4*ny
      l=1/math.sqrt(nx*nx+ny*ny+nz*nz);nx*=l;ny*=l;nz*=l
      s=max(0.,nx*sun[0]+ny*sun[1]+nz*sun[2])*bil(sh,x,z)
      gr=1+.05*bil(rip,x*9.,z*9.)*r
      q=0.
      if hue>0 and fz0<z<fz1:
        c=x-(math.sin(z*.13)*.9+path);n=math.floor(z/.62);side=.17 if int(n)&1 else -.17
        ux=(c-side)/.10;uz=(z/.62-n-.5)*.62/.19;q=math.exp(-(ux*ux+uz*uz)**2)*hue
      L=0.
      if lamp>0:
        lx=lp[0]-x;ly=lp[1]-y;lz=lp[2]-z;d2=lx*lx+ly*ly+lz*lz;L=lamp*max(0.,(nx*lx+ny*ly+nz*lz)/math.sqrt(d2))/(.6+d2)
      G=0.
      if pasos>0:
        c=x-(math.sin(z*.13)*.9+path);G=pasos*math.exp(-c*c/(.10+.0005*t*t))*(.6+.4*math.cos(z*1.3))
      F=1-math.exp(-(t*fog)**1.25)
      for c in range(3):
        b=(cs[c]*s+ca[c]*(.55+.45*ny))*gr*(1-.62*q)+(1.,.55,.2)[c]*L+(.45,.8,1.)[c]*G
        out[yy,xx,c]=b*(1-F)+cf[c]*F
      dep[yy,xx]=t
HM=mapa();RIP=ruido(8,21);_sh={}
def sh(sun):
  k=tuple(sun)
  if k not in _sh:_sh[k]=sombra(HM,*sun)
  return _sh[k]
def nrm(a):a=np.array(a,float);return a/np.linalg.norm(a)
def alt(x,z):return bil(HM,float(x),float(z))
def camino(z,p):return math.sin(z*.13)*.9+p
def sm(a,b,t):u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
# --- cielo ---
yy=(np.arange(H)-H/2)*K
_a=np.random.default_rng(3);PS=_a.uniform(-.9,.9,5200);PP=_a.uniform(-.05,1.45,5200);MG=_a.pareto(2.1,5200)*.16+.05;CT=_a.uniform(0,1,5200);FA=_a.uniform(0,6.28,5200)
SH=2100;SW=1500;_n=lambda b,s:gaussian_filter(np.random.default_rng(s).normal(size=(SH//3,SW//3)),b/3)
def _z(a):return (a-a.mean())/a.std()
def vial():
  y,x=np.mgrid[0:SH//3,0:SW//3];x=x/(SW/3)-.5;y=y/(SH/3)
  w=_z(_n(90,1))*.05;c=(x-.55*(y-.45)+w);b=np.exp(-(c/.17)**2);nub=.65+.25*_z(_n(40,2))+.18*_z(_n(14,3));pol=np.clip(_z(_n(30,4))*.7+_z(_n(11,6))*.35+1.6*np.exp(-(c/.05)**2)-.6,0,1.4)
  v=np.clip(b*nub,0,None)*np.exp(-pol*1.1*b);rgb=np.stack([v*.62+.25*v*np.exp(-(c/.08)**2),v*.52,v*.78],-1)
  im=[np.array(Image.fromarray(rgb[:,:,i].astype(np.float32)).resize((SW,SH),Image.BICUBIC)) for i in range(3)];return np.stack(im,-1)
VIA=vial()
POL=(math.radians(0),math.radians(27))
OSA=[(11.06,61.75),(11.03,56.38),(11.9,53.69),(12.26,57.03),(12.9,55.96),(13.4,54.93),(13.79,49.31)]
def osa():
  o=[]
  for ra,de in OSA:
    r=math.radians(90-de)*.66;f=math.radians((ra-12.35)*15);o.append((r*math.sin(f),POL[1]+r*math.cos(f)))
  return o
def px(yaw_,pit_,yaw,pit):return W/2+(yaw_-yaw)/K,H/2-(pit_-pit)/K
def punto(img,x,y,c,r):
  R=int(r*4)+2;i,j=int(x),int(y)
  if not(R<=i<W-R and R<=j<H-R):return
  g=np.mgrid[-R:R+1,-R:R+1];d=(g[1]-(x-i))**2+(g[0]-(y-j))**2
  img[j-R:j+R+1,i-R:i+R+1]+=(np.exp(-d/(r*r))+.12*np.exp(-d/(r*r*7)))[:,:,None]*np.array(c)
def cielo(grad,est,yaw,pit,t,sol=None):
  p=pit-yy;o=np.stack([np.interp(p,[g[0] for g in grad],[g[1][i] for g in grad]) for i in range(3)],-1)[:,None,:].repeat(W,1).astype(np.float32)
  if sol:
    X,Y=px(sol[0],sol[1],yaw,pit);gx=np.arange(W)-X;gy=np.arange(H)-Y;d=np.sqrt(gx[None]**2+gy[:,None]**2)
    o+=np.clip((sol[2]-d)/3,0,1)[:,:,None]*np.array(sol[3])+(np.exp(-d/(sol[2]*1.5))*.55+np.exp(-d/(sol[2]*5))*.25)[:,:,None]*np.array(sol[4])
  if est>0:
    oy=int(round((1.40-pit)/K-H/2));a=(SW-W)//2;ys=np.clip(np.arange(H)+oy,0,SH-1);ext=np.clip(p/.35,0,1)[:,None,None]
    o+=VIA[ys][:,a:a+W]*.62*est*ext
    for i in range(len(PS)):
      x,y=px(PS[i],PP[i],yaw,pit)
      if 0<x<W and 0<y<H:
        m=min(MG[i],1.3)*est*(.8+.2*math.sin(t*3+FA[i]))*min(1,max(.1,PP[i]/.25));punto(o,x,y,(m*(1.1 if CT[i]>.7 else .85),m*.95,m*(.8 if CT[i]>.7 else 1.15)),.8+min(1.3,MG[i])*.95)
  return o
# --- viajero ---
def viajero(alto,t,anda,luz,col):
  S=3;s=alto*S/100;w,h=int(120*s),int(118*s);im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im);c=col+(255,)
  P=lambda *a:[((60+x)*s,(112-y)*s) for x,y in a];b=math.sin(t*5.2)*anda
  d.line(P((-3,28),(-3-9*b,2+max(0,b)*4)),fill=c,width=int(7*s));d.line(P((3,28),(3+9*b,2+max(0,-b)*4)),fill=c,width=int(7*s))
  f=math.sin(t*4)*3
  d.polygon(P((-11,76),(11,76),(15,45),(16+f*.5+3*b,13),(-15+f*.5+3*b,11),(-15,45)),fill=c)
  d.ellipse([P((-8,96))[0],P((8,78))[0]][0]+[P((8,78))[0]][0],fill=c);d.ellipse(P((-10,99))[0]+P((10,88))[0],fill=c)
  d.polygon(P((-7,84),(7,82),(9,74),(-22-f*2,68+f),(-34-f*3,60+f*2),(-12,74)),fill=c)
  d.line(P((9,72),(21,56),(24,58)),fill=c,width=int(5*s));d.line(P((24,58),(24,50)),fill=c,width=int(1.3*s))
  d.rounded_rectangle(P((20,50))[0]+P((28,37))[0],int(2*s),fill=(int(60+195*luz),int(45+165*luz),int(30+70*luz),255),outline=c,width=int(1.4*s))
  return im.resize((w//S,h//S),Image.LANCZOS),(24*alto/100,43*alto/100)
FN='/usr/share/fonts/truetype/google-fonts/';_f={}
def F(s,n='Lora-Variable.ttf'):
  if (s,n) not in _f:
    f=ImageFont.truetype(FN+n,s)
    try:f.set_variation_by_axes([700])
    except Exception:pass
    _f[(s,n)]=f
  return _f[(s,n)]
SUB=[(.0,2.9,['Imagina que te pierdes','en el desierto']),(3.05,3.85,['Sin móvil.']),(3.85,4.6,['Sin mapa.']),(4.6,5.5,['Sin nadie.']),(5.7,8.2,['El viento ha borrado','hasta tus huellas']),(8.6,11.0,['Y se apaga','tu última luz']),(12.3,13.8,['Miras arriba…']),(14.1,16.5,['El mapa llevaba ahí','toda la vida']),
 (16.9,19.6,['«Él hizo las estrellas','para que os guiéis por ellas']),(19.6,22.8,['en las tinieblas','de la tierra y del mar»']),(23.1,24.75,['A veces hay que','quedarse a oscuras…']),(24.75,27.6,['para ver el camino'])]
AT=nrm((-.30,.17,.94));NO=nrm((.55,.5,.2));AM=nrm((.62,.24,.75))
P0=6.0;Z0=60.
def cuadro(f):
  t=f/FPS;out=np.zeros((H,W,3),np.float32);dep=np.zeros((H,W),np.float32);z3=np.zeros(3);dark=1.;Z=np.array
  if t<8.35:                     # atardecer y tormenta de arena
    st=sm(5.3,6.6,t);cz=Z0+t*.5;zt=Z0+11.5+t*.75;xt=camino(zt,P0);cx=camino(cz,P0)+.5;cy=alt(cx,cz)+2.1;yaw=math.atan2(xt-cx,zt-cz)*.8;pit=.03+.02*math.sin(t*.4)
    fogc=(1-st)*Z([1.0,.52,.30])+st*Z([.80,.47,.26]);grad=[(-.1,fogc),(.06,(1-st)*Z([1.,.56,.32])+st*Z([.78,.46,.26])),(.3,(1-st)*Z([.80,.30,.36])+st*Z([.62,.35,.22])),(.75,(1-st)*Z([.20,.12,.36])+st*Z([.40,.23,.17]))]
    out[:]=cielo(grad,0,yaw,pit,t,(-.20,.155,150,(.9*(1-.6*st),.62*(1-.6*st),.30*(1-.6*st)),(.9,.42,.15)))
    pinta(HM,sh(AT),RIP,cx,cy,cz,yaw,pit,AT,Z([1.75,.80,.34]),Z([.30,.16,.23]),fogc,.006+.035*st,0.,z3,1-sm(5.9,7.9,t),0.,Z0-5,zt-.2,P0,out,dep)
    luz=1.;col=(38,16,28)
  elif t<12.0:                   # de noche, la luz se apaga
    u=t-8.35;cz=Z0+34+u*.12;zt=Z0+39.3+u*.35;xt=camino(zt,P0);cx=xt-1.0;cy=alt(cx,cz)+1.25;yaw=math.atan2(xt-cx,zt-cz)*.75;pit=.05
    fl=1.0+.12*math.sin(t*23)+.1*math.sin(t*37)
    if t>9.9:fl*=(.35+.65*(math.sin(t*41)>-.2))*(1-.5*sm(9.9,10.7,t))
    if t>10.75:fl=0.
    luz=fl;fogc=Z([.030,.045,.095]);amb=1-.75*sm(10.7,10.9,t)
    grad=[(-.1,fogc*1.3),(.1,fogc*1.2),(.5,fogc*.6)];out[:]=cielo(grad,.10,yaw,pit,t)
    pinta(HM,sh(NO),RIP,cx,cy,cz,yaw,pit,NO,Z([.05,.075,.15])*amb,Z([.035,.05,.10])*amb,fogc*amb,.012,2.6*fl,Z([xt+.42,alt(xt,zt)+.85,zt-.25]),0.,0.,0.,0.,P0,out,dep);col=(9,9,18) if fl==0 else (34,20,16)
    dark=1-.75*sm(10.75,10.95,t)
  elif t<22.95:                  # mirar arriba
    u=t-12;pt=sm(12.2,15.0,t);cz=Z0+34;zt=Z0+44+u*.12;xt=camino(zt,P0);cx=xt-.5;cy=alt(cx,cz)+1.5;yaw=.0;pit=.04+.44*pt-.03*sm(19,22.9,t);luz=0
    k=sm(12.0,14.2,t);fogc=Z([.055,.085,.19])*k;grad=[(-.1,fogc*1.5),(.08,Z([.075,.12,.26])*k),(.45,Z([.030,.045,.125])*k),(1.2,Z([.014,.018,.06])*k)]
    out[:]=cielo(grad,k,yaw,pit,t);gl=sm(18.2,20.2,t)
    pinta(HM,sh(NO),RIP,cx,cy,cz,yaw,pit,NO,Z([.12,.18,.36])*k,Z([.06,.09,.19])*k,fogc,.010,0.,z3,0.,.75*gl,0.,0.,P0,out,dep);col=(5,7,18)
  else:                          # amanecer: el camino
    u=t-22.95;a=sm(23.2,26.6,t);cz=Z0+118+u*.45;zt=cz+18+u*.35;xt=camino(zt,P0);cx=camino(cz,P0)-.3;cy=alt(cx,cz)+2.3;yaw=math.atan2(xt-cx,zt-cz)*.7;pit=-.14;luz=0
    fogc=(1-a)*Z([.16,.17,.33])+a*Z([1.0,.66,.46]);grad=[(-.1,fogc),(.05,fogc*1.05),(.25,(1-a)*Z([.09,.11,.28])+a*Z([.72,.50,.60])),(.8,(1-a)*Z([.03,.04,.14])+a*Z([.24,.32,.62]))]
    out[:]=cielo(grad,.8*(1-a),yaw,pit,t,(.12,-.03+.11*a,95,(1.*a,.85*a,.55*a),(1.*a,.55*a,.25*a)))
    pinta(HM,sh(AM),RIP,cx,cy,cz,yaw,pit,AM,Z([2.7,1.45,.72])*a,(1-a)*Z([.10,.13,.27])+a*Z([.36,.27,.36]),fogc,.0065,0.,z3,.9,.55*(1-a*.7),Z0-5,zt-.2,P0,out,dep);col=(int(12+30*a),int(14+12*a),int(30+8*a))
  # viajero (con oclusión de dunas)
  dd=math.hypot(xt-cx,zt-cz);yt=alt(xt,zt);X,Y=px(math.atan2(xt-cx,zt-cz),math.atan2(yt-cy,dd),yaw,pit);al=max(20,1.78/dd/K*1.15)
  im8=np.clip(out,0,None)
  sp,(lx,ly)=viajero(al,t,.0 if 12<t<22.95 else 1.,luz if t<12 else 0,col);x0=int(X-sp.width/2);y0=int(Y-sp.height*112/118)
  if t<12 and luz>0:
    LX=X+lx;LY=Y-ly;gx=(np.arange(W)-LX)[None]**2;gy=(np.arange(H)-LY)[:,None]**2;q=al*.55;im8+=(np.exp(-(gx+gy)/(q*q))*.75+np.exp(-np.sqrt(gx+gy)/(q*2))*.22)[:,:,None]*np.array([1.,.55,.18])*luz*(.55 if t<8.35 else 1.)
  xa,ya,xb,yb=max(0,x0),max(0,y0),min(W,x0+sp.width),min(H,y0+sp.height)
  if xb>xa and yb>ya:
    a=np.array(sp,np.float32)[ya-y0:yb-y0,xa-x0:xb-x0]/255;vis=(dep[ya:yb,xa:xb]>dd-.7)[:,:,None];al_=a[:,:,3:]*vis;im8[ya:yb,xa:xb]=im8[ya:yb,xa:xb]*(1-al_)+a[:,:,:3]*al_*1.2
  # constelación
  if 14<t<22.95:
    o=osa();L=[(0,1),(1,2),(2,3),(3,0),(3,4),(4,5),(5,6)];ov=Image.new('L',(W,H));d=ImageDraw.Draw(ov);pts=[px(a,b,yaw,pit) for a,b in o];po=px(*POL,yaw,pit)
    for i,(a,b) in enumerate(L):
      k=sm(14.2+i*.22,14.6+i*.22,t)
      if k>0:A,B=pts[a],pts[b];d.line([A,(A[0]+(B[0]-A[0])*k,A[1]+(B[1]-A[1])*k)],fill=170,width=4)
    k=sm(16.9,18.2,t)
    if k>0:
      A,B=pts[1],po
      for j in range(40):
        if j/40<k and j%2==0:d.line([(A[0]+(B[0]-A[0])*j/40,A[1]+(B[1]-A[1])*j/40),(A[0]+(B[0]-A[0])*(j+1)/40,A[1]+(B[1]-A[1])*(j+1)/40)],fill=230,width=5)
    k=sm(18.2,19.6,t)
    if k>0:
      hy=min(1320,px(0,.0,yaw,pit)[1])
      d.line([po,(po[0],po[1]+(hy-po[1])*k)],fill=150,width=4)
    m=np.array(ov,np.float32)/255;g=np.array(ov.filter(ImageFilter.GaussianBlur(9)),np.float32)/255;im8+=(m*.8+g*1.5)[:,:,None]*np.array([.55,.85,1.])
    for i,p in enumerate(pts):
      k=sm(13.6+i*.1,14.2+i*.1,t);punto(im8,*p,(k*1.2,k*1.3,k*1.5),6)
    k=sm(17.7,18.3,t);punto(im8,*po,(1.4*k,1.35*k,1.1*k),11+2*math.sin(t*5))
  # arena al viento
  if 5.3<t<8.35:
    s=sm(5.3,6.4,t);r=np.random.default_rng(8);ov=Image.new('L',(W,H));d=ImageDraw.Draw(ov)
    for i in range(420):
      sp_=r.uniform(1500,3800);x=(r.uniform(0,W+500)+t*sp_)%(W+500)-250;y=r.uniform(0,H)+30*math.sin(t*3+i);l=sp_*.03;d.line([(x,y),(x+l,y-l*.10)],fill=int(r.uniform(50,190)*s),width=int(r.integers(1,5)))
    im8+=np.array(ov.filter(ImageFilter.GaussianBlur(1.6)),np.float32)[:,:,None]/255*np.array([.95,.66,.38])*.8
  im8*=dark
  # grano, viñeta, tono
  vg=1-.33*(((np.arange(W)-W/2)/W*1.3)[None]**2+((np.arange(H)-H/2)/H*1.3)[:,None]**2)*1.6
  im8=1-np.exp(-im8*1.25*vg[:,:,None]) if True else im8
  im8=np.clip(im8*1.12,0,1)**(1/1.18);im8+=np.random.default_rng(f).normal(0,.011,(H,W,1))
  if abs(t-8.35)<.2:im8*=min(1,abs(t-8.35)/.2)
  if 22.6<t<23.3:im8*=min(1,abs(t-22.95)/.33+.05)
  im=Image.fromarray((np.clip(im8,0,1)*255).astype('uint8')).convert('RGBA')
  tx=Image.new('RGBA',(W,H));d=ImageDraw.Draw(tx)
  if t<2.95:
    a=255 if t<2.6 else int(255*(2.95-t)/.35);d.text((W/2,330),'¿Sabrías volver',font=F(112),fill=(255,255,255,a),anchor='mm');d.text((W/2,460),'a casa?',font=F(112),fill=(255,226,150,a),anchor='mm')
  for a0,b0,ls in SUB:
    if a0<=t<b0:
      a=min(1,(t-a0)/.2+(.99 if a0==0 else 0),(b0-t)/.15);q='«' in ls[0] or '»' in ls[-1]
      for j,z in enumerate(ls):d.text((W/2,1400+j*88),z,font=F(70),fill=((255,232,170) if q or b0>27 else (255,255,255))+(int(255*a),),anchor='mm')
      if q:d.text((W/2,1570),'Corán 6:97',font=F(46),fill=(255,255,255,int(225*a)),anchor='mm')
  if t>25.4:
    a=int(255*sm(25.4,25.8,t));d.text((W/2,235),'¿Qué te guio a ti',font=F(80),fill=(255,255,255,a),anchor='mm');d.text((W/2,333),'cuando estabas perdido?',font=F(80),fill=(255,255,255,a),anchor='mm')
  sd=Image.new('RGBA',(W,H),(0,0,0,0));al_=tx.split()[3].filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(255,int(v*1.7)));sd.putalpha(al_.point(lambda v:int(v*.8)))
  im=Image.alpha_composite(Image.alpha_composite(im,sd),tx).convert('RGB');return im
def audio():
  sr=44100;n=int(DUR*sr);T=np.arange(n)/sr;r=np.random.default_rng(2)
  from scipy.signal import butter,sosfilt,fftconvolve
  w=r.normal(size=n);lo=sosfilt(butter(2,[120,420],'band',fs=sr,output='sos'),w);hi=sosfilt(butter(2,[500,1500],'band',fs=sr,output='sos'),w)
  e=np.interp(T,[0,5,6.4,8,8.5,10.7,11.2,13,16,23,25,27.6],[.10,.12,.22,.22,.09,.08,.02,.02,.035,.04,.10,.06])*(1+.35*np.sin(T*1.3)+.2*np.sin(T*2.9));o=lo*e+hi*e*.45*(1+.5*np.sin(T*.9))
  def add(t,x,g=1):i=int(t*sr);x=x[:n-i];o[i:i+len(x)]+=g*x
  t=.3
  while t<5.3:
    x=r.normal(size=2600);x=np.convolve(x,np.ones(6)/6,'same')*np.exp(-np.arange(2600)/600);add(t,x,.07);t+=.6
  def cam(f,g,du=2.6):x=np.arange(int(du*sr))/sr;return g*(np.sin(6.283*f*x)+.4*np.sin(6.283*2.01*f*x)*np.exp(-x*3))*np.exp(-x*2.1)
  x=r.normal(size=5000)*np.exp(-np.arange(5000)/900);add(10.75,np.convolve(x,np.ones(9)/9,'same'),.22)
  for i,f in enumerate((523,587,659,784,880,1047,1175)):add(13.6+i*.18,cam(f,.045))
  add(17.9,cam(1319,.07,3));add(18.2,cam(659,.05,3));add(23.9,cam(392,.06,3));add(25.4,cam(784,.05,2))
  vo=np.zeros(n)
  for s,k in zip((.25,3.1,5.75,8.6,12.35,14.0,16.02,16.95,19.75,23.15),('1','2','3','4','5','6','7a','7b','7c','8')):
    a=sf.read(f'h2/p/{k}.wav')[0];i=int(s*sr);vo[i:i+len(a)]+=a
  du=np.convolve(np.abs(vo),np.ones(8000)/8000,'same');o*=1/(1+12*du)
  ir=r.normal(size=int(1.4*sr))*np.exp(-np.arange(int(1.4*sr))/sr*4.5);ir=sosfilt(butter(2,2600,fs=sr,output='sos'),ir);ir/=np.sqrt((ir**2).sum());o+=vo*1.3+fftconvolve(vo,ir)[:n]*.13
  o[-7000:]*=np.linspace(1,0,7000);sf.write('h2/a.wav',np.tanh(o),sr)
if __name__=='__main__':
  if sys.argv[1]=='muestra':
    os.makedirs('mh',exist_ok=True);[os.remove('mh/'+x) for x in os.listdir('mh')]
    import time
    for s in map(float,sys.argv[2:]):q=time.time();cuadro(int(s*60)).save(f'mh/{int(s*60):04d}.png');print(s,round(time.time()-q,2),flush=True)
  elif sys.argv[1]=='tramo':
    set_num_threads(1);a,b=int(sys.argv[2]),int(sys.argv[3]);o=f'h2/v{a:04d}.mp4'
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 60 -i - -c:v libx264 -preset veryfast -threads 1 -crf 17 -pix_fmt yuv420p h2/tmp{a}.mp4'.split(),stdin=subprocess.PIPE)
    for f in range(a,b):p.stdin.write(cuadro(f).tobytes())
    p.stdin.close();assert p.wait()==0;os.rename(f'h2/tmp{a}.mp4',o)
  elif sys.argv[1]=='audio':audio()
