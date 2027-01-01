# Render reanudable por tramos de 240 fotogramas (2 procesos) y unión con el sonido.
cd "$(dirname "$0")"; O=/home/claude/w4/seg; mkdir -p $O
NF=$(python3 -c "from tl import *;print(int(round(DUR*FPS)))")
NT=$(( (NF+239)/240 ))
tramo(){ c=$1; while [ $c -lt $NT ]; do a=$((c*240)); b=$(((c+1)*240)); [ $b -gt $NF ] && b=$NF; [ -s $O/c$c.ok ] || { python3 vidrio.py $a $b $O/c$c.mp4 > $O/c$c.log 2>&1 && echo ok > $O/c$c.ok; }; c=$((c+2)); done; }
tramo 0 & tramo 1 & wait
ls $O/c*.mp4 | sort -V | sed "s/^/file '/; s/$/'/" > $O/lista.txt
ffmpeg -v error -y -f concat -safe 0 -i $O/lista.txt -i /home/claude/w4/mezcla.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 18 -maxrate 16M -bufsize 24M -pix_fmt yuv420p -r 60 -c:a aac -b:a 192k -t $(python3 -c "from tl import *;print(DUR)") -movflags +faststart /home/claude/w4/final.mp4 && echo FIN
