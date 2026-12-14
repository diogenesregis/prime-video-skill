# -*- coding: utf-8 -*-
"""Transcreve um take inteiro (palavra por palavra) com o Whisper local: transcripts/<take>.json e o texto por frase.
Uso: python src/transcreve.py C0011 [C0010 ...]   (o take precisa estar em projeto.TAKES)"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, transcreve
from frases import wav48

os.makedirs(f'{E}/transcripts', exist_ok=True)
for take in sys.argv[1:]:
    tmp = f'{E}/audio/_{take}_16k.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav48(take), '-ac', '1', '-ar', '16000', tmp], check=True)
    ws, txt = transcreve(tmp, prompt='Prime Tecnologia, Prime, cartório, cartórios, suporte, chamado, sistema, tabelião, escrevente.')
    json.dump(dict(palavras=ws, texto=txt), open(f'{E}/transcripts/{take}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    linha, ini = [], None
    for w, a, b in ws:
        ini = a if ini is None else ini
        linha.append(w)
        if w[-1:] in '.?!':
            print('[%6.2f-%6.2f] %s' % (ini, b, ' '.join(linha)))
            linha, ini = [], None
    if linha:
        print('[%6.2f-   fim] %s' % (ini, ' '.join(linha)))
