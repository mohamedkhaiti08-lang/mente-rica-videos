# Voz Teórico B día 2 (chat alumna-profesor). Alumna: hablante 3 (mujer joven). Profesor: hablante 7 (hombre).
# Varias tomas por frase; se queda la que Whisper entiende mejor.
import sys;sys.path.insert(0,'/home/claude/mente-rica-videos/variedad/dia01')
from voz2 import *;import soundfile as sf,os,difflib,re
n=lambda s:re.sub(r'[^a-záéíóúñü ]','',s.lower()).strip()
A,P=3,7
L=[('s1','¡Profe! ¡Ya llevo dos semanas con el carnet!',A,1.05,2.5),
('t1','¡Qué bien, Lucía! ¿Y qué tal?',P,1.0,1.9),
('s2','Genial. Mira, de paseo.',A,1.0,1.7),
('t2','¿Me estás escribiendo desde el coche?',P,1.05,2.0),
('s3','Tranqui, estoy parada en un semáforo en rojo.',A,1.05,2.5),
('t3','Parada en un semáforo, sigues al volante.',P,1.0,2.3),
('t4','Móvil en la mano: seis puntos menos y doscientos euros.',P,1.05,3.2),
('s4','Uy... se ha puesto verde.',A,1.0,1.6),
('t5','¡Suelta el móvil!',P,1.1,1.1),
('q','Y tú, ¿lo has cogido alguna vez en un semáforo? Sé sincero.',P,1.0,3.4)]
sel=sys.argv[1:]
for k,t,s,v,mx in L:
  if sel and k not in sel:continue
  best=None
  for i in range(4):
    vv=v*(1+.03*(i%2));x,sr=di(t,s,vv,24+4*i);du=len(x)/sr
    while du>mx and vv<1.45:vv*=1.05;x,sr=di(t,s,vv,24+4*i);du=len(x)/sr
    h=oye(x,sr);q=difflib.SequenceMatcher(None,n(h),n(t)).ratio()
    if best is None or q>best[0]+.01:best=(q,x,h,du,vv)
  sf.write(f'/home/claude/w2t/v/{k}.wav',best[1],sr);print(k,round(best[0],2),round(best[3],2),round(best[4],2),'|',best[2],flush=True)
