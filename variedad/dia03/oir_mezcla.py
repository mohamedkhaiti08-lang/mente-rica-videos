# Transcribe la mezcla final por tramos (cada frase) con Whisper para comprobar que se entiende.
import sys; sys.path.insert(0, '/home/claude/mente-rica-videos/variedad/dia01')
import soundfile as sf, numpy as np, glob, sherpa_onnx as so
from tl import *
W = glob.glob('/root/kok/sherpa-onnx-whisper-base')[0] + '/base-'
R = so.OfflineRecognizer.from_whisper(encoder=W + 'encoder.int8.onnx', decoder=W + 'decoder.int8.onnx', tokens=W + 'tokens.txt', language='es')
x, sr = sf.read(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/w3/mezcla.wav', dtype='float32')
if x.ndim > 1: x = x.mean(1)
for k in TXT:
    a, b = int((INI[k] - .1) * sr), int((INI[k] + DURV[k] + .05) * sr)
    s = R.create_stream(); s.accept_waveform(sr, x[a:b]); R.decode_stream(s); print(k, '|', s.result.text, '|', TXT[k])
