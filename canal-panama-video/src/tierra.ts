// Planeta: globo + parches de foto satelital cada vez más finos (región, istmo, canal, Gatún y Miraflores). Unidades: km. Origen en el canal; x este, y arriba, z sur.
import * as THREE from 'three';
import {Built, lerp, rnd} from './engine';
import {T, altura} from './tex';
export const R = 6371, LAT0 = 9.13, LON0 = -79.78; const D = Math.PI / 180;
const E0 = new THREE.Vector3(Math.cos(LAT0 * D) * Math.cos(LON0 * D), Math.sin(LAT0 * D), -Math.cos(LAT0 * D) * Math.sin(LON0 * D));
const EAST = new THREE.Vector3(-Math.sin(LON0 * D), 0, -Math.cos(LON0 * D)), NORTH = new THREE.Vector3().crossVectors(E0, EAST);
const C = new THREE.Vector3(0, -R, 0);
/** Latitud, longitud, altura (km) → punto del mundo. */
export const ll = (la: number, lo: number, h = 0) => {const v = new THREE.Vector3(Math.cos(la * D) * Math.cos(lo * D), Math.sin(la * D), -Math.cos(la * D) * Math.sin(lo * D)), r = R + h; return new THREE.Vector3(v.dot(EAST) * r, v.dot(E0) * r - R, -v.dot(NORTH) * r);};
export const SOL = new THREE.Vector3(-0.55, 0.72, -0.42).normalize();
const FS = `uniform sampler2D map,nm,wn; uniform vec3 sol,C; uniform float t,det,haze,feather,noche,dref,lago; varying vec2 u; varying vec3 P,Ee,Su,Up; varying float dd;
  void main(){ vec3 n=texture2D(nm,u).rgb; float w=n.b; vec3 c=texture2D(map,u).rgb,c0=c; float lu=dot(c,vec3(.3,.59,.11)); // etalonaje Geomad: tierra oliva y parda, oscura; mar azul marino parejo
    vec3 ti=mix(vec3(lu),c,.60); ti=mix(ti,ti.gbr*vec3(.0)+vec3(lu)*vec3(1.02,1.,.72),.35); ti*=mix(TIERRA,1.,smoothstep(.45,.85,lu)*(1.-smoothstep(.10,.30,(max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b)))/max(lu,.05))));
    if(feather<=0.)ti*=mix(2.1,1.,smoothstep(.02,.16,lu)); vec3 ma=vec3(.0098,.0250,.0530)*(.80+.9*smoothstep(.0,.35,lu)); c=mix(ti,ma,smoothstep(.12,.5,w)); vec2 g=(n.rg-.5)*2.*(1.-smoothstep(.2,.9,w)); vec3 up=normalize(Up); vec3 V=normalize(cameraPosition-P);
    vec3 N=normalize(up-Ee*g.x-Su*g.y);
    if(det>0.){ vec2 q=P.xz*det; vec3 a=texture2D(wn,q*1.+t*.004).xyz+texture2D(wn,q*2.7-t*.006).xyz-1.; float f=w*smoothstep(140.,6.,dd); N=normalize(N+(Ee*a.x+Su*a.y)*.16*f); c*=1.+(1.-w)*(a.x)*.16*smoothstep(60.,4.,dd); }
    float d=max(dot(N,sol),0.), day=smoothstep(-.12,.25,dot(up,sol)); vec3 H=normalize(V+sol); if(lago>0.&&det>0.){float z=w*smoothstep(.62,.95,n.g); c=mix(c,vec3(.035,.20,.33),z*lago*.85);}
    c*=mix(.74,1.,step(feather,0.)); vec3 col=c*(d*2.35*vec3(1.,.96,.88)+vec3(.20,.25,.33)*day+.012);
    float fr=.02+.98*pow(1.-max(dot(up,V),0.),5.); col=mix(col,vec3(.03,.075,.17)*day,w*fr*.5); col+=w*vec3(1.,.9,.72)*(pow(max(dot(N,H),0.),160.)*(.006+.03*haze)+pow(max(dot(N,H),0.),12.)*.001)*day;
    float a=1.; if(feather>0.){vec2 e=min(u,1.-u); a=smoothstep(0.,feather,min(e.x,e.y)); a*=1.-smoothstep(.5,1.,w)*smoothstep(.15,.95,n.r);}
    float rim=pow(1.-max(dot(up,V),0.),5.); col=mix(col,vec3(.03,.10,.32)*day,clamp(rim*.8,0.,1.)*(1.-haze)); float hz=haze*(1.-exp(-max(dd-dref*.8,0.)/(dref*3.+25.)))*.9; col=mix(col,vec3(.0135,.042,.115)*day,hz);
    gl_FragColor=vec4(mix(col,c*vec3(.05,.08,.16),noche),a); }`;
/** Brillo de la tierra respecto a la foto original. */
const TIERRA = 0.40;
const VS = `attribute vec3 ee,su; varying vec2 u; varying vec3 P,Ee,Su,Up; varying float dd; void main(){u=uv; P=position; Ee=ee; Su=su; Up=normal; vec4 m=viewMatrix*vec4(position,1.); dd=length(m.xyz); gl_Position=projectionMatrix*m;}`;
const parche = (k: string, w: number, s: number, e: number, n: number, nx: number, ny: number, ex: number, drop: number, feather: number, order: number, uni: Record<string, {value: unknown}>, det: number) => {
  const P: number[] = [], N: number[] = [], U: number[] = [], A: number[] = [], S: number[] = [], I: number[] = [], h = k !== 'mundo';
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
    const u = i / nx, v = j / ny, la = lerp(n, s, v), lo = lerp(w, e, u), p = ll(la, lo, -drop + (h ? (altura(k + '_h', u, v) / 1000) * ex : 0)), o = p.clone().sub(C).normalize();
    const ea = ll(Math.max(-89, Math.min(89, la)), lo + 0.01).sub(ll(Math.max(-89, Math.min(89, la)), lo)).normalize(), so = new THREE.Vector3().crossVectors(ea, o).normalize(); if (so.dot(NORTH) === 9) so.negate();
    P.push(p.x, p.y, p.z); N.push(o.x, o.y, o.z); U.push(u, 1 - v); A.push(ea.x, ea.y, ea.z); S.push(so.x, so.y, so.z);
    if (i && j) {const a = j * (nx + 1) + i; I.push(a - nx - 2, a - 1, a - nx - 1, a - nx - 1, a - 1, a);}
  }
  const g = new THREE.BufferGeometry(); const at = (q: string, x: number[], c: number) => g.setAttribute(q, new THREE.Float32BufferAttribute(x, c)); at('position', P, 3); at('normal', N, 3); at('uv', U, 2); at('ee', A, 3); at('su', S, 3); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({vertexShader: VS, fragmentShader: FS.replace('TIERRA', TIERRA.toFixed(3)), transparent: feather > 0, uniforms: {map: {value: T[k]}, nm: {value: T[k + '_n']}, wn: {value: T.waternormals}, C: {value: C}, feather: {value: feather}, det: {value: det}, ...uni}})); m.renderOrder = order; m.frustumCulled = false; return m;
};
export class Tierra {
  scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(38, 1, 1, 60000);
  u = {sol: {value: SOL.clone()}, t: {value: 0}, haze: {value: 0}, noche: {value: 0}, dref: {value: 1}, lago: {value: 0}};
  constructor(o: {ex?: number; cerca?: boolean} = {}) {
    const ex = o.ex ?? 2.2, s = this.scene; s.background = new THREE.Color('#010307');
    s.add(parche('mundo', -180, -90, 180, 90, 256, 128, 0, 7, 0, 0, this.u, 0)); s.add(parche('region', -96, -8, -64, 25, 160, 165, ex, 4.5, 0.10, 0.5, this.u, 0)); s.add(parche('centro', -84, 6, -76, 11, 256, 160, ex, 1.2, 0.07, 1, this.u, 0)); s.add(parche('canal', -80.2, 8.8, -79.4, 9.5, 512, 448, ex, 0, 0.05, 2, this.u, 0.35)); s.add(parche('gatun', -79.96, 9.235, -79.88, 9.305, 128, 112, ex, -0.004, 0.09, 3, this.u, 2.2)); s.add(parche('miraflores', -79.65, 8.93, -79.55, 9.04, 128, 140, ex, -0.004, 0.09, 3, this.u, 2.3)); s.add(new THREE.HemisphereLight('#dfeeff', '#5c6b58', 2.1)); const dl = new THREE.DirectionalLight('#fff2dc', 3.4); dl.position.copy(SOL); s.add(dl);
    // atmósfera: brillo según la altura mínima a la que pasa el rayo de la vista
    const at = new THREE.Mesh(new THREE.SphereGeometry(R * 1.12, 96, 64), new THREE.ShaderMaterial({side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: {C: {value: C}, sol: this.u.sol, haze: this.u.haze},
      vertexShader: 'varying vec3 P; void main(){vec4 w=modelMatrix*vec4(position,1.); P=w.xyz; gl_Position=projectionMatrix*viewMatrix*w;}',
      fragmentShader: `uniform vec3 C,sol; uniform float haze; varying vec3 P; void main(){vec3 d=normalize(P-cameraPosition),o=cameraPosition-C; float b=max(-dot(o,d),0.); vec3 q=o+d*b; float h=max(length(q)-${R}.,0.); float l=smoothstep(-.35,.5,dot(normalize(q),sol)); vec3 uo=normalize(o); float al=length(o)/${R}., el=max(dot(d,uo)+sqrt(max(0.,1.-1./(al*al))),0.); vec3 c=vec3(.05,.20,.80)*exp(-h/60.)+vec3(.20,.46,1.)*exp(-h/14.)*.7; vec3 c2=vec3(.02,.075,.32)*exp(-el*24.)*.42+vec3(.06,.18,.55)*exp(-el*130.)*.55; gl_FragColor=vec4(mix(c,c2,smoothstep(0.,.35,haze))*l,1.);}`}));
    at.position.copy(C); at.renderOrder = -1; at.frustumCulled = false; s.add(at);
    const st: number[] = [], sc: number[] = []; for (let i = 0; i < 900; i++) {const a = rnd(i, 1) * 6.283, z = rnd(i, 2) * 2 - 1, r = Math.sqrt(1 - z * z), b = 0.12 + Math.pow(rnd(i, 3), 6) * 0.9; st.push(Math.cos(a) * r * 50000, z * 50000, Math.sin(a) * r * 50000); sc.push(b, b, b * 1.1);}
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(st, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(sc, 3)); const pt = new THREE.Points(g, new THREE.PointsMaterial({size: 1.6, sizeAttenuation: false, vertexColors: true, depthWrite: false})); pt.renderOrder = -2; s.add(pt);
  }
  /** Cámara: mira a (lat, lon) desde `dist` km, con inclinación (0 = cenital) y rumbo (0 = norte arriba), en grados. */
  mira(la: number, lo: number, dist: number, tilt = 0, rumbo = 0, h = 0, alto = 0) {
    const p = ll(la, lo, h), up = p.clone().sub(C).normalize(), e = ll(la, lo + 0.01, h).sub(p).normalize(), n = new THREE.Vector3().crossVectors(up, e), r = rumbo * D, f = n.clone().multiplyScalar(Math.cos(r)).addScaledVector(e, Math.sin(r));
    const c = this.camera; c.position.copy(p).addScaledVector(up, Math.cos(tilt * D) * dist).addScaledVector(f, -Math.sin(tilt * D) * dist); c.up.copy(f).multiplyScalar(Math.cos(tilt * D)).addScaledVector(up, Math.sin(tilt * D)); c.lookAt(p);
    c.setViewOffset(1080, 1920, 0, alto, 1080, 1920); const a = c.position.distanceTo(C) - R; c.near = Math.max(0.03, Math.min(a, dist) * 0.05); c.far = Math.sqrt(a * (a + 2 * R)) + dist * 2 + 4000; this.u.dref.value = dist; this.u.haze.value = Math.max(0, Math.min(1, 1 - a / 320));
  }
}
export const LOOK_T: Built['look'] = {ao: 0, bloom: 0.4, threshold: 1.1, vignette: 0.5, tint: 0.05, exposure: 1.0, contrast: 1.08};
/** El canal real, de Atlántico a Pacífico (tools/ruta.py; el tramo de Pedro Miguel y Miraflores, afinado sobre la foto). */
export const CANAL: [number, number][] = [[9.4384, -79.9299], [9.4271, -79.9299], [9.4143, -79.9299], [9.4014, -79.9299], [9.3888, -79.9290], [9.3788, -79.9221], [9.3669, -79.9197], [9.3540, -79.9197], [9.3411, -79.9197], [9.3282, -79.9197], [9.3155, -79.9194], [9.3032, -79.9189], [9.2915, -79.9203], [9.2799, -79.9222], [9.2676, -79.9233], [9.2583, -79.9211], [9.2559, -79.9094], [9.2503, -79.8988], [9.2413, -79.8897], [9.2318, -79.8815], [9.2209, -79.8766], [9.2081, -79.8763], [9.1968, -79.8727], [9.1876, -79.8637], [9.1830, -79.8530], [9.1813, -79.8412], [9.1753, -79.8308], [9.1670, -79.8214], [9.1565, -79.8157], [9.1437, -79.8154], [9.1325, -79.8113], [9.1234, -79.8023], [9.1172, -79.7920], [9.1153, -79.7799], [9.1137, -79.7681], [9.1184, -79.7572], [9.1204, -79.7452], [9.1190, -79.7329], [9.1172, -79.7208], [9.1149, -79.7088], [9.1106, -79.6977], [9.1026, -79.6887], [9.0923, -79.6825], [9.0817, -79.6769], [9.0709, -79.6720], [9.0618, -79.6638], [9.0531, -79.6548], [9.0433, -79.6473], [9.0345, -79.6385], [9.0270, -79.6287], [9.0229, -79.6200], [9.0191, -79.6141], [9.0155, -79.6105], [9.0094, -79.6036], [9.0023, -79.5959], [8.9968, -79.5914], [8.9923, -79.5873], [8.9873, -79.5834], [8.9800, -79.5803], [8.9735, -79.5785], [8.9678, -79.5764], [8.9571, -79.5711], [8.9458, -79.5672], [8.9351, -79.5619], [8.9241, -79.5575], [8.9118, -79.5559], [8.9010, -79.5509], [8.8919, -79.5419], [8.8827, -79.5327], [8.8736, -79.5236], [8.8646, -79.5146], [8.8611, -79.5111]];
