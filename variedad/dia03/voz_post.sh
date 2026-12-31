# Postproducción de voz día 3: ecualización/compresión (voz_pro.sh) + eco de cueva en las frases que suenan dentro (02-06).
mkdir -p /home/claude/w3/vp
for k in 01 02 03 04 05 06 07 08 09; do
  bash /home/claude/mente-rica-videos/variedad/dia01/voz_pro.sh /home/claude/w3/v/$k.wav /tmp/vp_$k.wav
  case $k in
    05|06) ffmpeg -v error -y -i /tmp/vp_$k.wav -af "aecho=0.8:0.55:70|140|230:0.32|0.2|0.12" -ar 44100 /home/claude/w3/vp/$k.wav;;
    02|03) ffmpeg -v error -y -i /tmp/vp_$k.wav -af "aecho=0.8:0.6:90|180:0.18|0.09" -ar 44100 /home/claude/w3/vp/$k.wav;;
    *) cp /tmp/vp_$k.wav /home/claude/w3/vp/$k.wav;;
  esac
done
