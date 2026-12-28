# -*- coding: utf-8 -*-
"""Acha gaguejo e palavra repetida SEM transcrever (o Whisper conserta a fala e esconde o gaguejo): compara cada 0,24 s de
voz com o que vem ate 1,1 s depois. Som quase igual duas vezes seguidas = repeticao (um gaguejo de verdade, com meia palavra dita
antes da inteira, deu 0,78; fala limpa fica abaixo de 0,65). Uso: python src/repete.py [voz.wav]   (sem nada: a voz pronta do projeto)"""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import E, TMP
LIMITE, T = 0.70, 24


def mede(arq, pal=None, T=T):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
    H, L, N, nb = 160, 400, 512, 40
    m = np.linspace(2595 * np.log10(1 + 80 / 700), 2595 * np.log10(1 + 7600 / 700), nb + 2)
    b = np.floor((N + 1) * 700 * (10 ** (m / 2595) - 1) / 16000).astype(int); fb = np.zeros((nb, N // 2 + 1))
    for i in range(nb):
        fb[i, b[i]:b[i + 1]] = (np.arange(b[i], b[i + 1]) - b[i]) / max(1, b[i + 1] - b[i])
        fb[i, b[i + 1]:b[i + 2]] = (b[i + 2] - np.arange(b[i + 1], b[i + 2])) / max(1, b[i + 2] - b[i + 1])
    n = (len(x) - L) // H; w = np.hamming(L); X = np.stack([x[i * H:i * H + L] * w for i in range(n)]); X[:, 1:] -= .97 * X[:, :-1]
    F = np.log(np.abs(np.fft.rfft(X, N)) ** 2 @ fb.T + 1e-6); en = 20 * np.log10(np.sqrt((X ** 2).mean(1)) + 1e-7)
    C = F @ np.cos(np.pi * np.outer(np.arange(1, 14), np.arange(nb) + .5) / nb).T; C = (C - C.mean(0)) / C.std(0)
    d = np.zeros_like(C); d[2:-2] = (C[4:] - C[:-4]) / 2; F = np.hstack([C, d * .7]); F /= np.linalg.norm(F, axis=1, keepdims=True)
    r = []
    for i in range(0, n - T - 1, 2):
        if (en[i:i + T] > en.max() - 40).mean() < .7: continue
        for j in range(i + T - 4, min(n - T, i + 110)): r.append(((F[i:i + T] * F[j:j + T]).sum(1).mean(), i, j))
    r.sort(reverse=True); us = []
    for s, i, j in r:
        if all(abs(i - a) > 15 or abs(j - c) > 15 for _, a, c in us): us.append((s, i, j))
        if len(us) >= 6: break
    perto = lambda t: ' '.join(p for ws in (pal or {}).values() for p, a, z in ws if z > t - .05 and a < t + T / 100 + .05)
    return [(float(s), i / 100, j / 100, perto(i / 100), perto(j / 100)) for s, i, j in us]


if __name__ == '__main__':
    pal = json.load(open(f'{E}/palavras.json', encoding='utf-8')) if os.path.exists(f'{E}/palavras.json') else None
    for s, a, b, p, q in mede(sys.argv[1] if len(sys.argv) > 1 else f'{TMP}/voz.wav', None if len(sys.argv) > 1 else pal):
        print('%.3f  %.2f s x %.2f s  | %s | %s%s' % (s, a, b, p, q, '   <-- REPETIU' if s >= LIMITE else ''))
