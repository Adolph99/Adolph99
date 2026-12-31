// La camioneta de la mudanza. Unidades de figura (una persona mide 305): largo 900, alto 345, x = 0 en la defensa trasera, suelo en y = 0.
const n = require('../../perrito-video/src/nucleo'); const {TAU, INK, cl, lerp, rad, lg, rr, box, poly, line, circ, ell, shade, txt} = n; const {sin, cos, PI} = Math;
const AZUL = '#4f9fb8', CREM = '#f3e6cb', PISO = -150, BORDE = -226;
const rueda = (c, x, a) => {circ(c, x, -64, 64, '#22222c', 8); circ(c, x, -64, 38, '#c9ccd6', 6); circ(c, x, -64, 13, '#7b7f8c', 4); for (let i = 0; i < 5; i++) {const q = a + i * TAU / 5; circ(c, x + cos(q) * 25, -64 + sin(q) * 25, 5, '#5a5e6c');}};
const caja = (c, x, y, w, h, s, r = 0, col = '#c99557') => {c.save(); c.translate(x + w / 2, y); c.rotate(r); box(c, -w / 2, -h, w, h, 4, lg(c, 0, -h, 0, 0, [[0, shade(col, .1)], [1, shade(col, -.18)]]), 6); c.fillStyle = 'rgba(255,240,205,.6)'; c.fillRect(-9, -h + 3, 18, h - 6); line(c, [[-w / 2 + 4, -h * .72], [w / 2 - 4, -h * .72]], 2.5, 'rgba(80,45,20,.45)'); if (s) {c.save(); c.fillStyle = shade(col, .02); c.fillRect(-w * .4, -h * .56, w * .8, 26); c.restore(); txt(c, s, 0, -h * .56 + 14, 20, '#4a2a14', {w: 900});} c.restore();};
/** Trastos cargados; j = brinco (px), v = vaivén (rad). */
const carga = (c, j = 0, v = 0) => {
  c.save(); c.translate(300, PISO); c.rotate(v); c.translate(-300, -PISO - j);
  box(c, 372, -430, 40, 282, 16, '#e9e3f2', 7); for (const y of [-390, -330, -270]) line(c, [[380, y], [404, y + 12]], 4, '#b7aecb'); // colchón de canto
  box(c, 268, PISO - 176, 104, 176, 6, '#8a4f34', 7); for (let i = 0; i < 3; i++) {box(c, 278, PISO - 166 + i * 55, 84, 46, 4, '#a5633f', 4.5); circ(c, 320, PISO - 143 + i * 55, 5, '#f0cf7a', 3);} // cómoda
  caja(c, 178, PISO - 0, 90, 82, 'LIBROS'); c.translate(0, -j * .5); caja(c, 186, PISO - 82, 78, 62, 'COCINA', .02, '#d8a868');
  line(c, [[318, PISO - 176], [318, PISO - 236]], 13, INK); line(c, [[318, PISO - 176], [318, PISO - 236]], 6, '#d9b25a'); poly(c, [[292, PISO - 232], [344, PISO - 232], [334, PISO - 280], [302, PISO - 280]], '#ffe7ae', 6); // lámpara
  circ(c, 224, PISO - 168, 23, '#fdfdff', 5); for (const [x, y] of [[224, -168], [212, -182], [238, -180], [216, -154], [236, -156]]) circ(c, x, PISO + y, 5, INK); // balón
  c.restore();
};
/** o: {ab compuerta 0..1, giro, j brinco de la carga, v, toby(c), ventana(c,i), luces, freno, humo t} */
const camioneta = (c, o = {}) => {
  const ab = o.ab || 0;
  c.fillStyle = '#1b2430'; c.fillRect(40, -170, 390, 40); line(c, [[36, BORDE + 4], [430, BORDE + 4]], 9, '#2b5a69');
  carga(c, o.j, o.v); if (o.toby) o.toby(c);
  // cabina doble
  const cab = () => {c.beginPath(); c.moveTo(428, -78); c.lineTo(428, -318); c.quadraticCurveTo(430, -345, 462, -346); c.lineTo(640, -346); c.quadraticCurveTo(668, -344, 684, -316); c.lineTo(730, -236); c.lineTo(872, -218); c.quadraticCurveTo(902, -212, 904, -176); c.lineTo(904, -78); c.closePath();};
  cab(); c.fillStyle = lg(c, 0, -346, 0, -70, [[0, CREM], [.36, CREM], [.37, AZUL], [1, shade(AZUL, -.3)]]); c.fill(); c.lineWidth = 9; c.strokeStyle = INK; c.lineJoin = 'round'; c.stroke();
  const V = [[[452, -322], [558, -322], [558, -240], [452, -240]], [[576, -322], [642, -322], [660, -312], [700, -240], [576, -240]]];
  V.forEach((P, i) => {c.save(); poly(c, P, lg(c, 0, -322, 0, -240, [[0, '#9fd0e4'], [1, '#dff1f6']]), 0); c.beginPath(); P.forEach((q, k) => k ? c.lineTo(...q) : c.moveTo(...q)); c.clip(); c.fillStyle = 'rgba(30,40,60,.45)'; c.fillRect(440, -330, 280, 100); if (o.ventana) o.ventana(c, i); c.fillStyle = 'rgba(255,255,255,.16)'; poly(c, [[P[0][0] + 10, -326], [P[0][0] + 34, -326], [P[0][0] + 6, -236], [P[0][0] - 18, -236]], 'rgba(255,255,255,.2)'); c.restore(); poly(c, P, null, 8);});
  line(c, [[567, -232], [567, -84]], 4, INK); line(c, [[712, -226], [712, -120]], 4, INK); for (const x of [540, 684]) {line(c, [[x - 18, -206], [x, -206]], 12, INK); line(c, [[x - 18, -206], [x, -206]], 5, '#eef2f6');}
  // batea
  box(c, 14, BORDE, 420, 148, 10, lg(c, 0, BORDE, 0, -70, [[0, AZUL], [1, shade(AZUL, -.3)]]), 9); c.fillStyle = CREM; c.fillRect(20, -186, 408, 20); line(c, [[20, -187], [428, -187]], 3.5, INK); line(c, [[20, -165], [428, -165]], 3.5, INK); c.fillStyle = CREM; c.fillRect(434, -186, 464, 20); line(c, [[434, -187], [900, -187]], 3.5, INK); line(c, [[434, -165], [900, -165]], 3.5, INK);
  // compuerta: de pie cuando está cerrada, colgando hacia atrás cuando se abre
  c.save(); c.translate(16, -140); c.rotate(-ab * PI / 2 * 1.12); box(c, -9, -88, 18, 92, 5, shade(AZUL, -.1), 7); circ(c, 0, -70, 5, '#f0cf7a', 3); c.restore();
  box(c, 4, -92, 26, 22, 5, '#c9ccd6', 6); box(c, 12, -132, 16, 32, 4, o.freno ? '#ff5a48' : '#c8372c', 5); box(c, 884, -154, 24, 38, 8, o.luces ? '#fff6cf' : '#f5e9c4', 6); box(c, 888, -96, 26, 24, 5, '#c9ccd6', 6);
  for (const x of [178, 748]) {c.beginPath(); c.arc(x, -64, 82, PI, 0); c.closePath(); c.fillStyle = '#141a24'; c.fill(); rueda(c, x, o.giro || 0);}
};
module.exports = {camioneta, caja, rueda, PISO, BORDE};
