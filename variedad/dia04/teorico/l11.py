import sys;sys.path.insert(0,'/home/claude/mente-rica-videos/variedad/dia01')
from voz2 import *;import soundfile as sf,difflib,re
n=lambda s:re.sub(r'[^a-záéíóúñü ]','',s.lower()).strip()
t='Vas a la tercera salida. ¿Tú por qué carril entras?'
best=None
for i,(sp,ps) in enumerate([(1.0,32),(1.04,32),(1.0,40),(1.06,28),(0.98,36),(1.02,44)]):
  x,sr=di(t,1,sp,ps);p=np.concatenate([np.zeros(sr//2,np.float32),x,np.zeros(sr,np.float32)])
  h=oye(p,sr);q=difflib.SequenceMatcher(None,n(h),n(t)).ratio();print(i,round(q,2),round(len(x)/sr,2),h,flush=True)
  if best is None or q>best[0]:best=(q,x)
sf.write('v/l11.wav',best[1],sr)
