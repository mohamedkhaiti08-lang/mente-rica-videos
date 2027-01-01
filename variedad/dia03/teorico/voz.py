# Voz Teórico B día 3 (cámara de salpicadero). Conductor: hablante 5. Narradora: hablante 2.
# Varias tomas por frase; se queda la que Whisper entiende mejor.
import sys;sys.path.insert(0,'/home/claude/mente-rica-videos/variedad/dia01')
from voz2 import *;import soundfile as sf,os,difflib,re
n=lambda s:re.sub(r'[^a-záéíóúñü ]','',s.lower()).strip()
C,N=5,2
L=[('d1','Treinta por hora, calle vacía. Todo tranquilo.',C,1.0,2.9),
('n1','¡Pausa! ¿Qué pasa en el siguiente segundo?',N,1.05,2.5),
('n2','¿A, be... o ce?',N,1.0,1.7),
('n2b','Tres... dos... uno.',N,1.0,2.0),
('d2','¡Uf!',C,1.0,0.8),
('n3','¿Nada?',N,0.95,0.9),
('n4','Detrás de un balón casi siempre va un niño.',N,1.0,3.0),
('n5','Por eso la norma pide ir despacio... y parar, si hace falta.',N,1.0,4.3),
('n6','¿Qué otra pista has visto justo antes de que saliera alguien?',N,1.0,3.3)]
sel=sys.argv[1:]
for k,t,s,v,mx in L:
  if sel and k not in sel:continue
  best=None
  for i in range(4):
    vv=v*(1+.03*(i%2));x,sr=di(t,s,vv,24+4*i);du=len(x)/sr
    while du>mx and vv<1.45:vv*=1.05;x,sr=di(t,s,vv,24+4*i);du=len(x)/sr
    h=oye(x,sr);q=difflib.SequenceMatcher(None,n(h),n(t)).ratio()
    if best is None or q>best[0]+.01:best=(q,x,h,du,vv)
  sf.write(f'/home/claude/w3t/v/{k}.wav',best[1],sr);print(k,round(best[0],2),round(best[3],2),round(best[4],2),'|',best[2],flush=True)
