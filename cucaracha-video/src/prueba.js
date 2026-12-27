import {G, BLANCO, TINTA, ROJO} from './tinta.js'; import * as H from './heroe.js';
const q = new URLSearchParams(location.search), W = +q.get('w'), Al = +q.get('h'), cv = document.createElement('canvas'); cv.width = W; cv.height = Al; document.body.append(cv); const c = cv.getContext('2d'); await document.fonts.load('800 20px Barlow');
const abajo = {i: {k: [-262, -610], m: [-250, -430]}, d: {k: [262, -610], m: [250, -430]}}, para = {i: {k: [-262, -610], m: [-250, -430]}, d: {k: [300, -960], m: [262, -1180], tipo: 'palma', gm: 0}};
const casos = [
  () => {c.translate(540, 1500); H.frente(c, H.LUZ, {arriba: abajo, viento: .6});},
  () => {c.translate(540, 1560); H.frente(c, H.LUZ, {arriba: para, viento: -.5});},
  () => {c.fillStyle = ROJO; c.fillRect(0, 0, 1080, 1920); c.translate(540, 1500); H.frente(c, H.SILUETA, {arriba: abajo, viento: .6, brilla: 1});},
  () => {c.fillStyle = '#1a1416'; c.fillRect(0, 0, 1080, 1920); c.translate(540, 1500); c.scale(.6, .6); H.frente(c, H.SILUETA, {alas: 1, brilla: 1, abajo: null, arriba: {i: {k: [-330, -700], m: [-440, -560], tipo: 'garra'}, d: {k: [330, -700], m: [440, -560], tipo: 'garra'}}});},
  () => {c.translate(540, 1500); c.scale(.6, .6); H.frente(c, H.LUZ, {alas: 1, arriba: abajo});},
  () => {c.translate(540, 1000); c.scale(4, 4); H.pronoto(c, H.LUZ); c.translate(0, -30); H.cabezaF(c, H.LUZ, {t: 0});}];
casos.push(...[0, .125, .25, .375].map(f => () => {c.translate(600, 1500); H.perfil(c, H.LUZ, {t: f, fase: f});}), () => {c.fillStyle = '#1a1416'; c.fillRect(0, 0, 1080, 1920); c.translate(640, 1300); c.scale(.8, .8); H.perfil(c, H.SILUETA, {t: 1, fase: .2, brilla: 1});}, () => {c.translate(300, 1000); c.rotate(1.15); c.scale(.7, .7); c.translate(0, 600); H.perfil(c, H.LUZ, {t: 1, vuela: 1, alas: 1, brazo: {k: [90, -960], m: [60, -1160], tipo: 'puño'}, abajo: null, gira: -.75, cae: .4});});
window.foto = i => {c.setTransform(1, 0, 0, 1, 0, 0); c.scale(W / 1080, W / 1080); c.fillStyle = BLANCO; c.fillRect(0, 0, 1080, 1920); c.save(); casos[Math.floor(i)](); c.restore(); return cv.toDataURL('image/jpeg', .92);};
