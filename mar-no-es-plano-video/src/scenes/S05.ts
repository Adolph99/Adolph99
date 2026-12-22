// Maqueta 3D: «Vete a Panamá: si pudieras comparar los dos océanos, verías el Pacífico unos veinte centímetros más alto que el Caribe.»
import * as THREE from 'three';
import {Built, Look, aim, easeOut, lerp, ramp, renderer, smooth} from '../engine';
import {cue, span} from '../timing';
import {D} from '../datos';
import {box, fbm, grimeTex, mat, normalTex, sun} from '../kit';
import {Flechas, barco, estrellas, rotulo, trazo} from '../mar';
export const LOOK_MAQ: Partial<Look> = {exposure: 1.1, ao: 1, aoRadius: 0.5, bloom: 0.45, threshold: 1, shadows: '#0d3354', highlights: '#ffe6c0', tint: 0.25, sat: 1.12, contrast: 1.06, vignette: 0.5, grain: 0.025};
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 0.5625, 0.1, 120); scene.background = new THREE.Color('#03121f'); const look: Partial<Look> = {...LOOK_MAQ};
  estrellas(scene, 500, 55, 0.6); scene.add(new THREE.HemisphereLight('#bfeaff', '#0a2030', 1.5)); sun(scene, [-0.6, 1, 0.55], '#ffe6c4', 3.4, 7, [0, 0, 0], 2048);
  const [ini] = span('S05'), pan = cue('S05', 'panamá'), com = cue('S05', 'comparar'), pac = cue('S05', 'pacífico'), vei = cue('S05', 'veinte'), alt = cue('S05', 'alto', 0, true), car = cue('S05', 'caribe');
  // el istmo real (Natural Earth). x = este, z = sur. La maqueta mide 6.4 × 3.9
  const LON = -80, LAT = 8.65, E = 1; const S = new THREE.Group(); scene.add(S); const h0 = 0.02;
  for (const r of D.istmo) {const sh = new THREE.Shape(); r.forEach(([a, b], i) => sh[i ? 'lineTo' : 'moveTo']((a - LON) * E, (b - LAT) * E)); const g = new THREE.ExtrudeGeometry(sh, {depth: 0.86, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.035, bevelSegments: 2, curveSegments: 4}); g.rotateX(-Math.PI / 2);
    const m = new THREE.Mesh(g, [mat('#5f9a55', 0.95, {map: grimeTex('arena', 0.5, 0.7), normalMap: normalTex('arena', 0.7, 3)}), mat('#c9a46a', 0.95)]); m.position.y = -0.62; m.castShadow = m.receiveShadow = true; S.add(m);}
  // cordillera: conos suaves a lo largo del istmo
  const en = (x: number, y: number) => D.istmo.some((r) => {let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > y !== r[j][1] > y && x < ((r[j][0] - r[i][0]) * (y - r[i][1])) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c;});
  const mo = new THREE.InstancedMesh(new THREE.ConeGeometry(0.15, 0.3, 7), mat('#4a8450', 0.95, {flatShading: true}), 420), o = new THREE.Object3D(), cc = new THREE.Color(); let n = 0; for (let i = 0; i < 4000 && n < 420; i++) {const x = -83.1 + 6.2 * ((i * 0.754877) % 1), y = 6.8 + 3.2 * ((i * 0.569841) % 1); if (![[0, 0], [0.13, 0], [-0.13, 0], [0, 0.13], [0, -0.13]].every(([a, b]) => en(x + a, y + b))) continue; const k = fbm(x * 2.2, y * 2.2, 3, 4), can = Math.hypot(x + 79.7, y - 9.1) < 0.28; if (can) continue; o.position.set(x - LON, 0.3, -(y - LAT)); o.scale.set(0.7 + k, 0.35 + Math.max(0, k - 0.3) * 3, 0.7 + k); o.rotation.y = i; o.updateMatrix(); mo.setMatrixAt(n, o.matrix); mo.setColorAt(n, cc.set('#4f8f52').lerp(new THREE.Color('#a8b06a'), Math.max(0, k - 0.45) * 2.2)); n++;} mo.count = n; mo.castShadow = mo.receiveShadow = true; S.add(mo);
  // dos bloques de agua independientes: el istmo hace de muro. La línea divisoria sigue el eje del istmo
  const eje: [number, number][] = [[-83.2, 9.0], [-82.4, 8.75], [-81.4, 8.55], [-80.6, 8.6], [-80.0, 8.75], [-79.65, 9.15], [-79.1, 9.35], [-78.4, 9.15], [-77.8, 8.65], [-77.35, 8.2], [-77.05, 7.7], [-76.8, 7.5]];
  const agua = (norte: boolean, col: string) => {const sh = new THREE.Shape(); const y = norte ? 10.6 : 6.7; sh.moveTo(-3.2, y - LAT); eje.forEach(([a, b]) => sh.lineTo(a - LON, b - LAT)); sh.lineTo(3.2, y - LAT); sh.closePath(); const g = new THREE.ExtrudeGeometry(sh, {depth: 1, bevelEnabled: false}); g.rotateX(-Math.PI / 2); g.translate(0, -1, 0); const nm = normalTex('agua', 1.1, 4); const m = new THREE.Mesh(g, [new THREE.MeshPhysicalMaterial({color: col, roughness: 0.14, normalMap: nm, normalScale: new THREE.Vector2(0.35, 0.35), transparent: true, opacity: 0.9, emissive: col, emissiveIntensity: 0.22}), new THREE.MeshPhysicalMaterial({color: col, roughness: 0.1, transparent: true, opacity: 0.8, emissive: col, emissiveIntensity: 0.3})]); m.receiveShadow = true; S.add(m); return {m, nm};};
  const cb = agua(true, '#10a3b5'), pc = agua(false, '#1560c4'); S.add(box(6.44, 0.12, 3.94, mat('#0c2536', 0.6), [0, -0.98, 0]));
  // corte por el Canal (79,6° O): plano de recorte que avanza y una tapa que enseña los dos niveles
  renderer().localClippingEnabled = true; const pl = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 9); S.traverse((x) => {const m = (x as THREE.Mesh).material; for (const k of ([] as THREE.Material[]).concat(m ?? [])) {k.clippingPlanes = [pl]; k.clipShadows = true;}});
  const tu = {hp: {value: 0}, hc: {value: h0}, t: {value: 0}}; const tapa = new THREE.Mesh(new THREE.PlaneGeometry(3.9, 2.4), new THREE.ShaderMaterial({uniforms: tu, transparent: true, vertexShader: 'varying vec2 q; void main(){q=vec2(-position.x,position.y); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 q; uniform float hp,hc,t; float h(float x){return fract(sin(x*127.1)*43758.5);} float n(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h(i),h(i+1.),f);}
    void main(){ float z=-q.x, y=q.y-.2; z=q.x; float tierra=smoothstep(-.88,-.70,z)*smoothstep(-.20,-.42,z); float top=-1.+1.22*tierra+(n(z*9.)-.5)*.09*tierra+.16*exp(-pow((z+.56)/.12,2.)); float fondo=-.62-.12*n(z*3.)+.0; top=max(top,fondo); float s=z>-.5?hp:hc; vec3 c; float a=1.;
      if(y<-1.)a=0.; if(y<top){c=mix(vec3(.38,.25,.15),vec3(.58,.42,.25),n(y*16.+n(z*3.)*3.)); c=mix(c,vec3(.22,.42,.2),smoothstep(top-.06,top-.03,y)*step(.05,tierra));}
      else if(y<s){float d=s-y; c=z>-.5?mix(vec3(.08,.36,.86),vec3(.02,.08,.32),d*.9):mix(vec3(.05,.66,.70),vec3(.01,.18,.30),d*.9); c+=vec3(.5,.9,1.)*exp(-d*26.)*.9; c+=.05*n(z*8.+y*5.+t);} else a=0.;
      if(a<.5)discard; gl_FragColor=vec4(c,1.);}`})); tapa.rotation.y = Math.PI / 2; tapa.position.y = -0.2; S.add(tapa);
  const lP = rotulo('PACÍFICO', 0.3, {color: '#e4efff', glow: 1.2}), lC = rotulo('CARIBE', 0.24, {color: '#e0fffa', glow: 1.2}); for (const r of [lP, lC]) {r.mesh.rotation.y = Math.PI / 2; S.add(r.mesh);}
  const rP = rotulo('PANAMÁ', 0.62, {glow: 1.2}), rC = rotulo('CARIBE', 0.46, {color: '#d6fff8', sobre: false}), rO = rotulo('PACÍFICO', 0.46, {color: '#dbeaff', sobre: false}), r20 = rotulo('+20 cm', 0.5, {color: '#ffe08a', glow: 1.3}); S.add(rP.mesh, rC.mesh, rO.mesh, r20.mesh); rC.mesh.rotation.x = rO.mesh.rotation.x = -Math.PI / 2;
  const ref = trazo([[0, 0, -0.85], [0, 0, 0.5], [0, 0, 1.95]], 0.014, '#8ffbf0', 1.6, {dash: 26, sobre: true}), tope = trazo([[0, 0, -0.35], [0, 0, 0.8], [0, 0, 1.95]], 0.016, '#ffe08a', 1.8, {sobre: true}); S.add(ref.mesh, tope.mesh); const fl = new Flechas(S, 2, '#ffe08a', 1.5, 0.035);
  const b1 = barco(), b2 = barco(); for (const b of [b1, b2]) {b.g.scale.setScalar(0.085); S.add(b.g);}
  return {scene, camera, look, update: (t) => {
    const e = ramp(t, ini, pan + 0.5, easeOut), k = ramp(t, com, pac), su = ramp(t, pac + 0.1, vei + 0.5, smooth), h = 0.4 * su, q = ramp(t, pac + 0.05, vei + 0.45, smooth);
    pc.m.position.y = h; cb.m.position.y = h0; for (const [w, s] of [[cb, 1], [pc, -1]] as const) w.nm.offset.set(t * 0.02 * s, t * 0.015);
    // de vista aérea a corte lateral por el este, donde se ve el escalón
    const xc = lerp(3.3, 0.38, ramp(t, pac + 0.2, vei + 0.25, smooth)); pl.constant = xc; tapa.position.x = xc + 0.004; tapa.visible = xc < 3.15; tu.hp.value = h; tu.t.value = t;
    aim(camera, [lerp(lerp(0.5, 1.6, k), 11.4, q), lerp(lerp(16, 12.6, e), 3.3, q), lerp(lerp(4, 7.4, e), 0.9, q)], [lerp(-0.1, 0.3, q), lerp(0, -0.1, q), lerp(0.1, 0.05, q)], t, 0.015);
    S.rotation.y = lerp(-0.16, 0, e) + 0.04 * Math.sin(t * 0.4) * (1 - q); S.position.y = lerp(-3.5, 0, ramp(t, ini - 0.2, ini + 0.7, easeOut));
    rP.set(ramp(t, pan - 0.1, pan + 0.45), 1 - ramp(t, com - 0.2, com + 0.2)); rP.mesh.position.set(0, 1.6, -1.6); rP.mesh.quaternion.copy(camera.quaternion);
    const ar = 1 - ramp(t, pac + 0.15, vei - 0.1); rC.set(ramp(t, com, com + 0.5), ar); rC.mesh.position.set(0.0, h0 + 0.03, -1.5); rO.set(ramp(t, com + 0.3, com + 0.8), ar); rO.mesh.position.set(0.35, h + 0.03, 1.45);
    lP.set(ramp(t, vei + 0.1, vei + 0.55)); lP.mesh.position.set(xc + 0.03, h - 0.34, 0.72); lC.set(ramp(t, vei + 0.25, vei + 0.7)); lC.mesh.position.set(xc + 0.03, h0 - 0.27, -1.22);
    ref.set(ramp(t, vei - 0.1, vei + 0.3)); ref.mesh.position.set(xc + 0.03, h0, 0); tope.set(ramp(t, vei, vei + 0.3)); tope.mesh.position.set(xc + 0.03, h, 0);
    const f = ramp(t, vei + 0.1, vei + 0.4); fl.set(0, [xc + 0.05, h0, 1.45], [0, 1, 0], Math.max(0.0001, (h - h0) * f)); fl.set(1, [xc + 0.05, h0, 0.0], [0, 1, 0], Math.max(0.0001, (h - h0) * f)); r20.set(ramp(t, vei + 0.05, vei + 0.5)); r20.mesh.position.set(xc, h + 0.55, 0.55); r20.mesh.quaternion.copy(camera.quaternion);
    b1.g.position.set(-1.6 + t * 0.03, h0, -1.35); b2.g.position.set(-1.9 + t * 0.03, h, 1.0); b1.flota(t, 2); b2.flota(t + 5, 2); void car;
  }};
};
