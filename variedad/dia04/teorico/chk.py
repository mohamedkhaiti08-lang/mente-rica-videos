import sys;sys.path.insert(0,'/home/claude/mente-rica-videos/variedad/dia01')
from voz2 import oye;import soundfile as sf,numpy as np
for k in sys.argv[1:]:
  x,sr=sf.read(f'v/{k}.wav',dtype='float32');x=np.concatenate([np.zeros(sr//2,np.float32),x,np.zeros(sr,np.float32)]);print(k,len(x)/sr,oye(x,sr))
