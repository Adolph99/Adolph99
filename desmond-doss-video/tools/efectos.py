# Efectos por escena: fx(segundo, archivo, nivel dB, v=velocidad, pan, rev, dur, fin, ini, off)
def silba(t, pan=0, g=-30): fx(t, "bala", g + 3, v=.9 + abs(pan) * .3, pan=pan); fx(t + .03, "aire", g - 3, v=2.2, pan=-pan, dur=.22, fin=.12)
def jadeo(a, b, g=-38, paso=.7):
    t = a
    while t < b: fx(t, "aire", g, v=.62, dur=.4, fin=.25, ini=.12); t += paso
def cuerda(a, b, g=-32):
    t, i = a, 0
    while t < b: fx(t, "tela", g, v=.55 + (i % 3) * .1, off=1 + i * .9 % 9, dur=.35, fin=.2, ini=.05); fx(t + .15, "madera", g - 4, v=.5, dur=.2, fin=.12); t += .48; i += 1
def marcha(a, b, g):
    t, i = a, 0
    while t < b: fx(t, "caja", g + (0, -6, -3, -6)[i % 4], v=1); t += (.25, .125, .125, .25)[i % 4]; i += 1
# D01 gancho
fx(0, "bomba", -11); frente(0, 2.5, -20, 3); rafaga(.25, 2.3, -24, .5); tiros(.5, 2.2, -23, 3, -.6); pasos(0, 2.4, 8, -26); fx(1.3, "bomba2", -11, pan=-.4, dur=2.4, fin=1.3)
for t, p in ((.35, -.6), (.8, .6), (1.75, .3), (2.1, -.5)): silba(t, p, -27)
# D02 barracón
fx(2.35, "slam_01", -17, v=.8); fx(2.35, "golpe", -21, dur=1, fin=.6); fx(2.4, "lluvia", -34, dur=2.7, fin=.3); fx(2.42, "tela", -28, dur=.6, fin=.3); fx(4.3, "trueno", -28, dur=1.6, fin=1)
# D03 adelanto del rescate
fx(4.95, "golpe", -18, v=.7, dur=2.4, fin=1.2); fx(5, "viento", -32, dur=3, fin=.5); cuerda(5.3, 7.8); fx(5.9, "bomba_lejos", -21, pan=.4); frente(5, 8, -34, 9)
# D04 patio y Biblia
fx(8, "pajaros", -36, dur=6.7, fin=.6, ini=.4); marcha(8.0, 10.4, -40)
for i, t in enumerate((8.35, 9.1, 9.85)): fx(t, "tools_01", -29, pan=.5 - i * .4); fx(t + .15, "madera", -29); fx(t + .12, "cerrojo", -25, pan=.5 - i * .4)
fx(10.6, "aire", -28); fx(10.75, "golpe", -24, v=1.2, dur=.9, fin=.6); fx(12.3, "viento", -36, dur=2.4, fin=.6, ini=.4)
for t in (12.4, 13.3): fx(t, "papel", -30, dur=.7, fin=.3)
fx(12.45, "campanita", -33, v=.7)
# D05 burlas y zapatos
fx(14.75, "carcajadas", -29, dur=3.1, fin=.4, pan=-.3, off=.2); fx(14.9, "risas", -30, dur=3, fin=.4, pan=.4); fx(14.7, "lluvia", -38, dur=3.2, fin=.3)
for t, p in ((16.2, -.6), (16.75, .5), (17.3, -.4)): fx(t - .12, "aire", -26, v=1.3, pan=p); fx(t + .22, "slam_01", -22, v=1.25, pan=-p * .3, dur=.5, fin=.3)
# D06 sello y despacho
fx(18.18, "slam_01", -16, v=.9); fx(18.18, "golpe", -20, v=1.2, dur=.9, fin=.6); fx(18.7, "papel", -30, dur=.5, fin=.2); fx(19.2, "tictac", -34, dur=2.5, fin=.3); fx(20.3, "madera", -28, v=.8)
# D07 se queda, cura
marcha(21.8, 23.4, -36); pasos(21.8, 23.4, 6, -33); fx(21.8, "viento", -34, dur=1.8, fin=.5); fx(24.6, "tela", -28, dur=1.1, fin=.4); fx(24.85, "magia", -31)
# D08 Okinawa
fx(26.2, "golpe", -15, v=.6, dur=3, fin=1.5); fx(26.2, "rumor", -28, dur=3.4, fin=.6, ini=.4); fx(26.5, "viento", -33, dur=3, fin=.6); fx(28.3, "golpe", -20, v=.8, dur=1.6, fin=1); lejos(26.8, 29.4, -28, .8); frente(26.6, 29.6, -29, 14)
# D09 acantilado, enemigo
fx(29.5, "viento", -30, dur=3.2, fin=.6); fx(29.7, "rumor", -30, dur=3, fin=.5); fx(31.4, "golpe", -17, v=.7, dur=1.6, fin=1); frente(29.5, 32.7, -29, 1); fx(31.32, "cerrojo", -22, pan=.3); rafaga(31.5, 32.5, -25, .3); fx(31.9, "bomba_lejos", -22)
# D10 trepan, estalla
cuerda(32.6, 34.0, -27); jadeo(32.7, 34); 
for t, p in ((34.02, 0), (34.3, -.6), (34.62, .6), (35.05, -.3)): fx(t, "bomba" if p in (0, .6) else "bomba2", -10 if p == 0 else -15, pan=p, v=1 + p * .1, dur=2.8, fin=1.6)
fx(33.4, "aire_largo", -24, rev=1, dur=.6); rafaga(34.3, 35.8, -22, .4); frente(34.1, 36, -21, 5); fx(32.7, "metralla_lejos1", -28, dur=1.4, fin=.6)
for i in range(16): fx(34.5 + i * .11, "madera", -33 - i % 4, v=.7 + (i * 7 % 5) * .15, pan=((i * 5) % 9 - 4) / 5)
# D11 retirada
fx(35.6, "griterio", -31, dur=3.8, fin=.7, off=3); frente(35.6, 39.8, -22, 8); rafaga(35.8, 37.0, -25, -.5); rafaga(38.0, 39.3, -26, .5); tiros(36.3, 39.2, -25, 4, .7); lejos(35.8, 39.4, -24, .7); pasos(37.6, 39.4, 12, -29); fx(37.0, "granada", -15, pan=-.5, dur=2.4, fin=1.4); fx(38.9, "bomba2", -18, pan=.6, dur=2.4, fin=1.4)
# D12 heridos
fx(39.6, "viento", -29, dur=4.4, fin=1, ini=.6); lejos(39.8, 43.4, -30, 1.2); fx(40.4, "fusil_lejos", -30, pan=.6, dur=3, fin=1.2); fx(42.4, "metralla_lejos2", -34, dur=1.6, fin=1); fx(42.0, "campana", -30, v=.55)
for t in (40.3, 41.5, 42.7): fx(t, "latido", -25, v=1)
# D13 nadie… menos uno
for t in (44.0, 44.75, 45.5, 46.05): fx(t, "latido", -14, v=1.05)
fx(45.3, "golpe", -15, v=.8, dur=1.4, fin=.8); fx(45.5, "tela", -27, dur=.6, fin=.3)
# D14 corre y arrastra
pasos(46.45, 48.1, 8, -24); frente(46.45, 50.9, -23, 12); lejos(46.5, 50.6, -23, .9); rafaga(46.7, 47.9, -23, .6); fx(47.35, "granada", -15, pan=-.6, dur=2.4, fin=1.4); tiros(48.4, 50.5, -24, 3, .7); rafaga(49.4, 50.4, -27, -.6); fx(48.2, "splash_01", -28, v=.7); fx(48.25, "tela", -27, dur=.6, fin=.3)
for t, p in ((46.9, .5), (47.6, -.5), (49.6, .6), (50.0, -.6), (50.35, .3)): silba(t, p)
for i in range(4): fx(49.3 + i * .34, "tela", -26, v=.7, off=2 + i, dur=.3, fin=.18); fx(49.35 + i * .34, "paso1", -29)
# D15 nudo y descenso
for t in (50.85, 51.2, 51.55): fx(t, "tela", -25, v=1.2, off=t - 48, dur=.28, fin=.15)
fx(51.8, "aire", -27, v=1.4); cuerda(52.1, 53.4, -26); fx(52.1, "viento", -32, dur=1.4, fin=.4); lejos(50.7, 53.3, -29); fx(51.0, "metralla_lejos1", -29, dur=2.3, fin=1)
# D16 mira atrás, D17 reza
lejos(53.5, 56.2, -28, 1); frente(53.4, 56.6, -29, 17); fx(55.0, "fusil_lejos", -27, pan=-.5, dur=1.6, fin=1); fx(53.6, "viento", -31, dur=7, fin=1.2); fx(55.3, "aire", -28, v=.7); fx(56.6, "tela", -29, dur=.5, fin=.3); fx(56.65, "paso2", -27)
for t in (57.4, 58.4, 59.4, 60.3): fx(t, "latido", -24, v=.95)
fx(60.2, "aire_largo", -21, rev=1, dur=.85)
# D18 uno más ×3
fx(61.05, "golpe", -12, v=.7, dur=2.4, fin=1.4); pasos(61.1, 62.1, 6, -24); lejos(61, 69, -24, .9); frente(61, 65, -21, 2); frente(66.2, 69.2, -28, 16); fx(61.55, "bomba", -14, pan=.5, dur=2.6, fin=1.5); fx(64.62, "granada", -16, pan=-.6, dur=2.2, fin=1.3)
for t in (62.21, 65.06, 67.92): fx(t, "golpe", -12, v=.85, dur=1.6, fin=1); fx(t, "bombo", -14, v=.6)
for i in range(3): fx(62.4 + i * .36, "tela", -27, v=.7, off=2 + i, dur=.3, fin=.18)
fx(62.86, "metralla5", -17, pan=.5, dur=.85, fin=.3); fx(64.36, "metralla1", -14, pan=.5, dur=1.0, fin=.45); fx(64.5, "arisaka", -19, pan=-.6, dur=1, fin=.5); [silba(63.5 + i * .19, (-.7, .6, -.3, .8)[i % 4], -22) for i in range(8)]; fx(63.75, "splash_01", -27, v=.7)
cuerda(65.1, 66.3, -27); fx(66.3, "aire_largo", -26, dur=1.2, fin=.6); pasos(66.4, 67.8, 6, -31); fx(66.35, "campana", -26, v=.5)
fx(67.85, "bengala", -24); fx(68.0, "bengala", -30, v=.8, pan=.5); jadeo(67.9, 69, -31, .55)
# D19 los setenta y cinco
fx(69.1, "grillos", -40, dur=6.4, fin=.8, ini=.6); fx(69.2, "viento", -36, dur=6, fin=1); fx(69.6, "paso2", -27); fx(69.65, "tela", -28, dur=.6, fin=.3); pasos(70, 73, 8, -36, .4)
for i in range(18): fx(73.35 + (i / 18) ** .7 * 1.35, "campanita", -36 + i * .3, v=1.2 + i * .03, dur=.3, fin=.2, pan=(i % 5 - 2) / 3)
fx(74.75, "golpe", -13, v=.7, dur=2.6, fin=1.6); fx(74.75, "campana", -24, v=.7)
# D20 el capitán
fx(75.6, "grillos", -40, dur=4.5, fin=.6); fx(76.2, "tela", -31, dur=.8, fin=.4); fx(78.1, "tela", -30, dur=.5, fin=.3); fx(78.0, "latido", -26, v=.95); fx(78.8, "latido", -27, v=.95)
# D21 la granada
fx(80.1, "bengala", -30, pan=.4); fx(80.1, "viento", -36, dur=3, fin=.5); fx(80.3, "metralla_lejos1", -31, pan=-.5, dur=1.6, fin=.8); fx(81.3, "fusil_lejos", -30, pan=.5, dur=1.2, fin=.8)
for t, g in ((81.75, -20), (82.05, -24), (82.25, -27), (82.4, -30)): fx(t, "metal_01", g, v=1.35); fx(t, "paso1", g - 4)
for t in (82.6, 83.05, 83.5, 83.95, 84.35, 84.7): fx(t, "latido", -14, v=1.3)
fx(83.05, "aire", -22, v=.5, dur=1.2, fin=.5); fx(84.1, "aire_largo", -20, rev=1, dur=.88); fx(84.98, "granada", -5, v=.92); fx(84.99, "bomba_lejos", -12); fx(85.1, "bell_01", -31, v=2.4, fin=.6)
for t, g in ((85.45, -22), (85.62, -26), (85.75, -29)): fx(t, "pot_02", g)
# D22 la camilla
pasos(86.05, 88.1, 10, -28); jadeo(86.1, 88, -36); lejos(86.2, 92.6, -29, 1.1); frente(86.05, 92.9, -29, 6); fx(88.9, "fusil_lejos", -28, pan=.6, dur=2.5, fin=1.2); fx(86, "lluvia", -39, dur=6.7, fin=.6)
fx(86.9, "bengala", -31, pan=-.4); fx(88.3, "tela", -29, dur=.5, fin=.3); fx(90.0, "latido", -23, v=.95); fx(91.3, "splash_02", -26, v=.7); fx(91.35, "tela", -26, dur=.7, fin=.4); pasos(91.9, 92.7, 4, -33)
# D23 el brazo y la culata
fx(92.72, "cerrojo", -25, pan=.7); fx(93.1, "bala", -14, pan=.5); fx(93.13, "arisaka", -8); fx(93.2, "fusil_lejos", -20, dur=4, fin=2); fx(93.16, "madera", -17, v=.7); fx(92.8, "viento", -33, dur=6.8, fin=.8); jadeo(94, 97.2, -33, .75)
for t in (95.0, 95.8, 96.6): fx(t, "latido", -21, v=.9)
fx(96.75, "madera", -23, v=.8); fx(96.8, "splash_02", -32, v=.7)
for t in (97.6, 98.0, 98.4, 98.85): fx(t, "tela", -23, v=1.1, off=t - 95, dur=.32, fin=.16)
fx(98.95, "aire", -26, v=1.5)
# D24 se arrastra
for i in range(7): fx(99.75 + i * .42, "splash_01" if i % 2 else "splash_02", -28, v=.6); fx(99.8 + i * .42, "tela", -28, v=.7, off=1 + i, dur=.3, fin=.18)
jadeo(99.9, 102.6, -31, .6); frente(99.7, 103.9, -31, 11); fx(100.2, "metralla_lejos2", -29, pan=.5, dur=2.2, fin=1); fx(101.7, "fusil_lejos", -29, pan=-.6, dur=2, fin=1); fx(102.2, "magia", -27); fx(102.25, "tela", -26, dur=.7, fin=.4); fx(102.5, "golpe", -23, v=.7, dur=1.6, fin=1)
# D25 Casa Blanca
fx(103.8, "pajaros", -34, dur=8.4, fin=.8, ini=.5); marcha(104.0, 107.4, -36); fx(104.1, "golpe", -20, v=.9, dur=2, fin=1.2); pasos(104.3, 107.3, 7, -33); fx(106.4, "campana", -28, v=1.1)
# D26 la medalla
for t, p in ((107.8, -.5), (108.7, .5), (109.15, -.2), (109.6, .6), (110.4, -.4)): fx(t, "foto", -27, pan=p)
fx(108.95, "campanita", -23, v=.9); fx(109.0, "aplauso", -29, dur=3.7, fin=1.0, ini=.4)
# D27 el nombre
fx(112.4, "viento", -29, dur=6.2, fin=1.5, ini=.5); fx(113.92, "golpe", -9, v=.6, dur=3.5, fin=2); fx(113.92, "campana", -18, v=.75); fx(113.92, "bombo", -13, v=.5); fx(115.1, "magia", -29)
