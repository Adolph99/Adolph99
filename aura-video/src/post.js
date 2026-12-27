// Acabado: resplandor, golpes, tinta, viñeta, grano y contador.
import {T, Pase, lienzo, v3, col} from './base.js';
export class Acabado {
  constructor(r, W, H, ss) {
    Object.assign(this, {r, W, H}); const h = {value: null}; this.niv = [2, 4, 8, 16, 32].map(k => [lienzo(W / k, H / k), lienzo(W / k, H / k)]);
    this.baja = new Pase(`uniform sampler2D a;uniform vec2 px;uniform float um;void main(){vec3 c=vec3(0.);for(int y=0;y<4;y++)for(int x=0;x<4;x++){vec3 q=min(texture(a,u+(vec2(x,y)-1.5)*px).rgb,vec3(24.));c+=q/(1.+um*max(q.r,max(q.g,q.b)));}c/=16.;if(um>0.){float l=max(c.r,max(c.g,c.b));c/=max(1e-3,1.-um*min(l,.9999));l=max(c.r,max(c.g,c.b));c*=smoothstep(.55,1.6,l);}sal=vec4(c,1.);}`, {a: h, px: {value: new T.Vector2()}, um: {value: 0}});
    this.des = new Pase(`uniform sampler2D a;uniform vec2 d;void main(){vec3 c=texture(a,u).rgb*.2042;c+=(texture(a,u+d*1.407).rgb+texture(a,u-d*1.407).rgb)*.3040;c+=(texture(a,u+d*3.294).rgb+texture(a,u-d*3.294).rgb)*.0939;sal=vec4(c,1.);}`, {a: {value: null}, d: {value: new T.Vector2()}});
    this.cv = document.createElement('canvas'); this.cv.width = 1080; this.cv.height = 1920; this.tx = new T.CanvasTexture(this.cv); this.tx.colorSpace = T.NoColorSpace; this.tx.generateMipmaps = false; this.tx.minFilter = T.LinearFilter;
    this.fin = new Pase(`uniform sampler2D a;uniform sampler2D b0;uniform sampler2D b1;uniform sampler2D b2;uniform sampler2D b3;uniform sampler2D b4;uniform sampler2D tx;uniform vec2 res;uniform vec2 cen;uniform float expo,zoom,ca,gan,vin,flash,negro,tinta,umb,lin,sat,con,semi,granoK,txA;uniform vec3 flC,tA,tB,som,alt;
vec3 M(vec2 p){return texture(a,p).rgb;}
void main(){vec2 p=u,d=p-cen;vec3 c=vec3(0.);float j=h21(u*res+semi*17.);
 if(zoom>.001){for(int i=0;i<12;i++){float k=(float(i)+j)/12.;vec2 q=cen+d*(1.-zoom*k);c+=vec3(M(q+d*ca).r,M(q).g,M(q-d*ca).b);}c/=12.;}else if(ca>.0005)c=vec3(M(p+d*ca).r,M(p).g,M(p-d*ca).b);else c=M(p);
 vec3 b=texture(b0,p).rgb*.30+texture(b1,p).rgb*.28+texture(b2,p).rgb*.24+texture(b3,p).rgb*.20+texture(b4,p).rgb*.18;c+=b*gan;c+=flash*flC;c*=expo;
 float vi=1.-vin*smoothstep(.35,1.05,length((u-vec2(.47,.55))*vec2(1.15,1.)*1.35));c*=vi;
 c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));
 float l=dot(c,vec3(.299,.587,.114));c=mix(vec3(l),c,sat);c=mix(c,c*c*(3.-2.*c),con);l=dot(c,vec3(.299,.587,.114));c+=som*(1.-smoothstep(0.,.5,l))+alt*smoothstep(.4,1.,l);
 if(lin>0.){vec2 q=(u-cen)*vec2(res.x/res.y,1.);float an=atan(q.y,q.x),r=length(q);float s=floor(semi*24.);float x=an*46.;float h=n2(vec2(x,s*3.1))*.6+n2(vec2(x*2.7,s*5.3))*.4;float k=smoothstep(.60,.66,h)*smoothstep(.20+.25*h21(vec2(floor(x),s)),.62,r);c=mix(c,tA,k*lin);}
 if(tinta>0.){float g=smoothstep(umb-.035,umb+.035,l+(n2(u*res*.35)-.5)*.06);vec3 q=mix(tB,tA,g);c=mix(c,q,tinta);}
 c+=(j-.5)*granoK*(1.-tinta*.7)*(1.-.5*l);c*=1.-negro;
 vec4 w=texture(tx,u);c=mix(c,w.rgb,w.a*txA);sal=vec4(c,1.);}`,
      {a: {value: null}, ...Object.fromEntries(this.niv.map((n, i) => ['b' + i, {value: n[0].texture}])), tx: {value: this.tx}, res: {value: new T.Vector2(W, H)}, cen: {value: new T.Vector2(.47, .55)}, flC: {value: v3(1, 1, 1)}, tA: {value: v3(1, 1, 1)}, tB: {value: v3(0, 0, 0)}, som: {value: v3(0, 0, 0)}, alt: {value: v3(0, 0, 0)}, ...Object.fromEntries('expo zoom ca gan vin flash negro tinta umb lin sat con semi granoK txA'.split(' ').map(k => [k, {value: 0}]))});
  }
  pinta(src, o, dest = null) {
    let a = src.texture, w = src.width, h = src.height; this.niv.forEach(([x, y], i) => {this.baja.u.a.value = a; this.baja.u.px.value.set((i ? 1 : w / this.W) / w, (i ? 1 : h / this.H) / h); this.baja.u.um.value = i ? 0 : .5; this.baja.pinta(this.r, x); a = x.texture; w = x.width; h = x.height;});
    for (const [x, y] of this.niv) {this.des.u.a.value = x.texture; this.des.u.d.value.set(1 / x.width, 0); this.des.pinta(this.r, y); this.des.u.a.value = y.texture; this.des.u.d.value.set(0, 1 / x.height); this.des.pinta(this.r, x);}
    const D = {expo: .86, zoom: 0, ca: .0012, gan: .36, vin: .55, flash: 0, negro: 0, tinta: 0, umb: .4, lin: 0, sat: 1.05, con: .25, semi: 0, granoK: .055, txA: 1, flC: [1, 1, 1], tA: [1, 1, 1], tB: [0, 0, 0], som: [0, 0, 0], alt: [0, 0, 0], cen: [.47, .55], ...o}; if (D.tinta) Object.assign(D, {expo: o.expoT ?? .5, gan: .04, flash: 0, zoom: Math.min(D.zoom, .04), vin: 0, ca: 0}); delete D.expoT; for (const [k, v] of Object.entries(D)) Array.isArray(v) ? this.fin.u[k].value.set(...v) : this.fin.u[k].value = v;
    this.fin.u.a.value = src.texture; this.fin.pinta(this.r, dest);
  }
}
