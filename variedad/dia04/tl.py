# Halal día 4 (02/01/2027): solo texto escrito con el dedo en un cristal empañado, lluvia de noche, sin voz.
# Fuente: Sahih al-Bujari 846 (Zayd ibn Jalid al-Yuhani), Hudaybiya tras una noche de lluvia.
W, H, FPS = 1080, 1920, 60
DUR = 27.2
FONT_DEDO = '/root/fonts/Caveat%5Bwght%5D.ttf'
FONT_GOTA = '/root/fonts/Nunito%5Bwght%5D.ttf'

# Cada elemento: id, tipo ('dedo' escrito con el dedo / 'gotas' condensación en gotitas),
# texto (líneas con \n), tamaño, centro y, inicio, duración de escritura, fin (cuando se empaña o se lava).
# 'borra': cómo desaparece: 'vaho' (se vuelve a empañar), 'lava' (gotas gordas que lo arrastran).
E = [
 dict(id='llueve',  k='dedo',  t='Llueve.',                                   sz=330, y=720,  a=-0.30, d=1.35, fin=4.55, borra='vaho'),
 dict(id='quedices',k='dedo',  t='¿Qué es lo primero\nque dices?',               sz=128, y=1120, a=1.75, d=1.55, fin=4.55, borra='vaho'),
 dict(id='noche',   k='dedo',  t='Una noche así,\nen Hudaybiya…',               sz=140, y=640,  a=4.95, d=1.55, fin=10.60, borra='vaho'),
 dict(id='alba',    k='dedo',  t='al amanecer, el Profeta\n(la paz sea con él)\npreguntó:', sz=96, y=1040, a=6.75, d=1.70, fin=10.60, borra='vaho'),
 dict(id='sabeis',  k='gotas', t='«¿Sabéis lo que ha\ndicho vuestro Señor?»',     sz=98,  y=1440, a=8.55, d=0.95, fin=10.60, borra='vaho'),
 dict(id='gracia',  k='dedo',  t='«Nos ha llovido por\nla gracia de Alá»',      sz=112, y=560,  a=11.00, d=1.45, fin=18.50, borra='vaho'),
 dict(id='cree',    k='gotas', t='→ cree en Mí',                                sz=118, y=830,  a=12.60, d=0.70, fin=18.50, borra='vaho'),
 dict(id='estrella',k='dedo',  t='«Nos ha llovido por\ntal estrella»',          sz=112, y=1130, a=13.80, d=1.40, fin=17.10, borra='lava'),
 dict(id='nocree',  k='gotas', t='→ no cree en Mí',                             sz=118, y=1400, a=15.30, d=0.70, fin=17.10, borra='lava'),
 dict(id='misma',   k='dedo',  t='Misma lluvia.\nOtra frase.',                  sz=190, y=800,  a=18.90, d=1.60, fin=23.00, borra='vaho'),
 dict(id='fuente',  k='gotas', t='Sahih al-Bujari 846',                          sz=84,  y=1250, a=20.90, d=0.80, fin=23.00, borra='vaho'),
 dict(id='tu',      k='dedo',  t='Y tú, cuando llueve,\n¿qué dices?',           sz=138, y=760,  a=23.30, d=1.55, fin=99,    borra='vaho'),
 dict(id='escribe', k='gotas', t='Escríbelo ↓',                                 sz=104, y=1190, a=25.00, d=0.60, fin=99,    borra='vaho'),
]
# Momentos en que el vaho vuelve (aliento contra el cristal): empaña todo lo que acaba en ese instante.
VAHOS = sorted(set(e['fin'] for e in E if e['borra'] == 'vaho' and e['fin'] < DUR))
LAVA = 17.10 - 1.1   # empiezan a bajar los chorros que borran la frase de la estrella
COCHE = (11.9, 14.0) # faros cálidos de un coche que pasa por la calle
TRUENO = 15.40       # relámpago lejano (frío) con "no cree en Mí"
