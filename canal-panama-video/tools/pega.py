# Pega en out/canal.mp4 los trozos rehechos (out/parches) y codifica out/entrega.mp4. Fotograma a fotograma: no acumula memoria.
import json, subprocess
R = {r['a']: r for r in json.load(open('out/parches/r.json'))}; L = 1080 * 1920 * 3 // 2
lee = lambda f: subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-an', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'yuvj420p', '-'], stdout=subprocess.PIPE)
S = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuvj420p', '-s', '1080x1920', '-r', '60', '-i', '-', '-i', 'out/canal.mp4', '-map', '0:v', '-map', '1:a',
    '-vf', 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-profile:v', 'high',
    '-maxrate', '20M', '-bufsize', '40M', '-g', '120', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', 'out/entrega.mp4'], stdin=subprocess.PIPE)
o = lee('out/canal.mp4'); p = None; n = 0; q = 0
while len(b := o.stdout.read(L)) == L:
    if n in R: p, q = lee(f"out/parches/{R[n]['id']}.mp4"), R[n]['b'] - R[n]['a'] + 1
    if q: b = p.stdout.read(L); assert len(b) == L; q -= 1
    S.stdin.write(b); n += 1
S.stdin.close(); assert S.wait() == 0; print(n, 'fotogramas')
