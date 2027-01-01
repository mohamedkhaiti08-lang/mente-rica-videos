# Transcribe la mezcla final por tramos (una frase cada vez) para comprobar que la voz se entiende sobre el ambiente.
import sys;sys.path.insert(0,'/home/claude/mente-rica-videos/variedad/dia01')
import sherpa_onnx as so,numpy as np,soundfile as sf,librosa,glob
sys.path.insert(0,'/home/claude/mente-rica-videos/variedad/dia03/teorico')
from tl import *
W=glob.glob('/root/kok/sherpa-onnx-whisper-base')[0]+'/base-'
R=so.OfflineRecognizer.from_whisper(encoder=W+'encoder.int8.onnx',decoder=W+'decoder.int8.onnx',tokens=W+'tokens.txt',language='es')
x,sr=sf.read(sys.argv[1] if len(sys.argv)>1 else '/home/claude/w3t/mezcla.wav')
if x.ndim>1:x=x.mean(1)
for k,t0 in VOZ.items():
  a=x[int((t0-.1)*sr):int((t0+dur(k)+.2)*sr)].astype(np.float32);a=librosa.resample(a,orig_sr=sr,target_sr=16000)
  s=R.create_stream();s.accept_waveform(16000,a);R.decode_stream(s);print(k,'|',s.result.text,flush=True)
