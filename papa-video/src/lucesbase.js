// Luces de los decorados que comparten las tres películas.
module.exports = ({foco, paso, dist, tubos}) => ({
  hospital: t => tubos(680, 275, dist(t) * .8, '2,40,52', '10,70,72', '214,255,248', [540, 900, '56,104,108', .75], ['170,255,240', .12]),
  bici: () => ({frio: '110,40,20', si: .46, suelo: '112,52,16', focos: [foco(800, 520, '255,246,196', 1, {sombra: .85, largo: .46, estira: 1.6, filo: 1.2})], tono: [[4, 0, 6], [10, 6, -10]], foso: [560, 860, '150,104,74', .72], haz: {p: [820, 420], a: Math.PI * .72, rgb: '255,236,170', abre: 1.1, n: 8, f: .3}, aire: ['255,240,180', .16]}),
  lluvia: t => ({frio: '4,18,48', si: .6, suelo: '6,22,44', focos: [foco(1000, 640, '150,208,255', .72, {sombra: .5, largo: .4}), paso(1150, 300, dist(t) * .72 + 500, 900, '255,206,110', .8, {sombra: .5, largo: .36, radio: .22})], tono: [[-4, 2, 12], [6, 5, 0]], foso: [580, 900, '60,84,112', .78], aire: ['120,180,220', .16]}),
  facturas: () => ({frio: '60,0,10', si: .62, suelo: '44,2,6', focos: [foco(900, 700, '255,150,96', .95, {sombra: .8, largo: .44, estira: 1.4}), foco(150, 500, '255,60,50', .45)], tono: [[4, -4, 4], [12, 2, -8]], foso: [580, 900, '118,50,52', .8], aire: ['255,120,70', .18]}),
});
