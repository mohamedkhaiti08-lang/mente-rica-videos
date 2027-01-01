# Teórico B día 4 (02/01/2027): pizarra de tiza, "Rotondas en 15 segundos".
# Línea de tiempo común a imagen y sonido (segundos).
FPS = 60
DUR = 25.6
# voz: clave -> (inicio, texto del subtítulo)
VOZ = {
 'l1': (0.15, 'Rotondas en quince segundos. ¡Ya!'),
 'l2': (1.95, 'El rosa quiere entrar. El blanco ya está dentro.'),
 'l3': (4.85, 'Pasa el de dentro. Siempre.'),
 'l4': (7.05, 'Ahora, dos carriles.'),
 'l5': (8.35, 'Tú, por dentro, quieres salir. Él sigue por fuera.'),
 'l6': (11.0, '¿Quién pasa?'),
 'l7': (12.9, '¡Él! Cambias de carril: te toca ceder.'),
 'l8': (15.3, '¡Tiempo!'),
 'l9': (16.05, 'Truco: ponte por fuera antes de tu salida.'),
 'l10': (18.4, '¿No te da tiempo? Otra vuelta. Sin drama.'),
 'l11': (21.3, 'Vas a la 3ª salida. ¿Tú por qué carril entras?'),
}
T_TIMER0 = 0.3      # el cronómetro de tiza empieza en 15
T_BELL = 15.3       # llega a 0
T_ERASE1 = (6.5, 7.15)
T_ERASE2 = (20.7, 21.25)
T_CORRECT = 12.9    # visto bueno a "ÉL"
T_WRONG = 13.05     # cruz roja sobre tu trayectoria
