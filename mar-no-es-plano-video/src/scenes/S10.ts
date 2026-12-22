// Globo abierto en 3D: «Su fondo se hundió en la Tierra, y eso habría hecho subir roca caliente y más ligera.»
import * as THREE from 'three';
import {Built, Look, easeOut, lerp, noise1, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {Globo, HUECO, dir, estrellas, rotulo, v3} from '../mar';
import {D} from '../datos';
import {LOOK_GLOBO} from './S03';
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 0.5625, 0.01, 200); scene.background = new THREE.Color('#010409'); const look: Partial<Look> = {...LOOK_GLOBO, bloom: 0.75, threshold: 0.85};
  estrellas(scene); const G = new Globo(scene, 520); const [ini, fin] = span('S10'), hun = cue('S10', 'hundió'), tie = cue('S10', 'tierra'), sub = cue('S10', 'subir'), cal = cue('S10', 'caliente', 0, true), lig = cue('S10', 'ligera');
  const L0 = HUECO.lon, DL = 112; const c0 = (L0 * Math.PI) / 180; G.u.cut.value.set(c0, (DL * Math.PI) / 180, 2, 1);
  const cu: Record<string, {value: any}> = {geo: {value: D.geoTex}, ex: {value: 0}, t: {value: 0}, a: {value: 0}, b: {value: 0}, lon: {value: 0}, k: {value: 1}};
  const cara = (lon: number, k: number) => {const NR = 60, NL = 180, pos: number[] = [], q: number[] = [], id: number[] = []; for (let i = 0; i <= NL; i++) for (let j = 0; j <= NR; j++) {const la = -90 + (180 * i) / NL, r = j / NR; pos.push(...dir(la, lon, 1)); q.push(la, r); if (i < NL && j < NR) {const p = i * (NR + 1) + j; id.push(p, p + 1, p + NR + 1, p + 1, p + NR + 2, p + NR + 1);}} const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('q', new THREE.Float32BufferAttribute(q, 2)); g.setIndex(id);
    const m = new THREE.ShaderMaterial({side: THREE.DoubleSide, uniforms: {...cu, lon: {value: lon}, k: {value: k}}, vertexShader: 'attribute vec2 q; uniform sampler2D geo; uniform float ex,lon; varying vec2 v; void main(){v=q; float N=texture2D(geo,vec2((lon+180.)/360.,(90.-q.x)/180.)).r/107.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position*q.y*(1.+ex*N*smoothstep(.7,1.,q.y)),1.);}',
      fragmentShader: `varying vec2 v; uniform float t,a,b,k; float h(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5);} float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);} float fb(vec2 q){return n(q)*.5+n(q*2.1)*.28+n(q*4.3)*.14+n(q*8.7)*.08;}
      float seg(vec2 p,vec2 s,vec2 e){vec2 d=e-s;float u=clamp(dot(p-s,d)/dot(d,d),0.,1.);return length(p-s-d*u);}
      void main(){ float r=v.y, la=v.x*.0174533; vec2 p=vec2(cos(la),sin(la))*r; vec2 w=vec2(fb(p*4.+t*.05),fb(p*4.+9.-t*.05))-.5; float f=fb(p*7.+w*2.2+vec2(t*.06,-t*.04));
        vec3 man=mix(vec3(.20,.030,.030),vec3(.62,.13,.035),clamp((1.-r)*1.5+f*.75-.35,0.,1.)); float vet=abs(fract(f*5.)-.5); man+=vec3(.75,.24,.05)*smoothstep(.09,.0,vet)*.22;
        vec3 nuc=mix(vec3(1.5,.52,.08),vec3(1.9,1.15,.35),smoothstep(.5,.1,r)+f*.3); vec3 c=mix(nuc,man,smoothstep(.505,.53,r)); c+=vec3(1.4,.45,.06)*exp(-abs(r-.52)*46.)*.6;
        // losa fría: el fondo del Tetis, que cae desde ~30° N hacia el manto profundo
        float A=a*1.0; vec2 s0=vec2(cos(.56),sin(.56))*.99, s1=vec2(cos(.47),sin(.47))*.86, s2=vec2(cos(.36),sin(.36))*.72, s3=vec2(cos(.17),sin(.17))*.61; vec2 pp=p+w*.075+(vec2(n(p*34.),n(p*34.+7.))-.5)*.016; float u1=clamp(A*3.,0.,1.),u2=clamp(A*3.-1.,0.,1.),u3=clamp(A*3.-2.,0.,1.); float d=seg(pp,s0,mix(s0,s1,u1)); if(u2>0.)d=min(d,seg(pp,s1,mix(s1,s2,u2))); if(u3>0.)d=min(d,seg(pp,s2,mix(s2,s3,u3))); float an=.030-.010*n(p*9.+3.); float lo=smoothstep(an,an-.005,d)*step(.001,A)*k; vec3 cl=mix(vec3(.02,.10,.19),vec3(.10,.42,.56),n(p*46.)*.7+n(p*110.)*.3); cl+=vec3(.2,.85,1.)*smoothstep(an-.011,an-.003,d)*.45; c=mix(c,cl,lo);
        // penacho caliente que sube y se extiende bajo el hueco
        float la0=.085; vec2 e0=vec2(cos(-.42),sin(-.42))*.53, e1=vec2(cos(-.20),sin(-.20))*.70, e2=vec2(cos(.0),sin(.0))*.86; float b1=clamp(b*2.2,0.,1.),b2=clamp(b*2.2-1.,0.,1.); vec2 pq=p+w*.05; float g=1e3; if(b>.001){g=seg(pq,e0,mix(e0,e1,b1))-.030; if(b2>0.)g=min(g,seg(pq,e1,mix(e1,e2,b2))-.034); vec2 ca=vec2(cos(la0),sin(la0))*.905; float ab=smoothstep(.62,1.,b); vec2 tn=vec2(-sin(la0),cos(la0)),rn=vec2(cos(la0),sin(la0)); vec2 q=pq-ca; vec2 lq=vec2(dot(q,tn)/(.24*ab+.001),dot(q,rn)/(.052*ab+.001)); g=min(g,(length(lq)-1.)*.05*max(ab,.02));}
        float ho=smoothstep(.012,-.012,g)*k; c+=vec3(1.,.30,.04)*exp(-max(g,0.)*22.)*.75*k*step(.001,b); vec3 fu=mix(vec3(1.5,.42,.05),vec3(2.0,1.25,.40),clamp(-g*26.+f*.5,0.,1.)); c=mix(c,fu,ho*.95);
        c=mix(c,vec3(.34,.26,.20)+.10*n(p*90.),smoothstep(.978,.982,r)); c+=vec3(.2,.9,1.)*smoothstep(.992,1.,r)*.6; gl_FragColor=vec4(c,1.);}`}); const me = new THREE.Mesh(g, m); me.frustumCulled = false; scene.add(me);};
  cara(L0, 1); cara(L0 + DL, 0);
  const rl = rotulo('FONDO DEL TETIS', 0.062, {color: '#c9fbff', glow: 1.4, sombra: 0.9}), rc = rotulo('ROCA CALIENTE', 0.068, {color: '#fff0c8', glow: 1.4, sombra: 0.9}); scene.add(rl.mesh, rc.mesh);
  G.atm.uniforms.k.value = 0.45;
  return {scene, camera, look, update: (t) => {
    const e = ramp(t, ini - 0.1, tie, easeOut), z = ramp(t, tie, lig, smooth); const lon = L0 + lerp(78, 66, e) - 4 * z, lat = lerp(16, 9, e), d = lerp(5.4, 3.35, e) - 0.35 * z;
    camera.position.set(...dir(lat, lon, d)); const at = v3(dir(lerp(8, 9, z), L0, lerp(0.35, 0.80, e))); at.y += lerp(-0.12, -0.10, e); at.x += noise1(t * 0.7, 3) * 0.003; camera.lookAt(at);
    (G.u.sol.value as THREE.Vector3).set(...dir(35, lon - 50)).normalize(); const ex = lerp(0.1, 0.19, ramp(t, sub, lig)); G.set({ex, t, col: 0.85, lin: 0.8}, camera); cu.ex.value = ex; cu.t.value = t;
    cu.a.value = lerp(0, 1, ramp(t, ini + 0.15, tie + 0.7, (k) => k)); cu.b.value = ramp(t, sub - 0.45, lig + 0.15, (k) => k);
    const pon = (r: typeof rl, la: number, ra: number, k: number, op = 1) => {r.set(k, op); r.mesh.position.set(...dir(la, L0 + 2, ra)); r.mesh.quaternion.copy(camera.quaternion);}; pon(rl, 37, 0.79, ramp(t, hun - 0.1, hun + 0.5)); pon(rc, -25, 0.82, ramp(t, cal - 0.75, cal - 0.15)); void fin;
  }};
};
