"""dibuja la zona segura (8-85 % de ancho, 18-70 % de alto) sobre una hoja de control: hoja_zona.py hoja.jpg W H"""
import sys, cv2
p, W, H = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); a = cv2.imread(p)
for y in range(0, a.shape[0] - H + 1, H + 6):
    for x in range(0, a.shape[1] - W + 1, W + 6): cv2.rectangle(a, (x + int(.08 * W), y + int(.18 * H)), (x + int(.85 * W), y + int(.70 * H)), (90, 200, 90), 1)
cv2.imwrite(p, a, [cv2.IMWRITE_JPEG_QUALITY, 88])
