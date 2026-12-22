// Motor: three.js → AO + bloom + rayos de sol + profundidad de campo + etalonaje, todo determinista en función de t (segundos GLOBALES).
import React, {useContext, useLayoutEffect, useRef} from 'react';
import {useCurrentFrame} from 'remotion';
import * as THREE from 'three';
import {FPS, FADE, guion} from './timing';
import {Hud} from './hud';

export const RW = 810, RH = 1440; // resolución interna del 3D (se escala a 1080×1920)
export const SceneStart = React.createContext(0);
export const useT = () => useCurrentFrame() / FPS + useContext(SceneStart);

// ---------- utilidades de tiempo ----------
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const smooth = (k: number) => k * k * (3 - 2 * k);
export const easeOut = (k: number) => 1 - Math.pow(1 - k, 3);
export const easeIn = (k: number) => k * k * k;
/** 0→1 entre los segundos a y b (suavizado, con tope). */
export const ramp = (t: number, a: number, b: number, e: (k: number) => number = smooth) => e(clamp((t - a) / (b - a)));
export const rnd = (i: number, s = 0) => {const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x);};
/** Ruido suave 1D en [-1,1]. */
export const noise1 = (x: number, s = 0) => {const i = Math.floor(x), f = smooth(x - i); return lerp(rnd(i, s), rnd(i + 1, s), f) * 2 - 1;};

// ---------- tipos ----------
export type Look = {
  exposure: number; ao: number; aoRadius: number; bloom: number; threshold: number;
  shadows: THREE.ColorRepresentation; highlights: THREE.ColorRepresentation; tint: number; // etalonaje por zonas (0..1)
  sat: number; oliva: number; contrast: number; vignette: number; grain: number;
  sun: THREE.Vector3 | null; shafts: number; shaftColor: THREE.ColorRepresentation; // rayos de luz desde esa posición del mundo
  focus: number; focusRange: number; dof: number; // metros; dof 0..1
  flash: number; fade: number; // blanco aditivo y fundido a negro
};
export const LOOK: Look = {exposure: 1, ao: 1, aoRadius: 0.7, bloom: 0.5, threshold: 1, shadows: '#1c3350', highlights: '#fff0dc', tint: 0.14, sat: 1.04, oliva: 0, contrast: 1.07, vignette: 0.4, grain: 0.022, sun: null, shafts: 0, shaftColor: '#ffd9a8', focus: 6, focusRange: 6, dof: 0, flash: 0, fade: 0};
export type Built = {scene: THREE.Scene; camera: THREE.PerspectiveCamera; look: Partial<Look>; /** t = segundos GLOBALES. Mueve todo; puede cambiar `look`. */ update: (t: number) => void; /** Pasada previa (reflejos). */ pre?: (r: THREE.WebGLRenderer) => void; /** Rótulos, anclados al mundo 3D. */ sale?: {b: Built; a: number}; hud?: (h: Hud, t: number) => void};

let R: THREE.WebGLRenderer | null = null;
export const renderer = () => {
  if (!R) {
    const canvas = document.createElement('canvas');
    R = new THREE.WebGLRenderer({canvas, antialias: false, powerPreference: 'high-performance'});
    R.setPixelRatio(1); R.setSize(RW, RH, false);
    R.shadowMap.enabled = true; R.localClippingEnabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.NoToneMapping; R.autoClear = true;
  }
  return R;
};

const vs = 'varying vec2 v; void main(){v=uv; gl_Position=vec4(position.xy,0.,1.);}';
const mk = (fs: string, u: Record<string, unknown>) => new THREE.ShaderMaterial({vertexShader: vs, fragmentShader: 'precision highp float; varying vec2 v;\n' + fs, uniforms: Object.fromEntries(Object.entries(u).map(([k, x]) => [k, {value: x}])), depthTest: false, depthWrite: false, toneMapped: false});
type P = ReturnType<typeof makePost>;
const makePost = () => {
  const o = {type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter} as const;
  const main = new THREE.WebGLRenderTarget(RW, RH, {...o, depthBuffer: true, samples: 4});
  main.depthTexture = new THREE.DepthTexture(RW, RH, THREE.UnsignedIntType);
  const h = [RW >> 1, RH >> 1] as const, q = [RW >> 2, RH >> 2] as const, e = [RW >> 3, RH >> 3] as const;
  const rt = (s: readonly [number, number]) => new THREE.WebGLRenderTarget(s[0], s[1], o);
  const lin = 'uniform float nr,fr; uniform sampler2D dep; float vz(vec2 p){float d=texture2D(dep,p).x; return nr*fr/(fr-d*(fr-nr));}\n';
  return {
    main, ao: rt(h), aoB: rt(h), br: rt(q), b1: rt(q), b2: rt(q), c1: rt(e), c2: rt(e), dn: rt(q), dn2: rt(q),
    scene: new THREE.Scene(), cam: new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad: new THREE.Mesh(new THREE.PlaneGeometry(2, 2)),
    AO: mk(lin + `uniform vec2 pj; uniform float rad; uniform vec2 px;
      vec3 P(vec2 p){float z=vz(p); return vec3((p*2.-1.)*pj*z,-z);}
      void main(){ vec3 c=P(v); if(-c.z>fr*.7){gl_FragColor=vec4(1.);return;}
        vec3 r=P(v+vec2(px.x,0.))-c,l=c-P(v-vec2(px.x,0.)),u=P(v+vec2(0.,px.y))-c,d=c-P(v-vec2(0.,px.y));
        vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(u.z)<abs(d.z)?u:d));
        float rs=clamp(rad/(-c.z*pj.y*2.),.004,.12); float a=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2831; float o=0.;
        for(int i=0;i<12;i++){ float k=(float(i)+.5)/12.; float an=a+float(i)*2.3999; vec2 q=v+vec2(cos(an)*pj.y/pj.x,sin(an))*rs*sqrt(k);
          vec3 w=P(q)-c; float L=length(w); o+=max(0.,dot(w/L,n)-.12)*smoothstep(rad*1.6,rad*.25,L); }
        gl_FragColor=vec4(vec3(clamp(1.-o/12.*2.6,0.,1.)),1.);}`, {dep: main.depthTexture, nr: 0, fr: 0, pj: new THREE.Vector2(), rad: 0.7, px: new THREE.Vector2(1 / RW, 1 / RH)}),
    AOB: mk(lin + `uniform sampler2D a; uniform vec2 px; void main(){float z=vz(v),s=0.,w=0.; for(int x=-2;x<=2;x++)for(int y=-2;y<=2;y++){vec2 q=v+vec2(x,y)*px; float k=exp(-abs(vz(q)-z)/(z*.03+.02)); s+=texture2D(a,q).x*k; w+=k;} gl_FragColor=vec4(vec3(s/w),1.);}`, {dep: main.depthTexture, nr: 0, fr: 0, a: null, px: new THREE.Vector2(1 / h[0], 1 / h[1])}),
    BR: mk(`uniform sampler2D a; uniform float th; uniform vec2 px; void main(){vec3 c=vec3(0.); for(int x=0;x<2;x++)for(int y=0;y<2;y++)c+=min(texture2D(a,v+(vec2(x,y)-.5)*px*2.).rgb,vec3(12.)); c*=.25; float l=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(c*smoothstep(th*.7,th*1.4,l),1.);}`, {a: main.texture, th: 1, px: new THREE.Vector2(1 / RW, 1 / RH)}),
    CP: mk(`uniform sampler2D a; uniform vec2 px; void main(){vec3 c=vec3(0.); for(int x=0;x<2;x++)for(int y=0;y<2;y++)c+=texture2D(a,v+(vec2(x,y)-.5)*px*2.).rgb; gl_FragColor=vec4(c*.25,1.);}`, {a: null, px: new THREE.Vector2()}),
    BL: mk(`uniform sampler2D a; uniform vec2 d; void main(){vec3 c=texture2D(a,v).rgb*.1964; c+=(texture2D(a,v+d*1.41).rgb+texture2D(a,v-d*1.41).rgb)*.2969; c+=(texture2D(a,v+d*3.29).rgb+texture2D(a,v-d*3.29).rgb)*.0945; c+=(texture2D(a,v+d*5.18).rgb+texture2D(a,v-d*5.18).rgb)*.0104; gl_FragColor=vec4(c,1.);}`, {a: null, d: new THREE.Vector2()}),
    FX: mk(lin + `uniform sampler2D a,ao,b1,c1,dn; uniform float oliva,aoK,bloom,ex,sat,con,vig,gr,tint,sh,foc,fr2,dof,flash,fade,sd; uniform vec3 cs,ch,shc; uniform vec3 sun;
      vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec2 p=v-.5; float z=vz(v);
        vec3 c=texture2D(a,v).rgb; float l0=dot(c,vec3(.3,.6,.1));
        c*=max(.06,mix(1.,texture2D(ao,v).x,aoK*(1.-smoothstep(1.,4.,l0))));
        if(dof>0.){float k=clamp((abs(z-foc)-fr2)/(fr2*1.5+.5),0.,1.)*dof; c=mix(c,texture2D(dn,v).rgb,k);}
        c+=(texture2D(b1,v).rgb*.6+texture2D(c1,v).rgb*.8)*bloom;
        if(sh>0.&&sun.z>0.){vec2 d=(sun.xy-v)/20.; vec2 q=v+d*h(gl_FragCoord.xy+sd); vec3 s=vec3(0.); float w=1.; for(int i=0;i<20;i++){s+=texture2D(c1,q).rgb*w; w*=.94; q+=d;} c+=s/20.*shc*sh*sun.z;}
        c*=ex; c+=flash; c=aces(c*.9);
        c=pow(max(c,0.),vec3(1./2.2)); float l=dot(c,vec3(.299,.587,.114)); c=mix(vec3(l),c,sat); float gx=max(0.,c.g-max(c.r,c.b)); c.g-=gx*.55*oliva; c*=1.-gx*1.1*oliva; float cy=max(0.,min(c.g,c.b)-c.r); c*=1.-vec3(.35,.42,.12)*cy*oliva;
        vec3 g=mix(c*mix(vec3(1.),cs/max(dot(cs,vec3(.299,.587,.114)),.05),.75)+cs*.05*(1.-l),c*ch/max(dot(ch,vec3(.299,.587,.114)),.05),smoothstep(.15,.8,l)); c=mix(c,g,tint);
        c=mix(c,smoothstep(0.,1.,c),clamp((con-1.)*2.5,-.5,1.)); c*=1.-vig*.75*smoothstep(.3,1.05,length(p*vec2(.95,.85))*1.5);
        c+=(h(gl_FragCoord.xy+sd*17.)-.5)*gr*(1.2-l);
        gl_FragColor=vec4(c*(1.-fade),1.);}`, {a: main.texture, ao: null, b1: null, c1: null, dn: null, dep: main.depthTexture, nr: 0, fr: 0, aoK: 1, bloom: 0, ex: 1, sat: 1, oliva: 0, con: 1, vig: 0, gr: 0, tint: 0, sh: 0, foc: 0, fr2: 0, dof: 0, flash: 0, fade: 0, sd: 0, cs: new THREE.Color(), ch: new THREE.Color(), shc: new THREE.Color(), sun: new THREE.Vector3()}),
  };
};
let post: P | null = null;
const V = new THREE.Vector3();
/** Pinta la escena y, si está cambiando de decorado, funde encima el que se va. */
let tmp: HTMLCanvasElement | null = null;
export const renderStage = (b: Built, out: HTMLCanvasElement, tv: number) => {
  const t = guion(tv); /* las escenas viven en tiempo de guion */ pinta(b, out, t); if (!b.sale) return; tmp ??= Object.assign(document.createElement('canvas'), {width: out.width, height: out.height}); pinta(b.sale.b, tmp, t); const x = out.getContext('2d')!; x.save(); x.globalAlpha = b.sale.a; x.drawImage(tmp, 0, 0); x.restore();
};
const pinta = (b: Built, out: HTMLCanvasElement, t: number) => {
  const r = renderer(); const p = (post ??= (() => {const x = makePost(); x.scene.add(x.quad); return x;})());
  b.update(t); b.camera.aspect = RW / RH; b.camera.updateProjectionMatrix();
  b.camera.updateMatrixWorld(); b.pre?.(r);
  const L = {...LOOK, ...b.look}, cam = b.camera;
  const pass = (m: THREE.ShaderMaterial, rt: THREE.WebGLRenderTarget | null) => {p.quad.material = m; r.setRenderTarget(rt); r.render(p.scene, p.cam);};
  const set = (m: THREE.ShaderMaterial, u: Record<string, unknown>) => {for (const k in u) m.uniforms[k].value = u[k];};
  r.setRenderTarget(p.main); r.render(b.scene, cam);
  const nr = cam.near, fr = cam.far, ty = Math.tan((cam.fov * Math.PI) / 360) / cam.zoom;
  if (L.ao > 0) {
    set(p.AO, {nr, fr, rad: L.aoRadius}); p.AO.uniforms.pj.value.set(ty * cam.aspect, ty); pass(p.AO, p.ao);
    set(p.AOB, {nr, fr, a: p.ao.texture}); pass(p.AOB, p.aoB);
  }
  const blur = (a: THREE.WebGLRenderTarget, c: THREE.WebGLRenderTarget, s: number, n = 1) => {for (let i = 0; i < n; i++) {set(p.BL, {a: a.texture}); p.BL.uniforms.d.value.set(s / a.width, 0); pass(p.BL, c); set(p.BL, {a: c.texture}); p.BL.uniforms.d.value.set(0, s / a.height); pass(p.BL, a);}};
  p.BR.uniforms.th.value = L.threshold; pass(p.BR, p.b1); set(p.CP, {a: p.b1.texture}); p.CP.uniforms.px.value.set(1 / p.b1.width, 1 / p.b1.height); pass(p.CP, p.c1);
  blur(p.b1, p.b2, 1); blur(p.c1, p.c2, 1.6, 2);
  if (L.dof > 0) {set(p.CP, {a: p.main.texture}); p.CP.uniforms.px.value.set(1 / RW, 1 / RH); pass(p.CP, p.dn); blur(p.dn, p.dn2, 1.1, 1);}
  let sun = 0; if (L.sun && L.shafts > 0) {V.copy(L.sun).project(cam); if (V.z < 1) sun = clamp(1.6 - Math.max(Math.abs(V.x), Math.abs(V.y)) * 0.6);}
  const f = p.FX; set(f, {nr, fr, ao: p.aoB.texture, b1: p.b1.texture, c1: p.c1.texture, dn: p.dn.texture, aoK: L.ao, bloom: L.bloom, ex: L.exposure, sat: L.sat, oliva: L.oliva, con: L.contrast, vig: L.vignette, gr: L.grain, tint: L.tint, sh: L.shafts, foc: L.focus, fr2: L.focusRange, dof: L.dof, flash: L.flash, fade: L.fade, sd: (Math.round(t * 30) % 97) * 1.37});
  f.uniforms.cs.value.set(L.shadows).convertLinearToSRGB(); f.uniforms.ch.value.set(L.highlights).convertLinearToSRGB(); f.uniforms.shc.value.set(L.shaftColor); f.uniforms.sun.value.set(V.x * 0.5 + 0.5, V.y * 0.5 + 0.5, sun);
  pass(f, null);
  const x = out.getContext('2d')!; x.imageSmoothingQuality = 'high'; x.drawImage(r.domElement, 0, 0, RW, RH, 0, 0, out.width, out.height);
  b.hud?.(new Hud(x, cam), t);
};

const cache = new Map<string, Built>();
const seen = new WeakMap<Built, Set<THREE.Scene>>(); // una escena puede alternar varios decorados: se liberan todos
const drop = (b: Built) => (seen.get(b) ?? new Set([b.scene])).forEach((sc) => sc.traverse((o) => {const m = o as THREE.Mesh; (o as THREE.SpotLight).shadow?.dispose?.(); m.geometry?.dispose?.(); for (const k of ([] as THREE.Material[]).concat(m.material ?? [])) {for (const v of Object.values(k)) if (v instanceof THREE.Texture) v.dispose(); k.dispose();}}));
export const Stage: React.FC<{id: string; build: () => Built}> = ({id, build}) => {
  const t = useT(), ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    let b = cache.get(id);
    if (!b) {if (cache.size >= 2) {const [k, o] = cache.entries().next().value!; drop(o); cache.delete(k);} b = build(); cache.set(id, b);}
    renderStage(b, ref.current!, t); if (!seen.has(b)) seen.set(b, new Set()); seen.get(b)!.add(b.scene as THREE.Scene);
  }, [t, id, build]);
  return <canvas ref={ref} width={1080} height={1920} style={{width: 1080, height: 1920, display: 'block'}} />;
};
/** Cámara con temblor de mano orgánico. amp en metros. */
export const aim = (cam: THREE.PerspectiveCamera, pos: [number, number, number], look: [number, number, number], t: number, amp = 0.01, roll = 0) => {
  cam.position.set(pos[0] + noise1(t * 1.3, 1) * amp, pos[1] + noise1(t * 1.1, 2) * amp, pos[2] + noise1(t * 0.9, 3) * amp);
  cam.lookAt(look[0] + noise1(t * 1.2, 4) * amp, look[1] + noise1(t * 1.4, 5) * amp, look[2]); cam.rotateZ(roll + noise1(t * 0.8, 6) * amp * 0.25);
};
/** Fundido de entrada entre escenas (la primera entra a corte). */
export const FadeWrap: React.FC<{from: number; children: React.ReactNode}> = ({from, children}) => {const t = useT(); return <div style={{position: 'absolute', inset: 0, opacity: from === 0 ? 1 : ramp(t, from, from + FADE)}}>{children}</div>;};
