// TODO el vídeo es UNA SOLA TOMA sobre UN SOLO globo: gira, se acerca, se abre y se deforma. No hay cambios de escena.
// Cada valor (cámara, altura del mar, corte…) es una pista continua cuyos puntos se colocan por PALABRA (cue), nunca en segundos fijos.
import {Built, Paso, clamp, lerp, ramp, rnd, smooth} from '../engine';
import {DURATION, cue, span, tras} from '../timing';
import {D, altura, forma, geoide} from '../datos';
import {LOOK_MAPA, Mapa, Vec, linea, pared, tiza, vista} from '../mapa';
import {H0, indico} from './_indico';
import {banderaPanama, columna, hueco, placas} from './_piezas';
import {pista, suave} from './_pista';
const UF = 0.94, CX = -79.75, CY = 8.95, LC = -79.72;
const N = 30, punto = (i: number, k: number): [number, number] => {const g = (i / N) * Math.PI * 2 + 0.1, r = lerp(29, 13, k); return [H0.lat - 1.5 + Math.sin(g) * r * 0.9, H0.lon + 1 + Math.cos(g) * r];};
export const build = (): Built => {
  const K = indico({pinta: true, nx: 700}), {scene, camera, M, W} = K;
  const P = new Mapa(scene, 'panama', {nx: 520, centro: [H0.lon, H0.lat], pinta: banderaPanama(), borde: 0.8}); W.u.hy2.value.set(-84.5, -75.5, 4.5, 12.5); const plac = placas([M, W]);
  // ---------- palabras ----------
  const f = (s: string, w: string, n = 0) => cue(s, w, n, true), ini = (s: string) => span(s)[0];
  const m0 = f('S00', 'metros'), na0 = cue('S00', 'nadie'), cu0 = f('S00', 'cuenta'), t1 = ini('S02'), gig = f('S03', 'gigante'), ind = cue('S03', 'india'), h2 = f('S03', 'hundida'), por = cue('S03', 'porque'), pla = f('S03', 'plano');
  const mon = f('S04', 'montañas'), niv = cue('S04', 'nivel'), nim = f('S04', 'mar'), par = f('S04', 'partes'), pue = cue('S04', 'pues'), no = cue('S04', 'no'), en5 = cue('S05', 'en'), vet = en5 - 1.2 /* el geoide vuelve a ser la Tierra y gira hacia América */, pan = cue('S05', 'panamá'), lle = en5 + 0.7, oce = cue('S05', 'el') - 0.1, pac = f('S05', 'pacífico'), vei = cue('S05', 'veinte'), alt = cue('S05', 'alto'), car = f('S05', 'caribe');
  const agp = cue('S06', 'porque'), men6 = cue('S06', 'menos'), sal = f('S06', 'salada'), pes = cue('S06', 'pesa'), esp = f('S06', 'espacio'), hue = cue('S07', 'depresión'), cie = cue('S07', 'cien'), m7 = f('S07', 'metros'), es7 = cue('S07', 'eso', 1), gra = cue('S07', 'gravedad');
  const don = cue('S08', 'donde'), pie = don - 1.15, mas = cue('S08', 'más'), masa = f('S08', 'masa'), atr = cue('S08', 'atrae'), lev = f('S08', 'levanta'), d2 = cue('S08', 'donde', 1), men = cue('S08', 'menos'), hun = f('S08', 'hunde'), deb = cue('S08', 'debajo'), bar = cue('S08', 'barco'), fal = cue('S08', 'falta'), fm = f('S08', 'masa', 1);
  const est = cue('S09', 'estudio'), oc9 = cue('S09', 'océano'), tet = cue('S09', 'tetis'), t9 = f('S09', 'tetis'), hu0 = cue('S10', 'hundió'), tie = f('S10', 'tierra'), sub = cue('S10', 'subir'), lig = f('S10', 'ligera');
  const i11 = ini('S11'), pen = f('S11', 'entonces'), q11 = cue('S11', 'por'), agu = cue('S11', 'agua'), rel = f('S11', 'rellena'), i12 = cue('S12', 'porque'), nin = cue('S12', 'ninguna'), b12 = f('S12', 'bajada'), sig = cue('S12', 'sigue'), g12 = cue('S12', 'gravedad'), tu = f('S12', 'barco'), eso = cue('S12', 'eso'), fn = f('S12', 'nada') + 0.1, FIN = DURATION;
  const barH = (t: number) => lerp(64.5, H0.lon, ramp(t, 0.05, m0 + 0.1, smooth)); // gancho: el barco baja por el mar abierto en corte
  const barLon = (t: number) => lerp(64.5, H0.lon, ramp(t, i12 - 0.2, tu, smooth));
  // ---------- cámara: tiempo, lat, lon, distancia, inclinación, giro, altura del punto, ¿sigue la superficie?, encuadre ----------
  // Los viajes largos empiezan mientras se dice la frase anterior y acaban dentro de la siguiente; `_` = ese valor pasa de largo sin parar en el punto.
  const _ = NaN, C: number[][] = [
    [0, 3.48, 71.6, 60, 62, 0, 0, 1, 0.06], [m0 + 0.2, 3.48, 73.8, 55, 61, 0, 0, 1, 0.06], [t1 + 0.85, 1.5, 76.6, 200, 21, -5, 0, 1, 0.045], [f('S02', 'tormenta'), 2, 77.5, 214, 18, 2, 0, 1, 0.045], [f('S02', 'ola'), 3.5, 78.3, 188, 16, 7, 0, 1, 0.045], [gig, 6, 79, 160, 15, 4, 0, 1, 0.045],
    [h2 - 0.3, 5.5, 79, 90, 53, -2, 0, 1, 0.05], [pla - 0.95, 6, 79.2, 84, 53, -1, 0, 1, 0.05],
    // al Himalaya y vuelta al globo entero
    [niv - 0.05, 27, 86.2, 33, 60, 7, 0.9, 1, 0.03], [nim - 0.05, 27.2, 86.5, 32, 59, 10, 0.9, 1, 0.03], [no - 0.1, 3, 105, 334, 8, -4, 0, 1, 0.03], [no + 1.5, 2, 110, 332, 6, -4, 0, 1, 0.03],
    // el geoide gira y el mismo giro lleva a Panamá, en espiral
    [vet - 0.6, _, _, 332, 6, -3, 0, 1, 0.03], [vet - 0.1, 7, 12, _, _, _, _, _, _], [vet + 0.77, _, _, 190, _, _, _, _, _], [pan, 9, -72, 78, 8, 6, 0, 1, 0.03], [pan + 0.65, 9.02, -79.3, 28, 26, 34, _, _, _], [pan + 1.3, _, CX, 12.6, _, _, _, _, _], [vei + 0.3, CY + 0.12, CX, 7.6, 66, 88, -0.12, 0, 0.02],
    [car - 0.1, CY + 0.12, CX, 7.2, 66, 90, -0.12, 0, 0.02], [agp + 0.2, 9.1, CX + 0.25, 9.6, 46, 76, 0.36, 0, 0.05], [pes + 0.2, 9.13, CX + 0.2, 8.9, 50, 84, 0.72, 0, 0.05],
    // de Panamá a la India: se aleja desde «ocupa», cruza África y aterriza en «cien metros»
    [esp - 0.55, 9.13, CX + 0.2, 9.0, 51, 88, 0.76, 0, 0.05], [esp - 0.15, 9.14, _, 12.6, _, _, _, _, _], [esp + 0.25, _, -79, 26, 40, 68, _, _, _], [esp + 0.7, 9.3, -72, 62, _, _, _, _, _], [esp + 1.15, _, -44, 130, _, _, 0, 0, 0.05], [hue - 0.75, 8, 0, 194, 17, 14, _, _, _], [hue + 0.05, _, 53, 146, 28, -4, _, _, _], [hue + 0.8, 4, 78.2, 82, 50, -5, -2, 0, 0.05], [m7 + 0.55, 4, 78.8, 75, 55, 0, -2, 0, 0.05],
    // India → Nueva Guinea → India, con la cámara subiendo un poco a mitad de camino
    [gra + 0.3, 3.9, 79.2, 80, 55, 3, -6, 0, 0.055], [lerp(gra + 0.3, mas, 0.5), _, _, 104, 50, _, _, _, _], [mas, -1.5, 138.5, 77, 52, 9, -1.4, 0, 0.075], [masa + 0.8, -1.5, 141.4, 71, 51, 8, -1.2, 0, 0.075], [lev - 0.1, -1.5, 141.2, 71, 52, 3, 2.4, 0, 0.075], [lerp(lev - 0.1, men + 0.5, 0.5), _, _, 97, 50, _, _, _, _], [men + 0.5, -1.5, 80, 80, 51, -3, -3.6, 0, 0.075], [bar, -1.5, 79, 74, 51, -3, -4, 0, 0.075], [fm + 0.15, -1.5, 78.9, 73, 51, -3, -5.2, 0, 0.075],
    [est + 0.5, -2, 78, 222, 8, -4, 0, 1, 0.035], [t9 + 0.1, -4, 77, 206, 9, 3, 0, 1, 0.035], [tie + 0.5, 13.3, 78.8, 122, 57, 90, -12, 0, 0.05], [lig - 0.1, 12.4, 78.8, 117, 57, 90, -12, 0, 0.05],
    [agu, 7.5, 75.5, 184, 17, 14, 0, 1, 0.05], [rel + 0.6, 5.5, 77.5, 156, 30, -4, 0, 1, 0.05], [nin + 0.5, 3.48, barLon(nin + 0.5), 45, 62, 0, 0, 1, 0.06], [sig, 3.48, barLon(sig), 43, 62, 0, 0, 1, 0.06], [g12 + 1.2, 3.48, 78.6, 80, 56, 0, -1.5, 1, 0.06], [eso + 0.1, 3.48, 78.5, 80, 56, 0, -1.5, 1, 0.06], [FIN - 0.04, 3.48, 71.6, 60, 62, 0, 0, 1, 0.06],
  ];
  const cam = [1, 2, 3, 4, 5, 6, 7, 8].map((c) => suave(pista(C.filter((k) => !Number.isNaN(k[c])).map((k) => [k[0], c === 3 ? Math.log(k[c]) : k[c]] as [number, number])), 0.26, FIN - 0.04));
  // ---------- estado del globo ----------
  const sua = (P: [number, number][], q = 0.13) => suave(pista(P), q, FIN), s9 = fm + 0.45, ex = sua([[na0, 15], [cu0 + 0.2, 2.5], [ind, 2.5], [h2 + 0.1, 11], [pla - 0.2, 11], [mon + 0.25, 0], [pue - 0.1, 0], [no + 1, 5.5], [no + 1.7, 5.5], [no + 3.1, 9.62] /* 9,62 = ×10.000 */, [vet, 9.62], [vet + 1.1, 0], [hue - 0.9, 0], [hue - 0.1, 3], [m7 + 0.5, 14], [pie - 0.1, 14], [don + 0.4, 1], [atr - 0.1, 1], [lev + 0.2, 9.5], [lev + 0.9, 5], [men, 3], [hun + 0.55, 9.5], [s9, 9.5], [s9 + 1.3, 0], [t9 + 0.6, 0], [tie + 0.3, 4], [lig + 0.65, 9], [i11 - 0.1, 9], [i11 + 1.2, 2.5], [i12 - 0.3, 2.5], [nin + 0.5, 15]]);
  const col = sua([[pla, 1], [mon, 0], [pue - 0.1, 0], [no + 1, 1], [vet, 1], [vet + 1.1, 0], [hue - 0.5, 0], [m7, 0.9], [pie - 0.2, 0.9], [don - 0.35, 0], [atr - 0.1, 0], [lev + 0.2, 0.95], [lev + 0.9, 0.4], [men, 0.4], [hun + 0.5, 0.95], [s9, 0.95], [s9 + 1.2, 0], [t9 + 0.6, 0], [tie, 0.9], [i11, 0.9], [i11 + 1.2, 1]]);
  const cal = sua([[no, 0], [no + 1, 1], [vet, 1], [vet + 1, 0], [pie, 0], [don, 1], [s9, 1], [s9 + 1, 0]]), nivel = sua([[pla, 0], [mon, 1], [pue - 0.1, 1], [no + 1, 0]]), papa = sua([[no + 1.7, 0], [no + 2.85, 1], [vet - 0.05, 1], [vet + 0.85, 0]]);
  const rl = sua([[na0, 0.06], [cu0, 0.035], [pla - 0.3, 0.045], [mon + 0.6, 0.17], [nim, 0.17], [par + 0.2, 0.035], [hue - 0.8, 0.035], [m7, 0.06], [s9, 0.06], [s9 + 1.3, 0.035], [t9 + 0.5, 0.035], [tie, 0.06], [i11, 0.06], [i11 + 1.2, 0.035], [i12, 0.035], [nin, 0.06]]);
  // cortes: el tajo avanza por la esfera desde el borde que no se ve hasta el sitio que toca, y se cierra igual
  const cLat = sua([[na0, 3.6], [cu0 + 0.1, -88], [hue - 0.45, -88], [hue + 0.7, 4], [pie - 0.1, 4], [don + 0.4, -1.5], [s9 - 0.1, -1.5], [s9 + 1.35, -88], [i12 - 0.55, -88], [nin + 0.15, 3.6]]), cLon = sua([[t9 + 0.15, 172], [tie - 0.05, H0.lon], [i11 - 0.75, H0.lon], [i11 + 0.5, 172]]), cPan = sua([[oce, -75.8], [pac + 0.1, LC], [car + 0.1, LC], [agp - 0.35, -75.8]]);
  // continentes: de hoy a hace 120 millones de años mientras se nombra el océano; vuelven a su sitio cuando el fondo se hunde
  const plV = sua([[est - 0.1, 1], [oc9 + 0.35, 0.42], [tet - 0.1, 0], [t9 + 0.45, 0], [hu0 + 0.45, 1]]), plK = pista([[s9 + 0.9, 0], [est - 0.05, 1], [hu0 + 0.45, 1], [hu0 + 0.8, 0]]);
  const PA = pared(scene, M, 'lat', 4, -50, 235, -34, {batK: 0.42, nx: 1280, suelo: -57.2, lz: 0.45}), PL = pared(scene, M, 'lon', H0.lon, -89, 89, -42, {batK: 0.35, nx: 800, suelo: -57.2}), PP = pared(scene, P, 'lon', LC, 4.55, 12.45, -1.5, {batK: 0.34, modo: 1, suelo: -9}); PA.u.sub.value = 1; PA.u.ma.value.set(141.5, -8.5, 12); PA.u.me.value.set(79, -14.5, 13);
  // ---------- tiza, líneas y columnas ----------
  const T = (s: string, a: number, c?: string) => tiza(scene, s, a, c), L = (n: number, r: number, c: string, k: number) => linea(scene, n, r, c, k), haz = (q: number, n: number, r: number, c: string, k: number) => Array.from({length: q}, () => L(n, r, c, k));
  const A2: [number, number][] = [[4.8, 78.8], [-8.2, 147.2]], re = A2.map(([a, b]) => {const v = geoide(a, b, true), g = v < 0 ? Math.trunc(v) : Math.round(v); /* −106 m, como en el gancho */ return T(`${g > 0 ? '+' : '−'}${Math.abs(g)} m`, 9.5, '#f8f3e6');});
  const rp = T('PACÍFICO', 0.5), rc = T('CARIBE', 0.5), r20 = T('+20 cm', 0.34, '#ffe08a'), n5 = L(2, 0.006, '#ffffff', 1.4), ca = columna(scene, '#2f86c9', 26, 1, [6.4, 2.3, 1.15]), cb = columna(scene, '#3faeb8', 90, 7, [5.8, 1.6, 1.9]), ha6 = hueco(scene, '#2f86c9'), hb6 = hueco(scene, '#3faeb8'), mo6 = [0, 1].map(() => L(65, 0.010, '#ffffff', 1.3)), qp = T('PACÍFICO', 0.165), qc = T('CARIBE', 0.165), n6 = L(2, 0.007, '#ffffff', 1.3), fl6 = L(2, 0.014, '#ffd36b', 1.8);
  const hE = L(2, 0.05, '#ffffff', 1.5), rE = T('8.849 m', 1.15, '#f8f3e6'), bar7 = L(2, 0.13, '#ffe08a', 1.6), r7 = T('106 m', 5, '#ffe9a8'), tick = haz(5, 2, 0.08, '#ffe08a', 1.4), pl7 = haz(15, 24, 0.09, '#9ff2ff', 1.5), r8 = T('FALTA MASA', 3.9), ag = haz(11, 40, 0.09, '#bdfcff', 1.5), tir = haz(9, 24, 0.08, '#ffc46b', 1.6);
  const rT = T('TETIS', 12.5), rI = T('INDIA', 4.4), anos = [30, 60, 90, 120].map((m) => T(`HACE ${m} MILLONES\nDE AÑOS`, 5.6, '#ffe3a0'));
  const mar = Array.from({length: N}, (_, i) => Array.from({length: 24}, (_, j) => j / 23).every((k) => altura('indico', ...punto(i, k)) < 0.02)), li = haz(N, 24, 0.12, '#bfeaff', 1.4), pl12 = haz(13, 20, 0.1, '#ffd98a', 1.6), hz = L(2, 0.05, '#ffffff', 1.4), rt = L(90, 0.1, '#fff6e2', 1.15), ng = L(30, 0.07, '#ffffff', 1.3), bg = L(2, 0.16, '#ffd36b', 1.8);
  /** Punto (este, altura, sur) alrededor de un lugar, llevado a la esfera. */
  const F = (x: number, y: number, z: number): Vec => M.curva(H0.lat - z, H0.lon + x, y), FP = (x: number, y: number, z: number): Vec => M.curva(CY - z, CX + x, y);
  const entre = (t: number, a: number, b: number) => t > a && t < b;
  const cam2 = camera.clone(); let paso: (h: number) => Paso; // dónde estarán la cámara y el globo `h` segundos después: de ahí sale el desenfoque de movimiento
  return {scene, camera, look: {...LOOK_MAPA}, paso: (h) => paso(h), update: (t) => {
    const [la, lo, ld, inc, az, y, sup, sube] = cam.map((g) => g(t)), d = Math.exp(ld), e = ex(t), pp = papa(t), v1 = cLat(t), v2 = cLon(t), v3 = cPan(t), enPan = entre(t, vet, hue), r = rl(t);
    // el cambio de forma se hace con la Tierra lisa (exageración 0), así que no se ve
    forma.real = entre(t, nim, agp); [M, W, P].forEach((m) => (m.u.geo.value = forma.real ? D.geoTex : D.suaveTex));
    // globo
    M.set({t, ex: e, rel: r, col: col(t), cal: cal(t), niv: nivel(t), papa: ramp(pp, 0, 0.8), pk: ramp(t, ind - 0.35, ind + 0.75) * (1 - ramp(t, h2 - 0.7, h2 - 0.1))}); W.set({pk: 0});
    const salto = 0.13 * ramp(t, vei - 0.2, vei + 0.75, smooth) * (1 - ramp(t, car + 0.05, agp - 0.4)), qb = ramp(t, oce + 0.1, pac + 0.2); P.set({t, ex: e, col: col(t), papa: ramp(pp, 0, 0.8), rel: lerp(0.03, 0.05, qb), salto, pk: ramp(t, pan - 0.1, pan + 0.45) * (1 - qb)});
    [M, W, P].forEach((m) => {m.globo(1, la, lo); m.u.atm.value = 1 - 0.68 * ramp(inc, 30, 52);}); // de cerca y de lado, menos bruma azul
    P.mesh.visible = enPan; W.u.hy2.value.y = enPan ? -75.5 : -84.5; W.u.hy2.value.x = -84.5; M.mesh.visible = Math.abs(lo - 100) < 140;
    const on1 = v1 > -87.9, on2 = v2 < 171.9, on3 = v3 < -75.81; if (on1) M.corta('lat', v1, 1); else if (on3) M.corta('lon', v3, -1); else M.corta('lon', v2, -1, on2); P.corta('lon', v3, -1, on3);
    PA.mesh.visible = on1; PA.u.val.value = v1; PA.u.batK.value = 0.42 - 0.1 * ramp(t, pie, don) * (1 - ramp(t, s9, s9 + 1)); PL.mesh.visible = on2; PL.u.val.value = v2; PP.mesh.visible = on3; PP.u.val.value = v3;
    const [iLo, iLa] = plac(plK(t), plV(t));
    // cámara
    const an0 = K.normal(3.6 + 0.9, barLon(t)), an = Math.atan2(an0[0], an0[1]), incl = ramp(t, i12, nin + 0.5) * (1 - ramp(t, sig - 0.15, g12 + 0.9)), s0 = (e * geoide(la, lo)) / 107;
    vista(camera, [lo - H0.lon, y + sup * (1 - pp) * s0, H0.lat - la], d, inc, az, t, {sube, roll: -an * incl}); paso = (h) => {const [a1, o1, d1, i1, z1, y1, s1, b1] = cam.map((g) => g(t + h)); vista(cam2, [o1 - H0.lon, y1 + s1 * (1 - papa(t + h)) * (ex(t + h) * geoide(a1, o1)) / 107, H0.lat - a1], Math.exp(d1), i1, z1, t + h, {sube: b1, roll: -an * incl}); return {cam: cam2, globo: M.giro(a1, o1)};}; M.set({}, camera); P.set({}, camera); K.at.set();
    // la ruta y el barquito
    const u3 = UF + 0.035 * ramp(t, t1, por); K.tr.mesh.visible = K.N.g.visible = false;
    if (t < t1 - 0.2) {} else if (t < niv) K.marca(u3, t, ramp(t, t1 - 0.2, t1 + 0.3) * (1 - ramp(t, pla - 0.1, pla + 0.4)));
    else if (entre(t, lev, s9 + 0.8)) K.marca(0.97, t, ramp(t, d2 + 0.3, men + 0.2) * (1 - ramp(t, s9, s9 + 0.7)), 0.72, 1.1);
    else if (entre(t, i11, i12 + 0.4)) K.marca(UF + 0.03, t, ramp(t, i11 + 0.5, pen + 0.2) * (1 - ramp(t, i12 - 0.4, i12 + 0.2)));
    // «Pues no»: alturas reales
    A2.forEach(([a, b], i) => re[i].set(M.p(a + 7, b + [6, -6][i], 7), ramp(t, no + 0.2 + i * 0.25, no + 0.6 + i * 0.25), 1 - ramp(t, no + 1.6, no + 1.95), {cam: camera}));
    // Panamá: corte y columnas
    const f5 = 1 - ramp(t, car + 0.05, car + 0.35); rp.set(FP(LC - CX + 0.02, 0.46, 0.56), ramp(t, pac, pac + 0.45), f5, {cam: camera, s: 0.32}); rc.set(FP(LC - CX + 0.02, 0.3, -0.7), ramp(t, pac + 0.25, pac + 0.7), f5, {cam: camera, s: 0.32});
    const oE = ramp(t, niv - 0.35, niv + 0.05) * (1 - ramp(t, nim + 0.1, nim + 0.45)), yE = M.y(27.99, 86.93); hE.set((k) => M.curva(27.99, 86.93, lerp(yE + 0.1, yE + 1.5, k)), oE, oE); rE.set(M.curva(27.99, 86.93, yE + 2.2), ramp(t, niv - 0.25, niv + 0.3), oE, {cam: camera});
    n5.set((k) => FP(LC - CX + 0.02, 0, lerp(-1.4, 1.3, k)), ramp(t, vei - 0.3, vei + 0.9), 0.9 * f5, {d: 34}); r20.set(FP(LC - CX + 0.02, 0.17, 0.5), ramp(t, vei, alt), f5, {cam: camera, s: 0.7});
    // cada bloque se recorta de su mar, sale, deja el hueco abierto y se junta con el otro para compararlos
    const X6 = 0.3, ZP = [0.65, 0.36], ZC = [-1.1, -0.8], h6 = 0.92, y6 = 0.8, s6 = 1 - ramp(t, esp - 0.02, esp + 0.45), en = enPan && t > car, sube6 = ramp(t, agp + 0.05, men6 + 0.55), b6 = lerp(-h6, y6, sube6) + 0.018 * Math.sin(t * 1.7) * ramp(t, men6 + 0.3, pes), jun = ramp(t, men6 - 0.05, pes + 0.05), tapa = ramp(t, agp - 0.32, agp - 0.02), lej6 = 1 - ramp(t, esp + 0.55, esp + 1.05);
    const e6 = ramp(t, men6 + 0.1, men6 + 0.75) * s6, q6 = ramp(t, pes - 0.05, esp - 0.35, smooth), hP = h6 + 0.24 * q6, gr = ramp(t, men6 - 0.05, sal + 0.45), abre = en && t > agp && lej6 > 0.01, agua6 = ramp(t, agp + 0.35, agp + 0.7) * (1 - ramp(t, sal, pes + 0.5));
    [[ca, ZP, hP, 0], [cb, ZC, h6, 0.06]].forEach(([c, z, h, r0]) => (c as typeof ca).set(FP(X6, 0, lerp((z as number[])[0], (z as number[])[1], jun)), en ? (h as number) : 0, gr, t + (r0 as number), {b: b6, op: tapa * lej6, agua: agua6}));
    ha6.set(FP(X6, 0, ZP[0]), h6, t, abre); hb6.set(FP(X6, 0, ZC[0]), h6, t, abre); [[P.u.bo1, ZP[0]], [P.u.bo2, ZC[0]]].forEach(([q, z]) => (q as {value: any}).value.set(CX + X6, CY - (z as number), abre ? 0.2531 : 0, abre ? 0.25 : 0));
    mo6.forEach((l, i) => {const z = [ZP, ZC][i][0]; l.set((k) => {const q = (k * 4) % 4, n = Math.min(3, Math.floor(q)), g = q - n, c = [[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]], a = c[n], b = c[n + 1]; return FP(X6 + 0.2531 * lerp(a[0], b[0], g), 0.008, z + 0.25 * lerp(a[1], b[1], g));}, en ? ramp(t, agp - 0.75, agp - 0.05) : 0, 0.95 * (1 - ramp(t, agp + 0.5, men6 + 0.2)));}); // tiza que marca el corte
    qp.set(FP(X6 + 0.34, b6 - 0.14, ZP[1]), e6, s6, {cam: camera}); qc.set(FP(X6 + 0.34, b6 - 0.14, ZC[1]), e6, s6, {cam: camera}); n6.set((k) => FP(X6 + 0.26, b6 + h6, lerp(-1.2, 0.76, k)), q6, 0.9 * s6, {d: 22}); fl6.set((k) => FP(X6 + 0.27, b6 + lerp(h6, hP, k), ZP[1] + 0.33), q6, s6);
    // cien metros y gravedad
    const z7 = H0.lat - 4 + 0.12, y7 = M.y(4, H0.lon), q7 = ramp(t, cie + 0.15, m7 + 0.3, smooth), o7 = 1 - ramp(t, es7 + 0.1, es7 + 0.5), g7 = 1 - ramp(t, pie - 0.05, pie + 0.4); bar7.set((k) => F(0, lerp(0, y7, k), z7), q7, o7); tick.forEach((l, i) => {const yy = (y7 * (i + 1)) / 5; l.set((k) => F(lerp(0, i === 4 ? 1.7 : 1, k), yy, z7), ramp(q7, (i + 0.6) / 5, (i + 1) / 5), o7);}); r7.set(F(-0.2, 3.6, z7), ramp(t, cie + 0.2, m7 + 0.25), o7, {cam: camera});
    pl7.forEach((l, i) => {const x = (i - 7) * 2.6; l.set((k) => F(x, M.y(4, H0.lon + x) + lerp(5.5, -11, k), z7), ramp(t, es7 - 0.05, gra + 0.6), 0.9 * g7, {cola: 2.4, f: t * 0.9 + i * 0.37});});
    // más masa, menos masa
    const va = 1 - ramp(t, lev + 0.2, lev + 0.8), m8 = ramp(t, mas - 0.3, masa + 0.6, smooth), z8 = H0.lat + 1.5 + 0.1, A = 141.5; PA.u.mas.value = m8 * va; PA.u.men.value = ramp(t, d2, men + 0.7, smooth) * (1 - ramp(t, s9 + 0.2, s9 + 1.2));
    ag.forEach((l, i) => {const g = Math.PI * (0.06 + (0.88 * i) / 10); l.set((k) => {const R = lerp(15, 3.4, k); return M.p(-1.3 + Math.sin(g) * R * 0.75, A + Math.cos(g) * R * 0.9, 0.25);}, ramp(t, atr - 0.2, atr + 0.7), 0.85 * va, {cola: 2.2, f: t * 0.9 + rnd(i, 2)});});
    tir.forEach((l, i) => {const g = Math.PI * (0.16 + (0.68 * i) / 8); l.set((k) => {const R = lerp(9.5, 5.6, k); return F(A - H0.lon + Math.cos(g) * R * 1.15, -8.5 + Math.sin(g) * R * 0.72, z8);}, m8, 0.9 * m8 * va, {cola: 1.8, f: t * 0.8 + rnd(i, 5)});});
    r8.set(F(0, -13.2, z8), ramp(t, fal - 0.05, fal + 0.7), 1 - ramp(t, s9 + 0.05, s9 + 0.4), {cam: camera});
    // el Tetis
    const o9 = 1 - ramp(t, t9 + 0.5, t9 + 0.9); rT.set(M.curva(6, 82, 0.6), ramp(t, tet - 0.05, tet + 0.55), o9); rI.set(M.curva(iLa - 0.5, iLo, 0.6), ramp(t, est + 0.6, est + 1.0), 1 - ramp(t, tet - 0.5, tet - 0.2)); const v9 = plV(t), kA = clamp((1 - v9) * 4 - 1, 0, 3); anos.forEach((q, i) => q.set(M.curva(45, 77, 7), 1, (1 - ramp(Math.abs(kA - i), 0.3, 0.5)) * ramp(t, est + 0.35, est + 0.75) * o9, {cam: camera}));
    PL.u.losa.value = ramp(t, hu0 - 0.1, tie + 1, (k) => k); PL.u.plu.value = ramp(t, sub - 0.45, lig + 0.55, (k) => k);
    // ¿por qué no lo rellena?
    const f11 = ramp(t, q11, agu + 0.2), s11 = ramp(t, agu + 0.15, rel + 0.7, smooth), o11 = 1 - ramp(t, i12 - 0.35, i12 + 0.1); li.forEach((l, i) => l.set((k) => M.p(...punto(i, k), 0.2), f11, (mar[i] ? 1 : 0) * lerp(0.95, 0.6, s11) * o11, {cola: 1.9, f: t * 0.75 + rnd(i, 3)}));
    // para el agua no hay bajada
    const z12 = H0.lat - 3.6 + 0.12, enG = t < t1 - 0.2 || t > fn + 0.35, bl = t < t1 ? barH(t) : t > fn + 0.35 ? barH(0) : barLon(t), o12 = t < t1 ? 1 - ramp(t, cu0 - 0.4, t1 - 0.2) : ramp(t, i12 + 0.5, nin + 0.2) * (1 - ramp(t, fn, fn + 0.35)) + ramp(t, fn + 0.45, FIN - 0.15); rt.set((k) => {const x = lerp(50, H0.lon, k); return F(x - H0.lon, M.y(3.6, x) + 0.12, z12);}, (bl - 0.6 - 50) / 28.8, o12, {d: 26, r: 0.0009 * d}); if (enG || entre(t, i12 + 0.4, fn + 0.36)) {K.tr.mesh.visible = false; K.barco(4.5, bl, 90, t, o12, 1.1);}
    const y0 = M.y(3.6, 64.5) + 0.12, oG = t < t1 ? 1 - ramp(t, na0 + 0.1, na0 + 0.7) : 0; ng.set((k) => F(lerp(64.5, 84, k) - H0.lon, y0, z12), ramp(t, 0.35, m0 - 0.2), 0.9 * oG, {d: 30}); bg.set((k) => F(bl + 0.9 - H0.lon, lerp(y0, M.y(3.6, bl + 0.9) + 0.3, k), z12), 1, ramp(t, 0.9, 1.3) * oG); // nivel de salida y lo que ha bajado
    const p = M.p(4.5, bl, 0.05); hz.set((k) => {const q = lerp(-7, 7, k); return [p[0] + Math.cos(an) * q, p[1] - Math.sin(an) * q + 0.12, p[2] + 0.9];}, ramp(t, nin + 0.1, b12 + 0.45), 1 - ramp(t, sig - 0.3, sig), {d: 18});
    pl12.forEach((l, i) => {const x = (i - 6) * 2.9, m = K.normal(3.6, H0.lon + x), yy = M.y(3.6, H0.lon + x); l.set((k) => F(x - m[0] * lerp(-2.4, 9, k), yy - lerp(-2.4, 9, k), z12), ramp(t, sig, g12 + 0.9, smooth), 1 - ramp(t, eso - 0.05, eso + 0.3), {cola: 2, f: t * 0.9 + i * 0.31});});
  }};
};
