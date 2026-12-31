# Línea de tiempo común (imagen y sonido) del vídeo halal día 3: "Papel recortado: la gente de la cueva"
import soundfile as sf, re, os
VZ = '/home/claude/w3/vp/'
FPS = 60
TXT = {'01': 'Fue a comprar comida... con una moneda de hace trescientos nueve años.',
       '02': 'Unos jóvenes huyeron a esta cueva por su fe.',
       '03': 'Alá los durmió. Y el sol, al salir y al ponerse, se apartaba de ellos.',
       '05': '¿Cuánto tiempo hemos dormido?',
       '06': 'Un día... o parte de un día.',
       '07': 'Mandaron a uno con su moneda de plata... pero todo había cambiado.',
       '08': 'Así, Alá hizo que los encontraran: Su promesa es verdad.',
       '09': 'Si despertaras trescientos nueve años después, ¿qué preguntarías primero?'}
HUECO = {'01': .12, '02': .20, '03': .15, '05': .78, '06': .12, '07': .25, '08': .22, '09': .30}
DURV = {k: sf.info(VZ + k + '.wav').duration for k in TXT}
INI = {}; _t = 0
for k in sorted(TXT): _t += HUECO[k]; INI[k] = round(_t, 3); _t += DURV[k]
DUR = round(_t + 0.80, 2)
T309 = INI['03'] + DURV['03'] * .78   # sello de las cifras 309 (sin voz)

def palabra(k, w):
    """Momento aproximado en que se dice la palabra w de la frase k (proporcional a letras; pausas pesan más)."""
    t = TXT[k]
    peso = lambda s: len(re.sub(r'\.\.\.', '#####', re.sub(r'[,:.]', '###', s)))
    i = t.lower().find(w.lower())
    return INI[k] + DURV[k] * peso(t[:i]) / peso(t)

if __name__ == '__main__':
    for k in sorted(TXT): print(k, INI[k], round(INI[k] + DURV[k], 2))
    print('DUR', DUR)
