# Render Teórico B día 4 (pizarra). Trabajo en /home/claude/w4t
python3 voz.py && python3 l11.py
python3 pizarra.py 0 768 c1.mp4 & python3 pizarra.py 768 1536 c2.mp4 & wait
python3 sonido.py && python3 oir_mezcla.py
printf "file c1.mp4\nfile c2.mp4\n" > l.txt
ffmpeg -y -f concat -i l.txt -i mezcla.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 14M -maxrate 18M -bufsize 28M -pix_fmt yuv420p -r 60 -c:a aac -b:a 192k -shortest -movflags +faststart final.mp4
