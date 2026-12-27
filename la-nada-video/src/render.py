"""python render.py escena salida --fps 24 --alto 960 --muestras 16 [--parte i/n] [--t s1,s2]  -> PNG RGBA (alfa 0 = la nada)"""
import sys,os,argparse,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import comun,escenas as E,bpy
p=argparse.ArgumentParser();p.add_argument('esc');p.add_argument('sal');p.add_argument('--fps',type=float,default=24);p.add_argument('--alto',type=int,default=960);p.add_argument('--muestras',type=int,default=8);p.add_argument('--parte',default='0/1');p.add_argument('--t');p.add_argument('--hilos',type=int,default=1);a=p.parse_args()
os.makedirs(a.sal,exist_ok=True);an=getattr(E,'e_'+a.esc)();s=bpy.context.scene;r=s.render;r.engine='CYCLES';c=s.cycles
c.samples=a.muestras;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_quality='BALANCED';c.seed=7;c.denoising_prefilter='FAST';c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transparent_max_bounces=24;c.sample_clamp_indirect=3.;c.caustics_reflective=False;c.caustics_refractive=False;c.blur_glossy=.5
r.film_transparent=True;r.use_persistent_data=True;r.resolution_y=a.alto;r.resolution_x=a.alto*9//16;r.threads_mode='FIXED';r.threads=a.hilos;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.color_depth='16';r.image_settings.compression=5
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
i,n=map(int,a.parte.split('/'));_,t0,t1=[q for q in E.planos() if q[0]==a.esc][0]
import math;K=[(f,f/a.fps) for f in range(math.ceil(t0*a.fps),math.ceil(t1*a.fps))][i::n] if not a.t else [(round(float(x)*1000),float(x)) for x in a.t.split(',')]
for f,t in K:
    o=f'{a.sal}/{f:05d}.png'
    if not a.t and os.path.exists(o) and os.path.getsize(o)>1000: continue
    z=time.time();an(t);r.filepath=o+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(o+'.tmp.png',o);print(f'>> {a.esc} {f} t={t:.2f} {time.time()-z:.1f}s',flush=True)
