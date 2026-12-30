from voz2 import *;import soundfile as sf,os,difflib,re,sys
n=lambda s:re.sub(r'[^a-záéíóúñü ]','',s.lower()).strip()
L={'t2':[('e1','Al llegar al cruce, siga recto.',9,.98,2.2),('a1','Tranquilo, ¡no viene nadie!',1,1.1,1.8),('e2','Pare a la derecha. Hemos terminado.',9,1.05,2.2),('a2','¿Ya? ¿He aprobado?',1,1.0,1.3),('q','¿Qué ha hecho mal?',8,.9,1.5),('r1','Mira la rueda. Ha frenado, sí... pero no se ha parado.',8,1.05,3.6),('r2','En un stop, casi parar no es parar. ¡Suspendida!',8,1.05,3.3)],
'h2':[('1','Imagina que te pierdes en el desierto.',6,.95,2.8),('2','Sin móvil. Sin mapa. Sin nadie.',6,.92,2.6),('3','El viento ha borrado hasta tus huellas.',6,.95,2.7),('4','Y entonces... se apaga tu última luz.',6,.92,2.9),('5','Miras arriba...',6,.88,1.6),('6','Y el mapa llevaba ahí toda la vida.',6,.92,2.7),('7','Dice el Corán que Alá hizo las estrellas para que os guiéis por ellas, en las tinieblas de la tierra y del mar.',6,.97,6.1),('8','A veces hay que quedarse a oscuras... para ver el camino.',6,.92,4.1)]}
for d,ls in L.items():
  os.makedirs(d,exist_ok=True)
  for k,t,s,v,mx in ls:
    best=None
    for i in range(4):
      x,sr=di(t,s,v*(1+.03*(i%2)),24+4*i);du=len(x)/sr
      while du>mx and v<1.4:v*=1.05;x,sr=di(t,s,v,24+4*i);du=len(x)/sr
      h=oye(x,sr);q=difflib.SequenceMatcher(None,n(h),n(t)).ratio()
      if best is None or q>best[0]+.01:best=(q,x,h,du,v)
    sf.write(f'{d}/{k}.wav',best[1],sr);print(d,k,round(best[0],2),round(best[3],2),round(best[4],2),tono(best[1],sr),best[2],flush=True)
