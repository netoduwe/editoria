"""Foto com tela verde (#00FF00) -> PNG 1920x1080 com a tela transparente + retângulo da tela.
Uso: python tela_verde.py foto.png saida.png   (imprime "tela": {x,y,w,h} para colar no plano)"""
import sys, json
import numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert('RGB').resize((1920, 1080), Image.LANCZOS)).astype(int)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
m = (g > 150) & (g - r > 70) & (g - b > 70)
for _ in range(3): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)  # come a franja verde
ys, xs = np.where(m)
a = np.where(m, 0, 255).astype(np.uint8)
Image.fromarray(np.dstack([im.astype(np.uint8), a])).save(sys.argv[2])
print(json.dumps({'tela': {'x': int(xs.min()), 'y': int(ys.min()), 'w': int(xs.max() - xs.min() + 1), 'h': int(ys.max() - ys.min() + 1)}}))
