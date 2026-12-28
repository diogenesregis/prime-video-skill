# -*- coding: utf-8 -*-
"""Conserta gaguejo dentro da frase so com a voz do proprio take: junta os pedacos bons com emenda de 8 ms, sempre dentro de
um "s" ou de um silencio. Grava audio/<novo>_48k.wav (so aquela frase, ja inteira) e o mapa dos pedacos.
Em projeto.py:
    CONSERTOS = {'C0011F': dict(take='C0011', pedacos=[(70.900, 71.080), (71.622, 76.420), (78.050, 79.640)])}
e o bloco passa a usar a=('C0011F', 0.03, 6.52), contado do comeco do audio novo. A boca nao bate mais: cubra o bloco com
B-roll, banco, ilustracao ou tipografia (o linha.py nao deixa por ele na tela).
Uso: python src/conserta_fala.py   (depois do frases.py, que extrai o audio do take)"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import E, SR, le_audio, grava_audio
import projeto as P


def monta(fonte, pedacos, xf=0.008):
    n = int(xf * SR); t = np.linspace(0, np.pi / 2, n)[:, None]
    ps = [le_audio(fonte, a - (xf / 2 if i else 0), b + (xf / 2 if i < len(pedacos) - 1 else 0), canais=2) for i, (a, b) in enumerate(pedacos)]
    o = ps[0]
    for b in ps[1:]:
        o = np.vstack([o[:-n], o[-n:] * np.cos(t) + b[:n] * np.sin(t), b[n:]])
    return o


if __name__ == '__main__':
    cons = getattr(P, 'CONSERTOS', {})
    if not cons:
        sys.exit('nada em projeto.CONSERTOS')
    for novo, c in cons.items():
        assert novo != c['take'], 'de um nome novo pra fala consertada'
        x = monta(f'{E}/audio/{c["take"]}_48k.wav', c['pedacos'], c.get('xf', 0.008))
        grava_audio(f'{E}/audio/{novo}_48k.wav', x, codec='pcm_f32le')
        pos, mapa = 0.0, []
        for a, b in c['pedacos']:
            mapa.append(dict(fonte=[a, b], saida=[round(pos, 3), round(pos + b - a, 3)])); pos += b - a
        json.dump(mapa, open(f'{E}/audio/{novo}_mapa.json', 'w', encoding='utf-8'), indent=1)
        print('%s: %.3f s | emendas em %s' % (novo, len(x) / SR, ', '.join('%.2f' % m['saida'][1] for m in mapa[:-1]) or 'nenhuma'))
