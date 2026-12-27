"""Pone sobre una hoja de fotogramas la zona segura (8-85 % × 18-70 %) para comprobarla: guias.py hoja.jpg ancho_de_fotograma"""
import sys; from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]); w = int(sys.argv[2]); h = w * 16 // 9; d = ImageDraw.Draw(im)
for y in range(0, im.height - h + 1, h + 6):
    for x in range(0, im.width - w + 1, w + 6): d.rectangle([x + .08 * w, y + .18 * h, x + .85 * w, y + .70 * h], outline=(255, 0, 200), width=2)
im.save(sys.argv[1], quality=92)
