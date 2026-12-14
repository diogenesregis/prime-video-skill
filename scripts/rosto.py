# -*- coding: utf-8 -*-
"""Quadro do take ja girado com uma grade de coordenadas (do quadro 2160x3840) para medir onde fica o rosto de quem fala
e acertar projeto.ROSTO_FONTE e os enquadramentos M e C. Uso: python src/rosto.py C0011 20 -> verify/rosto.jpg
Conta dos recortes: M = 80% (1728x3072), C = 62,5% (1350x2400), com o rosto a ~1/3 da altura e centrado na largura."""
import os, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from comum import E
from linha import fonte
import projeto as P

take, t = sys.argv[1], float(sys.argv[2])
tmp = f'{E}/verify/_rosto.png'
os.makedirs(f'{E}/verify', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', fonte(take), '-frames:v', '1', '-vf', P.GIRO_FALA, tmp], check=True)
im = Image.open(tmp)
W, H = im.size
s = im.resize((540, int(540 * H / W)))
d = ImageDraw.Draw(s)
k = W / 540
for y in range(0, s.height, 96):
    d.line([(0, y), (540, y)], fill=(255, 0, 0))
    d.text((2, y + 2), str(int(y * k)), fill=(255, 255, 0))
for x in range(0, 540, 54):
    d.line([(x, 0), (x, s.height)], fill=(255, 0, 0))
    d.text((x + 2, 2), str(int(x * k)), fill=(255, 255, 0))
rx, ry = P.ROSTO_FONTE
d.ellipse([rx / k - 6, ry / k - 6, rx / k + 6, ry / k + 6], outline=(0, 255, 0), width=3)
for nome, c in P.ENQ.items():
    if c:
        w, h, x, y = c
        d.rectangle([x / k, y / k, (x + w) / k, (y + h) / k], outline=(0, 200, 255), width=2)
        d.text((x / k + 4, y / k + 4), nome, fill=(0, 200, 255))
s.save(f'{E}/verify/rosto.jpg', quality=88)
print(f'{E}/verify/rosto.jpg (verde = ROSTO_FONTE; azul = enquadramentos M e C)')
