# Voz día 3 halal (papel recortado, la gente de la cueva): narrador mayor (hablante 9, pausado) + dos jóvenes (8 y 7) en diálogo.
# Varias tomas por frase; se queda la que Whisper entiende mejor.
import sys;sys.path.insert(0,'/home/claude/mente-rica-videos/variedad/dia01')
from voz2 import *;import soundfile as sf,os,difflib,re
n=lambda s:re.sub(r'[^a-záéíóúñü ]','',s.lower()).strip()
L=[('01',9,'Fue a comprar comida... con una moneda de hace trescientos nueve años.',4.2),
('02',9,'Unos jóvenes huyeron a esta cueva por su fe.',2.7),
('03',9,'Alá los durmió. Y el sol, al salir y al ponerse, se apartaba de ellos.',4.0),
('04',9,'Así pasaron trescientos nueve años.',2.2),
('05',8,'¿Cuánto tiempo hemos dormido?',1.7),
('06',7,'Un día... o parte de un día.',1.9),
('07',9,'Mandaron a uno con su moneda de plata... pero todo había cambiado.',3.7),
('08',9,'Así, Alá hizo que los encontraran: Su promesa es verdad.',3.2),
('09',9,'Si despertaras trescientos nueve años después, ¿qué preguntarías primero?',3.7)]
sel=sys.argv[1:]
for k,sid,t,mx in L:
  if sel and k not in sel:continue
  best=None;v=0.98
  for i in range(5):
    x,sr=di(t,sid,v*(1+.03*(i%3)),24+4*(i%3));du=len(x)/sr
    while du>mx and v<1.4:v*=1.04;x,sr=di(t,sid,v,24+4*(i%3));du=len(x)/sr
    h=oye(x,sr);q=difflib.SequenceMatcher(None,n(h),n(t)).ratio()
    if best is None or q>best[0]+.01:best=(q,x,h,du,v)
  sf.write(f'/home/claude/w3/v/{k}.wav',best[1],sr);print(k,round(best[0],2),round(best[3],2),round(best[4],2),'|',best[2],flush=True)
