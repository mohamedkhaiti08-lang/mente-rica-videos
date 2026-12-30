# Línea de tiempo del vídeo Teórico B día 2: chat alumna-profesor ("¿Me estás escribiendo desde el coche?")
import soundfile as sf, re
VZ = '/home/claude/w2t/vp/'
FPS = 60
DUR = 25.8
# clave, quién (A alumna / P profesor), inicio voz = momento en que aparece el mensaje, texto hablado, texto en pantalla
VOZ = [('s1', 'A', 0.35, '¡Profe! ¡Ya llevo dos semanas con el carnet!', '¡Profe! ¡Ya llevo 2 semanas con el carnet! 🎉'),
       ('t1', 'P', 2.75, '¡Qué bien, Lucía! ¿Y qué tal?', '¡Qué bien, Lucía! ¿Y qué tal?'),
       ('s2', 'A', 4.35, 'Genial. Mira, de paseo.', 'Genial. Mira, de paseo 😎'),
       ('t2', 'P', 6.05, '¿Me estás escribiendo desde el coche?', '¿Me estás escribiendo desde el coche?'),
       ('s3', 'A', 7.80, 'Tranqui, estoy parada en un semáforo en rojo.', 'Tranqui, estoy parada en un semáforo en rojo'),
       ('t3', 'P', 12.00, 'Parada en un semáforo, sigues al volante.', 'Parada en un semáforo sigues al volante.'),
       ('t4', 'P', 14.35, 'Móvil en la mano: seis puntos menos y doscientos euros.', 'Móvil en la mano: 6 puntos menos y 200 €.'),
       ('s4', 'A', 18.40, 'Uy... se ha puesto verde.', 'Uy... se ha puesto verde'),
       ('t5', 'P', 20.15, '¡Suelta el móvil!', '¡SUELTA EL MÓVIL!'),
       ('q', 'P', 22.10, 'Y tú, ¿lo has cogido alguna vez en un semáforo? Sé sincero.', '')]
DURV = {k: sf.info(VZ + k + '.wav').duration for k, *_ in VOZ}
INI = {k: s for k, _, s, _, _ in VOZ}
TXT = {k: t for k, _, _, t, _ in VOZ}

def palabra(k, w):
    t = TXT[k]
    peso = lambda s: len(re.sub(r'\.\.\.', '#####', re.sub(r'[,:]', '###', s)))
    i = t.lower().find(w.lower())
    return INI[k] + DURV[k] * peso(t[:i]) / peso(t)

# escribiendo del profesor (inicio, fin)
TYPING = [(2.25, 2.72), (5.55, 6.02), (10.25, 10.95), (11.45, 11.97), (13.95, 14.32), (19.8, 20.12)]
# la alumna escribe en su caja de texto antes de enviar (inicio, envío)
CAJA = {'s1': (-0.4, 0.33), 's2': (3.95, 4.33), 's3': (7.25, 7.78), 's4': (18.05, 18.38)}
PULL = (4.55, 6.1)          # la cámara se aleja: se ve el volante y el semáforo
LATIDO = (10.2, 12.0)       # silencio con latido
B6 = palabra('t4', 'seis')  # sello -6 puntos
B200 = palabra('t4', 'doscientos')
VERDE = 17.65               # semáforo a verde
CLAX = [17.85, 18.2]
BADGE_OUT = 18.3
APAGA = 21.35               # la alumna apaga la pantalla
NOTI = 21.85                # tarjeta-pregunta en la pantalla de bloqueo

if __name__ == '__main__':
    for k, *_ in VOZ: print(k, INI[k], round(INI[k] + DURV[k], 2))
    print('B6', round(B6, 2), 'B200', round(B200, 2))
