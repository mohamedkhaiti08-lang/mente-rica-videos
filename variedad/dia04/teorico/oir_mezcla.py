import sys;sys.path.insert(0,'/home/claude/mente-rica-videos/variedad/dia01');sys.path.insert(0,'/home/claude/w4t')
from voz2 import oye;import soundfile as sf,numpy as np,librosa
from tl import VOZ
x,sr=sf.read(sys.argv[1] if len(sys.argv)>1 else '/home/claude/w4t/mezcla.wav');x=x.mean(1) if x.ndim>1 else x
ks=list(VOZ)
for j,k in enumerate(ks):
  a=VOZ[k][0]-0.1;b=(VOZ[ks[j+1]][0]-0.05) if j+1<len(ks) else a+3.4
  s=x[int(a*sr):int(b*sr)].astype(np.float32);s=librosa.resample(s,orig_sr=sr,target_sr=16000)
  s=np.concatenate([np.zeros(8000,np.float32),s,np.zeros(16000,np.float32)])
  print(k,'|',oye(s,16000),'|',VOZ[k][1])
