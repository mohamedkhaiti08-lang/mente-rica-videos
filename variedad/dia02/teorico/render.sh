# Render reanudable en tramos de 258 fotogramas (2 procesos), luego unir.
cd "$(dirname "$0")"; O=/home/claude/w2t/seg; mkdir -p $O
tramo(){ for c in "$@"; do a=$((c*258)); b=$(((c+1)*258)); [ $b -gt 1548 ] && b=1548; [ -s $O/c$c.ok ] && continue; python3 chat.py $a $b $O/c$c.mp4 > $O/c$c.log 2>&1 && echo ok > $O/c$c.ok; done; }
tramo 0 2 4 & tramo 1 3 5 & wait
