# uso: voz_pro.sh entrada.wav salida.wav
ffmpeg -v error -y -i "$1" -af "highpass=f=75,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3,treble=g=2:f=8500,acompressor=threshold=-21dB:ratio=3:attack=6:release=120:makeup=2.2,alimiter=limit=0.85" -ar 44100 -ac 1 "$2"
