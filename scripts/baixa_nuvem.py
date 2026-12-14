# -*- coding: utf-8 -*-
"""Baixa do OneDrive os takes e B-rolls do projeto que estao 'so online' (o ffmpeg trava esperando). Uso: python src/baixa_nuvem.py [todos]
Sem argumento: os takes e os B-rolls usados na linha do tempo (edl.json). Com 'todos': a pasta de B-rolls inteira."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, baixa_nuvem
from linha import fonte
import projeto as P

if 'todos' in sys.argv:
    B = os.path.join(P.PASTA, P.BROLLS)
    arqs = [os.path.join(B, f) for f in os.listdir(B) if f.upper().endswith('.MP4')]
else:
    arqs = [fonte(t) for t in P.TAKES]
    if os.path.exists(f'{E}/edl.json'):
        arqs += sorted({fonte(p['clipe']) for p in json.load(open(f'{E}/edl.json', encoding='utf-8'))['pecas'] if p['clipe']})
r = baixa_nuvem(sorted(set(arqs)))
print('nada a baixar' if not r else 'pronto')
