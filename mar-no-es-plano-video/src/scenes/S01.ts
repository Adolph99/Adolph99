// GANCHO «Imagínate que vas en este barco. Ahora mismo estás bajando más de cien metros, y no te das cuenta.»
import * as THREE from 'three';
import {Built, Look, aim, easeOut, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {Flechas, rotulo} from '../mar';
import {LOOK_MAR, abordo} from './_abordo';
export const build = (): Built => {
  const A = abordo(620), {scene, camera} = A; const look: Partial<Look> = {...LOOK_MAR};
  const [, fin] = span('S01'), a = cue('S01', 'bajando') - 0.15, b = cue('S01', 'metros', 0, true), nd = cue('S01', 'no');
  // nivel «normal» del mar: rejilla luminosa que se queda arriba mientras el barco baja
  const gm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: {k: {value: 0}, x: {value: 0}}, vertexShader: 'varying vec3 p; void main(){vec4 w=modelMatrix*vec4(position,1.); p=w.xyz; gl_Position=projectionMatrix*viewMatrix*w;}', fragmentShader: 'varying vec3 p; uniform float k,x; void main(){vec2 q=vec2(p.x+x,p.z)/2.5; vec2 f=abs(fract(q)-.5), w=fwidth(q); vec2 l=smoothstep(w*1.6,w*.2,.5-f); float d=length(p.xz); float g=max(l.x,l.y)*exp(-d*.028); gl_FragColor=vec4(vec3(.25,1.,.95)*(g*1.1+.05*exp(-d*.05)),k);}'});
  const reja = new THREE.Mesh(new THREE.PlaneGeometry(260, 260), gm); reja.rotation.x = -Math.PI / 2; reja.renderOrder = 6; scene.add(reja);
  const rot = rotulo('NIVEL NORMAL DEL MAR', 0.4, {color: '#c9fffa', glow: 1.5, sombra: 0.8}); scene.add(rot.mesh);
  const fl = new Flechas(scene, 2, '#8ffbf0', 1.5, 0.045);
  return {scene, camera, look, update: (t) => {
    const k = ramp(t, a, b), alto = 4.25 * k, cam = easeOut(Math.min(1, t / 2.6)), ret = ramp(t, a - 0.2, b, smooth);
    // el primer fotograma coincide con el último del vídeo (bucle)
    aim(camera, [lerp(lerp(6.4, 5.4, cam), 5.2, ret), lerp(lerp(2.0, 1.75, cam), 2.3, ret), lerp(lerp(11.2, 9.6, cam), 15.4, ret)], [lerp(0.35, 0.1, ret), lerp(1.35, 2.75, ret), 0], t, 0.02);
    const sus = ramp(t, a, a + 0.4) * (1 - ramp(t, nd - 0.1, nd + 0.3));
    A.paso(t, {turn: lerp(0.55, 0.25, ramp(t, nd, nd + 0.4)), mood: t > nd ? 'sonrisa' : 'neutral', look: [0.3, 0.2 + sus * 0.3], head: -0.05 + 0.04 * Math.sin(t * 1.3), hF: [0.3, 0.98], hB: [0.36, 0.95]});
    reja.position.y = alto + 0.06; gm.uniforms.k.value = ramp(t, a - 0.1, a + 0.25); gm.uniforms.x.value = 2.4 * t;
    rot.set(ramp(t, a + 0.25, a + 1.0)); rot.mesh.position.set(0.1, alto + 0.42, 0.8); rot.mesh.rotation.y = Math.atan2(camera.position.x, camera.position.z);
    for (const i of [0, 1]) {const x = i ? 3.55 : -3.6, L = Math.max(0.0001, alto - 0.35); fl.set(i, [x, alto, 0.6], [0, -1, 0], L * ramp(t, a + 0.2, a + 0.5));}
    look.fade = 0; void fin;
  }};
};
