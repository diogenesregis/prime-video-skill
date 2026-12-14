# -*- coding: utf-8 -*-
"""Inicio e fim de cada frase do projeto medidos na ENERGIA do audio do take (o Whisper adianta a 1a palavra depois de
pausa e fecha a ultima cedo). Extrai audio/<take>_48k.wav na 1a vez. Saida: frases.json + o perfil de energia de cada
ponta (confira: inicio na subida, fim no decaimento ate ~-35 dB). Ajuste fino a mao em projeto.FIXO."""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, le_audio, energia_db
import projeto as P
from linha import fonte

LIM = -32.0   # fala fica entre -5 e -20 dB; pausa entre -38 e -58 dB
_db = {}


def wav48(take):
    out = f'{E}/audio/{take}_48k.wav'
    if not os.path.exists(out):
        os.makedirs(f'{E}/audio', exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', fonte(take), '-map', '0:a:0', '-ac', '2', '-ar', '48000',
                        '-c:a', 'pcm_s24le', out], check=True)
    return out


def db(take):
    if take not in _db:
        _db[take] = energia_db(le_audio(wav48(take), sr=16000))
    return _db[take]


def entrada(d, t):
    """primeiro quadro (10 ms) acima de LIM que fica acima por 40 ms, a partir do silencio antes do Whisper"""
    a, b = int(max(0, t - 0.8) * 100), int((t + 0.9) * 100)
    j = int(t * 100)
    while j > a and not (d[j - 12:j] < LIM).all():
        j -= 1
    for i in range(j, b):
        if (d[i:i + 4] > LIM).all():
            return i / 100
    return t


def saida(d, t, limite):
    """ultimo quadro acima de LIM antes do limite, ignorando estalo curto (< 80 ms) depois de silencio"""
    a, b = int((t - 0.3) * 100), int(limite * 100)
    k = np.flatnonzero(d[a:b] > LIM)
    if not len(k):
        return t
    grupos = np.split(k, np.flatnonzero(np.diff(k) > 15) + 1)
    bons = [g for g in grupos if len(g) >= 8 or g[0] < 30]
    return (a + bons[-1][-1]) / 100 + 0.01


if __name__ == '__main__':
    out = []
    for i, (fid, clipe, w0, w1, txt) in enumerate(P.FRASES):
        d = db(clipe)
        t0 = entrada(d, w0)
        prox = [f for f in P.FRASES[i + 1:] if f[1] == clipe and f[2] > w1]
        lim_fim = min(w1 + 1.2, entrada(d, prox[0][2]) - 0.05) if prox else w1 + 1.2
        t1 = saida(d, w1, lim_fim)
        t0 = P.FIXO.get((fid, 'ini'), t0)
        t1 = P.FIXO.get((fid, 'fim'), t1)
        out.append(dict(id=fid, clipe=clipe, ini=round(t0, 2), fim=round(t1, 2), texto=txt))
        q = lambda t: ' '.join('%.0f' % v for v in d[int(t * 100) - 6:int(t * 100) + 6])
        print('%-5s %s %6.2f -> %6.2f (whisper %6.2f-%6.2f) %.2f s | ini [%s] | fim [%s]' % (fid, clipe, t0, t1, w0, w1, t1 - t0, q(t0), q(t1)))
    json.dump(out, open(f'{E}/frases.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
