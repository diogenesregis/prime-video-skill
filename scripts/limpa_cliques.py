# -*- coding: utf-8 -*-
"""Tira da voz de um take o que nao e fala, sem mudar o tempo de nada: clique solto, estalo, apito fraco e silaba de um comeco
falso. O buraco recebe som de sala do proprio take. Guarda o original em audio/<take>_48k_antes.wav (32 bits: a voz tratada tem
pico acima de 0 dBFS) e sempre parte dele, entao pode rodar de novo. Em projeto.py, tempos em segundos do take:
    LIMPEZA = {'C0011': dict(trocas=[(20.448, 20.482, 20.500, .006)],   # de, ate, de onde vem o som de sala, tempo que o som anterior leva pra sumir
                             apitos=[(3328, 120.45, 121.36)])}           # Hz, de, ate
Uso: python src/limpa_cliques.py   (antes do conserta_fala.py)"""
import os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import E, SR, le_audio, grava_audio
import projeto as P


def sala(x, n, t0, dur=.115):
    """n amostras de som de sala: o pedaco t0..t0+dur, indo e voltando (sem emenda que estale)"""
    p = x[int(t0 * SR):int((t0 + min(dur, max(.02, n / SR))) * SR)]
    v = np.concatenate([p, p[::-1]])
    return np.resize(v, (n, x.shape[1]))


def troca(x, a, b, t0, some=.012):
    i, j = int(a * SR), int(b * SR); xf = int(some * SR); y = sala(x, j - i + xf, t0)
    r = (.5 - .5 * np.cos(np.linspace(0, np.pi, xf)))[:, None]; o = x.copy()
    o[i:j] = y[:j - i]
    # o som anterior morre ANTES de i (o que sai comeca em i); a volta entra em fusao curta depois de j
    o[i - xf:i] = x[i - xf:i] * (1 - r) + sala(x, xf, t0) * r
    k = int(.005 * SR); q = np.linspace(0, 1, k)[:, None]; o[j:j + k] = sala(x, k, t0) * (1 - q) + x[j:j + k] * q
    return o


def notch(x, f, a, b, q=28):
    i, j = max(0, int((a - .3) * SR)), int((b + .3) * SR); y = x[i:j]
    s = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-af',
                        ','.join([f'bandreject=f={f}:t=q:w={q}'] * 3), '-f', 'f32le', '-'], input=y.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    z = np.frombuffer(s, np.float32).reshape(-1, x.shape[1])[:len(y)]
    t = np.arange(len(y)) / SR + i / SR; g = np.clip(np.minimum(t - a, b - t) / .02, 0, 1)[:, None]
    o = x.copy(); o[i:j] = y * (1 - g) + z * g
    return o


if __name__ == '__main__':
    limp = getattr(P, 'LIMPEZA', {})
    if not limp:
        sys.exit('nada em projeto.LIMPEZA')
    for take, c in limp.items():
        arq, antes = f'{E}/audio/{take}_48k.wav', f'{E}/audio/{take}_48k_antes.wav'
        if not os.path.exists(antes):
            subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-ac', '1', '-c:a', 'pcm_f32le', antes], check=True)
        x = le_audio(antes); x = np.stack([x, x], 1); n = len(x)   # guardado em mono: os dois lados da camera sao iguais
        for t in c.get('trocas', []):
            x = troca(x, *t)
        for f, a, b in c.get('apitos', []):
            x = notch(x, f, a, b)
        assert len(x) == n
        grava_audio(arq, x, codec='pcm_f32le')
        print('%s: %d trocas, %d apitos, %.2f s' % (take, len(c.get('trocas', [])), len(c.get('apitos', [])), n / SR))
