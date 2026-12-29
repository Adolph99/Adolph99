// TODO el vídeo es UNA SOLA TOMA sobre UN SOLO globo. Cada valor (cámara, altura del mar, corte…) es una pista continua cuyos puntos se colocan por PALABRA (cue).
import * as THREE from 'three';
import {Built, Paso, lerp, ramp, rnd, smooth} from '../engine';
import {DURATION, cue, span} from '../timing';
import {D, altura, forma, geoide} from '../datos';
import {LOOK_MAPA, Mapa, Vec, linea, pared, tiza, vista} from '../mapa';
import {H0, indico} from './_indico';
import {ALTO, VANO, marco, pecera, pt, puente, satelite} from './_curvo';
import {pista, suave} from './_pista';
const NY = {lat: 40.61, lon: -74.04}, TK = {lat: 27, lon: -44}, MO = {lat: 44.6, lon: 170.2}, RUMBO = 40; // rumbo del puente: a lo largo de la costa
const N = 30, punto = (i: number, k: number): [number, number] => {const g = (i / N) * Math.PI * 2 + 0.1, r = lerp(29, 13, k); return [H0.lat - 1.5 + Math.sin(g) * r * 0.9, H0.lon + 1 + Math.cos(g) * r];};
export const build = (): Built => {
  const K = indico({nx: 700}), {scene, camera, M, W} = K, orig: [number, number] = [H0.lon, H0.lat];
  const PN = new Mapa(scene, 'ny', {nx: 520, centro: orig, borde: 0.8}), PM = new Mapa(scene, 'monte', {nx: 480, centro: orig, borde: 0.8}), todos = [M, W, PN, PM]; camera.filmOffset = 0.22; // el centro de la zona segura queda un poco a la izquierda
  // ---------- palabras ----------
  const f = (s: string, w: string, n = 0) => cue(s, w, n, true), c = cue, ini = (s: string) => span(s)[0], FIN = DURATION;
  const rec = c('S00', 'perfectamente'), rcf = f('S00', 'rectas'), arr = c('S00', 'arriba'), sep = c('S00', 'separadas'), aba = f('S00', 'abajo');
  const s1 = ini('S01'), cua = c('S01', 'cuatro'), cen = f('S01', 'centímetros'), exp1 = c('S01', 'explica'), cur1 = f('S01', 'curva');
  const s2 = ini('S02'), imp = c('S02', 'imposible'), niv2 = c('S02', 'nivel'), raz = f('S02', 'razón'), niv3 = c('S02', 'nivel', 1), nop = c('S02', 'no'), pla2 = f('S02', 'plano');
  const s3 = ini('S03'), pec = c('S03', 'pecera'), ech = c('S03', 'echas'), ag3 = f('S03', 'agua'), que = c('S03', 'queda'), pl3 = f('S03', 'plana'), par3 = c('S03', 'parece'), peq = c('S03', 'pequeña'), met3 = c('S03', 'metro'), cu3 = c('S03', 'curva'), pero3 = c('S03', 'pero', 1), gri = f('S03', 'gripe');
  const s4 = ini('S04'), ima = c('S04', 'imagina'), kil4 = f('S04', 'kilómetros'), ahi4 = c('S04', 'ahí'), cen4 = c('S04', 'centro'), dos4 = c('S04', 'doscientos'), rect = c('S04', 'recta'), bor = f('S04', 'bordes');
  const s5 = ini('S05'), ang = c('S05', 'ángulo'), gra5 = f('S05', 'gravedad'), red = c('S05', 'redonda'), aba5 = c('S05', 'abajo'), pts5 = f('S05', 'partes'), tor5 = c('S05', 'torres'), abr5 = c('S05', 'abren'), mar5 = c('S05', 'mar'), cur5 = c('S05', 'curva'), pl5 = f('S05', 'planeta');
  const s6 = ini('S06'), den = f('S06', 'dentro'), don = c('S06', 'donde'), mas = c('S06', 'más'), masa = f('S06', 'masa'), atr = c('S06', 'atrae'), sub = f('S06', 'sube'), d2 = c('S06', 'donde', 1), fal = c('S06', 'falta'), baj = f('S06', 'baja');
  const s7 = ini('S07'), cie = c('S07', 'ciento'), m7 = f('S07', 'metros'), hoy = c('S07', 'hoyo'), rep = c('S07', 'reparte'), mil = c('S07', 'miles'), km7 = f('S07', 'kilómetros'), dt = c('S07', 'dos'), kk7 = f('S07', 'kilómetro'), si7 = c('S07', 'si'), pel = c('S07', 'pelota'), mt7 = f('S07', 'metro'), fin7 = c('S07', 'fina'), cab = f('S07', 'cabello');
  const s8 = ini('S08'), rel8 = f('S08', 'rellena'), cor8 = c('S08', 'corre'), lad8 = f('S08', 'lado'), ah8 = c('S08', 'ahí'), no8 = c('S08', 'no', 1), nin = f('S08', 'ninguno'), ya8 = c('S08', 'ya'), nv8 = f('S08', 'nivel');
  const s9 = ini('S09'), sat = c('S09', 'satélites'), mid = c('S09', 'miden'), mar9 = f('S09', 'mar'), enc = c('S09', 'encima'), mon = c('S09', 'montañas'), smr = f('S09', 'submarinas'), bul = c('S09', 'bultos'), ag9 = f('S09', 'agua'), co9 = c('S09', 'con'), dib = c('S09', 'dibujó'), oc9 = f('S09', 'océano');
  const s10 = ini('S10'), si10 = f('S10', 'sí'), bus = c('S10', 'busca'), nv10 = f('S10', 'nivel'), nop10 = c('S10', 'no'), pl10 = f('S10', 'plano'), es10 = c('S10', 'es', 1), ult = c('S10', 'nivel', 1);
  // ---------- cámara: tiempo, lat, lon, distancia, inclinación, giro, altura del punto, ¿sigue la superficie?, encuadre ----------
  const _ = NaN, C: number[][] = [
    [0, NY.lat, NY.lon, 32, 78, 38, 3.4, 0, 0.05], [rcf, NY.lat, NY.lon, 34, 78, 45, 3.6, 0, 0.05], [aba, NY.lat, NY.lon, 34, 77, 50, 3.9, 0, 0.05],
    [s1 + 0.9, NY.lat, NY.lon, 37, 69, 54, 3.8, 0, 0.05], [cua - 0.2, NY.lat, NY.lon, 33, 77, 50, 4.4, 0, 0.05], [cen + 0.2, NY.lat, NY.lon, 32.5, 77, 49, 4.5, 0, 0.05],
    // de lado: la curva del mar contra la recta
    [cur1, 38, -62, 112, 83, 28, -9, 0, 0.05], [raz, 36, -58, 104, 84, 14, -8, 0, 0.05], [pla2 - 0.1, 34, -54, 98, 84, 6, -7.5, 0, 0.05],
    [s3 + 0.9, TK.lat, TK.lon, 36, 77, -12, 2.6, 0, 0.05], [pec, TK.lat, TK.lon, 32, 74, -14, 2.0, 0, 0.05], [pl3, TK.lat, TK.lon, 30, 77, -8, 1.9, 0, 0.05], [peq, TK.lat, TK.lon, 31, 76, -6, 1.6, 0, 0.05], [met3, TK.lat, TK.lon, 32, 77, -5, 1.6, 0, 0.05], [cu3 + 0.5, TK.lat, TK.lon, 43, 79, -3, 4.6, 0, 0.05], [gri, TK.lat, TK.lon, 43, 79, -1, 4.6, 0, 0.05],
    [ima, TK.lat, TK.lon, 33, 78, 0, 3.4, 0, 0.05], [kil4 + 0.3, TK.lat, TK.lon, 222, 79, 0, 0, 0, 0.05], [ahi4, TK.lat, TK.lon, 224, 80, 0, 1, 0, 0.05], [dos4, TK.lat, TK.lon, 208, 81, 1, 2, 0, 0.05], [bor, TK.lat, TK.lon, 210, 81, 2, 2, 0, 0.05],
    // la Tierra entera de lado: las plomadas van al centro
    [ang, 38, -66, 210, 84, 32, -20, 0, 0.05], [red, NY.lat, NY.lon, 275, 86, 50, -33, 0, 0.05], [pts5, NY.lat, NY.lon, 280, 86, 50, -33, 0, 0.05], [abr5, NY.lat, NY.lon, 145, 84, 50, 4, 0, 0.05], [mar5, NY.lat, NY.lon, 165, 84, 46, 1, 0, 0.05], [pl5, NY.lat, NY.lon, 255, 80, 40, -18, 0, 0.05],
    // Atlántico → África → Nueva Guinea → India, con el globo abierto
    [s6 + 0.8, 20, 20, 262, 40, 20, -10, 0, 0.05], [mas - 0.3, -1.5, 136, 92, 52, 9, -1.4, 0, 0.075], [masa + 0.6, -1.5, 141.4, 75, 51, 8, -1.2, 0, 0.075], [sub - 0.1, -1.5, 141.2, 73, 52, 3, 1.8, 0, 0.075], [lerp(sub, fal, 0.5), _, _, 98, 50, _, _, _, _], [fal + 0.35, -1.5, 80, 80, 51, -3, -3.6, 0, 0.075], [baj + 0.1, -1.5, 79, 76, 51, -3, -4, 0, 0.075],
    [cie, 4, 78.6, 80, 54, -4, -2, 0, 0.05], [m7 + 0.3, 4, 78.8, 75, 55, 0, -2, 0, 0.05], [hoy, 4, 78, 80, 55, 2, -2, 0, 0.05], [mil, 4, 66, 104, 56, 0, -2, 0, 0.05], [km7 + 0.1, 4, 65.5, 108, 56, 0, -2, 0, 0.05], [dt + 0.5, 4, 70, 70, 58, 0, -1.5, 0, 0.05], [kk7, 4, 70.5, 66, 58, 0, -1.5, 0, 0.05],
    [pel, 6, 77, 400, 10, 0, 0, 1, 0.03], [mt7 + 0.3, 6, 79, 410, 8, 3, 0, 1, 0.03], [cab, 5, 82, 380, 8, 5, 0, 1, 0.03],
    [s8 + 0.8, 5, 79, 172, 28, 8, 0, 1, 0.05], [rel8, 5, 79, 158, 32, 2, 0, 1, 0.05], [lad8 - 0.3, 4.5, 79, 140, 38, 0, 0, 1, 0.05], [no8, 3.48, 78.8, 84, 56, 0, -1.5, 1, 0.06], [nin, 3.48, 78.6, 78, 57, 1, -1.5, 1, 0.06], [nv8, 3.48, 78.6, 72, 58, 0, -1.5, 1, 0.06],
    [sat + 0.35, 26, 128, 196, 34, -14, 2, 0, 0.05], [mar9, 33, 158, 150, 44, -8, 2, 0, 0.05], [mon, 44.4, MO.lon, 27, 62, -5, -0.9, 0, 0.05], [ag9 + 0.15, 44.4, MO.lon, 20.5, 64, 4, -0.5, 0, 0.05], [dib + 0.15, 24, 182, 270, 14, 0, 0, 0, 0.04], [oc9, 18, 204, 285, 10, 0, 0, 0, 0.04],
    [si10 + 0.1, 32, 296, 150, 70, 10, -8, 0, 0.05], [bus, 34, 304, 106, 83, 10, -8, 0, 0.05], [FIN, 35, 300, 98, 84, 14, -7.5, 0, 0.05],
  ];
  const cam = [1, 2, 3, 4, 5, 6, 7, 8].map((q) => suave(pista(C.filter((k) => !Number.isNaN(k[q])).map((k) => [k[0], q === 3 ? Math.log(k[q]) : k[q]] as [number, number])), 0.24, FIN - 0.02));
  // ---------- estado del globo ----------
  const sua = (P: [number, number][], q = 0.13) => suave(pista(P), q, FIN);
  const ex = sua([[don, 0], [atr - 0.1, 0.6], [sub + 0.1, 9], [sub + 0.7, 5], [fal, 3], [baj + 0.2, 9.5], [cie, 10], [m7 + 0.2, 14], [hoy - 0.1, 14], [hoy + 1.1, 1.1], [km7 + 0.2, 1.1], [dt + 0.6, 5], [kk7, 5], [si7 + 0.6, 0], [s8 + 0.2, 0], [s8 + 1.2, 6], [no8, 12], [nv8 + 0.1, 12], [sat, 0]]);
  const col = sua([[don - 0.1, 0], [atr, 0], [sub, 0.95], [d2, 0.5], [baj, 0.95], [hoy, 0.95], [km7, 0.6], [kk7, 0.7], [si7 + 0.8, 0], [s8 + 0.3, 0], [s8 + 1.2, 1], [nv8, 0.95], [sat, 0]]), cal = sua([[don, 0], [mas, 1], [baj, 1], [cie, 0]]);
  const rl = sua([[0, 0.05], [aba, 0.05], [s2, 0.03], [s6, 0.035], [cie, 0.06], [si7, 0.05], [s8, 0.035], [no8, 0.06], [sat, 0.035]]);
  const cLat = sua([[s6 + 0.7, -88], [mas - 0.2, -1.5], [baj, -1.5], [cie, 4], [si7 + 0.05, 4], [pel - 0.05, -88], [lad8 - 0.2, -88], [no8, 3.6], [nv8 + 0.05, 3.6], [sat + 0.1, -88], [mar9 - 0.2, -88], [enc + 0.55, 44.6], [ag9 + 0.15, 44.6], [dib + 0.1, -88]]);
  const PA = pared(scene, M, 'lat', 4, -50, 235, -34, {batK: 0.42, nx: 1100, suelo: -57.2, lz: 0.45}); PA.u.sub.value = 1; PA.u.ma.value.set(141.5, -8.5, 12); PA.u.me.value.set(79, -14.5, 13);
  const q9 = {batK: 0.3, gro: 6, suelo: -57.2, lz: 0.5}, PW = [[100, 240, W], [100, 157.0, W], [180.0, 240, W], [157, 180, PM]].map(([a, b, m]) => pared(scene, m as Mapa, 'lat', 44.6, a as number, b as number, -20, {...q9, nx: m === PM ? 900 : 300}));
  // ---------- rótulos, líneas y piezas ----------
  const T = (s: string, a: number, k = '#ffffff') => tiza(scene, s, a, k), L = (n: number, k: string, q: number) => linea(scene, n, 0.05, k, q), haz = (z: number, n: number, k: string, q: number) => Array.from({length: z}, () => L(n, k, q));
  const PT = puente(scene), PC = pecera(scene), SA = satelite(scene), AM = '#ffd23f', CI = '#7fe3ff';
  const plo = haz(2, 2, CI, 1.2), b0 = L(2, '#ffffff', 1.5), b1 = L(2, '#ffffff', 1.5), gap = haz(2, 2, AM, 2.2), tk = haz(4, 2, AM, 1.6), r4 = T('4 cm', 1.05, AM);
  const recta = L(2, '#ffffff', 1.4), curva = L(120, CI, 1.7), rPL = T('PLANO', 5.2), rNI = T('NIVEL', 5.2, CI);
  const ari = haz(8, 40, '#d6ebf5', 0.6), sup = L(90, CI, 1.9), re3 = L(2, '#ffffff', 1.5), co3 = haz(3, 2, '#ffffff', 1.3), r1m = T('1 m', 1.1), r100 = T('100 km', 7), bar4 = L(2, AM, 2), r196 = T('casi 200 m', 7, AM);
  const ray = haz(13, 30, '#ffd98a', 1.25), esq = haz(26, 2, '#ffffff', 1.2), nuc = L(40, '#ffd98a', 1.4);
  const ag = haz(11, 40, '#bdfcff', 1.5), tir = haz(9, 24, '#ffc46b', 1.6), bar7 = L(2, AM, 1.7), r7 = T('106 m', 5.6, AM), ho7 = L(60, '#ffffff', 1.4), ho7t = haz(2, 2, '#ffffff', 1.4), r3k = T('3.000 km', 6), tri = haz(3, 2, AM, 1.8), rt1 = T('1 km', 2.7), rt2 = T('2 o 3 cm', 2.7, AM), nor = L(80, '#ffffff', 1.1), dia = haz(3, 2, '#ffffff', 1.5), rD = T('1 m', 17);
  const mar = Array.from({length: N}, (_q, i) => Array.from({length: 24}, (_r, j) => j / 23).every((k) => altura('indico', ...punto(i, k)) < 0.02)), li = haz(N, 24, '#bfeaff', 1.4), pl8 = haz(11, 20, '#ffd98a', 1.6), es8 = haz(22, 2, '#ffffff', 1.1);
  const hac = haz(5, 24, CI, 1.3), orb = L(90, '#ffffff', 0.9), anill = L(50, CI, 1.6), sup9 = L(60, CI, 1.8), re9 = L(2, '#ffffff', 1.3), fl9 = haz(7, 24, '#ffd98a', 1.5);
  const F = (x: number, y: number, z: number): Vec => M.curva(H0.lat - z, H0.lon + x, y), sg = (a: Vec, b: Vec) => (k: number): Vec => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
  const cam2 = camera.clone(); let paso: (h: number) => Paso;
  return {scene, camera, look: {...LOOK_MAPA}, paso: (h) => paso(h), update: (t) => {
    const [la, lo, ld, inc, az, y, spu, sube] = cam.map((g) => g(t)), d = Math.exp(ld), e = ex(t), v1 = cLat(t), R = d * 0.00115, op = (a: number, b: number, z: number, w: number) => ramp(t, a, b) * (1 - ramp(t, z, w));
    forma.real = false; todos.forEach((m) => (m.u.geo.value = D.suaveTex));
    // globo; el bulto de agua y el barrido que descubre el fondo
    const bu = 0.95 * ramp(t, bul - 1.0, bul + 0.35) * (1 - ramp(t, co9 + 0.5, dib)), nv = Math.max(ramp(t, co9 + 0.1, dib - 0.15) * (1 - ramp(t, oc9 + 0.25, si10 + 0.2)), 0.9 * ramp(t, s3 - 0.2, pec - 0.3) * (1 - ramp(t, ima + 0.2, kil4 + 0.3))), sw = lerp(8, 172, ramp(t, dib - 0.25, oc9 + 0.35, (k) => k));
    M.set({t, ex: e, rel: rl(t), col: col(t), cal: cal(t), niv: nv, pk: 0}); [PN, PM].forEach((m) => m.set({t, ex: e, rel: rl(t), col: col(t), cal: 0, niv: nv}));
    todos.forEach((m) => {m.globo(1, la, lo); m.u.atm.value = 1 - 0.6 * ramp(inc, 30, 52); m.u.bul.value.set(MO.lon, MO.lat, 1.75, bu); m.u.bar.value.set(105, t < s9 ? -10 : sw);});
    const pac = t > s7 && t < s10 + 0.2; W.u.hy2.value.set(...((pac ? [157, 180, 30, 52] : [-90, -58, 30, 50]) as [number, number, number, number])); PN.mesh.visible = !pac; PM.mesh.visible = pac;
    const on1 = v1 > -87.9, enM = t > mar9 - 0.3; M.corta('lat', v1, 1, on1); [PN, PM].forEach((m) => m.corta('lat', v1, 1, on1)); PA.mesh.visible = on1 && !enM; PA.u.val.value = v1; PA.u.batK.value = 0.38;
    PW.forEach((p, i) => {p.mesh.visible = on1 && enM && (i === 0 ? v1 < 30.8 : v1 >= 30.8); p.u.val.value = v1;});
    // cámara
    const s0 = (e * geoide(la, lo)) / 107; vista(camera, [lo - H0.lon, y + spu * s0, H0.lat - la], d, inc, az, t, {sube});
    paso = (h) => {const [a1, o1, d1, i1, z1, y1, p1, b1_] = cam.map((g) => g(t + h)); vista(cam2, [o1 - H0.lon, y1 + (p1 * ex(t + h) * geoide(a1, o1)) / 107, H0.lat - a1], Math.exp(d1), i1, z1, t + h, {sube: b1_}); return {cam: cam2, globo: M.giro(a1, o1)};};
    M.set({}, camera); [PN, PM].forEach((m) => m.set({}, camera)); K.at.set(); K.tr.mesh.visible = K.N.g.visible = false;
    // ---------- el puente ----------
    const mP = marco(M, NY.lat, NY.lon, RUMBO), g5 = ramp(t, aba5, tor5), kP = 1 + 1.5 * g5, oP = (1 - ramp(t, s2 + 0.2, s3)) + ramp(t, red, red + 0.6) * (1 - ramp(t, pl5 - 0.2, s6 + 0.5)); PT.set(mP, {k: kP, op: Math.min(1, oP)});
    [-1, 1].forEach((s, i) => {const x = s * VANO; plo[i].set(sg(pt(mP, x, -0.0, 0.9), pt(mP, x, ALTO + 1.1, 0.9)), ramp(t, rec - 0.1, rcf), 1 - ramp(t, arr - 0.1, arr + 0.4), {d: 13, r: R});
      const T0 = pt(mP, x, ALTO + 0.75, 0.9), un = pt(mP, 0, ALTO + 0.75, 0.9), base = 2 * (180 / Math.PI) * Math.sin((VANO * Math.PI) / 180), dir = new THREE.Vector3(T0[0] - un[0], 0, 0).set(...pt(mP, VANO, 0, 0.9)).sub(new THREE.Vector3(...pt(mP, -VANO, 0, 0.9))).normalize(), mm = new THREE.Vector3(...pt(mP, -VANO, ALTO + 0.75, 0.9)).add(new THREE.Vector3(...pt(mP, VANO, ALTO + 0.75, 0.9))).multiplyScalar(0.5), bo = mm.clone().addScaledVector(dir, (s * base) / 2);
      gap[i].set(sg([bo.x, bo.y, bo.z], T0), ramp(t, sep - 0.1, sep + 0.45), 1 - ramp(t, exp1 - 0.2, exp1 + 0.4), {r: R * 2.6});
      if (!i) {const lb = ramp(t, arr + 0.05, sep - 0.05), y0 = pt(mP, 0, 0.35, 0.95), z0 = new THREE.Vector3(...pt(mP, -VANO, 0.35, 0.95)).add(new THREE.Vector3(...pt(mP, VANO, 0.35, 0.95))).multiplyScalar(0.5), z = z0.lerp(mm, lb), P = (q: number): Vec => {const v = z.clone().addScaledVector(dir, (q * base) / 2); return [v.x, v.y, v.z];}; void y0; b0.set(sg(P(-1), P(1)), ramp(t, aba - 2.9 < 0 ? 0 : rcf - 0.1, arr), 1 - ramp(t, exp1 - 0.2, exp1 + 0.4), {r: R * 1.3});}
      [ALTO + 0.45, ALTO + 0.45].forEach((h, j) => {const p0 = j ? T0 : ([bo.x, bo.y, bo.z] as Vec), up = mP.U; tk[i * 2 + j].set(sg([p0[0] - up.x * 0.28, p0[1] - up.y * 0.28, p0[2] - up.z * 0.28], [p0[0] + up.x * 0.28, p0[1] + up.y * 0.28, p0[2] + up.z * 0.28]), ramp(t, sep + 0.1, sep + 0.5), 1 - ramp(t, exp1 - 0.2, exp1 + 0.4), {r: R * 1.3}); void h;});});
    b1.mesh.visible = false; r4.set(pt(mP, 0, ALTO + 1.95, 0.9), ramp(t, cua - 0.15, cua + 0.35), 1 - ramp(t, exp1 - 0.2, exp1 + 0.4), {cam: camera});
    // ---------- plano contra nivel (al principio y al final) ----------
    const fin = t > s10 - 1, z2 = {lat: fin ? la : la, lon: lo}, mL = marco(M, z2.lat, z2.lon, 90 - az), dc = fin ? ramp(t, bus - 0.1, nv10) : ramp(t, exp1 + 0.35, cur1 + 0.2), oc = fin ? 1 : 1 - ramp(t, s3 - 0.2, s3 + 0.4), dr = fin ? ramp(t, nop10 - 0.2, pl10 - 0.1) : ramp(t, imp - 0.6, imp + 0.3), am = 46, enC = (!fin && t > exp1) || t > bus - 0.2;
    curva.set((k) => pt(mL, lerp(-am, am, k), 0.35), enC ? dc : 0, oc, {r: R * 2.4}); recta.set(sg(pt(mL, 0, 0.5).map((v, i) => v - mL.A.getComponent(i) * 30) as Vec, pt(mL, 0, 0.5).map((v, i) => v + mL.A.getComponent(i) * 30) as Vec), enC ? dr : 0, oc * (fin ? 1 - 0.6 * ramp(t, es10, ult) : 1), {r: R * 1.5, d: 34});
    const kr = d / 100, at = (x: number, up: number, cu: boolean): Vec => {const p = cu ? pt(mL, x, up) : (pt(mL, 0, 0.5).map((v, i) => v + mL.A.getComponent(i) * x + mL.U.getComponent(i) * up) as Vec); return p;};
    rPL.set(at(-3 * kr, 4.2 * kr, false), enC ? (fin ? ramp(t, pl10 - 0.55, pl10 - 0.1) : ramp(t, pla2 - 0.6, pla2 - 0.1)) : 0, oc * (fin ? 1 - 0.6 * ramp(t, es10, ult) : 1), {cam: camera, s: kr}); rNI.set(at(-3 * kr, -6.5 * kr, true), enC ? (fin ? ramp(t, nv10 - 0.5, nv10) : ramp(t, niv2 - 0.1, niv2 + 0.4)) : 0, oc, {cam: camera, s: kr * (fin ? 1 + 0.18 * ramp(t, ult - 0.1, ult + 0.4) : 1)});
    // ---------- la pecera: de un metro a cien kilómetros ----------
    const gr = ramp(t, ima + 0.1, kil4 + 0.2, smooth), Lp = 6 * Math.pow(46 / 6, gr), Hp = lerp(3.7, 6.2, gr), Ap = lerp(3, 5, gr), op3 = op(pec - 0.75, pec - 0.15, s5 + 0.1, s5 + 0.8), lle = lerp(0.42, Hp * 0.78, ramp(t, ech - 0.1, ag3 + 0.35)), mT = marco(M, TK.lat, TK.lon, 90); mT.b = 0.25 + 3 * (1 - ramp(t, pec - 0.75, pec + 0.05)) * (1 - gr);
    PC.set(mT, Lp, Hp, Ap, lle, t, op3, 1 - ramp(t, ima + 0.1, ima + 0.9)); const zF = Ap / 2, hF = lle, x2 = Lp / 2;
    [[0, zF, 0], [Hp, zF, 0], [Hp, -zF, 0], [0, -zF, 0]].forEach(([h, z], i) => ari[i].set((k) => pt(mT, lerp(-x2, x2, k), h, z), 1, op3 * (i === 3 ? 0.3 : i === 2 ? 0.5 : 1), {r: R * 1.1})); [[-1, 1], [1, 1], [-1, -1], [1, -1]].forEach(([s, z], i) => ari[4 + i].set((k) => pt(mT, s * x2, Hp * k, z * zF), 1, op3 * (z > 0 ? 1 : 0.5), {r: R * 1.1}));
    sup.set((k) => pt(mT, lerp(-x2, x2, k) * 0.99, hF, zF), 1, op3 * ramp(t, que - 0.2, que + 0.4), {r: R * 2.1});
    const a3 = pt(mT, -x2 * 0.99, hF, zF + 0.02), b3 = pt(mT, x2 * 0.99, hF, zF + 0.02), o3 = op(que, que + 0.2, cu3 + 0.1, cu3 + 0.6), o4 = op(rect - 1.2, rect - 0.6, s5 + 0.1, s5 + 0.7); re3.set(sg(a3, b3), t < s4 ? ramp(t, que, pl3) : ramp(t, rect - 1.2, rect + 0.2), t < s4 ? o3 : o4, {r: R * 1.6, d: t < s4 ? 22 : 40});
    const oc3 = op(peq - 0.25, peq + 0.1, cu3 - 0.25, cu3 + 0.1), oc4 = op(kil4 - 0.55, kil4, s5, s5 + 0.5), yb = t < s4 ? -0.75 : -4.2, zc = zF + 0.3, A3 = pt(mT, -x2, yb, zc), B3 = pt(mT, x2, yb, zc), ocX = Math.max(oc3, oc4); void A3; void B3;
    if (t < s4 + 0.6) {co3[0].set(sg(A3, B3), ramp(t, peq - 0.25, peq + 0.35), oc3, {r: R * 1.2}); [A3, B3].forEach((p, i) => co3[1 + i].set(sg([p[0], p[1] - 0.22, p[2]], [p[0], p[1] + 0.22, p[2]]), 1, oc3, {r: R * 1.2}));} else co3.forEach((l) => l.set(() => [0, 0, 0], 0)); void ocX;
    r1m.set(pt(mT, 0, -1.75, zc), ramp(t, met3 - 0.9, met3 - 0.4), op(met3 - 0.9, met3 - 0.5, cu3 - 0.25, cu3 + 0.1), {cam: camera}); r100.set(pt(mT, 0, -7.2, zc), ramp(t, kil4 - 0.7, kil4 - 0.1), oc4, {cam: camera});
    const md: Vec = [(a3[0] + b3[0]) / 2, (a3[1] + b3[1]) / 2, (a3[2] + b3[2]) / 2]; bar4.set(sg(md, pt(mT, 0, hF, zF + 0.02)), ramp(t, cen4, dos4 + 0.2), op(cen4, cen4 + 0.2, s5, s5 + 0.5), {r: R * 2.6}); r196.set(pt(mT, 0, Hp + 5.2, zF), ramp(t, dos4 - 0.45, dos4 + 0.2), op(dos4 - 0.45, dos4, s5, s5 + 0.5), {cam: camera});
    // ---------- plomadas al centro de la Tierra ----------
    const mG = marco(M, NY.lat, NY.lon, RUMBO), o5 = op(s5 + 0.6, s5 + 1, pl5 - 0.1, s6 + 0.5); ray.forEach((l, i) => {const j = i - 6, x = j * 14, q = ramp(t, ang - 0.4 + Math.abs(j) * 0.09, gra5 + 0.2 + Math.abs(j) * 0.09), hon = lerp(-12, -57.2, ramp(t, red - 0.2, aba5 + 0.6)); l.set((k) => pt(mG, x, lerp(11, hon, k)), q, o5 * (i === 6 ? 1 - g5 * 0.8 : 1), {r: R * 1.25, cola: 1.1, f: t * 0.55});
      const w = 2.6, oE = o5 * ramp(t, ang + 0.2, ang + 0.7) * (1 - ramp(t, abr5 - 0.6, abr5)); esq[i * 2].set(sg(pt(mG, x + w, 0.2), pt(mG, x + w, 0.2 + w)), i === 6 && g5 > 0 ? 0 : 1, oE, {r: R}); esq[i * 2 + 1].set(sg(pt(mG, x, 0.2 + w), pt(mG, x + w, 0.2 + w)), i === 6 && g5 > 0 ? 0 : 1, oE, {r: R});});
    nuc.set((k) => pt(mG, lerp(-88, 88, k), 0.5), ramp(t, mar5 - 0.2, cur5 + 0.3), op(mar5 - 0.2, mar5, pl5, s6 + 0.5), {r: R * 2.4}); (nuc.m.uniforms.c.value as THREE.Color).set(CI).multiplyScalar(1.7);
    [-1, 1].forEach((s, i) => {if (t > aba5) plo[i].set(sg(pt(mP, s * VANO * kP, -57, 0.9), pt(mP, s * VANO * kP, ALTO * kP + 5, 0.9)), ramp(t, tor5 - 0.3, abr5 + 0.2), 1 - ramp(t, mar5, mar5 + 0.5), {r: R * 1.4});});
    // ---------- más masa, menos masa ----------
    const va = 1 - ramp(t, sub + 0.2, sub + 0.8), m8 = ramp(t, mas - 0.2, masa + 0.5, smooth), z8 = H0.lat + 1.6, AA = 141.5; PA.u.mas.value = m8 * va; PA.u.men.value = ramp(t, d2, fal + 0.6, smooth) * (1 - ramp(t, si7, si7 + 0.6));
    ag.forEach((l, i) => {const g = Math.PI * (0.06 + (0.88 * i) / 10); l.set((k) => {const r = lerp(15, 3.4, k); return M.p(-1.3 + Math.sin(g) * r * 0.75, AA + Math.cos(g) * r * 0.9, 0.25);}, ramp(t, atr - 0.2, atr + 0.6), 0.85 * va, {r: R * 1.3, cola: 2.2, f: t * 0.9 + rnd(i, 2)});});
    tir.forEach((l, i) => {const g = Math.PI * (0.16 + (0.68 * i) / 8); l.set((k) => {const r = lerp(9.5, 5.6, k); return F(AA - H0.lon + Math.cos(g) * r * 1.15, -8.5 + Math.sin(g) * r * 0.72, z8);}, m8, 0.9 * m8 * va, {r: R * 1.2, cola: 1.8, f: t * 0.8 + rnd(i, 5)});});
    // ---------- ciento seis metros, y lo ancha que es la bajada ----------
    const z7 = H0.lat - 4 + 0.12, y7 = M.y(4, H0.lon), q7 = ramp(t, cie, m7, smooth), o7 = 1 - ramp(t, hoy + 0.5, hoy + 1.0); bar7.set((k) => F(0, lerp(0.05, y7, k), z7), q7, o7, {r: R * 2.2}); r7.set(F(0, 4.0, z7), ramp(t, cie + 0.1, m7), o7, {cam: camera}); nor.set((k) => F(lerp(-22, 22, k), 0.05, z7), ramp(t, cie - 0.3, cie + 0.5), o7 * 0.9, {r: R * 1.2, d: 40});
    const X0 = 52 - H0.lon, o3k = op(rep - 0.2, rep, km7 + 0.05, km7 + 0.35); ho7.set((k) => F(lerp(X0, 0, k), 5, z7), ramp(t, rep - 0.2, mil + 0.25), o3k, {r: R * 1.6}); [X0, 0].forEach((x, i) => ho7t[i].set((k) => F(x, lerp(1, 5.9, k), z7), ramp(t, i ? mil : rep - 0.2, i ? mil + 0.3 : rep), o3k, {r: R * 1.4})); r3k.set(F(X0 / 2, 9.6, z7), ramp(t, mil - 0.35, mil + 0.35), o3k, {cam: camera});
    const xa = 66 - H0.lon, xb = 75 - H0.lon, ya = M.y(4, 66) + 0.3, yb7 = M.y(4, 75) + 0.3, ot = op(dt - 0.1, dt + 0.2, si7 + 0.1, si7 + 0.5); tri[0].set(sg(F(xa, ya, z7), F(xb, ya, z7)), ramp(t, dt - 0.1, dt + 0.6), ot, {r: R * 1.5}); tri[1].set(sg(F(xb, ya, z7), F(xb, yb7, z7)), ramp(t, dt + 0.3, dt + 0.9), ot, {r: R * 2}); tri[2].set((k) => F(lerp(xa, xb, k), lerp(ya, yb7, k), z7), 0, 0); rt1.set(F((xa + xb) / 2, ya + 2.1, z7), ramp(t, kk7 - 0.7, kk7 - 0.2), ot, {cam: camera}); rt2.set(F(xb - 2.2, Math.min(yb7, ya) - 3.4, z7), ramp(t, dt, dt + 0.6), ot, {cam: camera});
    // la Tierra como una pelota de un metro
    const oD = op(pel - 0.1, pel + 0.3, fin7 - 0.7, fin7 - 0.3), q = camera.quaternion, rx = new THREE.Vector3(1, 0, 0).applyQuaternion(q), uy = new THREE.Vector3(0, 1, 0).applyQuaternion(q), ce = mP.C, PD = (x: number, yy: number): Vec => {const v = ce.clone().addScaledVector(rx, x).addScaledVector(uy, yy); return [v.x, v.y, v.z];}; dia[0].set(sg(PD(-57.3, 70), PD(57.3, 70)), ramp(t, pel - 0.4, pel + 0.3), oD, {r: R * 1.8}); [-1, 1].forEach((s, i) => dia[1 + i].set(sg(PD(s * 57.3, 66), PD(s * 57.3, 74)), ramp(t, pel, pel + 0.2), oD, {r: R * 1.8})); rD.set(PD(0, 82), ramp(t, pel + 0.1, mt7 - 0.1), oD, {cam: camera});
    // ---------- ¿por qué no se rellena? ----------
    const f8 = ramp(t, s8 + 0.7, rel8 + 0.2), o8 = 1 - ramp(t, lad8, ah8 + 0.4); li.forEach((l, i) => l.set((k) => M.p(...punto(i, k), 0.2), f8, (mar[i] ? 1 : 0) * 0.9 * o8, {r: R * 1.2, cola: 1.9, f: t * 0.75 + rnd(i, 3)}));
    const z12 = H0.lat - 3.6 + 0.12, op8 = op(no8 - 0.2, no8 + 0.2, nv8 + 0.05, nv8 + 0.35); pl8.forEach((l, i) => {const x = (i - 5) * 3.2, m = K.normal(3.6, H0.lon + x), yy = M.y(3.6, H0.lon + x), nn = Math.hypot(m[0], 1); l.set((k) => F(x + (m[0] / nn) * lerp(5, -7, k), yy + lerp(5, -7, k) / nn, z12), ramp(t, no8 - 0.2, nin, smooth), op8, {r: R * 1.4, cola: 1.6, f: t * 0.9 + i * 0.31});
      const w = 1.0, a: [number, number] = [1 / nn, -m[0] / nn], b: [number, number] = [m[0] / nn, 1 / nn], Q = (p: number, r: number): Vec => F(x + a[0] * p + b[0] * r, yy + 0.1 + a[1] * p + b[1] * r, z12), oE = op8 * ramp(t, ya8 - 0.2, nv8 - 0.1); es8[i * 2].set(sg(Q(w, 0), Q(w, w)), 1, oE, {r: R * 1.1}); es8[i * 2 + 1].set(sg(Q(0, w), Q(w, w)), 1, oE, {r: R * 1.1});});
    // ---------- los satélites ----------
    const u9 = (t - s9) / (mar9 - s9), baj9 = t > co9 - 0.1, laS = baj9 ? 20 + 14 * Math.sin(t * 1.3) : la + lerp(-3, 1, u9), loS = baj9 ? 105 + sw : lo + lerp(-9, 7, u9), mS = marco(M, laS, loS, 60), oS = baj9 ? op(dib - 0.3, dib + 0.2, oc9 + 0.3, si10) : op(sat - 0.35, sat + 0.25, enc - 0.1, enc + 0.4), kS = d * 0.028; mS.b = 0; SA.set(mS, {k: kS, off: [0, d * 0.105, 0], op: oS});
    hac.forEach((l, i) => {const g = (i / 5) * Math.PI * 2 + t * 0.4, r = d * 0.018; l.set(sg(pt(mS, 0, d * 0.085), pt(mS, Math.cos(g) * r, 0.2, Math.sin(g) * r)), ramp(t, mid - 0.3, mid + 0.3), oS * 0.8, {r: R, cola: 1.6, f: t * 1.3 + i * 0.2});}); anill.set((k) => {const r = d * 0.018; return pt(mS, Math.cos(k * 6.2832) * r, 0.25, Math.sin(k * 6.2832) * r);}, ramp(t, mid, mid + 0.5), oS, {r: R * 1.4}); orb.set((k) => M.curva(laS, loS, 0), 0);
    // el monte submarino y su bulto
    const zM = MO.lat - 0.02, PM_ = (x: number, yy: number): Vec => PM.curva(zM, MO.lon + x, yy), oM = op(bul - 0.9, bul - 0.4, co9 - 0.05, co9 + 0.2); sup9.set((k) => {const x = lerp(-6, 6, k); return PM_(x, PM.y(zM, MO.lon + x) + 0.02);}, ramp(t, bul - 0.9, bul + 0.2), oM, {r: R * 2.2}); re9.set((k) => PM_(lerp(-6, 6, k), 0.03), ramp(t, bul - 0.9, bul), oM * 0.9, {r: R * 1.3, d: 30});
    const o9 = op(mon - 0.1, smr, co9 - 0.1, co9 + 0.3); fl9.forEach((l, i) => {const g = Math.PI * (0.12 + (0.76 * i) / 6); l.set((k) => {const r = lerp(3.1, 1.1, k); return PM_(Math.cos(g) * r, -1.3 + Math.sin(g) * r * 0.95);}, ramp(t, mon + 0.2, smr + 0.3), o9 * 0.8, {r: R * 1.1, cola: 2, f: t * 0.9 + i * 0.27});});
  }};
};
