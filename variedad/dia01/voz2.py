import sherpa_onnx as so,numpy as np,glob
D=glob.glob('/root/kok/sherpa-onnx-supertonic*')[0]+'/'
def tts():
  c=so.OfflineTtsConfig();s=c.model.supertonic
  s.duration_predictor=D+'duration_predictor.int8.onnx';s.text_encoder=D+'text_encoder.int8.onnx';s.vector_estimator=D+'vector_estimator.int8.onnx';s.vocoder=D+'vocoder.int8.onnx';s.tts_json=D+'tts.json';s.unicode_indexer=D+'unicode_indexer.bin';s.voice_style=D+'voice.bin'
  c.model.num_threads=2;return so.OfflineTts(c)
T=tts()
def di(txt,sid,speed=1.0,pasos=24):
  g=so.GenerationConfig();g.sid=sid;g.speed=speed;g.num_steps=pasos;g.extra={'lang':'es'}
  a=T.generate(txt,g);x=np.array(a.samples,np.float32);i=np.where(abs(x)>.004)[0];return x[max(0,i[0]-400):i[-1]+5000],a.sample_rate
W=glob.glob('/root/kok/sherpa-onnx-whisper-base')[0]+'/base-'
R=so.OfflineRecognizer.from_whisper(encoder=W+'encoder.int8.onnx',decoder=W+'decoder.int8.onnx',tokens=W+'tokens.txt',language='es')
def oye(x,sr):s=R.create_stream();s.accept_waveform(sr,x);R.decode_stream(s);return s.result.text
def tono(x,sr):
  import librosa
  f=librosa.pyin(x,fmin=60,fmax=350,sr=sr)[0];f=f[~np.isnan(f)];return round(float(np.median(f))),round(float(12*np.log2(np.percentile(f,90)/np.percentile(f,10))),1)
