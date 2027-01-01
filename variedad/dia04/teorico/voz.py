# Voz Teórico B día 4 (pizarra: rotondas). Profesora: hablante 1 (Supertonic 3), rápida y expresiva.
import sys;sys.path.insert(0,'/home/claude/mente-rica-videos/variedad/dia01')
from voz2 import *;import soundfile as sf,difflib,re
n=lambda s:re.sub(r'[^a-záéíóúñü ]','',s.lower()).strip()
P=1
L=[('l1','Rotondas en quince segundos. ¡Ya!',1.1,2.2),
('l2','El rosa quiere entrar. El blanco ya está dentro.',1.12,2.8),
('l3','Pasa el de dentro. Siempre.',1.05,1.8),
('l4','Ahora, dos carriles.',1.05,1.4),
('l5','Tú, por dentro, quieres salir. Él sigue por fuera.',1.12,3.0),
('l6','¿Quién pasa?',1.0,1.0),
('l7','¡Él! Cambias de carril: te toca ceder.',1.08,2.4),
('l8','¡Tiempo!',1.0,0.8),
('l9','Truco: ponte por fuera antes de tu salida.',1.1,2.6),
('l10','¿No te da tiempo? Otra vuelta. Sin drama.',1.08,2.6),
('l11','Vas a la tercera salida. ¿Tú por qué carril entras?',1.08,3.0)]
sel=sys.argv[1:]
for k,t,v,mx in L:
  if sel and k not in sel:continue
  best=None
  for i in range(4):
    vv=v*(1+.03*(i%2));x,sr=di(t,P,vv,24+4*i);du=len(x)/sr
    while du>mx and vv<1.45:vv*=1.05;x,sr=di(t,P,vv,24+4*i);du=len(x)/sr
    h=oye(x,sr);q=difflib.SequenceMatcher(None,n(h),n(t)).ratio()
    if best is None or q>best[0]+.01:best=(q,x,h,du,vv)
  sf.write(f'/home/claude/w4t/v/{k}.wav',best[1],sr);print(k,round(best[0],2),round(best[3],2),round(best[4],2),'|',best[2],flush=True)
