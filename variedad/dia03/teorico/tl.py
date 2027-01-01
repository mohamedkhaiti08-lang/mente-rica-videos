# Línea de tiempo del vídeo (segundos de vídeo T) y su relación con el tiempo de grabación tau (escena.py).
import soundfile as sf, os
V = '/home/claude/w3t/v/'
def dur(k): return sf.info(V + k + '.wav').duration
FREEZE = 4.40          # tau en el que se congela la imagen (balón en mitad de la calzada)
T_PAUSA = 4.40         # empieza la pausa
T_RES = 10.25          # se reanuda la grabación
T_REW = 17.20          # rebobinado
T_PISTA = 18.45        # imagen congelada en la pista (balón saliendo)
TAU_PISTA = 4.12
T_FIN = 23.10          # pregunta final
VOZ = {'d1': 0.30, 'n1': 4.62, 'n2': 7.15, 'n2b': 8.55, 'd2': 10.55, 'n3': 12.55, 'n4': 14.35, 'n5': 18.70, 'n6': 23.25}
DUR = round(VOZ['n6'] + dur('n6') + 0.55, 2)
OPC = [7.05, 7.45, 7.85]                 # aparición de las tarjetas A, B, C
CUENTA = [8.57, 9.13, 9.57]              # 3, 2, 1 (se ajusta con los inicios de n2b en sonido.py si hace falta)
T_B = 14.05                              # se revela la B
def tau(T):
    """tiempo de grabación que se ve en el instante T del vídeo"""
    if T < T_PAUSA: return T
    if T < T_RES: return FREEZE
    if T < T_REW: return FREEZE + (T - T_RES)
    if T < T_PISTA:
        u = (T - T_REW) / (T_PISTA - T_REW); u = u * u * (3 - 2 * u)
        a = FREEZE + (T_REW - T_RES); return a + (TAU_PISTA - a) * u
    if T < T_FIN: return TAU_PISTA
    return 9.2
SUBS = [('d1', 'Treinta por hora, calle vacía. Todo tranquilo.'),
        ('n1', '¡PAUSA! ¿Qué pasa en el siguiente segundo?'),
        ('n2', '¿A, B o C?'),
        ('d2', '¡UF!'),
        ('n3', '¿Nada?'),
        ('n4', 'Detrás de un balón casi siempre va un niño.'),
        ('n5', 'Por eso la norma pide ir despacio… y parar, si hace falta.'),
        ('n6', '')]
