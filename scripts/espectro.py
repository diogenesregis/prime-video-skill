# -*- coding: utf-8 -*-
"""Espectrograma com regua no tempo do take: acha gaguejo, silaba repetida e o comeco de verdade de cada palavra (o Whisper
"corrige" a fala, esconde o gaguejo e puxa pra dentro da pausa a palavra que vem depois dela).
Uso: python src/espectro.py verify/e.jpg bloco s7 [s8 ...]              as palavras do bloco por cima, onde o palavras.json diz que comecam
     python src/espectro.py verify/e.jpg audio/C0011_48k.wav 12.0 14.4   qualquer audio (uma faixa por trecho: arquivo ini fim ...)
Como ler: o "s" e o "f" sao nuvens no alto; "p", "t" e "k" comecam numa coluna fina depois de um vazio; vogal sao listras no pe.
Marca errada? Corrija o tempo em src/tempos_palavras.json (python src/palavras.py --marcas s7 cria a tabela) e rode --so-marcas."""
import json, os, subprocess, sys
import numpy as np, cv2
from scipy.signal import stft
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import E, FPS, fonte_qa
from PIL import Image, ImageDraw
SR, W, H = 16000, 1900, 400


def faixa(arq, a, b, marcas=()):
    a = max(0.0, a)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', arq, '-af', 'pan=mono|c0=c0', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
    f, t, Z = stft(x, SR, nperseg=256, noverlap=256 - 32, nfft=1024)   # janela curta: o comeco da consoante fica nitido
    m = 20 * np.log10(np.abs(Z[f <= 7000]) + 1e-7); m += np.linspace(0, 12, m.shape[0])[:, None]
    m = np.clip((m - (m.max() - 60)) / 60, 0, 1)
    im = cv2.applyColorMap((cv2.resize(m[::-1], (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1) * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
    passo = .05 if b - a <= 3 else .1
    for k in np.arange(np.ceil(a / passo) * passo, b, passo):
        X = int((k - a) / (b - a) * W); forte = abs(k * 2 - round(k * 2)) < 1e-6
        cv2.line(im, (X, H - 16 if not forte else 0), (X, H), (150, 150, 150), 1)
        if passo == .1 or abs(k * 10 - round(k * 10)) < 1e-6:
            cv2.putText(im, '%.1f' % k, (X + 2, H - 4), 0, 0.42, (255, 255, 255), 1)
    h = SR // 200; n = len(x) // h; e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
    on = np.full((80, W, 3), 25, np.uint8); pts = np.array([[int(i / max(1, n) * W), int(78 - np.clip(v + 60, 0, 60) * 1.28)] for i, v in enumerate(e)])
    if len(pts):
        cv2.polylines(on, [pts], False, (0, 220, 255), 2)
    topo = np.full((34, W, 3), 15, np.uint8)
    o = Image.fromarray(np.vstack([topo, im, on])[:, :, ::-1]); d = ImageDraw.Draw(o); fnt = fonte_qa(16)
    for i, (t0, txt) in enumerate(marcas):
        X = int((t0 - a) / (b - a) * W)
        d.line([(X, 0), (X, 34 + H + 80)], fill=(120, 255, 140), width=2); d.text((X + 4, 0 if i % 2 else 17), txt, font=fnt, fill=(120, 255, 140))
    return np.asarray(o)[:, :, ::-1]


def bloco(bid, passo=2.4):
    b = next(x for x in json.load(open(f'{E}/edl.json', encoding='utf-8'))['blocos'] if x['id'] == bid)
    pal = json.load(open(f'{E}/palavras.json', encoding='utf-8'))[bid]
    clip, a0, a1 = b['a']
    ms = [(a0 + (w[1] - b['ini'] / FPS) * b.get('vel', 1.0), w[0]) for w in pal]
    out, t = [], a0 - .15
    while t < a1 + .1:
        out.append(faixa(f'{E}/audio/{clip}_48k.wav', t, t + passo, [m for m in ms if t <= m[0] < t + passo])); t += passo
    return out


if __name__ == '__main__':
    a = sys.argv[2:]
    if a[0] == 'bloco':
        fs = [f for bid in a[1:] for f in bloco(bid)]
    else:
        fs = [faixa(a[i], float(a[i + 1]), float(a[i + 2])) for i in range(0, len(a), 3)]
    os.makedirs(os.path.dirname(os.path.abspath(sys.argv[1])), exist_ok=True)
    ok, buf = cv2.imencode('.jpg', np.vstack(fs), [1, 90]); open(sys.argv[1], 'wb').write(buf.tobytes())   # (o cv2.imwrite nao grava em pasta com acento no Windows)
    print(sys.argv[1], len(fs), 'faixas')
