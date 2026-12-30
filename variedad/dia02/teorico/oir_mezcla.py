# Comprueba la voz en la mezcla final: transcribe con Whisper cada tramo de frase.
import sys, glob, numpy as np, soundfile as sf, sherpa_onnx as so
sys.path.insert(0, '/home/claude/mente-rica-videos/variedad/dia02/teorico'); from tl import *
W = glob.glob('/root/kok/sherpa-onnx-whisper-base')[0] + '/base-'
R = so.OfflineRecognizer.from_whisper(encoder=W + 'encoder.int8.onnx', decoder=W + 'decoder.int8.onnx', tokens=W + 'tokens.txt', language='es')
x, sr = sf.read(sys.argv[1]); x = x.mean(1) if x.ndim > 1 else x
for k, who, t0, txt, _ in VOZ:
    seg = x[int((t0 - .05) * sr):int((t0 + DURV[k] + .15) * sr)].astype(np.float32)
    s = R.create_stream(); s.accept_waveform(sr, seg); R.decode_stream(s); print(k, '|', txt, '=>', s.result.text)
