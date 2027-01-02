import {T, G, LUZ, luces, v3, Pase, lienzo} from './base.js'; import {creaHeroe, POSE} from './heroe.js';
const q = new URLSearchParams(location.search), W = +q.get('w'), H = +q.get('h'), r = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); r.setSize(W, H, false); document.body.append(r.domElement); r.outputColorSpace = T.LinearSRGBColorSpace;
const h = await creaHeroe(18), e = new T.Scene(), c = new T.PerspectiveCamera(30, W / H, .05, 100); e.background = new T.Color(.16, .19, .24); e.add(h.raiz); 
const rt = lienzo(W * 1.5, H * 1.5, {depthBuffer: true}), f = new Pase(`uniform sampler2D a;void main(){vec3 c=texture(a,u).rgb;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);sal=vec4(pow(c,vec3(1./2.2)),1.);}`, {a: {value: rt.texture}});
const V = [[5.8, .9, .2, .75, .15], [3.6, 1.1, 4.2, .8, .1], [.3, 1.1, 4.6, .85, .3], [-1.2, 1.35, 3.0, 1.05, .8, 24], [3, 1.6, -3.8, .7, 0], [2.2, .5, 2.9, .9, .4]];
window.foto = t => {const i = Math.floor(t), v = V[i % V.length]; const con = i >= 6; LUZ.t.value = t; luces({l: [[[1, 1.2, .9], 0xffe2bd, 3.2], [[-1, .5, -1], 0x6fa8ff, 2.4]], cielo: [0x8fa8c8, .55], suelo: [0x4a3a2a, .5], borde: [0x9fc4ff, .5, 3.2]});
  c.position.set(...v.slice(0, 3)); c.fov = v[5] || 30; c.updateProjectionMatrix(); c.lookAt(0, v[3], v[4]); const P = i % 2 ? POSE.anda(t * .37) : POSE.quieto(t); h.pose(P, {par: t < 6 ? .28 : .1}); h.nar.visible = false;
  if (con && !h.capa.parent) e.add(h.capa); if (con) {const mov = tt => h.pose(P, {par: .1}); h.simula('p' + i, 1.5, mov, [0, 2, -9, 3]);}
  r.setRenderTarget(rt); r.render(e, c); f.pinta(r, null); return r.domElement.toDataURL('image/jpeg', .93);};
