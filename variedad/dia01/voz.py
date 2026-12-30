import json,sys,os,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/root/kok/kokoro-v1.0.onnx','/root/kok/voices-v1.0.bin')
L={'t':[('e1','Al llegar al cruce, siga recto.','em_alex',1.05),('a1','Tranquilo. ¡No viene nadie!','ef_dora',1.15),('e2','Pare a la derecha. Hemos terminado.','em_alex',1.0),('a2','¿Ya? ¿He aprobado?','ef_dora',1.1),('q','¿Qué ha hecho mal?','em_alex',1.1),('r1','Mira la rueda. Ha frenado, sí. Pero no se ha parado.','em_alex',1.1),('r2','En un estop, casi parar no es parar. Suspendida.','em_alex',1.05)],
'h':[('1','Imagina que te pierdes en el desierto.','em_alex',.95),('2','Sin móvil. Sin mapa. Sin nadie.','em_alex',.92),('3','El viento ha borrado hasta tus huellas.','em_alex',.95),('4','Y entonces... se apaga tu última luz.','em_alex',.92),('5','Miras arriba.','em_alex',.9),('6','Y el mapa llevaba ahí toda la vida.','em_alex',.92),('7','Dice el Corán, que Alá hizo las estrellas, para que os guiéis por ellas, en las tinieblas de la tierra y del mar.','em_alex',.97),('8','A veces, hay que quedarse a oscuras, para ver el camino.','em_alex',.92)]}
for d,ls in L.items():
  o={}
  for n,t,v,s in ls:
    a,sr=k.create(t,voice=v,speed=s,lang='es');i=np.where(abs(a)>.01)[0];a=a[max(0,i[0]-240):i[-1]+600]
    sf.write(f'/home/claude/dia1/{d}/{n}.wav',a,sr);o[n]=round(len(a)/sr,2)
  print(d,o,sum(o.values()))
