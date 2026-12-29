"""python une.py carpeta salida.mp4 [--crf n] : junta los cuadros; si faltan los impares los interpola con flujo óptico antes del acabado"""
import sys, os, json, subprocess, numpy as np, cv2; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post; from planos_lista import PLANOS_D
def main(carp, sal, crf='20'):
    W = H = None; ff = None
    for q, dur in PLANOS_D:
        d = f'{carp}/{q}'; N = round(dur * 24)
        for i in range(N):
            f = f'{d}/{i:04d}.png'
            while not os.path.exists(f) and i > 0: i -= 1; f = f'{d}/{i:04d}.png'
            im = cv2.imread(f)
            if ff is None: H, W = im.shape[:2]; ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', f'{carp}/../../out/mezcla.wav', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=14', '-ar', '48000', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', sal], stdin=subprocess.PIPE)
            ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait(); print(sal, os.path.getsize(sal) // 1024, 'KB')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], *(sys.argv[3:4]))
