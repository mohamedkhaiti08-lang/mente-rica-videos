# Línea de tiempo común (imagen y sonido) del vídeo halal día 2: "Cuenta atrás: 3 cosas que borran pecados"
import soundfile as sf, re
VZ = '/home/claude/w2/vp/'
FPS = 60
DUR = 27.3
# clave, inicio (s), texto hablado
VOZ = [('01', 0.20, 'Esta mancha es un pecado.'),
       ('02', 1.68, 'Tres cosas la borran... y la última no la ves venir.'),
       ('03', 4.80, 'Número tres: las cinco oraciones.'),
       ('04', 6.90, 'Es como bañarte en un río cinco veces al día. ¿Quedaría algo sucio?'),
       ('05', 10.75, 'Número dos: lo que te duele.'),
       ('06', 12.55, 'El cansancio, la tristeza... hasta una espina que se te clava borra pecados.'),
       ('07', 17.05, 'Y el número uno...'),
       ('08', 18.15, 'lo tienes en la mano ahora mismo.'),
       ('09', 19.85, 'Lo siguiente que hagas. Dice el Corán: las buenas obras borran las malas.'),
       ('10', 23.75, 'Hoy acaba el año. ¿Qué buena obra vas a hacer esta noche?')]
DURV = {k: sf.info(VZ + k + '.wav').duration for k, _, _ in VOZ}
INI = {k: s for k, s, _ in VOZ}
TXT = {k: t for k, _, t in VOZ}

def palabra(k, w):
    """Momento aproximado en que se dice la palabra w de la frase k (proporcional a letras, pausas pesan más)."""
    t = TXT[k]
    peso = lambda s: len(re.sub(r'\.\.\.', '#####', re.sub(r'[,:]', '###', s)))
    i = t.lower().find(w.lower())
    return INI[k] + DURV[k] * peso(t[:i]) / peso(t)

# Eventos visuales
SPLAT1 = 0.08
CARD = {3: 4.70, 2: 10.65, 1: 17.05}
_g0, _g1 = palabra('04', 'bañarte'), palabra('04', 'día')
GOTAS = [_g0 + (_g1 - _g0) * i / 4 for i in range(5)]
DOLOR = [palabra('06', 'cansancio'), palabra('06', 'tristeza')]
PINCHO = palabra('06', 'espina') + 0.12
ONDA = (PINCHO + 0.12, PINCHO + 1.55)
SPLAT2 = INI['08'] + 0.35
BRUSH = (palabra('09', 'Lo') + 0.05, palabra('09', 'Dice') + 0.1)
BLOOM = palabra('09', 'buenas') - 0.1
FINAL = 23.7

if __name__ == '__main__':
    print(DURV); print('gotas', GOTAS, 'dolor', DOLOR, PINCHO, ONDA, 'brush', BRUSH, 'bloom', BLOOM)
    for k, s, t in VOZ: print(k, s, round(s + DURV[k], 2))
