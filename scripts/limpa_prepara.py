# -*- coding: utf-8 -*-
"""Junta so os trechos de voz usados (cada bloco com 0,12 s de folga e 0,2 s de silencio entre eles) num WAV para o
"limpar fala" do Magnific (tira eco da sala e ruido; ~2 creditos por segundo: AVISE o custo e espere o OK). Grava o mapa
para o audio.py devolver cada trecho ao seu lugar. Depois de limpar, salve o resultado como audio/limpa/voz_limpa.flac.
Se a linha do tempo mudar a fala, rode de novo (o audio.py confere o mapa)."""
import json, subprocess, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, FPS

SR = 48000
M, GAP = 0.12, 0.2   # folga curta: menos segundos = menos credito
edl = json.load(open(f'{E}/edl.json', encoding='utf-8'))
partes, mapa, t = [], [], 0.0
for a in edl['auds']:
    s0 = max(0.0, a['ini'] - M)
    s1 = a['ini'] + a['quadros'] / FPS * a['vel'] + M
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{s0:.4f}', '-to', f'{s1:.4f}', '-i', f'{E}/audio/{a["clipe"]}_48k.wav',
                                      '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    mapa.append(dict(bloco=a['bloco'], clipe=a['clipe'], fonte0=round(s0, 4), pos=round(t, 4), dur=round(len(x) / SR, 4)))
    partes += [x, np.zeros(int(GAP * SR), np.float32)]
    t += len(x) / SR + GAP
y = np.concatenate(partes)
os.makedirs(f'{E}/audio/limpa', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le',
                f'{E}/audio/limpa/voz_usada.wav'], input=y.tobytes(), check=True)
json.dump(mapa, open(f'{E}/audio/limpa/mapa.json', 'w', encoding='utf-8'), indent=1)
print('%.1f s em %d trechos -> audio/limpa/voz_usada.wav (%d bytes)' % (len(y) / SR, len(mapa), os.path.getsize(f'{E}/audio/limpa/voz_usada.wav')))
