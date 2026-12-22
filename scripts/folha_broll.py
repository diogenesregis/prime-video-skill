# -*- coding: utf-8 -*-
"""Folhas de contato dos B-rolls da sede, ja em pe (3 quadros por clipe, 4 clipes por linha), para escolher a imagem de
cada frase. Baixa antes os arquivos que estao so na nuvem. Uso: python src/folha_broll.py [C0032 C0044 ...] -> verify/broll_*.jpg"""
import os, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, fonte_qa, baixa_nuvem
import projeto as P

B = os.path.join(P.PASTA, P.BROLLS)
nomes = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(B) if f.upper().endswith('.MP4'))
baixa_nuvem([os.path.join(B, f'{n}.MP4') for n in nomes])
fnt = fonte_qa(20)
tw, th = 160, 284
thumbs = {}
for n in nomes:
    f = os.path.join(B, f'{n}.MP4')
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip()
    if not o:
        print('falhou', n)
        continue
    dur = float(o)
    ims = []
    for k in range(3):
        r = b''
        for rapido in (True, False):   # so quadro-chave (rapido); arquivo com poucos quadros-chave: decodifica normal
            r = subprocess.run(['ffmpeg', '-v', 'error'] + (['-skip_frame', 'nokey'] if rapido else []) + ['-ss', f'{dur * (k + 0.5) / 3:.2f}',
                                '-i', f, '-frames:v', '1', '-vf', f'{P.GIRO_BROLL},scale={tw}:{th}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                               capture_output=True).stdout
            if len(r) == tw * th * 3:
                break
        ims.append(Image.frombytes('RGB', (tw, th), r) if len(r) == tw * th * 3 else Image.new('RGB', (tw, th)))
    thumbs[n] = (dur, ims)
os.makedirs(f'{E}/verify', exist_ok=True)
por = 4
ok = [n for n in nomes if n in thumbs]
for pg in range(0, len(ok), 24):
    grupo = ok[pg:pg + 24]
    rows = (len(grupo) + por - 1) // por
    folha = Image.new('RGB', (por * 3 * tw + (por - 1) * 12, rows * (th + 26)), (15, 15, 15))
    d = ImageDraw.Draw(folha)
    for i, n in enumerate(grupo):
        x0, y0 = (i % por) * (3 * tw + 12), (i // por) * (th + 26)
        dur, ims = thumbs[n]
        d.text((x0 + 4, y0 + 2), f'{n}  {dur:.0f}s', font=fnt, fill=(255, 220, 80))
        for k, im in enumerate(ims):
            folha.paste(im, (x0 + k * tw, y0 + 24))
    out = f'{E}/verify/broll_{grupo[0]}.jpg'
    folha.save(out, quality=82)
    print(out)
