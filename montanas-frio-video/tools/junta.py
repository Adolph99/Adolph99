"""tools/junta.py salida.jpg a.jpg b.jpg …   pone varias hojas de fotogramas en una fila"""
import sys; from PIL import Image
I = [Image.open(p) for p in sys.argv[2:]]; o = Image.new("RGB", (sum(i.width for i in I), max(i.height for i in I))); x = 0
for i in I: o.paste(i, (x, 0)); x += i.width
o.save(sys.argv[1], quality=90)
