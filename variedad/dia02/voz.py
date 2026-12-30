# Voz día 2 halal: hablante 5 (hombre, presentador enérgico, seco, sin eco). Varias tomas por frase, elige la que Whisper entiende mejor.
import sys;sys.path.insert(0,'/home/claude/mente-rica-videos/variedad/dia01')
from voz2 import *;import soundfile as sf,os,difflib,re
n=lambda s:re.sub(r'[^a-záéíóúñü ]','',s.lower()).strip()
L=[('01','Esta mancha es un pecado.',1.7),('02','Tres cosas la borran... y la última no la ves venir.',2.9),
('03','Número tres: las cinco oraciones.',2.0),('04','Es como bañarte en un río cinco veces al día. ¿Quedaría algo sucio?',3.9),
('05','Número dos: lo que te duele.',1.7),('06','El cansancio, la tristeza... hasta una espina que se te clava borra pecados.',4.3),
('07','Y el número uno...',1.4),('08','lo tienes en la mano ahora mismo.',1.9),
('09','Lo siguiente que hagas. Dice el Corán: las buenas obras borran las malas.',4.3),
('10','Hoy acaba el año. ¿Qué buena obra vas a hacer esta noche?',3.3)]
sel=sys.argv[1:] 
os.makedirs('/home/claude/w2/v',exist_ok=True)
for k,t,mx in L:
  if sel and k not in sel:continue
  best=None;v=1.05
  for i in range(5):
    x,sr=di(t,5,v*(1+.025*(i%3)),24+4*(i%3));du=len(x)/sr
    while du>mx and v<1.4:v*=1.04;x,sr=di(t,5,v,24+4*(i%3));du=len(x)/sr
    h=oye(x,sr);q=difflib.SequenceMatcher(None,n(h),n(t)).ratio()
    if best is None or q>best[0]+.01:best=(q,x,h,du,v)
  sf.write(f'/home/claude/w2/v/{k}.wav',best[1],sr);print(k,round(best[0],2),round(best[3],2),round(best[4],2),'|',best[2],flush=True)
