# Efectos por escena: fx(segundo, archivo, nivel dB, v=velocidad, pan, rev, dur, fin, ini, off)
# S01 gancho: ráfagas, explosiones, mar
fx(0, "explosion", -17); rafaga(0, 3.4, -25, .1); lejos(.4, 3.3, -27, .8); fx(1.9, "explosion_seca", -23, pan=-.5); fx(2.7, "explosion", -23, v=1.2, pan=.5, dur=1.2, fin=.6); fx(3.25, "aire_largo", -26, rev=1, dur=.35)
# S02 silencio, reloj, pluma, trueno
fx(3.5, "tictac", -32, dur=3.9, fin=.3); fx(3.6, "grillos", -42, dur=3.8, fin=.5)
for t in (4.3, 5.1, 6.2): fx(t, "papel", -36, dur=.5, fin=.2)
fx(5.9, "trueno", -32, dur=2, fin=1.2)
# S03 campo
fx(7.4, "pajaros", -35, dur=7, fin=.6, ini=.6); fx(7.4, "viento", -38, dur=7, fin=.5, ini=.5); pasos(7.6, 9.9, 5, -34)
for t in (12.75, 13.55): fx(t, "aire", -27, v=1.3); fx(t + .12, "papel", -32, dur=.35, fin=.2)
# S04 camión
fx(14.2, "trueno", -25, dur=2.2, fin=1); fx(14.25, "rumor", -26, dur=1.8, fin=.5, v=1.8); fx(14.3, "viento", -31, dur=1.8, fin=.4); fx(15.4, "metal_01", -32, v=.7)
# S05 amanecer en Normandía
mar(16, 25.2, -31); fx(16, "viento", -35, dur=9, fin=1, ini=.6); fx(16.25, "golpe", -21, v=.8, dur=2.5, fin=1.2)
for t, f, p in ((17.4, "gaviota1", -.5), (19.0, "gaviota2", .5), (20.2, "gaviota1", .2)): fx(t, f, -35, pan=p)
fx(19.7, "aire_largo", -29, rev=1, dur=.6)
# S06 búnker y flota
pasos(20.8, 22.3, 3, -31); fx(20.7, "rumor", -34, dur=4.6, fin=.4, ini=1); fx(22.9, "latido", -25, v=1.4); fx(23.7, "golpe", -18, v=.65, dur=2.6, fin=1.4); fx(24.2, "machine_01", -36, v=.4)
# S07 desembarco
mar(25.2, 31.5, -28); lejos(25.3, 31.6, -26, .75)
for t in (25.55, 25.95, 26.25): fx(t + .5, "slam_01", -22, v=.6, pan=(t - 25.9)); fx(t, "metal_05", -30, v=.6)
for t, p in ((26.75, .5), (28.15, -.5), (29.2, -.7), (30.2, .5)): fx(t, "explosion", -19, pan=p, v=1 + p * .1, dur=2.6, fin=1.4)
for i in range(14): fx(26.4 + i * .36, "splash_01" if i % 2 else "splash_02", -30, v=.85 + (i % 4) * .08, pan=(-.5, .4, -.2, .6)[i % 4])
rafaga(26.6, 28.0, -33, .6); rafaga(29.0, 30.4, -34, -.4)
# S08 el gatillo: casi silencio, latido, ráfaga
for t in (31.6, 32.3): fx(t, "latido", -20, v=1.5)
lejos(31.6, 33, -33); fx(32.8, "metal_01", -25, v=1.3); rafaga(32.92, 33.6, -27); rafaga(33.66, 34.05, -21); fx(32.92, "explosion_seca", -21, v=.8)
# S09 las horas
for t, k in ((34.39, 0), (35.71, 1), (36.37, 2), (37.14, 3)): fx(t - .02, "golpe", -19, v=1.2 - k * .12, dur=1.3, fin=.8); rafaga(t + .06, t + (.95, .5, .55, .7)[k], -27)
lejos(34.2, 38, -31)
for i in range(46): fx(35 + (i * .131), "campanita" if i % 5 == 0 else "pot_01", -42 + i % 3, v=1.9 + (i * 17 % 7) * .12, pan=((i * 31) % 11 - 5) / 7, dur=.25, fin=.15)
fx(38.0, "cristales", -33, dur=2.8, fin=1); fx(38.0, "viento", -34, dur=3, fin=1)
# S10 el soldado
lejos(41, 45.4, -32, 1.3); mar(41, 47, -34); pasos(41.1, 43.3, 9, -32); fx(44.05, "tools_01", -28); fx(44.6, "metal_01", -27, v=1.25)
for t in (45.5, 46.2, 46.85): fx(t, "latido", -20, v=1.35)
fx(46.6, "aire_largo", -28, rev=1, dur=.8); fx(47.43, "fusil", -13); fx(47.5, "fusil_eco", -22, fin=1.5); fx(47.5, "aire", -27, v=.5)
# S11 el casco
for t, g, v in ((48.9, -19, .9), (49.35, -23, 1), (49.75, -26, 1.1), (50.1, -29, 1.15), (50.5, -32, 1.2)): fx(t, "pot_02", g, v=v); fx(t, "metal_05", g - 6, v=v * .8)
mar(50.4, 53.8, -31); fx(48.4, "viento", -35, dur=3.4, fin=.8)
for t in (51.9, 52.75, 53.3): fx(t, "latido", -23, v=1.2)
# S12 huida y pérdida
lejos(53.9, 56, -27, .7); pasos(54, 56, 8, -28); rafaga(54.3, 54.9, -34, -.6); fx(54.0, "rumor", -31, dur=5, fin=1.2); fx(56.0, "viento", -32, dur=3, fin=.8); fx(57.2, "campana", -27, v=.6); fx(58.4, "aire", -31, v=.6)
# S13–S14 captura y regreso
fx(58.9, "metal_01", -25); fx(59.0, "golpe", -23, v=1.1, dur=1, fin=.4); pasos(59.0, 60.0, 3, -29); pasos(60.2, 61.7, 4, -31); fx(60.2, "pajaros", -39, dur=2.8, fin=.5); fx(61.2, "puerta", -29); fx(61.8, "slam_01", -31, v=.8)
# S15 la bestia
fx(62.95, "rumor", -24, dur=6.4, fin=.8, ini=.5); fx(63.9, "golpe", -17, v=.55, dur=3, fin=1.5); fx(63.7, "trueno", -25, v=.7, dur=2.6, fin=1)
for i in range(26): fx(65.1 + i * .095, "papel", -34 + i % 3, v=1.8 + (i % 4) * .15, dur=.12, fin=.06, pan=((i * 5) % 9 - 4) / 5)
fx(67.7, "aire", -25, v=.7); fx(68.55, "golpe", -23, v=1.2, dur=1.2, fin=.7); fx(68.4, "aire_largo", -31, dur=1, fin=.5)
# S16 la pesadilla
fx(69.4, "viento", -34, dur=5.2, fin=.8); fx(70.4, "trueno", -29, dur=2.2, fin=1)
for t in (69.8, 70.6, 71.4, 72.1, 72.75, 73.35, 73.9): fx(t, "latido", -22, v=1.1)
for i in range(6): fx(72.3 + i * .38, "splash_01", -28, v=.55, pan=(-.2, .2)[i % 2])
fx(74.1, "aire_largo", -26, rev=1, dur=.55)
# S17 el libro
for t in (74.9, 75.7, 76.6): fx(t, "papel", -28, dur=.8, fin=.3)
fx(74.7, "tictac", -36, dur=5.2, fin=.4); fx(77.6, "aire", -30, v=.9); fx(79.0, "magia", -26); fx(79.0, "campanita", -27, v=.8)
# S18 David
mar(80.2, 86, -33); fx(80.1, "viento", -36, dur=5.8, fin=.8)
for t in (81.86, 82.2, 82.54): fx(t, "latido", -18, v=1.15); fx(t, "golpe", -27, v=1.4, dur=.4, fin=.25)
pasos(82.9, 84.2, 5, -32); fx(85.0, "aire", -28, v=.55, rev=1); fx(85.05, "magia", -30); fx(85.6, "gaviota2", -37, pan=.5)
# S19 ventana y buzón
fx(86, "tictac", -35, dur=3.2, fin=.3); fx(86.5, "aire_largo", -34, dur=1.2, fin=.5); fx(88.0, "latido", -26, v=1.1); fx(89.3, "viento", -34, dur=2, fin=.4); fx(90.75, "metal_01", -26, v=.8); fx(90.7, "papel", -29, dur=.4, fin=.2)
# S20 devueltas y encontrado
for i in range(7): fx(91.4 + i * .19, "papel", -30 + i % 2, v=.9 + (i % 3) * .15, dur=.5, fin=.25, pan=((i * 3) % 5 - 2) / 3)
for t in (91.75, 92.15): fx(t, "slam_01", -25, v=.9)
for i in range(6): fx(92.95 + i * .23, "madera", -33, v=1.5, pan=((i * 2) % 5 - 2) / 3, dur=.3, fin=.15)
fx(94.35, "paper_03", -26); fx(94.55, "magia", -29)
# S21 iglesia
fx(95.8, "viento", -40, dur=4, fin=1); pasos(95.9, 98.2, 4, -30); fx(98.68, "magia", -34); fx(99.6, "campana", -20, v=.8); fx(99.6, "golpe", -21, v=.7, dur=2.4, fin=1.4); fx(100.0, "campana", -28, v=1.2)
# S22 abrazo
fx(100, "pajaros", -36, dur=5, fin=.6); pasos(100.3, 103.2, 6, -34); fx(100.6, "rumor", -36, dur=2.8, fin=1); fx(103.4, "aire", -29, v=.8); fx(103.5, "magia", -30)
# S23 2005
mar(104.8, 112.4, -32)
for t, f, p in ((105.6, "gaviota1", .5), (108.2, "gaviota2", -.4), (109.7, "gaviota1", .1)): fx(t, f, -36, pan=p)
fx(111.2, "aire_largo", -31, dur=1.3, fin=.6); fx(111.3, "cristales", -38, dur=1.8, fin=1); fx(111.3, "campana", -29, v=.7)
# S24 mañana / años
lejos(112.4, 114.9, -26, .6); rafaga(112.6, 113.3, -33, -.5); fx(113.6, "explosion", -21, dur=1.6, fin=.8); fx(114.6, "aire_largo", -23, rev=1, dur=.6); fx(115.15, "ola1", -22, ini=.05, fin=1.5); fx(115.3, "pajaros", -36, dur=2.4, fin=.5)
# S25 la carta
fx(117.5, "grillos", -40, dur=5.6, fin=1.2); fx(117.75, "metal_01", -27, v=.9); fx(118.1, "papel", -28, dur=.7, fin=.3); fx(118.9, "slam_01", -27, v=1.1); fx(118.9, "paper_01", -27)
fx(120.6, "paper_03", -26); fx(120.75, "magia", -25); fx(120.8, "cristales", -34, dur=2.4, fin=1.2)
