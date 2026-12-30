# Plan "cada día algo súper diferente" (decisión de Mohamed, 30 dic 2026)
Sustituye al estilo único "Noche" (halal) y al formato único de 3 cruces 3D (Teórico B).
**1 vídeo al día por cuenta, a las 18:00.** Día 1 = 30/12/2026, día 2 = 31/12/2026, etc.

| Día | Fecha | Teórico B | Halal |
|---|---|---|---|
| 1 | 30/12 | Mini película 3D: suspende en 10 segundos (HECHO) | Viaje de cine por el desierto, estrellas, Corán 6:97 (HECHO) |
| 2 | 31/12 | Chat de WhatsApp entre alumno y profesor (sin copiar la marca WhatsApp) | Cuenta atrás: 3 cosas que borran pecados |
| 3 | 01/01 | Cámara de salpicadero: ¿qué va a pasar? | Papel recortado: la gente de la cueva |
| 4 | 02/01 | Dibujo en pizarra: las rotondas en 15 segundos | Solo texto y sonido de lluvia, sin voz |
| 5 | 03/01 | Juicio: el conductor contra el peatón | Mapa animado: la ruta de la Hégira |
| 6 | 04/01 | Videojuego retro: cada fallo te quita una vida | Verdadero o falso: mitos sobre el islam |
| 7 | 05/01 | Vídeo grabado por Mohamed sobre su práctica; si no lo ha mandado: concurso de TV inventado | Chat entre dos amigos: una duda real |
| 8 | 06/01 | Telediario (cadena inventada, noticia presentada como ficción): la multa más absurda | Acuarela: la hormiga y Sulaimán (sin representarlo) |
| 9 | 07/01 | Encuentra el error en la imagen | El universo: del átomo a las galaxias |
| 10 | 08/01 | Terror: el coche que se cala de noche | Un minuto en la vida de alguien que perdona |
| 11 | 09/01 | Mito o verdad: conducir en chanclas | Objeto que habla: tu alfombra de rezo |
| 12 | 10/01 | Vista de dron: el atasco que provoca un solo coche | Caligrafía que se dibuja sola |
| 13 | 11/01 | Habla el coche: "mi dueño me maltrata" | Elige tú: dos caminos, dos finales |
| 14 | 12/01 | Documental de animales: "el conductor novato" | Carta a tu yo de dentro de 10 años |

Del día 15 en adelante: inventar otros formatos nuevos cada día y apuntarlos en esta tabla. Un formato que haya doblado la mediana puede volver, con otra historia, pasados 14 días.

## Reglas
- Dos días seguidos nunca comparten técnica visual, paleta, tipografía, forma de empezar, música/ambiente ni estructura. La voz o su papel también cambia (em_alex, em_santa, ef_dora, diálogo, sin voz).
- 15-28 segundos. La acción empieza en el primer fotograma. Algo cambia cada 1,5-2,5 s.
- Pregunta final concreta que dé ganas de contestar; nunca "¿cuántas has acertado?".
- Prohibidas las plantillas antiguas (Noche "uno/otro", "¿Sabes por qué un musulmán...?", 3 cruces con SÍ/NO).
- Teórico: cada norma, comprobada en dgt.es/boe.es. Halal: fuente comprobada, nunca representar a Allah, profetas, ángeles ni compañeros; sin música.
- Zona segura: nada importante en los 300 px de abajo.

## Piezas reutilizables (variedad/dia01)
- corto_stop.py: escena Blender con varios planos de cámara reutilizando teorico-b/3d/motor3d.py. monta_stop.py: bocadillos, avatares, efectos y sonido sintetizado.
- desierto.py: terreno 3D con numba, cielo estrellado, viajero, voz con eco. Son piezas técnicas: no repetir el aspecto.
- Rutas de trabajo: están escritas para /home/claude/dia1; adaptarlas.

## Registro
- 30/12 Teórico B: STOP sin detenerse = falta eliminatoria (criterios de calificación DGT, 11.4). 21 s.
- 30/12 Halal: Corán 6:97, Osa Mayor -> Polar. 27,6 s.
