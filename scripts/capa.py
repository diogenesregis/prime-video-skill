# -*- coding: utf-8 -*-
"""Capa do Reels no molde das capas aprovadas da Prime: quadro de quem fala (mesma cor e mesmo filtro do video, close C),
linha fina + PRIME TECNOLOGIA no alto e o texto da CAPA do card (Inter Tight, destaque em azul) no meio de baixo, com
escurecimento suave atras. Sai em capa/ e numa previa com a grade 4:5 do perfil e as zonas da interface do Reels.
Uso: python src/capa.py [take tempo]   (sem argumentos usa projeto.CAPA)"""
import subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, TMP
from linha import fonte
from pecas import COR
import projeto as P
import compoe as CP
import filtro as FI

take = sys.argv[1] if len(sys.argv) > 2 else P.CAPA['take']
t = float(sys.argv[2]) if len(sys.argv) > 2 else P.CAPA['tempo']
linhas = P.CAPA.get('linhas') or getattr(P, 'GANCHO', None)
if not linhas:
    sys.exit("escreva o texto da capa em projeto.CAPA['linhas'] (o campo CAPA do card, em ate 3 linhas; *palavra* = azul)")
c = P.ENQ['C']
lut = f'luts/int_{take}.cube'   # relativo a _render (o ffmpeg roda la dentro): "C:" quebra o filtro no Windows
vf = (f"{P.GIRO_FALA},crop={c[0]}:{c[1]}:{c[2]}:{c[3]},scale=1080:1920:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709,"
      f"format=gbrp10le,{COR}" + (f",lut3d=file={lut}:interp=tetrahedral" if os.path.exists(os.path.join(TMP, lut)) else '') + ",format=rgb24")
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t}', '-i', fonte(take), '-frames:v', '1', '-vf', vf, '-f', 'rawvideo', '-'],
                     capture_output=True, check=True, cwd=TMP).stdout
fr = np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3).astype(np.float32) / 255
fr = FI.aplica(fr, 0, CP.ROSTO['C'])
y = np.linspace(0, 1, 1920)[:, None, None]
topo = 0.45 * np.clip(1 - y / 0.22, 0, 1) ** 1.5
baixo = 0.80 * np.clip((y - 0.46) / 0.30, 0, 1) ** 1.3
fr = fr * (1 - topo) * (1 - baixo) + np.array(CP.NAVY, np.float32)[None, None] / 255 * baixo * 0.35
CP.cabecalho(fr, 40)
CP.linhas_texto(linhas, 78, [0] * len(linhas), 40, fr, 80, 1150, 96, sombra_forte=True)
img = Image.fromarray((np.clip(fr, 0, 1) * 255 + 0.5).astype(np.uint8))
os.makedirs(f'{E}/capa', exist_ok=True)
out = f'{E}/capa/PRIME - {P.ENTREGA} - CAPA (REELS).png'
img.save(out)
p = img.convert('RGBA')
ov = Image.new('RGBA', p.size, (0, 0, 0, 0))
d = ImageDraw.Draw(ov)
d.rectangle([0, 1536, 1080, 1920], fill=(255, 0, 0, 60))
d.rectangle([930, 950, 1080, 1536], fill=(255, 0, 0, 60))
d.rectangle([0, 285, 1079, 1635], outline=(255, 220, 0, 255), width=4)
Image.alpha_composite(p, ov).convert('RGB').resize((540, 960)).save(f'{E}/capa/_previa.jpg', quality=88)
print(out, '| previa: capa/_previa.jpg (amarelo = grade 4:5 do perfil; vermelho = interface do Reels)')
