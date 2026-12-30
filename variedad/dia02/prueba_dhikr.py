import sys;sys.path.insert(0,'/home/claude/mente-rica-videos/variedad/dia01')
from voz2 import *;import soundfile as sf
for i,t in enumerate(['Subjanalá ua bijamdihi.','Subhanalá wa bihamdihi.','Subjánal-lá, ua bijámdih.','Subhána-lláhi wa bi-hámdihi.']):
  for sid in (8,5):
    x,sr=di(t,sid,1.0);sf.write(f'd{i}_{sid}.wav',x,sr);print(i,sid,round(len(x)/sr,2),oye(x,sr))
