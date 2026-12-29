// Sombras suaves de área (PCSS): los objetos se pintan desde el sol en un mapa de profundidad y la penumbra crece con la distancia entre objeto y suelo.
import * as THREE from 'three';
const LADO = 1024, rt = new THREE.WebGLRenderTarget(LADO, LADO, {type: THREE.FloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: true});
/** Uniformes compartidos por el mapa y los objetos. sP = fuerza, sesgo, tamaño de la penumbra por unidad de distancia (uv), profundidad total. */
export const SU = {sm: {value: rt.texture}, sMx: {value: new THREE.Matrix4()}, sP: {value: new THREE.Vector4(0, 0, 0, 1)}, sC: {value: new THREE.Color(0, 0, 0)}};
export const SOMBRA = `uniform sampler2D sm; uniform mat4 sMx; uniform vec4 sP; uniform vec3 sC;
float sombra(vec3 p,float sesgo){ if(sP.x<.002)return 0.; vec3 c=(sMx*vec4(p,1.)).xyz; vec2 b0=min(c.xy,1.-c.xy); float bo=min(b0.x,b0.y); if(bo<.004||c.z>1.)return 0.;
  float z=c.z-sesgo,a=6.2831*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),b=0.,n=0.; for(int i=0;i<12;i++){float k=(float(i)+.5)/12.,g=a+float(i)*2.39996; float d=texture2D(sm,c.xy+vec2(cos(g),sin(g))*sqrt(k)*.045).r; if(d<z){b+=d;n+=1.;}} if(n<.5)return 0.;
  float pen=clamp((z-b/n)*sP.w*sP.z,.0016,.045),s=0.; for(int i=0;i<20;i++){float k=(float(i)+.5)/20.,g=a+float(i)*2.39996; s+=step(texture2D(sm,c.xy+vec2(cos(g),sin(g))*sqrt(k)*pen).r,z);} return s/20.*sP.x*smoothstep(.004,.05,bo);}`;
export const escena = new THREE.Scene(); const cam = new THREE.OrthographicCamera(), BIAS = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
let activa = false;
/** c = centro del objeto, r = radio que abarca, L = hacia el sol, f = fuerza (0..1), tono = color de la luz que aún deja pasar. */
export const foco = (c: THREE.Vector3, r: number, L: THREE.Vector3, up: THREE.Vector3, f: number, tono: [number, number, number] = [0, 0, 0], lejos = 6) => {
  activa = f > 0.004; if (!activa) {SU.sP.value.x = 0; return;} const F = r * (2 + lejos); cam.left = cam.bottom = -r; cam.right = cam.top = r; cam.near = 0; cam.far = F; cam.position.copy(c).addScaledVector(L, r * 2); cam.up.copy(up); cam.lookAt(c); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  SU.sMx.value.copy(BIAS).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse); SU.sP.value.set(f, 0.0008, 0.05 / (2 * r), F); SU.sC.value.setRGB(...tono);
};
export const pintaSombra = (r: THREE.WebGLRenderer) => {if (!activa) return; const c = new THREE.Color(), a = r.getClearAlpha(); r.getClearColor(c); r.setClearColor(0xffffff, 1); r.setRenderTarget(rt); r.render(escena, cam); r.setClearColor(c, a);};
