# -*- coding: utf-8 -*-
"""Cada plano esta no lugar certo? Compara o video final com a _render/base.mov, quadro a quadro (miniatura cinza).
Pega render em pedacos que caiu no plano errado. Uso: python src/confere_planos.py <video>"""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import E, TMP

L, A = 54, 96


def le(arq):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-vf', f'scale={L}:{A}:flags=area,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'],
                       capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, A, L).astype(np.float32)


def nota(x, y):
    x, y = x[6:62].ravel(), y[6:62].ravel()          # sem a faixa da legenda
    x, y = x - x.mean(), y - y.mean()
    return float((x * y).sum() / (np.sqrt((x * x).sum() * (y * y).sum()) + 1e-6))


def confere(video):
    pecas = [p for p in json.load(open(f'{E}/edl.json', encoding='utf-8'))['pecas']]
    v, b = le(video), le(f'{TMP}/base.mov')
    ruins, q0 = [], 0
    if len(v) != len(b):
        ruins.append(f'quadros: video {len(v)}, base {len(b)}')
    ini = []
    for p in pecas:
        ini.append(q0); q0 += p['quadros']
    for i, p in enumerate(pecas):
        if p['tipo'] in ('card', 'fim'):
            continue
        n, erra, soma = p['quadros'], 0, []
        amostra = [ini[i] + int(n * f) for f in (.08, .25, .42, .58, .75, .92)]
        for q in amostra:
            if q >= len(v):
                continue
            aqui = nota(v[q], b[q]); soma.append(aqui)
            fora = max([nota(v[q], b[ini[j] + int(o['quadros'] * g)]) for j, o in enumerate(pecas)
                        if abs(j - i) <= 4 and o['tipo'] not in ('card', 'fim') and (o['clipe'], o.get('enq')) != (p['clipe'], p.get('enq'))
                        for g in (.1, .5, .9)] or [-1])
            erra += aqui < .75 and (fora > aqui + .08 or p['tipo'] == 'arte')   # a arte nao leva zoom nem desfoque: tem que ser igual
        if erra >= 5 or (erra >= 2 and np.mean(soma) < .40):   # tipografia em tela cheia (fundo desfocado) baixa a nota sem estar errada
            ruins.append(f'{p["bloco"]} {p["clipe"]} em {ini[i] / 29.97:.2f} s: {erra} de {len(soma)} amostras parecem outro plano (nota media {np.mean(soma):.2f})')
    return ruins


if __name__ == '__main__':
    r = confere(sys.argv[1])
    print('\n'.join(r) if r else 'planos no lugar: ok')
    sys.exit(bool(r))
