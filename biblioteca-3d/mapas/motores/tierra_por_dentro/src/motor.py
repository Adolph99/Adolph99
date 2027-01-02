"""Motor: OpenGL sin pantalla, lienzo HDR lineal, cintas y puntos de luz, bloom por niveles y revelado."""
import os, numpy as np, moderngl, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(AQUI, '..', 'cache', ''); PUB = os.path.join(AQUI, '..', 'public', '')
VS = '#version 330\nin vec2 p;out vec2 uv;void main(){uv=p*.5+.5;gl_Position=vec4(p,0.,1.);}'
GL = open(os.path.join(AQUI, 'comun.glsl')).read()

def suave(a, b, x):
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def mez(a, b, k): return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k
def uni(v): v = np.asarray(v, float); return v / np.linalg.norm(v)

class Camara:
    """pos, mira, abertura horizontal en grados. El punto mirado cae en cen (fracción del cuadro, desde arriba a la izquierda)."""
    def __init__(s, pos, mira, fov=40, giro=0, cen=(.465, .40), arriba=(0, 1, 0)):
        s.pos = np.asarray(pos, float); s.dist = float(np.linalg.norm(np.asarray(mira, float) - s.pos)); s.f = uni(np.asarray(mira, float) - s.pos); s.r = uni(np.cross(s.f, arriba)); s.u = np.cross(s.r, s.f)
        g = np.radians(giro); s.r, s.u = s.r * np.cos(g) + s.u * np.sin(g), s.u * np.cos(g) - s.r * np.sin(g)
        s.cerca = 1e-2; s.t = np.tan(np.radians(fov) / 2); s.des = (cen[0] * 2 - 1, 1 - cen[1] * 2)

class Motor:
    def __init__(s, W, H, ss=1.0):
        s.g = moderngl.create_context(standalone=True, backend='egl'); s.sal = (W, H); s.W, s.H = int(round(W * ss)), int(round(H * ss)); g = s.g
        s.quad = g.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes()); s.progs = {}; s.tex = {}
        s.hdr = s.fb(s.W, s.H); s.zt = g.texture((s.W, s.H), 1, dtype='f4'); s.zt.repeat_x = s.zt.repeat_y = False; s.hdrz = g.framebuffer([s.hdr.color_attachments[0], s.zt]); s.pre = {}; s.media = s.fb(s.W // 2, s.H // 2); s.acum = s.fb(s.W, s.H)
        s.niv = [(s.fb(max(2, s.W >> k), max(2, s.H >> k)), s.fb(max(2, s.W >> k), max(2, s.H >> k))) for k in range(1, 8)]
        s.fin = g.framebuffer([g.texture((W, H), 3)]); s.cint = g.program(
            vertex_shader='#version 330\nin vec4 q;in vec3 w;in vec4 c;in vec2 l;out vec3 wp;out vec4 co;out vec2 lo;void main(){gl_Position=q;wp=w;co=c;lo=l;}',
            fragment_shader='''#version 330
            in vec3 wp;in vec4 co;in vec2 lo;out vec4 o;uniform vec3 ojo;uniform vec4 bola[3];
            void main(){float v=1.;vec3 d=wp-ojo;float L=length(d);d/=L;for(int i=0;i<3;i++){if(bola[i].w<=0.)continue;vec3 oc=ojo-bola[i].xyz;float b=dot(oc,d),c=dot(oc,oc)-bola[i].w*bola[i].w,h=b*b-c;if(h>0.&&-b-sqrt(h)>0.&&-b-sqrt(h)<L)v=0.;}
            float x=abs(lo.x);float k=exp(-x*x*3.6)-.027;if(lo.y>0.)k*=1.;o=vec4(co.rgb*max(k,0.)*v,0.);}''')
        s.vb = g.buffer(reserve=1 << 20, dynamic=True); s.ib = g.buffer(reserve=1 << 20, dynamic=True); s.va = None
        s.bajar = s.prog('uniform sampler2D a;uniform vec2 px;uniform float um;void main(){vec3 c=vec3(0.);float n=0.;for(int y=0;y<4;y++)for(int x=0;x<4;x++){vec3 q=min(texture(a,uv+(vec2(x,y)-1.5)*px).rgb,vec3(60.));float w=1./(1.+um*max(q.r,max(q.g,q.b)));c+=q*w;n+=w;}sal=vec4(c/n,1.);}')
        s.des = s.prog('uniform sampler2D a;uniform vec2 d;void main(){vec3 c=texture(a,uv).rgb*.2042;c+=(texture(a,uv+d*1.407).rgb+texture(a,uv-d*1.407).rgb)*.3040;c+=(texture(a,uv+d*3.294).rgb+texture(a,uv-d*3.294).rgb)*.0939;sal=vec4(c,1.);}')
        s.copia = s.prog('uniform sampler2D a;uniform float k;void main(){sal=vec4(texture(a,uv).rgb*k,1.);}')
        s.rev = s.prog(open(os.path.join(AQUI, 'revelado.glsl')).read()); s.rot = g.texture((W, H), 4); s.rot.filter = (moderngl.LINEAR, moderngl.LINEAR)
        s.ruido()
    def fb(s, w, h):
        t = s.g.texture((w, h), 4, dtype='f2'); t.filter = (moderngl.LINEAR, moderngl.LINEAR); t.repeat_x = t.repeat_y = False; return s.g.framebuffer([t])
    def prog(s, fs):
        p = s.g.program(vertex_shader=VS, fragment_shader='#version 330\nin vec2 uv;layout(location=0) out vec4 sal;layout(location=1) out vec4 pro;\n' + GL + fs); return p, s.g.vertex_array(p, [(s.quad, '2f', 'p')])
    def escena(s, n):
        if n not in s.progs: s.progs[n] = s.prog(open(os.path.join(AQUI, n + '.glsl')).read())
        return s.progs[n]
    def textura(s, n):
        if n not in s.tex:
            a = np.load(C + n + '.npy'); a = a[..., None] if a.ndim == 2 else a; t = s.g.texture((a.shape[1], a.shape[0]), a.shape[2], np.ascontiguousarray(a).tobytes(), alignment=1, dtype='f4' if a.dtype == np.float32 else 'f1')
            t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.repeat_x = True; t.repeat_y = n == 'montes'; s.tex[n] = t
        return s.tex[n]
    def ruido(s):
        r = np.random.default_rng(3); n = 256; a = r.random((n, n)).astype('f4'); t = s.g.texture((n, n), 1, a.tobytes(), dtype='f4'); t.filter = (moderngl.LINEAR, moderngl.LINEAR); s.tex['ruido'] = t
    def pon(s, p, **u):
        i = 0
        for k, v in u.items():
            if isinstance(v, str): v = s.textura(v)
            if k not in p: continue
            if isinstance(v, moderngl.Texture): v.use(i); p[k].value = i; i += 1
            elif np.ndim(v) == 0: p[k].value = v
            else:
                a = np.asarray(v, float); p[k].value = tuple(a.ravel()) if a.ndim == 1 else tuple(a.T.ravel()) if a.shape == (3, 3) else [tuple(q) for q in a]
    def camu(s, c, fb): return dict(ojo=c.pos, cF=c.f, cR=c.r, cU=c.u, tn=c.t, des=c.des, asp=fb.height / fb.width, res=(fb.width, fb.height), ruido='ruido')
    def limpia(s, c=(0, 0, 0)): s.hdr.use(); s.g.viewport = (0, 0, s.W, s.H); s.hdr.clear(*c, 1)
    def fondo(s, n, cam, suma=False, medio=False, **u):
        """Dibuja una escena a pantalla completa; medio=True la calcula a media resolución y la suma (humos y brillos)."""
        p, va = s.escena(n); f = s.media if medio else s.hdrz; f.use(); g = s.g; vp = s.vista if not medio else tuple(v // 2 for v in s.vista); g.viewport = vp
        if medio: g.disable(moderngl.BLEND)
        elif suma: g.enable(moderngl.BLEND); g.blend_func = (moderngl.ONE, moderngl.SRC_ALPHA)
        else: g.disable(moderngl.BLEND)
        cu = s.camu(cam, f); cu['asp'] = vp[3] / vp[2]; cu['res'] = (vp[2], vp[3]); s.pon(p, **cu, **u); va.render(moderngl.TRIANGLES)
        if medio:
            s.hdr.use(); g.viewport = (0, 0, s.W, s.H); g.enable(moderngl.BLEND); g.blend_func = (moderngl.ONE, moderngl.ONE); g.scissor = s.vista; q, va = s.copia; f.color_attachments[0].use(0); q['a'].value = 0; q['k'].value = 1.; va.render(moderngl.TRIANGLES); g.scissor = None
        g.disable(moderngl.BLEND)
    vista = None
    def previa(s, n, cam, w, h, **u):
        """Calcula un mapa (alturas, luz propia…) en una textura aparte con niveles, para relieve, sombras y luz indirecta baratos."""
        if n not in s.pre:
            t = s.g.texture((w, h), 4, dtype='f4'); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.repeat_x = t.repeat_y = False; s.pre[n] = s.g.framebuffer([t])
        f = s.pre[n]; f.use(); s.g.viewport = (0, 0, w, h); s.g.disable(moderngl.BLEND); p, va = s.escena(n); s.pon(p, **s.camu(cam, f), **u); va.render(moderngl.TRIANGLES); f.color_attachments[0].build_mipmaps(); return f.color_attachments[0]
    def cintas(s, cam, P, col, ancho, bolas=(), pers=0.0):
        """P (n,m,3) puntos; col (n,m,3) o (n,1,3) luz lineal; ancho en px a 1080 (pers>0: ancho en unidades del mundo). Se suman a la luz que ya hay."""
        P = np.asarray(P, 'f4'); n, m, _ = P.shape
        if n == 0: return
        vx, vy, vw, vh = s.vista; asp = vh / vw; d = P - cam.pos.astype('f4'); z = d @ cam.f.astype('f4'); zs = np.maximum(z, 1e-3)
        x = d @ cam.r.astype('f4') / (zs * cam.t); y = d @ cam.u.astype('f4') / (zs * cam.t); e = vw / 1080.
        ok = z > cam.cerca; mal = ~ok.all(1) & ok.any(1)
        if mal.any():
            io = np.arange(m)[None]; ok_ = ok[mal]; ade = np.maximum.accumulate(np.where(ok_, io, -1), 1); atr = np.minimum.accumulate(np.where(ok_, io, m)[:, ::-1], 1)[:, ::-1]; j = np.where(ade >= 0, ade, atr); x[mal] = np.take_along_axis(x[mal], j, 1); y[mal] = np.take_along_axis(y[mal], j, 1)
        sx = x * vw / 2; sy = y * vw / 2; T = np.empty((n, m, 2), 'f4'); T[..., 0] = np.gradient(sx, axis=1); T[..., 1] = np.gradient(sy, axis=1); T /= np.maximum(np.linalg.norm(T, axis=-1, keepdims=True), 1e-6)
        a = np.broadcast_to(np.asarray(ancho, 'f4'), (n, m)) * (e if not pers else 0) + (np.broadcast_to(np.asarray(ancho, 'f4'), (n, m)) * pers / (zs * cam.t) * vw / 2 if pers else 0)
        mi = 1.15; k = np.minimum(a / mi, 1.); a = np.maximum(a, mi); co = np.broadcast_to(np.asarray(col, 'f4'), (n, m, 3)) * (k * ok)[..., None]
        V = np.zeros((n, m, 2, 13), 'f4')
        for j, sg in enumerate((-1, 1)):
            px = sx - T[..., 1] * a * sg; py = sy + T[..., 0] * a * sg
            V[..., j, 0] = px / (vw / 2) + cam.des[0]; V[..., j, 1] = py / (vh / 2) + cam.des[1]; V[..., j, 3] = 1; V[..., j, 4:7] = P; V[..., j, 7:10] = co; V[..., j, 11] = sg
        viva = ok.any(1) & (co.max((1, 2)) > 1e-5) & (np.abs(x + cam.des[0]).min(1) < 1.4) & (np.abs(y / asp + cam.des[1]).min(1) < 1.4); V = V[viva]; n = len(V)
        if not n: return
        b = np.arange(m - 1)[None, :, None] * 2 + np.arange(n)[:, None, None] * 2 * m; I = (b + np.array([0, 1, 2, 2, 1, 3])[None, None]).astype('u4'); s._dibuja(V, I, cam, bolas)
    def _dibuja(s, V, I, cam, bolas):
        g = s.g; a, b = V.astype('f4').tobytes(), I.tobytes()
        if s.vb.size < len(a) or s.ib.size < len(b) or s.va is None:
            s.vb.orphan(max(s.vb.size, len(a) * 2)); s.ib.orphan(max(s.ib.size, len(b) * 2)); s.va = g.vertex_array(s.cint, [(s.vb, '4f 3f 4f 2f', 'q', 'w', 'c', 'l')], s.ib)
        s.vb.write(a); s.ib.write(b); s.hdr.use(); g.viewport = s.vista; g.enable(moderngl.BLEND); g.blend_func = (moderngl.ONE, moderngl.ONE)
        B = [tuple(q) for q in bolas][:3]; B += [(0, 0, 0, 0)] * (3 - len(B)); s.cint['bola'].value = B; s.cint['ojo'].value = tuple(cam.pos); s.va.render(moderngl.TRIANGLES, vertices=I.size); g.disable(moderngl.BLEND)
    def puntos(s, cam, P, col, radio, bolas=(), pers=0.0):
        """Chispas redondas: una cinta muy corta por punto."""
        P = np.asarray(P, 'f4').reshape(-1, 3); n = len(P)
        if not n: return
        vx, vy, vw, vh = s.vista; r = np.broadcast_to(np.asarray(radio, 'f4'), (n,)); z = np.maximum((P - cam.pos) @ cam.f, 1e-3); rp = (r * pers / (z * cam.t) * vw / 2) if pers else r * vw / 1080.; k = np.minimum(rp / 1.2, 1) ** 2; rp = np.maximum(rp, 1.2)
        paso = (rp / (vw / 2) * z * cam.t)[:, None, None]; q = np.linspace(-1, 1, 7)[None, :, None]; L = P[:, None] + cam.r.astype('f4') * q * paso
        co = np.broadcast_to(np.asarray(col, 'f4').reshape(-1, 1, 3), (n, 7, 3)) * np.exp(-q * q * 3.6) * k[:, None, None]; co[:, [0, -1]] = 0; s.cintas(cam, L, co, (rp / (vw / 1080.))[:, None], bolas)
    # --- revelado
    def suma(s, k, foco=None):
        """foco=(distancia nítida, apertura en px a 1080): desenfoque por profundidad en luz lineal, con discos de verdad."""
        if foco and foco[1] > .3:
            s.acum.use(); s.g.viewport = (0, 0, s.W, s.H); s.g.enable(moderngl.BLEND); s.g.blend_func = (moderngl.ONE, moderngl.ONE); p, va = s.escena('foco')
            s.pon(p, a=s.hdr.color_attachments[0], z=s.zt, zf=foco[0], ap=foco[1] * s.W / 1080., mx=15. * s.W / 1080., k=k, res=(s.W, s.H)); va.render(moderngl.TRIANGLES); s.g.disable(moderngl.BLEND); return
        s.acum.use(); s.g.viewport = (0, 0, s.W, s.H); s.g.enable(moderngl.BLEND); s.g.blend_func = (moderngl.ONE, moderngl.ONE); p, va = s.copia; s.hdr.color_attachments[0].use(0); p['a'].value = 0; p['k'].value = k; va.render(moderngl.TRIANGLES); s.g.disable(moderngl.BLEND)
    def revela(s, rotulo=None, **o):
        g = s.g; src = s.acum.color_attachments[0]; p, va = s.bajar; g.disable(moderngl.BLEND); a = src
        for i, (x, y) in enumerate(s.niv): x.use(); g.viewport = (0, 0, x.width, x.height); a.use(0); p['a'].value = 0; p['px'].value = (1 / a.width, 1 / a.height); p['um'].value = .35 if i == 0 else 0.; va.render(moderngl.TRIANGLES); a = x.color_attachments[0]
        q, vb = s.des
        for x, y in s.niv:
            for u, v, d in ((x, y, (1 / x.width, 0)), (y, x, (0, 1 / x.height))): v.use(); g.viewport = (0, 0, x.width, x.height); u.color_attachments[0].use(0); q['a'].value = 0; q['d'].value = d; vb.render(moderngl.TRIANGLES)
        p, va = s.rev; s.fin.use(); g.viewport = (0, 0, *s.sal)
        if rotulo is None: rotulo = np.zeros((s.sal[1], s.sal[0], 4), 'u1')
        s.rot.write(np.ascontiguousarray(rotulo[::-1]).tobytes()); D = dict(expo=1., gan=.16, vin=.45, ca=.0009, sat=1.04, con=.22, semi=0., grano=.020, negro=0., dest=(.5, .5), kdest=0., kana=0., tono=1.); D.update(o)
        s.pon(p, a=src, tx=s.rot, res=s.sal, **{'b%d' % i: n[0].color_attachments[0] for i, n in enumerate(s.niv)}, **D); va.render(moderngl.TRIANGLES)
        return np.frombuffer(s.fin.read(components=3, alignment=1), 'u1').reshape(s.sal[1], s.sal[0], 3)[::-1]
