// Iluminación: cada escena declara sus focos; aquí se recortan los contornos, se da volumen y se proyectan sombras.
const {createCanvas, W, H, cl, SECO, lg, rg} = require('./nucleo');
const capa = createCanvas(W, H), cx = capa.getContext('2d'), aux = createCanvas(W, H), ax = aux.getContext('2d');
const Q = 6, w6 = W / Q, h6 = H / Q, mk = () => {const k = createCanvas(w6, h6); return [k, k.getContext('2d')];};
const [mas, mx] = mk(), [b1, x1] = mk(), [b2, x2] = mk(), [prev, px] = mk();
/** Empieza un cuadro: olvida las siluetas ya pintadas. */
const nuevo = () => {px.setTransform(1, 0, 0, 1, 0, 0); px.globalCompositeOperation = 'source-over'; px.clearRect(0, 0, w6, h6);};
/** focos: [{p: [x, y], rgb, i, sombra, largo}], frio: color de la zona en sombra, si: su fuerza. */
const LUZ = {focos: [], frio: '10,12,40', si: .5};
const id = c => c.setTransform(1, 0, 0, 1, 0, 0), op = (c, o, a = 1) => {c.globalCompositeOperation = o; c.globalAlpha = a;};
/** Pinta con `dibuja` en una capa propia, la ilumina y la coloca. o: {x, gy, S, caja: [x, y, w, h], tinte, sombra, reflejo, proyecta} */
const iluminar = (c, o, dibuja) => {
  if (SECO.on) return;
  const {x, gy, S} = o; let [bx, by, bw, bh] = o.caja || [x - 235 * S, gy - 400 * S, 470 * S, 426 * S];
  const X = Math.max(0, Math.floor(bx / Q) * Q), Y = Math.max(0, Math.floor(by / Q) * Q), A = Math.min(W, Math.ceil((bx + bw) / Q) * Q) - X, Z = Math.min(H, Math.ceil((by + bh) / Q) * Q) - Y; if (A <= 0 || Z <= 0) return;
  cx.save(); id(cx); cx.clearRect(0, 0, W, H); dibuja(cx); cx.restore();
  const xq = X / Q, yq = Y / Q, aq = A / Q, zq = Z / Q, peq = (k, img, dx = 0, dy = 0) => k.drawImage(img, xq, yq, aq, zq, xq + dx, yq + dy, aq, zq);
  op(mx, 'copy'); mx.imageSmoothingQuality = 'medium'; mx.drawImage(capa, X, Y, A, Z, xq, yq, aq, zq);
  const F = LUZ.focos.filter(f => f.i > .03).map(f => {const u = f.p[0] - x, v = f.p[1] - (gy - 150 * S), m = Math.hypot(u, v) || 1; return {...f, d: [u / m, v / m]};});
  cx.save(); id(cx);
  if (o.tinte) {op(cx, 'source-atop', .4); cx.fillStyle = o.tinte(cx); cx.fillRect(X, Y, A, Z);}
  // volumen: el lado contrario a la luz principal cae en sombra; el lado de la luz se aclara
  let gx = 0, gyy = 0, T = 0; for (const f of F) if (!f.reb) {gx += f.d[0] * f.i; gyy += f.d[1] * f.i; T += f.i;} const m = Math.hypot(gx, gyy) || 1, e = 15 * S / Q; gx /= m; gyy /= m;
  if (T > 0) {
    // modelado general: del lado de la luz, cálido y claro; hacia el contrario y los pies, frío y hondo
    const f0 = F[0], cy0 = gy - 150 * S, R = 150 * S; op(cx, 'source-atop'); cx.fillStyle = lg(cx, x + gx * R, cy0 + gyy * R, x - gx * R, cy0 - gyy * R + 60 * S, [[0, `rgba(${f0.rgb},${.17 * cl(f0.i)})`], [.4, `rgba(${f0.rgb},0)`], [.45, `rgba(${LUZ.frio},0)`], [1, `rgba(${LUZ.frio},${cl(LUZ.si * .72)})`]]); cx.fillRect(X, Y, A, Z);
    op(x1, 'copy'); peq(x1, mas); op(x1, 'destination-out'); peq(x1, mas, gx * e, gyy * e); op(x1, 'source-in'); x1.fillStyle = `rgb(${LUZ.frio})`; x1.fillRect(0, 0, w6, h6);
    op(x2, 'copy'); x2.filter = `blur(${(.85 * S).toFixed(2)}px)`; x2.drawImage(b1, 0, 0); x2.filter = 'none'; op(cx, 'source-atop', cl(LUZ.si * 1.35)); cx.drawImage(b2, xq, yq, aq, zq, X, Y, A, Z);
  }
  for (const f of F) {
    // luz suave que envuelve
    if (f.suave !== 0) {const e2 = 17 * S / Q; op(x1, 'copy'); peq(x1, mas); op(x1, 'destination-out'); peq(x1, mas, -f.d[0] * e2, -f.d[1] * e2); op(x1, 'source-in'); x1.fillStyle = `rgb(${f.rgb})`; x1.fillRect(0, 0, w6, h6);
    op(x2, 'copy'); x2.filter = `blur(${(.8 * S).toFixed(2)}px)`; x2.drawImage(b1, 0, 0); x2.filter = 'none'; op(cx, 'source-atop', cl(.42 * f.i)); cx.drawImage(b2, xq, yq, aq, zq, X, Y, A, Z);}
    // filo de luz nítido en el contorno
    const e3 = Math.min(3.4 * S, 13) * (f.filo || 1); id(ax); op(ax, 'source-over'); ax.clearRect(X, Y, A, Z); ax.drawImage(capa, X, Y, A, Z, X, Y, A, Z); op(ax, 'destination-out'); ax.drawImage(capa, X, Y, A, Z, X - f.d[0] * e3, Y - f.d[1] * e3, A, Z); op(ax, 'source-in'); ax.fillStyle = `rgb(${f.rgb})`; ax.fillRect(X, Y, A, Z);
    op(cx, 'source-atop', cl(.95 * f.i)); cx.drawImage(aux, X, Y, A, Z, X, Y, A, Z);
  }
  cx.restore();
  // sombra proyectada: la propia silueta tumbada en dirección contraria a cada foco; nítida junto a los pies y cada vez más difusa
  if (o.proyecta !== 0) for (const f of F) if (f.sombra) {
    const k = Math.max(-1.6, Math.min(1.6, (x - f.p[0]) / Math.max(140, gy - f.p[1]))) * (f.estira || 1), l = f.largo ?? .3, tono = LUZ.suelo || LUZ.frio;
    const tinta = P => {op(x1, 'copy'); peq(x1, mas); op(x1, 'source-in'); x1.fillStyle = lg(x1, 0, gy / Q, 0, (gy - 310 * S) / Q, P.map(([u, a]) => [u, `rgba(${tono},${a})`])); x1.fillRect(0, 0, w6, h6);};
    tinta([[0, 1], [.12, .95], [.42, 0], [1, 0]]); op(x2, 'copy'); x2.filter = 'blur(.7px)'; x2.drawImage(b1, 0, 0); tinta([[0, 0], [.1, .05], [.42, .85], [1, .16]]); op(x2, 'source-over'); x2.filter = 'blur(2.6px)'; x2.drawImage(b1, 0, 0); x2.filter = 'none';
    c.save(); c.globalAlpha = cl(f.sombra * f.i * (o.proyecta ?? 1)); c.globalCompositeOperation = 'multiply'; c.transform(1, 0, -k, -l, k * gy, gy + l * gy); const M = 30; c.drawImage(b2, xq - M / Q, yq - M / Q, aq + 2 * M / Q, zq + 2 * M / Q, X - M, Y - M, A + 2 * M, Z + 2 * M); c.restore();
  }
  // oclusión de contacto: justo donde los pies (o las patas, o las ruedas) tocan el suelo
  if (o.apoya ?? (o.sombra && o.proyecta !== 0)) for (const [alto, des, a] of [[30, 2.2, .5], [13, .9, .75]]) {
    op(x1, 'copy'); x1.drawImage(mas, xq, (gy - alto * S) / Q, aq, (alto + 7) * S / Q, xq, (gy - 5 * S) / Q, aq, 13 * S / Q); op(x1, 'source-in'); x1.fillStyle = '#0b0618'; x1.fillRect(0, 0, w6, h6); op(x2, 'copy'); x2.filter = `blur(${des}px)`; x2.drawImage(b1, 0, 0); x2.filter = 'none';
    const y0 = Math.floor((gy - 16 * S) / Q), h0 = Math.ceil(38 * S / Q); c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = a; c.drawImage(b2, xq - 4, y0, aq + 8, h0, X - 4 * Q, y0 * Q, A + 8 * Q, h0 * Q); c.restore();
  }
  // oclusión entre cuerpos: este oscurece a los que ya están pintados detrás, solo donde los hay
  if (o.oclu !== 0) {const d = 8 * S / Q; op(x1, 'copy'); peq(x1, mas, -gx * d, d * .7); op(x1, 'source-in'); x1.fillStyle = 'rgb(18,8,42)'; x1.fillRect(0, 0, w6, h6); op(x2, 'copy'); x2.filter = `blur(${(1.15 * S).toFixed(2)}px)`; x2.drawImage(b1, 0, 0); x2.filter = 'none'; op(x2, 'destination-in'); x2.drawImage(prev, 0, 0); c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = .62; const M = 5; c.drawImage(b2, xq - M, yq - M, aq + 2 * M, zq + 2 * M, X - M * Q, Y - M * Q, A + 2 * M * Q, Z + 2 * M * Q); c.restore(); op(px, 'source-over'); peq(px, mas);}
  if (o.pared) {op(x1, 'copy'); peq(x1, mas); op(x1, 'source-in'); x1.fillStyle = `rgb(${LUZ.frio})`; x1.fillRect(0, 0, w6, h6); op(x2, 'copy'); x2.filter = 'blur(2.4px)'; x2.drawImage(b1, 0, 0); x2.filter = 'none'; c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = o.pared[2]; c.drawImage(b2, xq, yq, aq, zq, X + o.pared[0], Y + o.pared[1], A, Z); c.restore();}
  if (o.sombra) {c.save(); c.translate(x, gy + 5); c.scale(1, .13); c.fillStyle = rg(c, 0, 0, 80 * S, [[0, `rgba(0,0,0,${o.sombra * .75})`], [.5, `rgba(0,0,0,${o.sombra * .32})`], [1, 'rgba(0,0,0,0)']]); c.fillRect(-80 * S, -80 * S, 160 * S, 160 * S); c.restore();}
  if (o.reflejo) {c.save(); c.globalAlpha = o.reflejo; c.translate(0, 2 * gy + 22); c.scale(1, -1); c.drawImage(capa, 0, 0); c.restore();}
  c.drawImage(capa, 0, 0);
};
module.exports = {LUZ, iluminar, nuevo};
