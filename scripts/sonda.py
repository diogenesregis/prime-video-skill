# -*- coding: utf-8 -*-
"""Um quadro a cada N segundos de alguns B-rolls (ja em pe), para achar uma janela estavel, com o assunto inteiro e sem
texto cortado. Uso: python src/sonda.py 2.0 C0046 C0032 -> verify/sonda.jpg"""
import os, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, fonte_qa
from linha import fonte
import projeto as P

passo, clipes = float(sys.argv[1]), sys.argv[2:]
tw, th = 120, 213
fnt = fonte_qa(13)
rows = []
for c in clipes:
    f = fonte(c)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
    giro = P.GIRO_BROLL if c not in P.TAKES and c not in P.STOCK else (P.GIRO_FALA if c in P.TAKES else 'null')
    ims, t = [], 0.3
    while t < dur - 0.2:
        r = b''
        for rapido in (True, False):   # so quadro-chave (rapido); arquivo com poucos quadros-chave: decodifica normal
            r = subprocess.run(['ffmpeg', '-v', 'error'] + (['-skip_frame', 'nokey'] if rapido else []) + ['-ss', f'{t:.2f}', '-i', f,
                                '-frames:v', '1', '-vf', f'{giro},scale={tw}:{th}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                               capture_output=True).stdout
            if len(r) == tw * th * 3:
                break
        if len(r) == tw * th * 3:
            ims.append((t, Image.frombytes('RGB', (tw, th), r)))
        t += passo
    rows.append((c, ims))
n = max([len(i) for _, i in rows] + [1])
fol = Image.new('RGB', (n * tw, len(rows) * (th + 16)), (15, 15, 15))
d = ImageDraw.Draw(fol)
for k, (c, ims) in enumerate(rows):
    for j, (t, im) in enumerate(ims):
        fol.paste(im, (j * tw, k * (th + 16) + 16))
        d.text((j * tw + 2, k * (th + 16) + 1), f'{c} {t:.0f}' if j == 0 else f'{t:.0f}', font=fnt, fill=(255, 220, 80))
fol.save(f'{E}/verify/sonda.jpg', quality=85)
print(f'{E}/verify/sonda.jpg')
