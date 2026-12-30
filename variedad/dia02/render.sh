# Render reanudable por tramos de 276 fotogramas (2 procesos), luego unir.
cd "$(dirname "$0")"; O=/home/claude/w2/seg; mkdir -p $O
tramo(){ for c in "$@"; do a=$((c*276)); b=$(((c+1)*276)); [ $b -gt 1638 ] && b=1638; [ -s $O/c$c.ok ] && continue; python3 tinta.py $a $b $O/c$c.mp4 > $O/c$c.log 2>&1 && echo ok > $O/c$c.ok; done; }
tramo 0 2 4 & tramo 1 3 5 & wait
