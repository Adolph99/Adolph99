# Pega en out/canal.mp4 los trozos rehechos (out/parches) y codifica la entrega final.
import json, subprocess
R = json.load(open('out/parches/r.json')); N = 6861; C = 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p'
ins = ['-i', 'out/canal.mp4']; f = []; seg = []; p = 0
for k, r in enumerate(R):
    ins += ['-i', f"out/parches/{r['id']}.mp4"]; f.append(f"[0:v]trim=start_frame={p}:end_frame={r['a']},setpts=PTS-STARTPTS[o{k}]"); f.append(f"[{k+1}:v]setpts=PTS-STARTPTS[p{k}]"); seg += [f'[o{k}]', f'[p{k}]']; p = r['b'] + 1
f.append(f'[0:v]trim=start_frame={p}:end_frame={N},setpts=PTS-STARTPTS[z]'); seg.append('[z]')
f.append(''.join(seg) + f'concat=n={len(seg)}:v=1:a=0,{C},fps=60[v]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-profile:v', 'high', '-maxrate', '20M', '-bufsize', '40M', '-g', '120', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', 'out/entrega.mp4'], check=True)
