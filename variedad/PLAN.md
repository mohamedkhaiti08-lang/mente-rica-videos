# Plan "cada día algo súper diferente" (decisión de Mohamed, 30 dic 2026)
Sustituye al estilo único "Noche" (halal) y al formato único de 3 cruces 3D (Teórico B).
**Cantidad (Mohamed, 30 dic 2026): 1 vídeo al día por cuenta, a las 18:00, y como máximo 2.** Calidad antes que cantidad. El segundo es opcional: solo si el primero ya está programado, tiene el mismo nivel profesional y es totalmente distinto del primero; se publica a las 13:00. Esto manda sobre el "máximo 1 por ejecución" de las tareas diarias. Los vídeos de las dos cuentas de un mismo día tampoco se parecen entre sí.
 Día 1 = 30/12/2026, día 2 = 31/12/2026, etc.

| Día | Fecha | Teórico B | Halal |
|---|---|---|---|
| 1 | 30/12 | Mini película 3D: suspende en 10 segundos (HECHO) | Viaje de cine por el desierto, estrellas, Corán 6:97 (HECHO) |
| 2 | 31/12 | Chat alumna-profesor en una app inventada (HECHO: "¿Me estás escribiendo desde el coche?", móvil en la mano en un semáforo) | Cuenta atrás: 3 cosas que borran pecados (HECHO: tinta sobre papel; 5 oraciones, espina, Corán 11:114) |
| 3 | 01/01 | Cámara de salpicadero: ¿qué va a pasar? (HECHO: el balón entre coches aparcados; pausa con A/B/C y el niño sale detrás) | Papel recortado: la gente de la cueva (HECHO: la moneda de 309 años; sin personas, solo cueva, sol, moneda y ciudad) |
| 4 | 02/01 | Dibujo en pizarra: las rotondas en 15 segundos | Solo texto y sonido de lluvia, sin voz (HECHO: escrito con el dedo en un cristal empañado; la lluvia y las estrellas, Bujari 846) |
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

## NIVEL AUDIOVISUAL MÍNIMO EN TODOS LOS VÍDEOS (Mohamed, 30 dic 2026: "lo mejor que puedas sacar, fluidez increíble y voz increíble")
Obligatorio en las dos cuentas, todos los días. Si un vídeo no llega a este nivel, no se publica.
- **Esta sección es posterior a los textos de las tareas diarias y manda sobre ellos en voz y calidad** (donde digan Kokoro o em_alex, usar Supertonic 3; Kokoro solo como último recurso si no se puede descargar).
- **Fluidez:** 60 fps, movimiento continuo de cámara y elementos, entradas y salidas con aceleración suave. Nada de imágenes quietas ni saltos. En 3D, desenfoque de movimiento.
- **Imagen:** luz, sombras, profundidad y textura cuidadas; nada de gráficos planos hechos deprisa. Si es 3D, Blender con Cycles (luz de atardecer o estudio, materiales con brillo, piezas redondeadas), nunca Workbench. Si es 2D (papel, acuarela, pizarra, pixel art...), textura real del material, capas con sombra, paralaje y grano.
- **Referencia:** variedad/auto/2026-12-30-teorico-corto3d-hd.mp4 y 2026-12-30-halal-desierto-v2.mp4. Igualar o superar ese nivel, con otro estilo.
- **Voz:** Supertonic 3 (gratis, 44,1 kHz) con sherpa-onnx, no Kokoro. Ver variedad/dia01/voz2.py y voz3.py: varias tomas por frase, comprobadas con Whisper, y después ecualización y compresión con ffmpeg (cadena en variedad/dia01/voz_pro.sh). Hablantes: 0-4 mujer, 5-9 hombre (6 = grave y narrativo, 8 = natural, 9 = mayor). Cambiar de voz según el personaje.
  Modelos: https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2 y .../asr-models/sherpa-onnx-whisper-base.tar.bz2, descomprimidos en ~/kok. pip: sherpa-onnx librosa soundfile.
- **Comprobar la voz en la mezcla final** (no solo frase a frase): transcribirla por tramos con Whisper y repetir cualquier frase que no se entienda, sobre todo las citas del Corán; escribir "Alá" para la voz y bajar el ambiente mientras se habla.
- **Sonido:** ambiente, efectos sincronizados con cada acción y transiciones; voz siempre por encima; -16 LUFS aprox. Halal: sin música.
- **Exportar:** 1080x1920, 60 fps, H.264 de buena calidad (10-20 Mbps), por debajo de 95 MB para GitHub.
- **Tiempo:** hay casi 24 h entre la ejecución y la publicación: se puede renderizar 2-3 horas. Lanzar el render en segundo plano, reanudable por fotogramas, y esperar con comandos en primer plano de menos de 10 minutos hasta que acabe. Probar 6-8 fotogramas antes del render completo.
- Antes de publicar: ver fotogramas a tamaño completo, y tres seguidos de cada plano para comprobar la fluidez.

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

## Cifras de los formatos nuevos (Metricool, brand 7405768)
- Punto de partida (estilo Noche, 16-29/12, 28 vídeos): mediana TikTok 735 visitas, Instagram ~486. Objetivo: más de 1.200 en TikTok.
- Teórico B (brand 7673479), consulta 30/12 22:50, últimos 14 días: 28 vídeos del formato viejo (3 cruces), mediana 766 visitas TikTok (máx. 1.021 el 19/12). El día 1 nuevo (corto 3D STOP, 30/12 18:00) todavía no sale en la analítica. Mirar en la próxima ejecución.
- Consulta 01/01 (Teórico B, 17/12-31/12, TikTok): día 1 corto 3D STOP (30/12 18:00) = 731 visitas, 9 me gusta, 0 comentarios, 0 compartidos: por debajo de la mediana del formato viejo (766 con los 28 vídeos de 3 cruces; máx. 1.021 el 19/12). Pista: el corto 3D por sí solo no ha subido las visitas; el gancho tiene que ser más claro en el primer segundo. El día 2 (chat, 31/12 18:00) aún no sale en la analítica: mirar en la próxima ejecución. La marca no tiene Instagram conectado (solo TikTok, @casi_apto en Metricool).
- 30/12 Halal día 1 (desierto): sin datos todavía en la consulta del 30/12 a las 20:00 (se publicó a las 18:00). Mirar en la próxima ejecución.
- Consulta 31/12 20:00 (Halal, últimos 14 días): día 1 desierto (30/12 18:00) = 716 visitas TikTok, 21 me gusta, 0 comentarios; Instagram 125 reproducciones (en IG la cifra salta mucho entre reels: varios se quedan en 120-150 y otros pasan de 1.200, sin que la hora lo explique del todo; mediana IG de los 28 de Noche: ~900). Mediana TikTok de los 28 vídeos Noche: ~735; máx. 3.112 (lluvia, 20/12). Pista: el día 1 queda en la mediana, todavía no la supera. El día 2 (cuenta atrás) se publicó a las 18:00 del 31/12: sin datos aún.

- Consulta 01/01 20:00 (Halal, 18/12-01/01): día 1 desierto (30/12 18:00) = 720 visitas TikTok, 21 me gusta, 0 comentarios; IG 138. Día 2 cuenta atrás en tinta (31/12 18:00) = 737 visitas TikTok, 19 me gusta, 1 comentario; IG 1.229 reproducciones, 10 me gusta (de los mejores reels de IG de las dos semanas). Los dos Noche del 31/12 ya no salen (pasados a borrador). Pista: TikTok sigue plano en la mediana (~735); en Instagram la cuenta atrás sí ha funcionado. El día 3 (papel recortado, 01/01 18:00) aún no sale: mirar en la próxima ejecución.

## Temas ya publicados (comprobar SIEMPRE en el banco de ideas, hojas Ideas y Publicados)
- Ya salieron en Noche: Muslim 244 (wudú y gotas), Bujari 6405 (Subhanallahi wa bihamdihi, espuma del mar), Bujari 6406, Bujari 2472 (rama con espinas), Muslim 251, etc. No repetir la misma fuente como tema principal.

## Registro
- 30/12 Teórico B: STOP sin detenerse = falta eliminatoria (criterios de calificación DGT, 11.4). 21 s.
- 31/12 Teórico B día 2: chat de ficción en el móvil de la alumna (app inventada, modo oscuro violeta, DM Sans), de noche y con lluvia; empieza en plano cerrado del móvil y a los 4,6 s la cámara se aleja y se ve que está al volante, parada en un semáforo en rojo. Sellos "−6 PUNTOS" y "200 €", el semáforo se pone verde, claxon y largas en el retrovisor, "¡SUELTA EL MÓVIL!", pantalla de bloqueo con la pregunta. Voces Supertonic 3 (alumna 3, profesor 7), sin música (motor al ralentí, lluvia, sonidos de chat sintetizados). 25,8 s, 60 fps. Scripts en variedad/dia02/teorico (tl.py, voz.py, chat.py, sonido.py, render.sh, oir_mezcla.py).
  Fuente: móvil sujeto con la mano conduciendo = 6 puntos (Ley 18/2021, en vigor desde 21/03/2022) y 200 € de multa: revista.dgt.es/es/reportajes/2022/06JUNIO/0629-Distracciones-movil.shtml. El 30/12 dgt.es y boe.es estaban en mantenimiento o no respondían: no se pudo abrir el texto consolidado de la Ley de Tráfico. Que parar en un semáforo en rojo sigue contando como conducción es la postura de la DGT que recoge la prensa (Infobae, 11/02/2025), no se ha podido leer en una página oficial: revisar en la próxima ejecución. No se dice nada de los 8 puntos de los noveles porque no se pudo comprobar.
- 01/01 Teórico B día 3: grabación de cámara de salpicadero en 3D (Blender Cycles, 60 fps, render a 648x1152 y lente de cámara barata en el montaje: curvatura, aberración, ruido, viñeteo), calle residencial de un sentido con coches aparcados a los dos lados, mañana fría de invierno (sol bajo, árboles sin hojas, ladrillo y enfoscado). OSD de cámara (REC, fecha, velocidad, aviso de frenazo guardado) en Anonymous Pro + concurso en Archivo Black amarillo/negro. Empieza en marcha con "¿QUÉ VA A PASAR?". Un balón sale de delante de una furgoneta → PAUSA de cinta, anillo rojo, opciones A/B/C, cuenta atrás 3-2-1 con latido → frenazo (30 → 0) → "¿Nada?" → sale un niño corriendo detrás del balón con el coche ya parado → B correcta → rebobinado → "LA PISTA" y la norma → pregunta final. Voces Supertonic 3: conductor 5, narradora 2. Sonido sintetizado (motor y rodadura según velocidad, botes, chirrido de frenos, pasos, gorriones, parada de cinta, rebobinado). 27,0 s, 42 MB. Scripts en variedad/dia03/teorico (escena.py, balon_pos.py, tl.py, voz.py, sonido.py, monta.py, oir_mezcla.py).
  Fuente: Reglamento General de Circulación (RD 1428/2003), art. 46.1 a): moderar la velocidad y, si fuera preciso, detenerse cuando haya peatones o pueda preverse racionalmente su irrupción, principalmente niños (boe.es/boe/dias/2003/12/23/pdfs/A45684-45772.pdf). La reforma RD 518/2026 (BOE 26/06/2026, en vigor 01/10/2026) no toca el art. 46 (boe.es/boe/dias/2026/06/26/pdfs/BOE-A-2026-13889.pdf). El texto consolidado de boe.es y dgt.es estaban en mantenimiento el 31/12. Sin multas ni puntos en el vídeo.
- 30/12 Halal: Corán 6:97, Osa Mayor -> Polar. 27,6 s.
- 31/12 Halal día 2: cuenta atrás 3-2-1 en tinta china sobre papel de algodón, cartas de cartulina (cobalto, tomate, girasol), Anton + Inter Display Black, hablante Supertonic 5 seco y rápido, sin eco. Fuentes: Bujari 528, Bujari 5641-5642, Corán 11:114. 27,3 s. Scripts en variedad/dia02 (tl.py, voz.py, tinta.py, sonido.py, render.sh).
- 01/01 Halal día 3: teatrillo de papel recortado en capas (textura de fibra, filo de corte iluminado, sombras por profundidad, paralaje), paleta tierra (terracota, ocre, salvia, ciruela, crema), Cardo Bold + Crimson Text, narrador mayor pausado (Supertonic 9) con eco de cueva y diálogo de dos jóvenes (8 y 7) en bocadillos de papel. Empieza con una moneda de plata girando en un mostrador. Sin personas: cueva, sol, moneda y ciudad. Ambiente de mercado, viento y pájaros, gotas de cueva, moneda que gira y rueda, papel; campanitas al final. 27,9 s, 60 fps. Fuentes: Corán 18:17, 18:19, 18:21, 18:25 (comprobadas en legacy.quran.com, Sahih International). Scripts en variedad/dia03 (tl.py, voz.py, voz_post.sh, papel.py, sonido.py, render.sh, oir_mezcla.py).
  Nota: la cueva ya salió el 26/12 en Noche (ángulo del perro, 334 visitas) y 18:23-24 («in sha Allah») el 4/11: por eso el ángulo es la moneda y el sol, otra fuente principal.
- 02/01 Halal día 4: solo texto, sin voz. Cristal de ventana empañado de noche y texto escrito con el dedo (Caveat 700) que deja ver la calle desenfocada (bokeh ámbar, rojo y azul, calle mojada) a través de las letras; las palabras de Alá y las respuestas se forman con gotitas de condensación (Nunito 900); gotas que escurren de las letras, gotas y chorros por fuera del cristal, lluvia iluminada por las farolas. Transiciones con aliento que vuelve a empañar el cristal desde abajo; coche que pasa con faros cálidos en «cree en Mí»; relámpago frío en «no cree en Mí» y chorros de agua que lavan esa frase. Paleta azul noche y gris vaho. Sonido: lluvia estéreo, gotas en el vidrio, chirrido del dedo, aliento, coche sobre mojado, trueno lejano, chorros, tres campanitas al final; -16 LUFS. Empieza con el dedo ya escribiendo «Llueve.». 27,2 s, 60 fps, 56 MB. Scripts en variedad/dia04 (tl.py, vidrio.py, sonido.py, render.sh).
  Fuente: Sahih al-Bujari 846 (Zayd ibn Jalid al-Yuhani; Hudaybiya, tras una noche de lluvia: «Nos ha llovido por la gracia y la misericordia de Alá» / «por tal estrella»), comprobado en sunnah.com y hadithunlocked.com. La lluvia fue el récord de Noche (20/12, 3.092 visitas; Muslim 898 y Bujari 1032), por eso se repite el ambiente pero con otra fuente y otro ángulo.
